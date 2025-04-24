from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import api_views
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import settings
from publications.api_views import PublicationSyncView  # Import the updated sync view
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import settings
from .views import statistics_labo
from .views import chercheur_statistics
from django.conf import settings
from django.conf.urls.static import static
from .api_views import PublicationPDFUploadView

from .views import (create_task, update_task_status, 
                   list_tasks,assistant_recent_completed_tasks)

# Set up API router
router = DefaultRouter()
router.register(r'users', api_views.UtilisateurViewSet)
router.register(r'chercheurs', api_views.ChercheurViewSet)
router.register(r'publications', api_views.PublicationViewSet)
router.register(r'conf-journals', api_views.ConfJournalViewSet)
router.register(r'classements', api_views.ClassementViewSet)
router.register(r'pubclassement', api_views.PubClassementViewSet) #Add this line

urlpatterns = [
    # 🔑 Authentication (Using JWT)
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),  # ✅ Login (Returns JWT tokens)
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),  # ✅ Refresh token
    

    # 👥 User Management
    path('api/users/', api_views.UserListView.as_view(), name='user_list'),  # List users
    path('api/users/create/', api_views.UserCreateView.as_view(), name='user_create'),  # Create user
    path('api/users/<int:pk>/', api_views.UserDetailView.as_view(), name='user_detail'),  # View user
    path('api/users/<int:pk>/edit/', api_views.UserUpdateView.as_view(), name='user_update'),  # Edit user
    path('api/users/<int:pk>/delete/', api_views.UserDeleteView.as_view(), name='user_delete'),  # Delete user

    # 🔬 Researcher Management
    path('api/chercheurs/', api_views.ChercheurListView.as_view(), name='chercheur_list'),
    path('api/chercheurs/create/', api_views.ChercheurCreateView.as_view(), name='chercheur_create'),
    path('api/chercheurs/<str:chercheur_id>/', api_views.ChercheurDetailView.as_view(), name='chercheur_detail'),
    path('api/chercheurs/<str:chercheur_id>/edit/', api_views.ChercheurUpdateView.as_view(), name='chercheur_update'),
    path('api/chercheurs/<str:chercheur_id>/delete/', api_views.ChercheurDeleteView.as_view(), name='chercheur_delete'),
    
    # 🔄 Publication Synchronization
    path('api/publications/synchronize/', PublicationSyncView.as_view(), name='synchronize_publications'),
    # task functionalities
    path('api/tasks/create/', create_task, name='create_task'),
    path('api/tasks/update-status/', update_task_status, name='update_task_status'),
    path('api/tasks/list/', list_tasks, name='list_tasks'),
     path('api/recent_completed_tasks/',assistant_recent_completed_tasks, name='assistant_recent_completed_tasks'),
    #statistiques
    path('statistiques/', statistics_labo, name='statistiques'),
    path("chercheur/statistiques/", chercheur_statistics, name="chercheur-statistiques"),
    
    # uploading a pub_pdf 
    path('api/publications/<str:pk>/upload-pdf/', PublicationPDFUploadView.as_view(), name='publication_upload_pdf'),

    # 🛠 API Endpoints
    path('api/', include(router.urls)),  # DRF ViewSets (Users, Researchers, Publications, etc.)

]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

REST_FRAMEWORK = {
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'DEFAULT_AUTHENTICATION_CLASSES',
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],

}