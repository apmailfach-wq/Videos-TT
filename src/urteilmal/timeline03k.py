"""URTEIL MAL! Folge 03 – KURZFASSUNG (~55 s) mit Roboter-Action.

EP=timeline03k python3 audio.py && EP=timeline03k python3 render.py
Gleiche Aufnahmen wie timeline03 (0 neue Credits).
"""
import copy

import timeline03 as base
from timeline03 import (SPEAKERS, VOICE, DOENER, HEADS, ROBOT_POS, CAMS, HOOK, HOOK_Y, HOOK_SIZE,  # noqa: F401
                        END_BIG, END_SIZE)

BUILD = "saugroboter_kurz"
OUT = "urteil-mal-03-saugroboter-kurz.mp4"
TEMPO = 1.20

KEEP = ["01", "06", "q2", "07", "08", "13", "q4", "14", "15", "q5", "18c", "k1", "24", "q10", "25", "q11", "26", "27", "28", "q12",
        "h2", "hr", "29", "q13", "q14", "30", "fin"]
_by = {e["id"]: copy.deepcopy(e) for e in base.EVENTS}
# Kuss-Gag statt Schlafzimmer-Zeile; Sabines Pointe "2½ Minuten" aus der vorhandenen Aufnahme geschnitten
_by.update({
    "13": dict(id="13", who="dennis", text="Letzte Woche hat sie dem Roboter sogar einen Kuss gegeben!",
               cam=("dennis", 1100, 1000), pre=0.25, expr={"dennis": "upset"}, robot_kiss=True),
    "q4": dict(id="q4", pause=0.7, cam=("robot", 900, 820), fx=["sparkle_doener"]),
    "14": dict(id="14", who="sabine", text="Der hat schließlich die ganze Wohnung sauber gemacht!",
               cam=("sabine", 1050, 950), expr={"sabine": "bored"}),
    "15": dict(id="15", who="dennis", text="Und ich?", cam=("dennis", 860, 800), expr={"dennis": "upset"}),
    "q5": dict(id="q5", pause=0.45, cam=("sabine", 980, 940), expr={"sabine": "smug"}),
    "18c": dict(id="18c", who="sabine", text="Bei dir ist schon nach zweieinhalb Minuten Feierabend!",
                cam=("sabine", 1000, 850), expr={"sabine": "smug"}),
})
EVENTS = [_by[i] for i in KEEP]

# Roboter fährt nach dem Hammerschlag über die Tische zu Dennis und rammt ihn ("kontrolliert die Ecken")
STOP_X = 900
DRIVE = dict(id="drv", pause=2.1, cam=("couple", 1600, 1500), horst_at=base.H_DENNIS, pose={"horst": "mop"},
             drive=(ROBOT_POS[0], STOP_X, ROBOT_POS[1], 0.15, 1.6), bump_t=1.6, fx=["hum"],
             expr={"dennis": "shock", "sabine": "smug"}, look={"dennis": (1, 0.6), "sabine": (-1, 0.4)},
             big=[(0.3, [("SCHÄTZELEIN", (255, 220, 40)), ("PRÜFT DIE ECKEN …", (255, 255, 255))], 560, 64)])
EVENTS.insert([e["id"] for e in EVENTS].index("q14"), DRIVE)
for e in EVENTS:
    if e["id"] in ("q14", "30", "fin"):
        e["drive"] = (STOP_X, STOP_X, ROBOT_POS[1], 0, 0)
        e["expr"] = {"dennis": "tired", "sabine": "smug"}
    if e["id"] == "18":
        e["pre"] = 0.35

CAMS = dict(CAMS, robot_dennis=(860, 2880))
_laugh = dict(id="lol", pause=1.8, cam=("robot_dennis", 820, 760), laugh=True, fx=["robolaugh"],
              horst_at=base.H_DENNIS, pose={"horst": "mop"}, drive=(STOP_X, STOP_X, ROBOT_POS[1], 0, 0),
              expr={"dennis": "shock", "sabine": "smug"}, look={"dennis": (1, 0.6)},
              big=[(0.15, [("HIHIHI!", (255, 220, 40))], 1330, 96)])
EVENTS.insert([e["id"] for e in EVENTS].index("q14"), _laugh)
for e in EVENTS:
    if e["id"] in ("q14", "30", "fin"):
        e["laugh"] = True
