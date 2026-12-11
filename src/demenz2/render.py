"""Render demenz2-video.mp4 (1080x1920, 30 fps): Herr Kowalski und das Handy von Schwester Doris.

Flat 2D cartoon with thick outlines. Production rules:
  * safe zone x 108–972, y 230–1536; camera target = centre of the safe area (y 883)
  * static shots + hard cuts; standard framing = full figures head to toe, details only briefly
  * captions word by word (small pop), current word yellow, speaker colour per figure,
    punch words bigger + yellow, translucent dark box, bottom line at SAFE_Y1 - 150,
    DejaVu Sans Bold 62 px; title pill at y ≈ 320
  * voices: ElevenLabs eleven_v4 takes in assets/demenz/voice/ (see takes.json)

    python3 render.py                  # -> ../../demenz-video.mp4
    python3 render.py info             # timeline + caption blocks
    python3 render.py preview 2 10     # stills -> build/demenz/stills/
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
BUILD = ROOT / "build" / "demenz2"
VOICE = ROOT / "assets" / "demenz2" / "voice"
FONTS = ROOT / "fonts"
OUTFILE = ROOT / os.environ.get("VIDEO_OUT", "demenz2-video.mp4")
W, H, FPS, SS = 1080, 1920, 30, 2
SR = 44100
MUSIC = float(os.environ.get("MUSIC", "0"))   # 0 = no background music (added later in TikTok), 1 = piano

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
SKIN = {"you": (240, 196, 160), "weber": (226, 198, 180), "thomas": (226, 182, 150),
        "kowa": (232, 196, 174), "kowy": (236, 196, 166), "sabine": (240, 200, 172), "rock": (230, 190, 160), "doris": (244, 206, 180)}
HAIR_Y = (52, 40, 40)
GREEN, GREEN_D = (62, 146, 96), (44, 112, 72)
SWEAT, SWEAT_D = (112, 100, 92), (92, 82, 76)
COAT = (40, 40, 48)
PANTS = {"you": (58, 70, 112), "weber": (112, 92, 72), "thomas": (30, 30, 36), "kowa": (92, 92, 104),
         "sabine": (64, 56, 84), "doris": (236, 240, 246)}
CARDI, CARDI_D = (164, 66, 70), (128, 46, 54)
BLOUSE = (236, 150, 120)
NURSE = (150, 200, 236)
OLD = ("weber", "kowa")   # old men: glasses, wrinkles, thin grey hair
SHOE = (46, 38, 40)
GOLD = (226, 178, 62)
WHITE = (255, 255, 255)
PAPER = (252, 248, 236)
INKB = (34, 46, 96)
RED = (214, 58, 64)
SNOW = (238, 243, 250)
TEAR = (120, 190, 240)
YELLOW = (255, 214, 50)
SPEAKER_COL = {"kevin": (255, 255, 255), "kowalski": (160, 214, 255), "doris": (255, 190, 220), "kevin_nie": (255, 255, 255), "kowalski_brauch": (160, 214, 255)}

sys.path.insert(0, str(HERE))
from script import SCENES, PUNCH, TITLE, SPEED, HOOK, CTA  # noqa: E402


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
        words = [((w["start"] - cs) / SPEED + _c, (w["end"] - cs) / SPEED + _c, w["text"])
                 for w in TAKES[spk]["words"] if cs <= w["start"] and w["end"] <= ce + 0.02]
        dur = (ce - cs) / SPEED
        SEGS.append({"scene": key, "spk": spk, "g0": _c, "g1": _c + dur, "cs": cs, "ce": ce,
                     "words": words, "fx": fx[0] if fx else None})
        _c += dur
Q_END = SEGS[-1]["words"][-1][1]
TOTAL = SEGS[-1]["g1"] + 1.9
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


def pill2(im, text, y, size=50, fill=WHITE):
    """Title pill; wraps onto two lines instead of shrinking the font when the text is too long."""
    f = font(F_DV, size)
    maxw = SAFE_X1 - SAFE_X0 - 70
    if f.getlength(text) <= maxw:
        return pill(im, text, y, size, fill)
    ws = text.split()
    best = min(range(1, len(ws)), key=lambda k: max(f.getlength(" ".join(ws[:k])), f.getlength(" ".join(ws[k:]))))
    lines = [" ".join(ws[:best]), " ".join(ws[best:])]
    tw = max(f.getlength(t) for t in lines)
    lh = size * 1.22
    h = lh * 2 + size * 0.6
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((SAFE_CX - tw / 2 - 34, y - h / 2, SAFE_CX + tw / 2 + 34, y + h / 2),
                                         radius=size * 0.8, fill=(18, 16, 22, 200))
    im.alpha_composite(ov)
    d = ImageDraw.Draw(im)
    for k, t in enumerate(lines):
        d.text((SAFE_CX, y + (k - 0.5) * lh), t, font=f, fill=fill, anchor="mm")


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


HAIR = {"you": ((52, 40, 40), (30, 22, 24), (96, 78, 70)),
        "kowa": ((214, 214, 218), (170, 170, 178), (240, 240, 244)),
        "kowy": ((58, 46, 40), (34, 26, 24), (104, 86, 76)),
        "sabine": ((132, 84, 52), (92, 56, 34), (176, 124, 84)),
        "doris": ((232, 190, 96), (184, 140, 60), (250, 222, 150)),
        "rock": ((40, 32, 30), (20, 16, 16), (90, 76, 70)),
        "thomas": ((92, 82, 78), (62, 54, 52), (150, 146, 146)),
        "weber": ((206, 206, 210), (168, 168, 176), (236, 236, 240))}


NOW = [0.0]   # current time, for small involuntary movements (trembling lips, glistening eyes)


def hair(P, who, cx, cy, s):
    """Natural hair: irregular outline with tufts, uneven fringe, strand lines and a highlight."""
    S = lambda v: v * s  # noqa: E731
    base, dark, light = HAIR[who]
    rnd = random.Random({"you": 11, "thomas": 23, "weber": 37}.get(who, 5))
    rx, ry = 88, 114
    if who in OLD:   # bald top, thin grey hair at the sides and back, a few long strands across
        for sx in (-1, 1):
            pts = [(cx + sx * S(rx + 2), cy - S(6))]
            for k in range(7):
                a = math.radians(180 + 12 + k * 6) if sx < 0 else math.radians(360 - 12 - k * 6)
                r = 1.05 + 0.05 * (k % 2)
                pts.append((cx + math.cos(a) * S(rx) * r, cy + math.sin(a) * S(ry) * r))
            pts += [(cx + sx * S(66), cy - S(70)), (cx + sx * S(76), cy - S(36))]
            P.poly(pts, base, ol=dark, w=OW * 0.45)
            for k in range(4):
                y0 = cy - S(60) + k * S(14)
                P.line([(cx + sx * S(72), y0), (cx + sx * S(90), y0 + S(18))], dark, S(3))
        for k in range(3):
            y0 = cy - S(104) + k * S(8)
            P.arc((cx - S(70), y0, cx + S(60), y0 + S(60)), 205 + k * 4, 320 - k * 6, light, S(3))
        return
    top = -0.62 if who == "thomas" else -0.38          # hairline height (fraction of ry)
    vol = 16 if who == "you" else 10
    outer = []
    for k in range(25):                                # outer silhouette with small tufts
        a = math.radians(170 + k * 200 / 24)
        r = 1 + (vol + rnd.uniform(0, 9) + (7 if k % 3 == 0 else 0)) / rx
        outer.append((cx + math.cos(a) * S(rx) * r, cy + math.sin(a) * S(ry) * min(r, 1.12)))
    side = 0 if who == "you" else -24
    outer[0] = (cx - S(rx + 4), cy + S(side + 12))
    outer[-1] = (cx + S(rx + 4), cy + S(side + 12))
    line = [(cx + S(rx - 6), cy + S(side)), (cx + S(rx - 14), cy + S(ry * top + 10))]
    n = 9
    for k in range(n + 1):                             # uneven fringe, strands pointing down
        x = cx + S(rx - 22) - k * S(2 * (rx - 22)) / n
        dip = rnd.uniform(14, 30) if who == "you" else rnd.uniform(4, 10)
        y = cy + S(ry * top) - S(8 * math.sin(k * 0.9))
        line.append((x, y + (S(dip) if k % 2 else -S(4))))
    line += [(cx - S(rx - 14), cy + S(ry * top + 10)), (cx - S(rx - 6), cy + S(side))]
    P.poly(outer + line, base, ol=dark, w=OW * 0.6)
    for k in range(4):                                 # strands
        x0 = cx - S(48) + k * S(30)
        P.line([(x0 + S(8), cy - S(ry - 8)), (x0 - S(6), cy - S(ry) * 0.72), (x0 - S(14), cy + S(ry * top + 12))],
               dark, S(4))
    P.arc((cx - S(50), cy - S(ry + 8), cx + S(30), cy - S(60)), 200, 290, light, S(6))   # highlight
    if who == "thomas":                                # grey temples
        for sx in (-1, 1):
            P.line([(cx + sx * S(rx - 2), cy - S(40)), (cx + sx * S(rx - 2), cy + S(side + 8))], (176, 172, 172), S(8))


def head(P, who, cx, cy, s=1.0, mouth="smile", eyes="open", brows="normal", look=(0, 0),
         talk_amt=0.0, tears=(), red_eyes=False, blink=False):
    o = OW
    skin = SKIN[who]
    S = lambda v: v * s  # noqa: E731
    if who == "weber":            # old, tired, sad by default – no clown features
        brows = "normal" if brows == "cheeky" else brows
        mouth = {"grin": "smile", "laugh": "smile"}.get(mouth, mouth)
        eyes = {"wink": "happy"}.get(eyes, eyes)
    if who in ("sabine", "doris"):   # shoulder-length hair behind the head
        for sx in (-1, 1):   # two side locks down to the shoulders (nothing under the chin)
            P.poly([(cx + sx * S(70), cy - S(80)), (cx + sx * S(112), cy - S(40)), (cx + sx * S(122), cy + S(110)),
                    (cx + sx * S(104), cy + S(160)), (cx + sx * S(74), cy + S(150)), (cx + sx * S(70), cy + S(40))],
                   HAIR[who][0], ol=HAIR[who][1], w=OW * 0.6)
    for sx in (-1, 1):
        P.ellipse((cx + sx * S(86) - S(22), cy - S(22), cx + sx * S(86) + S(22), cy + S(34)), skin, w=o)
    P.ellipse((cx - S(88), cy - S(114), cx + S(88), cy + S(112)), skin, w=o)
    hair(P, who, cx, cy, s)
    if who in OLD:
        for k in range(3):        # forehead wrinkles
            P.arc((cx - S(46), cy - S(96) + k * S(15), cx + S(46), cy - S(44) + k * S(15)), 205, 335, (170, 136, 120), S(4))
    t = NOW[0]
    sad = brows in ("sad", "worried")
    moved = eyes == "wet" or bool(tears) or mouth in ("cry", "tremble")
    ex = [cx - S(40), cx + S(40)]
    ey = cy - S(6)
    # ---- eyes: white, coloured iris, pupil, highlights, eyelids that carry the emotion
    iris = {"you": (104, 70, 44), "weber": (96, 124, 150), "thomas": (84, 108, 132), "kowa": (96, 124, 150),
            "kowy": (96, 124, 150), "sabine": (96, 124, 150)}.get(who, (104, 70, 44))
    open_ = {"open": 0.10, "wet": 0.16, "tired": 0.42, "sleepy": 0.55, "wide": -0.08}.get(eyes, 0.10)
    if sad:
        open_ += 0.10
    if blink and eyes in ("open", "wet", "tired", "wide"):
        eyes = "shut"
    if red_eyes or moved:
        for x in ex:   # reddened rims from crying
            P.ellipse((x - S(24), ey + S(6), x + S(24), ey + S(30)), (238, 172, 166), w=0)
    for k, x in enumerate(ex):
        side = -1 if k == 0 else 1        # -1 = left eye; its outer corner is on the left
        e = eyes
        if e == "wink":
            e = "happy" if k == 1 else "open"
        ef = 0.7 if who == "kowa" else 1.0   # Kowalski: smaller, older eyes under heavy lids
        rx, ry = S(21 * ef), S(25 * ef * (0.9 if who == "kowa" else 1.0))
        if e in ("happy", "shut"):
            if e == "happy":   # smiling eyes: closed upward arcs, cheeks pushed up
                P.arc((x - S(20), ey - S(10), x + S(20), ey + S(24)), 200, 340, OL, OW * 0.9)
            else:
                P.arc((x - S(20), ey - S(22), x + S(20), ey + S(12)), 20, 160, OL, OW * 0.9)
            continue
        P.ellipse((x - rx, ey - ry, x + rx, ey + ry), (252, 250, 246), ol=OL, w=OW * 0.55)
        ir = (S(13.5) if e != "wide" else S(12)) * ef
        ix, iy = x + look[0] * S(7) * ef, ey + S(2) * ef + look[1] * S(7) * ef
        P.ellipse((ix - ir, iy - ir, ix + ir, iy + ir), iris, w=0)
        P.ellipse((ix - ir * 0.55, iy - ir * 0.55, ix + ir * 0.55, iy + ir * 0.55),
                  tuple(int(c * 0.6) for c in iris), w=0)
        pr = ir * (0.42 if e != "wide" else 0.32)
        P.ellipse((ix - pr, iy - pr, ix + pr, iy + pr), (16, 12, 14), w=0)
        sh = 0.5 + 0.5 * math.sin(t * 5 + k) if moved else 0.0
        P.ellipse((ix - S(9) * ef, iy - S(10) * ef, ix - S(1) * ef, iy - S(2) * ef), WHITE, w=0)
        P.ellipse((ix + S(3) * ef, iy + S(3) * ef, ix + S(7) * ef, iy + S(7) * ef), WHITE, w=0)
        if moved:   # watery eyes: a band of tears on the lower lid that glistens
            P.chord((x - rx + S(2), ey - S(2), x + rx - S(2), ey + ry - S(1)), 20, 160, (150, 205, 240), w=0)
            P.ellipse((x - S(9) + S(6) * sh, ey + S(13), x - S(2) + S(6) * sh, ey + S(19)), WHITE, w=0)
        # upper lid: covers part of the eye; sad = outer corner droops, worried = inner corner lifts
        lid = ey - ry + 2 * ry * max(0.0, open_ + (0.22 if who == "kowa" and e != "wide" else 0.0))
        tilt = S(10) if sad else (-S(4) if brows == "up" else 0)
        inner, outer = (x - side * rx * 1.1, lid - tilt * 0.6), (x + side * rx * 1.1, lid + tilt)
        P.poly([(inner[0], ey - ry - S(8)), (outer[0], ey - ry - S(8)), outer, inner], skin, w=0)
        P.line([inner, outer], OL, OW * 0.9)                                   # lash line
        P.line([outer, (outer[0] + side * S(6), outer[1] - S(4))], OL, OW * 0.6)
        P.arc((x - rx * 0.8, ey + S(6), x + rx * 0.8, ey + ry + S(4)), 30, 150, (150, 110, 100), S(3))
    if who in OLD:
        wr = (170, 136, 120)
        for x, sx in zip(ex, (-1, 1)):
            P.line([(x + sx * S(26), ey + S(2)), (x + sx * S(36), ey - S(4))], wr, S(4))      # crow's feet
            P.line([(x + sx * S(26), ey + S(10)), (x + sx * S(36), ey + S(12))], wr, S(4))
            P.arc((x - S(18), ey + S(16), x + S(18), ey + S(38)), 20, 160, wr, S(4))          # bags under the eyes
            a0, a1 = (100, 150) if sx == 1 else (30, 80)                                       # nasolabial folds
            P.arc((cx + sx * S(22) - S(30), cy + S(30), cx + sx * S(22) + S(30), cy + S(96)), a0, a1, wr, S(4))
            P.line([(cx + sx * S(48), cy + S(78)), (cx + sx * S(44), cy + S(104))], wr, S(4))  # jowls
        for x in ex:
            P.ellipse((x - S(29), ey - S(29), x + S(29), ey + S(29)), None, ol=(90, 80, 74), w=S(4))
        P.line([(ex[0] + S(29), ey - S(4)), (ex[1] - S(29), ey - S(4))], (90, 80, 74), S(4))
    # ---- eyebrows: thick tapered strokes; sad / worried lift the inner ends, surprise lifts both
    bc = (206, 206, 210) if who in OLD else (HAIR[who][0] if who in HAIR else OL)
    lift = math.sin(t * 2.3) * S(2) if moved else 0
    for x, sx in zip(ex, (-1, 1)):
        ox, ix_ = x + sx * S(26), x - sx * S(18)
        if brows == "sad":
            pts = [(ox, ey - S(34)), (x, ey - S(44)), (ix_, ey - S(54) - lift)]
        elif brows == "worried":
            pts = [(ox, ey - S(36)), (x, ey - S(48)), (ix_, ey - S(60) - lift)]
        elif brows == "up":
            pts = [(ox, ey - S(46)), (x, ey - S(60)), (ix_, ey - S(54))]
        elif brows == "angry":
            pts = [(ox, ey - S(50)), (x, ey - S(44)), (ix_, ey - S(34))]
        elif brows == "cheeky" and sx == 1:
            pts = [(ox, ey - S(58)), (x, ey - S(56)), (ix_, ey - S(46))]
        else:
            pts = [(ox, ey - S(40)), (x, ey - S(46)), (ix_, ey - S(44))]
        P.stroke(pts, bc, S(9) if who not in OLD else S(8), ow=OW * 0.35)
    if brows in ("sad", "worried"):   # worry creases between the brows
        for sx in (-1, 1):
            P.line([(cx + sx * S(7), ey - S(50)), (cx + sx * S(10), ey - S(34))], (180, 130, 116), S(3))
        if who != "weber":
            P.arc((cx - S(30), ey - S(86), cx + S(30), ey - S(60)), 200, 340, (200, 150, 130), S(3))
    P.arc((cx - S(14), cy + S(8), cx + S(16), cy + S(42)), 300, 120, (180, 120, 100), OW * 0.7)   # nose
    blush = tuple(max(0, c - d) for c, d in zip(skin, (0, 40, 40)))
    if who not in OLD:
        for sx in (-1, 1):
            P.ellipse((cx + sx * S(58) - S(12), cy + S(36), cx + sx * S(58) + S(12), cy + S(46)), blush, w=0)
    # ---- mouth
    my = cy + S(62)
    if who == "weber":
        P.chord((cx - S(28), my - S(22), cx + S(28), my - S(4)), 180, 360, (196, 196, 200), w=OW * 0.5)
        my += S(6)
    wob = math.sin(t * 23) * S(2.5) if (moved or mouth in ("cry", "tremble")) else 0   # trembling lips
    lip = (176, 92, 92)
    if talk_amt > 0.05:
        h = S(10 + 26 * talk_amt)
        w_ = S(22 - 4 * talk_amt)
        P.chord((cx - w_, my - h / 2 + S(8), cx + w_, my + h / 2 + S(10)), 0, 360, (100, 36, 44), w=OW * 0.8)
        P.chord((cx - w_ * 0.6, my + h * 0.15 + S(8), cx + w_ * 0.6, my + h / 2 + S(9)), 180, 360, (210, 110, 120), w=0)
        if sad:   # corners pulled down while speaking
            for sx in (-1, 1):
                P.line([(cx + sx * w_, my + S(10)), (cx + sx * (w_ + S(8)), my + S(18))], OL, OW * 0.7)
    elif mouth == "smile":
        P.arc((cx - S(30), my - S(20), cx + S(30), my + S(16)), 25, 155, OL, OW * 0.85)
    elif mouth == "grin":
        P.chord((cx - S(40), my - S(12), cx + S(40), my + S(40)), 0, 180, (100, 36, 44), w=OW * 0.85)
        P.rect((cx - S(28), my + S(12), cx + S(28), my + S(19)), WHITE, w=0)
    elif mouth == "laugh":
        P.ellipse((cx - S(32), my - S(2), cx + S(32), my + S(48)), (100, 36, 44), w=OW * 0.85)
        P.chord((cx - S(18), my + S(22), cx + S(18), my + S(46)), 180, 360, (226, 120, 130), w=0)
    elif mouth in ("sad", "tremble"):
        P.line([(cx - S(28), my + S(30) + wob), (cx - S(10), my + S(18) - wob), (cx + S(10), my + S(18) + wob),
                (cx + S(28), my + S(30) - wob)], OL, OW * 0.85)
        P.arc((cx - S(14), my + S(28), cx + S(14), my + S(42)), 200, 340, lip, S(3))   # pressed lower lip
    elif mouth == "cry":
        P.poly([(cx - S(32), my + S(30) + wob), (cx - S(14), my + S(12)), (cx + S(14), my + S(12) - wob),
                (cx + S(32), my + S(30)), (cx + S(16), my + S(40) + wob), (cx - S(16), my + S(40))],
               (100, 36, 44), w=OW * 0.8)
        P.rect((cx - S(12), my + S(14), cx + S(12), my + S(19)), WHITE, w=0)
    elif mouth == "sing":
        P.ellipse((cx - S(26), my - S(4), cx + S(26), my + S(56)), (100, 36, 44), w=OW * 0.85)
        P.chord((cx - S(16), my + S(30), cx + S(16), my + S(54)), 180, 360, (226, 120, 130), w=0)
    elif mouth == "o":
        P.ellipse((cx - S(13), my + S(4), cx + S(13), my + S(32)), (100, 36, 44), w=OW * 0.8)
    else:
        P.line([(cx - S(18), my + S(16)), (cx, my + S(14)), (cx + S(18), my + S(16))], OL, OW * 0.85)
    if mouth in ("cry", "tremble") or moved:   # chin dimple from holding back tears
        P.arc((cx - S(14), my + S(50), cx + S(14), my + S(62)), 200, 340, (186, 140, 124), S(3))
    # ---- tears: wet streak down the cheek and a drop running along it
    for tp in tears:
        for x, sx in ((ex[0], -1), (ex[1], 1)):
            x0, y0 = x + sx * S(12), ey + S(22)
            y = y0 + tp * S(90)
            P.line([(x0, y0), (x0 + sx * S(3), y - S(6))], (170, 215, 245), S(5))
            P.ellipse((x0 + sx * S(3) - S(7), y - S(8), x0 + sx * S(3) + S(7), y + S(10)), TEAR, w=OW * 0.45)
            P.ellipse((x0 + sx * S(3) - S(3), y - S(4), x0 + sx * S(3), y), WHITE, w=0)


def torso(P, who, cx, cy, s, bottom):
    S = lambda v: v * s  # noqa: E731
    o = OW
    skin = SKIN[who]
    P.rect((cx - S(38), cy + S(60), cx + S(38), cy + S(170)), skin, r=S(10), w=o)
    cloth = {"you": GREEN, "weber": SWEAT, "thomas": COAT, "kowa": CARDI, "sabine": BLOUSE, "doris": NURSE}[who]
    P.poly([(cx - S(84), cy + S(140)), (cx + S(84), cy + S(140)), (cx + S(150), cy + S(205)),
            (cx + S(156), bottom), (cx - S(156), bottom), (cx - S(150), cy + S(205))], cloth, w=o)
    if who == "you":
        P.poly([(cx - S(52), cy + S(140)), (cx + S(52), cy + S(140)), (cx, cy + S(250))], WHITE, w=o)
        for sx in (-1, 1):
            P.poly([(cx + sx * S(84), cy + S(140)), (cx + sx * S(46), cy + S(140)), (cx + sx * S(8), cy + S(300)),
                    (cx + sx * S(66), cy + S(230))], GREEN_D, w=o)
        P.line([(cx, cy + S(300)), (cx, bottom)], OL, o * 0.7)
        P.rect((cx + S(36), cy + S(300), cx + S(126), cy + S(350)), WHITE, r=S(8), w=o * 0.7)
        P.rect((cx + S(36), cy + S(300), cx + S(126), cy + S(316)), (70, 120, 200), r=S(6), w=0)
        P.line([(cx + S(50), cy + S(334)), (cx + S(112), cy + S(334))], (120, 120, 130), S(6))
    elif who == "kowa":   # cardigan over a light shirt, buttons
        P.poly([(cx - S(50), cy + S(140)), (cx + S(50), cy + S(140)), (cx + S(30), cy + S(300)),
                (cx, cy + S(330)), (cx - S(30), cy + S(300))], (226, 232, 240), w=o * 0.8)
        for sx in (-1, 1):
            P.poly([(cx + sx * S(50), cy + S(140)), (cx + sx * S(22), cy + S(140)), (cx + sx * S(6), cy + S(330)),
                    (cx + sx * S(20), bottom)], CARDI_D, w=o * 0.6)
        for k in range(3):
            by = cy + S(380) + k * S(55)
            P.ellipse((cx + S(16) - S(9), by - S(9), cx + S(16) + S(9), by + S(9)), (236, 210, 150), w=o * 0.5)
    elif who == "doris":   # nurse tunic: V-neck, pocket with pens, name tag
        P.poly([(cx - S(46), cy + S(140)), (cx + S(46), cy + S(140)), (cx, cy + S(230))], SKIN["doris"], w=o * 0.8)
        P.rect((cx - S(110), cy + S(300), cx - S(40), cy + S(370)), (130, 180, 220), r=S(6), w=o * 0.6)
        for k in range(2):
            P.line([(cx - S(96) + k * S(22), cy + S(280)), (cx - S(96) + k * S(22), cy + S(320))], (40, 60, 140) if k else RED, S(7))
        P.rect((cx + S(40), cy + S(300), cx + S(126), cy + S(346)), WHITE, r=S(8), w=o * 0.6)
        P.text((cx + S(83), cy + S(324)), "DORIS", F_DV, S(18), OL)
    elif who == "sabine":   # blouse with a V-neck and a small necklace
        P.poly([(cx - S(46), cy + S(140)), (cx + S(46), cy + S(140)), (cx, cy + S(240))], SKIN["sabine"], w=o * 0.8)
        P.arc((cx - S(40), cy + S(130), cx + S(40), cy + S(220)), 30, 150, GOLD, S(4))
        P.line([(cx - S(130), bottom - S(30)), (cx + S(130), bottom - S(30))], (210, 120, 96), S(8))
    elif who == "weber":
        P.poly([(cx - S(50), cy + S(140)), (cx + S(50), cy + S(140)), (cx + S(36), cy + S(205)),
                (cx, cy + S(176)), (cx - S(36), cy + S(205))], (236, 236, 228), w=o * 0.8)
        yy = cy + S(300)
        while yy < bottom - S(40):
            P.line([(cx - S(140) + j * S(35), yy + (S(14) if j % 2 else 0)) for j in range(9)], SWEAT_D, S(6))
            yy += S(110)
    else:
        P.poly([(cx - S(55), cy + S(140)), (cx + S(55), cy + S(140)), (cx, cy + S(320))], WHITE, w=o)
        P.poly([(cx - S(14), cy + S(165)), (cx + S(14), cy + S(165)), (cx + S(20), cy + S(300)),
                (cx, cy + S(330)), (cx - S(20), cy + S(300))], (30, 30, 34), w=o * 0.6)
        for sx in (-1, 1):
            P.poly([(cx + sx * S(84), cy + S(140)), (cx + sx * S(50), cy + S(140)), (cx + sx * S(8), cy + S(330)),
                    (cx + sx * S(96), cy + S(260))], (28, 28, 34), w=o)
        P.line([(cx, cy + S(330)), (cx, bottom)], (20, 20, 24), o * 0.7)


def legs_stand(P, who, x, s, hip, floor=FLOOR, wide=0):
    S = lambda v: v * s  # noqa: E731
    for sx in (-1, 1):
        lx = x + sx * S(56 + wide)
        P.rect((lx - S(40), hip - S(30), lx + S(40), floor - S(30)), PANTS[who], r=S(14))
        P.ellipse((lx - S(50) + sx * S(10), floor - S(50), lx + S(50) + sx * S(10), floor + S(4)), SHOE)


def legs_sit(P, who, x, s, seat, dirn, floor=FLOOR):
    S = lambda v: v * s  # noqa: E731
    for k in (1, 0):
        off = k * S(26)
        kx = x + dirn * S(250) + off * dirn
        P.rect((x - S(60), seat - S(70) + off * 0.3, kx + dirn * S(40), seat + S(20) + off * 0.3), PANTS[who], r=S(30))
        P.rect((kx - S(40), seat - S(30), kx + S(40), floor - S(30)), PANTS[who], r=S(14))
        P.ellipse((kx - S(50) + dirn * S(14), floor - S(52), kx + S(62) * 1 + dirn * S(14), floor + S(4)), SHOE)


def capsule(P, p0, p1, w, fill, o):
    """Rounded finger segment from p0 to p1."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    d = max(1e-3, math.hypot(dx, dy))
    nx, ny = -dy / d * w / 2, dx / d * w / 2
    ang = math.atan2(dy, dx)
    pts = []
    for k in range(9):                       # round tip
        a = ang - math.pi / 2 + math.pi * k / 8
        pts.append((p1[0] + math.cos(a) * w / 2, p1[1] + math.sin(a) * w / 2))
    for k in range(9):                       # round base
        a = ang + math.pi / 2 + math.pi * k / 8
        pts.append((p0[0] + math.cos(a) * w / 2, p0[1] + math.sin(a) * w / 2))
    _ = (nx, ny)
    P.poly(pts, fill, w=o)


