from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegistrationForm, UserUpdateForm, ChercheurForm
from .decorators import role_required
import logging
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework_simplejwt.authentication import JWTAuthentication
from datetime import datetime
import json
from django.db.models import Count,Min
from .models import Chercheur, Publication, Conf_journal, Pub_classement,Utilisateur,Classement,Task
from django.db.models import Q
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Sum, IntegerField
from django.db.models.functions import Cast
from django.core.mail import send_mail
from django.conf import settings
from .forms import ContactForm
from django.views.decorators.csrf import csrf_exempt


logger = logging.getLogger(__name__)
@csrf_exempt
def contact_us_view(request):
    if request.method == 'POST':
        # Si le frontend envoie du JSON dans le corps de la requête :
        # try:
        #     data = json.loads(request.body)
        #     form = ContactForm(data)
        # except json.JSONDecodeError:
        #     return JsonResponse({'status': 'error', 'message': 'Invalid JSON.'}, status=400)
        # Si le frontend envoie des données de formulaire (form-data ou x-www-form-urlencoded)
        form = ContactForm(request.POST) 

        if form.is_valid():
            fullname = form.cleaned_data['fullname']
            sender_email = form.cleaned_data['email']
            subject_user = form.cleaned_data['subject']
            message_body = form.cleaned_data['message']

            email_subject_to_admin = f"Message de contact de {fullname}: {subject_user}"
            email_content_to_admin = f"""Vous avez reçu un nouveau message de contact :\n
Nom: {fullname}\nEmail de l'expéditeur: {sender_email}\nSujet: {subject_user}\n
Message:\n{message_body}\n"""
            # ... (autres imports et code de la vue)
            try:
                send_mail(
                    email_subject_to_admin,
                    email_content_to_admin,
                    settings.DEFAULT_FROM_EMAIL, 
                    [settings.EMAIL_HOST_USER],
                    fail_silently=False
                    # reply_to=[sender_email]  # <--- LIGNE SUPPRIMÉE OU COMMENTÉE
                )
                return JsonResponse({'status': 'success', 'message': 'Votre message a été envoyé avec succès ! Nous vous répondrons bientôt.'})
            except Exception as e:
                logger.error(f"Erreur lors de l'envoi de l'e-mail de contact de {sender_email}: {str(e)}")
                return JsonResponse({'status': 'error', 'message': 'Une erreur est survenue lors de l\'envoi de votre message. Veuillez réessayer.'}, status=500)
# ... (reste du code de la vue)

        else:
            # Retourner les erreurs de validation du formulaire en JSON
            return JsonResponse({'status': 'error', 'errors': form.errors.as_json()}, status=400)
    
    # Si ce n'est pas une requête POST, retourner une erreur ou un message approprié
    return JsonResponse({'status': 'error', 'message': 'Méthode non autorisée. Seules les requêtes POST sont acceptées.'}, status=405)

# N'oubliez pas de définir accueil_view si vous l'aviez ajoutée, ou de la retirer si non utilisée.
# def accueil_view(request):
#     return render(request, 'accounts/acceuil.html')

def logout_view(request):
    """
    User logout view.
    """
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect('login')


@login_required
def dashboard_view(request):
    """
    Dashboard view - content depends on user role.
    """
    context = {
        'user': request.user
    }
    return render(request, "accounts/dashboard.html", context)

# User Management
@login_required
@role_required(['administrateur', 'directeur'])
def user_list(request):
    """
    List all users - restricted to admin and director.
    """
    users = Utilisateur.objects.all()
    return render(request, 'accounts/user_list.html', {'users': users})
@login_required
@role_required(['administrateur', 'directeur'])
def user_create(request):
    """
    Create a new user - restricted to admin and director.
    Sends an email with login credentials upon successful creation.
    """
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST, request.FILES, is_admin_or_director=True)
        if form.is_valid():
            raw_password = form.cleaned_data.get('password2') # Get the raw password
            
            user = form.save(commit=False) # Don't save to DB yet
            
            # Link to Chercheur if ID is provided
            chercheur_id_from_form = form.cleaned_data.get('chercheur_id') # Use a different variable name
            if chercheur_id_from_form:
                try:
                    chercheur_instance = Chercheur.objects.get(chercheur_id=chercheur_id_from_form) # Use a different variable name
                    user.chercheur = chercheur_instance # Use a different variable name
                    if user.role != 'chercheur': # Ensure role is not overridden if already chercheur
                        messages.info(request, "Liaison avec un chercheur établie. Le rôle a été conservé.")
                except Chercheur.DoesNotExist: # Handle case where Chercheur is not found
                    messages.warning(request, "ID chercheur non trouvé. Compte créé sans lien chercheur.")
            
            user.save() # Save the user to the database
            
            # Send email with login credentials
            subject = 'Vos informations de connexion pour Lab Management'
            message_body = f"""Bonjour {user.first_name} {user.last_name},\n\nVotre compte a été créé avec succès. Voici vos informations de connexion :\nEmail : {user.email}\nMot de passe : {raw_password}\n\nVeuillez conserver ces informations en lieu sûr. Il est recommandé de changer votre mot de passe après votre première connexion.\n\nCordialement,\nL'équipe Lab Management\n"""
            try:
                send_mail(
                    subject,
                    message_body,
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                    fail_silently=False,
                )
                messages.success(request, f"Utilisateur {user.email} créé avec succès ! Un e-mail avec les informations de connexion a été envoyé.")
            except Exception as e:
                logger.error(f"Erreur lors de l'envoi de l'e-mail à {user.email}: {str(e)}")
                messages.warning(request, f"Utilisateur {user.email} créé avec succès, mais l'envoi de l'e-mail de bienvenue a échoué. Veuillez vérifier la configuration SMTP et les logs. Erreur: {str(e)}")

            return redirect('user_list')
    else:
        form = UserRegistrationForm(is_admin_or_director=True)
    
    return render(request, 'accounts/user_form.html', {'form': form})
