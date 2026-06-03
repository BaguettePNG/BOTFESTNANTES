from flask import Flask, render_template, request, redirect, url_for, flash, abort, send_file
from flask_sqlalchemy import SQLAlchemy
import pandas as pd
from datetime import datetime
from io import BytesIO
import os
basedir = os.path.abspath(os.path.dirname(__file__))

from Includes.Events.FLL.Team import Equipe
from Includes.Events.FLL.Games_Robot import JeuxDuRobot, ScoresMatch
from Includes.Events.FLL.Jury_Conception import ConceptionRobot
from Includes.Events.FLL.Jury_Innovation import Innovation
from Includes.Events.FLL.Jury_Core import CoreValue

# Configuration des chemins pour les templates et fichiers statiques
project_dir = os.path.abspath(os.path.join(basedir, os.pardir))
template_dir = os.path.join(project_dir, 'templates')
static_dir = os.path.join(project_dir, 'static')

if not os.path.isdir(template_dir):
	legacy_root = os.path.abspath(
		os.path.join(project_dir, os.pardir, os.pardir, 'BOTFEST_2026', 'FLL_APP')
	)
	legacy_templates = os.path.join(legacy_root, 'templates')
	legacy_static = os.path.join(legacy_root, 'static')

	if os.path.isdir(legacy_templates):
		template_dir = legacy_templates
	if os.path.isdir(legacy_static):
		static_dir = legacy_static

app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
app.secret_key = 'ton_secret_key'  							
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'equipes.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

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

@app.route("/team", methods=["GET", "POST"])
def team():
    if request.method == "POST":
        try:
            nb_joueurs = int(request.form["nb_joueurs"])
            if nb_joueurs < 1:
                flash("Le nombre de joueurs doit etre au moins 1.", "warning")
                return redirect(url_for("team"))
        except ValueError:
            flash("Le nombre de joueurs doit etre un nombre entier.", "warning")
            return redirect(url_for("team"))

        equipe = Equipe(
            lettres=request.form["lettres"],
            nom=request.form["nom"],
            ville=request.form["ville"],
            nb_joueurs=nb_joueurs,
        )
        db.session.add(equipe)
        db.session.commit()
        flash("Equipe ajoutee avec succes !", "success")
        return redirect(url_for("team"))

    equipes = Equipe.query.all()
    return render_template("FLL/team.html", equipes=equipes)


@app.route("/team/delete/<int:id>", methods=["POST"])
def delete_team(id):
    equipe = Equipe.query.get_or_404(id)
    db.session.delete(equipe)
    db.session.commit()
    flash("Equipe supprimee avec toutes ses evaluations.", "success")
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
            nb_joueurs=int(row["nb_joueurs"]),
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
                flash("Le nombre de joueurs doit etre au moins 1.", "warning")
                return redirect(url_for("edit_team", id=id))
        except ValueError:
            flash("Le nombre de joueurs doit etre un nombre entier.", "warning")
            return redirect(url_for("edit_team", id=id))

        equipe.lettres = request.form["lettres"]
        equipe.nom = request.form["nom"]
        equipe.ville = request.form["ville"]
        equipe.nb_joueurs = nb_joueurs
        db.session.commit()
        flash("Equipe modifiee avec succes !", "success")
        return redirect(url_for("team"))

    return render_template("FLL/edit_team.html", equipe=equipe)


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
            note_prof1=note_prof1,
            score1=score1,
            note_prof2=note_prof2,
            score2=score2,
            note_prof3=note_prof3,
            score3=score3,
        )
        db.session.add(jeu)
        db.session.commit()
        flash("Jeu du robot ajoute pour l'equipe avec succes !", "success")
        return redirect(url_for("jeux_robot"))

    return render_template("FLL/Jeux_Robot_main.html", equipes=equipes)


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
            "communiquer_enthousiasme": e.communication_fun,
        }

    if request.method == "POST":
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
                "communiquer_enthousiasme": "communication_fun",
            }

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
                        flash(f"Le champ '{field_form}' pour l'equipe {equipe.nom} doit etre un nombre.", "warning")
                        return redirect(url_for("esprit_equipe"))
                    if val < 1 or val > 4:
                        flash(f"Le champ '{field_form}' de l'equipe {equipe.nom} doit etre entre 1 et 4.", "warning")
                        return redirect(url_for("esprit_equipe"))
                    valeurs[field_db] = val

                if not valeurs:
                    continue

                existing = ConceptionRobot.query.filter_by(equipe_id=equipe_id).first()
                if existing:
                    for champ, val in valeurs.items():
                        setattr(existing, champ, val)
                else:
                    esprit = ConceptionRobot(equipe_id=equipe_id, **valeurs)
                    db.session.add(esprit)

            db.session.commit()
            flash("Scores enregistres avec succes !", "success")
            return redirect(url_for("esprit_equipe"))
        except Exception as e:
            db.session.rollback()
            flash(f"Erreur : {e}", "danger")
            return redirect(url_for("esprit_equipe"))

    return render_template("FLL/Formulaire_CR.html", equipes=equipes, evaluations=evaluations_existantes)


