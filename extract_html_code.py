import requests
from bs4 import BeautifulSoup

def get_dblp_html(dblp_id):
    url = f"https://dblp.org/pid/{dblp_id}.html"
    headers = {'User-Agent': 'Mozilla/5.0'}

    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"❌ Erreur {response.status_code} : Impossible d'accéder à {url}")
        return None

    soup = BeautifulSoup(response.text, 'html.parser')

    # ✅ Afficher tout le HTML formaté
    print(soup.prettify())

# 🔹 Test avec un chercheur DBLP
dblp_id = "160/6929"  # Remplace avec un vrai ID
get_dblp_html(dblp_id)
