from scholarly import scholarly, ProxyGenerator
import os
import pandas as pd
import time
import uuid
import re
from datetime import datetime
import hashlib

# Configuration du proxy pour éviter les blocages
pg = ProxyGenerator()
scholarly.use_proxy(pg, pg)

# Nom du fichier Excel principal qui contiendra toutes les tables
excel_file = 'ScrapingGS.xlsx'

# Définition des tables et leurs colonnes (en minuscule et sans accent)
tables = {
    'chercheur': [
        "chercheur_id", "nom_complet", "mail", "tel", "diplome", 
        "etablissement_origine", "qualite", "grade_recherche", 
        "statut", "hindex", "equipe", "url_dblp", "url_scholar", 
        "url_researchgate", "url_personnel"
    ],
    'publication': [
        "publication_id", "chercheur_id", "titre_publication", 
        "nombre_pages", "volume", "lien", "annee", "co_auteurs",
        "nombre_citations", "editeur"
    ],
    'conf_journal': [
        "id", "pub_id", "nom", "type", "thematique", "scope", 
        "lieu", "periode", "periodicite"  # Modifié: une seule colonne 'periode'
    ],
    'classement': [
        "class_id", "nom", "type"
    ],
    'pub_classement': [
        "pub_id", "class_id", "classement", "lien_classement"
    ],
    'utilisateur': [
        "utilisateur_id", "email", "password", "num_tel", 
        "chercheur_id", "role"
    ]
}

# Fonction pour charger ou créer une table (sheet)
def load_or_create_table(sheet_name, columns):
    if os.path.exists(excel_file):
        try:
            df = pd.read_excel(excel_file, sheet_name=sheet_name, dtype=str)
            # Vérifier si toutes les colonnes nécessaires sont présentes
            missing_columns = [col for col in columns if col not in df.columns]
            if missing_columns:
                for col in missing_columns:
                    df[col] = "non disponible"
            
            # Supprimer les colonnes qui ne sont plus dans le schéma
            extra_columns = [col for col in df.columns if col not in columns and col != 'Unnamed: 0']
            if extra_columns:
                df = df.drop(columns=extra_columns)
                
            # Gérer spécifiquement la transition de periode_debut/periode_fin à periode
            if sheet_name == 'conf_journal' and 'periode_debut' in df.columns and 'periode_fin' in df.columns:
                df['periode'] = "non disponible"
                df = df.drop(columns=['periode_debut', 'periode_fin'])
                
            return df
        except ValueError:  # Si la sheet n'existe pas
            return pd.DataFrame(columns=columns)
    else:
        return pd.DataFrame(columns=columns)

# Fonction pour sauvegarder toutes les tables dans le fichier Excel
def save_tables(tables_dict):
    with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
        for sheet_name, df in tables_dict.items():
            df.to_excel(writer, sheet_name=sheet_name, index=False)
    print(f"Données sauvegardées avec succès dans {excel_file}")

# Fonction pour générer un ID unique pour publication
import re
import hashlib
from datetime import datetime

def generate_publication_id(title, year):
    if title and isinstance(title, str):
        # Extraire la première lettre de chaque mot du titre
        title_part = "".join([word[0] for word in title.split() if word]).upper()
        if not title_part:
            title_part = "XXX"
    else:
        title_part = "XXX"

    if year and str(year).strip().isdigit():
        year_part = str(year).strip()
    else:
        year_part = datetime.now().strftime("%Y")

    unique_string = f"{title_part}_{year_part}"
    hash_part = hashlib.md5(unique_string.encode()).hexdigest()[:8].upper()

    return f"{title_part}_{year_part}_{hash_part}"


# Fonction pour générer un ID unique pour conf/journal
def generate_venue_id(pub_id):
    """Generate a unique venue ID based on the publication ID."""
    if not pub_id or not isinstance(pub_id, str):
        return "VENUE_XXXXXX"

    # Create a hash of the publication ID
    hash_part = hashlib.md5(pub_id.encode()).hexdigest()[:8].upper()

    return f"VENUE_{hash_part}"

