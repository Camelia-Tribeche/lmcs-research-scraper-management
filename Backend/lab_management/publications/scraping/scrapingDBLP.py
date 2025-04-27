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
researchers = []

# Fonctions pour générer les IDs
def generate_publication_id(title, year):
    if title and isinstance(title, str):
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

def generate_chercheur_id(counter):
    return f"{counter:04d}"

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
                'publication_id': generate_publication_id(title, year)+'_'+generate_venue_id(pub_id=generate_publication_id(title, year)),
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
                'id': generate_venue_id(pub_id=generate_publication_id(title, year)),
                'pub_id':generate_publication_id(title, year)+'_'+generate_venue_id(pub_id=generate_publication_id(title, year)),
                'nom': venue_name,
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

venue_cache = {}

def clean_title(title):
    if ',' in title:
        return title.split(',')[0].strip()
    elif '.' in title:
        return title.split('.')[0].strip()
    return title

def parse_venue_from_url(url):
    try:
        parts = url.split('/')
        if len(parts) >= 5:
            db_type = parts[4]
            venue_name = parts[5] if len(parts) > 5 else "non_disponible"
            return venue_name.upper()
    except:
        pass
    return "non_disponible"

def scrape_link(link, session):
    try:
        if link in venue_cache:
            return venue_cache[link]
        
        if not link or link == "non_disponible":
            venue_name = parse_venue_from_url(link)
            return {
                'id': generate_venue_id(pub_id=generate_publication_id(venue_name, year)),
                'link': link,
                'title': venue_name if venue_name != "non_disponible " else "non_disponible",
                'lieu': "non_disponible",
            }
        
        venue_name = parse_venue_from_url(link)
        
        if '/journals/' in link:
            return {
                'id': generate_venue_id(pub_id=generate_publication_id(venue_name, year)),
                'link': link,
                'title': venue_name if venue_name != "non_disponible " else "non_disponible",
                'lieu': "non_disponible",
            }
        
        try:
            response = session.get(link, timeout=3, stream=True)
            content = b""
            for chunk in response.iter_content(chunk_size=10000):
                content += chunk
                if len(content) > 50000:
                    break
            
            html_content = content.decode('utf-8', errors='ignore')
            
            title_match = re.search(r'<title>(.*?)</title>', html_content, re.IGNORECASE)
            title = title_match.group(1) if title_match else venue_name
            if title.startswith("dblp:"):
                title = title.replace("dblp:", "").strip()
            title = clean_title(title)
            
            location = "non_disponible"
            header_match = re.search(r'<h1>(.*?)</h1>', html_content, re.IGNORECASE)
            if header_match:
                header_text = header_match.group(1)
                header_text = re.sub(r'volume\s+\d+.*', '', header_text, flags=re.IGNORECASE)
                header_text = re.sub(r'vol\.\s*\d+.*', '', header_text, flags=re.IGNORECASE)
                
                if ':' in header_text:
                    location_part = header_text.split(':')[-1].strip()
                    if not re.search(r'volume|vol\.', location_part, re.IGNORECASE):
                        location = location_part
            
            if location == "non_disponible":
                location_patterns = [
                    r'location[:\s]+(.*?)(?:<|$)',
                    r'venue[:\s]+(.*?)(?:<|$)',
                    r'held in[:\s]+(.*?)(?:<|$)',
                    r'takes place in[:\s]+(.*?)(?:<|$)'
                ]
                
                for pattern in location_patterns:
                    loc_match = re.search(pattern, html_content, re.IGNORECASE)
                    if loc_match:
                        location_text = loc_match.group(1).strip()
                        location_text = re.sub(r'volume\s+\d+.*', '', location_text, flags=re.IGNORECASE)
                        location_text = re.sub(r'vol\.\s*\d+.*', '', location_text, flags=re.IGNORECASE)
                        
                        if not re.search(r'volume|vol\.', location_text, re.IGNORECASE):
                            location = location_text
                            break
            
            if location != "non_disponible":
                location = re.sub(r'volume\s+\d+.*', '', location, flags=re.IGNORECASE)
                location = re.sub(r'vol\.\s*\d+.*', '', location, flags=re.IGNORECASE)
                location = re.sub(r'\(\s*\d+\s*\)', '', location)
                location = re.sub(r'\d+\s*\(\d+\)', '', location)
                location = location.strip()
                
                if not location or location.isdigit():
                    location = "non_disponible"
            
            # Nettoyage final pour supprimer "search" du lieu
            if isinstance(location, str) and 'search' in location.lower():
                location = "non_disponible"
            
            result = {
                'id': generate_venue_id(pub_id=generate_publication_id(title, year)),
                'link': link,
                'title': title,
                'lieu': location,
            }
            
            venue_cache[link] = result
            return result
            
        except Exception as e:
            print(f"❌ Error scraping {link}: {str(e)[:50]}...")
            return {
                'id': generate_venue_id(pub_id=generate_publication_id(venue_name, year)),
                'link': link,
                'title': venue_name if venue_name != "non_disponible " else "non_disponible",
                'lieu': "non_disponible",
            }
            
    except Exception as e:
        print(f"❌ Error processing {link}: {str(e)[:50]}...")
        venue_name = parse_venue_from_url(link)
        return {
            'id': generate_venue_id(pub_id=generate_publication_id(venue_name, year)),
            'link': link,
            'title': venue_name if venue_name != "non_disponible " else "non_disponible",
            'lieu': "non_disponible",
        }

