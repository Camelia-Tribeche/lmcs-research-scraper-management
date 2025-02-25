import requests
from bs4 import BeautifulSoup
import sys

from scholarly import scholarly
from scholarly import ProxyGenerator
import os
import pandas as pd
import time
#scrapping de dblp
print("- scrapping de dblp:")
sys.stdout.reconfigure(encoding='utf-8')

def get_researcher_publications(name):
    """Finds DBLP profile and scrapes the researcher's publications."""
    headers = {'User-Agent': 'Mozilla/5.0'}

    # Step 1: Find the researcher's DBLP profile
    search_url = f"https://dblp.org/search?q={name.replace(' ', '%20')}"
    response = requests.get(search_url, headers=headers)
    if response.status_code != 200:
        print(f"❌ Error {response.status_code}: Cannot access DBLP search.")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    result_list = soup.find('ul', class_='result-list')
    if not result_list:
        print(f" No results found for {name}.")
        return []

    author_link = result_list.find('a', itemprop='url')
    if not author_link or 'href' not in author_link.attrs:
        print(f" No author profile found for {name}.")
        return []

    author_url = author_link['href']
    if not author_url.startswith("https://dblp.org"):
        author_url = "https://dblp.org" + author_url
    print(f" - Found DBLP profile for {name}: {author_url}")

    # Step 2: Scrape publications
    response = requests.get(author_url, headers=headers)
    if response.status_code != 200:
        print(f" Error {response.status_code}: Cannot access {author_url}")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    publ_section = soup.find('div', id='publ-section', class_='section')
    if not publ_section:
        print(f" - No publications found for {name}.")
        return []

    publications = []
    current_year = "non_disponible"

    for element in publ_section.find_all('li'):
        if 'year' in element.get('class', []):
            current_year = element.text.strip()
        elif 'entry' in element.get('class', []):
            title_tag = element.find('span', class_='title')
            title = title_tag.text.strip() if title_tag else "non_disponible"

            # Extract DOI / Link
            link_tag = element.find('a', href=True)
            link = link_tag['href'] if link_tag else "non_disponible"

            # Extract number of pages
            pages_tag = element.find('span', class_='publ-pages')
            pagination_tag = element.find('span', itemprop='pagination')
            pages = pagination_tag.text.strip() if pagination_tag else (pages_tag.text.strip() if pages_tag else "non_disponible")

            num_pages = "non_disponible"
            if "-" in pages:
                try:
                    start_page, end_page = map(int, pages.split("-"))
                    num_pages = f"{pages} ({end_page - start_page + 1} pages)"
                except ValueError:
                    num_pages = pages

            # Extract co-authors
            co_authors = [a.text.strip() for a in element.find_all('span', itemprop='author')]
            co_authors = " | ".join(co_authors) if co_authors else "non_disponible"

            # Extract publication details (conference/journal)
            details_tag = element.find('cite')
            details_publication = details_tag.text.strip() if details_tag else "non_disponible"

            # Extract venue name and link
            all_links = element.find_all('a', href=True)
            venue_name = "non_disponible"
            venue_link = "non_disponible"
            for li in all_links:
                if li.find('span', itemprop="isPartOf"):
                    venue_name = li.find('span', itemprop="name").text.strip()
                    venue_link = li['href']
                    break

            # Identify publication type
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
                'auteur': name,
                'titre': title,
                'type_publication': pub_type,
                'source': venue_name,
                'volume': volume_number,
                'nombre_pages': num_pages,
                'nombre_citations': "non_disponible",
                'annee_publication': current_year,
                'editeur': "non_disponible",
                'lien': link
            })

    return publications

# ---- Tester plusieurs chercheurs et enregistrer dans un seul fichier Excel ----
researchers = ["koudil Mouloud", "Artabaz Saliha", "Loudini Malik"]  # Liste des chercheurs
all_publications = []

for researcher_name in researchers:
    publications = get_researcher_publications(researcher_name)
    all_publications.extend(publications)

# Enregistrement des résultats
if all_publications:
    df = pd.DataFrame(all_publications)
    df.to_excel("publications_DBLP.xlsx", index=False)
    print(" -Toutes les publications ont été enregistrées dans publications_DBLP.xlsx")
else:
    print("- Aucune publication trouvée.")

print("- Fin du scrapping de DBLP.")
#Scrapping de GoogleScholar/////////////////////////////////////////////////////////////////////////////////////////////////
print("- scrapping de GoogleScholar:")

# Set up proxy generator
pg = ProxyGenerator()
scholarly.use_proxy(pg, pg)

# Define author(s) and column keys
author_names = ["koudil Mouloud", "Artabaz Saliha", "Loudini Malik"]  # Modify this list with new authors
keys = ['auteur', 'titre', 'type_publication', 'source', 'volume', 'nombre_pages',
        'nombre_citations', 'annee_publication', 'editeur', 'lien']

# Define Excel file name
excel_file = 'publications_GS.xlsx'

