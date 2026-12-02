"""Rendert das Gehalts-Kugel-Video (1080x1920, 60 fps) aus build/gehalt/run.json.

python3 render.py                 -> ../../gehalt-urlaub-video.mp4 (mit Ton aus audio.py)
python3 render.py preview 0.3 5   -> Standbilder nach build/gehalt/stills/
"""
import colorsys
import json
import math
import os
import random
import subprocess
import sys
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import sim
from sim import BIN_BOT, BIN_TOP, DIV1, DIV2, FPS, R, START_MONEY, W, WALL_L, WALL_R

H = 1920
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
FONTS = os.path.join(ROOT, "fonts")
BUILD = os.path.join(ROOT, "build", "gehalt")
OUT = os.environ.get("VIDEO_OUT", os.path.join(ROOT, "gehalt-urlaub-video.mp4"))
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

BALL_SY = 930           # Bildschirm-Y der Kugel (Kamera folgt)
CAM_MAX = BIN_BOT + 20 - 1790
WORLD_TOP = -1100
WORLD_BOT = BIN_BOT + 160
END_HOLD = 6.2          # Sekunden nach der Landung

with open(os.path.join(BUILD, "run.json")) as fh:
    DATA = json.load(fh)
LEVEL, RUN = DATA["level"], DATA["run"]
OBS = LEVEL["obstacles"]
SIMF = RUN["frames"]
LAND_F = RUN["landed_f"]
FINAL_MONEY = RUN["money"]
NFRAMES = LAND_F + int(END_HOLD * FPS)


# ---------------------------------------------------------------- Helfer
@lru_cache(None)
def font(name, size):
    path = {"black": "Unbounded_900Black.ttf", "bold": "Unbounded_700Bold.ttf",
            "hand": "Caveat_700Bold.ttf"}.get(name)
    if path:
        return ImageFont.truetype(os.path.join(FONTS, path), size)
    return ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", size)


@lru_cache(None)
def emoji(ch, size):
    f = ImageFont.truetype(EMOJI_FONT, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    s = size / max(im.size)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def hsv(h, s=1.0, v=1.0):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, s, v)
    return int(r * 255), int(g * 255), int(b * 255)


def lerp(a, b, k):
    return a + (b - a) * k


def lerpc(c1, c2, k):
    return tuple(int(lerp(a, b, k)) for a, b in zip(c1, c2))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out_back(x, s=1.9):
    x = clamp(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def ease_out(x):
    return 1 - (1 - clamp(x)) ** 3


def fmt_eur(v):
    v = int(round(v))
    s = f"{abs(v):,}".replace(",", ".")
    return ("-" if v < 0 else "") + s + " €"


def text_sprite(txt, fnt, fill, stroke=0, stroke_fill=(0, 0, 0), pad=6):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t, r, b = d.textbbox((0, 0), txt, font=fnt, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + pad * 2, b - t + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - l, pad - t), txt, font=fnt, fill=fill, stroke_width=stroke,
                            stroke_fill=stroke_fill)
    return im


