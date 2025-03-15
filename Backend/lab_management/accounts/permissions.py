from rest_framework import permissions

class IsDirector(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'directeur'

class IsAdministrator(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'administrateur'

class IsAssistant(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'assistant'

class IsResearcher(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'chercheur'
        
class IsOwnerOrStaff(permissions.BasePermission):
    """
    Custom permission to only allow owners of a researcher profile to edit it
    or staff members to view/edit any profile
    """
    def has_object_permission(self, request, view, obj):
        # Allow all authenticated users to view profiles
        if request.method in permissions.SAFE_METHODS:
            return True
            
        # Check if the requesting user is the owner of the profile
        if hasattr(obj, 'user'):
            is_owner = obj.user == request.user
        else:
            is_owner = obj == request.user
            
        # Allow director and assistant to edit any profile
        is_staff = request.user.role in ['directeur', 'assistant']
        
        # Admin can only manage profiles (not modify researcher data)
        if request.user.role == 'administrateur':
            return view.basename == 'user'  # Only for user views, not researcher data
            
        return is_owner or is_staff