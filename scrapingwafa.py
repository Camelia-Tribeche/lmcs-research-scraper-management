import requests
from bs4 import BeautifulSoup
import pandas as pd
import sys
sys.stdout.reconfigure(encoding='utf-8')

def get_researcher_publications(name):
    """Finds DBLP profile and scrapes the researcher's publications."""
    headers = {'User-Agent': 'Mozilla/5.0'}

    # Step 1: Find the researcher's DBLP profile
    search_url = f"https://dblp.org/search?q={name.replace(' ', '%20')}"
    response = requests.get(search_url, headers=headers)
    if response.status_code != 200:
        print(f"❌ Error {response.status_code}: Cannot access DBLP search.")
        return None

    soup = BeautifulSoup(response.text, 'html.parser')
    result_list = soup.find('ul', class_='result-list')
    if not result_list:
        print("❌ No results found on DBLP.")
        return None

    author_link = result_list.find('a', itemprop='url')
    if not author_link or 'href' not in author_link.attrs:
        print("❌ No author profile found.")
        return None

    author_url = author_link['href']
    if not author_url.startswith("https://dblp.org"):
        author_url = "https://dblp.org" + author_url  # Ensure full URL
    print(f"✅ Found DBLP profile: {author_url}")

    # Step 2: Scrape publications from the author's page
    response = requests.get(author_url, headers=headers)
    if response.status_code != 200:
        print(f"❌ Error {response.status_code}: Cannot access {author_url}")
        return None

    soup = BeautifulSoup(response.text, 'html.parser')
    publ_section = soup.find('div', id='publ-section', class_='section')
    if not publ_section:
        print("❌ No 'publ-section' found.")
        return None

    publications = []
    current_year = "Unknown"

    for element in publ_section.find_all('li'):
        if 'year' in element.get('class', []):  # Detects year elements
            current_year = element.text.strip()
        elif 'entry' in element.get('class', []):  # Detects publication entries
            title_tag = element.find('span', class_='title')
            title = title_tag.text.strip() if title_tag else "Unknown Title"

            # Extract DOI / Link
            link_tag = element.find('a', href=True)
            link = link_tag['href'] if link_tag else "No Link"

            # Extract number of pages
            pages_tag = element.find('span', class_='publ-pages')
            pagination_tag = element.find('span', itemprop='pagination')
            pages = pagination_tag.text.strip() if pagination_tag else (pages_tag.text.strip() if pages_tag else "Unknown")

            # Calculate page range difference if it's in format "X-Y"
            num_pages = "Unknown"
            if "-" in pages:
                try:
                    start_page, end_page = map(int, pages.split("-"))
                    num_pages = f"{pages} ({end_page - start_page +1} pages)"
                except ValueError:
                    num_pages = pages  # Keep original value if conversion fails
            else:
                num_pages = pages

            # Extract co-authors
            co_authors = [a.text.strip() for a in element.find_all('span', itemprop='author')]
            co_authors = ", ".join(co_authors) if co_authors else "Unknown"

            # Extract publication details (conference/journal)
            details_tag = element.find('cite')
            details_publication = details_tag.text.strip() if details_tag else "Unknown"

            # Extract number of citations (if available)
            citations_tag = element.find('span', class_='citations')
            nombre_citations = citations_tag.text.strip() if citations_tag else "Not Available"

            # Extract publication date (if available)
            date_tag = element.find('span', class_='date')
            date_issue = date_tag.text.strip() if date_tag else "Unknown"

            # Extract Journal / Conference Name
            venue_name = "Unknown"
            venue_tag = element.find('span', itemprop='itemListElement')
            if venue_tag:
                venue_link = venue_tag.find('a', itemprop='item')
                if venue_link:
                    venue_name = venue_link.find('span', itemprop='name').text.strip()

            # Identify publication type
            pub_class = element.get('class', [])
            if "inproceedings" in pub_class:
                pub_type = "Conference"
            elif "article" in pub_class:
                pub_type = "Journal"
            elif "book" in pub_class or "bookchapter" in pub_class:
                pub_type = "Book"
            elif "phdthesis" in pub_class or "mastersthesis" in pub_class:
                pub_type = "Thesis"
            else:
                pub_type = "Journal"

            publications.append({
                'Researcher': name,
                'Title': title,
                'Publication Type': pub_type,
                'Year': current_year,
                'Co-Authors': co_authors,
                'Link': link,
                'Venue': venue_name,
                'Pages': num_pages,  # Updated to include number of pages calculation
                'Number of Citations': nombre_citations,
                'Date Issue': date_issue
            })

    return publications

# ---- Test the function ----
researcher_name = "koudil"
publications = get_researcher_publications(researcher_name)

# Save to Excel
if publications:
    df = pd.DataFrame(publications)
    df.to_excel(f"{researcher_name}_publications.xlsx", index=False)
    print(f"✅ Publications saved to {researcher_name}_publications.xlsx")
else:
    print("❌ No publications found.")
