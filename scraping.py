import requests
from bs4 import BeautifulSoup
import pandas as pd

def get_dblp_researcher_publications(dblp_id):
    url = f"https://dblp.org/pid/{dblp_id}.html"
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    # Send HTTP request
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"❌ Error {response.status_code}: Cannot access {url}")
        return None

    soup = BeautifulSoup(response.text, 'html.parser')

    # Find the publication section
    publ_section = soup.find('div', id='publ-section', class_='section')
    if not publ_section:
        print("❌ No 'publ-section' found.")
        return None

    # Extract researcher name
    researcher_header = soup.find('header', id='headline')
    researcher_name = researcher_header.find('h1').text.strip() if researcher_header else "Unknown Researcher"

    publications = []
    current_year = "Unknown"

    # Iterate through all elements inside the publication section
    for element in publ_section.find_all(['li']):
        if 'year' in element.get('class', []):  # Year element
            current_year = element.text.strip()
        elif 'entry' in element.get('class', []):  # Publication entry
            # Extract title
            title_tag = element.find('span', class_='title')
            title = title_tag.text.strip() if title_tag else "Unknown Title"

            # Extract DOI link
            link_tag = element.find('a', href=True)
            link = link_tag['href'] if link_tag else "No Link"

            # Add data to the list
            publications.append({
                'Researcher': researcher_name,
                'Title': title,
                'Year': current_year,
                'Link': link
            })

    return publications

# Example DBLP ID (Replace with a valid DBLP ID)
dblp_id = "50/5791"  # Change this to the actual DBLP ID
publications = get_dblp_researcher_publications(dblp_id)

# Save to Excel if data exists
if publications:
    df = pd.DataFrame(publications)
    df.to_excel("researcher_publications.xlsx", index=False)
    print("✅ Data saved to 'researcher_publications.xlsx' successfully!")

    # Display results
    for pub in publications:
        print(f"{pub['Researcher']} | {pub['Year']} | {pub['Title']}")
        print(f"🔗 {pub['Link']}\n")
else:
    print("❌ No publications found.")