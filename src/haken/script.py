"""Folge 7, "Da ist KEINER drin!". One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("d1", "haken", "Ist da noch jemand drin?", .06),
    ("o1", "oma", "Da ist KEINER drin!", .05),
    ("o4", "oma", "Das ist nur 'ne DECKE!", .15),
    ("o5", "oma", "Weg damit!", 3.6),
    ("p1", "opa", "Was ist?", .35),
    ("o6", "oma", "Nichts.", .65),
    ("m1", "mutter", "Wo ist mein AUTO?", .72),
    ("m2", "mutter", "Da ist MIA drin!", 2.1),
    ("m3", "mutter", "WER macht denn so was?!", 1.3),
    ("s1", "haken", "La la la LAAAA!", 3.45),
    ("o3", "oma", "ANHALTEN!", 2.1),
    ("m4", "mutter", "MIA!", 2.35),
    ("c1", "mia", "Mama?", .75),
    ("c2", "mia", "Du hast gesagt, du bist GLEICH wieder da.", 1.15),
    ("d2", "haken", "Die Frau hat gesagt, da ist KEINER drin!", .22),
    ("m5", "mutter", "WELCHE Frau?!", 1.05),
    ("c3", "mia", "Die hat mir gewunken.", 3.6),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
