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
    """
    User login view.
    """
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        logger.info(f"Attempting login with email: {email}")
        
        # Authenticate the user
        user = authenticate(request, email=email, password=password)
        if user is not None:
            logger.info(f"Login successful for email: {email}")
            login(request, user)
            messages.info(request, f"Vous êtes connecté comme {email}")
            return redirect('dashboard')
        else:
            logger.error(f"Login failed for email: {email}")
            messages.error(request, "Email ou mot de passe invalide.")
    return render(request, "accounts/login.html")

def logout_view(request):
    """
    User logout view.
    """
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect('login')

def register_view(request):
    """
    User registration view.
    """
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            # If chercheur_id is provided, link it
            chercheur_id = form.cleaned_data.get('chercheur_id')
            if chercheur_id:
                try:
                    chercheur = Chercheur.objects.get(chercheur_id=chercheur_id)
                    user.chercheur = chercheur
                    user.role = 'chercheur'
                except Chercheur.DoesNotExist:
                    messages.warning(request, "ID chercheur non trouvé. Compte créé sans lien chercheur.")
            
            user.save()
            messages.success(request, "Inscription réussie! Veuillez attendre l'approbation d'un administrateur.")
            return redirect('login')
        else:
            for error in form.errors.values():
                messages.error(request, error)
    else:
        form = UserRegistrationForm()
    
    return render(request, "accounts/register.html", {"form": form})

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
    
    if request.user.role == 'etranger':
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
    
    if request.user.role == 'etranger':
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
    List all researchers - public view.
    """
    chercheurs = Chercheur.objects.all()
    return render(request, 'accounts/chercheur_list.html', {'chercheurs': chercheurs})

@login_required
@role_required(['administrateur', 'directeur', 'assistant'])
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
    if request.user.role == 'chercheur' and (not request.user.chercheur or request.user.chercheur.chercheur_id != chercheur_id):
        messages.error(request, "Vous n'avez pas les droits pour modifier ce chercheur")
        return redirect('dashboard')
    
    if request.user.role == 'etranger':
        messages.error(request, "Vous n'avez pas les droits pour modifier ce chercheur")
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ChercheurForm(request.POST, instance=chercheur)
        if form.is_valid():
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