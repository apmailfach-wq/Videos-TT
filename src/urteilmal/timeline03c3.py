"""Clip 3: Brandfall-Frage -> „Natürlich den Roboter!“ -> Scheidung -> „Antrag abgelehnt!“."""
from clips03 import *  # noqa: F401,F403
from clips03 import ev, hook, cta, W_, Y_

BUILD = "saugroboter_clip3"
OUT = "urteil-mal-03-clip3-brandfall.mp4"
HOOK = [("BRANDFALL:", (230, 28, 44)), ("MANN ODER", (230, 28, 44)), ("SAUGROBOTER?", (230, 28, 44))]
_r = hook(ev("24"), 0.18)
_r.pop("pre", None)
EVENTS = [_r, ev("q10"), ev("25"), ev("q11"), ev("26"), ev("27"),
          cta(("couple", 1500, 1450), extra=[(0.0, [("PARTNER ODER", (120, 200, 255)), ("SAUGROBOTER?", Y_),
                                                     ("SCHREIBT ES IN", W_), ("DIE KOMMENTARE!", W_)], 600, 54)], dur=3.0)]
