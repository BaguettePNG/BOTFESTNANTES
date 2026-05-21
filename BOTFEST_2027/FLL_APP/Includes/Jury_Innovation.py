from Includes.Parameter import db

class Innovation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    equipe_id = db.Column(
        db.Integer,
        db.ForeignKey("equipe.id", ondelete="CASCADE"),
        nullable=False
    )

    identify_define = db.Column(db.Float, nullable=False)
    identify_research = db.Column(db.Float, nullable=False)
    design_plan = db.Column(db.Float, nullable=False)
    design_Teamworks = db.Column(db.Float, nullable=False)
    create_innovation = db.Column(db.Float, nullable=False)
    create_model = db.Column(db.Float, nullable=False)
    iterate_sharing = db.Column(db.Float, nullable=False)
    iterate_improv = db.Column(db.Float, nullable=False)
    communication_impact = db.Column(db.Float, nullable=False)
    communication_fun = db.Column(db.Float, nullable=False)
