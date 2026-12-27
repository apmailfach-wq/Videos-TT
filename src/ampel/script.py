"""Folge 6, "Rot. Und hinter dir Blaulicht!". One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("g1", "oma", "Herbert, FAHR!", .06),
    ("h1", "opa", "Es ist ROT!", .75),
    ("h2", "opa", "Der darf doch auf der GEGENSEITE fahren!", 1.15),
    ("g2", "oma", "Da kommt doch alles ENTGEGEN!", 1.1),
    ("f1", "fahrer", "Jetzt fahr doch, Mann!", .2),
    ("h3", "opa", "Da steht doch ein BLITZER!", 2.9),
    ("g3", "oma", "Jetzt FAHR endlich!", 1.0),
    ("g4", "oma", "HERBERT!", 6.6),
    ("h4", "opa", "Ich wollte doch nur Platz machen …", 1.7),
    ("m1", "medic", "Wir haben einen Notfall!", .25),
    ("f2", "fahrer", "Jetzt haben wir ZWEI.", 4.9),
    ("r1", "rad", "Ich hatte … GRÜN.", 5.9),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
