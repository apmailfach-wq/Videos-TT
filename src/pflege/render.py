"""Render pflege-erbe-video.mp4 (1080x1920, 30 fps): "Das Erbe von Herrn Weber".

Flat 2D cartoon with thick outlines. Production rules:
  * safe zone x 108–972, y 230–1536; camera target = centre of the safe area (y 883)
  * static shots + hard cuts; standard framing = full figures head to toe, details only briefly
  * captions word by word (small pop), current word yellow, speaker colour per figure,
    punch words bigger + yellow, translucent dark box, bottom line at SAFE_Y1 - 150,
    DejaVu Sans Bold 62 px; title pill at y ≈ 320
  * voices: ElevenLabs eleven_v4 takes in assets/pflege/voice/ (see takes.json)

    python3 render.py                  # -> ../../pflege-erbe-video.mp4
    python3 render.py info             # timeline + caption blocks
    python3 render.py preview 2 10     # stills -> build/pflege/stills/
"""
import json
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
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BUILD = ROOT / "build" / "pflege"
VOICE = ROOT / "assets" / "pflege" / "voice"
FONTS = ROOT / "fonts"
OUTFILE = ROOT / os.environ.get("VIDEO_OUT", "pflege-erbe-video.mp4")
W, H, FPS, SS = 1080, 1920, 30, 2
SR = 44100

SAFE_X0, SAFE_X1, SAFE_Y0, SAFE_Y1 = 108, 972, 230, 1536
SAFE_CX, SAFE_CY = (SAFE_X0 + SAFE_X1) / 2, (SAFE_Y0 + SAFE_Y1) / 2      # 540, 883
SUB_Y = SAFE_Y1 - 150                                                     # bottom caption line
TITLE_Y = 320
FIG_Y0, FIG_Y1 = 420, 1240        # screen band for full figures (between title and captions)

F_DV = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_HAND = str(FONTS / "Caveat_700Bold.ttf")
F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

OL = (40, 31, 38)
OW = 6
SKIN = {"you": (240, 196, 160), "weber": (238, 203, 180), "thomas": (226, 182, 150)}
HAIR_Y = (52, 40, 40)
GREEN, GREEN_D = (62, 146, 96), (44, 112, 72)
SWEAT, SWEAT_D = (152, 154, 160), (120, 122, 130)
COAT = (40, 40, 48)
PANTS = {"you": (58, 70, 112), "weber": (112, 92, 72), "thomas": (30, 30, 36)}
SHOE = (46, 38, 40)
GOLD = (226, 178, 62)
WHITE = (255, 255, 255)
PAPER = (252, 248, 236)
INKB = (34, 46, 96)
RED = (214, 58, 64)
SNOW = (238, 243, 250)
TEAR = (120, 190, 240)
YELLOW = (255, 214, 50)
SPEAKER_COL = {"erzaehler": (255, 255, 255), "weber": (160, 214, 255), "thomas": (255, 190, 140),
               "anrufbeantworter": (170, 240, 170)}

sys.path.insert(0, str(HERE))
from script import SCENES, PUNCH, TITLE  # noqa: E402


@lru_cache(maxsize=None)
def font(path, size):
    return ImageFont.truetype(path, max(1, int(size)))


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
TAKES = json.loads((VOICE / "takes.json").read_text())
KEYS = [k for k, _ in SCENES]
SEGS, VIS0 = [], []
_c = 0.0
for key, segs in SCENES:
    VIS0.append(_c)
    for spk, cs, ce, pause, *fx in segs:
        _c += pause
        words = [(w["start"] - cs + _c, w["end"] - cs + _c, w["text"])
                 for w in TAKES[spk]["words"] if cs <= w["start"] and w["end"] <= ce + 0.12]
        SEGS.append({"scene": key, "spk": spk, "g0": _c, "g1": _c + ce - cs, "cs": cs, "ce": ce,
                     "words": words, "fx": fx[0] if fx else None})
        _c += ce - cs
Q_END = SEGS[-1]["words"][-1][1]
TOTAL = SEGS[-1]["g1"] + 3.6
NFRAMES = int(math.ceil(TOTAL * FPS))
VIS0.append(TOTAL)


def wt(scene, word, occ=0, lead=0.04):
    n = 0
    for s in SEGS:
        if s["scene"] != scene:
            continue
        for w in s["words"]:
            if w[2].strip(".,:!?").startswith(word):
                if n == occ:
                    return w[0] - lead
                n += 1
    raise KeyError((scene, word, occ))


def seg_of(scene, spk, occ=0):
    return [s for s in SEGS if s["scene"] == scene and s["spk"] == spk][occ]


def sstart(key):
    return VIS0[KEYS.index(key)]


def talk(T, spk):
    """Mouth opening 0..1 for lip sync from the word timings of `spk`."""
    for s in SEGS:
        if s["spk"] == spk and s["g0"] - 0.05 <= T <= s["g1"]:
            for w0, w1, _ in s["words"]:
                if w0 - 0.03 <= T <= w1:
                    return 0.45 + 0.55 * abs(math.sin((T - w0) * 17))
    return 0.0


# clock ticks: regular, then slowing down, stopping before "Dann stirbt er"
T_STOP = seg_of("uhr", "erzaehler")["g0"] - 0.7
_ticks = [T_STOP]
for gap in (1.7, 1.4, 1.2, 1.05):
    _ticks.append(_ticks[-1] - gap)
_t = _ticks[-1] - 1.0
while _t > sstart("umschlag") + 0.6:
    _ticks.append(_t)
    _t -= 1.0
TICKS = sorted(_ticks)


def tick_index(t):
    return sum(1 for x in TICKS if x <= t)


# ================================================================ captions
SUB_SIZE = 62
SUB_MAXW = SAFE_X1 - SAFE_X0 - 60


def build_blocks():
    """Caption blocks per clause (max 6 words, max 2 lines) – shown word by word."""
    blocks = []
    for s in SEGS:
        cur = []
        ws = s["words"]
        for i, w in enumerate(ws):
            cur.append(w)
            end = w[2].endswith((".", ",", "!", "?", ":"))
            last = i == len(ws) - 1
            gap = ws[i + 1][0] - w[1] if not last else 0
            rest = 0  # words left until the clause ends
            for w2 in ws[i + 1:]:
                rest += 1
                if w2[2].endswith((".", ",", "!", "?", ":")):
                    break
            brk = ((end and len(cur) >= 2) or (gap > 0.22 and len(cur) >= 3 and rest >= 2)
                   or (len(cur) >= 6 and rest >= 3) or len(cur) >= 8 or last)
            if brk:
                if len(cur) == 1 and blocks and blocks[-1]["seg"] is s:
                    blocks[-1]["words"].append(w)
                else:
                    blocks.append({"spk": s["spk"], "seg": s, "words": cur})
                cur = []
    for b in blocks:
        b["t0"] = b["words"][0][0] - 0.06
    for i, b in enumerate(blocks):
        nxt = blocks[i + 1]["t0"] if i + 1 < len(blocks) else TOTAL
        b["t1"] = min(nxt, b["words"][-1][1] + 0.7) if i + 1 < len(blocks) else TOTAL
        b["layout"] = layout_block(b["words"])
    return blocks


def layout_block(words):
    """Positions of each word (relative to the box), wrapping inside the safe width."""
    sp = font(F_DV, SUB_SIZE).getlength(" ")
    lines, cur, cw = [], [], 0
    for w in words:
        big = w[2] in PUNCH
        f = font(F_DV, SUB_SIZE * (1.2 if big else 1))
        wl = f.getlength(w[2])
        if cur and cw + sp + wl > SUB_MAXW:
            lines.append((cur, cw))
            cur, cw = [], 0
        cur.append((w, wl, big))
        cw += (sp if cw else 0) + wl
    lines.append((cur, cw))
    return lines


BLOCKS = build_blocks()
LH = int(SUB_SIZE * 1.42)


def draw_captions(im, T):
    blk = next((b for b in BLOCKS if b["t0"] <= T < b["t1"]), None)
    if blk is None:
        return
    lines = blk["layout"]
    bw = max(cw for _, cw in lines) + 64
    bh = LH * len(lines) + 30
    by1 = SUB_Y + LH / 2 + 15
    by0 = by1 - bh
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle((SAFE_CX - bw / 2, by0, SAFE_CX + bw / 2, by1), radius=26, fill=(0, 0, 0, 178))
    im.alpha_composite(ov)
    d = ImageDraw.Draw(im)
    sp = font(F_DV, SUB_SIZE).getlength(" ")
    base = SPEAKER_COL[blk["spk"]]
    for li, (ws, cw) in enumerate(lines):
        y = SUB_Y - (len(lines) - 1 - li) * LH
        x = SAFE_CX - cw / 2
        for w, wl, big in ws:
            w0, w1, txt = w
            if T >= w0 - 0.02:
                p = ease_out((T - w0 + 0.02) / 0.1)
                size = SUB_SIZE * (1.2 if big else 1) * (0.75 + 0.25 * p)
                cur = w0 - 0.02 <= T < w1 + 0.05
                col = YELLOW if (cur or big) else base
                d.text((x + wl / 2, y), txt, font=font(F_DV, size), fill=col, anchor="mm",
                       stroke_width=4, stroke_fill=(0, 0, 0))
            x += wl + sp


def pill(im, text, y, size=52, fill=WHITE):
    f = font(F_DV, size)
    while f.getlength(text) > SAFE_X1 - SAFE_X0 - 70:
        size -= 2
        f = font(F_DV, size)
    tw = f.getlength(text)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    h = size * 1.55
    d.rounded_rectangle((SAFE_CX - tw / 2 - 34, y - h / 2, SAFE_CX + tw / 2 + 34, y + h / 2),
                        radius=h / 2, fill=(18, 16, 22, 200))
    im.alpha_composite(ov)
    ImageDraw.Draw(im).text((SAFE_CX, y), text, font=f, fill=fill, anchor="mm")


