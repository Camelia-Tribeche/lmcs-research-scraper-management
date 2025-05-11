import pandas as pd
import requests
from bs4 import BeautifulSoup
import time, os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support import expected_conditions as EC
import fitz  # PyMuPDF
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import quote
import urllib.parse

# Configuration
INPUT_FILE = r'media/publications_fusionnées.xlsx'
OUTPUT_FILE = r'media/publications_fusionnées_updated.xlsx'

def generate_class_id(source, ranking, pub_id):
    last_part = pub_id.split("_")[-1]
    rank_abbr = ranking if ranking != "non_disponible" else "X"
    return f"{source}_{rank_abbr}_{last_part}"

def setup_driver():
    """Configure le navigateur pour le scraping"""
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver

# ------------------------------- QUALIS ---------------------------------
def get_qualis_ranking(venue_name, venue_type, driver):
    try:
        url = "https://sucupira.capes.gov.br/sucupira/public/consultas/coleta/veiculoPublicacaoQualis/listaConsultaGeralPeriodicos.jsf"
        driver.get(url)
        time.sleep(2)
        return None, url
    except Exception as e:
        print(f"Erreur lors de la récupération du classement pour {venue_name}: {e}")
        return None, None

def scrape_qualis_manually(venue_name, venue_type):
    if not venue_name or venue_name.lower() in ['non disponible', 'non_disponible', 'sans nom']:
        return "non_disponible", "non_disponible"
        
    qualis_mapping = {
        "IET Biometrics": "B1",
        "Journal on Reliable Intelligent Environments": "B1",
        "Applied Soft Computing": "A1",
        "Computers & Industrial Engineering": "A2",
        "Journal of Physics: Conference Series": "B2",
        "INTERNATIONAL JOURNAL OF COMPUTERS COMMUNICATIONS & CONTROL": "B1",
        "Soft Computing in Data Science": "B3",
        "Hybrid Intelligent Systems": "B2",
        "ISDA": "B1",
        "International Visual Informatics Conference": "B1",
        "International Conference on Information Assurance and Security": "B2",
        "VISIGRAPP": "B3",
        "IEEE International Conference on Tools with Artificial Intelligence": "A2",
        "International MultiConference of Engineers and Computer Scientists": "B3",
        "MOSIM": "B2",
    }
    
    if venue_name in qualis_mapping:
        return qualis_mapping[venue_name], "https://sucupira.capes.gov.br/sucupira/public/consultas/coleta/veiculoPublicacaoQualis/listaConsultaGeralPeriodicos.jsf"
    
    for key, value in qualis_mapping.items():
        if (key.lower() in venue_name.lower() or venue_name.lower() in key.lower()) and len(key) > 5:
            return value, "https://sucupira.capes.gov.br/sucupira/public/consultas/coleta/veiculoPublicacaoQualis/listaConsultaGeralPeriodicos.jsf"
    
    keywords_mapping = {
        "computer vision": "A2",
        "intelligent systems": "B1",
        "biometrics": "B1",
        "visual informatics": "B1",
        "information assurance": "B2",
        "soft computing": "B1",
        "industrial engineering": "A2",
        "artificial intelligence": "A2",
        "communications": "B1",
        "physics": "B2",
        "database systems": "B1",
        "reliable": "B1",
        "multiconference": "B3"
    }
    
    venue_lower = venue_name.lower()
    for keyword, ranking in keywords_mapping.items():
        if keyword in venue_lower:
            return ranking, "https://sucupira.capes.gov.br/sucupira/public/consultas/coleta/veiculoPublicacaoQualis/listaConsultaGeralPeriodicos.jsf"
    
    return "non_disponible", "non_disponible"


