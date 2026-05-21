from Includes.Parameter import *

from Includes.Team import Equipe
from Includes.Games_Robot import JeuxDuRobot, ScoresMatch
from Includes.Jury_Conception import ConceptionRobot
from Includes.Jury_Innovation import Innovation
from Includes.Jury_Core import CoreValue

# Data Base Create
with app.app_context():
    db.create_all()

# Calcul of Core Value
def _compute_core_values_total(conception, innovation, jeu):
    """Calcule le total Esprit d'Equipe avec la meme regle partout."""
    total_core = 0

    if innovation:
        total_core += innovation.identify_research
        total_core += innovation.design_Teamworks
        total_core += innovation.create_innovation
        total_core += innovation.communication_impact + innovation.communication_fun

    if conception:
        total_core += conception.identify_research
        total_core += conception.design_ideas
        total_core += conception.iterate_improv
        total_core += conception.communication_impact + conception.communication_fun

    if jeu:
        total_core += (jeu.note_prof1 + jeu.note_prof2 + jeu.note_prof3) * 0.6

    return total_core

############################################
### Route for flask application
############################################

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/team", methods=["GET", "POST"])
def team():
    if request.method == "POST":
        try:
            nb_joueurs = int(request.form["nb_joueurs"])
            if nb_joueurs < 1:
                flash("Le nombre de joueurs doit être au moins 1.", "warning")
                return redirect(url_for("team"))
        except ValueError:
            flash("Le nombre de joueurs doit être un nombre entier.", "warning")
            return redirect(url_for("team"))

        equipe = Equipe(
            lettres=request.form["lettres"],
            nom=request.form["nom"],
            ville=request.form["ville"],
            nb_joueurs=nb_joueurs
        )
        db.session.add(equipe)
        db.session.commit()
        flash("Équipe ajoutée avec succès !", "success")
        return redirect(url_for("team"))

    equipes = Equipe.query.all()
    return render_template("team.html", equipes=equipes)

@app.route("/team/delete/<int:id>", methods=["POST"])
def delete_team(id):
    equipe = Equipe.query.get_or_404(id)
    db.session.delete(equipe)
    db.session.commit()
    flash("Équipe supprimée avec toutes ses évaluations.", "success")
    return redirect(url_for("team"))



@app.route("/team/import", methods=["POST"])
def import_teams():
    file = request.files.get("excel_file")

    if not file:
        return redirect(url_for("team"))

    df = pd.read_excel(file)

    for _, row in df.iterrows():
        equipe = Equipe(
            lettres=row["lettres"],
            nom=row["nom"],
            ville=row["ville"],
            nb_joueurs=int(row["nb_joueurs"])
        )
        db.session.add(equipe)

    db.session.commit()
    return redirect(url_for("team"))


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_team(id):
    equipe = Equipe.query.get_or_404(id)
    if request.method == "POST":
        try:
            nb_joueurs = int(request.form["nb_joueurs"])
            if nb_joueurs < 1:
                flash("Le nombre de joueurs doit être au moins 1.", "warning")
                return redirect(url_for("edit_team", id=id))
        except ValueError:
            flash("Le nombre de joueurs doit être un nombre entier.", "warning")
            return redirect(url_for("edit_team", id=id))

        equipe.lettres = request.form["lettres"]
        equipe.nom = request.form["nom"]
        equipe.ville = request.form["ville"]
        equipe.nb_joueurs = nb_joueurs
        db.session.commit()
        flash("Équipe modifiée avec succès !", "success")
        return redirect(url_for("team"))

    return render_template("edit_team.html", equipe=equipe)

