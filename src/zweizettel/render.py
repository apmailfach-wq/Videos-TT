"""Render zwei-zettel-video.mp4 (1080x1920, 30 fps): "Zwei Zettel" – ein Prüfungsdilemma.

Cinematic flat-illustration look: dark exam room, ticking wall clock. A teacher catches
Jonas cheating, knows why he is desperate (sick mother, wants to become a doctor), and
Lea saw everything. Open ending with an A/B/C comment question. Voiceover: ElevenLabs (voiceover.mp3 + words.json word timings).
Frames are drawn with Pillow (2x supersampled), sound design is synthesized with
numpy, everything is muxed with ffmpeg.

    python3 render.py               # renders ../../zwei-zettel-video.mp4
    python3 render.py preview 2 9 16 22 27 32   # stills -> build/zweizettel/stills/
"""
import json
import math
import os
import subprocess
import sys
import wave
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BUILD = ROOT / "build" / "zweizettel"
FONTS = ROOT / "fonts"
OUT = ROOT / os.environ.get("VIDEO_OUT", "zwei-zettel-video.mp4")
W, H, FPS, SS = 1080, 1920, 30, 2

F_HEAD = str(FONTS / "Unbounded_900Black.ttf")
F_HEAD_B = str(FONTS / "Unbounded_700Bold.ttf")
F_HAND = str(FONTS / "Caveat_700Bold.ttf")
F_BODY = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

WORDS = [(w, a, b) for w, a, b in json.loads((HERE / "words.json").read_text())]
VO_END = WORDS[-1][2]
TOTAL = VO_END + 3.4
NFRAMES = int(math.ceil(TOTAL * FPS))

# scene cuts (seconds, taken from the pauses in the voiceover)
T_JONAS, T_FLASH, T_LEA, T_DIL, T_CTA = 6.4, 12.9, 17.95, 23.75, 28.65

RED = (232, 64, 70)
YEL = (255, 214, 64)
WHITE = (255, 255, 255)
INK = (16, 18, 24)


@lru_cache(maxsize=None)
def font(path, size):
    return ImageFont.truetype(path, max(4, int(size)))


def clamp01(x):
    return min(max(x, 0.0), 1.0)