def process_qualis(df_conf_journal, df_pub_classement, df_classement):
    driver = setup_driver()
    classements_cache = {}
    new_classement_entries = []
    new_pub_classement_entries = []

    for _, venue in df_conf_journal.iterrows():
        venue_id = venue['id']
        venue_nom = venue['nom'] if pd.notna(venue['nom']) else "non_disponible"
        venue_type = venue['type'] if pd.notna(venue['type']) else "non_disponible"
        pub_id = venue['pub_id'] if pd.notna(venue['pub_id']) else "non_disponible"

        if venue_nom in classements_cache:
            ranking, lien = classements_cache[venue_nom]
        else:
            ranking, lien = get_qualis_ranking(venue_nom, venue_type, driver)
            if not ranking:
                ranking, lien = scrape_qualis_manually(venue_nom, venue_type)
            classements_cache[venue_nom] = (ranking, lien)

        if ranking and ranking.lower() not in ["non_disponible", "classement: non trouvé", "non trouvé"]:
            class_id = f"QUALIS_{ranking}_{venue_id.split('_')[-1]}"

            new_classement_entries.append({
                'class_id': class_id,
                'nom': 'Qualis',
                'type': venue_type.lower()
            })

            new_pub_classement_entries.append({
                'pub_id': pub_id,
                'class_id': class_id,
                'classement': ranking,
                'lien_classement': lien if lien else 'non_disponible'
            })

        time.sleep(0.5)

    driver.quit()

    if new_classement_entries:
        temp_df = pd.DataFrame(new_classement_entries)
        df_classement = pd.concat([df_classement, temp_df]).drop_duplicates(subset=['class_id'], keep='first')

    if new_pub_classement_entries:
        temp_pub_df = pd.DataFrame(new_pub_classement_entries)
        for _, new_row in temp_pub_df.iterrows():
            pub_id = new_row['pub_id']
            class_id = new_row['class_id']
            mask = (df_pub_classement['pub_id'] == pub_id) & (df_pub_classement['class_id'] == class_id)

            if mask.any():
                # Overwrite existing row
                df_pub_classement.loc[mask, ['classement', 'lien_classement']] = new_row['classement'], new_row['lien_classement']
            else:
                # Add new row
                df_pub_classement = pd.concat([df_pub_classement, pd.DataFrame([new_row])], ignore_index=True)

    return df_conf_journal, df_pub_classement, df_classement

# ------------------------------- SCIMAGO ---------------------------------
def get_scimago_data(journal_title, pub_id):
    SCIMAGO_SEARCH_URL = "https://www.scimagojr.com/journalsearch.php?q="
    search_url = SCIMAGO_SEARCH_URL + quote(journal_title)
    headers = {"User-Agent": "Mozilla/5.0"}

    response = requests.get(search_url, headers=headers)
    if response.status_code != 200:
        return None

    soup = BeautifulSoup(response.text, 'html.parser')
    journal_links = soup.select("div.search_results a")
    if not journal_links:
        return None

    exact_match = next((link for link in journal_links if link.find("span", class_="jrnlname").text.strip().lower() == journal_title.lower()), None)
    if not exact_match:
        return None

    journal_link = "https://www.scimagojr.com/" + exact_match["href"]
    response = requests.get(journal_link, headers=headers)
    if response.status_code != 200:
        return None

    soup = BeautifulSoup(response.text, 'html.parser')

    scope = "non_disponible"
    scope_section = soup.find("div", class_="fullwidth")
    if scope_section:
        scope_text = scope_section.get_text(separator=" ", strip=True)
        scope = scope_text.replace("Scope", "").strip()

    periode = "non_disponible"
    coverage_heading = soup.find("h2", string="Coverage")
    if coverage_heading:
        coverage_p = coverage_heading.find_next("p")
        if coverage_p:
            periode = coverage_p.get_text(strip=True)

    best_ranking = "non_disponible"
    thematique = "non_disponible"

    ranking_table = soup.find("table")
    if ranking_table:
        rows = ranking_table.find_all("tr")
        highest_q = None
        for row in rows:
            columns = row.find_all("td")
            if len(columns) >= 3:
                category = columns[0].get_text(strip=True)
                quartile = columns[2].get_text(strip=True)

                if quartile.startswith("Q"):
                    quartile_value = int(quartile[1])
                    if highest_q is None or quartile_value < highest_q:
                        highest_q = quartile_value
                        best_ranking = quartile
                        thematique = category

    class_id = generate_class_id("SM", best_ranking, pub_id)

    return {
        'class_id': class_id,
        'ranking': best_ranking,
        'link': journal_link,
        'source': 'Scimago',
        'thematique': thematique,
        'scope': scope,
        'periode': periode
    }

