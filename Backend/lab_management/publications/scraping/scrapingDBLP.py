
import requests
from bs4 import BeautifulSoup
import pandas as pd
import sys
import os
import time
import uuid
import re
import hashlib
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout.reconfigure(encoding='utf-8')

year = datetime.now().strftime("%Y")

# Fonctions pour générer les IDs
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




def generate_venue_id(pub_id):
    if not pub_id or not isinstance(pub_id, str):
        return "VENUE_XXXXXX"

    hash_part = hashlib.md5(pub_id.encode()).hexdigest()[:8].upper()
    return f"VENUE_{hash_part}"

# Fonction pour scraper les publications d'un chercheur
def get_researcher_publications(name, session):
    headers = {'User-Agent': 'Mozilla/5.0'}
    search_url = f"https://dblp.org/search?q={name.replace(' ', '%20')}"
    response = session.get(search_url, headers=headers)
    if response.status_code != 200:
        print(f"❌ Error {response.status_code}: Cannot access DBLP search.")
        return [], [], [], ""

    soup = BeautifulSoup(response.text, 'html.parser')
    result_list = soup.find('ul', class_='result-list')
    if not result_list:
        print(f" No results found for {name}.")
        return [], [], [], ""

    author_link = result_list.find('a', itemprop='url')
    if not author_link or 'href' not in author_link.attrs:
        print(f" No author profile found for {name}.")
        return [], [], [], ""

    author_url = author_link['href']
    if not author_url.startswith("https://dblp.org"):
        author_url = "https://dblp.org" + author_url
    print(f" - Found DBLP profile for {name}: {author_url}")

    response = session.get(author_url, headers=headers)
    if response.status_code != 200:
        print(f" Error {response.status_code}: Cannot access {author_url}")
        return [], [], [], ""

    soup = BeautifulSoup(response.text, 'html.parser')
    publ_section = soup.find('div', id='publ-section', class_='section')
    if not publ_section:
        print(f" - No publications found for {name}.")
        return [], [], [], ""

    publications = []
    conf_journal = []
    classement = []
    year = "non_disponible"

    for element in publ_section.find_all('li'):
        if 'year' in element.get('class', []):
            year = element.text.strip()
        elif 'entry' in element.get('class', []):
            title_tag = element.find('span', class_='title')
            title = title_tag.text.strip() if title_tag else "non_disponible"

            link_tag = element.find('a', href=True)
            link = link_tag['href'] if link_tag else "non_disponible"

            pages_tag = element.find('span', class_='publ-pages')
            pagination_tag = element.find('span', itemprop='pagination')
            pages = pagination_tag.text.strip() if pagination_tag else (pages_tag.text.strip() if pages_tag else "non_disponible")

            num_pages = pages if "-" in pages else "non_disponible"

            co_authors = [a.text.strip() for a in element.find_all('span', itemprop='author')]
            co_authors = ", ".join(co_authors) if co_authors else "non_disponible"

            details_tag = element.find('cite')
            details_publication = details_tag.text.strip() if details_tag else "non_disponible"

            all_links = element.find_all('a', href=True)
            venue_name = "non_disponible"
            venue_link = "non_disponible"
            for li in all_links:
                if li.find('span', itemprop="isPartOf"):
                    venue_name = li.find('span', itemprop="name").text.strip()
                    venue_link = li['href']
                    break

            pub_class = element.get('class', [])
            if "inproceedings" in pub_class:
                pub_type = "Conference"
            elif "article" in pub_class:
                pub_type = "Journal"
            elif "book" in pub_class or "bookchapter" in pub_class:
                pub_type = "Book"
            elif "phdthesis" in pub_class or "mastersthesis" in pub_class:
                pub_type = "Thesis"
            else:
                pub_type = "Journal"

            number_issue = "non_disponible"
            volume_number = "non_disponible"
            if pub_type == "Journal":
                n_tag = element.find('span', itemprop='issueNumber')
                number_issue = n_tag.text.strip() if n_tag else "non_disponible"

                v_tag = element.find('span', itemprop='volumeNumber')
                volume_number = v_tag.text.strip() if v_tag else "non_disponible"
                
                
            publications.append({
                'publication_id':generate_publication_id(title, year)+"_"+generate_venue_id(generate_publication_id(title, year)),
                'chercheur_id ': name,
                'titre_publication': title,
                'nombre_pages': num_pages,
                'volume': volume_number,
                'lien': link,
                'annee': year,
                'co_auteurs': co_authors,
                'numero_parution': number_issue,
                'source_link': venue_link,
            })

            conf_journal.append({
                'id':generate_venue_id(generate_publication_id(title, year)),
                'pub_id':generate_publication_id(title, year)+"_"+generate_venue_id(generate_publication_id(title, year)),
                'nom': 'non_disponible',
                'type': pub_type,
                'thematique': 'non_disponible',
                'scope': 'non_disponible',
                'lieu': 'non_disponible',
                'periode': 'non_disponible',
                'periodicite': 'non_disponible'
            })

            classement.append({
                'class_id': 'non_disponible',
                'nom': 'non_disponible',
                'type': 'non_disponible'
            })

    return publications, classement, conf_journal, author_url