@app.route("/jeux_robot", methods=["GET", "POST"])
def jeux_robot():
    equipes = Equipe.query.all()
    if request.method == "POST":
        equipe_id = int(request.form["equipe_id"])
        note_prof1 = float(request.form["note_prof1"])
        score1 = float(request.form["score1"])
        note_prof2 = float(request.form["note_prof2"])
        score2 = float(request.form["score2"])
        note_prof3 = float(request.form["note_prof3"])
        score3 = float(request.form["score3"])

        jeu = JeuxDuRobot(
            equipe_id=equipe_id,
            note_prof1=note_prof1, score1=score1,
            note_prof2=note_prof2, score2=score2,
            note_prof3=note_prof3, score3=score3
        )
        db.session.add(jeu)
        db.session.commit()
        flash("Jeu du robot ajouté pour l'équipe avec succès !", "success")
        return redirect(url_for("jeux_robot"))
    
    return render_template("Jeux_Robot_main.html", equipes=equipes)


@app.route("/Formulaire_CR", methods=["GET", "POST"])
def esprit_equipe():
    equipes = Equipe.query.all()
    evaluations_existantes = {}
    for e in ConceptionRobot.query.all():
        evaluations_existantes[e.equipe_id] = {
            "identifier_strategie": e.identify_Strategy,
            "identifier_ressources": e.identify_research,
            "concevoir_idees": e.design_ideas,
            "concevoir_competences": e.design_building,
            "creer_accessoires": e.create_attach,
            "creer_code": e.create_code,
            "iterer_tests": e.iterate_testing,
            "iterer_amelioration": e.iterate_improv,
            "communiquer_processus": e.communication_impact,
            "communiquer_enthousiasme": e.communication_fun
        }

    if request.method == "POST":
        print("DEBUG: POST request reçue")
        print(f"DEBUG: Tous les champs POST: {request.form.to_dict()}")
        try:
            champs_mapping = {
                "identifier_strategie": "identify_Strategy",
                "identifier_ressources": "identify_research",
                "concevoir_idees": "design_ideas",
                "concevoir_competences": "design_building",
                "creer_accessoires": "create_attach",
                "creer_code": "create_code",
                "iterer_tests": "iterate_testing",
                "iterer_amelioration": "iterate_improv",
                "communiquer_processus": "communication_impact",
                "communiquer_enthousiasme": "communication_fun"
            }
            
            compteur_enregistrements = 0
            for equipe in equipes:
                equipe_id = equipe.id
                valeurs = {}
                for field_form, field_db in champs_mapping.items():
                    key = f"{field_form}_{equipe_id}"
                    val_str = request.form.get(key)
                    if val_str is None:
                        continue  # Skip si le champ n'est pas dans le formulaire
                    try:
                        val = float(val_str)
                    except ValueError:
                        flash(f"Le champ '{field_form}' pour l'équipe {equipe.nom} doit être un nombre.", "warning")
                        return redirect(url_for("esprit_equipe"))
                    if val < 1 or val > 4:
                        flash(f"Le champ '{field_form}' de l'équipe {equipe.nom} doit être entre 1 et 4.", "warning")
                        return redirect(url_for("esprit_equipe"))
                    valeurs[field_db] = val

                if not valeurs:
                    print(f"DEBUG: Aucune valeur pour l'équipe {equipe_id}")
                    continue  # Skip si aucun champ n'a été trouvé
                
                print(f"DEBUG: Valeurs pour équipe {equipe_id}: {valeurs}")
                existing = ConceptionRobot.query.filter_by(equipe_id=equipe_id).first()
                if existing:
                    print(f"DEBUG: Mise à jour équipe {equipe_id}")
                    for champ, val in valeurs.items():
                        setattr(existing, champ, val)
                else:
                    print(f"DEBUG: Création nouveau record pour équipe {equipe_id}")
                    esprit = ConceptionRobot(equipe_id=equipe_id, **valeurs)
                    db.session.add(esprit)
                compteur_enregistrements += 1

            print(f"DEBUG: Total {compteur_enregistrements} enregistrements à sauvegarder")
            db.session.commit()
            print(f"DEBUG: Commit effectué avec succès")
            flash("Scores enregistrés avec succès !", "success")
            return redirect(url_for("esprit_equipe"))
        except Exception as e:
            print(f"DEBUG: ERREUR - {e}")
            db.session.rollback()
            flash(f"Erreur : {e}", "danger")
            return redirect(url_for("esprit_equipe"))

    return render_template("Formulaire_CR.html", equipes=equipes, evaluations=evaluations_existantes)
