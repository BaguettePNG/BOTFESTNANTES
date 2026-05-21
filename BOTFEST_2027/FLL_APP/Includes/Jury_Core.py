from Includes.Parameter import db

class CoreValue(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    equipe_id = db.Column(
        db.Integer,
        db.ForeignKey("equipe.id", ondelete="CASCADE"),
        nullable=False
    )

    discovery_ip = db.Column(db.Float, nullable=False)
    Teamworks_ip = db.Column(db.Float, nullable=False)
    innovation_ip = db.Column(db.Float, nullable=False)
    impact_ip = db.Column(db.Float, nullable=False)
    fun_ip = db.Column(db.Float, nullable=False)
    discovery_rd = db.Column(db.Float, nullable=False)
    inclusion_rd = db.Column(db.Float, nullable=False)
    innovation_rd = db.Column(db.Float, nullable=False)
    impact_rd = db.Column(db.Float, nullable=False)
    fun_rd = db.Column(db.Float, nullable=False)
