"""Sauna-Witz – Cartoon-Kurzfilm (1080x1920, 30 fps), komplett mit Pillow gezeichnet.

python3 tts.py                 # Stimmen -> build/sauna/
python3 render.py              # -> ../../sauna-witz-video.mp4
python3 render.py preview 1 10 # Standbilder -> build/sauna/stills/
"""
import json, math, os, subprocess, sys, wave
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H, FPS = 1080, 1920, 30
ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build" / "sauna"
FONTS = ROOT / "fonts"
F_HEAD = str(FONTS / "Unbounded_900Black.ttf")
F_HAND = str(FONTS / "Caveat_700Bold.ttf")
F_CAP = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_BODY_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

OUT_C = (48, 30, 22)        # cartoon outline
SKIN = (250, 204, 166)
SKIN_D = (232, 170, 130)
WHITE = (255, 255, 255)
YELLOW = (255, 222, 0)
RED = (232, 60, 70)
PINK = (255, 120, 170)
BLUE = (70, 150, 240)
TEAL = (30, 190, 170)
FLOOR = 1400
SS = 2                      # supersampling for sprites / backgrounds


# ------------------------------------------------------------------ helpers
@lru_cache(maxsize=64)
def font(path, size):
    return ImageFont.truetype(path, size)


def clamp01(x):
    return max(0.0, min(1.0, x))


def ease_out(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = clamp01(x)
    return 3 * x * x - 2 * x * x * x


def ease_back(x, s=1.7):
    x = clamp01(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def lerp(a, b, t):
    return a + (b - a) * t


def pulse(dt, dur=0.35):
    """0 -> 1 -> 0 bump starting at dt=0."""
    if dt < 0 or dt > dur:
        return 0.0
    return math.sin(math.pi * dt / dur)


def downsample(im):
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


def shadowed(im, dy=10, blur=12, alpha=0.35, pad=30):
    out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    a = Image.new("L", out.size, 0)
    a.paste(im.getchannel("A"), (pad, pad + dy))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha)))
    out.alpha_composite(sh)
    out.alpha_composite(im, (pad, pad))
    return out


def scaled(im, s):
    if abs(s - 1) < 0.01:
        return im
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)


def paste_c(frame, im, x, y, s=1.0, rot=0.0, alpha=1.0):
    """Composite `im` centred at (x, y)."""
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    im = scaled(im, s)
    if alpha < 1:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    frame.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2))) if _fits(frame, im, x, y) \
        else _paste_clip(frame, im, int(x - im.width / 2), int(y - im.height / 2))


def _fits(frame, im, x, y):
    x0, y0 = int(x - im.width / 2), int(y - im.height / 2)
    return x0 >= 0 and y0 >= 0 and x0 + im.width <= frame.width and y0 + im.height <= frame.height


def _paste_clip(frame, im, x0, y0):
    cx0, cy0 = max(0, -x0), max(0, -y0)
    cx1, cy1 = min(im.width, frame.width - x0), min(im.height, frame.height - y0)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    frame.alpha_composite(im.crop((cx0, cy0, cx1, cy1)), (x0 + cx0, y0 + cy0))


def paste_foot(frame, im, x, y, s=1.0):
    """Composite `im` with its bottom-centre at (x, y)."""
    im = scaled(im, s)
    _paste_clip(frame, im, int(x - im.width / 2), int(y - im.height))


@lru_cache(maxsize=128)
def emoji(ch, size=150):
    f = ImageFont.truetype(F_EMOJI, 109)
    im = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((90, 90), ch, font=f, embedded_color=True, anchor="mm")
    im = im.crop(im.getbbox())
    sc = size / max(im.size)
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    return shadowed(im, dy=6, blur=8, alpha=0.3, pad=20)


# ------------------------------------------------------------------ timeline
TIM = json.loads((BUILD / "timings.json").read_text())
GAP_BEFORE = {1: 0.25, 2: 0.2, 3: 0.3, 4: 0.3, 5: 0.15, 6: 0.3, 7: 0.3, 8: 0.25, 9: 0.55, 10: 0.9}
OFF = []
_t = 0.15
for i, ln in enumerate(TIM):
    _t += GAP_BEFORE.get(i, 0)
    OFF.append(_t)
    _t += ln["words"][-1]["end"] + 0.05
TOTAL = _t + 1.6
NFRAMES = int(math.ceil(TOTAL * FPS))


def _norm(s):
    return s.lower().strip(".,!?…:;„“\"")


def at(li, word, occ=0):
    n = 0
    for w in TIM[li]["words"]:
        if _norm(w["text"]).startswith(word.lower()):
            if n == occ:
                return OFF[li] + w["start"]
            n += 1
    raise KeyError((li, word, occ))


def line_end(li):
    return OFF[li] + TIM[li]["words"][-1]["end"]


def speaking(who_line, t):
    """True while line `who_line` currently voices a word (for lip flaps)."""
    if not isinstance(who_line, (list, tuple)):
        who_line = [who_line]
    for li in who_line:
        for w in TIM[li]["words"]:
            if OFF[li] + w["start"] - 0.02 <= t <= OFF[li] + w["end"] + 0.03:
                return int(t * 12) % 2 == 0
    return False


# ------------------------------------------------------------------ props
def _d(im):
    return ImageDraw.Draw(im)


def S(v):
    return int(v * SS)


def poly_s(pts):
    return [(S(x), S(y)) for x, y in pts]


@lru_cache(maxsize=4)
def broom_img():
    im = Image.new("RGBA", (S(140), S(330)), (0, 0, 0, 0))
    d = _d(im)
    d.rounded_rectangle([S(58), S(0), S(82), S(170)], radius=S(10), fill=(180, 120, 60), outline=OUT_C, width=S(4))
    d.rounded_rectangle([S(52), S(150), S(88), S(178)], radius=S(6), fill=(200, 60, 60), outline=OUT_C, width=S(4))
    rng = np.random.default_rng(4)
    for _ in range(26):     # birch leaves
        x, y = rng.uniform(20, 120), rng.uniform(175, 320)
        r = rng.uniform(16, 24)
        g = (int(rng.uniform(70, 120)), int(rng.uniform(150, 190)), int(rng.uniform(50, 80)))
        d.ellipse([S(x - r), S(y - r * 0.7), S(x + r), S(y + r * 0.7)], fill=g, outline=OUT_C, width=S(3))
    return downsample(im)


@lru_cache(maxsize=4)
def bowl_img():
    im = Image.new("RGBA", (S(230), S(130)), (0, 0, 0, 0))
    d = _d(im)
    d.polygon(poly_s([(20, 30), (210, 30), (180, 120), (50, 120)]), fill=(190, 200, 210), outline=OUT_C, width=S(5))
    d.ellipse([S(14), S(12), S(216), S(50)], fill=(225, 232, 240), outline=OUT_C, width=S(5))
    d.ellipse([S(34), S(20), S(196), S(42)], fill=(150, 200, 235))
    d.line(poly_s([(70, 70), (70, 110)]), fill=(240, 245, 250), width=S(6))
    return downsample(im)


@lru_cache(maxsize=4)
def bottle_img():
    im = Image.new("RGBA", (S(200), S(360)), (0, 0, 0, 0))
    d = _d(im)
    d.rectangle([S(92), S(10), S(108), S(70)], fill=(250, 250, 250), outline=OUT_C, width=S(4))
    d.rounded_rectangle([S(60), S(0), S(130), S(26)], radius=S(8), fill=(250, 250, 250), outline=OUT_C, width=S(4))
    d.rounded_rectangle([S(70), S(60), S(130), S(110)], radius=S(10), fill=(255, 255, 255), outline=OUT_C, width=S(5))
    d.rounded_rectangle([S(20), S(100), S(180), S(350)], radius=S(40), fill=(255, 110, 180), outline=OUT_C, width=S(6))
    d.rounded_rectangle([S(38), S(170), S(162), S(280)], radius=S(16), fill=WHITE)
    f = font(F_HEAD, S(26))
    d.text((S(100), S(210)), "SHAMPOO", font=f, fill=(255, 80, 150), anchor="mm")
    d.text((S(100), S(248)), "★★★", font=font(F_BODY_B, S(24)), fill=(255, 190, 0), anchor="mm")
    d.ellipse([S(40), S(120), S(70), S(160)], fill=(255, 190, 220))
    return shadowed(downsample(im))


@lru_cache(maxsize=8)
def burst_img(text, col=YELLOW, size=300, tcol=RED):
    n = 14
    im = Image.new("RGBA", (S(size), S(size)), (0, 0, 0, 0))
    d = _d(im)
    c = size / 2
    pts = []
    for i in range(n * 2):
        a = math.pi * i / n
        r = c * (0.96 if i % 2 == 0 else 0.68)
        pts.append((c + r * math.cos(a), c + r * math.sin(a) * 0.82))
    d.polygon(poly_s(pts), fill=col, outline=OUT_C, width=S(6))
    fs = int(size * 0.24)
    while font(F_HEAD, S(fs)).getlength(text) / SS > size * 0.62:
        fs -= 2
    d.text((S(c), S(c)), text, font=font(F_HEAD, S(fs)), fill=tcol, anchor="mm", stroke_width=S(5),
           stroke_fill=WHITE)
    return downsample(im).rotate(-8, resample=Image.BICUBIC, expand=True)


@lru_cache(maxsize=4)
def censor_img(w=230):
    im = Image.new("RGBA", (S(w), S(70)), (0, 0, 0, 0))
    d = _d(im)
    d.rounded_rectangle([0, 0, S(w) - 1, S(70) - 1], radius=S(12), fill=(15, 15, 18))
    d.text((S(w / 2), S(36)), "ZENSIERT", font=font(F_HEAD, S(30)), fill=WHITE, anchor="mm")
    return downsample(im)


