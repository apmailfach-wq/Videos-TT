"""Folge 12, "Er muss uns reinlassen!". One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("o1", "oma", "Zieh RÜBER, Gabi! Der MUSS uns reinlassen!", .08),
    ("g1", "gabi", "Der macht aber keinen PLATZ!", .08),
    ("n1", "finn", "Oma, der hat BLAULICHT!", .08),
    ("n2", "oma", "Er kann doch SELBER die Spur wechseln!", .1),
    ("k1", "krause", "Ich hab VORFAHRT! Und links ist alles DICHT!", .1),
    ("n3", "oma", "Der kann ja BREMSEN!", .08),
    ("f1", "finn", "Oma, du hast nicht mal mehr einen FÜHRERSCHEIN!", .08),
    ("o2", "oma", "Ich FAHR ja auch nicht. Ich HELFE nur!", .45),
    ("g2", "gabi", "Die Spur ist gleich zu ENDE!", .08),
    ("o3", "oma", "JETZT, Gabi! RÜBER!", 5.6),
    ("f3", "finn", "Oma … da ist ein HERZ drin.", .25),
    ("k4", "krause", "Das muss nach HANNOVER! Da STIRBT sonst jemand!", .2),
    ("g3", "gabi", "Du hast gesagt, er MUSS uns reinlassen!", .3),
    ("o7", "oma", "Gabi … FAHR!", 1.),
    ("f4", "finn", "Wir haben kein BLAULICHT!", .1),
    ("o8", "oma", "BITTE! Lasst uns REIN!", .1),
    ("d1", "dennis", "Nix da! ICH hab Vorfahrt!", 2.6),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
