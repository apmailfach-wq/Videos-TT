"""Render seltsames-deutschland.mp4 (1080x1920, 30 fps): "5 Dinge, die in Deutschland
völlig normal sind – aber eigentlich total seltsam".

Look: dunkles „Akte-X“/VHS-Archiv – fast schwarzer Hintergrund, REC-Punkt, Timecode,
Scanlines, Filmkorn, Glitch-Schnitte; Signalgelb + Rot als Akzente. Jede Szene hat eine
eigene, auf das gesprochene Wort getimte Illustration (Ortsschild, Gefängnisfenster,
Rasenmäher, Autobahn mit Tankanzeige, Monster-Wort). Karaoke-Untertitel unten.

    python3 tts.py                     # Voiceover -> build/seltsam/
    python3 render.py                  # -> ../../seltsames-deutschland.mp4
    python3 render.py preview 3 20 50  # Standbilder -> build/seltsam/stills/
"""
import json
import math
import os
import random
import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BUILD = ROOT / "build" / "seltsam"
FONTS = ROOT / "fonts"
OUT_VIDEO = ROOT / os.environ.get("VIDEO_OUT", "seltsames-deutschland.mp4")
W, H, FPS = 1080, 1920, 30
TAIL = 1.2

F_HEAD = str(FONTS / "Unbounded_900Black.ttf")
F_HEAD_B = str(FONTS / "Unbounded_700Bold.ttf")
F_HAND = str(FONTS / "Caveat_700Bold.ttf")
F_BODY = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
F_BODY_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

BG = (10, 11, 20)
INK = (14, 14, 18)
WHITE = (244, 244, 240)
GREY = (130, 136, 150)
DARK = (28, 30, 44)
YEL = (255, 210, 0)
RED = (232, 48, 58)
GREEN = (46, 204, 113)
BLUE = (18, 82, 168)
DE_BLACK, DE_RED, DE_GOLD = (16, 16, 16), (221, 0, 0), (255, 206, 0)

SS = 2                      # stage supersampling
SX, SY, SW, SH = 0, 590, 1080, 880   # stage rect on screen


@lru_cache(maxsize=None)
def font(path, size):
    return ImageFont.truetype(path, max(int(size), 4))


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


def pop(t, t0, dur=0.35):
    """0 before t0, overshooting scale-in to 1."""
    if t < t0:
        return 0.0
    return ease_back((t - t0) / dur)


# ------------------------------------------------------------------ timings
TIM = json.loads((BUILD / "timings.json").read_text())
sys.path.insert(0, str(HERE))
from script import SCENES  # noqa: E402

KEYS = [s["key"] for s in SCENES]
OFF = []
_a = 0.0
for _s in TIM:
    OFF.append(_a)
    _a += _s["duration"]
TOTAL = _a + TAIL
NFRAMES = int(math.ceil(TOTAL * FPS))


def at(scene, word, occ=0, lead=0.05):
    si = KEYS.index(scene)
    n = 0
    for w in TIM[si]["words"]:
        if w["text"].strip(".,:!?").startswith(word):
            if n == occ:
                return OFF[si] + w["start"] - lead
            n += 1
    raise KeyError((scene, word, occ))


def s0(scene):
    return OFF[KEYS.index(scene)]


def scene_at(t):
    i = 0
    for k, o in enumerate(OFF):
        if t >= o:
            i = k
    return i


# ------------------------------------------------------------------ drawing helper (stage space)
class G:
    """Draws in stage coordinates (SW x SH) onto a supersampled image."""

    def __init__(self, im, ss=SS):
        self.im, self.d, self.s = im, ImageDraw.Draw(im), ss

    def _b(self, box):
        return [v * self.s for v in box]

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=0, r=0):
        self.d.rounded_rectangle(self._b((x0, y0, x1, y1)), radius=r * self.s, fill=fill,
                                 outline=outline, width=int(width * self.s))

    def circ(self, cx, cy, r, fill=None, outline=None, width=0):
        self.d.ellipse(self._b((cx - r, cy - r, cx + r, cy + r)), fill=fill, outline=outline,
                       width=int(width * self.s))

    def line(self, pts, fill, width, round_caps=True):
        P = [(x * self.s, y * self.s) for x, y in pts]
        self.d.line(P, fill=fill, width=int(width * self.s), joint="curve")
        if round_caps:
            r = width * self.s / 2
            for x, y in (P[0], P[-1]):
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def poly(self, pts, fill, outline=None, width=0):
        self.d.polygon([(x * self.s, y * self.s) for x, y in pts], fill=fill, outline=outline,
                       width=int(width * self.s))

    def arc(self, cx, cy, r, a0, a1, fill, width):
        self.d.arc(self._b((cx - r, cy - r, cx + r, cy + r)), a0, a1, fill=fill, width=int(width * self.s))

    def text(self, x, y, s, size, path=F_HEAD, fill=WHITE, anchor="mm", stroke=0, stroke_fill=INK):
        if size < 2:
            return
        self.d.text((x * self.s, y * self.s), s, font=font(path, size * self.s), fill=fill, anchor=anchor,
                    stroke_width=int(stroke * self.s), stroke_fill=stroke_fill)

    def paste(self, img, cx, cy):
        """img is already at supersampled resolution."""
        self.im.alpha_composite(img, (int(cx * self.s - img.width / 2), int(cy * self.s - img.height / 2)))


def text_w(s, size, path=F_HEAD):
    return font(path, size).getlength(s)


@lru_cache(maxsize=64)
def stamp_img(text, col, size=64, sub=""):
    f = font(F_HEAD, size * SS)
    tw = f.getlength(text)
    pad = 34 * SS
    h = int(size * SS * 1.5 + (size * SS * 0.7 if sub else 0) + pad)
    w = int(tw + pad * 2)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6 * SS, 6 * SS, w - 6 * SS, h - 6 * SS], radius=14 * SS, fill=(12, 13, 22, 225),
                        outline=col, width=9 * SS)
    d.rounded_rectangle([17 * SS, 17 * SS, w - 17 * SS, h - 17 * SS], radius=8 * SS, outline=col, width=3 * SS)
    cy = h / 2 - (size * SS * 0.33 if sub else 0)
    d.text((w / 2, cy), text, font=f, fill=col, anchor="mm")
    if sub:
        d.text((w / 2, cy + size * SS * 0.95), sub, font=font(F_HEAD_B, size * SS * 0.45), fill=col, anchor="mm")
    # worn ink: punch random holes into the stamp
    rng = random.Random(hash(text) & 0xffff)
    a = np.array(im)
    for _ in range(int(w * h / 900)):
        x, y = rng.randrange(w), rng.randrange(h)
        r = rng.randint(1, 4 * SS)
        a[max(0, y - r):y + r, max(0, x - r):x + r, 3] //= 3
    return Image.fromarray(a)