@login_required
def user_detail(request, user_id):
    """
    View user details - access controlled by role.
    """
    user = get_object_or_404(Utilisateur, id=user_id)
    
    # Access control
    if request.user.role == 'chercheur' and request.user.id != user_id:
        messages.error(request, "Vous n'avez pas les droits pour voir ce profil")
        return redirect('dashboard')
    
    return render(request, 'accounts/user_detail.html', {'user': user})

@login_required
def user_update(request, user_id):
    """
    Update user details - access controlled by role.
    """
    user = get_object_or_404(Utilisateur, id=user_id)
    
    # Access control
    if request.user.role == 'chercheur' and request.user.id != user_id:
        messages.error(request, "Vous n'avez pas les droits pour modifier ce profil")
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserUpdateForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour avec succès!")
            return redirect('user_detail', user_id=user.id)
    else:
        form = UserUpdateForm(instance=user)
    
    return render(request, 'accounts/user_form.html', {'form': form, 'user': user})


@login_required
@role_required(['administrateur', 'directeur'])
def user_delete(request, user_id):
    """
    Delete a user (and their profile photo) - restricted to admin and director.
    """
    user = get_object_or_404(Utilisateur, id=user_id)
    
    if request.method == 'POST':
        # Supprimer la photo de profil s'il y en a une
        if user.photo:
            user.photo.delete(save=False)
        
        user.delete()
        messages.success(request, "Utilisateur et photo supprimés avec succès!")
        return redirect('user_list')
    
    return render(request, 'accounts/user_confirm_delete.html', {'user': user})

# Chercheur Management
def chercheur_list(request):
    """
    List all researchers with filtering options and general search.
    """
    # Start with all researchers
    chercheurs = Chercheur.objects.all()
    
    # General search parameter
    search_query = request.GET.get('search_query')
    
    # Filtering logic
    etablissement = request.GET.get('etablissement')
    qualite = request.GET.get('qualite')
    grade = request.GET.get('grade_recherche')
    hindex = request.GET.get('hindex')
    equipe = request.GET.get('equipe')
    diplome = request.GET.get('diplome')
    
    # Apply general search if provided
    if search_query:
        from django.db.models import Q
        # Recherche insensible à la casse
        chercheurs = chercheurs.filter(
            Q(nom_complet__icontains=search_query) |
            Q(etablissement_origine__icontains=search_query) |
            Q(qualite__icontains=search_query) |
            Q(grade_recherche__icontains=search_query) |
            Q(equipe__icontains=search_query) |
            Q(diplome__icontains=search_query) |
            Q(diplome__icontains=search_query) |  
            Q(statut__icontains=search_query) |
            Q(mail__icontains=search_query)
        )

    # Apply filters if provided
    if diplome:
        chercheurs = chercheurs.filter(diplome__icontains=diplome)
    if etablissement:
        chercheurs = chercheurs.filter(etablissement_origine__icontains=etablissement)
    if qualite:
        chercheurs = chercheurs.filter(qualite__icontains=qualite)
    if grade:
        chercheurs = chercheurs.filter(grade_recherche__icontains=grade)
    if hindex:
        # Pour hindex, on pourrait vouloir une correspondance exacte ou une valeur supérieure
        try:
            h_value = int(hindex)
            chercheurs = chercheurs.filter(hindex__gte=h_value)
        except ValueError:
            chercheurs = chercheurs.filter(hindex__icontains=hindex)
    if equipe:
        chercheurs = chercheurs.filter(equipe__icontains=equipe)
    
    # Prepare filter choices for the template
    filter_choices = {
        'etablissements': Chercheur.objects.values_list('etablissement_origine', flat=True).distinct(),
        'qualites': Chercheur.objects.values_list('qualite', flat=True).distinct(),
        'grades': Chercheur.objects.values_list('grade_recherche', flat=True).distinct(),
        'equipes': Chercheur.objects.values_list('equipe', flat=True).distinct(),
        'diplomes': Chercheur.objects.values_list('diplome', flat=True).distinct(),
    }
    
    context = {
        'chercheurs': chercheurs,
        'filter_choices': filter_choices,
        'search_query': search_query,
        'current_filters': {
            'etablissement': etablissement,
            'qualite': qualite,
            'grade': grade,
            'hindex': hindex,
            'equipe': equipe,
            'diplome': diplome,
        }
    }
    
    return render(request, 'accounts/chercheur_list.html', context)

