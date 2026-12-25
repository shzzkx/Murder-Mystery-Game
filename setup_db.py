"""Builds the case tables in info.db. Edit the data below, then run: python setup_db.py"""
import sqlite3

# STAND-INS for the theatre case: replace with your real weapons and solution
W2, W3 = "knife", "rope"
THEATRE_ANSWER = ("Librarian", "gun", "Theatre")

CASES = [
    {
        "title": "The library case",
        "suspects": ["Maid", "Butler", "Cook"],
        "weapons": ["pillow", "gun", "wrench"],
        "answer": ("Maid", "pillow", "Library"),
        "rooms": None,  # copied from your set_1 table
    },
    {
        "title": "The theatre case",
        "suspects": ["Librarian", "Gardener", "Cook"],
        "weapons": ["gun", W2, W3],
        "answer": THEATRE_ANSWER,
        "rooms": [
            ("Foyer", "It's a large place.", [
                {"label": "Talk to the butler.",
                 "text": "The butler says, 'If the librarian killed someone, they'd have used the gun. "
                         "Also, I'm sure the gardener would not have killed someone in the bedroom.'"},
                {"label": "Open the shoe closet.",
                 "text": "The door to the shoe closet is locked. You don't have a key, but maybe you "
                         "could open the door with the gun. Maybe try looking for one.",
                 "needs": "gun",
                 "text_with_item": "You shoot open the door with the gun and look inside to find "
                                   "a puddle of olive oil. The cook was here!"},
            ]),
            ("Bedroom", "It has a bed and a window.", [
                {"label": "Look under the bed.",
                 "text": "You get down on the floor and look underneath the bed. Between the bedframe's "
                         f"slats and the carpet, someone has stashed the {W3}!"},
                {"label": "Fold the blankets.",
                 "text": "You notice the bed is unmade, and it ticks you off. You decide to fold "
                         "everything. However, the folds never quite look right to you, and in a fit of "
                         "rage, you carefully unfold every item and place it back exactly where you found it."},
            ]),
            ("Theatre", "It has a stage made of dark brown wood and garishly-yellow lights.", [
                {"label": "Look behind the stage's curtains.",
                 "text": "You look behind the velvet curtains and see a bookmark. The librarian was here!"},
                {"label": "Check between the seats.",
                 "text": "You feel in between each of the cushioned seats and eventually find a gun! "
                         "You put the gun in your pocket since you might need it later.",
                 "gives": "gun",
                 "text_again": "You've already checked in between the seats before. "
                               "It's where you found the gun."},
            ]),
        ],
    },
]

db = sqlite3.connect("info.db")
original = db.execute("SELECT location, description, option_1, option_2, response_1, response_2 "
                      "FROM set_1 ORDER BY id").fetchall()
CASES[0]["rooms"] = [(name, desc, [{"label": o1, "text": r1}, {"label": o2, "text": r2}])
                     for name, desc, o1, o2, r1, r2 in original]

db.executescript("""
DROP TABLE IF EXISTS actions; DROP TABLE IF EXISTS rooms;
DROP TABLE IF EXISTS choices; DROP TABLE IF EXISTS cases;
CREATE TABLE cases (id INTEGER PRIMARY KEY, title TEXT NOT NULL);
CREATE TABLE choices (id INTEGER PRIMARY KEY, case_id INTEGER NOT NULL REFERENCES cases(id),
    kind TEXT NOT NULL, name TEXT NOT NULL, correct INTEGER NOT NULL);
CREATE TABLE rooms (id INTEGER PRIMARY KEY, case_id INTEGER NOT NULL REFERENCES cases(id),
    name TEXT NOT NULL, description TEXT NOT NULL);
CREATE TABLE actions (id INTEGER PRIMARY KEY, room_id INTEGER NOT NULL REFERENCES rooms(id),
    label TEXT NOT NULL, text TEXT NOT NULL,
    gives TEXT, text_again TEXT, needs TEXT, text_with_item TEXT);
""")

for case in CASES:
    case_id = db.execute("INSERT INTO cases (title) VALUES (?)", (case["title"],)).lastrowid
    names = [room[0] for room in case["rooms"]]
    for kind, options, answer in zip(("suspect", "weapon", "location"),
                                     (case["suspects"], case["weapons"], names), case["answer"]):
        assert answer in options, f"{answer} is not one of the {kind}s"
        for name in options:
            db.execute("INSERT INTO choices (case_id, kind, name, correct) VALUES (?, ?, ?, ?)",
                       (case_id, kind, name, int(name == answer)))
    for name, desc, actions in case["rooms"]:
        room_id = db.execute("INSERT INTO rooms (case_id, name, description) VALUES (?, ?, ?)",
                             (case_id, name, desc)).lastrowid
        for a in actions:
            db.execute("INSERT INTO actions (room_id, label, text, gives, text_again, needs, "
                       "text_with_item) VALUES (?, ?, ?, ?, ?, ?, ?)",
                       (room_id, a["label"], a["text"], a.get("gives"), a.get("text_again"),
                        a.get("needs"), a.get("text_with_item")))
db.commit()
print("info.db is ready")
