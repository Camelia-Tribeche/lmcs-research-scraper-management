from rest_framework import permissions

class IsDirector(permissions.BasePermission):
    """
    Permission to only allow directors (Directrice).
    Full system control, including user management, publications, synchronization, and statistics.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'directeur'

class IsAdministrator(permissions.BasePermission):
    """
    Permission to only allow administrators (Administrateur).
    Can manage user accounts but not modify publications or researcher profiles.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'administrateur'

class IsAssistantNiveau1(permissions.BasePermission):
    """
    Permission for Level 1 Assistant (read-only access).
    Can view researcher profiles, publications, and statistics.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'assistant_niveau_1'

class IsAssistantNiveau2(permissions.BasePermission):
    """
    Permission for Level 2 Assistant (edit privileges).
    Can edit researcher profiles, manage publications, and trigger synchronization.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'assistant_niveau_2'

class IsAnyAssistant(permissions.BasePermission):
    """
    Permission for any level of assistant.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.role == 'assistant_niveau_1' or 
            request.user.role == 'assistant_niveau_2'
        )

class IsResearcher(permissions.BasePermission):
    """
    Permission to only allow researchers (Chercheur).
    Can manage their own profile and publications.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'chercheur'

class IsOwnerOrStaff(permissions.BasePermission):
    """
    Custom permission to only allow owners of a researcher profile to edit it,
    or director/level 2 assistants to edit any profile.
    Administrators cannot modify researcher profiles.
    """
    def has_object_permission(self, request, view, obj):
        # Allow all authenticated users to view profiles
        if request.method in permissions.SAFE_METHODS:
            return True
            
        # Check if the requesting user is the owner of the profile
        if hasattr(obj, 'chercheur'):
            is_owner = obj.chercheur == request.user.chercheur
        elif hasattr(obj, 'chercheur_id') and hasattr(request.user, 'chercheur'):
            is_owner = obj.chercheur_id == request.user.chercheur.chercheur_id
        else:
            is_owner = False
            
        # Allow director and level 2 assistant to edit any profile
        is_staff = (request.user.role == 'directeur' or 
                   (request.user.role == 'assistant' and 
                    getattr(request.user, 'assistant_level', 1) == 2))
        
        # Admin can only manage user accounts, not researcher data
        if request.user.role == 'administrateur':
            return view.basename == 'user'  # Only for user views, not researcher data
            
        return is_owner or is_staff

class CanSynchronizePublications(permissions.BasePermission):
    """
    Permission to allow synchronization of publications.
    Only director and level 2 assistants can synchronize.
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
            
        return (request.user.role == 'directeur' or 
               (request.user.role == 'assistant' and 
                getattr(request.user, 'assistant_level', 1) == 2))

class CanModifyPublications(permissions.BasePermission):
    """
    Permission to allow modification of publications.
    Director, level 2 assistants, and researchers (their own) can modify.
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
            
        return (request.user.role in ['directeur', 'chercheur'] or 
               (request.user.role == 'assistant' and 
                getattr(request.user, 'assistant_level', 1) == 2))
                
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
            
        # Director and level 2 assistant can modify any publication
        if (request.user.role == 'directeur' or 
           (request.user.role == 'assistant' and 
            getattr(request.user, 'assistant_level', 1) == 2)):
            return True
            
        # Researchers can only modify their own publications
        if request.user.role == 'chercheur' and hasattr(request.user, 'chercheur'):
            return obj.chercheur_id == request.user.chercheur
            
        return False