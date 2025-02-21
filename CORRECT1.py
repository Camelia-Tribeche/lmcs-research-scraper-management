from scholarly import scholarly
from scholarly import ProxyGenerator
import os
import pandas as pd
import time

# Set up proxy generator
pg = ProxyGenerator()
scholarly.use_proxy(pg, pg)

# Define author(s) and column keys
author_names = ['Si Tayeb, Fatima']  # Make sure the name is exactly as it appears in Google Scholar
keys = ['auteur', 'titre', 'type_publication', 'details_publication', 'lien', 
        'nombre_citations', 'co_auteurs', 'annee_publication', 'citations_par_annee']

# Define Excel file name
excel_file = 'publications_academiques.xlsx'

# Check if the file exists, and load it if it does
if os.path.exists(excel_file):
    df = pd.read_excel(excel_file)
else:
    df = pd.DataFrame(columns=keys)

# Start extracting data
for name in author_names:
    try:
        # Search for the author and get the first result
        search_query = scholarly.search_author(name)
        try:
            author = next(search_query)
        except StopIteration:
            print(f"Auteur non trouvé: {name}")
            print("Essayez de vérifier l'orthographe exacte du nom sur Google Scholar")
            continue

        print(f"Extraction des données pour: {author['name']}")
        
        # Add a delay to avoid hitting rate limits
        time.sleep(2)
        
        author = scholarly.fill(author, sections=['publications'])
        pubs = author['publications']
        
        # Check for existing author publications in the file
        author_pubs_in_file = df[df['auteur'] == name]
        num_author_pubs_in_file = len(author_pubs_in_file)
        
        # If all publications are already recorded, skip
        if num_author_pubs_in_file >= len(pubs):
            print(f"Toutes les publications de {name} sont déjà enregistrées")
            continue
            
        new_pubs = []
        for i, pub in enumerate(pubs):
            if i < num_author_pubs_in_file:
                continue
                
            try:
                pub = scholarly.fill(pub)
                time.sleep(2)  # Add delay between publication requests
                
                if len(author_pubs_in_file[author_pubs_in_file['titre'] == pub['bib']['title']]) > 0:
                    continue
                    
                # Determine publication type and details
                pub_type = "Journal" if pub['bib'].get('journal', '') else "Conférence"
                
                if pub_type == "Journal":
                    details = f"Volume: {pub['bib'].get('volume', 'N/A')}, Pages: {pub['bib'].get('pages', 'N/A')}"
                else:
                    details = f"Lieu: {pub['bib'].get('venue', 'N/A')}, Date: {pub['bib'].get('pub_year', 'N/A')}"
                    
                # Get co-authors list
                co_authors = pub['bib'].get('author', '').split(' and ')
                co_authors = [author for author in co_authors if author != name]
                
                # Extract publication details
                pub_res = {
                    "auteur": name,
                    "titre": pub['bib']['title'],
                    "type_publication": pub_type,
                    "details_publication": details,
                    "lien": pub.get('pub_url', '') or pub.get('eprint_url', ''),
                    "nombre_citations": pub.get('num_citations', 0),
                    "co_auteurs": ', '.join(co_authors),
                    "annee_publication": pub['bib'].get('pub_year', ''),
                    "citations_par_annee": str(pub.get('cites_per_year', {}))
                }
                
                new_pubs.append(pub_res)
                print(f"Publication extraite: {pub['bib']['title'][:50]}...")
                
            except Exception as e:
                print(f"Erreur lors de l'extraction d'une publication: {str(e)}")
                continue
            
        # Append new data and save to Excel
        if new_pubs:
            df = pd.concat([df, pd.DataFrame(new_pubs)], ignore_index=True)
            df.to_excel(excel_file, index=False)
            print(f"{len(new_pubs)} nouvelles publications ajoutées pour {name}")
            
    except Exception as e:
        print(f"Erreur lors du traitement de l'auteur {name}: {str(e)}")
        continue

print("Données sauvegardées avec succès dans", excel_file)