@lru_cache(maxsize=4)
def sign_img():
    im = Image.new("RGBA", (S(470), S(330)), (0, 0, 0, 0))
    d = _d(im)
    d.line(poly_s([(120, 0), (90, 90)]), fill=(90, 90, 90), width=S(6))
    d.line(poly_s([(350, 0), (380, 90)]), fill=(90, 90, 90), width=S(6))
    d.rounded_rectangle([S(10), S(80), S(460), S(320)], radius=S(26), fill=(255, 90, 160), outline=OUT_C, width=S(8))
    d.rounded_rectangle([S(28), S(98), S(442), S(302)], radius=S(18), outline=WHITE, width=S(5))
    d.text((S(235), S(150)), "HEUTE", font=font(F_HEAD, S(44)), fill=WHITE, anchor="mm")
    d.text((S(235), S(232)), "DAMENTAG", font=font(F_HEAD, S(58)), fill=YELLOW, anchor="mm",
           stroke_width=S(4), stroke_fill=OUT_C)
    d.text((S(235), S(290)), "♀ ♀ ♀", font=font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", S(30)),
           fill=WHITE, anchor="mm")
    return shadowed(downsample(im))


@lru_cache(maxsize=4)
def plaque_img():
    im = Image.new("RGBA", (S(520), S(150)), (0, 0, 0, 0))
    d = _d(im)
    d.rounded_rectangle([0, 0, S(520) - 1, S(150) - 1], radius=S(14), fill=(40, 34, 28), outline=(212, 170, 60),
                        width=S(7))
    d.text((S(260), S(52)), "„Mann mit Wedel“", font=font(F_HAND, S(56)), fill=(240, 205, 110), anchor="mm")
    d.text((S(260), S(110)), "Bronze · 2026 · bitte nicht berühren", font=font(F_BODY_B, S(24)),
           fill=(220, 200, 160), anchor="mm")
    return shadowed(downsample(im))


@lru_cache(maxsize=16)
def bubble_text_img(text, col=WHITE, tcol=OUT_C, size=58, jag=False, tail="left"):
    f = font(F_HEAD, S(size))
    tw = f.getlength(text) / SS
    w, h = int(tw + 100), int(size * 2.2)
    im = Image.new("RGBA", (S(w + 40), S(h + 70)), (0, 0, 0, 0))
    d = _d(im)
    if jag:
        pts = []
        n = 22
        cx, cy = (w + 40) / 2, h / 2 + 10
        for i in range(n * 2):
            a = math.pi * i / n
            r = 1.0 if i % 2 == 0 else 0.8
            pts.append((cx + (w / 2 + 10) * r * math.cos(a), cy + (h / 2 + 8) * r * math.sin(a)))
        d.polygon(poly_s(pts), fill=col, outline=OUT_C, width=S(6))
    else:
        d.rounded_rectangle([S(20), S(10), S(w + 20), S(h + 10)], radius=S(h / 2), fill=col, outline=OUT_C,
                            width=S(6))
        tx = 70 if tail == "left" else w - 40
        d.polygon(poly_s([(tx, h + 2), (tx + 40, h + 2), (tx - 10 if tail == "left" else tx + 60, h + 60)]),
                  fill=col, outline=OUT_C, width=S(6))
        d.rectangle([S(tx + 4), S(h - 8), S(tx + 36), S(h + 6)], fill=col)
    d.text((S((w + 40) / 2), S(h / 2 + 10)), text, font=f, fill=tcol, anchor="mm")
    return shadowed(downsample(im))


# ------------------------------------------------------------------ characters
CW, CH = 760, 960            # sprite canvas (1x); feet at y=940, centre x=380
CX, FY = 380, 940

ARMS = {   # (shoulderL, elbowL, handL), (shoulderR, elbowR, handR)  -- in sprite coordinates
    "down":    ((-120, 395, -165, 530, -170, 650), (120, 395, 165, 530, 170, 650)),
    "plead":   ((-120, 395, -175, 520, -25, 455), (120, 395, 175, 520, 25, 455)),
    "point":   ((-120, 395, -165, 530, -170, 650), (120, 395, 230, 450, 345, 420)),
    "ear":     ((-120, 395, -215, 360, -120, 235), (120, 395, 165, 530, 170, 650)),
    "hold":    ((-120, 395, -230, 470, -275, 395), (120, 395, 230, 520, 290, 500)),
    "shout":   ((-120, 395, -185, 410, -70, 300), (120, 395, 185, 410, 70, 300)),
    "reach":   ((-120, 395, -165, 530, -170, 650), (120, 395, 250, 520, 360, 620)),
    "talk":    ((-120, 395, -165, 530, -170, 650), (120, 395, 215, 500, 235, 380)),
    "hips":    ((-120, 395, -215, 520, -125, 600), (120, 395, 215, 520, 125, 600)),
}

LOOK = {
    "mann":  dict(towel="waist", tcol=(255, 255, 255), stripe=(70, 140, 230), belly=165, hair="bald"),
    "sabine": dict(towel="body", tcol=(255, 140, 185), stripe=(255, 255, 255), belly=140, hair="turban"),
    "nicole":  dict(towel="body", tcol=(90, 190, 240), stripe=(255, 255, 255), belly=125, hair="blonde"),
    "kasse": dict(towel="shirt", tcol=(30, 180, 160), stripe=(255, 255, 255), belly=130, hair="bob"),
}


def _limb(d, pts, w):
    p = [(S(x), S(y)) for x, y in pts]
    d.line(p, fill=OUT_C, width=S(w + 10), joint="curve")
    for x, y in p:
        d.ellipse([x - S(w / 2 + 5), y - S(w / 2 + 5), x + S(w / 2 + 5), y + S(w / 2 + 5)], fill=OUT_C)
    d.line(p, fill=SKIN, width=S(w), joint="curve")
    for x, y in p:
        d.ellipse([x - S(w / 2), y - S(w / 2), x + S(w / 2), y + S(w / 2)], fill=SKIN)


def _ell(d, box, fill, w=5, outline=OUT_C):
    d.ellipse([S(v) for v in box], fill=fill, outline=outline, width=S(w) if outline else 0)


def _arm(d, spec):
    sx, sy, ex, ey, hx, hy = spec
    _limb(d, [(CX + sx, sy), (CX + ex, ey), (CX + hx, hy)], 44)
    _ell(d, [CX + hx - 30, hy - 30, CX + hx + 30, hy + 30], SKIN)


def _face(d, who, expr, mouth, hx, hy):
    look = LOOK[who]
    # eyes
    ex = [hx - 44, hx + 44]
    ey = hy - 8
    if expr in ("happy", "bliss", "shout", "statue", "statue_sweat"):
        for x in ex:
            if expr == "shout":
                d.line(poly_s([(x - 22, ey - 14), (x + 8 if x < hx else x - 8, ey), (x - 22 if x < hx else x + 22,
                                                                                    ey + 14)]),
                       fill=OUT_C, width=S(7), joint="curve")
            elif expr in ("statue", "statue_sweat"):
                d.arc([S(x - 24), S(ey - 18), S(x + 24), S(ey + 14)], 20, 160, fill=OUT_C, width=S(6))
            else:
                d.arc([S(x - 24), S(ey - 6), S(x + 24), S(ey + 30)], 200, 340, fill=OUT_C, width=S(7))
    else:
        big = expr in ("shock", "sweat", "excited")
        rx, ry = (34, 40) if big else (25, 30)
        pr = 8 if expr in ("shock", "sweat") else (14 if expr == "excited" else 11)
        for x in ex:
            _ell(d, [x - rx, ey - ry, x + rx, ey + ry], WHITE, 5)
            px, py = x, ey + 4
            if expr == "sneaky":
                px += 10
            if expr == "annoyed":
                py -= 14
            _ell(d, [px - pr, py - pr, px + pr, py + pr], OUT_C, 0, None)
            _ell(d, [px - pr / 2.6 + 3, py - pr / 2.6 - 4, px + pr / 2.6 + 3, py + pr / 2.6 - 4], WHITE, 0, None)
            if expr in ("sneaky", "annoyed"):   # half lid
                d.chord([S(x - rx - 2), S(ey - ry - 2), S(x + rx + 2), S(ey + ry + 2)], 180, 360, fill=SKIN_D,
                        outline=OUT_C, width=S(5))
    # brows
    by = ey - (62 if expr in ("shock", "sweat", "excited") else 46)
    for i, x in enumerate(ex):
        sgn = -1 if i == 0 else 1
        if expr in ("annoyed", "sneaky"):
            p = [(x - 26, by + (8 if i == 0 else -2)), (x + 26, by + (-2 if i == 0 else 8))]
        elif expr == "sweat":
            p = [(x - 26, by + (6 if i else -6)), (x + 26, by + (-6 if i else 6))]
        else:
            p = [(x - 26, by + 4), (x, by - 6), (x + 26, by + 4)]
        d.line(poly_s(p), fill=OUT_C if who == "mann" else (120, 80, 50), width=S(9 if who == "mann" else 6),
               joint="curve")
    # cheeks
    blush = (255, 120, 130, 150) if expr != "bliss" else (255, 70, 90, 200)
    for x in (hx - 70, hx + 70):
        r = 22 if expr != "bliss" else 30
        d.ellipse([S(x - r), S(hy + 30 - r * 0.6), S(x + r), S(hy + 30 + r * 0.6)], fill=blush)
    # nose
    if who == "mann":
        _ell(d, [hx - 26, hy + 2, hx + 26, hy + 48], SKIN_D, 5)
    else:
        d.arc([S(hx - 12), S(hy + 8), S(hx + 12), S(hy + 34)], 300, 120, fill=OUT_C, width=S(5))
    # mouth
    my = hy + 66
    lip = (200, 40, 60) if who in ("sabine", "nicole") else OUT_C
    if expr == "shout" or (mouth and expr in ("shock", "sweat")):
        _ell(d, [hx - 40, my - 30, hx + 40, my + 40], (110, 20, 30), 6, lip)
        _ell(d, [hx - 22, my + 14, hx + 22, my + 36], (240, 100, 110), 0, None)
    elif mouth:
        _ell(d, [hx - 32, my - 16, hx + 32, my + 30], (110, 20, 30), 6, lip)
        _ell(d, [hx - 18, my + 10, hx + 18, my + 28], (240, 100, 110), 0, None)
    elif expr in ("shock",):
        _ell(d, [hx - 18, my - 14, hx + 18, my + 22], (110, 20, 30), 6, lip)
    elif expr == "sweat":
        d.line(poly_s([(hx - 34, my + 6), (hx - 17, my - 4), (hx, my + 6), (hx + 17, my - 4), (hx + 34, my + 6)]),
               fill=OUT_C, width=S(6), joint="curve")
    elif expr in ("happy", "excited", "bliss"):
        d.chord([S(hx - 44), S(my - 30), S(hx + 44), S(my + 36)], 0, 180, fill=(110, 20, 30), outline=lip,
                width=S(6))
        d.chord([S(hx - 34), S(my - 26), S(hx + 34), S(my - 6)], 0, 180, fill=WHITE)
    elif expr in ("annoyed", "statue", "statue_sweat"):
        d.line(poly_s([(hx - 26, my + 4), (hx + 26, my + 4)]), fill=lip, width=S(7))
    else:
        d.arc([S(hx - 34), S(my - 24), S(hx + 34), S(my + 18)], 20, 160, fill=lip, width=S(7))
    if who == "mann":    # moustache
        for sgn in (-1, 1):
            _ell(d, [hx + sgn * 6 - (40 if sgn < 0 else 0), my - 30, hx + sgn * 6 + (40 if sgn > 0 else 0),
                     my - 4], (90, 55, 35), 4)


