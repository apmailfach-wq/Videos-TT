"""URTEIL MAL! Folge 05 – JESSICA! (Er stöhnt nachts einen fremden Namen).

EP=timeline05 python3 audio.py && EP=timeline05 python3 render.py
Drehbuch: episodes/urteil-mal/05-jessica.md
"""
from timeline import SPEAKERS  # noqa: F401

BUILD = "jessica"
VOICE = "voice05"
OUT = "urteil-mal-05-jessica.mp4"
TEMPO = 1.27
DOENER = "none"
Y = (255, 232, 0)
HOOK = [("ER STÖHNT", Y), ("NACHTS", Y), ("„JESSICA“!", Y)]
HOOK_Y = 470
HOOK_SIZE = 104
LAW_CARDS = [
    (0.05, "§ 105 Abs. 2 BGB", "Im Schlaf Gesagtes zählt nicht"),
    (0.45, "§ 1565 BGB", "Scheidung ohne Schuldfrage"),
]
END_BIG = [("WELCHEN NAMEN", Y), ("SAGT DEIN PARTNER", (255, 255, 255)), ("IM SCHLAF?", (255, 255, 255))]
END_Y = 640
END_SIZE = 58
END_FOLLOW = True
W = ("wide", 2160, 2000)
HEADS = {"sabine": (560, 2610), "dennis": (1300, 2480)}   # Sabine = Klägerin links, Dennis + Klaus = Beklagte rechts
CAMS = {"paar": (930, 2500), "verteid": (1530, 2450), "horst_hi": (2000, 1880)}   # Dennis + Sabine zusammen