@app.route("/formulaire", methods=["GET", "POST"])
def formulaire():
    """Route pour accéder au formulaire de saisie des scores"""
    equipes = Equipe.query.all()
    
    if request.method == "POST":
        equipe_id = request.form.get("equipe_id")
        if equipe_id:
            return redirect(url_for("saisie_score", equipe_id=int(equipe_id)))
    
    # Si une seule équipe existe, rediriger directement vers elle
    if len(equipes) == 1:
        return redirect(url_for("saisie_score", equipe_id=equipes[0].id))
    
    # Sinon, afficher la liste des équipes
    return render_template("formulaire_selection.html", equipes=equipes)


@app.route("/saisie_score/<int:equipe_id>", methods=["GET", "POST"])
def saisie_score(equipe_id):
    equipe = Equipe.query.get_or_404(equipe_id)
    
    if request.method == "POST":
        try:
            # Récupération des données du formulaire HTML
            score_calcule = float(request.form.get("total_score_input", 0))
            note_professionnalisme = float(request.form.get("note_prof", 0))
            numero_match = int(request.form.get("match_num", 1))
            arbitre = request.form.get("arbitre", "")

            # Récupération des scores détaillés de TOUTES les missions
            missions_data = {}
            
            # M00
            missions_data['m00'] = float(request.form.get("m00", 0))
            
            # M01 : Calculer le score total (nombre de dépôts × 10 + bonus brosse)
            m01_depots = float(request.form.get("m01_depots", 0))
            m01_brosse = float(request.form.get("m01_brosse", 0))
            missions_data['m01'] = (m01_depots * 10) + m01_brosse
            
            # M02 : Nombre de couches × 10
            missions_data['m02'] = float(request.form.get("m02", 0)) * 10
            
            # M03 à M05 : Score direct
            for i in range(3, 6):
                mission_key = f"m{i:02d}"
                missions_data[mission_key] = float(request.form.get(mission_key, 0))
            
            # M06 : Nombre de blocs × 10
            missions_data['m06'] = float(request.form.get("m06", 0)) * 10
            
            # M07 : Score direct
            missions_data['m07'] = float(request.form.get("m07", 0))
            
            # M08 : Nombre de pièces × 10
            missions_data['m08'] = float(request.form.get("m08", 0)) * 10
            
            # M09 à M13 : Score direct
            for i in range(9, 14):
                mission_key = f"m{i:02d}" if i < 10 else f"m{i}"
                missions_data[mission_key] = float(request.form.get(mission_key, 0))
            
            # M14 : Nombre d'artéfacts × 5
            missions_data['m14'] = float(request.form.get("m14", 0)) * 5
            
            # M15 : Nombre de drapeaux × 10
            missions_data['m15'] = float(request.form.get("m15", 0)) * 10

            precision = float(request.form.get("precision", 0))
            signature_data = request.form.get("signature_data", "")  # Récupérer la signature en base64

            # Logique pour décider dans quel slot (score1, score2, score3) enregistrer
            jeu = JeuxDuRobot.query.filter_by(equipe_id=equipe_id).first()
            if not jeu:
                jeu = JeuxDuRobot(equipe_id=equipe_id, 
                                  note_prof1=0, score1=0, 
                                  note_prof2=0, score2=0, 
                                  note_prof3=0, score3=0)
                db.session.add(jeu)
                db.session.flush()  # Pour obtenir l'ID

            # Attribution du score total selon le numéro du match
            if numero_match == 1:
                jeu.score1 = score_calcule
                jeu.note_prof1 = note_professionnalisme
            elif numero_match == 2:
                jeu.score2 = score_calcule
                jeu.note_prof2 = note_professionnalisme
            else:
                jeu.score3 = score_calcule
                jeu.note_prof3 = note_professionnalisme

            # Créer/Mettre à jour le score détaillé pour ce match
            score_match = ScoresMatch.query.filter_by(
                jeu_robot_id=jeu.id,
                match_num=numero_match
            ).first()

            if not score_match:
                score_match = ScoresMatch(
                    jeu_robot_id=jeu.id,
                    match_num=numero_match
                )
                db.session.add(score_match)

            # Remplir les détails du match
            score_match.arbitre = arbitre
            score_match.precision = precision
            score_match.note_professionnalisme = note_professionnalisme
            score_match.score_total = score_calcule
            score_match.signature_data = signature_data
            
            # Assigner tous les scores des missions
            score_match.m00 = missions_data.get('m00', 0)
            score_match.m01 = missions_data.get('m01', 0)
            
            for i in range(2, 16):  # M02 à M15
                mission_key = f"m{i:02d}" if i < 10 else f"m{i}"
                mission_value = missions_data.get(mission_key, 0)
                setattr(score_match, mission_key, mission_value)

            db.session.commit()
            flash(f"Score du match {numero_match} enregistré pour {equipe.nom} ! ({score_calcule:.0f} pts)", "success")
            return redirect(url_for("formulaire"))

        except Exception as e:
            db.session.rollback()
            flash(f"Erreur lors de l'enregistrement : {str(e)}", "danger")
            import traceback
            print(traceback.format_exc())
            return redirect(url_for("saisie_score", equipe_id=equipe_id))

    # GET : Récupérer les scores existants et les convertir en dictionnaires
    jeu = JeuxDuRobot.query.filter_by(equipe_id=equipe_id).first()
    scores_existants = {}
    if jeu:
        for match_num in [1, 2, 3]:
            score = ScoresMatch.query.filter_by(jeu_robot_id=jeu.id, match_num=match_num).first()
            if score:
                # Convertir l'objet SQLAlchemy en dictionnaire
                # IMPORTANT: Les valeurs dans la BDD sont déjà multipliées (M02×10, M06×10, M08×10, M14×5, M15×10)
                # On doit les diviser pour afficher les nombres d'origine dans le formulaire
                scores_existants[match_num] = {
                    'arbitre': score.arbitre,
                    'note_professionnalisme': score.note_professionnalisme,
                    'precision': score.precision,
                    'score_total': score.score_total,
                    'signature_data': score.signature_data,
                    'm00': score.m00,
                    'm01': score.m01,
                    'm02': int(score.m02 / 10) if score.m02 else 0,  # Diviser par 10 pour retrouver le nombre
                    'm03': score.m03,
                    'm04': score.m04,
                    'm05': score.m05,
                    'm06': int(score.m06 / 10) if score.m06 else 0,  # Diviser par 10 pour retrouver le nombre
                    'm07': score.m07,
                    'm08': int(score.m08 / 10) if score.m08 else 0,  # Diviser par 10 pour retrouver le nombre
                    'm09': score.m09,
                    'm10': score.m10,
                    'm11': score.m11,
                    'm12': score.m12,
                    'm13': score.m13,
                    'm14': int(score.m14 / 5) if score.m14 else 0,   # Diviser par 5 pour retrouver le nombre
                    'm15': int(score.m15 / 10) if score.m15 else 0,  # Diviser par 10 pour retrouver le nombre
                }
            else:
                scores_existants[match_num] = None
    
    return render_template("feuille_calcul.html", equipe=equipe, scores_existants=scores_existants)

