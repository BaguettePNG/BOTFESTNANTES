from Includes.Parameter import db

class ConceptionRobot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    equipe_id = db.Column(
        db.Integer,
        db.ForeignKey("equipe.id", ondelete="CASCADE"),
        nullable=False
    )

    identify_Strategy = db.Column(db.Float, nullable=False)
    identify_research = db.Column(db.Float, nullable=False)
    design_ideas = db.Column(db.Float, nullable=False)
    design_building = db.Column(db.Float, nullable=False)
    create_attach = db.Column(db.Float, nullable=False)
    create_code = db.Column(db.Float, nullable=False)
    iterate_testing = db.Column(db.Float, nullable=False)
    iterate_improv = db.Column(db.Float, nullable=False)
    communication_impact = db.Column(db.Float, nullable=False)
    communication_fun = db.Column(db.Float, nullable=False)
