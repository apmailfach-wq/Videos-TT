"""Folge 7, "Da ist KEINER drin!". One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("o8", "oma", "Diese unverschämten FALSCHPARKER!", .1),
    ("d1", "haken", "Ist da noch jemand drin?", .06),
    ("o1", "oma", "Da ist KEINER drin!", .05),
    ("o4", "oma", "Das ist nur 'ne DECKE!", .15),
    ("o5", "oma", "Weg damit!", 4.15),
    ("p1", "opa", "Was ist?", 0.25),
    ("o6", "oma", "Nichts.", 0.3),
    ("m1", "mutter", "Wo ist mein AUTO?", 0.42),
    ("m2", "mutter", "Da ist MIA drin!", 1.45),
    ("m3", "mutter", "WER macht denn so was?!", 0.6),
    ("s1", "haken", "La LAAAA!", 3.2),
    ("o3", "oma", "ANHALTEN!", .66),
    ("o7", "oma", "Da ist ein KIND drin!", 1.95),
    ("m4", "mutter", "MIA!", 1.85),
    ("c1", "mia", "Mama?", 0.6),
    ("c2", "mia", "Du hast gesagt, du bist GLEICH wieder da.", 0.72),
    ("d2", "haken", "Die Frau hat gesagt, da ist KEINER drin!", .22),
    ("m5", "mutter", "WELCHE Frau?!", 0.62),
    ("c3", "mia", "Die hat mir gewunken.", 0.35),
    ("p2", "opa", "Du hast sie GESEHEN?!", 2.45),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