@lru_cache(maxsize=512)
def char_sprite(who, expr="normal", mouth=0, pose="down", items=(), gold=False, flip=False):
    look = LOOK[who]
    im = Image.new("RGBA", (S(CW), S(CH)), (0, 0, 0, 0))
    d = _d(im)
    arms = ARMS[pose]
    bw = look["belly"]
    hx, hy = CX, 215
    # back hair
    if look["hair"] == "blonde":
        _ell(d, [hx - 135, hy - 120, hx + 135, hy + 120], (250, 210, 90), 6)
        _ell(d, [hx - 60, hy - 205, hx + 60, hy - 95], (250, 210, 90), 6)
    if look["hair"] == "bob":
        d.rounded_rectangle([S(hx - 130), S(hy - 115), S(hx + 130), S(hy + 95)], radius=S(70),
                            fill=(120, 70, 40), outline=OUT_C, width=S(6))
    # legs
    for sgn in (-1, 1):
        _limb(d, [(CX + sgn * 62, 650), (CX + sgn * 66, 900)], 62)
        _ell(d, [CX + sgn * 66 - 58, 895, CX + sgn * 66 + 58, 942], (240, 80, 80) if who != "kasse" else (60, 60, 70),
             5)
    if look["towel"] == "shirt":
        for sgn in (-1, 1):
            d.rounded_rectangle([S(CX + sgn * 62 - 40), S(640), S(CX + sgn * 62 + 40), S(900)], radius=S(20),
                                fill=(50, 60, 80), outline=OUT_C, width=S(5))
    # back arm items drawn later; torso
    _ell(d, [CX - bw, 320, CX + bw, 720], SKIN, 6)
    if look["towel"] == "waist":
        d.rounded_rectangle([S(CX - bw - 12), S(575), S(CX + bw + 12), S(735)], radius=S(34), fill=look["tcol"],
                            outline=OUT_C, width=S(6))
        for yy in (602, 708):
            d.line([(S(CX - bw), S(yy)), (S(CX + bw), S(yy))], fill=look["stripe"], width=S(12))
        d.polygon(poly_s([(CX + 30, 585), (CX + 90, 585), (CX + 70, 730)]), fill=(235, 235, 240), outline=OUT_C,
                  width=S(4))
        # belly button + chest hair
        d.arc([S(CX - 10), S(530), S(CX + 10), S(550)], 0, 360, fill=OUT_C, width=S(4))
        for k in range(6):
            x0 = CX - 40 + k * 16
            d.arc([S(x0), S(420 + (k % 2) * 10), S(x0 + 14), S(440 + (k % 2) * 10)], 200, 340, fill=(110, 70, 40),
                  width=S(4))
    elif look["towel"] == "body":
        d.rounded_rectangle([S(CX - bw - 14), S(385), S(CX + bw + 14), S(760)], radius=S(46), fill=look["tcol"],
                            outline=OUT_C, width=S(6))
        for yy in (420, 724):
            d.line([(S(CX - bw), S(yy)), (S(CX + bw), S(yy))], fill=look["stripe"], width=S(12))
        d.polygon(poly_s([(CX + 40, 392), (CX + 100, 392), (CX + 72, 470)]), fill=look["tcol"], outline=OUT_C,
                  width=S(4))
    else:   # shirt (cashier)
        d.rounded_rectangle([S(CX - bw - 14), S(330), S(CX + bw + 14), S(700)], radius=S(60), fill=look["tcol"],
                            outline=OUT_C, width=S(6))
        d.polygon(poly_s([(CX - 50, 335), (CX, 400), (CX + 50, 335)]), fill=SKIN, outline=OUT_C, width=S(5))
        d.rounded_rectangle([S(CX + 40), S(440), S(CX + 120), S(480)], radius=S(8), fill=WHITE, outline=OUT_C,
                            width=S(4))
        d.text((S(CX + 80), S(461)), "KASSE", font=font(F_BODY_B, S(18)), fill=OUT_C, anchor="mm")
    # neck + head
    d.rounded_rectangle([S(hx - 38), S(hy + 70), S(hx + 38), S(hy + 140)], radius=S(16), fill=SKIN, outline=OUT_C,
                        width=S(5))
    for sgn in (-1, 1):   # ears
        _ell(d, [hx + sgn * 112 - 22, hy - 10, hx + sgn * 112 + 22, hy + 40], SKIN, 5)
    _ell(d, [hx - 118, hy - 125, hx + 118, hy + 118], SKIN, 6)
    if look["hair"] == "bald":
        for sgn in (-1, 1):
            _ell(d, [hx + sgn * 100 - 26, hy - 60, hx + sgn * 100 + 26, hy + 5], (90, 55, 35), 4)
        d.arc([S(hx - 60), S(hy - 112), S(hx - 10), S(hy - 70)], 200, 320, fill=(255, 235, 215), width=S(8))  # shine
    elif look["hair"] == "turban":
        d.chord([S(hx - 132), S(hy - 175), S(hx + 132), S(hy + 40)], 180, 360, fill=look["tcol"], outline=OUT_C,
                width=S(6))
        _ell(d, [hx - 70, hy - 230, hx + 80, hy - 120], look["tcol"], 6)
        d.line([(S(hx - 128), S(hy - 70)), (S(hx + 128), S(hy - 70))], fill=look["stripe"], width=S(10))
        for sgn in (-1, 1):
            _ell(d, [hx + sgn * 112 - 10, hy + 40, hx + sgn * 112 + 10, hy + 62], (255, 200, 40), 3)
    elif look["hair"] == "blonde":
        d.chord([S(hx - 122), S(hy - 128), S(hx + 122), S(hy + 30)], 180, 360, fill=(250, 210, 90), outline=OUT_C,
                width=S(6))
        d.polygon(poly_s([(hx - 120, hy - 50), (hx - 40, hy - 70), (hx - 120, hy - 10)]), fill=(250, 210, 90))
    elif look["hair"] == "bob":
        d.chord([S(hx - 124), S(hy - 124), S(hx + 124), S(hy + 10)], 180, 360, fill=(120, 70, 40), outline=OUT_C,
                width=S(6))
    _face(d, who, expr, mouth, hx, hy)
    if who == "kasse":   # glasses
        for x in (hx - 44, hx + 44):
            d.rounded_rectangle([S(x - 36), S(hy - 40), S(x + 36), S(hy + 24)], radius=S(14), outline=OUT_C,
                                width=S(6))
        d.line(poly_s([(hx - 8, hy - 12), (hx + 8, hy - 12)]), fill=OUT_C, width=S(6))
    # arms (+ items)
    _arm(d, arms[0])
    _arm(d, arms[1])
    im = downsample(im)
    if "broom" in items:
        b = broom_img().rotate(18, resample=Image.BICUBIC, expand=True)
        sx, sy, ex, ey, hx2, hy2 = arms[0]
        im.alpha_composite(b, (int(CX + hx2 - b.width / 2 - 10), int(hy2 - 150)))
        _hand = Image.new("RGBA", (S(80), S(80)), (0, 0, 0, 0))
        _ell(_d(_hand), [10, 10, 70, 70], SKIN)
        im.alpha_composite(downsample(_hand), (int(CX + hx2 - 20), int(hy2 - 20)))
    if "bowl" in items:
        b = bowl_img()
        sx, sy, ex, ey, hx2, hy2 = arms[1]
        im.alpha_composite(b, (int(CX + hx2 - b.width / 2 + 20), int(hy2 - 75)))
    if gold:
        a = im.getchannel("A")
        g = ImageOps.colorize(ImageOps.grayscale(im.convert("RGB")), black=(70, 45, 10), mid=(214, 160, 40),
                              white=(255, 244, 180))
        g = g.convert("RGBA")
        g.putalpha(a)
        im = g
    if flip:
        im = ImageOps.mirror(im)
    return im


@lru_cache(maxsize=512)
def char_scaled(who, expr, mouth, pose, items, gold, flip, s):
    return scaled(shadowed(char_sprite(who, expr, mouth, pose, items, gold, flip), dy=12, blur=14, alpha=0.25),
                  s / 100)


def draw_char(frame, who, x, y=FLOOR, s=0.9, expr="normal", mouth=0, pose="down", items=(), gold=False,
              flip=False, bob=0.0):
    im = char_scaled(who, expr, int(bool(mouth)), pose, tuple(items), gold, flip, int(round(s * 100)))
    pad = 30 * s
    paste_foot(frame, im, x, y + pad + bob - 18 * s)


def char_point(x, sx, sy, s=0.9, y=FLOOR, flip=False):
    """Map a sprite coordinate to frame coordinates for a character drawn by draw_char."""
    dx = (sx - CX) * s * (-1 if flip else 1)
    return x + dx, y - (FY - sy) * s


# ------------------------------------------------------------------ backgrounds
def _grad(d, box, c0, c1):
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0)
        d.line([(x0, y), (x1, y)], fill=tuple(int(lerp(a, b, t)) for a, b in zip(c0, c1)))


