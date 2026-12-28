"""Folge 7, "Da ist KEINER drin!". One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("d1", "haken", "Ist da noch jemand drin?", .08),
    ("o1", "oma", "Da ist KEINER drin! Weg damit!", 3.1),
    ("o2", "oma", "So macht man das, Herbert!", 1.9),
    ("m1", "mutter", "Wo ist mein AUTO?", .75),
    ("m2", "mutter", "Da ist MIA drin!", 2.45),
    ("m3", "mutter", "WER macht denn so was?!", 1.35),
    ("s1", "haken", "La la la LAAAA!", .35),
    ("c1", "mia", "Mama?", 2.3),
    ("o3", "oma", "ANHALTEN!", 2.35),
    ("m4", "mutter", "MIA!", 2.9),
    ("c2", "mia", "Ich war ganz leise, Mama. Wie du gesagt hast.", 1.1),
    ("d2", "haken", "Die Frau hat gesagt, da ist KEINER drin!", .3),
    ("m5", "mutter", "WELCHE Frau?!", 1.5),
    ("h1", "opa", "Hilde …", 3.6),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
