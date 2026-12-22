"""Render tempo300-video.mp4 (1080x1920, 30 fps): dark night-Autobahn story with the cinema cast.

python3 tts.py && python3 render.py            full video
python3 render.py preview 3 20 60              stills -> build/tempo/stills/
"""
import importlib.util
import math
import os
import random
import subprocess
import sys
import wave
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
os.environ.setdefault("VOICE_DIR", "tempo")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


sys.path.insert(0, str(HERE))
_load("script", HERE / "script.py")
R = _load("explainer", HERE.parent / "fuehrerschein2" / "render.py")   # timings, captions, sound helpers
from cast import INK, Cv, person, spline  # noqa: E402

W, H, FPS, SS = 1080, 1920, 30, 2
at, s0, s1, clamp01, lerp, eo, eio, eb = R.at, R.s0, R.s1, R.clamp01, R.lerp, R.ease_out, R.ease_io, R.ease_back
BLK = R.F_CAP
BODY = R.F_BODY_B
WHITE, RED, YEL, DARK = (255, 255, 255), (255, 52, 38), (255, 212, 0), (18, 20, 28)
BLUE = (52, 152, 255)
TOTAL, NF = R.TOTAL, R.NFRAMES
TITLE = ("300 km/h nachts auf der Autobahn", "– doch er sah nur 200 Meter weit")


# ------------------------------------------------------------------ building blocks
def cv(im):
    return Cv(im, 0, 0, SS)


def chip(c, t, t0, x, y, s, bg=DARK, fg=WHITE, size=52, t1=1e9):
    """label that pops in at t0"""
    if not t0 <= t < t1:
        return
    k = .5 + .5 * eb((t - t0) / .28, 2.2)
    f = R.font(BLK, size)
    w, h = f.getlength(s) / 2 + size * .42, size * .78
    q = c.at(x, y, k)
    if bg:
        q.rr(-w - 5, -h + 1, w + 5, h + 9, size * .22, (4, 5, 10), None)
        q.rr(-w, -h, w, h, size * .2, bg, None)
        q.text(0, 0, s, BLK, size, fg)
    else:
        q.text(0, 0, s, BLK, size, fg, stroke=max(4, size * .09), sc=(8, 8, 12))


def bubble(c, t, t0, x, y, lines, tip, t1=1e9, size=50):
    if not t0 <= t < t1:
        return
    k = eb((t - t0) / .28, 2)
    f = R.font(BODY, size)
    w = max(f.getlength(s) for s in lines) / 2 + 40
    h = len(lines) * size * .64 + 26
    q = c.at(x, y, max(.05, k))
    tx, ty = tip[0] - x, tip[1] - y
    bx = max(-w + 60, min(w - 60, tx * .6))
    q.poly([(bx - 26, h - 8), (bx + 26, h - 8), (tx, ty)], WHITE, INK, 8)
    q.rr(-w, -h, w, h, 30, WHITE, INK, 7)
    q.poly([(bx - 20, h - 14), (bx + 20, h - 14), (bx + 14, h - 2), (bx - 14, h - 2)], WHITE, None)
    for i, s in enumerate(lines):
        q.text(0, (i - (len(lines) - 1) / 2) * size * 1.26, s, BODY, size, (18, 18, 22))


def talking(t, a, b):
    return a <= t < b and ("talk" if int(t * 9) % 2 else "talk2")


