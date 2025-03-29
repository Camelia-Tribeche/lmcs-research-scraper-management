import requests
from bs4 import BeautifulSoup
from urllib.parse import quote
import pandas as pd
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
import time

def generate_class_id(source, ranking, pub_id):
    last_part = pub_id.split("_")[-1]
    rank_abbr = ranking if ranking != "non_disponible" else "X"
    return f"{source}_{rank_abbr}_{last_part}"

def get_scimago_data(journal_title, pub_id):
    SCIMAGO_SEARCH_URL = "https://www.scimagojr.com/journalsearch.php?q="
    search_url = SCIMAGO_SEARCH_URL + quote(journal_title)
    headers = {"User-Agent": "Mozilla/5.0"}

    response = requests.get(search_url, headers=headers)
    if response.status_code != 200:
        return None

    soup = BeautifulSoup(response.text, 'html.parser')
    journal_links = soup.select("div.search_results a")
    if not journal_links:
        return None

    exact_match = next((link for link in journal_links if link.find("span", class_="jrnlname").text.strip().lower() == journal_title.lower()), None)
    if not exact_match:
        return None

    journal_link = "https://www.scimagojr.com/" + exact_match["href"]
    response = requests.get(journal_link, headers=headers)
    if response.status_code != 200:
        return None

    soup = BeautifulSoup(response.text, 'html.parser')

    scope = "non_disponible"
    scope_section = soup.find("div", class_="fullwidth")
    if scope_section:
        scope_text = scope_section.get_text(separator=" ", strip=True)
        scope = scope_text.replace("Scope", "").strip()

    periode = "non_disponible"
    coverage_heading = soup.find("h2", string="Coverage")
    if coverage_heading:
        coverage_p = coverage_heading.find_next("p")
        if coverage_p:
            periode = coverage_p.get_text(strip=True)

    best_ranking = "non_disponible"
    thematique = "non_disponible"

    ranking_table = soup.find("table")
    if ranking_table:
        rows = ranking_table.find_all("tr")
        highest_q = None
        for row in rows:
            columns = row.find_all("td")
            if len(columns) >= 3:
                category = columns[0].get_text(strip=True)
                quartile = columns[2].get_text(strip=True)

                if quartile.startswith("Q"):
                    quartile_value = int(quartile[1])
                    if highest_q is None or quartile_value < highest_q:
                        highest_q = quartile_value
                        best_ranking = quartile
                        thematique = category

    class_id = generate_class_id("SM", best_ranking, pub_id)

    return [class_id, best_ranking, journal_link, "journal", "Scimago", thematique, scope, periode]

def get_core_data(conf_name, pub_id):
    options = Options()
    options.add_argument("--headless")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    url = "https://portal.core.edu.au/conf-ranks/"
    driver.get(url)
    time.sleep(3)

    search_input = driver.find_element(By.NAME, "search")
    search_input.clear()
    search_input.send_keys(conf_name)
    search_input.send_keys(Keys.RETURN)
    time.sleep(4)

    rows = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
    if not rows:
        driver.quit()
        return None

    for row in rows:
        cols = row.find_elements(By.TAG_NAME, "td")
        if len(cols) >= 9 and (conf_name.lower() == cols[0].text.strip().lower() or conf_name.lower() == cols[1].text.strip().lower()):
            classement = cols[3].text.strip() if cols[3].text.strip().lower() not in ["unranked", "none", "n/a", ""] else "non_disponible"
            lien_classement = "https://portal.core.edu.au" + row.get_attribute("onclick").split("navigate('")[1].split("')")[0] if "navigate('" in row.get_attribute("onclick") else "non_disponible"

            thematique = "non_disponible"
            if lien_classement != "non_disponible":
                try:
                    driver.execute_script("window.open('');")
                    driver.switch_to.window(driver.window_handles[1])
                    driver.get(lien_classement)
                    time.sleep(2)

                    detail_soup = BeautifulSoup(driver.page_source, "html.parser")
                    field_tag = detail_soup.find(string=lambda t: "Field Of Research:" in t)
                    if field_tag:
                        raw_thematique = field_tag.strip().split("Field Of Research:")[1].strip()
                        thematique = raw_thematique.split("-", 1)[-1].strip() if "-" in raw_thematique else raw_thematique

                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])
                except:
                    pass

            driver.quit()
            class_id = generate_class_id("CR", classement, pub_id)

            return [class_id, classement, lien_classement, "conference", "CORE", thematique, "non_disponible", "non_disponible"]

    driver.quit()
    return None

def process_publications(file_path, output_path=None):
    """
    Process publications data from the Excel file.
    
    Args:
        file_path (str): Path to the input Excel file
        output_path (str, optional): Path for the output file. If None, will use input filename with '_updated' suffix
    
    Returns:
        str: Path to the saved output file
    """
    print("🚀 Processing started...")
    book = pd.ExcelFile(file_path)
    df_conf_journal = book.parse("conf_journal")
    df_pub_classement = book.parse("pub_classement")
    df_classement = book.parse("classement")

    total_rows = len(df_conf_journal)
    print(f"📊 Total rows in conf_journal: {total_rows}")

    for index, row in df_conf_journal.iterrows():
        pub_id, source_name, source_type = row['pub_id'], row['nom'], row['type'].lower()

        print(f"🔢 Row Index: {index}/{total_rows - 1} | Processing: {source_name} ({source_type})")

        data = get_scimago_data(source_name, pub_id) if source_type == 'journal' else get_core_data(source_name, pub_id)

        if data:
            df_conf_journal.at[index, 'thematique'] = data[5]
            df_conf_journal.at[index, 'scope'] = data[6]
            df_conf_journal.at[index, 'periode'] = data[7]

            df_pub_classement.loc[df_pub_classement['pub_id'] == pub_id,
                                  ['class_id', 'classement', 'lien_classement']] = data[0], data[1], data[2]

            # 💡 Add only if not already present!
            if not (df_classement['class_id'] == data[0]).any():
                new_row = pd.DataFrame([[data[0], data[4], data[3]]], columns=['class_id', 'nom', 'type'])
                df_classement = pd.concat([df_classement, new_row], ignore_index=True)
            else:
                 print(f"⚠️ class_id {data[0]} already exists in classement, skipping.")
            
    # Set default output path if not provided
    if output_path is None:
        output_path = file_path.replace('.xlsx', '_updated.xlsx')
    
    # 🔥 Save to output file
    with pd.ExcelWriter(output_path, engine='openpyxl', mode='w') as writer:
        for sheet in book.sheet_names:
            if sheet == "conf_journal":
                df_conf_journal.to_excel(writer, sheet_name=sheet, index=False)
            elif sheet == "pub_classement":
                df_pub_classement.to_excel(writer, sheet_name=sheet, index=False)
            elif sheet == "classement":
                df_classement.to_excel(writer, sheet_name=sheet, index=False)
            else:
                book.parse(sheet).to_excel(writer, sheet_name=sheet, index=False)

    print(f"✅ File saved as: {output_path}")
    return output_path

# This function can be called from the API endpoint
def run_classement_process(file_path, output_path=None):
    """
    Entry point for the API to call
    
    Args:
        file_path (str): Path to the input Excel file
        output_path (str, optional): Path for the output file
        
    Returns:
        str: Path to the output file
    """
    return process_publications(file_path, output_path)

# This is only executed when the script is run directly, not when imported
if __name__ == "__main__":
    # For testing/development only
    process_publications("publications_fusionnées.xlsx")