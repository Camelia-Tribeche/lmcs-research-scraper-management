import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time

def get_h_index(full_name):
    parts = full_name.split(" ", 1)
    first_name = parts[0]
    last_name = parts[1] if len(parts) > 1 else ""

    print(f"\n🔎 Searching Scopus for: {full_name} (first name: {first_name}, last name: {last_name})")

    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
    )

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    wait = WebDriverWait(driver, 20)

    def search_scopus(st1, st2, order_name):
        search_url = f"https://www.scopus.com/results/authorNamesList.uri?st1={st1}&st2={st2}"
        print(f"🌐 Attempting {order_name} search: {search_url}")
        driver.get(search_url)
        time.sleep(4)
        author_elements = driver.find_elements(By.CSS_SELECTOR, "a.docTitle")
        print(f"👀 Found {len(author_elements)} authors on {order_name} search")
        return author_elements

    # 🔎 1st try: normal order
    author_elements = search_scopus(first_name, last_name, "normal order")

    # 🔁 If no authors found, flip and search again
    if len(author_elements) == 0:
        print(f"⚠️ No results for normal order. Trying flipped order (last name first)...")
        author_elements = search_scopus(last_name, first_name, "flipped order")

    # ❌ Still nothing
    if len(author_elements) == 0:
        print(f"❌ No authors found for {full_name} in either order.")
        driver.quit()
        return "non_disponible"

    # ✅ Always take the first result
    selected_author = author_elements[0].get_attribute("href")
    print(f"➡ Opening first found profile: {selected_author}")
    driver.get(selected_author)
    time.sleep(5)
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(2)

    h_index = "non_disponible"
    try:
        h_index_section = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div[data-testid='metrics-section-h-index']"))
        )
        h_index_span = h_index_section.find_elements(By.CSS_SELECTOR, "span[data-testid='unclickable-count']")
        if h_index_span:
            h_index = h_index_span[0].text.strip()
            print(f"🌟 H-index for {full_name}: {h_index}")
        else:
            print(f"⚠️ H-index not found on profile for {full_name}")
    except Exception as e:
        print(f"⚠️ Error while retrieving H-index: {e}")

    driver.quit()
    return h_index

# ✅ Load Excel file
file_path = "publications_fusionnées.xlsx"
df = pd.read_excel(file_path, sheet_name="chercheur")

# ✅ Fetch H-index for each researcher
df["hindex"] = df["nom_complet"].apply(get_h_index)

# ✅ Save it back
with pd.ExcelWriter(file_path, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
    df.to_excel(writer, sheet_name="chercheur", index=False)

print("\n✅✅ H-index data updated in Excel.")