def ease_out(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def ease_back(x, s=1.7):
    x = clamp01(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def lerp(a, b, t):
    return a + (b - a) * t


def mix(a, b, t):
    return tuple(int(lerp(a[i], b[i], t)) for i in range(3))


def word_t(word, occ=0, after=0.0):
    n = 0
    for w, a, _ in WORDS:
        if a >= after and w.strip(".,:!?…").startswith(word):
            if n == occ:
                return a
            n += 1
    raise KeyError(word)


# ------------------------------------------------------------------ camera
class Cam:
    """Draws in 1080x1920 design space onto a 2x canvas with zoom + pan."""

    def __init__(self, d, z=1.0, fx=540, fy=960, px=0.0, py=0.0, dx=0.0, dy=0.0):
        self.d, self.z, self.fx, self.fy, self.px, self.py = d, z, fx, fy, px, py
        self.dx, self.dy = dx, dy  # local offset (e.g. tremble) applied before zoom

    def P(self, x, y):
        x += self.dx
        y += self.dy
        return ((self.fx + (x - self.fx) * self.z + self.px) * SS,
                (self.fy + (y - self.fy) * self.z + self.py) * SS)

    def L(self, w):
        return max(1, int(round(w * self.z * SS)))

    def ell(self, cx, cy, rx, ry=None, fill=None, outline=None, width=0):
        ry = rx if ry is None else ry
        x0, y0 = self.P(cx - rx, cy - ry)
        x1, y1 = self.P(cx + rx, cy + ry)
        self.d.ellipse([x0, y0, x1, y1], fill=fill, outline=outline,
                       width=self.L(width) if outline else 0)

    def rect(self, x0, y0, x1, y1, fill=None, r=0, outline=None, width=0):
        a, b = self.P(x0, y0)
        c, e = self.P(x1, y1)
        self.d.rounded_rectangle([a, b, c, e], radius=self.L(r) if r else 0, fill=fill,
                                 outline=outline, width=self.L(width) if outline else 0)

    def poly(self, pts, fill=None, outline=None):
        self.d.polygon([self.P(x, y) for x, y in pts], fill=fill, outline=outline)

    def line(self, pts, fill, width):
        self.d.line([self.P(x, y) for x, y in pts], fill=fill, width=self.L(width), joint="curve")
        r = width / 2
        for x, y in (pts[0], pts[-1]):
            self.ell(x, y, r, fill=fill)

    def arc(self, cx, cy, rx, ry, a0, a1, fill, width):
        x0, y0 = self.P(cx - rx, cy - ry)
        x1, y1 = self.P(cx + rx, cy + ry)
        self.d.arc([x0, y0, x1, y1], a0, a1, fill=fill, width=self.L(width))

    def chord(self, cx, cy, rx, ry, a0, a1, fill):
        x0, y0 = self.P(cx - rx, cy - ry)
        x1, y1 = self.P(cx + rx, cy + ry)
        self.d.chord([x0, y0, x1, y1], a0, a1, fill=fill)

    def pie(self, cx, cy, rx, ry, a0, a1, fill):
        x0, y0 = self.P(cx - rx, cy - ry)
        x1, y1 = self.P(cx + rx, cy + ry)
        self.d.pieslice([x0, y0, x1, y1], a0, a1, fill=fill)

    def text(self, x, y, s, fpath, size, fill, anchor="mm", stroke=0, stroke_fill=None):
        self.d.text(self.P(x, y), s, font=font(fpath, size * self.z * SS), fill=fill,
                    anchor=anchor, stroke_width=self.L(stroke) if stroke else 0,
                    stroke_fill=stroke_fill)


# ------------------------------------------------------------------ props
def wall_clock(c, cx, cy, r, t, rim=(40, 44, 52), face=(236, 233, 222)):
    c.ell(cx, cy + r * 0.06, r * 1.08, fill=(0, 0, 0))
    c.ell(cx, cy, r * 1.08, fill=rim)
    c.ell(cx, cy, r * 0.94, fill=face)
    for i in range(12):
        a = math.radians(i * 30)
        l0 = 0.74 if i % 3 else 0.66
        c.line([(cx + r * l0 * math.sin(a), cy - r * l0 * math.cos(a)),
                (cx + r * 0.84 * math.sin(a), cy - r * 0.84 * math.cos(a))], (40, 40, 44),
               r * (0.06 if i % 3 == 0 else 0.035))

    def hand(a_deg, length, w, col):
        a = math.radians(a_deg)
        c.line([(cx - r * 0.12 * math.sin(a), cy + r * 0.12 * math.cos(a)),
                (cx + r * length * math.sin(a), cy - r * length * math.cos(a))], col, w)

    sec = math.floor(t) + ease_out((t % 1.0) / 0.09)
    hand(330 + sec * 0.1 / 12, 0.45, r * 0.09, (30, 30, 34))
    hand(sec * 0.1, 0.7, r * 0.06, (30, 30, 34))
    hand(sec * 6, 0.8, r * 0.025, RED)
    c.ell(cx, cy, r * 0.07, fill=RED)


PEOPLE = {
    "jonas": dict(skin=(226, 184, 152), hair=(46, 36, 32), shirt=(78, 106, 140), shirt2=(60, 84, 114)),
    "lea": dict(skin=(238, 200, 174), hair=(150, 74, 44), shirt=(196, 92, 110), shirt2=(164, 70, 88)),
    "s1": dict(skin=(200, 150, 112), hair=(30, 26, 24), shirt=(96, 140, 110), shirt2=(76, 116, 90)),
    "s2": dict(skin=(240, 206, 180), hair=(196, 160, 92), shirt=(130, 110, 170), shirt2=(108, 90, 146)),
    "s3": dict(skin=(150, 104, 76), hair=(24, 20, 20), shirt=(210, 160, 70), shirt2=(180, 134, 56)),
    "s4": dict(skin=(232, 190, 160), hair=(90, 60, 40), shirt=(90, 96, 104), shirt2=(72, 78, 86)),
    "mum": dict(skin=(228, 196, 176), hair=(120, 100, 86), shirt=(200, 200, 210), shirt2=(170, 170, 184)),
}
BG_DIM = (34, 40, 54)


def palette(who, dim):
    p = PEOPLE[who]
    return {k: mix(v, BG_DIM, dim) for k, v in p.items()}


def face(c, x, y, R, p, who, look=(0.0, 0.0), expr="neutral", blink=False):
    lx, ly = look
    ex = R * 0.4
    ey = y + R * 0.05
    white = mix((250, 250, 248), p["skin"], 0.08)
    dark = (30, 24, 24)
    if who == "jonas":  # tired eyes
        for s in (-1, 1):
            c.arc(x + s * ex, ey + R * 0.16, R * 0.2, R * 0.1, 10, 170, mix(p["skin"], (120, 70, 110), 0.45), R * 0.06)
    for s in (-1, 1):
        cx = x + s * ex
        if blink:
            c.line([(cx - R * 0.18, ey), (cx + R * 0.18, ey)], dark, R * 0.05)
            continue
        ry = {"shock": 0.25, "tired": 0.15, "focus": 0.12, "wide": 0.2}.get(expr, 0.16) * R
        rx = (0.25 if expr == "shock" else 0.21) * R
        c.ell(cx, ey, rx, ry, fill=white)
        pr = R * (0.075 if expr == "shock" else 0.1)
        c.ell(cx + lx * R * 0.09, ey + ly * min(ry * 0.5, R * 0.06), pr, fill=dark)
        c.ell(cx + lx * R * 0.09 - pr * 0.35, ey + ly * min(ry * 0.5, R * 0.06) - pr * 0.4, pr * 0.3, fill=WHITE)
        if expr in ("tired", "focus"):  # heavy lids
            c.chord(cx, ey, rx * 1.12, ry * 1.12, 180, 360, p["skin"])
            c.line([(cx - rx, ey - ry * 0.05), (cx + rx, ey - ry * 0.05)], dark, R * 0.045)
    brow = mix(p["hair"], (0, 0, 0), 0.2)
    for s in (-1, 1):
        o, i = x + s * R * 0.62, x + s * R * 0.18
        if expr == "shock":
            c.line([(o, y - R * 0.36), ((o + i) / 2, y - R * 0.46), (i, y - R * 0.4)], brow, R * 0.07)
        elif expr == "wide":
            c.line([(o, y - R * 0.3), ((o + i) / 2, y - R * 0.4), (i, y - R * 0.36)], brow, R * 0.07)
        elif expr == "focus":
            c.line([(o, y - R * 0.3), (i, y - R * 0.22)], brow, R * 0.075)
        elif expr == "worried" or expr == "tired":
            c.line([(o, y - R * 0.2), (i, y - R * 0.33)], brow, R * 0.07)
        else:
            c.line([(o, y - R * 0.26), (i, y - R * 0.27)], brow, R * 0.07)
    nose = mix(p["skin"], (120, 70, 50), 0.35)
    c.line([(x + R * 0.02, y + R * 0.12), (x - R * 0.06, y + R * 0.38), (x + R * 0.05, y + R * 0.4)], nose, R * 0.045)
    m = (110, 50, 50)
    if expr == "shock":
        c.ell(x, y + R * 0.66, R * 0.11, R * 0.15, fill=(70, 30, 34))
    elif expr == "wide":
        c.ell(x, y + R * 0.64, R * 0.08, R * 0.055, fill=(90, 36, 40))
    elif expr == "focus":
        c.arc(x + R * 0.04, y + R * 0.5, R * 0.18, R * 0.1, 20, 150, m, R * 0.05)
    else:
        c.arc(x, y + R * 0.78, R * 0.2, R * 0.12, 205, 335, m, R * 0.05)


def rnd(k, seed):
    v = math.sin(k * 12.9898 + seed * 78.233) * 43758.5453
    return v - math.floor(v)


def saccade(t, seed, interval=0.9, amp=(0.7, 0.4), base=(0.0, 0.0)):
    """Eyes jump between fixation points (quick 70 ms moves) instead of drifting."""
    s = t / interval + rnd(0, seed)
    k = math.floor(s)
    jitter = rnd(k, seed + 5) * 0.5  # irregular fixation lengths

    def tgt(kk):
        return (base[0] + (rnd(kk, seed) * 2 - 1) * amp[0], base[1] + (rnd(kk, seed + 1) * 2 - 1) * amp[1])

    f = (s - k - jitter) * interval
    a, b = tgt(k - 1), tgt(k)
    m = ease_out(f / 0.07) if f > 0 else 0.0
    return (lerp(a[0], b[0], m), lerp(a[1], b[1], m))


def blinking(t, seed, period=3.6):
    k = math.floor(t / period)
    ph = t - k * period - rnd(k, seed) * (period - 0.3)
    return 0 <= ph < 0.12


def phase_of(who):
    return sum(map(ord, who)) % 7


def breath(t, who):
    return math.sin(t * 2 * math.pi / 3.8 + phase_of(who))


def bez(p0, p1, p2, n=14):
    out = []
    for i in range(n):
        u = i / (n - 1)
        out.append(((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
                    (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]))
    return out


def ribbon(c, pts, w0, w1, col, cap=True):
    n = len(pts)
    left, right = [], []
    for i, (px, py) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / ln, tx / ln
        w = lerp(w0, w1, i / (n - 1)) / 2
        left.append((px + nx * w, py + ny * w))
        right.append((px - nx * w, py - ny * w))
    c.poly(left + right[::-1], fill=col)
    if cap:
        c.ell(pts[0][0], pts[0][1], w0 / 2, fill=col)
        c.ell(pts[-1][0], pts[-1][1], w1 / 2, fill=col)


def strand(c, p0, p1, p2, w0, w1, col):
    ribbon(c, bez(p0, p1, p2), w0, w1, col)


def hair_short(c, x, y, R, p, t):
    h = p["hair"]
    dk = mix(h, (0, 0, 0), 0.4)
    hl = mix(h, (255, 236, 210), 0.25)
    P = lambda a, b: (x + a * R, y + b * R)
    c.chord(x, y - 0.36 * R, 1.09 * R, 0.92 * R, 180, 360, dk)
    c.ell(x, y - 0.66 * R, 1.0 * R, 0.62 * R, fill=dk)
    crown = P(0.15, -1.1)
    tips = [(-1.08, -0.12), (-1.02, -0.42), (-0.8, -0.18), (-0.56, -0.3), (-0.34, -0.1), (-0.1, -0.27),
            (0.15, -0.14), (0.4, -0.32), (0.64, -0.18), (0.88, -0.36), (1.07, -0.1)]
    for k, (a, b) in enumerate(tips):
        mid = P(a * 0.8 + 0.06, -1.0 + (0.14 if k % 2 else 0.0))
        strand(c, crown, mid, P(a, b), 0.46 * R, 0.03 * R, h if k % 3 else mix(h, dk, 0.35))
    for a, b, ca, cb in [(-0.75, -1.32, -0.9, -1.05), (-0.22, -1.45, -0.32, -1.22), (0.32, -1.42, 0.22, -1.22), (0.8, -1.3, 0.62, -1.12)]:
        strand(c, P(a * 0.6, -0.95), P(ca, cb), P(a, b), 0.3 * R, 0.02 * R, h)
    for a, b in [(-0.6, -0.55), (-0.05, -0.62), (0.48, -0.6), (0.8, -0.5)]:
        strand(c, P(a + 0.12, -1.08), P(a + 0.22, -0.85), P(a - 0.05, b), 0.05 * R, 0.01 * R, hl)


def hair_long_back(c, x, y, R, p, t):
    h = mix(p["hair"], (0, 0, 0), 0.25)
    P = lambda a, b: (x + a * R, y + b * R)
    sw = math.sin(t * 1.2) * 0.04
    pts = (bez(P(-1.0, -0.8), P(-1.55, 0.8), P(-1.35 + sw, 2.65), 10)
           + [P(-1.0 + sw, 2.85), P(-0.4, 2.6), P(0.4, 2.6), P(1.0 + sw, 2.85)]
           + bez(P(1.35 + sw, 2.65), P(1.55, 0.8), P(1.0, -0.8), 10) + [P(0, -1.25)])
    c.poly(pts, fill=h)
    for s in (-1, 1):
        for k in range(3):
            strand(c, P(s * (0.95 + k * 0.1), 0.0), P(s * (1.35 + k * 0.05), 1.2), P(s * (1.1 + k * 0.07) + sw, 2.55),
                   0.04 * R, 0.01 * R, mix(h, (0, 0, 0), 0.25))


def hair_long_front(c, x, y, R, p, t):
    h = p["hair"]
    hl = mix(h, (255, 230, 200), 0.3)
    dk = mix(h, (0, 0, 0), 0.3)
    P = lambda a, b: (x + a * R, y + b * R)
    c.chord(x, y - 0.36 * R, 1.1 * R, 0.95 * R, 180, 360, h)
    part = P(0.32, -1.08)
    strand(c, part, P(-0.55, -0.98), P(-1.08, 0.05), 0.78 * R, 0.14 * R, h)
    strand(c, part, P(-0.25, -0.72), P(-0.86, -0.22), 0.42 * R, 0.05 * R, mix(h, dk, 0.25))
    strand(c, part, P(0.95, -0.88), P(1.1, 0.2), 0.58 * R, 0.16 * R, h)
    strand(c, P(0.3, -1.05), P(-0.4, -0.95), P(-0.95, -0.12), 0.07 * R, 0.01 * R, hl)
    strand(c, P(0.2, -0.98), P(-0.35, -0.8), P(-0.75, -0.3), 0.04 * R, 0.01 * R, hl)
    strand(c, P(0.42, -1.02), P(0.92, -0.8), P(1.02, -0.05), 0.06 * R, 0.01 * R, hl)
    strand(c, part, P(0.3, -0.98), P(0.26, -0.9), 0.05 * R, 0.01 * R, dk)


def hair_long_locks(c, x, y, R, p, t):
    h = p["hair"]
    hl = mix(h, (255, 230, 200), 0.25)
    P = lambda a, b: (x + a * R, y + b * R)
    for s in (-1, 1):
        sw = math.sin(t * 1.2 + s) * 0.05
        strand(c, P(s * 0.96, -0.2), P(s * 1.32, 1.0), P(s * 1.08 + sw, 2.6), 0.4 * R, 0.1 * R, h)
        strand(c, P(s * 0.95, -0.05), P(s * 1.2, 1.0), P(s * 1.0 + sw, 2.4), 0.05 * R, 0.01 * R, hl)


def person(c, x, y, R, who, look=(0, 0), expr="neutral", blink=False, dim=0.0, sweat=None,
           t=0.0, head_dy=0.0, head_dx=0.0):
    """Seated person, front view, head centre (x, y), head radius R. Draws down to y + 3.8R."""
    p = palette(who, dim)
    br = breath(t, who)
    hx, hy = x + head_dx * R, y - 0.025 * R * br + head_dy * R
    sy = -0.014 * R * br
    long_hair = who in ("lea", "s2")
    if long_hair:
        hair_long_back(c, hx, hy, R, p, t)
    c.poly([(x - R * 1.2, y + R * 1.4 + sy), (x + R * 1.2, y + R * 1.4 + sy), (x + R * 1.75, y + R * 3.8), (x - R * 1.75, y + R * 3.8)], fill=p["shirt"])
    for s in (-1, 1):
        c.ell(x + s * R * 1.08, y + R * 1.75 + sy, R * 0.55, R * 0.45, fill=p["shirt"])
        c.line([(x + s * R * 0.55, y + R * 2.2), (x + s * R * 0.75, y + R * 3.6)], p["shirt2"], R * 0.05)
    c.rect(hx - R * 0.33, hy + R * 0.75, hx + R * 0.33, y + R * 1.5 + sy, fill=mix(p["skin"], (0, 0, 0), 0.15))
    if who == "jonas":  # hoodie collar + strings
        c.arc(x, y + R * 1.32 + sy, R * 0.62, R * 0.32, 0, 180, p["shirt2"], R * 0.2)
        for s in (-1, 1):
            c.line([(x + s * R * 0.22, y + R * 1.62 + sy), (x + s * R * 0.26 + s * br * 0.01 * R, y + R * 2.3)], (230, 230, 236), R * 0.05)
    else:
        c.chord(hx, y + R * 1.32 + sy, R * 0.42, R * 0.34, 0, 180, mix(p["skin"], (0, 0, 0), 0.15))
    if not long_hair:
        for s in (-1, 1):
            c.ell(hx + s * R * 0.98, hy + R * 0.08, R * 0.17, R * 0.24, fill=p["skin"])
            c.ell(hx + s * R * 0.98, hy + R * 0.08, R * 0.08, R * 0.13, fill=mix(p["skin"], (120, 60, 50), 0.25))
    c.ell(hx, hy + R * 0.04, R * 1.0, R * 1.1, fill=mix(p["skin"], (90, 50, 40), 0.15))  # jaw shadow
    c.ell(hx, hy, R * 0.99, R * 1.08, fill=p["skin"])
    for s in (-1, 1):  # cheeks
        c.ell(hx + s * R * 0.55, hy + R * 0.42, R * 0.2, R * 0.12, fill=mix(p["skin"], (230, 120, 120), 0.12))
    if long_hair:
        hair_long_front(c, hx, hy, R, p, t)
    else:
        hair_short(c, hx, hy, R, p, t)
    face(c, hx, hy, R, p, who, look, expr, blink)
    if long_hair:
        hair_long_locks(c, hx, hy, R, p, t)
    if sweat is not None:
        sy2 = hy - R * 0.45 + sweat * R * 0.5
        c.ell(hx + R * 0.95, sy2 + R * 0.08, R * 0.08, R * 0.1, fill=(170, 210, 240))
        c.poly([(hx + R * 0.88, sy2 + R * 0.06), (hx + R * 1.02, sy2 + R * 0.06), (hx + R * 0.95, sy2 - R * 0.12)], fill=(170, 210, 240))
    return hx, hy


def desk(c, x, y, R, dim=0.0, depth=2.4):
    top = mix((198, 170, 130), BG_DIM, dim)
    front = mix((140, 112, 82), BG_DIM, dim)
    y0 = y + R * 3.0
    c.poly([(x - R * 2.5, y0), (x + R * 2.5, y0), (x + R * 2.8, y0 + R * 0.9), (x - R * 2.8, y0 + R * 0.9)], fill=top)
    c.rect(x - R * 2.8, y0 + R * 0.9, x + R * 2.8, y0 + R * depth, fill=front)
    c.rect(x - R * 2.8, y0 + R * 0.9, x + R * 2.8, y0 + R * 1.02, fill=mix(front, (0, 0, 0), 0.25))
    paper = mix((246, 244, 236), BG_DIM, dim)
    c.poly([(x - R * 1.0, y0 + R * 0.12), (x + R * 0.5, y0 + R * 0.08), (x + R * 0.62, y0 + R * 0.8), (x - R * 1.14, y0 + R * 0.84)], fill=paper)
    ink = mix((150, 156, 190), BG_DIM, dim)
    for k in range(5):
        yy = y0 + R * (0.22 + k * 0.12)
        c.line([(x - R * 0.9 + k * R * 0.012, yy), (x + R * (0.1 + 0.25 * rnd(k, 3)), yy - R * 0.01)], ink, max(1.5, R * 0.025))


# ---- arms & hands
def ik(sh, wr, l1, l2, bend=1):
    """Two-bone IK: elbow position for shoulder sh, wrist wr."""
    dx, dy = wr[0] - sh[0], wr[1] - sh[1]
    d = math.hypot(dx, dy)
    d = min(max(d, abs(l1 - l2) + 1e-3), (l1 + l2) * 0.999)
    a = math.atan2(dy, dx)
    b = math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    return (sh[0] + l1 * math.cos(a + bend * b), sh[1] + l1 * math.sin(a + bend * b))


def limb(c, pts, ws, col, shade):
    """Tapered sleeve with a darker underside, round joints."""
    for cl, k, off in ((shade, 1.0, 0.0), (col, 0.72, -0.12)):
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            ribbon(c, [(a[0], a[1] + off * ws[i]), (b[0], b[1] + off * ws[i + 1])], ws[i] * k, ws[i + 1] * k, cl)
        for j in range(1, len(pts) - 1):
            c.ell(pts[j][0], pts[j][1] + off * ws[j], ws[j] * k / 2, fill=cl)


def rot_ell(cx, cy, rx, ry, ang, n=22):
    ca, sa = math.cos(ang), math.sin(ang)
    out = []
    for k in range(n):
        q = k * 2 * math.pi / n
        ex, ey = rx * math.cos(q), ry * math.sin(q)
        out.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
    return out


def hand(c, wx, wy, ang_deg, s, skin, pose="flat", side=1, item=None):
    """Hand from the wrist (wx, wy) pointing at ang_deg. side flips the thumb."""
    a = math.radians(ang_deg)
    u = (math.cos(a), math.sin(a))
    n = (-u[1] * side, u[0] * side)
    dk = mix(skin, (90, 40, 30), 0.38)

    def P(fu, fn):
        return (wx + u[0] * fu * s + n[0] * fn * s, wy + u[1] * fu * s + n[1] * fn * s)

    for col, pad in ((dk, 0.045), (skin, 0.0)):
        c.poly(rot_ell(*P(0.48, 0.0), (0.5 + pad) * s, (0.4 + pad) * s, a), fill=col)
        if pose == "flat":
            for k, fn in enumerate((-0.28, -0.095, 0.09, 0.27)):
                L = (0.5, 0.58, 0.55, 0.42)[k]
                ribbon(c, [P(0.82, fn), P(0.82 + L, fn * 1.1)], (0.18 + pad) * s, (0.15 + pad) * s, col)
        else:
            for k, fn in enumerate((-0.27, -0.09, 0.09, 0.26)):
                ribbon(c, [P(0.8, fn), P(1.0 - k * 0.02, fn)], (0.2 + pad) * s, (0.19 + pad) * s, col)
    if pose != "flat":
        for fn in (-0.18, 0.0, 0.175):
            c.line([P(0.86, fn), P(1.04, fn)], dk, 0.022 * s)
    else:
        for fn in (-0.18, 0.0, 0.18):
            c.line([P(0.86, fn), P(1.14, fn * 1.1)], dk, 0.02 * s)
    if item:
        item(c, P)
    th = [P(0.32, 0.36), P(0.62, 0.52), P(0.88, 0.5)] if pose == "flat" else [P(0.35, 0.36), P(0.75, 0.42), P(1.02, 0.2)]
    ribbon(c, th, 0.23 * s, 0.17 * s, dk)
    ribbon(c, th, 0.18 * s, 0.13 * s, skin)


def arms_desk(c, x, y, R, who, dim=0.0, pen=False, t=0.0, writing=True):
    p = palette(who, dim)
    y0 = y + R * 3.0
    sy = -0.014 * R * breath(t, who)
    s = 0.48 * R
    # left arm resting, hand flat on the paper
    sh = (x - 1.12 * R, y + 1.72 * R + sy)
    el = (x - 1.95 * R, y0 + 0.6 * R)
    wr = (x - 0.98 * R, y0 + 0.5 * R)
    limb(c, [sh, el, wr], [0.56 * R, 0.46 * R, 0.34 * R], p["shirt"], p["shirt2"])
    hand(c, wr[0] - 0.04 * R, wr[1] - 0.02 * R, -12, s, p["skin"], "flat", side=-1)
    c.ell(wr[0] - 0.02 * R, wr[1], 0.17 * R, 0.19 * R, fill=p["shirt2"])
    # right arm writing (small irregular strokes + slow drift across the line)
    ph = phase_of(who)
    if writing:
        wob = (math.sin(t * 10.5 + ph) * 0.045 * R + math.sin(t * 3.1 + ph) * 0.05 * R, math.cos(t * 8.3 + ph) * 0.02 * R)
    else:
        wob = (0.0, 0.0)
    sh2 = (x + 1.12 * R, y + 1.72 * R + sy)
    el2 = (x + 2.0 * R, y0 + 0.85 * R)
    wr2 = (x + 0.78 * R + wob[0], y0 + 0.66 * R + wob[1])
    limb(c, [sh2, el2, wr2], [0.56 * R, 0.46 * R, 0.34 * R], p["shirt"], p["shirt2"])

    def pen_item(cc, P):
        if not pen:
            return
        tip = P(1.12, 0.05)
        cc.line([tip, (tip[0] + 0.5 * R, tip[1] - 0.62 * R)], mix((40, 60, 140), BG_DIM, dim), 0.075 * R)
        cc.line([tip, (tip[0] + 0.06 * R, tip[1] - 0.075 * R)], (30, 30, 30), 0.05 * R)

    hand(c, wr2[0] + 0.03 * R, wr2[1] - 0.02 * R, 196, s, p["skin"], "grip", side=1, item=pen_item)
    c.ell(wr2[0] + 0.02 * R, wr2[1], 0.17 * R, 0.19 * R, fill=p["shirt2"])


# ------------------------------------------------------------------ backgrounds
@lru_cache(maxsize=4)
def gradient(top, bottom, split=0.62, floor=(46, 46, 56), floor_b=(30, 30, 38)):
    hs = H * SS
    t = np.linspace(0, 1, hs)[:, None]
    wall = np.array(top) * (1 - t / split)[..., None] + np.array(bottom) * (t / split)[..., None]
    ft = ((t - split) / (1 - split)).clip(0, 1)
    flo = np.array(floor) * (1 - ft)[..., None] + np.array(floor_b) * ft[..., None]
    col = np.where((t < split)[..., None], wall, flo)
    arr = np.broadcast_to(col, (hs, W * SS, 3)).astype(np.uint8)
    return Image.fromarray(np.ascontiguousarray(arr))


def classroom(c, t, board=True, window=True, clock=True, clock_pos=(850, 640), clock_r=70):
    if board:
        c.rect(150, 300, 930, 620, fill=(30, 52, 44), r=10)
        c.rect(150, 300, 930, 620, outline=(120, 96, 70), width=14, r=10)
        c.text(540, 380, "ABITUR 2026 · BIOLOGIE", F_HAND, 64, (220, 226, 214))
        c.text(540, 470, "Bearbeitungszeit bis 11:40", F_HAND, 52, (200, 206, 196))
        c.line([(300, 535), (520, 528)], (200, 206, 196), 3)
    if window:
        c.rect(-40, 660, 110, 1040, fill=(120, 150, 186), r=6)
        c.rect(-40, 660, 110, 1040, outline=(200, 205, 214), width=12, r=6)
        c.line([(35, 660), (35, 1040)], (200, 205, 214), 8)
    if clock:
        wall_clock(c, clock_pos[0], clock_pos[1], clock_r, t)


# ------------------------------------------------------------------ scenes
def scene_hook(im, d, t):
    im.paste(gradient((58, 66, 86), (84, 90, 104)))
    k = ease_io((t - 0.85) / 0.6)          # 0..0.85 s: close-up on the note, then whip out
    z = lerp(2.7, lerp(1.0, 1.07, ease_io(t / T_JONAS)), k)
    nx, ny = 300 + 58 * 0.86, 1150 + 58 * 3.27
    c = Cam(d, z=z, fx=nx, fy=ny, px=(540 - nx) * (1 - k), py=(1000 - ny) * (1 - k) + (1000 - ny) * 0)
    c.fx, c.fy = lerp(nx, 540, k), lerp(ny, 1000, k)
    c.px, c.py = (540 - nx) * (1 - k), (1000 - ny) * (1 - k)
    rows = [  # (x, y, R, who)
        (230, 830, 34, "s2"), (540, 830, 34, "s4"), (850, 830, 34, "s1"),
        (190, 975, 44, "s3"), (540, 975, 44, "s2"), (890, 975, 44, "lea"),
        (300, 1150, 58, "jonas"), (790, 1150, 58, "s4"),
    ]
    for x, y, R, who in rows:
        dim = 0.0 if who in ("jonas", "lea") else 0.35
        sd = phase_of(who) + x * 0.01
        if who == "jonas":
            look = saccade(t, sd, 0.6, (0.8, 0.3), (0.2, 0.2))
        else:
            look = saccade(t, sd, 1.6, (0.35, 0.15), (0.0, 0.9))
        expr = {"jonas": "tired", "lea": "focus"}.get(who, "focus")
        hdx = 0.0
        if who == "lea":  # she notices what is going on and keeps watching Jonas
            kl = ease_io((t - 2.6) / 0.25)
            look = (lerp(look[0], -1.0, kl), lerp(look[1], 0.8, kl))
            expr = "wide" if kl > 0.5 else "focus"
            hdx = -0.07 * kl
        person(c, x, y, R, who, look=look, expr=expr, dim=dim, blink=blinking(t, sd) and who != "lea", t=t,
               head_dy=0.04 * math.sin(t * 0.9 + sd), head_dx=hdx)
        desk(c, x, y, R, dim=dim)
        if who == "jonas":  # tiny white note under calculator
            y0 = y + R * 3.0
            c.rect(x + R * 0.62, y0 + R * 0.12, x + R * 1.1, y0 + R * 0.42, fill=(250, 250, 250), r=3)
            c.rect(x + R * 0.98, y0 + R * 0.0, x + R * 1.55, y0 + R * 0.5, fill=(40, 44, 52), r=4)
        if who == "lea":
            y0 = y + R * 3.0
            c.rect(x + R * 0.6, y0 + R * 0.3, x + R * 1.0, y0 + R * 0.5, fill=(250, 250, 250), r=2)
        arms_desk(c, x, y, R, who, dim=dim, pen=True, t=t, writing=who != "jonas")
    jx, jy = c.P(300, 1200)
    lx, ly = c.P(890, 1030)
    return {"spots": [((jx / SS, jy / SS), 280 * c.z, 1.0), ((lx / SS, ly / SS), 200 * c.z, 0.75 * ease_out((t - 2.6) / 0.6))],
            "whip": k}


def scene_jonas(im, d, t, lt):
    im.paste(gradient((52, 60, 80), (78, 84, 98)))
    caught = word_t("gesehen")
    k = ease_out((t - caught + 0.15) / 0.35)
    z = lerp(1.0, 1.06, ease_io(lt / 4.0)) + 0.1 * k
    trem = 0 if t > caught else math.sin(t * 47) * 2.2 + math.sin(t * 31) * 1.2
    c = Cam(d, z=z, fx=540, fy=900)
    classroom(c, t, board=False, window=True, clock_pos=(890, 360), clock_r=80)
    c.rect(-60, 250, 300, 560, fill=(30, 52, 44), r=10)
    c.rect(-60, 250, 300, 560, outline=(120, 96, 70), width=14, r=10)
    x, y, R = 540, 800, 150
    cj = Cam(d, z=z, fx=540, fy=900, dx=trem)
    expr = "shock" if t > caught + 0.08 else "tired"
    if t > caught + 0.08:
        look = (-0.9, -1)
    elif lt < 1.0:
        look = (0.3, 0.6)
    else:  # nervous glances: paper, note, paper, around
        look = saccade(t, 11, 0.55, (0.8, 0.4), (0.2, 0.4))
    sweat = ((lt * 0.35) % 1.0) if t < caught else 0.6
    flinch = -0.09 * ease_out((t - caught) / 0.16) + 0.03 * ease_io((t - caught - 0.2) / 0.6)
    person(cj, x, y, R, "jonas", look=look, expr=expr, sweat=sweat, t=t, head_dy=flinch if t > caught else 0.0,
           blink=(t < caught and blinking(t, 4, 2.6)))
    desk(c, x, y, R, depth=2.6)
    y0 = y + R * 3.0
    # calculator with the note sticking out (top right of the desk, above the writing arm)
    c.poly([(x + R * 0.6, y0 + R * 0.14), (x + R * 1.08, y0 + R * 0.1), (x + R * 1.1, y0 + R * 0.4), (x + R * 0.63, y0 + R * 0.44)], fill=(252, 252, 250))
    for i in range(3):
        yy = y0 + R * (0.2 + i * 0.075)
        c.line([(x + R * 0.67, yy), (x + R * 0.95, yy - R * 0.015)], (90, 100, 160), 3)
    c.rect(x + R * 0.98, y0 + R * 0.0, x + R * 1.55, y0 + R * 0.5, fill=(38, 42, 50), r=12)
    c.rect(x + R * 1.05, y0 + R * 0.05, x + R * 1.48, y0 + R * 0.17, fill=(150, 170, 140), r=5)
    for i in range(3):
        for j in range(4):
            c.rect(x + R * (1.06 + j * 0.105), y0 + R * (0.23 + i * 0.085), x + R * (1.13 + j * 0.105), y0 + R * (0.285 + i * 0.085), fill=(90, 96, 108), r=2)
    arms_desk(cj, x, y, R, "jonas", pen=True, t=t, writing=t < caught - 0.3)
    note_ring = ease_out((t - word_t("Zettel")) / 0.6)
    shadow = ease_out((t - caught + 0.35) / 0.5)
    return {"ring": ((Cam(d, z=z, fx=540, fy=900).P(x + R * 0.95, y0 + R * 0.27)), R * 0.5 * z, note_ring),
            "shadow": shadow, "freeze": k}


def scene_flash(im, d, t, lt):
    im.paste(gradient((26, 32, 52), (40, 44, 62), split=0.66, floor=(44, 38, 40), floor_b=(30, 26, 30)))
    tm = word_t("Arzt")
    zk = ease_io((t - tm + 0.2) / 0.9)
    bx, by = 200, 990
    z = lerp(lerp(1.0, 1.05, lt / 6), 1.85, zk)
    c = Cam(d, z=z, fx=bx, fy=by, px=(540 - bx) * zk, py=(900 - by) * zk)
    # window with moon
    c.rect(640, 330, 1000, 700, fill=(18, 24, 44), r=6)
    c.ell(880, 440, 50, fill=(226, 226, 210))
    c.ell(900, 430, 46, fill=(18, 24, 44))
    c.rect(640, 330, 1000, 700, outline=(70, 70, 86), width=12, r=6)
    c.line([(820, 330), (820, 700)], (70, 70, 86), 8)
    # nightstand + lamp + brochure + clock
    c.rect(40, 1060, 270, 1420, fill=(96, 70, 54), r=8)
    c.rect(40, 1060, 270, 1090, fill=(118, 88, 66), r=8)
    c.rect(80, 1000, 100, 1062, fill=(60, 50, 44))
    c.poly([(40, 1000), (140, 1000), (120, 900), (60, 900)], fill=(236, 210, 150))
    c.rect(130, 920, 262, 1062, fill=(40, 92, 160), r=4)
    c.text(196, 952, "MEDIZIN", F_HEAD, 19, WHITE)
    c.text(196, 978, "STUDIUM", F_HEAD_B, 15, (200, 220, 245))
    c.ell(196, 1022, 26, fill=WHITE)
    c.rect(190, 1004, 202, 1040, fill=RED)
    c.rect(178, 1016, 214, 1028, fill=RED)
    c.rect(170, 1066, 262, 1090, fill=(20, 16, 16), r=4)
    c.text(216, 1078, "03:12", F_MONO, 20, (255, 70, 60))
    # pills + stethoscope on the nightstand
    for k, (px_, col) in enumerate(((58, (214, 150, 60)), (88, (230, 230, 236)))):
        c.rect(px_, 1095, px_ + 24, 1140, fill=col, r=4)
        c.rect(px_ - 2, 1088, px_ + 26, 1100, fill=(240, 240, 240), r=3)
    c.line([(150, 1112), (170, 1100), (205, 1103), (232, 1118)], (40, 40, 46), 5)
    c.line([(170, 1100), (176, 1124), (196, 1134)], (40, 40, 46), 5)
    c.line([(232, 1118), (236, 1136), (214, 1142), (196, 1134)], (40, 40, 46), 5)
    c.ell(196, 1134, 12, fill=(176, 180, 188))
    c.ell(196, 1134, 6, fill=(120, 124, 132))
    # bed with his elderly, sick mother
    c.rect(270, 1130, 780, 1380, fill=(110, 84, 70), r=10)
    c.rect(280, 1090, 770, 1170, fill=(214, 214, 224), r=24)
    c.ell(370, 1084, 100, 50, fill=(240, 240, 246))
    mx, my = 380, 1052
    skin = (226, 202, 190)
    wr_ = mix(skin, (110, 70, 60), 0.4)
    grey = (206, 204, 200)
    gd = mix(grey, (0, 0, 0), 0.18)
    c.ell(mx, my - 8, 74, 70, fill=gd)                                  # soft grey hair on the pillow
    for s_ in (-1, 1):
        for k in range(3):
            c.ell(mx + s_ * (52 + k * 6), my - 20 + k * 26, 22, 20, fill=gd if k % 2 else grey)
    c.ell(mx, my - 62, 30, 18, fill=grey)                               # little bun
    c.arc(mx, my - 62, 20, 9, 200, 340, gd, 3)
    c.ell(mx, my + 4, 54, 64, fill=skin)
    c.chord(mx, my - 26, 58, 44, 180, 360, grey)
    for k in range(4):
        c.arc(mx - 30 + k * 20, my - 44, 14, 10, 190, 330, gd, 2)
    for k in range(3):  # forehead wrinkles
        c.arc(mx, my - 26 + k * 7, 24 - k * 3, 6, 200, 340, wr_, 2)
    for s_ in (-1, 1):
        ex_ = mx + s_ * 20
        c.ell(ex_, my + 2, 13, 9, fill=mix(skin, (120, 80, 90), 0.25))    # sunken eyes
        c.arc(ex_, my - 2, 12, 7, 20, 160, (60, 40, 40), 3)               # closed lids
        c.arc(ex_, my + 6, 11, 6, 20, 160, wr_, 2)                        # bags
        c.line([(mx + s_ * 34, my - 2), (mx + s_ * 42, my - 6)], wr_, 2)     # crow's feet
        c.line([(mx + s_ * 34, my + 4), (mx + s_ * 42, my + 6)], wr_, 2)
        c.line([(mx + s_ * 13, my + 20), (mx + s_ * 19, my + 34), (mx + s_ * 17, my + 44)], wr_, 2)  # nasolabial folds
        c.ell(mx + s_ * 30, my + 22, 9, 6, fill=mix(skin, (150, 110, 110), 0.15))
    c.line([(mx, my + 8), (mx - 4, my + 26), (mx + 4, my + 28)], wr_, 3)
    c.arc(mx, my + 46, 12, 5, 200, 340, (130, 90, 90), 3)
    c.ell(mx + 36, my - 16, 3, fill=mix(skin, (150, 110, 80), 0.4))     # age spot
    c.poly([(420, 1100), (560, 1080), (700, 1100), (790, 1130), (790, 1260), (300, 1260), (330, 1120)], fill=(150, 160, 190))
    c.line([(330, 1125), (440, 1110), (560, 1095)], (176, 186, 214), 10)
    # her bony hand on the blanket
    hand(c, 430, 1150, 15, 32, skin, "flat", side=-1)
    c.line([(452, 1148), (470, 1150)], wr_, 2)
    # Jonas on a chair, holding a glass of water
    x, y, R = 880, 860, 95
    c.rect(780, 1180, 990, 1220, fill=(80, 60, 48), r=6)
    for xx in (795, 965):
        c.rect(xx, 1220, xx + 16, 1420, fill=(70, 52, 42))
    p = palette("jonas", 0)
    reach = ease_io((lt - 0.25) / 1.5)
    hx = lerp(x - 0.5 * R, 545, reach)
    hy = lerp(y + 3.4 * R, 1035, reach) - 60 * math.sin(math.pi * reach)
    hx += 3 * math.sin(lt * 3.3) * reach  # tired, slightly unsteady hand
    hd = 0.08 * reach  # leans towards his mother
    person(c, x, y, R, "jonas", look=(-1, 0.5), expr="tired", blink=blinking(t, 9, 3.0), t=t,
           head_dx=-hd, head_dy=hd * 0.5)
    sh = (x - 1.1 * R, y + 1.72 * R)
    el = ik(sh, (hx, hy), 1.75 * R, 1.6 * R, bend=-1)
    # his other arm rests on his thigh
    sh2 = (x + 1.1 * R, y + 1.72 * R)
    wr2 = (x + 0.75 * R, y + 3.75 * R)
    limb(c, [sh2, ik(sh2, wr2, 1.6 * R, 1.3 * R, bend=-1), wr2], [0.56 * R, 0.46 * R, 0.34 * R], p["shirt"], p["shirt2"])
    hand(c, wr2[0], wr2[1], 165, 0.48 * R, p["skin"], "flat", side=1)
    limb(c, [sh, el, (hx, hy)], [0.56 * R, 0.46 * R, 0.34 * R], p["shirt"], p["shirt2"])
    gx, gy = hx - 0.95 * 0.48 * R, hy  # glass held in the fingers
    c.rect(gx - 30, gy - 62, gx + 22, gy + 34, fill=(196, 222, 236), r=6)
    c.rect(gx - 26, gy - 26, gx + 18, gy + 30, fill=(132, 182, 222), r=4)
    c.line([(gx - 20, gy - 54), (gx - 20, gy + 22)], (236, 246, 252), 4)
    hand(c, hx, hy, 180, 0.48 * R, p["skin"], "grip", side=1)
    c.ell(hx + 4, hy, 0.17 * R, 0.19 * R, fill=p["shirt2"])
    return {"desat": 0.82, "lamp": c.P(90, 960)}


def scene_lea(im, d, t, lt):
    im.paste(gradient((60, 64, 84), (86, 90, 104)))
    t_see = word_t("Lea", after=T_LEA)
    t_me = word_t("mich")
    z = lerp(1.0, 1.06, ease_io(lt / 4.0)) + 1.15 * ease_io((t - t_me + 0.05) / 0.35)
    c = Cam(d, z=z, fx=540, fy=lerp(900, 806, ease_io((t - t_me + 0.05) / 0.35)))
    c.rect(780, 250, 1140, 560, fill=(30, 52, 44), r=10)
    c.rect(780, 250, 1140, 560, outline=(120, 96, 70), width=14, r=10)
    c.text(960, 330, "Aufgabe 3:", F_HAND, 44, (210, 216, 204))
    c.text(960, 400, "Mitose & Meiose", F_HAND, 44, (210, 216, 204))
    wall_clock(c, 170, 330, 75, t)
    x, y, R = 540, 800, 150
    k_jonas = ease_io((t - t_see + 0.5) / 0.15)   # quick glance over to Jonas
    k_me = ease_io((t - t_me) / 0.2)              # ... then straight at the teacher (camera)
    if t < t_see - 0.5:
        look = saccade(t, 21, 1.1, (0.25, 0.1), (0.35, 1.0))
        expr = "focus"
    else:
        lj = (-1.0, 0.7)
        look = (lerp(lerp(0.35, lj[0], k_jonas), 0.0, k_me), lerp(lerp(1.0, lj[1], k_jonas), -0.1, k_me))
        expr = "wide"
    hdx = -0.06 * k_jonas * (1 - k_me)
    hdy = -0.03 * k_me
    person(c, x, y, R, "lea", look=look, expr=expr, t=t, head_dx=hdx, head_dy=hdy,
           blink=blinking(t, 2, 3.3) and not (t_me - 0.2 < t < t_me + 1.2))
    desk(c, x, y, R, depth=2.6)
    arms_desk(c, x, y, R, "lea", pen=True, t=t, writing=t < t_see - 0.6)
    return {}


def scene_dilemma(im, d, t, lt):
    im.paste(gradient((44, 48, 64), (64, 66, 80)))
    z = lerp(1.0, 1.12, ease_io(lt / (T_CTA - T_DIL)))
    c = Cam(d, z=z, fx=540, fy=1080)
    # teacher gaze switches faster and faster
    t_sw = [0.0, 0.75, 1.7, 2.4, 3.0, 3.5, 3.9, 4.25, 4.55, 4.75]
    side, prev, since = -1, -1, lt
    for i, s in enumerate(t_sw):
        if lt >= s:
            prev, side, since = side, (-1 if i % 2 == 0 else 1), lt - s
    look_x = lerp(prev, side, ease_io(since / 0.16)) if since < 0.16 else float(side)
    tx, ty, R = 540 + 4 * math.sin(t * 1.1), 930 - 3 * breath(t, "teacher"), 135
    sk = (224, 184, 154)
    jacket = (104, 80, 62)
    c.poly([(tx - R * 1.3, ty + R * 1.35), (tx + R * 1.3, ty + R * 1.35), (tx + R * 2.2, ty + R * 6), (tx - R * 2.2, ty + R * 6)], fill=jacket)
    for s in (-1, 1):
        c.ell(tx + s * R * 1.2, ty + R * 1.75, R * 0.65, R * 0.5, fill=jacket)
    for s in (-1, 1):  # sleeves hanging down
        shp = (tx + s * R * 1.3, ty + R * 1.8)
        limb(c, [shp, (tx + s * R * 1.85, ty + R * 4.0), (tx + s * R * 1.75, ty + R * 6.2)], [0.7 * R, 0.6 * R, 0.5 * R], jacket, mix(jacket, (0, 0, 0), 0.3))
    c.poly([(tx - R * 0.5, ty + R * 1.3), (tx + R * 0.5, ty + R * 1.3), (tx, ty + R * 2.6)], fill=(236, 236, 240))
    c.poly([(tx - R * 0.12, ty + R * 1.45), (tx + R * 0.12, ty + R * 1.45), (tx + R * 0.16, ty + R * 2.4), (tx, ty + R * 2.6), (tx - R * 0.16, ty + R * 2.4)], fill=(120, 34, 40))
    c.rect(tx - R * 0.33, ty + R * 0.8, tx + R * 0.33, ty + R * 1.4, fill=mix(sk, (0, 0, 0), 0.15))
    for s in (-1, 1):
        c.ell(tx + s * R * 0.98, ty + R * 0.08, R * 0.17, R * 0.24, fill=sk)
    c.ell(tx, ty, R, R * 1.1, fill=sk)
    grey = (176, 174, 170)
    for s in (-1, 1):
        c.ell(tx + s * R * 0.9, ty - R * 0.25, R * 0.28, R * 0.55, fill=grey)
    c.chord(tx, ty + R * 0.25, R * 0.98, R * 0.85, 0, 180, grey)
    c.ell(tx, ty + R * 0.72, R * 0.22, R * 0.1, fill=(110, 60, 60))
    c.ell(tx, ty + R * 0.42, R * 0.4, R * 0.16, fill=grey)
    fx = look_x * R * 0.07
    for s in (-1, 1):
        ex = tx + s * R * 0.4 + fx
        c.ell(ex, ty + R * 0.02, R * 0.19, R * 0.13, fill=(250, 250, 248))
        c.ell(ex + look_x * R * 0.1, ty + R * 0.03, R * 0.08, fill=(30, 24, 24))
        c.ell(ex, ty + R * 0.02, R * 0.29, outline=(30, 30, 36), width=R * 0.06)
        c.line([(tx + s * R * 0.65 + fx, ty - R * 0.28), (tx + s * R * 0.18 + fx, ty - R * 0.24)], (120, 118, 114), R * 0.1)
    c.line([(tx - R * 0.11 + fx, ty), (tx + R * 0.11 + fx, ty)], (30, 30, 36), R * 0.05)
    c.line([(tx + fx * 0.6, ty + R * 0.12), (tx - R * 0.06 + fx, ty + R * 0.36)], mix(sk, (120, 70, 50), 0.35), R * 0.05)
    # the two students in the foreground corners
    cs = Cam(d, z=z * 1.02, fx=540, fy=1080)
    person(cs, 175, 1240, 62, "jonas", look=(0.2, 1), expr="tired", dim=0.0 if side < 0 else 0.45, t=t, blink=blinking(t, 3))
    desk(cs, 175, 1240, 62, dim=0.0 if side < 0 else 0.45, depth=4)
    arms_desk(cs, 175, 1240, 62, "jonas", dim=0.0 if side < 0 else 0.45, pen=True, t=t, writing=False)
    person(cs, 905, 1240, 62, "lea", look=(-0.8, -0.6), expr="wide", dim=0.0 if side > 0 else 0.45, t=t, blink=blinking(t, 8))
    desk(cs, 905, 1240, 62, dim=0.0 if side > 0 else 0.45, depth=4)
    arms_desk(cs, 905, 1240, 62, "lea", dim=0.0 if side > 0 else 0.45, pen=True, t=t, writing=False)
    pulse = 0.5 + 0.5 * math.cos((t % 0.5) / 0.5 * 2 * math.pi)
    return {"red": 0.18 + 0.22 * pulse * ease_io(lt / 2.5),
            "spots": [((175 if side < 0 else 905, 1330), 300, 1.0), ((540, 980), 330, 0.7)]}


def scene_cta(im, d, t, lt):
    im.paste(gradient((12, 13, 18), (18, 19, 26), split=0.99))
    return {}


SCENES = [(0.0, "hook"), (T_JONAS, "jonas"), (T_FLASH, "flash"), (T_LEA, "lea"), (T_DIL, "dilemma"), (T_CTA, "cta")]


def scene_at(t):
    cur = SCENES[0]
    for s in SCENES:
        if t >= s[0]:
            cur = s
    return cur


# ------------------------------------------------------------------ post fx
_yy, _xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
_vig = None
_grain = None


def vignette():
    global _vig
    if _vig is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((x - W / 2) / (W * 0.72)) ** 2 + ((y - H / 2) / (H * 0.62)) ** 2)
        _vig = (1 - 0.55 * np.clip(r - 0.35, 0, 1) ** 1.5)[..., None].astype(np.float32)
    return _vig


def grain(i, amt):
    global _grain
    if _grain is None:
        rng = np.random.default_rng(7)
        _grain = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
    g = _grain[i % 6]
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)
    return g[..., None] * amt


def spot_mask(spots, base=0.42):
    m = np.zeros_like(_xx)
    for (x, y), r, a in spots:
        if a > 0:
            m = np.maximum(m, a * np.exp(-(((_xx - x) ** 2 + (_yy - y) ** 2) / (2 * (r * 0.7) ** 2))))
    m = base + (1 - base) * m
    img = Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    return (np.asarray(img).astype(np.float32) / 255)[..., None]


def shadow_mask(p):
    """Silhouette of the teacher sliding in from the left edge."""
    img = Image.new("L", (W // 2, H // 2), 0)
    d = ImageDraw.Draw(img)
    ox = lerp(-420, 0, ease_out(p)) / 2
    d.ellipse([ox - 40, 260, ox + 230, 560], fill=255)
    d.polygon([(ox - 200, 560), (ox + 330, 600), (ox + 420, 960), (ox - 200, 960)], fill=255)
    img = img.filter(ImageFilter.GaussianBlur(26)).resize((W, H), Image.BILINEAR)
    return (np.asarray(img).astype(np.float32) / 255)[..., None]


# ------------------------------------------------------------------ overlays
def stroke_text(d, xy, s, f, fill, anchor="mm", sw=6, sf=(0, 0, 0)):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=sf)


def chip(d, x, y, s, size=34, bg=(255, 255, 255), fg=INK, anchor="l", pad=22, f=F_HEAD_B, alpha=1.0):
    fo = font(f, size)
    w = d.textlength(s, font=fo)
    h = size * 1.55
    x0 = x if anchor == "l" else x - w / 2 - pad
    d.rounded_rectangle([x0, y - h / 2, x0 + w + 2 * pad, y + h / 2], radius=h / 2, fill=bg)
    d.text((x0 + pad, y), s, font=fo, fill=fg, anchor="lm")


def headline(d, y, s, t0, t, size=86, fill=WHITE, box=None, per=0.035):
    n = int(clamp01((t - t0) / max(per * len(s), 0.01)) * len(s) + 0.999) if t >= t0 else 0
    if n <= 0:
        return
    fo = font(F_HEAD, size)
    sub = s[:n]
    if box:
        w = d.textlength(s, font=fo)
        pop = ease_back((t - t0) / 0.3)
        hh = size * 1.45 * pop
        d.rounded_rectangle([W / 2 - w / 2 - 34, y - hh / 2, W / 2 + w / 2 + 34, y + hh / 2], radius=18, fill=box)
        d.text((W / 2, y), s, font=fo, fill=fill, anchor="mm")
        return
    w = d.textlength(s, font=fo)
    stroke_text(d, (W / 2 - w / 2, y), sub, fo, fill, anchor="lm", sw=8)


def subtitles(d, t):
    if t >= T_CTA - 0.05:
        return
    # chunk words: break at punctuation, max 3 words
    chunks, cur = [], []
    for w in WORDS:
        cur.append(w)
        if w[0][-1] in ".,?!…" or len(cur) == 3:
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    for i, ch in enumerate(chunks):
        a = ch[0][1] - 0.08
        nxt = chunks[i + 1][0][1] - 0.08 if i + 1 < len(chunks) else 99
        b = min(nxt, ch[-1][2] + 0.45)
        if a <= t < b:
            fo = font(F_BLACK, 70)
            parts = [w[0] for w in ch if w[0] != "…"] or ["…"]
            sp = d.textlength(" ", font=fo)
            widths = [d.textlength(p, font=fo) for p in parts]
            total = sum(widths) + sp * (len(parts) - 1)
            x = W / 2 - total / 2
            pop = 0.85 + 0.15 * ease_back((t - a) / 0.18)
            y = 1460
            for p, w_, wd in zip(parts, widths, [w for w in ch if w[0] != "…"] or ch):
                active = wd[1] - 0.05 <= t
                col = YEL if active and t < wd[2] + 0.25 else WHITE
                f2 = font(F_BLACK, int(70 * pop))
                stroke_text(d, (x + w_ / 2, y), p, f2, col, sw=7)
                x += w_ + sp
            return


def red_circle(d, center, r, p, col=RED, w=9):
    if p <= 0:
        return
    (cx, cy) = (center[0] / SS, center[1] / SS)
    r = r * 1.0
    pts = []
    n = int(60 * p) + 2
    for i in range(n):
        a = -1.9 + (i / 60) * 2 * math.pi * 1.08
        rr = r * (1 + 0.06 * math.sin(i * 0.4))
        pts.append((cx + rr * 1.25 * math.cos(a), cy + rr * 0.75 * math.sin(a)))
    d.line(pts, fill=col, width=w, joint="curve")


def pip_lea(t, size=330):
    """Small inset: Lea watching Jonas get caught, then looking at the teacher."""
    im = Image.new("RGB", (size * SS, size * SS), (70, 74, 94))
    d = ImageDraw.Draw(im)
    c = Cam(d, z=size / 330, fx=0, fy=0)
    c.rect(0, 250, 330, 330, fill=(54, 56, 70))
    c.rect(-20, 30, 120, 160, fill=(30, 52, 44), r=6)
    t_look = word_t("sehe", after=T_JONAS) + 0.35
    kk = ease_io((t - t_look) / 0.18)
    look = (lerp(-1.0, 0.0, kk), lerp(0.75, -0.1, kk))
    person(c, 165, 165, 105, "lea", look=look, expr="wide", t=t, head_dx=-0.07 * (1 - kk))
    im = im.resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=36, fill=255)
    out = Image.new("RGBA", (size + 16, size + 16), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle([0, 0, size + 15, size + 15], radius=44, fill=YEL)
    out.paste(im, (8, 8), mask)
    return out


def countdown(t):
    left = 40 * 60 - int(t)
    return f"{left // 60:02d}:{left % 60:02d}"


def overlays(im, t, info, i):
    d = ImageDraw.Draw(im)
    name, = (scene_at(t)[1],)
    if name == "hook":
        chip(d, W / 2, 215, "ABITUR BIO  ·  NOCH " + countdown(t), size=30, anchor="m", bg=(255, 255, 255), fg=INK)
        tz = word_t("muss") + 0.45
        if t > tz:
            msg = "Und ich war nicht der Einzige, der es sah …"
            nn = int(clamp01((t - tz) / 0.8) * len(msg))
            stroke_text(d, (W / 2, 572), msg[:nn], font(F_BODY, 40), YEL, sw=5)
        headline(d, 345, "ER SPICKT. ICH SEHE ES.", -0.3, t, size=58, per=0.012)
        if t > word_t("wusste") - 0.15:
            headline(d, 465, "WAS MUSS ICH TUN?", word_t("wusste") - 0.15, t, size=66, box=RED)
        for (x, y), label, t0 in (((300, 1035), "JONAS", 1.5), ((890, 868), "LEA", 2.8)):
            if t > t0:
                a = ease_back((t - t0) / 0.3)
                chip(d, x, y - 40 * a + 40, label, size=int(26 * max(a, 0.2)), anchor="m", bg=YEL, fg=INK)
    elif name == "jonas":
        chip(d, 60, 215, "JONAS · 18", size=32, bg=YEL)
        chip(d, 610, 215, "NOCH " + countdown(t), size=28, bg=(255, 255, 255))
        if "ring" in info:
            ctr, r, p = info["ring"]
            red_circle(d, ctr, r, p)
            if p > 0.6:
                stroke_text(d, (ctr[0] / SS - 30, ctr[1] / SS - r * 1.05), "Spickzettel", font(F_HAND, 64), RED, sw=5, sf=WHITE)
        tp = word_t("gesehen") + 0.25
        if t > tp:
            a = ease_back((t - tp) / 0.35)
            if a > 0.02:
                pip = pip_lea(t)
                pw = max(2, int(pip.width * a))
                pip = pip.resize((pw, pw), Image.LANCZOS)
                cx_, cy_ = 198, 770
                im.paste(pip, (int(cx_ - pw / 2), int(cy_ - pw / 2)), pip)
                if a > 0.6:
                    chip(d, 22, cy_ + 205, "LEA HAT ES MITBEKOMMEN.", size=24, anchor="l", bg=YEL)
        tg = word_t("sehe", after=T_JONAS) - 0.1
        if t > tg:
            a = ease_back((t - tg) / 0.3)
            fo = font(F_HEAD, int(110 * (2.2 - 1.2 * a)))
            txt = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
            dt = ImageDraw.Draw(txt)
            dt.rounded_rectangle([140, 110, 940, 290], radius=20, outline=RED, width=12)
            dt.text((540, 200), "ERWISCHT.", font=font(F_HEAD, 96), fill=RED, anchor="mm")
            txt = txt.rotate(-7, resample=Image.BICUBIC)
            s = 2.2 - 1.2 * a
            txt = txt.resize((int(W * s), int(400 * s)), Image.BICUBIC)
            al = txt.getchannel("A").point(lambda v: int(v * clamp01(a * 1.3)))
            txt.putalpha(al)
            im.paste(txt, (int(W / 2 - txt.width / 2), int(420 - txt.height / 2)), txt)
    elif name == "flash":
        chip(d, 60, 215, "RÜCKBLENDE  ·  03:12 UHR", size=30, bg=(235, 235, 235))
        if t > word_t("Arzt") - 0.1:
            headline(d, 470, "ER WILL ARZT WERDEN.", word_t("Arzt") - 0.1, t, size=54, box=(30, 32, 40))
    elif name == "lea":
        chip(d, 60, 215, "LEA · 18", size=32, bg=YEL)
        chip(d, 610, 215, "NOCH " + countdown(t), size=28, bg=(255, 255, 255))
        ta = word_t("alles") - 0.1
        if t > ta:
            headline(d, 470, "SIE HAT ALLES GESEHEN.", ta, t, size=54, box=(30, 32, 40))
        tm = word_t("mich") - 0.05
        if t > tm:
            headline(d, 572, "… UND MICH.", tm, t, size=60, box=RED)
    elif name == "dilemma":
        tt = t
        cc = Image.new("RGBA", (300 * SS, 300 * SS), (0, 0, 0, 0))
        beat = 1 + 0.06 * max(0, 1 - ((t - T_DIL) % 0.5) / 0.15)
        wall_clock(Cam(ImageDraw.Draw(cc), fx=0, fy=0), 150, 150, 120, tt)
        cc = cc.resize((int(300 * beat), int(300 * beat)), Image.LANCZOS)
        im.paste(cc, (int(540 - cc.width / 2), int(330 - cc.height / 2)), cc)
        if t > word_t("Lasse") - 0.1:
            headline(d, 560, "IHN LAUFEN LASSEN?", word_t("Lasse") - 0.1, t, size=62)
        if t > word_t("Regeln") - 0.1:
            headline(d, 680, "REGELN FÜR ALLE?", word_t("Regeln") - 0.1, t, size=66, box=RED)
    elif name == "cta":
        lt = t - T_CTA
        a = ease_back(lt / 0.4)
        if a > 0:
            fo = font(F_HEAD, int(84 * max(a, 0.1)))
            stroke_text(d, (540, 470), "WAS HÄTTEST", fo, WHITE, sw=0)
            stroke_text(d, (540, 580), "DU GETAN?", fo, YEL, sw=0)
        opts = [("A", "Jonas melden", word_t("A", after=T_CTA), (232, 64, 70)),
                ("B", "Wegschauen", word_t("B", after=T_CTA), (64, 150, 232)),
                ("C", "Zettel weg, nicht melden", word_t("C", after=T_CTA), (60, 190, 120))]
        for k, (letter, label, t0, col) in enumerate(opts):
            p = ease_back((t - t0 + 0.1) / 0.35)
            if p <= 0:
                continue
            y = 790 + k * 165
            x0 = lerp(-700, 110, min(p, 1.05))
            d.rounded_rectangle([x0, y - 64, x0 + 860, y + 64], radius=32, fill=(32, 34, 44), outline=col, width=5)
            d.ellipse([x0 + 22, y - 46, x0 + 114, y + 46], fill=col)
            d.text((x0 + 68, y), letter, font=font(F_HEAD, 50), fill=WHITE, anchor="mm")
            d.text((x0 + 150, y), label, font=font(F_BODY, 54), fill=WHITE, anchor="lm")
        t5 = word_t("Schreib") - 0.15
        if t > t5:
            p = ease_back((t - t5) / 0.4)
            pulse = 1 + 0.035 * math.sin((t - t5) * 6)
            s = p * pulse
            bw, bh = 820 * s, 170 * s
            cx, cy = 520, 1375
            d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], radius=40 * s, fill=YEL)
            d.polygon([(cx + bw / 2 - 120 * s, cy + bh / 2 - 2), (cx + bw / 2 - 30 * s, cy + bh / 2 + 60 * s), (cx + bw / 2 - 50 * s, cy + bh / 2 - 2)], fill=YEL)
            d.text((cx, cy - 32 * s), "Schreib deinen Buchstaben", font=font(F_BLACK, int(50 * max(s, 0.1))), fill=INK, anchor="mm")
            d.text((cx, cy + 36 * s), "in die Kommentare!", font=font(F_BLACK, int(50 * max(s, 0.1))), fill=INK, anchor="mm")
        t6 = VO_END + 0.3
        if t > t6:
            a2 = clamp01((t - t6) / 0.5)
            col = mix((12, 13, 18), (190, 192, 204), a2)
            d.text((540, 1590), "Und was denkt Lea jetzt", font=font(F_BODY, 42), fill=col, anchor="mm")
            d.text((540, 1645), "über ihren Lehrer?", font=font(F_BODY, 42), fill=col, anchor="mm")
    subtitles(d, t)