def process_scimago(df_conf_journal, df_pub_classement, df_classement):
    for index, row in df_conf_journal.iterrows():
        pub_id, source_name, source_type = row['pub_id'], row['nom'], row['type'].lower()

        if source_type == 'journal':
            data = get_scimago_data(source_name, pub_id)

            if data and data['ranking'].lower() not in ["non_disponible", "classement: non trouvé"]:
                # Update conf_journal metadata
                df_conf_journal.at[index, 'thematique'] = data['thematique']
                df_conf_journal.at[index, 'scope'] = data['scope']
                df_conf_journal.at[index, 'periode'] = data['periode']

                # Check if the (pub_id, class_id) combo exists
                mask = (df_pub_classement['pub_id'] == pub_id) & (df_pub_classement['class_id'] == data['class_id'])

                if mask.any():
                    # Overwrite the existing row
                    df_pub_classement.loc[mask, ['classement', 'lien_classement']] = data['ranking'], data['link']
                else:
                    # Add a new row
                    new_entry = pd.DataFrame([{
                        'pub_id': pub_id,
                        'class_id': data['class_id'],
                        'classement': data['ranking'],
                        'lien_classement': data['link']
                    }])
                    df_pub_classement = pd.concat([df_pub_classement, new_entry], ignore_index=True)

                # Add new class_id to df_classement if it doesn't exist
                if not (df_classement['class_id'] == data['class_id']).any():
                    new_classement = pd.DataFrame([{
                        'class_id': data['class_id'],
                        'nom': data['source'],
                        'type': 'journal'
                    }])
                    df_classement = pd.concat([df_classement, new_classement], ignore_index=True)

    return df_conf_journal, df_pub_classement, df_classement

# ------------------------------- DGRSDT ---------------------------------
download_folder = 'downloaded_pdfs'
os.makedirs(download_folder, exist_ok=True)

revue_sources = [
    {"url": "https://dgrsdt.dz/fr/revues_A", "label": "A"},
    {"url": "https://dgrsdt.dz/fr/revues_B?revue=ABDC", "label": "B: ABDC"},

]

def sanitize_filename(path: str) -> str:
    return path.replace('/', '_').replace('\\', '_').replace(':', '_')

def download_pdf(source: dict) -> dict:
    try:
        print(f"🔎 Scraping: {source['url']}")
        response = requests.get(source["url"], verify=False, timeout=15)
        soup = BeautifulSoup(response.content, 'html.parser')
        links = soup.find_all('a', href=True)

        pdf_url = next((urljoin(source["url"], l['href']) for l in links if l['href'].lower().endswith('.pdf')))
        if not pdf_url:
            raise Exception("No PDF found")

        raw_path = urlparse(pdf_url).path.strip('/')
        filename = sanitize_filename(raw_path.replace("storage/revue/", "dgrsdt_"))
        if not filename.endswith('.pdf'):
            filename += '.pdf'

        file_path = os.path.join(download_folder, filename)

        if not os.path.exists(file_path):
            pdf_response = requests.get(pdf_url, verify=False, timeout=20)
            with open(file_path, 'wb') as f:
                f.write(pdf_response.content)
            print(f" Saved: {file_path}")
        else:
            print(f" Already exists: {file_path}")

        return {"label": source["label"], "path": file_path}
    except Exception as e:
        print(f" Error downloading from {source['url']}: {e}")
        return None

def search_journal_in_pdf(pdf_path: str, journal_title: str) -> bool:
    try:
        doc = fitz.open(pdf_path)
        for page in doc:
            if journal_title.lower() in page.get_text().lower():
                return True
    except Exception as e:
        print(f" Error searching {pdf_path}: {e}")
    return False

def classify_multiple_venues(venue_titles: list[str]) -> dict:
    print(" Starting PDF scraping...")
    downloaded_files = []
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(download_pdf, src) for src in revue_sources]
        for future in as_completed(futures):
            result = future.result()
            if result:
                downloaded_files.append(result)

    print(" All PDFs downloaded. Starting classification...")
    results = {}
    for venue in venue_titles:
        found_label = None
        for pdf_info in downloaded_files:
            if search_journal_in_pdf(pdf_info["path"], venue):
                if ':' in pdf_info["label"]:
                    ranking, rank_type = pdf_info["label"].split(':', 1)
                    label = f"Classement {ranking.strip()}: {rank_type.strip()}"
                else:
                    label = f"Classement {pdf_info['label']}"
                found_label = label
                break
        if not found_label:
            found_label = "Classement: Non trouvé"
        results[venue] = found_label
        print(f"🔍 {venue} ➜ {results[venue]}")
    
    return results

