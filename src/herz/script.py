"""Folge 13, "Darf sie in die Rettungsgasse?" (Teil 2 von Folge 12). One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("o1", "oma", "Fahr in die RETTUNGSGASSE, Gabi!", .06),
    ("g1", "gabi", "Das ist VERBOTEN!", .06),
    ("o2", "oma", "Da STIRBT sonst jemand!", 1.0),
    ("f1", "finn", "Oma, der fährt uns HINTERHER!", .08),
    ("d1", "dennis", "Wenn DIE das darf, darf ich das AUCH!", 1.0),
    ("p1", "polizist", "Motor AUS! Sie sind vom Unfall ABGEHAUEN!", .1),
    ("o3", "oma", "Wir haben ein HERZ dabei!", .15),
    ("p2", "polizist", "Ja, ja. Das haben wir ALLE.", .85),
    ("p3", "polizist", "Geben Sie HER! Passt nicht in den KOFFER!", .1),
    ("o4", "oma", "Dann halt ICH es fest!", .7),
    ("o5", "oma", "PLATZ DA! Habt ihr das nie GELERNT?", .1),
    ("f2", "finn", "Das sagt die RICHTIGE!", .75),
    ("p4", "polizist", "FESTHALTEN!", 6.9),
    ("a1", "aerztin", "Es SCHLÄGT!", .8),
    ("p5", "polizist", "Ihre Gabi verliert den FÜHRERSCHEIN. Einen Monat.", .12),
    ("o7", "oma", "Aber wir haben ein LEBEN gerettet!", .3),
    ("p6", "polizist", "Das SIE vorher in Gefahr gebracht haben.", 2.3),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