@login_required
@role_required(['administrateur', 'directeur', 'assistant_niveau_1','assistant_niveau_2'])
def chercheur_create(request):
    """
    Create a new researcher - restricted to admin, director, and assistant.
    """
    if request.method == 'POST':
        form = ChercheurForm(request.POST)
        if form.is_valid():
            chercheur = form.save()
            
            # Trigger automatic scraping for the newly created researcher
            try:
                from publications.scraping.single_researcher_scraper import scrape_researcher
                scraping_result = scrape_researcher(chercheur_id=chercheur.chercheur_id)
    
                if scraping_result['status'] == 'success':
                 messages.success(request, f"Chercheur créé avec succès! Les publications ont été automatiquement récupérées.")
                else:
                  messages.warning(request, f"Chercheur créé avec succès, mais une erreur est survenue lors de la récupération des publications: {scraping_result['message']}")
            except Exception as e:
             messages.warning(request, f"Chercheur créé avec succès, mais une erreur est survenue lors de la récupération des publications: {str(e)}")
                
            return redirect('chercheur_list')
    else:
        form = ChercheurForm()
    
    return render(request, 'accounts/chercheur_form.html', {'form': form})


def chercheur_detail(request, chercheur_id):
    """
    View researcher details - public view.
    """
    chercheur = get_object_or_404(Chercheur, chercheur_id=chercheur_id)
    return render(request, 'accounts/chercheur_detail.html', {'chercheur': chercheur})

@login_required
def chercheur_update(request, chercheur_id):
    """
    Update researcher details - access controlled by role.
    """
    chercheur = get_object_or_404(Chercheur, chercheur_id=chercheur_id)
    
    # Access control
    if request.user.role == 'chercheur':
        # Vérifier si l'utilisateur est lié à un chercheur
        if not hasattr(request.user, 'chercheur_id') or request.user.chercheur_id is None:
            messages.error(request, "Votre compte n'est pas lié à un profil de chercheur")
            return redirect('dashboard')
        # Vérifier si l'utilisateur est le propriétaire du profil
        if request.user.chercheur_id.chercheur_id != chercheur_id:
            messages.error(request, "Vous n'avez pas les droits pour modifier ce chercheur")
            return redirect('dashboard')
   
    if request.method == 'POST':
        form = ChercheurForm(request.POST, instance=chercheur)
        if form.is_valid():
            # Get the new chercheur_id
            new_chercheur_id = form.cleaned_data.get('chercheur_id')
            
            # If chercheur_id has changed, we need special handling
            if chercheur.chercheur_id != new_chercheur_id:
                # Keep the original values
                old_data = {field: getattr(chercheur, field) for field in form.fields if field != 'chercheur_id'}
                
                # Delete the old record
                chercheur.delete()
                
                # Create a new record with the new ID and old data
                new_chercheur = Chercheur(chercheur_id=new_chercheur_id, **old_data)
                new_chercheur.save()
                
                # Update any related users
                users_to_update = Utilisateur.objects.filter(chercheur_id=chercheur_id)
                for user in users_to_update:
                    user.chercheur_id = new_chercheur
                    user.save()
                
                messages.success(request, "Chercheur mis à jour avec succès!")
                return redirect('chercheur_detail', chercheur_id=new_chercheur_id)
            else:
                # If ID hasn't changed, just save normally
                form.save()
                messages.success(request, "Chercheur mis à jour avec succès!")
                return redirect('chercheur_detail', chercheur_id=chercheur.chercheur_id)
    else:
        form = ChercheurForm(instance=chercheur)
    
    return render(request, 'accounts/chercheur_form.html', {'form': form, 'chercheur': chercheur})
@login_required

@role_required(['administrateur', 'directeur'])
def chercheur_delete(request, chercheur_id):
    """
    Delete a researcher - restricted to admin and director.
    """
    chercheur = get_object_or_404(Chercheur, chercheur_id=chercheur_id)
    
    if request.method == 'POST':
        chercheur.delete()
        messages.success(request, "Chercheur supprimé avec succès!")
        return redirect('chercheur_list')
    
    return render(request, 'accounts/chercheur_confirm_delete.html', {'chercheur': chercheur})

from django.db.models import Count, Sum, Avg