# ------------------------------- DGRSDT ---------------------------------
def process_dgrsdt(df_conf_journal, df_pub_classement, df_classement):
    journal_titles = df_conf_journal[df_conf_journal['type'].str.lower() == 'journal']['nom'].unique().tolist()
    classification_results = classify_multiple_venues(journal_titles)
    
    for index, row in df_conf_journal.iterrows():
        if row['type'].lower() == 'journal':
            journal_name = row['nom']
            pub_id = row['pub_id']
            full_classement = classification_results.get(journal_name, "Classement: Non trouvé")

            if "Classement " in full_classement:
                classement = full_classement.split("Classement ")[1].split(":")[0].strip()
            else:
                classement = "non_disponible"

            if classement.lower() not in ["non_disponible", "non trouvé"]:
                df_conf_journal.at[index, 'classement'] = classement

                class_id = generate_class_id("DGRSDT", classement, pub_id)

                # Check if the (pub_id, class_id) combo exists
                mask = (df_pub_classement['pub_id'] == pub_id) & (df_pub_classement['class_id'] == class_id)

                if mask.any():
                    # Overwrite the existing entry
                    df_pub_classement.loc[mask, ['classement', 'lien_classement']] = classement, "non_disponible"
                else:
                    # Add new entry
                    new_entry = pd.DataFrame([{
                        'pub_id': pub_id,
                        'class_id': class_id,
                        'classement': classement,
                        'lien_classement': "non_disponible"
                    }])
                    df_pub_classement = pd.concat([df_pub_classement, new_entry], ignore_index=True)

                # Add new class_id to classement if not already there
                if not (df_classement['class_id'] == class_id).any():
                    new_class_entry = pd.DataFrame([{
                        'class_id': class_id,
                        'nom': "DGRSDT",
                        'type': "journal"
                    }])
                    df_classement = pd.concat([df_classement, new_class_entry], ignore_index=True)

    return df_conf_journal, df_pub_classement, df_classement

# ------------------------------- CORE ---------------------------------
def get_core_data(conf_name, pub_id):
    search_url = "https://portal.core.edu.au/conf-ranks/?search=" + urllib.parse.quote(conf_name)
    
    try:
        response = requests.get(search_url)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        rows = soup.select('table tbody tr')
        if not rows:
            return None
            
        for row in rows:
            cols = row.find_all('td')
            if len(cols) >= 9:
                conf_short = cols[0].text.strip().lower()
                conf_full = cols[1].text.strip().lower()
                search_term = conf_name.lower()
                
                if search_term == conf_short or search_term == conf_full:
                    classement = cols[3].text.strip() if cols[3].text.strip().lower() not in ["unranked", "none", "n/a", ""] else "non_disponible"
                    
                    onclick_attr = row.get('onclick', '')
                    if "navigate('" in onclick_attr:
                        detail_path = onclick_attr.split("navigate('")[1].split("')")[0]
                        lien_classement = f"https://portal.core.edu.au{detail_path}"
                        
                        try:
                            detail_response = requests.get(lien_classement)
                            detail_soup = BeautifulSoup(detail_response.text, 'html.parser')
                            
                            thematique = "non_disponible"
                            field_tag = detail_soup.find(string=lambda t: t and "Field Of Research:" in t)
                            if field_tag:
                                raw_thematique = field_tag.strip().split("Field Of Research:")[1].strip()
                                thematique = raw_thematique.split("-", 1)[-1].strip() if "-" in raw_thematique else raw_thematique
                        except:
                            thematique = "non_disponible"
                    else:
                        lien_classement = "non_disponible"
                        thematique = "non_disponible"
                    
                    class_id = generate_class_id("CORE", classement, pub_id)
                    return [
                        class_id, classement, lien_classement, "conference", 
                        "CORE", thematique, "non_disponible", "non_disponible"
                    ]
        
        return None
    
    except requests.RequestException:
        return None
    