@app.route("/Scores_Jury")
def classement():
    # Conception du Robot
    classement_conception = []
    for e in ConceptionRobot.query.all():
        total = (
            e.identify_Strategy + e.identify_research +
            e.design_ideas + e.design_building +
            e.create_attach + e.create_code +
            e.iterate_testing + e.iterate_improv +
            e.communication_impact + e.communication_fun
        )
        classement_conception.append((e.equipe.nom, total))
    classement_conception.sort(key=lambda x: x[1], reverse=True)

    # Projet Innovation
    classement_innovation = []
    for e in Innovation.query.all():
        total = (
            e.identify_define + e.identify_research +
            e.design_plan + e.design_Teamworks +
            e.create_innovation + e.create_model +
            e.iterate_sharing + e.iterate_improv +
            e.communication_impact + e.communication_fun
        )
        classement_innovation.append((e.equipe.nom, total))
    classement_innovation.sort(key=lambda x: x[1], reverse=True)

    # Core Values (Esprit d'Equipe) - meme formule que score_general
    classement_core_values = []
    for equipe in Equipe.query.all():
        conception = ConceptionRobot.query.filter_by(equipe_id=equipe.id).first()
        innovation = Innovation.query.filter_by(equipe_id=equipe.id).first()
        jeu = JeuxDuRobot.query.filter_by(equipe_id=equipe.id).first()

        total_core = _compute_core_values_total(conception, innovation, jeu)
        classement_core_values.append((equipe.nom, total_core))
    classement_core_values.sort(key=lambda x: x[1], reverse=True)

    return render_template(
        "Scores_Jury.html",
        classement_conception=classement_conception,
        classement_innovation=classement_innovation,
        classement_core_values=classement_core_values
    )

