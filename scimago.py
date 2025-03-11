import requests
from bs4 import BeautifulSoup
from urllib.parse import quote
import pandas as pd
import os  # 🔥 Import to check if the file exists

# 🔥 ENTER THE EXACT JOURNAL NAME YOU WANT TO SEARCH
journal_name = "Computers and Industrial Engineering"  # Change this as needed

# 🔥 SCIMAGO SEARCH URL
SCIMAGO_SEARCH_URL = "https://www.scimagojr.com/journalsearch.php?q="

def get_scimago_data(journal_title):
    """Search Scimago for a journal and scrape its Scope, Coverage, Category, and Ranking."""
    search_url = SCIMAGO_SEARCH_URL + quote(journal_title)
    
    headers = {"User-Agent": "Mozilla/5.0"}
    
    # 🔥 Get the search results page
    response = requests.get(search_url, headers=headers)
    if response.status_code != 200:
        print(f"❌ Failed to fetch search results for: {journal_title}")
        return ["N/A"] * 6  # Adjusted for new columns
    
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 🔥 Extract all journal result links
    journal_links = soup.select("div.search_results a")
    
    if not journal_links:
        print(f"⚠️ No journals found in search results for: {journal_title}")
        return ["N/A"] * 6
    
    # 🔥 Find the exact match
    exact_match = None
    for link in journal_links:
        span = link.find("span", class_="jrnlname")
        if span and span.text.strip().lower() == journal_title.lower():
            exact_match = link
            break
    
    if not exact_match:
        print(f"⚠️ No exact match found for: {journal_title}")
        return ["N/A"] * 6
    
    # 🔥 Extract the journal link
    journal_link = "https://www.scimagojr.com/" + exact_match["href"]
    print(f"🔗 Found exact match: {journal_title} - {journal_link}")
    
    # 🔥 Fetch the journal's detailed page
    response = requests.get(journal_link, headers=headers)
    if response.status_code != 200:
        print("❌ Failed to fetch journal page.")
        return ["N/A"] * 6
    
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 🔥 Extract Scope
    scope = "N/A"
    scope_section = soup.find("div", class_="fullwidth")
    if scope_section:
        scope_text = scope_section.get_text(separator=" ", strip=True)
        scope = scope_text.replace("Scope", "").strip()

    # 🔥 Extract Coverage
    coverage = "N/A"
    coverage_heading = soup.find("h2", string="Coverage")
    if coverage_heading:
        coverage_p = coverage_heading.find_next("p")
        if coverage_p:
            coverage = coverage_p.get_text(strip=True)

    # 🔥 Extract Best Ranking & Category
    best_ranking = "N/A"
    best_category = "N/A"
    
    ranking_table = soup.find("table")  # Locate the ranking table
    if ranking_table:
        rows = ranking_table.find_all("tr")
        highest_q = None
        for row in rows:
            columns = row.find_all("td")
            if len(columns) >= 3:
                category = columns[0].get_text(strip=True)  # Extract category
                quartile = columns[2].get_text(strip=True)  # Extract ranking
                
                if quartile.startswith("Q"):
                    quartile_value = int(quartile[1])
                    if highest_q is None or quartile_value < highest_q:
                        highest_q = quartile_value
                        best_ranking = quartile
                        best_category = category  # Store category separately

    print(f"✅ {journal_title}: Scope: {scope} | Coverage: {coverage} | Thematique: {best_category} | Classement: {best_ranking} | {journal_link}")
    return [journal_title, coverage, scope, best_category, best_ranking, journal_link]  # 🔥 Adjusted for new columns

# 🔥 Scrape data for the given journal
data = get_scimago_data(journal_name)

# 🔥 Define the file path
file_path = "journal_data.xlsx"

# 🔥 Create DataFrame with correct column order
df = pd.DataFrame([data], columns=["nom_journal", "periode", "scope", "thematique", "classement", "Lien"])

# 🔥 Check if file exists to decide whether to write headers
if os.path.exists(file_path):
    df.to_excel(file_path, mode="a", index=False, header=False)  # Append WITHOUT headers
else:
    df.to_excel(file_path, index=False)  # Create new file WITH headers

print("🔥 Data saved successfully in journal_data.xlsx 🔥")
