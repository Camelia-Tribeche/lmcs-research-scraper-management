import requests
from bs4 import BeautifulSoup
import pandas as pd
import sys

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
    current_year = "Unknown"

    for element in publ_section.find_all('li'):
        if 'year' in element.get('class', []):
            current_year = element.text.strip()
        elif 'entry' in element.get('class', []):
            title_tag = element.find('span', class_='title')
            title = title_tag.text.strip() if title_tag else "Unknown Title"

            # Extract DOI / Link
            link_tag = element.find('a', href=True)
            link = link_tag['href'] if link_tag else "No Link"

            # Extract number of pages
            pages_tag = element.find('span', class_='publ-pages')
            pagination_tag = element.find('span', itemprop='pagination')
            pages = pagination_tag.text.strip() if pagination_tag else (pages_tag.text.strip() if pages_tag else "Unknown")

            num_pages = "Unknown"
            if "-" in pages:
                try:
                    start_page, end_page = map(int, pages.split("-"))
                    num_pages = f"{pages} ({end_page - start_page + 1} pages)"
                except ValueError:
                    num_pages = pages

            # Extract co-authors
            co_authors = [a.text.strip() for a in element.find_all('span', itemprop='author')]
            co_authors = ", ".join(co_authors) if co_authors else "Unknown"

            # Extract publication details (conference/journal)
            details_tag = element.find('cite')
            details_publication = details_tag.text.strip() if details_tag else "Unknown"

            # Extract venue name and link
            all_links = element.find_all('a', href=True)
            venue_name = ""
            venue_link = None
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

            number_issue = "Unknown"
            volume_number = "Unknown"
            if pub_type == "Journal":
                n_tag = element.find('span', itemprop='issueNumber')
                number_issue = n_tag.text.strip() if n_tag else "Unknown"

                v_tag = element.find('span', itemprop='volumeNumber')
                volume_number = v_tag.text.strip() if v_tag else "Unknown"

            publications.append({
                'Chercheur': name,
                'Titre': title,
                'Type de Publication': pub_type,
                'Nombre de Pages': num_pages,
                'Année': current_year,
                'Co-auteurs': co_authors,
                'Lien de la Publication': link,
                'Nom de Journal/Conférence': venue_name,
                'Lien du Journal/Conférence': venue_link,
                'Numéro de Parution': number_issue,
                'Volume': volume_number
            })

    return publications

# ---- Tester plusieurs chercheurs et enregistrer dans un seul fichier Excel ----
researchers = ["koudil Mouloud", "Artabaz Saliha", "si tayeb Fatima", "Loudini Malik"]  # Liste des chercheurs
all_publications = []

for researcher_name in researchers:
    publications = get_researcher_publications(researcher_name)
    all_publications.extend(publications)

# Enregistrement des résultats
if all_publications:
    df = pd.DataFrame(all_publications)
    df.to_excel("all_researchers_publications.xlsx", index=False)
    print(" -Toutes les publications ont été enregistrées dans all_researchers_publications.xlsx")
else:
    print("- Aucune publication trouvée.")