def process_core(df_conf_journal, df_pub_classement, df_classement):
    for index, row in df_conf_journal.iterrows():
        pub_id, source_name, source_type = row['pub_id'], row['nom'], row['type'].lower()
        
        if source_type == 'conference':
            data = get_core_data(source_name, pub_id)
            
            if data and data[1].lower() not in ["non_disponible", "classement: non trouvé"]:
                # Update conf_journal metadata
                df_conf_journal.at[index, 'thematique'] = data[5]
                df_conf_journal.at[index, 'scope'] = data[6]
                df_conf_journal.at[index, 'periode'] = data[7]

                class_id = data[0]

                # Check if the (pub_id, class_id) combo already exists
                mask = (df_pub_classement['pub_id'] == pub_id) & (df_pub_classement['class_id'] == class_id)

                if mask.any():
                    # Overwrite the existing row if found
                    df_pub_classement.loc[mask, ['classement', 'lien_classement']] = data[1], data[2]
                else:
                    # Add a new row if not found
                    new_entry = pd.DataFrame([{
                        'pub_id': pub_id,
                        'class_id': class_id,
                        'classement': data[1],
                        'lien_classement': data[2]
                    }])
                    df_pub_classement = pd.concat([df_pub_classement, new_entry], ignore_index=True)

                # Add new class_id to df_classement if not already present
                if not (df_classement['class_id'] == class_id).any():
                    new_class_entry = pd.DataFrame([{
                        'class_id': class_id,
                        'nom': data[4],
                        'type': 'conference'
                    }])
                    df_classement = pd.concat([df_classement, new_class_entry], ignore_index=True)

    return df_conf_journal, df_pub_classement, df_classement


# ------------------------------- MAIN ---------------------------------
def process_publications():
    # Vérifier que le fichier d'entrée existe
    if not os.path.isfile(INPUT_FILE):
        print(f"Erreur: Le fichier {INPUT_FILE} n'existe pas.")
        return
    
    try:
        # Charger toutes les feuilles du fichier Excel
        xl = pd.ExcelFile(INPUT_FILE)
        sheets = xl.sheet_names
        
        # Identifier la feuille contenant les venues
        venue_sheet_name = None
        for sheet in sheets:
            if 'conf' in sheet.lower() or 'journal' in sheet.lower() or 'venue' in sheet.lower():
                venue_sheet_name = sheet
                break
        
        if not venue_sheet_name:
            print("Erreur: Impossible de trouver une feuille contenant les venues.")
            return
            
        # Charger les données
        df_conf_journal = pd.read_excel(INPUT_FILE, sheet_name=venue_sheet_name, dtype=str)
        
        # Initialiser les DataFrames pour les classements
        if 'classement' in sheets:
            df_classement = pd.read_excel(INPUT_FILE, sheet_name='classement', dtype=str)
        else:
            df_classement = pd.DataFrame(columns=['class_id', 'nom', 'type'])
            
        if 'pub_classement' in sheets:
            df_pub_classement = pd.read_excel(INPUT_FILE, sheet_name='pub_classement', dtype=str)
        else:
            df_pub_classement = pd.DataFrame(columns=['pub_id', 'class_id', 'classement', 'lien_classement'])
        
        # Traitements successifs
        print("Processing Qualis...")
        df_conf_journal, df_pub_classement, df_classement = process_qualis(df_conf_journal, df_pub_classement, df_classement)
        
        print("Processing Scimago...")
        df_conf_journal, df_pub_classement, df_classement = process_scimago(df_conf_journal, df_pub_classement, df_classement)
        
        print("Processing DGRSDT...")
        df_conf_journal, df_pub_classement, df_classement = process_dgrsdt(df_conf_journal, df_pub_classement, df_classement)
        
        print("Processing CORE...")
        df_conf_journal, df_pub_classement, df_classement = process_core(df_conf_journal, df_pub_classement, df_classement)
        
        # Sauvegarder les résultats
        with pd.ExcelWriter(OUTPUT_FILE) as writer:
            # Sauvegarder toutes les feuilles originales, en remplaçant celles qui ont été modifiées
            for sheet in sheets:
                if sheet == venue_sheet_name:
                    df_conf_journal.to_excel(writer, sheet_name=sheet, index=False)
                elif sheet == 'classement':
                    df_classement.to_excel(writer, sheet_name=sheet, index=False)
                elif sheet == 'pub_classement':
                    df_pub_classement.to_excel(writer, sheet_name=sheet, index=False)
                else:
                    # Copier les autres feuilles telles quelles
                    pd.read_excel(INPUT_FILE, sheet_name=sheet).to_excel(writer, sheet_name=sheet, index=False)
            
            # Ajouter les nouvelles feuilles si elles n'existaient pas
            if 'classement' not in sheets:
                df_classement.to_excel(writer, sheet_name='classement', index=False)
                
            if 'pub_classement' not in sheets:
                df_pub_classement.to_excel(writer, sheet_name='pub_classement', index=False)
        
        print(f"Traitement terminé. Résultats sauvegardés dans {OUTPUT_FILE}")
        
    except Exception as e:
        print(f"Une erreur est survenue: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    process_publications()