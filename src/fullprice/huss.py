"""Render huss-weihnachtsmarkt.mp4 – faceless story clip for the "Huss Huss" trend.

Story (HUSS = moment the trend sound's "HUSS!" must land, default 5.0 s):
  A  0 .. HUSS        Snowy city at night, everybody queues BY CAR to the glowing
                      Christmas market. "In dieser Stadt fahren alle mit dem Auto
                      zum Weihnachtsmarkt … außer mir."
  B  HUSS .. +5       Hard cut: me in the night bus, sunglasses drop, Glühwein
                      cheers, ticket 2,90 €.
  C  +5 .. +10.5      "Währenddessen bei den anderen": police check, blue lights,
                      breathalyzer 0,6 ‰, stamp 500 € + 2 Punkte + 1 Monat
                      Fahrverbot; the night bus passes, I wave.
  D  +10.5 .. +14.5   "Rechne selbst": Nachtbus 2,90 € vs. Auto 500 € + Fahrverbot,
                      "Mehr in TEIL 2 → Profil".

Drawn at 2x and downsampled (anti-aliasing), additive glow layer for lights,
falling snow. Silent audio track: the trend sound is added in the TikTok app.

    python3 huss.py                    # -> ../../huss-weihnachtsmarkt.mp4
    HUSS_AT=4.2 python3 huss.py        # move the punchline
    python3 huss.py preview 1 4 6 12 17
"""
import math
import os
import random
import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "fonts"
OUT = ROOT / os.environ.get("HUSS_OUT", "huss-weihnachtsmarkt.mp4")
STILLS = ROOT / "build" / "fullprice" / "huss" / "stills"
W, H, FPS, S = 1080, 1920, 30, 2
HUSS = float(os.environ.get("HUSS_AT", "2.5"))
T_B, T_C, T_D = HUSS, HUSS + 5.0, HUSS + 10.5
DUR = HUSS + 14.5

F_HEAD = str(FONTS / "Unbounded_900Black.ttf")
F_HEAD_B = str(FONTS / "Unbounded_700Bold.ttf")
F_HAND = str(FONTS / "Caveat_700Bold.ttf")
F_BODY = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_BODY_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_MONO_B = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf"

WHITE = (255, 255, 255)
INK = (22, 22, 30)
YELLOW = (255, 214, 10)
GOLD = (255, 196, 70)
RED = (232, 44, 52)
GREEN = (40, 190, 110)
TEAL = (24, 168, 152)
SKIN = (240, 200, 170)
BEANIE = (210, 40, 52)
BULBS = [(255, 214, 10), (255, 90, 120), (90, 200, 255), (140, 255, 160), (255, 150, 60)]
ROAD_Y = 1470          # wheel baseline, near lane
FAR_Y = 1345           # wheel baseline, far lane


@lru_cache(maxsize=None)
def font(path, size):
    return ImageFont.truetype(path, int(size))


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


def mix(a, b, t):
    t = clamp01(t)
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Pen:
    """ImageDraw wrapper: takes 1080x1920 coordinates, applies an optional zoom
    (x*z+ox, y*z+oy) and draws at `k` scale (supersampling)."""

    def __init__(self, img, k=S, z=1.0, ox=0.0, oy=0.0):
        self.img, self.k, self.z, self.ox, self.oy = img, k, z, ox, oy
        self.d = ImageDraw.Draw(img)

    def zoomed(self, z, ox, oy):
        return Pen(self.img, self.k, z, ox, oy)

    def _x(self, x):
        return (x * self.z + self.ox) * self.k

    def _y(self, y):
        return (y * self.z + self.oy) * self.k

    def _l(self, v):
        return v * self.z * self.k

    def _b(self, box):
        x0, y0, x1, y1 = box
        return [self._x(x0), self._y(y0), self._x(x1), self._y(y1)]

    def rect(self, x0, y0, x1, y1, fill=None, r=0, outline=None, width=0):
        if r:
            self.d.rounded_rectangle(self._b([x0, y0, x1, y1]), self._l(r), fill=fill,
                                     outline=outline, width=int(self._l(width)))
        else:
            self.d.rectangle(self._b([x0, y0, x1, y1]), fill=fill, outline=outline, width=int(self._l(width)))

    def ell(self, cx, cy, rx, ry=None, fill=None, outline=None, width=0):
        ry = rx if ry is None else ry
        self.d.ellipse(self._b([cx - rx, cy - ry, cx + rx, cy + ry]), fill=fill, outline=outline,
                       width=int(self._l(width)))

    def poly(self, pts, fill):
        self.d.polygon([(self._x(x), self._y(y)) for x, y in pts], fill=fill)

    def line(self, pts, fill, width):
        self.d.line([(self._x(x), self._y(y)) for x, y in pts], fill=fill, width=max(1, int(self._l(width))),
                    joint="curve")

    def arc(self, box, a0, a1, fill, width):
        self.d.arc(self._b(box), a0, a1, fill=fill, width=int(self._l(width)))

    def chord(self, box, a0, a1, fill):
        self.d.chord(self._b(box), a0, a1, fill=fill)

    def text(self, x, y, s, path, size, fill, anchor="mt", stroke=0, sfill=(0, 0, 0)):
        self.d.text((self._x(x), self._y(y)), s, font=font(path, max(1, self._l(size))), fill=fill, anchor=anchor,
                    stroke_width=int(self._l(stroke)), stroke_fill=sfill)

    def tw(self, s, path, size):
        b = self.d.textbbox((0, 0), s, font=font(path, max(1, self._l(size))))
        return (b[2] - b[0]) / (self.z * self.k)


