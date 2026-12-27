"""One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("b1", "betrueger", "Oma … ich bin's! Ich hatte einen UNFALL!", .06),
    ("g1", "oma", "Finn?!", 1.25),
    ("g7", "oma", "Bist DU das?", .08),
    ("b2", "betrueger", "Ja, Oma! Ich bin Finn!", .6),
    ("b3", "betrueger", "Ich brauch 20.000 Euro.", 1.22),
    ("b6", "betrueger", "Sonst muss ich ins GEFÄNGNIS!", .1),
    ("g2", "oma", "Mein armer Junge!", .87),
    ("b4", "betrueger", "Mein Freund holt es ab. Und sag es KEINEM!", .35),
    ("h1", "opa", "Hilde, wer war das?", .2),
    ("g3", "oma", "Niemand.", 1.78),
    ("g4", "oma", "Geht es meinem Finn gut?", 1.12),
    ("b5", "betrueger", "Ja, ja. Her damit!", 4.12),
    ("p1", "cop", "Guten Abend.", 3.028802),
    ("e1", "oma", "Das war für ERNA.", 1.38),
    ("g5", "oma", "Mein Finn saß NEBEN mir, junger Mann.", 2.0),
    ("g6", "oma", "Enkel? Ich bin's. Ich brauch 20.000 Euro!", 3.0),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
