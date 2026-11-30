"""URTEIL MAL! Folge 03 – Der Saugroboter oder der Ehemann?

EP=timeline03 python3 audio.py && EP=timeline03 python3 render.py
Dialoge wortgetreu aus dem Drehbuch. Zusätzlich (abgesegnet): Horst + Klaus + Richard-Catchphrase.
Einzige Umstellung: Dennis' erster Satz läuft als Hook in Sekunde 0, danach die Frage des Richters.
Stimmen: Dennis = Kermin, Sabine = DeMandy, Richard = Hans, Klaus = Synchro Sam, Horst = Horstd, Sprecher = Leon.
"""
from timeline import SPEAKERS  # noqa: F401  (gleiche Namens-Labels wie Folge 1)

BUILD = "saugroboter"
VOICE = "voice03"
OUT = "urteil-mal-03-saugroboter.mp4"
TEMPO = 1.12
DOENER = "none"

# Sitzordnung Folge 3: Klaus vertritt Dennis (Kläger-Tisch), Sabine allein mit Roboter (Beklagten-Tisch)
HEADS = {"klaus": (300, 2440), "dennis": (720, 2480), "sabine": (1350, 2610)}
ROBOT_POS = (1890, 2968)
CAMS = {
    "couple": (1035, 2860),
    "robot": (1840, 2830),
    "robot_horst": (1760, 2680),
    "horst_dennis": (900, 2620),
}
HOOK = [("MANN VERKLAGT", (230, 28, 44)), ("FRAU WEGEN", (230, 28, 44)), ("SAUGROBOTER?!", (230, 28, 44))]
HOOK_Y = 480
END_BIG = [("WER HAT ZU HAUSE", (255, 255, 255)), ("DAS SAGEN –", (255, 255, 255)),
           ("DER PARTNER ODER", (120, 200, 255)), ("DER SAUGROBOTER?", (255, 220, 40))]
HOOK_SIZE = 80
END_SIZE = 54

H_ROBOT = (1890, 2470)     # Horst beugt sich zum Roboter
H_DENNIS = (1010, 2400)    # Horst bringt Dennis den Mopp
W = ("wide", 2160, 2000)

