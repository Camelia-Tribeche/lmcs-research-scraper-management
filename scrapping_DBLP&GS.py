import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import os
from scholarly import scholarly, ProxyGenerator

#Configuration des proxies pour Google Scholar
pg = ProxyGenerator()
pg.FreeProxies()  # Utilisation de proxies gratuits
scholarly.use_proxy(pg)

#Nom du chercheur (remplace avec le nom réel)
researcher_name = "Si Tayeb, Fatima"
dblp_id = "50/5791"  # Remplace avec le vrai ID DBLP

#Nom du fichier Excel pour stocker les résultats
excel_file = 'publications_merged.xlsx'

#Clés pour le DataFrame
keys = ['auteur', 'titre', 'type_publication', 'details_publication', 'lien', 
        'nombre_citations', 'co_auteurs', 'date_publication', 'date_issue', 
        'citations_verifiees', 'source']

# Charger les données existantes (si le fichier existe)
if os.path.exists(excel_file):
    df = pd.read_excel(excel_file)
else:
    df = pd.DataFrame(columns=keys)

#Fonction pour scraper DBLP
def get_dblp_publications(dblp_id):
    url = f"https://dblp.org/pid/{dblp_id}.html"
    headers = {'User-Agent': 'Mozilla/5.0'}
    response = requests.get(url, headers=headers)
    
    if response.status_code != 200:
        print(f" Erreur {response.status_code} pour DBLP")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    publ_section = soup.find('div', id='publ-section', class_='section')

    if not publ_section:
        print(" Aucune section de publications trouvée sur DBLP.")
        return []

    publications = []
    current_year = "Inconnu"

    for element in publ_section.find_all(['li']):
        if 'year' in element.get('class', []):  
            current_year = element.text.strip()
        elif 'entry' in element.get('class', []):  
            title_tag = element.find('span', class_='title')
            title = title_tag.text.strip() if title_tag else "Titre inconnu"

            link_tag = element.find('a', href=True)
            link = link_tag['href'] if link_tag else "Pas de lien"

            publications.append({
                'auteur': researcher_name,
                'titre': title,
                'type_publication': "Inconnu",
                'details_publication': f"Source: DBLP, Année: {current_year}",
                'lien': link,
                'nombre_citations': 0,
                'co_auteurs': '',
                'date_publication': current_year,
                'date_issue': '',
                'citations_verifiees': 'Non vérifié',
                'source': 'DBLP'
            })

    return publications

#Fonction pour scraper Google Scholar
def get_google_scholar_publications(name, max_retries=3):
    for i in range(max_retries):
        try:
            print(f"🔍 Recherche sur Google Scholar (tentative {i+1}/{max_retries})")
            search_query = scholarly.search_author(name)
            author = next(search_query, None)

            if not author:
                time.sleep(5)
                continue

            author = scholarly.fill(author, sections=['publications'])
            pubs = author.get('publications', [])

            publications = []
            for pub in pubs:
                pub = scholarly.fill(pub)
                time.sleep(5)  # Pause pour éviter le blocage

                bib = pub.get('bib', {})
                pub_type = "Journal" if 'journal' in bib else "Conférence"
                venue = bib.get('journal', bib.get('venue', 'N/A'))
                pub_date = bib.get('pub_year', '')

                co_authors = bib.get('author', '').split(' and ')
                co_authors = [a for a in co_authors if a.lower() != name.lower()]

                publications.append({
                    "auteur": name,
                    "titre": bib.get('title', ''),
                    "type_publication": pub_type,
                    "details_publication": f"Source: Google Scholar, Lieu: {venue}",
                    "lien": pub.get('pub_url', '') or pub.get('eprint_url', ''),
                    "nombre_citations": pub.get('num_citations', 0),
                    "co_auteurs": ', '.join(co_authors),
                    "date_publication": pub_date,
                    "date_issue": '',
                    "citations_verifiees": "À vérifier",
                    "source": "Google Scholar"
                })

            return publications

        except Exception as e:
            print(f" Erreur Google Scholar (tentative {i+1}): {e}")
            time.sleep(5)

    return []

#Récupération des publications depuis DBLP et Google Scholar
dblp_pubs = get_dblp_publications(dblp_id)
gs_pubs = get_google_scholar_publications(researcher_name)

#Fusion et suppression des doublons
if dblp_pubs or gs_pubs:
    all_pubs = dblp_pubs + gs_pubs
    existing_titles = set(df['titre'].str.lower() if not df.empty else [])

    new_pubs = [p for p in all_pubs if p['titre'].lower() not in existing_titles]

    if new_pubs:
        df = pd.concat([df, pd.DataFrame(new_pubs)], ignore_index=True)
        df.to_excel(excel_file, index=False)
        print(f"\n {len(new_pubs)} nouvelles publications ajoutées !")
    else:
        print("\n Aucune nouvelle publication détectée.")
else:
    print("\n Aucune publication trouvée.")

print(f"\n Données enregistrées dans {excel_file}")
