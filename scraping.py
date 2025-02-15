import requests
from bs4 import BeautifulSoup
import pandas as pd

def get_dblp_publications(dblp_id):
    url = f"https://dblp.org/pid/{dblp_id}.html"
    headers = {'User-Agent': 'Mozilla/5.0'}

    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"❌ Erreur {response.status_code} : Impossible d'accéder à {url}")
        return None

    soup = BeautifulSoup(response.text, 'html.parser')

    # ✅ Trouver la section contenant les publications
    publ_section = soup.find('div', id='publ-section', class_='section')
    if not publ_section:
        print("❌ Aucune publication trouvée.")
        return None

    publications = []

    # ✅ Trouver toutes les publications dans la section
    for pub in publ_section.find_all('li', class_='entry'):

        # ✅ Récupérer les informations de la publication
        title_tag = pub.find('span', class_='title')
        venue_tag = pub.find('cite', class_='data') or pub.find('span', class_='publ-venue') or pub.find('span', class_='venue')
        year_tag = pub.find('li', class_='year')
        link_tag = pub.find('a', href=True)

        # ✅ Extraire le texte proprement
        title = title_tag.text.strip() if title_tag else "Titre inconnu"
        venue = venue_tag.text.strip() if venue_tag else "Revue inconnue"
        year = year_tag.text.strip() if year_tag else "Année inconnue"
        link = link_tag['href'] if link_tag else "Pas de lien"

        # ✅ Déterminer le type de publication avec les classes CSS
        pub_class = pub.get('class', [])  
        if "inproceedings" in pub_class:
            pub_type = "Conférence"
        elif "article" in pub_class:
            pub_type = "Journal"
        elif "book" in pub_class or "bookchapter" in pub_class:
            pub_type = "Livre"
        elif "phdthesis" in pub_class or "mastersthesis" in pub_class:
            pub_type = "Thèse"
        else:
            pub_type = "Autre"

        # ✅ Ajouter la publication à la liste
        publications.append({
            'Type': pub_type,
            'Intitulé': title,
            'Revue': venue,
            'Date': year,
            'Lien': link
        })

    return publications

# ✅ Test avec un chercheur DBLP
dblp_id = "160/6929"  # Remplace avec un vrai ID
publications = get_dblp_publications(dblp_id)

# ✅ Enregistrer dans un fichier Excel
if publications:
    df = pd.DataFrame(publications)
    df.to_excel("publications.xlsx", index=False)
    print("✅ Données enregistrées dans 'publications.xlsx' avec succès !")
