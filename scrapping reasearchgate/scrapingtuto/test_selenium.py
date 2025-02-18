from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import pandas as pd

# Configuration automatique de ChromeDriver
service = Service(ChromeDriverManager().install())
browser = webdriver.Chrome(service=service)

# Ouvrir directement la page de recherche de ResearchGate avec la requête "Machine Learning"
search_query = 'https://www.researchgate.net/search/publications?q=machine%20learning'
browser.get(search_query)

# Attendre que la page se charge
time.sleep(5)

# Vérifier si la page s'est bien ouverte
assert "ResearchGate" in browser.title

# Extraire les titres des publications
publication_titles = []

# Identifier les éléments contenant les titres des publications
publications = browser.find_elements(By.CLASS_NAME, 'nova-legacy-v-publication-item__title')

# Ajouter les titres à la liste
for pub in publications:
    publication_titles.append(pub.text)

# Fermer le navigateur après extraction
browser.quit()

# Sauvegarder les résultats dans un fichier Excel
FILE_PATH_FOLDER = r"C:\Users\DM\Documents\projet2cp(tests)\bddEXC.xlsx"

# Convertir la liste en DataFrame
df = pd.DataFrame(publication_titles, columns=["Titre de la publication"])

# Sauvegarder dans un fichier Excel
df.to_excel(FILE_PATH_FOLDER, index=False)

print("Données enregistrées avec succès dans", FILE_PATH_FOLDER)