@app.route("/formulaire", methods=["GET", "POST"])
def formulaire():
    equipes = Equipe.query.all()

    if request.method == "POST":
        equipe_id = request.form.get("equipe_id")
        if equipe_id:
            return redirect(url_for("saisie_score", equipe_id=int(equipe_id)))

    if len(equipes) == 1:
        return redirect(url_for("saisie_score", equipe_id=equipes[0].id))

    return render_template("FLL/formulaire_selection.html", equipes=equipes)


@app.route("/saisie_score/<int:equipe_id>", methods=["GET", "POST"])
def saisie_score(equipe_id):
    equipe = Equipe.query.get_or_404(equipe_id)

    if request.method == "POST":
        try:
            score_calcule = float(request.form.get("total_score_input", 0))
            note_professionnalisme = float(request.form.get("note_prof", 0))
            numero_match = int(request.form.get("match_num", 1))
            arbitre = request.form.get("arbitre", "")

            missions_data = {}
            missions_data['m00'] = float(request.form.get("m00", 0))

            m01_depots = float(request.form.get("m01_depots", 0))
            m01_brosse = float(request.form.get("m01_brosse", 0))
            missions_data['m01'] = (m01_depots * 10) + m01_brosse

            missions_data['m02'] = float(request.form.get("m02", 0)) * 10

            for i in range(3, 6):
                mission_key = f"m{i:02d}"
                missions_data[mission_key] = float(request.form.get(mission_key, 0))

            missions_data['m06'] = float(request.form.get("m06", 0)) * 10
            missions_data['m07'] = float(request.form.get("m07", 0))
            missions_data['m08'] = float(request.form.get("m08", 0)) * 10

            for i in range(9, 14):
                mission_key = f"m{i:02d}" if i < 10 else f"m{i}"
                missions_data[mission_key] = float(request.form.get(mission_key, 0))

            missions_data['m14'] = float(request.form.get("m14", 0)) * 5
            missions_data['m15'] = float(request.form.get("m15", 0)) * 10

            precision = float(request.form.get("precision", 0))
            signature_data = request.form.get("signature_data", "")

            jeu = JeuxDuRobot.query.filter_by(equipe_id=equipe_id).first()
            if not jeu:
                jeu = JeuxDuRobot(
                    equipe_id=equipe_id,
                    note_prof1=0,
                    score1=0,
                    note_prof2=0,
                    score2=0,
                    note_prof3=0,
                    score3=0,
                )
                db.session.add(jeu)
                db.session.flush()

            if numero_match == 1:
                jeu.score1 = score_calcule
                jeu.note_prof1 = note_professionnalisme
            elif numero_match == 2:
                jeu.score2 = score_calcule
                jeu.note_prof2 = note_professionnalisme
            else:
                jeu.score3 = score_calcule
                jeu.note_prof3 = note_professionnalisme

            score_match = ScoresMatch.query.filter_by(jeu_robot_id=jeu.id, match_num=numero_match).first()

            if not score_match:
                score_match = ScoresMatch(jeu_robot_id=jeu.id, match_num=numero_match)
                db.session.add(score_match)

            score_match.arbitre = arbitre
            score_match.precision = precision
            score_match.note_professionnalisme = note_professionnalisme
            score_match.score_total = score_calcule
            score_match.signature_data = signature_data

            score_match.m00 = missions_data.get('m00', 0)
            score_match.m01 = missions_data.get('m01', 0)
            for i in range(2, 16):
                mission_key = f"m{i:02d}" if i < 10 else f"m{i}"
                mission_value = missions_data.get(mission_key, 0)
                setattr(score_match, mission_key, mission_value)

            db.session.commit()
            flash(f"Score du match {numero_match} enregistre pour {equipe.nom} ! ({score_calcule:.0f} pts)", "success")
            return redirect(url_for("formulaire"))

        except Exception as e:
            db.session.rollback()
            flash(f"Erreur lors de l'enregistrement : {str(e)}", "danger")
            return redirect(url_for("saisie_score", equipe_id=equipe_id))

    jeu = JeuxDuRobot.query.filter_by(equipe_id=equipe_id).first()
    scores_existants = {}
    if jeu:
        for match_num in [1, 2, 3]:
            score = ScoresMatch.query.filter_by(jeu_robot_id=jeu.id, match_num=match_num).first()
            if score:
                scores_existants[match_num] = {
                    'arbitre': score.arbitre,
                    'note_professionnalisme': score.note_professionnalisme,
                    'precision': score.precision,
                    'score_total': score.score_total,
                    'signature_data': score.signature_data,
                    'm00': score.m00,
                    'm01': score.m01,
                    'm02': int(score.m02 / 10) if score.m02 else 0,
                    'm03': score.m03,
                    'm04': score.m04,
                    'm05': score.m05,
                    'm06': int(score.m06 / 10) if score.m06 else 0,
                    'm07': score.m07,
                    'm08': int(score.m08 / 10) if score.m08 else 0,
                    'm09': score.m09,
                    'm10': score.m10,
                    'm11': score.m11,
                    'm12': score.m12,
                    'm13': score.m13,
                    'm14': int(score.m14 / 5) if score.m14 else 0,
                    'm15': int(score.m15 / 10) if score.m15 else 0,
                }
            else:
                scores_existants[match_num] = None

    return render_template("FLL/feuille_calcul.html", equipe=equipe, scores_existants=scores_existants)