def hand(P, x, y, r, skin, angle=0, o=OW):
    """Simple round cartoon hand with a thumb."""
    a = math.radians(angle)
    tx, ty = x + math.cos(a) * r * 0.9, y - math.sin(a) * r * 0.9
    P.ellipse((tx - r * 0.45, ty - r * 0.45, tx + r * 0.45, ty + r * 0.45), skin, w=o)
    P.ellipse((x - r, y - r, x + r, y + r), skin, w=o)


ARM_L1, ARM_L2 = 172, 158   # upper arm, forearm (world px at s=1)


def ik_arm(pts, s):
    """Shoulder -> elbow -> hand. The middle point is where the elbow should be (kept within upper-arm
    length). A hand closer than the forearm length is fine (forearm points towards the camera =
    foreshortened, as with elbows at the body). A hand too far away is pulled in; never stretched."""
    (sx, sy), (tx, ty) = pts[0], pts[-1]
    hx, hy = pts[1] if len(pts) > 2 else ((sx + tx) / 2, (sy + ty) / 2 + 60)
    l1, l2 = ARM_L1 * s, ARM_L2 * s
    dx, dy = tx - sx, ty - sy
    d = max(1e-3, math.hypot(dx, dy))
    if d > l1 + l2 - 2:
        k = (l1 + l2 - 2) / d
        tx, ty, dx, dy, d = sx + dx * k, sy + dy * k, dx * k, dy * k, l1 + l2 - 2
    ex_, ey_ = hx - sx, hy - sy
    de = max(1e-3, math.hypot(ex_, ey_))
    if de > l1:
        ex_, ey_ = ex_ * l1 / de, ey_ * l1 / de
    e = (sx + ex_, sy + ey_)
    if math.hypot(tx - e[0], ty - e[1]) <= l2:
        return [(sx, sy), e, (tx, ty)]
    d = max(d, abs(l1 - l2) + 1)
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))
    bx, by = sx + dx * a / d, sy + dy * a / d
    nx, ny = -dy / d, dx / d
    e1, e2 = (bx + nx * h, by + ny * h), (bx - nx * h, by - ny * h)
    e = e1 if math.hypot(e1[0] - hx, e1[1] - hy) < math.hypot(e2[0] - hx, e2[1] - hy) else e2
    return [(sx, sy), e, (tx, ty)]


