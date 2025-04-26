import os
import logging
import pandas as pd
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from django.db import transaction
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.views.decorators.csrf import csrf_exempt


# Import your Django models
from accounts.models import Chercheur, Publication, Conf_journal, Classement, Pub_classement

# Import scraping modules - but don't import specific functions yet to avoid execution
# We'll dynamically import them only when the endpoint is called
from accounts.permissions import CanSynchronizePublications
from publications.scraping.update_workflow import UpdateWorkflow
from publications.authentication import CeleryOrJWTAuthentication
from celery.result import AsyncResult
from rest_framework.decorators import api_view
from rest_framework.response import Response

logger = logging.getLogger(__name__)


class PublicationSyncView(APIView): 
    @csrf_exempt
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    authentication_classes = [CeleryOrJWTAuthentication]
    permission_classes = [CanSynchronizePublications]

    def post(self, request):
        """
        Comprehensive publication synchronization workflow:
        1. Retrieve researchers from database
        2. Scrape from Google Scholar
        3. Scrape from DBLP
        4. Merge data
        5. Update classification
        6. Update H-index
        7. Synchronize with database
        
        Optional parameters:
        - auto_update: Boolean (default: True) - If True, runs the complete workflow automatically
        - run_google_scholar: Boolean (default: True) - Only used if auto_update is False
        - run_dblp: Boolean (default: True) - Only used if auto_update is False
        - run_classification: Boolean (default: True) - Only used if auto_update is False
        - run_h_index: Boolean (default: True) - Only used if auto_update is False
        - sync_database: Boolean (default: True) - Only used if auto_update is False
        """
        try:
            # Check if auto_update is enabled (default: True)
            auto_update = request.data.get('auto_update', True)
            
            if auto_update:
                logger.info("[START] Automatic publication synchronization workflow.")
                
                # Create and run the update workflow
                workflow = UpdateWorkflow()
                result = workflow.run_workflow()
                
                if result['status'] == 'success':
                    return Response({
                        'status': 'success',
                        'message': 'Mise à jour automatique des publications terminée avec succès',
                        'files': result['files']
                    }, status=status.HTTP_200_OK)
            
            else:
                # Use the original manual workflow with parameters
                # Check request parameters to control execution
                run_google_scholar = request.data.get('run_google_scholar', True)
                run_dblp = request.data.get('run_dblp', True)
                run_classification = request.data.get('run_classification', True)
                run_h_index = request.data.get('run_h_index', True)
                sync_database = request.data.get('sync_database', True)
                
                logger.info("[START] Manual publication synchronization workflow.")
                
                # Create media directory if it doesn't exist
                os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
                
                # Lazy import scraping modules to prevent execution on server start
                if run_google_scholar or run_dblp or run_classification or run_h_index:
                    # Only import the modules when needed
                    from publications.scraping import scrapingGS, scrapingDBLP, merging, hindex, classement
                
                gs_file = None
                dblp_file = None
                merged_file = os.path.join(settings.MEDIA_ROOT, 'publications_fusionnées.xlsx')
                
                # 1. Scrape Publications from Google Scholar (if enabled)
                if run_google_scholar:
                    logger.info("[STEP 1] Scraping Google Scholar data...")
                    try:
                        # Dynamically find and call the appropriate function
                        if hasattr(scrapingGS, 'scrape'):
                            gs_file = scrapingGS.scrape()
                        elif hasattr(scrapingGS, 'scrape_gs'):
                            gs_file = scrapingGS.scrape_gs()
                        elif hasattr(scrapingGS, 'main'):
                            gs_file = scrapingGS.main()
                        else:
                            # Fallback to dynamically loading and executing the module
                            import importlib.util
                            spec = importlib.util.spec_from_file_location("scrapingGS", 
                                 os.path.join(settings.BASE_DIR, "publications", "scraping", "scrapingGS.py"))
                            gs_module = importlib.util.module_from_spec(spec)
                            spec.loader.exec_module(gs_module)
                            gs_file = os.path.join(settings.MEDIA_ROOT, 'scholar_data.xlsx')
                        
                        logger.info(f"[STEP 1] Google Scholar scraping complete: {gs_file}")
                    except Exception as e:
                        logger.error(f"[ERROR] Google Scholar scraping failed: {str(e)}")
                        return Response({
                            'status': 'error',
                            'message': f'Google Scholar scraping error: {str(e)}'
                        }, status=status.HTTP_400_BAD_REQUEST)
                else:
                    logger.info("[STEP 1] Google Scholar scraping skipped as requested.")
                    # Use existing file if available
                    gs_file = os.path.join(settings.MEDIA_ROOT, 'scholar_data.xlsx')
                    if not os.path.exists(gs_file):
                        logger.warning(f"Google Scholar data file not found at {gs_file}")
                
                # 2. Scrape Publications from DBLP (if enabled)
                if run_dblp:
                    logger.info("[STEP 2] Scraping DBLP data...")
                    try:
                        if hasattr(scrapingDBLP, 'scrape'):
                            dblp_file = scrapingDBLP.scrape()
                        elif hasattr(scrapingDBLP, 'scrape_dblp'):
                            dblp_file = scrapingDBLP.scrape_dblp()
                        elif hasattr(scrapingDBLP, 'main'):
                            dblp_file = scrapingDBLP.main()
                        else:
                            import importlib.util
                            spec = importlib.util.spec_from_file_location("scrapingDBLP", 
                                 os.path.join(settings.BASE_DIR, "publications", "scraping", "scrapingDBLP.py"))
                            dblp_module = importlib.util.module_from_spec(spec)
                            spec.loader.exec_module(dblp_module)
                            dblp_file = os.path.join(settings.MEDIA_ROOT, 'dblp_data.xlsx')
                        
                        logger.info(f"[STEP 2] DBLP scraping complete: {dblp_file}")
                    except Exception as e:
                        logger.error(f"[ERROR] DBLP scraping failed: {str(e)}")
                        return Response({
                            'status': 'error',
                            'message': f'DBLP scraping error: {str(e)}'
                        }, status=status.HTTP_400_BAD_REQUEST)
                else:
                    logger.info("[STEP 2] DBLP scraping skipped as requested.")
                    # Use existing file if available
                    dblp_file = os.path.join(settings.MEDIA_ROOT, 'dblp_data.xlsx')
                    if not os.path.exists(dblp_file):
                        logger.warning(f"DBLP data file not found at {dblp_file}")

                # Check if both files exist before merging
                if gs_file and os.path.exists(gs_file) and dblp_file and os.path.exists(dblp_file):
                    # 3. Merge Data
                    with transaction.atomic():
                        logger.info("[STEP 3] Merging researchers...")
                        try:
                            if hasattr(merging, 'fusionner_chercheurs'):
                                merging.fusionner_chercheurs(gs_file, dblp_file, merged_file)
                                logger.info("[STEP 3] Researchers merged successfully.")
                            else:
                                logger.error("fusionner_chercheurs function not found in merging module")
                                raise ImportError("Missing required merging functions")
                            
                            logger.info("[STEP 4] Merging publications...")
                            if hasattr(merging, 'fusionner_publications'):
                                merging.fusionner_publications(gs_file, dblp_file, merged_file)
                                logger.info("[STEP 4] Publications merged successfully.")
                            else:
                                logger.error("fusionner_publications function not found in merging module")
                                raise ImportError("Missing required merging functions")
                            
                            logger.info("[STEP 5] Merging conference/journal information...")
                            if hasattr(merging, 'fusionner_conf_journal'):
                                merging.fusionner_conf_journal(gs_file, dblp_file, merged_file)
                                logger.info("[STEP 5] Conference/journal info merged successfully.")
                            else:
                                logger.error("fusionner_conf_journal function not found in merging module")
                                raise ImportError("Missing required merging functions")
                            
                            logger.info("[STEP 6] Merging publication classifications...")
                            if hasattr(merging, 'fusionner_pub_classement'):
                                merging.fusionner_pub_classement(gs_file, dblp_file, merged_file)
                                logger.info("[STEP 6] Publication classifications merged successfully.")
                            else:
                                logger.error("fusionner_pub_classement function not found in merging module")
                                raise ImportError("Missing required merging functions")
                        except Exception as e:
                            logger.error(f"[ERROR] Data merging failed: {str(e)}")
                            return Response({
                                'status': 'error',
                                'message': f'Data merging error: {str(e)}'
                            }, status=status.HTTP_400_BAD_REQUEST)
                else:
                    if not os.path.exists(merged_file):
                        logger.error("Cannot proceed: Source data files or merged file not found")
                        return Response({
                            'status': 'error',
                            'message': 'Source data files not found. Enable scraping options or ensure files exist.'
                        }, status=status.HTTP_400_BAD_REQUEST)
                    else:
                        logger.warning("Using existing merged file without re-merging.")

                # Check if merged file exists before proceeding
                if not os.path.exists(merged_file):
                    logger.error("Merged file not found, cannot proceed with classification and database updates")
                    return Response({
                        'status': 'error',
                        'message': 'Merged file not found. Please check previous steps.'
                    }, status=status.HTTP_400_BAD_REQUEST)

                # 4. Update Classifications (if enabled)
                if run_classification:
                    logger.info("[STEP 7] Updating classifications...")
                    try:
                        self.update_classifications(merged_file)
                        logger.info("[STEP 7] Classification update complete.")
                    except Exception as e:
                        logger.error(f"[ERROR] Classification update failed: {str(e)}")
                        return Response({
                            'status': 'error',
                            'message': f'Classification update error: {str(e)}'
                        }, status=status.HTTP_400_BAD_REQUEST)
                else:
                    logger.info("[STEP 7] Classification update skipped as requested.")
                
                # 5. Update H-index (if enabled)
                if run_h_index:
                    logger.info("[STEP 8] Updating H-index...")
                    try:
                        self.update_h_index(merged_file)
                        logger.info("[STEP 8] H-index update complete.")
                    except Exception as e:
                        logger.error(f"[ERROR] H-index update failed: {str(e)}")
                        return Response({
                            'status': 'error',
                            'message': f'H-index update error: {str(e)}'
                        }, status=status.HTTP_400_BAD_REQUEST)
                else:
                    logger.info("[STEP 8] H-index update skipped as requested.")
                
                # 6. Synchronize with Database (if enabled)///////////////////////////////////////////////////////////////////////////////////////
                if sync_database:
                    logger.info("[STEP 9] Synchronizing with database...")
                    try:
                        self.sync_with_database(merged_file)
                        logger.info("[STEP 9] Database synchronization complete.")
                    except Exception as e:
                        logger.error(f"[ERROR] Database synchronization failed: {str(e)}")
                        return Response({
                            'status': 'error',
                            'message': f'Database synchronization error: {str(e)}'
                        }, status=status.HTTP_400_BAD_REQUEST)
                else:
                    logger.info("[STEP 9] Database synchronization skipped as requested.")
                
                logger.info("[SUCCESS] Publication synchronization completed successfully.")
                return Response({
                    'status': 'success',
                    'message': 'Complete publication synchronization completed',
                    'merged_file': merged_file,
                    'steps_executed': {
                        'google_scholar': run_google_scholar,
                        'dblp': run_dblp,
                        'classification': run_classification,
                        'h_index': run_h_index,
                        'database_sync': sync_database
                    }
                }, status=status.HTTP_200_OK)

        except Exception as e:
            logger.error(f"[ERROR] Synchronization failed: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            return Response({
                'status': 'error',
                'message': f'Erreur de synchronisation: {str(e)}'
            }, status=status.HTTP_400_BAD_REQUEST)

    def update_classifications(self, merged_file):
        """
        Update publication classifications from Scimago and CORE
        """
        # Lazy import to prevent execution at server start time
        from publications.scraping import classement
        
        df_conf_journal = pd.read_excel(merged_file, sheet_name='conf_journal')

        for _, row in df_conf_journal.iterrows():
            pub_id = row['pub_id']
            nom = row['nom']
            pub_type = row['type'].lower()

            try:
                logger.info(f"[CLASSIFICATION] Processing {nom} ({pub_type})...")
                
                if pub_type == 'journal':
                    if hasattr(classement, 'get_scimago_data'):
                        classification_data = classement.get_scimago_data(nom, pub_id)
                    else:
                        logger.warning("get_scimago_data function not found, skipping classification")
                        continue
                elif pub_type == 'conference':
                    if hasattr(classement, 'get_core_data'):
                        classification_data = classement.get_core_data(nom, pub_id)
                    else:
                        logger.warning("get_core_data function not found, skipping classification")
                        continue
                else:
                    continue

                if classification_data:
                    Pub_classement.objects.update_or_create(
                        pub_id_id=pub_id,  # Changed to match your model field
                        defaults={
                            'class_id_id': classification_data[0],  # Changed to match your model field
                            'classement': classification_data[1],
                            'lien_classement': classification_data[2]
                        }
                    )
                    logger.info(f"[CLASSIFICATION] Updated: {nom} -> {classification_data}")
            except Exception as e:
                logger.error(f"[CLASSIFICATION ERROR] {nom}: {str(e)}")

    def update_h_index(self, merged_file):
        """
        Update H-index for researchers
        """
        # Lazy import to prevent execution at server start time
        from publications.scraping import hindex
        
        df_chercheur = pd.read_excel(merged_file, sheet_name='chercheur')

        for _, row in df_chercheur.iterrows():
            nom_complet = row['nom_complet']
            
            try:
                logger.info(f"[H-INDEX] Processing researcher: {nom_complet}")
                if hasattr(hindex, 'get_h_index'):
                    h_index = hindex.get_h_index(nom_complet)
                    Chercheur.objects.filter(nom_complet=nom_complet).update(hindex=h_index)
                    logger.info(f"[H-INDEX] Updated: {nom_complet} -> {h_index}")
                else:
                    logger.warning("get_h_index function not found, skipping h-index update")
            except Exception as e:
                logger.error(f"[H-INDEX ERROR] {nom_complet}: {str(e)}")

    def sync_with_database(self, merged_file):
        """
        Synchronize merged Excel data with Django database
        """
        # 1. Synchronize Researchers
        logger.info("[DB SYNC] Synchronizing researchers...")
        df_chercheur = pd.read_excel(merged_file, sheet_name='chercheur')
        for _, row in df_chercheur.iterrows():
            try:
                Chercheur.objects.update_or_create(
                    chercheur_id=row['chercheur_id'],
                    defaults={
                        'nom_complet': row['nom_complet'],
                        'mail': row.get('mail', ''),
                        'tel': row.get('tel', ''),
                        'etablissement_origine': row.get('etablissement_origine', ''),
                        'hindex': row.get('hindex', '0')  # Changed to string to match your model
                    }
                )
            except Exception as e:
                logger.error(f"Error syncing researcher {row.get('nom_complet', 'unknown')}: {str(e)}")

        # 2. Synchronize Publications
        logger.info("[DB SYNC] Synchronizing publications...")
        df_publication = pd.read_excel(merged_file, sheet_name='publication')
        for _, row in df_publication.iterrows():
            try:
                Publication.objects.update_or_create(
                    publication_id=row['publication_id'],
                    defaults={
                        'chercheur_id_id': row['chercheur_id'],  # Changed to match your model field
                        'titre_publication': row['titre_publication'],
                        'annee': row.get('annee', ''),
                        'co_auteurs': row.get('co_auteurs', ''),
                        'nombre_citations': row.get('nombre_citations', '0'),
                        'editeur': row.get('editeur', ''),
                        'nombre_pages': row['nombre_pages'],
                        'volume': row['volume'],
                        'lien': row['lien'],
                    }
                )
            except Exception as e:
                logger.error(f"Error syncing publication {row.get('titre_publication', 'unknown')}: {str(e)}")
        
        # 3. Synchronize Conferences/Journals
        logger.info("[DB SYNC] Synchronizing conferences/journals...")
        df_conf_journal = pd.read_excel(merged_file, sheet_name='conf_journal')
        for _, row in df_conf_journal.iterrows():
            try:
                if 'id' in row:
                    conf_id = row['id']
                else:
                    # Generate an ID if none exists
                    import uuid
                    conf_id = str(uuid.uuid4())
                
                Conf_journal.objects.update_or_create(
                    id=conf_id,
                    defaults={
                        'pub_id_id': row['pub_id'],  # Changed to match your model field
                        'nom': row['nom'],
                        'type': row['type'],
                        'thematique': row.get('thematique', ''),
                        'scope': row.get('scope', ''),
                        'periode': row.get('periode', '')
                    }
                )
            except Exception as e:
                logger.error(f"Error syncing conference/journal {row.get('nom', 'unknown')}: {str(e)}")
        
        logger.info("[DB SYNC] Database synchronization complete.")
@api_view(['GET'])
def get_task_status(request, task_id):
    result = AsyncResult(task_id)
    return Response({
        'task_id': task_id,
        'status': result.status,
        'result': result.result if result.ready() else None,
    })