@app.route("/Formulaire_PI", methods=["GET", "POST"])
def formulaire_pi():
    equipes = Equipe.query.all()
    
    # Charger les évaluations existantes pour pré-remplir le formulaire
    evaluations_existantes = {}
    for e in Innovation.query.all():
        evaluations_existantes[e.equipe_id] = {
            "identify_define": e.identify_define,
            "identify_research": e.identify_research,
            "design_plan": e.design_plan,
            "design_teamwork": e.design_Teamworks,
            "create_solution": e.create_innovation,
            "create_model": e.create_model,
            "iterate_sharing": e.iterate_sharing,
            "iterate_improvement": e.iterate_improv,
            "communication_impact": e.communication_impact,
            "communication_enthusiasm": e.communication_fun
        }
    
    if request.method == "POST":
        print("DEBUG PI: POST request reçue")
        print(f"DEBUG PI: Tous les champs POST: {request.form.to_dict()}")
        try:
            champs_mapping = {
                "identify_define": "identify_define",
                "identify_research": "identify_research",
                "design_plan": "design_plan",
                "design_teamwork": "design_Teamworks",
                "create_solution": "create_innovation",
                "create_model": "create_model",
                "iterate_sharing": "iterate_sharing",
                "iterate_improvement": "iterate_improv",
                "communication_impact": "communication_impact",
                "communication_enthusiasm": "communication_fun"
            }
            
            compteur = 0
            for equipe in equipes:
                equipe_id = equipe.id
                valeurs = {}
                for field_form, field_db in champs_mapping.items():
                    key = f"{field_form}_{equipe_id}"
                    val_str = request.form.get(key)
                    if val_str is None:
                        continue
                    try:
                        val = float(val_str)
                    except ValueError:
                        flash(f"Le champ '{field_form}' pour l'équipe {equipe.nom} doit être un nombre.", "warning")
                        return redirect(url_for("formulaire_pi"))
                    if val < 1 or val > 4:
                        flash(f"Le champ '{field_form}' de l'équipe {equipe.nom} doit être entre 1 et 4.", "warning")
                        return redirect(url_for("formulaire_pi"))
                    valeurs[field_db] = val
                
                if not valeurs:
                    continue
                
                print(f"DEBUG PI: Valeurs pour équipe {equipe_id}: {valeurs}")
                existing = Innovation.query.filter_by(equipe_id=equipe_id).first()
                if existing:
                    print(f"DEBUG PI: Mise à jour équipe {equipe_id}")
                    for champ, val in valeurs.items():
                        setattr(existing, champ, val)
                else:
                    print(f"DEBUG PI: Création nouveau record pour équipe {equipe_id}")
                    innovation = Innovation(equipe_id=equipe_id, **valeurs)
                    db.session.add(innovation)
                compteur += 1
            
            print(f"DEBUG PI: Total {compteur} enregistrements")
            db.session.commit()
            print(f"DEBUG PI: Commit effectué")
            flash("Scores du Projet Innovation enregistrés avec succès !", "success")
            return redirect(url_for("formulaire_pi"))
        except Exception as e:
            print(f"DEBUG PI: ERREUR - {e}")
            db.session.rollback()
            flash(f"Erreur : {e}", "danger")
            return redirect(url_for("formulaire_pi"))
    
    return render_template("Formulaire_PI.html", equipes=equipes, evaluations=evaluations_existantes)