def arm(P, who, pts, s=1.0, hand_angle=90, watch_on=False):
    sleeve = {"you": GREEN, "weber": SWEAT, "thomas": COAT, "kowa": CARDI, "sabine": BLOUSE, "doris": NURSE}[who]
    pts = ik_arm(pts, s)
    P.stroke(pts, sleeve, 54 * s)
    if watch_on:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        t = 0.8
        watch(P, lerp(x0, x1, t), lerp(y0, y1, t), 20 * s, (x1 - x0, y1 - y0), 54 * s)
    hand(P, pts[-1][0], pts[-1][1], 36 * s, SKIN[who], angle=hand_angle)


def figure(P, who, x, s=1.0, pose="stand", dirn=1, arms="hang", floor=FLOOR, head_dy=0, wide=0, **face):
    """Full figure. Returns key points for custom arms."""
    S = lambda v: v * s  # noqa: E731
    P.shadow((x - S(200), floor - S(30), x + S(200) + (dirn * S(200) if pose != "stand" else 0), floor + S(34)))
    if pose == "stand":
        cy = floor - S(900)
        hip = cy + S(540)
        legs_stand(P, who, x, s, hip, floor, wide)
        bottom = cy + (S(720) if who == "thomas" else S(560))
    else:
        seat = floor - S(330)
        cy = seat - S(560)
        legs_sit(P, who, x, s, seat, dirn, floor)
        bottom = seat + S(10)
    torso(P, who, x, cy, s, bottom)
    head(P, who, x, cy + head_dy, s, **face)
    sh = ((x - S(130), cy + S(220)), (x + S(130), cy + S(220)))
    if arms == "hang":
        for k, sx in enumerate((-1, 1)):
            arm(P, who, [sh[k], (x + sx * S(160), cy + S(400)), (x + sx * S(150), cy + S(560))], s,
                hand_angle=90 - sx * 40, watch_on=(who == "weber" and sx == -1))
    return {"cy": cy, "sh": sh}


