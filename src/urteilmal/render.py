"""URTEIL MAL! Folge 01 – Der Döner-Skandal: rendert das 9:16-Video (1080x1920, 30 fps).

python3 audio.py                  # Tonspur + Zeitplan
python3 render.py                 # -> ../../urteil-mal-01-doener-skandal.mp4
python3 render.py preview 1 20 40 # Standbilder -> build/doener/stills/
"""
import json
import math
import random
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

import chars
from chars import HX, HY, INK, P, S, box
import importlib
import os

TL = importlib.import_module(os.environ.get("EP", "timeline"))
LAW_CARDS = getattr(TL, "LAW_CARDS", [])
SPEAKERS = TL.SPEAKERS

ROOT = Path(__file__).resolve().parents[2]
B = ROOT / "build" / getattr(TL, "BUILD", "doener")
OUT_FILE = ROOT / os.environ.get("VIDEO_OUT", getattr(TL, "OUT", "urteil-mal-01-doener-skandal.mp4"))
W, H, FPS = 1080, 1920, 30
CX = 520   # Mitte der TikTok-Safe-Zone (rechts liegen die Buttons)
WW, WH = 2160, 3840
OUTW = 7

F_UNB = str(ROOT / "fonts" / "Unbounded_900Black.ttf")
F_UNB7 = str(ROOT / "fonts" / "Unbounded_700Bold.ttf")
F_HAND = str(ROOT / "fonts" / "Caveat_700Bold.ttf")
F_INTER = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"

HEADS = {"richard": (1080, 900), "horst": (2000, 1600), "dennis": (560, 2480),
         "sabine": (1300, 2610), "klaus": (1760, 2440)}
HEADS.update(getattr(TL, "HEADS", {}))
CAMS = getattr(TL, "CAMS", {})
ROBOT_POS = getattr(TL, "ROBOT_POS", None)
F_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
HORST_FINAL = (1500, 930)
DOENER_POS = (1470, 1196)


@lru_cache(maxsize=None)
def font(path, size):
    return ImageFont.truetype(path, size)


def clamp01(x):
    return max(0.0, min(1.0, x))


