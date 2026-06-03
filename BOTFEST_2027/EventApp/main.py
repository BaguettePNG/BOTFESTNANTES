from Includes.Parameter import *

from Includes.botfestnantes2027 import Parametre as botfest_params
from Includes.futuroscope2027 import Parametre as fut_params
from Includes.baule2027 import Parametre as baule_params

import socket

from Includes.Events.FLL.Root_FLL import *


@app.route("/")
def Index():
    return render_template("Index.html")

@app.route("/<event_name>", methods=["GET", "POST"])
def EventMain(event_name):
    event = EVENT_MAIN_CONFIG.get(event_name)
    if not event:
        abort(404)
    # Sections to display on the main selection page are loaded from event-specific Parametre modules
    if event_name == 'botfestnantes2027':
        sections = getattr(botfest_params, 'MAIN_SECTION_OPTIONS', [])
    elif event_name == 'nationalfll2027':
        sections = getattr(fut_params, 'MAIN_SECTION_OPTIONS', [])
    elif event_name == 'internationalfll2027':
        sections = getattr(baule_params, 'MAIN_SECTION_OPTIONS', [])
    else:
        sections = []

    password_valid = False
    error_message = None

    if request.method == "POST":
        password = request.form.get("password")
        # Select expected password per event
        expected_password = None
        if event_name == 'botfestnantes2027':
            expected_password = EVENT_BOT_PASSWORD
        elif event_name == 'nationalfll2027':
            expected_password = EVENT_FUT_PASSWORD
        elif event_name == 'internationalfll2027':
            expected_password = EVENT_BAU_PASSWORD

        if expected_password and password and password == expected_password:
            password_valid = True
        else:
            error_message = "Mot de passe incorrect. Veuillez réessayer."
            flash(error_message, "error")

    return render_template("main.html", event=event, sections=sections, password_valid=password_valid, error_message=error_message)

@app.route("/fll")
def home():
    return render_template("FLL/index.html")

### Start application Flask
if __name__ == "__main__":
    port = 5000
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        if sock.connect_ex(("127.0.0.1", port)) == 0:
            port = 5001
            print("[INFO] Port 5000 occupe, demarrage sur 5001.")
    app.run(host="0.0.0.0", port=port, debug=True)