"""Folge 6, "Opa fährt über Rot". One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("g1", "oma", "Herbert, FAHR!", .06),
    ("h1", "opa", "Es ist ROT!", .85),
    ("g2", "oma", "Diesmal steh ICH nicht im Weg!", .12),
    ("h2", "opa", "Nein. Diesmal ICH.", .3),
    ("a1", "fahrer", "Da vorne! Mach PLATZ!", .12),
    ("h3", "opa", "Fünfzig Jahre ohne einen Punkt, Hilde!", 2.3),
    ("h4", "opa", "Da drin … lag ich.", 3.1),
    ("g3", "oma", "Langsam …", .7),
    ("g4", "oma", "STOPP!", 2.15),
    ("g5", "oma", "Jetzt!", 4.5),
    ("g6", "oma", "Jetzt hat DER da drin auch eine Chance.", 2.5),
    ("h5", "opa", "Du hast GEWINKT?!", .15),
    ("g7", "oma", "Ich brauch doch ein neues PASSFOTO!", 2.75),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