def watch(P, x, y, r, along=(1.0, 0.0), arm_w=54):
    """Wrist watch: the strap wraps across the forearm (perpendicular to it), exactly as wide as the arm."""
    d = math.hypot(*along) or 1
    ux, uy = along[0] / d, along[1] / d            # along the forearm
    nx, ny = -uy, ux                               # across the forearm
    hw, ht = arm_w / 2 + 1, r * 0.62
    P.poly([(x + nx * hw - ux * ht, y + ny * hw - uy * ht), (x + nx * hw + ux * ht, y + ny * hw + uy * ht),
            (x - nx * hw + ux * ht, y - ny * hw + uy * ht), (x - nx * hw - ux * ht, y - ny * hw - uy * ht)],
           (110, 70, 40), w=OW * 0.5)
    P.ellipse((x - r, y - r, x + r, y + r), GOLD, w=OW * 0.6)
    P.ellipse((x - r * 0.62, y - r * 0.62, x + r * 0.62, y + r * 0.62), (250, 244, 226), w=0)


def blinking(t, seed=0):
    return (t + seed * 1.7) % 3.7 < 0.12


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




def rot(pts, cx, cy, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


# ================================================================ props
def half_dome(cx, cy, rx, ry, n=16):
    return [(cx + math.cos(math.radians(180 + k * 180 / n)) * rx, cy + math.sin(math.radians(180 + k * 180 / n)) * ry)
            for k in range(n + 1)]


def colander(P, cx, cy, s):
    """Pasta colander worn as a space helmet: steel dome, holes, rim and two side handles."""
    S = lambda v: v * s  # noqa: E731
    dc = (cx, cy - S(62))
    for sx in (-1, 1):
        P.arc((cx + sx * S(112) - S(22), dc[1] - S(30), cx + sx * S(112) + S(22), dc[1] + S(10)),
              0, 360, (150, 154, 166), S(8))
    P.poly(half_dome(dc[0], dc[1], S(108), S(92)), (204, 208, 218))
    P.poly(half_dome(dc[0] - S(20), dc[1] - S(4), S(56), S(70), 10), (226, 230, 238), w=0)   # sheen
    for ring, (r, n) in enumerate(((0.35, 4), (0.62, 7), (0.85, 9))):
        for k in range(n):
            a = math.radians(200 + k * 140 / max(1, n - 1))
            hx, hy = dc[0] + math.cos(a) * S(108) * r, dc[1] + math.sin(a) * S(92) * r
            P.ellipse((hx - S(5), hy - S(5), hx + S(5), hy + S(5)), (90, 96, 110), w=0)
    P.rect((cx - S(116), dc[1] - S(6), cx + S(116), dc[1] + S(14)), (170, 174, 186), r=S(8), w=OW * 0.7)


def sunglasses(P, cx, cy, s):
    S = lambda v: v * s  # noqa: E731
    ey = cy - S(6)
    for sx in (-1, 1):
        x = cx + sx * S(40)
        P.rect((x - S(34), ey - S(22), x + S(34), ey + S(24)), (24, 24, 30), r=S(12), w=OW * 0.6)
        P.line([(x - S(20), ey - S(12)), (x - S(6), ey - S(16))], (120, 130, 150), S(4))
    P.line([(cx - S(8), ey - S(10)), (cx + S(8), ey - S(10))], (24, 24, 30), S(6))
    for sx in (-1, 1):
        P.line([(cx + sx * S(74), ey - S(14)), (cx + sx * S(88), ey - S(10))], (24, 24, 30), S(6))


def glasses(P, cx, cy, s, col=(60, 52, 48)):
    S = lambda v: v * s  # noqa: E731
    ey = cy - S(6)
    for sx in (-1, 1):
        x = cx + sx * S(40)
        P.ellipse((x - S(29), ey - S(27), x + S(29), ey + S(27)), None, ol=col, w=S(5))
    P.line([(cx - S(11), ey - S(4)), (cx + S(11), ey - S(4))], col, S(5))


def cap_pts(cx, cy, s):
    S = lambda v: v * s  # noqa: E731
    dome = half_dome(cx, cy - S(70), S(100), S(82))
    brim = [(cx + S(40), cy - S(74)), (cx + S(168), cy - S(62)), (cx + S(164), cy - S(48)), (cx + S(30), cy - S(56))]
    return dome, brim


def cap(P, cx, cy, s, dx=0.0, dy=0.0, ang=0.0):
    """Kevin's green cap; can fly off (translate + rotate around its centre)."""
    dome, brim = cap_pts(cx, cy, s)
    pc = (cx, cy - 70 * s)
    tr = lambda pts: [(x + dx, y + dy) for x, y in rot(pts, pc[0], pc[1], ang)]  # noqa: E731
    P.poly(tr(brim), GREEN_D)
    P.poly(tr(dome), GREEN)
    P.poly(tr([(pc[0] - 6 * s, pc[1] - 82 * s), (pc[0] + 6 * s, pc[1] - 82 * s),
               (pc[0] + 6 * s, pc[1] - 70 * s), (pc[0] - 6 * s, pc[1] - 70 * s)]), GREEN_D, w=OW * 0.5)


def sparkle(P, x, y, r, col=(255, 240, 160)):
    pts = []
    for k in range(8):
        a = math.radians(k * 45)
        rr = r if k % 2 == 0 else r * 0.32
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    P.poly(pts, col, w=OW * 0.5)


def note(P, x, y, T, k):
    P.text((x, y), "♪♫"[k % 2], F_DV, 78, (40, 34, 60))


def puff(P, x, y, r):
    for dx, dy, f in ((-0.6, 0.1, 0.7), (0, -0.2, 1.0), (0.6, 0.1, 0.75)):
        P.ellipse((x + dx * r - r * f * 0.6, y + dy * r - r * f * 0.6, x + dx * r + r * f * 0.6, y + dy * r + r * f * 0.6),
                  (236, 236, 240), ol=(170, 170, 180), w=OW * 0.5)


def album_book(P, x, y, w, h):
    """Closed photo album (front view), held in front of the chest."""
    P.rect((x - w / 2 + 8, y - h / 2 + 8, x + w / 2 + 8, y + h / 2 + 8), (240, 232, 212), r=8)   # page edges
    P.rect((x - w / 2, y - h / 2, x + w / 2, y + h / 2), (120, 66, 40), r=10)
    P.rect((x - w / 2 + 14, y - h / 2 + 14, x + w / 2 - 14, y + h / 2 - 14), None, r=6, ol=GOLD, w=4)
    P.text((x, y), "FOTOS", F_SERIF, h * 0.2, GOLD)


def badge(P, x, y, text, s=1.0):
    P.rect((x - 46 * s, y - 24 * s, x + 46 * s, y + 24 * s), WHITE, r=8 * s, w=OW * 0.7)
    P.rect((x - 46 * s, y - 24 * s, x + 46 * s, y - 10 * s), (70, 120, 200), r=6 * s, w=0)
    P.text((x, y + 6 * s), text, F_DV, 15 * s, OL)


# ================================================================ sets (backgrounds)
def set_flur(P):
    """Care-home corridor: mint walls, wooden handrail, two doors, a framed landscape, linoleum floor."""
    P.fill((198, 226, 214))
    P.vgrad(100, 1560, (206, 232, 220), (170, 206, 194))
    P.rect((-2000, 1250, 3000, 1560), (156, 194, 182), w=0)                      # lower wall
    P.line([(-2000, 1250), (3000, 1250)], (130, 168, 156), 6)
    for x0, num in ((-200, "12"), (980, "14")):                                    # doors
        P.rect((x0 - 16, 760, x0 + 276, 1560), (238, 240, 236), r=6)
        P.rect((x0, 776, x0 + 260, 1560), (214, 182, 140), r=4)
        P.rect((x0 + 30, 820, x0 + 230, 1120), (204, 170, 128), r=6, w=4)
        P.ellipse((x0 + 200, 1190, x0 + 230, 1220), GOLD, w=4)
        P.rect((x0 + 100, 700, x0 + 160, 740), WHITE, r=6, w=4)
        P.text((x0 + 130, 720), num, F_DV, 26, OL)
    P.rect((360, 760, 720, 1000), (150, 104, 66), r=6)                             # framed landscape
    P.rect((378, 778, 702, 982), (170, 214, 240), r=2, w=4)
    P.poly([(378, 982), (470, 880), (560, 960), (640, 890), (702, 950), (702, 982)], (110, 170, 110), w=0)
    P.ellipse((620, 800, 670, 850), (255, 226, 120), w=0)
    P.rect((-2000, 1200, 3000, 1226), (176, 124, 82), r=10)                        # handrail
    for x in range(-150, 1300, 300):
        P.rect((x, 1222, x + 14, 1250), (140, 100, 70), w=0)
    P.rect((-2000, 1560, 3000, 3000), (206, 192, 160), w=0)                      # linoleum
    P.line([(-2000, 1560), (3000, 1560)], OL, OW)
    for k, y in enumerate((1600, 1660, 1740, 1850, 2000)):
        P.line([(-2000, y), (3000, y)], (194, 180, 148), 4 + k)
    P.ellipse((300, 1590, 800, 1640), (226, 214, 186), w=0)                        # floor reflection


def set_zimmer(P):
    """Resident's room: warm walls, window with curtains, a clock, wooden floor."""
    P.fill((242, 224, 192))
    P.vgrad(100, 1560, (246, 230, 200), (226, 202, 166))
    P.rect((640, 700, 940, 1080), (250, 250, 246), r=6)
    P.rect((656, 716, 924, 1064), (176, 216, 244), r=2, w=4)
    P.ellipse((640, 900, 980, 1150), (150, 196, 140), w=0)
    P.line([(790, 716), (790, 1064)], (250, 250, 246), 12)
    P.line([(656, 890), (924, 890)], (250, 250, 246), 12)
    for sx, x in ((-1, 640), (1, 940)):                                             # curtains
        P.poly([(x - sx * 10, 660), (x + sx * 90, 660), (x + sx * 70, 1120), (x - sx * 30, 1120)], (220, 120, 110))
        for k in range(3):
            P.line([(x + sx * (10 + k * 26), 680), (x + sx * (4 + k * 22), 1100)], (196, 98, 92), 5)
    P.rect((560, 640, 1020, 660), (150, 104, 66), r=6)
    P.ellipse((220, 720, 340, 840), WHITE)                                          # wall clock
    P.line([(280, 780), (280, 740)], OL, 6)
    P.line([(280, 780), (310, 790)], OL, 6)
    P.rect((-2000, 1560, 3000, 3000), (170, 120, 80), w=0)
    P.line([(-2000, 1560), (3000, 1560)], OL, OW)
    for x in range(-700, 1800, 160):
        P.line([(x, 1560), (x - 120, 2300)], (150, 102, 66), 6)


def set_table(P):
    """Top view of a wooden table with a lace doily – background of the album close-up."""
    P.fill((150, 100, 64))
    for k in range(-2, 30):
        y = k * 80
        P.line([(-200, y), (400, y + 20), (1300, y - 10)], (136, 88, 56), 8)
        P.line([(-200, y + 36), (600, y + 50), (1300, y + 30)], (162, 112, 74), 4)
    P.ellipse((700, 330, 1000, 560), (244, 236, 220), w=0)                          # doily + coffee cup
    P.ellipse((770, 380, 930, 510), WHITE, w=OW)
    P.ellipse((800, 405, 900, 485), (110, 70, 44), w=OW * 0.6)
    P.ellipse((80, 1270, 330, 1420), (190, 150, 110), w=0)


# ================================================================ shots
CAM_STAND = fit(FLOOR - 1050, FLOOR + 10, 540)
ZS = CAM_STAND[2]


def wx(screen_x):
    return 540 + (screen_x - 540) / ZS


K2, Y2 = wx(330), wx(750)
T3 = (wx(250), wx(540), wx(830))
PINK = (236, 92, 150)


def face_k(T, **kw):
    d = dict(talk_amt=max(talk(T, "kowalski"), talk(T, "kowalski_brauch")), blink=blinking(T, 1))
    d.update(kw)
    return d


def face_y(T, **kw):
    d = dict(talk_amt=talk(T, "kevin"), blink=blinking(T, 2))
    d.update(kw)
    return d


def face_d(T, **kw):
    d = dict(talk_amt=talk(T, "doris"), blink=blinking(T, 3))
    d.update(kw)
    return d


def hang(P, who, k, x, s=1.0, only=None):
    cy = k["cy"]
    for i, sx in enumerate((-1, 1)):
        if only is not None and i != only:
            continue
        arm(P, who, [k["sh"][i], (x + sx * 160 * s, cy + 400 * s), (x + sx * 150 * s, cy + 560 * s)], s,
            hand_angle=90 - sx * 40)


def phone(P, x, y, ang=0, s=1.0, glow=False):
    w, h = 52 * s, 96 * s
    pts = rot([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)], x, y, ang)
    P.poly(pts, PINK)
    sc = rot([(x - w / 2 + 7 * s, y - h / 2 + 10 * s), (x + w / 2 - 7 * s, y - h / 2 + 10 * s),
              (x + w / 2 - 7 * s, y + h / 2 - 14 * s), (x - w / 2 + 7 * s, y + h / 2 - 14 * s)], x, y, ang)
    P.poly(sc, (200, 240, 255) if glow else (40, 44, 60), w=OW * 0.4)