# Fonction pour générer un chercheur_id auto-incrémenté
def generate_chercheur_id(counter):
    """
    Génère un chercheur_id au format 0001, 0002, etc.
    :param counter: Un entier représentant le compteur actuel.
    :return: Un chercheur_id formaté.
    """
    return f"{counter:04d}"  # Format : 0001, 0002, etc.

# Charger toutes les tables existantes
dfs = {}
for table_name, columns in tables.items():
    dfs[table_name] = load_or_create_table(table_name, columns)

# Initialisation du compteur pour auto-incrémenter le chercheur_id
chercheur_counter = 1  # Initialisation ici

# Liste des chercheurs à rechercher
author_names = ['ARTABAZ Saliha','HASSINI  Sabrina' ] # Modifier cette liste avec de nouveaux auteurs

# PARTIE 1: Extraction des données des chercheurs
for author_name in author_names:
    # Vérification si le chercheur existe déjà
    if not dfs['chercheur'].empty and (dfs['chercheur']['nom_complet'] == author_name).any():
        # On laisse chercheur_id tel qu'il est dans la base
        chercheur_record = dfs['chercheur'].loc[dfs['chercheur']['nom_complet'] == author_name]
        chercheur_id = chercheur_record['chercheur_id'].iloc[0]
        print(f"Chercheur déjà présent: {author_name}, ID: {chercheur_id}")
    else:
        try:
            # Recherche de l'auteur
            search_query = scholarly.search_author(author_name)
            try:
                author = next(search_query)
            except StopIteration:
                print(f"Auteur non trouvé: {author_name}")
                continue

            print(f"Extraction des données pour: {author['name']}")
            
            # Obtenir les détails complets de l'auteur
            author = scholarly.fill(author)
            
            # Générer un chercheur_id auto-incrémenté
            chercheur_id = generate_chercheur_id(chercheur_counter)
            chercheur_counter += 1  # Incrémenter le compteur
            
            # Extraire l'URL Google Scholar
            profile_url = f"https://scholar.google.com/citations?user={author['scholar_id']}"
            
            # Créer l'entrée du chercheur
            chercheur_data = {
                "chercheur_id": chercheur_id,  # Utiliser le chercheur_id auto-incrémenté
                "nom_complet": author['name'],
                "mail": "non disponible",
                "tel": "non disponible",
                "diplome": "non disponible",
                "etablissement_origine": "non disponible",
                "qualite": "enseignant-chercheur",  # valeur par défaut
                "grade_recherche": "non disponible",
                "statut": "actif",  # valeur par défaut
                "hindex": "disponible",
                "equipe": "non disponible",
                "url_dblp": "non disponible",
                "url_scholar": profile_url,
                "url_researchgate": "non disponible",
                "url_personnel": "non disponible"
            }
            
            # Ajouter le chercheur à la table
            dfs['chercheur'] = pd.concat([dfs['chercheur'], pd.DataFrame([chercheur_data])], ignore_index=True)
            print(f"Chercheur ajouté: {author['name']}, ID: {chercheur_id}")
            
        except Exception as e:
            print(f"Erreur lors du traitement du chercheur {author_name}: {str(e)}")
            continue

    # PARTIE 2: Extraction des publications du chercheur
    try:
        # Rechercher à nouveau l'auteur pour obtenir les publications
        search_query = scholarly.search_author(author_name)
        try:
            author = next(search_query)
        except StopIteration:
            print(f"Auteur non trouvé pour extraire les publications: {author_name}")
            continue
        
        author = scholarly.fill(author, sections=['publications'])
        pubs = author['publications']
        
        # Récupérer les titres des publications existantes pour ce chercheur
        existing_titles = set()
        if not dfs['publication'].empty:
            existing_titles = set(dfs['publication'][dfs['publication']['chercheur_id'] == chercheur_id]['titre_publication'])
        
        for pub in pubs:
            try:
                pub = scholarly.fill(pub)
                time.sleep(2)  # Pause pour éviter les blocages
                
                # Extraire les informations de la publication
                title = pub['bib'].get('title', 'non disponible') or 'non disponible'
                
                # Vérifier si la publication existe déjà
                if title in existing_titles:
                    print(f"Publication déjà présente: {title[:50]}...")
                    continue
                
                # Extraire l'année
                year = pub['bib'].get('pub_year', 'non disponible') or 'non disponible'
                
                # Générer un ID unique pour la publication
                publication_id = generate_publication_id(title, year)
                
                # Extraire les autres détails
                volume = pub['bib'].get('volume', 'non disponible') or 'non disponible'
                nombre_pages = pub['bib'].get('pages', 'non disponible')
                if nombre_pages == "-" or not nombre_pages or not isinstance(nombre_pages, str) or not nombre_pages.strip():
                    nombre_pages = "non disponible"
                
                # Extraire les co-auteurs
                co_authors = pub['bib'].get('author', 'non disponible')
                if isinstance(co_authors, str):
                    co_authors = co_authors.replace(" and ", ", ")
                
                # Extraire le nombre de citations et éditeur
                nombre_citations = pub.get('num_citations', 'non disponible')
                editeur = pub['bib'].get('publisher', 'non disponible') or 'non disponible'
                
                # Détection du nom et du type de la source pour la table conf_journal
                source = pub['bib'].get('journal') or pub['bib'].get('conference') or pub['bib'].get('source') or "non disponible"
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
                    'non disponible'
                )
                venue_id = generate_venue_id(generate_publication_id(title,year))
                # Créer l'entrée de publication avec chercheur_id
                publication_data = {
                    "publication_id":publication_id + "_" +venue_id ,
                    "chercheur_id": chercheur_id,  # Utiliser le chercheur_id auto-incrémenté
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
                dfs['publication'] = pd.concat([dfs['publication'], pd.DataFrame([publication_data])], ignore_index=True)
                
                # Créer l'entrée dans conf_journal avec une seule colonne période
                
                conf_journal_data = {
                    "id": venue_id,
                    "pub_id":publication_id + "_" +venue_id ,
                    "nom": source,
                    "type": type_source,
                    "thematique": "non disponible",
                    "scope": "non disponible",
                    "lieu": "non disponible",
                    "periode": "non disponible",  # Nouvelle colonne unique
                    "periodicite": "non disponible"
                }
                
                # Vérifier si cette venue existe déjà
                if not dfs['conf_journal'].empty and (dfs['conf_journal']['nom'] == source).any() and (dfs['conf_journal']['type'] == type_source).any():
                    # Utiliser l'ID existant
                    existing_venue = dfs['conf_journal'][(dfs['conf_journal']['nom'] == source) & 
                                                       (dfs['conf_journal']['type'] == type_source)]
                    if not existing_venue.empty:
                        venue_id = existing_venue['id'].iloc[0]
                        conf_journal_data['id'] = venue_id
                
                # Ajouter l'entrée conf_journal
                dfs['conf_journal'] = pd.concat([dfs['conf_journal'], pd.DataFrame([conf_journal_data])], ignore_index=True)
                
                # PARTIE 3: Remplir la table pub_classement avec le pub_id
                # Par défaut, créer une entrée de base dans pub_classement
                pub_classement_data = {
                    "pub_id": publication_id + "+_+" +venue_id ,
                    "class_id": "non disponible",
                    "classement": "non disponible",
                    "lien_classement": "non disponible"
                }
                
                # Ajouter l'entrée à la table pub_classement
                dfs['pub_classement'] = pd.concat([dfs['pub_classement'], pd.DataFrame([pub_classement_data])], ignore_index=True)
                
                print(f"Publication extraite: {title[:50]}... (ID: {publication_id + venue_id })")
            
            except Exception as e:
                print(f"Erreur lors de l'extraction d'une publication: {str(e)}")
                continue
    
    except Exception as e:
        print(f"Erreur lors du traitement des publications de {author_name}: {str(e)}")
        continue

# Remplacer les valeurs NaN et les chaînes vides par "non disponible"
for table_name, df in dfs.items():
    df.fillna("non disponible", inplace=True)
    df = df.replace("", "non disponible")
    # S'assurer que les colonnes sont dans le bon ordre
    df = df[tables[table_name]]
    dfs[table_name] = df

# Sauvegarder toutes les tables dans le fichier Excel
save_tables(dfs)

print("Programme terminé avec succès.")