"""Clip 1: Er verliert gegen einen Saugroboter (Rammen + Auslachen + Dennis-Hook)."""
from clips03 import *  # noqa: F401,F403
from clips03 import ev, cta, k

BUILD = "saugroboter_clip1"
OUT = "urteil-mal-03-clip1-roboter-gewinnt.mp4"
HOOK = [("MANN VERKLAGT", (230, 28, 44)), ("FRAU WEGEN", (230, 28, 44)), ("SAUGROBOTER?!", (230, 28, 44))]
_d = ev("01")
_d["cam_dy"] = 0.14
EVENTS = [ev("c0"), ev("c1"), _d,
          cta(("robot_dennis", 1000, 960), expr={"dennis": "tired", "sabine": "smug"})]
EVENTS[-1]["drive"] = (k.STOP_X, k.STOP_X, ROBOT_POS[1], 0, 0)
EVENTS[-1]["laugh"] = True
