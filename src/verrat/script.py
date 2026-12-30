"""Folge 11, "Wer hat Oma gemeldet?". One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("z1", "pruefer", "BREMSEN!", .9),
    ("o1", "oma", "Jemand hat mich GEMELDET!", .3),
    ("o2", "oma", "WER war das?!", .3),
    ("p1", "opa", "Guck MICH nicht so an!", .25),
    ("o3", "oma", "Den find ich. Und dann GNADE ihm Gott!", .75),
    ("c0", "pruefer", "Moment … SIE sind doch die aus der RETTUNGSGASSE!", 1.32),
    ("o4", "oma", "Ich fahre seit 52 JAHREN, junger Mann!", .95),
    ("c2", "pruefer", "Da, das KIND! BREMSEN!", 5.6),
    ("o5", "oma", "Ich hab doch GEBREMST …", .45),
    ("c3", "pruefer", "Nein. Das war das GAS.", 1.95),
    ("o6", "oma", "Wer TUT mir so was an?", .6),
    ("f2", "finn", "Ich, Oma. ICH war das.", .6),
    ("o7", "oma", "DU?", .5),
    ("f3", "finn", "Ich wollte dich nicht im RETTUNGSWAGEN sehen!", .75),
    ("n1", "oma", "Das verzeih ich dir NIE.", 4.85),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