def pocket_phone(P, x, cy, T, ringing=False, s=1.0):
    """Phone sticking out of the cardigan pocket (Kowalski's right side); vibrates and glows while ringing."""
    px, py = x + 76 * s, cy + 440 * s
    jig = math.sin(T * 70) * 5 * s if ringing else 0
    phone(P, px + jig, py - 40 * s, ang=8, s=s, glow=ringing)
    P.rect((px - 50 * s, py - 20 * s, px + 50 * s, py + 60 * s), CARDI_D, r=8 * s, w=OW * 0.7)   # pocket in front
    if ringing:
        for k in range(3):
            ph = ((T * 2.2) + k / 3) % 1
            r = (40 + ph * 110) * s
            col = lerpc((255, 240, 120), (255, 200, 80), ph)
            P.arc((px - r, py - 50 * s - r, px + r, py - 50 * s + r), 200, 340, col, 8 * s * (1 - ph) + 2)
        P.text((px + 120 * s, py - 150 * s + math.sin(T * 6) * 10), "♪", F_DV, 70 * s, (40, 34, 60))


def qmarks(P, x, y, T):
    for k in range(3):
        a = T * 2 + k * 2.1
        P.text((x - k * 30, y - 20 * math.sin(a) + k * 90), "?", F_DV, 72 - k * 10, (50, 60, 120))


