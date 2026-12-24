"""Drawing kit for the Dennis video: night sets, vehicles, labels, speech bubbles."""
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
_load("script", Path(os.environ.get("SCRIPT_DIR", HERE)) / "script.py")
R = _load("explainer", HERE.parent / "fuehrerschein2" / "render.py")   # timings, captions, sound helpers
from cast import INK, Cv, head, person, spline  # noqa: E402
import cars  # noqa: E402
from cars import coupe, front, gfill, top_view, truck  # noqa: E402,F401

W, H, FPS, SS = 1080, 1920, int(os.environ.get("FPS", 60)), 2
at, s0, s1, clamp01, lerp, eo, eio, eb = R.at, R.s0, R.s1, R.clamp01, R.lerp, R.ease_out, R.ease_io, R.ease_back
BLK = R.F_CAP
BODY = R.F_BODY_B
cars.FONT = BLK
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


# ------------------------------------------------------------------ van and photo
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
STEEL = [(0, (214, 220, 232)), (.12, (150, 158, 174)), (.3, (86, 92, 108)), (.42, (176, 184, 200)), (.55, (120, 127, 143)), (.72, (70, 75, 90)),
         (.86, (156, 164, 180)), (1, (62, 66, 80))]      # W-beam profile, top to bottom


def steel(y0, y1, k=1.0):
    return [(y0 + (y1 - y0) * u, tuple(int(v * k) for v in col)) for u, col in STEEL]


def post_sign(c, x, y, s, lines, k=1.0):
    """blue German motorway board, origin = middle of the board"""
    q = c.at(x, y, s)
    f = lambda col: tuple(int(v * k) for v in col)  # noqa: E731
    for o in (-120, 120):
        q.rr(o - 8, 80, o + 8, 420, 0, f((96, 102, 116)), None)
    q.rr(-190, -100, 190, 100, 14, f((240, 244, 250)), None)
    q.rr(-181, -91, 181, 91, 9, f((0, 78, 168)), None)
    if q.s > .1:
        for i, tx in enumerate(lines):
            q.text(0, (i - (len(lines) - 1) / 2) * 62, tx, BODY, 50, f((246, 248, 252)))


@lru_cache(maxsize=None)
def _side_base(horizon):
    """motorway seen from the hard shoulder: opposite carriageway, central barrier, two lanes, shoulder"""
    im = bg_night(horizon).copy()
    c = cv(im)
    gfill(c, [(-10, 962), (W + 10, 962), (W + 10, 1000), (-10, 1000)], [(962, (12, 14, 22)), (1000, (20, 22, 31))], None)
    gfill(c, [(-10, 1000), (W + 10, 1000), (W + 10, 1420), (-10, 1420)], [(1000, (26, 28, 38)), (1230, (40, 42, 53)), (1420, (27, 29, 38))], None)
    a = np.random.default_rng(3).integers(0, 26, (420, W), dtype=np.uint8)                 # asphalt grain
    im.paste((92, 96, 112), (0, 1000 * SS, W * SS, 1420 * SS), Image.fromarray(a).resize((W * SS, 420 * SS)))
    c.rr(-10, 1016, W + 10, 1024, 0, (222, 226, 234), None)
    c.rr(-10, 1306, W + 10, 1316, 0, (222, 226, 234), None)
    c.rr(-10, 1420, W + 10, H, 0, (7, 12, 12), None)
    return im


def side_road(t, v, horizon=900):
    im = _side_base(horizon).copy()
    c = cv(im)
    sh = t * v
    for x in range(-1, 5):                                                                  # trees behind the motorway
        q = x * 330 - sh * .05 % 330
        for o, r in ((0, 60), (70, 44), (150, 72), (225, 50)):
            c.ell(q + o, horizon + 16 - r * .3, r * .8, r, (6, 8, 15), None)
    for i in range(4):                                                                      # oncoming traffic beyond the barrier
        q = 1500 - (t * (v * .55 + 760) + i * 760) % 3000
        glow(im, q, 934, 120, 46, (255, 244, 214), 190)
        glow(im, q + 150, 936, 50, 26, (255, 60, 40), 110)
    if v:
        x = 1700 - (sh * .55) % 4200
        if -300 < x < W + 300:
            post_sign(c, x, 700, 1, ("Hannover 64", "Hamburg 212"), .8)
    for x in range(-1, 9):
        q = x * 150 - sh % 150
        c.rr(q, 948, q + 15, 1002, 0, (72, 77, 91), None)
    gfill(c, [(-10, 930), (W + 10, 930), (W + 10, 976), (-10, 976)], steel(930, 976, .86), (12, 13, 19), 3)
    for x in range(-1, 5):                                                                  # joints of the barrier
        q = x * 300 - sh % 300
        c.line([(q, 932), (q, 974)], (54, 58, 72), 3, caps=False)
    for x in range(-1, 5):
        q = x * 420 - sh % 420
        c.rr(q, 1130, q + 180, 1140, 0, (222, 226, 234), None)
    return im, c


