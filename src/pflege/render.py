"""Render pflege-erbe-video.mp4 (1080x1920, 30 fps) as a flat 2D cartoon.

Flat colours, thick dark outlines, calm camera moves. Frames are drawn with
Pillow at 2x and downscaled; audio (voice + synthetic piano + clock ticks) is
mixed with numpy and muxed with ffmpeg.

    python3 tts.py                  # voice -> build/pflege/
    python3 render.py               # -> ../../pflege-erbe-video.mp4
    python3 render.py preview 2 10  # stills -> build/pflege/stills/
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
BUILD = ROOT / "build" / "pflege"
FONTS = ROOT / "fonts"
OUTFILE = ROOT / os.environ.get("VIDEO_OUT", "pflege-erbe-video.mp4")
W, H, FPS, SS = 1080, 1920, 30, 2
SR = 44100

F_SUB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
F_HAND = str(FONTS / "Caveat_700Bold.ttf")
F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SYM = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

OL = (40, 31, 38)
OW = 8
SKIN_Y = (240, 196, 160)
SKIN_W = (238, 203, 180)
SKIN_T = (226, 182, 150)
HAIR_Y = (52, 40, 40)
GREEN = (62, 146, 96)
GREEN_D = (44, 112, 72)
SWEAT = (152, 154, 160)
SWEAT_D = (120, 122, 130)
COAT = (40, 40, 48)
GOLD = (226, 178, 62)
WHITE = (255, 255, 255)
PAPER = (252, 248, 236)
RED = (214, 58, 64)
SNOW = (238, 243, 250)
TEAR = (120, 190, 240)

sys.path.insert(0, str(HERE))
from script import SCENES  # noqa: E402


@lru_cache(maxsize=None)
def font(path, size):
    return ImageFont.truetype(path, size)


def clamp01(x):
    return min(max(x, 0.0), 1.0)


def ease(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def lerp(a, b, t):
    return a + (b - a) * t


def lerpc(a, b, t):
    return tuple(int(lerp(a[i], b[i], t)) for i in range(3))


# ================================================================ timeline
TIM = json.loads((BUILD / "timings.json").read_text())
KEYS = [s["key"] for s in SCENES]
VIS0, AUD0, AUDLEN = [], [], []
_c = 0.0
for s, tm in zip(SCENES, TIM):
    VIS0.append(_c)
    _c += s["pause"]
    AUD0.append(_c)
    ln = min(tm["duration"], tm["words"][-1]["end"] + 0.32)
    AUDLEN.append(ln)
    _c += ln
Q_END = _c                     # end of the last spoken word
TOTAL = Q_END + 3.3
NFRAMES = int(math.ceil(TOTAL * FPS))
VIS0.append(TOTAL)


def wt(key, word, occ=0, lead=0.04):
    i = KEYS.index(key)
    n = 0
    for w in TIM[i]["words"]:
        if w["text"].strip(".,:!?„“").startswith(word):
            if n == occ:
                return AUD0[i] + w["start"] - lead
            n += 1
    raise KeyError((key, word, occ))


def sstart(key):
    return VIS0[KEYS.index(key)]


def astart(key):
    return AUD0[KEYS.index(key)]


# clock ticks: regular from ~18 s, slowing down, stopping before "Dann stirbt er"
T_STOP = astart("uhr") - 0.7
_ticks = [T_STOP]
for gap in (1.7, 1.4, 1.2, 1.05):
    _ticks.append(_ticks[-1] - gap)
_t = _ticks[-1] - 1.0
_t0 = sstart("umschlag") + 0.7
while _t > _t0:
    _ticks.append(_t)
    _t -= 1.0
TICKS = sorted(_ticks)


def tick_index(t):
    return sum(1 for x in TICKS if x <= t)


# ================================================================ subtitles
DISPLAY = {"einundneunzig,": "91,"}


def build_chunks():
    """2–4 words per caption: split at punctuation, then into balanced pieces."""
    chunks = []
    for i, s in enumerate(SCENES):
        toks = [DISPLAY.get(x, x) for x in s["text"].split()]
        timed, k = [], 0
        dash_after = set()
        clean = []
        for x in toks:
            if x in ("–", "-"):
                dash_after.add(len(clean) - 1)
            else:
                clean.append(x)
        for w in TIM[i]["words"]:
            n = len(w["text"].split())
            dur = (w["end"] - w["start"]) / n
            for j in range(n):
                if k < len(clean):
                    timed.append((AUD0[i] + w["start"] + j * dur, clean[k]))
                    k += 1
        clauses, cur = [], []
        for idx, it in enumerate(timed):
            cur.append(it)
            if it[1].rstrip("“”\"").endswith((".", ",", "!", "?", ":")) or idx in dash_after:
                clauses.append(cur)
                cur = []
        if cur:
            clauses.append(cur)
        merged = []
        for c in clauses:  # never leave a single word alone
            if len(c) == 1 and merged and len(merged[-1]) < 4:
                merged[-1] = merged[-1] + c
            else:
                merged.append(c)
        if len(merged) > 1 and len(merged[0]) == 1:
            merged[1] = merged[0] + merged[1]
            merged.pop(0)
        for c in merged:
            m = math.ceil(len(c) / 4)
            size = math.ceil(len(c) / m)
            for q in range(0, len(c), size):
                part = c[q:q + size]
                chunks.append([part[0][0], " ".join(x[1] for x in part)])
        chunks.append([AUD0[i] + AUDLEN[i] + 0.05, None])
    out = []
    for a, b in zip(chunks, chunks[1:] + [[TOTAL, None]]):
        if a[1]:
            out.append((a[0] - 0.05, b[0] - 0.05, a[1]))
    return out


CHUNKS = build_chunks()


# ================================================================ pen
class Pen:
    """Draws on a SS-times canvas using 1x coordinates."""

    def __init__(self, im):
        self.im = im
        self.d = ImageDraw.Draw(im)

    @staticmethod
    def p(pts):
        return [(x * SS, y * SS) for x, y in pts]

    @staticmethod
    def b(box):
        return [v * SS for v in box]

    def ellipse(self, box, fill, ol=OL, w=OW):
        self.d.ellipse(self.b(box), fill=fill, outline=ol if w else None, width=int(w * SS))

    def poly(self, pts, fill, ol=OL, w=OW):
        self.d.polygon(self.p(pts), fill=fill, outline=ol if w else None, width=int(w * SS))

    def rect(self, box, fill, r=0, ol=OL, w=OW):
        self.d.rounded_rectangle(self.b(box), radius=r * SS, fill=fill,
                                 outline=ol if w else None, width=int(w * SS))

    def chord(self, box, a0, a1, fill, ol=OL, w=OW):
        self.d.chord(self.b(box), a0, a1, fill=fill, outline=ol if w else None, width=int(w * SS))

    def pie(self, box, a0, a1, fill, ol=OL, w=OW):
        self.d.pieslice(self.b(box), a0, a1, fill=fill, outline=ol if w else None, width=int(w * SS))

    def arc(self, box, a0, a1, fill=OL, w=OW):
        self.d.arc(self.b(box), a0, a1, fill=fill, width=max(1, int(w * SS)))

    def line(self, pts, fill=OL, w=OW):
        self.d.line(self.p(pts), fill=fill, width=max(1, int(w * SS)), joint="curve")
        r = w / 2
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse(self.b((x - r + .5, y - r + .5, x + r - .5, y + r - .5)), fill=fill)

    def stroke(self, pts, fill, w, ol=OL, ow=OW):
        """Thick line with dark outline (limbs, branches)."""
        self.line(pts, ol, w + 2 * ow)
        self.line(pts, fill, w)

    def text(self, xy, s, path, size, fill, anchor="mm", stroke=0, sfill=OL):
        self.d.text((xy[0] * SS, xy[1] * SS), s, font=font(path, int(size * SS)), fill=fill,
                    anchor=anchor, stroke_width=int(stroke * SS), stroke_fill=sfill)

    def paste(self, layer, xy, angle=0):
        """Paste a 2x RGBA layer centred at 1x xy, optionally rotated."""
        if angle:
            layer = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
        x, y = int(xy[0] * SS - layer.width / 2), int(xy[1] * SS - layer.height / 2)
        self.im.alpha_composite(layer, (max(x, 0), max(y, 0)),
                                (max(-x, 0), max(-y, 0)))


def new_layer(w, h):
    im = Image.new("RGBA", (int(w * SS), int(h * SS)), (0, 0, 0, 0))
    return im, Pen(im)


def vgrad(P, y0, y1, c0, c1, x0=0, x1=W):
    for y in range(int(y0 * SS), int(y1 * SS)):
        t = (y / SS - y0) / max(1, (y1 - y0))
        P.d.line([(x0 * SS, y), (x1 * SS, y)], fill=lerpc(c0, c1, t))


# ================================================================ characters
def person(P, who, cx, cy, s=1.0, mouth="smile", eyes="open", brows="normal",
           look=(0, 0), talk=0.0, tears=(), red_eyes=False, body=True, blink=False):
    o = OW * max(0.85, s * 0.9)
    skin = {"you": SKIN_Y, "weber": SKIN_W, "thomas": SKIN_T}[who]
    S = lambda v: v * s  # noqa: E731
    if body:
        P.rect((cx - S(38), cy + S(60), cx + S(38), cy + S(170)), skin, r=S(10), w=o)
        cloth = {"you": GREEN, "weber": SWEAT, "thomas": COAT}[who]
        torso = [(cx - S(110), cy + S(140)), (cx + S(110), cy + S(140)), (cx + S(205), cy + S(215)),
                 (cx + S(228), cy + S(760)), (cx - S(228), cy + S(760)), (cx - S(205), cy + S(215))]
        P.poly(torso, cloth, w=o)
        if who == "you":
            P.poly([(cx - S(52), cy + S(140)), (cx + S(52), cy + S(140)), (cx, cy + S(250))], WHITE, w=o)
            P.poly([(cx - S(110), cy + S(140)), (cx - S(50), cy + S(140)), (cx - S(8), cy + S(300)),
                    (cx - S(80), cy + S(230))], GREEN_D, w=o)
            P.poly([(cx + S(110), cy + S(140)), (cx + S(50), cy + S(140)), (cx + S(8), cy + S(300)),
                    (cx + S(80), cy + S(230))], GREEN_D, w=o)
            P.line([(cx, cy + S(300)), (cx, cy + S(760))], OL, o * 0.7)
            P.rect((cx + S(48), cy + S(300), cx + S(158), cy + S(358)), WHITE, r=S(8), w=o * 0.7)
            P.rect((cx + S(48), cy + S(300), cx + S(158), cy + S(318)), (70, 120, 200), r=S(6), w=0)
            P.line([(cx + S(64), cy + S(338)), (cx + S(140), cy + S(338))], (120, 120, 130), S(6))
        elif who == "weber":
            P.poly([(cx - S(50), cy + S(140)), (cx + S(50), cy + S(140)), (cx + S(36), cy + S(205)),
                    (cx, cy + S(176)), (cx - S(36), cy + S(205))], (236, 236, 228), w=o * 0.8)
            for k in range(4):
                yy = cy + S(300 + k * 110)
                pts = []
                for j in range(9):
                    xx = cx - S(200) + j * S(50)
                    pts.append((xx, yy + (S(18) if j % 2 else 0)))
                P.line(pts, SWEAT_D, S(7))
        else:
            P.poly([(cx - S(55), cy + S(140)), (cx + S(55), cy + S(140)), (cx, cy + S(320))], WHITE, w=o)
            P.poly([(cx - S(14), cy + S(165)), (cx + S(14), cy + S(165)), (cx + S(20), cy + S(300)),
                    (cx, cy + S(330)), (cx - S(20), cy + S(300))], (30, 30, 34), w=o * 0.6)
            P.poly([(cx - S(110), cy + S(140)), (cx - S(55), cy + S(140)), (cx - S(8), cy + S(330)),
                    (cx - S(120), cy + S(260))], (28, 28, 34), w=o)
            P.poly([(cx + S(110), cy + S(140)), (cx + S(55), cy + S(140)), (cx + S(8), cy + S(330)),
                    (cx + S(120), cy + S(260))], (28, 28, 34), w=o)
    # ears + head
    for sx in (-1, 1):
        P.ellipse((cx + sx * S(96) - S(24), cy - S(22), cx + sx * S(96) + S(24), cy + S(34)), skin, w=o)
    P.ellipse((cx - S(98), cy - S(114), cx + S(98), cy + S(112)), skin, w=o)
    # hair
    if who == "you":
        P.chord((cx - S(106), cy - S(130), cx + S(106), cy + S(60)), 180, 360, HAIR_Y, w=o)
        P.poly([(cx - S(100), cy - S(36)), (cx - S(40), cy - S(70)), (cx + S(30), cy - S(52)),
                (cx + S(96), cy - S(78)), (cx + S(100), cy - S(36))], HAIR_Y, w=0)
        P.poly([(cx - S(104), cy - S(36)), (cx - S(84), cy + S(10)), (cx - S(80), cy - S(36))], HAIR_Y, w=0)
        P.poly([(cx + S(104), cy - S(36)), (cx + S(84), cy + S(10)), (cx + S(80), cy - S(36))], HAIR_Y, w=0)
    elif who == "weber":
        for sx in (-1, 1):
            P.ellipse((cx + sx * S(92) - S(30), cy - S(70), cx + sx * S(92) + S(30), cy + S(4)), (246, 246, 246), w=o * 0.8)
        P.ellipse((cx - S(30), cy - S(132), cx + S(18), cy - S(100)), (246, 246, 246), w=o * 0.7)
        for k in range(3):
            P.arc((cx - S(48), cy - S(92) + k * S(14), cx + S(48), cy - S(40) + k * S(14)), 200, 340, (196, 156, 140), S(4))
    else:
        P.chord((cx - S(104), cy - S(126), cx + S(104), cy + S(40)), 180, 360, (88, 80, 78), w=o)
        P.chord((cx - S(60), cy - S(110), cx + S(60), cy - S(40)), 180, 360, skin, w=0)
    # eyes
    ex = [cx - S(40) + look[0] * S(10), cx + S(40) + look[0] * S(10)]
    ey = cy - S(4) + look[1] * S(8)
    if red_eyes:
        for x in ex:
            P.ellipse((x - S(26), ey - S(20), x + S(26), ey + S(26)), (236, 150, 152), w=0)
    for k, x in enumerate(ex):
        e = eyes if not (blink and eyes == "open") else "shut"
        if eyes == "wink" and k == 1:
            e = "happy"
        elif eyes == "wink":
            e = "open"
        if e in ("open", "wet"):
            P.ellipse((x - S(13), ey - S(19), x + S(13), ey + S(19)), OL, w=0)
            P.ellipse((x - S(6), ey - S(14), x + S(3), ey - S(5)), WHITE, w=0)
            if e == "wet":
                P.ellipse((x + S(1), ey + S(3), x + S(8), ey + S(10)), WHITE, w=0)
        elif e == "happy":
            P.arc((x - S(18), ey - S(12), x + S(18), ey + S(22)), 200, 340, OL, o * 0.9)
        elif e == "shut":
            P.arc((x - S(18), ey - S(18), x + S(18), ey + S(10)), 20, 160, OL, o * 0.9)
        elif e == "sleepy":
            P.ellipse((x - S(13), ey - S(12), x + S(13), ey + S(19)), OL, w=0)
            P.chord((x - S(18), ey - S(24), x + S(18), ey + S(14)), 180, 360, skin, w=0)
            P.line([(x - S(18), ey - S(5)), (x + S(18), ey - S(5))], OL, o * 0.8)
    if who == "weber":
        for x, sx in zip(ex, (-1, 1)):
            P.line([(x + sx * S(26), ey + S(4)), (x + sx * S(36), ey - S(2))], (190, 150, 135), S(4))
            P.line([(x + sx * S(26), ey + S(12)), (x + sx * S(36), ey + S(14))], (190, 150, 135), S(4))
    # brows
    bc = (240, 240, 240) if who == "weber" else (HAIR_Y if who == "you" else (70, 62, 60))
    bw = o * ((1.6 if s < 2 else 0.9) if who == "weber" else 1.0)
    for x, sx in zip(ex, (-1, 1)):
        if brows == "sad":
            pts = [(x + sx * S(22), ey - S(30)), (x - sx * S(12), ey - S(44))]
        elif brows == "up":
            pts = [(x + sx * S(22), ey - S(42)), (x - sx * S(14), ey - S(50))]
        elif brows == "cheeky" and sx == 1:
            pts = [(x + S(22), ey - S(52)), (x - S(14), ey - S(46))]
        else:
            pts = [(x + sx * S(22), ey - S(34)), (x - sx * S(14), ey - S(38))]
        if who == "weber":
            P.stroke(pts, bc, bw, ow=o * 0.5)
        else:
            P.line(pts, bc, bw)
    # nose + cheeks
    P.arc((cx - S(14), cy + S(6), cx + S(16), cy + S(40)), 300, 120, (180, 120, 100), o * 0.7)
    blush = tuple(max(0, c - d) for c, d in zip(skin, (0, 40, 40)))
    for sx in (-1, 1):
        P.ellipse((cx + sx * S(62) - S(16), cy + S(30), cx + sx * S(62) + S(16), cy + S(46)), blush, w=0)
    # mouth
    my = cy + S(60)
    if who == "weber":
        P.chord((cx - S(36), my - S(30), cx + S(36), my - S(2)), 180, 360, (246, 246, 246), w=o * 0.7)
        my += S(10)
    if talk > 0.05:
        h = S(8 + 26 * talk)
        P.ellipse((cx - S(20), my - h / 2 + S(6), cx + S(20), my + h / 2 + S(8)), (110, 40, 46), w=o * 0.8)
    elif mouth == "smile":
        P.arc((cx - S(32), my - S(22), cx + S(32), my + S(16)), 25, 155, OL, o * 0.85)
    elif mouth == "grin":
        P.chord((cx - S(42), my - S(14), cx + S(42), my + S(40)), 0, 180, (110, 40, 46), w=o * 0.85)
        P.rect((cx - S(30), my + S(10), cx + S(30), my + S(18)), WHITE, w=0)
    elif mouth == "laugh":
        P.ellipse((cx - S(34), my - S(4), cx + S(34), my + S(50)), (110, 40, 46), w=o * 0.85)
        P.chord((cx - S(20), my + S(22), cx + S(20), my + S(48)), 180, 360, (236, 120, 130), w=0)
    elif mouth == "sad":
        P.arc((cx - S(28), my + S(4), cx + S(28), my + S(40)), 205, 335, OL, o * 0.85)
    elif mouth == "o":
        P.ellipse((cx - S(12), my + S(2), cx + S(12), my + S(26)), (110, 40, 46), w=o * 0.8)
    else:
        P.line([(cx - S(18), my + S(14)), (cx + S(18), my + S(14))], OL, o * 0.85)
    for tp in tears:  # tear drops, tp in 0..1 = progress down the cheek
        for x in (ex[0] - S(6), ex[1] + S(6)):
            y = ey + S(22) + tp * S(80)
            P.ellipse((x - S(8), y - S(8), x + S(8), y + S(12)), TEAR, w=o * 0.5)


def hand(P, x, y, r, skin, angle=0, thumb=True, o=OW):
    if thumb:
        a = math.radians(angle)
        tx, ty = x + math.cos(a) * r * 0.9, y - math.sin(a) * r * 0.9
        P.ellipse((tx - r * 0.45, ty - r * 0.45, tx + r * 0.45, ty + r * 0.45), skin, w=o)
    P.ellipse((x - r, y - r, x + r, y + r), skin, w=o)


def watch(P, x, y, r):
    P.rect((x - r * 0.7, y - r * 1.5, x + r * 0.7, y + r * 1.5), (110, 70, 40), r=r * 0.3, w=OW * 0.6)
    P.ellipse((x - r, y - r, x + r, y + r), GOLD, w=OW * 0.6)
    P.ellipse((x - r * 0.65, y - r * 0.65, x + r * 0.65, y + r * 0.65), (250, 244, 226), w=0)


def rot(pts, cx, cy, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def card(P, x, y, ang, suit="♥", back=False):
    w, h = 70, 100
    pts = rot([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], x, y, ang)
    P.poly(pts, (190, 60, 70) if back else WHITE, w=5)
    if not back:
        P.text((x, y), suit, F_SYM, 44, RED if suit in "♥♦" else OL)


def envelope(P, cx, cy, w, h, flap_open=0.0, seal=False, label=None, fill=WHITE):
    P.rect((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), fill, r=6)
    P.line([(cx - w / 2 + 6, cy + h / 2 - 6), (cx, cy + h * 0.05), (cx + w / 2 - 6, cy + h / 2 - 6)], (200, 196, 186), 5)
    fy = cy - h / 2 + h * 0.55 * (1 - 2 * flap_open)
    P.poly([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx, fy)], (244, 240, 230), w=6)
    if seal:
        P.ellipse((cx - h * 0.13, fy - h * 0.15, cx + h * 0.13, fy + h * 0.11), (170, 30, 40), w=5)
    if label:
        P.text((cx, cy + h * 0.22), label, F_HAND, h * 0.2, (40, 50, 90))


def snowfall(P, t, n=110, seed=3, area=(0, 0, W, H), big=1.0):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = area
    for _ in range(n):
        x = rnd.uniform(x0, x1)
        sp = rnd.uniform(40, 110)
        y = (rnd.uniform(0, y1 - y0) + sp * t) % (y1 - y0) + y0
        x += math.sin(t * rnd.uniform(0.5, 1.2) + rnd.uniform(0, 6)) * 18
        r = rnd.uniform(3, 8) * big
        P.ellipse((x - r, y - r, x + r, y + r), WHITE, w=0)


# ================================================================ backgrounds
_BG = {}


def tree(P, x, y, ln, ang, depth, rnd, col):
    if depth == 0 or ln < 12:
        return
    x2 = x + math.cos(math.radians(ang)) * ln
    y2 = y - math.sin(math.radians(ang)) * ln
    P.line([(x, y), (x2, y2)], col, max(2, depth * 3.2))
    for d in (-1, 1):
        tree(P, x2, y2, ln * rnd.uniform(0.62, 0.78), ang + d * rnd.uniform(18, 38), depth - 1, rnd, col)


def bg_cemetery():
    im = Image.new("RGBA", (W * SS, H * SS))
    P = Pen(im)
    vgrad(P, 0, 1100, (122, 138, 166), (206, 212, 224))
    P.ellipse((-300, 880, 700, 1240), (214, 222, 236), w=0)
    P.ellipse((380, 900, 1400, 1260), (222, 228, 240), w=0)
    rnd = random.Random(7)
    for x, y, ln in ((120, 1010, 210), (960, 1000, 240), (700, 980, 120)):
        tree(P, x, y, ln, 90 + rnd.uniform(-4, 4), 7, rnd, (88, 82, 92))
    for x in (90, 250, 520, 820):  # distant graves
        P.rect((x - 34, 1000, x + 34, 1080), (150, 154, 166), r=28, w=5)
        P.ellipse((x - 36, 994, x + 36, 1014), SNOW, w=0)
    vgrad(P, 1060, H, (226, 233, 244), (244, 247, 252))
    P.line([(0, 1060), (W, 1060)], (196, 206, 222), 6)
    return im


def grave(P, x0, y0, x1, y1, text=True):
    P.rect((x0, y0, x1, y1), (146, 148, 160), r=(x1 - x0) * 0.45)
    P.ellipse((x0 - 10, y0 - 22, x1 + 10, y0 + 40), SNOW, w=OW * 0.8)
    cx = (x0 + x1) / 2
    if text:
        P.line([(cx, y0 + 70), (cx, y0 + 150)], (92, 94, 106), 10)
        P.line([(cx - 28, y0 + 96), (cx + 28, y0 + 96)], (92, 94, 106), 10)
        P.text((cx, y0 + 205), "Heinrich", F_SERIF, 34, (70, 72, 84))
        P.text((cx, y0 + 250), "WEBER", F_SERIF, 44, (70, 72, 84))
        P.text((cx, y0 + 300), "1935 – 2026", F_SERIF, 26, (70, 72, 84))
    # wreath + candle
    P.ellipse((cx - 90, y1 - 40, cx + 90, y1 + 40), (60, 110, 70), w=OW * 0.8)
    P.ellipse((cx - 50, y1 - 18, cx + 50, y1 + 18), (146, 148, 160), w=OW * 0.6)
    for a in range(0, 360, 60):
        P.ellipse((cx + math.cos(math.radians(a)) * 70 - 12, y1 + math.sin(math.radians(a)) * 30 - 12,
                   cx + math.cos(math.radians(a)) * 70 + 12, y1 + math.sin(math.radians(a)) * 30 + 12), WHITE, w=4)


def bg_kitchen():
    im = Image.new("RGBA", (W * SS, H * SS))
    P = Pen(im)
    vgrad(P, 0, H, (252, 198, 128), (236, 146, 78))
    for x in range(40, W, 110):
        P.rect((x, 0, x + 40, 1100), (246, 184, 112), w=0)
    # window with evening sun
    P.rect((610, 150, 960, 560), (255, 224, 150), r=10)
    P.ellipse((700, 330, 860, 490), (255, 246, 200), w=0)
    P.line([(785, 150), (785, 560)], OL, 10)
    P.line([(610, 355), (960, 355)], OL, 10)
    # family photo
    P.rect((120, 190, 360, 400), (150, 96, 60), r=8)
    P.rect((142, 212, 338, 378), (255, 236, 200), r=4, w=5)
    P.ellipse((180, 250, 230, 300), SKIN_W, w=4)
    P.rect((172, 296, 238, 378), (120, 120, 160), r=10, w=4)
    P.ellipse((262, 288, 298, 324), SKIN_T, w=4)
    P.rect((256, 320, 304, 378), (220, 120, 90), r=10, w=4)
    # pendant lamp
    P.line([(540, 0), (540, 120)], OL, 6)
    P.chord((440, 100, 640, 260), 180, 360, (214, 98, 64))
    return im


def kitchen_table(P, cloth=(255, 232, 196), check=(240, 170, 110)):
    P.poly([(-20, 1040), (W + 20, 1040), (W + 20, H + 20), (-20, H + 20)], cloth)
    for k in range(-6, 14):
        x = k * 120
        P.line([(x, 1046), (x - 300, H)], check, 22)
    P.line([(-20, 1040), (W + 20, 1040)], OL, OW)


def bg_bedroom():
    im = Image.new("RGBA", (W * SS, H * SS))
    P = Pen(im)
    vgrad(P, 0, H, (106, 96, 140), (70, 62, 98))
    P.rect((660, 120, 1000, 520), (40, 44, 80), r=10)
    P.ellipse((820, 190, 900, 270), (250, 240, 200), w=0)
    for (x, y) in ((720, 200), (760, 400), (950, 330), (700, 460)):
        P.ellipse((x - 5, y - 5, x + 5, y + 5), WHITE, w=0)
    P.line([(830, 120), (830, 520)], OL, 10)
    # headboard
    P.rect((60, 540, 720, 1500), (150, 100, 70), r=40)
    return im


def bg_home():
    im = Image.new("RGBA", (W * SS, H * SS))
    P = Pen(im)
    vgrad(P, 0, H, (88, 112, 132), (56, 72, 92))
    P.ellipse((700, 60, 1300, 660), (120, 136, 140), w=0)
    P.line([(860, 0), (860, 200)], OL, 6)
    P.chord((770, 180, 950, 330), 180, 360, (240, 200, 110))
    P.rect((80, 220, 380, 640), (64, 82, 102), r=8, w=6)
    for k in range(4):
        P.rect((100, 250 + k * 95, 360, 320 + k * 95), (100, 120, 140), r=4, w=4)
    return im


def get_bg(name):
    if name not in _BG:
        _BG[name] = {"cemetery": bg_cemetery, "kitchen": bg_kitchen,
                     "bedroom": bg_bedroom, "home": bg_home}[name]()
    return _BG[name].copy()


# ================================================================ scenes
def blinking(t, seed=0):
    p = (t + seed * 1.7) % 3.7
    return p < 0.12


def talk_amp(t, t0, t1):
    if not (t0 <= t <= t1):
        return 0.0
    return 0.5 + 0.5 * math.sin(t * 26) * math.sin(t * 7.3 + 1)


def you_holding_envelope(P, cx, cy, s, t, eyes="open", look=(0.6, 0.8), mouth="sad", brows="sad"):
    person(P, "you", cx, cy, s, mouth=mouth, eyes=eyes, brows=brows, look=look, blink=blinking(t))
    S = lambda v: v * s  # noqa: E731
    br = math.sin(t * 1.6) * S(4)
    envelope(P, cx + S(10), cy + S(410) + br, S(250), S(165))
    P.stroke([(cx - S(195), cy + S(240)), (cx - S(215), cy + S(500)), (cx - S(110), cy + S(440) + br)], GREEN, S(70), ow=OW * s * 0.9)
    P.stroke([(cx + S(195), cy + S(240)), (cx + S(215), cy + S(500)), (cx + S(130), cy + S(420) + br)], GREEN, S(70), ow=OW * s * 0.9)
    hand(P, cx - S(110), cy + S(430) + br, S(36), SKIN_Y, angle=60, o=OW * s * 0.9)
    hand(P, cx + S(130), cy + S(412) + br, S(36), SKIN_Y, angle=120, o=OW * s * 0.9)


def sc_hook(P, t, T):
    grave(P, 640, 560, 960, 1110)
    you_holding_envelope(P, 330, 560, 1.12, t, look=(0.8, 0.6))
    vgrad(P, 1330, H, (236, 241, 250), (248, 250, 254))
    P.ellipse((-200, 1270, 700, 1420), (236, 241, 250), w=0)
    P.ellipse((400, 1290, 1300, 1430), (240, 244, 251), w=0)
    snowfall(P, T)
    return (520, 820), 1.0 + 0.07 * ease(t / 4.2)


def sc_karten(P, t, T):
    cheat = wt("karten", "Beim")
    laugh = wt("karten", "geschummelt")
    say0, say1 = wt("karten", "Ich"), astart("karten") + AUDLEN[KEYS.index("karten")]
    bob = math.sin(T * 9) * 6 if T > laugh else 0
    wx, wy = 300, 600
    person(P, "weber", wx, wy, 1.0,
           mouth="grin" if T > cheat else "smile",
           eyes="wink" if cheat + 0.4 < T < laugh + 0.4 else ("happy" if T > say1 - 0.2 else "open"),
           brows="cheeky" if T > cheat else "normal", look=(0.6, 0.2),
           talk=talk_amp(T, say0, say1) * 0.8, blink=blinking(t, 1))
    yx, yy = 790, 620
    person(P, "you", yx, yy + bob, 1.0, mouth="laugh" if T > laugh else "smile",
           eyes="happy" if T > laugh else "open", look=(-0.6, 0.3), blink=blinking(t, 2))
    # Weber's arms: fan of cards in his left hand, right hand pulls a card out of his sleeve
    P.stroke([(wx + 190, wy + 250), (wx + 210, wy + 470), (wx + 120, wy + 420)], SWEAT, 66)
    for k, a in enumerate((-25, -10, 5, 20)):
        card(P, wx + 110 + k * 12, wy + 350, a, "♠♥♣♦"[k])
    hand(P, wx + 120, wy + 420, 34, SKIN_W, angle=100)
    pull = ease_out((T - cheat) / 1.4)
    cuff = (wx - 70, wy + 455)
    if T > cheat - 0.2:
        card(P, cuff[0] + 10 * pull, cuff[1] - 120 * pull, -14, "♥")
    P.stroke([(wx - 190, wy + 250), (wx - 225, wy + 500), cuff], SWEAT, 66)
    watch(P, cuff[0] - 26, cuff[1] + 10, 22)
    hand(P, cuff[0] + 30, cuff[1] - 6, 34, SKIN_W, angle=40)
    # your arms resting on the table
    P.stroke([(yx - 190, yy + 260), (yx - 210, yy + 440), (yx - 120, yy + 470)], GREEN, 66)
    P.stroke([(yx + 190, yy + 260), (yx + 210, yy + 440), (yx + 120, yy + 470)], GREEN, 66)
    for k, a in enumerate((-12, 0, 12)):
        card(P, yx - 120 + k * 16, yy + 400, a, back=True)
    hand(P, yx - 120, yy + 470, 34, SKIN_Y, angle=60)
    hand(P, yx + 120, yy + 470, 34, SKIN_Y, angle=120)
    kitchen_table(P)
    for k, (x, y, a) in enumerate(((470, 1120, 8), (560, 1150, -12), (520, 1240, 20))):
        card(P, x, y, a, "♦♣♥"[k], back=k == 2)
    P.rect((170, 1140, 290, 1240), (250, 250, 246), r=14)
    P.arc((270, 1160, 320, 1220), 270, 90, OL, OW)
    P.rect((800, 1150, 920, 1250), (90, 140, 200), r=14)
    return (560, 820), 1.0 + 0.06 * ease(t / 7.5)


def sc_allein(P, t, T):
    weih, geb = wt("allein", "Weihnachten"), wt("allein", "Geburtstag")
    # wall calendar
    P.rect((150, 470, 360, 690), WHITE, r=10)
    P.rect((150, 470, 360, 530), RED, r=10)
    page = "24" if T < geb - 0.15 else "12"
    mon = "DEZ" if page == "24" else "MÄR"
    P.text((255, 502), mon, F_BOLD, 38, WHITE)
    flip = clamp01((T - (geb - 0.15)) / 0.25)
    if 0 < flip < 1:
        P.poly([(150, 530), (360, 530), (360, 530 + 160 * (1 - flip)), (150, 530 + 160 * (1 - flip))], (236, 236, 236), w=4)
    P.text((255, 615), page, F_BOLD, 96, OL)
    if T > weih - 0.1 and page == "24":
        P.poly([(400, 520), (440, 600), (360, 600)], (60, 130, 80), w=5)
    # empty chair (left), behind table
    P.rect((150, 760, 420, 1060), (140, 90, 56), r=20)
    for k in range(3):
        P.rect((185 + k * 75, 800, 235 + k * 75, 1040), (172, 116, 74), r=8, w=5)
    wx, wy = 740, 610
    person(P, "weber", wx, wy, 1.0, mouth="sad", eyes="sleepy" if (T % 4) < 3.1 else "open",
           brows="sad", look=(-0.7, 0.9))
    P.stroke([(wx - 190, wy + 250), (wx - 215, wy + 440), (wx - 120, wy + 480)], SWEAT, 66)
    P.stroke([(wx + 190, wy + 250), (wx + 215, wy + 440), (wx + 120, wy + 480)], SWEAT, 66)
    watch(P, wx - 150, wy + 470, 20)
    hand(P, wx - 120, wy + 480, 34, SKIN_W, angle=60)
    hand(P, wx + 120, wy + 480, 34, SKIN_W, angle=120)
    kitchen_table(P, (232, 220, 200), (214, 196, 170))
    # cake with candle
    cx, cy = 360, 1130
    P.rect((cx - 120, cy - 40, cx + 120, cy + 60), (250, 236, 220), r=20)
    P.rect((cx - 120, cy - 40, cx + 120, cy - 5), (236, 120, 150), r=16)
    P.rect((cx - 8, cy - 120, cx + 8, cy - 40), (120, 170, 230), r=4, w=5)
    fl = 1 + 0.15 * math.sin(T * 17) + 0.08 * math.sin(T * 31)
    P.ellipse((cx - 34 * fl, cy - 120 - 80 * fl, cx + 34 * fl, cy - 106), (255, 236, 150), w=0)
    P.ellipse((cx - 13, cy - 124 - 46 * fl, cx + 13, cy - 118), (255, 170, 60), w=4)
    # old phone, silent
    px, py = 700, 1160
    P.rect((px - 120, py - 40, px + 120, py + 70), (198, 186, 160), r=24)
    P.rect((px - 140, py - 90, px + 140, py - 40), (176, 164, 140), r=24)
    P.ellipse((px - 50, py - 30, px + 50, py + 60), (236, 230, 214), w=6)
    return (640, 860), 1.0 + 0.07 * ease(t / 6.0)


def sc_umschlag(P, t, T):
    close = wt("umschlag", "Das")
    if T < close - 0.05:
        # propped up in bed
        wx, wy = 330, 700
        P.rect((70, 860, 600, 1040), (236, 236, 244), r=60)  # pillow
        person(P, "weber", wx, wy, 1.0, mouth="smile", eyes="sleepy", brows="sad", look=(0.8, 0.3))
        trem = math.sin(T * 38) * 4 + math.sin(T * 23) * 3
        give = ease((T - (astart("umschlag") + 0.3)) / 1.6)
        hx, hy = lerp(560, 700, give), lerp(1040, 960, give) + trem
        # blanket
        P.poly([(0, 1060), (W, 1000), (W, H), (0, H)], (88, 130, 170))
        for k in range(5):
            P.line([(0, 1160 + k * 140), (W, 1100 + k * 140)], (70, 110, 150), 14)
        P.stroke([(wx + 180, 1080), (hx - 40, hy + 30)], SWEAT, 64)
        watch(P, hx - 60, hy + 30, 20)
        envelope(P, hx + 80, hy - 40, 240, 160)
        hand(P, hx, hy, 34, SKIN_W, angle=70)
        take = ease((T - wt("umschlag", "Umschlag") + 0.4) / 0.8)
        yx, yy = lerp(1200, hx + 175, take), lerp(1150, hy - 20, take)
        P.stroke([(1200, 1300), (yx, yy)], GREEN, 70)
        hand(P, yx, yy, 36, SKIN_Y, angle=110)
        # night table + lamp
        P.rect((820, 760, 1080, 1000), (130, 86, 60), r=14)
        P.ellipse((860, 470, 1060, 750), (255, 220, 140), w=0)
        P.rect((935, 620, 965, 760), (90, 70, 50), r=6, w=5)
        P.poly([(880, 530), (1020, 530), (1050, 640), (850, 640)], (240, 200, 120))
        P.rect((860, 700, 910, 760), (200, 230, 250), r=6, w=5)
        return (560, 900), 1.0 + 0.05 * ease(t / 3.0)
    # close-up of his eyes
    lt = T - close
    P.rect((-10, -10, W + 10, H + 10), (78, 70, 110), w=0)
    shine = 0.5 + 0.5 * math.sin(T * 2)
    person(P, "weber", 540, 820, 3.4, mouth="smile", eyes="wet", brows="sad",
           look=(0, 0.1 * shine), body=False, tears=(ease(lt / 3.0),) if lt > 1.0 else ())
    return (540, 760), 1.0 + 0.06 * ease(lt / 3.5)


def sc_uhr(P, t, T):
    P.rect((-10, -10, W + 10, H + 10), (120, 122, 132), w=0)
    for y in range(-200, H + 200, 70):  # knit
        for x in range(0, W + 70, 70):
            P.line([(x, y), (x + 35, y + 35), (x + 70, y)], (104, 106, 116), 10)
    P.poly([(-20, 620), (W + 20, 520), (W + 20, 1260), (-20, 1360)], SKIN_W)
    for k in range(5):
        P.arc((100 + k * 160, 1080, 220 + k * 160, 1140), 200, 340, (200, 160, 140), 4)
    cx, cy, r = 540, 930, 300
    P.poly([(cx - 170, 400), (cx + 170, 400), (cx + 150, 1460), (cx - 150, 1460)], (112, 70, 42))
    P.ellipse((cx - r - 30, cy - r - 30, cx + r + 30, cy + r + 30), GOLD, w=OW * 1.4)
    P.rect((cx + r + 10, cy - 30, cx + r + 60, cy + 30), GOLD, r=8)
    P.ellipse((cx - r, cy - r, cx + r, cy + r), (252, 246, 226), w=OW)
    for k in range(60):
        a = math.radians(k * 6)
        r0 = r - (46 if k % 5 == 0 else 24)
        P.line([(cx + math.sin(a) * r0, cy - math.cos(a) * r0),
                (cx + math.sin(a) * (r - 14), cy - math.cos(a) * (r - 14))], OL, 10 if k % 5 == 0 else 4)
    for k, n in ((0, "XII"), (3, "III"), (6, "VI"), (9, "IX")):
        a = math.radians(k * 30)
        P.text((cx + math.sin(a) * (r - 95), cy - math.cos(a) * (r - 95)), n, F_SERIF, 54, OL)
    ti = tick_index(T)
    sec = 40 + ti
    if TICKS[0] <= T and ti < len(TICKS):
        nxt = TICKS[ti] if ti < len(TICKS) else T
        _ = nxt
    jitter = 0
    if T > T_STOP and T < T_STOP + 0.5:
        jitter = math.sin((T - T_STOP) * 50) * 2 * (1 - (T - T_STOP) / 0.5)
    for ang, ln, wdt, col in ((10 * 30 + 9.5, 150, 22, OL), (9.5 * 6 * 1.0 + 0, 230, 14, OL)):
        a = math.radians(ang)
        P.line([(cx, cy), (cx + math.sin(a) * ln, cy - math.cos(a) * ln)], col, wdt)
    a = math.radians(sec * 6 + jitter)
    P.line([(cx - math.sin(a) * 50, cy + math.cos(a) * 50), (cx + math.sin(a) * 260, cy - math.cos(a) * 260)], RED, 7)
    P.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), RED, w=5)
    P.arc((cx - r + 30, cy - r + 30, cx + r - 30, cy + r - 30), 200, 250, WHITE, 14)
    return (540, 930), 1.0 + 0.12 * ease(t / 5.0)


def sc_sohn(P, t, T):
    grave(P, 860, 560, 1170, 1110, text=False)
    surp = wt("sohn", "rangegangen") + 0.3
    say0 = wt("sohn", "Ich")
    say1 = astart("sohn") + AUDLEN[KEYS.index("sohn")] - 0.2
    you_holding_envelope(P, 280, 600, 1.0, t, look=(0.9, 0.0) if T > say0 else (0.6, 0.6),
                         mouth="o" if T > surp else "sad", brows="up" if T > surp else "sad")
    tx, ty = 690, 520
    person(P, "thomas", tx, ty, 1.12, mouth="sad", eyes="open", brows="sad", look=(-0.6, 0.7),
           red_eyes=True, talk=talk_amp(T, say0, say1) * 0.5,
           tears=((t * 0.45) % 1, (t * 0.45 + 0.5) % 1), blink=blinking(t, 3))
    P.stroke([(tx - 220, ty + 290), (tx - 250, ty + 600)], COAT, 74)
    P.stroke([(tx + 220, ty + 290), (tx + 250, ty + 600)], COAT, 74)
    vgrad(P, 1330, H, (236, 241, 250), (248, 250, 254))
    P.ellipse((-200, 1270, 700, 1420), (236, 241, 250), w=0)
    P.ellipse((400, 1290, 1300, 1430), (240, 244, 251), w=0)
    snowfall(P, T, seed=5)
    return (540, 760), 1.0 + 0.06 * ease(t / 6.0)


def P_TW(txt, size):
    return font(F_HAND, int(size)).getlength(txt)


def letter_closeup(P, T, write0=None, write1=None, cx=540, cy=760, s=1.0):
    w, h = 640 * s, 420 * s
    envelope(P, cx, cy, w, h, seal=True, fill=(250, 244, 228))
    if write0 is not None:
        for txt, t0, yo in (("Für Thomas.", write0, 0.10), ("Falls er doch kommt.", write1, 0.27)):
            p = clamp01((T - t0) / 0.9)
            n = int(len(txt) * p)
            if n:
                P.text((cx - P_TW(txt, h * (0.17 if yo < 0.2 else 0.12)) / 2, cy + h * yo + h * 0.12), txt[:n],
                       F_HAND, h * (0.17 if yo < 0.2 else 0.12), (34, 46, 96), anchor="lm")


def sc_brief(P, t, T):
    cut = wt("brief", "Darin")
    if T < cut - 0.05:
        yx, yy = 540, 560
        person(P, "you", yx, yy, 1.0, mouth="neutral", eyes="open", brows="sad", look=(0, 1), blink=blinking(t))
        op = ease((T - wt("brief", "öffnest")) / 0.9)
        P.stroke([(yx - 190, yy + 250), (yx - 230, yy + 460), (yx - 190, yy + 540)], GREEN, 66)
        P.stroke([(yx + 190, yy + 250), (yx + 230, yy + 460), (yx + 190, yy + 540)], GREEN, 66)
        P.poly([(-20, 1040), (W + 20, 1040), (W + 20, H + 20), (-20, H + 20)], (120, 86, 64))
        P.line([(-20, 1040), (W + 20, 1040)], OL, OW)
        envelope(P, 540, 1140, 420, 270, flap_open=op)
        if op > 0.6:
            pull = ease((T - wt("brief", "öffnest") - 0.6) / 0.8)
            P.rect((390, 1120 - 160 * pull, 690, 1130), PAPER, r=6)
            P.text((540, 1080 - 160 * pull), "Testament", F_HAND, 54, (34, 46, 96))
            envelope(P, 540, 1140 + 30, 420, 210, flap_open=1)
        hand(P, 340, 1090, 38, SKIN_Y, angle=60)
        hand(P, 740, 1090, 38, SKIN_Y, angle=120)
        return (540, 1000), 1.0 + 0.06 * ease(t / 3.0)
    lt = T - cut
    P.rect((-10, -10, W + 10, H + 10), (66, 54, 46), w=0)
    P.ellipse((-200, 200, 1280, 1500), (92, 74, 60), w=0)
    rise = ease_out(lt / 0.7)
    cy = lerp(1150, 760, rise)
    letter_closeup(P, T, wt("brief", "Für"), wt("brief", "Falls"), cy=cy)
    for sx in (-1, 1):
        P.stroke([(540 + sx * 640, cy + 520), (540 + sx * 350, cy + 230)], GREEN, 100)
        hand(P, 540 + sx * 330, cy + 200, 56, SKIN_Y, angle=90 - sx * 40)
    return (540, 800), 1.0 + 0.05 * ease(lt / 3.0)


def testament_paper(P, cx, cy, w, h, T, stamp_t=None):
    P.rect((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), PAPER, r=8)
    lines = ["Mein Testament", "", "Mein Haus vermache ich", "der Person, die jeden Tag", "für mich da war.",
             "", "Heinrich Weber"]
    for k, ln in enumerate(lines):
        if ln:
            P.text((cx - w / 2 + 50, cy - h / 2 + 70 + k * 62), ln, F_HAND, 66 if k == 0 else 46,
                   (34, 46, 96), anchor="lm")
    P.line([(cx - w / 2 + 50, cy - h / 2 + 470), (cx + 40, cy - h / 2 + 470)], (34, 46, 96), 3)
    if stamp_t is not None and T > stamp_t:
        p = clamp01((T - stamp_t) / 0.18)
        sz = lerp(1.6, 1.0, p)
        lay, LP = new_layer(380, 150)
        LP.rect((10, 10, 370, 140), None, r=16, ol=(200, 40, 50), w=10)
        LP.text((190, 77), "GÜLTIG", F_SUB, 76, (200, 40, 50))
        if sz != 1.0:
            lay = lay.resize((int(lay.width * sz), int(lay.height * sz)))
        P.paste(lay, (cx + w / 2 - 190, cy + h / 2 - 130), angle=12)


def sc_testament(P, t, T):
    # top half: testament in your hands
    P.rect((-10, -10, W + 10, 960), (84, 70, 60), w=0)
    testament_paper(P, 540, 470, 760, 640, T, stamp_t=wt("testament", "gültig"))
    for sx in (-1, 1):
        P.stroke([(540 + sx * 640, 980), (540 + sx * 390, 760)], GREEN, 90)
        hand(P, 540 + sx * 380, 740, 50, SKIN_Y, angle=90 - sx * 40)
    # bottom half: Thomas alone in front of his parents' house
    vgrad(P, 960, H, (70, 84, 120), (150, 160, 190), 0, W)
    hx, hy = 690, 1250
    P.rect((hx - 230, hy, hx + 230, hy + 330), (214, 190, 160))
    P.poly([(hx - 280, hy + 10), (hx, hy - 220), (hx + 280, hy + 10)], (160, 64, 60))
    P.poly([(hx - 290, hy + 10), (hx, hy - 232), (hx + 290, hy + 10), (hx + 250, hy - 10), (hx, hy - 196), (hx - 250, hy - 10)], SNOW, w=5)
    for x in (hx - 150, hx + 90):
        P.rect((x, hy + 70, x + 70, hy + 150), (60, 70, 100), r=4)
    P.rect((hx - 40, hy + 190, hx + 40, hy + 330), (120, 76, 52), r=6)
    P.rect((-10, hy + 330, W + 10, H + 10), SNOW, w=0)
    P.line([(-10, hy + 330), (W + 10, hy + 330)], (196, 206, 222), 6)
    person(P, "thomas", 250, 1380, 0.55, mouth="sad", eyes="sleepy", brows="sad", look=(0.8, -0.3))
    snowfall(P, T, n=60, seed=9, area=(0, 960, W, H), big=0.7)
    P.rect((-10, 950, W + 10, 970), WHITE, w=0)
    # 6-week badge
    b = wt("testament", "sechs")
    if T > b:
        p = ease_out((T - b) / 0.3)
        lay, LP = new_layer(330, 110)
        LP.rect((6, 6, 324, 104), (255, 214, 60), r=50)
        LP.text((165, 56), "⏳ 6 WOCHEN", F_SYM, 46, OL)
        lay = lay.resize((max(2, int(lay.width * p)), max(2, int(lay.height * p))))
        P.paste(lay, (880, 1030))
    return (540, 960), 1.0 + 0.03 * ease(t / 8.0)


def sc_ende(P, t, T):
    P.rect((-10, -10, W + 10, H + 10), (58, 46, 40), w=0)
    P.ellipse((-300, 300, 1380, 1600), (82, 64, 52), w=0)
    # left hand: testament, right hand: letter for Thomas
    lay, LP = new_layer(420, 560)
    LP.rect((10, 10, 410, 550), PAPER, r=8)
    LP.text((210, 80), "Testament", F_HAND, 66, (34, 46, 96))
    for k in range(6):
        LP.line([(50, 160 + k * 60), (370 - (k % 2) * 60, 160 + k * 60)], (150, 160, 190), 5)
    LP.text((240, 510), "H. Weber", F_HAND, 44, (34, 46, 96))
    P.paste(lay, (300, 900), angle=8)
    lay, LP = new_layer(440, 300)
    envelope(LP, 220, 150, 420, 280, seal=True, fill=(250, 244, 228), label=None)
    LP.text((220, 205), "Für Thomas", F_HAND, 62, (34, 46, 96))
    P.paste(lay, (790, 950), angle=-8)
    P.stroke([(-80, 1560), (240, 1180)], GREEN, 110)
    hand(P, 250, 1160, 62, SKIN_Y, angle=60)
    P.stroke([(1160, 1560), (840, 1130)], GREEN, 110)
    hand(P, 830, 1120, 62, SKIN_Y, angle=120)
    return (540, 900), 1.04  # freeze frame: no camera motion


SCENE_FN = {"hook": (sc_hook, "cemetery"), "karten": (sc_karten, "kitchen"),
            "allein": (sc_allein, "kitchen"), "umschlag": (sc_umschlag, "bedroom"),
            "uhr": (sc_uhr, None), "sohn": (sc_sohn, "cemetery"), "brief": (sc_brief, "home"),
            "testament": (sc_testament, None), "ende": (sc_ende, None)}
TRANS = {"karten": "flash", "allein": "fade", "umschlag": "fade", "uhr": "cut",
         "sohn": "black", "brief": "fade", "testament": "fade", "ende": "cut"}
GRADE = {"karten": ((255, 170, 90), 0.22), "allein": ((240, 160, 100), 0.18),
         "umschlag": ((220, 150, 120), 0.12)}


# ================================================================ compositing
@lru_cache(maxsize=1)
def vignette():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.6)) ** 2)
    return (1 - 0.45 * np.clip(d - 0.55, 0, 1) ** 1.4)[..., None]


def render_scene(i, T):
    key = KEYS[i]
    fn, bgname = SCENE_FN[key]
    im = get_bg(bgname) if bgname else Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 255))
    P = Pen(im)
    (fx, fy), z = fn(P, T - VIS0[i], T)
    bw, bh = W * SS / z, H * SS / z
    cx = min(max(W * SS / 2 + (fx * SS - W * SS / 2) * (1 - 1 / z), bw / 2), W * SS - bw / 2)
    cy = min(max(H * SS / 2 + (fy * SS - H * SS / 2) * (1 - 1 / z), bh / 2), H * SS - bh / 2)
    im = im.convert("RGB").resize((W, H), Image.LANCZOS, box=(cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2))
    a = np.asarray(im).astype(np.float32)
    if key in GRADE:
        col, k = GRADE[key]
        a = a * (1 - k) + (a * np.array(col, np.float32) / 255) * k + np.array(col, np.float32) * k * 0.35
    if key == "uhr" and T > T_STOP:
        g = a.mean(axis=2, keepdims=True)
        p = clamp01((T - T_STOP) / 0.8) * 0.75
        a = a * (1 - p) + g * p
    if key == "ende" and T >= astart("ende") - 0.05:
        g = a.mean(axis=2, keepdims=True)
        a = a * 0.7 + g * 0.3
    return a * vignette()


def sub_layer(text, size=84, maxw=980, fill=WHITE):
    f = font(F_SUB, size)
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if f.getlength(test.replace(" ", " \u200a")) > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = test
    lines.append(cur)
    lh = int(size * 1.18)
    im = Image.new("RGBA", (W, lh * len(lines) + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, ln in enumerate(lines):
        d.text((W / 2, 20 + lh * k + lh / 2), ln.replace(" ", " \u200a"), font=f, fill=fill, anchor="mm",
               stroke_width=max(6, size // 9), stroke_fill=(0, 0, 0))
    return im


def icon_house(d, x, y, s):
    d.polygon([(x - 34 * s, y - 4 * s), (x, y - 36 * s), (x + 34 * s, y - 4 * s)], fill=RED, outline=(0, 0, 0), width=int(5 * s))
    d.rectangle((x - 25 * s, y - 6 * s, x + 25 * s, y + 30 * s), fill=(255, 236, 200), outline=(0, 0, 0), width=int(5 * s))
    d.rectangle((x - 7 * s, y + 8 * s, x + 7 * s, y + 30 * s), fill=(140, 90, 60), outline=(0, 0, 0), width=int(3 * s))


def icon_heart(d, x, y, s):
    pts = []
    for k in range(60):
        a = k / 60 * 2 * math.pi
        hx = 16 * math.sin(a) ** 3
        hy = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((x + hx * 2.1 * s, y + hy * 2.1 * s))
    d.polygon(pts, fill=(226, 40, 60), outline=(0, 0, 0), width=int(5 * s))
    d.line([(x - 2 * s, y - 20 * s), (x + 8 * s, y - 4 * s), (x - 6 * s, y + 8 * s), (x + 4 * s, y + 26 * s)],
           fill=(0, 0, 0), width=int(7 * s))


def overlays(im, T):
    # subtitles: centred, 2–4 words, synced to the voice
    for t0, t1, txt in CHUNKS:
        if t0 <= T < t1:
            p = ease_out((T - t0) / 0.12)
            lay = sub_layer(txt)
            if p < 1:
                sz = 0.86 + 0.14 * p
                lay = lay.resize((int(lay.width * sz), int(lay.height * sz)), Image.LANCZOS)
            im.alpha_composite(lay, (int((W - lay.width) / 2), int(1300 - lay.height / 2)))
            break
    if T >= Q_END - 0.1:
        p = ease_out((T - Q_END + 0.1) / 0.35)
        lay = sub_layer("Behältst du das Haus – oder schlägst du das Erbe aus?", 78, 900)
        im.alpha_composite(lay, (0, int(250 - 40 * (1 - p))))
        # vote bar
        lay = Image.new("RGBA", (W, 170), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle((60, 10, W - 60, 160), radius=40, fill=(0, 0, 0, 170))
        icon_house(d, 140, 85, 1.3)
        f = font(F_SUB, 50)
        d.text((190, 85), "= annehmen", font=f, fill=WHITE, anchor="lm")
        d.text((W / 2 + 40, 85), "|", font=f, fill=(200, 200, 200), anchor="mm")
        icon_heart(d, 640, 88, 1.25)
        d.text((690, 85), "= ausschlagen", font=font(F_SUB, 46), fill=WHITE, anchor="lm")
        im.alpha_composite(lay, (0, 1440))
    if T >= Q_END + 1.1:
        p = ease_out((T - Q_END - 1.1) / 0.3)
        lay = sub_layer("Was im Brief steht → Teil\u00a02", 64, 1000, fill=(255, 222, 70))
        sz = 0.7 + 0.3 * p
        lay = lay.resize((int(lay.width * sz), int(lay.height * sz)), Image.LANCZOS)
        im.alpha_composite(lay, (int((W - lay.width) / 2), 1660))


def frame(n):
    T = n / FPS
    i = max(k for k in range(len(KEYS)) if VIS0[k] <= T)
    a = render_scene(i, T)
    lt = T - VIS0[i]
    tr = TRANS.get(KEYS[i])
    if i > 0 and tr == "fade" and lt < 0.35:
        b = render_scene(i - 1, T)
        k = ease(lt / 0.35)
        a = b * (1 - k) + a * k
    elif tr == "black":
        a = a * ease(lt / 0.8)
    elif tr == "flash" and lt < 0.4:
        a = a + (255 - a) * (1 - ease(lt / 0.4)) * 0.85
    if T < 0.25:
        a = a * ease(T / 0.25)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    overlays(im, T)
    return im.convert("RGB").tobytes()


# ================================================================ audio
def load_mp3(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1",
                                   "-ar", str(SR), "-"])
    return np.frombuffer(raw, np.float32).copy()


def piano_note(f, dur=3.2, amp=1.0):
    t = np.arange(int(dur * SR)) / SR
    env = (np.exp(-t * 2.4) * 0.65 + np.exp(-t * 0.55) * 0.35) * np.minimum(1, t / 0.004)
    env *= np.minimum(1, (dur - t) / 0.3)
    sig = sum(a * np.sin(2 * np.pi * f * h * t * (1 + 0.0004 * h)) * np.exp(-t * h * 0.6)
              for h, a in ((1, 1.0), (2, 0.42), (3, 0.18), (4, 0.08)))
    return (sig * env * amp).astype(np.float32)


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def make_audio():
    n = int(TOTAL * SR) + SR
    voice = np.zeros(n, np.float32)
    for i in range(len(KEYS)):
        v = load_mp3(TIM[i]["audio"])[: int(AUDLEN[i] * SR)]
        fade = np.minimum(1, np.arange(len(v))[::-1] / (0.04 * SR))
        s = int(AUD0[i] * SR)
        voice[s:s + len(v)] += v * fade
    # piano: Am – F – C – G, broken chords, slowly growing
    music = np.zeros(n, np.float32)
    prog = [(57, [60, 64, 69, 72]), (53, [60, 65, 69, 72]), (48, [60, 64, 67, 72]), (55, [59, 62, 67, 71])]
    bar = 2.6
    melody = {4: 76, 5: 77, 6: 79, 7: 74, 8: 76, 9: 72, 10: 71, 11: 74, 12: 76, 13: 77, 14: 79, 15: 83}
    b = 0
    while b * bar < TOTAL:
        t0 = b * bar
        root, ch = prog[b % 4]
        grow = 0.35 + 0.65 * clamp01(t0 / (TOTAL * 0.85))
        notes = [(0, root - 12, 0.8), (0, root, 0.5)] + [(0.65 * (k + 1) * bar / 4, m, 0.35) for k, m in enumerate(ch[:3])]
        if b in melody:
            notes.append((0, melody[b], 0.45 * grow))
        for off, m, amp in notes:
            s = int((t0 + off) * SR)
            nt = piano_note(midi(m), 3.4, amp * grow)
            e = min(n, s + len(nt))
            music[s:e] += nt[: e - s]
        b += 1
    # final soft chord after the question
    for m, amp in ((45, 0.35), (57, 0.25), (64, 0.2), (69, 0.2), (72, 0.18)):
        s = int((Q_END + 0.15) * SR)
        nt = piano_note(midi(m), 3.4, amp)
        e = min(n, s + len(nt))
        music[s:e] += nt[: e - s]
    # simple reverb
    ir_t = np.arange(int(1.6 * SR)) / SR
    ir = (np.random.default_rng(1).standard_normal(len(ir_t)) * np.exp(-ir_t * 3.2)).astype(np.float32) * 0.035
    ir[0] = 1.0
    L = 1 << int(np.ceil(np.log2(n + len(ir))))
    music = np.fft.irfft(np.fft.rfft(music, L) * np.fft.rfft(ir, L), L)[:n].astype(np.float32)
    # music gain: cut to silence when the watch stops, back for the funeral, 1 s silence before the question
    tt = np.arange(n) / SR
    g = np.ones(n, np.float32)
    g *= np.clip((T_STOP - 0.3 - tt) / 0.6, 0, 1) + np.clip((tt - (sstart("sohn") + 0.3)) / 1.5, 0, 1)
    g *= np.clip((sstart("ende") - tt) / 0.25, 0, 1) + np.clip((tt - (Q_END + 0.1)) / 0.05, 0, 1)
    g = np.clip(g, 0, 1)
    music *= g * 0.16
    # clock ticks
    tick = np.zeros(n, np.float32)
    rng = np.random.default_rng(2)
    for k, tk in enumerate(TICKS):
        ln = int(0.05 * SR)
        tt2 = np.arange(ln) / SR
        f = 3100 if k % 2 else 2500
        clk = (np.sin(2 * np.pi * f * tt2) * 0.6 + rng.standard_normal(ln) * 0.4) * np.exp(-tt2 * 160)
        clk += np.sin(2 * np.pi * 900 * tt2) * np.exp(-tt2 * 90) * 0.5
        s = int(tk * SR)
        tick[s:s + ln] += clk.astype(np.float32) * (0.09 if tk < T_STOP else 0.12)
    mix = voice * 0.95 + music + tick
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    mix /= max(1e-6, np.abs(mix).max()) / 0.89
    wav = BUILD / "mix.wav"
    pcm = (mix * 32767).astype(np.int16)
    import wave
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return wav


# ================================================================ main
def main():
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        out = BUILD / "stills"
        out.mkdir(parents=True, exist_ok=True)
        for s in sys.argv[2:]:
            n = int(float(s) * FPS)
            Image.frombytes("RGB", (W, H), frame(n)).save(out / f"t{float(s):05.1f}.png")
        print("stills ->", out)
        return
    if len(sys.argv) > 1 and sys.argv[1] == "info":
        for k, v0, a0, ln in zip(KEYS, VIS0, AUD0, AUDLEN):
            print(f"{k:10s} vis {v0:6.2f}  voice {a0:6.2f}-{a0 + ln:6.2f}")
        print("ticks", [round(x, 2) for x in TICKS])
        print("total", round(TOTAL, 2))
        for c in CHUNKS:
            print(round(c[0], 2), round(c[1], 2), c[2])
        return
    wav = make_audio()
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
           str(OUTFILE)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for k, buf in enumerate(pool.imap(frame, range(NFRAMES), chunksize=4)):
            proc.stdin.write(buf)
            if k % 150 == 0:
                print(f"frame {k}/{NFRAMES}", flush=True)
    proc.stdin.close()
    proc.wait()
    print("done ->", OUTFILE, round(TOTAL, 2), "s")


if __name__ == "__main__":
    main()