def light(im, pts, col, a, blur=20):
    """soft translucent polygon (1x coordinates)"""
    m = Image.new("L", (W // 2, H // 2), 0)
    ImageDraw.Draw(m).polygon([(x / 2, y / 2) for x, y in pts], fill=a)
    m = m.filter(ImageFilter.GaussianBlur(blur / 2)).resize(im.size, Image.BILINEAR)
    im.paste(col, (0, 0, *im.size), m)


@lru_cache(maxsize=64)
def _glow(rx, ry, a):
    yy, xx = np.mgrid[0:ry * 2, 0:rx * 2].astype(np.float32)
    g = np.clip(1 - np.sqrt(((xx - rx) / rx) ** 2 + ((yy - ry) / ry) ** 2), 0, 1) ** 1.7 * a
    return Image.fromarray(g.astype(np.uint8))


def glow(im, x, y, rx, ry, col, a=200):
    rx, ry = max(2, int(rx * SS)), max(2, int(ry * SS))
    im.paste(col, (int(x * SS) - rx, int(y * SS) - ry, int(x * SS) + rx, int(y * SS) + ry), _glow(rx, ry, int(a)))


@lru_cache(maxsize=None)
def bg_stage(kind="blue"):
    """dark studio with a soft spotlight, as in the reference"""
    yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
    r = np.clip(1 - np.sqrt(((xx - 540) / 760) ** 2 + ((yy - 900) / 900) ** 2), 0, 1)[..., None]
    base, hi = {"blue": ((9, 11, 24), (44, 54, 112)), "red": ((26, 5, 8), (120, 22, 26)),
                "warm": ((12, 10, 20), (70, 48, 62))}[kind]
    a = np.array(base, np.float32) + (np.array(hi, np.float32) - np.array(base, np.float32)) * r
    fl = np.clip(1 - np.sqrt(((xx - 540) / 620) ** 2 + ((yy - 1330) / 110) ** 2), 0, 1)[..., None]
    a += fl * 16
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((W * SS, H * SS), Image.BICUBIC)


@lru_cache(maxsize=None)
def bg_night(horizon):
    y = np.linspace(0, H, H // 2)[:, None, None]
    u = np.clip(y / horizon, 0, 1) ** 1.5
    a = np.array([4, 5, 14], np.float32) + (np.array([22, 28, 82], np.float32) - np.array([4, 5, 14], np.float32)) * u
    im = Image.fromarray(np.repeat(a, 8, axis=1).astype(np.uint8)).resize((W * SS, H * SS), Image.BICUBIC)
    c = cv(im)
    rnd = random.Random(4)
    for _ in range(130):
        q = rnd.choice((1.2, 1.6, 2.4))
        v = rnd.randint(110, 240)
        c.ell(rnd.uniform(0, W), rnd.uniform(280, horizon - 60), q, q, (v, v, min(255, v + 15)), None)
    pts = [(x, horizon - 24 - 26 * math.sin(x / 190) - 14 * math.sin(x / 71 + 1)) for x in range(-20, W + 40, 20)]
    c.poly(pts + [(W + 40, H), (-20, H)], (7, 9, 18), None)
    for _ in range(46):
        x = rnd.uniform(690, 1060)
        yy = horizon - 8 + rnd.uniform(-7, 5)
        c.ell(x, yy, 2.2, 2.2, rnd.choice(((255, 214, 130), (255, 240, 200), (220, 170, 90))), None)
    return im


# ------------------------------------------------------------------ vehicles (facing right, origin = ground, rear left)
def wagon(c, spin=0.0, tail=False):
    b, bd = (150, 156, 168), (112, 118, 132)
    c.poly([(70, -108), (104, -176), (150, -186), (330, -186), (420, -112)], bd, INK, 7)
    c.poly([(100, -114), (122, -164), (222, -170), (222, -114)], (26, 32, 52), INK, 5)
    c.poly([(236, -114), (236, -170), (322, -168), (386, -114)], (26, 32, 52), INK, 5)
    c.poly(spline([(8, -40), (4, -84), (20, -112), (120, -118), (300, -118), (420, -112), (520, -90), (548, -56), (540, -26),
                   (300, -22), (20, -24)], 6), b, INK, 7)
    c.line([(40, -70), (500, -66)], bd, 5)
    c.line([(110, -52), (430, -48)], (54, 58, 70), 9)
    c.poly([(486, -96), (526, -82), (536, -66), (492, -74)], (255, 246, 206), INK, 5)
    c.rr(4, -96, 24, -68, 5, (255, 60, 48) if tail else (170, 34, 34), INK, 5)
    for x in (112, 432):
        c.ell(x, -26, 46, 46, (18, 18, 22), INK, 5)
        c.ell(x, -26, 30, 30, (60, 64, 74), None)
        for k in range(5):
            a = spin + k * math.tau / 5
            c.line([(x, -26), (x + 26 * math.cos(a), -26 + 26 * math.sin(a))], (222, 56, 46), 7)


def truck(c, blink=False, tail=True):
    c.rr(0, -262, 560, -62, 8, (208, 214, 226), INK, 7)
    c.rr(16, -246, 544, -78, 4, (208, 214, 226), (166, 174, 190), 4)
    c.text(280, -162, "NACHTFRACHT", BLK, 54, (40, 72, 150))
    c.rr(0, -62, 560, -44, 3, (40, 44, 56), INK, 4)
    c.poly([(574, -44), (574, -244), (676, -244), (710, -160), (716, -44)], (214, 48, 34), INK, 7)
    c.poly([(622, -222), (668, -222), (696, -152), (622, -152)], (24, 32, 56), INK, 5)
    c.rr(690, -84, 718, -60, 5, (255, 244, 200), INK, 4)
    for x in (70, 138, 206, 600, 676):
        c.ell(x, -30, 32, 32, (18, 18, 22), INK, 5)
        c.ell(x, -30, 14, 14, (150, 156, 166), None)
    if tail:
        c.rr(-6, -84, 12, -48, 4, (255, 48, 36), INK, 4)
    if blink:
        c.rr(-8, -118, 12, -90, 4, (255, 176, 20), INK, 4)


def van(c):
    c.poly([(0, -30), (0, -170), (16, -184), (210, -184), (268, -106), (300, -96), (300, -30)], (170, 176, 188), INK, 7)
    c.poly([(206, -168), (252, -106), (206, -106)], (24, 32, 56), INK, 5)
    c.rr(-4, -100, 12, -66, 4, (200, 40, 34), INK, 4)
    for x in (64, 236):
        c.ell(x, -28, 30, 30, (18, 18, 22), INK, 5)
        c.ell(x, -28, 13, 13, (150, 156, 166), None)


# ------------------------------------------------------------------ recurring sets
GY = 1240            # ground line for side views


def side_road(t, v, horizon=900):
    im = bg_night(horizon).copy()
    c = cv(im)
    sh = t * v
    c.rr(-10, 1010, W + 10, 1360, 0, (24, 26, 36), None)
    for x in range(-1, 6):
        q = x * 260 - sh % 260
        c.rr(q, 928, q + 12, 1000, 3, (210, 214, 222), None)
        c.rr(q, 938, q + 12, 954, 2, (255, 150, 40), None)
    c.rr(-10, 1000, W + 10, 1012, 0, (128, 132, 146), None)
    c.rr(-10, 1022, W + 10, 1028, 0, (226, 228, 234), None)
    c.rr(-10, 1338, W + 10, 1345, 0, (226, 228, 234), None)
    for x in range(-1, 5):
        q = x * 330 - sh % 330
        c.rr(q, 1146, q + 170, 1155, 0, (226, 228, 234), None)
    c.rr(-10, 1346, W + 10, H, 0, (6, 11, 12), None)
    return im, c


def cone(im, x, y, L, a=110):
    light(im, [(x, y - 8), (x + L, y - 80), (x + L, y + 74), (x, y + 10)], (255, 240, 178), a, 18)


def pov(t, v, dist=None, blink=False, rec=True, shake=2.0, dash=True, phase=0.0):
    """driver's view; dist = metres to the lorry in our lane (None: empty road)"""
    HZ, VX = 800, 540
    im = bg_night(HZ).copy()
    c = cv(im)
    c.poly([(VX - 6, HZ), (VX + 6, HZ), (VX + 1500, 1700), (VX - 1500, 1700)], (20, 22, 32), None)
    light(im, [(VX - 40, HZ + 30), (VX + 40, HZ + 30), (VX + 620, 1500), (VX - 620, 1500)], (206, 192, 150), 92, 50)

    def P(z, x):
        return VX + x * 880 / z, HZ + 3400 / z
    for s in (-1, 1):
        c.line([P(400, 5.6 * s), P(3, 5.6 * s)], (214, 218, 226), 5)
    off = phase + t * v / 3.6 * .42
    for k in range(18):
        z0 = k * 14 + 5 - off % 14
        z1 = z0 + 6
        z0 = max(z0, 3.6)
        if z1 > z0:
            for s in (-1, 1):
                (a, b), (e, f) = P(z0, 1.9 * s), P(z1, 1.9 * s)
                p, q = 62 / z0, 62 / z1
                c.poly([(a - p, b), (a + p, b), (e + q, f), (e - q, f)], (244, 246, 250), None)
    for k in range(12):
        z = k * 22 + 6 - off % 22
        if z > 4:
            for s in (-1, 1):
                x, y = P(z, 7.4 * s)
                h, w = 900 / z, 62 / z
                c.rr(x - w, y - h, x + w, y, 0, (200, 204, 214), None)
                c.rr(x - w, y - h * .84, x + w, y - h * .62, 0, (255, 160, 60), None)
    if dist:
        z = max(5.4, dist / 3.2)
        x, y = P(z, 0)
        w, h = 1180 / z, 3000 / z
        near = clamp01(1.4 - dist / 150)
        col = tuple(int(lerp(26, q, near)) for q in (196, 202, 214))
        if w > 5:
            c.rr(x - w, y - h, x + w, y - h * .1, w * .04, col, INK, max(1, w * .03))
            c.line([(x, y - h * .97), (x, y - h * .2)], tuple(int(q * .7) for q in col), max(1, w * .02))
            c.rr(x - w, y - h * .2, x + w, y - h * .1, 0, (30, 32, 42), None)
        for s in (-1, 1):
            r = max(2.2, w * .1)
            glow(im, x + s * w * .82, y - h * .16, r * 5, r * 4, (255, 30, 20), 210)
            c.ell(x + s * w * .82, y - h * .16, r, r * .7, (255, 70, 54), None)
            if blink and s == -1 and int(t * 3.4) % 2 == 0:
                glow(im, x - w * .82, y - h * .27, r * 6, r * 5, (255, 170, 20), 230)
                c.ell(x - w * .82, y - h * .27, r, r * .7, (255, 206, 90), None)
    if dash:
        c.ell(540, 2020, 980, 720, (9, 10, 17), (22, 24, 36), 8)
        c.arc(540, 1580, 330, 330, 182, 358, (30, 32, 44), 46)
        cx, cy = 540, 1355
        c.ell(cx, cy, 128, 128, (6, 7, 13), (118, 126, 146), 6)
        for i in range(13):
            a = math.radians(145 + i * 250 / 12)
            c.line([(cx + 98 * math.cos(a), cy + 98 * math.sin(a)), (cx + 114 * math.cos(a), cy + 114 * math.sin(a))],
                   RED if i > 8 else WHITE, 5)
        a = math.radians(145 + clamp01(v / 320) * 250)
        c.line([(cx, cy), (cx + 88 * math.cos(a), cy + 88 * math.sin(a))], RED, 8)
        c.ell(cx, cy, 11, 11, WHITE, None)
        c.text(cx, cy + 62, str(int(v)), BLK, 48, WHITE)
        if rec:
            c.rr(846, 1140, 1016, 1380, 22, (6, 10, 22), (44, 50, 70), 7)
            if int(t * 2) % 2 == 0:
                c.ell(878, 1176, 9, 9, RED, None)
            c.text(896, 1177, "REC", BLK, 22, RED, "lm")
            c.text(931, 1266, str(int(v)), BLK, 58, WHITE)
            c.text(931, 1320, "km/h", BODY, 24, (150, 160, 186))
    return im, c, (math.sin(t * 67) * shake, math.sin(t * 53) * shake)


def in_car(t, who="jonas", **k):
    """driver seen from the front, light streaks rushing past"""
    im = bg_stage("blue").copy()
    c = cv(im)
    c.rr(-10, -10, W + 10, H + 10, 0, (5, 5, 10), None)
    rnd = random.Random(2)
    for i in range(16):
        y, L, sp = rnd.uniform(500, 1130), rnd.uniform(90, 330), rnd.uniform(1500, 2700)
        x = (rnd.uniform(0, 1800) + t * sp) % 1900 - 400
        c.line([(x, y), (x + L, y)], rnd.choice(((255, 240, 180), (250, 220, 120), (230, 234, 250))), rnd.choice((3, 5, 7)))
    c.poly([(0, 380), (70, 420), (30, 1300), (0, 1300)], (14, 15, 22), None)
    c.poly([(W, 380), (W - 70, 420), (W - 30, 1300), (W, 1300)], (14, 15, 22), None)
    glow(im, 540, 1000, 460, 420, (52, 66, 130), 120)
    c.rr(330, 860, 750, 1400, 80, (20, 21, 30), (8, 8, 12), 8)
    person(c.at(540, 1560, 1.22), who, t=t, legs=False, la=(39, 25), ra=(39, 25), **k)
    c.rr(-10, 1370, W + 10, H, 0, (10, 11, 18), None)
    c.arc(540, 1500, 290, 260, 180, 360, (34, 36, 48), 50)
    for s in (-1, 1):
        c.ell(540 + s * 214, 1322, 40, 36, (240, 200, 160), INK, 8)
    return im, c


def cab(t, **k):
    """Herbert in the lorry cab"""
    im = bg_night(980).copy()
    c = cv(im)
    c.poly([(0, 300), (W, 300), (W, 430), (0, 430)], (15, 16, 24), None)
    c.poly([(0, 300), (90, 430), (40, 1330), (0, 1330)], (15, 16, 24), None)
    c.poly([(W, 300), (W - 90, 430), (W - 40, 1330), (W, 1330)], (15, 16, 24), None)
    glow(im, 440, 1000, 420, 400, (74, 80, 130), 110)
    person(c.at(440, 1560, 1.18), "herbert", t=t, legs=False, la=(39, 25), ra=(39, 25), **k)
    c.rr(-10, 1360, W + 10, H, 0, (11, 12, 19), None)
    c.arc(440, 1510, 330, 250, 180, 360, (34, 36, 48), 50)
    for s in (-1, 1):
        c.ell(440 + s * 236, 1336, 38, 34, (240, 200, 160), INK, 8)
    return im, c


# ------------------------------------------------------------------ scenes
SC = []


def scene(start, end):
    def deco(f):
        SC.append((start, end, f))
        return f
    return deco


K = {k: (s0(k), s1(k)) for k in R.KEYS}
h = lambda w, n=0: at("hook", w, n)  # noqa: E731


@scene(-1, h("Jonas"))
def hook_road(t):
    im, c, sh = pov(t, 297 + math.sin(t * 5), shake=3)
    chip(c, t, -1, 540, 520, "297 KM/H", RED, WHITE, 96)
    chip(c, t, h("Kurz"), 540, 680, "23:58 UHR", DARK, WHITE, 46)
    return im, sh


@scene(h("Jonas"), h("Weit"))
def hook_face(t):
    im, c = in_car(t, eye="happy" if t < h("Handy") else "half", mth="grin" if t < h("Handy") else "smirk", look=(.7, .4))
    c.rr(842, 1080, 1012, 1320, 22, (6, 12, 34), (44, 50, 70), 7)
    if int(t * 2) % 2 == 0:
        c.ell(874, 1116, 9, 9, RED, None)
    c.text(892, 1117, "REC", BLK, 22, RED, "lm")
    c.text(927, 1206, "297", BLK, 58, WHITE)
    chip(c, t, h("Handy"), 540, 520, "AUFNAHME LÄUFT", DARK, WHITE, 54)
    return im, (math.sin(t * 60) * 1.5, 0)


@scene(h("Weit"), h("Noch"))
def hook_truck(t):
    im, c, sh = pov(t, 297, dist=lerp(900, 420, (t - h("Weit")) / 4), blink=t > h("Lkw"), shake=2)
    chip(c, t, h("Lkw"), 540, 560, "DER LKW BLINKT", YEL, (16, 16, 18), 56)
    return im, sh


@scene(h("Noch"), h("Bleib"))
def hook_count(t):
    im = bg_stage("red").copy()
    c = cv(im)
    u = (t - h("Noch")) / (h("Bleib") - h("Noch"))
    pts = []
    for x in range(-10, W + 20, 6):
        q = (x / 360 - t * .9) % 1
        y = 1130 - (110 * math.exp(-((q - .5) / .022) ** 2) - 62 * math.exp(-((q - .56) / .025) ** 2))
        pts.append((x, y))
    c.line(pts, (255, 96, 84), 7)
    c.text(540, 620, "NOCH", BLK, 74, WHITE, stroke=6)
    k = 1 + .05 * math.exp(-((t * 2) % 1) * 6)
    c.at(540, 830, k).text(0, 0, f"{max(.1, 2.5 * (1 - u * .82)):.1f} s".replace(".", ","), BLK, 210, WHITE, stroke=12)
    chip(c, t, h("Jonas", 1), 540, 1270, "UND ER AHNT NICHTS", (10, 10, 14), WHITE, 58)
    return im, (0, 0)


def rule_sheet(c, t, t0, solved=False):
    y = 1500 * (1 - eb((t - t0) / .5, 1.1))
    q = c.at(540, 840 + y)
    q.rr(-250, -310, 250, 310, 14, (250, 248, 238), INK, 9)
    q.text(0, -240, "DIE EINE REGEL", BLK, 42, (30, 44, 110))
    q.text(0, -60, "?", BLK, 280, RED, stroke=8)
    for i in range(4):
        q.rr(-180, 110 + i * 44, 180 - i * 34, 126 + i * 44, 7, (206, 204, 200), None)


@scene(h("Bleib"), K["hook"][1])
def hook_rule(t):
    im = bg_stage().copy()
    c = cv(im)
    rule_sheet(c, t, h("Bleib"))
    chip(c, t, h("Bleib"), 540, 420, "AM ENDE DES VIDEOS", YEL, (16, 16, 18), 50)
    chip(c, t, h("hätte"), 540, 1260, "SIE HÄTTE ALLES VERHINDERT", RED, WHITE, 48)
    return im, (0, 0)


a_ = lambda w, n=0: at("auto", w, n)  # noqa: E731


@scene(K["auto"][0], a_("Oma"))
def dealer(t):
    im = bg_stage("blue").copy()
    c = cv(im)
    for x in (60, 310, 560, 810):
        c.rr(x, 640, x + 210, 1000, 6, (20, 28, 62), (42, 50, 86), 8)
        c.line([(x + 40, 960), (x + 150, 680)], (30, 40, 82), 14)
    c.rr(-10, 1060, W + 10, H, 0, (17, 19, 34), None)
    c.rr(-10, 1054, W + 10, 1064, 0, (50, 58, 90), None)
    c.text(540, 600, "GEBRAUCHTWAGEN", BLK, 40, (120, 132, 176))
    light(im, [(700, 640), (780, 640), (1060, 1290), (400, 1290)], (180, 190, 255), 34, 30)
    c.ell(715, 1262, 330, 24, (8, 9, 18), None)
    x = lerp(1100, 440, eo((t - a_("holt")) / .8))
    wagon(c.at(x, 1262, 1.05), spin=-x / 40)
    j = t >= a_("Traumauto")
    person(c.at(205, 1290, .86), "jonas", t=t, eye="happy" if j else "open", mth="grin" if j else "smile", look=(.8, 0),
           ra=(100, 112) if j else (12, 6), hop=abs(math.sin(t * 7)) * 26 if a_("Traumauto") < t < a_("Traumauto") + 1.3 else 0)
    chip(c, t, K["auto"][0], 540, 430, "EIN PAAR MONATE FRÜHER", DARK, WHITE, 54)
    chip(c, t, a_("Jonas"), 205, 690, "JONAS, 25", YEL, (16, 16, 18), 38)
    chip(c, t, a_("mit"), 720, 780, "600 PS", RED, WHITE, 66)
    chip(c, t, a_("auf"), 720, 900, "AUF RATEN", YEL, (16, 16, 18), 48)
    return im, (0, 0)


@scene(a_("Oma"), a_("Stimmt"))
def living(t):
    im = bg_stage("warm").copy()
    c = cv(im)
    c.rr(600, 620, 930, 900, 6, (14, 20, 58), (58, 44, 54), 14)
    c.line([(765, 620), (765, 900)], (58, 44, 54), 12)
    c.line([(600, 760), (930, 760)], (58, 44, 54), 12)
    for x, y in ((650, 680), (710, 720), (840, 670), (890, 720), (690, 820), (820, 840)):
        c.ell(x, y, 3, 3, WHITE, None)
    c.rr(70, 690, 270, 850, 6, (40, 32, 48), (74, 54, 48), 12)
    c.poly([(90, 838), (150, 740), (200, 800), (222, 770), (254, 838)], (62, 52, 76), None)
    c.rr(-10, 1080, W + 10, H, 0, (34, 24, 32), None)
    c.rr(-10, 1070, W + 10, 1086, 0, (62, 44, 48), None)
    c.line([(400, 380), (400, 500)], (30, 24, 30), 8)
    glow(im, 400, 590, 420, 330, (255, 190, 100), 78)
    c.poly([(350, 500), (450, 500), (500, 580), (300, 580)], (196, 134, 70), INK, 8)
    om = talking(t, a_("Kind"), a_("Rakete") + .5)
    jo = talking(t, a_("Oma", 1), a_("erlaubt") + .4)
    late = t > a_("Jonas", 1)
    person(c.at(280, 1330, .98), "oma", t=t, eye="open" if not late else "half", mth=om or ("sad" if late else "flat"),
           look=(.8, -.1), ra=(50, 130) if om else (12, 6), brow="worry")
    person(c.at(780, 1330, 1.04), "jonas", t=t, eye="happy" if late else "open", mth=jo or ("grin" if late else "smile"),
           look=(-.8, 0), ra=(40, 140) if jo else (12, 6))
    bubble(c, t, a_("Kind"), 390, 460, ["Kind, wozu brauchst", "du so eine Rakete?"], (300, 690), a_("Jonas", 1))
    bubble(c, t, a_("Oma", 1), 650, 460, ["Oma, kein Tempolimit.", "Alles erlaubt!"], (770, 660))
    return im, (0, 0)


@scene(a_("Stimmt"), K["auto"][1])
def signs(t):
    im = bg_stage().copy()
    c = cv(im)
    k = eb((t - a_("Stimmt")) / .4, 1.6)
    q = c.at(290, 820, max(.05, k))
    q.ell(0, 0, 170, 170, (238, 240, 244), INK, 10)
    for i in range(-2, 3):
        L = math.sqrt(150 ** 2 - (i * 32) ** 2) * .98
        o = i * 32 * .7071
        L *= .7071
        q.line([(-L + o, L + o), (L + o, -L + o)], (30, 32, 40), 13, caps=False)
    chip(c, t, a_("Stimmt"), 290, 1060, "KEIN LIMIT", None, WHITE, 46)
    if t > a_("Richt"):
        q = c.at(775, 820, max(.05, eb((t - a_("Richt")) / .4, 1.6)))
        q.rr(-165, -165, 165, 165, 34, WHITE, INK, 9)
        q.rr(-150, -150, 150, 150, 26, (22, 92, 226), None)
        q.text(0, 0, "130", BLK, 150, WHITE)
    chip(c, t, a_("Richt"), 775, 1060, "RICHTGESCHWINDIGKEIT", None, WHITE, 36)
    chip(c, t, a_("Eine"), 540, 1240, "EMPFEHLUNG – KEIN VERBOT", YEL, (16, 16, 18), 52)
    return im, (0, 0)


p_ = lambda w, n=0: at("clips", w, n)  # noqa: E731


@scene(*K["clips"])
def clips(t):
    im = bg_stage().copy()
    c = cv(im)
    c.rr(60, 420, 470, 1290, 56, (8, 9, 16), (30, 34, 50), 12)
    c.rr(84, 450, 446, 1010, 34, (14, 20, 46), None)
    v = lerp(180, 250, eio((t - p_("Fahrten")) / 1.8))
    c.poly([(250, 690), (280, 690), (440, 1006), (90, 1006)], (34, 36, 50), None)
    for k in range(4):
        u = (k / 4 + t * 1.8) % 1
        y = 692 + 300 * u ** 2
        w = 2 + 9 * u
        c.poly([(265 - w, y), (265 + w, y), (265 + w * 1.3, min(1005, y + 60 * u)), (265 - w * 1.3, min(1005, y + 60 * u))],
               WHITE, None)
    c.text(265, 560, f"{int(v)}", BLK, 120, WHITE, stroke=5)
    c.text(265, 648, "KM/H", BLK, 44, WHITE)
    n = int(12400 * eo((t - p_("tausende")) / 1.4)) if t > p_("tausende") else 0
    s = 1 + .12 * math.exp(-((t * 2.4) % 1) * 5)
    q = c.at(140, 1120, s)
    q.poly(spline([(0, 34), (-38, -2), (-30, -34), (0, -18), (30, -34), (38, -2)], 6), (255, 70, 92), None)
    c.text(200, 1120, f"{n:,}".replace(",", "."), BLK, 58, (255, 96, 112), "lm")
    if t > p_("tausende"):
        rnd = random.Random(1)
        for i in range(9):
            u = ((t - p_("tausende")) * .55 + i / 9) % 1
            q = c.at(330 + rnd.uniform(-30, 90) + math.sin(t * 3 + i) * 14, 1080 - u * 460, .5 + .4 * (1 - u))
            q.poly(spline([(0, 34), (-38, -2), (-30, -34), (0, -18), (30, -34), (38, -2)], 6), (255, 70, 92), None)
    C = [(p_("tausende"), "@kurvenkoenig", "Maschine!", (110, 140, 255)), (p_("tausende") + .6, "@lilly.drives", "Wie krank ist das?!", (255, 150, 90)),
         (p_("Jetzt"), "@finn_07", "Jetzt die 300!!!", (46, 178, 120))]
    for i, (t0, a, b, col) in enumerate(C):
        if t > t0:
            x = lerp(700, 0, eo((t - t0) / .35))
            q = c.at(505 + x, 440 + i * 128)
            hot = i == 2
            q.rr(0, 0, 545, 108, 20, (70, 18, 20) if hot else (17, 22, 40), RED if hot else (38, 46, 74), 5)
            q.ell(56, 54, 30, 30, col, None)
            q.text(104, 34, a, BODY, 26, (150, 172, 226), "lm")
            q.text(104, 74, b, BLK, 38, WHITE, "lm")
    if t < p_("Und"):
        person(c.at(780, 1330, .8), "jonas", t=t, eye="happy", mth="grin", la=(12, 6), ra=(150, 172))
    elif t < p_("Jonas", 1):
        person(c.at(780, 1330, .8), "finn", t=t, eye="wide", mth=talking(t, p_("Jetzt"), p_("300") + .8) or "grin", la=(150, 170),
               ra=(150, 170), hop=abs(math.sin(t * 8)) * 18)
    else:
        person(c.at(780, 1330, .8), "jonas", t=t, eye="half", mth="smirk", look=(-.6, -.8), ra=(60, 160))
        chip(c, t, p_("Beim"), 780, 1410, "NÄCHSTES MAL ...", WHITE, (18, 18, 22), 48)
    return im, (0, 0)


f_ = lambda w, n=0: at("fahrt", w, n)  # noqa: E731


@scene(f_("Mittwoch"), f_("Handy"))
def cruise(t):
    im, c = side_road(t, 1500)
    x = lerp(-600, 200, eo((t - f_("Mittwoch")) / 1.2)) + 10 * math.sin(t * 1.7)
    cone(im, x + 520, GY - 74, 560)
    glow(im, x + 530, GY - 80, 90, 70, (255, 246, 210), 220)
    wagon(c.at(x, GY + math.sin(t * 30), 1), spin=t * 20, tail=True)
    chip(c, t, f_("Mittwoch"), 540, 430, "MITTWOCH, 23 UHR", DARK, WHITE, 60)
    for i, (w, s) in enumerate((("Trockene", "TROCKEN"), ("drei", "3 SPUREN"), ("kaum", "KAUM VERKEHR"))):
        t0 = f_(w)
        if t > t0:
            y = 560 + i * 86
            k = max(.05, eb((t - t0) / .25, 2))
            q = c.at(330, y, k)
            q.ell(0, 0, 28, 28, (38, 190, 90), None)
            q.line([(-13, 0), (-3, 11), (14, -11)], WHITE, 7)
            c.text(380, y, s, BLK, 48, WHITE, "lm", stroke=4, sc=(8, 8, 12))
    return im, (0, 0)


@scene(f_("Handy"), f_("200."))
def rec_on(t):
    im, c = in_car(t, eye="open", mth="smirk", look=(.9, .5))
    u = eo((t - f_("Handy")) / .6)
    c.rr(842, lerp(1700, 1080, u), 1012, lerp(1940, 1320, u), 22, (6, 12, 34), (44, 50, 70), 7)
    if u > .95:
        on = t > f_("Aufnahme")
        if on and int(t * 3) % 2 == 0:
            c.ell(874, 1116, 9, 9, RED, None)
        c.text(892, 1117, "REC" if on else "...", BLK, 22, RED, "lm")
        c.text(927, 1206, "164", BLK, 58, WHITE)
    chip(c, t, f_("Aufnahme"), 540, 520, "AUFNAHME AN", RED, WHITE, 60)
    return im, (0, 0)


@scene(f_("200."), K["fahrt"][1])
def faster(t):
    t0 = f_("200.")
    v = lerp(188, 284, clamp01((t - t0) / 3.2))
    im, c, sh = pov(t, v, shake=1 + 3 * clamp01((t - t0) / 3))
    if t < f_("Die"):
        chip(c, t, t0 + int((t - t0) / 1.05) * 1.05, 540, 540, ("200", "250", "280", "280")[min(3, int((t - t0) / 1.05))] + " KM/H",
             (DARK, YEL, RED, RED)[min(3, int((t - t0) / 1.05))], (WHITE, (16, 16, 18), WHITE, WHITE)[min(3, int((t - t0) / 1.05))], 92)
    else:
        for i in range(3):
            chip(c, t, f_("Die") + i * .3, 250 + i * 290, 540 + (i % 2) * 40, "ZACK!", None, WHITE, 72)
    return im, sh


r_ = lambda w, n=0: at("rechnung", w, n)  # noqa: E731


@scene(r_("Stopp"), r_("Bei"))
def calc(t):
    im = bg_stage().copy()
    c = cv(im)
    person(c.at(270, 1330, 1), "jonas", t=t, eye="wide" if t < r_("Jetzt") else "open", mth="o" if t < r_("Jetzt") else "flat",
           look=(.8, -.3), la=(150, 205) if t > r_("Jonas") else (12, 6), front=(True, False))
    chip(c, t, r_("Stopp"), 540, 460, "STOPP!", RED, WHITE, 110, r_("Jetzt"))
    chip(c, t, r_("Jetzt"), 600, 470, "WIR RECHNEN.", YEL, (16, 16, 18), 84)
    chip(c, t, r_("was"), 730, 760, "300 km/h", None, WHITE, 78)
    chip(c, t, r_("Jonas"), 730, 880, "÷ 3,6", None, WHITE, 78)
    chip(c, t, r_("nie"), 730, 1010, "= ?", None, YEL, 100)
    return im, (0, 0)


@scene(r_("Bei"), r_("Dein"))
def topview(t):
    im = bg_stage().copy()
    c = cv(im)
    c.rr(-10, 560, W + 10, 1040, 0, (24, 26, 36), None)
    for y in (580, 1016):
        c.rr(-10, y, W + 10, y + 7, 0, WHITE, None)
    for x in range(-1, 9):
        for y in (724, 870):
            c.rr(x * 140 + 20, y, x * 140 + 90, y + 7, 0, (220, 222, 230), None)
    t0 = r_("83")
    u = clamp01((t - t0) / 1.0)
    x = lerp(60, 930, u)
    light(im, [(x + 80, 790), (x + 330, 740), (x + 330, 860), (x + 80, 812)], (255, 240, 178), 90, 16)
    q = c.at(x, 800)
    q.rr(-8, -34, 96, 34, 16, (150, 156, 168), INK, 6)
    q.rr(26, -26, 66, 26, 8, (26, 32, 52), INK, 4)
    if u > 0:
        c.rr(60, 640, 60 + 960 * u, 658, 8, YEL, None)
        c.text(540, 500, f"{int(83 * u)} METER", BLK, 104, YEL, stroke=8)
    chip(c, t, r_("pro"), 540, 385, "IN 1 SEKUNDE", RED, WHITE, 50)
    if t > r_("zurück"):
        y = lerp(300, 0, eo((t - r_("zurück")) / .4))
        q = c.at(0, 1070 + y)
        q.rr(60, 0, 1020, 230, 4, (30, 132, 58), WHITE, 6)
        for i in range(0, 8, 2):
            q.rr(66 + i * 119, 6, 66 + i * 119 + 118, 224, 0, (26, 118, 52), None)
        q.line([(540, 0), (540, 230)], WHITE, 6)
        q.arc(540, 115, 50, 50, 0, 360, WHITE, 6)
        for a, b in ((60, 170), (910, 1020)):
            q.rr(a, 50, b, 180, 0, None, WHITE, 6)
        q.text(290, 115, "FAST EIN", BLK, 40, WHITE, stroke=4)
        q.text(780, 115, "FUSSBALLFELD", BLK, 40, WHITE, stroke=4)
    return im, (0, 0)


@scene(r_("Dein"), r_("Eine"))
def beam(t):
    im, c = side_road(t, 300)
    u = eio((t - r_("reicht")) / 1.0)
    x = -330
    cone(im, 190, GY - 74, 60 + 760 * u, 150)
    glow(im, 196, GY - 80, 80, 64, (255, 246, 210), 220)
    wagon(c.at(x, GY), spin=t * 9, tail=True)
    if u > 0:
        X = 210 + 780 * u
        c.rr(210, 900, X, 916, 8, YEL, None)
        for q in (210, X):
            c.rr(q - 6, 872, q + 6, 944, 5, YEL, None)
        c.text(600, 816, f"{int(200 * u)} METER LICHT", BLK, 64, YEL, stroke=6)
    chip(c, t, r_("erreichst"), 540, 440, "ALLES, WAS DU SIEHST,", DARK, WHITE, 52)
    chip(c, t, r_("zweieinhalb"), 540, 580, "= 2,5 SEKUNDEN WEG", RED, WHITE, 72)
    return im, (0, 0)


@scene(r_("Eine"), r_("Und"))
def react(t):
    im = bg_stage().copy()
    c = cv(im)
    chip(c, t, r_("Eine"), 540, 430, "REAKTION: 1 SEKUNDE", RED, WHITE, 64)
    for i, (w, s) in enumerate((("sehen", "SEHEN"), ("verstehen", "VERSTEHEN"), ("bremsen", "BREMSEN"))):
        t0 = r_(w)
        x = 190 + i * 350
        if t > t0:
            q = c.at(x, 700, max(.05, eb((t - t0) / .3, 2)))
            q.ell(0, 0, 118, 118, (18, 24, 54), WHITE, 8)
            if i == 0:
                q.poly([(-70, 0), (-36, -34), (0, -44), (36, -34), (70, 0), (36, 34), (0, 44), (-36, 34)], WHITE, None)
                q.ell(0, 0, 28, 28, (92, 140, 190), INK, 6)
                q.ell(0, 0, 11, 11, INK, None)
            elif i == 1:
                for a, b, r in ((-32, -18, 32), (2, -34, 34), (36, -14, 32), (-34, 18, 30), (0, 20, 34), (36, 20, 28)):
                    q.ell(a, b, r, r, (244, 150, 170), INK, 5)
                q.ell(0, -4, 40, 28, (244, 150, 170), None)
                q.line([(0, -58), (4, -20), (-4, 10), (2, 46)], (190, 92, 118), 6)
            else:
                q.rr(-50, -58, 50, 58, 12, (110, 116, 130), INK, 7)
                for k in range(4):
                    q.line([(-28, -34 + k * 23), (28, -34 + k * 23)], (50, 54, 66), 8)
            c.text(x, 860, s, BLK, 40, WHITE, stroke=4)
            if i < 2:
                c.line([(x + 140, 700), (x + 206, 700)], WHITE, 7)
                c.poly([(x + 200, 682), (x + 224, 700), (x + 200, 718)], WHITE, None)
    u = clamp01((t - r_("sehen")) / (r_("Und") - r_("sehen") - .3))
    if u > 0:
        c.rr(60, 1150, 60 + 960 * u, 1196, 10, RED, None)
        c.text(70, 1240, f"{int(83 * u)} m ungebremst", BLK, 46, WHITE, "lm", stroke=4)
        wagon(c.at(-120 + 960 * u, 1146, .3), spin=t * 20, tail=True)
    return im, (0, 0)


@scene(r_("Und"), r_("Rund"))
def quiz(t):
    im = bg_stage("warm").copy()
    c = cv(im)
    person(c.at(250, 1330, 1), "jonas", t=t, eye="open", mth=talking(t, r_("Was"), r_("Rund") - .3) or "flat", look=(.4, -.2),
           ra=(100, 130) if t > r_("Was") else (12, 6), brow="worry")
    chip(c, t, r_("Was"), 540, 420, "KURZE FRAGE AN DICH", YEL, (16, 16, 18), 62)
    chip(c, t, r_("Bremsweg"), 700, 700 - 110, "BREMSWEG BEI 300?", None, WHITE, 52)
    q = c.at(760, 760, 1 + .05 * math.sin(t * 8))
    chip(q, t, r_("Bremsweg"), 0, 0, "??? M", None, RED, 150)
    chip(c, t, r_("schätzt"), 745, 1180, "SCHREIB DEINE ZAHL!", RED, WHITE, 42)
    return im, (0, 0)


@scene(r_("Rund"), K["rechnung"][1])
def bars(t):
    im = bg_stage().copy()
    c = cv(im)
    k = 940 / 440
    X = 70
    chip(c, t, r_("Rund"), 540, 420, "BREMSWEG: 350 METER", RED, WHITE, 66, r_("Zusammen"))
    chip(c, t, r_("Zusammen"), 540, 420, "ZUSAMMEN: 433 METER", RED, WHITE, 66, r_("schneller") - .7)
    b = eio((t - r_("Rund")) / 1.3)
    c.text(X, 800, "ANHALTEWEG", BLK, 36, (170, 184, 226), "lm")
    c.rr(X, 835, X + 83 * k, 925, 12, (255, 140, 30), None)
    c.text(X + 83 * k / 2, 880, "83", BLK, 46, WHITE)
    c.rr(X + 83 * k + 6, 835, X + 83 * k + 12 + 350 * k * b, 925, 12, RED, None)
    if b > .3:
        c.text(X + 83 * k + 40, 880, f"{int(350 * b)} m", BLK, 50, WHITE, "lm")
    c.text(X, 960, "Reaktion", BODY, 32, (255, 170, 90), "lm")
    c.text(X + 83 * k + 10, 960, "Bremsen (Vollbremsung, trocken, ca.)", BODY, 32, (255, 130, 120), "lm")
    ts = r_("Sehen")
    if t > ts:
        u = eio((t - ts) / .7)
        c.text(X, 590, "SICHT", BLK, 36, (170, 184, 226), "lm")
        c.rr(X, 625, X + 200 * k * u, 715, 12, YEL, None)
        c.text(X + 30, 670, "200 m", BLK, 50, (16, 16, 18), "lm")
        x = X + 200 * k
        if t > r_("nur"):
            for y in range(610, 1100, 34):
                c.rr(x - 4, y, x + 4, y + 20, 2, WHITE, None)
            chip(c, t, r_("nur"), 790, 670, "HIER IST ER BLIND", DARK, WHITE, 44)
    wagon(c.at(X - 60 + (83 * k + 350 * k * b) * .82, 1130, .34), spin=t * 8 * (1 - b), tail=True)
    c.rr(X, 1130, 1010, 1138, 3, (90, 100, 140), None)
    chip(c, t, r_("schneller") - .7, 540, 420, "ER FÄHRT SCHNELLER,", RED, WHITE, 64)
    chip(c, t, r_("als", 1), 540, 1260, "ALS ER GUCKEN KANN", RED, WHITE, 64)
    return im, (0, 0)


l_ = lambda w, n=0: at("lkw", w, n)  # noqa: E731


@scene(l_("Vor"), l_("Seit"))
def lorry(t):
    im, c = side_road(t, 420)
    x = lerp(1100, 190, eo((t - l_("Vor")) / 1.0))
    cone(im, x + 716, GY - 72, 420, 100)
    glow(im, x - 4, GY - 66, 90, 60, (255, 40, 24), 190)
    truck(c.at(x, GY + math.sin(t * 22), 1))
    chip(c, t, l_("Herbert"), 540, 440, "HERBERT IM LKW", DARK, WHITE, 62)
    chip(c, t, l_("40"), 300, 620, "40 TONNEN", YEL, (16, 16, 18), 56)
    chip(c, t, l_("Tempo"), 770, 620, "80 KM/H", BLUE, WHITE, 56)
    return im, (0, 0)


@scene(l_("Seit"), l_("Vor", 1))
def tired(t):
    im, c = cab(t, eye="half", mth="flat", sweat=True)
    chip(c, t, l_("Seit"), 440, 520, "SEIT STUNDEN AM STEUER", DARK, WHITE, 48)
    q = c.at(880, 740, max(.05, eb((t - l_("Stunden")) / .35, 1.6)))
    if t > l_("Stunden"):
        q.ell(0, 0, 104, 104, (240, 240, 236), INK, 10)
        for i in range(12):
            a = i * math.tau / 12
            q.line([(80 * math.cos(a), 80 * math.sin(a)), (90 * math.cos(a), 90 * math.sin(a))], INK, 5)
        for L, w, sp in ((50, 10, .35), (74, 7, 4.2)):
            a = -1.8 + (t - l_("Stunden")) * sp
            q.line([(0, 0), (L * math.cos(a), L * math.sin(a))], INK if w > 8 else RED, w)
    chip(c, t, l_("nur"), 880, 900, "NUR NOCH HEIM", None, WHITE, 38)
    return im, (0, 0)


@scene(l_("Vor", 1), l_("Herbert", 1))
def slow_van(t):
    im, c = side_road(t, 260)
    u = clamp01((t - l_("Vor", 1)) / 2.4)
    x = lerp(-430, -200, u)
    cone(im, x + 716, GY - 72, 260, 100)
    truck(c.at(x, GY + math.sin(t * 22), 1))
    van(c.at(720, GY, 1))
    chip(c, t, l_("schleicht"), 540, 480, "LANGSAMER TRANSPORTER", DARK, WHITE, 56)
    return im, (0, 0)


@scene(l_("Herbert", 1), l_("Er"))
def mirror(t):
    ta = l_("Das") if t > l_("Das") else 0
    im, c = cab(t, eye="open" if not ta else "half", mth=talking(t, l_("Das"), l_("passt") + .5) or "flat", look=(1, 0))
    k = max(.05, eb((t - l_("Spiegel")) / .4, 1.3))
    if t > l_("schaut"):
        q = c.at(850, 850, k)
        q.rr(-150, -230, 150, 230, 34, (8, 9, 18), (34, 36, 48), 18)
        q.poly([(-126, 206), (126, 206), (20, -20), (-6, -20)], (22, 24, 36), None)
        u = clamp01((t - l_("zwei")) / 5)
        g = 1.0 + 2.0 * u ** 2
        if t > l_("zwei"):
            for s in (-1, 1):
                glow(im, 857 + s * 9 * g, 836 + 14 * u, 26 * g, 22 * g, (255, 246, 216), 250)
                c.ell(857 + s * 9 * g, 836 + 14 * u, 4 * g, 4 * g, WHITE, None)
    chip(c, t, l_("zwei"), 540, 500, "ZWEI KLEINE LICHTER", DARK, WHITE, 56, l_("Das"))
    bubble(c, t, l_("Das"), 420, 500, ["Das passt ..."], (430, 780), size=60)
    return im, (0, 0)


@scene(l_("Er"), K["lkw"][1])
def pullout(t):
    im = bg_stage().copy()
    c = cv(im)
    c.rr(140, -20, 940, H + 20, 0, (24, 26, 36), None)
    for x in (156, 918):
        c.rr(x, -20, x + 7, H + 20, 0, WHITE, None)
    for k in range(-3, 13):
        for x in (404, 668):
            y = k * 150 + (t * 420) % 150 + 300
            c.rr(x, y, x + 7, y + 80, 0, (220, 222, 230), None)
    u = eio((t - l_("zieht")) / 1.0)
    x = lerp(796, 538, u)
    light(im, [(538 - 18, 1420), (538 + 18, 1420), (538 + 90, 980), (538 - 90, 980)], (255, 240, 178), 70, 24)
    q = c.at(796, 560)
    q.rr(-46, -70, 46, 70, 12, (170, 176, 188), INK, 6)
    q.rr(-34, -50, 34, -22, 6, (24, 32, 56), None)
    q = c.at(x, 820)
    q.rr(-52, -84, 52, 150, 6, (208, 214, 226), INK, 7)
    q.rr(-50, -150, 50, -90, 10, (214, 48, 34), INK, 7)
    if int(t * 3.4) % 2 == 0:
        for y in (136, -140):
            glow(im, x - 54, 820 + y, 56, 56, (255, 170, 20), 240)
            c.ell(x - 52, 820 + y, 11, 11, (255, 206, 90), None)
    yj = lerp(1560, 1330, clamp01((t - l_("Er")) / 2))
    q = c.at(538, yj)
    q.rr(-34, -56, 34, 56, 18, (150, 156, 168), INK, 6)
    q.rr(-26, -18, 26, 26, 8, (26, 32, 52), INK, 4)
    chip(c, t, l_("Er"), 540, 400, "ER BLINKT ...", YEL, (16, 16, 18), 60, l_("zieht"))
    chip(c, t, l_("zieht"), 540, 400, "... UND ZIEHT RÜBER", RED, WHITE, 60)
    return im, (0, 0)


x_ = lambda w, n=0: at("crash", w, n)  # noqa: E731


@scene(x_("Jonas"), x_("Er"))
def shock(t):
    im, c = in_car(t, eye="wide", mth="o", brow="worry", look=(0, .1), sweat=True)
    glow(im, 540, 760, 620, 620, (255, 30, 20), 60 + 40 * math.sin(t * 9))
    return im, (math.sin(t * 70) * 3, math.sin(t * 57) * 3)


@scene(x_("Er"), x_("Aber"))
def braking(t):
    u = clamp01((t - x_("Er")) / (x_("Aber") - x_("Er")))
    im, c, sh = pov(t, lerp(298, 205, eio(u)), dist=lerp(200, 74, u), blink=True, shake=9)
    chip(c, t, x_("bremst"), 540, 520, "VOLLBREMSUNG!", RED, WHITE, 84)
    return im, sh


@scene(x_("Aber"), K["crash"][1])
def too_short(t):
    u = clamp01((t - x_("Aber")) / (x_("kurz") - x_("Aber") + .25))
    if u >= 1:                      # nothing graphic: cut to black
        im = Image.new("RGB", (W * SS, H * SS), (0, 0, 0))
        c = cv(im)
        c.line([(0, 960), (W, 960)], (120, 20, 20), 5)
        return im, (0, 0)
    im, c, sh = pov(t, lerp(205, 180, u), dist=lerp(74, 20, u), blink=True, shake=11)
    light(im, [(0, 0), (W, 0), (W, H), (0, H)], (255, 20, 10), int(90 * u), 2)
    chip(c, t, x_("200"), 540, 520, "200 METER REICHEN NICHT", RED, WHITE, 58)
    return im, sh


d_ = lambda w, n=0: at("danach", w, n)  # noqa: E731


@scene(d_("Jonas"), d_("Herbert"))
def hospital(t):
    im = bg_stage("blue").copy()
    c = cv(im)
    c.rr(70, 560, 330, 860, 6, (12, 18, 50), (44, 52, 86), 12)
    c.line([(200, 560), (200, 860)], (44, 52, 86), 10)
    c.rr(730, 600, 1000, 790, 18, (6, 12, 16), (62, 70, 96), 9)
    pts = []
    for x in range(0, 236, 4):
        q = (x / 118 - t * .8) % 1
        pts.append((748 + x, 700 - 56 * math.exp(-((q - .5) / .04) ** 2) + 26 * math.exp(-((q - .6) / .04) ** 2)))
    c.line(pts, (70, 230, 130), 6)
    c.line([(690, 560), (690, 1200)], (92, 100, 126), 8)
    c.rr(655, 580, 725, 690, 16, (150, 196, 226), INK, 6)
    c.rr(90, 800, 150, 1330, 16, (70, 80, 112), INK, 8)
    c.rr(150, 930, 470, 1130, 60, (214, 220, 232), INK, 8)
    person(c.at(330, 1410, .92), "jonas", t=t, legs=False, eye="half" if t < d_("Das") else "open",
           mth="flat" if t < d_("Das") else "sad", bandage=True, brow="worry", look=(.6, -.2), shadow=False)
    c.poly(spline([(150, 1180), (330, 1140), (600, 1130), (930, 1150), (980, 1220), (970, 1310), (560, 1320), (150, 1310)]),
           (70, 104, 160), INK, 8)
    c.rr(940, 1000, 996, 1340, 16, (70, 80, 112), INK, 8)
    c.rr(110, 1290, 980, 1330, 10, (92, 102, 136), INK, 8)
    chip(c, t, d_("wacht"), 540, 430, "IM KRANKENHAUS", DARK, WHITE, 62)
    chip(c, t, d_("Schrott"), 720, 880, "AUTO: SCHROTT", RED, WHITE, 52)
    chip(c, t, d_("weg"), 765, 1010, "FÜHRERSCHEIN: WEG", RED, WHITE, 42)
    return im, (0, 0)


@scene(d_("Herbert"), K["danach"][1])
def herbert_ok(t):
    im = bg_night(1000).copy()
    c = cv(im)
    c.rr(-10, 1200, W + 10, H, 0, (22, 24, 34), None)
    c.rr(-10, 1210, W + 10, 1217, 0, (200, 204, 212), None)
    on = int(t * 4) % 2
    truck(c.at(420, 1230, 1.1), blink=on)
    glow(im, 100 if on else 1000, 760, 520, 620, (40, 90, 255), 105)
    person(c.at(300, 1340, 1.04), "herbert", t=t, eye="wide", mth="talk2" if t < d_("Das", 1) else "flat", brow="worry",
           sweat=True, la=(140, 212), ra=(140, 212), front=(True, True))
    chip(c, t, d_("Schock"), 540, 430, "HERBERT: UNTER SCHOCK", DARK, WHITE, 56)
    chip(c, t, d_("unverletzt"), 540, 550, "ABER UNVERLETZT", (38, 170, 84), WHITE, 56)
    return im, (0, 0)


g_ = lambda w, n=0: at("regel", w, n)  # noqa: E731


@scene(g_("Und"), g_("Du"))
def rule_intro(t):
    im = bg_stage().copy()
    c = cv(im)
    rule_sheet(c, t, g_("Und"))
    return im, (0, 0)


@scene(g_("Du"), K["regel"][1])
def rule(t):
    im, c = side_road(0, 0)
    calm = clamp01((t - g_("anhalten")) / 1.0)
    cone(im, 250, GY - 74, 650, 140)
    x = lerp(-420, 150, eio((t - g_("Du")) / 3.6))
    light_x = x + 530
    glow(im, light_x, GY - 80, 80, 64, (255, 246, 210), 220)
    wagon(c.at(x, GY), spin=x / 30, tail=calm > 0)
    c.poly([(930, 1200), (985, 1200), (1012, 1250), (903, 1250)], (255, 120, 30), INK, 6)
    c.poly([(945, 1140), (970, 1140), (990, 1212), (925, 1212)], (255, 120, 30), INK, 6)
    c.line([(938, 1176), (978, 1176)], WHITE, 14)
    chip(c, t, g_("Du"), 540, 430, "NUR SO SCHNELL,", DARK, WHITE, 62)
    chip(c, t, g_("dass"), 540, 555, "DASS DU ANHALTEN KANNST", YEL, (16, 16, 18), 56)
    chip(c, t, g_("die", 1), 540, 675, "SO WEIT DU SIEHST", YEL, (16, 16, 18), 56)
    chip(c, t, g_("Sicht"), 540, 835, "= SICHTFAHRGEBOT", RED, WHITE, 78)
    chip(c, t, g_("auch"), 540, 972, "AUCH OHNE TEMPOLIMIT!", DARK, WHITE, 52)
    return im, (0, 0)


c_ = lambda w, n=0: at("cta", w, n)  # noqa: E731


@scene(*K["cta"])
def cta(t):
    im = bg_stage("warm").copy()
    c = cv(im)
    for i in range(-1, 4):
        c.rr(40 + i * 340, 960, 360 + i * 340, 1500, 54, (92, 16, 26), INK, 9)
    up = t > c_("höchstens")
    A = [("oma", 150, .78, dict(eye="open", mth="smile", ra=(12, 6))),
         ("jonas", 405, .86, dict(eye="open", mth="smile", bandage=True)),
         ("finn", 665, .8, dict(eye="open", mth="smile")), ("herbert", 920, .82, dict(eye="open", mth="flat"))]
    for i, (w, x, s, k) in enumerate(A):
        if up:
            k.update(ra=(150, 172)) if i % 2 == 0 else k.update(la=(150, 172))
            if i in (0, 2):
                k.update(eye="happy")
        person(c.at(x, 1500, s), w, t=t + i * .3, look=(math.sin(t * 1.3 + i) * .5, -.7), shadow=False, legs=False,
               hop=abs(math.sin(t * 6 + i)) * 14 if up else 0, **k)
    for i in range(-1, 3):
        c.rr(-60 + i * 420, 1290, 340 + i * 420, 2000, 60, (128, 20, 32), INK, 10)
        c.rr(-20 + i * 420, 1330, 300 + i * 420, 1560, 34, (84, 12, 22), None)
    q = c.at(540, 560, max(.05, eb((t - c_("Und")) / .35, 1.5)))
    if t > c_("Und"):
        q.rr(-470, -190, 470, 190, 34, (12, 14, 32), YEL, 9)
        q.text(0, -108, "Wie schnell fährst", BLK, 74, WHITE)
        q.text(0, -14, "DU nachts höchstens?", BLK, 74, YEL)
        q.text(0, 106, "Schreib's in die Kommentare!", BODY, 46, WHITE)
    else:
        chip(c, t, c_("Wusstest"), 540, 540, "WUSSTEST DU DAS?", YEL, (16, 16, 18), 84)
    c.text(540, 1650, "Ausgedachte Geschichte · Werte gerundet · keine Rechtsberatung", BODY, 27, (226, 190, 194))
    return im, (0, 0)


SC.sort(key=lambda s: s[0])


# ------------------------------------------------------------------ frame
@lru_cache(maxsize=None)
def title_img():
    im = Image.new("RGBA", (W, 210), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, s in enumerate(TITLE):
        d.text((W / 2, 66 + i * 66), s, font=R.font(BLK, 52), fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=(6, 6, 12))
    return im


@lru_cache(maxsize=None)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - 540) / 900) ** 2 + ((yy - 900) / 1300) ** 2)
    a = np.clip((r - .55) * 200, 0, 150)
    top = np.clip(1 - yy / 420, 0, 1) * 150
    return Image.fromarray(np.maximum(a, top).astype(np.uint8))


def render_frame(fi):
    t = fi / FPS
    a, b, f = next(((a, b, f) for a, b, f in reversed(SC) if t >= a - 1e-6), SC[0])
    im, (dx, dy) = f(t)
    a = max(0, a)
    z = 1 + .035 * clamp01((t - a) / max(1, b - a)) + .05 * (1 - eo((t - a) / .22)) + .012
    k = SS / z
    im = im.transform(
        (W, H), Image.AFFINE, (k, 0, (W / 2 * SS) - k * (W / 2 + dx), 0, k, (900 * SS) - k * (900 + dy)), Image.BILINEAR)
    if t > .3 and t - a < .1:                       # short dip at every cut
        im = Image.blend(im, Image.new("RGB", im.size, (0, 0, 0)), .55 * (1 - (t - a) / .1))
    im.paste((0, 0, 0), (0, 0, W, H), vignette())
    im.paste(title_img(), (0, 120), title_img())
    if t < s0("cta"):
        for ci, c in enumerate(R.CAPS):
            if c["start"] <= t < c["end"]:
                act = max([i for i, w in enumerate(c["words"]) if t >= w["start"]] or [0])
                g = R.cap_img(ci, act)
                s = min(.86, 930 / g.width) * (.9 + .1 * eb((t - c["start"]) / .12, 2))
                g = g.resize((int(g.width * s), int(g.height * s)), Image.BICUBIC)
                im.paste(g, (540 - g.width // 2, 1545 - g.height // 2), g)
                break
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W * t / TOTAL, 9], fill=YEL)
    return im.tobytes()


# ------------------------------------------------------------------ sound
def soundtrack(path):
    SR = R.SR
    n = int(TOTAL * SR) + SR
    x = np.arange(n) / SR
    rng = np.random.default_rng(2)
    # slow dark drone
    out = np.zeros(n)
    for fr, a in ((55, .5), (82.4, .3), (110.4, .22), (164.8, .1)):
        out += a * np.sin(2 * np.pi * fr * x + np.sin(2 * np.pi * .11 * x) * 1.5) * (.7 + .3 * np.sin(2 * np.pi * .07 * x + fr))
    out *= .11

    def put(sig, t, g=1.0):
        i = int(max(0, t) * SR)
        sig = sig[:max(0, n - i)]
        out[i:i + len(sig)] += sig * g

    def engine(a, b, f0, f1, g=.12):
        m = int((b - a) * SR)
        u = np.linspace(0, 1, m)
        ph = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * u) / SR
        s = np.sin(ph) + .5 * np.sin(2 * ph + .4) + .35 * np.sin(3 * ph) + .2 * np.sin(4.02 * ph)
        w = np.convolve(rng.standard_normal(m), np.ones(24) / 24, "same") * 1.6
        put((s + w) * np.minimum(1, np.minimum(u * m / SR / .15, (1 - u) * m / SR / .15)), a, g)

    engine(0, h("Noch"), 104, 108, .10)
    engine(f_("Mittwoch"), f_("200."), 62, 66, .07)
    engine(f_("200."), K["fahrt"][1], 70, 112, .14)
    engine(l_("Vor"), l_("Er"), 42, 42, .07)
    black = x_("kurz") + .25
    engine(x_("Jonas"), x_("bremst"), 110, 110, .12)
    m = int((black - x_("bremst")) * SR)              # tyre squeal
    u = np.arange(m) / SR
    sq = np.sin(2 * np.pi * np.cumsum(1050 + 60 * np.sin(2 * np.pi * 23 * u) + 25 * rng.standard_normal(m)) / SR)
    put(sq * np.minimum(1, u / .1) * (.7 + .3 * np.sin(2 * np.pi * 9 * u)), x_("bremst"), .05)
    put(R.sfx_thud(rng), black, 1.5)
    beat = R.sfx_thud(rng)
    tb = h("Noch")
    while tb < h("Bleib"):
        put(beat, tb, .55)
        put(beat, tb + .2, .35)
        tb += .8
    for a, b, f in SC[1:]:
        put(R.sfx_whoosh(rng), a - .14, .3)
    for tt in POPS:
        put(R.sfx_pop(), tt, .3)
    i = int(black * SR)
    e = int(K["crash"][1] * SR)
    out[i + SR // 3:e] *= .15                          # silence after the cut to black
    out = np.clip(out, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((out * 32000).astype(np.int16).tobytes())


POPS = [h("Kurz"), h("Handy"), h("Lkw"), h("hätte"), a_("Jonas"), a_("mit"), a_("auf"), a_("Kind"), a_("Oma", 1), a_("Richt"), a_("Eine"),
        p_("tausende"), p_("tausende") + .6, p_("Jetzt"), f_("Trockene"), f_("drei"), f_("kaum"), f_("Aufnahme"), r_("Stopp"),
        r_("Jetzt"), r_("pro"), r_("zweieinhalb"), r_("sehen"), r_("verstehen"), r_("bremsen"), r_("Was"), r_("Rund"),
        r_("Zusammen"), r_("nur"), l_("40"), l_("Tempo"), l_("Stunden"), l_("zwei"), l_("Das"), d_("Schrott"), d_("weg"),
        d_("unverletzt"), g_("dass"), g_("die", 1), g_("Sicht"), g_("auch"), c_("Und")]


def main():
    R.CAPS[:] = R.build_caps()
    B = R.BUILD
    if sys.argv[1:2] == ["preview"]:
        (B / "stills").mkdir(exist_ok=True)
        for v in sys.argv[2:]:
            Image.frombytes("RGB", (W, H), render_frame(int(float(v) * FPS))).save(B / "stills" / f"t{float(v):05.1f}.png")
        return
    out = R.ROOT / "tempo300-video.mp4"
    (B / "concat.txt").write_text("".join(f"file '{s['audio']}'\n" for s in R.TIM))
    ff = ["ffmpeg", "-y", "-loglevel", "error"]
    subprocess.run(ff + ["-f", "concat", "-safe", "0", "-i", str(B / "concat.txt"), "-af",
                         f"apad=pad_dur={R.TAIL},loudnorm=I=-16:TP=-2:LRA=11", "-ar", "48000", str(B / "voice.wav")], check=True)
    soundtrack(B / "sfx.wav")
    subprocess.run(ff + ["-i", str(B / "voice.wav"), "-i", str(B / "sfx.wav"), "-filter_complex",
                         "[1:a]volume=0.8[s];[0:a][s]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11",
                         "-ar", "48000", str(B / "mix.wav")], check=True)
    p = subprocess.Popen(ff + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i",
                               str(B / "mix.wav"), "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
                               "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", str(out)],
                         stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for i, buf in enumerate(pool.imap(render_frame, range(NF), chunksize=6)):
            p.stdin.write(buf)
            if i % 300 == 0:
                print(f"frame {i}/{NF}", flush=True)
    p.stdin.close()
    if p.wait():
        raise SystemExit("Error: ffmpeg failed")
    print("done", out, f"{NF / FPS:.1f}s")


if __name__ == "__main__":
    main()