def draw_stamp(g, text, col, cx, cy, t, t0, angle=-12, size=64, sub=""):
    if t < t0:
        return
    k = clamp01((t - t0) / 0.22)
    sc = lerp(2.2, 1.0, ease_out(k))
    base = stamp_img(text, col, size, sub)
    im = base.resize((max(1, int(base.width * sc)), max(1, int(base.height * sc))), Image.BILINEAR)
    im = im.rotate(angle, expand=True, resample=Image.BICUBIC)
    if k < 1:
        a = np.array(im)
        a[..., 3] = (a[..., 3] * k).astype(np.uint8)
        im = Image.fromarray(a)
    g.paste(im, cx, cy)


@lru_cache(maxsize=32)
def emoji(ch, px):
    f = ImageFont.truetype(F_EMOJI, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
    im = im.crop(im.getbbox())
    s = px * SS / max(im.size)
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)


def draw_emoji(g, ch, cx, cy, px, sc=1.0):
    if sc <= 0.02:
        return
    im = emoji(ch, px)
    if sc != 1.0:
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    g.paste(im, cx, cy)


def chip(g, cx, cy, text, sc, fill=YEL, fg=INK, size=40, path=F_HEAD_B, padx=30, h=None):
    if sc <= 0.02:
        return
    size *= sc
    w = text_w(text, size, path) + padx * 2 * sc
    hh = (h or size * 2.0) * (1 if h is None else sc)
    g.rect(cx - w / 2, cy - hh / 2, cx + w / 2, cy + hh / 2, fill=fill, r=hh / 2)
    g.text(cx, cy, text, size, path, fg)


def xmark(g, cx, cy, r, col=RED, sc=1.0):
    if sc <= 0.02:
        return
    r *= sc
    g.circ(cx, cy, r, fill=col)
    k = r * 0.42
    g.line([(cx - k, cy - k), (cx + k, cy + k)], WHITE, r * 0.26)
    g.line([(cx - k, cy + k), (cx + k, cy - k)], WHITE, r * 0.26)


def check(g, cx, cy, r, col=GREEN, sc=1.0):
    if sc <= 0.02:
        return
    r *= sc
    g.circ(cx, cy, r, fill=col)
    g.line([(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.12, cy + r * 0.35), (cx + r * 0.48, cy - r * 0.35)],
           WHITE, r * 0.24)


def stick(g, x, y, s, col, pose=0.0, arms_up=False):
    """Tiny stick figure standing with feet at (x, y). pose = run phase."""
    hr = 26 * s
    hip = (x, y - 78 * s)
    sho = (x, y - 150 * s)
    g.circ(x, y - 150 * s - hr - 4 * s, hr, fill=col)
    g.line([hip, sho], col, 18 * s)
    sw = math.sin(pose) * 0.8
    for sg in (1, -1):
        a = sw * sg
        g.line([hip, (hip[0] + math.sin(a) * 40 * s, hip[1] + 40 * s), (hip[0] + math.sin(a) * 52 * s, y)], col, 15 * s)
        if arms_up:
            g.line([sho, (sho[0] + sg * 38 * s, sho[1] - 42 * s), (sho[0] + sg * 46 * s, sho[1] - 86 * s)], col, 14 * s)
        else:
            g.line([sho, (sho[0] - math.sin(a) * 40 * s, sho[1] + 36 * s),
                    (sho[0] - math.sin(a) * 30 * s + 20 * s, sho[1] + 70 * s)], col, 14 * s)


# ------------------------------------------------------------------ scenes
def sc_hook(g, t):
    T = lambda w, o=0: at("hook", w, o)  # noqa: E731
    glitch = t > T("seltsam")
    cols = [DE_BLACK, DE_RED, DE_GOLD]
    for i, c in enumerate(cols):
        k = ease_out((t - s0("hook") - 0.1 * i) / 0.5)
        x0 = lerp(-900, 150, k)
        dx = 0
        if glitch:
            rng = random.Random(int(t * 15) * 7 + i)
            dx = rng.choice([0, 0, -60, 40, 90, -25])
        y = 70 + i * 120
        g.rect(x0 + dx, y, x0 + dx + 780, y + 120, fill=c)
    # outline for the black bar on the dark bg
    k = ease_out((t - s0("hook")) / 0.5)
    g.rect(lerp(-900, 150, k), 70, lerp(-900, 150, k) + 780, 430, outline=(60, 62, 80), width=3)
    items = [("ORDNUNG", T("Ordnung")), ("PÜNKTLICHKEIT", T("Pünktlichkeit")), ("REGELN", T("Regeln"))]
    for i, (txt, t0) in enumerate(items):
        sc = pop(t, t0)
        y = 520 + i * 98
        if glitch:
            rng = random.Random(int(t * 12) + i * 31)
            y += rng.choice([0, 0, 8, -12])
        chip(g, 470, y, txt, sc, fill=(36, 38, 56), fg=WHITE, size=40)
        if sc > 0:
            if t > T("Aber"):
                xmark(g, 470 + (text_w(txt, 40, F_HEAD_B) / 2 + 80), y, 34, sc=pop(t, T("Aber") + 0.12 * i))
            else:
                check(g, 470 + (text_w(txt, 40, F_HEAD_B) / 2 + 80), y, 34, sc=sc)
    if t > T("seltsam"):
        sc = pop(t, T("seltsam"), 0.3)
        g.text(860, 250, "?!", 240 * sc, F_HEAD, YEL, stroke=10 * sc)
    if t > T("fünf"):
        sc = pop(t, T("fünf"), 0.3)
        chip(g, 540, 820, "5 BEWEISE", sc, fill=RED, fg=WHITE, size=44)


