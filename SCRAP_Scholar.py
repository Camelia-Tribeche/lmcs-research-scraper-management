from scholarly import scholarly, ProxyGenerator
import os
import pandas as pd
import time

# Set up proxy generator
pg = ProxyGenerator()
scholarly.use_proxy(pg, pg)

# Define author(s) and column keys
author_names = ['Artabaz saliha']  # Modify this list with new authors
keys = [
    "publication_id", "chercheur_id", "Titre_publication", "nombre_pages",
    "Volume", "Lien", "Année", "co-auteurs", "nombre_citations", "éditeur"
]

# Define Excel file name
excel_file = 'publications.xlsx'

# Load existing data if file exists
if os.path.exists(excel_file):
    df = pd.read_excel(excel_file, dtype=str)
    missing_columns = [col for col in keys if col not in df.columns]
    if missing_columns:
        for col in missing_columns:
            df[col] = "N/A"
else:
    df = pd.DataFrame(columns=keys)

print("Existing DataFrame Columns:", df.columns.tolist())

# Function to generate publication_id
def generate_publication_id(title, author, year):
    title_part = title[:3].upper() if title and len(title) >= 3 else "XXX"
    author_part = author[0].upper() if author else "X"
    year_part = str(year) if year and str(year).isdigit() else "XXXX"
    return f"{title_part}_{author_part}_{year_part}"

# Start extracting data
for author_name in author_names:
    try:
        search_query = scholarly.search_author(author_name)
        try:
            author = next(search_query)
        except StopIteration:
            print(f"Auteur non trouvé: {author_name}")
            continue

        print(f"Extraction des données pour: {author['name']}")
        time.sleep(2)

        author = scholarly.fill(author, sections=['publications'])
        pubs = author['publications']
        existing_titles = set(df[df['chercheur_id'] == author_name]['Titre_publication'])

        new_pubs = []
        for pub in pubs:
            try:
                pub = scholarly.fill(pub)
                time.sleep(2)

                title = pub['bib'].get('title', 'N/A') or 'N/A'
                if title in existing_titles:
                    continue

                year = pub['bib'].get('pub_year', 'N/A') or 'N/A'
                volume = pub['bib'].get('volume', 'N/A') or 'N/A'
                nombre_pages = pub['bib'].get('pages', 'N/A')
                if nombre_pages == "-" or not nombre_pages.strip():
                    nombre_pages = "N/A"

                # Extract co-authors exactly like your working example (fix "and" issue)
                co_authors = pub['bib'].get('author', 'N/A')
                if isinstance(co_authors, str):
                    co_authors = co_authors.replace(" and ", ", ")  # 🔥 NOW IT'S PERFECTLY FORMATTED

                # Extract nombre_citations & éditeur
                nombre_citations = pub.get('num_citations', 'N/A')  # 🔥 Number of citations
                editeur = pub['bib'].get('publisher', 'N/A') or 'N/A'  # 🔥 Publisher

                # Extract the BEST available link (so nothing is ever missing)
                lien_publication = (
                    pub.get('pub_url') or  # First, check main publication link
                    pub.get('eprint_url') or  # Check eprint (PDF) link
                    'N/A'  # Default to N/A if absolutely no link is found
                )

                # Generate publication_id
                publication_id = generate_publication_id(title, author_name, year)

                pub_res = {
                    "publication_id": publication_id,
                    "chercheur_id": author_name,
                    "Titre_publication": title,
                    "nombre_pages": nombre_pages,
                    "Volume": volume,
                    "Lien": lien_publication,  # 🔥 ENSURES A LINK IS ALWAYS FILLED
                    "Année": year,
                    "co-auteurs": co_authors,  # 🔥 PURE COMMAS, NO "AND"
                    "nombre_citations": nombre_citations,
                    "éditeur": editeur
                }

                new_pubs.append(pub_res)
                print(f"Publication extraite: {title[:50]}... (ID: {publication_id})")

            except Exception as e:
                print(f"Erreur lors de l'extraction d'une publication: {str(e)}")
                continue

        if new_pubs:
            df = pd.concat([df, pd.DataFrame(new_pubs)], ignore_index=True)
            df.fillna("N/A", inplace=True)
            df.replace("", "N/A", inplace=True)
            
            # Ensure correct column order
            df = df[keys]

            df.to_excel(excel_file, index=False)
            print(f"{len(new_pubs)} nouvelles publications ajoutées pour {author_name}")

    except Exception as e:
        print(f"Erreur lors du traitement de l'auteur {author_name}: {str(e)}")
        continue

print("Données sauvegardées avec succès dans", excel_file)
