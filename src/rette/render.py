"""Render rette-video.mp4 (1080x1920, 60 fps): "Der Knopf", what a passenger can do when the driver passes out.

python3 voices.py && python3 render.py      python3 render.py sheet: contact sheet with the TikTok interface marked
"""
import math
import os
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
os.environ["VOICE_DIR"] = "rette"
os.environ["SCRIPT_DIR"] = str(HERE)
sys.path[:0] = [str(HERE.parent / "calvin")]
from stage import (BLK, BLUE, DARK, GY, INK, RED, SS, WHITE, YEL, H, W, at as w, bg_stage, bubble, chip, clamp01, cone,  # noqa: E402
                   coupe, cv, eb, eio, eo, gfill, glow, lerp, light, near_rail, pov, s0, s1, side_road, spline, truck)
import cars  # noqa: E402
from cabins import in_car  # noqa: E402
import film  # noqa: E402
from film import scene, talk, zoom  # noqa: E402

cars.dark_grey("OPA 1")
film.NAMES["herbert"] = "OPA"
BT = (16, 16, 18)
GREEN = (38, 170, 84)
SKIN = (240, 200, 160)
FREEZE = s0("e2")
Q = w("e2", "Drei")                                          # three seconds to answer
GO = s0("f2")
HALT = s1("f2") - .9                                         # the car stands
V0, D0 = 130 / 3.6, 120.


def dist(t):
    """metres to the end of the queue: real 130 km/h, frozen while the viewer decides, then braking down to 2 m"""
    if t < FREEZE:
        return D0 + V0 * (FREEZE - t)
    if t < GO:
        return D0
    u = clamp01((t - GO) / (HALT - GO))
    return 2 + (D0 - 2) * (1 - u) ** 2


def speed(t):
    return 130 if t < GO else 130 * (1 - clamp01((t - GO) / (HALT - GO)))


def badge(c, t, y=300):
    d = dist(t)
    k = 1 + .08 * math.exp(-((t * 2) % 1) * 5)
    q = c.at(540, y, k)
    q.rr(-330, -62, 330, 66, 22, (4, 5, 10), None)
    q.rr(-324, -58, 324, 58, 20, (150, 14, 12) if d > 300 else RED, None)
    q.text(-296, 2, "STAUENDE", BLK, 58, WHITE, "lm")
    q.text(300, 2, f"{d:.0f} m", BLK, 74, YEL, "rm")


FINN = dict(eye="wide", mth="o", brow="worry", look=(1, .1), sweat=True)


def cabin(t, z, x, y, finn=None, still=False, grab=False, opa=None):
    o = dict(eye="closed", mth="flat", tilt=-26, look=(0, 0))
    o.update(opa or {})
    im, _ = in_car(t, "herbert", passenger=("finn", dict(FINN, **(finn or {}))), limp=True, grab=grab, still=still, **o)
    im = zoom(im, z, x, y)
    return im, cv(im)


wet = dict(rain=lambda t: t)


@scene(-1, s0("f1"), **wet)
def hook(t):
    u = eio(clamp01(t / 2.4))
    im, c = cabin(t, lerp(2.3, 1.5, u), lerp(760, 560, u), lerp(1010, 960, u), dict(mth="flat" if t < 1 else "o"))
    chip(c, t, -1, 540, 470, "OPA ANTWORTET NICHT", YEL, BT, 72, w("h1", "Und"))
    chip(c, t, w("h1", "Und"), 540, 470, "130 KM/H", WHITE, BT, 100)
    badge(c, t)
    return im, (0, 0)


@scene(s0("f1"), s0("e1"), **wet)
def shout(t):
    im, c = cabin(t, 1.75, 500, 960, dict(mth=talk(t, "f1") or "o"))
    loud = t > w("f1", "OPA")
    chip(c, t, w("f1", "OPA"), 540, 490, "OPA!!!", None, YEL, 170)
    badge(c, t)
    sh = 10 if loud else 0
    return im, (sh * math.sin(t * 71), sh * math.sin(t * 57))


@scene(s0("e1"), w("e1", "Der"), **wet)
def finn(t):
    im, c = cabin(t, 2.2, 255, 990, dict(look=(.2, .1), mth="sad"))
    chip(c, t, w("e1", "keinen"), 540, 480, "KEIN FÜHRERSCHEIN", RED, WHITE, 80)
    badge(c, t)
    return im, (0, 0)