def ortsschild(g, cx, cy, sc, jitter=0):
    w, h = 760 * sc, 340 * sc
    x0, y0 = cx - w / 2 + jitter, cy - h / 2
    g.rect(x0 - 10 * sc, y0 - 10 * sc, x0 + w + 10 * sc, y0 + h + 10 * sc, fill=(230, 230, 230), r=30 * sc)
    g.rect(x0, y0, x0 + w, y0 + h, fill=(255, 204, 0), r=24 * sc)
    g.rect(x0 + 18 * sc, y0 + 18 * sc, x0 + w - 18 * sc, y0 + h - 18 * sc, outline=INK, width=10 * sc, r=14 * sc)
    g.text(cx + jitter, cy - 22 * sc, "Bielefeld", 136 * sc, F_BODY_B, INK)
    g.text(cx + jitter, cy + 96 * sc, "Kreisfreie Stadt", 40 * sc, F_BODY_B, INK)


def sc_bielefeld(g, t):
    T = lambda w, o=0: at("bielefeld", w, o)  # noqa: E731
    sc = pop(t, T("Bielefeld"))
    t_gone0, t_gone1 = T("gibt"), T("Die")
    t_money = T("Million")
    k_up = ease_io((t - t_money + 0.3) / 0.5)
    cy = lerp(250, 170, k_up)
    ssc = sc * lerp(1.0, 0.62, k_up)
    visible, jit = True, 0
    if t_gone0 <= t < t_gone1:
        rng = random.Random(int(t * 20))
        visible = rng.random() < (0.55 if t < T("nicht") else 0.12)
        jit = rng.choice([-40, 30, 0, 60])
    if T("geärgert") <= t < T("dass"):
        jit = math.sin(t * 70) * 14
    if visible and sc > 0:
        ortsschild(g, 540, cy, ssc, jit)
    if t_gone0 <= t < t_gone1 and not visible:
        g.rect(160, cy - 170, 920, cy + 170, outline=(70, 74, 96), width=4, r=24)
    if t > T("nicht") and t < t_gone1:
        g.text(540, 520, "404", 150, F_MONO, RED)
        g.text(540, 620, "STADT NICHT GEFUNDEN", 44, F_MONO, RED)
    if T("1994") <= t < t_gone0:
        chip(g, 540, 530, "INTERNET-THEORIE SEIT 1994", pop(t, T("1994")), fill=(36, 38, 56), fg=YEL, size=36)
    if T("geärgert") <= t < t_money - 0.3:
        draw_emoji(g, "😤", 540, 560, 170, pop(t, T("geärgert")))
    if t >= t_money - 0.2:
        k = clamp01((t - t_money) / 0.9)
        val = int(1_000_000 * ease_out(k))
        s = f"{val:,}".replace(",", ".") + " €"
        g.text(540, 400, "BELOHNUNG (2019)", 38, F_HEAD_B, GREY)
        g.text(540, 500, s, 112 * pop(t, t_money - 0.2), F_HEAD, YEL)
    if t >= T("beweist"):
        sc2 = pop(t, T("beweist"))
        g.text(540, 610, "für den Beweis:", 40 * sc2, F_BODY_B, WHITE)
        g.text(540, 666, "„Bielefeld existiert nicht“", 52 * sc2, F_HAND, WHITE)
    if t >= T("Gewonnen"):
        draw_stamp(g, "GEWINNER: 0", RED, 540, 790, t, T("Gewonnen"), angle=-8, size=60)


def prison(g, cx, cy, sc, t, t_break):
    ww, wh = 720 * sc, 480 * sc
    x0, y0 = cx - ww / 2, cy - wh / 2
    g.rect(x0, y0, x0 + ww, y0 + wh, fill=(64, 66, 78), r=10 * sc)
    bh, bw = 48 * sc, 120 * sc
    for row in range(int(wh / bh) + 1):
        y = y0 + row * bh
        off = (row % 2) * bw / 2
        for col in range(-1, int(ww / bw) + 2):
            bx = x0 + off + col * bw
            a, b = max(bx + 3 * sc, x0), min(bx + bw - 3 * sc, x0 + ww)
            if b > a and y + bh - 3 * sc <= y0 + wh + 1:
                g.rect(a, y + 3 * sc, b, y + bh - 3 * sc, fill=(84, 86, 100) if (row + col) % 3 else (76, 78, 92))
    wx0, wy0, wx1, wy1 = cx - 190 * sc, cy - 150 * sc, cx + 190 * sc, cy + 150 * sc
    g.rect(wx0, wy0, wx1, wy1, fill=(12, 16, 34))
    g.circ(wx1 - 70 * sc, wy0 + 70 * sc, 34 * sc, fill=(236, 232, 200))
    kb = ease_back((t - t_break) / 0.45) if t > t_break else 0
    # inmate in the window before the break
    if t < t_break + 0.2:
        stick(g, cx, wy1 + 70 * sc, 1.0 * sc, (255, 140, 30), arms_up=t > t_break - 0.6)
    for i in range(5):
        bx = wx0 + (i + 0.5) * (wx1 - wx0) / 5
        bend = 0
        if i in (1, 3):
            bend = (-1 if i == 1 else 1) * 70 * sc * kb
        pts = [(bx + bend * math.sin(math.pi * j / 10), wy0 + (wy1 - wy0) * j / 10) for j in range(11)]
        if i == 2 and kb > 0:
            if t > t_break + 0.7:
                continue
            # middle bar snaps and falls out
            dy = 900 * sc * clamp01((t - t_break) / 0.7) ** 2
            pts = [(x + 40 * sc * kb, y + dy) for x, y in pts]
        g.line(pts, (170, 176, 190), 14 * sc)
    g.rect(wx0, wy0, wx1, wy1, outline=(40, 42, 52), width=10 * sc)


