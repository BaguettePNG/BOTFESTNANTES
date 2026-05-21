"""Exporte les tables de la base equipes.db vers un fichier Excel."""
import os
import sqlite3
from datetime import datetime

import pandas as pd


BASEDIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASEDIR, "equipes.db")
OUTPUT_DIR = os.path.join(BASEDIR, "OUTPUT_EXEL")


def _get_tables(conn):
    query = "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    return [row[0] for row in conn.execute(query).fetchall()]


def _dedupe_by_team(df):
    if "equipe_id" not in df.columns:
        return df
    sort_cols = ["equipe_id"]
    if "id" in df.columns:
        sort_cols.append("id")
    return df.sort_values(sort_cols).drop_duplicates(subset=["equipe_id"], keep="first")


def _build_score_general_sheet(conn):
    tables = set(_get_tables(conn))

    equipes = pd.read_sql_query("SELECT * FROM equipe", conn) if "equipe" in tables else pd.DataFrame()
    jeux = pd.read_sql_query("SELECT * FROM jeux_du_robot", conn) if "jeux_du_robot" in tables else pd.DataFrame()
    conception = pd.read_sql_query("SELECT * FROM conception_robot", conn) if "conception_robot" in tables else pd.DataFrame()
    innovation = pd.read_sql_query("SELECT * FROM innovation", conn) if "innovation" in tables else pd.DataFrame()

    if equipes.empty:
        return pd.DataFrame()

    # Jeux du robot
    if not jeux.empty:
        jeux = _dedupe_by_team(jeux.copy())
        jeux["robot_meilleur"] = jeux[["score1", "score2", "score3"]].max(axis=1)
        jeux["robot_prof"] = jeux[["note_prof1", "note_prof2", "note_prof3"]].sum(axis=1)
        jeux = jeux[["equipe_id", "score1", "score2", "score3", "robot_meilleur", "robot_prof"]]
    else:
        jeux = pd.DataFrame(columns=["equipe_id", "score1", "score2", "score3", "robot_meilleur", "robot_prof"])

    # Conception robot
    conception_cols = [
        "identify_Strategy", "identify_research", "design_ideas", "design_building",
        "create_attach", "create_code", "iterate_testing", "iterate_improv",
        "communication_impact", "communication_fun"
    ]
    if not conception.empty:
        conception = _dedupe_by_team(conception.copy())
        for col in conception_cols:
            if col not in conception.columns:
                conception[col] = 0
        conception["conception_total"] = conception[conception_cols].sum(axis=1)
        conception_core_cols = [
            "identify_research", "design_ideas", "iterate_improv", "communication_impact", "communication_fun"
        ]
        conception = conception[["equipe_id", "conception_total"] + conception_core_cols]
        conception = conception.rename(columns={col: f"cr_{col}" for col in conception_core_cols})
    else:
        conception = pd.DataFrame(columns=[
            "equipe_id", "conception_total",
            "cr_identify_research", "cr_design_ideas", "cr_iterate_improv", "cr_communication_impact", "cr_communication_fun"
        ])

    # Innovation
    innovation_cols = [
        "identify_define", "identify_research", "design_plan", "design_Teamworks",
        "create_innovation", "create_model", "iterate_sharing", "iterate_improv",
        "communication_impact", "communication_fun"
    ]
    if not innovation.empty:
        innovation = _dedupe_by_team(innovation.copy())
        for col in innovation_cols:
            if col not in innovation.columns:
                innovation[col] = 0
        innovation["innovation_total"] = innovation[innovation_cols].sum(axis=1)
        innovation_core_cols = [
            "identify_research", "design_Teamworks", "create_innovation", "communication_impact", "communication_fun"
        ]
        innovation = innovation[["equipe_id", "innovation_total"] + innovation_core_cols]
        innovation = innovation.rename(columns={col: f"in_{col}" for col in innovation_core_cols})
    else:
        innovation = pd.DataFrame(columns=[
            "equipe_id", "innovation_total",
            "in_identify_research", "in_design_Teamworks", "in_create_innovation", "in_communication_impact", "in_communication_fun"
        ])

    # Core Values (meme regle que classement)
    merged = equipes.merge(jeux, left_on="id", right_on="equipe_id", how="left")
    merged = merged.merge(conception, left_on="id", right_on="equipe_id", how="left")
    merged = merged.merge(innovation, left_on="id", right_on="equipe_id", how="left")

    for col in merged.columns:
        if merged[col].dtype.kind in "biufc":
            merged[col] = merged[col].fillna(0)

    core_total = (
        merged["in_identify_research"] + 
        merged["in_design_Teamworks"] +
        merged["in_create_innovation"] +
        merged["in_communication_impact"] + merged["in_communication_fun"] +
        merged["cr_identify_research"] + 
        merged["cr_design_ideas"] +
        merged["cr_iterate_improv"] +
        merged["cr_communication_impact"] + merged["cr_communication_fun"] +
        (merged["robot_prof"] * 0.6)
    )
    merged["core_total"] = core_total
    merged["core_note"] = (merged["core_total"] / 47.2 * 100).round(1)

    # Rangs
    merged["rank_robot"] = merged["robot_meilleur"].rank(method="min", ascending=False).fillna(0).astype(int)
    merged["rank_conception"] = merged["conception_total"].rank(method="min", ascending=False).fillna(0).astype(int)
    merged["rank_innovation"] = merged["innovation_total"].rank(method="min", ascending=False).fillna(0).astype(int)
    merged["rank_core"] = merged["core_total"].rank(method="min", ascending=False).fillna(0).astype(int)
    merged["total_rank"] = merged[["rank_robot", "rank_conception", "rank_innovation", "rank_core"]].sum(axis=1)

    output_cols = [
        "id", "lettres", "nom", "ville", "nb_joueurs",
        "score1", "score2", "score3", "robot_meilleur", "robot_prof",
        "conception_total",
        "innovation_total",
        "core_total",
        "core_note",
        "rank_robot", "rank_conception", "rank_innovation", "rank_core", "total_rank"
    ]
    output = merged[output_cols].copy()
    output = output.sort_values(by=["total_rank", "nom"], ascending=[True, True])

    return output


def export_all_tables_to_excel(output_path):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        tables = _get_tables(conn)
        if not tables:
            raise RuntimeError("Aucune table trouvee dans la base.")

        with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
            score_general_df = _build_score_general_sheet(conn)
            if not score_general_df.empty:
                score_general_df.to_excel(writer, sheet_name="score_general", index=False)

            for table in tables:
                df = pd.read_sql_query(f"SELECT * FROM {table}", conn)
                sheet_name = table[:31]
                df.to_excel(writer, sheet_name=sheet_name, index=False)


if __name__ == "__main__":
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = os.path.join(OUTPUT_DIR, f"export_equipes_{timestamp}.xlsx")
    export_all_tables_to_excel(output_file)
    print(f"Excel cree: {output_file}")
