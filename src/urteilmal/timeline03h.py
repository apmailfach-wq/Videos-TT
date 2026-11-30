"""URTEIL MAL! Folge 03 – Version 3: neuer Einstieg nach TikTok-Auswertung (57 % Absprung in 4 s).

EP=timeline03h python3 audio.py && EP=timeline03h python3 render.py
Basis Kurzfassung + Cold Open: Schätzelein rammt Dennis und lacht ihn aus (Sekunde 0). 0 neue Credits.
"""
import copy

import timeline03 as base
import timeline03k as k
from timeline03k import (SPEAKERS, VOICE, DOENER, HEADS, ROBOT_POS, CAMS, HOOK, HOOK_Y, HOOK_SIZE,  # noqa: F401
                         END_BIG, END_SIZE, STOP_X)

BUILD = "saugroboter_v3"
OUT = "urteil-mal-03-saugroboter-v3.mp4"
TEMPO = 1.20

COLD = [("ER VERLIERT GEGEN", (255, 255, 255)), ("EINEN SAUGROBOTER!", (255, 220, 40))]
_common = dict(cam=("robot_dennis", 1000, 940), horst_at=base.H_DENNIS, pose={"horst": "mop"},
               expr={"dennis": "shock", "sabine": "smug"}, look={"dennis": (1, 0.6), "sabine": (-1, 0.4)},
               big=[(-1.0, COLD, 1330, 64)])
C0 = dict(_common, id="c0", pause=1.1, drive=(1290, STOP_X, ROBOT_POS[1], 0.0, 0.85), bump_t=0.85, fx=["hum"])
C1 = dict(_common, id="c1", pause=1.4, drive=(STOP_X, STOP_X, ROBOT_POS[1], 0, 0), laugh=True, fx=["robolaugh"])
C1["expr"] = {"dennis": "tired", "sabine": "smug"}

EVENTS = [C0, C1] + copy.deepcopy(k.EVENTS)
# Sabines Zeile 18 -> neue Fassung ("Ich lasse ihn ins Schlafzimmer rein ...")
_e18b = copy.deepcopy(next(e for e in base.EVENTS if e["id"] == "18b"))
EVENTS = [(_e18b if e["id"] == "18" else e) for e in EVENTS]
for e in EVENTS:
    if e["id"] == "01":
        e.pop("cam_dy", None)
        e["cam_dy"] = 0.14