@scene(w("e1", "Der"), FREEZE, **wet)
def ahead(t):
    d = dist(t)
    im, c, sh = pov(t, 130, dist=d, lane=0, blink=True, rec=False, shake=1.5, sign=False)
    if int(t * 3) % 2 == 0:
        glow(im, 540, 800, 330 + 6000 / d, 110, (255, 40, 20), 150)
    chip(c, t, w("e1", "Tempomat"), 540, 480, "TEMPOMAT: 130", BLUE, WHITE, 84, w("e1", "Und"))
    chip(c, t, w("e1", "Stau"), 540, 480, "KEINER BREMST!", WHITE, BT, 90)
    badge(c, t)
    return im, sh


# ---------------------------------------------------------------- quiz: everything stands still
@lru_cache(maxsize=1)
def frozen():
    im, _, _ = pov(FREEZE, 130, dist=D0, rec=False, shake=0, sign=False)
    im = im.resize((W // 2, H // 2), Image.BOX).filter(ImageFilter.GaussianBlur(5)).resize(im.size, Image.BILINEAR)
    g = im.convert("L").convert("RGB")
    return Image.blend(Image.blend(im, g, .85), Image.new("RGB", im.size, (6, 8, 18)), .45)


def icon(c, k, on=False):
    """symbols of the three buttons, about 120 wide"""
    if k == "A":
        c.ell(0, 0, 62, 62, (34, 37, 48), (150, 158, 178), 6)
        c.text(0, -14, "START", BLK, 25, WHITE)
        c.text(0, 16, "STOP", BLK, 25, WHITE)
    elif k == "B":
        c.rr(-66, -58, 66, 58, 20, (34, 37, 48), (150, 158, 178), 6)
        c.arc(0, 0, 30, 30, 0, 360, (255, 60, 44) if on else WHITE, 6)
        c.text(0, 1, "P", BLK, 38, (255, 60, 44) if on else WHITE)
        for s in (-1, 1):
            c.arc(0, 0, 45, 45, 145 if s < 0 else -35, 215 if s < 0 else 35, (255, 60, 44) if on else WHITE, 7)
    else:
        c.rr(-66, -58, 66, 58, 20, (34, 37, 48), (150, 158, 178), 6)
        for r, wd in ((40, 8), (19, 6)):
            p = [(r * math.cos(math.radians(a)), 8 + r * math.sin(math.radians(a))) for a in (-90, 30, 150)]
            c.line(p + p[:2], RED, wd)


CARDS = (("A", "MOTOR AUS", "Motor"), ("B", "PARKBREMSE", "Parkbremse"), ("C", "WARNBLINKER", "Warnblinker"))


def cards(c, t, right=False):
    for i, (k, s, word) in enumerate(CARDS):
        t0 = w("e2", word) - .25
        if t < t0:
            continue
        q = c.at(500, 690 + i * 230, .6 + .4 * eb((t - t0) / .3, 1.8))
        hot = right and k == "B"
        dim = right and k != "B"
        q.rr(-406, -100, 406, 108, 34, (4, 5, 10), None)
        q.rr(-400, -100, 400, 100, 32, GREEN if hot else (24, 26, 34) if dim else (44, 49, 66), (240, 244, 250) if hot else (84, 92, 116), 5)
        q.text(-335, 2, k, BLK, 110, (90, 96, 112) if dim else YEL)
        icon(q.at(-185, 0, 1.05), k)
        q.text(-90, 2, s, BLK, 54, (120, 126, 142) if dim else WHITE, "lm")


@scene(FREEZE, s0("e3"), rain=lambda t: FREEZE, fixed=True, cut=True)
def quiz(t):
    im = frozen().copy()
    c = cv(im)
    if t - FREEZE < .08:
        im.paste(WHITE, (0, 0, W * SS, H * SS))
        return im, (0, 0)
    if t < Q:
        chip(c, t, FREEZE + .1, 540, 330, "WELCHER KNOPF RETTET SIE?", YEL, BT, 62)
    else:
        left = max(0., 3 * (1 - (t - Q) / (s0("e3") - Q)))
        n = max(1, math.ceil(left))
        c.ell(540, 400, 122, 122, (8, 9, 16), INK, 8)
        c.arc(540, 400, 104, 104, -90, -90 + 360 * left / 3, RED, 20)
        c.at(540, 400, 1 + .25 * math.exp(-((3 - left) % 1) * 7)).text(0, 0, str(n), BLK, 130, WHITE, stroke=6)
        glow(im, 540, 900, 900, 1300, (255, 20, 10), 80 * math.exp(-((3 - left) % 1) * 4))
    cards(c, t)
    return im, (0, 0)


@scene(s0("e3"), w("e3", "Lenkrad"), rain=lambda t: FREEZE, fixed=True, cut=True)
def answer(t):
    im = frozen().copy()
    c = cv(im)
    glow(im, 500, 920, 620, 260, (60, 255, 130), 130)
    cards(c, t, True)
    chip(c, t, s0("e3"), 540, 400, "ES IST B!", GREEN, WHITE, 130)
    return im, (0, 0)


@scene(w("e3", "Lenkrad"), w("e3", "Knopf"))
def hold(t):
    im, c = cabin(FREEZE + (t - w("e3", "Lenkrad")) * .3, 2.0, 560, 1180, dict(look=(.4, .9), mth="flat"), grab=t > w("e3", "Lenkrad") + .15)
    chip(c, t, w("e3", "Lenkrad"), 540, 400, "1. LENKRAD FESTHALTEN", YEL, BT, 66)
    return im, (0, 0)


# ---------------------------------------------------------------- the button in the centre console
@lru_cache(maxsize=1)
def _console():
    im = bg_stage("blue").copy()
    c = cv(im)
    c.rr(-20, -20, W + 20, H + 20, 0, (13, 14, 21), None)
    gfill(c, spline([(150, 420), (540, 390), (930, 420), (1010, 1100), (1060, 1960), (20, 1960), (70, 1100)], 8),
          [(390, (56, 60, 74)), (900, (34, 37, 48)), (1900, (14, 15, 22))], INK, 10)
    for s in (-1, 1):                                                               # stitched leather edge
        for i in range(22):
            y = 470 + i * 66
            x = 540 + s * (372 + (y - 420) * .075)
            c.line([(x, y), (x + s * 3, y + 34)], (196, 34, 40), 6)
    for s in (-1, 1):
        c.line([(540 + s * 318, 440), (540 + s * 372, 1900)], (90, 120, 255) if s < 0 else (255, 60, 70), 5)
    gfill(c, spline([(330, 470), (540, 455), (750, 470), (770, 640), (540, 664), (310, 640)], 8), [(455, (26, 28, 38)), (660, (12, 13, 19))], (90, 96, 114), 6)
    gfill(c, spline([(478, 500), (540, 470), (602, 500), (612, 600), (540, 632), (468, 600)], 8), [(470, (120, 128, 148)), (632, (36, 39, 50))], INK, 7)    # selector
    c.text(540, 545, "D", BLK, 54, (255, 90, 60))
    c.rr(250, 740, 830, 1260, 60, (10, 11, 16), (86, 92, 110), 7)
    return im


def console(t, pull=0.0, hand=True, lit=True):
    im = _console().copy()
    c = cv(im)
    y = 1010 - 46 * pull
    glow(im, 540, 1000, 330, 250, (255, 50, 30), (70 + 50 * math.sin(t * 10)) * (1 if lit else .2))
    c.rr(352, 880, 728, 1160, 44, (4, 4, 8), None)                                  # slot
    gfill(c, [(366, y + 60), (714, y + 60), (706, 1150), (374, 1150)], [(y, (52, 56, 70)), (1150, (16, 17, 24))], INK, 6)   # lever flank
    c.rr(360, y - 130, 720, y + 90, 40, (58, 62, 78), INK, 8)
    c.rr(376, y - 118, 704, y - 20, 30, (74, 79, 98), None)
    icon(c.at(540, y - 16, 1.75), "B", lit)
    if hand:                                                                        # Finn's hand hooks the front edge
        sl = [(30, 1720), (180, 1470), (330, y + 260)]
        c.line(sl, INK, 210)
        c.line(sl, (44, 48, 62), 186)
        c.line([(262, y + 372), (368, y + 300)], INK, 176)
        c.line([(262, y + 372), (368, y + 300)], (188, 36, 40), 154)
        c.ell(430, y + 200, 128, 104, SKIN, INK, 10)
        for i, (fx, L) in enumerate(((438, 92), (510, 110), (580, 96))):
            c.line([(fx - 30, y + 190), (fx + 6, y + 108 - L * .2)], INK, 74)
            c.line([(fx - 30, y + 190), (fx + 6, y + 108 - L * .2)], SKIN, 56)
        c.ell(430, y + 216, 104, 76, SKIN, None)
        c.line([(340, y + 180), (400, y + 262)], (206, 160, 120), 7)
    return im, c


@scene(w("e3", "Knopf"), w("e3", "Viele"))
def pull(t):
    a, b = w("e3", "ziehen"), w("e3", "GEZOGEN")
    u = eo(clamp01((t - a) / .35))
    im, c = console(t, u)
    if t > a:
        for i in range(3):                                                          # arrows up
            y = 850 - ((t * 1.6 + i / 3) % 1) * 130
            c.poly([(772, y), (806, y + 46), (738, y + 46)], YEL, INK, 5)
    chip(c, t, w("e3", "Knopf"), 540, 330, "2. KNOPF ZIEHEN", YEL, BT, 88, b)
    chip(c, t, b, 540, 330, "3. GEZOGEN HALTEN!", RED, WHITE, 82)
    return im, (3 * math.sin(t * 60) * u, 3 * math.sin(t * 47) * u)


@scene(w("e3", "Viele"), GO)
def works(t):
    im, c = console(t, 1)
    chip(c, t, w("e3", "Viele"), 540, 320, "DAS AUTO BREMST SELBST", GREEN, WHITE, 66)
    chip(c, t, w("e3", "Notbremsung") - .5, 540, 1370, "ALTER HANDHEBEL? LANGSAM ZIEHEN!", DARK, WHITE, 42)
    return im, (4 * math.sin(t * 60), 4 * math.sin(t * 47))


# ---------------------------------------------------------------- braking
B1, B2 = lerp(GO, HALT, .36), lerp(GO, HALT, .62)


def brake_view(t):
    d, v = dist(t), speed(t)
    # distance driven while braking -> the lane markings slow down with the car
    im, c, _ = pov(t, 0, dist=d, lane=0, blink=True, rec=False, shake=0, sign=False, phase=(D0 - d) * .42, show=v, zmin=2.5 + d * .06)
    if d > 40:
        glow(im, 540, 820, 420, 160, (255, 40, 20), 90)
    k = v / 130
    chip(c, t, GO, 540, 330, f"{d:.0f} M", RED if d < 60 else YEL, WHITE if d < 60 else BT, 170)
    return im, (13 * k * math.sin(t * 83) + 3 * math.sin(t * 60), 13 * k * math.cos(t * 71))


for a, b in ((GO, B1), (B2, HALT + .05)):
    scene(a, b, cut=True, fixed=True, **wet)(lambda t: brake_view(t))


@scene(B1, B2, cut=True, **wet)
def scream(t):
    im, c = cabin(t, 1.75, 470, 960, dict(look=(0, .2), mth=talk(t, "f2") or "o"), grab=True)
    chip(c, t, B1 - .3, 540, 330, f"{dist(t):.0f} M", RED, WHITE, 170)
    return im, (9 * math.sin(t * 83), 9 * math.cos(t * 71))


@scene(HALT + .05, s0("g1"), **wet)
def stands(t):
    im, c = side_road(t, 0)
    x = 60
    on = int(t * 3) % 2 == 0
    truck(c.at(560, GY, 1.15))
    cone(im, x + 440, GY - 58, 90, 120)
    coupe(c.at(x, GY + 8 * math.exp(-(t - HALT) * 3) * math.sin(t * 24), .84), tail=True)
    glow(im, 565, GY - 74, 90, 60, (255, 40, 24), 200)
    if t > w("e4", "Warnblinker") and on:
        for q in (x + 14, x + 448):
            glow(im, q, GY - 78, 110, 80, (255, 170, 20), 255)
            c.ell(q, GY - 78, 11, 11, (255, 206, 90), None)
    near_rail(c, t, 0)
    if t < w("e4", "Warnblinker"):
        chip(c, t, w("e4", "Zwei"), 540, 360, "2 METER!", YEL, BT, 170)
    chip(c, t, w("e4", "Warnblinker"), 540, 330, "WARNBLINKER AN", (255, 150, 20), BT, 84)
    chip(c, t, w("e4", "Eins"), 540, 520, "112 ANRUFEN", RED, WHITE, 120)
    sh = 12 * math.exp(-(t - HALT) * 5)
    return im, (sh * math.sin(t * 60), 0)


@scene(s0("g1"), s0("e5"), **wet)
def awake(t):
    im, c = cabin(t, 1.7, 530, 960, dict(look=(1, .1), eye="happy" if t > s1("g1") - .7 else "wide", mth="grin" if t > s1("g1") - .7 else "o", sweat=False),
                  still=True, opa=dict(eye="half", mth=talk(t, "g1") or "smile", tilt=-14, look=(-1, 0)))
    glow(im, 640, 900, 420, 380, (255, 190, 110), 60)
    chip(c, t, s0("g1"), 540, 340, "OPA LEBT!", GREEN, WHITE, 120)
    return im, (0, 0)


# ---------------------------------------------------------------- question to the viewer
@scene(s0("e5"), w("e5", "Schick"))
def yours(t):
    im, c = console(t, 0, hand=False)
    t0 = w("e5", "wo")
    chip(c, t, s0("e5") + .1, 540, 330, "WO IST ER BEI DIR?", YEL, BT, 84)
    if t > t0:
        n = max(2, int(72 * eo((t - t0) / .4)))
        c.line([(540 + 300 * math.cos(math.radians(i * 5 - 80)), 1000 + 235 * math.sin(math.radians(i * 5 - 80))) for i in range(n + 1)], RED, 13)
    return im, (0, 0)


@scene(w("e5", "Schick"), 1e9, **wet)
def share(t):
    im, c = cabin(t, 1.5, 560, 960, dict(eye="happy", mth="grin", look=(0, 0), sweat=False, brow=None), still=True, opa=dict(eye="open", mth="smile", tilt=0, look=(-.6, 0)))
    chip(c, t, w("e5", "Schick"), 540, 330, "SCHICK DAS WEITER", BLUE, WHITE, 88)
    chip(c, t, w("e5", "neben"), 540, 480, "AN DEINEN BEIFAHRER", WHITE, BT, 62)
    return im, (0, 0)


def soundtrack(s):
    s.bed("drone", 0, FREEZE, .2, .02)
    s.bed("engine_loop", 0, FREEZE, .3, .02)
    s.bed("heart", 0, FREEZE, .55, .02)
    s.put("boom", .02, .8)
    s.put("boom", w("e1", "Stau"), .8)
    s.rise(FREEZE, .5)
    s.put("boom", FREEZE, 1.1)
    for _, _, k in CARDS:
        s.put("pop", w("e2", k) - .25, .6)
    s.bed("heart", FREEZE + .5, s0("e3"), .5)
    s.bed("tick", Q, s0("e3"), .7, .03)
    s.put("ping", s0("e3"), .8)
    s.put("boom", s0("e3"), .6)
    s.bed("drone", s0("e3"), GO, .16)
    for k in ("Lenkrad", "Knopf", "GEZOGEN"):
        s.put("pop", w("e3", k), .5)
    s.bed("heart", w("e3", "Lenkrad"), GO, .5)
    s.rise(GO, .35, 2.5)
    s.bed("screech", GO, HALT, .55, .12)
    s.bed("engine_loop", GO, HALT, .3, .1)
    s.put("boom", HALT, .9)
    s.bed("heart", HALT + .3, s0("g1"), .45)
    s.bed("blinker", w("e4", "Warnblinker"), s0("e5"), .4)
    s.put("ping", s0("g1"), .6)
    s.bed("drone", s0("e5"), w("e5", "Schick"), .14)
    s.put("ping", w("e5", "Schick"), .7)
    for a, _, f in film.SC[1:]:
        if f not in film.CUT:
            s.put("whoosh", a - .3, .25)


if __name__ == "__main__":
    film.main("rette-video.mp4", soundtrack)