@csrf_exempt
def statistics_labo(request):

    if request.method == "POST":
        try:
            data = json.loads(request.body)
            critere = data.get("critere")
            date_debut = data.get("date_debut")
            date_fin = data.get("date_fin")

            if not critere:
                return JsonResponse({"error": "Veuillez spécifier un critère d'analyse (ex: 'chercheur', 'publication')."}, status=400)

            stats = {}

            if critere == "chercheur":
                stats["total_chercheurs"] = Chercheur.objects.count()
                stats["actifs"] = Chercheur.objects.filter(statut="actif").count()
                stats["inactifs"] = Chercheur.objects.filter(statut="inactif").count()
                stats["par_qualite"] = list(Chercheur.objects.exclude(qualite="non_disponible").values("qualite").annotate(total=Count("chercheur_id")))
                stats["par_grade"] = list(Chercheur.objects.exclude(grade_recherche="non_disponible").values("grade_recherche").annotate(total=Count("chercheur_id")))
                stats["par_équipe_de_recherche"] = list(Chercheur.objects.exclude(grade_recherche="non_disponible").values("equipe").annotate(total=Count("chercheur_id")))
                stats["top_hindex"] = list(Chercheur.objects.exclude(hindex="non_disponible").order_by("-hindex").values("nom_complet", "hindex")[:5])
                stats["top_publications"] = list(Chercheur.objects.annotate(nb_pub=Count("publication")).order_by("-nb_pub").values("nom_complet", "nb_pub")[:5])
                stats["chercheurs_internes"] = Chercheur.objects.filter( Q(etablissement_origine__iexact='ESI') | Q(etablissement_origine__iexact='esi') | Q(etablissement_origine__iexact='Ecole Nationale Supérieure d\'Informatique')).count(),
                stats["chercheurs_externes"] =Chercheur.objects.exclude( Q(etablissement_origine__iexact='ESI') | Q(etablissement_origine__iexact='esi') | Q(etablissement_origine__iexact='Ecole Nationale Supérieure d\'Informatique')).count(),
            elif critere == "publication":
                  format_date = "%Y"
                  publications = Publication.objects.all()

                  
                  if date_debut and date_fin:
                    try:
                        date_debut_obj = datetime.strptime(date_debut, format_date)
                        date_fin_obj = datetime.strptime(date_fin, format_date)
                        if date_debut_obj > date_fin_obj:
                             return JsonResponse({"error": "La date de début doit précéder ou être égale à la date de fin."}, status=400)
                        publications = publications.filter(annee__range=[date_debut, date_fin])
                    except ValueError:
                        return JsonResponse({"error": "Format de date invalide. Utilisez le format : 'AAAA' (ex : 2024)."}, status=400)

                  stats.update({
                         "total_publications": publications.count(),
                         "par_annee": list(publications.values("annee").annotate(total=Count("publication_id")).order_by("annee")),
                         "top_editeurs": list(publications.exclude(editeur="non_disponible").values("editeur").annotate(total=Count("publication_id")).order_by("-total")[:5]),
                         "total_citations": publications.aggregate(total=Sum("nombre_citations"))["total"] or 0,
                         "moyenne_citations": publications.aggregate(moyenne=Avg("nombre_citations"))["moyenne"] or 0,
                         "top_citations": list(publications.exclude(nombre_citations="non_disponible").order_by("-nombre_citations").values("titre_publication", "nombre_citations")[:5]),
                         "top_numero_parution": list(publications.exclude(numero_parution="non_disponible").values("numero_parution").annotate(total=Count("publication_id")).order_by("-total")[:5]),
                         "top_volumes": list(publications.exclude(volume="non_disponible").values("volume").annotate(total=Count("publication_id")).order_by("-total")[:5]),})

            elif critere == "journal/conf":
                stats["total_conf_journaux"]=Conf_journal.objects.count(),
                stats["par_type"] = list(Conf_journal.objects.values("type").annotate(total=Count("pub_id")))
                stats["top_conf_journaux"] = list(Conf_journal.objects.values("nom").annotate(total=Count("pub_id")).order_by("-total")[:5])
                stats["par_periodicite"] = list(Conf_journal.objects.values("periodicite").annotate(total=Count("pub_id")))
                internes = Conf_journal.objects.filter(Q(lieu__iexact="Algeria") | Q(lieu__iexact="Algérie") |Q(lieu__icontains="algeria") | Q(lieu__icontains="algérie"))
                externes = Conf_journal.objects.exclude( Q(lieu__iexact="Algeria") | Q(lieu__iexact="Algérie") |Q(lieu__icontains="algeria") | Q(lieu__icontains="algérie"))
                stats["internes"] = internes.count()
                stats["externes"] = externes.count()

            elif critere == "utilisateur":
                stats["total_utilisateurs"] = Utilisateur.objects.count()
                stats["par_role"] = list(Utilisateur.objects.values("role").annotate(total=Count("utilisateur_id")))
                stats["actifs"] = Utilisateur.objects.filter(is_active=True).count()
                stats["inactifs"] = Utilisateur.objects.filter(is_active=False).count()
                stats["top_connexions"] = list(Utilisateur.objects.order_by("-last_login").values("first_name", "last_name", "last_login")[:5])

                #  les dates sont requises uniquement pour cette statistique :
                if date_debut and date_fin:
                    stats["ajoutés_entre_les_dates"] = Utilisateur.objects.filter(date_joined__year__gte=date_debut,date_joined__year__lte=date_fin ).count()
                else:
                 stats["ajoutés_entre_les_dates"] = "Les dates sont requises pour ces statistiques."

            elif critere == "classement":
                stats["source_classements"] = list(Classement.objects.values("nom").annotate(total=Count("class_id")).order_by("nom"))
                stats["classements"] = list(Pub_classement.objects.values("classement").annotate(total=Count("class_id")).order_by("classement"))
            else:
                return JsonResponse({"error": f"Critère '{critere}' non reconnu."}, status=400)

            return JsonResponse(stats, safe=False, status=200)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Erreur de format : le corps de la requête doit être en JSON valide."}, status=400)

    return JsonResponse({"error": "Méthode non autorisée. Utilisez POST."}, status=405)

