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

KEEP = ["01", "06", "q2", "07", "08", "18", "k1", "24", "q10", "25", "q11", "26", "27", "28", "q12",
        "h2", "hr", "29", "q13", "q14", "30", "fin"]
_by = {e["id"]: copy.deepcopy(e) for e in base.EVENTS}
_by["18"] = copy.deepcopy(next(e for e in base.EVENTS if e["id"] == "18b"))   # neue Sabine-Zeile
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
