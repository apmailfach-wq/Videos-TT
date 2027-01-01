"""Folge 13, "Darf sie in die Rettungsgasse?" (Teil 2 von Folge 12). One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("p0", "polizist", "FESTHALTEN!", .56),                             # cold open: the box is already falling
    ("o1", "oma", "Fahr in die RETTUNGSGASSE, Gabi!", .06),
    ("g1", "gabi", "Das ist VERBOTEN!", .06),
    ("o2", "oma", "Da STIRBT sonst jemand!", 1.0),
    ("d1", "dennis", "Wenn DIE das darf, darf ich das AUCH!", .9),
    ("p1", "polizist", "Motor AUS!", .1),
    ("o3", "oma", "Wir haben ein HERZ dabei!", .12),
    ("p2", "polizist", "Das haben wir ALLE.", .85),
    ("p3", "polizist", "Passt nicht in den KOFFER!", .08),
    ("o4", "oma", "Dann halt ICH es fest!", .5),
    ("o5", "oma", "PLATZ DA! Habt ihr das nie GELERNT?", .08),
    ("f2", "finn", "Das sagt die RICHTIGE!", .6),
    ("p4", "polizist", "FESTHALTEN!", 8.2),
    ("a1", "aerztin", "Es SCHLÄGT!", .12),
    ("a2", "aerztin", "Ihre MAMA lebt.", .7),
    ("d2", "dennis", "Das Herz … war für MEINE Mama?", .35),
    ("o8", "oma", "Und du wolltest uns nicht REINLASSEN.", .3),
    ("f3", "finn", "Und wer hat RÜBER gerufen, Oma?", .12),
    ("r1", "oma", "RÜBER!", 3.75),                                       # her own voice from episode 12
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