def scrape_url(url):
    headers = {'User-Agent': 'Mozilla/5.0'}
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"❌ Error {response.status_code}: Cannot access {url}.")
        return None
    return BeautifulSoup(response.text, 'html.parser')

def get_full_name(url):
    """Extrait le nom complet à partir du site"""
    soup = scrape_url(url)
    if soup:
        headline = soup.find('header', id='headline')
        if headline:
            title = headline.find('h1')
            if title:
                return title.text.strip()
    return "non_disponible"

def extract_location(full_name):
    """Extrait la localisation à partir du titre"""
    if ':' in full_name:
        return full_name.split(':')[-1].strip()
    return "non_disponible"

def clean_title(title):
    """Nettoie le titre pour ne conserver que la partie avant une virgule ou un point"""
    if ',' in title:
        return title.split(',')[0].strip()
    elif '.' in title:
        return title.split('.')[0].strip()
    return title


    
   

 
   

def scrape_link(link, session):
    try:
        print(f"\n Scraping {link}...")

        response = session.get(link, timeout=10)
        if response.status_code != 200:
            print(f"❌ Error {response.status_code}: Cannot access {link}.")
            return None

        soup = BeautifulSoup(response.text, 'html.parser')
         # Extraire le titre de la page
        title = soup.title.string if soup.title else "No Title"
    
          # Nettoyer le titre : supprimer "dblp:" s'il est présent
        if title.startswith("dblp:"):
               title = title.replace("dblp:", "").strip()
    
           # Nettoyer le titre pour ne conserver que la partie avant une virgule ou un point
        title = clean_title(title)
    
            # Extraire le nom complet et le lieu
        full_name = get_full_name(link)  # Utiliser la fonction get_full_name
        lieu = extract_location(full_name)  # Utiliser la fonction extract_location
    
        return {
            'id': generate_venue_id(pub_id=generate_publication_id(title, year)),
            'link': link,
            'title': title,
            'lieu': lieu,
              }
    except Exception as e:
        print(f"❌ Error scraping {link}: {e}")
        return None
    
def generate_chercheur_id(counter):
    """
    Génère un chercheur_id au format 0001, 0002, etc.
    :param counter: Un entier représentant le compteur actuel.
    :return: Un chercheur_id formaté.
    """
    return f"{counter:04d}"  # Format : 0001, 0002, etc.

