from rest_framework import viewsets, status, generics
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.exceptions import ValidationError
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, filters
from rest_framework import viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from io import BytesIO
import pandas as pd
from django.core.mail import send_mail
from django.conf import settings 
import logging
logger = logging.getLogger(__name__)

# Import your models and serializers
from .models import Publication, Conf_journal, Classement, Pub_classement
from .serializers import PublicationSerializer, ConfJournalSerializer, ClassementSerializer, PubClassementSerializer

from django.contrib.auth import authenticate
from django.db import transaction

from .models import Utilisateur, Chercheur, Publication, Conf_journal, Classement
from .serializers import (
    UtilisateurSerializer, ChercheurSerializer, PublicationSerializer,
    ConfJournalSerializer, ClassementSerializer
)
from .permissions import (
    IsDirector, IsAdministrator, IsAssistantNiveau1,IsAssistantNiveau2,
    IsAnyAssistant, IsResearcher, IsOwnerOrStaff, CanSynchronizePublications,
    CanModifyPublications 
)

from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser

class CustomAuthToken(ObtainAuthToken):
    """
    Custom token-based authentication endpoint.
    """
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)
        
        response_data = {
            'token': token.key,
            'user_id': user.pk,
            'email': user.email,
            'role': user.role,
            'first_name': user.first_name,
            'last_name': user.last_name
        }
        
        # Add assistant level if applicable
        if user.role == 'assistant' and user.assistant_level:
            response_data['assistant_level'] = user.assistant_level
        
        return Response(response_data)




# Class-based API views for User

class UserListView(generics.ListAPIView):
    queryset = Utilisateur.objects.all()
    serializer_class = UtilisateurSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = Utilisateur.objects.all()
        
        # Filter by role if provided in the query parameters
        role = self.request.query_params.get('role')
        if role:
            queryset = queryset.filter(role=role)
        
        # Filter by chercheur_id if provided in the query parameters
        chercheur_id = self.request.query_params.get('chercheur_id')
        if chercheur_id:
            queryset = queryset.filter(chercheur_id=chercheur_id)
        
        return queryset

class UserCreateView(generics.CreateAPIView):
    queryset = Utilisateur.objects.all()
    serializer_class = UtilisateurSerializer
    permission_classes = [IsAuthenticated & (IsDirector | IsAdministrator)]
    
    def perform_create(self, serializer):
        with transaction.atomic():
            # Get the raw password before saving the serializer
            raw_password = self.request.data.get('password')
            user = serializer.save()
            
            # Set password if provided (it should be, for a new user)
            if raw_password:
                user.set_password(raw_password)
                user.save()
            
            # Handle chercheur_id if provided
            chercheur_id = self.request.data.get('chercheur_id')
            if chercheur_id:
                try:
                    chercheur = Chercheur.objects.get(chercheur_id=chercheur_id)
                    user.chercheur = chercheur
                    # if not user.role: # Role should be set by serializer or request data
                    #     user.role = 'chercheur'
                    user.save()
                except Chercheur.DoesNotExist:
                    # Optionally, handle this case, e.g., by raising an error or logging
                    logger.warning(f"Chercheur ID {chercheur_id} not found for user {user.email}. User created without link.")
                    pass

            # Send email with login credentials
            if raw_password: # Only send email if a password was provided to send
                subject = 'Vos informations de connexion pour LMCS'
                message_body = f"""Bonjour {user.first_name} {user.last_name},\n\nVotre compte a été créé avec succès. Voici vos informations de connexion :\nEmail : {user.email}\nMot de passe : {raw_password}\n\nVeuillez conserver ces informations en lieu sûr. Il est recommandé de changer votre mot de passe après votre première connexion.\n\nCordialement,\nL'équipe LMCS\n"""
                try:
                    send_mail(
                        subject,
                        message_body,
                        settings.DEFAULT_FROM_EMAIL,
                        [user.email],
                        fail_silently=False,
                    )
                    # Optionally, add a success message or log, though API responses are primary
                    logger.info(f"Login credentials email sent to {user.email}.")
                except Exception as e:
                    logger.error(f"Erreur lors de l'envoi de l'e-mail à {user.email}: {str(e)}")
                    # Decide if this failure should prevent user creation or just be logged
                    # For now, we'll let user creation succeed but log the email error.
                    # Consider raising an exception or returning an error response if email is critical.
            else:
                logger.warning(f"User {user.email} created without a password provided in the request. No email sent.")