@lru_cache(maxsize=8)
def bg(name):
    im = Image.new("RGBA", (S(W), S(H)), (0, 0, 0, 255))
    d = _d(im)
    if name == "out":
        _grad(d, (0, 0, S(W), S(900)), (120, 190, 255), (200, 235, 255))
        for cx, cy in ((200, 300), (820, 230)):
            for dx, r in ((-60, 50), (0, 70), (60, 50)):
                d.ellipse([S(cx + dx - r), S(cy - r * 0.7), S(cx + dx + r), S(cy + r * 0.7)], fill=WHITE)
        d.rectangle([0, S(500), S(W), S(FLOOR)], fill=(170, 110, 60))
        for y in range(500, FLOOR, 44):
            d.line([(0, S(y)), (S(W), S(y))], fill=(130, 80, 40), width=S(5))
        d.polygon(poly_s([(-40, 520), (540, 330), (1120, 520)]), fill=(120, 60, 40), outline=OUT_C, width=S(8))
        d.rounded_rectangle([S(600), S(700), S(900), S(FLOOR)], radius=S(16), fill=(110, 65, 35), outline=OUT_C,
                            width=S(8))
        d.ellipse([S(855), S(1010), S(880), S(1035)], fill=(240, 200, 60), outline=OUT_C, width=S(4))
        d.rounded_rectangle([S(380), S(520), S(700), S(620)], radius=S(16), fill=(255, 240, 210), outline=OUT_C,
                            width=S(7))
        d.text((S(540), S(572)), "SAUNA", font=font(F_HEAD, S(64)), fill=(190, 80, 30), anchor="mm")
        d.rounded_rectangle([S(150), S(760), S(430), S(1000)], radius=S(12), fill=(170, 220, 250), outline=OUT_C,
                            width=S(7))
        d.line([(S(290), S(760)), (S(290), S(1000))], fill=OUT_C, width=S(6))
        d.rectangle([0, S(FLOOR), S(W), S(H)], fill=(190, 190, 195))
        for x in range(0, W, 140):
            d.line([(S(x), S(FLOOR)), (S(x - 60), S(H))], fill=(160, 160, 165), width=S(4))
    elif name == "kasse":
        _grad(d, (0, 0, S(W), S(FLOOR)), (255, 222, 180), (245, 196, 150))
        for x in range(0, W, 90):
            d.line([(S(x), 0), (S(x), S(FLOOR))], fill=(235, 185, 140), width=S(6))
        d.rounded_rectangle([S(560), S(500), S(1010), S(800)], radius=S(14), fill=(50, 50, 60), outline=OUT_C,
                            width=S(7))
        d.text((S(785), S(550)), "PREISE", font=font(F_HEAD, S(36)), fill=YELLOW, anchor="mm")
        for i, (a, b) in enumerate((("Sauna", "19 €"), ("Handtuch", "3 €"), ("Männer", "heute 0"))):
            d.text((S(600), S(615 + i * 56)), a, font=font(F_HAND, S(48)), fill=WHITE, anchor="lm")
            d.text((S(975), S(615 + i * 56)), b, font=font(F_HAND, S(48)), fill=(255, 150, 190) if i == 2 else WHITE,
                   anchor="rm")
        d.ellipse([S(120), S(520), S(300), S(700)], fill=WHITE, outline=OUT_C, width=S(7))
        d.line(poly_s([(210, 610), (210, 550)]), fill=OUT_C, width=S(7))
        d.line(poly_s([(210, 610), (260, 630)]), fill=OUT_C, width=S(7))
        d.rectangle([0, S(FLOOR), S(W), S(H)], fill=(200, 160, 120))
    elif name in ("umkleide", "dusche"):
        wall = (190, 230, 228) if name == "umkleide" else (150, 210, 240)
        d.rectangle([0, 0, S(W), S(FLOOR)], fill=wall)
        for x in range(0, W, 80):
            d.line([(S(x), 0), (S(x), S(FLOOR))], fill=tuple(c - 18 for c in wall), width=S(3))
        for y in range(0, FLOOR, 80):
            d.line([(0, S(y)), (S(W), S(y))], fill=tuple(c - 18 for c in wall), width=S(3))
        if name == "umkleide":
            for i in range(5):
                x0 = 330 + i * 150
                d.rounded_rectangle([S(x0), S(520), S(x0 + 140), S(1140)], radius=S(8), fill=(240, 150, 70),
                                    outline=OUT_C, width=S(6))
                for yy in (560, 590, 620):
                    d.line([(S(x0 + 40), S(yy)), (S(x0 + 100), S(yy))], fill=OUT_C, width=S(5))
                d.ellipse([S(x0 + 108), S(820), S(x0 + 124), S(836)], fill=OUT_C)
                d.text((S(x0 + 70), S(700)), str(i + 1), font=font(F_HEAD, S(40)), fill=(255, 230, 200),
                       anchor="mm")
            d.rounded_rectangle([S(310), S(1150), S(1080), S(1200)], radius=S(10), fill=(200, 140, 80),
                                outline=OUT_C, width=S(6))
            # door frame left
            d.rectangle([S(30), S(470), S(300), S(FLOOR)], fill=(60, 70, 80), outline=OUT_C, width=S(8))
            d.rectangle([S(50), S(490), S(280), S(FLOOR)], fill=(25, 35, 45))
            d.rounded_rectangle([S(70), S(400), S(260), S(460)], radius=S(10), fill=(60, 180, 90), outline=OUT_C,
                                width=S(5))
            d.text((S(165), S(431)), "DUSCHE", font=font(F_HEAD, S(28)), fill=WHITE, anchor="mm")
        else:
            d.line(poly_s([(540, 380), (540, 470), (620, 470)]), fill=(150, 150, 160), width=S(18), joint="curve")
            d.ellipse([S(580), S(450), S(700), S(500)], fill=(190, 190, 200), outline=OUT_C, width=S(6))
        d.rectangle([0, S(FLOOR - 120), S(W), S(H)], fill=(225, 225, 230))
        for x in range(-400, W + 400, 110):
            d.line([(S(x), S(FLOOR - 120)), (S(x - 300), S(H))], fill=(200, 200, 210), width=S(4))
        for y in (FLOOR - 40, FLOOR + 80, FLOOR + 240, FLOOR + 450):
            d.line([(0, S(y)), (S(W), S(y))], fill=(200, 200, 210), width=S(4))
    elif name == "statuen":
        _grad(d, (0, 0, S(W), S(H)), (255, 236, 210), (240, 200, 170))
        for x in (90, 990):
            d.rectangle([S(x - 50), S(400), S(x + 50), S(FLOOR)], fill=(250, 245, 235), outline=OUT_C, width=S(6))
            for k in range(4):
                d.line([(S(x - 30 + k * 20), S(420)), (S(x - 30 + k * 20), S(FLOOR - 20))], fill=(225, 215, 200),
                       width=S(4))
        d.rectangle([0, S(FLOOR), S(W), S(H)], fill=(200, 160, 130))
        for x in range(0, W, 120):
            d.line([(S(x), S(FLOOR)), (S(x), S(H))], fill=(180, 140, 110), width=S(4))
        d.rounded_rectangle([S(330), S(400), S(750), S(480)], radius=S(16), fill=(255, 255, 255), outline=OUT_C,
                            width=S(6))
        d.text((S(540), S(441)), "~ im Ausland ~", font=font(F_HAND, S(64)), fill=(200, 80, 60), anchor="mm")
    elif name.startswith("burst"):
        c0, c1 = ((255, 210, 60), (255, 120, 170)) if name == "burst" else ((60, 220, 255), (150, 110, 255))
        d.rectangle([0, 0, S(W), S(H)], fill=c0)
        cx, cy = W / 2, 900
        for i in range(24):
            a0, a1 = i * 2 * math.pi / 24, (i + 0.5) * 2 * math.pi / 24
            d.polygon(poly_s([(cx, cy), (cx + 2000 * math.cos(a0), cy + 2000 * math.sin(a0)),
                              (cx + 2000 * math.cos(a1), cy + 2000 * math.sin(a1))]), fill=c1)
    return downsample(im)


@lru_cache(maxsize=2)
def door_slab():
    """Opened door panel (foreground) for peeking."""
    im = Image.new("RGBA", (S(240), S(FLOOR - 470)), (0, 0, 0, 0))
    d = _d(im)
    d.polygon(poly_s([(0, 0), (230, 40), (230, FLOOR - 470 - 30), (0, FLOOR - 470)]), fill=(240, 240, 245),
              outline=OUT_C, width=S(8))
    d.ellipse([S(190), S(430), S(215), S(455)], fill=(200, 170, 60), outline=OUT_C, width=S(4))
    return downsample(im)


@lru_cache(maxsize=2)
def counter_img():
    im = Image.new("RGBA", (S(560), S(380)), (0, 0, 0, 0))
    d = _d(im)
    d.rounded_rectangle([0, S(30), S(560) - 1, S(380) - 1], radius=S(12), fill=(160, 95, 50), outline=OUT_C,
                        width=S(8))
    d.rounded_rectangle([S(-10), 0, S(570), S(50)], radius=S(12), fill=(200, 130, 70), outline=OUT_C, width=S(8))
    for x in range(40, 560, 80):
        d.line([(S(x), S(70)), (S(x), S(360))], fill=(130, 75, 40), width=S(5))
    d.rounded_rectangle([S(380), S(-80), S(500), S(10)], radius=S(10), fill=(70, 70, 80), outline=OUT_C, width=S(6))
    d.rectangle([S(395), S(-65), S(485), S(-20)], fill=(120, 220, 160))
    return downsample(im)


@lru_cache(maxsize=4)
def cloud_img(w, h):
    im = Image.new("RGBA", (S(w), S(h)), (0, 0, 0, 0))
    d = _d(im)
    rng = np.random.default_rng(w + h)
    blobs = []
    n = 14
    for i in range(n):
        a = 2 * math.pi * i / n
        r = min(w, h) * 0.17 * rng.uniform(0.9, 1.15)
        blobs.append((w / 2 + (w / 2 - r - 6) * math.cos(a), h / 2 + (h / 2 - r - 6) * math.sin(a), r))
    for x, y, r in blobs:
        d.ellipse([S(x - r - 6), S(y - r - 6), S(x + r + 6), S(y + r + 6)], fill=OUT_C)
    d.ellipse([S(30), S(30), S(w - 30), S(h - 30)], fill=OUT_C)
    for x, y, r in blobs:
        d.ellipse([S(x - r), S(y - r), S(x + r), S(y + r)], fill=WHITE)
    d.ellipse([S(36), S(36), S(w - 36), S(h - 36)], fill=WHITE)
    return shadowed(downsample(im))