# ================================================================ pen with camera
class Pen:
    """Draws world coordinates through a static camera onto a SS-times canvas.
    cam = (cx, cy, z): world point (cx, cy) lands on the anchor (ax, ay)."""

    def __init__(self, im, cam, anchor=(SAFE_CX, SAFE_CY)):
        self.im = im
        self.d = ImageDraw.Draw(im)
        self.cx, self.cy, self.z = cam
        self.ax, self.ay = anchor
        self.shadows = []

    def shadow(self, box, a=150):
        self.shadows.append((self.b(box), a))

    def X(self, x):
        return ((x - self.cx) * self.z + self.ax) * SS

    def Y(self, y):
        return ((y - self.cy) * self.z + self.ay) * SS

    def p(self, pts):
        return [(self.X(x), self.Y(y)) for x, y in pts]

    def b(self, box):
        x0, y0, x1, y1 = box
        return [self.X(min(x0, x1)), self.Y(min(y0, y1)), self.X(max(x0, x1)), self.Y(max(y0, y1))]

    def wd(self, w):
        return max(1, int(round(w * self.z * SS)))

    def ellipse(self, box, fill, ol=OL, w=OW):
        self.d.ellipse(self.b(box), fill=fill, outline=ol if w else None, width=self.wd(w) if w else 0)

    def poly(self, pts, fill, ol=OL, w=OW):
        self.d.polygon(self.p(pts), fill=fill, outline=ol if w else None, width=self.wd(w) if w else 0)

    def rect(self, box, fill, r=0, ol=OL, w=OW):
        self.d.rounded_rectangle(self.b(box), radius=r * self.z * SS, fill=fill,
                                 outline=ol if w else None, width=self.wd(w) if w else 0)

    def chord(self, box, a0, a1, fill, ol=OL, w=OW):
        self.d.chord(self.b(box), a0, a1, fill=fill, outline=ol if w else None, width=self.wd(w) if w else 0)

    def arc(self, box, a0, a1, fill=OL, w=OW):
        self.d.arc(self.b(box), a0, a1, fill=fill, width=self.wd(w))

    def line(self, pts, fill=OL, w=OW):
        self.d.line(self.p(pts), fill=fill, width=self.wd(w), joint="curve")
        r = w / 2
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse(self.b((x - r, y - r, x + r, y + r)), fill=fill)

    def stroke(self, pts, fill, w, ol=OL, ow=OW):
        self.line(pts, ol, w + 2 * ow)
        self.line(pts, fill, w)

    def text(self, xy, s, path, size, fill, anchor="mm"):
        self.d.text((self.X(xy[0]), self.Y(xy[1])), s, font=font(path, size * self.z * SS), fill=fill,
                    anchor=anchor)

    def fill(self, col):
        self.d.rectangle((0, 0, self.im.width, self.im.height), fill=col)

    def vgrad(self, y0, y1, c0, c1):
        """Vertical gradient between world y0..y1 across the whole canvas width."""
        a, b = int(max(0, self.Y(y0))), int(min(self.im.height, self.Y(y1)))
        for y in range(a, b):
            t = (y - self.Y(y0)) / max(1, self.Y(y1) - self.Y(y0))
            self.d.line([(0, y), (self.im.width, y)], fill=lerpc(c0, c1, t))
        if b < self.im.height and y1 > y0:
            pass

    def paste(self, layer, xy, angle=0):
        if angle:
            layer = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
        x, y = int(self.X(xy[0]) - layer.width / 2), int(self.Y(xy[1]) - layer.height / 2)
        self.im.alpha_composite(layer, (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0)))


def fit(top, bottom, xmid, y0=FIG_Y0, y1=FIG_Y1):
    """Camera that puts world top..bottom into screen y0..y1, centred on xmid."""
    z = (y1 - y0) / (bottom - top)
    cy = (top + bottom) / 2 - ((y0 + y1) / 2 - SAFE_CY) / z
    return (xmid, cy, z)


# ================================================================ characters
FLOOR = 1700


def head(P, who, cx, cy, s=1.0, mouth="smile", eyes="open", brows="normal", look=(0, 0),
         talk_amt=0.0, tears=(), red_eyes=False, blink=False):
    o = OW
    skin = SKIN[who]
    S = lambda v: v * s  # noqa: E731
    for sx in (-1, 1):
        P.ellipse((cx + sx * S(96) - S(24), cy - S(22), cx + sx * S(96) + S(24), cy + S(34)), skin, w=o)
    if who == "weber":   # hearing aid behind the ear: planted early, explained at the end
        P.stroke([(cx + S(100), cy + S(10)), (cx + S(122), cy - S(30)), (cx + S(108), cy - S(66))],
                 (226, 196, 170), S(20), ow=o * 0.7)
    P.ellipse((cx - S(98), cy - S(114), cx + S(98), cy + S(112)), skin, w=o)
    if who == "you":
        P.chord((cx - S(106), cy - S(130), cx + S(106), cy + S(60)), 180, 360, HAIR_Y, w=o)
        P.poly([(cx - S(100), cy - S(36)), (cx - S(40), cy - S(70)), (cx + S(30), cy - S(52)),
                (cx + S(96), cy - S(78)), (cx + S(100), cy - S(36))], HAIR_Y, w=0)
        for sx in (-1, 1):
            P.poly([(cx + sx * S(104), cy - S(36)), (cx + sx * S(84), cy + S(10)), (cx + sx * S(80), cy - S(36))], HAIR_Y, w=0)
    elif who == "weber":
        for sx in (-1, 1):
            P.ellipse((cx + sx * S(92) - S(30), cy - S(70), cx + sx * S(92) + S(30), cy + S(4)), (246, 246, 246), w=o * 0.8)
        P.ellipse((cx - S(30), cy - S(132), cx + S(18), cy - S(100)), (246, 246, 246), w=o * 0.7)
        for k in range(3):
            P.arc((cx - S(48), cy - S(92) + k * S(14), cx + S(48), cy - S(40) + k * S(14)), 200, 340, (196, 156, 140), S(4))
    else:
        P.chord((cx - S(104), cy - S(126), cx + S(104), cy + S(40)), 180, 360, (88, 80, 78), w=o)
        P.chord((cx - S(60), cy - S(110), cx + S(60), cy - S(40)), 180, 360, skin, w=0)
    ex = [cx - S(40) + look[0] * S(10), cx + S(40) + look[0] * S(10)]
    ey = cy - S(4) + look[1] * S(8)
    if red_eyes:
        for x in ex:
            P.ellipse((x - S(26), ey - S(20), x + S(26), ey + S(26)), (236, 150, 152), w=0)
    for k, x in enumerate(ex):
        e = eyes
        if blink and eyes in ("open", "wet"):
            e = "shut"
        if eyes == "wink":
            e = "happy" if k == 1 else "open"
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
    bc = (240, 240, 240) if who == "weber" else (HAIR_Y if who == "you" else (70, 62, 60))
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
            P.stroke(pts, bc, o * 1.5, ow=o * 0.5)
        else:
            P.line(pts, bc, o)
    P.arc((cx - S(14), cy + S(6), cx + S(16), cy + S(40)), 300, 120, (180, 120, 100), o * 0.7)
    blush = tuple(max(0, c - d) for c, d in zip(skin, (0, 40, 40)))
    for sx in (-1, 1):
        P.ellipse((cx + sx * S(62) - S(16), cy + S(30), cx + sx * S(62) + S(16), cy + S(46)), blush, w=0)
    my = cy + S(60)
    if who == "weber":
        P.chord((cx - S(36), my - S(30), cx + S(36), my - S(2)), 180, 360, (246, 246, 246), w=o * 0.7)
        my += S(10)
    if talk_amt > 0.05:
        h = S(8 + 26 * talk_amt)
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
    for tp in tears:
        for x in (ex[0] - S(6), ex[1] + S(6)):
            y = ey + S(22) + tp * S(80)
            P.ellipse((x - S(8), y - S(8), x + S(8), y + S(12)), TEAR, w=o * 0.5)


def torso(P, who, cx, cy, s, bottom):
    S = lambda v: v * s  # noqa: E731
    o = OW
    skin = SKIN[who]
    P.rect((cx - S(38), cy + S(60), cx + S(38), cy + S(170)), skin, r=S(10), w=o)
    cloth = {"you": GREEN, "weber": SWEAT, "thomas": COAT}[who]
    P.poly([(cx - S(110), cy + S(140)), (cx + S(110), cy + S(140)), (cx + S(205), cy + S(215)),
            (cx + S(220), bottom), (cx - S(220), bottom), (cx - S(205), cy + S(215))], cloth, w=o)
    if who == "you":
        P.poly([(cx - S(52), cy + S(140)), (cx + S(52), cy + S(140)), (cx, cy + S(250))], WHITE, w=o)
        for sx in (-1, 1):
            P.poly([(cx + sx * S(110), cy + S(140)), (cx + sx * S(50), cy + S(140)), (cx + sx * S(8), cy + S(300)),
                    (cx + sx * S(80), cy + S(230))], GREEN_D, w=o)
        P.line([(cx, cy + S(300)), (cx, bottom)], OL, o * 0.7)
        P.rect((cx + S(48), cy + S(300), cx + S(158), cy + S(358)), WHITE, r=S(8), w=o * 0.7)
        P.rect((cx + S(48), cy + S(300), cx + S(158), cy + S(318)), (70, 120, 200), r=S(6), w=0)
        P.line([(cx + S(64), cy + S(338)), (cx + S(140), cy + S(338))], (120, 120, 130), S(6))
    elif who == "weber":
        P.poly([(cx - S(50), cy + S(140)), (cx + S(50), cy + S(140)), (cx + S(36), cy + S(205)),
                (cx, cy + S(176)), (cx - S(36), cy + S(205))], (236, 236, 228), w=o * 0.8)
        yy = cy + S(300)
        while yy < bottom - S(40):
            P.line([(cx - S(200) + j * S(50), yy + (S(18) if j % 2 else 0)) for j in range(9)], SWEAT_D, S(7))
            yy += S(110)
    else:
        P.poly([(cx - S(55), cy + S(140)), (cx + S(55), cy + S(140)), (cx, cy + S(320))], WHITE, w=o)
        P.poly([(cx - S(14), cy + S(165)), (cx + S(14), cy + S(165)), (cx + S(20), cy + S(300)),
                (cx, cy + S(330)), (cx - S(20), cy + S(300))], (30, 30, 34), w=o * 0.6)
        for sx in (-1, 1):
            P.poly([(cx + sx * S(110), cy + S(140)), (cx + sx * S(55), cy + S(140)), (cx + sx * S(8), cy + S(330)),
                    (cx + sx * S(120), cy + S(260))], (28, 28, 34), w=o)
        P.line([(cx, cy + S(330)), (cx, bottom)], (20, 20, 24), o * 0.7)


