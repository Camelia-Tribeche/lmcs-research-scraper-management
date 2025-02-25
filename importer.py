import pandas as pd
import pymysql

# Étape 1 : Convertir Excel en CSV
df = pd.read_excel("publications_DBLP&GS.xlsx")
csv_file = "publications.csv"
df.to_csv(csv_file, index=False, encoding="utf-8")
print("Fichier Excel converti en CSV.")

# Étape 2 : Connexion à MySQL
conn = pymysql.connect(host='localhost', user='root', password='dmmysql135@', database='publications_bdd')
cursor = conn.cursor()

# Charger le CSV
df = pd.read_csv(csv_file)

# Étape 3 : Insérer les publications et lier aux chercheurs existants
for index, row in df.iterrows():
    try:
        # Séparer l’auteur en nom et prénom
        nom, prenom = row["auteur"].split(" ", 1)
    except ValueError:
        print(f" Erreur : format incorrect pour l'auteur '{row['auteur']}' à la ligne {index + 1}.")
        continue  # Passer cette ligne en cas d'erreur

    # Vérifier si l’auteur existe déjà dans la BDD
    cursor.execute("SELECT id_chercheur FROM chercheurs WHERE nom = %s AND prenom = %s", (nom, prenom))
    chercheur = cursor.fetchone()

    if chercheur:
        chercheur_id = chercheur[0]
    else:
        # Insérer le chercheur s'il n'existe pas
        cursor.execute("INSERT INTO chercheurs (nom, prenom) VALUES (%s, %s)", (nom, prenom))
        conn.commit()
        chercheur_id = cursor.lastrowid

    # Insérer la publication
    cursor.execute("""
        INSERT INTO publications (titre, type_publication, source, volume, nombre_pages, nombre_citations, annee_publication, editeur, lien)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (row["titre"], row["type_publication"], row["source"], row["volume"], row["nombre_pages"],
          row["nombre_citations"], row["annee_publication"], row["editeur"], row["lien"]))
    conn.commit()

    publication_id = cursor.lastrowid  # Récupérer l'ID de la publication insérée

    # Lier le chercheur à la publication dans la table intermédiaire
    cursor.execute("INSERT INTO chercheurs_publications (id_chercheur, id_publication) VALUES (%s, %s)", (chercheur_id, publication_id))
    conn.commit()

# Fermeture de la connexion
cursor.close()
conn.close()
print("Import terminé avec succès !")
