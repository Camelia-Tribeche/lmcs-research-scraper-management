import os
import logging
import pandas as pd
import uuid
from django.conf import settings
from django.db import transaction
from accounts.models import Chercheur, Publication, Conf_journal, Classement, Pub_classement

logger = logging.getLogger(__name__)
# Helper functions for conditional updates

logger = logging.getLogger(__name__)

def should_update_field(current_value, new_value):
    if new_value != "non_disponible":
        return True
    if (current_value is None) or (current_value == ''):
        return True
    return False

def update_publication(record, new_data):
    update_required = False
    for field, new_value in new_data.items():
        if should_update_field(getattr(record, field), new_value):
            setattr(record, field, new_value)
            update_required = True
    if update_required:
        record.save()
    return update_required


class UpdateWorkflow:
    """
    Classe qui gère le workflow de mise à jour automatique des données de chercheurs.
    Cette classe implémente la séquence suivante:
    1. Récupération des chercheurs depuis la base de données
    2. Exécution de scrapingGS.py
    3. Exécution de scrapingDBLP.py
    4. Exécution de merging.py
    5. Exécution de classement.py
    6. Exécution de hindex.py
    7. Mise à jour de la base de données
    """
    
    def __init__(self):
        """Initialise le workflow de mise à jour."""
        self.media_root = settings.MEDIA_ROOT
        os.makedirs(self.media_root, exist_ok=True)
        
        # Définir les chemins des fichiers
        self.gs_file = os.path.join(self.media_root, 'ScrapingGS.xlsx')
        self.dblp_file = os.path.join(self.media_root, 'publications_DBLP.xlsx')
        self.merged_file = os.path.join(self.media_root, 'publications_fusionnées.xlsx')
        self.classified_file = os.path.join(self.media_root, 'publications_fusionnées_updated.xlsx')
        
    def get_researchers_from_db(self):
        """Récupère la liste des chercheurs depuis la base de données."""
        logger.info("[STEP 0] Récupération des chercheurs depuis la base de données...")
        
        # Récupérer tous les chercheurs de la base de données
        chercheurs = Chercheur.objects.all()
        
        # Extraire les noms complets des chercheurs
        researcher_names = [chercheur.nom_complet for chercheur in chercheurs]
        
        if not researcher_names:
            logger.warning("Aucun chercheur trouvé dans la base de données!")
            return []
        
        logger.info(f"[STEP 0] {len(researcher_names)} chercheurs récupérés: {', '.join(researcher_names)}")
        return researcher_names
    
    def run_scraping_gs(self, researcher_names):
        """Exécute le script de scraping Google Scholar avec la liste des chercheurs."""
        logger.info("[STEP 1] Exécution du scraping Google Scholar...")
        
        try:
            # Import dynamique pour éviter l'exécution au démarrage
            from publications.scraping import scrapingGS
            from scholarly import scholarly, ProxyGenerator
            
            # Remplacer directement la liste des chercheurs dans le script
            scrapingGS.author_names = researcher_names
            
            # Exécuter le script
            # Réinitialiser les variables globales pour éviter les problèmes
            scrapingGS.chercheur_counter = 1
            scrapingGS.dfs = {}
            for table_name, columns in scrapingGS.tables.items():
                scrapingGS.dfs[table_name] = scrapingGS.load_or_create_table(table_name, columns)
            
            # Exécuter le script principal
            for author_name in researcher_names:
                # Vérification si le chercheur existe déjà
                if not scrapingGS.dfs['chercheur'].empty and (scrapingGS.dfs['chercheur']['nom_complet'] == author_name).any():
                    # On laisse chercheur_id tel qu'il est dans la base
                    chercheur_record = scrapingGS.dfs['chercheur'].loc[scrapingGS.dfs['chercheur']['nom_complet'] == author_name]
                    chercheur_id = chercheur_record['chercheur_id'].iloc[0]
                    logger.info(f"Chercheur déjà présent: {author_name}, ID: {chercheur_id}")
                else:
                    try:
                        # Recherche de l'auteur
                        search_query = scholarly.search_author(author_name)
                        try:
                            author = next(search_query)
                        except StopIteration:
                            logger.warning(f"Auteur non trouvé: {author_name}")
                            continue

                        logger.info(f"Extraction des données pour: {author['name']}")
                        
                        # Obtenir les détails complets de l'auteur
                        author = scholarly.fill(author)
                        hindex = author.get('hindex', 'non_disponible') or 'non_disponible'
                        
                        # Générer un chercheur_id auto-incrémenté
                        chercheur_id = scrapingGS.generate_chercheur_id(scrapingGS.chercheur_counter)
                        scrapingGS.chercheur_counter += 1  # Incrémenter le compteur
                        
                        # Extraire l'URL Google Scholar
                        profile_url = f"https://scholar.google.com/citations?user={author['scholar_id']}"
                        
                        # Créer l'entrée du chercheur
                        chercheur_data = {
                            "chercheur_id": chercheur_id,
                            "nom_complet": author['name'],
                            "mail": "non_disponible",
                            "tel": "non_disponible",
                            "diplome": "non_disponible",
                            "etablissement_origine": "non_disponible",
                            "qualite": "enseignant-chercheur",
                            "grade_recherche": "non_disponible",
                            "statut": "actif",
                            "hindex": hindex,
                            "equipe": "non_disponible",
                            "url_dblp": "non_disponible",
                            "url_scholar": profile_url,
                            "url_researchgate": "non_disponible",
                            "url_personnel": "non_disponible"
                        }
                        
                        # Ajouter le chercheur à la table
                        scrapingGS.dfs['chercheur'] = pd.concat([scrapingGS.dfs['chercheur'], pd.DataFrame([chercheur_data])], ignore_index=True)
                        logger.info(f"Chercheur ajouté: {author['name']}, ID: {chercheur_id}")
                        
                    except Exception as e:
                        logger.error(f"Erreur lors du traitement du chercheur {author_name}: {str(e)}")
                        continue

                # PARTIE 2: Extraction des publications du chercheur
                try:
                    # Rechercher à nouveau l'auteur pour obtenir les publications
                    search_query = scholarly.search_author(author_name)
                    try:
                        author = next(search_query)
                    except StopIteration:
                        logger.warning(f"Auteur non trouvé pour extraire les publications: {author_name}")
                        continue
                    
                    author = scholarly.fill(author, sections=['publications'])
                    pubs = author['publications']
                    
                    # Récupérer les titres des publications existantes pour ce chercheur
                    existing_titles = set()
                    if not scrapingGS.dfs['publication'].empty:
                        existing_titles = set(scrapingGS.dfs['publication'][scrapingGS.dfs['publication']['chercheur_id'] == chercheur_id]['titre_publication'])
                    
                    for pub in pubs:
                        try:
                            pub = scholarly.fill(pub)
                            
                            # Extraire les informations de la publication
                            title = pub['bib'].get('title', 'non_disponible') or 'non_disponible'
                            
                            # Vérifier si la publication existe déjà
                            if title in existing_titles:
                                logger.info(f"Publication déjà présente: {title[:50]}...")
                                continue
                            
                            # Extraire l'année
                            year = pub['bib'].get('pub_year', 'non_disponible') or 'non_disponible'
                            
                            # Générer un ID unique pour la publication
                            publication_id = scrapingGS.generate_publication_id(title, year)
                            
                            # Extraire les autres détails
                            volume = pub['bib'].get('volume', 'non_disponible') or 'non_disponible'
                            nombre_pages = pub['bib'].get('pages', 'non_disponible')
                            if nombre_pages == "-" or not nombre_pages or not isinstance(nombre_pages, str) or not nombre_pages.strip():
                                nombre_pages = "non_disponible"
                            
                            # Extraire les co-auteurs
                            co_authors = pub['bib'].get('author', 'non_disponible')
                            if isinstance(co_authors, str):
                                co_authors = co_authors.replace(" and ", ", ")
                            
                            # Extraire le nombre de citations et éditeur
                            nombre_citations = pub.get('num_citations', 'non_disponible')
                            editeur = pub['bib'].get('publisher', 'non_disponible') or 'non_disponible'
                            
                            # Détection du nom et du type de la source pour la table conf_journal
                            source = pub['bib'].get('journal') or pub['bib'].get('conference') or pub['bib'].get('source') or "non_disponible"
                            if pub['bib'].get('journal'):
                                type_source = "journal"
                            elif pub['bib'].get('conference'):
                                type_source = "conference"
                            else:
                                type_source = "autre"
                            
                            # Extraction du lien
                            lien_publication = (
                                pub.get('pub_url') or  
                                pub.get('eprint_url') or  
                                'non_disponible'
                            )
                            venue_id = scrapingGS.generate_venue_id(scrapingGS.generate_publication_id(title,year))
                            
                            # Créer l'entrée de publication avec chercheur_id
                            publication_data = {
                                "publication_id": publication_id + "_" + venue_id,
                                "chercheur_id": chercheur_id,
                                "titre_publication": title,
                                "nombre_pages": nombre_pages,
                                "volume": volume,
                                "lien": lien_publication,
                                "annee": year,
                                "co_auteurs": co_authors,
                                "nombre_citations": nombre_citations,
                                "editeur": editeur
                            }
                            
                            # Ajouter la publication à la table
                            scrapingGS.dfs['publication'] = pd.concat([scrapingGS.dfs['publication'], pd.DataFrame([publication_data])], ignore_index=True)
                            
                            # Créer l'entrée dans conf_journal
                            conf_journal_data = {
                                "id": venue_id,
                                "pub_id": publication_id + '_' + venue_id,
                                "nom": source,
                                "type": type_source,
                                "thematique": "non_disponible",
                                "scope": "non_disponible",
                                "lieu": "non_disponible",
                                "periode": "non_disponible",
                                "periodicite": "non_disponible"
                            }
                            
                            # Vérifier si cette venue existe déjà
                            if not scrapingGS.dfs['conf_journal'].empty and (scrapingGS.dfs['conf_journal']['nom'] == source).any() and (scrapingGS.dfs['conf_journal']['type'] == type_source).any():
                                # Utiliser l'ID existant
                                existing_venue = scrapingGS.dfs['conf_journal'][(scrapingGS.dfs['conf_journal']['nom'] == source) & 
                                                                (scrapingGS.dfs['conf_journal']['type'] == type_source)]
                                if not existing_venue.empty:
                                    venue_id = existing_venue['id'].iloc[0]
                                    conf_journal_data['id'] = venue_id
                            
                            # Ajouter l'entrée conf_journal
                            scrapingGS.dfs['conf_journal'] = pd.concat([scrapingGS.dfs['conf_journal'], pd.DataFrame([conf_journal_data])], ignore_index=True)
                            
                            # PARTIE 3: Remplir la table pub_classement avec le pub_id
                            # Par défaut, créer une entrée de base dans pub_classement
                            pub_classement_data = {
                                "pub_id": publication_id + "_" + venue_id,
                                "class_id": "non_disponible",
                                "classement": "non_disponible",
                                "lien_classement": "non_disponible"
                            }
                            
                            # Ajouter l'entrée à la table pub_classement
                            scrapingGS.dfs['pub_classement'] = pd.concat([scrapingGS.dfs['pub_classement'], pd.DataFrame([pub_classement_data])], ignore_index=True)
                            
                            logger.info(f"Publication extraite: {title[:50]}... (ID: {publication_id + venue_id})")
                        
                        except Exception as e:
                            logger.error(f"Erreur lors de l'extraction d'une publication: {str(e)}")
                            continue
                
                except Exception as e:
                    logger.error(f"Erreur lors du traitement des publications de {author_name}: {str(e)}")
                    continue
            
            # Remplacer les valeurs NaN et les chaînes vides par "non disponible"
            for table_name, df in scrapingGS.dfs.items():
                df.fillna("non_disponible", inplace=True)
                df = df.replace("", "non_disponible")
                # S'assurer que les colonnes sont dans le bon ordre
                df = df[scrapingGS.tables[table_name]]
                scrapingGS.dfs[table_name] = df
            
            # Sauvegarder toutes les tables dans le fichier Excel
            # Sauvegarder toutes les tables dans le fichier Excel
            scrapingGS.save_tables(scrapingGS.dfs, output_file=self.gs_file)
            
            logger.info(f"[STEP 1] Scraping Google Scholar terminé. Fichier sauvegardé: {self.gs_file}")
            return self.gs_file
            
        except Exception as e:
            logger.error(f"[ERROR] Erreur lors du scraping Google Scholar: {str(e)}")
            raise
    
    def run_scraping_dblp(self, researcher_names):
        """Exécute le script de scraping DBLP avec la liste des chercheurs."""
        logger.info("[STEP 2] Exécution du scraping DBLP...")
        
        try:
            # Import dynamique pour éviter l'exécution au démarrage
            from publications.scraping import scrapingDBLP
            import requests
            from bs4 import BeautifulSoup
            import pandas as pd
            import time
            from concurrent.futures import ThreadPoolExecutor, as_completed
            
            # Remplacer directement la liste des chercheurs dans le script
            scrapingDBLP.researchers = researcher_names
            
            # Exécuter le script principal
            all_publications = []
            all_classement = []
            all_conf_journal = []
            all_researchers_data = []
            chercheur_counter = 1
            chercheur_name_to_id = {}

            with requests.Session() as session:
                session.headers.update({'User-Agent': 'Mozilla/5.0'})
                adapter = requests.adapters.HTTPAdapter(
                    pool_connections=30,
                    pool_maxsize=30,
                    max_retries=2
                )
                session.mount('http://', adapter)
                session.mount('https://', adapter)
                
                for researcher_name in researcher_names:
                    publications, classement, conf_journal, author_url = scrapingDBLP.get_researcher_publications(researcher_name, session)
                    all_publications.extend(publications)
                    all_classement.extend(classement)
                    all_conf_journal.extend(conf_journal)

                    chercheur_id = scrapingDBLP.generate_chercheur_id(chercheur_counter)
                    chercheur_counter += 1
                    chercheur_name_to_id[researcher_name] = chercheur_id

                    all_researchers_data.append({
                        'chercheur_id': chercheur_id,
                        'nom_complet': researcher_name,
                        'mail': 'non_disponible',
                        'tel': 'non_disponible',
                        'diplome': 'non_disponible',
                        'etablissement_origine': 'non_disponible',
                        'qualite': 'non_disponible',
                        'grade_recherche': 'non_disponible',
                        'statut': 'non_disponible',
                        'hindex': 'non_disponible',
                        'equipe': 'non_disponible',
                        'url_dblp': author_url,
                        'url_scholar': 'non_disponible',
                        'url_researchgate': 'non_disponible',
                        'url_personnel': 'non_disponible',
                    })

                if all_publications:
                    df_publications = pd.DataFrame(all_publications)
                    df_publications = df_publications.astype(str)
                    df_publications['chercheur_id '] = df_publications['chercheur_id '].map(chercheur_name_to_id)

                    df_classement = pd.DataFrame(all_classement)
                    df_classement = df_classement.astype(str)
                    df_conf_journal = pd.DataFrame(all_conf_journal)
                    df_conf_journal = df_conf_journal.astype(str)
                    df_researchers = pd.DataFrame(all_researchers_data)

                    df_utilisateur = pd.DataFrame({
                        'utilisateur_id': [str(uuid.uuid4()) for _ in range(len(researcher_names))],
                        'email': 'non_disponible',
                        'password': 'non_disponible',
                        'num_tel': 'non_disponible',
                        'chercheur_id': [researcher['chercheur_id'] for researcher in all_researchers_data],
                        'role': 'non_disponible',
                    })

                    df_pub_classement = pd.DataFrame({
                        'pub_id': df_publications['publication_id'],
                        'class_id': 'non_disponible',
                        'classement': 'non_disponible',
                        'lien_classement': 'non_disponible',
                    })

                    with pd.ExcelWriter(self.dblp_file, engine='openpyxl') as writer:
                        df_publications.to_excel(writer, sheet_name='Publications', index=False)
                        df_researchers.to_excel(writer, sheet_name='Chercheurs', index=False)
                        df_conf_journal.to_excel(writer, sheet_name='conf_journal', index=False)
                        df_classement.to_excel(writer, sheet_name='Classement', index=False)
                        df_utilisateur.to_excel(writer, sheet_name='Utilisateur', index=False)
                        df_pub_classement.to_excel(writer, sheet_name='Pub_Classement', index=False)

                    logger.info(f"[STEP 2] Scraping DBLP terminé. Fichier sauvegardé: {self.dblp_file}")
                else:
                    logger.warning("[STEP 2] Aucune publication trouvée dans DBLP.")
            
            return self.dblp_file
            
        except Exception as e:
            logger.error(f"[ERROR] Erreur lors du scraping DBLP: {str(e)}")
            raise
    
    def run_merging(self):
        """Exécute le script de fusion des données."""
        logger.info("[STEP 3] Exécution de la fusion des données...")
        
        try:
            # Import dynamique pour éviter l'exécution au démarrage
            from publications.scraping import merging
            from openpyxl import Workbook
            
            # Vérifier si le fichier existe, sinon le créer avec une feuille "chercheur"
            if not os.path.exists(self.merged_file):
                wb = Workbook()
                ws = wb.active
                ws.title = "chercheur"  # Créer une feuille nommée "chercheur"
                wb.save(self.merged_file)
                logger.info(f"Fichier '{self.merged_file}' créé avec la feuille 'chercheur'.")
            
            # Exécuter les fonctions de fusion
            merging.fusionner_chercheurs(self.gs_file, self.dblp_file, self.merged_file)
            merging.fusionner_publications(self.gs_file, self.dblp_file, self.merged_file)
            merging.fusionner_conf_journal(self.gs_file, self.dblp_file, self.merged_file)
            merging.creer_classement(self.merged_file)
            merging.creer_utilisateur(self.merged_file)
            
            logger.info(f"[STEP 3] Fusion des données terminée. Fichier sauvegardé: {self.merged_file}")
            return self.merged_file
            
        except Exception as e:
            logger.error(f"[ERROR] Erreur lors de la fusion des données: {str(e)}")
            raise
    
    def run_classement(self):
        """Exécute le script de classement des publications."""
        logger.info("[STEP 4] Exécution du classement des publications...")
        
        try:
            # Import dynamique pour éviter l'exécution au démarrage
            from publications.scraping import classement
            
            # Exécuter le script de classement
            classement.process_publications()
            
            logger.info(f"[STEP 4] Classement des publications terminé. Fichier sauvegardé: {self.classified_file}")
            return self.classified_file
            
        except Exception as e:
            logger.error(f"[ERROR] Erreur lors du classement des publications: {str(e)}")
            raise
    def override_excel_names_with_db_names(self):
        """
        Écrase les noms des chercheurs dans le fichier Excel avec les noms
        originaux récupérés de la base de données avant la mise à jour.
        """
        logger.info("[MODIF EXCEL] Écrasement des noms dans le fichier Excel avec les noms de la BDD...")
        try:
            # Récupérer les chercheurs de la base de données
            db_researchers = Chercheur.objects.all()
            chercheur_dict = {str(c.chercheur_id): c.nom_complet for c in db_researchers}

            # Lire le fichier Excel
            df_chercheur = pd.read_excel(self.classified_file, sheet_name="chercheur")
            df_publication = pd.read_excel(self.classified_file, sheet_name="publication")

            # Créer un writer pour sauvegarder les modifications
            with pd.ExcelWriter(self.classified_file, engine='openpyxl', mode='a',
                                if_sheet_exists='replace') as writer:

                # Écraser les noms dans la feuille chercheur
                for index, row in df_chercheur.iterrows():
                    chercheur_id = str(row['chercheur_id'])
                    if chercheur_id in chercheur_dict:
                        df_chercheur.at[index, 'nom_complet'] = chercheur_dict[chercheur_id]
                        logger.info(f"Écrasé le nom pour chercheur_id {chercheur_id} avec {chercheur_dict[chercheur_id]}")

                # Sauvegarder les modifications
                df_chercheur.to_excel(writer, sheet_name="chercheur", index=False)
                df_publication.to_excel(writer, sheet_name="publication", index=False)

            logger.info("[MODIF EXCEL] Noms écrasés avec succès dans le fichier Excel")

        except Exception as e:
            logger.error(f"[ERROR] Erreur lors de l'écrasement des noms: {str(e)}")
    
    def update_database(self):
        
        """Met à jour la base de données avec les données du fichier Excel final."""
        logger.info("[STEP 6] Mise à jour de la base de données...")
       

        # Example usage in update_database() for Publications:

        logger.info("[DB SYNC] Synchronisation des publications...")
        df_publication = pd.read_excel(self.classified_file, sheet_name="publication")
        for _, row in df_publication.iterrows():
          # Try to get the publication; if not found then create it.
          publication, created = Publication.objects.get_or_create(
              publication_id=row['publication_id'],
              defaults={
                'chercheur_id_id': row['chercheur_id'],
                'titre_publication': row['titre_publication'],
                'annee': row.get('annee', ''),
                'co_auteurs': row.get('co_auteurs', ''),
                'nombre_citations': row.get('nombre_citations', '0'),
                'editeur': row.get('editeur', ''),
                'source_link': row.get('source_link', ''),
                'numero_parution': row.get('numero_parution', ''),
                'volume': row.get('volume', ''),
                'nombre_pages': row.get('nombre_pages', ''),
                'lien': row.get('lien', '')
    
              }
           )
    
          if not created:
            # Prepare a dictionary of new values from the file.
            new_pub_data = {
               'titre_publication': row['titre_publication'],
               'annee': row.get('annee', ''),
               'co_auteurs': row.get('co_auteurs', ''),
               'nombre_citations': row.get('nombre_citations', '0'),
               'editeur': row.get('editeur', ''),
               'source_link':row.get('source_link',''),
               'numero_parution':row.get('numero_parution',''),
               'volume':row.get('volume',''),
               'nombre_pages':row.get('nombre_pages',''),
               'lien':row.get('lien','')
            }
            update_publication(publication, new_pub_data)

     # For Conferences/Journals (similar pattern):

        logger.info("[DB SYNC] Synchronisation des conférences/journaux...")
        df_conf_journal = pd.read_excel(self.classified_file, sheet_name="conf_journal")
        for _, row in df_conf_journal.iterrows():
         try:
              # Get or generate an id if not present
              conf_id = row['id'] if 'id' in row and row['id'] else str(uuid.uuid4())
              conf_journal, created = Conf_journal.objects.get_or_create(
                  id=conf_id,
                  defaults={
                     'pub_id_id': row['pub_id'],
                     'nom': row['nom'],
                     'type': row['type'],
                     'thematique': row.get('thematique', ''),
                     'scope': row.get('scope', ''),
                     'periode': row.get('periode', ''),
                     'periodicite' : row.get('periodicite',''),
                     'lieu': row.get('lieu','')
                   }
                )
              if not created:
                   new_conf_data = {
                       'pub_id_id': row['pub_id'],
                       'nom': row['nom'],
                       'type': row['type'],
                       'thematique': row.get('thematique', ''),
                       'scope': row.get('scope', ''),
                       'periode': row.get('periode', ''),
                       'periodicite' : row.get('periodicite',''),
                       'lieu': row.get('lieu','')
                   }
                   # This updates the Conf_journal record using the conditional logic.
                   update_publication(conf_journal, new_conf_data)  # Notice: same helper works here.
         except Exception as e:
           logger.error(f"Erreur lors de la synchronisation de la conférence/journal {row.get('nom', 'inconnu')}: {str(e)}")

        # For Classements:

        logger.info("[DB SYNC] Synchronisation des classements...")
        df_classement = pd.read_excel(self.classified_file, sheet_name="classement")
        for _, row in df_classement.iterrows():
              classement, created = Classement.objects.get_or_create(
                  class_id=row['class_id'],
                  defaults={
                     'nom': row['nom'],
                     'type': row['type']
                   }
               )
              if not created:
                   new_classement_data = {
                      'nom': row['nom'],
                      'type': row['type']
                   }
                   update_publication(classement, new_classement_data)

        # For Publications-Classements:
        logger.info("[DB SYNC] Synchronisation des publications-classements...")
        df_pub_classement = pd.read_excel(self.classified_file, sheet_name="pub_classement")

        for _, row in df_pub_classement.iterrows():
           if row['class_id'] != 'non_disponible':
              pub_classement, created = Pub_classement.objects.get_or_create(
                 class_id_id=row['class_id'],
                 defaults={
                       'pub_id_id': row['pub_id'],
                       'classement': row['classement'],
                       'lien_classement': row['lien_classement']
                    }
                )
              if not created:
                  new_pub_class_data = {
                       'pub_id_id': row['pub_id'],  # optional: you may or may not want to update pub_id
                       'classement': row['classement'],
                       'lien_classement': row['lien_classement']
                    }
                  update_publication(pub_classement, new_pub_class_data)  


      # Finally, update the researchers table (only overwrite hindex, url_scholar, url_dblp directly):
        logger.info("[DB SYNC] Synchronisation des chercheurs (mise à jour des 3 champs via nom_complet)...")
        df_chercheur = pd.read_excel(self.classified_file, sheet_name="chercheur")

        for _, row in df_chercheur.iterrows():
            try:
                  nom = row.get('nom_complet', '').strip()
                  if not nom:
                     logger.warning("Nom complet manquant pour une ligne, mise à jour ignorée.")
                     continue

                  updated_count = Chercheur.objects.filter(nom_complet=nom).update(
                  hindex=row.get('hindex', '0'),
                  url_scholar=row.get('url_scholar', ''),
                  url_dblp=row.get('url_dblp', '')
                )
                  if updated_count == 0:
                     logger.warning(f"[DB SYNC] Aucun chercheur trouvé avec le nom '{nom}'.")
            except Exception as e:
                 logger.error(f"Erreur lors de la synchronisation du chercheur {nom}: {str(e)}")


    
    def run_workflow(self):
        """Exécute le workflow complet de mise à jour."""
        try:
            # 1. Récupérer les chercheurs de la base de données
            researcher_names = self.get_researchers_from_db()
            if not researcher_names:
                return {
                    'status': 'error',
                    'message': 'Aucun chercheur trouvé dans la base de données.'
                }
            
            # 2. Exécuter le scraping Google Scholar
            self.run_scraping_gs(researcher_names)
            
            # 3. Exécuter le scraping DBLP
            self.run_scraping_dblp(researcher_names)
            
            # 4. Exécuter la fusion des données
            self.run_merging()
            
            # 5. Exécuter le classement des publications
            self.run_classement()
            
            """# 6. Exécuter le calcul du h-index
            self.run_hindex()"""
            #self.override_excel_names_with_db_names()
            # 7. Mettre à jour la base de données
            self.update_database()
            
            return {
                'status': 'success',
                'message': 'Workflow de mise à jour terminé avec succès.',
                'files': {
                    'gs_file': self.gs_file,
                    'dblp_file': self.dblp_file,
                    'merged_file': self.merged_file,
                    'final_file': self.classified_file
                }
            }
            
        except Exception as e:
            logger.error(f"[ERROR] Erreur lors de l'exécution du workflow: {str(e)}")
            return {
                'status': 'error',
                'message': f'Erreur lors de l\'exécution du workflow: {str(e)}'
            }