def legs_stand(P, who, x, s, hip, floor=FLOOR):
    S = lambda v: v * s  # noqa: E731
    for sx in (-1, 1):
        lx = x + sx * S(72)
        P.rect((lx - S(46), hip - S(30), lx + S(46), floor - S(30)), PANTS[who], r=S(14))
        P.ellipse((lx - S(56) + sx * S(10), floor - S(52), lx + S(56) + sx * S(10), floor + S(4)), SHOE)


def legs_sit(P, who, x, s, seat, dirn, floor=FLOOR):
    S = lambda v: v * s  # noqa: E731
    for k in (1, 0):
        off = k * S(26)
        kx = x + dirn * S(250) + off * dirn
        P.rect((x - S(60), seat - S(70) + off * 0.3, kx + dirn * S(40), seat + S(20) + off * 0.3), PANTS[who], r=S(30))
        P.rect((kx - S(44), seat - S(30), kx + S(44), floor - S(30)), PANTS[who], r=S(14))
        P.ellipse((kx - S(50) + dirn * S(14), floor - S(52), kx + S(62) * 1 + dirn * S(14), floor + S(4)), SHOE)


def hand(P, x, y, r, skin, angle=0, o=OW):
    a = math.radians(angle)
    tx, ty = x + math.cos(a) * r * 0.9, y - math.sin(a) * r * 0.9
    P.ellipse((tx - r * 0.45, ty - r * 0.45, tx + r * 0.45, ty + r * 0.45), skin, w=o)
    P.ellipse((x - r, y - r, x + r, y + r), skin, w=o)


def arm(P, who, pts, s=1.0, hand_angle=90, watch_on=False):
    sleeve = {"you": GREEN, "weber": SWEAT, "thomas": COAT}[who]
    P.stroke(pts, sleeve, 66 * s)
    if watch_on:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        t = 0.78
        watch(P, lerp(x0, x1, t), lerp(y0, y1, t), 20 * s)
    hand(P, pts[-1][0], pts[-1][1], 34 * s, SKIN[who], angle=hand_angle)


def figure(P, who, x, s=1.0, pose="stand", dirn=1, arms="hang", floor=FLOOR, **face):
    """Full figure. Returns key points for custom arms."""
    S = lambda v: v * s  # noqa: E731
    P.shadow((x - S(260), floor - S(30), x + S(260) + (dirn * S(200) if pose != "stand" else 0), floor + S(34)))
    if pose == "stand":
        cy = floor - S(900)
        hip = cy + S(540)
        legs_stand(P, who, x, s, hip, floor)
        bottom = cy + (S(720) if who == "thomas" else S(560))
    else:
        seat = floor - S(330)
        cy = seat - S(560)
        legs_sit(P, who, x, s, seat, dirn, floor)
        bottom = seat + S(10)
    torso(P, who, x, cy, s, bottom)
    head(P, who, x, cy, s, **face)
    sh = ((x - S(190), cy + S(215)), (x + S(190), cy + S(215)))
    if arms == "hang":
        for k, sx in enumerate((-1, 1)):
            arm(P, who, [sh[k], (x + sx * S(215), cy + S(400)), (x + sx * S(205), cy + S(560))], s,
                hand_angle=90 - sx * 40, watch_on=(who == "weber" and sx == -1))
    return {"cy": cy, "sh": sh}


def watch(P, x, y, r):
    P.rect((x - r * 0.7, y - r * 1.5, x + r * 0.7, y + r * 1.5), (110, 70, 40), r=r * 0.3, w=OW * 0.6)
    P.ellipse((x - r, y - r, x + r, y + r), GOLD, w=OW * 0.6)
    P.ellipse((x - r * 0.62, y - r * 0.62, x + r * 0.62, y + r * 0.62), (250, 244, 226), w=0)


def rot(pts, cx, cy, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def card(P, x, y, ang, suit="♥", back=False, sc=1.0):
    w, h = 70 * sc, 100 * sc
    pts = rot([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], x, y, ang)
    P.poly(pts, (190, 60, 70) if back else WHITE, w=5)
    if not back:
        P.text((x, y), suit, F_DV, 44 * sc, RED if suit in "♥♦" else OL)


def envelope(P, cx, cy, w, h, flap_open=0.0, seal=False, fill=WHITE):
    P.rect((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), fill, r=6)
    P.line([(cx - w / 2 + 6, cy + h / 2 - 6), (cx, cy + h * 0.05), (cx + w / 2 - 6, cy + h / 2 - 6)], (200, 196, 186), 5)
    fy = cy - h / 2 + h * 0.55 * (1 - 2 * flap_open)
    P.poly([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx, fy)], (244, 240, 230), w=6)
    if seal:
        r = h * 0.12
        P.ellipse((cx - r, fy - r * 1.1, cx + r, fy + r * 0.9), (170, 30, 40), w=5)


def snowfall(P, t, n=110, seed=3, box=(-700, -200, 1800, 2300), big=1.0):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    for _ in range(n):
        x = rnd.uniform(x0, x1)
        sp = rnd.uniform(40, 110)
        y = (rnd.uniform(0, y1 - y0) + sp * t) % (y1 - y0) + y0
        x += math.sin(t * rnd.uniform(0.5, 1.2) + rnd.uniform(0, 6)) * 18
        r = rnd.uniform(4, 9) * big
        P.ellipse((x - r, y - r, x + r, y + r), WHITE, w=0)


def tree(P, x, y, ln, ang, depth, rnd, col):
    if depth == 0 or ln < 12:
        return
    x2 = x + math.cos(math.radians(ang)) * ln
    y2 = y - math.sin(math.radians(ang)) * ln
    P.line([(x, y), (x2, y2)], col, max(2, depth * 3.2))
    for d in (-1, 1):
        tree(P, x2, y2, ln * rnd.uniform(0.62, 0.78), ang + d * rnd.uniform(18, 38), depth - 1, rnd, col)


def blinking(t, seed=0):
    return (t + seed * 1.7) % 3.7 < 0.12


# ================================================================ sets (backgrounds)
def set_cemetery(P):
    P.fill((122, 138, 166))
    P.vgrad(300, 1450, (122, 138, 166), (206, 212, 224))
    P.ellipse((-900, 1330, 700, 1620), (214, 222, 236), w=0)
    P.ellipse((300, 1340, 1900, 1640), (222, 228, 240), w=0)
    rnd = random.Random(7)
    for x, y, ln in ((-60, 1450, 230), (1120, 1440, 250), (160, 1440, 130), (880, 1440, 140)):
        tree(P, x, y, ln, 90 + rnd.uniform(-4, 4), 7, rnd, (88, 82, 92))
    for x in (-200, 40, 620, 1000, 1280):
        P.rect((x - 34, 1380, x + 34, 1460), (150, 154, 166), r=28, w=5)
        P.ellipse((x - 36, 1374, x + 36, 1394), SNOW, w=0)
    P.rect((-2000, 1450, 3000, 3000), (232, 238, 247), w=0)
    P.line([(-2000, 1450), (3000, 1450)], (196, 206, 222), 6)


def grave(P, x0, y0, x1, y1, text=True):
    P.rect((x0, y0, x1, y1), (146, 148, 160), r=(x1 - x0) * 0.45)
    P.ellipse((x0 - 10, y0 - 22, x1 + 10, y0 + 40), SNOW, w=OW * 0.8)
    cx = (x0 + x1) / 2
    if text:
        P.line([(cx, y0 + 60), (cx, y0 + 130)], (92, 94, 106), 10)
        P.line([(cx - 26, y0 + 84), (cx + 26, y0 + 84)], (92, 94, 106), 10)
        P.text((cx, y0 + 180), "Heinrich", F_SERIF, 30, (70, 72, 84))
        P.text((cx, y0 + 222), "WEBER", F_SERIF, 40, (70, 72, 84))
        P.text((cx, y0 + 266), "1935 – 2026", F_SERIF, 24, (70, 72, 84))
    P.ellipse((cx - 90, y1 - 30, cx + 90, y1 + 40), (60, 110, 70), w=OW * 0.8)
    P.ellipse((cx - 50, y1 - 10, cx + 50, y1 + 20), (146, 148, 160), w=OW * 0.6)


def set_kitchen(P, dim=False):
    P.fill((246, 186, 112))
    P.vgrad(300, 1550, (252, 198, 128), (236, 150, 82))
    for x in range(-700, 1800, 110):
        P.rect((x, 300, x + 40, 1550), (246, 184, 112), w=0)
    P.rect((640, 700, 940, 1000), (255, 224, 150), r=10)
    P.ellipse((720, 820, 860, 960), (255, 246, 200), w=0)
    P.line([(790, 700), (790, 1000)], OL, 10)
    P.line([(640, 850), (940, 850)], OL, 10)
    P.rect((380, 700, 560, 860), (150, 96, 60), r=8)          # family photo: father + little boy
    P.rect((398, 718, 542, 842), (255, 236, 200), r=4, w=5)
    P.ellipse((420, 742, 460, 782), SKIN["weber"], w=4)
    P.rect((414, 780, 466, 842), (120, 120, 160), r=10, w=4)
    P.ellipse((488, 772, 516, 800), SKIN["thomas"], w=4)
    P.rect((482, 798, 522, 842), (220, 120, 90), r=10, w=4)
    P.rect((-2000, 1550, 3000, 3000), (176, 112, 70), w=0)
    P.line([(-2000, 1550), (3000, 1550)], OL, OW)
    for x in range(-700, 1800, 160):
        P.line([(x, 1550), (x - 120, 2300)], (156, 98, 60), 6)


def chair(P, x, seat, back=True, col=(140, 90, 56)):
    P.shadow((x - 200, FLOOR - 24, x + 200, FLOOR + 30), 110)
    if back:
        P.rect((x - 150, seat - 430, x + 150, seat - 10), col, r=20)
        for k in range(3):
            P.rect((x - 115 + k * 85, seat - 390, x - 65 + k * 85, seat - 40), (172, 116, 74), r=8, w=5)
    P.rect((x - 170, seat - 10, x + 170, seat + 30), col, r=10)
    for sx in (-1, 1):
        P.rect((x + sx * 140 - 14, seat + 30, x + sx * 140 + 14, FLOOR), col, r=6, w=6)