EVENTS = [
    # ---- SZENE 1 – VOR GERICHT
    dict(id="01", who="dennis", text="Herr Richter, bei uns zu Hause hat inzwischen ein Staubsauger mehr Rechte als ich!",
         cam=("dennis", 780, 740), cam_dy=0.14, expr={"dennis": "outraged"}, pose={"dennis": "finger"}, fx=["lines", "whoosh"],
         hook=True),
    dict(id="02", who="richard", text="Herr Dennis, warum verklagen Sie Ihre Ehefrau?", cam=("wide", 2160, 1900), pre=0.3,
         expr={"richard": "deadpan", "dennis": "upset"}),
    dict(id="03", who="sabine", text="Das ist doch logisch. Der Roboter macht wenigstens seine Arbeit!",
         cam=("sabine", 1100, 1000), pre=0.15, expr={"sabine": "bored"}),
    dict(id="04", who="dennis", text="Ich mache auch meine Arbeit!", cam=("dennis", 1000, 950), expr={"dennis": "outraged"}),
    dict(id="05b", who="sabine", text="Deine Arbeit?! Heißt: bis Mittag schlafen, danach wieder PlayStation spielen und Bundesliga schauen!",
         cam=("sabine", 1050, 880), pre=0.2, expr={"sabine": "smug"}),
    dict(id="q1", pause=0.7, cam=("dennis", 950, 880), expr={"dennis": "upset", "sabine": "smug"}),
    # ---- SZENE 2 – DER NEUE LIEBLING
    dict(id="06", who="richard", text="Wie heißt denn das Gerät?", cam=("richard", 1000, 950), pre=0.2, expr={"richard": "deadpan"}),
    dict(id="q2", pause=0.5, cam=("sabine", 1000, 940), expr={"sabine": "innocent"}),
    dict(id="07", who="sabine", text="Schätzelein.", cam=("robot", 1000, 880), expr={"sabine": "innocent"}, fx=["sparkle_doener"]),
    dict(id="h1", who="horst", text="Hallo, Schätzelein.", cam=("robot_horst", 1150, 1050), horst_at=H_ROBOT,
         expr={"horst": "longing"}, look={"horst": (0.0, 1.0)}),
    dict(id="rh", who="richard", text="Horst.", cam=("richard", 950, 950), pre=0.35, horst_at=H_ROBOT, expr={"richard": "deadpan"}),
    dict(id="08", who="dennis", text="Sehen Sie?! Mich nennt sie seit drei Jahren nur noch „Du da!“",
         cam=("dennis", 1050, 950), pre=0.15, expr={"dennis": "outraged"}, pose={"dennis": "finger"}),
    dict(id="09", who="richard", text="Und was stört Sie daran besonders?", cam=("richard", 1000, 950), pre=0.2),
    dict(id="10", who="dennis", text="Der Roboter darf durchs Schlafzimmer fahren. Ich muss vorher um Erlaubnis fragen!",
         cam=("dennis", 1100, 960), expr={"dennis": "upset"}),
    dict(id="q3", pause=0.45, cam=("sabine", 1000, 960), expr={"sabine": "smug"}),
    dict(id="11", who="sabine", text="Der Roboter erledigt wenigstens seinen Job dort. Und du? Du kannst im Schlafzimmer nur noch schnarchen!",
         cam=("sabine", 1100, 820), expr={"sabine": "bored"}, expr2={"sabine": "smug"}),
    dict(id="12", who="dennis", text="Was?! Das ist doch eine Unverschämtheit!", cam=("dennis", 820, 780),
         expr={"dennis": "shock"}, expr2={"dennis": "outraged"}, fx=["lines", "shake"]),
    # ---- SZENE 3 – DER ROBOTER IST WICHTIGER
    dict(id="13", who="dennis", text="Letzte Woche hat sie dem Roboter sogar einen Kuss gegeben!", cam=("dennis", 1100, 1000),
         pre=0.35, expr={"dennis": "upset"}, robot_kiss=True),
    dict(id="q4", pause=0.7, cam=("robot", 900, 820), fx=["sparkle_doener"]),
    dict(id="14", who="sabine", text="Der hat schließlich die ganze Wohnung sauber gemacht!", cam=("sabine", 1050, 950),
         expr={"sabine": "bored"}),
    dict(id="15", who="dennis", text="Und ich?", cam=("dennis", 860, 800), expr={"dennis": "upset"}),
    dict(id="q5", pause=0.45, cam=("sabine", 980, 940), expr={"sabine": "smug"}),
    dict(id="16", who="sabine", text="Du hast immerhin die Fernbedienung gefunden. Nach drei Tagen!", cam=("sabine", 1050, 880),
         expr={"sabine": "smug"}),
    dict(id="q6", pause=0.6, cam=("dennis", 950, 900), expr={"dennis": "upset"}),
    dict(id="17", who="dennis", text="Wissen Sie, Herr Richter, wenn der Roboter irgendwo stecken bleibt, rennt sie sofort hin "
         "und rettet ihn. Wenn ich Probleme habe, sagt sie nur: „Stell dich nicht so an!“",
         cam=("couple", 1600, 1350), expr={"dennis": "upset", "sabine": "bored"}, look={"dennis": (-0.3, -0.8)}),
    dict(id="q7", pause=0.4, cam=("sabine", 1000, 960), expr={"sabine": "smug"}),
    dict(id="18", who="sabine", text="Ich rette ihn, weil er nützlich ist. Bei dir ist schon nach zweieinhalb Minuten Feierabend!",
         cam=("sabine", 1100, 820), expr={"sabine": "bored"}, expr2={"sabine": "smug"}),
    dict(id="k1", who="klaus", text="Einspruch! Zweieinhalb Minuten sind für meinen Mandanten persönliche Bestzeit.",
         cam=("klaus", 1100, 900), expr={"klaus": "dramatic"}, pose={"klaus": "finger"}, fx=["lines", "whoosh"]),
    dict(id="q8", pause=0.7, cam=W, expr={"dennis": "shock", "sabine": "smug", "richard": "brow"},
         look={"dennis": (-1, 0.1), "sabine": (-1, 0.1), "richard": (-0.6, 0.8), "horst": (-0.9, 0.7)}),
    dict(id="19", who="dennis", text="Herr Richter … haben Sie das gehört?!", cam=("dennis", 950, 850),
         expr={"dennis": "shock"}, look={"dennis": (0.5, -0.9)}),
    dict(id="rj", who="richard", text="Dafür habe ich Jura studiert.",
         cam=("richard", 1050, 820), pre=0.35, expr={"richard": "tired"}, pose={"richard": "facepalm"}),
    # ---- SZENE 4 – DIE FORDERUNG
    dict(id="20", who="richard", text="Und was verlangen Sie jetzt von Ihrer Ehefrau?", cam=("richard", 1000, 950), pre=0.35,
         expr={"richard": "deadpan"}),
    dict(id="21", who="dennis", text="Ich verlange Gleichberechtigung! Entweder sie kümmert sich auch mal um mich oder ich ziehe aus "
         "– und nehme den Roboter mit!", cam=("dennis", 1100, 940), expr={"dennis": "outraged"}, pose={"dennis": "fist"}),
    dict(id="q9", pause=0.4, cam=("sabine", 1000, 960), expr={"sabine": "bored"}),
    dict(id="22", who="sabine", text="Nimm ihn ruhig mit! Der findet wenigstens allein nach Hause!", cam=("sabine", 1050, 860),
         expr={"sabine": "smug"}),
    dict(id="23", who="dennis", text="Herr Richter, ich glaube, ich brauche einen Scheidungsanwalt!", cam=("dennis", 1000, 900),
         pre=0.25, expr={"dennis": "nervous"}, extra={"dennis": "sweat"}),
    dict(id="k2", who="klaus", text="Ich bin hier! … Kostet aber extra.", cam=("klaus", 1000, 900),
         expr={"klaus": "dramatic"}, expr2={"klaus": "smug"}, pose={"klaus": "finger"}),
    # ---- SZENE 5 – DAS URTEIL
    dict(id="24", who="richard", text="Ich habe eine letzte Frage. Frau Sabine, wen würden Sie im Brandfall zuerst retten: "
         "Ihren Mann oder den Saugroboter?", cam=("richard", 1150, 880), pre=0.45, expr={"richard": "brow"}),
    dict(id="q10", pause=0.9, cam=("couple", 1500, 1380), music=False,
         expr={"dennis": "nervous", "sabine": "puzzled"}, look={"dennis": (1, 0.1), "sabine": (0.6, -0.6)}),
    dict(id="25", who="sabine", text="Natürlich den Roboter! Der war schließlich richtig teuer!", cam=("sabine", 1000, 940),
         expr={"sabine": "bored"}),
    dict(id="q11", pause=0.6, cam=("dennis", 900, 820), expr={"dennis": "shock"}),
    dict(id="26", who="dennis", text="Das reicht! Ich will die Scheidung!", cam=("dennis", 900, 800),
         expr={"dennis": "shout"}, pose={"dennis": "fist"}, fx=["lines", "shake"]),
    dict(id="27", who="richard", text="Antrag abgelehnt! Sie werden ab sofort selbst den Boden wischen!",
         cam=("richard", 1000, 900), pre=0.45, expr={"richard": "deadpan"}),
    dict(id="28", who="sabine", text="Und die Ecken nicht vergessen!", cam=("couple", 1300, 1200), pre=0.2,
         expr={"sabine": "smug", "dennis": "shock"}),
    dict(id="q12", pause=0.8, cam=("dennis", 850, 780), expr={"dennis": "shock"}, extra={"dennis": "sweat"}),
    dict(id="h2", who="horst", text="Der Wischmopp, Herr Krüger.", cam=("horst_dennis", 1300, 1200), horst_at=H_DENNIS,
         expr={"horst": "proud", "dennis": "shock"}, pose={"horst": "mop"}, look={"horst": (-1, 0.3)}),
    dict(id="hr", who="horst", text="Rechtlich sauber.", cam=("horst_dennis", 1200, 1150), horst_at=H_DENNIS,
         expr={"horst": "proud", "dennis": "tired"}, pose={"horst": "mop"}),
    dict(id="29", who="richard", text="Genau! Und zwar gründlich!", cam=("richard", 1000, 940), pre=0.2, expr={"richard": "deadpan"}),
    dict(id="q13", pause=1.0, cam=("wide", 2160, 2080), fx=["gavel_end"], horst_at=H_DENNIS, pose={"horst": "mop"},
         expr={"dennis": "shock", "sabine": "smug", "richard": "deadpan"}),
    dict(id="q14", pause=1.6, cam=("couple", 1350, 1300), freeze=True, fx=["click"], horst_at=H_DENNIS, pose={"horst": "mop"},
         expr={"dennis": "shock", "sabine": "smug"}, extra={"dennis": "sweat"}, look={"sabine": (-0.8, 0.0)}),
    # ---- SZENE 6 – FRAGE AN DIE ZUSCHAUER
    dict(id="30", who="sprecher", text="Mal ehrlich: Wer hat bei euch zu Hause das Sagen – der Partner oder der Saugroboter? "
         "Und würdet ihr euch für euren Roboter oder euren Ehepartner entscheiden?",
         cam=("couple", 1350, 1300), pre=0.1, freeze=True, dim=True, end=True, horst_at=H_DENNIS, pose={"horst": "mop"},
         expr={"dennis": "shock", "sabine": "smug"}, extra={"dennis": "sweat"}, look={"sabine": (-0.8, 0.0)}),
    dict(id="fin", pause=3.2, cam=("couple", 1350, 1300), freeze=True, dim=True, final=True, horst_at=H_DENNIS,
         pose={"horst": "mop"}, expr={"dennis": "shock", "sabine": "smug"}, extra={"dennis": "sweat"},
         look={"sabine": (-0.8, 0.0)}),
]