def near_rail(c, t, v):
    """barrier between camera and road, drawn over the vehicles"""
    sh = t * v * 1.5
    for x in range(-1, 5):
        q = x * 380 - sh % 380
        c.rr(q, 1400, q + 34, 1500, 0, (48, 52, 64), None)
    gfill(c, [(-10, 1362), (W + 10, 1362), (W + 10, 1446), (-10, 1446)], steel(1362, 1446, .8), INK, 6)
    for x in range(-1, 4):
        q = x * 760 - sh % 760
        c.line([(q, 1366), (q, 1442)], (50, 54, 68), 5, caps=False)
        c.rr(q + 300, 1396, q + 324, 1412, 3, (255, 190, 70), None)


def cone(im, x, y, L, a=110):
    light(im, [(x, y - 8), (x + L, y - 80), (x + L, y + 74), (x, y + 10)], (255, 240, 178), a, 18)


HZ, VX, CAM = 800, 540, 2700      # horizon, vanishing point, camera height factor (900 px = 1 m at z = 1)


def P(z, x, h=0.0):
    """road coordinates (z ahead, x metres right of the driver, h metres up) -> screen"""
    return VX + x * 880 / z, HZ + (CAM - 900 * h) / z


def dial(c, x, y, r, u, marks, red, title, big=None, unit=None):
    """round BMW instrument; u = needle 0..1, marks = printed numbers, red = start of the red zone 0..1"""
    c.ell(x, y, r * 1.07, r * 1.07, (150, 158, 178), INK, r * .05)
    c.ell(x, y, r * 1.01, r * 1.01, (7, 8, 13), (40, 44, 58), r * .03)
    c.arc(x, y, r * .93, r * .93, 145 + 250 * red, 395, (226, 34, 36), r * .07)
    n = (len(marks) - 1) * 4
    for i in range(n + 1):
        a = math.radians(145 + 250 * i / n)
        k = .76 if i % 4 == 0 else .85
        c.line([(x + r * k * math.cos(a), y + r * k * math.sin(a)), (x + r * .93 * math.cos(a), y + r * .93 * math.sin(a))],
               (255, 120, 110) if i / n >= red else (240, 243, 250), r * (.035 if i % 4 == 0 else .018), caps=False)
    for i, m in enumerate(marks):
        if big and i in (0, len(marks) - 1):       # room for the big number
            continue
        a = math.radians(145 + 250 * i / (len(marks) - 1))
        c.text(x + r * .59 * math.cos(a), y + r * .59 * math.sin(a), str(m), BLK, r * .165, (236, 240, 248))
    a = math.radians(145 + 250 * clamp01(u))
    ca, sa = math.cos(a), math.sin(a)
    c.poly([(x - sa * r * .045, y + ca * r * .045), (x + ca * r * .84, y + sa * r * .84), (x + sa * r * .045, y - ca * r * .045), (x - ca * r * .16, y - sa * r * .16)],
           (255, 58, 40), None)
    c.ell(x, y, r * .12, r * .12, (36, 39, 50), (110, 118, 138), r * .03)
    if big:
        c.text(x, y + r * .36, big, BLK, r * .33, WHITE)
        c.text(x, y + r * .62, unit, BODY, r * .14, (160, 170, 194))
    else:
        c.text(x, y + r * .52, title, BLK, r * .16, (160, 170, 194))


def rpm(v):
    return v / next((g for g in (62, 104, 150, 200, 252) if v < g), 330) * 7.3 / 8


def cockpit(c, im, v, t):
    """dashboard low in the picture: revs, speed and oil temperature behind the M steering wheel"""
    c.ell(540, 2190, 1010, 770, (10, 11, 18), (30, 33, 46), 8)
    c.poly(spline([(70, 1960), (84, 1690), (200, 1600), (400, 1586), (540, 1566), (680, 1586), (880, 1600), (996, 1690), (1010, 1960)], 8), (15, 16, 24), (48, 52, 68), 6)
    glow(im, 540, 1760, 520, 190, (70, 90, 190), 70)
    dial(c, 246, 1752, 108, rpm(v), range(0, 9), .84, "x1000")
    dial(c, 834, 1752, 108, .5 + .12 * clamp01(v / 290), (50, 80, 110, 140, 170), .82, "ÖL °C")
    dial(c, 540, 1738, 140, v / 330, range(0, 331, 55), .78, "", str(int(v)), "km/h")
    for r, wd, col, a0, a1 in ((500, 64, INK, 184, 356), (500, 50, (34, 36, 47), 184, 356), (514, 5, (84, 90, 112), 205, 335)):      # smooth rim
        c.line([(540 + r * math.cos(math.radians(a / 2)), 1990 + (r + 20) * math.sin(math.radians(a / 2))) for a in range(a0 * 2, a1 * 2 + 1, 3)], col, wd)
    c.rr(532, 1446, 548, 1494, 2, (226, 40, 40), None)