def sc_knast(g, t):
    T = lambda w, o=0: at("knast", w, o)  # noqa: E731
    t_break = T("ausbricht")
    t_v = T("Aber")
    k = ease_io((t - t_v) / 0.5)
    pcx, pcy, psc = lerp(540, 540, k), lerp(290, 150, k), lerp(1.0, 0.55, k) * pop(t, s0("knast"), 0.4)
    if psc > 0.02:
        prison(g, pcx, pcy, psc, t, t_break)
    # escapee runs away
    if t_break + 0.1 < t < t_v + 0.4:
        u = clamp01((t - t_break - 0.1) / 1.6)
        x = lerp(540, 1240, u)
        y = lerp(470, 700, min(u * 3, 1)) - math.sin(min(u * 3, 1) * math.pi) * 160
        stick(g, x, y, 0.95, (255, 140, 30), pose=t * 22)
    if T("strafbar") <= t < t_v:
        draw_stamp(g, "STRAFFREI", GREEN, 400, 690, t, T("strafbar"), angle=-9, size=64)
    if T("Freiheit") <= t < t_v:
        draw_emoji(g, "🕊️", 820, 650, 130, pop(t, T("Freiheit")))
    if t >= t_v:
        chip(g, 540, 330, "ABER VORSICHT!", pop(t, t_v + 0.1), fill=RED, fg=WHITE, size=46)
        rows = [("Tür kaputt", "Sachbeschädigung", T("Tür")),
                ("Kleidung geklaut", "Diebstahl", T("Kleidung")),
                ("Der Komplize", "Gefangenenbefreiung", T("Komplize"))]
        for i, (a, b, t0) in enumerate(rows):
            sc = pop(t, t0)
            if sc <= 0.02:
                continue
            y = 450 + i * 128
            g.rect(540 - 440 * sc, y - 56 * sc, 540 + 440 * sc, y + 56 * sc, fill=(32, 34, 50), r=22 * sc)
            xmark(g, 540 - 370 * sc, y, 36, sc=sc)
            g.text(540 - 310 * sc, y - 16 * sc, a, 42 * sc, F_BODY_B, WHITE, anchor="lm")
            g.text(540 - 310 * sc, y + 26 * sc, "→ " + b, 32 * sc, F_BODY_B, YEL, anchor="lm")
        if t >= T("strafbar", 1):
            draw_stamp(g, "STRAFBAR", RED, 790, 820, t, T("strafbar", 1), angle=8, size=56)


def mower(g, cx, cy, sc, shake):
    cx += shake
    g.line([(cx + 40 * sc, cy - 40 * sc), (cx + 170 * sc, cy - 230 * sc)], (190, 194, 204), 16 * sc)
    g.line([(cx + 140 * sc, cy - 236 * sc), (cx + 200 * sc, cy - 220 * sc)], INK, 22 * sc)
    g.rect(cx - 170 * sc, cy - 80 * sc, cx + 110 * sc, cy + 20 * sc, fill=(30, 160, 80), r=30 * sc)
    g.rect(cx - 110 * sc, cy - 140 * sc, cx + 20 * sc, cy - 70 * sc, fill=(220, 60, 40), r=18 * sc)
    for wx in (-120, 70):
        g.circ(cx + wx * sc, cy + 30 * sc, 40 * sc, fill=INK)
        g.circ(cx + wx * sc, cy + 30 * sc, 15 * sc, fill=(150, 150, 160))


def sc_rasen(g, t):
    T = lambda w, o=0: at("rasen", w, o)  # noqa: E731
    sc = pop(t, T("Sonntags"))
    if sc > 0.02:
        x0, y0, w, h = 290 - 180 * sc, 80, 360 * sc, 400 * sc
        g.rect(x0, y0, x0 + w, y0 + h, fill=WHITE, r=22 * sc)
        g.rect(x0, y0, x0 + w, y0 + 100 * sc, fill=RED, r=22 * sc)
        g.rect(x0, y0 + 60 * sc, x0 + w, y0 + 100 * sc, fill=RED)
        g.text(x0 + w / 2, y0 + 52 * sc, "SONNTAG", 44 * sc, F_HEAD, WHITE)
        g.text(x0 + w / 2, y0 + 250 * sc, "SO", 170 * sc, F_HEAD, RED)
        for i in range(2):
            g.circ(x0 + w * (0.3 + 0.4 * i), y0 + 6 * sc, 12 * sc, fill=(60, 60, 70))
    # grass
    rng = random.Random(3)
    g.rect(560, 470, 1040, 520, fill=(24, 110, 50), r=8)
    for i in range(60):
        x = 565 + i * 8
        hgt = rng.randint(18, 46)
        if t > T("mähen") and x < 560 + 480 * clamp01((t - T("mähen")) / 2.5):
            hgt = 8
        g.line([(x, 480), (x + rng.randint(-6, 6), 480 - hgt)], (52, 168, 80), 6)
    msc = pop(t, T("Rasen"))
    if msc > 0.02:
        shake = math.sin(t * 90) * 5 if T("mähen") < t else 0
        mower(g, 790, 440, msc, shake)
        if T("mähen") < t < T("verboten") + 0.3:
            for i in range(10):
                u = ((t * 2.3 + i * 0.137) % 1)
                g.line([(700 - u * 160, 440 - u * 200 + math.sin(i) * 40),
                        (706 - u * 160, 430 - u * 200 + math.sin(i) * 40)], (90, 200, 100), 6)
    if t >= T("verboten"):
        k = pop(t, T("verboten"), 0.3)
        r = 210 * k
        g.circ(790, 330, r, outline=RED, width=30 * k)
        g.line([(790 - r * 0.7, 330 - r * 0.7), (790 + r * 0.7, 330 + r * 0.7)], RED, 30 * k)
    if t >= T("Den"):
        chip(g, 290, 560, "00:00 – 24:00 UHR", pop(t, T("Den")), fill=(36, 38, 56), fg=WHITE, size=36)
    if t >= T("Theoretisch"):
        g.text(540, 660, "THEORETISCH BIS ZU", 36 * pop(t, T("Theoretisch")), F_HEAD_B, GREY)
    if t >= T("fünfzigtausend"):
        k = clamp01((t - T("fünfzigtausend")) / 0.8)
        val = int(50_000 * ease_out(k))
        g.text(540, 750, f"{val:,}".replace(",", ".") + " €", 120 * pop(t, T("fünfzigtausend")), F_HEAD, YEL)
    if t >= T("Ruhe"):
        sc2 = pop(t, T("Ruhe"))
        g.rect(0, 0, SW, SH, fill=(10, 11, 20))
        draw_emoji(g, "🤫", 540, 340, 300, sc2)
        g.text(540, 640, "PSSST.", 120 * sc2, F_HEAD, WHITE)