def glow(im, radius, strength=1.0):
    a = im.split()[3].filter(ImageFilter.GaussianBlur(radius))
    if strength != 1.0:
        a = a.point(lambda v: min(255, int(v * strength)))
    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
    col = Image.new("RGBA", im.size, im.getpixel((im.width // 2, im.height // 2))[:3] + (0,))
    col.putalpha(a)
    return col


def with_alpha(im, k):
    if k >= 0.999:
        return im
    im = im.copy()
    im.putalpha(im.split()[3].point(lambda v: int(v * k)))
    return im


def paste_c(dst, im, cx, cy):
    dst.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)


def money_color(m):
    k = m / START_MONEY
    if k > 0.5:
        return lerpc((255, 214, 50), (60, 240, 140), (k - 0.5) / 0.5)
    if k > 0.12:
        return lerpc((255, 120, 40), (255, 214, 50), (k - 0.12) / 0.38)
    return lerpc((255, 50, 80), (255, 120, 40), k / 0.12)


# ---------------------------------------------------------------- Kamera
def compute_camera():
    cams, cam = [], None
    for i in range(NFRAMES):
        by = SIMF[min(i, len(SIMF) - 1)][1]
        target = min(by - BALL_SY, CAM_MAX)
        cam = target if cam is None else cam + (target - cam) * 0.13
        cams.append(cam)
    return cams


CAM = compute_camera()


def ball_state(f):
    s = SIMF[min(f, len(SIMF) - 1)]
    return s[0], s[1], s[2], s[3], s[4]


# ---------------------------------------------------------------- Statische Welt
def build_world():
    hgt = WORLD_BOT - WORLD_TOP
    ys = np.arange(hgt) + WORLD_TOP
    stops = [(-1100, (26, 10, 58)), (1500, (14, 18, 78)), (3500, (6, 44, 78)), (5200, (40, 14, 84)),
             (7000, (74, 14, 70)), (8400, (90, 34, 46)), (WORLD_BOT, (110, 56, 30))]
    col = np.zeros((hgt, 3))
    for c in range(3):
        col[:, c] = np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops])
    img = np.repeat(col[:, None, :], W, axis=1)
    # leichte Vignette links/rechts
    xs = np.linspace(-1, 1, W)
    img *= (1 - 0.35 * xs ** 2)[None, :, None]
    world = Image.fromarray(img.clip(0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(world, "RGBA")
    # Raster
    for x in range(0, W, 90):
        d.line([(x, 0), (x, hgt)], fill=(255, 255, 255, 14), width=2)
    for y in range(0, hgt, 90):
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 14), width=2)
    # bunte Sternchen
    rng = random.Random(3)
    for _ in range(900):
        x, y = rng.randrange(W), rng.randrange(hgt)
        c = hsv(rng.random(), 0.6, 1.0)
        r = rng.choice((2, 2, 3, 4))
        d.ellipse([x - r, y - r, x + r, y + r], fill=c + (rng.randrange(40, 120),))

    # Neon-Wände (Regenbogen nach Tiefe) mit Glow
    lay = Image.new("RGBA", world.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    for a, b in LEVEL["walls"]:
        ym = (a[1] + b[1]) / 2
        c = hsv(0.55 + ym / 9000.0, 0.65, 1.0)
        pa, pb = (a[0], a[1] - WORLD_TOP), (b[0], b[1] - WORLD_TOP)
        ld.line([pa, pb], fill=c + (255,), width=14)
        for p in (pa, pb):
            ld.ellipse([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], fill=c + (255,))
    gl = lay.filter(ImageFilter.GaussianBlur(14))
    world.paste(gl, (0, 0), gl)
    world.paste(gl, (0, 0), gl)
    hl = Image.new("RGBA", world.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(hl)
    for a, b in LEVEL["walls"]:
        hd.line([(a[0], a[1] - WORLD_TOP), (b[0], b[1] - WORLD_TOP)], fill=(255, 255, 255, 230), width=4)
    world.paste(lay, (0, 0), lay)
    world.paste(hl, (0, 0), hl)

    # Fächer
    bins = [("DISPO", WALL_L, DIV1, (255, 60, 90), "💳"), ("URLAUB", DIV1, DIV2, (255, 200, 40), "🏖️"),
            ("NUDELN\nBIS ZUM 1.", DIV2, WALL_R, (80, 140, 255), "🍝")]
    for name, x0, x1, c, em in bins:
        y0, y1 = BIN_TOP - WORLD_TOP, BIN_BOT - WORLD_TOP
        fill = Image.new("RGBA", (x1 - x0 - 12, y1 - y0), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fill)
        for yy in range(fill.height):
            k = yy / fill.height
            fd.line([(0, yy), (fill.width, yy)], fill=c + (int(40 + 120 * k),))
        world.paste(fill, (x0 + 6, y0), fill)
        e = emoji(em, 74)
        world.paste(e, (int((x0 + x1) / 2 - e.width / 2), int(y0 + 16)), e)
        fs = 44 if "\n" not in name else 30
        ts = text_sprite(name if "\n" not in name else "NUDELN", font("black", fs), (255, 255, 255), 5, (0, 0, 0))
        paste_c(world, ts, (x0 + x1) / 2, y0 + (128 if "\n" not in name else 116))
        if "\n" in name:
            ts = text_sprite("BIS ZUM 1.", font("black", 30), (255, 255, 255), 5, (0, 0, 0))
            paste_c(world, ts, (x0 + x1) / 2, y0 + 152)
    return world


# ---------------------------------------------------------------- Sprites
GLOW_PAD = 30


def capsule(length, thick, color, label=None, label_size=None):
    w, h = int(length + thick + GLOW_PAD * 2), int(thick + GLOW_PAD * 2)
    base = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    box = [GLOW_PAD, GLOW_PAD, w - GLOW_PAD, h - GLOW_PAD]
    d.rounded_rectangle(box, radius=thick // 2, fill=color + (255,))
    # Glanzlinie + Streifen
    d.rounded_rectangle([box[0] + 6, box[1] + 3, box[2] - 6, box[1] + thick * 0.35], radius=thick // 4,
                        fill=lerpc(color, (255, 255, 255), 0.45) + (255,))
    g = base.filter(ImageFilter.GaussianBlur(12))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(g)
    out.alpha_composite(g)
    out.alpha_composite(base)
    if label:
        ts = text_sprite(label, font("black", label_size or max(14, int(thick * 0.78))), (255, 255, 255), 3,
                         lerpc(color, (0, 0, 0), 0.6))
        if ts.width > length - 10:
            ts = ts.resize((int(length - 10), int(ts.height * (length - 10) / ts.width)), Image.LANCZOS)
        out.alpha_composite(ts, (w // 2 - ts.width // 2, h // 2 - ts.height // 2))
    return out


def white_version(im, k=0.85):
    wht = Image.new("RGBA", im.size, (255, 255, 255, 0))
    wht.putalpha(im.split()[3])
    return Image.blend(im, wht, k)


def bar_sprite(o):
    L, T = 2 * o["half"], o["thick"]
    if o["kind"] == "slider" or o["arms"] == 1:
        return capsule(L, T, tuple(o["color"]), o["label"])
    size = int(L + T + GLOW_PAD * 2)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    for k in range(o["arms"]):
        lab = o["label"] if k == 0 else None
        c = tuple(o["color"]) if k % 2 == 0 else lerpc(tuple(o["color"]), (255, 255, 255), 0.25)
        arm = capsule(L, T, c, lab, label_size=int(T * 0.95))
        arm = arm.rotate(-k * 180 / o["arms"], resample=Image.BICUBIC, expand=True)
        out.alpha_composite(arm, (size // 2 - arm.width // 2, size // 2 - arm.height // 2))
    # Nabe mit Emoji
    hub = 34
    d = ImageDraw.Draw(out)
    c = size // 2
    d.ellipse([c - hub, c - hub, c + hub, c + hub], fill=(20, 14, 40, 255), outline=tuple(o["color"]) + (255,),
              width=6)
    if o.get("emoji"):
        e = emoji(o["emoji"], 40)
        out.alpha_composite(e, (c - e.width // 2, c - e.height // 2))
    return out


def bump_sprite(o, scale=1.0):
    r = o["r"]
    S = int((r + 26) * 2)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S // 2
    col = tuple(o["color"])
    for i in range(r, 0, -1):
        k = i / r
        d.ellipse([c - i, c - i, c + i, c + i], fill=lerpc(lerpc(col, (255, 255, 255), 0.55), col, k ** 0.6) + (255,))
    d.ellipse([c - r, c - r, c + r, c + r], outline=(255, 255, 255, 255), width=max(3, r // 12))
    g = im.filter(ImageFilter.GaussianBlur(12))
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.alpha_composite(g)
    out.alpha_composite(im)
    if o.get("emoji"):
        e = emoji(o["emoji"], int(r * 1.15))
        out.alpha_composite(e, (c - e.width // 2, c - e.height // 2))
    return out


def label_pill(txt, color, size=24):
    ts = text_sprite(txt, font("black", size), (255, 255, 255), 0)
    w, h = ts.width + 22, ts.height + 8
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], radius=h // 2,
                                         fill=lerpc(color, (0, 0, 0), 0.35) + (235,),
                                         outline=color + (255,), width=3)
    im.alpha_composite(ts, (11, 4))
    return im


def coin_sprite(o):
    r = o["r"]
    S = r * 2 + 50
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S // 2
    d.ellipse([c - r, c - r, c + r, c + r], fill=(255, 205, 40, 255), outline=(255, 245, 160, 255), width=8)
    d.ellipse([c - r + 16, c - r + 16, c + r - 16, c + r - 16], outline=(220, 150, 10, 255), width=5)
    ts = text_sprite("+80€", font("black", 40), (40, 140, 60), 3, (255, 255, 220))
    im.alpha_composite(ts, (c - ts.width // 2, c - ts.height // 2))
    g = im.filter(ImageFilter.GaussianBlur(16))
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.alpha_composite(g)
    out.alpha_composite(g)
    out.alpha_composite(im)
    return out


def sunburst(size, rays=18, sat=0.9, alpha=150):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size / 2
    for i in range(rays):
        a0 = 2 * math.pi * i / rays
        a1 = a0 + math.pi / rays
        d.polygon([(c, c), (c + math.cos(a0) * c, c + math.sin(a0) * c), (c + math.cos(a1) * c, c + math.sin(a1) * c)],
                  fill=hsv(i / rays, sat, 1.0) + (alpha,))
    mask = Image.new("L", (size, size), 0)
    md = ImageDraw.Draw(mask)
    for i in range(60):
        k = 1 - i / 60
        md.ellipse([c - c * k, c - c * k, c + c * k, c + c * k], fill=int(255 * (i / 60) ** 0.8))
    im.putalpha(Image.fromarray((np.array(im.split()[3]) * (np.array(mask) / 255.0)).astype(np.uint8)))
    return im.filter(ImageFilter.GaussianBlur(2))


# ---------------------------------------------------------------- Events / Partikel / Texte
HITS = [e for e in RUN["events"] if e["type"] == "hit"]
LAST_HIT = {}
for e in HITS:
    LAST_HIT.setdefault(e["obj"], []).append(e["f"])


def last_hit_age(i, f):
    best = None
    for hf in LAST_HIT.get(i, []):
        if hf <= f:
            best = f - hf
    return None if best is None else best / FPS


def make_particles():
    rng = random.Random(11)
    parts = []
    for e in HITS:
        o = OBS[e["obj"]]
        col = tuple(o["color"])
        n = 10 if abs(e["cost"]) < 30 else (22 if abs(e["cost"]) < 300 else 40)
        if e["cost"] == 0:
            n = 6
        for _ in range(n):
            a = rng.uniform(0, 2 * math.pi)
            sp = rng.uniform(250, 750) * (1.3 if abs(e["cost"]) >= 300 else 1)
            c = col if rng.random() < 0.6 else hsv(rng.random(), 0.8, 1)
            parts.append(dict(f0=e["f"], x=e["x"], y=e["y"], vx=math.cos(a) * sp, vy=math.sin(a) * sp - 250,
                              c=c, s=rng.uniform(6, 13), rot=rng.uniform(0, 6), vr=rng.uniform(-14, 14),
                              life=rng.uniform(0.6, 1.0), shape=rng.choice(("rect", "rect", "dot"))))
    # Landungs-Konfetti
    for _ in range(260):
        a = rng.uniform(-math.pi * 0.95, -math.pi * 0.05)
        sp = rng.uniform(700, 1900)
        parts.append(dict(f0=LAND_F + rng.randrange(0, 10), x=(DIV1 + DIV2) / 2 + rng.uniform(-120, 120),
                          y=BIN_TOP + 40, vx=math.cos(a) * sp, vy=math.sin(a) * sp, c=hsv(rng.random(), 0.85, 1),
                          s=rng.uniform(9, 18), rot=rng.uniform(0, 6), vr=rng.uniform(-16, 16),
                          life=rng.uniform(1.8, 3.2), shape="rect", g=1300))
    return parts


PARTS = make_particles()


def draw_particles(img, f, cam):
    d = ImageDraw.Draw(img)
    for p in PARTS:
        t = (f - p["f0"]) / FPS
        if t < 0 or t > p["life"]:
            continue
        g = p.get("g", 1500)
        drag = math.exp(-1.2 * t)
        x = p["x"] + p["vx"] * t * drag
        y = p["y"] + p["vy"] * t * drag + 0.5 * g * t * t - cam
        if y < -30 or y > H + 30:
            continue
        k = 1 - t / p["life"]
        s = p["s"] * (0.4 + 0.6 * k)
        if p["shape"] == "dot":
            d.ellipse([x - s / 2, y - s / 2, x + s / 2, y + s / 2], fill=p["c"])
        else:
            a = p["rot"] + p["vr"] * t
            w2, h2 = s * 0.6, s * 0.3 * (0.35 + 0.65 * abs(math.cos(a * 1.7)))
            ca, sa = math.cos(a), math.sin(a)
            pts = [(x + ca * dx - sa * dy, y + sa * dx + ca * dy) for dx, dy in
                   ((-w2, -h2), (w2, -h2), (w2, h2), (-w2, h2))]
            d.polygon(pts, fill=p["c"])


def make_floats():
    fl = []
    for e in HITS:
        if e["cost"] == 0:
            continue
        o = OBS[e["obj"]]
        cost = e["cost"]
        size = 96 if abs(cost) >= 300 else (72 if abs(cost) >= 50 else 50)
        if cost < 0:
            txt, col = "+" + fmt_eur(-cost), (80, 255, 140)
        else:
            txt, col = "-" + fmt_eur(cost), (255, 70, 90) if cost >= 50 else (255, 150, 160)
        sp = text_sprite(txt, font("black", size), col, 6, (20, 0, 20))
        if abs(cost) >= 30 or cost < 0:
            lab = text_sprite(o["label"], font("black", 26), (255, 255, 255), 4, (20, 0, 20))
            comb = Image.new("RGBA", (max(sp.width, lab.width), sp.height + lab.height - 6), (0, 0, 0, 0))
            comb.alpha_composite(sp, ((comb.width - sp.width) // 2, 0))
            comb.alpha_composite(lab, ((comb.width - lab.width) // 2, sp.height - 6))
            sp = comb
        fl.append(dict(f0=e["f"], x=e["x"], y=e["y"] - 70, im=sp, big=abs(cost) >= 300))
    return fl


FLOATS = make_floats()


# Reaktions-Sticker (Zeit in s, Text, Farbe)
def ev_time(label, nth=0):
    c = 0
    for e in HITS:
        if OBS[e["obj"]]["label"] == label and e["cost"] != 0:
            if c == nth:
                return e["f"] / FPS
            c += 1
    return None


T_BINS = None
for i, s in enumerate(SIMF):
    if s[1] - CAM_MAX > 0 and CAM[i] >= CAM_MAX - 260:
        T_BINS = i / FPS
        break
T_KOMM = min(T_BINS + 1.6, LAND_F / FPS - 2.3) if T_BINS else LAND_F / FPS - 3

CAPTIONS = [c for c in [
    (ev_time("NEBENKOSTEN"), "NEBENKOSTEN AUCH NOCH?! 😩", (255, 140, 40)),
    (ev_time("STEUER ZURÜCK"), "JAAA! STEUER ZURÜCK 💚", (40, 200, 110)),
    (ev_time("KAFFEE", 1), "JEDER KAFFEE ZÄHLT ☕", (60, 170, 200)),
    (ev_time("WASCHMASCHINE KAPUTT"), "NICHT DIE WASCHMASCHINE 😭", (230, 60, 90)),
    (ev_time("KREDIT"), "…und der KREDIT 🙃", (170, 80, 255)),
    (T_BINS, "WO LANDET ES? TIPP JETZT 👀", (255, 80, 200)),
] if c[0] is not None]
CAPTIONS.sort()
CAP_DUR = 1.7


@lru_cache(None)
def caption_sprite(txt, color):
    parts = txt.rsplit(" ", 1)
    em = None
    if parts[-1] and ord(parts[-1][0]) > 0x2000:
        txt, em = parts[0], parts[-1]
    ts = text_sprite(txt, font("black", 50), (255, 255, 255), 0)
    e = emoji(em, 62) if em else None
    w = ts.width + (e.width + 14 if e else 0) + 56
    h = max(ts.height, e.height if e else 0) + 34
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 14, w + 10, h + 14], radius=26, fill=(0, 0, 0, 120))
    d.rounded_rectangle([10, 8, w + 10, h + 8], radius=26, fill=color + (255,), outline=(255, 255, 255, 255), width=5)
    im.alpha_composite(ts, (38, 8 + (h - ts.height) // 2))
    if e:
        im.alpha_composite(e, (38 + ts.width + 14, 8 + (h - e.height) // 2))
    if im.width > 1000:
        im = im.resize((1000, int(im.height * 1000 / im.width)), Image.LANCZOS)
    return im


# ---------------------------------------------------------------- HUD
HUD_Y0, HUD_Y1 = 150, 372


@lru_cache(None)
def hud_panel():
    w, h = W - 60, HUD_Y1 - HUD_Y0
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 26, w + 20, h + 26], radius=40, fill=(0, 0, 0, 110))
    d.rounded_rectangle([20, 20, w + 20, h + 20], radius=40, fill=(14, 8, 34, 228))
    return im


def draw_hud(img, f, money_disp, money, hue_t, final=False):
    paste_xy = (10, HUD_Y0 - 20)
    img.paste(hud_panel(), paste_xy, hud_panel())
    d = ImageDraw.Draw(img)
    # Regenbogen-Rahmen, der umläuft
    x0, y0, x1, y1 = 30, HUD_Y0, W - 30, HUD_Y1
    n = 60
    per = 2 * (x1 - x0) + 2 * (y1 - y0)
    pts = []
    for i in range(n + 1):
        s = per * i / n
        if s < x1 - x0:
            pts.append((x0 + s, y0))
        elif s < (x1 - x0) + (y1 - y0):
            pts.append((x1, y0 + s - (x1 - x0)))
        elif s < 2 * (x1 - x0) + (y1 - y0):
            pts.append((x1 - (s - (x1 - x0) - (y1 - y0)), y1))
        else:
            pts.append((x0, y1 - (s - 2 * (x1 - x0) - (y1 - y0))))
    for i in range(n):
        d.line([pts[i], pts[i + 1]], fill=hsv(i / n - hue_t * 0.35), width=6)
    col = (255, 205, 40) if final else money_color(money)
    # Label
    ts = text_sprite("GEHALT", font("black", 30), (200, 200, 230))
    paste_c(img, ts, W / 2, HUD_Y0 + 34)
    # Geldbetrag mit Punch
    ms = text_sprite(fmt_eur(money_disp), font("black", 108), col, 6, (10, 0, 20))
    punch = 1.0
    for e in HITS:
        age = (f - e["f"]) / FPS
        if 0 <= age < 0.3 and e["cost"] != 0:
            punch = max(punch, 1 + 0.22 * (1 - age / 0.3) * (1.6 if abs(e["cost"]) >= 300 else 1))
    if punch > 1.001:
        ms = ms.resize((int(ms.width * punch), int(ms.height * punch)), Image.BILINEAR)
    gl = glow(ms, 14)
    paste_c(img, gl, W / 2, HUD_Y0 + 108)
    paste_c(img, ms, W / 2, HUD_Y0 + 108)
    # drehende Münzen links und rechts
    for cx, ph in ((110, 0.0), (W - 110, 1.3)):
        a = f / FPS * 4.2 + ph
        sx = abs(math.cos(a))
        r = 44
        rw = max(4, int(r * sx))
        cy = HUD_Y0 + 108
        edge = (190, 130, 10)
        d.ellipse([cx - rw - 4, cy - r, cx + rw + 4, cy + r], fill=edge)
        d.ellipse([cx - rw, cy - r, cx + rw, cy + r], fill=(255, 205, 40), outline=(255, 240, 150), width=4)
        if sx > 0.35:
            es = text_sprite("€", font("black", 46), (200, 120, 0))
            es = es.resize((max(1, int(es.width * sx)), es.height))
            paste_c(img, es, cx, cy)
    # Fortschrittsbalken Richtung Urlaub
    by = HUD_Y0 + 186
    bx0, bx1 = 110, W - 170
    _, py, _, _, _ = ball_state(f)
    prog = clamp((py - 140) / (BIN_TOP + 60 - 140))
    d.rounded_rectangle([bx0, by - 9, bx1, by + 9], radius=9, fill=(50, 40, 80))
    pw = int((bx1 - bx0) * prog)
    for x in range(0, pw, 6):
        d.rectangle([bx0 + x, by - 9, bx0 + min(pw, x + 6), by + 9], fill=hsv(x / (bx1 - bx0) * 0.8 - hue_t * 0.2))
    d.ellipse([bx0 + pw - 15, by - 15, bx0 + pw + 15, by + 15], fill=col, outline=(255, 255, 255), width=3)
    e = emoji("🏖️", 54)
    paste_c(img, e, bx1 + 48, by)


# ---------------------------------------------------------------- Kugel
@lru_cache(None)
def ball_glow():
    S = R * 2 + 90
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).ellipse([45, 45, S - 45, S - 45], fill=255)
    return m.filter(ImageFilter.GaussianBlur(22))


def draw_ball(img, f, cx, cy, vx, vy, money, happy=False):
    col = (255, 205, 40) if happy else money_color(money)
    # Regenbogen-Schweif
    trail = []
    for k in range(1, 18, 1):
        j = f - k
        if j < 0:
            break
        x, y = SIMF[min(j, len(SIMF) - 1)][:2]
        trail.append((k, x, y - (cy + 0) + cy))
    d = ImageDraw.Draw(img)
    cam = CAM[f]
    for k, x, y in reversed(trail):
        r = R * (1 - k / 19) * 0.85
        c = hsv(f / 50 + k * 0.05, 0.75, 1.0)
        c = lerpc(c, (20, 10, 40), k / 22)
        sy = y - cam
        d.ellipse([x - r, sy - r, x + r, sy + r], fill=c)
    # Glow
    gm = ball_glow()
    g = Image.new("RGBA", gm.size, col + (0,))
    g.putalpha(gm)
    paste_c(img, g, cx, cy)
    paste_c(img, g, cx, cy)
    # Körper (2x supersampling)
    S = 4 * R + 8
    sp = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sp)
    c0 = S / 2
    rr = 2 * R
    for i in range(rr, 0, -2):
        k = i / rr
        sd.ellipse([c0 - i, c0 - i, c0 + i, c0 + i], fill=lerpc(lerpc(col, (255, 255, 255), 0.5), col, k ** 0.5))
    sd.ellipse([c0 - rr, c0 - rr, c0 + rr, c0 + rr], outline=(255, 255, 255), width=5)
    # Augen schauen in Flugrichtung
    sp_ = math.hypot(vx, vy) or 1
    lx, ly = vx / sp_ * 7, vy / sp_ * 7
    low = money < 300
    for ex in (-22, 22):
        sd.ellipse([c0 + ex - 15, c0 - 30, c0 + ex + 15, c0 + 2], fill=(255, 255, 255))
        sd.ellipse([c0 + ex - 7 + lx, c0 - 21 + ly, c0 + ex + 7 + lx, c0 - 7 + ly], fill=(20, 10, 30))
        if low and not happy:
            sd.line([c0 + ex - 16, c0 - 36 - (6 if ex < 0 else -6) * -1, c0 + ex + 16, c0 - 36 + (6 if ex < 0 else -6) * -1],
                    fill=(20, 10, 30), width=5)
    if happy or money > 1400:
        sd.chord([c0 - 26, c0 - 6, c0 + 26, c0 + 40], 0, 180, fill=(40, 10, 30))
        sd.chord([c0 - 16, c0 + 18, c0 + 16, c0 + 40], 0, 180, fill=(255, 90, 120))
    elif money > 400:
        sd.line([c0 - 16, c0 + 22, c0 + 16, c0 + 22], fill=(40, 10, 30), width=6)
    else:
        sd.arc([c0 - 22, c0 + 16, c0 + 22, c0 + 50], 200, 340, fill=(40, 10, 30), width=6)
    sp = sp.resize((S // 2, S // 2), Image.LANCZOS)
    paste_c(img, sp, cx, cy)
    if not happy:
        lab = label_pill("GEHALT", col, 20)
        paste_c(img, lab, cx, cy - R - 26)


# ---------------------------------------------------------------- Frame
class Renderer:
    def __init__(self):
        self.world = build_world()
        self.bar_sprites = {}
        self.bar_white = {}
        self.bump_sprites = {}
        self.pills = {}
        for i, o in enumerate(OBS):
            if o["kind"] in ("bar", "slider"):
                self.bar_sprites[i] = bar_sprite(o)
                self.bar_white[i] = white_version(self.bar_sprites[i])
            elif o["kind"] == "bump":
                self.bump_sprites[i] = bump_sprite(o)
                if o["label"] != "KAFFEE":
                    self.pills[i] = label_pill(o["label"], tuple(o["color"]), 22)
            elif o["kind"] == "coin":
                self.bump_sprites[i] = coin_sprite(o)
                self.pills[i] = label_pill(o["label"], (40, 200, 110), 22)
        self.sun = sunburst(1300, 20, 0.85, 120)
        self.sun_small = sunburst(700, 16, 0.9, 170)
        self.decor = self.make_decor()

    def make_decor(self):
        rng = random.Random(5)
        items = []
        for k in range(70):
            items.append(dict(x=rng.uniform(80, W - 80), y=rng.uniform(-1000, BIN_BOT),
                              ch=rng.choice(("€", "€", "%", "$")), size=rng.randrange(70, 170),
                              c=hsv(rng.random(), 0.7, 1.0), spin=rng.uniform(-1.2, 1.2), a=rng.randrange(28, 55)))
        for it in items:
            it["im"] = text_sprite(it["ch"], font("black", it["size"]), it["c"] + (it["a"],))
        return items

    def frame(self, f):
        t = f / FPS
        cam = CAM[f]
        # Wackeln bei großen Treffern
        shake = 0.0
        for e in HITS:
            age = (f - e["f"]) / FPS
            if 0 <= age < 0.35 and e["cost"] >= 150:
                amp = 26 if e["cost"] >= 300 else 12
                shake += amp * (1 - age / 0.35) * math.sin(age * 90)
        cam_s = cam + shake
        y0 = int(round(cam_s - WORLD_TOP))
        img = self.world.crop((0, y0, W, y0 + H))
        # Parallax-Deko (drehende Symbole)
        for it in self.decor:
            sy = it["y"] - cam_s * 0.55 + 500
            if -150 < sy < H + 150:
                im = it["im"].rotate(t * it["spin"] * 60, resample=Image.BILINEAR, expand=True)
                paste_c(img, im, it["x"], sy)
        bx, by, vx, vy, money = ball_state(f)
        landed = f >= LAND_F
        # URLAUB-Fach: drehender Sonnenkranz nach Landung
        if landed:
            k = ease_out((f - LAND_F) / FPS / 0.6)
            s = int(700 * (0.3 + 0.7 * k))
            sun = self.sun_small.rotate(t * 40, resample=Image.BILINEAR).resize((s, s), Image.BILINEAR)
            paste_c(img, sun, (DIV1 + DIV2) / 2, BIN_TOP + 130 - cam_s)
        # Hindernisse
        for i, o in enumerate(OBS):
            sy = o["cy"] - cam_s
            if sy < -450 or sy > H + 450:
                continue
            age = last_hit_age(i, f)
            flash = 0.0 if age is None else clamp(1 - age / 0.22)
            if o["kind"] in ("bar", "slider"):
                sp = self.bar_sprites[i]
                if flash > 0:
                    sp = Image.blend(sp, self.bar_white[i], flash * 0.85)
                if o["kind"] == "bar":
                    ang = o["phase"] + o["omega"] * t
                    if o["arms"] > 1:
                        im = sp.rotate(-math.degrees(ang), resample=Image.BICUBIC)
                    else:
                        im = sp.rotate(-math.degrees(ang), resample=Image.BICUBIC, expand=True)
                    paste_c(img, im, o["cx"], sy)
                else:
                    cx = o["cx"] + o["amp"] * math.sin(o["omega"] * t + o["phase"])
                    paste_c(img, sp, cx, sy)
                    # drehende Zahnräder an den Enden
                    d = ImageDraw.Draw(img)
                    for ex in (cx - o["half"] - 4, cx + o["half"] + 4):
                        for k in range(6):
                            a = t * 6 + k * math.pi / 3
                            d.line([(ex, sy), (ex + math.cos(a) * 26, sy + math.sin(a) * 26)],
                                   fill=(255, 220, 120), width=6)
                        d.ellipse([ex - 12, sy - 12, ex + 12, sy + 12], fill=(255, 230, 160), outline=(120, 40, 20),
                                  width=3)
            elif o["kind"] == "bump":
                sp = self.bump_sprites[i]
                sc = 1 + (0.35 * flash if flash else 0) + 0.04 * math.sin(t * 5 + i)
                if abs(sc - 1) > 0.01:
                    sp = sp.resize((int(sp.width * sc), int(sp.height * sc)), Image.BILINEAR)
                # rotierender gestrichelter Ring
                d = ImageDraw.Draw(img)
                rr = o["r"] * sc + 14
                col = tuple(o["color"])
                for k in range(8):
                    a0 = math.degrees(t * o["spin"] * 2.2) + k * 45
                    d.arc([o["cx"] - rr, sy - rr, o["cx"] + rr, sy + rr], a0, a0 + 24,
                          fill=lerpc(col, (255, 255, 255), 0.3), width=5)
                paste_c(img, sp, o["cx"], sy)
                if i in self.pills:
                    paste_c(img, self.pills[i], o["cx"], sy + o["r"] * sc + 34)
            elif o["kind"] == "coin":
                hit_f = next((e["f"] for e in HITS if e["obj"] == i), None)
                if hit_f is not None and f >= hit_f:
                    continue
                sp = self.bump_sprites[i]
                sx = max(0.12, abs(math.cos(t * 3.2)))
                im = sp.resize((max(2, int(sp.width * sx)), sp.height), Image.BILINEAR)
                bob = math.sin(t * 4) * 10
                paste_c(img, im, o["cx"], sy + bob)
                paste_c(img, self.pills[i], o["cx"], sy + o["r"] + 44 + bob)
        draw_particles(img, f, cam_s)
        draw_ball(img, f, bx, by - cam_s, vx, vy, money, happy=landed)
        # schwebende Beträge
        for fl in FLOATS:
            age = (f - fl["f0"]) / FPS
            if 0 <= age < 1.15:
                k = ease_out_back(age / 0.25, 2.5) if age < 0.25 else 1.0
                im = fl["im"]
                if abs(k - 1) > 0.01:
                    im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BILINEAR)
                im = with_alpha(im, clamp((1.15 - age) / 0.35))
                x = clamp(fl["x"], im.width / 2 + 20, W - im.width / 2 - 20)
                paste_c(img, im, x, fl["y"] - cam_s - age * 130)
        # roter Blitz bei großen Kosten
        for e in HITS:
            age = (f - e["f"]) / FPS
            if 0 <= age < 0.3 and e["cost"] >= 300:
                ov = Image.new("RGB", (W, H), (255, 30, 60))
                img = Image.blend(img, ov, 0.28 * (1 - age / 0.3))
        # Sticker
        for (ts, txt, col) in CAPTIONS:
            age = t - ts
            if 0 <= age < CAP_DUR and not landed and t < T_KOMM:
                sp = caption_sprite(txt, col)
                k = ease_out_back(age / 0.3, 2.2)
                out = clamp((CAP_DUR - age) / 0.2)
                k *= out
                if k > 0.02:
                    im = sp.resize((max(1, int(sp.width * k)), max(1, int(sp.height * k))), Image.BILINEAR)
                    im = im.rotate(math.sin(age * 7) * 3, resample=Image.BICUBIC, expand=True)
                    paste_c(img, im, W / 2, 470)
        # KOMM SCHON (Spannung bis zur Landung)
        if T_KOMM <= t < LAND_F / FPS:
            beat = abs(math.sin((t - T_KOMM) * math.pi * 2.4))
            sp = caption_sprite("KOMM SCHON… KOMM SCHON…", (230, 40, 90))
            k = 0.92 + 0.12 * beat
            im = sp.resize((int(sp.width * k), int(sp.height * k)), Image.BILINEAR)
            paste_c(img, im, W / 2, 470)
            # pulsierende rote Vignette
            vig = self.vignette()
            img.paste(vig, (0, 0), with_alpha(vig, 0.45 + 0.35 * beat))
        # HUD
        disp = self.money_disp(f)
        draw_hud(img, f, disp, money, t, final=landed)
        # Hook
        if t < 3.0:
            self.draw_hook(img, t)
        # Ende
        if landed:
            img = self.draw_end(img, f)
        return img

    @lru_cache(None)
    def vignette(self):
        m = np.zeros((H, W), np.float32)
        ys, xs = np.mgrid[0:H, 0:W]
        dx, dy = (xs - W / 2) / (W / 2), (ys - H / 2) / (H / 2)
        dist = np.sqrt(dx ** 2 * 1.0 + dy ** 2 * 0.8)
        a = np.clip((dist - 0.75) / 0.5, 0, 1) * 200
        im = Image.new("RGBA", (W, H), (255, 20, 60, 0))
        im.putalpha(Image.fromarray(a.astype(np.uint8)))
        return im

    _disp = {}

    def money_disp(self, f):
        if f in self._disp:
            return self._disp[f]
        # zählt sichtbar herunter, endet exakt beim echten Wert
        disp = START_MONEY
        start = max(0, f - 40)
        if start - 1 in self._disp:
            disp = self._disp[start - 1]
        else:
            disp = ball_state(start)[4]
        for j in range(start, f + 1):
            target = ball_state(j)[4]
            disp = disp + (target - disp) * 0.22
            if abs(disp - target) < 1:
                disp = target
        self._disp[f] = disp
        return disp

    def draw_hook(self, img, t):
        cy = 640
        k_in = ease_out_back(t / 0.28, 2.0) if t < 0.28 else 1.0
        k_in = max(k_in, 0.85)
        out = clamp((t - 2.45) / 0.4)
        k = k_in * (1 - 0.6 * ease_out(out))
        alpha = 1 - ease_out(out)
        if alpha <= 0.01:
            return
        # drehender Regenbogen-Sonnenkranz
        sun = self.sun.rotate(t * 35, resample=Image.BILINEAR)
        s = int(1150 * k)
        sun = with_alpha(sun.resize((s, s), Image.BILINEAR), alpha * 0.8)
        paste_c(img, sun, W / 2, cy - out * 200)
        card = self.hook_card()
        im = card.resize((int(card.width * k), int(card.height * k)), Image.BILINEAR)
        im = im.rotate(math.sin(t * 5) * 2.0, resample=Image.BICUBIC, expand=True)
        paste_c(img, with_alpha(im, alpha), W / 2, cy - out * 200)

    @lru_cache(None)
    def hook_card(self):
        l1 = text_sprite("SCHAFFT ES", font("black", 66), (255, 255, 255), 6, (10, 0, 30))
        l2 = text_sprite("MEIN GEHALT", font("black", 104), (60, 245, 140), 8, (10, 0, 30))
        l3 = text_sprite("BIS ZUM URLAUB?", font("black", 72), (255, 214, 50), 7, (10, 0, 30))
        e = emoji("🏖️", 92)
        sub = text_sprite("2.550 € netto · was übrig bleibt = Urlaub", font("inter", 36), (235, 230, 255))
        w = max(l1.width, l2.width, l3.width + e.width + 10, sub.width) + 80
        h = l1.height + l2.height + l3.height + sub.height + 70
        im = Image.new("RGBA", (w + 20, h + 26), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([10, 22, w + 10, h + 22], radius=44, fill=(0, 0, 0, 140))
        d.rounded_rectangle([10, 10, w + 10, h + 10], radius=44, fill=(22, 10, 52, 238), outline=(255, 80, 200),
                            width=7)
        y = 34
        for li in (l1, l2):
            im.alpha_composite(li, ((w + 20 - li.width) // 2, y))
            y += li.height - 4
        x3 = (w + 20 - (l3.width + e.width + 10)) // 2
        im.alpha_composite(l3, (x3, y))
        im.alpha_composite(e, (x3 + l3.width + 10, y + (l3.height - e.height) // 2))
        y += l3.height + 6
        im.alpha_composite(sub, ((w + 20 - sub.width) // 2, y))
        return im

    @lru_cache(None)
    def end_overlay(self):
        a = np.zeros((H, W), np.float32)
        ys = np.arange(H)
        top, bot = 380, 1560
        prof = np.clip((ys - top) / 80, 0, 1) * np.clip((bot - ys) / 90, 0, 1)
        a[:] = (prof * 238)[:, None]
        im = Image.new("RGBA", (W, H), (12, 4, 30, 0))
        im.putalpha(Image.fromarray(a.astype(np.uint8)))
        return im

    def draw_end(self, img, f):
        te = (f - LAND_F) / FPS
        # weißer Blitz beim Einschlag
        if te < 0.18:
            img = Image.blend(img, Image.new("RGB", (W, H), (255, 250, 220)), 0.4 * (1 - te / 0.18))
        k = ease_out((te - 0.55) / 0.35)
        if k > 0:
            img.paste(self.end_overlay(), (0, 0), with_alpha(self.end_overlay(), k))
        t = f / FPS
        if te > 0.6:
            sun = self.sun.rotate(-t * 30, resample=Image.BILINEAR)
            s = int(1100 * ease_out((te - 0.6) / 0.5))
            if s > 4:
                paste_c(img, with_alpha(sun.resize((s, s), Image.BILINEAR), 0.75), W / 2, 590)
            sp = self.end_text("GESCHAFFT!")
            kk = ease_out_back((te - 0.6) / 0.35, 2.6)
            im = sp.resize((max(1, int(sp.width * kk)), max(1, int(sp.height * kk))), Image.BILINEAR)
            im = im.rotate(math.sin(te * 4) * 3, resample=Image.BICUBIC, expand=True)
            paste_c(img, im, W / 2, 560)
        if te > 1.25:
            kk = ease_out_back((te - 1.25) / 0.3, 2.0)
            sp = self.end_text("Übrig für den Urlaub:")
            paste_c(img, with_alpha(sp, clamp((te - 1.25) / 0.2)), W / 2, 700)
            sp = self.end_text("AMOUNT")
            im = sp.resize((max(1, int(sp.width * kk)), max(1, int(sp.height * kk))), Image.BILINEAR)
            paste_c(img, im, W / 2, 810)
        if te > 2.05:
            kk = ease_out_back((te - 2.05) / 0.3, 2.0)
            sp = self.end_text("BALKONIEN")
            im = sp.resize((max(1, int(sp.width * kk)), max(1, int(sp.height * kk))), Image.BILINEAR)
            im = im.rotate(4, resample=Image.BICUBIC, expand=True)
            paste_c(img, im, W / 2, 950)
        if te > 2.8:
            kk = ease_out_back((te - 2.8) / 0.35, 1.8)
            sp = self.end_text("CTA")
            im = sp.resize((max(1, int(sp.width * kk)), max(1, int(sp.height * kk))), Image.BILINEAR)
            paste_c(img, im, W / 2, 1150)
            e = emoji("👇", 96)
            paste_c(img, e, W / 2, 1335 + abs(math.sin(te * 6)) * 26)
        return img

    @lru_cache(None)
    def end_text(self, which):
        if which == "GESCHAFFT!":
            return text_sprite("GESCHAFFT!", font("black", 112), (255, 214, 50), 10, (40, 0, 40))
        if which == "Übrig für den Urlaub:":
            return text_sprite(which, font("black", 46), (255, 255, 255), 5, (20, 0, 30))
        if which == "AMOUNT":
            sp = text_sprite(fmt_eur(FINAL_MONEY), font("black", 190), (60, 245, 140), 10, (10, 30, 20))
            g = glow(sp, 22, 1.4)
            out = Image.new("RGBA", sp.size, (0, 0, 0, 0))
            out.alpha_composite(g)
            out.alpha_composite(sp)
            return out
        if which == "BALKONIEN":
            ts = text_sprite("Urlaubsziel: Balkonien", font("hand", 92), (255, 255, 255), 4, (20, 0, 30))
            e = emoji("🏖️", 84)
            im = Image.new("RGBA", (ts.width + e.width + 16, max(ts.height, e.height)), (0, 0, 0, 0))
            im.alpha_composite(ts, (0, (im.height - ts.height) // 2))
            im.alpha_composite(e, (ts.width + 16, (im.height - e.height) // 2))
            return im
        if which == "CTA":
            l1 = text_sprite("WÜRDE DEIN GEHALT", font("black", 60), (20, 10, 30))
            l2 = text_sprite("ES SCHAFFEN?", font("black", 60), (20, 10, 30))
            l3 = text_sprite("Was frisst dein Gehalt? Ab in die Kommentare!", font("inter", 34), (60, 30, 60))
            w = max(l1.width, l2.width, l3.width) + 80
            h = l1.height + l2.height + l3.height + 60
            im = Image.new("RGBA", (w + 20, h + 26), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle([10, 22, w + 10, h + 22], radius=40, fill=(0, 0, 0, 150))
            d.rounded_rectangle([10, 10, w + 10, h + 10], radius=40, fill=(255, 214, 50), outline=(255, 255, 255),
                                width=6)
            y = 34
            for li in (l1, l2):
                im.alpha_composite(li, ((w + 20 - li.width) // 2, y))
                y += li.height - 2
            im.alpha_composite(l3, ((w + 20 - l3.width) // 2, y + 10))
            return im
        raise KeyError(which)


# ---------------------------------------------------------------- Ausgabe
_R = None


def _init():
    global _R
    _R = Renderer()


def _render(f):
    return _R.frame(f).tobytes()


def render_video():
    import audio
    wav = os.path.join(BUILD, "audio.wav")
    info = dict(fps=FPS, land_t=LAND_F / FPS, komm_t=T_KOMM, events=RUN["events"],
                first_hit_t=next(e["f"] for e in HITS if e["cost"]) / FPS,
                captions=[c[0] for c in CAPTIONS if c[0] < T_KOMM] + [T_KOMM])
    audio.build(wav, NFRAMES / FPS, info)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    from multiprocessing import Pool
    with Pool(os.cpu_count(), initializer=_init) as pool:
        for i, buf in enumerate(pool.imap(_render, range(NFRAMES), chunksize=8)):
            p.stdin.write(buf)
            if i % 120 == 0:
                print(f"frame {i}/{NFRAMES}", flush=True)
    p.stdin.close()
    p.wait()
    print("fertig:", OUT, f"{NFRAMES / FPS:.1f}s")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        os.makedirs(os.path.join(BUILD, "stills"), exist_ok=True)
        r = Renderer()
        for s in sys.argv[2:]:
            f = min(NFRAMES - 1, int(float(s) * FPS))
            r.frame(f).save(os.path.join(BUILD, "stills", f"still_{float(s):06.2f}.png"))
            print("still", s)
    else:
        render_video()
