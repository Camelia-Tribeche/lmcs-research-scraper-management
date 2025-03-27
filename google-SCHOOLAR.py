from scholarly import scholarly
from scholarly import ProxyGenerator
import os
import pandas as pd
import time
from datetime import datetime

# Set up proxy generator
pg = ProxyGenerator()
scholarly.use_proxy(pg, pg)

# Define author(s) and column keys
author_names = ['Si Tayeb, Fatima']  
keys = ['auteur', 'titre', 'type_publication', 'details_publication', 'lien', 
        'nombre_citations', 'co_auteurs', 'date_publication', 'date_issue', 
        'citations_verifiees']

def search_author_with_retry(name, max_retries=3):
    for i in range(max_retries):
        try:
            print(f"Tentative de recherche pour {name} (essai {i+1}/{max_retries})")
            search_query = scholarly.search_author(name)
            authors = []
            # Collect all possible matches
            for author in search_query:
                authors.append(author)
                if len(authors) >= 5:  # Limit to first 5 matches
                    break
            
            if authors:
                # Print all found authors for verification
                print("\nAuteurs trouvés:")
                for idx, author in enumerate(authors):
                    print(f"{idx + 1}. {author['name']} - {author.get('affiliation', 'Affiliation inconnue')}")
                
                # For now, use the first match
                return authors[0]
            
            time.sleep(2)
        except Exception as e:
            print(f"Erreur lors de la recherche (essai {i+1}): {str(e)}")
            time.sleep(3)
    
    raise Exception(f"Impossible de trouver l'auteur après {max_retries} essais")

# Define Excel file name
excel_file = 'publications_academiques_verifiees.xlsx'

# Check if file exists
if os.path.exists(excel_file):
    df = pd.read_excel(excel_file)
else:
    df = pd.DataFrame(columns=keys)

# Start extracting data
for name in author_names:
    try:
        author = search_author_with_retry(name)
        print(f"\nExtraction des données pour: {author['name']}")
        
        author = scholarly.fill(author, sections=['publications'])
        pubs = author['publications']
        
        new_pubs = []
        for pub in pubs:
            try:
                pub = scholarly.fill(pub)
                time.sleep(2)  # Delay between requests
                
                # Extract publication type and details
                bib = pub.get('bib', {})
                
                # Determine publication type
                if 'journal' in bib:
                    pub_type = "Journal"
                    venue = bib.get('journal', 'N/A')
                else:
                    pub_type = "Conférence"
                    venue = bib.get('venue', 'N/A')
                
                # Extract dates
                pub_date = bib.get('pub_year', '')
                issue_date = bib.get('issue_date', '')
                
                # Build details string
                details_parts = []
                if pub_type == "Journal":
                    if bib.get('volume'):
                        details_parts.append(f"Volume: {bib['volume']}")
                    if bib.get('pages'):
                        details_parts.append(f"Pages: {bib['pages']}")
                else:
                    details_parts.append(f"Lieu: {venue}")
                    
                details = ", ".join(details_parts)
                
                # Get co-authors
                co_authors = bib.get('author', '').split(' and ')
                co_authors = [author for author in co_authors if author.lower() != name.lower()]
                
                # Create publication record
                pub_res = {
                    "auteur": name,
                    "titre": bib.get('title', ''),
                    "type_publication": pub_type,
                    "details_publication": details,
                    "lien": pub.get('pub_url', '') or pub.get('eprint_url', ''),
                    "nombre_citations": pub.get('num_citations', 0),
                    "co_auteurs": ', '.join(co_authors),
                    "date_publication": pub_date,
                    "date_issue": issue_date,
                    "citations_verifiees": "À vérifier"  # Marqueur pour vérification manuelle
                }
                
                new_pubs.append(pub_res)
                print(f"Publication extraite: {bib.get('title', '')[:50]}...")
                
            except Exception as e:
                print(f"Erreur lors de l'extraction d'une publication: {str(e)}")
                continue
        
        if new_pubs:
            # Remove duplicates based on title
            existing_titles = set(df['titre'].str.lower())
            new_pubs = [pub for pub in new_pubs 
                       if pub['titre'].lower() not in existing_titles]
            
            if new_pubs:
                df = pd.concat([df, pd.DataFrame(new_pubs)], ignore_index=True)
                df.to_excel(excel_file, index=False)
                print(f"\n{len(new_pubs)} nouvelles publications ajoutées pour {name}")
            else:
                print("\nAucune nouvelle publication à ajouter")
                
    except Exception as e:
        print(f"\nErreur lors du traitement de l'auteur {name}: {str(e)}")
        continue

print(f"\nDonnées sauvegardées dans {excel_file}")
print("\nNOTE: Veuillez vérifier manuellement les nombres de citations et les dates")