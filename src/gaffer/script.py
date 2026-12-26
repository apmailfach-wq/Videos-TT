"""One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("g1", "oma", "Warum hilft denn KEINER?!", 1.75),
    ("k1", "gaffer", "Leute, ich bin LIVE! 5.000 Zuschauer!", 1.9),
    ("g2", "oma", "Weg da!", .12),
    ("k2", "gaffer", "Oma, du stehst im Bild!", 8.5),
    ("k3", "gaffer", "Handys WEG! Helft mit!", 7.5),
    ("d1", "dennis", "Sie sind doch … die blöde Oma.", .5),
    ("g3", "oma", "Ja. Die bin ich.", 2.75),
    ("p1", "polizist", "Lächeln. Jetzt sind SIE im Bild.", 2.7),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
