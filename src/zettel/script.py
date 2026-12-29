"""Folge 8, "Ich hab doch einen ZETTEL geschrieben!", second version: a race against the rain. One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("o1", "oma", "Da ist noch PLATZ!", .92),
    ("p1", "opa", "Wir müssen WARTEN, Hilde.", .05),
    ("o2", "oma", "Bei DEM Regen? Ich schreib einen ZETTEL!", .85),
    ("o3", "oma", "Wir sind schließlich EHRLICH!", 1.5),
    ("f1", "finn", "Warum sind deine Finger BLAU?", .3),
    ("o4", "oma", "Der REGEN!", .1),
    ("o5", "oma", "Dreh UM!", 1.72),
    ("q1", "oma", "SCHNELLER, Herbert!", .12),
    ("r1", "opa", "Es ist ROT, Hilde!", 3.1),
    ("q2", "oma", "Nein! Nein! NEIN!", 1.0),
    ("n1", "mutter", "Was machen SIE da?!", .7),
    ("m1", "mutter", "Ein HERZ?!", .1),
    ("m3", "mutter", "Ich ruf die POLIZEI!", .85),
    ("o6", "oma", "Da stand meine NUMMER drauf!", .12),
    ("c1", "cop", "Ein Zettel reicht NICHT.", .15),
    ("c2", "cop", "Das ist FAHRERFLUCHT.", .6),
    ("p2", "opa", "ICH bin gefahren.", .25),
    ("o7", "oma", "Aber ICH hab gesagt: Fahr.", .4),
    ("k2", "mia", "Das ist die Oma, die immer WINKT!", .25),
    ("m4", "mutter", "SIE schon WIEDER?!", 2.15),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
