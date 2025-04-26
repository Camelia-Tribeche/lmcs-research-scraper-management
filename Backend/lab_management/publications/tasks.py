from celery import shared_task
import requests
import logging

logger = logging.getLogger(__name__)

@shared_task
def trigger_publication_sync():
    try:
        logger.info("[AUTO SYNC] Triggering PublicationSyncView...")
        response = requests.post(
            'http://localhost:8000/api/publications/synchronize/',  # make sure this matches your real URL
            json={'auto_update': True},
            headers={
                'X-Celery-Task': 'true'  # <-- Tell Django this is Celery calling
            },
            timeout=300
            
        )
        logger.info(f"[AUTO SYNC] Sync triggered. Status: {response.status_code}, Response: {response.json()}")
    except Exception as e:
        logger.error(f"[AUTO SYNC ERROR] Failed to trigger sync: {str(e)}")