import requests
from bs4 import BeautifulSoup
import pandas as pd

# 🔹 Remplace avec l'URL DBLP du chercheur
profile_url = "https://dblp.org/pid/25/6743.html"

def scrape_researcher_data(profile_url):
    """Récupère les informations du chercheur et ses publications depuis DBLP"""
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(profile_url, headers=headers)
    
    if response.status_code != 200:
        print("❌ Erreur lors de l'accès à la page DBLP.")
        return None, None

    soup = BeautifulSoup(response.text, "html.parser")

    # 🔹 Récupération du nom complet
    full_name = soup.find("h1").text.strip() if soup.find("h1") else "Inconnu"

    # Séparer nom & prénom intelligemment
    name_parts = full_name.split()
    last_name = name_parts[-1] if len(name_parts) > 1 else full_name
    first_name = " ".join(name_parts[:-1]) if len(name_parts) > 1 else ""

    # 🔹 Récupération des publications
    publications = []
    for i, entry in enumerate(soup.find_all("li", class_="entry")):  # Prendre toutes les publications
        title = entry.find("span", class_="title").text.strip()
        
        year = entry.find("span", class_="year")
        year = year.text.strip() if year else "N/A"

        venue = entry.find("span", class_="venue")
        venue = venue.text.strip() if venue else "N/A"

        link_tag = entry.find("a", class_="drop-down")
        link = link_tag["href"] if link_tag else "N/A"
        
        # Déterminer si c'est un article de journal ou une conférence
        pub_type = "Journal" if "journal" in venue.lower() else "Conférence"

        publications.append([i + 1, pub_type, title, venue, year, link])

    return (full_name, first_name, last_name, profile_url, publications)

# 🔍 Scraper les données DBLP
full_name, first_name, last_name, profile_url, publications = scrape_researcher_data(profile_url)

# ✅ Création des DataFrames avec la structure de la base de données
chercheurs_df = pd.DataFrame([[1, last_name, first_name, "", "", "", ""]],
                             columns=["id", "nom", "prénom", "établissement", "grade", "email", "numéro"])

publications_df = pd.DataFrame(publications,
                               columns=["id", "type", "intitulé", "revue", "date", "lien"])

chercheurs_publications_df = pd.DataFrame([[1, pub[0]] for pub in publications],
                                          columns=["chercheur_id", "publication_id"])

# 📥 Sauvegarde des données dans Excel
with pd.ExcelWriter("dblp_researcher_data.xlsx") as writer:
    chercheurs_df.to_excel(writer, sheet_name="chercheurs", index=False)
    publications_df.to_excel(writer, sheet_name="publications", index=False)
    chercheurs_publications_df.to_excel(writer, sheet_name="chercheurs_publications", index=False)

print("✅ Données sauvegardées dans 'dblp_researcher_data.xlsx' avec succès !")