def table(P, x0, x1, top, cloth=(255, 232, 196)):
    P.shadow((x0 - 80, FLOOR - 26, x1 + 80, FLOOR + 30), 120)
    P.poly([(x0 - 20, top - 50), (x1 + 20, top - 50), (x1 + 40, top), (x0 - 40, top)], cloth)
    P.rect((x0 - 40, top, x1 + 40, top + 40), (150, 96, 60), r=6)
    for x in (x0, x1 - 30):
        P.rect((x, top + 40, x + 30, FLOOR), (130, 82, 50), r=6, w=6)


def set_bedroom(P):
    P.fill((96, 88, 132))
    P.vgrad(300, 1560, (110, 100, 146), (76, 68, 104))
    P.rect((360, 720, 620, 1000), (40, 44, 80), r=10)
    P.ellipse((470, 770, 540, 840), (250, 240, 200), w=0)
    for (x, y) in ((400, 780), (590, 900), (420, 950)):
        P.ellipse((x - 5, y - 5, x + 5, y + 5), WHITE, w=0)
    P.line([(490, 720), (490, 1000)], OL, 10)
    P.rect((-2000, 1560, 3000, 3000), (120, 92, 80), w=0)
    P.line([(-2000, 1560), (3000, 1560)], OL, OW)
    P.ellipse((880, 760, 1060, 900), (255, 226, 150), w=0)    # wall lamp glow
    P.rect((950, 800, 990, 860), (200, 160, 90), r=6, w=5)


def set_home(P):
    P.fill((70, 90, 112))
    P.vgrad(300, 1560, (92, 116, 136), (60, 76, 96))
    P.rect((-2000, 1560, 3000, 3000), (110, 86, 70), w=0)
    P.line([(-2000, 1560), (3000, 1560)], OL, OW)
    P.rect((40, 760, 250, 1140), (64, 82, 102), r=8, w=6)       # shelf
    for k in range(3):
        P.rect((58, 790 + k * 115, 232, 870 + k * 115), (100, 120, 140), r=4, w=4)
    P.ellipse((620, 660, 980, 900), (130, 140, 140), w=0)
    P.line([(800, 300), (800, 720)], OL, 6)
    P.chord((710, 700, 890, 830), 180, 360, (240, 200, 110))


# ================================================================ shots
def you_with_envelope(P, x, T, look=(0.8, 0.6), mouth="sad", brows="sad", s=1.0):
    k = figure(P, "you", x, s, arms=None, mouth=mouth, brows=brows, look=look, blink=blinking(T))
    cy = k["cy"]
    br = math.sin(T * 1.6) * 3
    envelope(P, x + 10, cy + 380 + br, 230, 150)
    arm(P, "you", [k["sh"][0], (x - 220, cy + 440), (x - 100, cy + 400 + br)], hand_angle=60)
    arm(P, "you", [k["sh"][1], (x + 220, cy + 440), (x + 120, cy + 385 + br)], hand_angle=120)


CAM_STAND = fit(FLOOR - 1050, FLOOR + 10, 540)
CAM_SIT = fit(FLOOR - 1010, FLOOR + 10, 540)


def sh_hook(P, T):
    grave(P, 700, 1180, 920, 1590)
    you_with_envelope(P, 340, T, look=(0.9, 0.6))
    snowfall(P, T)


def sh_karten(P, T):
    cheat = wt("karten", "Beim")
    laugh = wt("karten", "geschummelt")
    ws = seg_of("karten", "weber")
    seat = FLOOR - 330
    chair(P, 260, seat)
    chair(P, 820, seat)
    k = figure(P, "weber", 260, pose="sit", dirn=1, arms=None,
               mouth="grin" if T > cheat else "smile",
               eyes="wink" if cheat + 0.4 < T < laugh + 0.4 else ("happy" if T > ws["g1"] - 0.3 else "open"),
               brows="cheeky" if T > cheat else "normal", look=(0.7, 0.2),
               talk_amt=talk(T, "weber") * 0.8, blink=blinking(T, 1))
    bob = math.sin(T * 9) * 5 if laugh < T < ws["g0"] else 0
    y = figure(P, "you", 820, pose="sit", dirn=-1, arms=None,
               mouth="laugh" if laugh < T < ws["g0"] + 0.2 else "smile",
               eyes="happy" if laugh < T < ws["g0"] + 0.2 else "open", look=(-0.7, 0.3), blink=blinking(T, 2))
    _ = bob
    top = seat - 140
    table(P, 440, 650, top)
    for i, (x, a) in enumerate(((500, 8), (560, -10), (610, 16))):
        card(P, x, top - 26, a, "♦♣♥"[i], back=(i == 2), sc=0.7)
    P.rect((450, top - 110, 520, top - 40), (250, 250, 246), r=10)
    # Weber: fan of cards in his right hand, card out of the left sleeve
    cy = k["cy"]
    arm(P, "weber", [k["sh"][1], (470, cy + 420), (430, cy + 330)], hand_angle=100)
    for i, a in enumerate((-25, -10, 5, 20)):
        card(P, 425 + i * 12, cy + 280, a, "♠♥♣♦"[i], sc=0.9)
    pull = ease_out((T - cheat) / 1.4)
    cuff = (190, cy + 380)
    if T > cheat - 0.2:
        card(P, cuff[0] + 30 + 12 * pull, cuff[1] - 20 - 110 * pull, -14, "♥", sc=0.9)
    arm(P, "weber", [k["sh"][0], (30, cy + 460), cuff], hand_angle=40, watch_on=True)
    # you: cards in both hands over the table
    cy = y["cy"]
    arm(P, "you", [y["sh"][0], (590, cy + 450), (650, cy + 360)], hand_angle=60)
    for i, a in enumerate((-12, 0, 12)):
        card(P, 680 + i * 16, cy + 320, a, back=True, sc=0.9)
    arm(P, "you", [y["sh"][1], (1050, cy + 450), (720, cy + 380)], hand_angle=120)


def sh_allein(P, T):
    weih, geb = wt("allein", "Weihnachten"), wt("allein", "Geburtstag")
    seat = FLOOR - 330
    # wall calendar
    P.rect((120, 720, 330, 940), WHITE, r=10)
    P.rect((120, 720, 330, 780), RED, r=10)
    page = "24" if T < geb - 0.15 else "12"
    P.text((225, 752), "DEZ" if page == "24" else "MÄR", F_DV, 36, WHITE)
    P.text((225, 865), page, F_DV, 92, OL)
    if T > weih - 0.1 and page == "24":
        P.poly([(345, 780), (380, 850), (310, 850)], (60, 130, 80), w=5)
    chair(P, 260, seat)                                     # empty chair
    chair(P, 820, seat)
    k = figure(P, "weber", 820, pose="sit", dirn=-1, arms=None, mouth="sad",
               eyes="sleepy" if (T % 4) < 3.1 else "open", brows="sad", look=(-0.9, 0.9))
    top = seat - 140
    table(P, 400, 680, top, cloth=(232, 220, 200))
    cx, cy = 480, top - 60                                  # cake
    P.rect((cx - 70, cy - 20, cx + 70, cy + 40), (250, 236, 220), r=14)
    P.rect((cx - 70, cy - 20, cx + 70, cy + 2), (236, 120, 150), r=12)
    P.rect((cx - 6, cy - 80, cx + 6, cy - 20), (120, 170, 230), r=4, w=4)
    fl = 1 + 0.15 * math.sin(T * 17) + 0.08 * math.sin(T * 31)
    P.ellipse((cx - 24 * fl, cy - 84 - 60 * fl, cx + 24 * fl, cy - 74), (255, 236, 150), w=0)
    P.ellipse((cx - 10, cy - 86 - 34 * fl, cx + 10, cy - 80), (255, 170, 60), w=4)
    px, py = 610, top - 50                                  # silent phone
    P.rect((px - 70, py - 20, px + 70, py + 40), (198, 186, 160), r=16)
    P.rect((px - 82, py - 52, px + 82, py - 20), (176, 164, 140), r=16)
    P.ellipse((px - 28, py - 14, px + 28, py + 36), (236, 230, 214), w=5)
    cy = k["cy"]
    arm(P, "weber", [k["sh"][0], (560, cy + 470), (650, cy + 420)], hand_angle=60, watch_on=True)
    arm(P, "weber", [k["sh"][1], (1040, cy + 470), (720, cy + 440)], hand_angle=120)


def sh_umschlag(P, T):
    s5, s6 = seg_of("umschlag", "erzaehler"), seg_of("umschlag", "weber")
    # bed (side view), Weber propped up on pillows
    P.shadow((0, FLOOR - 30, 760, FLOOR + 36), 140)
    P.rect((40, 1000, 110, 1700), (150, 100, 70), r=20)                 # headboard
    P.rect((100, 1060, 380, 1300), (236, 236, 244), r=60)               # pillow
    wx, wcy = 250, 1090
    torso(P, "weber", wx, wcy, 0.9, 1420)
    head(P, "weber", wx, wcy, 0.9, mouth="smile", eyes="sleepy" if T < s6["g0"] else "wet", brows="sad",
         look=(0.9, -0.4), talk_amt=talk(T, "weber") * 0.6)
    P.rect((80, 1300, 700, 1480), (88, 130, 170), r=40)                 # blanket
    for k in range(2):
        P.line([(110, 1350 + k * 60), (680, 1350 + k * 60)], (70, 110, 150), 10)
    P.rect((60, 1470, 720, 1540), (150, 100, 70), r=12)                 # bed frame
    for x in (70, 670):
        P.rect((x, 1540, x + 40, 1700), (130, 86, 60), r=6, w=6)
    give = ease((T - s5["g0"] - 0.3) / 1.4)
    take = ease((T - wt("umschlag", "Umschlag") + 0.3) / 0.7)
    back = ease((T - s6["g0"] + 0.2) / 0.8)
    trem = (math.sin(T * 38) * 3 + math.sin(T * 23) * 2) * (1 - back)
    hx, hy = lerp(lerp(430, 560, give), 470, back), lerp(lerp(1330, 1220, give), 1330, back) + trem
    # you, standing at the bedside
    yx = 860
    k = figure(P, "you", yx, arms=None, mouth="smile" if T > s6["g1"] - 0.5 else "sad",
               eyes="wet" if T > s6["g0"] else "open", brows="sad", look=(-0.9, 0.5), blink=blinking(T, 2))
    cy = k["cy"]
    arm(P, "you", [k["sh"][1], (yx + 215, cy + 400), (yx + 205, cy + 560)], hand_angle=50)
    if take < 1 or back == 0:
        envelope(P, hx + 80, hy - 20, 150, 100)
    ex, ey = lerp(yx - 205, hx + 150, take), lerp(cy + 560, hy - 10, take)
    if back > 0:
        ex, ey = lerp(hx + 150, yx - 60, back), lerp(hy - 10, cy + 390, back)
        envelope(P, ex - 50, ey + 10, 150, 100)
    arm(P, "weber", [(wx + 150, 1340), (hx, hy)], 0.9, hand_angle=70, watch_on=True)
    arm(P, "you", [k["sh"][0], (yx - 240, cy + 420), (ex, ey)], hand_angle=110)


