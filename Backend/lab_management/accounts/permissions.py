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
    Chercheurs can modify their own profiles.
    """
    def has_object_permission(self, request, view, obj):
        # Allow all authenticated users to view profiles
        if request.method in permissions.SAFE_METHODS:
            return True
            
        # Check if the requesting user is the owner of the profile
        is_owner = False
        
        # Si l'utilisateur est un chercheur
        if request.user.role == 'chercheur' and hasattr(request.user, 'chercheur_id') and request.user.chercheur_id is not None:
            # Si l'objet est un chercheur
            if hasattr(obj, 'chercheur_id'):
                is_owner = obj.chercheur_id == request.user.chercheur_id.chercheur_id
            # Si l'objet a une relation avec un chercheur
            elif hasattr(obj, 'chercheur_id_id'):
                is_owner = obj.chercheur_id_id == request.user.chercheur_id.chercheur_id
            # Si l'objet est un utilisateur avec un chercheur associé
            elif hasattr(obj, 'chercheur') and obj.chercheur is not None:
                is_owner = obj.chercheur.chercheur_id == request.user.chercheur_id.chercheur_id
        
        # Allow director and level 2 assistant to edit any profile
        is_staff = (request.user.role == 'directeur' or 
                   request.user.role == 'assistant_niveau_2')
        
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


class IsAssistantNiveau2(permissions.BasePermission):
   
     def has_permission(self, request, view):
        # Ensure user is authenticated and has level 2 assistant role
        is_assistant_level_2 = (
            request.user.is_authenticated and 
            request.user.role == 'assistant_niveau_2'
        )
        
        # Comprehensive permissions for Level 2 Assistant
        if not is_assistant_level_2:
            return False
        
        # Allow all actions for safe methods (GET, HEAD, OPTIONS)
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write methods with granular control
        write_actions = [
            'create',    # Creating publications
            'update',    # Updating researcher profiles and publications
            'partial_update',  # Partial updates
            'destroy',   # Deleting publications
            'synchronize'  # Synchronizing publications
        ]
        
        return view.action in write_actions or request.method not in ['GET', 'HEAD', 'OPTIONS']


class CanModifyPublications(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Prevent unauthorized users from creating publications
        if request.method == 'POST':
            return request.user.role in ['directeur', 'assistant_niveau_2']
        
        return True
                
    def has_object_permission(self, request, view, obj):
        # Allow read access to all
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Director and level 2 assistant can modify any publication
        if (request.user.role == 'directeur' or 
            request.user.role == 'assistant_niveau_2'):
            return True
        
        # Researchers can modify their own publications
        if request.user.role == 'chercheur':
            # More robust check for chercheur_id
            try:
                # Use chercheur_id foreign key comparison
                return (obj.chercheur_id_id == request.user.chercheur_id.chercheur_id)
            except Exception as e:
                print(f"Permission check error: {e}")
                return False
        
        return False