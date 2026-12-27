"""Folge 6, "Opa fährt über Rot". One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("g1", "oma", "Herbert, FAHR!", .06),
    ("h1", "opa", "Es ist ROT!", .85),
    ("g2", "oma", "Diesmal steh ICH nicht im Weg!", .12),
    ("h3", "opa", "Fünfzig Jahre ohne einen Punkt, Hilde!", .45),
    ("a2", "fahrer", "Da drin liegt ein KIND!", 2.4),
    ("h4", "opa", "Da drin … lag ich.", 2.2),
    ("g3", "oma", "Langsam …", .6),
    ("g4", "oma", "STOPP!", 2.0),
    ("g5", "oma", "Jetzt!", 6.9),
    ("h5", "opa", "Du hast GEWINKT?!", .15),
    ("g7", "oma", "Ich brauch doch ein neues PASSFOTO!", 2.75),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