# ---- 80-Sekunden-Fassung (abgesegnet): Blöcke raus, schnelleres Tempo, kürzere Pausen
CUT = {"q7", "02", "09", "12", "13", "q4", "14", "15", "q5", "16", "q6", "17", "19", "20", "21", "q9", "22"}
_react = dict(id="q3b", pause=0.6, cam=("dennis", 820, 780), expr={"dennis": "shock"}, fx=["lines"])
EVENTS = [e for e in EVENTS if e["id"] not in CUT]
EVENTS.insert([e["id"] for e in EVENTS].index("11") + 1, _react)
PAUSE = {"q1": 0.5, "q2": 0.4, "q3": 0.35, "q7": 0.35, "q8": 0.5, "q10": 0.6, "q11": 0.45, "q12": 0.6,
         "q13": 0.75, "q14": 1.1, "fin": 2.4}
for e in EVENTS:
    if e["id"] in PAUSE:
        e["pause"] = PAUSE[e["id"]]
    if "pre" in e:
        e["pre"] = round(e["pre"] * 0.7, 2)
TEMPO = 1.20

# ---- Schluss-Gag: Schätzelein lacht, zeigt Dennis die Zunge und leuchtet
_laugh = dict(id="lol", pause=1.8, cam=("robot", 800, 740), laugh=True, fx=["robolaugh"], horst_at=H_DENNIS,
              pose={"horst": "mop"}, expr={"dennis": "shock", "sabine": "smug"},
              big=[(0.15, [("HIHIHI!", (255, 220, 40))], 1330, 96)])
EVENTS.insert([e["id"] for e in EVENTS].index("q14"), _laugh)
for e in EVENTS:
    if e["id"] in ("q14", "30", "fin"):
        e["laugh"] = True

# ---- Sabines Zeile 18 nur in der langen Fassung ersetzt (Kurzfassung behält das Original)
import copy as _copy
E18_ORIG = _copy.deepcopy(next(e for e in EVENTS if e["id"] == "18"))
for e in EVENTS:
    if e["id"] == "18":
        e["id"] = "18b"
        e["text"] = ("Ich lasse ihn ins Schlafzimmer rein, weil er dort wenigstens seine Arbeit erledigt. "
                     "Bei dir ist schon nach zweieinhalb Minuten Feierabend!")

# ---- Doppelung "erledigt seine Arbeit dort" vermeiden: Zeile 11 nur noch ab "Und du?" (lange Fassung)
for e in EVENTS:
    if e["id"] == "11":
        e["id"] = "11b"
        e["text"] = "Und du? Du kannst im Schlafzimmer nur noch schnarchen!"
        e["expr"] = {"sabine": "smug"}
        e.pop("expr2", None)