# ------------------------------------------------------------------ frame
@lru_cache(maxsize=1)
def punch_times():
    return [word_t("erwischt"), word_t("Jonas"), word_t("Arzt"), word_t("Lea", after=T_LEA),
            word_t("alles"), word_t("Regeln"), word_t("getan")]


def punch(t):
    """Short zoom kicks on key words + camera shake when Jonas is caught."""
    p = 0.0
    for tk in punch_times():
        dt = t - tk + 0.03
        if 0 <= dt < 0.6:
            p = max(p, 0.055 * ease_out(dt / 0.06) * (1 - ease_io((dt - 0.06) / 0.5)))
    sx = sy = 0.0
    ts = word_t("sehe", after=T_JONAS) - 0.1
    if 0 <= t - ts < 0.45:
        amp = 14 * (1 - (t - ts) / 0.45)
        sx, sy = amp * math.sin(t * 90), amp * math.cos(t * 77)
        p = max(p, 0.03)
    return p, sx, sy


def render_frame(i):
    t = i / FPS
    s0, name = scene_at(t)
    lt = t - s0
    im = Image.new("RGB", (W * SS, H * SS))
    d = ImageDraw.Draw(im)
    fn = {"hook": lambda: scene_hook(im, d, t), "jonas": lambda: scene_jonas(im, d, t, lt),
          "flash": lambda: scene_flash(im, d, t, lt), "lea": lambda: scene_lea(im, d, t, lt),
          "dilemma": lambda: scene_dilemma(im, d, t, lt), "cta": lambda: scene_cta(im, d, t, lt)}[name]
    info = fn() or {}
    im = im.resize((W, H), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    if "spots" in info:
        a *= spot_mask(info["spots"])
    if name == "hook":
        a[:640] *= np.linspace(0.35, 1.0, 640, dtype=np.float32)[:, None, None]
    if info.get("shadow", 0) > 0:
        a *= 1 - 0.62 * shadow_mask(info["shadow"])
    if info.get("freeze", 0) > 0:  # cold, slightly desaturated freeze frame
        g = a.mean(axis=2, keepdims=True)
        k = 0.45 * info["freeze"]
        a = a * (1 - k) + g * k
        a *= np.array([0.94, 0.98, 1.08], np.float32)
    if "desat" in info:
        g = a.mean(axis=2, keepdims=True)
        a = a * (1 - info["desat"]) + g * info["desat"]
        a *= np.array([1.06, 1.0, 0.9], np.float32)
        lx, ly = info["lamp"][0] / SS, info["lamp"][1] / SS
        glow = np.exp(-(((_xx - lx) ** 2 + (_yy - ly) ** 2) / (2 * 260 ** 2)))
        glow = np.asarray(Image.fromarray((glow * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32)[..., None] / 255
        a += glow * np.array([60, 48, 30], np.float32)
        a *= 0.94 + 0.04 * math.sin(t * 23) * math.sin(t * 7)
    if "red" in info:
        a = a * (1 - info["red"] * 0.35) + np.array([180, 20, 30], np.float32) * info["red"] * 0.35 * (1 - vignette())
    if name != "cta":
        a *= vignette()
        a += grain(i, 9 if name == "flash" else 4)
    # quick flash on scene cuts
    for cut in (T_JONAS, T_FLASH, T_LEA, T_DIL):
        if 0 <= t - cut < 0.12:
            a = a * 0.5 + 255 * 0.5 * (1 - (t - cut) / 0.12) + a * 0.5 * ((t - cut) / 0.12)
    if 0 <= t - T_CTA < 0.1:
        a *= (t - T_CTA) / 0.1
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    p_amt, sx, sy = punch(t)
    if p_amt > 0.002 or sx or sy:
        cw, ch = W / (1 + p_amt), H / (1 + p_amt)
        x0 = (W - cw) / 2 + sx
        y0 = (H - ch) / 2 + sy
        im = im.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)
    overlays(im, t, info, i)
    return im.tobytes()


# ------------------------------------------------------------------ audio
SR = 44100


def build_sfx(path):
    """Diegetic sound only (no music), built from real CC0 recordings in sfx/ (see sfx/CREDITS.md)."""
    n = int(TOTAL * SR) + SR
    out = np.zeros(n, np.float32)
    t_all = np.arange(n) / SR
    SFX = HERE / "sfx"

    def load(name):
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(SFX / name), "-ac", "1", "-ar", str(SR),
                              "-f", "f32le", "-"], capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.float32).copy()

    def rms_to(x, target):
        return x * (target / (np.sqrt(np.mean(x ** 2)) + 1e-9))

    def peak_to(x, target):
        return x * (target / (np.abs(x).max() + 1e-9))

    def lowpass(x, hi):
        X = np.fft.rfft(x)
        f = np.fft.rfftfreq(len(x), 1 / SR)
        X *= 1 / (1 + (f / hi) ** 4)
        return np.fft.irfft(X, len(x)).astype(np.float32)

    def bed(x, t0, t1, fade=0.25):
        """Place a looping bed between t0 and t1 with short fades."""
        a, b = int(t0 * SR), min(n, int(t1 * SR))
        m = b - a
        if m <= 0:
            return
        reps = int(np.ceil(m / len(x)))
        seg = np.tile(x, reps)[:m].copy()
        fl = min(int(fade * SR), m // 2)
        if fl > 0:
            seg[:fl] *= np.linspace(0, 1, fl)
            seg[-fl:] *= np.linspace(1, 0, fl)
        out[a:b] += seg

    def add(sig, t, g=1.0):
        a = int(t * SR)
        b = min(n, a + len(sig))
        if 0 <= a < n:
            out[a:b] += sig[: b - a] * g

    room = rms_to(load("room.mp3"), 0.0045)
    night = rms_to(load("night.mp3"), 0.004)
    clock = peak_to(load("clock_room.mp3"), 0.16)        # ticks land on whole seconds
    tick, tock = load("tick.wav"), load("tock.wav")
    pk = max(np.abs(tick).max(), np.abs(tock).max())
    tick, tock = tick / pk, tock / pk
    pen_a = rms_to(load("pen_a.mp3"), 0.006)
    pen_b = rms_to(load("pen_b.mp3"), 0.0035)
    heart = peak_to(load("heart.wav"), 0.32)
    rustle = peak_to(load("rustle.wav"), 0.08)
    pages = peak_to(load("pages.wav"), 0.06)
    glass = peak_to(load("glass.wav"), 0.12)

    caught = word_t("gesehen")
    t_see = word_t("Lea", after=T_LEA)
    # room tone in the classroom (incl. a quiet tail under the question at the end)
    bed(room, 0, T_FLASH + 0.15)
    bed(room, T_LEA - 0.15, TOTAL, fade=0.6)
    # wall clock: real recording, 1 tick per second; quieter + muffled at night; doubles in the dilemma
    bed(clock, 0, T_FLASH + 0.1, fade=0.05)
    bed(lowpass(clock, 1500) * 0.55, T_FLASH, T_LEA, fade=0.05)
    bed(clock, T_LEA, T_DIL, fade=0.05)
    k, tt = 0, T_DIL - (T_DIL % 0.5)
    while tt < T_CTA:
        if tt >= T_DIL:
            g = lerp(0.18, 0.4, (tt - T_DIL) / (T_CTA - T_DIL))
            add(tick if k % 2 == 0 else tock, tt - 0.01, g)
        tt += 0.5
        k += 1
    # pens on paper: Jonas close, others further away
    bed(pen_a, 0, T_JONAS + 0.1, fade=0.3)
    bed(pen_b, 0, T_FLASH, fade=0.3)
    bed(pen_a[int(4 * SR):], T_JONAS, caught - 0.3, fade=0.15)    # Jonas writes until he is caught
    t_me = word_t("mich")
    bed(pen_b[int(10 * SR):] * 0.8, T_LEA, t_me + 0.1, fade=0.15)   # the room falls silent when she looks at him
    bed(pen_a[int(9 * SR):], T_LEA, t_see - 0.6, fade=0.12)       # Lea writes, then stops
    # paper
    add(pages, 2.2, 1.0)
    add(rustle, caught + 0.02, 0.8)            # he flinches, paper moves
    add(rustle * 0.6, t_see - 0.55, 0.7)       # Lea lifts her head, sleeve on the paper
    # heartbeat: Jonas caught, and under the dilemma
    bed(heart, caught + 0.2, T_FLASH + 0.1, fade=0.3)
    bed(heart * 0.8, t_me, T_CTA, fade=0.2)
    # night: quiet bedroom, distant clock, glass set down
    bed(night, T_FLASH - 0.05, T_LEA + 0.05, fade=0.3)
    add(glass, T_FLASH + 1.75 - np.argmax(np.abs(glass)) / SR, 1.0)
    out = np.clip(out, -1, 1)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((out * 32767).astype(np.int16).tobytes())


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        st = BUILD / "stills"
        st.mkdir(exist_ok=True)
        for s in sys.argv[2:]:
            i = int(float(s) * FPS)
            Image.frombytes("RGB", (W, H), render_frame(i)).save(st / f"f_{float(s):05.2f}.png")
            print("wrote", st / f"f_{float(s):05.2f}.png")
        return
    sfx = BUILD / "sfx.wav"
    build_sfx(sfx)
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(HERE / "voiceover.mp3"), "-i", str(sfx),
           "-filter_complex",
           "[1:a]aresample=44100,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,volume=1.6[vo];"
           "[2:a]volume=1.0[fx];[vo][fx]amix=inputs=2:normalize=0:duration=longest,"
           "alimiter=limit=0.95,apad[a]",
           "-map", "0:v", "-map", "[a]", "-t", f"{TOTAL:.3f}",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-profile:v", "high",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(OUT)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for k, fr in enumerate(pool.imap(render_frame, range(NFRAMES), chunksize=4)):
            proc.stdin.write(fr)
            if k % 150 == 0:
                print(f"frame {k}/{NFRAMES}", flush=True)
    proc.stdin.close()
    proc.wait()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
