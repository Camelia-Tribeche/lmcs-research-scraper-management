import pandas as pd
import re
import os
from openpyxl import Workbook


# === 1. Fonctions générales utilisées pour les deux fusions ===
def merge_longest_value(val1, val2):
    """Garde la valeur la plus longue entre val1 et val2."""
    if pd.isna(val1) or val1 == "non_disponible":
        return val2
    if pd.isna(val2) or val2 == "non_disponible":
        return val1
    return val1 if len(val1) > len(val2) else val2

def merge_fields(val1, val2):
    """Fusionne les champs en évitant 'non_disponible'."""
    if pd.isna(val1) or val1 == "non_disponible":
        return val2
    if pd.isna(val2) or val2 == "non_disponible":
        return val1
    if val1 == val2:
        return val1
    return f"{val1} | {val2}"  # Concaténer si les valeurs sont différentes

def normalize_text(text):
    """Nettoie un texte en supprimant ponctuation, espaces et majuscules."""
    if pd.isna(text):
        return ""
    text = text.lower().strip()
    text = re.sub(r'[^a-z0-9]', '', text)  # Supprime tout sauf lettres et chiffres
    return text

def normalize_authors(authors):
    """Normalise une liste de co-auteurs en supprimant les doublons et inversions de noms."""
    if pd.isna(authors) or authors == "non_disponible":
        return set()
    author_list = re.split(r',|;', authors)
    normalized_authors = set()
    for author in author_list:
        author = re.sub(r"[^a-zA-Z\s]", "", author.strip().lower())
        parts = author.split()
        parts.sort()
        normalized_authors.add(" ".join(parts))
    return normalized_authors

def merge_co_authors(authors1, authors2):
    """Fusionne les co-auteurs en supprimant les doublons."""
    set1 = normalize_authors(authors1)
    set2 = normalize_authors(authors2)
    merged_authors = sorted(set1.union(set2))
    return ", ".join(merged_authors) if merged_authors else "non_disponible"

def fusionner_chercheurs(fichier_gs, fichier_dblp, fichier_sortie):
    """Fusionne les informations des chercheurs depuis DBLP et Google Scholar."""
    print("🔄 Fusion des chercheurs...")

    # Charger les fichiers
    df_gs = pd.read_excel(fichier_gs, sheet_name="chercheur", dtype=str)
    df_dblp = pd.read_excel(fichier_dblp, sheet_name="Chercheurs", dtype=str)

    # Corriger les espaces dans les noms de colonnes
    df_dblp.columns = df_dblp.columns.str.strip()

    # Définition des colonnes finales
    colonnes_finales = [
        "chercheur_id", "nom_complet", "mail", "tel", "diplome", "etablissement_origine",
        "qualite", "grade_recherche", "statut", "hindex", "equipe",
        "url_dblp", "url_scholar", "url_researchgate", "url_personnel"
    ]

    # Ajouter les colonnes manquantes
    for col in colonnes_finales:
        if col not in df_gs.columns:
            df_gs[col] = "non_disponible"
        if col not in df_dblp.columns:
            df_dblp[col] = "non_disponible"

    # Réorganiser les colonnes
    df_gs = df_gs[colonnes_finales]
    df_dblp = df_dblp[colonnes_finales]

    # Création d'une clé unique basée sur chercheur_id
    df_gs["fusion_key"] = df_gs["chercheur_id"].apply(normalize_text)
    df_dblp["fusion_key"] = df_dblp["chercheur_id"].apply(normalize_text)

    # === 4. Fusion des chercheurs ===
    merged_dict = {}

    # Ajouter les chercheurs de DBLP
    for _, row in df_dblp.iterrows():
        key = row["fusion_key"]
        merged_dict[key] = row.to_dict()

    # Fusionner les données de GS avec DBLP
    for _, row in df_gs.iterrows():
        key = row["fusion_key"]
        if key in merged_dict:
            for col in colonnes_finales:
                if col == "fusion_key":
                    continue
                if col == "nom_complet":
                    merged_dict[key][col] = merge_longest_value(merged_dict[key][col], row[col])
                else:
                    merged_dict[key][col] = merge_fields(merged_dict[key][col], row[col])
        else:
            merged_dict[key] = row.to_dict()

    # Création du DataFrame final et sauvegarde
    df_final = pd.DataFrame(list(merged_dict.values()))
    df_final.drop(columns=["fusion_key"], inplace=True)

    with pd.ExcelWriter(fichier_sortie, mode="a", engine="openpyxl", if_sheet_exists="replace") as writer:
        df_final.to_excel(writer, sheet_name="chercheur", index=False)

    print("✅ Fusion des chercheurs terminée !")

