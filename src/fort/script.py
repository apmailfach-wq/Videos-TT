"""Folge 10, "Opa hat Oma vergessen". One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("p1", "opa", "Schlaf ruhig WEITER, Hilde.", .3),
    ("o1", "oma", "Herbert? HERBERT!", 1.75),
    ("o2", "oma", "Dem blauen Auto NACH! Da sitzt ein IDIOT drin!", 1.9),
    ("p2", "opa", "Ich fahr auch extra LANGSAM.", 1.75),
    ("p3", "opa", "PSST! Meine Frau SCHLÄFT!", 1.35),
    ("p4", "opa", "Heute schnarchst du ja GAR nicht.", 1.0),
    ("f1", "finn", "Opa, wo ist OMA?", .15),
    ("p5", "opa", "Leise! Die schläft HINTEN.", .2),
    ("f2", "finn", "Die hat grad von der TANKSTELLE angerufen!", 2.7),
    ("p6", "opa", "Hilde?", 1.1),
    ("o3", "oma", "RECHTS RAN!", 1.65),
    ("p8", "opa", "Ich wollte dich nicht WECKEN.", 1.35),
    ("o4", "oma", "Fahren Sie. Er merkt's ja EH nicht.", .85),
    ("p7", "opa", "Hilde? HILDE!", 1.3),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