@app.route("/Formulaire_EE", methods=["GET", "POST"])
def formulaire_ee():
    flash("La section Esprit d'Équipe est supprimée. Veuillez utiliser Conception du Robot, Projet d'Innovation et Jeux du Robot.", "info")
    return redirect(url_for("classement"))


@app.route("/score")
def score():
    # On récupère toutes les équipes avec leur(s) jeu(x) du robot
    equipes = Equipe.query.all()
    return render_template("score_robot.html", equipes=equipes)

@app.route("/affichage")
def affichage():
    equipes = Equipe.query.all()
    return render_template("affichage_public.html", equipes=equipes)

@app.route("/jury", methods=["GET", "POST"])
def jury_main():
    equipes = Equipe.query.all()    
    return render_template("jury_main.html", equipes=equipes)

@app.route("/parametres")
def parametres():
    return "Page Paramètres"

@app.route("/score_general")
def score_general_selection():
    """Page affichant tous les scores de toutes les compétitions avec classements"""
    scores_data, classements = _build_scores_data_and_rankings()

    return render_template("score_general.html", 
                         scores_data=scores_data,
                         classement_robot=classements['classement_robot'],
                         classement_conception=classements['classement_conception'],
                         classement_innovation=classements['classement_innovation'],
                         classement_core=classements['classement_core'],
                         classement_general=classements['classement_general'])

@app.route("/classement")
def classement_general():
    """Page dédiée aux classements (mêmes règles que score_general)."""
    _, classements = _build_scores_data_and_rankings()

    return render_template(
        "classement.html",
        classement_robot=classements['classement_robot'],
        classement_conception=classements['classement_conception'],
        classement_innovation=classements['classement_innovation'],
        classement_core=classements['classement_core'],
        classement_general=classements['classement_general']
    )

@app.route("/score_general/<int:equipe_id>")
def score_general_detail(equipe_id=None):
    """Page affichant tous les scores de toutes les compétitions avec classements"""
    scores_data, classements = _build_scores_data_and_rankings()

    # Si une équipe spécifique est demandée, filtrer les données
    if equipe_id:
        Equipe.query.get_or_404(equipe_id)
        scores_data = [d for d in scores_data if d['equipe'].id == equipe_id]

    return render_template("score_general.html", 
                         scores_data=scores_data,
                         classement_robot=classements['classement_robot'],
                         classement_conception=classements['classement_conception'],
                         classement_innovation=classements['classement_innovation'],
                         classement_core=classements['classement_core'],
                         classement_general=classements['classement_general'])


