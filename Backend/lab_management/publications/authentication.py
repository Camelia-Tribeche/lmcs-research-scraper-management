from rest_framework.authentication import BaseAuthentication
from rest_framework_simplejwt.authentication import JWTAuthentication

class CeleryOrJWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        if request.headers.get('X-Celery-Task') == 'true':
            return (None, None)  # bypass JWT auth
        return JWTAuthentication().authenticate(request)
