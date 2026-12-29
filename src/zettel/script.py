"""Folge 8, "Ich hab doch einen ZETTEL geschrieben!". One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("o1", "oma", "Komm, komm! Da ist noch PLATZ!", 1.35),
    ("p1", "opa", "Wir müssen WARTEN, Hilde.", .08),
    ("o2", "oma", "Bei DEM Regen? Ich schreib einen ZETTEL!", 1.85),
    ("o3", "oma", "Wir sind schließlich EHRLICH!", 4.75),
    ("m1", "mutter", "Ein HERZ?!", .15),
    ("m2", "mutter", "Will der mich VERARSCHEN?", .12),
    ("m3", "mutter", "Ich ruf die POLIZEI!", .5),
    ("f1", "finn", "Oma? Warum sind deine Finger BLAU?", 1.0),
    ("o4", "oma", "Herbert … der REGEN.", .12),
    ("o5", "oma", "Dreh UM!", 1.75),
    ("o6", "oma", "Da stand meine NUMMER drauf!", .2),
    ("c1", "cop", "Ein Zettel reicht NICHT.", .25),
    ("c2", "cop", "Das ist FAHRERFLUCHT.", .95),
    ("p2", "opa", "ICH bin gefahren.", .45),
    ("o7", "oma", "Aber ICH hab gesagt: Fahr.", .75),
    ("k1", "mia", "Mama!", .25),
    ("k2", "mia", "Das ist die Oma, die immer WINKT!", .45),
    ("m4", "mutter", "SIE schon WIEDER?!", 3.0),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
