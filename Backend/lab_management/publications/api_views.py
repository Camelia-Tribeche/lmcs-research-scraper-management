from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import TokenAuthentication
from django.core.management import call_command
from django.core.exceptions import PermissionDenied

from accounts.permissions import CanSynchronizePublications

class PublicationSyncView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated, CanSynchronizePublications]

    def post(self, request):
        """
        Endpoint to trigger publication synchronization
        
        Allows synchronization for a specific researcher or globally
        """
        chercheur_id = request.data.get('chercheur_id')
        
        try:
            # Use Django management command
            if chercheur_id:
                call_command('synchronize_publications', chercheur_id=chercheur_id)
                message = f"Synchronisation des publications démarrée pour le chercheur {chercheur_id}."
            else:
                call_command('synchronize_publications')
                message = "Synchronisation globale des publications démarrée."
            
            return Response({
                "message": message, 
                "status": "started"
            }, status=status.HTTP_200_OK)
        
        except PermissionDenied:
            return Response({
                "message": "Vous n'avez pas la permission de synchroniser les publications.",
                "status": "error"
            }, status=status.HTTP_403_FORBIDDEN)
        
        except Exception as e:
            return Response({
                "message": f"Erreur de synchronisation: {str(e)}",
                "status": "error"
            }, status=status.HTTP_400_BAD_REQUEST)