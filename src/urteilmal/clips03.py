"""Gemeinsame Bausteine für die 3 Kurz-Clips aus Folge 3 (je 10–20 s, 0 neue Credits)."""
import copy

import timeline03 as base
import timeline03h as h
import timeline03k as k
from timeline03k import SPEAKERS, VOICE, DOENER, HEADS, ROBOT_POS, CAMS, END_BIG, END_SIZE  # noqa: F401

TEMPO = 1.20
HOOK_Y = 480
HOOK_SIZE = 74
W_ = (255, 255, 255)
Y_ = (255, 220, 40)


def ev(i):
    """Szene aus Folge 3 holen (Kurzfassung, Cold Open oder lange Fassung)."""
    for src in (k._by, {e["id"]: e for e in h.EVENTS}, {e["id"]: e for e in base.EVENTS}):
        if i in src:
            return copy.deepcopy(src[i])
    raise KeyError(i)


def hook(e, dy=0.14):
    e["hook"] = True
    e["cam_dy"] = dy
    return e


def cta(cam, extra=None, expr=None, dur=2.4):
    big = list(extra or []) + [(0.4 if extra else 0.0, [("GANZE FOLGE", W_), ("AUF DEM PROFIL!", Y_)], 1150, 64)]
    return dict(id="cta", pause=dur, cam=cam, freeze=True, dim=True, big=big, fx=["click"],
                expr=expr or {"dennis": "shock", "sabine": "smug"})
