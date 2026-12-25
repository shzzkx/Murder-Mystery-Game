import os

import sqlite3
from contextlib import closing
from flask import Flask, redirect, render_template, request, session

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or os.urandom(24)

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "info.db")


class Database:
    def execute(self, query, *args):
        """Run a SELECT query and return the rows as a list of dictionaries."""
        with closing(sqlite3.connect(DB_PATH)) as connection:
            connection.row_factory = sqlite3.Row
            return [dict(row) for row in connection.execute(query, args)]


db = Database()

# Room text lives in info.db; everything else about a case lives here
CASES = {
    "mansion": {
        "title": "Case 1",
        "table": "set_2",
        "suspects": ["Cook", "Librarian", "Gardener"],
        "weapons": ["Wrench", "Gun", "Washing Machine"],
        "answer": {"suspect": "Cook", "weapon": "Wrench", "location": "Foyer"},
    },
    "manor": {
        "title": "Case 2",
        "table": "set_1",
        "suspects": ["Maid", "Butler", "Cook"],
        "weapons": ["Pillow", "Gun", "Wrench"],
        "answer": {"suspect": "Maid", "weapon": "Pillow", "location": "Library"},
    },
}

# Case 1 item: (room id, option number)
GUN_SPOT = (3, 2)
LOCKED_SPOT = (1, 2)
GUN_AGAIN = "You've already checked in between the seats before. It's where you found the gun."
GUN_USE = ("You shoot open the door with the gun and look inside to find "
           "a puddle of olive oil. The cook was here!")


def current_case():
    return CASES.get(session.get("case"))


def rooms():
    # The table name comes from CASES, never from the player
    return db.execute(f"SELECT * FROM {current_case()['table']} ORDER BY id")


def current_room():
    return next((r for r in rooms() if r["id"] == session.get("location_id")), None)


def fail(link):
    session["redirect_link"] = link
    return redirect("/error")


@app.before_request
def require_case():
    open_pages = ("index", "instructions", "cases", "error", "static")
    if request.endpoint and request.endpoint not in open_pages and not current_case():
        return redirect("/cases")


@app.route("/")
def index():
    session.clear()
    return render_template("homepage.html")


@app.route("/instructions")
def instructions():
    return render_template("instructions.html")


@app.route("/cases", methods=["GET", "POST"])
def cases():
    if request.method == "POST":
        if request.form.get("case") not in CASES:
            return fail("/cases")
        session.clear()
        session["case"] = request.form["case"]
        return redirect("/swl")
    return render_template("cases.html", cases=CASES)


@app.route("/swl")
def swl():
    return render_template("swl.html", case=current_case(),
                           locations=[r["location"] for r in rooms()])


@app.route("/entered")
def entered():
    return render_template("entered.html")


@app.route("/location-change", methods=["GET", "POST"])
def location_change():
    if request.method == "POST":
        room_id = request.form.get("location", type=int)
        if room_id not in [r["id"] for r in rooms()]:
            return fail("/location-change")
        session["location_id"] = room_id
        session["just_entered"] = True
        return redirect("/location")
    return render_template("location-change.html", rooms=rooms())


@app.route("/location", methods=["GET", "POST"])
def location():
    room = current_room()
    if not room:
        return redirect("/location-change")

    if request.method == "POST":
        choice = request.form.get("option", type=int)
        if choice == 3:
            return redirect("/location-change")
        if choice == 4:
            return redirect("/accuse/suspect")
        if choice not in (1, 2):
            return fail("/location")

        text = room[f"response_{choice}"]
        if session["case"] == "mansion":
            spot = (room["id"], choice)
            if spot == GUN_SPOT:
                if session.get("has_gun"):
                    text = GUN_AGAIN
                session["has_gun"] = True
            elif spot == LOCKED_SPOT and session.get("has_gun"):
                text = GUN_USE
        session["response"] = text
        session["just_entered"] = False
        return redirect("/response")

    name = room["location"].lower()
    if session.get("just_entered", True):
        desc = f"You enter the {name}. {room['description']}"
    else:
        desc = f"You're still in the {name}."
    return render_template("location.html", name=room["location"], desc=desc,
                           opt_1=room["option_1"], opt_2=room["option_2"])


@app.route("/response")
def response():
    if "response" not in session:
        return redirect("/location-change")
    return render_template("response.html", response=session["response"])


@app.route("/accuse/<step>", methods=["GET", "POST"])
def accuse(step):
    case = current_case()
    choices = {
        "suspect": case["suspects"],
        "weapon": case["weapons"],
        "location": [r["location"] for r in rooms()],
    }
    if step not in choices:
        return redirect("/accuse/suspect")

    if request.method == "POST":
        pick = request.form.get("pick")
        if pick not in choices[step]:
            return fail(f"/accuse/{step}")
        session[step] = pick
        if step == "suspect":
            return redirect("/accuse/weapon")
        if step == "weapon":
            return redirect("/accuse/location")
        won = all(session.get(k) == v for k, v in case["answer"].items())
        return redirect("/winner" if won else "/loser")

    return render_template("accuse.html", step=step, choices=choices[step])


@app.route("/winner")
def winner():
    return render_template("winner.html")


@app.route("/loser")
def loser():
    return render_template("loser.html")


@app.route("/error")
def error():
    return render_template("error.html", error_message="Something went wrong.",
                           redirect_link=session.get("redirect_link", "/"))


if __name__ == "__main__":
    app.run()
