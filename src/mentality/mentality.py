"""„Die 1 %.“ (formerly „Mentalität.“ / „Wer's weiß.“) – Christmas law series in the split-screen stick-figure format.

Each video: hook (3 s) + 4 vignettes (9.5 s each) + end card (4 s) ≈ 45 s.
Top panel: „DIE MEISTEN“ (grey figure) – bottom panel: „DIE 1 %.“ (gold, glowing).
Same situation, two choices; the grey one gets a red legal consequence stamp,
the gold one a golden reward. Black minimal look, no voice-over (music is added
in the TikTok app), synthetic SFX on the original audio track.

    VID=1 python3 mentality.py            # 1 Weihnachtsmarkt, 2 Silvester, 3 Geschenke
    VID=1 python3 mentality.py preview 2 8 10
"""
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
from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fullprice"))
from huss import Pen, font, clamp01, ease_out, ease_io, ease_back, mix  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "fonts"
W, H, FPS, S = 1080, 1920, 30, 2
VID = int(os.environ.get("VID", "1"))
BUILD = ROOT / "build" / "mentality" / f"v{VID}"

F_HEAD = str(FONTS / "Unbounded_900Black.ttf")
F_HEAD_B = str(FONTS / "Unbounded_700Bold.ttf")
F_HAND = str(FONTS / "Caveat_700Bold.ttf")
F_BODY = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_BODY_M = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
F_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf"

BLACK = (22, 13, 38)        # base "ink" = mid tone of the purple background
BG_TOP = (40, 20, 66)       # dark violet at the top
BG_BOT = (10, 6, 22)        # almost black-violet at the bottom
WHITE = (240, 240, 244)
GREY = (150, 152, 162)
GREY_D = (70, 72, 82)
ENV = (88, 90, 102)
GOLD = (255, 196, 64)
GOLD_L = (255, 226, 150)
RED = (236, 52, 60)
BLUE = (60, 130, 255)

HOOK, VIG, END = 3.0, 9.5, 4.0
ACT = 6.0          # consequence moment inside a vignette
GA, GB = 830, 1470  # ground lines of the two panels
PANEL_A = (330, 870)
PANEL_B = (975, 1510)
PZ = 1.12          # zoom of the panel content around (540, ground)