@app.route("/Scores_Jury")
def classement():
    classement_conception = []
    for e in ConceptionRobot.query.all():
        total = (
            e.identify_Strategy + e.identify_research + e.design_ideas + e.design_building +
            e.create_attach + e.create_code + e.iterate_testing + e.iterate_improv +
            e.communication_impact + e.communication_fun
        )
        classement_conception.append((e.equipe.nom, total))
    classement_conception.sort(key=lambda x: x[1], reverse=True)

    classement_innovation = []
    for e in Innovation.query.all():
        total = (
            e.identify_define + e.identify_research + e.design_plan + e.design_Teamworks +
            e.create_innovation + e.create_model + e.iterate_sharing + e.iterate_improv +
            e.communication_impact + e.communication_fun
        )
        classement_innovation.append((e.equipe.nom, total))
    classement_innovation.sort(key=lambda x: x[1], reverse=True)

    classement_core_values = []
    for equipe in Equipe.query.all():
        conception = ConceptionRobot.query.filter_by(equipe_id=equipe.id).first()
        innovation = Innovation.query.filter_by(equipe_id=equipe.id).first()
        jeu = JeuxDuRobot.query.filter_by(equipe_id=equipe.id).first()
        total_core = _compute_core_values_total(conception, innovation, jeu)
        classement_core_values.append((equipe.nom, total_core))
    classement_core_values.sort(key=lambda x: x[1], reverse=True)

    return render_template(
        "FLL/Scores_Jury.html",
        classement_conception=classement_conception,
        classement_innovation=classement_innovation,
        classement_core_values=classement_core_values,
    )


