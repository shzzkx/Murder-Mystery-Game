import sqlite3

rooms = [
    (1, "Foyer", "It's a large place.", "Talk to the butler.", "Open the shoe closet.",
     "The butler says, 'If the librarian killed someone, they'd have used the wrench. Also, I'm sure the gardener would not have killed someone in the bedroom.'",
     "The door to the shoe closet is locked. You don't have a key, but maybe you could open the door with the wrench. Maybe try looking for one."),
    (2, "Bedroom", "It has a bed and a window.", "Look under the bed.", "Fold the blankets.",
     "You get down on the floor and look underneath the bed. Between the bedframe's slats and the carpet, someone has stashed the washing machine!",
     "You notice the bed is unmade, and it ticks you off. You decide to fold everything. However, the folds never quite look right to you, and in a fit of rage, you carefully unfold every item and place it back exactly where you found it."),
    (3, "Theatre", "It has a stage made of dark brown wood and garishly-yellow lights.", "Look behind the stage's curtains.", "Check between the seats.",
     "You look behind the velvet curtains and see a bookmark. The librarian was here!",
     "You feel in between each of the cushioned seats and eventually find a gun! You put the gun in your pocket since you might need it later."),
]
with sqlite3.connect("info.db") as db:
    db.execute("DROP TABLE IF EXISTS set_2")
    db.execute("CREATE TABLE set_2 (id INTEGER PRIMARY KEY NOT NULL, location TEXT NOT NULL, description TEXT NOT NULL, option_1 TEXT NOT NULL, option_2 TEXT NOT NULL, response_1 TEXT NOT NULL, response_2 TEXT NOT NULL)")
    db.executemany("INSERT INTO set_2 VALUES (?,?,?,?,?,?,?)", rooms)
