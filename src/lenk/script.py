"""Folge 9, "Stell dich nicht so an!": Opa faints at the wheel. One entry per spoken line: key, speaker, text, pause after the line (s)."""
L = [
    ("p1", "opa", "Mir ist SCHWINDLIG.", .02),
    ("o1", "oma", "Stell dich nicht so AN!", .72),
    ("o2", "oma", "Herbert? HERBERT!", .12),
    ("f1", "finn", "Oma, LENK!", .12),
    ("o3", "oma", "Ich komm nicht an die BREMSE!", 0.996875),
    ("f2", "finn", "Da vorne ist STAU!", .35),
    ("o4", "oma", "Er steht auf dem GAS!", 1.05),
    ("k1", "mia", "Mama, die Oma WINKT uns!", .12),
    ("o5", "oma", "Nicht WINKEN! WEG DA!", .22),
    ("f3", "finn", "Der KNOPF! Die PARKBREMSE!", .3),
    ("o6", "oma", "Halt ihn FEST, Finn!", 5.4),
    ("o7", "oma", "Herbert … bitte.", 2.3),
    ("p2", "opa", "Ich hab's dir doch GESAGT.", 2.7),
]
SCENES = [dict(key=k, who=w, text=t, gap=g) for k, w, t, g in L]