@app.route("/Formulaire_PI", methods=["GET", "POST"])
def formulaire_pi():
    equipes = Equipe.query.all()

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
            "communication_enthusiasm": e.communication_fun,
        }

    if request.method == "POST":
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
                "communication_enthusiasm": "communication_fun",
            }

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
                        flash(f"Le champ '{field_form}' pour l'equipe {equipe.nom} doit etre un nombre.", "warning")
                        return redirect(url_for("formulaire_pi"))
                    if val < 1 or val > 4:
                        flash(f"Le champ '{field_form}' de l'equipe {equipe.nom} doit etre entre 1 et 4.", "warning")
                        return redirect(url_for("formulaire_pi"))
                    valeurs[field_db] = val

                if not valeurs:
                    continue

                existing = Innovation.query.filter_by(equipe_id=equipe_id).first()
                if existing:
                    for champ, val in valeurs.items():
                        setattr(existing, champ, val)
                else:
                    innovation = Innovation(equipe_id=equipe_id, **valeurs)
                    db.session.add(innovation)

            db.session.commit()
            flash("Scores du Projet Innovation enregistres avec succes !", "success")
            return redirect(url_for("formulaire_pi"))
        except Exception as e:
            db.session.rollback()
            flash(f"Erreur : {e}", "danger")
            return redirect(url_for("formulaire_pi"))

    return render_template("FLL/Formulaire_PI.html", equipes=equipes, evaluations=evaluations_existantes)


@app.route("/Formulaire_EE", methods=["GET", "POST"])
def formulaire_ee():
    flash("La section Esprit d'Equipe est supprimee. Veuillez utiliser Conception du Robot, Projet d'Innovation et Jeux du Robot.", "info")
    return redirect(url_for("classement"))


@app.route("/score")
def score():
    equipes = Equipe.query.all()
    return render_template("FLL/score_robot.html", equipes=equipes)


@app.route("/affichage")
def affichage():
    equipes = Equipe.query.all()
    return render_template("FLL/affichage_public.html", equipes=equipes)


@app.route("/jury", methods=["GET", "POST"])
def jury_main():
    equipes = Equipe.query.all()
    return render_template("FLL/jury_main.html", equipes=equipes)


@app.route("/parametres")
def parametres():
    return "Page Parametres"


@app.route("/planning")
@app.route("/Planning")
def planning():
    flash("Planning non configure dans cette integration.", "info")
    return redirect(url_for("home"))


@app.route("/score_general")
def score_general_selection():
    scores_data, classements = _build_scores_data_and_rankings()
    return render_template(
        "FLL/score_general_selection.html",
        scores_data=scores_data,
        classement_robot=classements['classement_robot'],
        classement_conception=classements['classement_conception'],
        classement_innovation=classements['classement_innovation'],
        classement_core=classements['classement_core'],
        classement_general=classements['classement_general'],
    )


@app.route("/classement")
def classement_general():
    _, classements = _build_scores_data_and_rankings()
    return render_template(
        "FLL/classement.html",
        classement_robot=classements['classement_robot'],
        classement_conception=classements['classement_conception'],
        classement_innovation=classements['classement_innovation'],
        classement_core=classements['classement_core'],
        classement_general=classements['classement_general'],
    )


@app.route("/score_general/<int:equipe_id>")
def score_general_detail(equipe_id=None):
    scores_data, classements = _build_scores_data_and_rankings()

    if equipe_id:
        Equipe.query.get_or_404(equipe_id)
        scores_data = [d for d in scores_data if d['equipe'].id == equipe_id]

    return render_template(
        "FLL/score_general_selection.html",
        scores_data=scores_data,
        classement_robot=classements['classement_robot'],
        classement_conception=classements['classement_conception'],
        classement_innovation=classements['classement_innovation'],
        classement_core=classements['classement_core'],
        classement_general=classements['classement_general'],
    )