@lru_cache(maxsize=2)
def postcard_img():
    w, h = 560, 360
    im = Image.new("RGBA", (S(w), S(h)), (0, 0, 0, 0))
    d = _d(im)
    d.rounded_rectangle([0, 0, S(w) - 1, S(h) - 1], radius=S(18), fill=(120, 210, 250), outline=OUT_C, width=S(6))
    d.rectangle([S(6), S(230), S(w - 6), S(h - 6)], fill=(250, 220, 150))
    d.ellipse([S(400), S(40), S(500), S(140)], fill=(255, 210, 50), outline=OUT_C, width=S(5))
    d.line(poly_s([(130, 240), (150, 110)]), fill=(140, 90, 40), width=S(18))
    for a in (-150, -110, -60, -20, 20):
        r = math.radians(a)
        d.line(poly_s([(150, 110), (150 + 90 * math.cos(r), 110 + 60 * math.sin(r) + 30)]), fill=(40, 160, 70),
               width=S(16))
    d.text((S(330), S(290)), "Grüße aus", font=font(F_HAND, S(52)), fill=(200, 60, 60), anchor="mm")
    d.text((S(330), S(200)), "AUSLAND", font=font(F_HEAD, S(56)), fill=WHITE, anchor="mm", stroke_width=S(4),
           stroke_fill=OUT_C)
    return downsample(im).rotate(-5, resample=Image.BICUBIC, expand=True)


@lru_cache(maxsize=2)
def pedestal_img():
    im = Image.new("RGBA", (S(300), S(130)), (0, 0, 0, 0))
    d = _d(im)
    d.rectangle([S(20), S(10), S(280), S(125)], fill=(245, 240, 232), outline=OUT_C, width=S(6))
    d.rectangle([S(0), S(0), S(300), S(26)], fill=(255, 252, 245), outline=OUT_C, width=S(6))
    return downsample(im)


# ------------------------------------------------------------------ shots
def foam(frame, t0, t, cx, cy, n=70, seed=3):
    rng = np.random.default_rng(seed)
    dt = t - t0
    if dt < 0:
        return
    d = ImageDraw.Draw(frame)
    for i in range(n):
        delay = rng.uniform(0, 1.2)
        a = rng.uniform(-math.pi * 0.95, -math.pi * 0.05)
        sp = rng.uniform(300, 1100)
        r0 = rng.uniform(14, 46)
        u = dt - delay
        if u < 0:
            continue
        x = cx + math.cos(a) * sp * u * 0.8 + math.sin(u * 3 + i) * 20
        y = cy + math.sin(a) * sp * u + 380 * u * u - 60 * u
        r = r0 * (0.4 + 0.6 * ease_out(u * 3))
        if y > H + 60:
            continue
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 235), outline=(190, 220, 255), width=4)
        d.ellipse([x - r * 0.45, y - r * 0.55, x - r * 0.05, y - r * 0.15], fill=(220, 240, 255))


def sparkles(frame, t, cx, cy, rad=240, n=9, t0=0.0):
    if t < t0:
        return
    for i in range(n):
        ph = t * 2.2 + i * 1.7
        a = i / n * 2 * math.pi + t * 0.6
        x = cx + math.cos(a) * rad * (0.8 + 0.2 * math.sin(ph))
        y = cy + math.sin(a) * rad * 1.4
        s = 0.35 + 0.25 * (0.5 + 0.5 * math.sin(ph * 2))
        paste_c(frame, emoji("✨", 90), x, y, s=s * ease_back((t - t0) * 3))


def pop_in(frame, im, t, t0, x, y, s=1.0, rot=0.0, wobble=True, t1=None, dur=0.3):
    if t < t0 or (t1 is not None and t > t1):
        return
    p = ease_back((t - t0) / dur, 2.4)
    fade = 1.0
    if t1 is not None:
        fade = clamp01((t1 - t) / 0.15)
    r = rot + (math.sin((t - t0) * 5) * 5 if wobble else 0)
    paste_c(frame, im, x, y + (1 - fade) * 30, s=max(0.02, s * p), rot=r, alpha=fade)


def steam(frame, t, x0, x1, ybase, n=12, seed=1, alpha=110):
    rng = np.random.default_rng(seed)
    lay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i in range(n):
        ph = rng.uniform(0, 1)
        sp = rng.uniform(0.12, 0.25)
        u = (t * sp + ph) % 1
        x = rng.uniform(x0, x1) + math.sin(u * 6 + i) * 40
        y = ybase - u * 700
        r = 60 + u * 120
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(255, 255, 255, int(alpha * math.sin(math.pi * u))))
    frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(18)))


def shot_intro(f, t):
    f.alpha_composite(bg("out"))
    t0 = OFF[0]
    td = at(0, "damentag")
    p = ease_out((t - t0 - 0.0) / 1.4)
    x = lerp(150, 330, p)
    walking = p < 1
    bob = -abs(math.sin(t * 9)) * 18 if walking else 0
    expr = "shock" if t >= td else "happy"
    draw_char(f, "mann", x, s=0.88, expr=expr, mouth=0, pose="down" if t < td else "hips", bob=bob)
    # sign swinging down at "Damentag"
    if t >= td - 0.25:
        u = t - (td - 0.25)
        drop = ease_out(u / 0.35)
        ang = 22 * math.exp(-u * 2.2) * math.cos(u * 9)
        paste_c(f, sign_img(), 750, lerp(420, 860, drop), rot=ang)
    pop_in(f, emoji("😳", 150), t, td + 0.1, 470, 560)
    if t >= td:
        d = ImageDraw.Draw(f)
        for k in range(3):   # shock lines
            a = math.radians(-120 + k * 30)
            r0 = 150 + 10 * math.sin(t * 20)
            d.line([(330 + r0 * math.cos(a), 700 + r0 * math.sin(a)),
                    (330 + (r0 + 70) * math.cos(a), 700 + (r0 + 70) * math.sin(a))], fill=OUT_C, width=10)


def shot_kasse(f, t):
    f.alpha_composite(bg("kasse"))
    nod = at(2, "na")
    k_expr = "annoyed" if t < nod else "normal"
    kbob = math.sin((t - nod) * 14) * 10 if nod <= t < nod + 0.5 else 0
    draw_char(f, "kasse", 770, y=FLOOR - 40, s=0.86, expr=k_expr, mouth=speaking(2, t),
              pose="talk" if t >= nod else "hips", bob=kbob)
    paste_c(f, counter_img(), 770, FLOOR - 120)
    m_expr = "sweat" if t < OFF[2] else "happy"
    pose = "plead" if t < OFF[2] + 0.6 else "down"
    bob = math.sin(t * 7) * 8 if pose == "plead" else 0
    draw_char(f, "mann", 300, s=0.9, expr=m_expr, mouth=speaking(1, t), pose=pose, bob=bob)
    pop_in(f, emoji("🙏", 130), t, at(1, "bitte") + 0.15, 300, 520, t1=OFF[2])
    pop_in(f, bubble_text_img("NUR 5 MIN!", size=54), t, at(1, "ich"), 330, 560, t1=OFF[2] + 0.2)
    pop_in(f, emoji("🙄", 120), t, OFF[2] - 0.2, 770, 570, t1=nod + 0.1)
    pop_in(f, bubble_text_img("…na gut.", size=54, tail="right"), t, nod, 760, 560)
    pop_in(f, emoji("🥳", 120), t, at(2, "schnell") + 0.1, 220, 600)


def shot_dusche(f, t):
    f.alpha_composite(bg("dusche"))
    d = ImageDraw.Draw(f)
    rng = np.random.default_rng(7)
    for i in range(40):   # water drops
        x = 560 + rng.uniform(-70, 70) + rng.uniform(-1, 1) * 40
        y = 500 + ((t * rng.uniform(700, 1000) + rng.uniform(0, 900)) % 800)
        d.line([(x, y), (x - 3, y + 26)], fill=(90, 170, 255), width=6)
    draw_char(f, "mann", 600, s=0.9, expr="happy", mouth=int(t * 3) % 2, pose="shout" if int(t * 1.5) % 2 else
              "ear", bob=math.sin(t * 6) * 10)
    steam(f, t, 300, 900, 1250, n=10, alpha=150)
    pop_in(f, emoji("🎶", 120), t, OFF[3] + 0.4, 850, 560)
    pop_in(f, emoji("🧼", 110), t, OFF[3] + 0.8, 300, 760)


def women_walk(f, t, t0, mode="enter", nicole_kw=None, sabine_kw=None):
    p = ease_out((t - t0) / 1.2)
    bob = -abs(math.sin(t * 9)) * 14 if p < 1 else 0
    hx, gx = lerp(1350, 880, p), lerp(1150, 640, p)
    hk = dict(expr="happy", pose="down")
    gk = dict(expr="happy", pose="down")
    hk.update(sabine_kw or {})
    gk.update(nicole_kw or {})
    draw_char(f, "sabine", hx, s=0.88, flip=True, bob=bob, **hk)
    draw_char(f, "nicole", gx, s=0.88, flip=True, bob=bob, **gk)


def shot_enter(f, t):
    f.alpha_composite(bg("umkleide"))
    women_walk(f, t, at(3, "da") - 0.1, sabine_kw=dict(mouth=int(t * 5) % 2), nicole_kw=dict(mouth=int(t * 5 + 1) % 2))
    pop_in(f, emoji("👀", 120), t, at(3, "frauen"), 160, 760)


def peek_man(f, t, expr="sneaky", x=255, extra=None):
    draw_char(f, "mann", x, s=0.9, expr=expr, pose="ear", bob=math.sin(t * 2) * 4)
    f.alpha_composite(door_slab(), (0, 470))


