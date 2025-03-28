
from django.contrib import admin
from django.urls import path, include
from accounts.api_views import CustomAuthToken

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Include app URLs
    path('', include('accounts.urls')),
    
    # Custom Token Authentication
    path('api/token-auth/', CustomAuthToken.as_view(), name='api_token_auth'),
    
]