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
excel_file = 'publications.xlsx'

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
                
                title = pub['bib'].get('title', 'N/A') or 'N/A'
                if title in existing_titles:
                    continue  # Skip already saved publications
                
                # Extract source and determine publication type
                source = pub['bib'].get('journal', 'N/A') or pub['bib'].get('conference', 'N/A') or 'N/A'
                if "Revue" in source:
                    pub_type = "Journal"
                elif "Conférence" in source:
                    pub_type = "Conférence"
                else:
                    pub_type = "N/A"

                # Extract volume and page details
                volume = pub['bib'].get('volume', 'N/A') or 'N/A'
                nombre_pages = pub['bib'].get('pages', 'N/A') or 'N/A'
                
                # Extract other publication details
                pub_res = {
                    "auteur": author_name,
                    "titre": title,
                    "type_publication": pub_type,
                    "source": source,
                    "volume": volume,
                    "nombre_pages": nombre_pages,
                    "nombre_citations": pub.get('num_citations', 'N/A') or 'N/A',
                    "annee_publication": pub['bib'].get('pub_year', 'N/A') or 'N/A',
                    "éditeur": pub['bib'].get('publisher', 'N/A') or 'N/A',
                    "lien": pub.get('pub_url', 'N/A') or pub.get('eprint_url', 'N/A') or 'N/A'
                }
                
                new_pubs.append(pub_res)
                print(f"Publication extraite: {title[:50]}...")

            except Exception as e:
                print(f"Erreur lors de l'extraction d'une publication: {str(e)}")
                continue
        
        # Append new data and save to Excel
        if new_pubs:
            df = pd.concat([df, pd.DataFrame(new_pubs)], ignore_index=True)
            df.fillna("N/A", inplace=True)  # Ensure no empty cells
            df.replace("", "N/A", inplace=True)  # Replace empty strings with 'N/A'
            df.to_excel(excel_file, index=False)
            print(f"{len(new_pubs)} nouvelles publications ajoutées pour {author_name}")

    except Exception as e:
        print(f"Erreur lors du traitement de l'auteur {author_name}: {str(e)}")
        continue

print("Données sauvegardées avec succès dans", excel_file)
