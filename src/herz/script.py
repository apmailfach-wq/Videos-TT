"""Folge 13, "Darf sie in die Rettungsgasse?" (Teil 2 von Folge 12). One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("r1", "oma", "RÜBER!", 2.39),                                       # the accident, pictures and voice from episode 12
    ("o1", "oma", "Fahr in die RETTUNGSGASSE, Gabi!", .06),
    ("g1", "gabi", "Das ist VERBOTEN!", .06),
    ("o2", "oma", "Da STIRBT sonst jemand!", 1.0),
    ("d1", "dennis", "Wenn DIE das darf, darf ich das AUCH!", .9),
    ("p1", "polizist", "Motor AUS!", .1),
    ("o3", "oma", "Wir haben ein HERZ dabei!", .12),
    ("p2", "polizist", "Das haben wir ALLE.", .85),
    ("p3", "polizist", "Fahren Sie mir HINTERHER!", 0.5083),
    ("n1", "polizist", "SIE nicht!", 1.0),                               # to Dennis
    ("o5", "oma", "PLATZ DA!", .95),
    ("p4", "finn", "Oma, das HERZ!", .88),
    ("o6", "oma", "Wo ist der OP?", .08),
    ("a3", "aerztin", "Hoffentlich nicht zu SPÄT!", 3.42),
    ("a1", "aerztin", "Es SCHLÄGT!", .5),
    ("u1", "polizist", "Und jetzt zum UNFALL.", .3),
    ("u2", "polizist", "Wer ist SCHULD?", .85),
    ("g4", "gabi", "SIE hat RÜBER gerufen!", .1),
    ("o9", "oma", "Und SIE ist GEFAHREN!", 2.35),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