@csrf_exempt
def chercheur_statistics(request):

    if request.method == "POST":
        try:
            data = json.loads(request.body)
            chercheur_id = data.get("chercheur_id")

            if not chercheur_id:
                return JsonResponse({"error": "L'ID du chercheur est requis."}, status=400)

            # Vérifier si le chercheur existe
            chercheur = Chercheur.objects.filter(chercheur_id=chercheur_id).first()
            if not chercheur:
                return JsonResponse({"error": "Chercheur introuvable."}, status=404)

            stats = {}
            # Nombre total de publications
            stats["total_publications"] = Publication.objects.filter(chercheur_id=chercheur_id).count()
            # Nombre de publications par année
            stats["publications_par_annee"] = list(Publication.objects.filter(chercheur_id=chercheur_id).values("annee").annotate(total=Count("publication_id")).order_by("annee") )
            # Nombre de publications en conférence vs journal
            stats["publications_par_type"] = list(Conf_journal.objects.filter(pub_id__chercheur_id=chercheur_id).values("type").annotate(total=Count("pub_id")))
            # H-index du chercheur
            stats["hindex"] = chercheur.hindex
            # Première année de publication
            premiere_annee = Publication.objects.filter(chercheur_id=chercheur, annee__isnull=False).aggregate( Min("annee") )["annee__min"]
            stats["premiere_annee"] = premiere_annee if premiere_annee is not None else "non disponible"
            # Dernière année de publication
            annees_valides = Publication.objects.filter(chercheur_id=chercheur).exclude(annee__isnull=True).exclude(annee="non disponible").values_list("annee", flat=True)
            annees_valides = [int(a) for a in annees_valides if str(a).isdigit()]
            derniere_annee = max(annees_valides) if annees_valides else "non disponible"
            stats["derniere_annee"] = derniere_annee
            # Nombre de publications sur les 5 dernières années
            annee_actuelle = datetime.now().year
            stats["publications_5_dernieres_annees"] = Publication.objects.filter(chercheur_id=chercheur_id, annee__gte=annee_actuelle - 5 ).count()

            return JsonResponse(stats, safe=False, status=200)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Données JSON invalides."}, status=400)
    else:
        return JsonResponse({"error": "Méthode non autorisée. Utilisez POST."}, status=405)

def authenticate_user(request):
    """Fonction d'aide pour l'authentification JWT"""
    jwt_auth = JWTAuthentication()
    try:
        user_auth = jwt_auth.authenticate(request)
        if user_auth is None:
            return None, JsonResponse({"erreur": "Authentification requise"}, status=401)
        return user_auth[0], None
    except Exception as e:
        return None, JsonResponse({"erreur": f"Erreur d'authentification : {str(e)}"}, status=401)

@csrf_exempt
def create_task(request):
    if request.method != "POST":
        return JsonResponse({"erreur": "Méthode POST requise"}, status=405)
    
    user, error_response = authenticate_user(request)
    if error_response:
        return error_response
    
    if not user.is_directeur():
        return JsonResponse({"erreur": "Permission refusée"}, status=403)
    
    try:
        data = json.loads(request.body)
        required_fields = ['title', 'description', 'deadline', 'assigned_to_id']
        if not all(field in data for field in required_fields):
            return JsonResponse({"erreur": "Champs requis manquants"}, status=400)
        
        try:
            assigned_to = Utilisateur.objects.get(
                utilisateur_id=data['assigned_to_id'],
                role__in=['assistant_niveau_1', 'assistant_niveau_2']
            )
        except Utilisateur.DoesNotExist:
            return JsonResponse({"erreur": "Assistant introuvable"}, status=404)
        
        try:
            deadline = datetime.strptime(data['deadline'], "%Y-%m-%d %H:%M:%S")
        except ValueError:
            return JsonResponse({"erreur": "Format de date invalide. Utilisez YYYY-MM-DD HH:MM:SS"}, status=400)
        
        task = Task.objects.create(
            title=data['title'],
            description=data['description'],
            deadline=deadline,
            assigned_by=user,
            assigned_to=assigned_to
        )
        
        return JsonResponse({
            "succès": "Tâche créée avec succès",
            "task_id": task.id,
            "statut": task.status
        }, status=201)

    except json.JSONDecodeError:
        return JsonResponse({"erreur": "JSON invalide"}, status=400)

