"""One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("h1", "oma", "ZIEH, Junge! ZIEH!", 1.62),                 # hook: the climax first, then 'rewind'
    ("g1", "oma", "Warum hilft denn KEINER?!", .1),
    ("o2", "oma", "Da ist JEMAND DRIN!", .55),
    ("k1", "gaffer", "Leute, ich bin LIVE! 5.000 Zuschauer!", 1.45),
    ("k2", "gaffer", "Oma, du stehst im Bild!", 5.7),
    ("k4", "gaffer", "Dennis …?", 7.15),
    ("k5", "gaffer", "Ich lass dich NICHT los!", .15),
    ("g4", "oma", "ZIEH, Junge! ZIEH!", 13.92),
    ("d3", "dennis", "Du hast mich … nicht losgelassen.", .35),
    ("k6", "gaffer", "Nie wieder.", 3.15),
    ("g6", "oma", "Und IHR? Ihr habt alle nur ZUGESCHAUT.", 2.6),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
