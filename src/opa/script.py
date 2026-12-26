"""One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("h1", "opa", "DIESER Idiot hat mich fast UMGEBRACHT!", .25),
    ("f1", "finn", "Oma … das bist DU!", .1),
    ("g1", "oma", "Quatsch! So dick ist meine Brille nicht!", .15),
    ("h2", "opa", "Kommt der dir bekannt vor, Hilde?", .5),
    ("g2", "oma", "Nie gesehen!", 2.1),
    ("p1", "cop", "Das lag noch an der Unfallstelle.", 4.5),
    ("g3", "oma", "Das war ich, Herbert. Ich wusste nicht, dass du da liegst.", 1.2),
    ("h3", "opa", "Ich weiß. Das hast du an meinem Bett geflüstert. Jede Nacht.", .5),
    ("h4", "opa", "Das Plakat hab ICH gemalt!", 3.1),
    ("g4", "oma", "Darf ich den auch mal fahren?", .12),
    ("n1", "opa", "NEIN!", 1.75),
]
X = [("nf", "finn", "NEIN!", 0.), ("nc", "cop", "NEIN!", 0.)]                 # shouted together with n1
SCENES, CHORUS = ([dict(key=k, who=w, text=t, gap=g) for k, w, t, g in q] for q in (L, X))