def sh_uhr(P, T):
    P.fill((120, 122, 132))
    for y in range(-200, 2300, 70):
        for x in range(-200, 1300, 70):
            P.line([(x, y), (x + 35, y + 35), (x + 70, y)], (104, 106, 116), 10)
    P.poly([(-60, 640), (1140, 560), (1140, 1240), (-60, 1320)], SKIN["weber"])
    cx, cy, r = 540, 883, 270
    P.poly([(cx - 150, 420), (cx + 150, 420), (cx + 135, 1350), (cx - 135, 1350)], (112, 70, 42))
    P.ellipse((cx - r - 28, cy - r - 28, cx + r + 28, cy + r + 28), GOLD, w=OW * 1.4)
    P.rect((cx + r + 10, cy - 28, cx + r + 56, cy + 28), GOLD, r=8)
    P.ellipse((cx - r, cy - r, cx + r, cy + r), (252, 246, 226), w=OW)
    for k in range(60):
        a = math.radians(k * 6)
        r0 = r - (42 if k % 5 == 0 else 22)
        P.line([(cx + math.sin(a) * r0, cy - math.cos(a) * r0),
                (cx + math.sin(a) * (r - 12), cy - math.cos(a) * (r - 12))], OL, 9 if k % 5 == 0 else 4)
    for k, n in ((0, "XII"), (3, "III"), (6, "VI"), (9, "IX")):
        a = math.radians(k * 30)
        P.text((cx + math.sin(a) * (r - 88), cy - math.cos(a) * (r - 88)), n, F_SERIF, 50, OL)
    for ang, ln, wdt in ((309.5, 140, 20), (57, 210, 13)):
        a = math.radians(ang)
        P.line([(cx, cy), (cx + math.sin(a) * ln, cy - math.cos(a) * ln)], OL, wdt)
    a = math.radians((40 + tick_index(T)) * 6)
    P.line([(cx - math.sin(a) * 46, cy + math.cos(a) * 46), (cx + math.sin(a) * 236, cy - math.cos(a) * 236)], RED, 7)
    P.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), RED, w=5)


def sh_sohn(P, T):
    s8, s9 = seg_of("sohn", "erzaehler"), seg_of("sohn", "thomas")
    surp = s9["g1"] - 0.4
    you_with_envelope(P, 320, T, look=(0.9, 0.0) if T > s9["g0"] else (0.6, 0.6),
                      mouth="o" if T > surp else "sad", brows="up" if T > surp else "sad")
    lt = T - sstart("sohn")
    k = figure(P, "thomas", 760, 1.03, arms=None, mouth="sad", eyes="open", brows="sad", look=(-0.7, 0.6),
               red_eyes=True, talk_amt=talk(T, "thomas") * 0.5,
               tears=((lt * 0.45) % 1, (lt * 0.45 + 0.5) % 1), blink=blinking(T, 3))
    cy = k["cy"]
    arm(P, "thomas", [k["sh"][0], (760 - 230, cy + 420), (760 - 140, cy + 330)], 1.03, hand_angle=70)
    arm(P, "thomas", [k["sh"][1], (760 + 225, cy + 420), (760 + 215, cy + 580)], 1.03, hand_angle=50)
    snowfall(P, T, seed=5)


def sh_brief(P, T, detail=False):
    seat = FLOOR - 330
    chair(P, 330, seat, col=(110, 80, 60))
    k = figure(P, "you", 330, pose="sit", dirn=1, arms=None, mouth="o" if T > wt("brief", "zweiter") else "neutral",
               brows="up" if T > wt("brief", "zweiter") else "sad", look=(0.8, 0.9), blink=blinking(T))
    top = seat - 140
    table(P, 470, 860, top, cloth=(200, 170, 140))
    cy = k["cy"]
    op = ease((T - wt("brief", "öffnest")) / 0.9)
    pull = ease((T - wt("brief", "Darin")) / 0.8)
    if not detail:
        envelope(P, 660, top - 70, 230, 140, flap_open=op)
        if op > 0.5:
            P.rect((570, top - 150, 750, top - 70), PAPER, r=6)
            P.text((660, top - 120), "Testament", F_HAND, 34, INKB)
        if pull > 0:
            ly = lerp(top - 70, top - 230, pull)
            envelope(P, 690, ly, 160, 105, seal=True, fill=(250, 244, 228))
        envelope(P, 660, top - 50, 230, 100, flap_open=1)
        arm(P, "you", [k["sh"][1], (640, cy + 440), (560, top - 70)], hand_angle=60)
        arm(P, "you", [k["sh"][0], (110, cy + 440), (770, top - 60)], hand_angle=120)
        return
    # detail: the second letter held up in both hands, Weber's handwriting appears
    w1 = seg_of("brief_det", "weber")
    lx, ly, lw, lh = 650, 1040, 330, 220
    envelope(P, lx, ly, lw, lh, seal=True, fill=(250, 244, 228))
    for txt, t0, yo, size in (("Für Thomas.", wt("brief_det", "Für"), 0.18, 36),
                              ("Falls er doch kommt.", wt("brief_det", "Falls"), 0.36, 26)):
        p = clamp01((T - t0) / 0.8)
        n = int(len(txt) * p)
        if n:
            f = font(F_HAND, size)
            P.text((lx - f.getlength(txt) / 2, ly + lh * yo), txt[:n], F_HAND, size, INKB, anchor="lm")
    _ = w1
    arm(P, "you", [(lx - 330, ly + 330), (lx - lw / 2 - 10, ly + 70)], hand_angle=60)
    arm(P, "you", [(lx + 330, ly + 330), (lx + lw / 2 + 10, ly + 70)], hand_angle=120)


CAM_BRIEF_DET = (650, 1030, 2.3)