# Load existing data if file exists
if os.path.exists(excel_file):
    df = pd.read_excel(excel_file, dtype=str)
else:
    df = pd.DataFrame(columns=keys)

# Start extracting data
for author_name in author_names:
    try:
        # Search for the author and get the first result
        search_query = scholarly.search_author(author_name)
        try:
            author = next(search_query)
        except StopIteration:
            print(f"Auteur non trouvé: {author_name}")
            continue

        print(f"Extraction des données pour: {author['name']}")

        # Add delay to avoid rate limits
        time.sleep(2)

        author = scholarly.fill(author, sections=['publications'])
        pubs = author['publications']

        # Check for existing publications to avoid duplicates
        existing_titles = set(df[df['auteur'] == author_name]['titre'])

        new_pubs = []
        for pub in pubs:
            try:
                pub = scholarly.fill(pub)
                time.sleep(2)  # Delay between requests

                title = pub['bib'].get('title', 'non_disponible') or 'non_disponible'
                if title in existing_titles:
                    continue  # Skip already saved publications

                # Extract source and determine publication type
                source = pub['bib'].get('journal', 'non_disponible') or pub['bib'].get('conference', 'non_disponible') or 'non_disponible'
                if "Revue" in source:
                    pub_type = "Journal"
                elif "Conférence" in source:
                    pub_type = "Conférence"
                else:
                    pub_type = "non_disponible"

                # Extract volume and page details
                volume = pub['bib'].get('volume', 'non_disponible') or 'non_disponible'
                nombre_pages = pub['bib'].get('pages', 'non_disponible') or 'non_disponible'

                # Extract other publication details
                pub_res = {
                    "auteur": author_name,
                    "titre": title,
                    "type_publication": pub_type,
                    "source": source,
                    "volume": volume,
                    "nombre_pages": nombre_pages,
                    "nombre_citations": pub.get('num_citations', 'non_disponible') or 'non_disponible',
                    "annee_publication": pub['bib'].get('pub_year', 'non_disponible') or 'non_disponible',
                    "editeur": pub['bib'].get('publisher', 'non_disponible') or 'non_disponible',
                    "lien": pub.get('pub_url', 'non_disponible') or pub.get('eprint_url', 'non_disponible') or 'non_disponible'
                }

                new_pubs.append(pub_res)
                print(f"Publication extraite: {title[:50]}...")

            except Exception as e:
                print(f"Erreur lors de l'extraction d'une publication: {str(e)}")
                continue

        # Append new data and save to Excel
        if new_pubs:
            df = pd.concat([df, pd.DataFrame(new_pubs)], ignore_index=True)
            df.fillna("non_disponible", inplace=True)  # Ensure no empty cells
            df.replace("", "non_disponible", inplace=True)  # Replace empty strings with 'non_disponible'
            df.to_excel(excel_file, index=False)
            print(f"{len(new_pubs)} nouvelles publications ajoutées pour {author_name}")

    except Exception as e:
        print(f"Erreur lors du traitement de l'auteur {author_name}: {str(e)}")
        continue

print("Données sauvegardées avec succès dans", excel_file)
print("- Fin du scrapping de GoogleScholar.")
#Fusion des 2 fichiers excel /////////////////////////////////////////////////////////////////////////////////////////////
print("- fusion des 2 fichiers excel:")
def merge_excels(file1, file2, output_file):
    # Charger les fichiers Excel en tant que chaînes de caractères
    df1 = pd.read_excel(file1, dtype=str)
    df2 = pd.read_excel(file2, dtype=str)

    # Fusionner les deux DataFrames
    merged_df = pd.concat([df1, df2], ignore_index=True)

    # Supprimer les doublons en gardant le maximum d'informations
    def merge_values(series):
        # Supprimer les valeurs "non_disponible" et NaN
        valid_values = series[series.notna() & (series != "non_disponible")].unique()
        if len(valid_values) > 0:
            return ' | '.join(map(str, valid_values))
        else:
            return "non_disponible"

    # Regrouper par "auteur", "titre", "annee_publication"
    merged_df = merged_df.groupby(["auteur", "titre", "annee_publication"], dropna=False).agg(merge_values).reset_index()

    # Définir l'ordre des colonnes
    column_order = ['auteur', 'titre', 'type_publication', 'source', 'volume', 'nombre_pages',
                    'nombre_citations', 'annee_publication', 'editeur', 'lien']

    # Réorganiser les colonnes dans l'ordre souhaité (en ajoutant celles qui peuvent manquer)
    for col in column_order:
        if col not in merged_df.columns:
            merged_df[col] = "non_disponible"

    merged_df = merged_df[column_order]  # Réordonner les colonnes

    # Sauvegarder dans un nouveau fichier Excel
    merged_df.to_excel(output_file, index=False)

    print(f" Fichier fusionné enregistré sous {output_file}")

# Exemple d'utilisation
merge_excels("publications_GS.xlsx", "publications_DBLP.xlsx", "publications_DBLP&GS.xlsx")
print("- Fin de la fusion des 2 fichiers excel.")



