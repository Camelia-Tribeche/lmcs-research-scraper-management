from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from .models import Utilisateur, Chercheur
from .forms import UserRegistrationForm, UserUpdateForm, ChercheurForm
from .decorators import role_required
from django.contrib import messages
import logging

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
        form = UserRegistrationForm(request.POST, is_admin_or_director=True)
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
        form = UserUpdateForm(request.POST, instance=user)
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
    Delete a user - restricted to admin and director.
    """
    user = get_object_or_404(Utilisateur, id=user_id)
    
    if request.method == 'POST':
        user.delete()
        messages.success(request, "Utilisateur supprimé avec succès!")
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
    grade = request.GET.get('grade')
    hindex = request.GET.get('hindex')
    equipe = request.GET.get('equipe')
    
    # Apply general search if provided
    if search_query:
        from django.db.models import Q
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
        # Utiliser une requête Q pour permettre une correspondance plus flexible pour les grades
        # Cela permet de trouver "maitre assistant classe A" et "maitre assistant classe B" 
        # quand on recherche simplement "maitre assistant"
        from django.db.models import Q
        chercheurs = chercheurs.filter(Q(grade_recherche__icontains=grade))
    if hindex:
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
            messages.success(request, "Chercheur créé avec succès!")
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