def testament_paper(P, cx, cy, w, h, T, stamp_t=None):
    P.rect((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), PAPER, r=8)
    lines = ["Mein Testament", "", "Mein Haus vermache ich", "der Person, die jeden Tag", "für mich da war.",
             "", "Heinrich Weber"]
    for k, ln in enumerate(lines):
        if ln:
            P.text((cx - w / 2 + 44, cy - h / 2 + 56 + k * 48), ln, F_HAND, 54 if k == 0 else 38, INKB, anchor="lm")
    if stamp_t is not None and T > stamp_t:
        p = clamp01((T - stamp_t) / 0.15)
        sz = lerp(1.5, 1.0, p)
        sx, sy = cx + w / 2 - 150, cy + h / 2 - 90
        pts = rot([(sx - 130 * sz, sy - 46 * sz), (sx + 130 * sz, sy - 46 * sz), (sx + 130 * sz, sy + 46 * sz),
                   (sx - 130 * sz, sy + 46 * sz)], sx, sy, -10)
        P.poly(pts, None, ol=(200, 40, 50), w=9)
        lay = Image.new("RGBA", (int(300 * sz * P.z * SS), int(110 * sz * P.z * SS)), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((lay.width / 2, lay.height / 2), "GÜLTIG",
                                 font=font(F_DV, 62 * sz * P.z * SS), fill=(200, 40, 50), anchor="mm")
        P.paste(lay, (sx, sy), angle=10)


PANEL_A = (SAFE_X0, 400, SAFE_X1, 800)
PANEL_B = (SAFE_X0, 818, SAFE_X1, 1240)


def panel_testament(P, T):
    P.fill((84, 70, 60))
    testament_paper(P, 540, 600, 560, 370, T, stamp_t=wt("testament", "gültig"))
    for sx in (-1, 1):
        P.stroke([(540 + sx * 520, 900), (540 + sx * 300, 760)], GREEN, 80)
        hand(P, 540 + sx * 290, 745, 44, SKIN["you"], angle=90 - sx * 40)
    b = wt("testament", "sechs")
    if T > b:
        p = ease_out((T - b) / 0.25)
        bx, by = 830, 455
        P.rect((bx - 120 * p, by - 40 * p, bx + 120 * p, by + 40 * p), (255, 214, 60), r=40 * p)
        if p > 0.6:
            P.text((bx, by + 2), "6 WOCHEN", F_DV, 36 * p, OL)


def panel_house(P, T):
    P.fill((70, 84, 120))
    P.vgrad(0, 1500, (70, 84, 120), (150, 160, 190))
    hx = 820
    P.rect((hx - 300, 1180, hx + 300, 1700), (214, 190, 160))
    P.poly([(hx - 360, 1190), (hx, 880), (hx + 360, 1190)], (160, 64, 60))
    P.poly([(hx - 372, 1192), (hx, 866), (hx + 372, 1192), (hx + 330, 1170), (hx, 910), (hx - 330, 1170)], SNOW, w=6)
    for x in (hx - 210, hx + 110):
        P.rect((x, 1280, x + 100, 1400), (60, 70, 100), r=6)
    P.rect((hx - 60, 1480, hx + 60, 1700), (120, 76, 52), r=8)
    P.rect((-3000, 1700, 4000, 3000), SNOW, w=0)
    P.line([(-3000, 1700), (4000, 1700)], (196, 206, 222), 6)
    figure(P, "thomas", 300, 1.0, mouth="sad", eyes="sleepy", brows="sad", look=(0.9, -0.5))
    snowfall(P, T, n=80, seed=9, box=(-1200, 0, 2400, 1800), big=2.2)


CAM_PANEL_A = (540, 600, 1.0)
CAM_PANEL_B = (600, 1250, 0.36)


def sh_ende(P, T):
    k = figure(P, "you", 540, arms=None, mouth="neutral", brows="sad", look=(0, 0.3))
    cy = k["cy"]
    lay = Image.new("RGBA", (int(230 * P.z * SS), int(300 * P.z * SS)), (0, 0, 0, 0))
    LP = Pen(lay, (115, 150, 1.0 * P.z), (115 * P.z, 150 * P.z))
    LP.rect((4, 4, 226, 296), PAPER, r=8)
    LP.text((115, 50), "Testament", F_HAND, 44, INKB)
    for j in range(5):
        LP.line([(28, 100 + j * 34), (200 - (j % 2) * 40, 100 + j * 34)], (150, 160, 190), 4)
    LP.text((140, 272), "H. Weber", F_HAND, 32, INKB)
    P.paste(lay, (270, cy + 330), angle=6)
    envelope(P, 820, cy + 360, 260, 175, seal=True, fill=(250, 244, 228))
    f = font(F_HAND, 38)
    P.text((820 - f.getlength("Für Thomas") / 2, cy + 410), "Für Thomas", F_HAND, 38, INKB, anchor="lm")
    arm(P, "you", [k["sh"][0], (300, cy + 460), (300, cy + 440)], hand_angle=60)
    arm(P, "you", [k["sh"][1], (780, cy + 470), (760, cy + 420)], hand_angle=120)


CAM_ENDE = fit(FLOOR - 1030, FLOOR + 10, 540, 470, 1236)

# ---------------------------------------------------------------- phone, answering machine, hearing aid
def ring_on(T, t0):
    """Telephone ring cadence (1 s ring, 2 s pause) starting at t0."""
    return T >= t0 and ((T - t0) % 3.0) < 1.0


def phone(P, x, y, s=1.0, ring=False, T=0.0):
    """Old beige rotary phone standing on a surface at height y."""
    S = lambda v: v * s  # noqa: E731
    j = math.sin(T * 70) * S(5) if ring else 0
    P.poly([(x - S(110), y), (x + S(110), y), (x + S(80), y - S(90)), (x - S(80), y - S(90))], (214, 198, 166))
    P.ellipse((x - S(50), y - S(80), x + S(50), y - S(10)), (236, 228, 208), w=OW * 0.8 * s)
    for k in range(8):
        a = math.radians(200 + k * 22)
        P.ellipse((x + math.cos(a) * S(30) - S(6), y - S(45) + math.sin(a) * S(24) - S(6),
                   x + math.cos(a) * S(30) + S(6), y - S(45) + math.sin(a) * S(24) + S(6)), (120, 110, 96), w=0)
    hy = y - S(108) - (abs(j) * 1.6 if ring else 0)
    P.rect((x - S(120) + j, hy - S(22), x + S(120) + j, hy + S(10)), (200, 184, 152), r=S(14))
    for sx in (-1, 1):
        P.rect((x + sx * S(105) - S(26) + j, hy - S(10), x + sx * S(105) + S(26) + j, hy + S(26)), (200, 184, 152), r=S(10))
    if ring:
        for k in range(3):
            r = S(150 + k * 50 + ((T * 160) % 50))
            for a0, a1 in ((200, 250), (290, 340)):
                P.arc((x - r, y - S(80) - r, x + r, y - S(80) + r), a0, a1, (255, 250, 225), S(11))


def machine(P, x, y, s=1.0, led=False, display=None, pressed=False):
    """Answering machine standing on a surface at height y."""
    S = lambda v: v * s  # noqa: E731
    P.rect((x - S(110), y - S(70), x + S(110), y), (48, 48, 54), r=S(12))
    P.rect((x - S(90), y - S(56), x + S(10), y - S(18)), (30, 40, 34) if display is None else (60, 20, 20), r=S(6), w=OW * 0.6 * s)
    if display:
        P.text((x - S(40), y - S(37)), display, F_DV, S(30), (255, 70, 60))
    P.ellipse((x + S(30), y - S(52), x + S(54), y - S(28)), (255, 50, 50) if led else (90, 30, 34), w=OW * 0.5 * s)
    if led:
        P.ellipse((x + S(18), y - S(64), x + S(66), y - S(16)), (255, 80, 70), w=0)
        P.ellipse((x + S(30), y - S(52), x + S(54), y - S(28)), (255, 190, 180), w=0)
    by = y - S(12) + (S(4) if pressed else 0)
    P.rect((x + S(66), by - S(40), x + S(98), by - S(14)), (90, 150, 90), r=S(6), w=OW * 0.5 * s)
    for k in range(4):
        P.line([(x - S(90) + k * S(26), y - S(8)), (x - S(76) + k * S(26), y - S(8))], (90, 90, 100), S(4))


def hearing_aid(P, x, y, s=1.0, open_=False):
    S = lambda v: v * s  # noqa: E731
    P.stroke([(x - S(30), y + S(40)), (x - S(40), y), (x - S(22), y - S(36)), (x + S(8), y - S(44))],
             (226, 196, 170), S(30), ow=OW * 0.7 * s)
    P.stroke([(x + S(8), y - S(44)), (x + S(40), y - S(30)), (x + S(48), y + S(10))], (236, 236, 236), S(6), ow=OW * 0.4 * s)
    P.ellipse((x + S(36), y + S(4), x + S(62), y + S(30)), (236, 226, 220), w=OW * 0.5 * s)
    if open_:   # battery door open, dead corroded battery next to it
        P.rect((x - S(52), y + S(36), x - S(10), y + S(58)), (210, 180, 154), r=S(6), w=OW * 0.5 * s)
        bx, by = x - S(96), y - S(6)
        P.ellipse((bx - S(22), by - S(22), bx + S(22), by + S(22)), (150, 146, 140), w=OW * 0.6 * s)
        P.ellipse((bx - S(14), by - S(14), bx + S(14), by + S(14)), (176, 172, 164), w=0)
        for dx, dy in ((-8, -6), (6, 4), (-2, 10)):
            P.ellipse((bx + S(dx) - S(5), by + S(dy) - S(4), bx + S(dx) + S(5), by + S(dy) + S(4)), (110, 160, 120), w=0)


def calendar_sunday(P, x, y, T, t0, flip=1.6, day0=3):
    """Wall calendar flipping from Sunday to Sunday."""
    k = int(max(0, T - t0) / flip)
    day = (day0 + 7 * k - 1) % 28 + 1
    P.rect((x - 105, y, x + 105, y + 220), WHITE, r=10)
    P.rect((x - 105, y, x + 105, y + 60), RED, r=10)
    P.text((x, y + 32), "SONNTAG", F_DV, 28, WHITE)
    P.text((x, y + 145), str(day), F_DV, 92, OL)


def sideboard(P, x0, x1, top, drawer=0.0, aid_in=True):
    P.shadow((x0 - 60, FLOOR - 26, x1 + 60, FLOOR + 30), 120)
    P.rect((x0, top, x1, FLOOR - 20), (128, 92, 66), r=10)
    P.rect((x0 - 20, top - 24, x1 + 20, top + 6), (110, 78, 56), r=8)
    for k in range(2):
        y = top + 150 + k * 190
        P.rect((x0 + 30, y, x1 - 30, y + 160), (146, 106, 76), r=8, w=5)
        P.rect(((x0 + x1) / 2 - 40, y + 70, (x0 + x1) / 2 + 40, y + 88), GOLD, r=8, w=4)
    for x in (x0 + 10, x1 - 40):
        P.rect((x, FLOOR - 24, x + 30, FLOOR), (90, 64, 46), r=4, w=4)
    if drawer > 0:   # top drawer pulled out towards the camera
        y = top + 150
        d = 40 * drawer
        P.rect((x0 + 30, y - 6, x1 - 30, y + 60), (40, 30, 26), r=6, w=5)
        if aid_in:
            hearing_aid(P, (x0 + x1) / 2 - 60, y + 26, 0.55)
        P.rect((x0 + 20 - d / 2, y + 40 + d, x1 - 20 + d / 2, y + 200 + d), (152, 110, 80), r=8, w=5)
        P.rect(((x0 + x1) / 2 - 40, y + 110 + d, (x0 + x1) / 2 + 40, y + 128 + d), GOLD, r=8, w=4)


SB = (560, 1010, 1150)   # sideboard x0, x1, top


def sh_sonntag(P, T, ring=False):
    key = "reveal" if ring else "sonntag"
    t0 = sstart(key)
    seat = FLOOR - 330
    calendar_sunday(P, 225, 690, T, t0 + 0.6, flip=1.3 if ring else 2.2)
    top = seat - 140
    table(P, 250, 470, top, cloth=(232, 220, 200))
    rg = ring and ring_on(T, t0 + 0.3)
    phone(P, 360, top - 50, 0.9, ring=rg, T=T)
    chair(P, 760, seat)
    wait = not ring and T > wt("sonntag", "wartete") - 0.2
    k = figure(P, "weber", 760, pose="sit", dirn=-1, arms=None, mouth="sad" if (wait or ring) else "neutral",
               eyes="sleepy" if (wait or ring) else "open", brows="sad",
               look=(0.4, -0.2) if ring else ((-0.9, 0.9) if wait else (-0.9, 0.5)), blink=blinking(T, 1))
    cy = k["cy"]
    arm(P, "weber", [k["sh"][0], (560, cy + 470), (500, cy + 430)], hand_angle=60, watch_on=True)
    arm(P, "weber", [k["sh"][1], (1000, cy + 470), (700, cy + 470)], hand_angle=120)


def sh_fund(P, T):
    t_open = wt("fund", "Schublade") - 0.3
    t_take = wt("fund", "Hörgerät") - 0.3
    op = ease((T - t_open) / 0.5)
    take = ease((T - t_take) / 0.6)
    x0, x1, top = SB
    sideboard(P, x0, x1, top, drawer=op, aid_in=take < 0.3)
    phone(P, 700, top - 24, 0.75)
    machine(P, 900, top - 24, 0.8, led=blinking(T * 0.9, 2) or (T * 2.2) % 1 < 0.5)
    yx = 300
    k = figure(P, "you", yx, arms=None, mouth="o" if take > 0.8 else "neutral", brows="up" if take > 0.8 else "sad",
               look=(0.9, 0.7) if take < 0.5 else (0.6, 0.9), blink=blinking(T))
    cy = k["cy"]
    arm(P, "you", [k["sh"][0], (yx - 215, cy + 400), (yx - 205, cy + 560)], hand_angle=130)
    if take < 0.3:
        hx, hy = lerp(yx + 205, 640, op), lerp(cy + 560, top + 180, op)
    else:
        hx, hy = lerp(640, 480, take), lerp(top + 180, cy + 330, take)
        hearing_aid(P, hx + 10, hy - 50, 0.6)
    arm(P, "you", [k["sh"][1], (yx + 260, cy + 430), (hx, hy)], hand_angle=60)


CAM_FUND_DET = (520, 1110, 2.3)


def sh_fund_det(P, T):
    t = T - sstart("fund_det")
    x, y = 520, 1130
    P.stroke([(x + 240, y + 420), (x + 40, y + 90)], GREEN, 90)
    hand(P, x, y, 92, SKIN["you"], angle=70)
    hearing_aid(P, x + 10, y - 40, 1.45, open_=t > 0.5)


CAM_TEL = (800, 1090, 2.2)


def sh_telefon(P, T, ab=False):
    x0, x1, top = SB
    sideboard(P, x0, x1, top)
    phone(P, 700, top - 24, 0.75)
    t0 = sstart("ab")
    press = ab and T > t0 + 0.05
    led = (T * 2.2) % 1 < 0.5
    disp = "156" if press and T > t0 + 0.3 else None
    machine(P, 900, top - 24, 0.8, led=led, display=disp, pressed=press and T < t0 + 0.45)
    if ab:   # your finger presses play
        p = ease((T - t0 + 0.3) / 0.4) - ease((T - t0 - 0.5) / 0.5)
        fx, fy = 970, lerp(top + 560, top - 44, p)
        P.stroke([(fx + 150, fy + 300), (fx + 20, fy + 40)], GREEN, 60)
        hand(P, fx, fy, 34, SKIN["you"], angle=110)


def set_flat(P):
    P.fill((52, 60, 84))
    P.vgrad(300, 1560, (66, 74, 100), (40, 46, 66))
    P.rect((620, 640, 960, 1040), (26, 32, 52), r=8)
    P.line([(790, 640), (790, 1040)], OL, 10)
    P.line([(620, 840), (960, 840)], OL, 10)
    P.rect((-2000, 1560, 3000, 3000), (84, 70, 64), w=0)
    P.line([(-2000, 1560), (3000, 1560)], OL, OW)
    P.rect((40, 1080, 240, 1560), (70, 60, 56), r=8)          # side table + lamp
    P.poly([(90, 1000), (190, 1000), (220, 1080), (60, 1080)], (240, 210, 150))
    P.line([(140, 1080), (140, 1060)], OL, 8)


def sh_nachricht(P, T):
    t0 = sstart("nachricht")
    rnd = random.Random(4)
    for _ in range(26):   # rain on the window
        x = rnd.uniform(630, 950)
        y = 640 + (rnd.uniform(0, 400) + T * 520) % 400
        P.line([(x, y), (x - 6, min(1040, y + 34))], (130, 150, 190), 4)
    calendar_sunday(P, 220, 690, T, t0, flip=99, day0=17)
    seat = FLOOR - 330
    chair(P, 540, seat, col=(90, 70, 60))
    lt = T - t0
    k = figure(P, "thomas", 540, pose="sit", dirn=1, arms=None, mouth="sad", eyes="wet", brows="sad",
               look=(-0.5, 0.6), red_eyes=True, talk_amt=talk(T, "thomas") * 0.5,
               tears=((lt * 0.4) % 1,), blink=blinking(T, 3))
    cy = k["cy"]
    P.rect((540 + 84, cy - 60, 540 + 124, cy + 50), (30, 30, 36), r=10)       # mobile at his ear
    arm(P, "thomas", [k["sh"][1], (540 + 270, cy + 360), (540 + 130, cy + 30)], hand_angle=100)
    arm(P, "thomas", [k["sh"][0], (540 - 200, cy + 420), (540 - 60, cy + 470)], hand_angle=60)


CAM_FLAT = fit(FLOOR - 1010, FLOOR + 10, 540)


# shot table: (set, draw function, camera, colour grade, light (screen x, y, radius, strength, colour))
SHOTS = {
    "hook": (set_cemetery, sh_hook, CAM_STAND, ((190, 205, 235), 0.10), (760, 300, 1300, 0.30, (235, 240, 255))),
    "karten": (set_kitchen, sh_karten, CAM_SIT, ((255, 170, 90), 0.18), (820, 560, 1100, 0.45, (255, 214, 150))),
    "allein": (lambda P: set_kitchen(P), sh_allein, CAM_SIT, ((230, 165, 120), 0.14), (300, 1000, 600, 0.35, (255, 190, 110))),
    "umschlag": (set_bedroom, sh_umschlag, CAM_STAND, ((220, 160, 130), 0.10), (900, 640, 900, 0.40, (255, 210, 140))),
    "uhr": (None, sh_uhr, (540, 883, 1.0), None, (380, 600, 900, 0.35, (255, 236, 200))),
    "sohn": (set_cemetery, sh_sohn, CAM_STAND, ((180, 196, 230), 0.12), (760, 300, 1300, 0.25, (235, 240, 255))),
    "brief": (set_home, sh_brief, CAM_SIT, ((140, 170, 210), 0.08), (760, 620, 800, 0.45, (255, 214, 140))),
    "brief_det": (set_home, lambda P, T: sh_brief(P, T, detail=True), CAM_BRIEF_DET, ((140, 170, 210), 0.06), (700, 420, 1000, 0.40, (255, 214, 140))),
    "testament": (None, None, None, None, None),
    "sonntag": (set_kitchen, sh_sonntag, CAM_SIT, ((150, 150, 200), 0.16), (360, 1000, 700, 0.30, (255, 200, 130))),
    "fund": (set_home, sh_fund, CAM_STAND, ((140, 170, 210), 0.10), (760, 620, 900, 0.40, (255, 214, 140))),
    "fund_det": (set_home, sh_fund_det, CAM_FUND_DET, ((140, 170, 210), 0.06), (700, 500, 1000, 0.40, (255, 214, 140))),
    "telefon": (set_home, sh_telefon, CAM_TEL, ((140, 160, 210), 0.10), (760, 700, 900, 0.30, (255, 214, 140))),
    "ab": (set_home, lambda P, T: sh_telefon(P, T, ab=True), CAM_TEL, ((140, 160, 210), 0.10), (760, 700, 900, 0.30, (255, 214, 140))),
    "nachricht": (set_flat, sh_nachricht, CAM_FLAT, ((210, 180, 130), 0.30), (140, 900, 800, 0.45, (255, 210, 140))),
    "reveal": (set_kitchen, lambda P, T: sh_sonntag(P, T, ring=True), CAM_SIT, ((150, 150, 200), 0.18), (360, 1000, 700, 0.35, (255, 200, 130))),
    "ende": (set_home, sh_ende, CAM_ENDE, ((140, 170, 210), 0.08), (760, 600, 900, 0.40, (255, 214, 140))),
}


# ================================================================ compositing
@lru_cache(maxsize=1)
def vignette():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.6)) ** 2)
    return (1 - 0.4 * np.clip(d - 0.6, 0, 1) ** 1.4)[..., None]


