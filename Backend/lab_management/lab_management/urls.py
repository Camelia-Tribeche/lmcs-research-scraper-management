
from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from accounts.api_views import CustomAuthToken

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Include app URLs
    path('', include('accounts.urls')),



    # JWT Authentication
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # Custom Token Authentication
    path('api/token-auth/', CustomAuthToken.as_view(), name='api_token_auth'),
]