def _build_scores_data_and_rankings():
    equipes = Equipe.query.all()

    scores_data = []
    for equipe in equipes:
        data = {
            'equipe': equipe,
            'jeux_robot': {'score1': 0, 'score2': 0, 'score3': 0, 'meilleur': 0, 'prof': 0},
            'conception': {'total': 0, 'note': 0},
            'innovation': {'total': 0, 'note': 0},
            'core_values': {'total': 0, 'note': 0},
        }

        jeu = JeuxDuRobot.query.filter_by(equipe_id=equipe.id).first()
        if jeu:
            data['jeux_robot']['score1'] = jeu.score1
            data['jeux_robot']['score2'] = jeu.score2
            data['jeux_robot']['score3'] = jeu.score3
            data['jeux_robot']['meilleur'] = max(jeu.score1, jeu.score2, jeu.score3)
            data['jeux_robot']['prof'] = jeu.note_prof1 + jeu.note_prof2 + jeu.note_prof3

        conception = ConceptionRobot.query.filter_by(equipe_id=equipe.id).first()
        if conception:
            total_conception = (
                conception.identify_Strategy + conception.identify_research + conception.design_ideas +
                conception.design_building + conception.create_attach + conception.create_code +
                conception.iterate_testing + conception.iterate_improv + conception.communication_impact +
                conception.communication_fun
            )
            data['conception']['total'] = total_conception
            data['conception']['note'] = round(total_conception / 40 * 100, 1)

        innovation = Innovation.query.filter_by(equipe_id=equipe.id).first()
        if innovation:
            total_innovation = (
                innovation.identify_define + innovation.identify_research + innovation.design_plan +
                innovation.design_Teamworks + innovation.create_innovation + innovation.create_model +
                innovation.iterate_sharing + innovation.iterate_improv + innovation.communication_impact +
                innovation.communication_fun
            )
            data['innovation']['total'] = total_innovation
            data['innovation']['note'] = round(total_innovation / 40 * 100, 1)

        total_core = _compute_core_values_total(conception, innovation, jeu)
        data['core_values']['total'] = total_core
        data['core_values']['note'] = round(total_core / 47.2 * 100, 1) if total_core > 0 else 0

        scores_data.append(data)

    classement_robot = sorted(scores_data, key=lambda x: x['jeux_robot']['meilleur'], reverse=True)
    classement_conception = sorted(scores_data, key=lambda x: x['conception']['total'], reverse=True)
    classement_innovation = sorted(scores_data, key=lambda x: x['innovation']['total'], reverse=True)
    classement_core = sorted(scores_data, key=lambda x: x['core_values']['total'], reverse=True)

    rangs = {}
    for equipe in equipes:
        rangs[equipe.id] = {
            'rank_robot': 0,
            'rank_conception': 0,
            'rank_innovation': 0,
            'rank_core': 0,
        }

    for idx, item in enumerate(classement_robot, 1):
        rangs[item['equipe'].id]['rank_robot'] = idx
    for idx, item in enumerate(classement_conception, 1):
        rangs[item['equipe'].id]['rank_conception'] = idx
    for idx, item in enumerate(classement_innovation, 1):
        rangs[item['equipe'].id]['rank_innovation'] = idx
    for idx, item in enumerate(classement_core, 1):
        rangs[item['equipe'].id]['rank_core'] = idx

    classement_general = []
    for data in scores_data:
        equipe_id = data['equipe'].id
        total_rank = (
            rangs[equipe_id]['rank_robot'] + rangs[equipe_id]['rank_conception'] +
            rangs[equipe_id]['rank_innovation'] + rangs[equipe_id]['rank_core']
        )
        classement_general.append(
            {
                'equipe': data['equipe'],
                'rank_robot': rangs[equipe_id]['rank_robot'],
                'rank_conception': rangs[equipe_id]['rank_conception'],
                'rank_innovation': rangs[equipe_id]['rank_innovation'],
                'rank_core': rangs[equipe_id]['rank_core'],
                'total_rank': total_rank,
            }
        )

    classement_general = sorted(classement_general, key=lambda x: x['total_rank'])

    classements = {
        'classement_robot': classement_robot,
        'classement_conception': classement_conception,
        'classement_innovation': classement_innovation,
        'classement_core': classement_core,
        'classement_general': classement_general,
    }

    return scores_data, classements


with app.app_context():
    db.create_all()