"""Folge 7, "Da ist KEINER drin!". One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("d1", "haken", "Ist da noch jemand drin?", .06),
    ("o1", "oma", "Da ist KEINER drin!", .05),
    ("o4", "oma", "Das ist nur 'ne DECKE!", .15),
    ("o5", "oma", "Weg damit!", .62),
    ("o8", "oma", "Diese unverschämten FALSCHPARKER!", 1.4),
    ("p1", "opa", "Was ist?", .35),
    ("o6", "oma", "Nichts.", .55),
    ("m1", "mutter", "Wo ist mein AUTO?", .72),
    ("m2", "mutter", "Da ist MIA drin!", 1.8),
    ("m3", "mutter", "WER macht denn so was?!", 1.1),
    ("s1", "haken", "La LAAAA!", 3.65),
    ("o3", "oma", "ANHALTEN!", .66),
    ("o7", "oma", "Da ist ein KIND drin!", 2.05),
    ("m4", "mutter", "MIA!", 2.5),
    ("c1", "mia", "Mama?", .6),
    ("c2", "mia", "Du hast gesagt, du bist GLEICH wieder da.", 1.0),
    ("d2", "haken", "Die Frau hat gesagt, da ist KEINER drin!", .22),
    ("m5", "mutter", "WELCHE Frau?!", 1.05),
    ("c3", "mia", "Die hat mir gewunken.", 3.25),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
