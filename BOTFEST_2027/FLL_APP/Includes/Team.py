from Includes.Parameter import db

class Equipe(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    lettres = db.Column(db.String(10), nullable=False)
    nom = db.Column(db.String(100), nullable=False)
    ville = db.Column(db.String(100), nullable=False)
    nb_joueurs = db.Column(db.Integer, nullable=False)

    jeux_du_robot = db.relationship(
        "JeuxDuRobot",
        cascade="all, delete-orphan",
        backref="equipe"
    )

    conception_robot = db.relationship(
        "ConceptionRobot",
        cascade="all, delete-orphan",
        backref="equipe"
    )

    innovation = db.relationship(
        "Innovation",
        cascade="all, delete-orphan",
        backref="equipe"
    )

    core_value = db.relationship(
        "CoreValue",
        cascade="all, delete-orphan",
        backref="equipe"
    )

    def __repr__(self):
        return f"<Equipe {self.nom}>"
