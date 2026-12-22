"""Drawing kit for the Calvin video: night sets, vehicles, labels, speech bubbles."""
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
os.environ.setdefault("VOICE_DIR", "calvin")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


sys.path[:0] = [str(HERE), str(HERE.parent / "tempo")]
_load("script", HERE / "script.py")
R = _load("explainer", HERE.parent / "fuehrerschein2" / "render.py")   # timings, captions, sound helpers
from cast import INK, Cv, head, person, spline  # noqa: E402

W, H, FPS, SS = 1080, 1920, int(os.environ.get("FPS", 60)), 2
at, s0, s1, clamp01, lerp, eo, eio, eb = R.at, R.s0, R.s1, R.clamp01, R.lerp, R.ease_out, R.ease_io, R.ease_back
BLK = R.F_CAP
BODY = R.F_BODY_B
WHITE, RED, YEL, DARK = (255, 255, 255), (255, 52, 38), (255, 212, 0), (18, 20, 28)
BLUE = (52, 152, 255)
TOTAL = R.OFF[-1] + R.TIM[-1]["duration"]
NF = int(TOTAL * FPS)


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
def coupe(c, spin=0.0, tail=False, driver=False):
    """yellow two-door sports coupe"""
    y, yd, yl = (250, 206, 24), (206, 158, 10), (255, 232, 110)
    c.poly(spline([(96, -112), (170, -160), (232, -178), (300, -176), (352, -152), (408, -112)], 8), (22, 24, 32), INK, 7)
    c.poly([(150, -118), (196, -156), (258, -166), (262, -118)], (52, 66, 100), INK, 5)
    c.poly([(276, -118), (272, -166), (322, -158), (376, -118)], (52, 66, 100), INK, 5)
    if driver:
        c.ell(306, -134, 16, 17, (240, 200, 160), INK, 4)
        c.arc(306, -140, 13, 11, 180, 360, (84, 52, 28), 9)
    c.line([(20, -122), (58, -130)], INK, 12)
    c.poly(spline([(8, -52), (6, -96), (34, -118), (110, -118), (280, -116), (400, -114), (500, -100), (552, -76), (560, -44),
                   (546, -24), (300, -20), (24, -22)], 6), y, INK, 7)
    c.poly([(110, -108), (400, -106), (500, -92), (420, -90), (110, -92)], yl, None)
    c.line([(262, -112), (256, -44)], yd, 5)
    c.line([(276, -86), (300, -86)], INK, 6)
    c.line([(150, -34), (410, -32)], (18, 18, 24), 14)
    c.poly([(430, -84), (462, -78), (456, -66), (432, -70)], (18, 18, 24), None)
    c.poly([(492, -92), (540, -76), (548, -64), (500, -74)], (255, 250, 226), INK, 5)
    c.rr(540, -58, 560, -32, 5, (18, 18, 24), INK, 3)
    c.rr(4, -98, 34, -80, 5, (255, 54, 44) if tail else (176, 30, 30), INK, 5)
    c.rr(6, -34, 26, -22, 4, (120, 124, 134), INK, 4)
    for x in (112, 444):
        c.ell(x, -28, 48, 48, (14, 14, 18), INK, 5)
        c.ell(x, -28, 35, 35, (34, 36, 44), (96, 100, 112), 3)
        for k in range(5):
            a = spin + k * math.tau / 5
            for o in (-.17, .17):
                c.line([(x, -28), (x + 31 * math.cos(a + o), -28 + 31 * math.sin(a + o))], (150, 154, 166), 5)
        c.ell(x, -28, 7, 7, (200, 204, 212), None)


wagon = coupe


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


def finn_photo(c):
    """framed picture of a red-haired boy with his grandfather"""
    c.rr(-120, -130, 120, 130, 8, (244, 240, 228), INK, 8)
    c.rr(-100, -110, 100, 96, 4, (108, 160, 196), INK, 4)
    head(c.at(40, 30, .58), "herbert", "happy", "smile")
    head(c.at(-44, 48, .5), "finn", "happy", "grin")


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


def pov(t, v, dist=None, blink=False, rec=True, shake=2.0, dash=True, phase=0.0, lane=0.0, dim=1.0):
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
    if v > 150:
        rnd = random.Random(8)
        k = clamp01((v - 150) / 140)
        for i in range(26):
            a = rnd.uniform(-.55, math.pi + .55)
            u = (rnd.random() + t * rnd.uniform(1.1, 1.9)) % 1
            r0, r1 = 260 + 900 * u ** 2, 260 + 900 * u ** 2 + 40 + 190 * u
            if abs(math.cos(a)) > .45:
                q = int(lerp(30, 120, u) * k)
                c.line([(VX + r0 * math.cos(a), HZ + r0 * math.sin(a) * .8), (VX + r1 * math.cos(a), HZ + r1 * math.sin(a) * .8)],
                       (20 + q, 24 + q, 40 + q), 2 + 4 * u)
    if dist:
        z = max(5.4, dist / 3.2)
        x, y = P(z, lane)
        w, h = 1180 / z, 3000 / z
        near = clamp01(1.4 - dist / 150)
        col = tuple(int(lerp(26, q, near)) for q in (196, 202, 214))
        if w > 5:
            c.rr(x - w, y - h, x + w, y - h * .1, w * .04, col, INK, max(1, w * .03))
            c.line([(x, y - h * .97), (x, y - h * .2)], tuple(int(q * .7) for q in col), max(1, w * .02))
            c.rr(x - w, y - h * .2, x + w, y - h * .1, 0, (30, 32, 42), None)
        for s in (-1, 1):
            r = max(2.2, w * .1)
            glow(im, x + s * w * .82, y - h * .16, r * 5, r * 4, (255, 30, 20), 210 * dim)
            c.ell(x + s * w * .82, y - h * .16, r * (.45 + .55 * dim), r * .7, tuple(int(q * (.35 + .65 * dim)) for q in (255, 70, 54)), None)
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


def cab(t, photo=True, **k):
    """Herbert in the lorry cab; the photo on the dashboard is the clue to the ending"""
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
    if photo:
        finn_photo(c.at(880, 1290, .62))
    return im, c