def sweat(P, x, y, T):
    yy = y + ((T * 1.5) % 1) * 30
    P.poly([(x, yy - 22), (x + 12, yy), (x, yy + 12), (x - 12, yy)], (150, 210, 245), w=OW * 0.5)


def halo(P, x, y):
    P.ellipse((x - 80, y - 18, x + 80, y + 18), None, ol=GOLD, w=10)


def sh_intro(P, T):
    t0 = sstart("intro")
    lk = math.sin((T - t0) * 2.5)
    k = figure(P, "kowa", K2, arms=None, mouth="o", brows="worried", look=(lk, -0.3), **face_k(T))
    cy = k["cy"]
    sc = math.sin((T - t0) * 10) * 10
    arm(P, "kowa", [k["sh"][1], (K2 + 230, cy + 120), (K2 + 92 + sc, cy - 70)], hand_angle=150)   # scratching head
    hang(P, "kowa", k, K2, only=0)
    qmarks(P, K2 - 150, cy - 60, T)
    y = figure(P, "you", Y2, arms=None, mouth="smile", brows="normal", look=(-0.7, 0.1), **face_y(T))
    cy = y["cy"]
    g = 0.5 + 0.5 * math.sin((T - t0) * 2.2)
    arm(P, "you", [y["sh"][0], (Y2 - 210, cy + 380), (Y2 - 230 - 30 * g, cy + 320 - 30 * g)], hand_angle=100)
    hang(P, "you", y, Y2, only=1)