def sc_autobahn(g, t):
    T = lambda w, o=0: at("autobahn", w, o)  # noqa: E731
    hz, by = 150, 880
    g.rect(0, 0, SW, hz, fill=(14, 18, 38))
    g.poly([(540 - 30, hz), (540 + 30, hz), (1080 + 260, by), (-260, by)], fill=(46, 48, 58))
    g.poly([(540 - 30, hz), (540 - 22, hz), (-200, by), (-250, by)], fill=(220, 220, 220))
    g.poly([(540 + 22, hz), (540 + 30, hz), (1330, by), (1280, by)], fill=(220, 220, 220))
    # dashes: travelled distance slows to a stop when the tank is empty
    t_stop = T("liegen")
    tl = t - s0("autobahn")
    ts = t_stop - s0("autobahn")
    dist = tl * 1.4 if tl < ts else ts * 1.4 + 0.7 * (1 - math.exp(-(tl - ts) * 2.0))
    for i in range(8):
        u = ((i / 8) + dist) % 1.0
        for lane in (-1, 1):
            z0, z1 = u ** 2.2, min(1.0, (u + 0.045) ** 2.2)
            y0, y1 = lerp(hz, by, z0), lerp(hz, by, z1)
            x0 = 540 + lane * lerp(7, 300, z0)
            x1 = 540 + lane * lerp(7, 300, z1)
            g.poly([(x0 - 2 - 10 * z0, y0), (x0 + 2 + 10 * z0, y0), (x1 + 2 + 10 * z1, y1), (x1 - 2 - 10 * z1, y1)],
                   fill=(235, 235, 235))
    # Autobahn sign
    sc = pop(t, T("Autobahn"))
    if sc > 0.02:
        cx, cy, r = 150, 120, 95 * sc
        g.rect(cx - r, cy - r, cx + r, cy + r, fill=BLUE, outline=WHITE, width=6 * sc, r=16 * sc)
        g.poly([(cx - 10 * sc, cy - 60 * sc), (cx + 10 * sc, cy - 60 * sc), (cx + 60 * sc, cy + 70 * sc), (cx - 60 * sc, cy + 70 * sc)],
               fill=WHITE)
        g.poly([(cx - 3 * sc, cy - 60 * sc), (cx + 3 * sc, cy - 60 * sc), (cx + 6 * sc, cy + 70 * sc), (cx - 6 * sc, cy + 70 * sc)],
               fill=BLUE)
        g.rect(cx - 75 * sc, cy - 20 * sc, cx + 75 * sc, cy - 2 * sc, fill=WHITE)
    # fuel gauge
    gs = pop(t, T("ohne"))
    if gs > 0.02:
        cx, cy, r = 790, 470, 190 * gs
        g.circ(cx, cy, r + 16 * gs, fill=(20, 20, 26), outline=(90, 92, 110), width=6 * gs)
        g.arc(cx, cy, r - 20 * gs, 200, 340, WHITE, 8 * gs)
        g.arc(cx, cy, r - 20 * gs, 200, 225, RED, 12 * gs)
        g.text(cx - r * 0.72, cy - r * 0.02, "E", 46 * gs, F_HEAD, RED)
        g.text(cx + r * 0.72, cy - r * 0.02, "F", 46 * gs, F_HEAD, WHITE)
        draw_emoji(g, "⛽", cx, cy + r * 0.42, 70, gs)
        k = ease_io((t - T("Sprit")) / 0.9)
        ang = math.radians(lerp(-50, -150, k) + (math.sin(t * 40) * 3 if k >= 1 else 0))
        L = r * 0.8
        g.line([(cx, cy), (cx + math.cos(ang) * L, cy + math.sin(ang) * L)], (255, 90, 40), 10 * gs)
        g.circ(cx, cy, 18 * gs, fill=(200, 200, 210))
        if k >= 1 and int(t * 4) % 2 == 0:
            g.circ(cx - r * 0.55, cy + r * 0.45, 18 * gs, fill=RED)
    # ticket
    ts_ = pop(t, T("Bußgeld"))
    if ts_ > 0.02:
        cx, cy = 270, 560
        w, h = 400 * ts_, 330 * ts_
        g.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, fill=WHITE, r=10 * ts_)
        g.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 76 * ts_, fill=RED, r=10 * ts_)
        g.text(cx, cy - h / 2 + 40 * ts_, "BUSSGELD", 44 * ts_, F_HEAD, WHITE)
        g.text(cx - w / 2 + 30 * ts_, cy - 40 * ts_, "Liegenbleiben", 36 * ts_, F_BODY_B, INK, anchor="lm")
        g.text(cx - w / 2 + 30 * ts_, cy + 6 * ts_, "auf der Autobahn", 36 * ts_, F_BODY_B, INK, anchor="lm")
        g.text(cx - w / 2 + 30 * ts_, cy + 52 * ts_, "Grund: Tank leer", 32 * ts_, F_BODY, GREY, anchor="lm")
        g.line([(cx - w / 2 + 30 * ts_, cy + 110 * ts_), (cx + w / 2 - 30 * ts_, cy + 110 * ts_)], (210, 210, 210), 4 * ts_)
    hs = pop(t, T("Anhalten"))
    if hs > 0.02:
        cx, cy, r = 900, 110, 92 * hs
        g.circ(cx, cy, r + 6 * hs, fill=WHITE)
        g.circ(cx, cy, r, fill=RED)
        g.circ(cx, cy, r * 0.72, fill=BLUE)
        k = r * 0.72 * 0.72
        g.line([(cx - k, cy - k), (cx + k, cy + k)], RED, r * 0.24, round_caps=False)
        g.line([(cx - k, cy + k), (cx + k, cy - k)], RED, r * 0.24, round_caps=False)
        g.text(cx, cy + r + 34, "HALTEN VERBOTEN", 26 * hs, F_HEAD_B, WHITE)
    if t >= T("vermeidbar"):
        draw_stamp(g, "VERMEIDBAR", RED, 540, 790, t, T("vermeidbar"), angle=-7, size=58)


WORD = "Rindfleischetikettierungsüberwachungsaufgabenübertragungsgesetz"
PARTS = ["Rindfleisch", "etikettierungs", "überwachungs", "aufgaben", "übertragungs", "gesetz"]


