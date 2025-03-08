import requests
from bs4 import BeautifulSoup
import pandas as pd
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout.reconfigure(encoding='utf-8')

# Cache pour éviter de re-scraper la même page
cache = {}


def scrape_url(url):
    if url in cache:
        print(f"📂 Chargé depuis le cache : {url}")
        return cache[url]

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
    }
    try:
        response = requests.get(url, headers=headers, timeout=3)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        cache[url] = soup
        return soup
    except requests.exceptions.RequestException as e:
        print(f"❌ Erreur lors de la récupération de {url} : {e}")
        return None


def get_full_name(url):
    soup = scrape_url(url)
    if soup:
        headline = soup.find('header', id='headline')
        if headline:
            title = headline.find('h1')
            if title:
                return title.text.strip()
    return "Unknown"


def determine_research_domain(title):
    keywords_to_domains = {
        "AI": "Intelligence Artificielle",
        "Machine Learning": "Intelligence Artificielle",
        "Network": "Réseaux",
        "Security": "Cybersécurité",
        "Software": "Génie Logiciel",
    }
    for keyword, domain in keywords_to_domains.items():
        if keyword.lower() in title.lower():
            return domain
    return "Informatique Générale"


def extract_location(title):
    if ':' in title:
        return title.split(':')[-1].strip()
    return "Null"


def determine_scope(location):
    if location == "Null" or not location:
        return "Null"
    if "Algeria" in location:
        return "National"
    return "International"


# Charger le fichier Excel
file_path = 'publications_classements_chercheurs.xlsx'
df = pd.read_excel(file_path)


def process_publication(row):
    venue_id = row['Id']
    venue_link = row['Source']

    if pd.notnull(venue_link):
        print(f"🔍 Extraction des infos pour : {venue_link}")
        
        full_name = get_full_name(venue_link)
        if full_name == "Unknown":
            return None
        
        location = extract_location(full_name)
        scope = determine_scope(location)
        domain = determine_research_domain(full_name)

        return {
            'Id': venue_id,
            'Nom': full_name,
            'Type': row['Type_Publication'],
            'domaine_recherche': domain,
            'Scope': scope,
            'Lieu': location,
            'Période': 'Unknown',
            'Périodicité': 'Unknown'
        }
    return None


venues = []
with ThreadPoolExecutor(max_workers=5) as executor:
    futures = {executor.submit(process_publication, row): row for _, row in df.iterrows()}

    for future in as_completed(futures):
        try:
            result = future.result()
            if result:
                venues.append(result)
        except Exception as e:
            print(f"⚠️ Erreur inattendue : {e}")



with pd.ExcelWriter('publications_sources.xlsx', engine='xlsxwriter') as writer:
    df.to_excel(writer, sheet_name='Publications', index=False)
    pd.DataFrame(venues).to_excel(writer, sheet_name='Venues', index=False)

print("✅ Fichier Excel mis à jour avec les détails des venues !")


