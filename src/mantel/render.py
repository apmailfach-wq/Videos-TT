"""Render mantel-video.mp4 (1080x1920, 30 fps): Der Mantel – Lottoschein im Mantel für 12 €.

Flacher 2D-Cartoon mit dicken Konturen. Produktionsregeln:
  * Safe Zone x 108–972, y 230–1536; rechter Streifen x 900–1080, y 900–1500 ohne Gesichter/Text
  * harte Schnitte, Standard = ganze Figuren, Details nur kurz
  * Untertitel Wort für Wort, aktuelles Wort gelb, Sprecherfarbe, Punch-Wörter größer + gelb
  * Stimmen: ElevenLabs eleven_v4 (assets/mantel/voice/takes.json); keine Musik, keine Geräusche
    (Musik kommt in TikTok dazu)

    python3 render.py                  # -> ../../mantel-video.mp4
    python3 render.py info             # Zeitplan + Untertitelblöcke
    python3 render.py preview 2 10     # Standbilder -> build/mantel/stills/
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
BUILD = ROOT / "build" / "mantel"
VOICE = ROOT / "assets" / "mantel" / "voice"
FONTS = ROOT / "fonts"
OUTFILE = ROOT / os.environ.get("VIDEO_OUT", "mantel-video.mp4")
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
        "kowa": (232, 196, 174), "kowy": (236, 196, 166), "sabine": (240, 200, 172), "rock": (230, 190, 160), "doris": (244, 206, 180),
        "du": (238, 198, 164), "oma": (236, 204, 186), "kid": (246, 210, 180)}
HAIR_Y = (52, 40, 40)
GREEN, GREEN_D = (62, 146, 96), (44, 112, 72)
SWEAT, SWEAT_D = (112, 100, 92), (92, 82, 76)
COAT = (40, 40, 48)
PANTS = {"you": (58, 70, 112), "weber": (112, 92, 72), "thomas": (30, 30, 36), "kowa": (92, 92, 104),
         "sabine": (64, 56, 84), "doris": (236, 240, 246), "du": (46, 50, 64), "oma": (84, 78, 92), "kid": (70, 100, 160)}
CARDI, CARDI_D = (164, 66, 70), (128, 46, 54)
BLOUSE = (236, 150, 120)
PARKA, PARKA_D = (52, 92, 118), (38, 70, 92)
LILA, LILA_D = (150, 110, 170), (118, 82, 140)
PINKS = (236, 124, 160)
WOOL, WOOL_D = (112, 114, 122), (92, 94, 102)
NURSE = (150, 200, 236)
OLD = ("weber", "kowa", "oma")   # old men: glasses, wrinkles, thin grey hair
SHOE = (46, 38, 40)
GOLD = (226, 178, 62)
WHITE = (255, 255, 255)
PAPER = (252, 248, 236)
INKB = (34, 46, 96)
RED = (214, 58, 64)
SNOW = (238, 243, 250)
TEAR = (120, 190, 240)
YELLOW = (255, 214, 50)
SPEAKER_COL = {"erzaehler": (255, 255, 255), "erzaehler_hook": (255, 255, 255), "oma": (255, 196, 150), "kevin": (255, 255, 255), "kowalski": (160, 214, 255), "doris": (255, 190, 220), "kevin_nie": (255, 255, 255), "kowalski_brauch": (160, 214, 255)}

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
                 for w in TAKES[spk]["words"] if cs <= w["start"] and w["end"] <= ce + 0.02 and w["text"] != "–"]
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
        "weber": ((206, 206, 210), (168, 168, 176), (236, 236, 240)),
        "du": ((70, 52, 42), (40, 28, 24), (120, 96, 80)),
        "oma": ((222, 222, 228), (176, 176, 186), (246, 246, 250)),
        "kid": ((150, 96, 52), (104, 64, 34), (196, 140, 90))}


NOW = [0.0]   # current time, for small involuntary movements (trembling lips, glistening eyes)


def hair(P, who, cx, cy, s):
    """Natural hair: irregular outline with tufts, uneven fringe, strand lines and a highlight."""
    S = lambda v: v * s  # noqa: E731
    base, dark, light = HAIR[who]
    rnd = random.Random({"you": 11, "thomas": 23, "weber": 37}.get(who, 5))
    rx, ry = 88, 114
    if who == "oma":   # bun on top of the head
        P.ellipse((cx - S(52), cy - S(ry + 66), cx + S(52), cy - S(ry - 18)), base, ol=dark, w=OW * 0.6)
        P.arc((cx - S(36), cy - S(ry + 52), cx + S(30), cy - S(ry - 8)), 200, 300, light, S(5))
    if who == "kid":   # two pigtails with red hair ties
        for sx in (-1, 1):
            P.ellipse((cx + sx * S(118) - S(34), cy - S(20), cx + sx * S(118) + S(34), cy + S(110)), base, ol=dark, w=OW * 0.6)
            P.ellipse((cx + sx * S(98) - S(12), cy - S(30), cx + sx * S(98) + S(12), cy - S(6)), RED, w=OW * 0.5)
    if who in OLD and who != "oma":   # bald top, thin grey hair at the sides and back, a few long strands across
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
    vol = 16 if who in ("you", "du") else 10
    outer = []
    for k in range(25):                                # outer silhouette with small tufts
        a = math.radians(170 + k * 200 / 24)
        r = 1 + (vol + rnd.uniform(0, 9) + (7 if k % 3 == 0 else 0)) / rx
        outer.append((cx + math.cos(a) * S(rx) * r, cy + math.sin(a) * S(ry) * min(r, 1.12)))
    side = 0 if who in ("you", "du") else -24
    outer[0] = (cx - S(rx + 4), cy + S(side + 12))
    outer[-1] = (cx + S(rx + 4), cy + S(side + 12))
    line = [(cx + S(rx - 6), cy + S(side)), (cx + S(rx - 14), cy + S(ry * top + 10))]
    n = 9
    for k in range(n + 1):                             # uneven fringe, strands pointing down
        x = cx + S(rx - 22) - k * S(2 * (rx - 22)) / n
        dip = rnd.uniform(14, 30) if who in ("you", "du") else rnd.uniform(4, 10)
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
    cloth = {"you": GREEN, "weber": SWEAT, "thomas": COAT, "kowa": CARDI, "sabine": BLOUSE, "doris": NURSE,
             "du": PARKA, "oma": LILA, "kid": PINKS}[who]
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
    elif who == "du":   # winter parka: zip, collar, two pockets
        P.poly([(cx - S(60), cy + S(126)), (cx + S(60), cy + S(126)), (cx + S(70), cy + S(176)), (cx - S(70), cy + S(176))],
               PARKA_D, w=o * 0.7)
        P.line([(cx, cy + S(176)), (cx, bottom)], (30, 44, 58), o * 0.8)
        for sx in (-1, 1):
            P.rect((cx + sx * S(40) - S(44) + sx * S(30), cy + S(400), cx + sx * S(40) + S(44) + sx * S(30), cy + S(470)),
                   PARKA_D, r=S(8), w=o * 0.6)
    elif who == "oma":   # lilac cardigan over a white blouse, brooch
        P.poly([(cx - S(48), cy + S(140)), (cx + S(48), cy + S(140)), (cx + S(26), cy + S(290)), (cx - S(26), cy + S(290))],
               (246, 244, 240), w=o * 0.8)
        for sx in (-1, 1):
            P.poly([(cx + sx * S(48), cy + S(140)), (cx + sx * S(20), cy + S(140)), (cx + sx * S(6), cy + S(320)),
                    (cx + sx * S(18), bottom)], LILA_D, w=o * 0.6)
        P.ellipse((cx - S(16), cy + S(176), cx + S(16), cy + S(206)), GOLD, w=o * 0.5)
        for k in range(3):
            by = cy + S(370) + k * S(55)
            P.ellipse((cx + S(14) - S(8), by - S(8), cx + S(14) + S(8), by + S(8)), (236, 226, 236), w=o * 0.5)
    elif who == "kid":   # pink jumper with a heart
        hx, hy = cx, cy + S(330)
        P.poly([(hx, hy + S(40)), (hx - S(44), hy), (hx - S(40), hy - S(26)), (hx - S(20), hy - S(34)), (hx, hy - S(18)),
                (hx + S(20), hy - S(34)), (hx + S(40), hy - S(26)), (hx + S(44), hy)], WHITE, w=o * 0.6)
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
    sleeve = {"you": GREEN, "weber": SWEAT, "thomas": COAT, "kowa": CARDI, "sabine": BLOUSE, "doris": NURSE,
              "du": PARKA, "oma": LILA, "kid": PINKS}[who]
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
def sparkle(P, x, y, r, col=(255, 240, 160)):
    pts = []
    for k in range(8):
        a = math.radians(k * 45)
        rr = r if k % 2 == 0 else r * 0.32
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    P.poly(pts, col, w=OW * 0.5)


def heart(P, x, y, r, col=RED, w=OW * 0.6):
    pts = []
    for k in range(40):
        t = 2 * math.pi * k / 40
        pts.append((x + r * 16 * math.sin(t) ** 3 / 16, y - r * (13 * math.cos(t) - 5 * math.cos(2 * t)
                                                                    - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16))
    P.poly(pts, col, w=w)


WIN = (3, 11, 19, 27, 38, 45)


@lru_cache(maxsize=64)
def ticket_img(wpx, marks=0):
    """Lotto slip (crumpled paper) as an RGBA layer, wpx wide; `marks` = glowing circles behind the crosses."""
    hpx = int(wpx * 0.6)
    pad = int(wpx * 0.04)
    im = Image.new("RGBA", (wpx + 2 * pad, hpx + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = max(2, int(wpx * 0.01))
    x0, y0, x1, y1 = pad, pad, pad + wpx, pad + hpx
    d.rounded_rectangle((x0, y0, x1, y1), radius=wpx * 0.02, fill=(252, 248, 232), outline=OL, width=lw)
    rnd = random.Random(4)
    for _ in range(5):   # crumple creases
        a, b = (x0 + rnd.uniform(0, wpx), y0), (x0 + rnd.uniform(0, wpx), y1)
        d.line([a, b], fill=(226, 220, 200), width=max(1, lw // 2))
    d.rounded_rectangle((x0, y0, x1, y0 + hpx * 0.2), radius=wpx * 0.02, fill=(214, 44, 52), outline=OL, width=lw)
    d.text(((x0 + x1) / 2, y0 + hpx * 0.1), "LOTTO 6aus49", font=font(F_DV, hpx * 0.12), fill=WHITE, anchor="mm")
    gx0, gy0, gw, gh = x0 + wpx * 0.05, y0 + hpx * 0.26, wpx * 0.56, hpx * 0.68
    cw, ch = gw / 7, gh / 7
    fn = font(F_DV, ch * 0.42)
    for n in range(1, 50):
        r, c = (n - 1) // 7, (n - 1) % 7
        bx, by = gx0 + c * cw, gy0 + r * ch
        cx, cy = bx + cw / 2, by + ch / 2
        if n in WIN and WIN.index(n) < marks:
            d.ellipse((cx - cw * 0.62, cy - ch * 0.62, cx + cw * 0.62, cy + ch * 0.62), fill=(255, 214, 50))
        d.rectangle((bx + cw * 0.1, by + ch * 0.1, bx + cw * 0.9, by + ch * 0.9), outline=(214, 90, 90), width=max(1, lw // 2))
        d.text((cx, cy), str(n), font=fn, fill=(200, 70, 70), anchor="mm")
        if n in WIN:
            k = cw * 0.36
            for s in (1, -1):
                d.line([(cx - k, cy - s * k), (cx + k, cy + s * k)], fill=INKB, width=max(2, int(lw * 1.3)))
    tx = x0 + wpx * 0.8
    for k, (t, sz) in enumerate((("Ziehung", 0.06), ("Sa 19.12.", 0.075), ("Spielschein", 0.05),
                                 ("Einsatz 1,20 €", 0.05))):
        d.text((tx, y0 + hpx * (0.32 + k * 0.11)), t, font=font(F_DV, hpx * sz), fill=OL, anchor="mm")
    for k in range(26):   # barcode
        bx = x0 + wpx * 0.67 + k * wpx * 0.0105
        d.rectangle((bx, y0 + hpx * 0.78, bx + wpx * (0.004 if k % 3 else 0.007), y0 + hpx * 0.92), fill=OL)
    return im


def ticket(P, x, y, ww, ang=0, marks=0):
    P.paste(ticket_img(max(8, int(ww * P.z * SS)), marks), (x, y), ang)


@lru_cache(maxsize=16)
def stamp_img(wpx, text="ANONYM"):
    hpx = int(wpx * 0.32)
    im = Image.new("RGBA", (wpx + 8, hpx + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = max(3, int(wpx * 0.03))
    d.rounded_rectangle((4, 4, wpx + 4, hpx + 4), radius=hpx * 0.18, outline=(214, 40, 56, 235), width=lw)
    size = hpx * 0.62
    while font(F_DV, size).getlength(text) > wpx * 0.86:
        size -= 1
    d.text((wpx / 2 + 4, hpx / 2 + 4), text, font=font(F_DV, size), fill=(214, 40, 56, 235), anchor="mm")
    return im


def coat(P, hx, hy, s=1.0, tag=True):
    """Grey wool coat on a hanger, hanging from the point (hx, hy); price tag 12 €."""
    S = lambda v: v * s  # noqa: E731
    P.arc((hx - S(16), hy - S(30), hx + S(16), hy + S(4)), 180, 30, (90, 90, 96), S(7))   # hook
    P.line([(hx - S(150), hy + S(46)), (hx, hy), (hx + S(150), hy + S(46))], (150, 100, 60), S(10))
    for sx in (-1, 1):   # sleeves
        P.poly([(hx + sx * S(150), hy + S(46)), (hx + sx * S(176), hy + S(80)), (hx + sx * S(190), hy + S(440)),
                (hx + sx * S(140), hy + S(446)), (hx + sx * S(124), hy + S(110))], WOOL_D)
    P.poly([(hx - S(150), hy + S(44)), (hx + S(150), hy + S(44)), (hx + S(160), hy + S(600)), (hx - S(160), hy + S(600))], WOOL)
    for sx in (-1, 1):   # lapels
        P.poly([(hx + sx * S(26), hy + S(44)), (hx + sx * S(96), hy + S(44)), (hx + sx * S(60), hy + S(170)),
                (hx + sx * S(8), hy + S(250))], WOOL_D, w=OW * 0.7)
    P.poly([(hx - S(26), hy + S(44)), (hx + S(26), hy + S(44)), (hx, hy + S(150))], (70, 60, 70), w=OW * 0.6)   # lining
    for k in range(3):
        by = hy + S(300) + k * S(90)
        P.ellipse((hx + S(30) - S(11), by - S(11), hx + S(30) + S(11), by + S(11)), (60, 60, 66), w=OW * 0.5)
    for sx in (-1, 1):
        P.line([(hx + sx * S(70), hy + S(420)), (hx + sx * S(124), hy + S(420))], (80, 82, 90), S(6))   # pocket flaps
    if tag:
        tx, ty = hx + S(120), hy + S(150)
        P.line([(hx + S(90), hy + S(60)), (tx, ty - S(40))], (240, 240, 240), S(3))
        P.poly([(tx - S(40), ty - S(30)), (tx, ty - S(52)), (tx + S(40), ty - S(30)), (tx + S(40), ty + S(44)),
                (tx - S(40), ty + S(44))], (255, 248, 210), w=OW * 0.6)
        P.text((tx, ty + S(8)), "12 €", F_DV, S(28), RED)


def coat_bundle(P, x, y, s=1.0):
    """Grey coat draped over the forearms: soft roll on top, hanging flaps with folds, one sleeve, buttons."""
    S = lambda v: v * s  # noqa: E731
    P.poly([(x - S(170), y), (x + S(170), y - S(10)), (x + S(182), y + S(150)), (x + S(130), y + S(290)),
            (x + S(60), y + S(262)), (x - S(10), y + S(300)), (x - S(90), y + S(266)), (x - S(160), y + S(292)),
            (x - S(186), y + S(140))], WOOL_D)
    for x0, x1 in ((-100, -120), (20, 10), (110, 124)):
        P.line([(x + S(x0), y + S(50)), (x + S(x1), y + S(250))], (80, 82, 90), S(5))
    for k in range(2):
        P.ellipse((x - S(60) - S(10), y + S(130) + k * S(80) - S(10), x - S(60) + S(10), y + S(130) + k * S(80) + S(10)),
                  (60, 60, 66), w=OW * 0.5)
    P.poly([(x + S(120), y + S(10)), (x + S(196), y + S(30)), (x + S(214), y + S(330)), (x + S(150), y + S(334))], WOOL)
    P.line([(x + S(152), y + S(300)), (x + S(212), y + S(296))], (80, 82, 90), S(5))
    pts = [(x + math.cos(math.radians(a)) * S(196), y - S(10) + math.sin(math.radians(a)) * S(48)) for a in range(0, 360, 15)]
    P.poly(pts, WOOL)
    P.arc((x - S(150), y - S(40), x + S(120), y + S(30)), 200, 330, (92, 94, 102), S(5))
    P.poly([(x - S(196), y - S(10)), (x - S(140), y - S(50)), (x - S(120), y + S(20))], WOOL_D, w=OW * 0.7)


def coins(P, x, y, n, s=1.0):
    for k in range(n):
        cx = x + (k % 4) * 40 * s
        cy = y - (k // 4) * 10 * s
        P.ellipse((cx - 18 * s, cy - 8 * s, cx + 18 * s, cy + 8 * s), GOLD if k % 3 else (200, 200, 206), w=OW * 0.5)


def wool_bg(P, col=WOOL):
    """Herringbone wool texture filling the canvas (world = screen at z = 1)."""
    P.fill(col)
    dark = tuple(c - 14 for c in col)
    for y in range(-40, 2000, 44):
        for x in range(-40, 1200, 60):
            d = 1 if (x // 60) % 2 else -1
            P.line([(x, y), (x + 30, y + d * 22)], dark, 4)


# ================================================================ sets (backgrounds)
def set_laden(P):
    """Sozialkaufhaus: warm wall, sign, fairy lights, snowy window, clothes racks, wooden floor."""
    P.fill((236, 214, 178))
    P.vgrad(300, 1700, (240, 220, 186), (214, 186, 146))
    P.rect((330, 780, 750, 1180), (250, 250, 246), r=8)                       # window with snow
    P.rect((346, 796, 734, 1164), (60, 80, 130), r=4, w=4)
    P.poly([(346, 1164), (346, 1090), (500, 1060), (620, 1080), (734, 1050), (734, 1164)], SNOW, w=0)
    rnd = random.Random(9)
    for _ in range(40):
        fx, fy = rnd.uniform(356, 724), rnd.uniform(806, 1080)
        r = rnd.uniform(3, 7)
        P.ellipse((fx - r, fy - r, fx + r, fy + r), WHITE, w=0)
    P.line([(540, 796), (540, 1164)], (250, 250, 246), 10)
    P.rect((280, 600, 800, 700), (60, 110, 80), r=14)                          # shop sign
    P.text((540, 650), "SOZIALKAUFHAUS", F_DV, 46, (255, 240, 200))
    pts = [(-200 + k * 40, 740 + 40 * math.sin(k * 0.35) ** 2) for k in range(40)]   # fairy lights
    P.line(pts, (60, 60, 50), 4)
    for k, (x, y) in enumerate(pts[::2]):
        c = ((255, 90, 90), (255, 220, 80), (110, 200, 120), (110, 170, 255))[k % 4]
        P.ellipse((x - 9, y + 2, x + 9, y + 24), c, w=3)
    for x0, x1 in ((-260, 250), (860, 1400)):                                   # clothes racks
        P.line([(x0, 900), (x1, 900)], (120, 120, 130), 12)
        for k, x in enumerate(range(x0 + 30, x1 - 20, 62)):
            c = ((170, 70, 70), (70, 110, 160), (220, 190, 120), (90, 140, 100), (150, 110, 170))[k % 5]
            P.line([(x + 20, 890), (x + 20, 912)], (90, 90, 96), 4)
            P.poly([(x - 6, 912), (x + 46, 912), (x + 54, 1320 - (k % 3) * 60), (x - 14, 1320 - (k % 3) * 60)], c, w=4)
        for x in (x0 + 10, x1 - 10):
            P.rect((x - 8, 900, x + 8, 1700), (120, 120, 130), w=4)
    P.rect((-2000, 1700, 3000, 3200), (178, 128, 86), w=0)
    P.line([(-2000, 1700), (3000, 1700)], OL, OW)
    for x in range(-700, 1800, 160):
        P.line([(x, 1700), (x - 140, 2400)], (156, 108, 70), 6)


def set_kasse(P):
    set_laden(P)
    P.rect((640, 1180, 1500, 1700), (150, 96, 60), r=8)                       # counter
    P.rect((620, 1150, 1520, 1196), (196, 140, 90), r=8)
    P.rect((820, 980, 1040, 1150), (70, 74, 84), r=12)                         # cash register
    P.rect((850, 1000, 1010, 1060), (150, 220, 160), r=6, w=4)
    P.text((930, 1030), "12,00", F_DV, 34, (20, 60, 30))
    for k in range(6):
        P.rect((852 + (k % 3) * 54, 1080 + (k // 3) * 30, 896 + (k % 3) * 54, 1102 + (k // 3) * 30), (220, 220, 226), r=4, w=3)


def set_kueche(P):
    P.fill((246, 186, 112))
    P.vgrad(300, 1700, (252, 198, 128), (236, 150, 82))
    for x in range(-700, 1800, 110):
        P.rect((x, 300, x + 40, 1700), (246, 184, 112), w=0)
    P.rect((640, 700, 940, 1000), (40, 50, 90), r=10)                           # dark winter window
    P.ellipse((820, 740, 880, 800), (250, 246, 220), w=0)
    P.line([(790, 700), (790, 1000)], OL, 10)
    P.line([(640, 850), (940, 850)], OL, 10)
    P.rect((380, 700, 560, 860), (150, 96, 60), r=8)                            # photo: parent + daughter
    P.rect((398, 718, 542, 842), (255, 236, 200), r=4, w=5)
    P.ellipse((420, 742, 460, 782), SKIN["du"], w=4)
    P.rect((414, 780, 466, 842), PARKA, r=10, w=4)
    P.ellipse((488, 772, 516, 800), SKIN["kid"], w=4)
    P.rect((482, 798, 522, 842), PINKS, r=10, w=4)
    P.rect((-2000, 1700, 3000, 3000), (176, 112, 70), w=0)
    P.line([(-2000, 1700), (3000, 1700)], OL, OW)
    for x in range(-700, 1800, 160):
        P.line([(x, 1700), (x - 120, 2300)], (156, 98, 60), 6)


def set_table(P):
    """Top view of a wooden table – background for the paper close-ups."""
    P.fill((150, 100, 64))
    for k in range(-2, 30):
        y = k * 80
        P.line([(-200, y), (400, y + 20), (1300, y - 10)], (136, 88, 56), 8)
        P.line([(-200, y + 36), (600, y + 50), (1300, y + 30)], (162, 112, 74), 4)


def set_wool(P):
    wool_bg(P)


def set_wand(P):
    """Wallpaper with a big wall clock face (hands are drawn in the foreground)."""
    P.fill((226, 210, 186))
    for x in range(-100, 1200, 90):
        P.rect((x, -100, x + 30, 2100), (218, 200, 174), w=0)
    cx, cy, r = UHR
    P.ellipse((cx - r - 30, cy - r - 30, cx + r + 30, cy + r + 30), (150, 96, 60), w=OW * 1.5)
    P.ellipse((cx - r, cy - r, cx + r, cy + r), (252, 250, 244), w=OW)
    for k in range(60):
        a = math.radians(k * 6)
        l1 = r * (0.84 if k % 5 == 0 else 0.9)
        P.line([(cx + math.sin(a) * l1, cy - math.cos(a) * l1), (cx + math.sin(a) * r * 0.95, cy - math.cos(a) * r * 0.95)],
               OL, 8 if k % 5 == 0 else 3)
    for k in range(1, 13):
        a = math.radians(k * 30)
        P.text((cx + math.sin(a) * r * 0.7, cy - math.cos(a) * r * 0.7), str(k), F_DV, r * 0.16, OL)


UHR = (540, 820, 300)

# ================================================================ cameras
CAM_STAND = fit(FLOOR - 1050, FLOOR + 10, 540)
ZS = CAM_STAND[2]
CAM_ID = (SAFE_CX, SAFE_CY, 1.0)          # world = screen (close-ups drawn in screen pixels)


def wx(screen_x):
    return 540 + (screen_x - 540) / ZS


def cam_med(x, z=1.45):
    return (x, (FLOOR - 900) + (SAFE_CY - 640) / z, z)


def cam_cu(x, z=2.4):
    return (x, (FLOOR - 900) + (SAFE_CY - 800) / z, z)


def blinking(t, seed=0):
    return (t + seed * 1.7) % 3.7 < 0.12


def hang(P, who, k, x, s=1.0, only=None):
    cy = k["cy"]
    for i, sx in enumerate((-1, 1)):
        if only is not None and i != only:
            continue
        arm(P, who, [k["sh"][i], (x + sx * 160 * s, cy + 400 * s), (x + sx * 150 * s, cy + 560 * s)], s,
            hand_angle=90 - sx * 40)


def face_o(T, **kw):
    d = dict(talk_amt=talk(T, "oma"), blink=blinking(T, 3))
    d.update(kw)
    return d


def table(P, x0, x1, top, cloth=(255, 232, 196), floor=FLOOR):
    P.shadow((x0 - 80, floor - 26, x1 + 80, floor + 30), 120)
    P.poly([(x0 - 20, top - 50), (x1 + 20, top - 50), (x1 + 40, top), (x0 - 40, top)], cloth)
    P.rect((x0 - 40, top, x1 + 40, top + 40), (150, 96, 60), r=6)
    for x in (x0, x1 - 30):
        P.rect((x, top + 40, x + 30, floor), (130, 82, 50), r=6, w=6)


def chair(P, x, seat, col=(140, 90, 56)):
    P.rect((x - 150, seat - 430, x + 150, seat - 10), col, r=20)
    P.rect((x - 170, seat - 10, x + 170, seat + 30), col, r=10)


# ================================================================ shots
DU_X = 540


def sh_tasche(P, T):
    """Hook 1: a hand pulls a crumpled lotto slip out of the coat pocket."""
    p = ease_out(clamp01(T / 0.7))
    hx, hy = 560, lerp(1240, 860, p)
    py = 960                                                                   # pocket opening
    P.ellipse((230, py - 44, 890, py + 44), (36, 32, 40), w=OW)
    P.stroke([(640, 1950), (610, 1400), (hx, hy + 60)], PARKA, 150)
    ticket(P, hx - 20, hy - 200, 540, ang=-8 + 4 * math.sin(T * 9) * (1 - p))
    hand(P, hx, hy, 76, SKIN["du"], angle=150, o=OW * 1.3)
    P.poly([(180, py), (940, py), (940, 2000), (180, 2000)], WOOL)               # pocket front over the arm
    for y in range(py + 20, 1950, 44):
        for x in range(180, 940, 60):
            dd = 1 if (x // 60) % 2 else -1
            P.line([(x, y), (x + 30, y + dd * 22)], WOOL_D, 4)
    P.line([(180, py), (940, py)], OL, OW * 1.2)
    for x in range(200, 930, 34):                                              # stitching
        P.line([(x, py + 26), (x + 18, py + 26)], (176, 178, 186), 4)
    if p > 0.95:
        for k in range(3):
            sparkle(P, hx - 250 + k * 240, hy - 400 + (k % 2) * 60, 24 + 8 * math.sin(T * 12 + k))


def sh_handy(P, T):
    """Hook 2: phone with the winning numbers – 6 RICHTIGE."""
    t = T - SH["h_handy"]
    jig = math.sin(t * 40) * 4
    x, y = 520 + jig, 770
    P.stroke([(980, 1900), (900, 1450), (745, 1130)], PARKA, 150)
    P.rect((x - 210, y - 380, x + 210, y + 380), (30, 32, 40), r=46, w=OW * 1.3)
    P.rect((x - 186, y - 340, x + 186, y + 330), (246, 248, 252), r=20, w=OW * 0.6)
    P.rect((x - 186, y - 340, x + 186, y - 240), (214, 44, 52), r=20, w=0)
    P.text((x, y - 290), "LOTTO 6aus49", F_DV, 40, WHITE)
    P.text((x, y - 196), "Gewinnzahlen", F_DV, 30, (90, 90, 100))
    for k, n in enumerate(WIN):                                                # winning balls
        bx = x - 150 + (k % 3) * 150
        by = y - 110 + (k // 3) * 110
        pop = ease_out(clamp01((t - 0.06 * k) / 0.15))
        r = 46 * pop
        if r > 1:
            P.ellipse((bx - r, by - r, bx + r, by + r), (255, 214, 50), w=OW * 0.7)
            P.text((bx, by), str(n), F_DV, 40 * pop, OL)
    pulse = 1 + 0.06 * math.sin(t * 14)
    P.text((x, y + 150), "6 RICHTIGE!", F_DV, 62 * pulse, (20, 150, 70))
    P.text((x, y + 245), "1.200.000 €", F_DV, 54, OL)
    hand(P, 735, 1120, 76, SKIN["du"], angle=150, o=OW * 1.3)
    for k in range(4):
        sparkle(P, x - 250 + (k % 2) * 500, y - 300 + (k // 2) * 520, 28 + 10 * math.sin(t * 10 + k))


def sh_laden(P, T):
    """Sozialkaufhaus: you hold up a grey coat with a 12 € tag."""
    x = DU_X - 60
    k = figure(P, "du", x, arms=None, mouth="smile", look=(0.9, -0.1), blink=blinking(T, 2))
    cy = k["cy"]
    hx, hy = x + 300, cy + 150
    arm(P, "du", [k["sh"][1], (x + 300, cy + 330), (hx - 10, hy + 20)], hand_angle=60)
    coat(P, hx, hy, 0.85)
    hand(P, hx - 10, hy + 6, 34, SKIN["du"], angle=90)
    hang(P, "du", k, x, only=0)


def sh_fund(P, T):
    """You find the slip in the inner pocket: coat over one arm, slip held up, eyes wide."""
    t = T - SH["fund"]
    x = DU_X
    k = figure(P, "du", x, arms=None, mouth="o", eyes="wide", brows="up", look=(0.7, -0.4), blink=False)
    cy = k["cy"]
    arm(P, "du", [k["sh"][0], (x - 200, cy + 420), (x - 80, cy + 420)], hand_angle=0)
    coat_bundle(P, x - 70, cy + 420, 0.9)
    hand(P, x - 80, cy + 420, 36, SKIN["du"], angle=0)
    up = ease_out(clamp01(t / 0.35))
    hx, hy = x + 250, lerp(cy + 380, cy + 80, up)
    arm(P, "du", [k["sh"][1], (x + 280, cy + 330), (hx, hy)], hand_angle=100)
    ticket(P, hx + 10, hy - 90, 230, ang=8 + 3 * math.sin(t * 20))
    hand(P, hx, hy, 36, SKIN["du"], angle=100)
    if up > 0.9:
        for i in range(3):
            sparkle(P, hx - 120 + i * 120, hy - 220 + (i % 2) * 40, 18 + 6 * math.sin(t * 12 + i))


def sh_schein(P, T):
    """Close-up of the slip on the table: the six crosses light up one after another."""
    marks = int(clamp01((T - SH["schein"] - 0.15) / 0.9) * 6.99)
    ticket(P, 540, 760, 820, ang=-4, marks=min(6, marks))


def sh_anonym(P, T):
    ticket(P, 540, 760, 820, ang=-4, marks=6)
    ts = wt("g", "anonym")
    if T >= ts:
        p = ease_out(clamp01((T - ts) / 0.12))
        sc = 2.2 - 1.2 * p
        P.paste(stamp_img(int(520 * sc * SS)), (560, 820), 14)


def sh_uhr(P, T):
    """Wall clock, time-lapse towards midnight – the deadline."""
    t = T - SH["uhr"]
    cx, cy, r = UHR
    mins = 23 * 60 + 52 + t * 3.0
    am = math.radians((mins % 60) * 6)
    ah = math.radians((mins / 60 % 12) * 30)
    asec = math.radians(t * 360 * 1.2)
    P.stroke([(cx, cy), (cx + math.sin(ah) * r * 0.5, cy - math.cos(ah) * r * 0.5)], OL, 22, ow=0)
    P.stroke([(cx, cy), (cx + math.sin(am) * r * 0.78, cy - math.cos(am) * r * 0.78)], OL, 14, ow=0)
    P.line([(cx - math.sin(asec) * r * 0.15, cy + math.cos(asec) * r * 0.15),
            (cx + math.sin(asec) * r * 0.86, cy - math.cos(asec) * r * 0.86)], RED, 6)
    P.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), RED, w=OW * 0.6)


def kitchen_table(P, cards=True):
    table(P, -40, 1120, 1440)


def letter_small(P, x, y):
    P.poly([(x - 120, y - 40), (x + 110, y - 46), (x + 130, y), (x - 130, y + 6)], WHITE, w=OW * 0.6)
    P.poly([(x - 120, y - 40), (x + 110, y - 46), (x + 114, y - 30), (x - 122, y - 24)], RED, w=0)


def sh_kueche(P, T):
    """Kitchen at night: you sit at the table, head in hand, staring at the red reminder."""
    x = DU_X
    chair(P, x, FLOOR - 330)
    k = figure(P, "du", x, pose="sit", arms=None, mouth="sad", brows="worried", look=(-0.3, 0.9),
               blink=blinking(T, 2))
    cy = k["cy"]
    arm(P, "du", [k["sh"][1], (x + 200, cy + 300), (x + 90, cy + 110)], hand_angle=150)   # head in hand
    kitchen_table(P)
    arm(P, "du", [k["sh"][0], (x - 200, cy + 380), (x - 120, 1400)], hand_angle=20)
    letter_small(P, x - 60, 1420)


def sh_mahnung(P, T):
    """Close-up: red reminder letter."""
    t = T - SH["mahnung"]
    x, y = 540, 850
    pts = rot([(x - 330, y - 400), (x + 330, y - 400), (x + 330, y + 400), (x - 330, y + 400)], x, y, 3)
    P.poly(pts, (252, 252, 248), w=OW)
    P.poly(rot([(x - 330, y - 400), (x + 330, y - 400), (x + 330, y - 270), (x - 330, y - 270)], x, y, 3), RED, w=OW * 0.6)
    P.text((x + 6, y - 336), "MAHNUNG", F_DV, 72, WHITE)
    for k, (s, sz, c) in enumerate((("Stromversorgung", 34, OL), ("Offener Betrag:", 40, OL), ("486,20 €", 76, RED),
                                    ("Zahlbar bis: sofort", 36, OL))):
        P.text((x + k * 4, y - 190 + k * 90 + (20 if k >= 2 else 0)), s, F_DV, sz, c)
    for k in range(4):
        yy = y + 190 + k * 36
        P.line([(x - 250 + k * 3, yy), (x + 230 + k * 3, yy + 10)], (190, 190, 196), 6)
    if t > 0.35:
        p = ease_out(clamp01((t - 0.35) / 0.12))
        P.paste(stamp_img(int(470 * (2 - p) * SS), "LETZTE FRIST"), (x + 30, y + 250), -10)


def sh_tochter(P, T):
    """Your daughter draws at the kitchen table; you stand behind her."""
    xk, xd = wx(400), wx(720)
    k = figure(P, "du", xd, arms=None, mouth="sad", brows="sad", look=(-0.8, 0.6), blink=blinking(T, 2))
    hang(P, "du", k, xd)
    chair(P, xk, FLOOR - 330 * 0.62)
    s = 0.62
    c = figure(P, "kid", xk, s, pose="sit", arms=None, mouth="smile", eyes="open", look=(0.3, 0.9),
               blink=blinking(T, 4))
    kitchen_table(P)
    cy = c["cy"]
    wig = math.sin(T * 14) * 10
    arm(P, "kid", [c["sh"][1], (xk + 150 * s, cy + 380 * s), (xk + 120 + wig, 1418)], s, hand_angle=60)
    P.poly([(xk + 40, 1402), (xk + 250, 1398), (xk + 270, 1440), (xk + 30, 1446)], WHITE, w=OW * 0.6)   # paper
    P.line([(xk + 120 + wig, 1418), (xk + 150 + wig, 1386)], (220, 60, 60), 10)                          # crayon
    arm(P, "kid", [c["sh"][0], (xk - 150 * s, cy + 380 * s), (xk - 40, 1438)], s, hand_angle=20)


def sh_zeichnung(P, T):
    """Close-up of the drawing: a bicycle and a wish to Christkind."""
    x, y = 540, 790
    P.poly(rot([(x - 360, y - 300), (x + 360, y - 300), (x + 360, y + 300), (x - 360, y + 300)], x, y, -3), (252, 250, 240))
    col = (220, 60, 60)
    for wx_ in (x - 170, x + 170):                                            # wheels
        P.arc((wx_ - 110, y - 10, wx_ + 110, y + 210), 0, 360, (50, 70, 160), 12)
    P.line([(x - 170, y + 100), (x - 40, y - 40), (x + 110, y - 40), (x + 170, y + 100)], col, 14)
    P.line([(x - 40, y - 40), (x, y + 100), (x + 110, y - 40)], col, 14)
    P.line([(x - 60, y - 70), (x - 10, y - 70)], OL, 14)                       # saddle
    P.line([(x + 110, y - 40), (x + 130, y - 110), (x + 170, y - 110)], OL, 12)
    P.text((x, y - 210), "Liebes Christkind,", F_HAND, 72, (60, 60, 140))
    P.text((x - 20, y + 260), "ein Fahrrad bitte!", F_HAND, 66, (60, 60, 140))
    heart(P, x + 270, y + 250, 34)
    heart(P, x - 290, y - 120, 24, (240, 120, 160))


OMA_X = wx(560)
DU_K = wx(170)


def oma_at_till(P, T, speaking=False, sad=False, coins_n=7):
    t = T - SH["kasse"]
    x = OMA_X
    k = figure(P, "oma", x, arms=None, mouth="sad" if sad else "neutral", brows="worried", look=(0.8, 0.2),
               **face_o(T))
    cy = k["cy"]
    bob = abs(math.sin(t * 3)) * 16
    arm(P, "oma", [k["sh"][1], (x + 200, cy + 400), (x + 270, cy + 382 - bob)], hand_angle=30)
    coins(P, x + 300, cy + 368, coins_n)
    arm(P, "oma", [k["sh"][0], (x - 150, cy + 420), (x - 10, cy + 430)], hand_angle=0)
    P.rect((x - 70, cy + 400, x + 50, cy + 470), (120, 60, 80), r=20)          # purse
    P.ellipse((x - 20, cy + 404, x, cy + 424), GOLD, w=OW * 0.4)
    hand(P, x - 10, cy + 430, 36, SKIN["oma"], angle=0)
    return k


def sh_kasse(P, T):
    k = figure(P, "du", DU_K, arms=None, mouth="neutral", look=(0.9, 0), blink=blinking(T, 2))
    cy = k["cy"]
    arm(P, "du", [k["sh"][1], (DU_K + 200, cy + 420), (DU_K + 90, cy + 430)], hand_angle=180)
    coat_bundle(P, DU_K + 40, cy + 430, 0.8)
    hang(P, "du", k, DU_K, only=0)
    oma_at_till(P, T, coins_n=3 + int(((T - SH["kasse"]) * 2) % 5))


def sh_oma1(P, T):
    oma_at_till(P, T, sad=True)


def sh_oma2(P, T, key="oma2"):
    t = T - SH[key]
    tears = (clamp01(t / 2.0),) if t > 0.3 else ()
    figure(P, "oma", OMA_X, mouth="tremble", eyes="wet", brows="sad", look=(0.5, 0.1), tears=tears, **face_o(T))


def sh_blick(P, T):
    t = T - SH["blick"]
    figure(P, "du", DU_K, mouth="sad", brows="worried", look=(lerp(0.9, 0.2, ease(clamp01(t / 1.2))), 0.3),
           blink=blinking(T, 2))


def sh_faust(P, T, key="faust"):
    """Close-up: your hand clenches the slip deep in the coat pocket (trembling)."""
    t = T - SH[key]
    jig = math.sin(t * 50) * 4 * clamp01(t / 0.4)
    py = 920
    P.stroke([(1040, 150), (820, 500), (600 + jig, 820)], PARKA, 190)
    ticket(P, 470 + jig, 700, 340, ang=-28)
    fx, fy = 590 + jig, 850
    P.ellipse((fx - 150, fy - 110, fx + 150, fy + 110), SKIN["du"], w=OW * 1.3)   # fist
    for k in range(4):
        P.arc((fx - 140 + k * 70, fy - 30, fx - 66 + k * 70, fy + 70), 200, 340, (190, 140, 116), 6)
    P.arc((fx - 150, fy - 120, fx - 30, fy + 10), 200, 300, (190, 140, 116), 6)    # thumb
    P.poly([(140, py), (940, py), (940, 2000), (140, 2000)], WOOL)               # pocket front
    for y in range(py + 20, 1950, 44):
        for x in range(140, 940, 60):
            dd = 1 if (x // 60) % 2 else -1
            P.line([(x, y), (x + 30, y + dd * 22)], WOOL_D, 4)
    P.line([(140, py), (940, py)], OL, OW * 1.2)
    for x in range(160, 930, 34):
        P.line([(x, py + 26), (x + 18, py + 26)], (176, 178, 186), 4)


def sh_finale(P, T):
    """You stand with the coat over your arms; the old woman waits. The viewer decides."""
    xo, xd = wx(300), wx(720)
    k = figure(P, "oma", xo, arms=None, mouth="sad", eyes="wet", brows="worried", look=(0.9, -0.1), blink=blinking(T, 3))
    cy = k["cy"]
    for i, sx in enumerate((-1, 1)):                                            # hands clasped
        arm(P, "oma", [k["sh"][i], (xo + sx * 190, cy + 400), (xo + sx * 20, cy + 400)], hand_angle=90 - sx * 90)
    k = figure(P, "du", xd, arms=None, mouth="neutral", brows="worried", look=(0, 0), blink=blinking(T, 2))
    cy = k["cy"]
    for i, sx in enumerate((-1, 1)):
        arm(P, "du", [k["sh"][i], (xd + sx * 200, cy + 420), (xd + sx * 110, cy + 430)], hand_angle=90 - sx * 90)
    coat_bundle(P, xd, cy + 430, 0.9)
    for sx in (-1, 1):
        hand(P, xd + sx * 110, cy + 430, 36, SKIN["du"], angle=90 - sx * 90)


def sh_xschein(P, T):
    """Hook: the winning slip, all six crosses glowing."""
    ticket(P, 540, 700, 860, ang=-4 + 1.5 * math.sin(T * 3), marks=6)


def sh_xmantel(P, T):
    """Hook: the 12 € coat, close."""
    t = T - SH["x_mantel"]
    coat(P, 540, 470 - 12 * ease_out(clamp01(t / 0.4)), 1.45)


def sh_xoma(P, T):
    sh_oma2(P, T, "x_oma")


def sh_xfaust(P, T):
    sh_faust(P, T, "x_faust")


# visual cuts, independent of the audio segments
SH = {}
SHOTLIST = [
    ("x_schein", lambda: 0.0),
    ("x_mantel", lambda: wt("hook1", "in") - 0.1),
    ("x_oma", lambda: sstart("hook2") - 0.1),
    ("x_faust", lambda: wt("hook2", "zurück") - 0.05),
    ("laden", lambda: sstart("a") + 0.25),
    ("fund", lambda: sstart("c")),
    ("schein", lambda: sstart("e")),
    ("anonym", lambda: sstart("g")),
    ("uhr", lambda: sstart("i")),
    ("kueche", lambda: sstart("j")),
    ("mahnung", lambda: wt("j", "Mahnung") - 0.05),
    ("tochter", lambda: sstart("k")),
    ("zeichnung", lambda: wt("k", "Fahrrad") - 0.25),
    ("kasse", lambda: sstart("l")),
    ("oma1", lambda: wt("oma", "Mein") - 0.1),
    ("oma2", lambda: wt("oma", "Er") - 0.15),
    ("blick", lambda: sstart("m")),
    ("faust", lambda: sstart("n")),
    ("finale", lambda: sstart("o")),
]
for _k, _f in SHOTLIST:
    SH[_k] = _f()
VKEYS = [k for k, _ in SHOTLIST]
VT = [SH[k] for k in VKEYS]


def shot_at(T):
    return VKEYS[max(i for i in range(len(VT)) if VT[i] <= T)]


WARM = (760, 520, 1100, 0.35, (255, 230, 180))
NIGHT = (790, 760, 900, 0.30, (255, 220, 160))
CU = cam_cu(OMA_X)
SHOTS = {
    "x_schein": (set_table, sh_xschein, CAM_ID, ((255, 230, 190), 0.06), (540, 700, 900, 0.45, (255, 240, 200))),
    "x_mantel": (set_laden, sh_xmantel, CAM_ID, ((255, 236, 200), 0.05), (540, 800, 900, 0.40, (255, 240, 200))),
    "x_oma": (set_kasse, sh_xoma, CU, ((240, 220, 210), 0.08), (540, 700, 800, 0.35, (255, 230, 200))),
    "x_faust": (set_wool, sh_xfaust, CAM_ID, ((230, 225, 230), 0.08), (540, 1000, 800, 0.35, (255, 236, 200))),
    "h_tasche": (set_wool, sh_tasche, CAM_ID, ((255, 236, 200), 0.05), (540, 800, 900, 0.35, (255, 240, 200))),
    "h_handy": (set_laden, sh_handy, CAM_ID, ((255, 236, 200), 0.05), (540, 800, 900, 0.40, (255, 240, 200))),
    "laden": (set_laden, sh_laden, CAM_STAND, ((255, 236, 200), 0.06), WARM),
    "fund": (set_laden, sh_fund, cam_med(DU_X), ((255, 236, 200), 0.06), (700, 500, 900, 0.40, (255, 240, 190))),
    "schein": (set_table, sh_schein, CAM_ID, ((255, 230, 190), 0.06), (540, 760, 900, 0.40, (255, 240, 200))),
    "anonym": (set_table, sh_anonym, CAM_ID, ((255, 230, 190), 0.06), (540, 760, 900, 0.40, (255, 240, 200))),
    "uhr": (set_wand, sh_uhr, CAM_ID, ((220, 220, 255), 0.08), (540, 820, 800, 0.35, (255, 240, 200))),
    "kueche": (set_kueche, sh_kueche, CAM_STAND, ((190, 200, 255), 0.12), NIGHT),
    "mahnung": (set_table, sh_mahnung, CAM_ID, ((210, 210, 255), 0.08), (540, 700, 900, 0.35, (255, 236, 200))),
    "tochter": (set_kueche, sh_tochter, CAM_STAND, ((200, 205, 255), 0.10), NIGHT),
    "zeichnung": (set_table, sh_zeichnung, CAM_ID, ((255, 230, 190), 0.06), (540, 760, 900, 0.40, (255, 240, 200))),
    "kasse": (set_kasse, sh_kasse, CAM_STAND, ((255, 236, 200), 0.06), WARM),
    "oma1": (set_kasse, sh_oma1, cam_med(OMA_X + 60), ((255, 230, 200), 0.07), (500, 560, 900, 0.40, (255, 236, 200))),
    "oma2": (set_kasse, sh_oma2, CU, ((240, 220, 210), 0.08), (540, 700, 800, 0.35, (255, 230, 200))),
    "blick": (set_laden, sh_blick, cam_cu(DU_K), ((230, 220, 220), 0.08), (540, 700, 800, 0.35, (255, 230, 200))),
    "faust": (set_wool, sh_faust, CAM_ID, ((230, 225, 230), 0.08), (540, 1000, 800, 0.35, (255, 236, 200))),
    "finale": (set_laden, sh_finale, CAM_STAND, ((255, 230, 200), 0.07), WARM),
}


# ================================================================ compositing
# ================================================================ compositing
@lru_cache(maxsize=1)
def vignette():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.6)) ** 2)
    return (1 - 0.4 * np.clip(d - 0.6, 0, 1) ** 1.4)[..., None]


_SET_CACHE = {}
BLUR = {"x_schein": 2.0, "x_mantel": 8.0, "x_oma": 6.5, "x_faust": 1.5, "h_tasche": 1.5, "h_handy": 8.0, "fund": 5.0, "schein": 2.0, "anonym": 2.0, "uhr": 1.5, "mahnung": 2.0,
        "zeichnung": 2.0, "oma1": 4.0, "oma2": 6.5, "blick": 6.5, "faust": 1.5}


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


def counter(im, T, t0=None, dur=2.0, y=1105):
    """Amount counting up to 1.200.000 € over the slip close-up."""
    t0 = sstart("f") if t0 is None else t0
    p = ease_out(clamp01((T - t0) / dur))
    val = int(round(1_200_000 * p / 1000)) * 1000
    s = f"{val:,}".replace(",", ".") + " €"
    size = 112 * (1 + 0.08 * (p >= 1) * math.sin(T * 12))
    d = ImageDraw.Draw(im)
    d.text((SAFE_CX, y), s, font=font(F_DV, size), fill=YELLOW, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))


def vote(im, T):
    """Two answer boxes A / B for the comments (kept left of the right-hand UI strip)."""
    for k, (lab, txt, t0, col) in enumerate((("A", "Mantel MIT Schein", wt("o", "mit"), (40, 150, 80)),
                                             ("B", "NUR den Mantel", wt("p", "Oder"), (200, 60, 70)))):
        if T < t0:
            continue
        p = ease_out(clamp01((T - t0) / 0.18))
        y = 1030 + k * 112
        w, h = 680 * (0.7 + 0.3 * p), 96
        x0 = 520 - w / 2
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.rounded_rectangle((x0, y - h / 2, x0 + w, y + h / 2), radius=24, fill=(18, 16, 22, 215), outline=WHITE, width=4)
        d.ellipse((x0 + 14, y - 34, x0 + 82, y + 34), fill=col, outline=WHITE, width=3)
        im.alpha_composite(ov)
        d = ImageDraw.Draw(im)
        d.text((x0 + 48, y), lab, font=font(F_DV, 44 * p + 1), fill=WHITE, anchor="mm")
        d.text((x0 + 100, y), txt, font=font(F_DV, 46 * p + 1), fill=WHITE, anchor="lm")


def HOOK_END():
    return SH["laden"]


def overlays(im, T):
    key = shot_at(T)
    if T < HOOK_END():
        pill2(im, HOOK, TITLE_Y, size=56, fill=YELLOW)
    elif key == "finale":
        pill2(im, CTA, TITLE_Y, size=54, fill=YELLOW)
    else:
        pill2(im, TITLE, TITLE_Y, size=54)
    if key == "x_schein":
        counter(im, T, t0=0.05, dur=1.2, y=1110)
    if key == "x_mantel" and T > wt("hook1", "zwölf"):
        sticker(im, "Preis: 12 €", 1150, T - wt("hook1", "zwölf"))
    if key == "x_faust":
        sticker(im, "Und jetzt?", 455, T - SH["x_faust"])
    if key == "schein" and T >= sstart("f"):
        counter(im, T)
    if key == "anonym" and T > wt("h", "Wer"):
        sticker(im, "Auszahlung an den Überbringer", 455, T - wt("h", "Wer"))
    if key == "uhr" and T > wt("i", "Frist"):
        sticker(im, "Frist: MORGEN 24 Uhr", 1200, T - wt("i", "Frist"))
    if key == "tochter" and T > wt("k", "Tochter"):
        sticker(im, "Wunsch: ein Fahrrad", 455, T - wt("k", "Tochter"))
    if key == "finale":
        vote(im, T)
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
    a = finish(render_scene(shot_at(T), T), n)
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


SFX = float(os.environ.get("SFX", "1"))


def tone_(f, dur, amp=0.2, decay=6.0, harm=(1.0,)):
    t = np.arange(int(dur * SR)) / SR
    v = sum(np.sin(2 * np.pi * f * (i + 1) * t) * h for i, h in enumerate(harm))
    return (v * np.exp(-t * decay) * np.minimum(1, t / 0.004) * amp).astype(np.float32)


def thud(amp=0.5):
    """Low impact (stamp, heavy hit)."""
    t = np.arange(int(0.35 * SR)) / SR
    f = 120 * np.exp(-t * 9) + 45
    v = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)
    v += bandpass(RNG.standard_normal(len(t)).astype(np.float32), 200, 2500) * np.exp(-t * 40) * 0.5
    return (v / np.abs(v).max() * amp).astype(np.float32)


def tick(amp=0.18, f=3200):
    t = np.arange(int(0.03 * SR)) / SR
    v = bandpass(RNG.standard_normal(len(t)).astype(np.float32), f * 0.7, f * 1.4) * np.exp(-t * 260)
    return (v / (np.abs(v).max() + 1e-6) * amp).astype(np.float32)


def clink(amp=0.16):
    f = RNG.uniform(2600, 3400)
    return tone_(f, 0.25, amp, 18, (1.0, 0.0, 0.5, 0.0, 0.25))


def chime(amp=0.2):
    """Ascending win jingle."""
    out = np.zeros(int(1.2 * SR), np.float32)
    for k, f in enumerate((784, 988, 1175, 1568)):
        s = tone_(f, 0.7, amp, 5, (1.0, 0.3, 0.12))
        a = int(k * 0.09 * SR)
        out[a:a + len(s)] += s[:len(out) - a]
    return out


def heartbeat(amp=0.4):
    out = np.zeros(int(0.9 * SR), np.float32)
    for dt, a in ((0, 1.0), (0.22, 0.7)):
        t = np.arange(int(0.18 * SR)) / SR
        s = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 22) * a
        i = int(dt * SR)
        out[i:i + len(s)] += s
    return (out * amp).astype(np.float32)


def scribble(dur, amp=0.07):
    n = int(dur * SR)
    t = np.arange(n) / SR
    v = bandpass(RNG.standard_normal(n).astype(np.float32), 2500, 7000)
    strokes = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 4.2 * t + np.sin(t * 7)))
    return (v / (np.abs(v).max() + 1e-6) * strokes * amp).astype(np.float32)


def add_sfx(fx, n):
    def put(t, sig, g=1.0):
        a = int(max(0, t) * SR)
        e = min(n, a + len(sig))
        if e > a:
            fx[a:e] += sig[:e - a] * g

    for k in range(18):                                      # hook counter ticks up to 1.200.000 €
        put(0.05 + 1.2 * (1 - (1 - k / 18) ** 0.5), tick(0.10, 2600))
    put(1.25, chime(0.14))
    put(SH["x_mantel"], whoosh(0.3, 400, 3000, 0.15))
    put(wt("hook1", "zwölf"), tone_(1320, 0.4, 0.12, 9, (1.0, 0.4)))   # price tag "pling"
    put(SH["x_oma"], thud(0.30))
    put(SH["x_oma"] + 0.1, tone_(220, 1.4, 0.05, 1.5, (1.0, 0.5, 0.25)))
    put(SH["x_faust"], rustle(0.35, 0.22))
    put(SH["x_faust"] + 0.1, heartbeat(0.45))
    put(SH["laden"], whoosh(0.3, 400, 3000, 0.14))
    put(SH["laden"] + 0.1, rustle(0.45, 0.12))               # coat on the hanger
    put(SH["fund"] + 0.05, rustle(0.4, 0.22))                # slip out of the inner pocket
    put(SH["fund"] + 0.3, tone_(1760, 0.6, 0.08, 6, (1.0, 0.5)))
    for k in range(6):                                       # crosses light up
        put(SH["schein"] + 0.15 + k * 0.15, tone_(880 * 2 ** (k / 12 * 2), 0.25, 0.09, 14))
    t0 = sstart("f")                                         # counter ticks up
    for k in range(26):
        put(t0 + 2.0 * (1 - (1 - k / 26) ** 0.5), tick(0.10, 2600))
    put(t0 + 2.0, chime(0.10))
    put(wt("g", "anonym"), thud(0.38))                       # ANONYM stamp
    t0, t1 = SH["uhr"], SH["kueche"]                         # clock ticking
    k = 0
    while t0 + k * 0.5 < t1:
        put(t0 + k * 0.5, tick(0.16 if k % 2 else 0.12, 3000 if k % 2 else 2300))
        k += 1
    put(SH["mahnung"] + 0.35, thud(0.4))                     # LETZTE FRIST stamp
    put(SH["tochter"] + 0.1, scribble(SH["zeichnung"] - SH["tochter"] - 0.1))   # crayon
    put(SH["zeichnung"], rustle(0.3, 0.08))
    t0 = SH["kasse"]                                         # coins on the counter
    for k in range(12):
        put(t0 + 0.3 + k * 0.42 + RNG.uniform(-0.05, 0.05), clink(0.10))
    put(SH["oma2"] + 0.2, tone_(220, 1.4, 0.05, 1.5, (1.0, 0.5, 0.25)))   # soft low swell at the tears
    t0, t1 = SH["blick"], SH["finale"]                       # heartbeat until the decision
    k = 0
    while t0 + k * 0.85 < t1:
        put(t0 + k * 0.85, heartbeat(0.35 + 0.1 * (t0 + k * 0.85 > SH["faust"])))
        k += 1
    put(SH["faust"], rustle(0.35, 0.18))                     # fist crumples the slip
    put(wt("o", "mit"), tone_(660, 0.3, 0.10, 10))           # vote boxes pop
    put(wt("p", "Oder"), tone_(520, 0.3, 0.10, 10))
    put(SH["finale"], heartbeat(0.4))


def make_audio():
    n = int(TOTAL * SR) + SR
    voice = np.zeros(n, np.float32)
    cache = {}
    for s in SEGS:
        f = VOICE / TAKES[s["spk"]]["file"]
        if not f.exists():
            sys.exit(f"missing voice take {f} – download it first (see assets/mantel/voice/takes.json)")
        if f not in cache:
            cache[f] = load_mp3(f, SPEED)
        v = cache[f][int(s["cs"] / SPEED * SR):int(s["ce"] / SPEED * SR)]
        env = np.minimum(1, np.minimum(np.arange(len(v)), np.arange(len(v))[::-1]) / (0.03 * SR))
        a = int(s["g0"] * SR)
        voice[a:a + len(v)] += v * env
    voice /= max(1e-6, np.sqrt((voice ** 2).mean()) / 0.09)
    fx = np.zeros(n, np.float32)   # sound effects (SFX=0 switches them off); no music (added in TikTok)
    if SFX:
        add_sfx(fx, n)
        env = np.abs(voice)                                    # duck the effects under the voice
        k = int(0.08 * SR)
        env = np.convolve(env, np.ones(k, np.float32) / k, mode="same")
        fx *= 1 - 0.55 * np.clip(env / 0.05, 0, 1)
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
        for k in VKEYS:
            print(f"shot {k:10s} {SH[k]:6.2f}")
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