def shot_peek(f, t):
    f.alpha_composite(bg("umkleide"))
    women_walk(f, t, -10, sabine_kw=dict(mouth=0, pose="talk"))
    tp = at(3, "der")
    sl = ease_out((t - tp) / 0.5)
    peek_man(f, t, x=lerp(60, 255, sl))
    pop_in(f, emoji("👂", 120), t, at(3, "lauscht") - 0.1, 330, 560)
    pop_in(f, emoji("🤫", 110), t, tp + 0.3, 120, 420)


def shot_story(f, t):
    f.alpha_composite(bg("umkleide"))
    women_walk(f, t, -10, sabine_kw=dict(mouth=speaking(4, t), pose="talk", expr="excited"),
               nicole_kw=dict(expr="normal"))
    peek_man(f, t, expr="sneaky")
    ta = at(4, "ausland") - 0.3
    if t >= ta:
        p = ease_back((t - ta) / 0.45, 1.8)
        for k, (cx, cy, r) in enumerate(((880, 560, 18), (840, 510, 26))):
            if t > ta + k * 0.08:
                d = ImageDraw.Draw(f)
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE, outline=OUT_C, width=5)
        paste_c(f, cloud_img(760, 520), 560, 680 + 0 * p, s=max(0.05, p))
        if p > 0.6:
            paste_c(f, postcard_img(), 560, 690, s=max(0.05, ease_back((t - ta - 0.25) / 0.4)),
                    rot=math.sin(t * 3) * 3)
    pop_in(f, emoji("✈️", 120), t, at(4, "ausland"), 860, 470)
    pop_in(f, emoji("🤨", 110), t, at(4, "sauna"), 640, 560)


def shot_statuen(f, t):
    f.alpha_composite(bg("statuen"))
    xs = (230, 540, 850)
    tz1, tz2 = at(5, "zack", 0), at(5, "zack", 1)
    tpull1 = at(5, "ziehst", 0)
    tpull2 = at(5, "ziehst", 1)
    for i, x in enumerate(xs):
        paste_c(f, pedestal_img(), x, FLOOR - 60, s=0.9)
        items, pose = (), "down"
        if i == 1:
            if t >= tz1:
                items, pose = ("broom",), "hold"
            if t >= tz2:
                items = ("broom", "bowl")
        sh = 0
        if i == 1 and (pulse(t - tpull1, 0.5) or pulse(t - tpull2, 0.5) or pulse(t - at(5, "na"), 0.9)):
            sh = math.sin(t * 60) * 6
        draw_char(f, "mann", x + sh, y=FLOOR - 120, s=0.62, expr="statue", pose=pose, items=items, gold=True,
                  flip=(i == 2))
    hip = char_point(540, CX, 655, s=0.62, y=FLOOR - 120)
    tn = at(5, "ziehst", 0)
    if t >= tn - 0.1:
        paste_c(f, censor_img(), hip[0], hip[1], s=0.9 * ease_back((t - tn + 0.1) / 0.25))
        # a hand reaches in from the right
        ph = ease_out((t - tn) / 0.4)
        tug = 30 * (pulse(t - tpull1, 0.5) + pulse(t - tpull2, 0.5) + pulse(t - at(5, "na"), 0.9))
        hx = lerp(1200, hip[0] + 90, ph) + tug
        d = ImageDraw.Draw(f)
        d.line([(hx, hip[1]), (1200, hip[1] + 120)], fill=OUT_C, width=66)
        d.line([(hx, hip[1]), (1200, hip[1] + 120)], fill=SKIN, width=52)
        d.ellipse([hx - 40, hip[1] - 40, hx + 40, hip[1] + 40], fill=SKIN, outline=OUT_C, width=6)
    pop_in(f, burst_img("ZACK!"), t, tz1, 300, 760, s=0.85, t1=tz1 + 1.1)
    pop_in(f, burst_img("ZACK!", col=(120, 230, 255)), t, tz2, 800, 760, s=0.85)
    pop_in(f, emoji("🗿", 120), t, OFF[5] + 0.3, 540, 600, t1=tn - 0.1)
    pop_in(f, emoji("😏", 120), t, at(5, "na") + 0.1, 820, 560, t1=tz1)


def shot_pose(f, t):
    f.alpha_composite(bg("umkleide"))
    tb, tsch, tst = at(6, "schnappt"), at(6, "schüssel"), at(6, "statue")
    tdoor = at(6, "stellt")
    if t < tb - 0.1:
        draw_char(f, "mann", 255, s=0.9, expr="shock", pose="ear")
        f.alpha_composite(door_slab(), (0, 470))
        pop_in(f, emoji("💡", 140), t, OFF[6] + 0.2, 330, 500)
        return
    items = ("broom",) + (("bowl",) if t >= tsch else ())
    x = lerp(420, 380, ease_io((t - tdoor) / 0.5))
    gold = t >= tst
    expr = "statue" if t >= tdoor + 0.3 else "happy"
    draw_char(f, "mann", x, s=0.9, expr=expr, pose="hold", items=items, gold=gold)
    pop_in(f, burst_img("SCHNAPP!", size=280), t, tb, 820, 620, s=0.8, t1=tdoor)
    if gold:
        u = t - tst
        flash = clamp01(1 - u / 0.25)
        if flash > 0:
            f.alpha_composite(Image.new("RGBA", f.size, (255, 250, 220, int(220 * flash))))
        sparkles(f, t, x, 950, t0=tst)
        pop_in(f, plaque_img(), t, tst + 0.25, 540, FLOOR + 70, s=0.95, wobble=False)


def shot_entdeckt(f, t):
    f.alpha_composite(bg("umkleide"))
    tsw = at(7, "pass")
    draw_char(f, "mann", 380, s=0.9, expr="statue_sweat" if t >= tsw else "statue", pose="hold",
              items=("broom", "bowl"), gold=True)
    sparkles(f, t, 380, 950, n=6)
    if t >= tsw:
        d = ImageDraw.Draw(f)
        for k in range(2):
            u = ((t - tsw) * 0.8 + k * 0.5) % 1
            x, y = 470 + k * 30, 540 + u * 120
            d.ellipse([x - 14, y - 10, x + 14, y + 22], fill=(120, 200, 255), outline=OUT_C, width=4)
    point = t >= at(7, "guck")
    women_walk(f, t, OFF[7] - 0.6,
               nicole_kw=dict(mouth=speaking(7, t), pose="point" if point else "down", expr="excited"),
               sabine_kw=dict(expr="shock" if point else "happy"))
    pop_in(f, emoji("😍", 130), t, at(7, "guck") + 0.1, 600, 500)
    pop_in(f, bubble_text_img("NEU!", col=YELLOW, size=60, jag=True), t, at(7, "jetzt"), 820, 520)


def ziehen_state(t):
    zs = [at(8, "zieht", k) for k in range(5)]
    za = [at(8, "zack", k) for k in range(2)]
    return zs, za


def close_scene(f, t, pointe=False):
    """The pulling close-up (shared by 'ziehen' and 'pointe')."""
    f.alpha_composite(bg("umkleide"))
    zs, za = ziehen_state(t)
    tug = sum(pulse(t - z, 0.45) for z in zs)
    shake_amp = 0
    for k, z in enumerate(zs):
        if pulse(t - z, 0.6):
            shake_amp = max(shake_amp, 6 + 5 * k)
    if pointe:
        shake_amp = 10 * clamp01(1 - (t - OFF[9]) / 1.5)
    sh = math.sin(t * 70) * shake_amp
    items = ("broom", "bowl")
    if t >= za[0]:
        items = ("bowl",)
    if t >= za[1]:
        items = ()
    pose = "hold" if items else "down"
    expr = "statue"
    if t >= zs[2]:
        expr = "statue_sweat"
    if t >= zs[3]:
        expr = "sweat"
    if t >= zs[4]:
        expr = "shock"
    if pointe:
        expr = "bliss"
    draw_char(f, "mann", 380 + sh, s=0.9, expr=expr, pose=pose, items=items, gold=True)
    hip = char_point(380, CX, 655, s=0.9)
    paste_c(f, censor_img(), hip[0] + sh, hip[1])
    # Nicole reaching with her right arm (mirrored sprite -> arm points left)
    reach_hand_dx = (ARMS["reach"][1][4]) * 0.9
    gx = hip[0] + reach_hand_dx + 40 + tug * 26
    if pointe:
        draw_char(f, "nicole", 760, s=0.9, expr="shout", pose="shout", mouth=1)
    else:
        draw_char(f, "nicole", gx, s=0.9, expr="excited", pose="reach", flip=True)
        draw_char(f, "sabine", 1010, s=0.86, expr="shock" if t >= zs[2] else "happy", flip=True)
    # flying broom / bowl
    for k, (img, tz) in enumerate(((broom_img(), za[0]), (bowl_img(), za[1]))):
        u = t - tz
        if 0 <= u < 1.4:
            x = lerp(hip[0] - (250 if k == 0 else -260) * 0.9, 960, ease_out(u / 0.9))
            y = 700 - 500 * u + 600 * u * u
            paste_c(f, img, x, y, rot=u * 400)
    return hip, sh


def shot_ziehen(f, t):
    hip, sh = close_scene(f, t)
    zs, za = ziehen_state(t)
    pop_in(f, burst_img("ZACK!"), t, za[0], 820, 620, s=0.8, t1=za[1])
    pop_in(f, burst_img("ZACK!", col=(120, 230, 255)), t, za[1], 820, 620, s=0.8, t1=zs[2])
    for k in (2, 3, 4):
        pos = ((880, 660), (180, 990), (600, 540))[k - 2]
        pop_in(f, burst_img("ZIEH!", col=(255, 150, 200), size=260 + 50 * (k - 2), tcol=OUT_C), t, zs[k],
               pos[0], pos[1], s=0.75, t1=OFF[9])
    if t >= zs[3]:   # steam from the statue's ears
        for k, side in enumerate((-1, 1)):
            u = ((t - zs[3]) * 1.4 + k * 0.4) % 1
            x = 380 + side * (100 + 120 * u)
            y = 690 - 220 * u
            r = 20 + 50 * u
            d = ImageDraw.Draw(f)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(220 * (1 - u))))
    pop_in(f, emoji("😳", 120), t, zs[4], 230, 760, t1=OFF[9])