_SET_CACHE = {}
BLUR = {"brief_det": 7, "fund_det": 8, "telefon": 6, "ab": 6}


def render_set(key, set_fn, cam):
    """Static set, rendered once per worker and softly blurred (depth of field)."""
    if key not in _SET_CACHE:
        im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 255))
        set_fn(Pen(im, cam))
        im = im.convert("RGB").resize((W, H), Image.LANCZOS)
        im = add_texture(im)
        _SET_CACHE[key] = im.filter(ImageFilter.GaussianBlur(BLUR.get(key, 3.2)))
    return _SET_CACHE[key]


@lru_cache(maxsize=1)
def _noise_tex():
    rng = np.random.default_rng(5)
    n = rng.standard_normal((H // 4, W // 4)).astype(np.float32)
    im = Image.fromarray(np.clip(128 + n * 40, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    fine = rng.standard_normal((H, W)).astype(np.float32) * 6
    return (np.asarray(im).astype(np.float32) - 128) / 128 * 10 + fine


def add_texture(im):
    """Plaster / paper texture so flat colour fields look like real surfaces."""
    a = np.asarray(im).astype(np.float32)
    a += _noise_tex()[:a.shape[0], :a.shape[1], None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


@lru_cache(maxsize=16)
def light_map(light):
    lx, ly, r, k, col = light
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((x - lx) ** 2 + (y - ly) ** 2) / r
    f = np.clip(1 - d, 0, 1) ** 1.6
    mult = (0.82 + 0.3 * f)[..., None]
    add = (f[..., None] * np.array(col, np.float32) * k * 0.35)
    return mult.astype(np.float32), add.astype(np.float32)


@lru_cache(maxsize=8)
def grain(i):
    rng = np.random.default_rng(100 + i)
    return (rng.standard_normal((H, W, 1)) * 5.5).astype(np.float32)


def render_fg(fn, cam, T, size=(W, H), anchor=(SAFE_CX, SAFE_CY)):
    im = Image.new("RGBA", (int(size[0] * SS), int(size[1] * SS)), (0, 0, 0, 0))
    P = Pen(im, cam, anchor)
    fn(P, T)
    sh = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(sh)
    for box, a in P.shadows:
        d.ellipse(box, fill=a)
    sh = sh.resize(size, Image.BILINEAR).filter(ImageFilter.GaussianBlur(14))
    return im.resize(size, Image.LANCZOS), sh


def shade_figures(fg):
    """Soft top-light shading on the sharp foreground layer (gives volume)."""
    a = np.asarray(fg).astype(np.float32)
    alpha = a[..., 3:4] / 255
    am = Image.fromarray(a[..., 3].astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
    edge = 1 - np.asarray(am).astype(np.float32)[..., None] / 255     # ~1 near silhouette edges
    a[..., :3] *= (1 - 0.22 * np.clip(edge * 2.2, 0, 1))
    return a[..., :3], alpha


def composite(bg, fg_pair, light, grade):
    base = np.asarray(bg).astype(np.float32)
    fg, sh = fg_pair
    s = np.asarray(sh).astype(np.float32)[..., None] / 255
    base = base * (1 - 0.55 * s)
    rgb, alpha = shade_figures(fg)
    a = base * (1 - alpha) + rgb * alpha
    if light:
        mult, add = light_map(light)
        a = a * mult + add
    if grade:
        col, k = grade
        c = np.array(col, np.float32)
        a = a * (1 - k) + (a * c / 255) * k + c * k * 0.25
    return a


def bloom(a):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
    b = np.asarray(im).astype(np.float32)
    b = np.clip(b - 175, 0, 255) * 1.6
    bi = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)
    return a + np.asarray(bi).astype(np.float32) * 0.45


def tone(a):
    """Gentle filmic S-curve, lifted blacks."""
    x = np.clip(a / 255, 0, 1)
    x = x * x * (3 - 2 * x) * 0.55 + x * 0.45
    return 10 + x * 240


def render_scene(key, T):
    if key == "testament":
        im = Image.new("RGB", (W, H), (34, 30, 36))
        for box, fn, cam in ((PANEL_A, panel_testament, CAM_PANEL_A), (PANEL_B, panel_house, CAM_PANEL_B)):
            w, h = box[2] - box[0], box[3] - box[1]
            v, _ = render_fg(fn, cam, T, (w, h), (w / 2, h / 2))
            v = add_texture(v.convert("RGB"))
            mask = Image.new("L", (w, h), 0)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=28, fill=255)
            im.paste(v, (box[0], box[1]), mask)
            ImageDraw.Draw(im).rounded_rectangle(box, radius=28, outline=WHITE, width=6)
        a = np.asarray(im).astype(np.float32)
        mult, add = light_map((540, 600, 1200, 0.3, (255, 220, 170)))
        return a * mult + add
    set_fn, fn, cam, grade, light = SHOTS[key]
    if set_fn is None:
        bg = Image.new("RGB", (W, H), (0, 0, 0))
    else:
        bg = render_set(key, set_fn, cam)
    a = composite(bg, render_fg(fn, cam, T), light, grade)
    if key == "uhr" and T > T_STOP:
        g = a.mean(axis=2, keepdims=True)
        p = clamp01((T - T_STOP) / 0.8) * 0.75
        a = a * (1 - p) + g * p
    if key == "ende" and T >= SEGS[-1]["g0"] - 0.05:
        a = a * 0.75 + a.mean(axis=2, keepdims=True) * 0.25
    return a


def finish(a, n):
    a = tone(bloom(a)) * vignette()
    return a + grain(0) * 0.7   # static fine grain: keeps the file small (moving grain = ~300 MB)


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
    if T < Q_END + 0.6:
        pill(im, TITLE, TITLE_Y)
    else:
        pill(im, "Drück + zum Folgen & kommentiere!", TITLE_Y, fill=YELLOW)
    draw_captions(im, T)
    if T >= Q_END + 0.1:
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        y0 = SUB_Y + 62
        d.rounded_rectangle((SAFE_X0 + 20, y0, SAFE_X1 - 20, y0 + 84), radius=40, fill=(0, 0, 0, 170))
        im.alpha_composite(ov)
        d = ImageDraw.Draw(im)
        f = font(F_DV, 34)
        icon_house(d, SAFE_X0 + 70, y0 + 44, 0.85)
        d.text((SAFE_X0 + 108, y0 + 42), "= annehmen", font=f, fill=WHITE, anchor="lm")
        d.text((SAFE_CX, y0 + 42), "|", font=f, fill=(200, 200, 200), anchor="mm")
        icon_heart(d, SAFE_CX + 62, y0 + 44, 0.8)
        d.text((SAFE_CX + 100, y0 + 42), "= ausschlagen", font=f, fill=WHITE, anchor="lm")


def frame(n):
    T = n / FPS
    i = max(k for k in range(len(KEYS)) if VIS0[k] <= T)
    a = finish(render_scene(KEYS[i], T), n)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    overlays(im, T)
    return im.convert("RGB").tobytes()


# ================================================================ audio
def load_mp3(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1",
                                   "-ar", str(SR), "-"])
    return np.frombuffer(raw, np.float32).copy()


def piano_note(f, dur=3.4, amp=1.0):
    t = np.arange(int(dur * SR)) / SR
    env = (np.exp(-t * 2.4) * 0.65 + np.exp(-t * 0.55) * 0.35) * np.minimum(1, t / 0.004)
    env *= np.minimum(1, (dur - t) / 0.3)
    sig = sum(a * np.sin(2 * np.pi * f * h * t * (1 + 0.0004 * h)) * np.exp(-t * h * 0.6)
              for h, a in ((1, 1.0), (2, 0.42), (3, 0.18), (4, 0.08)))
    return (sig * env * amp).astype(np.float32)


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def bandpass(v, lo, hi):
    L = 1 << int(np.ceil(np.log2(len(v) + 1)))
    F = np.fft.rfft(v, L)
    f = np.fft.rfftfreq(L, 1 / SR)
    m = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(F * m, L)[:len(v)].astype(np.float32)


def phone_fx(v):
    """Old answering-machine sound: narrow band, a bit of saturation and tape hiss."""
    r = np.sqrt((v ** 2).mean()) + 1e-6
    x = bandpass(v, 350, 3200)
    x = np.tanh(x / r * 0.5) * r * 1.3
    hiss = bandpass(np.random.default_rng(8).standard_normal(len(v)).astype(np.float32), 1500, 6000) * r * 0.05
    return (x + hiss).astype(np.float32)


def phone_ring(dur):
    t = np.arange(int(dur * SR)) / SR
    sig = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 20 * t)))
    env = np.minimum(1, np.minimum(t, dur - t) / 0.02)
    return bandpass((sig * env).astype(np.float32), 300, 2500)