@csrf_exempt
def update_task_status(request):
    if request.method != "POST":
        return JsonResponse({"erreur": "Méthode POST requise"}, status=405)
    
    user, error_response = authenticate_user(request)
    if error_response:
        return error_response
    
    try:
        data = json.loads(request.body)
        if 'task_id' not in data or 'new_status' not in data:
            return JsonResponse({"erreur": "task_id ou new_status manquant"}, status=400)
        
        try:
            task = Task.objects.get(id=data['task_id'])
        except Task.DoesNotExist:
            return JsonResponse({"erreur": "Tâche introuvable"}, status=404)
        
        if user.utilisateur_id != task.assigned_to.utilisateur_id and not user.is_directeur():
            return JsonResponse({"erreur": "Permission refusée"}, status=403)
        
        if data['new_status'] not in ['en_attente', 'en_cours', 'termine']:
            return JsonResponse({"erreur": "Statut invalide"}, status=400)
        
        task.status = data['new_status']
        task.save()
        
        return JsonResponse({
            "succès": "Statut mis à jour avec succès",
            "nouveau_statut": task.status
        })

    except json.JSONDecodeError:
        return JsonResponse({"erreur": "JSON invalide"}, status=400)

@csrf_exempt
def list_tasks(request):
    if request.method != "POST":
        return JsonResponse({"erreur": "Méthode POST requise"}, status=405)
    
    user, error_response = authenticate_user(request)
    if error_response:
        return error_response
    
    try:
        data = json.loads(request.body) if request.body else {}
        
        if user.is_directeur():
            tasks = Task.objects.filter(assigned_by=user, est_supprime=False)
        elif user.is_assistant():
            tasks = Task.objects.filter(assigned_to=user)
        else:
            return JsonResponse({"erreur": "Permission refusée"}, status=403)
        
        status_filter = data.get('status')
        if status_filter in ['en_attente', 'en_cours', 'termine']:
            tasks = tasks.filter(status=status_filter)
        
        assistant_filter = data.get('utilisateur_id')
        if assistant_filter and (user.is_directeur() or user.is_admin()):
            tasks = tasks.filter(assigned_to__utilisateur_id=assistant_filter)
        
        tasks_data = []
        for task in tasks.order_by('-created_at'):
            tasks_data.append({
                "id": task.id,
                "titre": task.title,
                "description": task.description,
                "créée_le": task.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "échéance": task.deadline.strftime("%Y-%m-%d %H:%M:%S"),
                "statut": task.status,
                "en_retard": timezone.now() > task.deadline,
                "assignée_par": {
                    "utilisateur_id": task.assigned_by.utilisateur_id,
                    "nom": f"{task.assigned_by.first_name} {task.assigned_by.last_name}"
                },
                "assignée_à": {
                    "utilisateur_id": task.assigned_to.utilisateur_id,
                    "nom": f"{task.assigned_to.first_name} {task.assigned_to.last_name}"
                }
            })
        
        return JsonResponse({"tâches": tasks_data})

    except json.JSONDecodeError:
        return JsonResponse({"erreur": "JSON invalide"}, status=400)

@csrf_exempt
def delete_task(request):
    
    if request.method != "DELETE":
        return JsonResponse({"erreur": "Méthode DELETE requise"}, status=405)

    user, error_response = authenticate_user(request)
    if error_response:
        return error_response

    
    print(f"Utilisateur connecté : {user}, rôle : {user.role if user else 'aucun'}")  # Debugging pour afficher le rôle
    if not user.is_directeur():
        return JsonResponse({"erreur": "Permission refusée"}, status=403)

    try:
        data = json.loads(request.body)
        task_id = data.get('task_id')

        if not task_id:
            return JsonResponse({"erreur": "task_id manquant"}, status=400)

        try:
            task = Task.objects.get(id=task_id)
        except Task.DoesNotExist:
            return JsonResponse({"erreur": "Tâche introuvable"}, status=404)

        
        if task.status != "termine":
            return JsonResponse({"erreur": "Seules les tâches terminées peuvent être supprimées"}, status=400)

        
        task.est_supprime = True
        task.save()

        return JsonResponse({"succès": "Tâche supprimée (logiquement)"})

    except json.JSONDecodeError:
        return JsonResponse({"erreur": "JSON invalide"}, status=400)

