from rest_framework import viewsets, status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.permissions import IsAuthenticated, AllowAny

from django.contrib.auth import authenticate
from django.db import transaction

from .models import Utilisateur, Chercheur, Publication, Conf_Journal, Classement
from .serializers import (
    UtilisateurSerializer, ChercheurSerializer, PublicationSerializer,
    ConfJournalSerializer, ClassementSerializer
)
from .permissions import IsDirector, IsAdministrator, IsAssistant, IsResearcher, IsOwnerOrStaff

class CustomAuthToken(ObtainAuthToken):
    """
    Custom token-based authentication endpoint.
    """
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        
        return Response({
            'token': token.key,
            'user_id': user.pk,
            'email': user.email,
            'role': user.role,
            'first_name': user.first_name,
            'last_name': user.last_name
        })

@api_view(['POST'])
@permission_classes([AllowAny])
def register_api(request):
    """
    API endpoint for user registration.
    """
    serializer = UtilisateurSerializer(data=request.data)
    if serializer.is_valid():
        validated_data = serializer.validated_data  # ✅ Get validated data
        user = Utilisateur(**validated_data)  # ✅ Create user instance

        # ✅ Ensure password is hashed before saving
        password = request.data.get("password")
        if password:
            user.set_password(password)  # Hash password

        user.save()  # ✅ Save user

        # If chercheur_id is provided, link it
        chercheur_id = request.data.get('chercheur_id')
        if chercheur_id:
            try:
                chercheur = Chercheur.objects.get(chercheur_id=chercheur_id)
                user.chercheur = chercheur
                user.role = 'chercheur'
                user.save()
            except Chercheur.DoesNotExist:
                pass

        return Response(
            {"message": "Utilisateur créé avec succès!"},
            status=status.HTTP_201_CREATED
        )

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Class-based API views for User
class UserListView(generics.ListAPIView):
    queryset = Utilisateur.objects.all()
    serializer_class = UtilisateurSerializer
    permission_classes = [IsAuthenticated & (IsDirector | IsAdministrator)]

class UserCreateView(generics.CreateAPIView):
    queryset = Utilisateur.objects.all()
    serializer_class = UtilisateurSerializer
    permission_classes = [IsAuthenticated & (IsDirector | IsAdministrator)]
    
    def perform_create(self, serializer):
        with transaction.atomic():
            user = serializer.save()
            
            # Set password if provided
            password = self.request.data.get('password')
            if password:
                user.set_password(password)
                user.save()
            
            # Handle chercheur_id if provided
            chercheur_id = self.request.data.get('chercheur_id')
            if chercheur_id:
                try:
                    chercheur = Chercheur.objects.get(chercheur_id=chercheur_id)
                    user.chercheur = chercheur
                    if not user.role:
                        user.role = 'chercheur'
                    user.save()
                except Chercheur.DoesNotExist:
                    pass

class UserDetailView(generics.RetrieveAPIView):
    queryset = Utilisateur.objects.all()
    serializer_class = UtilisateurSerializer
    permission_classes = [IsAuthenticated]

class UserUpdateView(generics.UpdateAPIView):
    queryset = Utilisateur.objects.all()
    serializer_class = UtilisateurSerializer
    permission_classes = [IsAuthenticated & (IsDirector | IsAdministrator | IsOwnerOrStaff)]

class UserDeleteView(generics.DestroyAPIView):
    queryset = Utilisateur.objects.all()
    serializer_class = UtilisateurSerializer
    permission_classes = [IsAuthenticated & (IsDirector | IsAdministrator)]

# Class-based API views for Chercheur
class ChercheurListView(generics.ListAPIView):
    queryset = Chercheur.objects.all()
    serializer_class = ChercheurSerializer
    permission_classes = [AllowAny]

class ChercheurCreateView(generics.CreateAPIView):
    queryset = Chercheur.objects.all()
    serializer_class = ChercheurSerializer
    permission_classes = [IsAuthenticated & (IsDirector | IsAdministrator | IsAssistant)]

class ChercheurDetailView(generics.RetrieveAPIView):
    queryset = Chercheur.objects.all()
    serializer_class = ChercheurSerializer
    permission_classes = [AllowAny]
    lookup_field = 'chercheur_id'

class ChercheurUpdateView(generics.UpdateAPIView):
    queryset = Chercheur.objects.all()
    serializer_class = ChercheurSerializer
    permission_classes = [IsAuthenticated & (IsDirector | IsAdministrator | IsAssistant | IsOwnerOrStaff)]
    lookup_field = 'chercheur_id'

class ChercheurDeleteView(generics.DestroyAPIView):
    queryset = Chercheur.objects.all()
    serializer_class = ChercheurSerializer
    permission_classes = [IsAuthenticated & (IsDirector | IsAdministrator)]
    lookup_field = 'chercheur_id'

# ViewSets for model-based APIs
class UtilisateurViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing users.
    """
    queryset = Utilisateur.objects.all()
    serializer_class = UtilisateurSerializer
    
    def get_permissions(self):
        """
        Override permissions based on action:
        - list/retrieve: any authenticated user
        - create/update/delete: only admin or director
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [IsAuthenticated & (IsDirector | IsAdministrator)]
        return [permission() for permission in permission_classes]
    
    def perform_create(self, serializer):
        """Custom create to handle password and potential chercheur link"""
        with transaction.atomic():
            user = serializer.save()
            
            # Set password if provided
            password = self.request.data.get('password')
            if password:
                user.set_password(password)
                user.save()
            
            # Handle chercheur_id if provided
            chercheur_id = self.request.data.get('chercheur_id')
            if chercheur_id:
                try:
                    chercheur = Chercheur.objects.get(chercheur_id=chercheur_id)
                    user.chercheur = chercheur
                    if not user.role:
                        user.role = 'chercheur'
                    user.save()
                except Chercheur.DoesNotExist:
                    pass

class ChercheurViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing researcher profiles.
    """
    queryset = Chercheur.objects.all()
    serializer_class = ChercheurSerializer
    lookup_field = 'chercheur_id'
    
    def get_permissions(self):
        """
        Override permissions based on action:
        - list/retrieve: anyone can view researcher profiles
        - create/update/delete: only admin, director, or assistant
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated & (IsDirector | IsAdministrator | IsAssistant)]
        return [permission() for permission in permission_classes]

class PublicationViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing publications.
    """
    queryset = Publication.objects.all()
    serializer_class = PublicationSerializer
    
    def get_permissions(self):
        """
        Override permissions based on action:
        - list/retrieve: anyone can view publications
        - create/update/delete: authenticated users (with object-level permissions)
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated & (IsDirector | IsAdministrator | IsAssistant | IsResearcher)]
        return [permission() for permission in permission_classes]
    
    def perform_create(self, serializer):
        """Custom create to handle related objects"""
        serializer.save()

class ConfJournalViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing conferences and journals.
    """
    queryset = Conf_Journal.objects.all()
    serializer_class = ConfJournalSerializer
    
    def get_permissions(self):
        """
        Override permissions based on action:
        - list/retrieve: anyone can view conferences/journals
        - create/update/delete: only admin, director, or assistant
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated & (IsDirector | IsAdministrator | IsAssistant)]
        return [permission() for permission in permission_classes]

class ClassementViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing rankings.
    """
    queryset = Classement.objects.all()
    serializer_class = ClassementSerializer
    
    def get_permissions(self):
        """
        Override permissions based on action:
        - list/retrieve: anyone can view rankings
        - create/update/delete: only admin, director, or assistant
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated & (IsDirector | IsAdministrator | IsAssistant)]
        return [permission() for permission in permission_classes]
        