from celery import shared_task
from django.utils import timezone
import requests
import logging
import pytz
logger = logging.getLogger(__name__)

@shared_task
def trigger_publication_sync():
    local_tz = pytz.timezone('Africa/Algiers')
    now = timezone.now().astimezone(local_tz)

    # --- Settings ---
    target_month = 1  # January
    target_day = 1    # 1st
    target_hour = 00   # 11 AM
    target_minute = 00
    allowed_minute_diff = 60  # allow up to 5 minutes late

    # --- Checking ---
    if now.month == target_month and now.day == target_day:
        if now.hour == target_hour:
            if abs(now.minute - target_minute) <= allowed_minute_diff:
                try:
                    logger.info("[AUTO SYNC] Triggering PublicationSyncView...")
                    response = requests.post(
                        'http://localhost:8000/api/publications/synchronize/',
                        json={'auto_update': True},
                        headers={'X-Celery-Task': 'true'},
                        timeout=18000
                    )
                    logger.info(f"[AUTO SYNC] Sync triggered. Status: {response.status_code}, Response: {response.json()}")
                except Exception as e:
                    logger.error(f"[AUTO SYNC ERROR] Failed to trigger sync: {str(e)}")
            else:
                logger.info(f"[AUTO SYNC] Skipped: too late (minute={now.minute})")
        else:
            logger.info(f"[AUTO SYNC] Skipped: wrong hour (hour={now.hour})")
    else:
        logger.info(f"[AUTO SYNC] Skipped: wrong day or month (day={now.day}, month={now.month})")
