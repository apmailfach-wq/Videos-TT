"""Folge 6, "Rot. Und hinter dir Blaulicht!". One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("g1", "oma", "Herbert, FAHR!", .06),
    ("h1", "opa", "Es ist ROT!", .68),
    ("h2", "opa", "Der darf doch auf der GEGENSEITE fahren!", .85),
    ("g2", "oma", "Da kommt doch alles ENTGEGEN!", 2.0),
    ("f1", "fahrer", "Jetzt fahr doch, Mann!", .2),
    ("h3", "opa", "Da steht doch ein BLITZER!", .7),
    ("g5", "oma", "Vor drei Monaten lagst DU da drin!", 2.7),
    ("g3", "oma", "Jetzt FAHR endlich!", 2.35),
    ("g4", "oma", "HERBERT!", 5.2),
    ("h4", "opa", "Ich wollte doch nur Platz machen …", 1.7),
    ("m1", "medic", "Wir haben einen Notfall!", .25),
    ("f2", "fahrer", "Jetzt haben wir ZWEI.", 3.1),
    ("r1", "rad", "Ich hatte … GRÜN.", 3.65),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
