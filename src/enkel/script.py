"""One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("b1", "betrueger", "Oma … ich bin's! Ich hatte einen UNFALL!", .06),
    ("g1", "oma", "Finn?! Bist DU das?", .08),
    ("b2", "betrueger", "Ja, Oma! Ich bin Finn!", .5),
    ("b3", "betrueger", "Ich brauch 20.000 Euro. Sonst muss ich ins GEFÄNGNIS!", .1),
    ("g2", "oma", "Mein armer Junge!", 1.05),
    ("b4", "betrueger", "Mein Freund holt es ab. Und sag es KEINEM!", .45),
    ("h1", "opa", "Hilde, wer war das?", .2),
    ("g3", "oma", "Niemand.", 2.05),
    ("g4", "oma", "Geht es meinem Finn gut?", .1),
    ("b5", "betrueger", "Ja, ja. Her damit!", 4.65),
    ("p1", "cop", "Guten Abend.", 2.2),
    ("g5", "oma", "Mein Finn saß NEBEN mir, junger Mann.", 2.6),
    ("g6", "oma", "Enkel? Ich bin's. Ich brauch 20.000 Euro!", 3.0),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
