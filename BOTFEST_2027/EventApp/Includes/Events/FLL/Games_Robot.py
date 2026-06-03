from Includes.Parameter import db

class JeuxDuRobot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    equipe_id = db.Column(
        db.Integer,
        db.ForeignKey("equipe.id", ondelete="CASCADE"),
        nullable=False
    )

    note_prof1 = db.Column(db.Float, nullable=False)
    score1 = db.Column(db.Float, nullable=False)
    note_prof2 = db.Column(db.Float, nullable=False)
    score2 = db.Column(db.Float, nullable=False)
    note_prof3 = db.Column(db.Float, nullable=False)
    score3 = db.Column(db.Float, nullable=False)

    # Relation avec les scores détaillés des missions
    scores_matches = db.relationship(
        "ScoresMatch",
        cascade="all, delete-orphan",
        backref="jeu_robot"
    )


class ScoresMatch(db.Model):
    """Table pour stocker les scores détaillés de chaque mission par match"""
    id = db.Column(db.Integer, primary_key=True)
    jeu_robot_id = db.Column(
        db.Integer,
        db.ForeignKey("jeux_du_robot.id", ondelete="CASCADE"),
        nullable=False
    )
    
    match_num = db.Column(db.Integer, nullable=False)  # Match 1, 2 ou 3
    arbitre = db.Column(db.String(100))
    
    # Missions principales (M00 à M15)
    m00 = db.Column(db.Float, default=0)
    m01 = db.Column(db.Float, default=0)  # Score total M01 (dépôts × 10 + bonus brosse)
    m02 = db.Column(db.Float, default=0)
    m03 = db.Column(db.Float, default=0)
    m04 = db.Column(db.Float, default=0)
    m05 = db.Column(db.Float, default=0)
    m06 = db.Column(db.Float, default=0)
    m07 = db.Column(db.Float, default=0)
    m08 = db.Column(db.Float, default=0)
    m09 = db.Column(db.Float, default=0)
    m10 = db.Column(db.Float, default=0)
    m11 = db.Column(db.Float, default=0)
    m12 = db.Column(db.Float, default=0)
    m13 = db.Column(db.Float, default=0)
    m14 = db.Column(db.Float, default=0)
    m15 = db.Column(db.Float, default=0)
    
    # Jetons de précision
    precision = db.Column(db.Float, default=0)
    
    # Professionnalisme
    note_professionnalisme = db.Column(db.Float, default=0)
    
    # Score total
    score_total = db.Column(db.Float, default=0)
    
    # Signature (stockée en base64)
    signature_data = db.Column(db.Text)
    
    # Timestamp
    date_enregistrement = db.Column(db.DateTime, default=db.func.now())
