from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import api_views  # Assurez-vous que ceci pointe vers votre fichier de vues API (peut-être 'views' si c'est le même fichier)
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import settings
from publications.api_views import PublicationSyncView , get_task_status  # Import the updated sync view
from django_filters.rest_framework import DjangoFilterBackend
from .views import statistics_labo
from .views import chercheur_statistics
from django.conf import settings
from django.conf.urls.static import static
from .api_views import PublicationPDFUploadView

from .views import statistics_labo, chercheur_statistics, create_task, update_task_status,get_most_cited_researcher, list_tasks,delete_task,update_profile_photo, delete_profile_photo,modifier_task
from . import views # Importez explicitement votre fichier de vues principal

# Set up API router 
router = DefaultRouter()
router.register(r'users', api_views.UtilisateurViewSet) # Assurez-vous que UtilisateurViewSet est dans api_views ou changez l'import
router.register(r'chercheurs', api_views.ChercheurViewSet) # Assurez-vous que ChercheurViewSet est dans api_views ou changez l'import
router.register(r'publications', api_views.PublicationViewSet) # Assurez-vous que PublicationViewSet est dans api_views ou changez l'import
router.register(r'conf-journals', api_views.ConfJournalViewSet) # Assurez-vous que ConfJournalViewSet est dans api_views ou changez l'import
router.register(r'classements', api_views.ClassementViewSet) # Assurez-vous que ClassementViewSet est dans api_views ou changez l'import
router.register(r'pubclassement', api_views.PubClassementViewSet) #Add this line

urlpatterns = [
    path('contact-us/', views.contact_us_view, name='contact_us'),

    # 🔑 Authentication (Using JWT)
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),  #  Login
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),  #  Refresh token


    # 👥 User Management (Existing API endpoints - conservez-les)
    path('api/users/', api_views.UserListView.as_view(), name='user_list'),  # List users
    path('api/users/create/', api_views.UserCreateView.as_view(), name='user_create'),  # Create user
    path('api/users/<int:pk>/', api_views.UserDetailView.as_view(), name='user_detail'),  # View user
    path('api/users/<int:pk>/edit/', api_views.UserUpdateView.as_view(), name='user_update'),  # Edit user
    path('api/users/<int:pk>/delete/', api_views.UserDeleteView.as_view(), name='user_delete'),  # Delete user

    # 🔬 Researcher Management (Existing API endpoints - conservez-les)
    path('api/chercheurs/', api_views.ChercheurListView.as_view(), name='chercheur_list'),
    path('api/chercheurs/create/', api_views.ChercheurCreateView.as_view(), name='chercheur_create'),
    path('api/chercheurs/<str:chercheur_id>/', api_views.ChercheurDetailView.as_view(), name='chercheur_detail'),
    path('api/chercheurs/<str:chercheur_id>/edit/', api_views.ChercheurUpdateView.as_view(), name='chercheur_update'),
    path('api/chercheurs/<str:chercheur_id>/delete/', api_views.ChercheurDeleteView.as_view(), name='chercheur_delete'),

    # 🔄 Publication Synchronization (Conservez)
    path('api/publications/synchronize/', PublicationSyncView.as_view(), name='synchronize_publications'),
    # task functionalities (Conservez)
    path('api/tasks/create/', create_task, name='create_task'),
    path('api/tasks/update-status/', update_task_status, name='update_task_status'),
    path('api/tasks/list/', list_tasks, name='list_tasks'),
    path('api/tasks/delete/', delete_task, name='delete_task'),#delete task 
    path('api/tasks/modifier/', modifier_task, name='modifier_task'),# edit taskkk 
     path('api/tasks/historique/', views.history_tasks, name='history_tasks'), # task histirique pour directeur 

    # statistiques (Conservez)
    path('statistiques/', statistics_labo, name='statistiques'),
    path("chercheur/statistiques/", chercheur_statistics, name="chercheur-statistiques"),
    path('assistant/statistics/', views.assistant_statistics, name='assistant_statistics'),
    path("statistiques/plusieurs_critères",views.statistics_labo_plusieurs_critères, name="statistics_labo_plusieurs_critères"),
    
    # uploading a pub_pdf 
    path('api/publications/<str:pk>/upload-pdf/', PublicationPDFUploadView.as_view(), name='publication_upload_pdf'),

    # 🛠 API Endpoints
    path('api/', include(router.urls)),  # DRF ViewSets (Users, Researchers, Publications, etc.)
    # gestion des photos 
    path('api/photo/', update_profile_photo, name='update_profile_photo'),  # POST ou PUT
    path('api/photo/delete/', delete_profile_photo, name='delete_profile_photo'),  # DELETE
    path('most-cited-researcher/', get_most_cited_researcher, name='get_most_cited_researcher'),

    # checking on the status of the auto sync
    path('sync/status/<str:task_id>/', get_task_status), 

    # The export of teh data base url 
    path('export-database/', api_views.ExportDatabaseView.as_view(), name='export-database'),

    
   

    

]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

REST_FRAMEWORK = {
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'DEFAULT_AUTHENTICATION_CLASSES',
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
}