def shot_pointe(f, t):
    hip, sh = close_scene(f, t, pointe=True)
    t0 = OFF[9]
    foam(f, t0, t, hip[0], hip[1] - 20, n=90)
    pop_in(f, bottle_img(), t, at(9, "shampoo") - 0.15, hip[0] - 230, hip[1] - 120, s=0.85)
    pop_in(f, bubble_text_img("TANJAAA!!!", col=YELLOW, size=64, jag=True), t, t0 + 0.05, 760, 580)
    u = t - t0
    if u < 0.3:
        f.alpha_composite(Image.new("RGBA", f.size, (255, 255, 255, int(255 * (1 - u / 0.3)))))
    rain(f, t, at(9, "shampoo"))


def rain(f, t, t0, n=26):
    if t < t0:
        return
    rng = np.random.default_rng(9)
    for i in range(n):
        ch = ("😂", "🤣", "💦", "🧴")[i % 4] if i % 7 else "😂"
        x = rng.uniform(60, 1020)
        delay = rng.uniform(0, 2.0)
        sp = rng.uniform(500, 900)
        u = t - t0 - delay
        if u < 0:
            continue
        y = -100 + sp * u
        if y > H + 100:
            continue
        paste_c(f, emoji(ch, int(rng.uniform(90, 140))), x, y, rot=math.sin(u * 4 + i) * 20)


def shot_cta(f, t):
    shot_pointe(f, min(t, OFF[10] - 0.05))
    t0 = OFF[10]
    u = t - t0
    f.alpha_composite(Image.new("RGBA", f.size, (10, 10, 20, int(170 * ease_out(u / 0.3)))))
    card = cta_card()
    paste_c(f, card, 520, 880, s=max(0.02, ease_back(u / 0.4)))
    # arrow towards TikTok's share button (right side)
    if u > 0.5:
        bob = math.sin(t * 8) * 18
        paste_c(f, emoji("👉", 150), 860 + bob, 1360, rot=-30, s=ease_back((u - 0.5) / 0.3))
        paste_c(f, emoji("📤", 120), 700, 1330, s=ease_back((u - 0.6) / 0.3))


@lru_cache(maxsize=1)
def cta_card():
    w, h = 900, 560
    im = Image.new("RGBA", (S(w), S(h)), (0, 0, 0, 0))
    d = _d(im)
    d.rounded_rectangle([0, 0, S(w) - 1, S(h) - 1], radius=S(48), fill=WHITE, outline=OUT_C, width=S(8))
    f1 = font(F_HEAD, S(56))
    lines = ["Schick das", "deinem Kumpel,", "der immer zu", "lange duscht!"]
    for i, ln in enumerate(lines):
        d.text((S(w / 2), S(100 + i * 82)), ln, font=f1, fill=(255, 60, 140) if i == 3 else OUT_C, anchor="mm")
    d.text((S(w / 2), S(470)), "Kennst du einen besseren? Ab in die Kommentare!", font=font(F_BODY_B, S(34)), fill=(110, 110, 120),
           anchor="mm")
    im = downsample(im)
    e = emoji("😂", 150)
    im2 = Image.new("RGBA", (im.width + 80, im.height + 80), (0, 0, 0, 0))
    im2.alpha_composite(im, (40, 60))
    im2.alpha_composite(e, (im2.width - e.width, 0))
    return shadowed(im2)


SHOTS = []   # (start, fn, headline)


def build_shots():
    s = [
        (0.0, shot_intro, "MANN IN DER\nFRAUENSAUNA 😳"),
        (OFF[1] - 0.1, shot_kasse, "„NUR GANZ KURZ\nDUSCHEN!“ 🙏"),
        (OFF[3] - 0.1, shot_dusche, "ER DUSCHT… 🚿"),
        (at(3, "da") - 0.15, shot_enter, "…DA KOMMEN\nZWEI FRAUEN 👀"),
        (at(3, "der") - 0.15, shot_peek, "ER LAUSCHT 👂"),
        (OFF[4] - 0.1, shot_story, "SABINE ERZÄHLT\nVOM URLAUB ✈️"),
        (OFF[5] - 0.1, shot_statuen, "DIE STATUEN-\nSAUNA 🗿"),
        (OFF[6] - 0.1, shot_pose, "PLAN B:\nSTATUE SPIELEN 🗿"),
        (OFF[7] - 0.15, shot_entdeckt, "„JETZT HABEN\nWIR DIE AUCH!“ 😍"),
        (OFF[8] - 0.15, shot_ziehen, "ZIEH… ZIEH…\nZIEH… 😳"),
        (OFF[9] - 0.02, shot_pointe, "DER SHAMPOO-\nSPENDER 🧴😂"),
        (OFF[10] - 0.05, shot_cta, None),
    ]
    return s


def shot_at(t):
    cur = 0
    for i, sh in enumerate(SHOTS):
        if t >= sh[0]:
            cur = i
    return cur


# ------------------------------------------------------------------ headline + captions
@lru_cache(maxsize=32)
def headline_img(text):
    lines = text.split("\n")
    f = font(F_HEAD, S(70))
    ef = ImageFont.truetype(F_EMOJI, 109)
    parts = []
    for ln in lines:
        words = ln.split(" ")
        emo = [w for w in words if w and ord(w[0]) > 0x2000 and not w[0].isalpha() and w[0] not in "„“…"]
        txt = " ".join(w for w in words if w not in emo)
        parts.append((txt, "".join(emo)))
    widths = [f.getlength(tx) / SS + (len(e) * 84 if e else 0) for tx, e in parts]
    w = int(max(widths) + 80)
    lh = 96
    h = lh * len(lines) + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, ((tx, e), lw) in enumerate(zip(parts, widths)):
        y = 20 + i * lh
        x0 = (w - lw) / 2
        d.rounded_rectangle([x0 - 26, y, x0 + lw + 26, y + lh - 8], radius=22, fill=YELLOW if i % 2 == 0 else WHITE,
                            outline=OUT_C, width=6)
        big = Image.new("RGBA", (S(lw + 10), S(lh)), (0, 0, 0, 0))
        _d(big).text((0, S(lh / 2 - 4)), tx, font=f, fill=OUT_C, anchor="lm")
        big = downsample(big)
        im.alpha_composite(big, (int(x0), y))
        if e:
            ex = x0 + f.getlength(tx) / SS + 14
            for ch in e:
                eim = emoji(ch, 70)
                im.alpha_composite(eim, (int(ex - 20), int(y + (lh - 8) / 2 - eim.height / 2)))
                ex += 84
    return shadowed(im.rotate(-2, resample=Image.BICUBIC, expand=True), dy=8, blur=10, alpha=0.35)


def draw_headline(f, t, si):
    start, _, text = SHOTS[si]
    if not text:
        return
    p = ease_back((t - start) / 0.3, 2.0) if si else 1.0
    img = headline_img(text)
    s = max(0.05, p) * min(1.0, 960 / img.width)
    paste_c(f, img, W / 2, 300 + math.sin(t * 2) * 4, s=s)


CAPS = []


def build_caps():
    caps = []
    for li, ln in enumerate(TIM):
        words = [dict(text=w["text"], start=OFF[li] + w["start"], end=OFF[li] + w["end"]) for w in ln["words"]]
        # restore punctuation from the script text
        src = ln["text"].replace("…", " ").split()
        chunk = []
        j = 0
        for w in words:
            tok = src[j] if j < len(src) else w["text"]
            j += 1
            w["text"] = tok.strip("„“")
            chunk.append(w)
            end_p = tok[-1] in ",.!?:"
            if end_p or len(chunk) >= 3 or sum(len(x["text"]) for x in chunk) > 14:
                caps.append(chunk)
                chunk = []
        if chunk:
            caps.append(chunk)
    out = []
    for i, ch in enumerate(caps):
        nxt = caps[i + 1][0]["start"] if i + 1 < len(caps) else TOTAL
        out.append(dict(words=ch, start=ch[0]["start"] - 0.05, end=min(nxt - 0.05, ch[-1]["end"] + 0.6)))
    return out


SPEAKER_COL = {"erz": WHITE, "mann": (140, 220, 255), "kasse": (150, 255, 200), "sabine": (255, 170, 210),
               "nicole": (255, 220, 120), "schrei": (255, 220, 120)}