# === 3. Fonction pour fusionner les publications ===
def fusionner_publications(fichier_gs, fichier_dblp, fichier_sortie):
    """Fusionne les informations des publications depuis DBLP et Google Scholar."""
    print("🔄 Fusion des publications...")

    # Charger les fichiers
    df_gs = pd.read_excel(fichier_gs, sheet_name="publication", dtype=str)
    df_dblp = pd.read_excel(fichier_dblp, sheet_name="Publications", dtype=str)

    # Corriger les espaces dans les noms de colonnes
    df_dblp.columns = df_dblp.columns.str.strip()

    # Définition des colonnes finales
    colonnes_finales = [
        "publication_id", "chercheur_id", "titre_publication", "nombre_pages", "volume",
        "lien", "annee", "co_auteurs", "nombre_citations", "editeur",
        "numero_parution", "source_link"
    ]

    # Ajouter les colonnes manquantes
    for col in colonnes_finales:
        if col not in df_gs.columns:
            df_gs[col] = "non_disponible"
        if col not in df_dblp.columns:
            df_dblp[col] = "non_disponible"

    # Réorganiser les colonnes
    df_gs = df_gs[colonnes_finales]
    df_dblp = df_dblp[colonnes_finales]

    # Création d'une clé unique basée sur publication_id
    df_gs["fusion_key"] = df_gs["publication_id"].fillna("").str.strip()
    df_dblp["fusion_key"] = df_dblp["publication_id"].fillna("").str.strip()


    merged_dict = {}

    # Ajouter les publications de DBLP
    for _, row in df_dblp.iterrows():
        key = row["fusion_key"]
        if key:  # Vérifier que l'ID n'est pas vide
            merged_dict[key] = row.to_dict()

    # Fusionner avec les publications de GS
    for _, row in df_gs.iterrows():
        key = row["fusion_key"]
        if key in merged_dict:
            merged_dict[key]["co_auteurs"] = merge_co_authors(merged_dict[key]["co_auteurs"], row["co_auteurs"])
            for col in colonnes_finales:
                if col == "fusion_key" or col == "co_auteurs":
                    continue
                elif col in ["titre_publication", "chercheur_id"]:
                    merged_dict[key][col] = merge_longest_value(merged_dict[key][col], row[col])
                else:
                    merged_dict[key][col] = merge_fields(merged_dict[key][col], row[col])
        else:
            merged_dict[key] = row.to_dict()

    # Création du DataFrame final et sauvegarde
    df_final = pd.DataFrame(list(merged_dict.values()))
    df_final.drop(columns=["fusion_key"], inplace=True)

    with pd.ExcelWriter(fichier_sortie, mode="a", engine="openpyxl", if_sheet_exists="replace") as writer:
        df_final.to_excel(writer, sheet_name="publication", index=False)

    print("✅ Fusion des publications terminée !")