EVENTS = [
    # ---- HOOK
    dict(id="r1", who="richard", text="Frau Krüger, Ihr Mann ruft nachts den Namen einer anderen Frau?",
         cam=("paar", 1450, 1400), cam_dy=0.12, sub_y=1470, hook=True,
         expr={"sabine": "outraged", "dennis": "nervous"}, extra={"dennis": "sweat"},
         pose={"sabine": "finger"}, fx=["lines"]),
    dict(id="s1", who="sabine", text="Jede Nacht! „Jessica… Jessica… JA!“", cam=("sabine", 1000, 900), pre=0.05,
         expr={"sabine": "outraged"}, expr2={"sabine": "dramatic"}, fx=["shake"]),
    dict(id="d1", who="dennis", text="Jessica ist meine Spielerin! Bei FIFA!", cam=("dennis", 950, 880), pre=0.05,
         expr={"dennis": "nervous"}, pose={"dennis": "finger"}, extra={"dennis": "sweat"}),
    dict(id="r2", who="richard", text="Sie haben eine Spielerin namens Jessica?", cam=("richard", 1000, 950), pre=0.1,
         expr={"richard": "brow"}),
    dict(id="card", pause=1.9, fifa=True, cam=("richard", 1000, 980), fx=["click"]),
    dict(id="k1", who="klaus", text="Linksaußen, Euer Ehren. Tempo 94.", cam=("verteid", 1150, 1050), pre=0.05,
         expr={"klaus": "smug", "dennis": "proud"}, pose={"klaus": "fist"}, hide={"horst"}),
    # ---- ESKALATION
    dict(id="s2", who="sabine", text="Und warum dann „Jessica, hör nicht auf“?!", cam=("sabine", 950, 860), pre=0.1,
         expr={"sabine": "outraged"}, pose={"sabine": "finger"}),
    dict(id="k2", who="klaus", text="Einspruch! Das ist Fachsprache! Beim Gegenpressing hört man NIE auf!",
         cam=("verteid", 1150, 1050), pre=0.05, expr={"klaus": "outraged", "dennis": "proud"},
         pose={"klaus": "finger"}, hide={"horst"}, fx=["lines", "shake"]),
    dict(id="d2", who="dennis", text="…Sie war im Konter!", cam=("dennis", 900, 820), pre=0.1,
         expr={"dennis": "nervous"}, extra={"dennis": "sweat"}),
    dict(id="s3", who="sabine", text="Und „Jessica, du bist die Beste“?!", cam=("sabine", 950, 860), pre=0.05,
         expr={"sabine": "outraged"}),
    dict(id="k3", who="klaus", text="Euer Ehren, das sag ich jede Nacht zu meiner PlayStation! …Deshalb bin ich auch geschieden.",
         cam=("verteid", 1150, 1050), pre=0.05, expr={"klaus": "dramatic", "dennis": "proud"},
         expr2={"klaus": "tired", "dennis": "nervous"}, pose={"klaus": "fist"}, hide={"horst"}),
    dict(id="d3", who="dennis", text="Sie hat mich in die Champions League gebracht!", cam=("dennis", 950, 880),
         pre=0.05, expr={"dennis": "proud"}, pose={"dennis": "fist"}),
    dict(id="s4", who="sabine", text="Und ICH hab dich zum Standesamt gebracht!", cam=("sabine", 950, 860), pre=0.05,
         expr={"sabine": "shout"}, pose={"sabine": "finger"}),
    dict(id="d4", who="dennis", text="Ja. Abstieg.", cam=("dennis", 900, 820), pre=0.3, expr={"dennis": "tired"},
         fx=["sting"]),
    dict(id="h0", who="horst", text="Ooooh!", cam=W, pre=0.05,
         expr={"horst": "shock", "sabine": "shock", "klaus": "shock", "richard": "shock"}, fx=["lines", "shake"]),
    # ---- HORST
    dict(id="k4", who="klaus", text="Keine weiteren Fragen.", cam=("verteid", 1150, 1050), pre=0.05,
         expr={"klaus": "smug", "dennis": "proud"}, pose={"klaus": "fist", "dennis": "fist"}, hide={"horst"}),
    dict(id="r3", who="richard", text="Gibt es Zeugen?", cam=("richard", 950, 900), pre=0.25, expr={"richard": "deadpan"}),
    dict(id="h1", who="horst", text="Ich sag nachts auch Namen.", cam=("horst_hi", 850, 800), pre=0.1, hide={"klaus"},
         expr={"horst": "longing"}, pose={"horst": "finger"}),
    dict(id="r4", who="richard", text="…Welchen?", cam=("richard", 900, 860), pre=0.3, expr={"richard": "brow"}),
    dict(id="h2", who="horst", text="Richard.", cam=("horst_hi", 800, 760), pre=0.3, hide={"klaus"}, post=0.2, expr={"horst": "longing"},
         hearts=True),
    dict(id="zirp", pause=1.3, cam=("richard", 900, 860), expr={"richard": "shock"}, fx=["cricket"],
         big=[(0.1, [("*zirp* … *zirp*", (255, 255, 255))], 560, 54)]),
    # ---- URTEIL + POINTE
    dict(id="k5", who="klaus", text="Mein Mandant ist nicht untreu, Euer Ehren. Er ist vereinstreu!",
         cam=("verteid", 1150, 1050), pre=0.1, expr={"klaus": "dramatic", "dennis": "proud"},
         pose={"klaus": "fist", "dennis": "fist"}, hide={"horst"}, fx=["sting"]),
    dict(id="r5", who="richard", text="Was man im Schlaf sagt, ist kein Beweis. Klage abgewiesen.",
         cam=("richard", 1000, 950), pre=0.1, expr={"richard": "deadpan"}, fx=["gavel"], bam_xy=(850, 300)),
    dict(id="law", pause=1.9, law=True, cam=("richard", 1150, 1080)),
    dict(id="r6", who="richard", text="Horst… wir reden später.", cam=("richard", 950, 900), pre=0.1,
         expr={"richard": "tired"}, pose={"richard": "facepalm"}),
    dict(id="hw", pause=0.7, cam=("horst_hi", 800, 760), hide={"klaus"}, expr={"horst": "proud"}, hearts=True),
    dict(id="end", pause=2.8, end=True, cam=W, expr={"dennis": "nervous", "sabine": "smug", "horst": "longing"}),
]