def _build_scores_data_and_rankings():
    equipes = Equipe.query.all()

    scores_data = []
    for equipe in equipes:
        data = {
            'equipe': equipe,
            'jeux_robot': {'score1': 0, 'score2': 0, 'score3': 0, 'meilleur': 0, 'prof': 0},
            'conception': {'total': 0, 'note': 0},
            'innovation': {'total': 0, 'note': 0},
            'core_values': {'total': 0, 'note': 0}
        }

        # Jeux du Robot
        jeu = JeuxDuRobot.query.filter_by(equipe_id=equipe.id).first()
        if jeu:
            data['jeux_robot']['score1'] = jeu.score1
            data['jeux_robot']['score2'] = jeu.score2
            data['jeux_robot']['score3'] = jeu.score3
            data['jeux_robot']['meilleur'] = max(jeu.score1, jeu.score2, jeu.score3)
            data['jeux_robot']['prof'] = (jeu.note_prof1 + jeu.note_prof2 + jeu.note_prof3)

        # Conception Robot
        conception = ConceptionRobot.query.filter_by(equipe_id=equipe.id).first()
        if conception:
            total_conception = (
                conception.identify_Strategy + conception.identify_research +
                conception.design_ideas + conception.design_building +
                conception.create_attach + conception.create_code +
                conception.iterate_testing + conception.iterate_improv +
                conception.communication_impact + conception.communication_fun
            )
            data['conception']['total'] = total_conception
            data['conception']['note'] = round(total_conception / 40 * 100, 1)

        # Innovation
        innovation = Innovation.query.filter_by(equipe_id=equipe.id).first()
        if innovation:
            total_innovation = (
                innovation.identify_define + innovation.identify_research +
                innovation.design_plan + innovation.design_Teamworks +
                innovation.create_innovation + innovation.create_model +
                innovation.iterate_sharing + innovation.iterate_improv +
                innovation.communication_impact + innovation.communication_fun
            )
            data['innovation']['total'] = total_innovation
            data['innovation']['note'] = round(total_innovation / 40 * 100, 1)

        # Core Values (Esprit d'Equipe) - meme formule que le classement jury
        total_core = _compute_core_values_total(conception, innovation, jeu)
        data['core_values']['total'] = total_core
        data['core_values']['note'] = round(total_core / 47.2 * 100, 1) if total_core > 0 else 0

        scores_data.append(data)

    # Créer les classements pour chaque catégorie
    classement_robot = sorted(scores_data, key=lambda x: x['jeux_robot']['meilleur'], reverse=True)
    classement_conception = sorted(scores_data, key=lambda x: x['conception']['total'], reverse=True)
    classement_innovation = sorted(scores_data, key=lambda x: x['innovation']['total'], reverse=True)
    classement_core = sorted(scores_data, key=lambda x: x['core_values']['total'], reverse=True)

    # Créer un dictionnaire avec les rangs pour chaque équipe
    rangs = {}
    for equipe in equipes:
        rangs[equipe.id] = {
            'rank_robot': 0,
            'rank_conception': 0,
            'rank_innovation': 0,
            'rank_core': 0
        }

    # Assigner les rangs pour chaque catégorie
    for idx, item in enumerate(classement_robot, 1):
        rangs[item['equipe'].id]['rank_robot'] = idx
    for idx, item in enumerate(classement_conception, 1):
        rangs[item['equipe'].id]['rank_conception'] = idx
    for idx, item in enumerate(classement_innovation, 1):
        rangs[item['equipe'].id]['rank_innovation'] = idx
    for idx, item in enumerate(classement_core, 1):
        rangs[item['equipe'].id]['rank_core'] = idx

    # Créer le classement général (somme des rangs - plus petit = meilleur)
    classement_general = []
    for data in scores_data:
        equipe_id = data['equipe'].id
        total_rank = (rangs[equipe_id]['rank_robot'] + 
                     rangs[equipe_id]['rank_conception'] + 
                     rangs[equipe_id]['rank_innovation'] + 
                     rangs[equipe_id]['rank_core'])
        classement_general.append({
            'equipe': data['equipe'],
            'rank_robot': rangs[equipe_id]['rank_robot'],
            'rank_conception': rangs[equipe_id]['rank_conception'],
            'rank_innovation': rangs[equipe_id]['rank_innovation'],
            'rank_core': rangs[equipe_id]['rank_core'],
            'total_rank': total_rank
        })

    # Trier le classement général par total_rank (ascendant)
    classement_general = sorted(classement_general, key=lambda x: x['total_rank'])

    classements = {
        'classement_robot': classement_robot,
        'classement_conception': classement_conception,
        'classement_innovation': classement_innovation,
        'classement_core': classement_core,
        'classement_general': classement_general
    }

    return scores_data, classements


### Start application Flask
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