# === 2. Fonction pour fusionner la feuille conf_journal ===
def fusionner_conf_journal(fichier_gs, fichier_dblp, fichier_sortie):
    print("🔄 Fusion de la feuille conf_journal...")

    # Charger les fichiers avec toutes les colonnes en texte
    df_gs = pd.read_excel(fichier_gs, sheet_name="conf_journal", dtype=str)
    df_dblp = pd.read_excel(fichier_dblp, sheet_name="conf_journal", dtype=str)

    # Corriger les espaces dans les noms de colonnes
    df_dblp.columns = df_dblp.columns.str.strip()

    # Définition des colonnes finales
    colonnes_finales = ["id", "pub_id", "nom", "type", "thematique", "scope", "lieu", "periode", "periodicite"]

    # Vérifier que toutes les colonnes existent dans les deux fichiers
    for col in colonnes_finales:
        if col not in df_gs.columns:
            df_gs[col] = "non_disponible"
        if col not in df_dblp.columns:
            df_dblp[col] = "non_disponible"

    # Réorganiser les colonnes pour correspondre au format final
    df_gs = df_gs[colonnes_finales]
    df_dblp = df_dblp[colonnes_finales]

    # Clé de fusion : combinaison de `id` et `pub_id`
    df_gs["fusion_key"] = df_gs["id"].fillna("").str.strip() + "_" + df_gs["pub_id"].fillna("").str.strip()
    df_dblp["fusion_key"] = df_dblp["id"].fillna("").str.strip() + "_" + df_dblp["pub_id"].fillna("").str.strip()

    # Dictionnaire pour stocker les données fusionnées
    merged_dict = {}

    # Ajouter les entrées de DBLP
    for _, row in df_dblp.iterrows():
        key = row["fusion_key"]
        if key:  # Vérifier que l'ID n'est pas vide
            merged_dict[key] = row.to_dict()

    # Ajouter ou fusionner les entrées de Google Scholar
    for _, row in df_gs.iterrows():
        key = row["fusion_key"]
        if key in merged_dict:
            # Fusion des champs
            for col in colonnes_finales:
                if col == "fusion_key":
                    continue
                elif col in ["nom","type", "scope", "lieu", "thematique"]:  # Garder la version la plus longue
                    merged_dict[key][col] = merge_longest_value(merged_dict[key][col], row[col])
                else:  # Concaténer les valeurs différentes
                    merged_dict[key][col] = merge_fields(merged_dict[key][col], row[col])
        else:
            merged_dict[key] = row.to_dict()

    # Création du DataFrame final
    df_final = pd.DataFrame(list(merged_dict.values()))
    df_final.drop(columns=["fusion_key"], inplace=True)

    # Sauvegarde des résultats
    with pd.ExcelWriter(fichier_sortie, mode="a", engine="openpyxl", if_sheet_exists="replace") as writer:
        df_final.to_excel(writer, sheet_name="conf_journal", index=False)

    print("✅ Fusion de conf_journal terminée !")


def creer_classement(fichier_sortie):
    """Créer une feuille 'classement' vide dans le fichier de sortie."""
    print("🔄 Création de la feuille 'classement' vide...")
    # Ouvrir le fichier de sortie existant
    with pd.ExcelWriter(fichier_sortie, mode="a", engine="openpyxl", if_sheet_exists="replace") as writer:
        # Créer un DataFrame vide avec les colonnes spécifiées
        df_classement = pd.DataFrame(columns=["class_id", "nom", "type"])
        # Écrire le DataFrame dans la nouvelle feuille 'classement'
        df_classement.to_excel(writer, sheet_name="classement", index=False)

    print("📁 Feuille 'classement' créée.")

