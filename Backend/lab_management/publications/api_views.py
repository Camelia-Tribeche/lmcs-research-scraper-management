from django.core.management import call_command
from rest_framework.decorators import action
from rest_framework.response import Response

@action(detail=False, methods=['post'], permission_classes=[IsAuthenticated & CanSynchronizePublications])
def synchronize(self, request):
    """Endpoint to trigger publication synchronization"""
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
        })
    except Exception as e:
        return Response({
            "message": f"Erreur de synchronisation: {str(e)}",
            "status": "error"
        }, status=400)