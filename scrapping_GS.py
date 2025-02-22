from scholarly import scholarly
from scholarly import ProxyGenerator
import os
import pandas as pd
import time

# Set up proxy generator
pg = ProxyGenerator()
scholarly.use_proxy(pg, pg)

# Define author(s) and column keys
author_names = ['Fatima benbouzid-si tayeb']  # Modify this list with new authors
keys = ['auteur', 'titre', 'type_publication', 'source', 'volume', 'nombre_pages',
        'nombre_citations', 'annee_publication', 'éditeur', 'lien']

# Define Excel file name
excel_file = 'publications_GS.xlsx'

# Load existing data if file exists
if os.path.exists(excel_file):
    df = pd.read_excel(excel_file, dtype=str)
else:
    df = pd.DataFrame(columns=keys)

# Start extracting data
for author_name in author_names:
    try:
        # Search for the author and get the first result
        search_query = scholarly.search_author(author_name)
        try:
            author = next(search_query)
        except StopIteration:
            print(f"Auteur non trouvé: {author_name}")
            continue

        print(f"Extraction des données pour: {author['name']}")

        # Add delay to avoid rate limits
        time.sleep(2)

        author = scholarly.fill(author, sections=['publications'])
        pubs = author['publications']

        # Check for existing publications to avoid duplicates
        existing_titles = set(df[df['auteur'] == author_name]['titre'])

        new_pubs = []
        for pub in pubs:
            try:
                pub = scholarly.fill(pub)
                time.sleep(2)  # Delay between requests

                title = pub['bib'].get('title', 'non_disponible') or 'non_disponible'
                if title in existing_titles:
                    continue  # Skip already saved publications

                # Extract source and determine publication type
                source = pub['bib'].get('journal', 'non_disponible') or pub['bib'].get('conference', 'non_disponible') or 'non_disponible'
                if "Revue" in source:
                    pub_type = "Journal"
                elif "Conférence" in source:
                    pub_type = "Conférence"
                else:
                    pub_type = "non_disponible"

                # Extract volume and page details
                volume = pub['bib'].get('volume', 'non_disponible') or 'non_disponible'
                nombre_pages = pub['bib'].get('pages', 'non_disponible') or 'non_disponible'

                # Extract other publication details
                pub_res = {
                    "auteur": author_name,
                    "titre": title,
                    "type_publication": pub_type,
                    "source": source,
                    "volume": volume,
                    "nombre_pages": nombre_pages,
                    "nombre_citations": pub.get('num_citations', 'non_disponible') or 'non_disponible',
                    "annee_publication": pub['bib'].get('pub_year', 'non_disponible') or 'non_disponible',
                    "éditeur": pub['bib'].get('publisher', 'non_disponible') or 'non_disponible',
                    "lien": pub.get('pub_url', 'non_disponible') or pub.get('eprint_url', 'non_disponible') or 'non_disponible'
                }

                new_pubs.append(pub_res)
                print(f"Publication extraite: {title[:50]}...")

            except Exception as e:
                print(f"Erreur lors de l'extraction d'une publication: {str(e)}")
                continue

        # Append new data and save to Excel
        if new_pubs:
            df = pd.concat([df, pd.DataFrame(new_pubs)], ignore_index=True)
            df.fillna("non_disponible", inplace=True)  # Ensure no empty cells
            df.replace("", "non_disponible", inplace=True)  # Replace empty strings with 'non_disponible'
            df.to_excel(excel_file, index=False)
            print(f"{len(new_pubs)} nouvelles publications ajoutées pour {author_name}")

    except Exception as e:
        print(f"Erreur lors du traitement de l'auteur {author_name}: {str(e)}")
        continue

print("Données sauvegardées avec succès dans", excel_file)