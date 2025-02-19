from scholarly import scholarly
from scholarly import ProxyGenerator
import os
import pandas as pd

# Set up proxy generator
pg = ProxyGenerator()
scholarly.use_proxy(pg, pg)

# Define author(s) and column keys
author_names = ['Mouloud Koudil']
keys = ['author', 'title', 'num_citations', 'number_of_co_authors', 'pub_year']
for year in range(2000, 2023):  # Adds columns for citations per year
    keys.append(f'{year}')

# Define Excel file name
excel_file = 'pubs.xlsx'

# Check if the file exists, and load it if it does
if os.path.exists(excel_file):
    df = pd.read_excel(excel_file)
else:
    df = pd.DataFrame(columns=keys)

# Start extracting data
for name in author_names:
    author = next(scholarly.search_author(name))
    author = scholarly.fill(author, sections=['publications'])
    pubs = author['publications']

    # Check for existing author publications in the file
    author_pubs_in_file = df[df['author'] == name]
    num_author_pubs_in_file = len(author_pubs_in_file)

    # If all publications are already recorded, skip
    if num_author_pubs_in_file >= len(pubs):
        continue

    new_pubs = []
    for i, pub in enumerate(pubs):
        if i < num_author_pubs_in_file:
            continue

        pub = scholarly.fill(pub)
        if len(author_pubs_in_file[author_pubs_in_file['title'] == pub['bib']['title']]) > 0:
            continue

        # Extract publication details
        pub_res = {
            "author": name,
            "title": pub['bib']['title'],
            "num_citations": pub.get('num_citations', 0),
            "number_of_co_authors": len(pub['bib'].get('author', '').split(' and ')) - 1 if 'author' in pub['bib'] else '',
            "pub_year": pub['bib'].get('pub_year', '')
        }

        # Add citation count for each year
        for year in range(2000, 2023):
            pub_res[f'{year}'] = pub['cites_per_year'].get(year, '')

        new_pubs.append(pub_res)

    # Append new data and save to Excel
    if new_pubs:
        df = pd.concat([df, pd.DataFrame(new_pubs)], ignore_index=True)
        df.to_excel(excel_file, index=False)

print("Data successfully saved to", excel_file)