class UserDetailView(generics.RetrieveAPIView):
    queryset = Utilisateur.objects.all()
    serializer_class = UtilisateurSerializer
    permission_classes = [AllowAny]

class UserUpdateView(generics.UpdateAPIView):
    queryset = Utilisateur.objects.all()
    serializer_class = UtilisateurSerializer
    
    # Modified permission_classes to allow authenticated users
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        # Get the requested user ID from the URL
        requested_user_id = self.kwargs.get('pk')
        
        # If user is trying to edit their own profile, allow it
        if int(requested_user_id) == self.request.user.pk:
            return self.request.user
        
        # For editing other users, require director or admin role
        if not (self.request.user.is_directeur() or self.request.user.is_admin()):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Vous n'avez pas la permission de modifier le profil d'autres utilisateurs")
        
        # If user has appropriate permissions, get the requested user
        return get_object_or_404(Utilisateur, pk=requested_user_id)
    
    def perform_update(self, serializer):
        with transaction.atomic():
            user = serializer.save()
            
            # Set password if provided
            password = self.request.data.get('password')
            if password:
                user.set_password(password)
                user.save()


class UserDeleteView(generics.DestroyAPIView):
    queryset = Utilisateur.objects.all()
    serializer_class = UtilisateurSerializer
    permission_classes = [IsAuthenticated & (IsDirector | IsAdministrator)]

# Class-based API views for Chercheur
class ChercheurListView(generics.ListAPIView):
    queryset = Chercheur.objects.all()
    serializer_class = ChercheurSerializer
    permission_classes = [AllowAny]
    
    # Add filter backends
    filter_backends = [
        DjangoFilterBackend, 
        filters.SearchFilter, 
        filters.OrderingFilter
    ]
from django_filters import rest_framework as django_filters

# Définir la classe ChercheurFilter à l'extérieur des autres classes
class ChercheurFilter(django_filters.FilterSet):
    """
    Custom filter for Chercheur model that supports partial matching for text fields.
    """
    etablissement_origine = django_filters.CharFilter(lookup_expr='icontains')
    qualite = django_filters.CharFilter(lookup_expr='icontains')
    grade_recherche = django_filters.CharFilter(lookup_expr='icontains')
    equipe = django_filters.CharFilter(lookup_expr='icontains')
    nom_complet = django_filters.CharFilter(lookup_expr='icontains')
    diplome = django_filters.CharFilter(lookup_expr='icontains')
    statut = django_filters.CharFilter(lookup_expr='icontains')
    mail = django_filters.CharFilter(lookup_expr='icontains')
    
    class Meta:
        model = Chercheur
        fields = [
            'etablissement_origine', 
            'qualite', 
            'grade_recherche', 
            'hindex', 
            'equipe',
            'nom_complet',
            'diplome',
            'statut',
            'mail'
        ]

# Puis modifier les classes ChercheurListView et ChercheurViewSet
class ChercheurListView(generics.ListAPIView):
    queryset = Chercheur.objects.all()
    serializer_class = ChercheurSerializer
    permission_classes = [AllowAny]
    
    # Add filter backends
    filter_backends = [
        DjangoFilterBackend, 
        filters.SearchFilter, 
        filters.OrderingFilter
    ]
    
    # Utiliser la classe filterset définie plus haut
    filterset_class = ChercheurFilter
    
    # Add search fields for more flexible searching
    search_fields = [
        'nom_complet', 
        'etablissement_origine', 
        'qualite', 
        'grade_recherche', 
        'equipe',
        '^nom_complet',
        'mail',
        'statut',
        'diplome'
    ]
    
    # Allow ordering by various fields
    ordering_fields = [
        'nom_complet', 
        'etablissement_origine', 
        'hindex',
        'diplome',
        'grade_recherche',
        'mail',
        'equipe',
        'qualite'
    ]

class ChercheurViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing researcher profiles.
    """
    queryset = Chercheur.objects.all()
    serializer_class = ChercheurSerializer
    lookup_field = 'chercheur_id'
    
    # Add filter backends
    filter_backends = [
        DjangoFilterBackend, 
        filters.SearchFilter, 
        filters.OrderingFilter
    ]
    
    # Utiliser la classe filterset définie plus haut
    filterset_class = ChercheurFilter
    
    # Add search fields for more flexible searching
    search_fields = [
        'nom_complet', 
        'etablissement_origine', 
        'qualite', 
        'grade_recherche', 
        'equipe',
        '^nom_complet',
        'mail',
        'diplome',
        'statut'
    ]
    
    # Allow ordering by various fields
    ordering_fields = [
        'nom_complet', 
        'etablissement_origine', 
        'hindex',
        'grade_recherche',
        'diplome',
        'mail',
        'qualite',
        'equipe'
    ]
    
    # Le reste de la classe reste inchangé
    def get_permissions(self):
        """
        Personnalisation des permissions:
        - Les chercheurs peuvent modifier leur propre profil
        - Les directeurs et assistants niveau 2 peuvent modifier tous les profils
        """
        permission_classes = [IsAuthenticated]
        
        # Vérifier si l'utilisateur est un chercheur qui modifie son propre profil
        if self.request.user.role == 'chercheur':
            permission_classes.append(IsOwnerOrStaff)
        # Sinon, vérifier les autres rôles autorisés
        else:
            permission_classes.append(IsDirector | IsAssistantNiveau2)
            
        return [permission() for permission in permission_classes]
    
    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=kwargs.get('partial', False))
        serializer.is_valid(raise_exception=True)
        
        # Check if chercheur_id is being changed
        new_chercheur_id = serializer.validated_data.get('chercheur_id')
        if new_chercheur_id and instance.chercheur_id != new_chercheur_id:
            # Si l'utilisateur est un chercheur, vérifier qu'il modifie son propre profil
            if request.user.role == 'chercheur':
                if not hasattr(request.user, 'chercheur_id') or request.user.chercheur_id is None or request.user.chercheur_id.chercheur_id != instance.chercheur_id:
                    return Response({"detail": "Vous n'avez pas la permission de modifier l'ID de ce chercheur."}, 
                                   status=status.HTTP_403_FORBIDDEN)
            
            # Keep all the old data except the ID
            old_data = {field: getattr(instance, field) for field in serializer.fields 
                       if field != 'chercheur_id' and hasattr(instance, field)}
            
            # Delete the old instance
            old_id = instance.chercheur_id
            instance.delete()
            
            # Create a new instance with the new ID
            new_instance = Chercheur(chercheur_id=new_chercheur_id, **old_data)
            new_instance.save()
            
            # Update any related users
            users = Utilisateur.objects.filter(chercheur_id=old_id)
            for user in users:
                user.chercheur_id = new_instance
                user.save()
            
            # Return the updated serializer data with the new instance
            updated_serializer = self.get_serializer(new_instance)
            return Response(updated_serializer.data)
        else:
            # Normal update if ID isn't being changed
            self.perform_update(serializer)
            return Response(serializer.data) 
              
class ChercheurCreateView(generics.CreateAPIView):
    queryset = Chercheur.objects.all()
    serializer_class = ChercheurSerializer
    permission_classes = [IsAuthenticated & (IsDirector | IsAdministrator)]
    
    def perform_create(self, serializer):
        chercheur = serializer.save()
        
        # Trigger automatic scraping for the newly created researcher
        
        try:
         from publications.scraping.single_researcher_scraper import scrape_researcher
         scraping_result = scrape_researcher(
             chercheur_id=chercheur.chercheur_id,
             chercheur_name=chercheur.nom_complet)

         if scraping_result['status'] != 'success':
          print(f"Warning: Scraping failed for researcher {chercheur.nom_complet}: {scraping_result['message']}")
        except Exception as e:
         print(f"Error during scraping for researcher {chercheur.nom_complet}: {str(e)}")
          
        

class ChercheurDetailView(generics.RetrieveAPIView):
    queryset = Chercheur.objects.all()
    serializer_class = ChercheurSerializer
    permission_classes = [AllowAny]
    lookup_field = 'chercheur_id'

class ChercheurUpdateView(generics.UpdateAPIView):
    queryset = Chercheur.objects.all()
    serializer_class = ChercheurSerializer
    permission_classes = [IsAuthenticated & (IsDirector | IsAssistantNiveau2 | IsOwnerOrStaff | IsResearcher)]
    lookup_field = 'chercheur_id'
    
    def get_permissions(self):
        """
        Personnalisation des permissions:
        - Les chercheurs peuvent modifier leur propre profil
        - Les directeurs et assistants niveau 2 peuvent modifier tous les profils
        """
        permission_classes = [IsAuthenticated]
        
        # Vérifier si l'utilisateur est un chercheur qui modifie son propre profil
        if self.request.user.role == 'chercheur':
            permission_classes.append(IsOwnerOrStaff)
        # Sinon, vérifier les autres rôles autorisés
        else:
            permission_classes.append(IsDirector | IsAssistantNiveau2)
            
        return [permission() for permission in permission_classes]
    
    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=kwargs.get('partial', False))
        serializer.is_valid(raise_exception=True)
        
        # Check if chercheur_id is being changed
        new_chercheur_id = serializer.validated_data.get('chercheur_id')
        if new_chercheur_id and instance.chercheur_id != new_chercheur_id:
            # Si l'utilisateur est un chercheur, vérifier qu'il modifie son propre profil
            if request.user.role == 'chercheur':
                if not hasattr(request.user, 'chercheur_id') or request.user.chercheur_id is None or request.user.chercheur_id.chercheur_id != instance.chercheur_id:
                    return Response({"detail": "Vous n'avez pas la permission de modifier l'ID de ce chercheur."}, 
                                   status=status.HTTP_403_FORBIDDEN)
            
            # Keep all the old data except the ID
            old_data = {field: getattr(instance, field) for field in serializer.fields 
                       if field != 'chercheur_id' and hasattr(instance, field)}
            
            # Delete the old instance
            old_id = instance.chercheur_id
            instance.delete()
            
            # Create a new instance with the new ID
            new_instance = Chercheur(chercheur_id=new_chercheur_id, **old_data)
            new_instance.save()
            
            # Update any related users
            users = Utilisateur.objects.filter(chercheur_id=old_id)
            for user in users:
                user.chercheur_id = new_instance
                user.save()
            
            # Return the updated serializer data with the new instance
            updated_serializer = self.get_serializer(new_instance)
            return Response(updated_serializer.data)
        else:
            # Normal update if ID isn't being changed
            self.perform_update(serializer)
            return Response(serializer.data)
        

class ChercheurDeleteView(generics.DestroyAPIView):
    queryset = Chercheur.objects.all()
    serializer_class = ChercheurSerializer
    permission_classes = [IsAuthenticated & IsDirector]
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
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        with transaction.atomic():
            # Ensure role is provided and not 'etranger'
            role = self.request.data.get('role')
            if not role:
                raise ValidationError({"role": "Ce champ est obligatoire."})
            if role == 'etranger':
                raise ValidationError({"role": "Le rôle 'etranger' n'est pas autorisé."})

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
                    user.chercheur_id = chercheur
                    user.save()
                except Chercheur.DoesNotExist:
                    pass

    def perform_update(self, serializer):
        """Custom update to handle password changes"""
        with transaction.atomic():
            user = serializer.save()

            # Set password if provided
            password = self.request.data.get('password')
            if password:
                user.set_password(password)
                user.save()


class PublicationViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing publications.
    """
    queryset = Publication.objects.all()
    serializer_class = PublicationSerializer

    def get_queryset(self):
        queryset = Publication.objects.all().order_by('titre_publication')

        # Direct fields from Publication
        titre = self.request.query_params.get('titre_publication')
        annee = self.request.query_params.get('annee')
        editeur = self.request.query_params.get('editeur')
        chercheur_nom = self.request.query_params.get('chercheur_nom')
        chercheur_id = self.request.query_params.get('chercheur_id')
        volume = self.request.query_params.get('volume')
        nbr_citations = self.request.query_params.get('nombre_citations')

        # From Conf_journal (reverse relation: conf_journal_set)
        conf_nom = self.request.query_params.get('conf_journal_nom')
        conf_type = self.request.query_params.get('type')
        thematique = self.request.query_params.get('thematique')
        lieu = self.request.query_params.get('lieu')

        # From Classement (via Pub_classement → Classement)
        classement_nom = self.request.query_params.get('classement_nom')  # e.g., Scimago, DGRSDT
        classement_val = self.request.query_params.get('classement')      # e.g., Q1, A, B...

        # Filters on Publication
        if titre:
           queryset = queryset.filter(titre_publication__icontains=titre)
        if annee:
           queryset = queryset.filter(annee=annee)
        if editeur:
           queryset = queryset.filter(editeur__icontains=editeur)
        if chercheur_id:
           queryset = queryset.filter(chercheur_id__chercheur_id=chercheur_id)
        if chercheur_nom:
           queryset = queryset.filter(chercheur_id__nom_complet__icontains=chercheur_nom)
        if volume:
           queryset = queryset.filter(volume__icontains=volume)
        if nbr_citations:
           queryset = queryset.filter(nombre_citations=nbr_citations)

        # Filters on Conf_journal (pub_id FK → publication_id)
        if conf_nom:
           queryset = queryset.filter(conf_journal__nom__icontains=conf_nom)
        if conf_type:
           queryset = queryset.filter(conf_journal__type__icontains=conf_type)
        if thematique:
           queryset = queryset.filter(conf_journal__thematique__icontains=thematique)
        if lieu:
           queryset = queryset.filter(conf_journal__lieu__icontains=lieu)

        # Filters on Classement via Pub_classement
        if classement_nom:
           queryset = queryset.filter(pub_classement__class_id__nom__icontains=classement_nom)
        if classement_val:
           queryset = queryset.filter(pub_classement__classement__iexact=classement_val)

        return queryset


    def get_permissions(self):
        """
        Override permissions based on action:
        - list/retrieve: anyone can view publications
        - create/update/delete: director, level 2 assistant, or researcher (their own)
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated & (IsDirector | IsAssistantNiveau2)]  
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        """Custom create to handle related objects"""
        serializer.save()


class PublicationPDFUploadView(APIView):
    parser_classes = (MultiPartParser, FormParser)
    permission_classes = [IsAuthenticated & CanModifyPublications] 
    
    def post(self, request, pk, format=None):
        try:
            publication = Publication.objects.get(pk=pk)
        except Publication.DoesNotExist:
            return Response({"error": "Publication not found"}, status=status.HTTP_404_NOT_FOUND)

    
        self.check_object_permissions(request, publication)

        pub_pdf = request.FILES.get('pub_pdf')
        if not pub_pdf:
           return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

        if not pub_pdf.name.lower().endswith('.pdf') or pub_pdf.content_type != 'application/pdf':
           return Response({"error": "Le fichier doit être un PDF."}, status=status.HTTP_400_BAD_REQUEST)

        publication.pub_pdf = pub_pdf
        publication.save()

        return Response({"message": "Fichier PDF ajouté avec succès"}, status=status.HTTP_200_OK)
   

class ConfJournalViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing conferences and journals.
    """
    queryset = Conf_journal.objects.all()
    serializer_class = ConfJournalSerializer

    def get_queryset(self):
        queryset = Conf_journal.objects.all()
        pub_id = self.request.query_params.get('pub_id')
        if pub_id:
            queryset = queryset.filter(pub_id=pub_id)
        return queryset

    def get_permissions(self):
        """
        Override permissions based on action:
        - list/retrieve: anyone can view conferences/journals
        - create/update/delete: only director or level 2 assistant
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated & (IsDirector | IsAssistantNiveau2)]  # Replace with actual permissions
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
        - create/update/delete: only director or level 2 assistant
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated & (IsDirector | IsAssistantNiveau2)]  # Replace with actual permissions
        return [permission() for permission in permission_classes]

class PubClassementViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing publication rankings.
    """
    queryset = Pub_classement.objects.all()
    serializer_class = PubClassementSerializer

    def get_queryset(self):
        queryset = Pub_classement.objects.all()
        pub_id = self.request.query_params.get('pub_id')
        if pub_id:
            queryset = queryset.filter(pub_id=pub_id)
        return queryset

    def get_permissions(self):
        """
        Override permissions based on action:
        - list/retrieve: anyone can view publication rankings
        - create/update/delete: only director or level 2 assistant
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated & (IsDirector | IsAssistantNiveau2)]  # Replace with actual permissions
        return [permission() for permission in permission_classes]
    

class ExportDatabaseView(APIView):
    permission_classes = [IsAuthenticated & IsDirector]

    def get(self, request):
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            tables = {
                "Publications": Publication.objects.all().values(),
                "Chercheurs": Chercheur.objects.all().values(),
                "Conf_Journal": Conf_journal.objects.all().values(),
                "Classement": Classement.objects.all().values(),
                "Pub_Classement": Pub_classement.objects.all().values(),
            }

            for name, data in tables.items():
                df = pd.DataFrame(list(data))
                df.to_excel(writer, sheet_name=name, index=False)

        output.seek(0)
        response = HttpResponse(
            output,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename=lab_database_export.xlsx'
        return response