@lru_cache(maxsize=None)
def bg_image():
    """Dark violet background: vertical gradient + soft radial light in the middle + vignette."""
    h, w = H * S, W * S
    yy = np.linspace(0, 1, h)[:, None]
    xx = np.linspace(-1, 1, w)[None, :]
    top, bot = np.array(BG_TOP, float), np.array(BG_BOT, float)
    base = top[None, None, :] * (1 - yy[..., None]) + bot[None, None, :] * yy[..., None]
    r = np.sqrt(xx ** 2 + ((yy - 0.45) * 1.6) ** 2)
    light = np.clip(1 - r, 0, 1)[..., None] ** 2
    base = base + light * np.array((26, 10, 34), float)
    vig = np.clip(1 - 0.35 * (np.abs(xx) ** 3), 0.6, 1)[..., None]
    arr = np.clip(base * vig, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


# ====================================================================== stick figure
def pose_stand():
    return dict(lean=0.0, hl=0.04, kl=0.0, hr=-0.04, kr=0.0, sl=0.12, el=0.1, sr=-0.12, er=0.1, tilt=0.0, bob=0.0)


def pose_walk(ph, amp=1.0):
    s = math.sin(ph)
    return dict(lean=0.06, hl=0.42 * s * amp, kl=-0.55 * max(0.0, -math.sin(ph + 0.6)) * amp,
                hr=-0.42 * s * amp, kr=-0.55 * max(0.0, math.sin(ph + 0.6)) * amp,
                sl=-0.4 * s * amp, el=0.35, sr=0.4 * s * amp, er=0.35, tilt=0.0, bob=4 * abs(math.cos(ph)) * amp)


def pose_sad():
    p = pose_stand()
    p.update(lean=0.32, tilt=0.5, sl=0.15, sr=0.1, el=0.05, er=0.05)
    return p


def pose_cheer(u):
    p = pose_stand()
    w = math.sin(u * 10) * 0.15
    p.update(sl=2.7 + w, el=0.2, sr=-2.7 - w, er=-0.2, bob=-14 * abs(math.sin(u * 5)))
    return p


def pose_drink(u):
    """u 0..1 one sip cycle (right arm brings mug to mouth)."""
    k = math.sin(clamp01(u) * math.pi)
    p = pose_stand()
    p.update(sr=0.5 + 1.6 * k, er=1.2 + 0.9 * k, tilt=-0.25 * k)
    return p


def pose_point(arm=1.45):
    p = pose_stand()
    p.update(sr=arm, er=0.0)
    return p


def blend_pose(a, b, t):
    t = clamp01(t)
    return {k: a[k] + (b[k] - a[k]) * t for k in a}


def stick(p, g, x, y, pose, col, glow=False, f=1, s=1.0, hat=None, tie=False, hold=None):
    """Draw a stick figure standing on ground y. Returns dict of joint positions."""
    L_t, L_s, L_b, L_u, L_f, R = 50 * s, 50 * s, 74 * s, 44 * s, 42 * s, 19 * s
    lw = 11 * s

    def vec(a, L):
        return math.sin(a) * L * f, math.cos(a) * L

    legs = []
    for h, k in ((pose["hl"], pose["kl"]), (pose["hr"], pose["kr"])):
        k1 = vec(h, L_t)
        k2 = vec(h + k, L_s)
        legs.append((k1, (k1[0] + k2[0], k1[1] + k2[1])))
    drop = max(l[1][1] for l in legs)
    hip = (x, y - drop - pose.get("bob", 0.0))
    lean = pose["lean"]
    neck = (hip[0] + math.sin(lean) * L_b * f, hip[1] - math.cos(lean) * L_b)
    tilt = lean + pose.get("tilt", 0.0)
    head = (neck[0] + math.sin(tilt) * (R + 10 * s) * f, neck[1] - math.cos(tilt) * (R + 10 * s))
    sh = (neck[0] - math.sin(lean) * 8 * s * f, neck[1] + math.cos(lean) * 8 * s)
    arms = []
    for a, e in ((pose["sl"], pose["el"]), (pose["sr"], pose["er"])):
        e1 = vec(a, L_u)
        e2 = vec(a + e, L_f)
        arms.append(((sh[0] + e1[0], sh[1] + e1[1]), (sh[0] + e1[0] + e2[0], sh[1] + e1[1] + e2[1])))

    p.ell(x, y + 3, 38 * s, 7 * s, fill=mix(BLACK, (0, 0, 0), 0.55))
    segs = [(hip, neck)]
    for k1, ft in legs:
        kk = (hip[0] + k1[0], hip[1] + k1[1])
        fo = (hip[0] + ft[0], hip[1] + ft[1])
        segs += [(hip, kk), (kk, fo)]
    for el, ha in arms:
        segs += [(sh, el), (el, ha)]
    if glow and g is not None:
        gc = tuple(int(v * 0.55) for v in col)
        for a, b in segs:
            g.line([a, b], gc, lw * 3.2)
        g.ell(head[0], head[1], R * 2.2, fill=gc)
    for a, b in segs:
        p.line([a, b], col, lw)
        p.ell(a[0], a[1], lw / 2, fill=col)
        p.ell(b[0], b[1], lw / 2, fill=col)
    p.ell(head[0], head[1], R, fill=col)
    if hat == "cap":
        p.rect(head[0] - 22 * s, head[1] - 26 * s, head[0] + 22 * s, head[1] - 12 * s, fill=(40, 70, 160), r=4 * s)
        p.rect(head[0] - 4 * s + 6 * s * f, head[1] - 16 * s, head[0] + 30 * s * f if f > 0 else head[0] + 4 * s,
               head[1] - 10 * s, fill=(40, 70, 160)) if f > 0 else None
    if hat == "santa":
        p.poly([(head[0] - 20 * s, head[1] - 12 * s), (head[0] + 20 * s, head[1] - 12 * s),
                (head[0] - 18 * s * f, head[1] - 46 * s)], fill=RED)
        p.ell(head[0] - 18 * s * f, head[1] - 46 * s, 6 * s, fill=WHITE)
    if tie:
        p.poly([(neck[0] - 5 * s, neck[1] + 6 * s), (neck[0] + 5 * s, neck[1] + 6 * s),
                (neck[0] + 2 * s, neck[1] + 40 * s), (neck[0] - 2 * s, neck[1] + 40 * s)], fill=RED)
    return {"head": head, "hand_l": arms[0][1], "hand_r": arms[1][1], "hip": hip, "neck": neck}


# ====================================================================== props
def ground(p, y, col=GREY_D):
    p.line([(50, y), (1030, y)], col, 4)


def mug(p, g, x, y, col, steam_t=None, s=1.0):
    p.rect(x - 11 * s, y - 14 * s, x + 11 * s, y + 12 * s, outline=col, width=4 * s, r=3 * s)
    p.arc([x + 7 * s, y - 8 * s, x + 21 * s, y + 6 * s], 270, 90, col, 4 * s)
    if steam_t is not None:
        for k in range(2):
            pts = [(x - 4 * s + k * 8 * s + 3 * s * math.sin(steam_t * 4 + j + k), y - 20 * s - j * 9 * s) for j in range(4)]
            p.line(pts, mix(BLACK, col, 0.5), 3 * s)


def stall(p, g, x, y, col, label="GLÜHWEIN"):
    p.line([(x - 110, y), (x - 110, y - 210)], col, 6)
    p.line([(x + 110, y), (x + 110, y - 210)], col, 6)
    p.poly([(x - 140, y - 205), (x, y - 270), (x + 140, y - 205)], fill=BLACK)
    p.line([(x - 140, y - 205), (x, y - 270), (x + 140, y - 205), (x - 140, y - 205)], col, 6)
    p.rect(x - 110, y - 95, x + 110, y - 70, outline=col, width=5)
    p.text(x, y - 200, label, F_MONO, 32, col)
    for k in range(7):
        on = (k + int(_T[0] * 4)) % 2 == 0
        bx = x - 120 + k * 40
        c = GOLD if on else GREY_D
        p.ell(bx, y - 212 + 6 * math.sin(k), 5, fill=c)
        if on and g is not None:
            g.ell(bx, y - 212, 14, fill=(90, 70, 20))


def car(p, g, x, y, col, head=False, lights=False, f=1, s=1.0, fill=None):
    """Side-view car: tinted body, glass panes, door line, handle, hubcaps, head/tail lights."""
    def X(v):
        return x + v * s * f
    base = fill if fill is not None else mix(BLACK, col, 0.16)
    body = [(X(-120), y - 28 * s), (X(-120), y - 70 * s), (X(-70), y - 74 * s), (X(-40), y - 118 * s),
            (X(50), y - 118 * s), (X(85), y - 74 * s), (X(122), y - 66 * s), (X(122), y - 28 * s)]
    p.poly(body, fill=base)
    p.line([(X(-116), y - 48 * s), (X(118), y - 48 * s)], mix(BLACK, col, 0.4), 3 * s)
    glass = mix(BLACK, (150, 195, 235), 0.45)
    rear = [(X(-34), y - 108 * s), (X(-6), y - 108 * s), (X(-6), y - 78 * s), (X(-58), y - 78 * s)]
    front = [(X(2), y - 108 * s), (X(44), y - 108 * s), (X(66), y - 78 * s), (X(2), y - 78 * s)]
    for pane in (rear, front):
        p.poly(pane, fill=glass)
        p.line(pane + [pane[0]], mix(BLACK, col, 0.7), 3 * s)
    p.line([(X(-2), y - 106 * s), (X(-2), y - 32 * s)], mix(BLACK, col, 0.5), 3 * s)
    p.rect(min(X(-26), X(-12)), y - 66 * s, max(X(-26), X(-12)), y - 61 * s, fill=mix(BLACK, col, 0.75), r=2 * s)
    p.line(body + [body[0]], col, 6 * s)
    if head:
        p.ell(X(26), y - 92 * s, 13 * s, fill=col)
    for wx in (-70, 72):
        cx_, cy_ = X(wx), y - 26 * s
        p.ell(cx_, cy_, 25 * s, fill=(14, 12, 18), outline=mix(BLACK, col, 0.85), width=5 * s)
        p.ell(cx_, cy_, 11 * s, fill=mix(BLACK, col, 0.6))
        a = x / (25 * s)
        for k in range(3):
            aa = a + k * 2.094
            p.line([(cx_, cy_), (cx_ + 10 * s * math.cos(aa), cy_ + 10 * s * math.sin(aa))], (14, 12, 18), 2 * s)
    p.ell(X(116), y - 62 * s, 8 * s, 7 * s, fill=(255, 240, 190) if lights else mix(BLACK, col, 0.55))
    p.rect(min(X(-122), X(-114)), y - 68 * s, max(X(-122), X(-114)), y - 54 * s, fill=(220, 40, 50), r=2 * s)
    if lights and g is not None:
        g.poly([(X(122), y - 62 * s), (X(340), y - 100 * s), (X(340), y - 10 * s), (X(122), y - 48 * s)], fill=(90, 84, 50))
        g.ell(X(122), y - 56 * s, 22 * s, fill=(200, 190, 120))


def bus(p, g, x, y, col, heads=0, gold_head=None):
    p.rect(x - 210, y - 190, x + 210, y - 30, fill=BLACK, outline=col, width=6, r=22)
    for k in range(4):
        wx = x - 180 + k * 90
        p.rect(wx, y - 165, wx + 70, y - 105, outline=mix(BLACK, col, 0.6), width=4, r=8)
    p.rect(x + 170, y - 165, x + 200, y - 45, outline=mix(BLACK, col, 0.6), width=4, r=6)
    p.text(x + 150, y - 226, "N7", F_MONO, 32, col)
    if gold_head is not None:
        p.ell(x - 145 + 90 * gold_head, y - 128, 15, fill=GOLD)
        if g is not None:
            g.ell(x - 145 + 90 * gold_head, y - 128, 34, fill=(120, 90, 20))
    for wx in (-130, 130):
        p.ell(x + wx, y - 28, 26, fill=BLACK, outline=col, width=6)


def bus_stop(p, x, y, col):
    p.line([(x, y), (x, y - 220)], col, 6)
    p.ell(x, y - 240, 28, outline=col, width=6)
    p.text(x, y - 258, "H", F_HEAD, 30, col)


def police(p, g, x, y, t, s=1.0):
    """Big, detailed German police car facing left: silver body, blue band with POLIZEI, flashing light bar."""
    body_col = (232, 236, 246)
    car(p, g, x, y, body_col, s=s, f=-1, fill=mix(BLACK, body_col, 0.78), lights=True)

    def X(v):
        return x - v * s
    band = [(X(-118), y - 72 * s), (X(120), y - 64 * s), (X(120), y - 44 * s), (X(-118), y - 44 * s)]
    p.poly(band, fill=(28, 78, 205))
    p.text(x - 4 * s, y - 68 * s, "POLIZEI", F_HEAD_B, 19 * s, WHITE)
    # light bar
    p.rect(x - 38 * s, y - 132 * s, x + 38 * s, y - 118 * s, fill=(40, 40, 52), r=4 * s)
    blink = int(t * 8) % 2
    for k, bx in enumerate((-20, 20)):
        on = (k == blink)
        c = (90, 150, 255) if on else (30, 50, 110)
        p.rect(x + bx * s - 16 * s, y - 146 * s, x + bx * s + 16 * s, y - 128 * s, fill=c, r=6 * s)
        if on and g is not None:
            g.ell(x + bx * s, y - 137 * s, 190 * s, fill=(8, 30, 120))
            g.ell(x + bx * s, y - 137 * s, 70 * s, fill=(40, 90, 230))
            g.ell(x + bx * s, y - 137 * s, 24 * s, fill=(150, 190, 255))


def police_arrive(p, g, y, u, t0, x_end=845, s=1.3):
    """Police car drives in from the right and stops at x_end."""
    if u < t0:
        return
    k = ease_out((u - t0) / 0.7)
    police(p, g, lerp(1350, x_end, k), y, u, s=s)


def sign(p, x, y, text, col, h=230, w=None, size=24, fill=BLACK):
    size = size * 1.3          # readable on a phone
    lines = text.split("\n")
    w = w or max(p.tw(l, F_MONO, size) for l in lines) + 36
    hh = size * 1.3 * len(lines) + 26
    p.line([(x, y), (x, y - h + hh)], col, 6)
    p.rect(x - w / 2, y - h, x + w / 2, y - h + hh, fill=fill, outline=col, width=5, r=8)
    for i, l in enumerate(lines):
        p.text(x, y - h + 13 + i * size * 1.3, l, F_MONO, size, col)


def scooter(p, x, y, col, ang=0.0):
    ca, sa = math.cos(ang), math.sin(ang)

    def R(dx, dy):
        return (x + dx * ca - dy * sa, y + dx * sa + dy * ca)
    p.line([R(-60, -16), R(60, -16)], col, 7)
    p.line([R(52, -16), R(40, -150)], col, 7)
    p.line([R(24, -150), R(58, -150)], col, 7)
    for dx in (-52, 52):
        c = R(dx, -12)
        p.ell(c[0], c[1], 13, outline=col, width=5, fill=BLACK)


def bed(p, x, y, col):
    p.rect(x - 150, y - 70, x + 150, y - 40, outline=col, width=6, r=6)
    p.line([(x - 150, y - 40), (x - 150, y)], col, 6)
    p.line([(x + 150, y - 40), (x + 150, y)], col, 6)
    p.line([(x - 150, y - 70), (x - 150, y - 130)], col, 6)
    p.rect(x - 140, y - 100, x - 80, y - 72, outline=mix(BLACK, col, 0.6), width=4, r=10)


def clock(p, x, y, txt, col):
    p.rect(x - 90, y - 44, x + 90, y + 20, fill=BLACK, outline=col, width=5, r=10)
    p.text(x, y - 36, txt, F_MONO, 40, RED if col == GREY else GOLD)


def rocket(p, g, x, y, ang, col, flame=False):
    dx, dy = math.sin(ang), -math.cos(ang)
    tip = (x + dx * 46, y + dy * 46)
    p.line([(x, y), tip], col, 12)
    p.poly([(tip[0] + dx * 18, tip[1] + dy * 18), (tip[0] - dy * 10, tip[1] + dx * 10), (tip[0] + dy * 10, tip[1] - dx * 10)],
           fill=col)
    p.line([(x, y), (x - dx * 60, y - dy * 60)], mix(BLACK, col, 0.5), 3)
    if flame:
        fx, fy = x - dx * 10, y - dy * 10
        p.ell(fx, fy, 12, fill=(255, 170, 40))
        if g is not None:
            g.ell(fx, fy, 40, fill=(160, 90, 10))


def burst(p, g, x, y, u, col, r=170, n=26):
    if u < 0 or u > 2.2:
        return
    q = ease_out(u / 1.1)
    fade = 1 - clamp01((u - 0.5) / 1.7)
    c = mix(BLACK, col, fade)
    for k in range(n):
        a = 2 * math.pi * k / n
        rr = r * q
        px, py = x + math.cos(a) * rr, y + math.sin(a) * rr + 30 * u * u
        p.line([(x + math.cos(a) * rr * 0.75, y + math.sin(a) * rr * 0.75 + 30 * u * u), (px, py)], c, 5)
        p.ell(px, py, 5 * fade + 1, fill=c)
    if g is not None and fade > 0:
        g.ell(x, y, r * q * 1.1, fill=tuple(int(v * 0.35 * fade) for v in col))


def firework(p, g, x, y, a, col, r=200, n=60, seed=0, col2=None, life=2.4):
    """Realistic shell: radial sparks with drag + gravity, glowing streak tails,
    two-tone colours, inner ring, twinkling glitter at the end, flash on burst."""
    if a < 0 or a > life:
        return
    rng = random.Random(seed * 7919 + 17)
    col2 = col2 or WHITE
    if g is not None and a < 0.3:
        k = 1 - a / 0.3
        g.ell(x, y, r * 0.9 * k + 30, fill=tuple(int(v * 0.55 * k) for v in col))
        g.ell(x, y, 60 * k + 10, fill=(int(200 * k), int(200 * k), int(180 * k)))

    def pos(sp, ang, tt):
        d = sp * (1 - math.exp(-3.4 * tt))
        return x + math.cos(ang) * d, y + math.sin(ang) * d + 70 * tt * tt

    fade = clamp01(1 - (a - 0.5) / (life - 0.5))
    shells = [(n, 1.0, col), (n // 2, 0.5, col2)]
    for sn, sr, sc in shells:
        for k in range(sn):
            ang = 2 * math.pi * k / sn + rng.uniform(-0.07, 0.07)
            sp = r * sr * rng.uniform(0.82, 1.06)
            tw = rng.random()
            if a > 1.1 and (int(a * 18 + tw * 7) % 3 == 0):
                continue
            hx, hy = pos(sp, ang, a)
            tx, ty = pos(sp, ang, max(0.0, a - 0.2))
            p.line([(tx, ty), (hx, hy)], mix(BLACK, sc, 0.55 * fade), 4)
            head = mix(sc, WHITE, 0.45 if a < 0.6 else 0.1)
            p.ell(hx, hy, 3.2 + 2.2 * fade, fill=mix(BLACK, head, fade))
            if g is not None and k % 2 == 0:
                g.ell(hx, hy, 14, fill=tuple(int(v * 0.45 * fade) for v in sc))
    # glitter after the main burst
    if a > 0.9:
        for k in range(22):
            gx = x + rng.uniform(-r, r) * 0.9
            gy = y + rng.uniform(-r * 0.6, r * 0.8) + 50 * (a - 0.9)
            if (int(a * 24) + k) % 4 == 0:
                p.ell(gx, gy, 2.6, fill=mix(BLACK, GOLD_L, fade))


def rocket_rise(p, g, x, y0, y1, a, dur, col=GOLD_L):
    """Rocket climbing from y0 to y1 during 0..dur with a spark trail."""
    if a < 0 or a > dur:
        return
    k = a / dur
    yy = y0 + (y1 - y0) * (1 - (1 - k) ** 2)
    sway = 6 * math.sin(a * 14)
    p.line([(x + sway, yy), (x + sway, yy + 26)], col, 6)
    for j in range(10):
        ty = yy + 30 + j * 16
        if ty > y0:
            break
        jitter = 8 * math.sin(a * 40 + j * 2.1)
        c = mix(BLACK, (255, 190, 90), 1 - j / 10)
        p.ell(x + sway + jitter, ty, 3.5 - j * 0.25, fill=c)
    if g is not None:
        g.ell(x + sway, yy + 20, 34, fill=(150, 100, 30))


def box(p, x, y, label, col, w=150, h=110, sub=None):
    ls, ss = 30, 25            # readable on a phone
    w = max(w, p.tw(label, F_MONO, ls) + 30 if label else 0, p.tw(sub, F_MONO, ss) + 30 if sub else 0)
    if sub:
        h = max(h, 96)
    p.rect(x - w / 2, y - h, x + w / 2, y, fill=BLACK, outline=col, width=5, r=6)
    p.text(x, y - h + 14, label, F_MONO, ls, col)
    if sub:
        p.text(x, y - h + 54, sub, F_MONO, ss, mix(BLACK, col, 0.8))


def envelope(p, g, x, y, label, col, s=1.0):
    hw = max(80 * s, p.tw(label, F_MONO, 22 * s) / 2 + 16 * s)
    p.rect(x - hw, y - 50 * s, x + hw, y + 50 * s, fill=(245, 242, 235), r=6 * s)
    p.line([(x - hw, y - 50 * s), (x, y + 4 * s), (x + hw, y - 50 * s)], (180, 176, 168), 4 * s)
    p.text(x, y + 14 * s, label, F_MONO, 22 * s, col)


def phone(p, g, x, y, col, rec=False, t=0.0):
    p.rect(x - 22, y - 38, x + 22, y + 38, fill=BLACK, outline=col, width=5, r=8)
    if rec and int(t * 3) % 2 == 0:
        p.ell(x, y - 22, 6, fill=RED)
        if g is not None:
            g.ell(x, y - 22, 20, fill=(120, 20, 20))


def x_mark(p, x, y, r, a):
    q = ease_out(a / 0.2)
    if q <= 0:
        return
    p.line([(x - r * q, y - r * q), (x + r * q, y + r * q)], RED, 14)
    p.line([(x + r * q, y - r * q), (x - r * q, y + r * q)], RED, 14)


def check(p, g, x, y, r, a):
    q = ease_out(a / 0.25)
    if q <= 0:
        return
    pts = [(x - r, y), (x - r * 0.3, y + r * 0.7), (x + r, y - r * 0.8)]
    p.line(pts[:2] if q < 0.4 else pts, GOLD, 14)
    if g is not None:
        g.ell(x, y, r * 2, fill=(110, 80, 15))


def bubble(p, x, y, txt, col, a, size=38):
    if a <= 0:
        return
    q = ease_back(a / 0.3)
    size = size * 1.4
    w = p.tw(txt, F_HAND, size) + 44
    x = min(max(x, 70 + w / 2), 1010 - w / 2)
    p.rect(x - w / 2 * q, y - 40 * q, x + w / 2 * q, y + 36 * q, fill=BLACK, outline=col, width=4, r=28 * q)
    if q > 0.5:
        p.text(x, y - 31, txt, F_HAND, size, col)


_T = [0.0]


def lerp(a, b, t):
    return a + (b - a) * clamp01(t)


def walk_x(u, t0, t1, x0, x1):
    """x position + walking phase for a walk from x0 to x1 between t0..t1."""
    k = clamp01((u - t0) / (t1 - t0))
    x = x0 + (x1 - x0) * k
    walking = t0 <= u <= t1
    return x, walking, (u - t0) * 9


def fig_walk(p, g, y, u, t0, t1, x0, x1, col, glow, base=None, **kw):
    xx, w, ph = walk_x(u, t0, t1, x0, x1)
    f = 1 if x1 >= x0 else -1
    pose = pose_walk(ph) if w else (base or pose_stand())
    return stick(p, g, xx, y, pose, col, glow, f=f, **kw), xx


# ====================================================================== vignettes
# signature: fn(p, g, y, u, col, gold)  – y = ground line, u = local time (0..VIG)
def v_heimweg(p, g, y, u, col, gold):
    stall(p, g, 210, y, ENV)
    n = min(4, int(max(0.0, u - 0.4) / 0.6) + 1) if u > 0.4 else 0
    if u < 2.9:
        j = stick(p, g, 330, y, pose_drink(((u - 0.4) % 0.6) / 0.6) if u > 0.4 else pose_stand(), col, gold, f=-1)
        mug(p, g, j["hand_r"][0] - 6, j["hand_r"][1] - 10, col, steam_t=u)
    p.text(330, y - 300, f"{n}× Glühwein" if n else "", F_HAND, 50, col)
    if not gold:
        cx = 480
        driving = clamp01((u - 3.9) / 1.4)
        carx = cx + 70 * ease_io(driving)
        if u < 3.7:
            fig_walk(p, g, y, u, 2.9, 3.7, 330, cx - 40, col, gold)
        car(p, g, carx, y, col, head=u >= 3.7, lights=u >= 3.8)
        police_arrive(p, g, y, u, 4.2)
        if u > 5.2:
            p.text(carx + 10, y - 200, "0,6 ‰", F_MONO, 40, RED)
    else:
        bus_stop(p, 640, y, ENV)
        if u < 4.5:
            fig_walk(p, g, y, u, 2.9, 3.8, 330, 600, col, gold)
        bx = 1300 - 520 * ease_out((u - 3.6) / 1.0) - 600 * ease_io((u - 4.6) / 1.6)
        if u > 3.6:
            bus(p, g, bx, y, ENV, gold_head=1.2 if u >= 4.5 else None)


def v_scooter(p, g, y, u, col, gold):
    stall(p, g, 130, y, ENV, "MARKT")
    scooter_x = 420
    if not gold:
        if u < 1.4:
            fig_walk(p, g, y, u, 0.3, 1.4, 240, scooter_x, col, gold)
            scooter(p, scooter_x, y, ENV)
        else:
            k = ease_io((u - 1.6) / 3.6)
            x = scooter_x + 200 * k
            wob = 0.12 * math.sin(u * 7) if u < 5.2 else 0
            yy = y + 40 * math.sin(u * 7) * 0
            scooter(p, x, y, col, wob)
            pose = pose_stand()
            pose.update(sr=2.2, er=-0.4, sl=1.9, el=-0.3, lean=0.1 + wob * 2)
            stick(p, g, x - 10, y - 24, pose, col, gold, s=0.95)
            p.text(x, y - 330, "1,2 ‰", F_MONO, 44, RED if u > 3 else col)
        police_arrive(p, g, y, u, 3.8)
    else:
        scooter(p, scooter_x, y, ENV)
        if u > 1.3 and u < 2.3:
            bubble(p, scooter_x + 20, y - 300, "Nö.", col, u - 1.3)
        if u < 1.4:
            fig_walk(p, g, y, u, 0.3, 1.4, 240, scooter_x - 60, col, gold)
        elif u < 2.2:
            pose = pose_stand()
            pose.update(tilt=0.25 * math.sin(u * 14))
            stick(p, g, scooter_x - 60, y, pose, col, gold)
        else:
            fig_walk(p, g, y, u, 2.2, 6.0, scooter_x - 60, 900, col, gold)


def v_parken(p, g, y, u, col, gold):
    if not gold:
        sign(p, 820, y, "FEUERWEHR-\nZUFAHRT", RED, h=250, size=22)
        carx = lerp(-150, 700, ease_out((u - 0.3) / 1.6))
        tow = u > 3.9
        if tow:
            tk = ease_io((u - 3.9) / 1.0)
            tx = lerp(1300, 920, tk) - 700 * ease_io((u - 5.0) / 1.2)
            carx = 700 if u < 5.0 else tx - 260
            # tow truck
            p.rect(tx - 40, y - 150, tx + 120, y - 30, fill=BLACK, outline=ENV, width=6, r=12)
            p.rect(tx - 140, y - 70, tx - 40, y - 40, outline=ENV, width=6)
            p.line([(tx - 40, y - 150), (tx - 150, y - 90)], ENV, 6)
            p.text(tx + 40, y - 128, "ABSCHLEPP", F_MONO, 24, GOLD_L)
            for wx in (-100, 70):
                p.ell(tx + wx, y - 28, 24, fill=BLACK, outline=ENV, width=6)
            if g is not None:
                g.ell(tx + 40, y - 160, 40, fill=(140, 100, 10) if int(u * 6) % 2 else (40, 30, 0))
        car(p, g, carx, y, col, head=u < 2.1, lights=u < 2.1)
        if 2.1 <= u < 3.5:
            fig_walk(p, g, y, u, 2.1, 3.5, 700, 150, col, gold)
        if u > 1.9:
            p.text(700, y - 330, "„Nur kurz!“", F_HAND, 52, col)
    else:
        sign(p, 300, y, "P+R", GOLD, h=250, size=30)
        carx = lerp(-150, 330, ease_out((u - 0.3) / 1.6))
        car(p, g, carx, y, col, head=u < 2.1, lights=u < 2.1)
        if 2.1 <= u < 3.6:
            fig_walk(p, g, y, u, 2.1, 3.6, 330, 640, col, gold)
        if u > 3.4:
            bx = 1300 - 600 * ease_out((u - 3.4) / 1.0) - 800 * ease_io((u - 4.6) / 1.4)
            bus(p, g, bx, y, ENV, gold_head=1.0 if u > 4.4 else None)


def v_morgen(p, g, y, u, col, gold):
    bed(p, 230, y, ENV)
    clock(p, 230, y - 190, "07:00", col)
    if u < 1.0:
        # lying in bed
        p.ell(115, y - 92, 19, fill=col)
        p.line([(140, y - 82), (330, y - 82)], col, 11)
        if gold and g is not None:
            g.ell(115, y - 92, 40, fill=(110, 80, 15))
    elif u < 1.6:
        stick(p, g, 400, y, blend_pose(pose_sad(), pose_stand(), (u - 1.0) / 0.6), col, gold)
    if not gold:
        if 1.6 <= u < 2.6:
            fig_walk(p, g, y, u, 1.6, 2.6, 400, 470, col, gold)
        drive = ease_io((u - 2.8) / 2.0)
        carx = 520 + 40 * drive
        car(p, g, carx, y, col, head=u >= 2.6, lights=u >= 2.7)
        police_arrive(p, g, y, u, 3.8)
        if u > 4.6:
            p.text(carx, y - 200, "noch 0,5 ‰", F_MONO, 42, RED)
        bubble(p, 400, y - 340, "„Hab ja geschlafen.“", col, u - 1.1, 36)
    else:
        car(p, g, 700, y, ENV)
        if 1.6 <= u < 2.6:
            j = stick(p, g, 400, y, pose_drink((u - 1.6) / 1.0), col, gold)
            mug(p, g, j["hand_r"][0] - 6, j["hand_r"][1] - 10, col, steam_t=u)
        elif u >= 2.6:
            fig_walk(p, g, y, u, 3.6, 6.0, 400, 950, col, gold)
            if u < 3.6:
                stick(p, g, 400, y, pose_point(1.4), col, gold)
        bubble(p, 430, y - 340, "„Abbau: ~0,1 ‰ pro Stunde.“", col, u - 1.8, 34)
        if u > 3.2:
            p.text(700, y - 175, "bleibt stehen", F_HAND, 46, col)


def v_fruehstart(p, g, y, u, col, gold):
    if not gold:
        clock(p, 200, y - 300, "28.12.", col)
        if u < 1.2:
            fig_walk(p, g, y, u, 0.2, 1.2, 120, 420, col, gold)
        elif u < 2.4:
            pose = pose_stand()
            pose.update(lean=0.7, hl=0.6, kl=-1.3, hr=-0.2, kr=-0.4, sr=1.2, er=0.4)
            stick(p, g, 420, y, pose, col, gold)
            p.rect(500, y - 30, 520, y, fill=RED)
            if int(u * 10) % 2:
                p.ell(510, y - 36, 6, fill=GOLD)
        else:
            stick(p, g, 380, y, pose_cheer(u) if u < 4.0 else pose_sad(), col, gold)
        if 2.4 <= u < 2.9:
            firework(p, g, 510, y - 30, (u - 2.4) * 1.4, (255, 230, 200), r=80, n=26, seed=3, life=1.2)
        if u > 3.6:
            ey = lerp(y - 500, y - 160, ease_out((u - 3.6) / 0.6))
            envelope(p, g, 640, ey, "BUSSGELD-\nBESCHEID".replace("\n", ""), RED)
    else:
        days = ["28.12.", "29.12.", "30.12.", "31.12."]
        d = days[min(3, int(max(0, u - 0.3) / 0.7))]
        clock(p, 200, y - 300, d, col)
        if u < 3.0:
            pose = pose_stand()
            pose.update(sl=0.6, el=1.8, sr=-0.6, er=-1.8)
            stick(p, g, 420, y, pose, col, gold)
            bubble(p, 420, y - 330, "Warten …", col, u - 0.3, 36)
        else:
            stick(p, g, 420, y, pose_cheer(u), col, gold)
            rocket_rise(p, g, 620, y - 40, y - 400, u - 3.2, 0.8)
            firework(p, g, 620, y - 400, u - 4.0, GOLD, r=190, n=60, seed=11, col2=(255, 120, 60))
            rocket_rise(p, g, 820, y - 40, y - 330, u - 3.9, 0.7)
            firework(p, g, 820, y - 330, u - 4.6, GOLD_L, r=140, n=48, seed=12, col2=WHITE)


def ease_in(x):
    x = clamp01(x)
    return x * x


def v_polen(p, g, y, u, col, gold):
    if not gold:
        sign(p, 560, y, "PL | DE", ENV, h=260, size=26)
        if u < 4.2:
            mj, xx = fig_walk(p, g, y, u, 0.3, 4.2, 120, 700, col, gold,
                              base=None)
        else:
            mj = stick(p, g, 700, y, pose_sad(), col, gold)
            xx = 700
        bx = xx + 70 if u < 4.2 else 760
        box(p, bx, y - 90, "XXL BOMBE", col, w=170, h=100, sub="ohne CE")
        if u > 3.6:
            stick(p, g, 930, y, pose_point(1.45), (120, 140, 200), False, f=-1, hat="cap")
            bubble(p, 930, y - 330, "Zoll!", (150, 170, 230), u - 3.6)
        x_mark(p, 760, y - 140, 70, u - 4.6)
    else:
        sign(p, 300, y, "FACHHANDEL", ENV, h=260, size=24)
        if u < 4.2:
            mj, xx = fig_walk(p, g, y, u, 0.6, 4.2, 300, 760, col, gold)
        else:
            stick(p, g, 760, y, pose_cheer(u), col, gold)
            xx = 760
        bx = xx + 70 if u < 4.2 else 880
        box(p, bx, y - 90, "F2 · CE", col, w=150, h=100, sub="0589-F2-…")
        check(p, g, 860, y - 200, 50, u - 4.4)


def v_rakete(p, g, y, u, col, gold):
    friend_x = 860
    if not gold:
        fr_pose = pose_stand() if u < 3.1 else blend_pose(pose_stand(), pose_sad(), (u - 3.1) / 0.3)
        if u >= 3.1:
            fr_pose.update(lean=-1.2 * ease_out((u - 3.1) / 0.4), tilt=0)
        stick(p, g, friend_x, y, fr_pose, ENV, f=-1)
        j = stick(p, g, 300, y, pose_point(1.5) if u > 0.8 else pose_cheer(u), col, gold)
        if u < 2.4:
            rocket(p, g, j["hand_r"][0] + 20, j["hand_r"][1], math.pi / 2, col, flame=u > 1.8)
            bubble(p, 300, y - 330, "„Haha, pass auf!“", col, u - 0.8, 36)
        elif u < 3.1:
            k = (u - 2.4) / 0.7
            rocket(p, g, lerp(j["hand_r"][0] + 20, friend_x - 30, k), j["hand_r"][1] + 10 * math.sin(k * 9), math.pi / 2,
                   col, flame=True)
        else:
            firework(p, g, friend_x - 20, y - 170, (u - 3.1) * 1.2, (255, 160, 90), r=90, n=30, seed=5, life=1.4)
        if u > 4.2:
            # ambulance light
            blink = int(u * 7) % 2
            p.rect(930, y - 60, 990, y - 30, fill=RED if blink else (80, 20, 20), r=6)
            if blink and g is not None:
                g.ell(960, y - 45, 120, fill=(150, 20, 20))
    else:
        stick(p, g, friend_x, y, pose_cheer(u) if u > 3.6 else pose_stand(), ENV, f=-1)
        # bottle with rocket
        p.rect(560, y - 70, 600, y, outline=ENV, width=5, r=8)
        j = stick(p, g, 420, y, pose_point(1.1) if u < 2.6 else pose_cheer(u), col, gold)
        if u < 2.6:
            rocket(p, g, 580, y - 110, 0.0, col, flame=u > 2.2)
        rocket_rise(p, g, 580, y - 110, y - 520, u - 2.6, 0.9)
        firework(p, g, 580, y - 520, u - 3.5, GOLD, r=200, n=64, seed=21, col2=(255, 110, 150))
        rocket_rise(p, g, 380, y - 60, y - 450, u - 3.2, 0.8)
        firework(p, g, 380, y - 450, u - 4.0, GOLD_L, r=150, n=50, seed=22, col2=(120, 200, 255))


def v_kinder(p, g, y, u, col, gold):
    kid_x = 640
    j = stick(p, g, 380, y, pose_point(1.2) if 1.0 < u < 2.6 else pose_stand(), col, gold)
    kj = stick(p, g, kid_x, y, pose_point(-1.0) if u > 2.2 else pose_stand(), ENV if not gold else GOLD_L, s=0.62, f=-1)
    if not gold:
        hx, hy = lerp(j["hand_r"][0], kj["hand_r"][0], (u - 1.6) / 0.6), lerp(j["hand_r"][1], kj["hand_r"][1], (u - 1.6) / 0.6)
        box(p, hx, hy + 10, "F2", RED, w=60, h=50)
        bubble(p, 380, y - 330, "„Hier, Kleiner!“", col, u - 0.8, 36)
        if u > 3.2:
            if int(u * 10) % 2:
                p.ell(hx, hy - 50, 8, fill=GOLD)
            bubble(p, kid_x, y - 260, "?!", ENV, u - 3.2, 40)
        if u > 4.0:
            stick(p, g, 930, y, pose_point(1.45), (120, 140, 200), False, f=-1, hat="cap")
        x_mark(p, kid_x, y - 120, 60, u - 4.6)
    else:
        hx, hy = lerp(j["hand_r"][0], kj["hand_r"][0], (u - 1.6) / 0.6), lerp(j["hand_r"][1], kj["hand_r"][1], (u - 1.6) / 0.6)
        p.line([(hx, hy), (hx, hy - 70)], GOLD_L, 5)
        if u > 2.6:
            for k in range(10):
                a = u * 6 + k * 0.63
                rr = 18 + 10 * math.sin(u * 20 + k)
                p.ell(hx + math.cos(a) * rr, hy - 70 + math.sin(a) * rr, 3, fill=GOLD_L)
            if g is not None:
                g.ell(hx, hy - 70, 70, fill=(140, 110, 30))
        bubble(p, 380, y - 330, "„Wunderkerze für dich!“", col, u - 0.8, 36)
        check(p, g, kid_x + 120, y - 200, 46, u - 4.4)


def v_umtausch(p, g, y, u, col, gold):
    if not gold:
        p.rect(560, y - 120, 820, y, fill=BLACK, outline=ENV, width=6, r=8)
        p.text(690, y - 100, "KASSE", F_MONO, 34, ENV)
        stick(p, g, 900, y, pose_stand() if u < 2.6 else blend_pose(pose_stand(), {**pose_stand(), "tilt": 0.4},
                                                                        abs(math.sin(u * 6))), ENV, f=-1, tie=True)
        if u < 1.6:
            fig_walk(p, g, y, u, 0.3, 1.6, 120, 470, col, gold)
            box(p, lerp(170, 520, (u - 0.3) / 1.3), y - 160, "PULLI", col, w=100, h=70)
        else:
            stick(p, g, 470, y, pose_point(1.3) if u < 4.5 else pose_sad(), col, gold)
            box(p, 600, y - 120, "PULLI", col, w=100, h=70)
        bubble(p, 470, y - 330, "„Gefällt nicht. Umtauschen!“", col, u - 1.8, 34)
        bubble(p, 840, y - 300, "Muss ich nicht.", ENV, u - 3.2, 34)
    else:
        # laptop online order + parcel back
        p.rect(560, y - 90, 760, y - 20, outline=ENV, width=5, r=6)
        p.line([(540, y - 14), (780, y - 14)], ENV, 6)
        p.text(660, y - 80, "ONLINE", F_MONO, 30, ENV)
        stick(p, g, 420, y, pose_point(1.2) if u < 2.8 else pose_cheer(u), col, gold)
        if u > 2.4:
            px = lerp(660, 880, ease_io((u - 2.6) / 1.4))
            box(p, px, y - 20, "RETOURE", col, w=130, h=80)
        bubble(p, 420, y - 330, "„Gefällt nicht. Widerruf!“", col, u - 1.0, 34)
        check(p, g, 860, y - 240, 46, u - 4.4)


def v_paket(p, g, y, u, col, gold):
    # door
    p.rect(120, y - 250, 260, y, outline=ENV, width=6, r=4)
    p.ell(240, y - 120, 6, fill=ENV)
    p.text(190, y - 300, "„Zugestellt“?", F_HAND, 46, ENV)
    if not gold:
        if u < 1.4:
            fig_walk(p, g, y, u, 0.3, 1.4, 190, 380, col, gold)
        else:
            stick(p, g, 380, y, pose_sad() if u > 2.4 else pose_stand(), col, gold)
        bubble(p, 420, y - 330, "„Kein Paket. Pech gehabt.“", col, u - 1.6, 34)
        if u > 3.4:
            p.text(700, y - 140, "80 €", F_HEAD, 60, mix(BLACK, RED, clamp01((u - 3.4) / 0.4)))
            p.line([(640, y - 100), (900, y - 130)], RED, 8) if u > 4.0 else None
    else:
        if u < 1.4:
            fig_walk(p, g, y, u, 0.3, 1.4, 190, 380, col, gold)
            j = None
        else:
            j = stick(p, g, 380, y, pose_point(0.9) if u < 3.6 else pose_cheer(u), col, gold)
            if u < 3.6:
                phone(p, g, j["hand_r"][0] + 10, j["hand_r"][1] - 30, col)
        bubble(p, 420, y - 330, "„Händler, schick neu!“", col, u - 1.6, 34)
        if u > 3.2:
            vx = lerp(1300, 760, ease_out((u - 3.2) / 0.9))
            p.rect(vx - 130, y - 150, vx + 130, y - 30, fill=BLACK, outline=ENV, width=6, r=14)
            for wx in (-80, 80):
                p.ell(vx + wx, y - 28, 24, fill=BLACK, outline=ENV, width=6)
        if u > 4.2:
            box(p, lerp(700, 520, (u - 4.2) / 0.6), y, "NEU", col, w=120, h=90)


def v_gutschein(p, g, y, u, col, gold):
    def voucher(x, yy, c, ang=0.0):
        im = Image.new("RGBA", (300 * S, 150 * S), (0, 0, 0, 0))
        vp = Pen(im)
        vp.rect(4, 4, 296, 146, fill=BLACK, outline=c, width=5, r=12)
        vp.text(150, 14, "GUTSCHEIN", F_MONO, 30, c)
        vp.text(150, 56, "50 €", F_HEAD, 44, c)
        vp.text(150, 108, "gekauft 2024", F_MONO, 22, mix(BLACK, c, 0.8))
        im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
        p.img.alpha_composite(im, (int(x * S - im.width / 2), int(yy * S - im.height / 2)))
    if not gold:
        # bin
        p.poly([(760, y - 130), (880, y - 130), (865, y), (775, y)], fill=BLACK)
        p.line([(760, y - 130), (880, y - 130), (865, y), (775, y), (760, y - 130)], ENV, 6)
        j = stick(p, g, 420, y, pose_point(1.3) if u < 3.0 else pose_stand(), col, gold)
        bubble(p, 420, y - 330, "„Bestimmt abgelaufen.“", col, u - 0.8, 34)
        if u < 2.8:
            voucher(j["hand_r"][0] + 60, j["hand_r"][1] - 20, col)
        elif u < 3.6:
            k = (u - 2.8) / 0.8
            voucher(lerp(560, 820, k), lerp(y - 230, y - 60, ease_in(k)) - 120 * math.sin(k * math.pi), col, k * 200)
    else:
        p.rect(660, y - 120, 940, y, fill=BLACK, outline=ENV, width=6, r=8)
        p.text(800, y - 100, "LADEN", F_MONO, 34, ENV)
        if u < 2.6:
            fig_walk(p, g, y, u, 0.6, 2.6, 200, 600, col, gold)
            voucher(lerp(260, 660, (u - 0.6) / 2.0), y - 300, col)
        else:
            stick(p, g, 600, y, pose_cheer(u) if u > 3.8 else pose_point(1.3), col, gold)
            if u < 3.8:
                voucher(720, y - 230, col)
            else:
                box(p, 760, y - 150, "GESCHENK", col, w=150, h=90)
        bubble(p, 420, y - 330, "„Gilt noch!“", col, u - 2.8, 36)


def v_feier(p, g, y, u, col, gold):
    # disco ball
    p.line([(650, y - 380), (650, y - 340)], ENV, 4)
    p.ell(650, y - 318, 24, fill=(120, 120, 130))
    for k in range(6):
        a = u * 1.5 + k
        if g is not None:
            g.ell(540 + 380 * math.cos(a), y - 200 + 120 * math.sin(a * 1.3), 40,
                  fill=[(90, 20, 90), (20, 60, 110), (110, 80, 20)][k % 3])
    chef = pose_cheer(u * 0.8)
    chef["lean"] = 0.3 * math.sin(u * 4)
    stick(p, g, 800, y, chef, ENV, f=-1, tie=True)
    p.text(800, y - 330, "Chef", F_HAND, 48, ENV)
    if not gold:
        j = stick(p, g, 380, y, pose_point(1.6), col, gold)
        phone(p, g, j["hand_r"][0] + 10, j["hand_r"][1] - 20, col, rec=True, t=u)
        if u > 2.6:
            k = ease_out((u - 2.6) / 0.6)
            p.text(380, y - 300 - 30 * k, "POSTEN ↑", F_MONO, 38, mix(BLACK, RED, k))
        if u > 3.8:
            ey = lerp(y - 520, y - 200, ease_out((u - 3.8) / 0.6))
            envelope(p, g, 200, ey, "ABMAHNUNG", RED)
    else:
        dance = pose_cheer(u)
        stick(p, g, 380, y, dance, col, gold)
        p.text(380, y - 340, "Handy bleibt in der Tasche", F_HAND, 44, col)


VIDEOS = {
    1: {
        "out": "die-1-prozent-1-weihnachtsmarkt.mp4",
        "hook": ("Gleicher Weihnachtsmarkt.", "Nur 1 % macht's richtig."),
        "part": "TEIL 1/3 · WEIHNACHTSMARKT",
        "next": "Teil 2: Silvester → Folgen",
        "end_cta": "Markier den, der noch fährt.",
        "vigs": [
            ("DER HEIMWEG", v_heimweg, "„4 Glühwein? Ich fahr noch.“", "„4 Glühwein? Nachtbus.“",
             ["0,6 ‰ = 500 €", "2 PUNKTE", "1 MONAT FAHRVERBOT"], "Führerschein bleibt."),
            ("DER E-SCOOTER", v_scooter, "„Ist ja kein Auto.“", "„Ich lauf.“",
             ["1,2 ‰ = STRAFTAT", "FÜHRERSCHEIN WEG", "(auch fürs Auto)"], "Zu Fuß. Alles bleibt."),
            ("DAS PARKEN", v_parken, "„Nur kurz in die Feuerwehrzufahrt.“", "„Park & Ride.“",
             ["ABGESCHLEPPT", "Bußgeld + Abschleppen", "oft 250 € +"], "Auto noch da. 0 €."),
            ("DER MORGEN DANACH", v_morgen, "„Hab ja geschlafen.“", "„Auto bleibt heute stehen.“",
             ["RESTALKOHOL", "0,5 ‰ = 500 €", "+ FAHRVERBOT"], "Kein Risiko."),
        ],
        "facts": "§ 24a StVG · § 316 StGB · Werte für Ersttäter",
    },
    2: {
        "out": "die-1-prozent-2-silvester.mp4",
        "hook": ("Gleiches Silvester.", "Nur 1 % macht's richtig."),
        "part": "TEIL 2/3 · SILVESTER",
        "next": "Teil 3: Geschenke → Folgen",
        "end_cta": "Markier den Böller-Kevin.",
        "vigs": [
            ("DER FRÜHSTART", v_fruehstart, "„28.12.? Egal, Böller!“", "„Erst am 31.12.“",
             ["VOR SILVESTER GEZÜNDET", "BUSSGELD", "BIS 10.000 €"], "31.12. & 1.1.: legal."),
            ("DIE POLEN-BÖLLER", v_polen, "„Ohne Zulassung, aber billig.“", "„Mit CE-Zeichen.“",
             ["OHNE ZULASSUNG", "STRAFTAT", "BIS 3 JAHRE HAFT"], "CE + Registriernummer = legal."),
            ("DIE RAKETE", v_rakete, "„Auf den Kumpel, haha.“", "„Ab in den Himmel.“",
             ["GEF. KÖRPERVERLETZUNG", "§ 224 StGB", "6 MONATE – 10 JAHRE"], "Schönes Feuerwerk. Keine Anzeige."),
            ("DIE KINDER", v_kinder, "„Hier, ein Böller für dich.“", "„Hier, eine Wunderkerze.“",
             ["F2-BÖLLER", "ERST AB 18", "BUSSGELD DROHT"], "Wunderkerze (F1): ab 12 ok."),
        ],
        "facts": "1. SprengV · § 40 SprengG · § 224 StGB · lokale Verbote möglich",
    },
    3: {
        "out": "die-1-prozent-3-geschenke.mp4",
        "hook": ("Gleiche Geschenke.", "Nur 1 % holt sein Geld."),
        "part": "TEIL 3/3 · GESCHENKE",
        "next": "Ganze Serie auf meinem Profil",
        "end_cta": "Schick das deinem Chef. Oder lieber nicht.",
        "vigs": [
            ("DER UMTAUSCH", v_umtausch, "„Laden MUSS umtauschen.“", "„Online: Widerruf.“",
             ["OHNE MANGEL", "KEIN ANSPRUCH", "NUR KULANZ"], "14 Tage Widerrufsrecht."),
            ("DAS PAKET", v_paket, "„Weg ist weg.“", "„Händler, schick neu.“",
             ["EINFACH AUFGEGEBEN", "80 € VERSCHENKT"], "Risiko trägt der Händler (§ 475 BGB)."),
            ("DER GUTSCHEIN", v_gutschein, "„Von 2024? Abgelaufen.“", "„Gilt noch.“",
             ["50 € IM MÜLL"], "Meist 3 Jahre gültig (§ 195 BGB)."),
            ("DIE WEIHNACHTSFEIER", v_feier, "„Chef betrunken? Posten!“", "„Feiern, nicht filmen.“",
             ["OHNE ERLAUBNIS GEPOSTET", "§ 22 KUG", "ABMAHNUNG DROHT"], "Job bleibt. Ruf auch."),
        ],
        "facts": "§ 312g · § 475 · § 195 BGB · § 22 KUG",
    },
}
CFG = VIDEOS[VID]
DUR = HOOK + VIG * len(CFG["vigs"]) + END


# ====================================================================== overlays
@lru_cache(maxsize=None)
def stamp_img(lines, size):
    f = font(F_HEAD, size * S)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    lh = int(size * S * 1.22)
    w = max(tmp.textbbox((0, 0), s, font=f)[2] for s in lines) + 70 * S
    h = lh * len(lines) + 46 * S
    im = Image.new("RGBA", (w + 20 * S, h + 20 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10 * S, 10 * S, w + 10 * S, h + 10 * S], 18 * S, fill=(12, 6, 8, 235),
                        outline=RED + (255,), width=8 * S)
    for i, s in enumerate(lines):
        d.text(((w + 20 * S) / 2, 30 * S + i * lh), s, font=f, fill=(RED if i == 0 else WHITE) + (255,), anchor="mt")
    return im


def slam(canvas, im, cx, cy, ang, a):
    if a <= 0:
        return
    sc = 1 + 0.8 * (1 - ease_out(a / 0.16))
    im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BICUBIC)
    if a < 0.16:
        im.putalpha(im.getchannel("A").point(lambda v: int(v * clamp01(a / 0.16))))
    canvas.alpha_composite(im, (int(cx * S - im.width / 2), int(cy * S - im.height / 2)))


RNG = random.Random(3)
DUST = [(RNG.uniform(0, W), RNG.uniform(0, H), RNG.uniform(8, 26), RNG.uniform(1, 2.6), RNG.uniform(0, 6))
        for _ in range(70)]


def draw_dust(p, t, gold_mode=False):
    for x, y0, v, r, ph in DUST:
        y = (y0 - v * t) % H
        a = 0.35 + 0.35 * math.sin(t * 2 + ph)
        p.ell(x + 10 * math.sin(t + ph), y, r, fill=mix(BLACK, GOLD if (gold_mode and y > 960) else (150, 150, 170), a))


def label_pill(p, g, y, text, gold):
    """Big, high-contrast panel label: grey outline pill (DIE MEISTEN) or glowing gold pill (DIE 1 %.)."""
    if gold:
        size, font_ = 44, F_HEAD
        tw = p.tw(text, font_, size)
        x0, x1 = W / 2 - tw / 2 - 40, W / 2 + tw / 2 + 40
        if g is not None:
            g.rect(x0 - 8, y - 8, x1 + 8, y + 78, fill=(150, 105, 20))
        p.rect(x0, y, x1, y + 70, fill=GOLD, r=35)
        p.text(W / 2, y + 11, text, font_, size, (26, 14, 40))
    else:
        size, font_ = 36, F_HEAD_B
        tw = p.tw(text, font_, size)
        x0, x1 = W / 2 - tw / 2 - 34, W / 2 + tw / 2 + 34
        p.rect(x0, y, x1, y + 62, fill=(44, 34, 62), outline=(200, 200, 212), width=4, r=31)
        p.text(W / 2, y + 11, text, font_, size, (232, 232, 240))


def draw_vig(c, p, g, t, i):
    title, fn, cap_a, cap_b, res_a, res_b = CFG["vigs"][i]
    u = t - (HOOK + i * VIG)
    _T[0] = t
    # header
    k = ease_out(u / 0.4)
    p.text(W / 2, 196, title, F_HEAD, 58, mix(BLACK, WHITE, k))
    # labels
    label_pill(p, g, 312, "DIE MEISTEN", gold=False)
    label_pill(p, g, 930, "DIE 1 %.", gold=True)
    ground(p, GA)
    ground(p, GB, (110, 90, 40))
    if g is not None:
        g.line([(50, GB), (1030, GB)], (90, 70, 20), 10)
    # panels (clip vertically by drawing into each panel layer)
    for y, gold in ((GA, False), (GB, True)):
        col = GOLD if gold else GREY
        pz = p.zoomed(PZ, 540 * (1 - PZ), y * (1 - PZ))
        gz = g.zoomed(PZ, 540 * (1 - PZ), y * (1 - PZ))
        fn(pz, gz, y, u, col, gold)
    # captions
    ca = ease_out((u - 0.3) / 0.4)
    p.text(W / 2, GA + 18, cap_a, F_BODY, 48, mix(BLACK, (200, 200, 210), ca))
    p.text(W / 2, GB + 18, cap_b, F_BLACK, 50, mix(BLACK, GOLD, ca))
    # consequences
    if u >= ACT:
        # red wash on top panel
        if g is not None:
            g.rect(0, PANEL_A[0] + 40, W, GA, fill=(int(60 * (1 - clamp01((u - ACT) / 1.5))) + 18, 0, 4))
        slam(c, stamp_img(tuple(res_a), 46), W / 2, (PANEL_A[0] + GA) / 2 + 20, -5, u - ACT)
    ga = u - ACT - 0.6
    if ga > 0:
        q = ease_back(ga / 0.35)
        rs = 48
        while p.tw(res_b, F_HEAD_B, rs) > 940:
            rs -= 2
        tw = p.tw(res_b, F_HEAD_B, rs)
        yy = (PANEL_B[0] + GB) / 2 - 40
        p.rect(W / 2 - tw / 2 - 32, yy - 12, W / 2 + tw / 2 + 32, yy + rs + 34, fill=(20, 15, 4), r=38,
               outline=GOLD, width=5)
        p.text(W / 2, yy + 6 + (1 - q) * 20, res_b, F_HEAD_B, rs, GOLD)
        if g is not None:
            g.rect(W / 2 - tw / 2 - 32, yy - 12, W / 2 + tw / 2 + 32, yy + rs + 34, fill=(120, 85, 15))
        burst(p, g, W / 2, yy + 30, ga * 1.2, GOLD, r=260, n=30)


def draw_hook(c, p, g, t):
    k1 = ease_out(t / 0.5)
    k2 = ease_out((t - 0.9) / 0.5)
    def fit(txt, size):
        while p.tw(txt, F_BLACK, size) > 960:
            size -= 2
        return size
    p.text(W / 2, 560, CFG["hook"][0], F_BLACK, fit(CFG["hook"][0], 74), mix(BLACK, WHITE, k1))
    p.text(W / 2, 680, CFG["hook"][1], F_BLACK, fit(CFG["hook"][1], 84), mix(BLACK, GOLD, k2))
    if g is not None and k2 > 0:
        g.rect(160, 690, 920, 770, fill=tuple(int(v * 0.35 * k2) for v in GOLD))
    ground(p, 1250)
    stick(p, g, 380, 1250, pose_stand(), GREY, False, f=1, s=1.6)
    gp = pose_stand()
    if t > 1.6:
        gp = blend_pose(pose_stand(), pose_point(-0.4), (t - 1.6) / 0.4)
    stick(p, g, 700, 1250, gp, GOLD, True, f=-1, s=1.6)
    p.text(380, 1290, "DIE MEISTEN", F_HEAD_B, 34, (210, 210, 220))
    p.text(700, 1290, "DIE 1 %.", F_HEAD, 40, GOLD)
    if g is not None:
        g.rect(600, 1285, 800, 1340, fill=(110, 80, 15))


def draw_end(c, p, g, t):
    a = t - (DUR - END)
    p.text(W / 2, 330, "Nicht Glück.", F_BLACK, 76, mix(BLACK, WHITE, ease_out(a / 0.4)))
    p.text(W / 2, 430, "Die 1 %.", F_BLACK, 104, mix(BLACK, GOLD, ease_out((a - 0.5) / 0.4)))
    if g is not None:
        g.rect(200, 440, 880, 545, fill=tuple(int(v * 0.4 * clamp01((a - 0.5) / 0.4)) for v in GOLD))
    # the question for the comments
    qa = ease_back((a - 0.9) / 0.4)
    if qa > 0:
        p.rect(110, 620 + (1 - qa) * 40, 970, 820 + (1 - qa) * 40, fill=(18, 10, 32), outline=WHITE, width=4, r=36)
        p.text(W / 2, 640 + (1 - qa) * 40, "Bist du die meisten", F_BLACK, 60, WHITE)
        p.text(W / 2, 718 + (1 - qa) * 40, "oder die 1 %?  ↓", F_BLACK, 64, GOLD)
    # gold figure climbing glowing steps
    for k in range(5):
        x0 = 260 + k * 120
        yy = 1370 - k * 60
        p.rect(x0, yy, x0 + 120, yy + 16, fill=GOLD if k == 4 else (110, 90, 40), r=4)
    step = min(4.0, a * 2.2)
    sx = 320 + step * 120
    sy = 1370 - int(step) * 60 - 60 * (step - int(step))
    stick(p, g, sx, sy, pose_cheer(a) if step >= 4 else pose_walk(a * 9), GOLD, True)
    q = ease_back((a - 1.4) / 0.4)
    if q > 0:
        s = "Die anderen Videos folgen."
        tw = p.tw(s, F_HEAD_B, 42)
        yy = 1420 + (1 - q) * 60
        p.rect(W / 2 - tw / 2 - 40, yy, W / 2 + tw / 2 + 40, yy + 90, fill=GOLD, r=45)
        p.text(W / 2, yy + 20, s, F_HEAD_B, 42, BLACK)
        if g is not None:
            g.rect(W / 2 - tw / 2 - 40, yy, W / 2 + tw / 2 + 40, yy + 90, fill=(120, 85, 15))
    if a > 1.9:
        p.text(W / 2, 1535, "Keine Rechtsberatung · " + CFG["facts"], F_BODY_M, 26, (150, 140, 175))


def frame(n):
    t = n / FPS
    canvas = bg_image().copy()
    glow = Image.new("RGB", (W // 2, H // 2), (0, 0, 0))
    p, g = Pen(canvas), Pen(glow, 0.5)
    vi = int((t - HOOK) // VIG) if t >= HOOK else -1
    in_end = t >= DUR - END
    draw_dust(p, t, gold_mode=0 <= vi < len(CFG["vigs"]))
    if t < HOOK:
        draw_hook(canvas, p, g, t)
    elif not in_end:
        draw_vig(canvas, p, g, t, vi)
    else:
        draw_end(canvas, p, g, t)
    img = canvas.reduce(S).convert("RGB")
    glow = glow.filter(ImageFilter.GaussianBlur(12)).resize((W, H), Image.BILINEAR)
    img = ImageChops.screen(img, glow)
    # transitions: quick fade through black at section boundaries + shake on stamp
    bounds = [HOOK + k * VIG for k in range(len(CFG["vigs"]) + 1)]
    for b in bounds:
        d = abs(t - b)
        if d < 0.18:
            img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 1 - d / 0.18)
    if 0 <= vi < len(CFG["vigs"]) and not in_end:
        a = t - (HOOK + vi * VIG) - ACT
        if 0 <= a < 0.35:
            amp = 18 * (1 - a / 0.35)
            dx, dy = int(amp * math.sin(a * 90)), int(amp * math.cos(a * 75))
            moved = Image.new("RGB", (W, H), BLACK)
            moved.paste(img, (dx, dy))
            img = moved
    return img.tobytes()


# ====================================================================== audio (SFX only)
SR = 44100


def build_sfx(path):
    n = int(DUR * SR) + SR
    out = np.zeros(n, np.float32)
    rng = np.random.default_rng(1)

    def add(sig, at, gain=1.0):
        i = int(at * SR)
        out[i:i + len(sig)] += gain * sig[: n - i]

    def whoosh(d=0.5):
        tt = np.arange(int(SR * d)) / SR
        noise = rng.normal(0, 1, len(tt))
        env = np.sin(np.pi * tt / d) ** 2
        # crude low-pass by cumulative smoothing
        sm = np.convolve(noise, np.ones(30) / 30, mode="same")
        return 0.35 * sm * env

    def thud():
        tt = np.arange(int(SR * 0.5)) / SR
        return 0.9 * np.sin(2 * np.pi * (70 - 30 * tt) * tt) * np.exp(-tt * 9) + \
            0.2 * rng.normal(0, 1, len(tt)) * np.exp(-tt * 50)

    def chime():
        tt = np.arange(int(SR * 1.4)) / SR
        sig = sum(a * np.sin(2 * np.pi * f * tt) for f, a in ((1318.5, 0.25), (1975.5, 0.15), (2637, 0.08)))
        return sig * np.exp(-tt * 3.2)

    def boom():
        tt = np.arange(int(SR * 1.2)) / SR
        return 0.9 * np.sin(2 * np.pi * (48 - 10 * tt) * tt) * np.exp(-tt * 3)

    add(boom(), 0.0, 0.8)
    add(chime(), 0.95, 0.6)
    for k in range(len(CFG["vigs"])):
        st = HOOK + k * VIG
        add(whoosh(), st - 0.25, 1.0)
        add(thud(), st + ACT, 1.0)
        add(chime(), st + ACT + 0.6, 0.8)
    add(whoosh(0.7), DUR - END - 0.3, 1.0)
    add(chime(), DUR - END + 0.5, 0.9)
    out = np.clip(out / max(1e-6, np.abs(out).max()) * 0.8, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        out = BUILD / "stills"
        out.mkdir(exist_ok=True)
        for s in sys.argv[2:]:
            Image.frombytes("RGB", (W, H), frame(int(float(s) * FPS))).save(out / f"t{float(s):05.1f}.png")
        print("stills ->", out)
        return
    sfx = BUILD / "sfx.wav"
    build_sfx(sfx)
    out = ROOT / CFG["out"]
    total = int(DUR * FPS)
    ff = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", str(sfx),
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    with Pool() as pool:
        for i, buf in enumerate(pool.imap(frame, range(total), chunksize=4)):
            ff.stdin.write(buf)
            if i % 300 == 0:
                print(f"{i}/{total}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("wrote", out, round(DUR, 1), "s")


if __name__ == "__main__":
    main()