@lru_cache(maxsize=1024)
def cap_img(ci, active):
    c = CAPS[ci]
    f = font(F_CAP, 84)
    sp = f.getlength(" ")
    ws = [f.getlength(w["text"]) for w in c["words"]]
    tw = sum(ws) + sp * (len(ws) - 1)
    im = Image.new("RGBA", (int(tw + 60), 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 30
    for i, (w, ww) in enumerate(zip(c["words"], ws)):
        d.text((x, 70), w["text"], font=f, fill=YELLOW if i == active else WHITE, anchor="lm",
               stroke_width=11, stroke_fill=(0, 0, 0))
        x += ww + sp
    return shadowed(im, dy=6, blur=8, alpha=0.5, pad=20)


def draw_caption(f, t):
    if t >= OFF[10] - 0.05:
        return
    for ci, c in enumerate(CAPS):
        if c["start"] <= t < c["end"]:
            act = max([i for i, w in enumerate(c["words"]) if t >= w["start"]] or [0])
            img = cap_img(ci, act)
            p = clamp01((t - c["start"]) / 0.12)
            s = (0.8 + 0.2 * ease_back(p, 2.2)) * min(1.0, 900 / img.width)
            paste_c(f, img, W / 2, 1480, s=s)
            return


def draw_progress(f, t):
    d = ImageDraw.Draw(f)
    d.rounded_rectangle([40, 150, W - 40, 160], radius=5, fill=(0, 0, 0, 60))
    d.rounded_rectangle([40, 150, 40 + (W - 80) * clamp01(t / TOTAL), 160], radius=5, fill=(255, 80, 150))


def init():
    global SHOTS, CAPS
    SHOTS = build_shots()
    CAPS = build_caps()


def render_frame(fi):
    t = fi / FPS
    si = shot_at(t)
    start, fn, _ = SHOTS[si]
    stage = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    fn(stage, t)
    # punch-in on every cut
    z = 1 + 0.06 * (1 - ease_out((t - start) / 0.3)) if si else 1.0
    fx, fy = W / 2, 900
    if z > 1.001:
        cw, ch = W / z, H / z
        x0 = min(max(0, fx - cw / 2), W - cw)
        y0 = min(max(0, fy - ch / 2), H - ch)
        stage = stage.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    draw_headline(stage, t, si)
    draw_caption(stage, t)
    draw_progress(stage, t)
    return stage.convert("RGB").tobytes()


# ------------------------------------------------------------------ sound
SR = 48000


def _env(n, a, dcy):
    tt = np.arange(n) / SR
    return np.minimum(1, tt / max(a, 1e-4)) * np.exp(-tt / dcy)


def sfx_pop():
    n = int(0.09 * SR)
    tt = np.arange(n) / SR
    fr = 600 + 1000 * (tt / tt[-1])
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * _env(n, 0.002, 0.03) * 0.6


def sfx_whoosh(rng, dur=0.35):
    n = int(dur * SR)
    noise = rng.standard_normal(n)
    k = np.hanning(200)
    k /= k.sum()
    lp = np.convolve(noise, k, mode="same")
    return (noise * 0.25 + lp * 4) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * 0.35


def sfx_boing():
    n = int(0.6 * SR)
    tt = np.arange(n) / SR
    fr = 180 + 120 * np.exp(-tt * 6) * np.sin(2 * np.pi * 14 * tt) + 160 * np.exp(-tt * 4)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * _env(n, 0.003, 0.25) * 0.8


def sfx_thud(rng):
    n = int(0.35 * SR)
    tt = np.arange(n) / SR
    body = np.sin(2 * np.pi * (55 + 70 * np.exp(-tt * 30)) * tt) * _env(n, 0.001, 0.1)
    return (body + rng.standard_normal(n) * _env(n, 0.0005, 0.015) * 0.4) * 0.9


def sfx_chime():
    n = int(0.9 * SR)
    tt = np.arange(n) / SR
    out = np.zeros(n)
    for k, fr in enumerate((1568, 2093, 2637, 3136)):
        st = int(k * 0.06 * SR)
        out[st:] += np.sin(2 * np.pi * fr * tt[: n - st]) * _env(n - st, 0.002, 0.25) * 0.18
    return out


def sfx_squeak():
    n = int(0.22 * SR)
    tt = np.arange(n) / SR
    fr = 900 + 900 * (tt / tt[-1]) + 60 * np.sin(2 * np.pi * 30 * tt)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * tt / tt[-1]) * 0.35


def sfx_slide(dur=1.3):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    fr = 350 * (4.5 ** (tt / dur)) * (1 + 0.012 * np.sin(2 * np.pi * 6 * tt))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.minimum(1, tt / 0.1) * 0.28


def sfx_splash(rng):
    n = int(1.2 * SR)
    noise = rng.standard_normal(n)
    k = np.hanning(30)
    k /= k.sum()
    hp = noise - np.convolve(noise, np.hanning(400) / np.hanning(400).sum(), mode="same")
    return (np.convolve(hp, k, mode="same") * 1.6) * _env(n, 0.005, 0.35) * 0.7


def sfx_water(rng, dur):
    n = int(dur * SR)
    noise = rng.standard_normal(n)
    hp = noise - np.convolve(noise, np.hanning(60) / np.hanning(60).sum(), mode="same")
    env = np.minimum(1, np.minimum(np.arange(n) / SR / 0.3, (n - np.arange(n)) / SR / 0.3))
    return hp * env * 0.07


def music(dur, quiet):
    """Bouncy comedy bed: oom-pah bass + pizzicato melody (C major), ducked where `quiet` says."""
    n = int(dur * SR)
    out = np.zeros(n)
    bpm = 118
    beat = 60 / bpm
    prog = [(130.81, [261.63, 329.63, 392.0]), (98.0, [246.94, 293.66, 392.0]),
            (110.0, [261.63, 329.63, 440.0]), (87.31, [261.63, 349.23, 440.0])]
    mel = [784, 659, 523, 659, 784, 880, 784, 0, 698, 587, 494, 587, 698, 784, 698, 0,
           659, 523, 440, 523, 659, 784, 659, 0, 698, 880, 698, 587, 523, 0, 0, 0]

    def pluck(fr, L, amp):
        tt = np.arange(L) / SR
        return (np.sin(2 * np.pi * fr * tt) + 0.4 * np.sin(4 * np.pi * fr * tt)) * _env(L, 0.003, 0.09) * amp

    i = 0
    tb = 0.0
    while tb < dur:
        s0 = int(tb * SR)
        bass, ch = prog[(i // 4) % 4]
        L = min(int(0.3 * SR), n - s0)
        if L > 0:
            if i % 2 == 0:
                out[s0:s0 + L] += pluck(bass, L, 0.55)
            else:
                for fr in ch:
                    out[s0:s0 + L] += pluck(fr, L, 0.13)
            m = mel[(i * 2) % len(mel)], mel[(i * 2 + 1) % len(mel)]
            for k, fr in enumerate(m):
                st = s0 + int(k * beat / 2 * SR)
                L2 = min(int(0.2 * SR), n - st)
                if fr and L2 > 0:
                    out[st:st + L2] += pluck(fr, L2, 0.12)
        tb += beat
        i += 1
    gain = np.ones(n)
    for a, b, g in quiet:
        ia, ib = int(a * SR), int(b * SR)
        gain[ia:ib] = np.minimum(gain[ia:ib], g)
    k = np.hanning(int(0.15 * SR))
    k /= k.sum()
    gain = np.convolve(gain, k, mode="same")
    fade = np.minimum(1, (n - np.arange(n)) / SR / 1.2)
    return out * gain * fade


def make_audio(path):
    rng = np.random.default_rng(5)
    n = int(TOTAL * SR) + SR
    fx = np.zeros(n)

    def put(sig, t, g=1.0):
        i = int(max(0, t) * SR)
        sig = sig[: max(0, n - i)]
        fx[i:i + len(sig)] += sig * g

    for st, fn, _ in SHOTS[1:]:
        put(sfx_whoosh(rng), st - 0.12, 0.8)
    put(sfx_thud(rng), at(0, "damentag") - 0.05)
    put(sfx_boing(), at(0, "damentag") + 0.15, 0.6)
    put(sfx_pop(), at(1, "bitte") + 0.15)
    put(sfx_pop(), at(2, "na"))
    put(sfx_water(rng, at(3, "da") - OFF[3] + 0.2), OFF[3] - 0.1)
    put(sfx_pop(), at(3, "lauscht") - 0.1)
    put(sfx_pop(), at(4, "ausland") - 0.3)
    put(sfx_squeak(), at(5, "ziehst", 0))
    put(sfx_squeak(), at(5, "ziehst", 1))
    for k in range(2):
        put(sfx_boing(), at(5, "zack", k))
    put(sfx_pop(), at(6, "schnappt"))
    put(sfx_pop(), at(6, "schüssel"))
    put(sfx_thud(rng), at(6, "statue"))
    put(sfx_chime(), at(6, "statue") + 0.1)
    put(sfx_chime(), at(7, "jetzt"), 0.7)
    zs, za = ziehen_state(0)
    for z in zs:
        put(sfx_squeak(), z)
    for z in za:
        put(sfx_boing(), z)
    put(sfx_slide(OFF[9] - zs[3]), zs[3], 0.9)
    put(sfx_splash(rng), OFF[9])
    for k in range(10):
        put(sfx_pop(), OFF[9] + 0.1 + k * 0.11, 0.5)
    put(sfx_pop(), OFF[10] + 0.05)
    quiet = [(zs[3], OFF[9], 0.15), (0, OFF[0] + 0.01, 1.0)]
    bed = music(TOTAL + 1, quiet)

    voice = BUILD / "voice_only.wav"
    filt = []
    inputs = []
    for i, ln in enumerate(TIM):
        inputs += ["-i", ln["audio"]]
        filt.append(f"[{i}:a]atrim=0:{ln['words'][-1]['end'] + 0.25:.3f},adelay={int(OFF[i] * 1000)}:all=1,"
                    f"aresample=48000[a{i}]")
    filt.append("".join(f"[a{i}]" for i in range(len(TIM))) + f"amix=inputs={len(TIM)}:normalize=0,"
                f"apad=whole_dur={TOTAL + 0.5:.2f},loudnorm=I=-16:TP=-2:LRA=11[v]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt), "-map",
                    "[v]", "-ac", "1", "-ar", "48000", str(voice)], check=True)
    with wave.open(str(voice)) as w:
        v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
    mix = np.zeros(max(n, len(v)))
    mix[: len(v)] += v
    mix[: len(fx)] += fx * 0.35
    mix[: len(bed)] += bed[: len(mix)] * 0.09
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    mix = mix[: int((TOTAL + 0.2) * SR)]
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32000).astype(np.int16).tobytes())


def main():
    init()
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        (BUILD / "stills").mkdir(exist_ok=True)
        for tt in [float(x) for x in sys.argv[2:]]:
            Image.frombytes("RGB", (W, H), render_frame(int(tt * FPS))).save(BUILD / "stills" / f"t{tt:05.1f}.png")
        return
    if len(sys.argv) > 1 and sys.argv[1] == "times":
        for st, fn, hl in SHOTS:
            print(f"{st:6.2f}  {fn.__name__:15s} {hl!r}")
        print("total", round(TOTAL, 2))
        return
    out = ROOT / os.environ.get("VIDEO_OUT", "sauna-witz-video.mp4")
    audio = BUILD / "mix.wav"
    make_audio(audio)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(audio), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-profile:v", "high",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
           "-t", f"{NFRAMES / FPS:.3f}", str(out)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(os.cpu_count(), initializer=init) as pool:
        for i, buf in enumerate(pool.imap(render_frame, range(NFRAMES), chunksize=8)):
            ff.stdin.write(buf)
            if i % 300 == 0:
                print(f"frame {i}/{NFRAMES}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("done", out, f"{NFRAMES / FPS:.2f}s")


if __name__ == "__main__":
    main()