def sc_wort(g, t):
    T = lambda w, o=0: at("wort", w, o)  # noqa: E731
    t_w0, t_w1 = T("Rindfleisch"), T("Dreiundsechzig")
    if t < t_w0:
        sc = pop(t, T("Gesetz"))
        if sc > 0.02:
            w, h = 520 * sc, 600 * sc
            g.rect(540 - w / 2, 420 - h / 2, 540 + w / 2, 420 + h / 2, fill=(240, 234, 222), r=12 * sc)
            g.text(540, 420 - h / 2 + 70 * sc, "§", 90 * sc, F_HEAD, INK)
            g.text(540, 420 - h / 2 + 150 * sc, "GESETZ", 40 * sc, F_HEAD, INK)
            for i in range(7):
                yy = 420 - h / 2 + (220 + i * 44) * sc
                g.rect(540 - w / 2 + 50 * sc, yy, 540 + w / 2 - (50 + (i % 3) * 60) * sc, yy + 14 * sc, fill=(190, 184, 172))
        else:
            g.text(540, 400, "?", 300 * pop(t, T("Das")), F_HEAD, YEL)
        return
    # the monster word scrolls through
    if t < t_w1 + 0.1:
        u = clamp01((t - t_w0) / (t_w1 - t_w0 - 0.2))
        f = 170
        tw = text_w(WORD, f, F_HEAD)
        x = lerp(SW + 40, -tw - 40, u)
        g.text(x, 400, WORD, f, F_HEAD, YEL, anchor="lm")
        n = int(len(WORD) * clamp01((SW - x) / tw))
        g.text(540, 690, f"{n}", 140, F_HEAD, WHITE)
        g.text(540, 790, "BUCHSTABEN", 40, F_HEAD_B, GREY)
        return
    # broken into parts
    k_strike = clamp01((t - T("abgeschafft")) / 0.35)
    for i, p in enumerate(PARTS):
        sc = pop(t, t_w1 + 0.08 * i, 0.3)
        y = 50 + i * 82
        g.text(540, y, p, 70 * sc, F_HEAD, YEL if i % 2 == 0 else WHITE)
        if k_strike > 0:
            wv = text_w(p, 70, F_HEAD) / 2 + 20
            g.line([(540 - wv, y + 4), (540 - wv + 2 * wv * clamp01(k_strike * 1.5 - i * 0.08), y + 4)], RED, 12)
    g.text(540, 600, "63", 150 * pop(t, t_w1), F_HEAD, WHITE)
    g.text(540, 700, "BUCHSTABEN", 40 * pop(t, t_w1), F_HEAD_B, GREY)
    if t >= T("2013"):
        chip(g, 900, 610, "2013", pop(t, T("2013")), fill=RED, fg=WHITE, size=42)
    if t >= T("abgeschafft"):
        draw_stamp(g, "ABGESCHAFFT", RED, 540, 260, t, T("abgeschafft"), angle=-10, size=74)


def sc_cta(g, t):
    T = lambda w, o=0: at("cta", w, o)  # noqa: E731
    sc = pop(t, T("Was"), 0.45)
    if sc > 0.02:
        w, h = 920 * sc, 440 * sc
        cx, cy = 540, 300
        g.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, fill=WHITE, r=40 * sc)
        g.poly([(cx - 160 * sc, cy + h / 2 - 2), (cx - 60 * sc, cy + h / 2 - 2), (cx - 190 * sc, cy + h / 2 + 90 * sc)], fill=WHITE)
        lines = ["Was ist für dich", "das SELTSAMSTE", "an Deutschland?"]
        for i, ln in enumerate(lines):
            g.text(cx, cy - 120 * sc + i * 120 * sc, ln, 66 * sc, F_HEAD, RED if "SELTSAM" in ln else INK)
    if t >= T("Kommentare"):
        s2 = pop(t, T("Kommentare"))
        chip(g, 560, 640, "IN DIE KOMMENTARE", s2, fill=YEL, fg=INK, size=48)
        draw_emoji(g, "💬", 560 - (text_w("IN DIE KOMMENTARE", 48, F_HEAD_B) / 2 + 70) * s2, 640, 90, s2)
    if t >= T("folge"):
        s3 = pop(t, T("folge"))
        chip(g, 540, 790, "+ FOLGEN", s3, fill=RED, fg=WHITE, size=48)


SCENE_FN = dict(hook=sc_hook, bielefeld=sc_bielefeld, knast=sc_knast, rasen=sc_rasen,
                autobahn=sc_autobahn, wort=sc_wort, cta=sc_cta)

HEADS = dict(
    hook=("AKTE D · STRENG GEHEIM", "Deutschland ist *seltsam*"),
    bielefeld=("BEWEIS 1/5", "Bielefeld gibt es *nicht*?"),
    knast=("BEWEIS 2/5", "Ausbrechen ist *straffrei*"),
    rasen=("BEWEIS 3/5", "Sonntags Rasen mähen? *Verboten*"),
    autobahn=("BEWEIS 4/5", "Leerer Tank = *Bußgeld*"),
    wort=("BEWEIS 5/5", "Das *Monster-Wort*"),
    cta=("DEINE MEINUNG", "Und jetzt *du*"),
)


# ------------------------------------------------------------------ static layers
def make_bg():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H * 0.45) / (H * 0.6)) ** 2)
    glow = np.clip(1 - r, 0, 1) ** 2
    base = np.array(BG, np.float32)[None, None, :] + glow[..., None] * np.array([18, 18, 34], np.float32)
    vig = np.clip(1.15 - r * 0.55, 0.45, 1.0)
    return np.clip(base * vig[..., None], 0, 255).astype(np.uint8)


BG_ARR = None
GRAIN = None
SCAN = None


