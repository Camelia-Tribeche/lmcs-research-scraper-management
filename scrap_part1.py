import requests
from bs4 import BeautifulSoup
import pandas as pd
import sys
import uuid

sys.stdout.reconfigure(encoding='utf-8')

def get_researcher_publications(name):
    """Finds DBLP profile and scrapes the researcher's publications."""
    headers = {'User-Agent': 'Mozilla/5.0'}

    search_url = f"https://dblp.org/search?q={name.replace(' ', '%20')}"
    response = requests.get(search_url, headers=headers)
    if response.status_code != 200:
        print(f"❌ Error {response.status_code}: Cannot access DBLP search.") 
        return [], [], "", ""

    soup = BeautifulSoup(response.text, 'html.parser')
    result_list = soup.find('ul', class_='result-list')
    if not result_list:
        print(f"No results found for {name}.")
        return [], [], "", ""

    author_link = result_list.find('a', itemprop='url')
    if not author_link or 'href' not in author_link.attrs:
        print(f"No author profile found for {name}.")
        return [], [], "", ""

    author_url = author_link['href']
    if not author_url.startswith("https://dblp.org"):
        author_url = "https://dblp.org" + author_url
    print(f"- Found DBLP profile for {name}: {author_url}")

    response = requests.get(author_url, headers=headers)
    if response.status_code != 200:
        print(f"Error {response.status_code}: Cannot access {author_url}")
        return [], [], "", ""

    soup = BeautifulSoup(response.text, 'html.parser')
    publ_section = soup.find('div', id='publ-section', class_='section')
    if not publ_section:
        print(f"- No publications found for {name}.")
        return [], [], author_url, ""



    publications = []
    classement = []
    current_year = "Unknown"

    for element in publ_section.find_all('li'):
        if 'year' in element.get('class', []):
            current_year = element.text.strip()
        elif 'entry' in element.get('class', []):
            title_tag = element.find('span', class_='title')
            title = title_tag.text.strip() if title_tag else "Unknown Title"

            link_tag = element.find('a', href=True)
            link = link_tag['href'] if link_tag else "No Link"

            pages_tag = element.find('span', class_='publ-pages')
            pagination_tag = element.find('span', itemprop='pagination')
            pages = pagination_tag.text.strip() if pagination_tag else (pages_tag.text.strip() if pages_tag else "Unknown")

            num_pages = pages if "-" in pages else "Unknown"

            co_authors = [a.text.strip() for a in element.find_all('span', itemprop='author')]
            co_authors = ", ".join(co_authors) if co_authors else "Unknown"
            
            orcid_link = soup.find('li', class_='orcid').find('a')['href']
            orcid_id = orcid_link.split('/')[-1]
    

            details_tag = element.find('cite')
            details_publication = details_tag.text.strip() if details_tag else "Unknown"

            all_links = element.find_all('a', href=True)
            venue_name = next((li.find('span', itemprop="name").text.strip() for li in all_links if li.find('span', itemprop="isPartOf")), "")
            venue_link = next((li['href'] for li in all_links if li.find('span', itemprop="isPartOf")), None)

            pub_class = element.get('class', [])
            pub_type = "Journal"
            if "inproceedings" in pub_class:
                pub_type = "Conference"
            elif "article" in pub_class:
                pub_type = "Journal"
            elif "book" in pub_class or "bookchapter" in pub_class:
                pub_type = "Book"
            elif "phdthesis" in pub_class or "mastersthesis" in pub_class:
                pub_type = "Thesis"

            number_issue = element.find('span', itemprop='issueNumber')
            number_issue = number_issue.text.strip() if number_issue else "Unknown"

            volume_number = element.find('span', itemprop='volumeNumber')
            volume_number = volume_number.text.strip() if volume_number else "Unknown"

            class_id = str(uuid.uuid4())

            publications.append({
                'Auteur': name,
                'Titre': title,
                'Type_Publication': pub_type,
                'Nombre_Pages': num_pages,
                'Année_Publication': current_year,
                'Co-auteurs': co_authors,
                'Numéro de Parution': number_issue,
                'Volume': volume_number,
                'Lien de la Publication': link,
                'Source': venue_link,
                'Id': venue_name,
            })

            classement.append({
                'class_id': class_id,
                'Nom': venue_name or "Unknown",
                'Type': pub_type,
            })

    return publications, classement, author_url, orcid_id


researchers = ["Koudil Mouloud"]
all_publications = []
all_classement = []
chercheurs_info = []

for researcher_name in researchers:
    publications, classement, dblp_url, orcid_id = get_researcher_publications(researcher_name)
    all_publications.extend(publications)
    all_classement.extend(classement)

    chercheurs_info.append({
        'chercheur_id': 'null',
        'nom_complet': researcher_name,
        'Mails': 'null',
        'Tél': 'null',
        'Diplôme': 'null',
        'Etablissement d’origine': 'null',
        'Qualité': 'null',
        'Grade_Recherche': 'null',
        'Statut': 'null',
        'Hindex': orcid_id,
        'Equipe': 'null',
        'URL dblp': dblp_url,
    })

if all_publications:
    with pd.ExcelWriter("publications_classements_chercheurs.xlsx") as writer:
        pd.DataFrame(all_publications).to_excel(writer, sheet_name="Publications", index=False)
        pd.DataFrame(all_classement).to_excel(writer, sheet_name="Classement", index=False)
        pd.DataFrame(chercheurs_info).to_excel(writer, sheet_name="Chercheurs", index=False)
    print("- Toutes les données ont été enregistrées dans publications_classements.xlsx")
else:
    print("- Aucune publication trouvée.")