def main():
   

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
        
        for researcher_name in researchers:
            publications, classement, conf_journal, author_url = get_researcher_publications(researcher_name, session)
            all_publications.extend(publications)
            all_classement.extend(classement)
            all_conf_journal.extend(conf_journal)

            chercheur_id = generate_chercheur_id(chercheur_counter)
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
                'utilisateur_id': [str(uuid.uuid4()) for _ in range(len(researchers))],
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

            with pd.ExcelWriter("publications_DBLP.xlsx", engine='openpyxl') as writer:
                df_publications.to_excel(writer, sheet_name='Publications', index=False)
                df_researchers.to_excel(writer, sheet_name='Chercheurs', index=False)
                df_conf_journal.to_excel(writer, sheet_name='conf_journal', index=False)
                df_classement.to_excel(writer, sheet_name='Classement', index=False)
                df_utilisateur.to_excel(writer, sheet_name='Utilisateur', index=False)
                df_pub_classement.to_excel(writer, sheet_name='Pub_Classement', index=False)

            print("- Toutes les publications ont été enregistrées dans publications_DBLP.xlsx")

            # Part 2: Scrape additional venue information
            excel_file = "publications_DBLP.xlsx"
            df_publications = pd.read_excel(excel_file, sheet_name='Publications')
            df_conf_journal = pd.read_excel(excel_file, sheet_name='conf_journal')

            valid_links = [row['source_link'] for index, row in df_publications.iterrows() 
                          if row['source_link'] and row['source_link'] != "non_disponible"]
            
            unique_links = list(set(valid_links))
            total_links = len(unique_links)
            print(f"- Scraping {total_links} unique venue links...")
            
            link_to_pub_id = {}
            for index, row in df_publications.iterrows():
                if row['source_link'] and row['source_link'] != "non_disponible":
                    link_to_pub_id[row['source_link']] = row['publication_id']
            
            start_time = time.time()
            scraped_data = []
            completed_count = 0
            
            with ThreadPoolExecutor(max_workers=30) as executor:
                future_to_link = {executor.submit(scrape_link, link, session): link for link in unique_links}
                
                for future in as_completed(future_to_link):
                    link = future_to_link[future]
                    completed_count += 1
                    progress = (completed_count / total_links) * 100
                    elapsed = time.time() - start_time
                    print(f"Progress: {completed_count}/{total_links} ({progress:.1f}%) - Elapsed: {elapsed:.1f}s", end="\r")
                    
                    try:
                        scraped_info = future.result()
                        if scraped_info:
                            scraped_data.append(scraped_info)
                            
                            pub_ids = [link_to_pub_id[link]] if link in link_to_pub_id else []
                            for pub_id in pub_ids:
                                source_indices = df_conf_journal[df_conf_journal['pub_id'] == pub_id].index
                                for idx in source_indices:
                                    pub_type = df_conf_journal.at[idx, 'type']
                                    scraped_title = scraped_info['title']
                                    scraped_lieu = scraped_info['lieu']                                   
                                    if scraped_lieu == "and Migration Mechanism in Green Cloud Computing":
                                       scraped_lieu = "Laghouat, Algeria"
                                
                                    # Nettoyage final pour supprimer "search" du lieu
                                    if isinstance(scraped_lieu, str) and 'search' in scraped_lieu.lower():
                                        scraped_lieu = "non_disponible"
                                    
                                    if pub_type == "Journal":
                                        df_conf_journal.at[idx, 'nom'] = scraped_title
                                        df_conf_journal.at[idx, 'lieu'] = "non_disponible"
                                    else:
                                        df_conf_journal.at[idx, 'nom'] = scraped_title
                                        df_conf_journal.at[idx, 'lieu'] = scraped_lieu
                                    
                    except Exception as e:
                        print(f"\n❌ Error processing results for {link}: {str(e)[:50]}...")

            print("\n")
            
            # Nettoyage final pour supprimer tout "search" restant dans le lieu
            df_conf_journal['lieu'] = df_conf_journal['lieu'].apply(
                lambda x: "non_disponible" if isinstance(x, str) and 'search' in x.lower() else x
            )
            
            with pd.ExcelWriter(excel_file, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                df_conf_journal.to_excel(writer, sheet_name='conf_journal', index=False)

            total_time = time.time() - start_time
            print(f"- Les informations scrapées ont été enregistrées dans {excel_file}.")
            print(f"- Nombre total de venues scrapées avec succès: {len(scraped_data)}")
            print(f"- Temps total pour le scraping des venues: {total_time:.2f} secondes")
        else:
            print("- Aucune publication trouvée.")

if __name__ == "__main__":
    main()