def sh_gut(P, T):
    t0 = sstart("gut")
    x = 540
    k = figure(P, "kowa", x, arms=None, mouth="grin", brows="cheeky", look=(0.8, 0.1), blink=blinking(T, 1))
    cy = k["cy"]
    p = ease(clamp01((T - t0 - 0.3) / 1.0))                  # slips the pink phone into his pocket
    px, py = lerp(x + 230, x + 76, p), lerp(cy + 250, cy + 400, p)
    if p < 0.98:
        phone(P, px, py, ang=lerp(-20, 8, p), s=1.3)
        if p < 0.4:
            sparkle(P, px + 50, py - 60, 22)
    pocket_phone(P, x, cy, T) if p >= 0.98 else P.rect((x + 26, cy + 420, x + 126, cy + 500), CARDI_D, r=8, w=OW * 0.7)
    arm(P, "kowa", [k["sh"][1], (x + 240, cy + 330), (px + 10, py + 30)], hand_angle=120)
    arm(P, "kowa", [k["sh"][0], (x - 236, cy + 340), (x - 168, cy + 470)], hand_angle=180)   # other hand on the hip


def three(P, T, doris_in=None, look_pocket=False, ringing=False):
    s = 0.85
    xs = T3
    lp = (0.6, 0.9) if look_pocket else None
    y = figure(P, "you", xs[0], s, arms=None, mouth="o" if (look_pocket or doris_in is not None) else "smile",
               eyes="wide" if look_pocket else "open", brows="up", look=lp or (0.6, 0), **face_y(T))
    hang(P, "you", y, xs[0], s)
    k = figure(P, "kowa", xs[1], s, arms=None, mouth="smile", brows="up" if look_pocket else "normal",
               look=(0, -0.6) if look_pocket else (0.7, 0), **face_k(T, blink=False if look_pocket else blinking(T, 1)))
    hang(P, "kowa", k, xs[1], s)
    pocket_phone(P, xs[1], k["cy"], T, ringing=ringing, s=s)
    if look_pocket:
        sweat(P, xs[1] + 90 * s, k["cy"] - 60 * s, T)
    dx = xs[2]
    bob = 0
    if doris_in is not None:
        walk = ease_out((T - doris_in) / 0.6)
        dx = lerp(wx(1250), xs[2], walk)
        bob = abs(math.sin((T - doris_in) * 12)) * 16 * (1 - walk)
    d = figure(P, "doris", dx, s, arms=None, floor=FLOOR - bob, mouth="o" if look_pocket else "sad",
               eyes="wide" if look_pocket else "open", brows="up" if look_pocket else "worried",
               look=(-0.6, 0.9) if look_pocket else (-0.8, 0), **face_d(T))
    cy = d["cy"]
    if doris_in is not None:
        sweat(P, dx - 90 * s, cy - 70 * s, T)
        for i, sx in enumerate((-1, 1)):                     # arms up in panic
            arm(P, "doris", [d["sh"][i], (dx + sx * 220 * s, cy + 250 * s), (dx + sx * 150 * s, cy + 60 * s)], s, hand_angle=90)
    else:
        hang(P, "doris", d, dx, s)


def sh_doris(P, T):
    three(P, T, doris_in=sstart("doris"))


def sh_unschuld(P, T):
    t0 = sstart("unschuld")
    k = figure(P, "kowa", K2, arms=None, mouth="smile", brows="up", look=(0.2, -0.9), **face_k(T))
    cy = k["cy"]
    halo(P, K2, cy - 150 + math.sin(T * 3) * 6)
    sh = ease_out((T - t0 - 0.2) / 0.3)
    for i, sx in enumerate((-1, 1)):                         # innocent shrug, palms up
        arm(P, "kowa", [k["sh"][i], (K2 + sx * 230, cy + 400), (K2 + sx * lerp(150, 220, sh), cy + lerp(560, 330, sh))],
            hand_angle=90)
    pocket_phone(P, K2, cy, T)
    d = figure(P, "doris", Y2, arms=None, mouth="sad", brows="angry", look=(-0.8, 0), **face_d(T))
    cy = d["cy"]
    for i, sx in enumerate((-1, 1)):                         # hands on the hips, suspicious
        arm(P, "doris", [d["sh"][i], (Y2 + sx * 236, cy + 340), (Y2 + sx * 168, cy + 470)], hand_angle=90 - sx * 90)


CAM_POCKET = (T3[1] + 76 * 0.85, (FLOOR - 900 * 0.85) + 380 * 0.85, 2.2)


def sh_klingel(P, T):
    three(P, T, look_pocket=True, ringing=True)


def sh_herz(P, T):
    figure(P, "kowa", 540, mouth="neutral", eyes="open", brows="cheeky", look=(0, 0), **face_k(T, blink=False))
    for k in range(2):                                       # it keeps ringing below the frame
        ph = ((T * 1.4) + k / 2) % 1
        P.text((540 + 150 + k * 40, (FLOOR - 900) + 470 - ph * 160), "♪", F_DV, 40, (40, 34, 60))


def sh_fluester(P, T):
    y = figure(P, "you", 540, arms=None, mouth="smile", brows="cheeky", look=(-0.7, 0.1), **face_y(T))
    cy = y["cy"]
    arm(P, "you", [y["sh"][1], (540 + 210, cy + 300), (540 + 70, cy + 80)], hand_angle=150)   # hand beside the mouth
    hang(P, "you", y, 540, only=0)


CAM_FL = (540, (FLOOR - 900) + (SAFE_CY - 700) / 1.7, 1.7)


def sh_ende(P, T):
    t0 = sstart("ende")
    k = figure(P, "kowa", K2, arms=None, mouth="grin", eyes="happy", brows="up", look=(0, 0), **face_k(T))
    cy = k["cy"]
    arm(P, "kowa", [k["sh"][1], (K2 + 230, cy + 160), (K2 + 98, cy + 10)], hand_angle=150)    # on Doris' phone
    phone(P, K2 + 92, cy - 10, ang=-15, s=1.1)
    wv = math.sin((T - t0) * 8) * 34
    arm(P, "kowa", [k["sh"][0], (K2 - 230, cy + 220), (K2 - 210 + wv, cy - 10)], hand_angle=90)
    y = figure(P, "you", Y2, arms=None, mouth="smile", look=(0, 0), **face_y(T))
    cy = y["cy"]
    wv = math.sin((T - t0) * 8 + 1.3) * 34
    arm(P, "you", [y["sh"][1], (Y2 + 230, cy + 220), (Y2 + 210 + wv, cy - 10)], hand_angle=90)
    hang(P, "you", y, Y2, only=0)


CU_Z = 2.4
CAM_CU = (540, (FLOOR - 900) + (SAFE_CY - 800) / CU_Z, CU_Z)
WARM = (760, 520, 1100, 0.35, (255, 230, 180))
SHOTS = {
    "intro": (set_flur, sh_intro, CAM_STAND, ((255, 236, 200), 0.06), WARM),
    "gut": (set_flur, sh_gut, CAM_STAND, ((255, 226, 190), 0.08), (560, 600, 900, 0.40, (255, 230, 180))),
    "doris": (set_flur, sh_doris, CAM_STAND, ((255, 236, 200), 0.06), WARM),
    "unschuld": (set_flur, sh_unschuld, CAM_STAND, ((255, 236, 200), 0.06), (330, 480, 700, 0.45, (255, 240, 200))),
    "klingel": (set_flur, sh_klingel, CAM_STAND, ((230, 220, 255), 0.08), (540, 900, 700, 0.40, (255, 240, 160))),
    "herz": (set_flur, sh_herz, CAM_CU, ((255, 230, 190), 0.08), (600, 600, 900, 0.40, (255, 230, 180))),
    "fluester": (set_flur, sh_fluester, CAM_FL, ((255, 236, 200), 0.06), WARM),
    "ende": (set_flur, sh_ende, CAM_STAND, ((255, 236, 200), 0.06), WARM),
}