def make_audio():
    n = int(TOTAL * SR) + SR
    voice = np.zeros(n, np.float32)
    cache = {}
    for s in SEGS:
        f = VOICE / TAKES[s["spk"]]["file"]
        if not f.exists():
            sys.exit(f"missing voice take {f} – download it first (see assets/pflege/voice/takes.json)")
        if f not in cache:
            cache[f] = load_mp3(f)
        v = cache[f][int(s["cs"] * SR):int(s["ce"] * SR)]
        if s["fx"] == "phone":
            v = phone_fx(v)
        env = np.minimum(1, np.minimum(np.arange(len(v)), np.arange(len(v))[::-1]) / (0.03 * SR))
        a = int(s["g0"] * SR)
        voice[a:a + len(v)] += v * env
    voice /= max(1e-6, np.sqrt((voice ** 2).mean()) / 0.09)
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
            a = int((t0 + off) * SR)
            nt = piano_note(midi(m), 3.4, amp * grow)
            e = min(n, a + len(nt))
            music[a:e] += nt[:e - a]
        b += 1
    for m, amp in ((45, 0.35), (57, 0.25), (64, 0.2), (69, 0.2), (72, 0.18)):
        a = int((Q_END + 0.15) * SR)
        nt = piano_note(midi(m), 3.4, amp)
        e = min(n, a + len(nt))
        music[a:e] += nt[:e - a]
    ir_t = np.arange(int(1.6 * SR)) / SR
    ir = (np.random.default_rng(1).standard_normal(len(ir_t)) * np.exp(-ir_t * 3.2)).astype(np.float32) * 0.035
    ir[0] = 1.0
    L = 1 << int(np.ceil(np.log2(n + len(ir))))
    music = np.fft.irfft(np.fft.rfft(music, L) * np.fft.rfft(ir, L), L)[:n].astype(np.float32)
    tt = np.arange(n) / SR
    # music: only the watch-stop silence; otherwise it carries through the question and fades out softly
    g = np.clip((T_STOP - 0.3 - tt) / 0.6, 0, 1) + np.clip((tt - (sstart("sohn") + 0.3)) / 1.5, 0, 1)
    g *= 1 - 0.45 * np.clip(1 - np.abs(tt - (sstart("ab") + sstart("reveal")) / 2) / ((sstart("reveal") - sstart("ab")) / 2), 0, 1) ** 0.3
    g *= np.clip((TOTAL - tt) / 2.2, 0, 1) ** 1.5
    music *= np.clip(g, 0, 1).astype(np.float32) * 0.16
    fx = np.zeros(n, np.float32)
    # click + beep of the answering machine, beep before the voicemail
    for t0, f0, d in ((sstart("ab") + 0.08, 0, 0.03), (sstart("nachricht") + 0.12, 1000, 0.35)):
        a = int(t0 * SR)
        t2 = np.arange(int(d * SR)) / SR
        sig = np.sin(2 * np.pi * f0 * t2) * 0.06 if f0 else np.random.default_rng(3).standard_normal(len(t2)) * np.exp(-t2 * 200) * 0.12
        fx[a:a + len(t2)] += sig.astype(np.float32)
    # the phone that rings in the flashback while Weber does not hear it
    r0 = sstart("reveal") + 0.3
    k = 0
    while r0 + k * 3.0 < sstart("ende") - 0.2:
        a = int((r0 + k * 3.0) * SR)
        rg = phone_ring(1.0) * 0.035
        fx[a:a + len(rg)] += rg
        k += 1
    tick = np.zeros(n, np.float32)
    rng = np.random.default_rng(2)
    for k, tk in enumerate(TICKS):
        ln = int(0.05 * SR)
        t2 = np.arange(ln) / SR
        f = 3100 if k % 2 else 2500
        clk = (np.sin(2 * np.pi * f * t2) * 0.6 + rng.standard_normal(ln) * 0.4) * np.exp(-t2 * 160)
        clk += np.sin(2 * np.pi * 900 * t2) * np.exp(-t2 * 90) * 0.5
        a = int(tk * SR)
        tick[a:a + ln] += clk.astype(np.float32) * 0.1
    mix = voice + music + tick + fx
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    mix /= max(1e-6, np.abs(mix).max()) / 0.89
    BUILD.mkdir(parents=True, exist_ok=True)
    wav = BUILD / "mix.wav"
    with wave.open(str(wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mix * 32767).astype(np.int16).tobytes())
    return wav


# ================================================================ main
def main():
    if len(sys.argv) > 1 and sys.argv[1] == "info":
        for k, v in zip(KEYS, VIS0):
            print(f"{k:10s} {v:6.2f}")
        for s in SEGS:
            print(f"  {s['scene']:10s} {s['spk']:10s} {s['g0']:6.2f}-{s['g1']:6.2f}  {' '.join(w[2] for w in s['words'])}")
        print("ticks", [round(x, 2) for x in TICKS], "stop", round(T_STOP, 2))
        for b in BLOCKS:
            print(f"  {b['t0']:6.2f}-{b['t1']:6.2f} [{b['spk']}] {' '.join(w[2] for w in b['words'])}")
        print("total", round(TOTAL, 2))
        return
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        out = BUILD / "stills"
        out.mkdir(parents=True, exist_ok=True)
        for s in sys.argv[2:]:
            Image.frombytes("RGB", (W, H), frame(int(float(s) * FPS))).save(out / f"t{float(s):05.1f}.png")
        print("stills ->", out)
        return
    wav = make_audio()
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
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
