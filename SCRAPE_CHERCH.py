from scholarly import scholarly, ProxyGenerator
import pandas as pd
import os

# Set up proxy generator (prevents getting blocked)
pg = ProxyGenerator()
scholarly.use_proxy(pg, pg)

# List of researchers to search for
author_names = ['zaouche khelil']  # Modify this list with new researchers

# Define the Excel file name
excel_file = 'chercheurs.xlsx'

# Define column names
columns = ["chercheur", "h_index", "profile_link"]

# Check if the file exists and load existing data
if os.path.exists(excel_file):
    df = pd.read_excel(excel_file, dtype=str)
else:
    df = pd.DataFrame(columns=columns)

print("Existing DataFrame Columns:", df.columns.tolist())

# Convert existing chercheur names to a set (for duplicate check)
existing_authors = set(df["chercheur"]) if not df.empty else set()

# Start extracting data
new_researchers = []
for author_name in author_names:
    if author_name in existing_authors:
        print(f"⚠️ Auteur déjà présent: {author_name}, SKIPPING...")
        continue  # Skip if author already exists

    try:
        # Search for the author
        search_query = scholarly.search_author(author_name)
        try:
            author = next(search_query)  # Get the first search result
        except StopIteration:
            print(f"Auteur non trouvé: {author_name}")
            continue

        print(f"Extraction des données pour: {author['name']}")

        # 🔥 FORCE Google Scholar to give us FULL author details
        author = scholarly.fill(author)  

        # Extract H-Index (FORCED update)
        h_index = author.get('hindex', 'N/A')

        # Extract Profile Link
        profile_link = f"https://scholar.google.com/citations?user={author['scholar_id']}"

        # Store the data
        researcher_data = {
            "chercheur": author_name,  # 🔥 NOW INCLUDED IN THE FIRST COLUMN
            "h_index": h_index,  # 🔥 THIS WILL NOW WORK
            "profile_link": profile_link
        }

        new_researchers.append(researcher_data)
        print(f"✅ Data Scraped: {author_name} | H-Index = {h_index} | Profile Link = {profile_link}")

    except Exception as e:
        print(f"❌ Erreur lors du traitement de {author_name}: {str(e)}")
        continue

# Save data to Excel
if new_researchers:
    df = pd.concat([df, pd.DataFrame(new_researchers)], ignore_index=True)
    df.to_excel(excel_file, index=False)
    print(f"🔥 Données sauvegardées avec succès dans {excel_file} 🔥")

print("✅ Programme terminé avec succès.")