@lru_cache(maxsize=None)
def _pov_base():
    """two lanes and hard shoulder; the driver is in the left lane right next to the central barrier"""
    im = bg_night(HZ).copy()
    c = cv(im)
    F, N = 420, 2.2
    c.poly([P(F, -17), P(F, -7), P(N, -7), P(N, -17)], (17, 19, 28), None)
    c.poly([P(F, -2.7), P(F, 8.9), P(N, 8.9), P(N, -2.7)], (25, 27, 36), None)
    a = np.random.default_rng(3).integers(0, 30, (H - HZ, W), dtype=np.uint8)
    im.paste((92, 96, 112), (0, HZ * SS, W * SS, H * SS), Image.fromarray(a).resize((W * SS, (H - HZ) * SS)))
    light(im, [P(70, -2), P(70, 4), P(3.4, 5), P(3.4, -3.4)], (214, 204, 168), 62, 60)
    light(im, [P(34, -1.6), P(34, 2.6), P(3.4, 2.6), P(3.4, -2.4)], (226, 216, 184), 66, 60)
    zs = [2.2 * 1.24 ** i for i in range(25)]
    for z0, z1 in reversed(list(zip(zs, zs[1:]))):
        k = max(.13, min(1, 1.12 - z0 / 62))
        for x in (-1.9, 5.65):
            q = 72
            (x0, y0), (x1, y1) = P(z0, x), P(z1, x)
            c.poly([(x0 - q / z0, y0), (x0 + q / z0, y0), (x1 + q / z1, y1), (x1 - q / z1, y1)], tuple(int(v * k) for v in (238, 241, 247)), None)
        for x in (-3.0, 8.9):                                                               # steel barriers
            for (u0, c0), (u1, _) in zip(STEEL, STEEL[1:]):
                h0, h1 = .86 - .42 * u0, .86 - .42 * u1
                c.poly([P(z0, x, h0), P(z1, x, h0), P(z1, x, h1), P(z0, x, h1)], tuple(int(v * k * .92) for v in c0), None)
    return im


