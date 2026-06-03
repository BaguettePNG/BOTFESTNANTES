from Includes.Parameter import *

@app.route("/")
def Accueil():
    return render_template("Accueil.html")

@app.route("/BotFestNantes2027")
def BotFestNantes2027():
    return render_template("BotFestNantes2027.html")

@app.route("/FinalNational")
def FinalNational():
    return render_template("FinalNational.html")

@app.route("/FinalInternationale")
def FinalInternationale():
    return render_template("FinalInternationale.html")

@app.route("/Communication")
def Communication():
    return render_template("Communication.html")


@app.route("/Contact")
def Contact():
    return render_template("Contact.html")

### Start application Flask
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)