# ================================================================ compositing
@lru_cache(maxsize=1)
def vignette():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.6)) ** 2)
    return (1 - 0.4 * np.clip(d - 0.6, 0, 1) ** 1.4)[..., None]


_SET_CACHE = {}
BLUR = {"herz": 6.5, "fluester": 5.0}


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
    NOW[0] = T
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
    set_fn, fn, cam, grade, light = SHOTS[key]
    bg = render_set(key, set_fn, cam)
    return composite(bg, render_fg(fn, cam, T), light, grade)


def finish(a, n):
    a = tone(bloom(a)) * vignette()
    return a + grain(0) * 0.7   # static fine grain: keeps the file small


CAL = {}


def calendar(im, key, T):
    """Tear-off calendar, top left inside the safe zone (x 170–370, y 450–650), pops in at the cut."""
    day, num = CAL[key]
    p = ease_out((T - sstart(key)) / 0.18)
    sc = 0.7 + 0.3 * p
    cx, cy, w, h = 270, 550, 200 * sc, 200 * sc
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((cx - w / 2 + 6, cy - h / 2 + 8, cx + w / 2 + 6, cy + h / 2 + 8), radius=14, fill=(0, 0, 0, 90))
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=14, fill=WHITE, outline=(0, 0, 0), width=5)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 62 * sc), radius=14, fill=RED, outline=(0, 0, 0), width=5)
    size = 34 * sc
    while font(F_DV, size).getlength(day) > w - 22:
        size -= 1
    d.text((cx, cy - h / 2 + 32 * sc), day, font=font(F_DV, size), fill=WHITE, anchor="mm")
    d.text((cx, cy + 34 * sc), num, font=font(F_DV, 100 * sc), fill=OL, anchor="mm")
    for k in range(3):
        x = cx - w / 2 + w * (0.25 + 0.25 * k)
        d.ellipse((x - 7, cy - h / 2 - 9, x + 7, cy - h / 2 + 5), fill=(60, 60, 70))


HOOK_END = 2.3


def overlays(im, T):
    key = KEYS[max(k for k in range(len(KEYS)) if VIS0[k] <= T)]
    if T < HOOK_END:
        pill2(im, HOOK, TITLE_Y, size=56, fill=YELLOW)
    elif key == "ende":
        pill2(im, CTA, TITLE_Y, size=54, fill=YELLOW)
    else:
        pill2(im, TITLE, TITLE_Y, size=54)
    if key in CAL:
        calendar(im, key, T)
    if key == "doris" and T > sstart("doris") + 0.5:
        sticker(im, "Schon das fünfte Mal diese Woche!", 455, T - sstart("doris") - 0.5)
    draw_captions(im, T)


def sticker(im, text, y, t):
    """Red tilted label that pops in."""
    p = ease_out(t / 0.18)
    size = 44
    f = font(F_DV, size)
    while f.getlength(text) > SAFE_X1 - SAFE_X0 - 80:
        size -= 2
        f = font(F_DV, size)
    tw = f.getlength(text)
    w, h = int(tw + 50), int(size * 1.7)
    lay = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((10, 10, w + 10, h + 10), radius=16, fill=(214, 40, 56), outline=(0, 0, 0), width=5)
    d.text((w / 2 + 10, h / 2 + 10), text, font=f, fill=WHITE, anchor="mm")
    sc = 0.6 + 0.4 * p
    lay = lay.resize((max(1, int(lay.width * sc)), max(1, int(lay.height * sc))), Image.LANCZOS).rotate(-3, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(lay, (int(SAFE_CX - lay.width / 2), int(y - lay.height / 2)))


def frame(n):
    T = n / FPS
    i = max(k for k in range(len(KEYS)) if VIS0[k] <= T)
    a = finish(render_scene(KEYS[i], T), n)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    overlays(im, T)
    return im.convert("RGB").tobytes()


# ================================================================ audio
def load_mp3(path, speed=1.0):
    af = ["-af", f"atempo={speed}"] if speed != 1.0 else []
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), *af, "-f", "f32le", "-ac", "1",
                                   "-ar", str(SR), "-"])
    return np.frombuffer(raw, np.float32).copy()


def bandpass(v, lo, hi):
    L = 1 << int(np.ceil(np.log2(len(v) + 1)))
    F = np.fft.rfft(v, L)
    f = np.fft.rfftfreq(L, 1 / SR)
    m = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(F * m, L)[:len(v)].astype(np.float32)


RNG = np.random.default_rng(7)


def whoosh(dur=0.5, lo=300, hi=2500, amp=0.25):
    n = int(dur * SR)
    t = np.arange(n) / SR
    v = bandpass(RNG.standard_normal(n).astype(np.float32), lo, hi)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    return (v / (np.abs(v).max() + 1e-6) * env * amp).astype(np.float32)


def rustle(dur=0.38, amp=0.22):
    n = int(dur * SR)
    t = np.arange(n) / SR
    v = bandpass(RNG.standard_normal(n).astype(np.float32), 1800, 9000)
    crackle = np.repeat(RNG.uniform(0.2, 1.0, n // 220 + 1), 220)[:n]
    env = np.minimum(1, t / 0.03) * np.exp(-t * 5)
    return (v / (np.abs(v).max() + 1e-6) * crackle * env * amp).astype(np.float32)


def make_audio():
    n = int(TOTAL * SR) + SR
    voice = np.zeros(n, np.float32)
    cache = {}
    for s in SEGS:
        f = VOICE / TAKES[s["spk"]]["file"]
        if not f.exists():
            sys.exit(f"missing voice take {f} – download it first (see assets/demenz/voice/takes.json)")
        if f not in cache:
            cache[f] = load_mp3(f, SPEED)
        v = cache[f][int(s["cs"] / SPEED * SR):int(s["ce"] / SPEED * SR)]
        env = np.minimum(1, np.minimum(np.arange(len(v)), np.arange(len(v))[::-1]) / (0.03 * SR))
        a = int(s["g0"] * SR)
        voice[a:a + len(v)] += v * env
    voice /= max(1e-6, np.sqrt((voice ** 2).mean()) / 0.09)
    fx = np.zeros(n, np.float32)

    def put(t, sig):
        a = int(t * SR)
        e = min(n, a + len(sig))
        if e > a:
            fx[a:e] += sig[:e - a]

    t_ring0, t_ring1 = sstart("klingel") + 0.05, VIS0[KEYS.index("herz") + 1]
    tt = np.arange(int((t_ring1 - t_ring0) * SR)) / SR
    on = ((tt % 1.4) < 0.9).astype(np.float32)                 # classic double-tone ring: on 0.9 s, off 0.5 s
    trill = np.where((tt * 22) % 1 < 0.5, 1.0, 0.0)
    sig = (np.sin(2 * np.pi * 1320 * tt) * trill + np.sin(2 * np.pi * 1760 * tt) * (1 - trill)) * on
    sig *= np.where(tt < sstart("herz") - t_ring0, 0.16, 0.07)  # quieter under Kowalski's line
    put(t_ring0, sig.astype(np.float32))
    mix = voice + fx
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
        for b in BLOCKS:
            print(f"  {b['t0']:6.2f}-{b['t1']:6.2f} [{b['spk']}] {' '.join(w[2] for w in b['words'])}")
        print("total", round(TOTAL, 2))
        return
    if len(sys.argv) > 1 and sys.argv[1] == "audio":   # only rebuild the sound track, keep the picture
        wav = make_audio()
        tmp = OUTFILE.with_suffix(".tmp.mp4")
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", str(OUTFILE), "-i", str(wav), "-map", "0:v",
                               "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                               "-movflags", "+faststart", str(tmp)])
        tmp.replace(OUTFILE)
        print("audio replaced ->", OUTFILE)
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
