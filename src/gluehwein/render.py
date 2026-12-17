"""Glühwein-Rennen (1080x1920, 30 fps, <= 40 s).

Side-by-side race in the style of the viral "Wanne vs. Dusche" format:
two figures (Max 80 kg, Lisa 60 kg) each stand in a tall glass that fills
with Glühwein as their blood alcohol rises; big live counters, a clock,
dashed threshold lines (0,5 / 1,1 Promille), headline box that changes per
scene, stamps at the climax and a night fast-forward as the twist.

    python3 tts.py && python3 render.py            # -> ../../gluehwein-rennen.mp4
    python3 render.py preview 3 12 25 33           # stills -> build/gluehwein/stills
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

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build" / "gluehwein"
OUT = ROOT / os.environ.get("VIDEO_OUT", "gluehwein-rennen.mp4")
FONTS = ROOT / "fonts"
W, H, FPS = 1080, 1920, 30
SR = 48000

F_HEAD = str(FONTS / "Unbounded_900Black.ttf")
F_HEAD_B = str(FONTS / "Unbounded_700Bold.ttf")
F_BODY_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_CAP = "/usr/share/fonts/opentype/inter/Inter-Black.otf"

YEL = (255, 214, 10)
WHITE = (255, 255, 255)
RED = (235, 77, 75)
GREEN = (60, 200, 120)
WINE = (150, 22, 52)
WINE_L = (205, 60, 90)
SKIN = (245, 200, 160)
SKIN_D = (225, 170, 130)

# columns
CX = (290, 790)
GLASS_W, GLASS_TOP, GLASS_BOT = 330, 600, 1270
PMAX = 1.6


def y_of(p):
    return GLASS_BOT - 18 - (GLASS_BOT - GLASS_TOP - 40) * min(p, PMAX) / PMAX


@lru_cache(maxsize=None)
def font(path, size):
    return ImageFont.truetype(path, size)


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


def lerp_col(a, b, t):
    return tuple(int(lerp(a[i], b[i], t)) for i in range(len(a)))


# ---------------------------------------------------------------- timeline
TIM = json.loads((BUILD / "timings.json").read_text())
PAD_IN, PAD_OUT, GAP, LEAD, TAIL = 0.04, 0.14, 0.08, 0.15, 1.0
SCN = []          # per scene: dict(start, end, clip_from, clip_to, words[abs])
_t = LEAD
for sc in TIM:
    a = max(0.0, sc["words"][0]["start"] - PAD_IN)
    b = min(sc["duration"], sc["words"][-1]["end"] + PAD_OUT)
    words = [{"text": w["text"], "start": _t + w["start"] - a, "end": _t + w["end"] - a} for w in sc["words"]]
    SCN.append({"start": _t, "end": _t + (b - a), "a": a, "b": b, "words": words, "audio": sc["audio"]})
    _t += (b - a) + GAP
TOTAL = min(_t - GAP + TAIL, 40.0)
NFRAMES = int(TOTAL * FPS)
KEYS = ["hook", "intro", "cup1", "cup2", "cup3", "night", "cta"]
S = {k: SCN[i] for i, k in enumerate(KEYS)}


def word_t(key, word, occ=0):
    n = 0
    for w in S[key]["words"]:
        if w["text"].strip(",.:!?").lower().startswith(word.lower()):
            if n == occ:
                return w["start"]
            n += 1
    return S[key]["start"]


T_CUP = [word_t("cup1", "Becher"), word_t("cup2", "Becher"), word_t("cup3", "Becher")]
T_FAHRVERBOT = word_t("cup2", "fünfhundert")
T_LAPPEN = word_t("cup3", "Führerschein")
T_STRAF = word_t("cup3", "Straftat")
T_NIGHT0 = S["night"]["start"] + 0.2
T_NIGHT1 = S["night"]["end"] - 0.1
T_CTA = S["cta"]["start"]

# promille model (Widmark, 16 g per 0,2 l Becher, 0,1 Promille/h Abbau)
PER = (16 / (80 * 0.68), 16 / (60 * 0.55))
CUP_CLOCK = [19 * 60, 19 * 60 + 45, 20 * 60 + 30]       # minutes
NIGHT_END_CLOCK = 33 * 60 + 40                           # 09:40 next day


def level_at_clock(i, mins):
    tot = 0.0
    for k, c in enumerate(CUP_CLOCK):
        if mins >= c:
            tot += PER[i]
    first = CUP_CLOCK[0]
    return max(0.0, tot - 0.1 * max(0.0, mins - first) / 60.0)


def state(t):
    """clock minutes, levels (displayed), cups."""
    cups = sum(1 for tc in T_CUP if t >= tc)
    if t < T_CUP[0]:
        clock = CUP_CLOCK[0] - 10
        lv = [0.0, 0.0]
    elif t < T_NIGHT0:
        k = cups - 1
        prev_clock = CUP_CLOCK[k - 1] if k > 0 else CUP_CLOCK[0]
        u = ease_io((t - T_CUP[k]) / 0.8)
        clock = lerp(prev_clock, CUP_CLOCK[k], u)
        before = [level_at_clock(i, prev_clock) if k > 0 else 0.0 for i in range(2)]
        after = [level_at_clock(i, CUP_CLOCK[k]) for i in range(2)]
        r = ease_out((t - T_CUP[k] - 0.25) / 1.3)
        lv = [lerp(before[i], after[i], r) for i in range(2)]
    else:
        u = clamp01((t - T_NIGHT0) / (T_NIGHT1 - T_NIGHT0))
        u = u ** 1.15
        clock = lerp(CUP_CLOCK[2], NIGHT_END_CLOCK, u)
        lv = [level_at_clock(i, clock) for i in range(2)]
    return clock, lv, cups


def fmt_clock(m):
    m = int(m) % (24 * 60)
    return f"{m // 60:02d}:{m % 60:02d}"


def fmt_p(p):
    return f"{p:.2f}".replace(".", ",") + " ‰"


# ---------------------------------------------------------------- assets
def make_bg():
    g = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([16, 30, 66]), np.array([8, 16, 38])
    arr = (top * (1 - g) + bot * g)[:, None, :].repeat(W, 1).astype(np.uint8).reshape(H, W, 3)
    im = Image.fromarray(arr).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=(255, 255, 255, 9))
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 9))
    # floor band
    d.rectangle([0, GLASS_BOT + 10, W, H], fill=(6, 12, 30, 150))
    return im


def tint_bg(col):
    g = np.linspace(0, 1, H)[:, None]
    top, bot = np.array(col[0]), np.array(col[1])
    arr = (top * (1 - g) + bot * g)[:, None, :].repeat(W, 1).astype(np.uint8).reshape(H, W, 3)
    im = Image.fromarray(arr).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=(255, 255, 255, 9))
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 9))
    d.rectangle([0, GLASS_BOT + 10, W, H], fill=(6, 12, 30, 150))
    return im


def text_w(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


@lru_cache(maxsize=64)
def yellow_box(text, size=76):
    f = font(F_HEAD, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = text_w(tmp, text, f)
    pw, ph = tw + 70, size + 58
    im = Image.new("RGBA", (pw + 40, ph + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([24, 26, 24 + pw, 26 + ph], 22, fill=(0, 0, 0, 110))
    d.rounded_rectangle([18, 16, 18 + pw, 16 + ph], 22, fill=YEL)
    d.text((18 + pw / 2, 16 + ph / 2 + 2), text, font=f, fill=(15, 15, 20), anchor="mm")
    return im.rotate(2.2, resample=Image.BICUBIC, expand=True)


@lru_cache(maxsize=16)
def stamp_img(text, col=RED, size=88, sub=None):
    f = font(F_HEAD, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = text_w(tmp, text, f)
    pw = tw + 90
    ph = size + 70 + (54 if sub else 0)
    im = Image.new("RGBA", (pw + 60, ph + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([36, 40, 36 + pw, 40 + ph], 26, fill=(0, 0, 0, 120))
    d.rounded_rectangle([28, 28, 28 + pw, 28 + ph], 26, fill=col, outline=WHITE, width=8)
    d.text((28 + pw / 2, 28 + 35 + size / 2), text, font=f, fill=WHITE, anchor="mm")
    if sub:
        d.text((28 + pw / 2, 28 + 35 + size + 34), sub, font=font(F_HEAD_B, 36), fill=WHITE, anchor="mm")
    return im.rotate(-8, resample=Image.BICUBIC, expand=True)


@lru_cache(maxsize=None)
def mug_img(s=1.0):
    w, h = int(120 * s), int(130 * s)
    im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    S2 = 2 * s
    # steam
    for k, x0 in enumerate((30, 52, 74)):
        pts = [(x0 * S2 + 6 * S2 * math.sin(j / 3 + k), (8 + j * 3) * S2) for j in range(8)]
        d.line(pts, fill=(255, 255, 255, 150), width=int(4 * S2))
    # handle
    d.ellipse([78 * S2, 50 * S2, 112 * S2, 96 * S2], outline=(200, 40, 50), width=int(9 * S2))
    # body
    d.rounded_rectangle([14 * S2, 38 * S2, 90 * S2, 124 * S2], int(12 * S2), fill=(210, 45, 55))
    d.rectangle([14 * S2, 38 * S2, 90 * S2, 50 * S2], fill=(120, 15, 35))
    # white star / heart decoration
    cx, cy = 52 * S2, 88 * S2
    r1, r2 = 16 * S2, 7 * S2
    pts = []
    for j in range(10):
        a = -math.pi / 2 + j * math.pi / 5
        r = r1 if j % 2 == 0 else r2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=(255, 240, 200))
    return im.resize((w, h), Image.LANCZOS)


@lru_cache(maxsize=None)
def emoji(ch, size):
    f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
    im = im.crop(im.getbbox())
    r = size / max(im.size)
    return im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)


SNOW = [(random.Random(i).uniform(0, W), random.Random(i * 7).uniform(0, H),
         random.Random(i * 13).uniform(2, 6), random.Random(i * 17).uniform(30, 90)) for i in range(70)]


# ---------------------------------------------------------------- figure
def draw_person(im, cx, feet_y, who, p, t, holding):
    """Flat cartoon person, drunker with higher p. who: 0 Max, 1 Lisa."""
    ss = 2
    w, h = 300, 720
    L = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)

    def R(v):
        return v * ss

    shirt = (40, 170, 160) if who == 0 else (232, 92, 140)
    pants = (40, 70, 160) if who == 0 else (60, 55, 95)
    hat = (220, 50, 55) if who == 0 else (250, 250, 250)
    hat_b = (255, 255, 255) if who == 0 else (230, 80, 120)
    hx, hy = 150, 150           # head center
    # legs
    for dx in (-30, 30):
        d.rounded_rectangle([R(hx + dx - 22), R(390), R(hx + dx + 22), R(h - 8)], R(18), fill=pants)
        d.ellipse([R(hx + dx - 30), R(h - 40), R(hx + dx + 34), R(h - 4)], fill=(30, 30, 40))
    # torso
    d.rounded_rectangle([R(hx - 70), R(225), R(hx + 70), R(420)], R(44), fill=shirt)
    if who == 1:
        d.polygon([(R(hx - 70), R(380)), (R(hx + 70), R(380)), (R(hx + 92), R(470)), (R(hx - 92), R(470))], fill=shirt)
    # arms
    d.rounded_rectangle([R(hx - 98), R(240), R(hx - 60), R(400)], R(19), fill=shirt)
    d.ellipse([R(hx - 100), R(385), R(hx - 58), R(425)], fill=SKIN)
    if holding:
        # right arm bent up holding a mug
        d.line([(R(hx + 68), R(255)), (R(hx + 108), R(330)), (R(hx + 92), R(270))], fill=shirt, width=R(38), joint="curve")
        d.ellipse([R(hx + 72), R(240), R(hx + 112), R(280)], fill=SKIN)
    else:
        d.rounded_rectangle([R(hx + 60), R(240), R(hx + 98), R(400)], R(19), fill=shirt)
        d.ellipse([R(hx + 58), R(385), R(hx + 100), R(425)], fill=SKIN)
    # neck + head
    d.rectangle([R(hx - 16), R(200), R(hx + 16), R(235)], fill=SKIN_D)
    if who == 1:   # long hair behind head
        for sx in (-1, 1):
            x0, x1 = (hx - 80, hx - 34) if sx < 0 else (hx + 34, hx + 80)
            d.rounded_rectangle([R(x0), R(100), R(x1), R(300)], R(22), fill=(170, 95, 40))
        d.ellipse([R(hx - 72), R(hy - 78), R(hx + 72), R(hy + 30)], fill=(170, 95, 40))
    d.ellipse([R(hx - 66), R(hy - 70), R(hx + 66), R(hy + 66)], fill=SKIN)
    # cheeks get redder
    ch = int(60 + 150 * clamp01(p / 1.2))
    for dx in (-38, 38):
        d.ellipse([R(hx + dx - 17), R(hy + 14), R(hx + dx + 17), R(hy + 38)], fill=(240, 90, 90, ch))
    # eyes: open -> droopy
    droop = clamp01((p - 0.2) / 0.9)
    for dx in (-24, 24):
        ex, ey = hx + dx, hy - 2
        if droop < 0.15:
            d.ellipse([R(ex - 8), R(ey - 10), R(ex + 8), R(ey + 10)], fill=(30, 30, 40))
        else:
            d.ellipse([R(ex - 9), R(ey - 9), R(ex + 9), R(ey + 9)], fill=(30, 30, 40))
            lid = ey - 9 + 18 * min(droop, 0.85)
            d.rectangle([R(ex - 11), R(ey - 12), R(ex + 11), R(lid)], fill=SKIN)
            d.line([(R(ex - 11), R(lid)), (R(ex + 11), R(lid))], fill=(120, 70, 60), width=R(3))
    # mouth
    if p < 0.4:
        d.arc([R(hx - 20), R(hy + 10), R(hx + 20), R(hy + 40)], 15, 165, fill=(120, 40, 40), width=R(5))
    else:
        pts = [(R(hx - 22 + j * 4), R(hy + 32 + 4 * math.sin(j * 1.3 + t * 6) * droop)) for j in range(12)]
        d.line(pts, fill=(120, 40, 40), width=R(5))
    # beanie
    d.chord([R(hx - 70), R(hy - 104), R(hx + 70), R(hy + 8)], 180, 360, fill=hat)
    d.rounded_rectangle([R(hx - 74), R(hy - 50), R(hx + 74), R(hy - 22)], R(12), fill=hat_b)
    d.ellipse([R(hx - 18), R(hy - 126), R(hx + 18), R(hy - 90)], fill=hat_b)
    L = L.resize((w, h), Image.LANCZOS)
    if holding:
        L.alpha_composite(mug_img(0.62), (hx + 66, 205))
    # sway
    ang = math.sin(t * 2.2 + who) * 9 * clamp01(p / 1.2)
    L = L.rotate(ang, resample=Image.BICUBIC, center=(w / 2, h), expand=False)
    im.paste(L, (int(cx - w / 2), int(feet_y - h)), L)


# ---------------------------------------------------------------- frame
BG = None
BG_RED = None
BG_NIGHT = None


def init():
    global BG, BG_RED, BG_NIGHT
    BG = make_bg()
    BG_RED = tint_bg(((70, 18, 30), (30, 8, 16)))
    BG_NIGHT = tint_bg(((6, 10, 26), (3, 5, 14)))


HEAD = {
    "hook": ("Ein Glühwein geht noch?", "MYTHOS?"),
    "intro": ("Gleich viel getrunken", "GLEICHE PROMILLE?"),
    "cup1": ("Erster Becher", "WER LIEGT VORNE?"),
    "cup2": ("Zweiter Becher", "BEIDE ÜBER 0,5!"),
    "cup3": ("Dritter Becher", "LAPPEN WEG?"),
    "night": ("Am Morgen danach", "WANN NÜCHTERN?"),
    "cta": ("Und du?", "WIE VIELE BECHER?"),
}


def scene_at(t):
    k = 0
    for i, s in enumerate(SCN):
        if t >= s["start"] - 0.05:
            k = i
    return KEYS[k]


def paste_scaled(im, src, cx, cy, sc, alpha=1.0):
    if sc <= 0.01 or alpha <= 0.01:
        return
    s2 = src.resize((max(1, int(src.width * sc)), max(1, int(src.height * sc))), Image.BICUBIC)
    if alpha < 1:
        a = s2.getchannel("A").point(lambda v: int(v * alpha))
        s2.putalpha(a)
    im.paste(s2, (int(cx - s2.width / 2), int(cy - s2.height / 2)), s2)


def render(t):
    key = scene_at(t)
    clock, lv, cups = state(t)
    im = BG.copy()
    # background mood
    red_amt = ease_out((t - T_LAPPEN) / 0.5) * (1 - ease_io((t - T_NIGHT0) / 0.8)) if t > T_LAPPEN else 0
    night_amt = ease_io((t - T_NIGHT0) / 0.8) if t > T_NIGHT0 else 0
    if red_amt > 0:
        im = Image.blend(im, BG_RED, red_amt * 0.9)
    if night_amt > 0:
        im = Image.blend(im, BG_NIGHT, night_amt * 0.9)
    d = ImageDraw.Draw(im, "RGBA")

    # snow
    for (x, y, r, sp) in SNOW:
        yy = (y + t * sp) % H
        xx = x + 14 * math.sin(t * 0.8 + y)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, 70))

    # moon / sun in night scene
    if night_amt > 0:
        u = clamp01((t - T_NIGHT0) / (T_NIGHT1 - T_NIGHT0))
        e = emoji("🌙" if u < 0.7 else "☀️", 90)
        a = night_amt * (1 - abs(u - 0.7) * 0 if True else 1)
        paste_scaled(im, e, 975, 120 - 20 * math.sin(u * math.pi), 1.0, min(1.0, night_amt))

    # headline
    small, box = HEAD[key]
    ks = S[key]["start"]
    pop = ease_back((t - ks + 0.05) / 0.35)
    d.text((540, 120), small, font=font(F_HEAD_B, 44), fill=WHITE, anchor="mm")
    paste_scaled(im, yellow_box(box), 540, 232, 0.6 + 0.4 * pop)

    # column labels + counters
    names = ("MAX · 80 kg", "LISA · 60 kg")
    for i in range(2):
        cx = CX[i]
        d.text((cx, 372), names[i], font=font(F_HEAD_B, 34), fill=(210, 220, 240), anchor="mm")
        col = WHITE
        if lv[i] >= 1.1:
            col = RED
        elif lv[i] >= 0.5:
            col = YEL
        if t > T_NIGHT0 and lv[i] <= 0.0001:
            col = GREEN
        bump = 0
        for tc in T_CUP:
            if 0.25 < t - tc < 1.6:
                bump = 0.06 * math.sin((t - tc - 0.25) / 1.35 * math.pi)
        f = font(F_HEAD, int(84 * (1 + bump)))
        d.text((cx, 452), fmt_p(lv[i]), font=f, fill=col, anchor="mm")

    # glasses
    for i in range(2):
        cx = CX[i]
        x0, x1 = cx - GLASS_W // 2, cx + GLASS_W // 2
        d.rounded_rectangle([x0, GLASS_TOP, x1, GLASS_BOT], 26, fill=(255, 255, 255, 16))
        holding = (cups > 0 and t < T_NIGHT0)
        draw_person(im, cx, GLASS_BOT - 14, i, lv[i], t, holding)
        d = ImageDraw.Draw(im, "RGBA")
        # liquid
        ly = y_of(lv[i])
        lcol = WINE
        if i == 1 and t > T_LAPPEN:
            lcol = lerp_col(WINE, (215, 35, 40), red_amt)
        if lv[i] > 0.002:
            wave_pts = [(x, ly + 6 * math.sin(x / 34 + t * 3.2 + i)) for x in range(x0 + 6, x1 - 5, 6)]
            poly = [(x0 + 6, GLASS_BOT - 8)] + wave_pts + [(x1 - 6, GLASS_BOT - 8)]
            d.polygon(poly, fill=lcol + (175,))
            d.line(wave_pts, fill=lerp_col(lcol, WHITE, 0.45) + (220,), width=5)
            # bubbles
            for b in range(6):
                bx = x0 + 30 + (b * 53) % (GLASS_W - 60)
                by = GLASS_BOT - 20 - ((t * 60 + b * 97) % max(1, (GLASS_BOT - ly - 30)))
                d.ellipse([bx - 5, by - 5, bx + 5, by + 5], outline=(255, 255, 255, 90), width=2)
        # glass outline + shine
        d.rounded_rectangle([x0, GLASS_TOP, x1, GLASS_BOT], 26, outline=(235, 240, 255, 200), width=6)
        d.line([(x0 + 22, GLASS_TOP + 40), (x0 + 22, GLASS_TOP + 260)], fill=(255, 255, 255, 70), width=8)

    # threshold lines
    for p, col, lab in ((0.5, YEL, "0,5 ‰"), (1.1, RED, "1,1 ‰")):
        y = y_of(p)
        for x in range(40, W - 40, 34):
            d.line([(x, y), (x + 18, y)], fill=col + (235,), width=5)
        f = font(F_HEAD, 28)
        tw = text_w(d, lab, f)
        d.rounded_rectangle([540 - tw / 2 - 14, y - 22, 540 + tw / 2 + 14, y + 22], 10, fill=col)
        d.text((540, y + 1), lab, font=f, fill=(15, 15, 20) if col == YEL else WHITE, anchor="mm")

    # under the glasses: cups + clock
    for i in range(2):
        cx = CX[i]
        n = cups
        sc = 0.55
        mw = int(120 * sc)
        total = n * (mw + 6)
        for k in range(n):
            pk = ease_back((t - T_CUP[k]) / 0.35)
            mx = cx - total / 2 + k * (mw + 6) + mw / 2
            paste_scaled(im, mug_img(sc), mx, GLASS_BOT + 58, pk, 1.0 if t < T_NIGHT0 else 0.5)
        if n == 0:
            d.text((cx, GLASS_BOT + 58), "0 Becher", font=font(F_BODY_B, 34), fill=(170, 180, 200), anchor="mm")
    # clock pill (centre)
    ctext = "⏱"
    f = font(F_HEAD, 46)
    clk = fmt_clock(clock)
    d.rounded_rectangle([395, GLASS_BOT + 108, 685, GLASS_BOT + 178], 34, fill=(255, 255, 255, 30),
                        outline=(255, 255, 255, 90), width=3)
    d.text((540, GLASS_BOT + 144), clk, font=f, fill=WHITE, anchor="mm")
    tag = "0,2 l = 16 g Alkohol" if t < T_NIGHT0 else "−0,1 ‰ pro Stunde"
    ftag = font(F_HEAD_B, 26)
    tw = text_w(d, tag, ftag)
    d.rounded_rectangle([540 - tw / 2 - 14, GLASS_BOT + 192, 540 + tw / 2 + 14, GLASS_BOT + 232], 10, fill=YEL)
    d.text((540, GLASS_BOT + 212), tag, font=ftag, fill=(15, 15, 20), anchor="mm")

    # sober tags in night scene
    if t > T_NIGHT0:
        for i in range(2):
            if lv[i] <= 0.0001:
                # time it reached zero
                zero = CUP_CLOCK[0] + 60 * sum(PER[i] for _ in CUP_CLOCK) / 0.1
                lab = f"NÜCHTERN {fmt_clock(zero)}"
                ftg = font(F_HEAD, 30)
                tw = text_w(d, lab, ftg)
                y = GLASS_TOP + 40
                d.rounded_rectangle([CX[i] - tw / 2 - 16, y - 26, CX[i] + tw / 2 + 16, y + 26], 12, fill=GREEN)
                d.text((CX[i], y), lab, font=ftg, fill=WHITE, anchor="mm")

    # stamps
    if T_FAHRVERBOT < t < S["cup3"]["start"] + 0.2:
        u = (t - T_FAHRVERBOT)
        sc = 1.6 - 0.6 * ease_out(u / 0.25)
        a = clamp01(u / 0.12) * (1 - clamp01((t - S["cup3"]["start"]) / 0.2))
        paste_scaled(im, stamp_img("FAHRVERBOT!", RED, 80, "500 € · 2 PUNKTE · 1 MONAT"), 540, 840, sc, a)
    if T_LAPPEN < t < T_NIGHT0 + 0.3:
        u = (t - T_LAPPEN)
        sc = 1.7 - 0.7 * ease_out(u / 0.25)
        a = clamp01(u / 0.12) * (1 - clamp01((t - T_NIGHT0) / 0.3))
        paste_scaled(im, stamp_img("LAPPEN WEG!", RED, 92), 540, 820, sc, a)
    if T_STRAF < t < T_LAPPEN:
        u = t - T_STRAF
        paste_scaled(im, stamp_img("STRAFTAT", (180, 20, 30), 64), CX[1], 760, ease_back(u / 0.3), 1.0)

    # subtitles
    if t < T_CTA:
        draw_subs(d, t)

    # source line
    d.text((540, 1880), "Werte: Widmark-Formel · grobe Richtwerte · keine Rechtsberatung",
           font=font(F_BODY_B, 24), fill=(150, 160, 185), anchor="mm")

    # CTA overlay
    if t > T_CTA - 0.1:
        u = ease_out((t - T_CTA + 0.1) / 0.4)
        d = ImageDraw.Draw(im, "RGBA")
        d.rectangle([0, 0, W, H], fill=(5, 8, 20, int(225 * u)))
        pop = ease_back((t - T_CTA) / 0.45)
        paste_scaled(im, yellow_box("WIE VIELE", 96), 540, 760, pop)
        paste_scaled(im, yellow_box("BECHER TRINKST DU?", 66), 540, 900, ease_back((t - T_CTA - 0.15) / 0.45))
        d.text((540, 1060), "Schreib's in die Kommentare", font=font(F_HEAD_B, 48), fill=WHITE, anchor="mm")
        bob = 14 * math.sin(t * 6)
        paste_scaled(im, emoji("👇", 110), 540, 1200 + bob, ease_back((t - T_CTA - 0.4) / 0.4))
        mugs = 3
        for k in range(mugs):
            paste_scaled(im, mug_img(0.9), 540 + (k - 1) * 130, 600 - 6 * math.sin(t * 4 + k),
                         ease_back((t - T_CTA - 0.1 * k) / 0.4))
        draw_subs(d, t, y=1420)
    return im


def draw_subs(d, t, y=1660):
    sc = SCN[0]
    for s in SCN:
        if t >= s["words"][0]["start"]:
            sc = s
    words = sc["words"]
    idx = None
    for i, w in enumerate(words):
        if w["start"] <= t:
            idx = i
    if idx is None:
        return
    if t > words[idx]["end"] + 0.6:
        return
    # chunks of 3 words
    ci = idx // 3
    chunk = words[ci * 3: ci * 3 + 3]
    parts = [w["text"] for w in chunk]
    size = 66
    while True:
        f = font(F_CAP, size)
        space = int(size / 3)
        widths = [text_w(d, p, f) for p in parts]
        total = sum(widths) + space * (len(parts) - 1)
        if total <= 960 or size <= 40:
            break
        size -= 4
    x = 540 - total / 2
    for j, (p, wd) in enumerate(zip(parts, widths)):
        active = chunk[j]["start"] <= t
        col = YEL if (ci * 3 + j) == idx else (WHITE if active else (255, 255, 255, 110))
        d.text((x, y), p, font=f, fill=col, anchor="lm", stroke_width=6, stroke_fill=(0, 0, 0, 200))
        x += wd + space


# ---------------------------------------------------------------- audio
def tone(freq, dur, vol=0.3, decay=6.0, kind="sine"):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    if kind == "sine":
        w = np.sin(2 * np.pi * freq * tt)
    else:
        w = np.sign(np.sin(2 * np.pi * freq * tt)) * 0.5
    return (w * np.exp(-decay * tt) * vol).astype(np.float32)


def mx(*sigs):
    n = max(len(x) for x in sigs)
    out = np.zeros(n, np.float32)
    for x in sigs:
        out[:len(x)] += x
    return out


def add(buf, sig, t0):
    i = int(t0 * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i]


def build_audio():
    n = int((TOTAL + 0.5) * SR)
    voice = np.zeros(n, np.float32)
    for s in SCN:
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", s["audio"], "-ss", f"{s['a']:.3f}",
                                       "-to", f"{s['b']:.3f}", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"])
        sig = np.frombuffer(raw, np.float32).copy()
        fade = min(len(sig), int(0.02 * SR))
        sig[-fade:] *= np.linspace(1, 0, fade)
        add(voice, sig, s["start"])
    sfx = np.zeros(n, np.float32)
    rng = np.random.default_rng(3)
    # music bed: soft plucked arpeggio (C - Am - F - G), 112 bpm
    beat = 60 / 112
    chords = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]
    tt = 0.0
    k = 0
    while tt < TOTAL:
        ch = chords[(k // 8) % 4]
        f0 = ch[k % 3] * (2 if (k % 8) in (3, 7) else 1)
        v = 0.045 if tt < T_NIGHT0 else 0.03
        add(sfx, mx(tone(f0, 0.6, v, 5.5), tone(f0 * 2, 0.4, v * 0.3, 8)), tt)
        if k % 4 == 0:   # sleigh-bell tick
            noise = rng.standard_normal(int(0.08 * SR)).astype(np.float32)
            add(sfx, noise * np.exp(-np.arange(len(noise)) / SR * 50) * 0.02, tt)
        tt += beat / 2
        k += 1
    # pops on cups
    for tc in T_CUP:
        add(sfx, mx(tone(520, 0.18, 0.35, 18), tone(780, 0.18, 0.2, 22)), tc)
        add(sfx, tone(330, 0.5, 0.18, 6), tc + 0.3)          # "gulp" rise
    # whoosh on headline changes
    for s in SCN[1:]:
        noise = rng.standard_normal(int(0.25 * SR)).astype(np.float32)
        env = np.sin(np.linspace(0, np.pi, len(noise))) * 0.05
        add(sfx, noise * env, s["start"] - 0.05)
    # stamp thuds
    for ts in (T_FAHRVERBOT, T_STRAF, T_LAPPEN):
        add(sfx, mx(tone(70, 0.4, 0.8, 9), tone(140, 0.2, 0.3, 20)), ts + 0.15)
        noise = rng.standard_normal(int(0.12 * SR)).astype(np.float32)
        add(sfx, noise * np.exp(-np.arange(len(noise)) / SR * 40) * 0.25, ts + 0.15)
    # ticking clock in the night
    tt = T_NIGHT0
    while tt < T_NIGHT1:
        add(sfx, tone(2400, 0.03, 0.12, 120), tt)
        tt += 0.14
    # ding when Max sober
    tz = None
    for fi in range(int(T_NIGHT0 * FPS), int(T_NIGHT1 * FPS)):
        if state(fi / FPS)[1][0] <= 0.0001:
            tz = fi / FPS
            break
    if tz:
        add(sfx, mx(tone(1320, 0.8, 0.25, 4), tone(1760, 0.8, 0.12, 4)), tz)
    add(sfx, mx(tone(1320, 0.8, 0.25, 4), tone(1980, 0.8, 0.12, 4)), T_NIGHT1)
    mix = voice * 1.0 + sfx
    mix = np.clip(mix, -1, 1)
    path = BUILD / "mix.wav"
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mix * 32767).astype(np.int16).tobytes())
    final = BUILD / "mix_norm.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(path), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", str(SR), str(final)], check=True)
    return final


def render_frame(i):
    return render(i / FPS).tobytes()


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        init()
        outd = BUILD / "stills"
        outd.mkdir(parents=True, exist_ok=True)
        for a in sys.argv[2:]:
            render(float(a)).save(outd / f"t{a}.png")
            print(outd / f"t{a}.png")
        return
    print("total", round(TOTAL, 2), "s,", NFRAMES, "frames")
    audio = build_audio()
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(audio), "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
           "-t", f"{NFRAMES / FPS:.3f}", str(OUT)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(os.cpu_count(), initializer=init) as pool:
        for i, buf in enumerate(pool.imap(render_frame, range(NFRAMES), chunksize=6)):
            ff.stdin.write(buf)
            if i % 300 == 0:
                print(f"frame {i}/{NFRAMES}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("done", OUT, f"{NFRAMES / FPS:.2f}s")


if __name__ == "__main__":
    main()
