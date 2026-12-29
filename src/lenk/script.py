"""Folge 9, "Opa wird ohnmächtig": he faints at the wheel. One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("p1", "opa", "Mir ist SCHWINDLIG.", .02),
    ("o1", "oma", "Dann halt AN! Da vorne ist eine PARKBUCHT!", .72),
    ("o2", "oma", "Herbert? HERBERT!", .12),
    ("f1", "finn", "Oma, LENK!", .12),
    ("o3", "oma", "Ich komm nicht an die BREMSE!", 2.80688),
    ("f4", "finn", "Da steht EINER!", 1.4),
    ("f2", "finn", "Da vorne ist STAU!", .35),
    ("o4", "oma", "Er steht auf dem GAS!", 1.05),
    ("k1", "mia", "Mama, die Oma WINKT uns!", .12),
    ("o5", "oma", "Nicht WINKEN! WEG DA!", .22),
    ("f3", "finn", "Der KNOPF! Die PARKBREMSE!", .3),
    ("o6", "oma", "Halt ihn FEST, Finn!", 5.4),
    ("o7", "oma", "Herbert … bitte.", .4),
    ("f5", "finn", "Mein Opa ist BEWUSSTLOS!", 2.0),
    ("p2", "opa", "Mir war heute FRÜH schon schwindlig.", .25),
    ("o8", "oma", "Und du sagst NICHTS?", 2.25),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