def pov(t, v, dist=None, blink=False, rec=True, shake=2.0, dash=True, phase=0.0, lane=0.0, dim=1.0, sign=True, show=None, zmin=5.4):
    """driver's view; dist = metres to the lorry (None: empty road)"""
    im = _pov_base().copy()
    c = cv(im)
    off = phase + t * v / 3.6 * .42
    for k in range(5):                                                                      # oncoming traffic
        z = 150 - (off * 1.7 + k * 37) % 150 + 5
        for o in (-.7, .7):
            x, y = P(z, -10.5 + o, .7)
            glow(im, x, y, 420 / z + 9, 300 / z + 7, (255, 246, 222), 210 * clamp01((150 - z) / 40))
    for k in range(34):                                                                     # barrier posts
        z = k * 6 + 3 - off % 6
        if 2.4 < z < 120:
            q = max(.13, min(1, 1.12 - z / 62))
            for x in (-3.0, 8.9):
                (a, b), (_, e) = P(z, x, .44), P(z, x)
                r = 70 / z
                c.rr(a - r, b, a + r, e, 0, tuple(int(n * q) for n in (104, 110, 126)), None)
    for k in range(16):                                                                     # broken lane line
        z0 = k * 18 + 5 - off % 18
        z1, z0 = z0 + 6, max(z0, 3.2)
        if z1 > z0:
            q = max(.16, min(1, 1.12 - z0 / 80))
            (a, b), (e, f) = P(z0, 1.9), P(z1, 1.9)
            c.poly([(a - 66 / z0, b), (a + 66 / z0, b), (e + 66 / z1, f), (e - 66 / z1, f)], tuple(int(n * q) for n in (244, 246, 250)), None)
    for k in range(9):                                                                      # marker posts: white, black band, reflector
        z = k * 25 + 6 - off % 25
        if z > 4:
            q = max(.3, min(1, 1.2 - z / 110))
            for s, x in ((-1, -3.9), (1, 9.9)):
                a, b = P(z, x)
                u, n = 900 / z, 58 / z
                c.rr(a - n, b - u * 1.05, a + n, b - u * (.86 if s > 0 else .8), 0, tuple(int(m * q) for m in (222, 226, 234)), None)
                c.poly([(a - n, b - u * .98), (a + n, b - u * .9), (a + n, b - u * .74), (a - n, b - u * .82)], (12, 13, 18), None)
                c.rr(a - n * .45, b - u * .92, a + n * .45, b - u * .8, 0, tuple(int(m * q) for m in (255, 236, 190)), None)
    if sign:
        z = 190 - (off + 95) % 190 + 6
        if z < 120:
            x, y = P(z, 11.6, 4.6)
            post_sign(c, x, y, 7.2 / z, ("Hannover 64", "Hamburg 212"), max(.12, min(1, 1.15 - z / 90)))
    if v > 150:
        rnd = random.Random(8)
        k = clamp01((v - 150) / 140)
        for i in range(18):
            a = rnd.choice((-.42, math.pi + .42)) + rnd.uniform(-.36, .36)
            u = (rnd.random() + t * rnd.uniform(1.1, 1.9)) % 1
            r0, r1 = 330 + 900 * u ** 2, 330 + 900 * u ** 2 + 40 + 190 * u
            q = int(lerp(10, 70, u) * k)
            c.line([(VX + r0 * math.cos(a), HZ + r0 * math.sin(a) * .8), (VX + r1 * math.cos(a), HZ + r1 * math.sin(a) * .8)],
                   (16 + q, 20 + q, 36 + q), 2 + 3 * u)
    if dist:
        z = max(zmin, dist / 3.2)
        x, y = P(z, lane)
        wd, h = 1180 / z, 3500 / z
        near = clamp01(1.4 - dist / 150)
        col = tuple(int(lerp(a, b, near)) for a, b in zip((lerp(11, 26, dim), lerp(13, 28, dim), lerp(20, 40, dim)), (206, 212, 224)))
        edge = tuple(int(lerp(a, b, near)) for a, b in zip((10, 11, 19), INK))
        box = tuple(int(q * SS) for q in (x - wd - 4, y - h - 4, x + wd + 4, y + 4))
        behind = im.crop(box) if dim < 1 else None
        c.rr(x - wd, y - h, x + wd, y - h * .1, wd * .04, col, edge if wd > 40 else None, max(1, wd * .03))
        c.rr(x - wd * .86, y - h * .1, x + wd * .86, y, 0, (6, 7, 11), None)
        if behind:                                                                          # unlit lorry fades into the night
            im.paste(Image.blend(behind, im.crop(box), lerp(.4, 1, dim)), box[:2])
        if near > .05:
            f = lambda k: tuple(int(q * k) for q in col)  # noqa: E731
            c.line([(x, y - h * .97), (x, y - h * .2)], f(.6), max(1, wd * .025))
            for o in (-.5, -.2, .2, .5):
                c.line([(x + wd * o, y - h * .94), (x + wd * o, y - h * .24)], f(.8), max(1, wd * .018))
            for s in (-1, 1):                                                               # red-yellow reflective boards
                c.rr(x + s * wd * .56 - wd * .3, y - h * .235, x + s * wd * .56 + wd * .3, y - h * .205, 0, (230, 190, 40), None)
            c.rr(x - wd, y - h * .2, x + wd, y - h * .1, 0, (30, 32, 42), None)
        for s in (-1, 1) if dim else ():
            r = max(2.0, wd * .1)
            if dim > .2:
                glow(im, x + s * wd * .82, y - h * .15, r * 5, r * 4, (255, 30, 20), 210 * dim)
            c.ell(x + s * wd * .82, y - h * .15, r * (.4 + .6 * dim), r * .7, tuple(int(lerp(a, b, dim)) for a, b in zip((20, 14, 22), (255, 70, 54))),
                  None)
            if blink and s == -1 and int(t * 3.4) % 2 == 0:
                glow(im, x - wd * .82, y - h * .27, r * 6, r * 5, (255, 170, 20), 230)
                c.ell(x - wd * .82, y - h * .27, r, r * .7, (255, 206, 90), None)
    if dash:
        cockpit(c, im, v if show is None else show, t)
        if rec:
            c.rr(846, 1200, 1016, 1440, 22, (6, 10, 22), (44, 50, 70), 7)
            if int(t * 2) % 2 == 0:
                c.ell(878, 1236, 9, 9, RED, None)
            c.text(896, 1237, "REC", BLK, 22, RED, "lm")
            c.text(931, 1326, str(int(v)), BLK, 58, WHITE)
            c.text(931, 1380, "km/h", BODY, 24, (150, 160, 186))
    return im, c, (math.sin(t * 67) * shake, math.sin(t * 53) * shake)