@csrf_exempt
def modifier_task(request):
    if request.method != "POST":
        return JsonResponse({"erreur": "Méthode POST requise"}, status=405)

    user, error_response = authenticate_user(request)
    if error_response:
        return error_response

    if not user.is_directeur():
        return JsonResponse({"erreur": "Permission refusée"}, status=403)

    try:
        data = json.loads(request.body)
        task_id = data.get('task_id')

        if not task_id:
            return JsonResponse({"erreur": "task_id manquant"}, status=400)

        try:
            task = Task.objects.get(id=task_id)
        except Task.DoesNotExist:
            return JsonResponse({"erreur": "Tâche introuvable"}, status=404)

        if task.assigned_by != user:
            return JsonResponse({"erreur": "Vous ne pouvez modifier que les tâches que vous avez créées"}, status=403)

     
        task.title = data.get('title', task.title)
        task.description = data.get('description', task.description)
        task.status = data.get('status', task.status)

       
        utilisateur_id = data.get('utilisateur_id')
        if utilisateur_id:
            try:
                assistant = Utilisateur.objects.get(utilisateur_id=utilisateur_id, role='assistant')
                task.assigned_to = assistant
            except Utilisateur.DoesNotExist:
                return JsonResponse({"erreur": "Assistant introuvable"}, status=404)

    
        deadline_str = data.get('deadline')
        if deadline_str:
            try:
                task.deadline = timezone.datetime.fromisoformat(deadline_str)
            except ValueError:
                return JsonResponse({"erreur": "Format de date incorrect. Utiliser ISO (YYYY-MM-DDTHH:MM:SS)"}, status=400)

        task.save()

        return JsonResponse({"succès": "Tâche modifiée avec succès"})

    except json.JSONDecodeError:
        return JsonResponse({"erreur": "JSON invalide"}, status=400)


@csrf_exempt
def history_tasks(request):
    if request.method != "POST":
        return JsonResponse({"erreur": "Méthode POST requise"}, status=405)

    user, error_response = authenticate_user(request)
    if error_response:
        return error_response
    
    if not user.is_directeur():
        return JsonResponse({"erreur": "Permission refusée"}, status=403)
    
    try:
 
        tasks = Task.objects.filter(assigned_by=user)

        tasks_data = []
        for task in tasks.order_by('-created_at'):
            tasks_data.append({
                "id": task.id,
                "titre": task.title,
                "description": task.description,
                "créée_le": task.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "échéance": task.deadline.strftime("%Y-%m-%d %H:%M:%S"),
                "statut": task.status,
                "assignée_à": {
                    "utilisateur_id": task.assigned_to.utilisateur_id,
                    "nom": f"{task.assigned_to.first_name} {task.assigned_to.last_name}"
                },
                "est_supprime": task.est_supprime
            })
        
        return JsonResponse({"historique_taches": tasks_data})

    except json.JSONDecodeError:
        return JsonResponse({"erreur": "JSON invalide"}, status=400)

