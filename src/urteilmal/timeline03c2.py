"""Clip 2: Kuss -> „Und ich?“ -> „2½ Minuten Feierabend“ -> Klaus „persönliche Bestzeit“."""
from clips03 import *  # noqa: F401,F403
from clips03 import ev, hook, cta

BUILD = "saugroboter_clip2"
OUT = "urteil-mal-03-clip2-bestzeit.mp4"
HOOK = [("SIE KÜSST DEN", (230, 28, 44)), ("SAUGROBOTER?!", (230, 28, 44))]
_k = hook(ev("13"))
_k.pop("pre", None)
EVENTS = [_k, ev("q4"), ev("14"), ev("15"), ev("q5"), ev("18c"), ev("k1"), ev("q8"),
          cta(("couple", 1500, 1450))]