def init():
    global BG_ARR, GRAIN, SCAN
    BG_ARR = make_bg()
    rng = np.random.default_rng(7)
    GRAIN = [rng.normal(0, 7, (H // 2, W // 2)).astype(np.float32).repeat(2, 0).repeat(2, 1) for _ in range(6)]
    SCAN = np.ones((H, 1, 1), np.float32)
    SCAN[::4] = 0.86
    SCAN[1::4] = 0.94


def head_lines(text, size, maxw):
    words, lines, cur = text.split(), [], []
    for w in words:
        trial = " ".join(x.replace("*", "") for x in cur + [w])
        if cur and text_w(trial.upper(), size, F_HEAD) > maxw:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    lines.append(cur)
    return lines


def draw_header(frame, d, t, si):
    key = KEYS[si]
    # REC + label + timecode
    if int(t * 2) % 2 == 0:
        d.ellipse([60, 78, 90, 108], fill=RED)
    d.text((104, 94), "REC", font=font(F_MONO, 34), fill=WHITE, anchor="lm")
    d.text((W - 60, 94), "%02d:%02d:%02d" % (int(t // 60), int(t % 60), int((t * FPS) % FPS)),
           font=font(F_MONO, 34), fill=(200, 200, 205), anchor="rm")
    d.text((W / 2, 94), "SELTSAMES DEUTSCHLAND", font=font(F_HEAD_B, 30), fill=YEL, anchor="mm")
    kicker, head = HEADS[key]
    tl = t - OFF[si]
    kk = pop(tl, 0.05)
    if kk > 0.02:
        f = font(F_HEAD_B, int(34 * kk))
        tw = f.getlength(kicker)
        col = RED if key != "cta" else YEL
        d.rounded_rectangle([W / 2 - tw / 2 - 28, 196 - 30 * kk, W / 2 + tw / 2 + 28, 196 + 30 * kk],
                            radius=30, fill=col)
        d.text((W / 2, 196), kicker, font=f, fill=WHITE if col == RED else INK, anchor="mm")
    # typed headline
    size = 76
    lines = head_lines(head, size, 940)
    shown = int(max(0.0, tl - 0.15) * 34)
    y = 320
    cnt = 0
    f = font(F_HEAD, size)
    for ln in lines:
        plain = [w.replace("*", "") for w in ln]
        lw = f.getlength(" ".join(plain).upper())
        x = W / 2 - lw / 2
        for wi, w in enumerate(ln):
            hl = w.startswith("*")
            word = (w.replace("*", "") + (" " if wi < len(ln) - 1 else "")).upper()
            for c in word:
                if cnt >= shown:
                    break
                d.text((x, y), c, font=f, fill=YEL if hl else WHITE, anchor="ls")
                x += f.getlength(c)
                cnt += 1
        y += 96


# ------------------------------------------------------------------ captions
def build_caps():
    caps = []
    for si, s in enumerate(TIM):
        words = s["words"]
        cur = []
        for i, w in enumerate(words):
            if w["text"] == WORD:
                if cur:
                    caps.append(cur)
                cur = []
                continue
            gap = w["start"] - words[i - 1]["end"] if i else 0
            chars = sum(len(x["text"]) for x in cur) + len(w["text"])
            if cur and (len(cur) >= 3 or gap > 0.28 or chars > 20):
                caps.append(cur)
                cur = []
            cur.append(dict(text=w["text"], start=OFF[si] + w["start"], end=OFF[si] + w["end"], si=si))
        if cur:
            caps.append(cur)
    out = []
    for i, c in enumerate(caps):
        end = c[-1]["end"] + 0.25
        if i + 1 < len(caps):
            end = min(max(end, c[-1]["end"]), caps[i + 1][0]["start"])
        out.append((c[0]["start"], end, c))
    return out


CAPS = build_caps()


def draw_caption(frame, d, t):
    for a, b, words in CAPS:
        if a - 0.04 <= t < b:
            break
    else:
        return
    size = 64
    f = font(F_HEAD, size)
    txts = [w["text"].upper() for w in words]
    total = f.getlength(" ".join(txts))
    if total > 980:
        size = int(size * 980 / total)
        f = font(F_HEAD, size)
        total = f.getlength(" ".join(txts))
    k = ease_back((t - a) / 0.18)
    y = 1590 - (1 - clamp01(k)) * 20
    x = W / 2 - total / 2
    for w, tx in zip(words, txts):
        active = w["start"] - 0.04 <= t < w["end"] + 0.12
        d.text((x, y), tx, font=f, fill=YEL if active else WHITE, anchor="lm",
               stroke_width=9, stroke_fill=(0, 0, 0))
        x += f.getlength(tx + " ")


# ------------------------------------------------------------------ frame
GLITCHES = sorted([o for o in OFF[1:]] + [at("hook", "seltsam"), at("bielefeld", "nicht", 0),
                                          at("wort", "abgeschafft")])


def glitch_amount(t):
    g = 0.0
    for gt in GLITCHES:
        if gt - 0.05 <= t < gt + 0.32:
            g = max(g, 1 - abs(t - gt - 0.08) / 0.3)
    if t < 0.25:
        g = max(g, 1 - t / 0.25)
    return clamp01(g)


def render_frame(fi):
    t = fi / FPS
    si = scene_at(t)
    frame = Image.fromarray(BG_ARR).convert("RGBA")
    stage = Image.new("RGBA", (SW * SS, SH * SS), (0, 0, 0, 0))
    SCENE_FN[KEYS[si]](G(stage), t)
    stage = stage.reduce(SS)
    frame.alpha_composite(stage, (SX, SY))
    d = ImageDraw.Draw(frame)
    draw_header(frame, d, t, si)
    draw_caption(frame, d, t)
    # progress bar
    d.rectangle([0, H - 10, W, H], fill=(30, 32, 46))
    d.rectangle([0, H - 10, int(W * t / TOTAL), H], fill=YEL)
    a = np.asarray(frame.convert("RGB")).astype(np.float32)
    a += GRAIN[fi % len(GRAIN)][..., None]
    a *= SCAN
    gk = glitch_amount(t)
    if gk > 0:
        rng = np.random.default_rng(fi)
        sh = int(18 * gk) + 2
        a[..., 0] = np.roll(a[..., 0], sh, axis=1)
        a[..., 2] = np.roll(a[..., 2], -sh, axis=1)
        for _ in range(int(10 * gk)):
            y0 = int(rng.integers(0, H - 80))
            hh = int(rng.integers(10, 90))
            a[y0:y0 + hh] = np.roll(a[y0:y0 + hh], int(rng.integers(-120, 120) * gk), axis=1)
        a += 40 * gk * (rng.random() < 0.3)
    return np.clip(a, 0, 255).astype(np.uint8)


def _worker_init():
    init()


def _render_chunk(args):
    i0, i1 = args
    return [render_frame(i).tobytes() for i in range(i0, i1)]


# ------------------------------------------------------------------ audio
SR = 44100


def _env(n, a, dcy):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / dcy)


def sfx_whoosh(rng):
    n = int(0.5 * SR)
    x = rng.normal(0, 1, n)
    x = np.convolve(x, np.ones(30) / 30, mode="same")
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return x * e * 0.5


def sfx_glitch(rng):
    n = int(0.28 * SR)
    sq = np.sign(np.sin(2 * np.pi * rng.uniform(300, 900) * np.arange(n) / SR))
    noise = rng.normal(0, 1, n)
    gate = (np.arange(n) // int(SR * 0.02)) % 2
    return (0.25 * sq + 0.35 * noise) * gate * _env(n, 0.002, 0.2)


def sfx_pop():
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    f = 900 * np.exp(-t * 30) + 300
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.03) * 0.5


def sfx_thud(rng):
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * (60 + 80 * np.exp(-t * 25)) * t) * _env(n, 0.001, 0.12)
    return (body + rng.normal(0, 1, n) * _env(n, 0.001, 0.02) * 0.6) * 0.9


def sfx_ching():
    n = int(0.8 * SR)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((2093, 0.5), (2637, 0.35), (3136, 0.25), (4186, 0.15)))
    x2 = np.zeros(n)
    d = int(0.09 * SR)
    x2[d:] = x[:-d]
    return (x * _env(n, 0.001, 0.12) + x2 * _env(n, 0.001, 0.35)) * 0.35


def drone_bed(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    lfo = 0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t)
    x = (np.sin(2 * np.pi * 55 * t) * 0.5 + np.sin(2 * np.pi * 55.4 * t) * 0.4 +
         np.sin(2 * np.pi * 82.4 * t + np.sin(2 * np.pi * 0.2 * t)) * 0.25 * lfo +
         np.sin(2 * np.pi * 164.8 * 1.004 * t) * 0.08 * (1 - lfo))
    # eerie music-box notes (minor), every ~1.1 s
    notes = [659.3, 587.3, 523.3, 493.9, 440.0, 523.3, 493.9, 415.3]
    step = 1.1
    for i in range(int(dur / step)):
        f = notes[i % len(notes)]
        s = int(i * step * SR)
        m = min(int(1.4 * SR), n - s)
        tt = np.arange(m) / SR
        x[s:s + m] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2 * tt)) * np.exp(-tt * 3.2) * 0.22
    # soft heartbeat kick
    for i in range(int(dur / 0.9)):
        s = int(i * 0.9 * SR)
        m = min(int(0.25 * SR), n - s)
        tt = np.arange(m) / SR
        x[s:s + m] += np.sin(2 * np.pi * (50 + 40 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14) * 0.7
    fade = np.minimum(1, np.minimum(t / 1.0, (dur - t) / 1.5))
    return x * fade * 0.11


def sfx_events():
    ev = []
    for o in OFF[1:]:
        ev.append(("whoosh", o - 0.15))
    for gt in GLITCHES:
        ev.append(("glitch", gt))
    pops = [at("hook", "Ordnung"), at("hook", "Pünktlichkeit"), at("hook", "Regeln"), at("hook", "fünf"),
            at("bielefeld", "Bielefeld"), at("bielefeld", "1994"), at("bielefeld", "beweist"),
            at("knast", "Tür"), at("knast", "Kleidung"), at("knast", "Komplize"),
            at("rasen", "Sonntags"), at("rasen", "Rasen"), at("rasen", "Den"),
            at("autobahn", "Autobahn"), at("autobahn", "ohne"), at("autobahn", "Bußgeld"), at("autobahn", "Anhalten"),
            at("wort", "Gesetz"), at("wort", "Dreiundsechzig"), at("wort", "2013"),
            at("cta", "Was"), at("cta", "Kommentare"), at("cta", "folge")]
    ev += [("pop", p) for p in pops]
    thuds = [at("bielefeld", "Gewonnen"), at("knast", "strafbar", 0), at("knast", "strafbar", 1),
             at("rasen", "verboten"), at("autobahn", "vermeidbar"), at("wort", "abgeschafft"),
             at("knast", "ausbricht")]
    ev += [("thud", p) for p in thuds]
    ev += [("ching", at("bielefeld", "Million")), ("ching", at("rasen", "fünfzigtausend"))]
    return ev


def make_audio(path):
    rng = np.random.default_rng(1)
    n = int(TOTAL * SR) + SR
    mix = np.zeros(n)
    mix[:int(TOTAL * SR)] += drone_bed(TOTAL)
    for kind, t0 in sfx_events():
        sig = dict(whoosh=lambda: sfx_whoosh(rng) * 0.35, glitch=lambda: sfx_glitch(rng) * 0.3, pop=lambda: sfx_pop() * 0.35,
                   thud=lambda: sfx_thud(rng) * 0.6, ching=lambda: sfx_ching())[kind]()
        s = max(0, int(t0 * SR))
        m = min(len(sig), n - s)
        mix[s:s + m] += sig[:m]
    mix = np.clip(mix, -1, 1)
    pcm = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
    import wave
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main():
    voice = BUILD / "voice.wav"
    lst = BUILD / "concat.txt"
    lst.write_text("".join(f"file '{s['audio']}'\n" for s in TIM))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-af", f"apad=pad_dur={TAIL}", "-ar", str(SR), "-ac", "2", str(voice)], check=True)
    sfx = BUILD / "sfx.wav"
    make_audio(sfx)
    mixed = BUILD / "mix.m4a"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(voice), "-i", str(sfx), "-filter_complex",
                    "[0:a]volume=1.0[v];[1:a]volume=0.9[s];[v][s]amix=inputs=2:duration=first:normalize=0,"
                    "loudnorm=I=-14:TP=-1.5:LRA=11[a]", "-map", "[a]", "-c:a", "aac", "-b:a", "192k", str(mixed)],
                   check=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(mixed), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
           "-preset", "slow", "-crf", "27", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest",
           "-movflags", "+faststart", str(OUT_VIDEO)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    chunks = [(i, min(i + 30, NFRAMES)) for i in range(0, NFRAMES, 30)]
    with Pool(os.cpu_count(), initializer=_worker_init) as pool:
        for k, frames in enumerate(pool.imap(_render_chunk, chunks)):
            for fb in frames:
                p.stdin.write(fb)
            if k % 10 == 0:
                print(f"{k * 30}/{NFRAMES}", flush=True)
    p.stdin.close()
    p.wait()
    print("wrote", OUT_VIDEO, round(TOTAL, 1), "s")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        init()
        out = BUILD / "stills"
        out.mkdir(exist_ok=True)
        for s in sys.argv[2:]:
            fi = int(float(s) * FPS)
            Image.fromarray(render_frame(fi)).save(out / f"still_{float(s):05.1f}.png")
            print(out / f"still_{float(s):05.1f}.png")
    else:
        main()
