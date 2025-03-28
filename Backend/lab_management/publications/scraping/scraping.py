import os
import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from django.db import transaction

# Import your Django models
from .models import Chercheur, Publication, ConferenceJournal, PublicationClassement

# Import scraping and processing scripts
from .scraping.scraping_gs import scrape as scrape_gs
from .scraping.scraping_dblp import scrape as scrape_dblp
from .scraping.merging import fusionner_chercheurs, fusionner_publications, fusionner_conf_journal, fusionner_pub_classement
from .scraping.hindex import get_h_index
from .scraping.classement import get_scimago_data, get_core_data

logger = logging.getLogger(__name__)

class PublicationSyncView(APIView):
    def post(self, request):
        """
        Comprehensive publication synchronization workflow
        1. Scrape from Google Scholar
        2. Scrape from DBLP
        3. Merge data
        4. Update classification
        5. Update H-index
        6. Synchronize with database
        """
        try:
            # 1. Scrape Publications
            gs_file = scrape_gs()
            dblp_file = scrape_dblp()

            # Define output file paths
            merged_file = os.path.join(settings.MEDIA_ROOT, 'publications_fusionnées.xlsx')

            # 2. Merge Data
            with transaction.atomic():
                # Merge chercheurs (researchers)
                fusionner_chercheurs(gs_file, dblp_file, merged_file)
                
                # Merge publications
                fusionner_publications(gs_file, dblp_file, merged_file)
                
                # Merge conference/journal information
                fusionner_conf_journal(gs_file, dblp_file, merged_file)
                
                # Merge publication classifications
                fusionner_pub_classement(gs_file, dblp_file, merged_file)

            # 3. Update Classifications
            self.update_classifications(merged_file)

            # 4. Update H-index
            self.update_h_index(merged_file)

            # 5. Synchronize with Database
            self.sync_with_database(merged_file)

            return Response({
                'status': 'success',
                'message': 'Complete publication synchronization completed',
                'merged_file': merged_file
            }, status=status.HTTP_200_OK)

        except Exception as e:
            logger.error(f"Synchronization error: {str(e)}")
            return Response({
                'status': 'error',
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

    def update_classifications(self, merged_file):
        """
        Update publication classifications from Scimago and CORE
        """
        # Read the merged Excel file
        import pandas as pd
        df_conf_journal = pd.read_excel(merged_file, sheet_name='conf_journal')

        for _, row in df_conf_journal.iterrows():
            pub_id = row['pub_id']
            nom = row['nom']
            pub_type = row['type'].lower()

            try:
                # Determine classification based on publication type
                if pub_type == 'journal':
                    classification_data = get_scimago_data(nom, pub_id)
                elif pub_type == 'conference':
                    classification_data = get_core_data(nom, pub_id)
                else:
                    continue

                if classification_data:
                    # Update or create classification in database
                    PublicationClassement.objects.update_or_create(
                        pub_id=pub_id,
                        defaults={
                            'class_id': classification_data[0],
                            'classement': classification_data[1],
                            'lien_classement': classification_data[2]
                        }
                    )
            except Exception as e:
                logger.error(f"Classification error for {nom}: {str(e)}")

    def update_h_index(self, merged_file):
        """
        Update H-index for researchers
        """
        import pandas as pd
        df_chercheur = pd.read_excel(merged_file, sheet_name='chercheur')

        for _, row in df_chercheur.iterrows():
            nom_complet = row['nom_complet']
            
            try:
                h_index = get_h_index(nom_complet)
                
                # Update H-index in database
                Chercheur.objects.filter(nom_complet=nom_complet).update(
                    hindex=h_index
                )
            except Exception as e:
                logger.error(f"H-index update error for {nom_complet}: {str(e)}")

    def sync_with_database(self, merged_file):
        """
        Synchronize merged Excel data with Django database
        """
        import pandas as pd

        # 1. Synchronize Researchers
        df_chercheur = pd.read_excel(merged_file, sheet_name='chercheur')
        for _, row in df_chercheur.iterrows():
            Chercheur.objects.update_or_create(
                chercheur_id=row['chercheur_id'],
                defaults={
                    'nom_complet': row['nom_complet'],
                    'mail': row.get('mail', ''),
                    'tel': row.get('tel', ''),
                    'etablissement_origine': row.get('etablissement_origine', ''),
                    'hindex': row.get('hindex', 0)
                }
            )

        # 2. Synchronize Publications
        df_publication = pd.read_excel(merged_file, sheet_name='publication')
        for _, row in df_publication.iterrows():
            Publication.objects.update_or_create(
                publication_id=row['publication_id'],
                defaults={
                    'chercheur': Chercheur.objects.get(chercheur_id=row['chercheur_id']),
                    'titre_publication': row['titre_publication'],
                    'annee': row.get('annee', None),
                    'co_auteurs': row.get('co_auteurs', ''),
                    'nombre_citations': row.get('nombre_citations', 0),
                    'editeur': row.get('editeur', '')
                }
            )

        # 3. Synchronize Conference/Journal
        df_conf_journal = pd.read_excel(merged_file, sheet_name='conf_journal')
        for _, row in df_conf_journal.iterrows():
            ConferenceJournal.objects.update_or_create(
                pub_id=row['pub_id'],
                defaults={
                    'nom': row['nom'],
                    'type': row['type'],
                    'thematique': row.get('thematique', ''),
                    'scope': row.get('scope', ''),
                    'periode': row.get('periode', '')
                }
            )

class PublicationDataView(APIView):
    def get(self, request):
        """
        Retrieve synchronized publication data
        """
        try:
            # Example of retrieving synchronized data
            publications = Publication.objects.select_related('chercheur').all()
            
            # Serialize and return data
            return Response({
                'publications_count': publications.count(),
                # Add more details as needed
            }, status=status.HTTP_200_OK)
        
        except Exception as e:
            logger.error(f"Data retrieval error: {str(e)}")
            return Response({
                'status': 'error',
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)