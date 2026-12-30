"""Folge 12, "Er muss uns reinlassen!". One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("o1", "oma", "Zieh RÜBER, Gabi! Der MUSS uns reinlassen!", .08),
    ("g1", "gabi", "Der macht aber keinen PLATZ!", .1),
    ("f1", "finn", "Oma, du hast nicht mal mehr einen FÜHRERSCHEIN!", .1),
    ("o2", "oma", "Ich FAHR ja auch nicht. Ich HELFE nur!", .5),
    ("k1", "krause", "Ich hab VORFAHRT! Und links ist alles DICHT!", .1),
    ("g2", "gabi", "Die Spur ist gleich zu ENDE!", .1),
    ("o3", "oma", "JETZT, Gabi! RÜBER!", 6.4),
    ("f2", "finn", "Oma … da steht DEIN Name drauf.", .55),
    ("o4", "oma", "Herr Krause?", .45),
    ("o5", "oma", "HERR KRAUSE!", 1.9),
    ("s1", "sani", "Er ist EINGEKLEMMT!", .4),
    ("g3", "gabi", "Du hast gesagt, er MUSS uns reinlassen!", .5),
    ("o6", "oma", "Ich dachte … das ist SO.", 1.9),
    ("k2", "krause", "Ihre Einkäufe … alle KAPUTT.", .45),
    ("k3", "krause", "Welcher IDIOT zieht denn da einfach rüber?", 2.5),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
