"""
Script pour récupérer les données de la base de données equipes.db
"""
import sqlite3
import pandas as pd
import os
import base64
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from io import BytesIO
from PIL import Image

# Chemin vers la base de données
basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, 'equipes.db')

"""Constantes"""
NB_EQUIPES = 19
NB_MATCHS = 3
PDF_OUTPUT_PATH = os.path.join(basedir, "OUTPUT_PDF")
PDF_FILE = os.path.join(basedir, "Ressource_PDF", "Feuille-de-score-unearthed.pdf")


def recuperer_donnees_name():
    conn = sqlite3.connect(db_path)
    query = "SELECT * FROM equipe"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def recuperer_donnees_match():
    conn = sqlite3.connect(db_path)
    query = "SELECT * FROM scores_match"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


def recuperer_jeu_robot_id(equipe_id):
    conn = sqlite3.connect(db_path)
    query = "SELECT id FROM jeux_du_robot WHERE equipe_id = ?"
    cursor = conn.cursor()
    cursor.execute(query, (equipe_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None


def creer_pdf_equipe_match(equipe_id, match_num):
    """
    Crée un PDF rempli avec les données d'une équipe pour un match spécifique
    """
    # Récupérer les données
    donnees = recuperer_donnees_name()
    donnees_match = recuperer_donnees_match()
    
    # Filtrer pour l'équipe et le match spécifiques
    equipe = donnees[donnees['id'] == equipe_id]
    jeu_robot_id = recuperer_jeu_robot_id(equipe_id)
    if not jeu_robot_id:
        print(f"❌ Jeu du robot introuvable pour l'équipe {equipe_id}")
        return None

    match_data = donnees_match[(donnees_match['jeu_robot_id'] == jeu_robot_id) &
                                (donnees_match['match_num'] == match_num)]
    
    if equipe.empty:
        print(f"❌ Équipe {equipe_id} non trouvée")
        return None
    
    if match_data.empty:
        print(f"⚠️ Aucune donnée pour l'équipe {equipe_id}, match {match_num}")
        return None
    
    # Nom de l'équipe (nettoyer pour le nom de fichier)
    letter_equipe = equipe.iloc[0]['lettres']
    nom_equipe = equipe.iloc[0]['nom'].replace(" ", "_").replace("/", "-")
    lettres_equipe = equipe.iloc[0]['lettres']
    
    
    # Nom du fichier de sortie
    output_filename = f"{letter_equipe}_Feuille_Score_{nom_equipe}_Match{match_num}.pdf"
    output_path = os.path.join(PDF_OUTPUT_PATH, output_filename)
    
    # Créer le dossier de sortie s'il n'existe pas
    os.makedirs(PDF_OUTPUT_PATH, exist_ok=True)
    
    # Lire le PDF template
    reader = PdfReader(PDF_FILE)
    writer = PdfWriter()

    match_row = match_data.iloc[0]
    
    # === PAGE 1 - Overlay ===
    packet_page1 = BytesIO()
    can_page1 = canvas.Canvas(packet_page1, pagesize=A4)
    
    # Informations de l'équipe (ajuster les coordonnées selon votre PDF)
    can_page1.setFont("Helvetica-Bold", 12)
    can_page1.drawString(300, 725, f"{lettres_equipe}")
    can_page1.drawString(350, 725, f"{match_num}")
    can_page1.drawString(400, 725, f"{match_row['arbitre'] if match_row['arbitre'] else 'N/A'}")
    can_page1.drawString(300, 680, f"{equipe.iloc[0]['nom']}")
    
    # Scores des missions M00 à M08
    can_page1.setFont("Helvetica", 10)
    
    for i in range(9):  # M00 à M08 sur page 1
        mission = f"m{i:02d}"
        if mission in match_row:
            if i == 0:
                y_position = 535
                can_page1.drawString(525, y_position, f"{match_row[mission]}")
            elif i == 1:
                y_position = 475
                can_page1.drawString(525, y_position, f"{match_row[mission]}")
            elif i == 2:
                y_position = 425
                can_page1.drawString(525, y_position, f"{match_row[mission]}")
            elif i == 3:
                y_position = 350
                can_page1.drawString(525, y_position, f"{match_row[mission]}")
            elif i == 4:
                y_position = 275
                can_page1.drawString(525, y_position, f"{match_row[mission]}")
            elif i == 5:
                y_position = 225
                can_page1.drawString(525, y_position, f"{match_row[mission]}")
            elif i == 6:
                y_position = 160
                can_page1.drawString(525, y_position, f"{match_row[mission]}")
            elif i == 7:
                y_position = 100
                can_page1.drawString(525, y_position, f"{match_row[mission]}")
            elif i == 8:
                y_position = 60
                can_page1.drawString(525, y_position, f"{match_row[mission]}")
    
    can_page1.save()
    
    # === PAGE 2 - Overlay ===
    packet_page2 = BytesIO()
    can_page2 = canvas.Canvas(packet_page2, pagesize=A4)
    can_page2.setFont("Helvetica", 10)
    
    # Missions M09 à M15 sur page 2
    for i in range(9, 16):  # M09 à M15
        mission = f"m{i:02d}"
        if mission in match_row:
            if i == 9:
                y_position = 720
                can_page2.drawString(525, y_position, f"{match_row[mission]}")
            elif i == 10:
                y_position = 660
                can_page2.drawString(525, y_position, f"{match_row[mission]}")
            elif i == 11:
                y_position = 590
                can_page2.drawString(525, y_position, f"{match_row[mission]}")
            elif i == 12:
                y_position = 520
                can_page2.drawString(525, y_position, f"{match_row[mission]}")
            elif i == 13:
                y_position = 455
                can_page2.drawString(525, y_position, f"{match_row[mission]}")
            elif i == 14:
                y_position = 395
                can_page2.drawString(525, y_position, f"{match_row[mission]}")
            elif i == 15:
                y_position = 320
                can_page2.drawString(525, y_position, f"{match_row[mission]}")
    
    # Bonus et pénalités sur page 2
    y_position = 260
    can_page2.drawString(525, y_position, f"{match_row['precision']}")

    can_page2.drawString(100, 25, f"Professionnalisme: {match_row['note_professionnalisme']}")
    
    y_position = 160
    can_page2.drawString(520, y_position, f"{match_row['score_total']}")
    

    # Date
    can_page2.drawString(100, 10, f"Date: {match_row['date_enregistrement']}")
    
    # Signature
    can_page2.drawString(50, 180, "Signature:")
    
    # Sans fond blanc pour la signature
    
    if 'signature_data' in match_row and match_row['signature_data']:
        try:
            # Décoder l'image base64
            signature_data = match_row['signature_data']
            if signature_data.startswith('data:image'):
                signature_data = signature_data.split(',')[1]
            
            img_data = base64.b64decode(signature_data)
            img = Image.open(BytesIO(img_data))
            
            # Augmenter la résolution pour éviter la pixelisation
            # Ne pas redimensionner trop petit - garder une bonne qualité
            max_width = 600
            max_height = 200
            img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
            
            # Insérer l'image de signature à une position plus grande et visible
            # Position: x=300, y=10, taille: 250x100
            can_page2.drawImage(ImageReader(img), 300, 10, width=250, height=100, mask='auto')
        except Exception as e:
            can_page2.drawString(300, 50, f"[Erreur de signature: {str(e)}]")
    else:
        can_page2.drawString(300, 50, "N/A")

    can_page2.save()
    
    # Fusionner les overlays avec le template
    packet_page1.seek(0)
    overlay_pdf_page1 = PdfReader(packet_page1)
    
    packet_page2.seek(0)
    overlay_pdf_page2 = PdfReader(packet_page2)
    
    # Copier toutes les pages et ajouter les overlays
    for i, page in enumerate(reader.pages):
        if i == 0:  # Page 1 - Ajouter overlay page 1
            page.merge_page(overlay_pdf_page1.pages[0])
        elif i == 1:  # Page 2 - Ajouter overlay page 2
            page.merge_page(overlay_pdf_page2.pages[0])
        writer.add_page(page)
    
    # Sauvegarder le PDF final
    with open(output_path, 'wb') as output_file:
        writer.write(output_file)
    
    print(f"✅ PDF créé: {output_filename}")
    return output_path


def generer_tous_les_pdfs():
    """
    Génère tous les PDFs pour toutes les équipes et tous les matchs
    """
    print("🔄 Génération de tous les PDFs...")
    print("=" * 60)
    
    compteur_succes = 0
    compteur_echec = 0
    
    for equipe_id in range(1, NB_EQUIPES + 1):
        for match_num in range(1, NB_MATCHS + 1):
            result = creer_pdf_equipe_match(equipe_id, match_num)
            if result:
                compteur_succes += 1
            else:
                compteur_echec += 1
    
    print("=" * 60)
    print(f"✅ {compteur_succes} PDFs créés avec succès")
    print(f"⚠️ {compteur_echec} PDFs non créés (données manquantes)")



if __name__ == "__main__":
    print("=" * 60)
    print("GÉNÉRATION DES PDFs")
    print("=" * 60)
    
    # Vérifier les données disponibles
    donnees = recuperer_donnees_name()
    donnees_match = recuperer_donnees_match()
    
    print(f"\n📊 Données disponibles:")
    print(f"  - {len(donnees)} équipes")
    print(f"  - {len(donnees_match)} matchs enregistrés")
    
    # Générer tous les PDFs pour toutes les équipes et tous les matchs
    print("\n")
    generer_tous_les_pdfs()
    
    # Ou générer un seul PDF pour une équipe et un match spécifique :
    # creer_pdf_equipe_match(equipe_id=1, match_num=1)

