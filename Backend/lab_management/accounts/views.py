from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegistrationForm, UserUpdateForm, ChercheurForm
from .decorators import role_required
import logging
from time import timezone
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework_simplejwt.authentication import JWTAuthentication
from datetime import datetime
import json
from django.db.models import Count,Min
from .models import Chercheur, Publication, Conf_journal, Pub_classement,Utilisateur,Classement
from django.db.models import Q
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status



logger = logging.getLogger(__name__)

def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, email=email, password=password)
        
        if user is not None:
            # Allow login for director, admin, researchers, and assistants
            if user.role in ['directeur', 'administrateur', 'chercheur', 'assistant_niveau_1','assistant_niveau_2']:
                login(request, user)
                messages.info(request, f"Vous êtes connecté comme {email}")
                return redirect('dashboard')
            else:
                messages.error(request, "Seuls les utilisateurs autorisés peuvent se connecter.")
        else:
            messages.error(request, "Email ou mot de passe invalide.")
    
    return render(request, "accounts/login.html")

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
    """
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST,request.FILES, is_admin_or_director=True)
        if form.is_valid():
            user = form.save(commit=False)
            chercheur_id = form.cleaned_data.get('chercheur_id')
            if chercheur_id:
                try:
                    chercheur = Chercheur.objects.get(chercheur_id=chercheur_id)
                    user.chercheur = chercheur
                    if user.role != 'chercheur':
                        messages.info(request, "Liaison avec un chercheur établie. Le rôle a été conservé.")
                except Chercheur.DoesNotExist:
                    messages.warning(request, "ID chercheur non trouvé. Compte créé sans lien chercheur.")
            
            user.save()
            messages.success(request, "Utilisateur créé avec succès!")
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
            Q(statut__icontains=search_query) |
            Q(mail__icontains=search_query)
        )

    # Apply filters if provided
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
                stats["par_qualite"] = list(Chercheur.objects.values("qualite").annotate(total=Count("chercheur_id")))
                stats["par_grade"] = list(Chercheur.objects.values("grade_recherche").annotate(total=Count("chercheur_id")))
                stats["top_hindex"] = list(Chercheur.objects.exclude(hindex=None).order_by("-hindex").values("nom_complet", "hindex")[:5])
                stats["top_publications"] = list(Chercheur.objects.annotate(nb_pub=Count("publication")).order_by("-nb_pub").values("nom_complet", "nb_pub")[:5])
                stats["chercheurs_internes"] = Chercheur.objects.filter( Q(etablissement_origine__iexact='ESI') | Q(etablissement_origine__iexact='esi') | Q(etablissement_origine__iexact='Ecole Nationale Supérieure d\'Informatique')).count(),
                stats["chercheurs_externes"] =Chercheur.objects.exclude( Q(etablissement_origine__iexact='ESI') | Q(etablissement_origine__iexact='esi') | Q(etablissement_origine__iexact='Ecole Nationale Supérieure d\'Informatique')).count(),
            elif critere == "publication":
                if not date_debut or not date_fin:
                    return JsonResponse({"error": "Les champs 'date_debut' et 'date_fin' sont requis pour les publications."}, status=400)

                try:
                    format_date = "%Y"
                    date_debut_obj = datetime.strptime(date_debut, format_date)
                    date_fin_obj = datetime.strptime(date_fin, format_date)
                    if date_debut_obj > date_fin_obj:
                        return JsonResponse({"error": "La date de début doit précéder ou être égale à la date de fin."}, status=400)
                except ValueError:
                    return JsonResponse({"error": "Format de date invalide. Utilisez le format : 'AAAA' (ex : 2024)."}, status=400)

                # Base queryset avec filtre de date
                publications = Publication.objects.filter(annee__range=[date_debut, date_fin])

                # Statistiques principales
                stats.update({
                 "total_publications": publications.count(),
                 "par_annee": list(publications.values("annee").annotate(total=Count("publication_id"))),
                 "top_editeurs": list(publications.exclude(editeur="non_disponible").values("editeur").annotate(total=Count("publication_id")).order_by("-total")[:5]),
                 "total_citations": publications.aggregate(total=Sum("nombre_citations"))["total"] or 0,
                 "moyenne_citations": publications.aggregate(moyenne=Avg("nombre_citations"))["moyenne"] or 0,
                 "top_citations": list(publications.exclude(nombre_citations="non_disponible").order_by("-nombre_citations").values("titre_publication", "nombre_citations")[:5]),
                 "top_numero_parution": list(publications.exclude(numero_parution="non_disponible").values("numero_parution").annotate(total=Count("publication_id")).order_by("-total")[:5]),
                 "top_volumes": list(publications.exclude(volume="non_disponible").values("volume").annotate(total=Count("publication_id")).order_by("-total")[:5]),
})
            elif critere == "journal/conf":
                stats["par_type"] = list(Conf_journal.objects.values("type").annotate(total=Count("pub_id")))
                stats["top_conf_journaux"] = list(Conf_journal.objects.values("nom").annotate(total=Count("pub_id")).order_by("-total")[:5])
                stats["par_periodicite"] = list(Conf_journal.objects.values("periodicite").annotate(total=Count("pub_id")))
                stats["internes"] = Conf_journal.objects.filter(lieu__in=["Algeria", "Algérie"]).count()
                stats["externes"] = Conf_journal.objects.exclude(lieu__in=["Algeria", "Algérie"]).count()

            elif critere == "utilisateur":
                if not date_debut or not date_fin:
                    return JsonResponse({"error": "Les dates sont requises pour les statistiques d'utilisateurs."}, status=400)

                stats["total_utilisateurs"] = Utilisateur.objects.count()
                stats["par_role"] = list(Utilisateur.objects.values("role").annotate(total=Count("utilisateur_id")))
                stats["actifs"] = Utilisateur.objects.filter(is_active=True).count()
                stats["inactifs"] = Utilisateur.objects.filter(is_active=False).count()
                stats["top_connexions"] = list(Utilisateur.objects.order_by("-last_login").values("first_name","last_name", "last_login")[:5])
                stats["ajoutés_entre_les_dates"] = Utilisateur.objects.filter(date_joined__year__gte=date_debut, date_joined__year__lte=date_fin).count()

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
            stats["publications_par_annee"] = list(Publication.objects.filter(chercheur_id=chercheur_id).values("annee").annotate(total=Count("publication_id")) )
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
    """Helper function for JWT authentication"""
    jwt_auth = JWTAuthentication()
    try:
        user_auth = jwt_auth.authenticate(request)
        if user_auth is None:
            return None, JsonResponse({"error": "Authentication required"}, status=401)
        return user_auth[0], None
    except Exception as e:
        return None, JsonResponse({"error": f"Authentication error: {str(e)}"}, status=401)
    

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework_simplejwt.authentication import JWTAuthentication
from .models import Task, Utilisateur
from datetime import datetime
import json
from django.utils import timezone

def authenticate_user(request):
    """Helper function for JWT authentication"""
    jwt_auth = JWTAuthentication()
    try:
        user_auth = jwt_auth.authenticate(request)
        if user_auth is None:
            return None, JsonResponse({"error": "Authentication required"}, status=401)
        return user_auth[0], None
    except Exception as e:
        return None, JsonResponse({"error": f"Authentication error: {str(e)}"}, status=401)

@csrf_exempt
def create_task(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST method required"}, status=405)
    
    user, error_response = authenticate_user(request)
    if error_response:
        return error_response
    
    # Only directors can create tasks
    if not user.is_directeur():
        return JsonResponse({"error": "Permission denied"}, status=403)
    
    try:
        data = json.loads(request.body)
        required_fields = ['title', 'description', 'deadline', 'assigned_to_id']
        if not all(field in data for field in required_fields):
            return JsonResponse({"error": "Missing fields"}, status=400)
        
        # Get assistant user
        try:
            assigned_to = Utilisateur.objects.get(
                utilisateur_id=data['assigned_to_id'],
                role__in=['assistant_niveau_1', 'assistant_niveau_2']
            )
        except Utilisateur.DoesNotExist:
            return JsonResponse({"error": "Assistant not found"}, status=404)
        
        try:
            deadline = datetime.strptime(data['deadline'], "%Y-%m-%d %H:%M:%S")
        except ValueError:
            return JsonResponse({"error": "Invalid date format. Use YYYY-MM-DD HH:MM:SS"}, status=400)
        
        task = Task.objects.create(
            title=data['title'],
            description=data['description'],
            deadline=deadline,
            assigned_by=user,
            assigned_to=assigned_to
        )
        
        return JsonResponse({
            "success": "Task created",
            "task_id": task.id,
            "status": task.status
        }, status=201)

    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

@csrf_exempt
def update_task_status(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST method required"}, status=405)
    
    user, error_response = authenticate_user(request)
    if error_response:
        return error_response
    
    try:
        data = json.loads(request.body)
        if 'task_id' not in data or 'new_status' not in data:
            return JsonResponse({"error": "Missing task_id or new_status"}, status=400)
        
        try:
            task = Task.objects.get(id=data['task_id'])
        except Task.DoesNotExist:
            return JsonResponse({"error": "Task not found"}, status=404)
        
        # Verify permissions
        if user.utilisateur_id != task.assigned_to.utilisateur_id and not user.is_directeur():
            return JsonResponse({"error": "Permission denied"}, status=403)
        
        if data['new_status'] not in ['en_attente', 'en_cours', 'termine']:
            return JsonResponse({"error": "Invalid status"}, status=400)
        
        task.status = data['new_status']
        task.save()
        
        return JsonResponse({
            "success": "Status updated",
            "new_status": task.status
        })

    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

@csrf_exempt
def list_tasks(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST method required"}, status=405)
    
    user, error_response = authenticate_user(request)
    if error_response:
        return error_response
    
    try:
        data = json.loads(request.body) if request.body else {}
        
        # Director sees all tasks they assigned
        if user.is_directeur():
            tasks = Task.objects.filter(assigned_by=user)
        # Assistants see only their tasks
        elif user.is_assistant():
            tasks = Task.objects.filter(assigned_to=user)
        else:
            return JsonResponse({"error": "Permission denied"}, status=403)
        
        # Apply filters
        status_filter = data.get('status')
        if status_filter in ['en_attente', 'en_cours', 'termine']:
            tasks = tasks.filter(status=status_filter)
        
        assistant_filter = data.get('assistant_id')
        if assistant_filter and (user.is_directeur() or user.is_admin()):
            tasks = tasks.filter(assigned_to__utilisateur_id=assistant_filter)
        
        # Prepare response
        tasks_data = []
        for task in tasks.order_by('-created_at'):
            tasks_data.append({
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "created_at": task.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "deadline": task.deadline.strftime("%Y-%m-%d %H:%M:%S"),
                "status": task.status,
                "is_overdue": timezone.now() > task.deadline,
                "assigned_by": {
                    "utilisateur_id": task.assigned_by.utilisateur_id,
                    "name": f"{task.assigned_by.first_name} {task.assigned_by.last_name}"
                },
                "assigned_to": {
                    "utilisateur_id": task.assigned_to.utilisateur_id,
                    "name": f"{task.assigned_to.first_name} {task.assigned_to.last_name}"
                }
            })
        
        return JsonResponse({"tasks": tasks_data})

    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

@csrf_exempt
def assistant_recent_completed_tasks(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST method required"}, status=405)
    
    user, error_response = authenticate_user(request)
    if error_response:
        return error_response
    
    if not user.is_assistant():
        return JsonResponse({"error": "Permission denied"}, status=403)
    
    try:
        now = timezone.now()
        
        # Récupérer les 6 dernières tâches terminées
        tasks = Task.objects.filter(
            assigned_to=user,
            status='termine'
        ).order_by('-updated_at')[:6]  # Changement à 6 tâches
        
        activities = []
        
        for task in tasks:
            # Calculer le temps écoulé depuis la fin de la tâche
            time_since_completion = now - task.updated_at
            
            # Formatage simplifié du temps écoulé
            if time_since_completion.days > 0:
                time_ago = f"{time_since_completion.days}j"
            elif time_since_completion.seconds >= 3600:
                hours = time_since_completion.seconds // 3600
                time_ago = f"{hours}h"
            else:
                minutes = time_since_completion.seconds // 60
                time_ago = f"{minutes}min"
            
            # Ajouter seulement le titre et le temps écoulé
            activities.append({
                "title": task.title,
                "time_ago": time_ago
            })
        
        return JsonResponse({
            "status": "success",
            "activities": activities  # Renommage pour plus de clarté
        })
    
    except Exception as e:
        return JsonResponse({
            "status": "error",
            "message": str(e)
        }, status=500)

@api_view(['PUT', 'POST'])
@permission_classes([IsAuthenticated])
def update_profile_photo(request):
    user = request.user
    if 'photo' in request.FILES:
        user.photo = request.FILES['photo']
        user.save()
        return Response({'message': 'Photo de profil mise à jour avec succès.'}, status=status.HTTP_200_OK)
    return Response({'error': 'Aucune photo envoyée.'}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_profile_photo(request):
    user = request.user
    if user.photo:
        user.photo.delete(save=True)
        return Response({'message': 'Photo de profil supprimée avec succès.'}, status=status.HTTP_200_OK)
    return Response({'error': 'Aucune photo à supprimer.'}, status=status.HTTP_400_BAD_REQUEST)