ZOOM = (1.2, -108, -136)   # world zoom for the outdoor scenes: road bottom 1530 -> ~1700


# ------------------------------------------------------------------ static layers
@lru_cache(maxsize=None)
def gradient(top, bottom, y_end=1.0):
    h = H * S
    k = np.clip(np.arange(h) / (h * y_end), 0, 1)[:, None]
    col = np.array(top)[None, :] * (1 - k) + np.array(bottom)[None, :] * k
    arr = np.repeat(col[:, None, :], W * S, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")


RNG = random.Random(11)
STARS = [(RNG.uniform(0, W), RNG.uniform(480, 1100), RNG.uniform(1.5, 3.2), RNG.uniform(0, 6)) for _ in range(70)]
SNOW = [(RNG.uniform(0, W), RNG.uniform(0, H), RNG.uniform(60, 170), RNG.uniform(2.5, 7), RNG.uniform(0, 6))
        for _ in range(130)]


def make_skyline(seed, base, hmin, hmax, col, win_col, wmin=70, wmax=150):
    r = random.Random(seed)
    out, x = [], -40
    while x < W + 60:
        w = r.uniform(wmin, wmax)
        h = r.uniform(hmin, hmax)
        wins = [(x + 14 + i * 26, base - h + 20 + j * 34) for i in range(int((w - 20) / 26))
                for j in range(int((h - 40) / 34)) if r.random() < 0.35]
        out.append((x, w, h, wins))
        x += w + r.uniform(4, 16)
    return base, col, win_col, out


SKY_FAR = make_skyline(1, 1300, 160, 380, (40, 36, 82), (120, 100, 140))
SKY_NEAR = make_skyline(2, 1300, 90, 230, (28, 26, 60), (255, 200, 120), 90, 170)


def draw_skyline(p, sk, shift=0.0):
    base, col, wcol, blds = sk
    for x, w, h, wins in blds:
        x2 = x - shift
        p.rect(x2, base - h, x2 + w, base, fill=col)
        for wx, wy in wins:
            p.rect(wx - shift, wy, wx - shift + 12, wy + 16, fill=wcol)


def draw_stars(p, t):
    for x, y, r, ph in STARS:
        tw = 0.55 + 0.45 * math.sin(t * 2.5 + ph)
        p.ell(x, y, r * tw + 0.6, fill=mix((40, 40, 90), WHITE, 0.4 + 0.6 * tw))


def draw_snow(p, t, alpha=1.0):
    for x, y0, v, r, ph in SNOW:
        y = (y0 + v * t) % (H + 40) - 20
        x2 = (x + 22 * math.sin(t * 1.3 + ph)) % W
        c = mix((120, 130, 170), (240, 244, 255), alpha * (0.5 + r / 14))
        p.ell(x2, y, r * 0.55, fill=c)


def draw_road(p, y0=1300, y1=1530):
    p.rect(0, y0, W, y0 + 22, fill=(70, 72, 96))
    p.rect(0, y0 + 22, W, y1, fill=(38, 40, 56))
    for x in range(-40, W + 80, 150):
        p.rect(x, (y0 + y1) / 2 + 8, x + 80, (y0 + y1) / 2 + 18, fill=(200, 200, 210))
    p.rect(0, y1, W, H, fill=(205, 214, 238))
    for i in range(12):   # snow banks
        p.ell(i * 100 + 30, y1 + 6, 80, 26, fill=(225, 232, 250))


# ------------------------------------------------------------------ characters
def car(p, g, x, y, col, t, face=1, driver=None, lights=True, scale=1.0, open_window=False):
    s = scale

    def X(v):
        return x + v * s * face

    def Y(v):
        return y + v * s
    p.rect(min(X(-125), X(125)), Y(-100), max(X(-125), X(125)), Y(-30), fill=col, r=30 * s)
    p.rect(min(X(-72), X(60)), Y(-160), max(X(-72), X(60)), Y(-90), fill=col, r=30 * s)
    glass = (150, 190, 230)
    p.rect(min(X(-58), X(-8)), Y(-148), max(X(-58), X(-8)), Y(-98), fill=glass, r=10 * s)
    if not open_window:
        p.rect(min(X(2), X(48)), Y(-148), max(X(2), X(48)), Y(-98), fill=glass, r=10 * s)
    else:
        p.rect(min(X(2), X(48)), Y(-148), max(X(2), X(48)), Y(-98), fill=(30, 30, 44), r=10 * s)
    if driver:
        hx, hy = X(26), Y(-118)
        p.ell(hx, hy, 22 * s, fill=SKIN)
        p.chord([hx - 23 * s, hy - 28 * s, hx + 23 * s, hy + 6 * s], 180, 360, fill=driver)
        if open_window:   # sad face
            p.arc([hx - 10 * s, hy + 6 * s, hx + 10 * s, hy + 18 * s], 200, 340, fill=INK, width=3 * s)
    for wx in (-72, 72):
        cx = X(wx)
        p.ell(cx, Y(-30), 32 * s, fill=(26, 26, 34))
        p.ell(cx, Y(-30), 14 * s, fill=(150, 150, 165))
        a = -x / (32 * s)
        p.line([(cx, Y(-30)), (cx + 12 * s * math.cos(a), Y(-30) + 12 * s * math.sin(a))], (90, 90, 100), 4 * s)
    p.ell(X(118), Y(-72), 11 * s, 9 * s, fill=(255, 240, 170) if lights else (120, 120, 120))
    p.ell(X(-120), Y(-72), 8 * s, fill=(230, 40, 40))
    if lights and g is not None:
        g.poly([(X(118), Y(-80)), (X(330), Y(-120)), (X(330), Y(-10)), (X(118), Y(-64))], fill=(120, 110, 70))
        g.ell(X(118), Y(-72), 26 * s, fill=(255, 230, 150))
        g.ell(X(-120), Y(-72), 22 * s, fill=(200, 30, 30))


def me(p, x, y, t, scale=1.0, shades=0.0, grin=False, wave=None):
    """Me: red beanie with pompom, glasses, teal hoodie. (x, y) = head centre."""
    s = scale
    p.rect(x - 120 * s, y + 85 * s, x + 120 * s, y + 360 * s, fill=TEAL, r=70 * s)
    p.rect(x - 40 * s, y + 88 * s, x + 40 * s, y + 120 * s, fill=(18, 130, 118), r=14 * s)
    p.ell(x, y, 82 * s, fill=SKIN)
    p.chord([x - 86 * s, y - 98 * s, x + 86 * s, y + 46 * s], 180, 360, fill=BEANIE)
    p.rect(x - 88 * s, y - 34 * s, x + 88 * s, y - 8 * s, fill=(240, 240, 245), r=12 * s)
    p.ell(x, y - 104 * s, 20 * s, fill=WHITE)
    gy = y + 14 * s
    for gx in (x - 34 * s, x + 34 * s):
        p.ell(gx, gy, 26 * s, 22 * s, outline=INK, width=6 * s)
    p.line([(x - 8 * s, gy), (x + 8 * s, gy)], INK, 6 * s)
    if shades > 0:
        sy = gy - 220 * s * (1 - ease_out(shades))
        p.poly([(x - 70 * s, sy - 20 * s), (x + 70 * s, sy - 20 * s), (x + 64 * s, sy + 20 * s),
                (x + 10 * s, sy + 18 * s), (x, sy + 4 * s), (x - 10 * s, sy + 18 * s), (x - 64 * s, sy + 20 * s)],
               fill=(15, 15, 20))
        p.line([(x - 50 * s, sy - 10 * s), (x - 30 * s, sy - 10 * s)], (90, 90, 110), 4 * s)
    if grin:
        p.chord([x - 34 * s, y + 22 * s, x + 34 * s, y + 66 * s], 0, 180, fill=INK)
        p.rect(x - 26 * s, y + 43 * s, x + 26 * s, y + 50 * s, fill=WHITE)
    else:
        p.line([(x - 20 * s, y + 46 * s), (x + 20 * s, y + 46 * s)], INK, 6 * s)
    if wave is not None:
        a = math.sin(wave * 12) * 0.35
        hx, hy = x - 150 * s + 30 * s * a, y - 30 * s
        p.line([(x - 95 * s, y + 140 * s), (hx, hy)], TEAL, 34 * s)
        p.ell(hx, hy, 22 * s, fill=SKIN)


def mug(p, g, x, y, t, s=1.0):
    p.rect(x - 42 * s, y - 60 * s, x + 42 * s, y + 34 * s, fill=(200, 36, 48), r=14 * s)
    p.arc([x + 26 * s, y - 42 * s, x + 70 * s, y + 10 * s], 270, 90, (200, 36, 48), 11 * s)
    p.ell(x, y - 62 * s, 38 * s, 10 * s, fill=(110, 20, 30))
    p.rect(x - 42 * s, y - 20 * s, x + 42 * s, y - 6 * s, fill=(255, 255, 255))
    for k in range(3):
        pts = [(x - 22 * s + k * 22 * s + 9 * s * math.sin(t * 3 + j * 0.8 + k), y - 80 * s - j * 18 * s)
               for j in range(5)]
        p.line(pts, (200, 204, 220), 5 * s)
    if g is not None:
        g.ell(x, y - 60 * s, 40 * s, fill=(90, 40, 30))


# ------------------------------------------------------------------ overlays
def textbox(p, lines, top=240, size=56, appear=1.0):
    """lines: list of (text, colour). White TikTok-style caption box."""
    if not lines:
        return
    lh = size * 1.32
    ws = [p.tw(s, F_BODY, size) for s, _ in lines]
    bw = max(ws) + 76
    sc = 0.9 + 0.1 * ease_back(appear)
    p.rect(W / 2 - bw / 2 * sc, top - 28, W / 2 + bw / 2 * sc, top + lh * len(lines) + 10, fill=WHITE, r=28)
    for i, (s, c) in enumerate(lines):
        p.text(W / 2, top + i * lh, s, F_BODY, size, c)


@lru_cache(maxsize=None)
def stamp_img(lines, color, size, bg=True):
    f = font(F_HEAD, size * S)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    lh = int(size * S * 1.2)
    w = max(tmp.textbbox((0, 0), s, font=f)[2] for s in lines) + 80 * S
    h = lh * len(lines) + 56 * S
    im = Image.new("RGBA", (w + 20 * S, h + 20 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10 * S, 10 * S, w + 10 * S, h + 10 * S], 22 * S,
                        fill=(255, 255, 255, 240) if bg else None, outline=color + (255,), width=12 * S)
    for i, s in enumerate(lines):
        d.text(((w + 20 * S) / 2, 38 * S + i * lh), s, font=f, fill=color + (255,), anchor="mt")
    return im


def slam(canvas, st, cx, cy, angle, a):
    if a <= 0:
        return
    sc = 1 + 0.9 * (1 - ease_out(a / 0.16))
    im = st.rotate(angle, resample=Image.BICUBIC, expand=True)
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BICUBIC)
    if a < 0.16:
        im.putalpha(im.getchannel("A").point(lambda v: int(v * clamp01(a / 0.16))))
    canvas.alpha_composite(im, (int(cx * S - im.width / 2), int(cy * S - im.height / 2)))


