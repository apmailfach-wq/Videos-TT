"""Folge 10, "Opa hat Oma vergessen". One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("o1", "oma", "Herbert? HERBERT!", .35),
    ("p1", "opa", "Heute bist du aber schön STILL, Hilde.", 1.0),
    ("o2", "oma", "Dem blauen Auto NACH! Da sitzt ein IDIOT drin!", 1.95),
    ("p2", "opa", "Siehst du? Ohne dein Gemecker fahr ich viel BESSER.", 1.75),
    ("p3", "opa", "Bist du etwa BELEIDIGT?", .85),
    ("p4", "opa", "Na gut. ENTSCHULDIGUNG.", 1.2),
    ("f1", "finn", "Opa, wo ist OMA?", .15),
    ("p5", "opa", "Na, neben MIR. Sie schmollt.", .2),
    ("f2", "finn", "Die hat grad von der TANKSTELLE angerufen!", 2.4),
    ("p6", "opa", "Hilde?", 1.15),
    ("o3", "oma", "RECHTS RAN!", 3.3),
    ("o4", "oma", "Fahren Sie. Er merkt's ja EH nicht.", 1.0),
    ("p7", "opa", "Hilde? HILDE!", 2.1),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