@api_view(['PUT', 'POST'])
@permission_classes([IsAuthenticated])
def update_profile_photo(request):
    user = request.user
    if 'photo' in request.FILES:
        user.photo = request.FILES['photo']
        user.save()
        return Response({'message': 'Photo de profil mise à jour avec succès.'}, status=status.HTTP_200_OK)
    return Response({'erreur': 'Aucune photo envoyée.'}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_profile_photo(request):
    user = request.user
    if user.photo:
        user.photo.delete(save=True)
        return Response({'message': 'Photo de profil supprimée avec succès.'}, status=status.HTTP_200_OK)
    return Response({'erreur': 'Aucune photo à supprimer.'}, status=status.HTTP_400_BAD_REQUEST)


from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.db.models import Sum, IntegerField
from django.db.models.functions import Cast

from .models import Publication, Chercheur

@api_view(['GET'])
@permission_classes([AllowAny])  
def get_most_cited_researcher(request):
    top = (
        Publication.objects.exclude(nombre_citations__isnull=True).annotate(nombre_citations_int=Cast('nombre_citations', IntegerField())).values('chercheur_id').annotate(total_citations=Sum('nombre_citations_int')).order_by('-total_citations').first()
    )

    if top:
        chercheur = Chercheur.objects.get(chercheur_id=top['chercheur_id'])
        return Response({
            'nom_complet': chercheur.nom_complet,
            'total_citations': top['total_citations']
        })
    else:
        return Response({'message': 'No data available'})


@csrf_exempt    
def assistant_statistics(request):
    if request.method == "POST":
        try:
           
            data = json.loads(request.body)
            assigned_to_id = data.get("assigned_to_id")

            if not assigned_to_id:
                return JsonResponse({"error": "L'ID de l'assistant est requis."}, status=400)

        
            assistant = Utilisateur.objects.filter(utilisateur_id=assigned_to_id).first()
            if not assistant:
                return JsonResponse({"error": "Assistant introuvable."}, status=404)

            stats = {}
            
            # Nombre total de tâches assignées à cet assistant
            stats["total_taches"] = Task.objects.filter(assigned_to_id=assigned_to_id).count()
            
            # Nombre de tâches par statut
            stats["taches_par_statut"] = list(
                Task.objects.filter(assigned_to_id=assigned_to_id)
                .values("status")
                .annotate(total=Count("id")))
            
            # Nombre de tâches créées ce mois-ci
            current_month = datetime.now().month  
            current_year = datetime.now().year 
            
            stats["taches par mois courant"] = Task.objects.filter(
                assigned_to_id=assigned_to_id,
                created_at__month=current_month,
                created_at__year=current_year
            ).count() 
            return JsonResponse(stats, safe=False, status=200)

        except Exception as e:
            return JsonResponse({"error": f"Erreur interne: {str(e)}"}, status=500)
    else:
        return JsonResponse({"error": "Méthode non autorisée. Utilisez POST."}, status=405)



@csrf_exempt
def statistics_labo_plusieurs_critères(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            criteres = data.get("critere")  # Liste des critères demandés

            
           
            stats = {}

            # Statistiques chercheurs
            if "statut_chercheurs" in criteres:stats["statut_chercheurs"] = list(Chercheur.objects.exclude(qualite="non_disponible").exclude(statut__isnull=True).values("statut").annotate(total=Count("chercheur_id")))

            if "par_qualite" in criteres:stats["par_qualite"] = list(Chercheur.objects.exclude(qualite="non_disponible").exclude(statut__isnull=True).values("qualite").annotate(total=Count("chercheur_id")))

            if "par_grade" in criteres:
                stats["par_grade"] = list(Chercheur.objects.exclude(grade_recherche="non_disponible").values("grade_recherche").annotate(total=Count("chercheur_id")))

            if "par_équipe_de_recherche" in criteres:
                stats["par_équipe_de_recherche"] = list(Chercheur.objects.exclude(grade_recherche="non_disponible").values("equipe").annotate(total=Count("chercheur_id")))

            if "top_hindex" in criteres:
                stats["top_hindex"] = list(Chercheur.objects.exclude(hindex="non_disponible").order_by("-hindex").values("nom_complet", "hindex")[:5])

            if "top_publications" in criteres:
                stats["top_publications"] = list(Chercheur.objects.annotate(nb_pub=Count("publication")).order_by("-nb_pub").values("nom_complet", "nb_pub")[:5])
            
            if "origine_chercheurs" in criteres:

               esi_variants = ['ESI','esi','Ecole Nationale Supérieure d\'Informatique' ]
               q_filter = Q()
               for variant in esi_variants:
                 q_filter |= Q(etablissement_origine__iexact=variant)
                 stats["origine_chercheurs"] = {"internes": Chercheur.objects.filter(q_filter).count(), "externes": Chercheur.objects.exclude(q_filter).count()}


            # Statistiques publications
           
            if "par_annee" in criteres:
                stats["par_annee"] = list(Publication.objects.values("annee").annotate(total=Count("publication_id")).order_by("annee"))

            if "top_editeurs" in criteres:
                stats["top_editeurs"] = list(Publication.objects.exclude(editeur="non_disponible").values("editeur").annotate(total=Count("publication_id")).order_by("-total")[:5])

            if "top_citations" in criteres:
                stats["top_citations"] = list(Publication.objects.exclude(nombre_citations="non_disponible").order_by("-nombre_citations").values("titre_publication", "nombre_citations")[:5])

            if "top_numero_parution" in criteres:
                stats["top_numero_parution"] = list(Publication.objects.exclude(numero_parution="non_disponible").values("numero_parution").annotate(total=Count("publication_id")).order_by("-total")[:5])

            if "top_volumes" in criteres:
                stats["top_volumes"] = list(Publication.objects.exclude(volume="non_disponible").values("volume").annotate(total=Count("publication_id")).order_by("-total")[:5])

            # Statistiques conférences/journaux
        
            if "par_type" in criteres:
                stats["par_type"] = list(Conf_journal.objects.values("type").annotate(total=Count("pub_id")))

            if "top_conf_journaux" in criteres:
                stats["top_conf_journaux"] = list(Conf_journal.objects.values("nom").annotate(total=Count("pub_id")).order_by("-total")[:5])

            if "par_periodicite" in criteres:
                stats["par_periodicite"] = list(Conf_journal.objects.values("periodicite").annotate(total=Count("pub_id")))
    
            if "localisation_conf_journal" in criteres:
             algeria_variants = ["Algeria", "Algérie","algeria","algérie"]
             q_filter = Q()
             for variant in algeria_variants:
                q_filter |= Q(lieu__iexact=variant) | Q(lieu__icontains=variant)
    
                stats["localisation_conf_journal"] = {"internes": Conf_journal.objects.filter(q_filter).count(),"externes": Conf_journal.objects.exclude(q_filter).count()}

            # Statistiques utilisateurs
         
            if "par_role" in criteres:
                stats["par_role"] = list(Utilisateur.objects.values("role").annotate(total=Count("utilisateur_id")))

            if "statut_utilisateurs" in criteres:
               counts = Utilisateur.objects.aggregate(actifs=Count('pk', filter=Q(is_active=True)), inactifs=Count('pk', filter=Q(is_active=False)))
               stats["statut_utilisateurs"] = counts

            if "top_connexions" in criteres:
                stats["top_connexions"] = list(Utilisateur.objects.order_by("-last_login").values("first_name", "last_name", "last_login")[:5])

            # Statistiques classements
            if "source_classements" in criteres:
                stats["source_classements"] = list(Classement.objects.values("nom").annotate(total=Count("class_id")).order_by("nom"))
            if "classements" in criteres:
                stats["classements"] = list(Pub_classement.objects.values("classement").annotate(total=Count("class_id")).order_by("classement"))

            return JsonResponse(stats, safe=False, status=200)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Format JSON invalide."}, status=400)
    
    return JsonResponse({"error": "Méthode non autorisée. Utilisez POST."}, status=405)