def pill(p, y, s, a, bg=YELLOW, fg=INK, size=42):
    if a <= 0:
        return
    q = ease_back(a / 0.35)
    tw = p.tw(s, F_HEAD_B, size)
    yy = y + (1 - q) * 70
    p.rect(W / 2 - tw / 2 - 36, yy, W / 2 + tw / 2 + 36, yy + size * 2, fill=bg, r=size)
    p.text(W / 2, yy + size * 0.45, s, F_HEAD_B, size, fg)


# ------------------------------------------------------------------ scenes
def scene_city(c, p, g, t):
    pan = 60 * ease_io(t / HUSS)
    c.alpha_composite(gradient((12, 14, 42), (70, 44, 96), 0.68))
    draw_stars(p, t)
    P = p
    p, g = p.zoomed(*ZOOM), g.zoomed(*ZOOM)
    # moon
    p.ell(870 - pan * 0.1, 640, 62, fill=(255, 244, 214))
    p.ell(892 - pan * 0.1, 625, 56, fill=(30, 28, 70))
    g.ell(860 - pan * 0.1, 645, 120, fill=(70, 66, 60))
    draw_skyline(p, SKY_FAR, pan * 0.2)
    draw_skyline(p, SKY_NEAR, pan * 0.45)
    # Christmas market (right half)
    mx = 690 - pan
    # tree
    for i, (w_, y_) in enumerate([(230, 1290), (190, 1190), (150, 1095), (105, 1005)]):
        p.poly([(mx - w_, y_), (mx, y_ - 170), (mx + w_, y_)], fill=(22, 110 - i * 6, 72))
    p.rect(mx - 18, 1290, mx + 18, 1310, fill=(80, 50, 30))
    star_r = 26 + 3 * math.sin(t * 5)
    pts = [(mx + star_r * (1 if k % 2 == 0 else 0.45) * math.cos(-math.pi / 2 + k * math.pi / 5),
            845 + star_r * (1 if k % 2 == 0 else 0.45) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    p.poly(pts, fill=YELLOW)
    g.ell(mx, 845, 70, fill=(140, 120, 40))
    rb = random.Random(4)
    for k in range(34):
        yy = rb.uniform(900, 1280)
        half = 230 * (yy - 850) / 440 * 0.95
        xx = mx + rb.uniform(-half, half)
        on = (k + int(t * 5)) % 4 != 0
        col = BULBS[k % 5] if on else (60, 70, 60)
        p.ell(xx, yy, 7, fill=col)
        if on:
            g.ell(xx, yy, 18, fill=tuple(v // 2 for v in col))
    # stalls
    for sx in (mx - 225, mx + 225):
        p.rect(sx - 78, 1190, sx + 78, 1305, fill=(78, 48, 34))
        p.poly([(sx - 96, 1195), (sx, 1120), (sx + 96, 1195)], fill=(190, 40, 52))
        for k in range(4):
            p.poly([(sx - 96 + k * 48, 1195), (sx - 72 + k * 48, 1195), (sx - 84 + k * 48, 1214)], fill=WHITE)
        p.rect(sx - 56, 1224, sx + 56, 1272, fill=(255, 200, 110))
        g.rect(sx - 74, 1210, sx + 74, 1290, fill=(120, 80, 30))
    # arch + sign
    for px in (mx - 300, mx + 300):
        p.rect(px - 11, 1010, px + 11, 1305, fill=(90, 62, 44))
    p.rect(mx - 290, 975, mx + 290, 1046, fill=(110, 28, 38), r=18, outline=GOLD, width=5)
    p.text(mx, 994, "WEIHNACHTSMARKT", F_HEAD, 35, GOLD)
    g.rect(mx - 290, 975, mx + 290, 1046, fill=(80, 50, 20))
    for k in range(16):
        bx = mx - 280 + k * 560 / 15
        on = (k + int(t * 6)) % 2 == 0
        p.ell(bx, 968, 7, fill=YELLOW if on else (120, 100, 50))
        if on:
            g.ell(bx, 968, 16, fill=(120, 100, 20))
    draw_road(p)
    # traffic jam into the market
    cars = [((255, 140, 40), 330, 470, 90, (255, 210, 120)), ((60, 120, 220), 70, 205, 80, (60, 40, 30)),
            ((230, 60, 70), -200, -60, 85, (240, 200, 90)), ((150, 90, 200), -470, -325, 80, (50, 40, 30))]
    for col, x0, stop, v, hair in cars:
        x = min(x0 + v * t, stop) - pan
        bob = 2 * math.sin(t * 20 + x0) if x0 + v * t < stop else 0
        car(p, g, x, ROAD_Y + bob, col, t, driver=hair)
    # "Nur 2 Glühwein!" bubble from the front car
    a = t - 1.4
    if a > 0:
        q = ease_back(a / 0.35)
        bx, by = 560 - pan, 1185
        p.rect(bx - 175 * q, by - 60 * q, bx + 175 * q, by + 20 * q, fill=WHITE, r=30 * q)
        p.poly([(bx - 20, by + 18 * q), (bx + 10, by + 18 * q), (bx - 30, by + 50 * q)], fill=WHITE)
        if q > 0.3:
            p.text(bx, by - 48 * q, "„Nur 2 Glühwein!“", F_HAND, 52 * q, INK)
    draw_snow(P, t)
    p = P
    lines = [("In dieser Stadt fahren alle", INK), ("mit dem Auto zum Weihnachtsmarkt …", INK)]
    if t >= max(0.0, HUSS - 1.2):
        lines.append(("… außer mir.", RED))
    textbox(p, lines, size=50)


def scene_bus(c, p, g, t):
    a = t - T_B
    c.alpha_composite(gradient((30, 44, 66), (16, 24, 40)))
    # window with the city rushing by
    wx0, wy0, wx1, wy1 = 70, 590, 1010, 1160
    p.rect(wx0, wy0, wx1, wy1, fill=(20, 22, 52), r=40)
    rb = random.Random(9)
    for k in range(26):
        base_x = rb.uniform(0, 1500)
        x = wx0 + ((base_x - 520 * a) % 1500) - 200
        y = rb.uniform(wy0 + 60, wy1 - 80)
        r = rb.uniform(14, 40)
        col = rb.choice([(255, 200, 110), (255, 140, 90), (120, 180, 255), (255, 230, 150)])
        if wx0 + r < x < wx1 - r:
            p.ell(x, y, r, fill=mix((20, 22, 52), col, 0.55))
            g.ell(x, y, r * 1.8, fill=tuple(v // 3 for v in col))
    for k in range(4):   # street lamps whizzing past
        x = wx0 + ((k * 330 - 900 * a) % 1320)
        if wx0 + 10 < x < wx1 - 10:
            p.rect(x - 7, wy0 + 120, x + 7, wy1, fill=(14, 14, 30))
            p.ell(x, wy0 + 120, 16, fill=(255, 230, 160))
            g.ell(x, wy0 + 120, 60, fill=(150, 120, 60))
    for x, y0, v, r, ph in SNOW[:60]:
        y = (y0 + v * a * 1.5) % (wy1 - wy0) + wy0
        xx = wx0 + ((x - 400 * a) % (wx1 - wx0))
        p.ell(xx, y, r * 0.5, fill=(220, 228, 250))
    p.rect(wx0, wy0, wx1, wy1, outline=(70, 84, 108), width=26, r=40)
    p.rect(536, wy0, 556, wy1, fill=(70, 84, 108))
    # LED destination display
    p.rect(110, 510, 970, 568, fill=(12, 12, 16), r=10)
    led = Image.new("RGBA", (820 * S, 58 * S), (0, 0, 0, 0))
    lp = Pen(led)
    msg = "N7 NACHTBUS  ·  HEIMWEG  ·  GLÜHWEIN-SHUTTLE  ·  "
    mw = lp.tw(msg, F_MONO_B, 34)
    off = (a * 180) % mw
    for k in range(3):
        lp.text(-off + k * mw, 10, msg, F_MONO_B, 34, (255, 150, 30), anchor="lt")
    c.alpha_composite(led, (130 * S, 510 * S))
    # hand straps
    for k, hx in enumerate((200, 400, 680, 880)):
        ang = math.sin(t * 2.4 + k) * 0.18
        ex, ey = hx + 120 * math.sin(ang), 590 + 120 * math.cos(ang)
        p.line([(hx, 590), (ex, ey)], (200, 200, 210), 8)
        p.ell(ex, ey + 22, 24, outline=(230, 230, 236), width=8)
    # seat + me
    p.rect(300, 1120, 780, 1560, fill=(40, 90, 150), r=50)
    for k in range(6):
        p.ell(360 + k * 75, 1170, 12, fill=(60, 120, 180))
    bob = 4 * math.sin(t * 7)
    me(p, 540, 1215 + bob, t, shades=clamp01((a - 0.75) / 0.35), grin=a > 0.75)
    # cheers with the mug
    lift = ease_back((a - 1.0) / 0.4) if a > 1.0 else 0
    mxp, myp = 720, 1420 - 120 * lift + bob
    p.line([(640, 1360 + bob), (mxp - 30, myp + 10)], TEAL, 40)
    p.ell(mxp - 30, myp + 10, 26, fill=SKIN)
    mug(p, g, mxp, myp, t, 1.1)
    # ticket
    tq = ease_back((a - 1.7) / 0.45) if a > 1.7 else 0
    if tq > 0:
        tx, ty = 230 - (1 - tq) * 400, 1340
        tk = Image.new("RGBA", (330 * S, 190 * S), (0, 0, 0, 0))
        tp = Pen(tk)
        tp.rect(5, 5, 325, 185, fill=(250, 248, 240), r=16)
        tp.rect(5, 5, 325, 52, fill=GREEN, r=16)
        tp.rect(5, 36, 325, 52, fill=GREEN)
        tp.text(165, 14, "TICKET · N7", F_MONO_B, 28, WHITE)
        tp.text(165, 74, "2,90 €", F_HEAD, 60, INK)
        tk = tk.rotate(-8, resample=Image.BICUBIC, expand=True)
        c.alpha_composite(tk, (int((tx - 165) * S), int((ty - 95) * S)))
    # floor
    p.rect(0, 1560, W, H, fill=(22, 30, 46))
    for k in range(8):
        p.rect(k * 150, 1600, k * 150 + 90, 1612, fill=(255, 200, 40))
    head = ("… außer mir:", RED) if HUSS < 2.5 else ("Ich:", INK)
    textbox(p, [head, ("Glühwein trinken &", INK), ("Nachtbus fahren.", TEAL)], size=52,
            appear=(a - 0.1) / 0.3)


def scene_police(c, p, g, t, canvas_hits):
    a = t - T_C
    c.alpha_composite(gradient((10, 12, 36), (40, 30, 70), 0.7))
    draw_stars(p, t)
    P, Gl = p, g
    p, g = p.zoomed(*ZOOM), g.zoomed(*ZOOM)
    draw_skyline(p, SKY_FAR, 200)
    draw_skyline(p, SKY_NEAR, 300)
    # distant market glow on the left
    for k in range(12):
        on = (k + int(t * 5)) % 3 != 0
        p.ell(150 + k * 22, 1180 + 10 * math.sin(k), 5, fill=BULBS[k % 5] if on else (60, 60, 70))
    g.ell(270, 1190, 160, fill=(80, 60, 20))
    p.text(270, 1215, "Weihnachtsmarkt", F_HAND, 36, (200, 190, 170))
    draw_road(p)
    # the night bus passes in the far lane, I wave
    ba = a - 3.4
    if ba > -0.5:
        bx = 1500 - 520 * ba
        y = FAR_Y
        p.rect(bx - 260, y - 190, bx + 260, y - 30, fill=(40, 170, 110), r=26)
        p.rect(bx - 240, y - 170, bx + 230, y - 100, fill=(150, 200, 235), r=12)
        p.rect(bx + 180, y - 230, bx + 250, y - 190, fill=(12, 12, 16), r=6)
        p.text(bx + 215, y - 226, "N7", F_MONO_B, 26, (255, 150, 30))
        me(p, bx - 120, y - 140, t, scale=0.32, shades=1, grin=True, wave=t)
        for wx in (-170, 170):
            p.ell(bx + wx, y - 30, 30, fill=(26, 26, 34))
            p.ell(bx + wx, y - 30, 12, fill=(150, 150, 165))
        g.ell(bx - 262, y - 80, 30, fill=(255, 230, 150))
    # police car (left) with light bar
    blink = int(t * 6) % 2
    car(p, g, 230, ROAD_Y, (240, 242, 248), t, lights=True)
    p.rect(120, ROAD_Y - 86, 345, ROAD_Y - 60, fill=(30, 90, 200))
    p.text(232, ROAD_Y - 88, "POLIZEI", F_HEAD_B, 22, WHITE)
    lb = [(185, (40, 120, 255) if blink else (20, 40, 90)), (275, (40, 120, 255) if not blink else (20, 40, 90))]
    p.rect(175, ROAD_Y - 182, 290, ROAD_Y - 160, fill=(50, 50, 60), r=8)
    for lx, col in lb:
        p.rect(lx - 26, ROAD_Y - 192, lx + 26, ROAD_Y - 166, fill=col, r=8)
        if col[2] > 200:
            g.ell(lx, ROAD_Y - 180, 160, fill=(10, 50, 200))
            g.ell(lx, ROAD_Y - 180, 50, fill=(60, 120, 255))
    # stopped driver car (the orange one from the jam)
    car(p, g, 780, ROAD_Y, (255, 140, 40), t, face=-1, driver=(255, 210, 120), lights=False, open_window=True)
    # officer
    ox = 520
    p.rect(ox - 26, ROAD_Y - 120, ox - 4, ROAD_Y, fill=(20, 30, 60))
    p.rect(ox + 4, ROAD_Y - 120, ox + 26, ROAD_Y, fill=(20, 30, 60))
    p.rect(ox - 50, ROAD_Y - 290, ox + 50, ROAD_Y - 110, fill=(30, 60, 120), r=26)
    p.rect(ox - 50, ROAD_Y - 220, ox + 50, ROAD_Y - 196, fill=(250, 220, 60))
    p.ell(ox, ROAD_Y - 330, 44, fill=SKIN)
    p.rect(ox - 50, ROAD_Y - 382, ox + 50, ROAD_Y - 352, fill=(20, 40, 90), r=10)
    p.rect(ox - 30, ROAD_Y - 400, ox + 46, ROAD_Y - 372, fill=(20, 40, 90), r=10)
    p.line([(ox - 4, ROAD_Y - 334), (ox + 30, ROAD_Y - 334)], INK, 5)
    p.ell(ox + 20, ROAD_Y - 334, 5, fill=INK)
    dev_x, dev_y = 700, ROAD_Y - 112
    p.line([(ox + 40, ROAD_Y - 250), (dev_x - 30, dev_y)], (30, 60, 120), 28)
    p.ell(dev_x - 30, dev_y, 18, fill=SKIN)
    p.rect(dev_x - 22, dev_y - 30, dev_x + 22, dev_y + 30, fill=(40, 40, 48), r=8)
    g.ell(dev_x, dev_y - 12, 22, fill=(20, 90, 40))
    # breathalyzer close-up
    p, g = P, Gl
    za = a - 1.0
    if za > 0:
        q = ease_back(za / 0.4)
        cx, cy = 540, 780
        rw, rh = 330 * q, 190 * q
        p.rect(cx - rw, cy - rh, cx + rw, cy + rh, fill=(36, 36, 44), r=40 * q, outline=(90, 90, 104), width=8)
        p.rect(cx - rw + 40 * q, cy - rh + 40 * q, cx + rw - 40 * q, cy + rh - 80 * q, fill=(150, 220, 150),
               r=16 * q)
        val = 0.6 * ease_out((za - 0.3) / 0.9)
        if q > 0.5:
            p.text(cx, cy - rh + 58 * q, f"{val:0.2f} ‰".replace(".", ","), F_MONO_B, 120 * q, (20, 60, 20))
            p.text(cx, cy + rh - 66 * q, "ALKOTEST", F_HEAD_B, 30 * q, (180, 180, 190))
        g.rect(cx - rw + 40 * q, cy - rh + 40 * q, cx + rw - 40 * q, cy + rh - 80 * q, fill=(30, 70, 30))
    draw_snow(p, t)
    textbox(p, [("Währenddessen", INK), ("bei den anderen:", INK)], size=56, appear=(a - 0.05) / 0.3)
    # blue light wash
    if blink:
        g.rect(0, 0, W, H, fill=(0, 10, 40))


def scene_end(c, p, g, t):
    a = t - T_D
    c.alpha_composite(gradient((14, 16, 44), (60, 40, 92)))
    draw_stars(p, t)
    draw_snow(p, t, alpha=0.7)
    textbox(p, [("Rechne selbst:", INK)], size=64, appear=a / 0.3)
    for i, (x0, col, title, big, sub) in enumerate([
            (70, GREEN, "NACHTBUS", "2,90 €", ["+ Glühwein", "+ gute Laune"]),
            (555, RED, "AUTO", "500 €", ["+ 2 Punkte", "+ 1 Monat", "Fahrverbot"])]):
        q = ease_back((a - 0.3 - i * 0.5) / 0.4)
        if q <= 0:
            continue
        y0 = 520 + (1 - q) * 120
        p.rect(x0, y0, x0 + 455, y0 + 700, fill=(250, 248, 242), r=36, outline=col, width=10)
        p.rect(x0, y0, x0 + 455, y0 + 92, fill=col, r=36)
        p.rect(x0, y0 + 50, x0 + 455, y0 + 92, fill=col)
        p.text(x0 + 227, y0 + 22, title, F_HEAD, 46, WHITE)
        cx = x0 + 227
        if i == 0:   # bus icon
            p.rect(cx - 120, y0 + 140, cx + 120, y0 + 270, fill=(40, 170, 110), r=22)
            p.rect(cx - 100, y0 + 158, cx + 100, y0 + 210, fill=(170, 215, 240), r=8)
            for wx in (-70, 70):
                p.ell(cx + wx, y0 + 272, 24, fill=INK)
        else:        # car icon, crossed out
            car(p, None, cx, y0 + 300, (255, 140, 40), t, lights=False, scale=0.85)
            p.line([(cx - 140, y0 + 140), (cx + 140, y0 + 310)], RED, 16)
        p.text(cx, y0 + 330, big, F_HEAD, 92, col)
        for k, s in enumerate(sub):
            p.text(cx, y0 + 470 + k * 62, s, F_BODY_B, 46, INK)
    pill(p, 1300, "Mehr in TEIL 2 → Profil", a - 1.6)
    if a > 1.9:
        p.text(W / 2, 1410, "Keine Rechtsberatung · 0,5 ‰-Grenze, Ersttäter", F_BODY_B, 28, (190, 190, 210))


# ------------------------------------------------------------------ frame
def frame(n):
    t = n / FPS
    canvas = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 255))
    glow = Image.new("RGB", (W // 2, H // 2), (0, 0, 0))
    p, g = Pen(canvas), Pen(glow, 0.5)
    hits = [T_B, T_C + 2.6]
    if t < T_B:
        scene_city(canvas, p, g, t)
    elif t < T_C:
        scene_bus(canvas, p, g, t)
    elif t < T_D:
        scene_police(canvas, p, g, t, hits)
        slam(canvas, stamp_img(("500 € + 2 PUNKTE", "+ 1 MONAT", "FAHRVERBOT"), RED, 62), 540, 780, -7,
             t - T_C - 2.6)
    else:
        scene_end(canvas, p, g, t)
    hb = t - T_B
    if 0 <= hb < 0.9:
        lay = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        lp = Pen(lay)
        q = ease_back(hb / 0.18, 2.4)
        cx, cy = 540, 800
        n_sp = 14
        rot = hb * 0.6
        outer = [(cx + (330 if k % 2 == 0 else 215) * q * math.cos(rot + k * math.pi / n_sp),
                  cy + (330 if k % 2 == 0 else 215) * q * math.sin(rot + k * math.pi / n_sp)) for k in range(2 * n_sp)]
        inner = [(cx + (285 if k % 2 == 0 else 185) * q * math.cos(rot + k * math.pi / n_sp),
                  cy + (285 if k % 2 == 0 else 185) * q * math.sin(rot + k * math.pi / n_sp)) for k in range(2 * n_sp)]
        lp.poly(outer, fill=RED + (255,))
        lp.poly(inner, fill=YELLOW + (255,))
        if q > 0.2:
            lp.text(cx, cy - 75 * q, "HUSS!", F_HEAD, 112 * q, RED + (255,), stroke=8 * q, sfill=WHITE + (255,))
        fade = 1 - clamp01((hb - 0.7) / 0.2)
        if fade < 1:
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * fade)))
        canvas.alpha_composite(lay)
    img = canvas.reduce(S).convert("RGB")
    glow = glow.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR)
    img = ImageChops.screen(img, glow)
    dx = dy = 0
    for h in hits:
        a = t - h
        if 0 <= a < 0.4:
            amp = 24 * (1 - a / 0.4)
            dx += int(amp * math.sin(a * 95))
            dy += int(amp * math.cos(a * 80))
    if dx or dy:
        moved = Image.new("RGB", (W, H), (0, 0, 0))
        moved.paste(img.resize((W + 60, H + 60), Image.BILINEAR), (-30 + dx, -30 + dy))
        img = moved
    for h, strength, dur in ((T_B, 1.0, 0.4), (T_C, 0.35, 0.12), (T_D, 0.35, 0.12)):
        a = t - h
        if 0 <= a < dur:
            k = 1.0 if a < 0.07 and h == T_B else strength * (1 - a / dur) ** 1.5
            img = Image.blend(img, Image.new("RGB", (W, H), WHITE), k)
    return img.tobytes()


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        STILLS.mkdir(parents=True, exist_ok=True)
        for s in sys.argv[2:]:
            Image.frombytes("RGB", (W, H), frame(int(float(s) * FPS))).save(STILLS / f"t{float(s):05.1f}.png")
        print("stills ->", STILLS)
        return
    total = int(DUR * FPS)
    ff = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(OUT)], stdin=subprocess.PIPE)
    with Pool() as pool:
        for i, buf in enumerate(pool.imap(frame, range(total), chunksize=4)):
            ff.stdin.write(buf)
            if i % 120 == 0:
                print(f"{i}/{total}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("wrote", OUT, round(DUR, 2), "s")


if __name__ == "__main__":
    main()
