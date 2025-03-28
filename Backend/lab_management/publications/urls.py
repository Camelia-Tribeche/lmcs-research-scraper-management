from django.urls import path
from . import views

urlpatterns = [
    path('', views.get_all_publications, name='get_all_publications'),
    path('create/', views.create_publication, name='create_publication'),
    
]