def ease_out(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def ease_back(x, s=1.8):
    x = clamp01(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


# ------------------------------------------------------------------ Kulisse
def _star(d, x, y, r, col):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=col, outline=INK, width=3)


def ring_text(img, text, cx, cy, r, center_deg, size, col, bottom=False):
    """Schrift entlang eines Kreisbogens (oben im Uhrzeigersinn, unten lesbar von links nach rechts)."""
    f = font(F_UNB, size)
    widths = [f.getlength(ch) for ch in text]
    total = sum(widths) + 6 * (len(text) - 1)
    span = math.degrees(total / r)
    a = center_deg + (span / 2 if bottom else -span / 2)
    for ch, w_ in zip(text, widths):
        step = math.degrees((w_ + 6) / r)
        mid = a + (-step / 2 if bottom else step / 2)
        rad = math.radians(mid)
        x, y = cx + r * math.cos(rad), cy + r * math.sin(rad)
        tile = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((size, size), ch, font=f, fill=col, anchor="mm", stroke_width=4, stroke_fill=INK)
        rot = -(mid - 90) if bottom else -(mid + 90)
        tile = tile.rotate(rot, resample=Image.BICUBIC)
        img.paste(tile, (int(x - size), int(y - size)), tile)
        a += -step if bottom else step

def build_background():
    img = Image.new("RGB", (WW * 2, WH * 2), (226, 214, 190))
    d = ImageDraw.Draw(img)
    s2 = lambda v: int(v * 2)
    # Wand mit leichtem Verlauf
    for y in range(0, 2000 * 2, 8):
        t = y / 4000
        c = (int(232 - 30 * t), int(220 - 30 * t), int(196 - 30 * t))
        d.rectangle([0, y, WW * 2, y + 8], fill=c)
    # Neonröhren
    for x in (380, 1500):
        d.rounded_rectangle([s2(x), s2(40), s2(x + 300), s2(80)], radius=20, fill=(250, 252, 255), outline=INK, width=8)
    # Holzvertäfelung hinter dem Richter
    d.rectangle([s2(250), s2(170), s2(1910), s2(1300)], fill=(118, 72, 44), outline=INK, width=14)
    for k in range(9):
        x = 250 + k * (1660 / 8)
        d.line([(s2(x), s2(170)), (s2(x), s2(1300))], fill=(92, 54, 32), width=10)
    # Wappen: rundes Siegel mit ironischem Spruch "RECHT HABEN ≠ RECHT BEKOMMEN"
    cx, cy = 1080, 420
    gold, red, cream = (236, 188, 66), (150, 30, 40), (248, 236, 206)
    d.ellipse([s2(cx - 205), s2(cy - 205), s2(cx + 205), s2(cy + 205)], fill=gold, outline=INK, width=12)
    d.ellipse([s2(cx - 190), s2(cy - 190), s2(cx + 190), s2(cy + 190)], fill=red, outline=INK, width=8)
    d.ellipse([s2(cx - 122), s2(cy - 122), s2(cx + 122), s2(cy + 122)], fill=cream, outline=INK, width=10)
    ring_text(img, "RECHT HABEN", cx * 2, cy * 2, 152 * 2, -90, 66, gold)
    ring_text(img, "RECHT BEKOMMEN", cx * 2, cy * 2, 152 * 2, 90, 66, gold, bottom=True)
    for sx in (-1, 1):   # Sternchen zwischen den Schriftzügen
        _star(d, s2(cx + sx * 156), s2(cy), s2(14), gold)
    d.text((s2(cx), s2(cy - 8)), "≠", font=font(F_INTER, s2(190)), fill=red, anchor="mm",
           stroke_width=6, stroke_fill=INK)
    # Boden
    for y in range(2000 * 2, WH * 2, 8):
        t = (y - 4000) / (WH * 2 - 4000)
        c = (int(150 - 40 * t), int(160 - 40 * t), int(176 - 40 * t))
        d.rectangle([0, y, WW * 2, y + 8], fill=c)
    for k in range(-6, 14):
        x0 = 1080 + k * 260
        d.line([(s2(1080 + k * 120), s2(1950)), (s2(x0 + (x0 - 1080) * 1.4), s2(WH))], fill=(128, 138, 152), width=6)
    # Sockelleiste
    d.rectangle([0, s2(1930), WW * 2, s2(1990)], fill=(90, 56, 36), outline=INK, width=10)
    return img.resize((WW, WH), Image.LANCZOS)


def build_rail():
    y0 = 2120
    lay = Image.new("RGBA", (WW * 2, 2 * 460), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    s2 = lambda v: int(v * 2)
    yy = lambda v: int((v - y0) * 2)
    d.rectangle([s2(30), yy(2140), s2(2130), yy(2200)], fill=(120, 76, 46), outline=INK, width=12)
    for k in range(23):
        x = 70 + k * 92
        d.rectangle([s2(x), yy(2200), s2(x + 30), yy(2520)], fill=(132, 84, 52), outline=INK, width=8)
    d.rectangle([s2(30), yy(2500), s2(2130), yy(2550)], fill=(110, 70, 42), outline=INK, width=10)
    return lay.resize((WW, 460), Image.LANCZOS), y0


def build_bench():
    lay = Image.new("RGBA", (WW * 2, 2 * 820), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    y0 = 1210
    s2 = lambda v: int(v * 2)
    yy = lambda v: int((v - y0 + 40) * 2)
    d.rectangle([s2(300), yy(1250), s2(1860), yy(1975)], fill=(134, 84, 50), outline=INK, width=14)
    d.rectangle([s2(270), yy(1205), s2(1890), yy(1262)], fill=(170, 112, 70), outline=INK, width=14)
    for k in range(3):
        x = 380 + k * 500
        d.rectangle([s2(x), yy(1330), s2(x + 400), yy(1880)], outline=(96, 58, 34), width=12)
    d.rounded_rectangle([s2(880), yy(1420), s2(1280), yy(1520)], radius=20, fill=(232, 190, 80), outline=INK, width=8)
    d.text((s2(1080), yy(1470)), "RICHTER", font=font(F_UNB7, 90), fill=INK, anchor="mm")
    return lay.resize((WW, 820), Image.LANCZOS), y0 - 40


def build_legs(skip=(), only=None):
    """Beine und Schuhe von Dennis, Sabine und Klaus (unter den Tischen sichtbar)."""
    y0 = 3380
    lay = Image.new("RGBA", (WW * 2, 2 * (WH - y0)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    s2 = lambda v: int(v * 2)
    yy = lambda v: int((v - y0) * 2)
    spec = {"dennis": ((140, 140, 150), (245, 245, 245), 40), "sabine": ((70, 100, 160), (255, 255, 255), 30),
            "klaus": ((34, 44, 86), (30, 24, 22), 38)}
    for nm, (pants, shoe, lw) in spec.items():
        if nm in skip or (only and nm not in only):
            continue
        hx = HEADS[nm][0]
        for sx in (-1, 1):
            x = hx + sx * 46
            d.rectangle([s2(x - lw), yy(3380), s2(x + lw), yy(3770)], fill=pants, outline=INK, width=10)
            d.rounded_rectangle([s2(x - lw - 6 + sx * 10), yy(3762), s2(x + lw + 26 * sx if sx > 0 else x + lw + 6),
                                 yy(3812)], radius=22, fill=shoe, outline=INK, width=10)
            if sx < 0:
                d.rounded_rectangle([s2(x - lw - 32), yy(3762), s2(x + lw + 6), yy(3812)], radius=22, fill=shoe, outline=INK, width=10)
        if nm == "sabine":   # Teddyjacke reicht bis über die Hüfte
            d.rectangle([s2(hx - 140), yy(3380), s2(hx + 140), yy(3440)], fill=(250, 170, 200), outline=INK, width=10)
    return lay.resize((WW, WH - y0), Image.LANCZOS), y0


def build_tables():
    lay = Image.new("RGBA", (WW * 2, 2 * 900), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    y0 = 2940
    s2 = lambda v: int(v * 2)
    yy = lambda v: int((v - y0) * 2)
    for (x0, x1, label) in [(90, 1010, "KLÄGER"), (1100, 2090, "BEKLAGTE")]:
        d.rectangle([s2(x0 + 30), yy(3010), s2(x1 - 30), yy(3500)], fill=(120, 76, 46), outline=INK, width=12)
        d.rectangle([s2(x0), yy(2960), s2(x1), yy(3015)], fill=(160, 104, 64), outline=INK, width=12)
        for x in (x0 + 60, x1 - 120):
            d.rectangle([s2(x), yy(3500), s2(x + 60), yy(3830)], fill=(90, 56, 36), outline=INK, width=10)
        mx = (x0 + x1) / 2
        d.polygon([(s2(mx - 170), yy(2962)), (s2(mx + 170), yy(2962)), (s2(mx + 150), yy(2880)), (s2(mx - 150), yy(2880))],
                  fill=(250, 250, 245), outline=INK, width=8)
        d.text((s2(mx), yy(2921)), label, font=font(F_UNB7, 64), fill=INK, anchor="mm")
    return lay.resize((WW, 900), Image.LANCZOS), y0


@lru_cache(maxsize=16)
def props_layer(doener_state, gavel_up, sparkle):
    """Requisiten auf dem Richtertisch (Tasse, Hammer, Döner mit Post-it) – lokales Sprite um den Tisch."""
    x0, y0, w, h = 420, 860, 1400, 420
    img = Image.new("RGBA", (S(w), S(h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    L = lambda x, y: (x - x0, y - y0)
    # Tasse
    mx, my = L(640, 1150)
    d.rounded_rectangle(box(mx, my, 50, 58), radius=S(12), fill=(250, 250, 250), outline=INK, width=S(6))
    d.arc(box(mx + 56, my, 26, 26), 270, 90, fill=INK, width=S(10))
    d.text((S(mx), S(my)), "RUHE", font=font(F_INTER, S(20)), fill=(200, 40, 40), anchor="mm")
    # Hammer
    gx, gy = L(860, 1186)
    if gavel_up:
        d.line(P([(gx + 40, gy - 10), (gx - 40, gy - 190)]), fill=(110, 66, 36), width=S(18))
        d.rounded_rectangle(box(gx - 50, gy - 210, 60, 32), radius=S(10), fill=(140, 86, 48), outline=INK, width=S(6))
    else:
        d.line(P([(gx - 10, gy), (gx + 150, gy - 20)]), fill=(110, 66, 36), width=S(18))
        d.rounded_rectangle(box(gx - 20, gy - 8, 34, 50), radius=S(10), fill=(140, 86, 48), outline=INK, width=S(6))
    d.ellipse(box(gx - 20, gy + 26, 60, 12), fill=(90, 56, 36), outline=INK, width=S(4))
    # Döner
    dx, dy = L(*DOENER_POS)
    if doener_state in ("held", "none"):
        pass
    elif doener_state == "full":
        d.polygon(P([(dx - 70, dy - 40), (dx + 70, dy - 40), (dx + 20, dy + 40), (dx - 20, dy + 40)]),
                  fill=(205, 210, 218), outline=INK, width=S(6))
        d.chord(box(dx, dy - 40, 72, 46), 180, 360, fill=(230, 180, 110), outline=INK, width=S(6))
        for k, c in enumerate([(160, 90, 50), (80, 170, 70), (220, 60, 50), (250, 246, 230)]):
            d.ellipse(box(dx - 40 + k * 26, dy - 56 + (k % 2) * 8, 16, 12), fill=c)
    else:
        chars.prop_foil(d, dx, dy - 4, 1.0)
    if sparkle:
        for (sx, sy, r) in [(dx - 110, dy - 90, 26), (dx + 10, dy - 130, 34), (dx + 140, dy - 110, 22), (dx - 60, dy - 150, 18)]:
            d.polygon(P([(sx, sy - r), (sx + r * 0.25, sy - r * 0.25), (sx + r, sy), (sx + r * 0.25, sy + r * 0.25),
                         (sx, sy + r), (sx - r * 0.25, sy + r * 0.25), (sx - r, sy), (sx - r * 0.25, sy - r * 0.25)]),
                      fill=(255, 240, 120), outline=INK, width=S(3))
    return img.resize((w, h), Image.LANCZOS), (x0, y0)


@lru_cache(maxsize=32)
def robot_layer(kiss, led, sign=True, laugh=False, phase=0):
    """Saugroboter „Schätzelein“ auf dem Tisch der Beklagten, mit Schild (Folge 3)."""
    w, h = 460, 430          # unten Platz für die Zunge; Standfläche bleibt bei y=330
    img = Image.new("RGBA", (S(w), S(h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = w / 2, 250
    # Schild
    if sign:
        _sign(d, cx)
    if laugh:   # pulsierendes Leuchten hinter dem Roboter
        glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        for k, a in ((60, 50), (40, 80), (22, 110)):
            rr = k + 14 * (phase % 2)
            gd.ellipse(box(cx, cy, 170 + rr, 52 + rr), fill=(255, 236, 120, a))
        img.alpha_composite(glow)
        d = ImageDraw.Draw(img)
    _robot_body(d, cx, cy, kiss, led, laugh)
    return img.resize((w, h), Image.LANCZOS), (w, 330)


def _sign(d, cx):
    d.rounded_rectangle(box(cx, 44, 176, 40), radius=S(10), fill=(255, 226, 60), outline=INK, width=S(5))
    d.text((S(cx), S(30)), "SAUGROBOTER", font=font(F_INTER, S(26)), fill=INK, anchor="mm")
    d.text((S(cx), S(62)), "„SCHÄTZELEIN“", font=font(F_INTER, S(24)), fill=(200, 30, 40), anchor="mm")
    d.line(P([(cx, 84), (cx, 150)]), fill=INK, width=S(5))


def _robot_body(d, cx, cy, kiss, led, laugh=False):
    # Körper (Zylinder)
    d.ellipse(box(cx, cy + 22, 170, 52), fill=(40, 42, 50), outline=INK, width=S(OUTW))
    d.rectangle([S(cx - 170 + OUTW / 2), S(cy - 12), S(cx + 170 - OUTW / 2), S(cy + 22)], fill=(40, 42, 50))
    d.line(P([(cx - 170, cy - 12), (cx - 170, cy + 22)]), fill=INK, width=S(OUTW))
    d.line(P([(cx + 170, cy - 12), (cx + 170, cy + 22)]), fill=INK, width=S(OUTW))
    d.ellipse(box(cx, cy - 12, 170, 52), fill=(96, 104, 118), outline=INK, width=S(OUTW))
    d.ellipse(box(cx, cy - 18, 40, 14), fill=(160, 168, 182), outline=INK, width=S(4))
    g = (40, 220, 236) if led else (30, 90, 100)
    if laugh:   # lachende ^ ^ Augen, offener Mund, Zunge nach links (zum Gegner)
        for sx in (-1, 1):
            d.line(P([(cx + sx * 40 - 16, cy + 30), (cx + sx * 40, cy + 16), (cx + sx * 40 + 16, cy + 30)]),
                   fill=INK, width=S(11), joint="curve")
            d.line(P([(cx + sx * 40 - 16, cy + 30), (cx + sx * 40, cy + 16), (cx + sx * 40 + 16, cy + 30)]),
                   fill=(60, 240, 255), width=S(6), joint="curve")
        d.chord(box(cx, cy + 46, 44, 22), 0, 180, fill=(70, 20, 30), outline=INK, width=S(4))
        tx, ty = cx - 30, cy + 60
        k_ = 1.8
        tp = [(26, -8), (-30, 2), (-62, 22), (-58, 42), (-28, 40), (18, 16)]
        d.polygon(P([(tx + x * k_, ty - 4 + y * k_) for x, y in tp]), fill=(240, 110, 130), outline=INK, width=S(5))
        d.line(P([(tx + 8 * k_, ty - 4 + 4 * k_), (tx - 40 * k_, ty - 4 + 24 * k_)]), fill=(200, 70, 95), width=S(4))
    else:
        for sx in (-1, 1):
            d.rounded_rectangle(box(cx + sx * 40, cy + 24, 18, 8), radius=S(5), fill=g, outline=INK, width=S(3))
    if kiss:
        d.ellipse(box(cx + 78, cy - 26, 22, 11), fill=(214, 30, 64), outline=INK, width=S(3))
        d.ellipse(box(cx + 78, cy - 10, 20, 10), fill=(214, 30, 64), outline=INK, width=S(3))


@lru_cache(maxsize=4)
def horst_legs(base_y, floor=3812):
    """Graue Hosenbeine + schwarze Schuhe von Horst bis zum Boden (wenn er im Saal steht)."""
    w, h = 520, max(40, floor - base_y)
    img = Image.new("RGBA", (S(w), S(h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    grey = (126, 130, 140)
    cx = w / 2
    for sx in (-1, 1):   # exakt gleiche Breite wie die Hosenbeine im Sprite -> durchgehende lange Hose
        x0, x1 = (cx - 230, cx - 14) if sx < 0 else (cx + 14, cx + 230)
        d.rectangle([S(x0), 0, S(x1), S(h - 40)], fill=grey)
        d.line([(S(x0), 0), (S(x0), S(h - 40))], fill=INK, width=S(OUTW))
        d.line([(S(x1), 0), (S(x1), S(h - 40))], fill=INK, width=S(OUTW))
        sx0, sx1 = (x0 - 10, x1 + 4) if sx < 0 else (x0 - 4, x1 + 10)
        d.rounded_rectangle([S(sx0), S(h - 52), S(sx1), S(h)], radius=S(22), fill=(28, 24, 22), outline=INK, width=S(OUTW))
    return img.resize((w, h), Image.LANCZOS)


@lru_cache(maxsize=4)
def emoji(ch, size):
    f = ImageFont.truetype(F_EMOJI, 109)
    im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)


@lru_cache(maxsize=1)
def door_scene():
    """Gerichtstür mit Zettel 'EHEFRAU ZU VERSCHENKEN' (Folge 4)."""
    img = Image.new("RGB", (W, H), (226, 214, 190))
    d = ImageDraw.Draw(img)
    for y in range(0, H, 8):
        c = int(232 - 30 * y / H)
        d.rectangle([0, y, W, y + 8], fill=(c, c - 12, c - 36))
    d.rectangle([150, 300, 890, 1720], fill=(118, 72, 44), outline=INK, width=10)
    d.rectangle([200, 360, 840, 1720], fill=(140, 88, 54), outline=INK, width=8)
    for (x0, y0, x1, y1) in [(250, 420, 790, 900), (250, 980, 790, 1660)]:
        d.rectangle([x0, y0, x1, y1], outline=(96, 58, 34), width=8)
    d.ellipse([720, 1060, 790, 1130], fill=(232, 190, 80), outline=INK, width=6)
    d.rounded_rectangle([330, 410, 710, 490], radius=12, fill=(232, 190, 80), outline=INK, width=6)
    d.text((520, 450), "AMTSGERICHT", font=font(F_UNB7, 40), fill=INK, anchor="mm")
    note = Image.new("RGBA", (600, 440), (0, 0, 0, 0))
    nd = ImageDraw.Draw(note)
    nd.rectangle([10, 10, 590, 430], fill=(255, 250, 225), outline=INK, width=6)
    nd.text((300, 90), "EHEFRAU", font=font(F_UNB, 66), fill=(200, 30, 40), anchor="mm")
    nd.text((300, 175), "ZU VERSCHENKEN!", font=font(F_UNB, 50), fill=INK, anchor="mm")
    nd.text((300, 280), "Bitte NICHT", font=font(F_HAND, 64), fill=(30, 30, 120), anchor="mm")
    nd.text((300, 350), "zurückbringen!", font=font(F_HAND, 64), fill=(30, 30, 120), anchor="mm")
    nd.ellipse([280, 16, 320, 56], fill=(220, 40, 40), outline=INK, width=4)
    note = note.rotate(-4, expand=True, resample=Image.BICUBIC)
    img.paste(note, (520 - note.width // 2, 620), note)
    return img


def ad_card(img, t_in):
    """Kleinanzeige 'Ehemann, gebraucht' (Folge 4)."""
    s_ = ease_back(t_in / 0.3)
    if s_ <= 0.02:
        return
    cw, ch = 820, 720
    lay = Image.new("RGBA", (cw + 20, ch + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([14, 14, cw + 14, ch + 14], radius=30, fill=(15, 12, 20))
    d.rounded_rectangle([4, 4, cw, ch], radius=30, fill=(255, 255, 255), outline=(15, 12, 20), width=6)
    d.rounded_rectangle([4, 4, cw, 110], radius=30, fill=(46, 160, 90))
    d.rectangle([4, 70, cw, 110], fill=(46, 160, 90))
    d.text((cw / 2, 58), "KLEINANZEIGE", font=font(F_UNB, 50), fill=(255, 255, 255), anchor="mm")
    d.text((50, 170), "EHEMANN, gebraucht", font=font(F_UNB, 50), fill=INK, anchor="lm")
    y = 260
    for line in ("• Leichte Gebrauchsspuren", "• Schnarcht", "• Fernbedienung inklusive", "• Keine Garantie"):
        d.text((60, y), line, font=font(F_INTER_B, 42), fill=(40, 36, 46), anchor="lm")
        y += 66
    d.text((cw / 2, 620), "1 € VB · nur Selbstabholung", font=font(F_INTER, 44), fill=(200, 30, 40), anchor="mm")
    lay = lay.rotate(-2, expand=True, resample=Image.BICUBIC)
    nw, nh = int(lay.width * s_), int(lay.height * s_)
    lay = lay.resize((nw, nh), Image.BILINEAR)
    img.paste(lay, (int(CX - nw / 2), int(760 - nh / 2)), lay)


@lru_cache(maxsize=4)
def phone_ad_layer(views):
    """Handy (bildschirmfüllend) mit Online-Anzeige 'EHEMANN, gebraucht' (Folge 4 Remix)."""
    w, h = 820, 1500
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, w, h], radius=90, fill=(26, 26, 32), outline=INK, width=10)
    d.rounded_rectangle([40, 70, w - 40, h - 70], radius=40, fill=(250, 250, 250))
    d.rounded_rectangle([w / 2 - 90, 24, w / 2 + 90, 48], radius=12, fill=(10, 10, 12))
    d.rectangle([40, 110, w - 40, 230], fill=(46, 160, 90))
    d.text((w / 2, 170), "Kleinanzeigen", font=font(F_UNB, 54), fill=(255, 255, 255), anchor="mm")
    # Foto: Dennis (unbearbeitet)
    ph = chars.sprite("dennis", "upset", 0, False, (0.0, 0.1), "", "", 0)
    ph = ph.crop((140, 80, 580, 560)).resize((440, 480), Image.LANCZOS)
    d.rectangle([80, 260, w - 80, 760], fill=(208, 216, 226), outline=INK, width=6)
    lay.paste(ph, (int(w / 2 - 220), 270), ph)
    d.text((w / 2, 820), "EHEMANN, gebraucht", font=font(F_UNB, 42), fill=INK, anchor="mm")
    y = 905
    for line in ("• Leichte Gebrauchsspuren", "• Schnarcht", "• Fernbedienung inklusive"):
        d.text((90, y), line, font=font(F_INTER_B, 44), fill=(40, 36, 46), anchor="lm")
        y += 68
    d.text((w / 2, 1150), "1 € VB", font=font(F_UNB, 84), fill=(200, 30, 40), anchor="mm")
    d.text((w / 2, 1240), "nur Selbstabholung", font=font(F_INTER, 44), fill=INK, anchor="mm")
    txt = f"👁 {views} Aufruf" + ("" if views == 1 else "e")
    d.rounded_rectangle([w / 2 - 210, 1300, w / 2 + 210, 1380], radius=40,
                        fill=(255, 230, 60) if views else (235, 235, 240), outline=INK, width=5)
    d.text((w / 2 + 20, 1340), txt.replace("👁 ", ""), font=font(F_UNB7, 42), fill=INK, anchor="mm")
    em = emoji("👁", 46)
    lay.paste(em, (int(w / 2 - 170), 1318), em)
    return lay


def phone_ad(img, t_in, views):
    s_ = ease_back(t_in / 0.35)
    if s_ <= 0.02:
        return
    lay = phone_ad_layer(views)
    sc = 0.95 * s_ * 1420 / lay.height
    lay = lay.resize((int(lay.width * sc), int(lay.height * sc)), Image.BILINEAR)
    img.paste(lay, (int(CX - lay.width / 2), int(980 - lay.height / 2)), lay)


def fifa_card_layer():
    """Handy mit Fußballspiel-Spielerkarte 'JESSICA 94 LA' (Folge 5)."""
    w, h = 820, 1500
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, w, h], radius=90, fill=(26, 26, 32), outline=INK, width=10)
    d.rounded_rectangle([40, 70, w - 40, h - 70], radius=40, fill=(18, 40, 30))
    d.rounded_rectangle([w / 2 - 90, 24, w / 2 + 90, 48], radius=12, fill=(10, 10, 12))
    d.text((w / 2, 170), "MEIN TEAM", font=font(F_UNB, 54), fill=(255, 255, 255), anchor="mm")
    gold, dk = (236, 196, 90), (150, 110, 30)
    cx, top, cw = w / 2, 250, 560
    card = [(cx - cw / 2, top + 60), (cx - cw / 2 + 70, top), (cx + cw / 2 - 70, top), (cx + cw / 2, top + 60),
            (cx + cw / 2, top + 820), (cx, top + 960), (cx - cw / 2, top + 820)]
    d.polygon(card, fill=gold, outline=INK, width=8)
    d.line([(cx - cw / 2 + 30, top + 80), (cx + cw / 2 - 30, top + 80)], fill=dk, width=4)
    d.text((cx - cw / 2 + 60, top + 170), "94", font=font(F_UNB, 110), fill=INK, anchor="lm")
    d.text((cx - cw / 2 + 70, top + 270), "LA", font=font(F_UNB, 56), fill=INK, anchor="lm")
    em = emoji("⚽", 150)
    lay.paste(em, (int(cx + 10), int(top + 120)), em)
    d.text((cx, top + 470), "JESSICA", font=font(F_UNB, 84), fill=INK, anchor="mm")
    d.line([(cx - 220, top + 530), (cx + 220, top + 530)], fill=dk, width=4)
    stats = [("TEM", "94"), ("SCH", "88"), ("PAS", "91"), ("DRI", "93"), ("DEF", "35"), ("PHY", "70")]
    for i, (k, v) in enumerate(stats):
        x = cx - 150 if i < 3 else cx + 90
        y = top + 600 + (i % 3) * 78
        d.text((x, y), v, font=font(F_UNB, 50), fill=INK, anchor="lm")
        d.text((x + 90, y), k, font=font(F_INTER_B, 42), fill=(60, 44, 20), anchor="lm")
    d.rounded_rectangle([w / 2 - 260, 1290, w / 2 + 260, 1380], radius=45, fill=(255, 232, 0), outline=INK, width=6)
    d.text((w / 2, 1335), "LIEBLINGSSPIELERIN", font=font(F_UNB7, 36), fill=INK, anchor="mm")
    return lay


def fifa_card(img, t_in):
    s_ = ease_back(t_in / 0.35)
    if s_ <= 0.02:
        return
    lay = fifa_card_layer()
    sc = 0.95 * s_ * 1420 / lay.height
    lay = lay.resize((int(lay.width * sc), int(lay.height * sc)), Image.BILINEAR)
    img.paste(lay, (int(CX - lay.width / 2), int(980 - lay.height / 2)), lay)


def hearts(img, t):
    """Aufsteigende Herzchen um den Kopf (Horst verliebt)."""
    for k, (x0, ph) in enumerate(((600, 0.0), (1060, 0.35), (520, 0.7), (1040, 1.0), (660, 0.5))):
        tt = t - ph * 0.6
        if tt < 0:
            continue
        y = 640 - tt * 300
        if y < 120:
            continue
        sz = 70 + 10 * math.sin(tt * 8 + k)
        em = emoji("❤️", int(sz))
        img.paste(em, (int(x0 + 25 * math.sin(tt * 5 + k) - sz / 2), int(y)), em)


def rocket_flame(img, cx, cy, t):
    """Raketenflamme + Rauch unter Dennis' Schuhen (Folge 4)."""
    d = ImageDraw.Draw(img)
    fl = 1 + 0.25 * math.sin(t * 60)
    for col, w, h in (((255, 120, 30), 120, 260), ((255, 200, 60), 80, 190), ((255, 250, 210), 40, 110)):
        d.polygon([(cx - w, cy), (cx + w, cy), (cx, cy + h * fl)], fill=col, outline=INK if w == 120 else None)
    for k in range(5):
        r = 50 + k * 18
        d.ellipse([cx - r + (k % 2) * 60 - 30, cy + 220 + k * 60 - r, cx + r + (k % 2) * 60 - 30, cy + 220 + k * 60 + r],
                  fill=(228, 228, 232), outline=INK)


# ------------------------------------------------------------------ Overlays (Ausgaberaum)
def text_wh(txt, f, stroke=0):
    b = f.getbbox(txt, stroke_width=stroke)
    return b[2] - b[0], b[3] - b[1]


def wrap(words, f, maxw):
    lines, cur = [], []
    for w_ in words:
        test = " ".join(cur + [w_])
        if cur and text_wh(test, f)[0] > maxw:
            lines.append(cur)
            cur = [w_]
        else:
            cur.append(w_)
    if cur:
        lines.append(cur)
    return lines


def chunks_for(text, f, maxw=780, max_lines=2):
    words = text.split()
    lines = wrap(words, f, maxw)
    out = []
    for i in range(0, len(lines), max_lines):
        out.append(lines[i:i + max_lines])
    return out


def draw_subtitle(img, ev, t_rel, y_center):
    f = font(F_INTER, 72)
    text = ev["text"]
    chunks = chunks_for(text, f)
    nwords = [sum(len(l) for l in c) for c in chunks]
    total_chars = sum(len(w) + 1 for w in text.split())
    dur = ev["dur"]
    # Zeit je Wort ~ Länge des Wortes
    words = text.split()
    times, acc = [], 0
    for w_ in words:
        times.append(acc / total_chars * dur)
        acc += len(w_) + 1
    k = sum(1 for tt in times if tt <= t_rel) - 1
    k = max(0, k)
    # welcher Chunk?
    idx, base = 0, 0
    for ci, n in enumerate(nwords):
        if k < base + n:
            idx = ci
            break
        base += n
    else:
        idx, base = len(chunks) - 1, sum(nwords[:-1])
    lines = chunks[idx]
    d = ImageDraw.Draw(img)
    lh = 90
    y = y_center - (len(lines) * lh) / 2
    wi = base
    for line in lines:
        widths = [text_wh(w_ + " ", f)[0] for w_ in line]
        x = CX - sum(widths) / 2
        for w_, ww in zip(line, widths):
            col = (255, 230, 60) if wi == k else (255, 255, 255)
            d.text((x, y), w_, font=f, fill=col, stroke_width=9, stroke_fill=(15, 12, 20))
            x += ww
            wi += 1
        y += lh
    # Sprecher-Label
    name, col = SPEAKERS[ev["who"]]
    if name:
        fl = font(F_UNB7, 30)
        tw, th = text_wh(name, fl)
        yl = y_center - (len(lines) * lh) / 2 - 62
        d.rounded_rectangle([CX - tw / 2 - 22, yl - 6, CX + tw / 2 + 22, yl + th + 18], radius=26, fill=col,
                            outline=(15, 12, 20), width=5)
        d.text((CX, yl + th / 2 + 6), name, font=fl, fill=(15, 12, 20), anchor="mm")


def draw_logo(img):
    d = ImageDraw.Draw(img)
    f = font(F_UNB, 40)
    d.rounded_rectangle([36, 196, 410, 270], radius=18, fill=(210, 30, 50), outline=(15, 12, 20), width=6)
    d.text((223, 233), "URTEIL MAL!", font=f, fill=(255, 255, 255), anchor="mm")


def big_text(img, lines, y, t_in, size=96, rot=-3):
    """Poppender Titeltext (Liste von (Text, Farbe))."""
    s = ease_back(t_in / 0.35)
    if s <= 0.01:
        return
    f = font(F_UNB, size)
    hs = []
    for txt, _ in lines:
        hs.append(text_wh(txt, f, 10))
    wmax = max(w_ for w_, _ in hs) + 40
    htot = sum(h_ + 24 for _, h_ in hs) + 20
    lay = Image.new("RGBA", (wmax, htot), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    yy = 10
    for (txt, col), (w_, h_) in zip(lines, hs):
        d.text((wmax / 2, yy + h_ / 2 + 6), txt, font=f, fill=col, stroke_width=10, stroke_fill=(15, 12, 20), anchor="mm")
        yy += h_ + 24
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    nw, nh = max(1, int(lay.width * s)), max(1, int(lay.height * s))
    lay = lay.resize((nw, nh), Image.BILINEAR)
    img.paste(lay, (int(CX - nw / 2), int(y - nh / 2)), lay)


def law_card(img, y, t_in, title, sub):
    s = ease_back(t_in / 0.3)
    if s <= 0.01:
        return
    cw, ch = 860, 166
    lay = Image.new("RGBA", (cw + 20, ch + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([14, 14, cw + 14, ch + 14], radius=30, fill=(15, 12, 20))
    d.rounded_rectangle([4, 4, cw, ch], radius=30, fill=(255, 252, 240), outline=(15, 12, 20), width=6)
    d.rounded_rectangle([4, 4, 40, ch], radius=18, fill=(210, 30, 50))
    d.text((66, 58), title, font=font(F_UNB, 48), fill=(210, 30, 50), anchor="lm")
    d.text((66, 124), sub, font=font(F_INTER_B, 34), fill=(30, 26, 36), anchor="lm")
    nw, nh = int(lay.width * s), int(lay.height * s)
    if nw < 2 or nh < 2:
        return
    lay = lay.resize((nw, nh), Image.BILINEAR)
    img.paste(lay, (int(CX - nw / 2), int(y - nh / 2)), lay)


@lru_cache(maxsize=4)
def speed_lines(seed):
    rnd = random.Random(seed)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cx, cy = W / 2, H * 0.36
    for _ in range(70):
        a = rnd.uniform(0, 2 * math.pi)
        r0 = rnd.uniform(620, 820)
        r1 = 1900
        wdt = rnd.uniform(0.008, 0.022)
        pts = [(cx + r0 * math.cos(a), cy + r0 * math.sin(a)),
               (cx + r1 * math.cos(a - wdt), cy + r1 * math.sin(a - wdt)),
               (cx + r1 * math.cos(a + wdt), cy + r1 * math.sin(a + wdt))]
        d.polygon(pts, fill=(255, 255, 255, 170))
    return lay


def bam(img, t_in, text="BÄM!", cx=790, cy=640):
    if not (0 <= t_in <= 0.45):
        return
    s = ease_back(t_in / 0.15)
    r = 230 * s
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    pts = []
    for i in range(24):
        a = i / 24 * 2 * math.pi
        rr = r * (1 if i % 2 else 0.62)
        pts.append((cx + rr * math.cos(a), cy + rr * 0.8 * math.sin(a)))
    d.polygon(pts, fill=(255, 220, 40), outline=(15, 12, 20), width=8)
    d.text((cx, cy), text, font=font(F_UNB, int(90 * s) + 1), fill=(210, 30, 50), stroke_width=6, stroke_fill=(15, 12, 20), anchor="mm")
    img.paste(lay, (0, 0), lay)


# ------------------------------------------------------------------ Szene
class Scene:
    def __init__(self):
        tl = json.load(open(B / "timeline.json"))
        self.total = tl["total"]
        self.events = tl["events"]
        self.bg = build_background()
        self.bench, self.bench_y = build_bench()
        self.tables, self.tables_y = build_tables()
        self.rail, self.rail_y = build_rail()
        self.legs, self.legs_y = build_legs()
        self.legs_nod, _ = build_legs(skip=("dennis",))
        dl, _ = build_legs(only=("dennis",))
        self.dennis_legs = dl.crop(dl.getbbox())
        self.dennis_legs_off = (dl.getbbox()[0], dl.getbbox()[1] + self.legs_y)
        kiss = False
        self.freeze_t = None
        for e in self.events:
            kiss = kiss or e.get("robot_kiss", False)
            e["_kiss"] = kiss
            if e.get("freeze") and self.freeze_t is None:
                self.freeze_t = e["start"]

    def event_at(self, t):
        cur = self.events[0]
        for e in self.events:
            if t >= e["start"] - 1e-6:
                cur = e
        return cur

    def camera(self, e, t):
        target, cw0, cw1 = e["cam"]
        tr = clamp01((t - e["start"]) / max(0.3, e["dur"]))
        if e.get("hook"):
            cw = cw1 + (cw0 - cw1) * (1 - ease_out((t - e["start"]) / 0.45))
        else:
            cw = cw0 + (cw1 - cw0) * ease_io(tr)
        if target in HEADS or target == "richard_horst":
            cw *= 0.95
        ch = cw * 16 / 9
        if target == "wide":
            cx, cy = WW / 2, WH / 2
        elif target in CAMS:
            cx, cy = CAMS[target]
        elif target == "doener":
            cx, cy = DOENER_POS[0] - 20, DOENER_POS[1] - 60
        elif target == "richard_horst":
            cx, cy = 1360, 960 + 0.16 * ch
        else:
            hx, hy = HEADS[target]
            cx, cy = hx, hy + (-0.02 if e.get("law") else 0.17) * ch
            cy -= e.get("cam_dy", 0) * ch
        # Shake
        sx = sy = 0
        shake_t = None
        if "shake" in e.get("fx", []):
            shake_t = t - e["start"]
        if e.get("bump_t") is not None and 0 <= t - e["start"] - e["bump_t"] < 0.5:
            shake_t = t - e["start"] - e["bump_t"]
        if "gavel_end" in e.get("fx", []) and 0 <= t - e["start"] - 0.15 < 0.4:
            shake_t = t - e["start"] - 0.15
        if "gavel" in e.get("fx", []):
            for bt in (0.02, 0.42):
                if 0 <= t - e["start"] - bt < 0.4:
                    shake_t = t - e["start"] - bt
        if shake_t is not None and 0 <= shake_t < 0.5:
            amp = 26 * (1 - shake_t / 0.5) * cw / 1080
            sx = amp * math.sin(shake_t * 90)
            sy = amp * math.cos(shake_t * 70)
        x0 = min(max(0, cx - cw / 2 + sx), WW - cw)
        y0 = min(max(0, cy - ch / 2 + sy), WH - ch)
        return int(x0), int(y0), int(cw), int(ch)

    def char_state(self, name, e, t, frame):
        tr = t - e["start"]
        expr = e.get("expr", {}).get(name, "")
        if e.get("expr2") and name in e["expr2"] and tr > e["dur"] * 0.45:
            expr = e["expr2"][name]
        pose = e.get("pose", {}).get(name, "")
        extra = e.get("extra", {}).get(name, "")
        mouth = 0
        if name in e.get("chew", []):
            mouth = int(t * 5) % 2
        if e.get("who") == name and "mouth" in e:
            i = int(tr * FPS)
            m = e["mouth"]
            v = m[i] if 0 <= i < len(m) else 0
            mouth = 0 if v < 0.22 else (1 if v < 0.65 else 2)
        # Blick: zum Sprecher, sonst geradeaus
        look = (0.0, 0.1)
        if e.get("who") in HEADS and e["who"] != name:
            sx_, sy_ = HEADS[e["who"]]
            mx, my = HEADS[name]
            dx, dy = sx_ - mx, sy_ - my
            n = math.hypot(dx, dy) + 1e-6
            look = (round(dx / n, 1), round(dy / n * 0.8, 1))
        if name in e.get("look", {}):
            look = tuple(e["look"][name])
        off = {"richard": 0.0, "klaus": 1.3, "horst": 2.1, "dennis": 0.7, "sabine": 1.9}[name]
        blink = ((t + off) % 3.6) < 0.11 and expr not in ("shock",)
        phase = 0
        if expr == "twitch":
            phase = int(t * 6) % 2
        elif (expr or chars.DEFAULT_EXPR[name]) == "bored":
            phase = 1 if ((t + off) % 3.0) < 0.6 else 0
        return chars.sprite(name, expr, mouth, blink, look, pose, extra, phase)

    def render(self, t, frame):
        e = self.event_at(t)
        tr = t - e["start"]
        t_real = t
        if e.get("freeze") and self.freeze_t is not None:
            t = self.freeze_t
        if e.get("freeze") is None and e["id"] == "23":
            pass
        x0, y0, cw, ch = self.camera(e, t)
        base = self.bg.crop((x0, y0, x0 + cw, y0 + ch))

        def put(sp, wx, wy):
            if wx + sp.width < x0 or wx > x0 + cw or wy + sp.height < y0 or wy > y0 + ch:
                return
            base.paste(sp, (wx - x0, wy - y0), sp)

        hide = set(e.get("hide", []))
        horst_pos = HORST_FINAL if e.get("horst_final") else tuple(e.get("horst_at", HEADS["horst"]))
        bob = lambda nm: int(4 * math.sin(t * 2.2 + hash(nm) % 7))
        # Richter (hinter dem Tisch)
        hx, hy = HEADS["richard"]
        if "richard" not in hide:
            put(self.char_state("richard", e, t, frame), hx - HX, hy - HY + bob("r"))
        if e.get("horst_judge"):   # Horst sitzt jetzt auf dem Richterstuhl
            put(self.char_state("horst", e, t, frame), hx - HX, hy - HY + 20 + bob("h"))
        if "horst" not in hide and e.get("horst_final"):
            put(self.char_state("horst", e, t, frame), horst_pos[0] - HX, horst_pos[1] - HY)
        put(self.bench, 0, self.bench_y)
        gavel_up = "gavel" in e.get("fx", []) and not (0.0 <= tr < 0.18 or 0.4 <= tr < 0.6)
        if "gavel" in e.get("fx", []) and tr > 1.0:
            gavel_up = False
        if "gavel_end" in e.get("fx", []):
            gavel_up = tr < 0.15
        sparkle = "sparkle_doener" in e.get("fx", []) and int(t * 6) % 2 == 0
        pl, (px, py) = props_layer(e.get("doener", getattr(TL, "DOENER", "full")), gavel_up, sparkle)
        put(pl, px, py)
        front = "horst_at" in e
        if e.get("horst_judge"):
            hide = hide | {"horst"}
        if "horst" not in hide and not e.get("horst_final") and not front:
            hs_ = self.char_state("horst", e, t, frame)
            top_ = horst_pos[1] - HY + bob("h")
            cut_ = 2545 - top_            # unterhalb des Geländers nichts mehr zeigen (Beine verdeckt)
            if 0 < cut_ < hs_.height:
                hs_ = hs_.crop((0, 0, hs_.width, cut_))
            put(hs_, horst_pos[0] - HX, top_)
        put(self.rail, 0, self.rail_y)
        if "horst" not in hide and front:
            base_y = horst_pos[1] - HY + chars.SH - 14
            lg = horst_legs(base_y)
            put(lg, horst_pos[0] - lg.width // 2, base_y)
            put(self.char_state("horst", e, t, frame), horst_pos[0] - HX, horst_pos[1] - HY + bob("h"))
        lift = 0
        if "launch" in e:
            lt = max(0.0, t_real - e["start"] - e["launch"])
            lift = int(2600 * lt * lt + 260 * lt)
        for nm in ("dennis", "sabine", "klaus"):
            if nm in hide:
                continue
            hx, hy = HEADS[nm]
            if nm == "dennis" and lift:
                rocket_flame(base, self.dennis_legs_off[0] + self.dennis_legs.width // 2 - x0,
                             self.dennis_legs_off[1] + self.dennis_legs.height - lift - y0, t_real)
                put(self.dennis_legs, self.dennis_legs_off[0], self.dennis_legs_off[1] - lift)
            put(self.char_state(nm, e, t, frame), hx - HX, hy - HY + bob(nm) - (lift if nm == "dennis" else 0))
        put(self.legs_nod if lift else self.legs, 0, self.legs_y)
        put(self.tables, 0, self.tables_y)
        if ROBOT_POS and not e.get("drive"):
            lg = bool(e.get("laugh"))
            rl, (rw, rh) = robot_layer(e["_kiss"], int(t * 2) % 2 == 0, True, lg, int(t_real * 8) % 4 if lg else 0)
            hop = -int(abs(math.sin(t_real * 14)) * 22) if lg and not e.get("freeze") else 0
            put(rl, ROBOT_POS[0] - rw // 2, ROBOT_POS[1] - rh + hop)
        if e.get("drive"):   # Roboter fährt über die Tische (x0 -> x1)
            x0_, x1_, yb, d0, d1 = e["drive"]
            p_ = ease_io((tr - d0) / max(0.01, d1 - d0)) if d1 > d0 else 1.0
            lg = bool(e.get("laugh"))
            rl, (rw, rh) = robot_layer(e["_kiss"], int(t_real * 4) % 2 == 0, True, lg, int(t_real * 8) % 4 if lg else 0)
            wob = int(4 * math.sin(t_real * 40)) if 0 < p_ < 1 else 0
            if lg and not e.get("freeze"):
                wob = -int(abs(math.sin(t_real * 14)) * 22)
            put(rl, int(x0_ + (x1_ - x0_) * p_) - rw // 2, yb - rh + wob)

        img = base.resize((W, H), Image.BILINEAR, reducing_gap=2.0 if cw > 1400 else None)

        t = t_real
        if e.get("freeze"):
            img = ImageEnhance.Color(img).enhance(0.55)
            if e.get("dim"):
                img = Image.blend(img.filter(ImageFilter.GaussianBlur(10)), Image.new("RGB", img.size, (10, 8, 16)), 0.45)
            elif tr < 0.3:
                img = Image.blend(img, Image.new("RGB", img.size, (255, 255, 255)), 0.8 * (1 - tr / 0.3))
        if e.get("door"):
            img = door_scene().copy()
        if e.get("ad"):
            img = Image.blend(img, Image.new("RGB", img.size, (10, 8, 16)), 0.55)
            ad_card(img, tr)
        if "phone_ad" in e:
            img = Image.blend(img, Image.new("RGB", img.size, (10, 8, 16)), 0.6)
            phone_ad(img, tr + e.get("phone_t0", 0.0), e["phone_ad"])
        if e.get("fifa"):
            img = Image.blend(img, Image.new("RGB", img.size, (10, 8, 16)), 0.6)
            fifa_card(img, tr)
        if e.get("hearts"):
            hearts(img, tr)
        # --- Effekte & Text
        fx = e.get("fx", [])
        if "lines" in fx and tr < 1.6:
            img.paste(speed_lines(int(t * 10) % 3), (0, 0), speed_lines(int(t * 10) % 3))
        if "gavel_end" in fx:
            bam(img, tr - 0.15)
        if "gavel" in fx:
            bxy = tuple(e.get("bam_xy", (790, 640)))
            bam(img, tr - 0.02, "BÄM!", *bxy)
            bam(img, tr - 0.42, "BÄM!!", *bxy)
        if "bang" in fx:
            bam(img, tr - 0.05, "WUMMS!")
        d = ImageDraw.Draw(img)
        draw_logo(img)
        if e["id"] == "p3" and getattr(TL, "BUILD", "doener") == "doener":
            big_text(img, [("*zirp* … *zirp*", (255, 255, 255))], 560, tr, 54, 0)
        if e.get("hook"):
            big_text(img, getattr(TL, "HOOK", [("SCHEIDUNG", (255, 255, 255)), ("WEGEN DÖNER?!", (255, 220, 40))]),
                     getattr(TL, "HOOK_Y", 400), tr + 1.0, getattr(TL, "HOOK_SIZE", 74))
        for (t_in, lines, y, size) in e.get("big", []):
            big_text(img, [(l[0], tuple(l[1])) for l in lines], y, tr - t_in, size, 0)
        if e.get("final"):
            em = emoji("⚖️", 120)
            s_ = ease_back(tr / 0.35)
            if s_ > 0.05:
                img.paste(em, (CX - em.width // 2, 470), em)
            big_text(img, [("URTEIL MAL –", (255, 255, 255)), ("WER HAT RECHT?!", (255, 220, 40))], 760, tr, 80, -2)
            if tr > 0.5:
                big_text(img, [("Schreibt eure Meinung", (255, 255, 255)), ("in die Kommentare!", (255, 255, 255))],
                         1040, tr - 0.5, 50, 0)
            if tr > 0.9:
                fsm = font(F_UNB, 36)
                d.rounded_rectangle([CX - 380, 1250, CX + 380, 1330], radius=40, fill=(210, 30, 50), outline=(15, 12, 20), width=6)
                d.text((CX, 1290), "FOLGT UNS FÜR NEUE FÄLLE!", font=fsm, fill=(255, 255, 255), anchor="mm")
            d.text((CX, 1400), "Satire · Recht echt · keine Rechtsberatung", font=font(F_INTER_B, 30), fill=(255, 255, 255),
                   stroke_width=4, stroke_fill=(15, 12, 20), anchor="mm")
        if e.get("law"):
            shown = [(i, c) for i, c in enumerate(LAW_CARDS) if tr >= c[0] * e["dur"]]
            for slot, (i, c) in enumerate(shown[-3:]):
                law_card(img, 350 + slot * 168, tr - c[0] * e["dur"], c[1], c[2])
            fsm = font(F_INTER_B, 30)
            d.text((CX, 1480), "Satire · Recht echt · keine Rechtsberatung", font=fsm, fill=(255, 255, 255),
                   stroke_width=4, stroke_fill=(15, 12, 20), anchor="mm")
        if e.get("end") and not getattr(TL, "END_BIG", None):
            big_text(img, [("TEAM DENNIS", (120, 200, 255)), ("oder", (255, 255, 255)), ("TEAM SABINE?", (255, 140, 200))],
                     1040, tr, 74, -2)
            if tr > 0.6:
                fsm = font(F_UNB, 36)
                d.rounded_rectangle([CX - 380, 1400, CX + 380, 1480], radius=40, fill=(210, 30, 50), outline=(15, 12, 20), width=6)
                d.text((CX, 1440), "FOLGT UNS FÜR NEUE FÄLLE!", font=fsm, fill=(255, 255, 255), anchor="mm")
        if e.get("end") and getattr(TL, "END_BIG", None):
            big_text(img, TL.END_BIG, getattr(TL, "END_Y", 700), tr, getattr(TL, "END_SIZE", 66), -2)
            if tr > e["dur"] and getattr(TL, "END_FOLLOW", False):
                d.rounded_rectangle([CX - 380, 1430, CX + 380, 1510], radius=40, fill=(210, 30, 50), outline=(15, 12, 20), width=6)
                d.text((CX, 1470), "FOLGT UNS FÜR NEUE FÄLLE!", font=font(F_UNB, 36), fill=(255, 255, 255), anchor="mm")
        if e["id"] == "p4" and getattr(TL, "BUILD", "doener") == "doener":
            big_text(img, [("FEIERABEND.", (255, 255, 255))], 1060, tr - 0.3, 84, 0)
        if e["id"] == "p5" and getattr(TL, "BUILD", "doener") == "doener":
            big_text(img, [("AUCH RICHTER", (255, 255, 255)), ("HABEN HUNGER.", (255, 220, 40))], 1060, tr, 76, 0)
        if "text" in e and tr <= e["dur"] - (e.get("post", 0)):
            y_sub = 1330 if (e.get("law") or e.get("end") or (e.get("hook") and e.get("cam_dy"))) else 1230
            y_sub = e.get("sub_y", y_sub)
            draw_subtitle(img, e, tr, y_sub)
        return img


def main():
    sc = Scene()
    args = sys.argv[1:]
    if args and args[0] == "preview":
        out = B / "stills"
        out.mkdir(exist_ok=True)
        for a in args[1:]:
            t = float(a)
            sc.render(t, int(t * FPS)).save(out / f"t{t:05.1f}.png")
            print("ok", t)
        return
    n = int(sc.total * FPS)
    if args and args[0] == "part":
        k, parts = int(args[1]), int(args[2])
        a, b = n * k // parts, n * (k + 1) // parts
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
               str(B / f"part{k}.mp4")]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(a, b):
            p.stdin.write(sc.render(i / FPS, i).convert("RGB").tobytes())
            if (i - a) % 150 == 0:
                print(f"[{k}] {i - a}/{b - a}", flush=True)
        p.stdin.close()
        p.wait()
        return
    if args and args[0] == "mux":
        parts = int(args[1])
        lst = B / "parts.txt"
        lst.write_text("".join(f"file '{B / f'part{k}.mp4'}'\n" for k in range(parts)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(B / "mix.wav"),
                        "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                        str(OUT_FILE)], check=True)
        print("fertig:", OUT_FILE)
        return
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", str(B / "mix.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(OUT_FILE)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        img = sc.render(i / FPS, i)
        p.stdin.write(img.convert("RGB").tobytes())
        if i % 150 == 0:
            print(f"{i}/{n}", flush=True)
    p.stdin.close()
    p.wait()
    print("fertig:", OUT_FILE)


if __name__ == "__main__":
    main()