def fusionner_pub_classement(fichier_gs, fichier_dblp, fichier_sortie):
    """Fusionne les informations de la feuille pub_classement depuis DBLP et Google Scholar."""
    print("🔄 Fusion de la feuille pub_classement...")

    # Charger les fichiers avec toutes les colonnes en texte
    df_gs = pd.read_excel(fichier_gs, sheet_name="pub_classement", dtype=str)
    df_dblp = pd.read_excel(fichier_dblp, sheet_name="Pub_Classement", dtype=str)

    # Corriger les espaces dans les noms de colonnes
    df_dblp.columns = df_dblp.columns.str.strip()

    # Définition des colonnes finales
    colonnes_finales = ["pub_id", "class_id", "classement", "lien_classement"]

    # Vérifier que toutes les colonnes existent dans les deux fichiers
    for col in colonnes_finales:
        if col not in df_gs.columns:
            df_gs[col] = "non_disponible"
        if col not in df_dblp.columns:
            df_dblp[col] = "non_disponible"

    # Réorganiser les colonnes pour correspondre au format final
    df_gs = df_gs[colonnes_finales]
    df_dblp = df_dblp[colonnes_finales]

    # Clé de fusion : basé sur pub_id
    df_gs["fusion_key"] = df_gs["pub_id"].fillna("").str.strip()
    df_dblp["fusion_key"] = df_dblp["pub_id"].fillna("").str.strip()

    # Dictionnaire pour stocker les données fusionnées
    merged_dict = {}

    # Ajouter les entrées de DBLP
    for _, row in df_dblp.iterrows():
        key = row["fusion_key"]
        if key:  # Vérifier que l'ID n'est pas vide
            merged_dict[key] = row.to_dict()

    # Ajouter ou fusionner les entrées de Google Scholar
    for _, row in df_gs.iterrows():
        key = row["fusion_key"]
        if key in merged_dict:
            # Fusion des champs
            for col in colonnes_finales:
                if col == "fusion_key":
                    continue
                elif col in ["classement", "lien_classement"]:  # Garder la version la plus longue
                    merged_dict[key][col] = merge_longest_value(merged_dict[key][col], row[col])
                else:  # Concaténer les valeurs différentes
                    merged_dict[key][col] = merge_fields(merged_dict[key][col], row[col])
        else:
            merged_dict[key] = row.to_dict()

    # Création du DataFrame final
    df_final = pd.DataFrame(list(merged_dict.values()))
    df_final.drop(columns=["fusion_key"], inplace=True)

    # Sauvegarde des résultats
    with pd.ExcelWriter(fichier_sortie, mode="a", engine="openpyxl", if_sheet_exists="replace") as writer:
        df_final.to_excel(writer, sheet_name="pub_classement", index=False)
    print("✅ Fusion de pub_classement terminée !")

def creer_utilisateur(fichier_sortie):
    """Créer une feuille 'utilisateur' vide dans le fichier de sortie."""
    print("🔄 Création de la feuille 'utilisateur' vide...")
    # Ouvrir le fichier de sortie existant
    with pd.ExcelWriter(fichier_sortie, mode="a", engine="openpyxl", if_sheet_exists="replace") as writer:
        # Créer un DataFrame vide avec les colonnes spécifiées
        df_utilisateur = pd.DataFrame(
            columns=["utilisateur_id", "email", "password", "num_tel", "chercheur_id", "role"])
        # Écrire le DataFrame dans la nouvelle feuille 'utilisateur'
        df_utilisateur.to_excel(writer, sheet_name="utilisateur", index=False)

    print("📁 Feuille 'utilisateur' créée.")

# === 4. Exécution des fusions ===
if __name__ == "__main__":
    fichier_gs = "ScrapingGS.xlsx"
    fichier_dblp = "publications_DBLP.xlsx"
    fichier_sortie = "publications_fusionnées.xlsx"

    fichier_sortie = "publications_fusionnées.xlsx"

    # Vérifier si le fichier existe, sinon le créer avec une feuille "chercheur"
    if not os.path.exists(fichier_sortie):
        wb = Workbook()
        ws = wb.active
        ws.title = "chercheur"  # Créer une feuille nommée "chercheur"
        wb.save(fichier_sortie)
        print("📁 Fichier 'publications_fusionnées.xlsx' créé avec la feuille 'chercheur'.")

    fusionner_chercheurs(fichier_gs, fichier_dblp, fichier_sortie)
    fusionner_publications(fichier_gs, fichier_dblp, fichier_sortie)
    fusionner_conf_journal(fichier_gs, fichier_dblp, fichier_sortie)
    #Ajouter la feuille pub_classement après les autres fusions
    creer_classement(fichier_sortie)
    fusionner_pub_classement(fichier_gs, fichier_dblp, fichier_sortie)
    creer_utilisateur(fichier_sortie)