def main():
    researchers = ['ARTABAZ Saliha','HASSINI  Sabrina']
    all_publications = []
    all_classement = []
    all_conf_journal = []
    all_researchers_data = []  # Liste pour accumuler les données des chercheurs

    # Initialisation du compteur pour auto-incrémenter le chercheur_id
    chercheur_counter = 1  # Initialisation ici

    # Dictionnaire pour mapper le nom du chercheur à son chercheur_id
    chercheur_name_to_id = {}

    with requests.Session() as session:
        for researcher_name in researchers:
            publications, classement, conf_journal, author_url = get_researcher_publications(researcher_name, session)
            all_publications.extend(publications)
            all_classement.extend(classement)
            all_conf_journal.extend(conf_journal)

            # Générer le chercheur_id auto-incrémenté avec des zéros non significatifs
            chercheur_id = generate_chercheur_id(chercheur_counter)  # Appel de la fonction
            chercheur_counter += 1  # Incrémenter le compteur

            # Ajouter le mapping nom du chercheur -> chercheur_id
            chercheur_name_to_id[researcher_name] = chercheur_id

            # Ajouter les données du chercheur à la liste
            all_researchers_data.append({
                'chercheur_id': chercheur_id,  # Utiliser le chercheur_id auto-incrémenté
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
            # Créer un DataFrame pour les publications
            df_publications = pd.DataFrame(all_publications)
            df_publications = df_publications.astype(str)

            # Remplacer le nom du chercheur par le chercheur_id dans la feuille Publications
            df_publications['chercheur_id '] = df_publications['chercheur_id '].map(chercheur_name_to_id)

            # Créer un DataFrame pour les autres feuilles
            df_classement = pd.DataFrame(all_classement)
            df_classement = df_classement.astype(str)
            df_conf_journal = pd.DataFrame(all_conf_journal)
            df_conf_journal = df_conf_journal.astype(str)

            # Créer un DataFrame unique pour les chercheurs
            df_researchers = pd.DataFrame(all_researchers_data)

            df_utilisateur = pd.DataFrame({
                'utilisateur_id': [str(uuid.uuid4()) for _ in range(len(researchers))],
                'email': 'non_disponible',
                'password': 'non_disponible',
                'num_tel': 'non_disponible',
                'chercheur_id': [researcher['chercheur_id'] for researcher in all_researchers_data],  # Utiliser le chercheur_id auto-incrémenté
                'role': 'non_disponible',
            })

            df_pub_classement = pd.DataFrame({
                'pub_id': df_publications['publication_id'],
                'class_id': 'non_disponible',
                'classement': 'non_disponible',
                'lien_classement': 'non_disponible',
            })

            with pd.ExcelWriter("publications_DBLP.xlsx", engine='openpyxl') as writer:
                df_publications.to_excel(writer, sheet_name='Publications', index=False)
                df_researchers.to_excel(writer, sheet_name='Chercheurs', index=False)
                df_conf_journal.to_excel(writer, sheet_name='conf_journal', index=False)
                df_classement.to_excel(writer, sheet_name='Classement', index=False)
                df_utilisateur.to_excel(writer, sheet_name='Utilisateur', index=False)
                df_pub_classement.to_excel(writer, sheet_name='Pub_Classement', index=False)

            print("- Toutes les publications ont été enregistrées dans publications_DBLP.xlsx avec les feuilles 'Publications', 'Chercheurs', 'conf_journal', 'Classement', 'Utilisateur' et 'Pub_Classement'.")
        else:
            print("- Aucune publication trouvée.")

        # Part 2: Scrape additional information and update the "conf_journal" sheet
        excel_file = "publications_DBLP.xlsx"
        df_publications = pd.read_excel(excel_file, sheet_name='Publications')
        df_conf_journal = pd.read_excel(excel_file, sheet_name='conf_journal')

        scraped_data = []
        with ThreadPoolExecutor(max_workers=10) as executor:
            future_to_link = {executor.submit(scrape_link, row['source_link'], session): row['source_link'] for index, row in df_publications.iterrows() if row['source_link'] and row['source_link'] != "'non_disponible'"}
            for future in as_completed(future_to_link):
                link = future_to_link[future]
                try:
                    scraped_info = future.result()
                    if scraped_info:
                        scraped_data.append(scraped_info)
                        source_index = df_conf_journal[df_conf_journal['pub_id'] == df_publications[df_publications['source_link'] == link]['publication_id'].values[0]].index
                        if not source_index.empty:
                            df_conf_journal.at[source_index[0], 'nom'] = scraped_info['title']
                            df_conf_journal.at[source_index[0], 'lieu'] = scraped_info['lieu']
                except Exception as e:
                    print(f"❌ Error scraping {link}: {e}")

        with pd.ExcelWriter(excel_file, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
            df_conf_journal.to_excel(writer, sheet_name='conf_journal', index=False)

        print(f"- Les informations scrapées ont été enregistrées dans {excel_file}.")

if __name__ == "__main__":
    main()