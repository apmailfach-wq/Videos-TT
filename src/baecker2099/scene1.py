"""Szene 1 (0:00-0:05) von "Der Bäcker im Jahr 2099" als Code-Animation.

Look: 2D-Cartoon, dicke schwarze Outlines (OUT px), kräftige Flächenfarben,
Neon-Glow nur als weicher Lichtschein HINTER den Formen.

Ablauf (Sekunden):
  0.00-2.30  Cyberpunk-Stadt, Kamera driftet langsam, fliegende Autos, Hook-Text
  2.30-2.80  Whip-Pan (Bewegungsunschärfe) nach rechts unten zur Bäckerei
  2.80-3.25  Totale: winzige Bäckerei zwischen Wolkenkratzern
  3.25-4.30  Punch-Zoom auf die winzige, altmodische Bäckerei, Sci-Fi-Summen bricht ab
  4.30-5.00  Tür schwingt auf, "BIMM-BAMM", riesiger Schatten mit rotem Visier schiebt sich ins Bild

Aufruf:
  python3 scene1.py                 -> ../../build/baecker2099/szene1.mp4
  python3 scene1.py preview 0.5 2.5 3.5 4.8   -> Standbilder in build/baecker2099/stills/
"""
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
BUILD = ROOT / "build" / "baecker2099"
FONTS = ROOT / "fonts"
W, H, FPS = 1080, 1920, 30
DUR = 5.0
NFRAMES = int(DUR * FPS)
SR = 48000

F_BLACK = str(FONTS / "Unbounded_900Black.ttf")
F_BOLD = str(FONTS / "Unbounded_700Bold.ttf")
F_HAND = str(FONTS / "Caveat_700Bold.ttf")

# ---- Stil-Konstanten: in ALLEN Szenen identisch halten -----------------------
OUT = 10                      # Outline-Stärke in Weltpixeln
INK = (17, 14, 28)            # Outline-Farbe (fast schwarz, leicht violett)
SKY_TOP = (28, 10, 62)
SKY_BOT = (120, 30, 120)
NEON_C = (0, 235, 255)
NEON_M = (255, 40, 200)
NEON_Y = (255, 225, 40)
NEON_G = (60, 255, 140)
BLD = [(48, 36, 92), (62, 44, 112), (40, 52, 104), (74, 40, 100)]
WARM = (255, 196, 92)
BAKE_WALL = (246, 222, 170)
AWN_R = (226, 54, 60)
CYB_RED = (255, 30, 40)

# ---- Welt --------------------------------------------------------------------
WW, WH = 2800, 2800
STREET_Y = 2450               # Oberkante Gehweg
BAK_X0, BAK_X1 = 1860, 2240   # winzige Bäckerei
BAK_Y0 = 2010
DOOR = (2105, 2200, 2190, STREET_Y)   # x0, y0, x1, y1


def clamp01(x):
    return min(max(x, 0.0), 1.0)


def lerp(a, b, t):
    return a + (b - a) * t


def ease_io(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def ease_in(x):
    x = clamp01(x)
    return x ** 3


def ease_back(x, s=1.7):
    x = clamp01(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


@lru_cache(maxsize=None)
def font(path, size):
    return ImageFont.truetype(path, size)


def rbox(d, box, fill, r=0, w=OUT):
    if r:
        d.rounded_rectangle(box, r, fill=fill, outline=INK, width=w)
    else:
        d.rectangle(box, fill=fill, outline=INK, width=w)


# ---- Welt einmalig vorrendern -----------------------------------------------
def build_far():
    """Ferne Skyline (Parallax-Ebene, ohne Outlines, entsättigt)."""
    img = Image.new("RGB", (WW, WH))
    sky = np.linspace(0, 1, WH)[:, None]
    arr = (np.array(SKY_TOP) * (1 - sky) + np.array(SKY_BOT) * sky)
    img = Image.fromarray(np.repeat(arr[:, None, :], WW, axis=1).astype(np.uint8)[:, :, :3])
    d = ImageDraw.Draw(img)
    # Riesiger Mond/Hologramm-Planet
    d.ellipse((300, 160, 760, 620), fill=(255, 120, 210))
    d.ellipse((360, 200, 740, 580), fill=(255, 160, 225))
    rnd = random.Random(3)
    x = -50
    while x < WW:
        w = rnd.randint(140, 260)
        top = rnd.randint(500, 1300)
        d.rectangle((x, top, x + w, WH), fill=(70, 40, 120))
        for wy in range(top + 30, WH, 70):
            for wx in range(x + 20, x + w - 20, 50):
                if rnd.random() < 0.25:
                    d.rectangle((wx, wy, wx + 16, wy + 26), fill=(150, 90, 200))
        x += w + rnd.randint(10, 60)
    return img


def neon_sign(layer, glow, box, text, col, size, rot=False):
    d = ImageDraw.Draw(layer)
    g = ImageDraw.Draw(glow)
    x0, y0, x1, y1 = box
    g.rounded_rectangle((x0 - 30, y0 - 30, x1 + 30, y1 + 30), 30, fill=col + (150,))
    rbox(d, box, (20, 12, 40), r=18)
    f = font(F_BLACK, size)
    if rot:  # senkrecht gestapelte Buchstaben
        cy = y0 + 30
        for ch in text:
            bb = d.textbbox((0, 0), ch, font=f)
            d.text(((x0 + x1) / 2 - (bb[2] + bb[0]) / 2, cy), ch, font=f, fill=col,
                   stroke_width=3, stroke_fill=(255, 255, 255))
            cy += size + 14
    else:
        bb = d.textbbox((0, 0), text, font=f)
        d.text(((x0 + x1) / 2 - (bb[2] + bb[0]) / 2, (y0 + y1) / 2 - (bb[3] + bb[1]) / 2), text,
               font=f, fill=col, stroke_width=3, stroke_fill=(255, 255, 255))


def build_main():
    layer = Image.new("RGBA", (WW, WH), (0, 0, 0, 0))
    glow = Image.new("RGBA", (WW, WH), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rnd = random.Random(11)
    # Wolkenkratzer: (x0, x1, top)
    towers = [(-40, 330, 620), (360, 700, 260), (730, 1000, 820), (1030, 1450, 380),
              (1480, 1860, 140), (2240, 2620, 300), (2650, 2900, 700)]
    win_cols = [NEON_C, NEON_Y, NEON_M, (255, 255, 255)]
    for i, (x0, x1, top) in enumerate(towers):
        col = BLD[i % len(BLD)]
        rbox(d, (x0, top, x1, STREET_Y + 20), col)
        # Dachaufbau / Antenne
        cx = (x0 + x1) // 2
        rbox(d, (cx - 60, top - 90, cx + 60, top), col)
        d.line((cx, top - 90, cx, top - 260), fill=INK, width=OUT)
        d.ellipse((cx - 18, top - 290, cx + 18, top - 254), fill=CYB_RED, outline=INK, width=6)
        # Fenster
        for wy in range(top + 60, STREET_Y - 80, 95):
            for wx in range(x0 + 40, x1 - 60, 78):
                if rnd.random() < 0.55:
                    c = rnd.choice(win_cols)
                    d.rectangle((wx, wy, wx + 38, wy + 52), fill=c, outline=INK, width=5)
                else:
                    d.rectangle((wx, wy, wx + 38, wy + 52), fill=(30, 22, 54), outline=INK, width=5)
    # Neon-Schilder
    neon_sign(layer, glow, (390, 700, 520, 1300), "RAMEN", NEON_M, 90, rot=True)
    neon_sign(layer, glow, (1080, 560, 1400, 720), "2099", NEON_C, 100)
    neon_sign(layer, glow, (1520, 900, 1820, 1040), "CYBER", NEON_Y, 66)
    neon_sign(layer, glow, (2290, 620, 2580, 760), "NEXUS", NEON_G, 66)
    neon_sign(layer, glow, (760, 1300, 970, 1440), "BAR", NEON_C, 74)
    # Hologramm-Werbetafel
    g = ImageDraw.Draw(glow)
    g.rectangle((1080, 1500, 1420, 1900), fill=NEON_C + (90,))
    rbox(d, (1080, 1500, 1420, 1900), (0, 120, 160))
    d.ellipse((1170, 1560, 1330, 1720), fill=NEON_M, outline=INK, width=OUT)
    d.text((1250, 1810), "BUY NOW", font=font(F_BLACK, 50), fill=(255, 255, 255), anchor="mm",
           stroke_width=4, stroke_fill=INK)

    # Straße + Gehweg
    rbox(d, (-20, STREET_Y, WW + 20, STREET_Y + 70), (90, 80, 120))
    rbox(d, (-20, STREET_Y + 70, WW + 20, WH + 20), (36, 30, 54))
    for x in range(-20, WW, 260):
        d.rectangle((x, STREET_Y + 220, x + 140, STREET_Y + 240), fill=NEON_Y)

    # --- Die Bäckerei: klein, warm, unverändert seit 1987 --------------------
    x0, x1, y0 = BAK_X0, BAK_X1, BAK_Y0
    g.rectangle((x0 - 60, y0 - 60, x1 + 60, STREET_Y + 60), fill=WARM + (110,))
    # Satteldach
    d.polygon([(x0 - 30, y0 + 10), ((x0 + x1) // 2, y0 - 150), (x1 + 30, y0 + 10)],
              fill=(170, 70, 50), outline=INK, width=OUT)
    # Schornstein
    rbox(d, (x1 - 110, y0 - 160, x1 - 60, y0 - 50), (150, 60, 45))
    rbox(d, (x0, y0, x1, STREET_Y), BAKE_WALL)
    # Fachwerk-Balken
    for bx in (x0 + 8, x1 - 22):
        d.rectangle((bx, y0, bx + 14, STREET_Y), fill=(140, 90, 50))
    # Schild "BÄCKEREI"
    rbox(d, (x0 + 30, y0 + 25, x1 - 30, y0 + 100), (255, 248, 230), r=12)
    d.text(((x0 + x1) // 2, y0 + 64), "Bäckerei", font=font(F_HAND, 72), fill=(150, 60, 40), anchor="mm")
    d.text(((x0 + x1) // 2, y0 + 118), "seit 1987", font=font(F_HAND, 34), fill=(120, 80, 50), anchor="mm")
    # Markise rot/weiß gestreift
    ay0, ay1 = y0 + 140, y0 + 205
    stripe = (x1 - x0 + 40) / 8
    for k in range(8):
        sx = x0 - 20 + k * stripe
        d.polygon([(sx, ay0), (sx + stripe, ay0), (sx + stripe, ay1), (sx, ay1)],
                  fill=AWN_R if k % 2 == 0 else (255, 255, 255))
    for k in range(8):  # Wellenkante
        sx = x0 - 20 + k * stripe
        d.chord((sx, ay1 - 22, sx + stripe, ay1 + 22), 0, 180,
                fill=AWN_R if k % 2 == 0 else (255, 255, 255), outline=INK, width=6)
    d.rectangle((x0 - 20, ay0, x1 + 20, ay1), outline=INK, width=OUT)
    # Schaufenster mit Gardinen + Brezel
    wx0, wy0, wx1, wy1 = x0 + 28, y0 + 235, DOOR[0] - 22, STREET_Y - 60
    rbox(d, (wx0, wy0, wx1, wy1), WARM)
    # Croissant + Brezel in der Auslage
    d.chord((wx0 + 18, wy1 - 70, wx0 + 98, wy1 - 10), 180, 360, fill=(222, 150, 60), outline=INK, width=6)
    d.ellipse((wx1 - 80, wy1 - 72, wx1 - 22, wy1 - 18), fill=(180, 100, 40), outline=INK, width=6)
    d.ellipse((wx1 - 64, wy1 - 58, wx1 - 38, wy1 - 32), fill=WARM, outline=INK, width=4)
    # Spitzengardine oben (Bögen)
    gw = (wx1 - wx0) / 5
    d.rectangle((wx0 + 5, wy0 + 5, wx1 - 5, wy0 + 40), fill=(255, 255, 255))
    for k in range(5):
        d.chord((wx0 + k * gw, wy0 + 16, wx0 + (k + 1) * gw, wy0 + 66), 0, 180,
                fill=(255, 255, 255), outline=INK, width=4)
    # seitliche Gardinen
    d.polygon([(wx0 + 6, wy0 + 40), (wx0 + 46, wy0 + 40), (wx0 + 14, wy1 - 6), (wx0 + 6, wy1 - 6)],
              fill=(255, 235, 240), outline=INK)
    d.polygon([(wx1 - 6, wy0 + 40), (wx1 - 46, wy0 + 40), (wx1 - 14, wy1 - 6), (wx1 - 6, wy1 - 6)],
              fill=(255, 235, 240), outline=INK)
    d.line((wx0 + 3, (wy0 + wy1) // 2, wx1 - 3, (wy0 + wy1) // 2), fill=INK, width=6)
    d.rectangle((wx0, wy0, wx1, wy1), outline=INK, width=OUT)
    # Fensterbank mit Blumentopf
    rbox(d, (wx0 - 12, wy1, wx1 + 12, wy1 + 22), (200, 200, 200))
    rbox(d, (wx0 + 10, wy1 + 22, wx0 + 60, wy1 + 56), (200, 90, 50), w=6)
    # Brezel-Zunftzeichen am Ausleger
    bx = x1 + 6
    d.line((bx, y0 + 250, bx + 80, y0 + 250), fill=INK, width=8)
    for ex in (bx + 40,):
        d.ellipse((ex - 34, y0 + 262, ex + 34, y0 + 322), outline=INK, width=14)
        d.ellipse((ex - 34, y0 + 262, ex + 34, y0 + 322), outline=(222, 150, 60), width=7)
    # Türrahmen (die Tür selbst wird pro Frame gezeichnet)
    tx0, ty0, tx1, ty1 = DOOR
    rbox(d, (tx0 - 10, ty0 - 10, tx1 + 10, ty1 + 2), (110, 60, 40))
    # Fußmatte
    rbox(d, (tx0 - 18, ty1, tx1 + 18, ty1 + 20), (150, 110, 60), w=6)

    glow = glow.filter(ImageFilter.GaussianBlur(40))
    merged = Image.new("RGBA", (WW, WH), (0, 0, 0, 0))
    merged.alpha_composite(glow)
    merged.alpha_composite(layer)
    return merged


def car_sprite(body, flip):
    s = Image.new("RGBA", (300, 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    d.ellipse((10, 85, 70, 125), fill=NEON_C)          # Düsenglühen
    d.ellipse((230, 85, 290, 125), fill=NEON_C)
    d.rounded_rectangle((20, 50, 280, 110), 30, fill=body, outline=INK, width=OUT)
    d.rounded_rectangle((80, 14, 220, 70), 24, fill=(170, 240, 255), outline=INK, width=OUT)
    d.line((150, 16, 150, 68), fill=INK, width=6)
    d.ellipse((250, 66, 274, 90), fill=NEON_Y, outline=INK, width=4)
    return s.transpose(Image.FLIP_LEFT_RIGHT) if flip else s


# (Startzeit-Offset, y, Geschwindigkeit px/s, Farbe, Startx)
CARS = [(0, 520, 700, (255, 70, 120), -300), (0, 880, -900, (90, 200, 255), 2300),
        (0, 1180, 520, (255, 200, 40), 200), (0, 360, -600, (140, 255, 120), 1900),
        (0, 1600, 1100, (220, 90, 255), -800), (0, 1950, -400, (255, 140, 60), 2700)]

FAR = MAIN = SPRITES = None


def init():
    global FAR, MAIN, SPRITES
    FAR = build_far()
    MAIN = build_main()
    SPRITES = [car_sprite(c[3], c[2] < 0) for c in CARS]


# ---- Kamera -----------------------------------------------------------------
def camera(t):
    """Weltmittelpunkt (cx, cy) und Zoom s."""
    if t < 2.3:  # langsamer Drift durch die Stadt
        k = ease_io(t / 2.3)
        return lerp(820, 1000, k), lerp(1050, 1150, k), lerp(1.0, 1.06, k)
    if t < 2.8:  # Whip-Pan
        k = ease_io((t - 2.3) / 0.5)
        return lerp(1000, 2050, k), lerp(1150, 2120, k), 1.06
    # 0.45 s Totale (winzige Bäckerei zwischen Riesen), dann Punch-Zoom mit Überschwinger
    k = ease_back((t - 3.25) / 0.75, 1.2)
    s = lerp(1.06, 1.9, k)
    k2 = ease_io((t - 3.25) / 0.9)
    return 2050, lerp(2120, 2245, k2), s


def view_box(cx, cy, s):
    vw, vh = W / s, H / s
    x0 = min(max(cx - vw / 2, 0), WW - vw)
    y0 = min(max(cy - vh / 2, 0), WH - vh)
    return x0, y0, vw, vh


def draw_dynamic(img, t, x0, y0):
    """Autos, Neon-Flackern, Tür + Glocke in Weltkoordinaten -> Ausschnitt."""
    d = ImageDraw.Draw(img)
    for spr, (_, y, v, _, sx) in zip(SPRITES, CARS):
        x = sx + v * t
        bob = 10 * math.sin(t * 3 + y)
        img.alpha_composite(spr, (int(x - x0), int(y + bob - y0)))
    # "CYBER"-Schild flackert
    if int(t * 30) % 11 in (3, 4):
        d.rectangle((1530 - x0, 910 - y0, 1810 - x0, 1030 - y0), fill=(20, 12, 40))
    # Tür: geschlossen bis 4.3 s, dann schwingt sie nach innen auf
    tx0, ty0, tx1, ty1 = DOOR
    open_k = ease_out((t - 4.3) / 0.25)
    ww = (tx1 - tx0) * (1 - 0.78 * open_k)
    d.rectangle((tx0 - x0, ty0 - y0, tx1 - x0, ty1 - y0), fill=(255, 220, 140))  # Licht dahinter
    rbox(d, (tx0 - x0, ty0 - y0, tx0 + ww - x0, ty1 - y0), (150, 85, 50))
    if ww > 40:
        rbox(d, (tx0 + 12 - x0, ty0 + 20 - y0, tx0 + ww - 12 - x0, ty0 + 110 - y0), WARM, w=6)
        d.ellipse((tx0 + ww - 26 - x0, ty0 + 140 - y0, tx0 + ww - 12 - x0, ty0 + 154 - y0),
                  fill=NEON_Y, outline=INK, width=4)
    # Türglocke schwingt nach dem Öffnen
    swing = 0.0
    if t > 4.3:
        swing = 0.7 * math.sin((t - 4.3) * 22) * math.exp(-(t - 4.3) * 3)
    bxp, byp = tx1 + 4 - x0, ty0 - 14 - y0
    ex, ey = bxp + 36 * math.sin(swing), byp + 36 * math.cos(swing)
    d.line((bxp, byp, ex, ey), fill=INK, width=5)
    d.pieslice((ex - 20, ey - 14, ex + 20, ey + 26), 180, 360, fill=NEON_Y, outline=INK, width=5)
    d.rectangle((ex - 20, ey + 4, ex + 20, ey + 8), fill=INK)


def text_center(d, y, txt, size, fill, stroke=12, f=F_BLACK):
    fnt = font(f, size)
    d.text((W / 2, y), txt, font=fnt, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=INK)


def draw_overlay(img, t):
    d = ImageDraw.Draw(img)
    # Hook-Text 1: "JAHR 2099" (poppt bei 0.15 s)
    if t < 2.45:
        k = ease_back((t - 0.15) / 0.3)
        if k > 0:
            size = int(118 * k)
            if size > 4:
                text_center(d, 330, "JAHR 2099", size, NEON_C, stroke=max(2, int(14 * k)))
        k2 = ease_back((t - 0.9) / 0.3)
        if k2 > 0 and int(66 * k2) > 4:
            text_center(d, 480, "alles ist futuristisch…", int(66 * k2), (255, 255, 255),
                        stroke=max(2, int(10 * k2)))
    # Hook-Text 2: "…außer EINE Sache." während des Zooms
    if 2.95 < t < 4.35:
        k = ease_back((t - 2.95) / 0.3)
        if int(76 * k) > 4:
            text_center(d, 300, "…außer EINE Sache.", int(76 * k), NEON_Y, stroke=max(2, int(11 * k)))
    # BIMM-BAMM Comic-Lautmalerei
    if t > 4.33:
        for txt, tt, x, y, rot, col in (("BIMM!", 4.33, 330, 760, 12, NEON_Y),
                                        ("BAMM!", 4.55, 760, 900, -10, (255, 255, 255))):
            k = ease_back((t - tt) / 0.18, 2.2)
            if k <= 0:
                continue
            fnt = font(F_BLACK, 120)
            tile = Image.new("RGBA", (620, 260), (0, 0, 0, 0))
            ImageDraw.Draw(tile).text((310, 130), txt, font=fnt, fill=col, anchor="mm",
                                      stroke_width=14, stroke_fill=INK)
            tile = tile.rotate(rot, resample=Image.BICUBIC, expand=True)
            sz = (max(1, int(tile.width * k)), max(1, int(tile.height * k)))
            tile = tile.resize(sz, Image.BICUBIC)
            img.alpha_composite(tile, (int(x - sz[0] / 2), int(y - sz[1] / 2)))
    # Cliffhanger: riesiger Cyborg-Schatten schiebt sich von unten ins Bild
    if t > 4.5:
        k = ease_out((t - 4.5) / 0.45)
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        top = lerp(H + 50, 1120, k)
        sd.rounded_rectangle((W / 2 - 300, top, W / 2 + 300, top + 760), 200, fill=(8, 4, 16, 235))
        sd.rounded_rectangle((W / 2 - 560, top + 420, W / 2 + 560, top + 1400), 220, fill=(8, 4, 16, 235))
        vis = (W / 2 - 210, top + 210, W / 2 + 210, top + 290)
        sh.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 0)))
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).rounded_rectangle(vis, 40, fill=CYB_RED + (230,))
        glow = glow.filter(ImageFilter.GaussianBlur(30))
        sh.alpha_composite(glow)
        sd.rounded_rectangle(vis, 40, fill=CYB_RED)
        img.alpha_composite(sh)


def render_frame(i):
    t = i / FPS
    cx, cy, s = camera(t)
    x0, y0, vw, vh = view_box(cx, cy, s)
    # Whip-Pan: mehrere Subframes mitteln = Bewegungsunschärfe
    sub = 14 if 2.3 <= t < 2.8 else 1
    acc = None
    for j in range(sub):
        tj = t + (j / sub - 0.5) / FPS if sub > 1 else t
        cx, cy, s = camera(tj)
        x0, y0, vw, vh = view_box(cx, cy, s)
        px, py = x0 * 0.55, y0 * 0.55 + 300  # Parallax der fernen Skyline
        crop_box = tuple(int(round(v)) for v in (x0, y0, x0 + vw, y0 + vh))
        frame = FAR.crop((int(px), int(py), int(px + vw), int(py + vh))).convert("RGBA")
        frame.alpha_composite(MAIN.crop(crop_box))
        draw_dynamic(frame, tj, crop_box[0], crop_box[1])
        frame = frame.resize((W, H), Image.BILINEAR if sub > 1 else Image.LANCZOS)
        a = np.asarray(frame, dtype=np.float32)
        acc = a if acc is None else acc + a
    img = Image.fromarray((acc / sub).astype(np.uint8), "RGBA")
    # warmer Farbstich, sobald wir bei der Bäckerei sind
    if t > 2.8:
        k = 0.12 * ease_io((t - 2.8) / 0.8)
        img = Image.blend(img, Image.new("RGBA", (W, H), WARM + (255,)), k)
    draw_overlay(img, t)
    return img.convert("RGB").tobytes()


# ---- Sound (komplett synthetisch, keine Lizenzfragen) -----------------------
def make_sfx(path):
    n = int(DUR * SR)
    tt = np.arange(n) / SR
    out = np.zeros(n)
    rng = np.random.default_rng(7)

    def env(a, b, attack=0.02, release=0.1):
        e = np.clip((tt - a) / attack, 0, 1) * np.clip((b - tt) / release, 0, 1)
        return e

    def lowpass(x, alpha):
        y = np.empty_like(x)
        acc = 0.0
        for k in range(len(x)):
            acc += alpha * (x[k] - acc)
            y[k] = acc
        return y

    # 1) Sci-Fi-Summen 0-2.8 s: verstimmte Sägezähne + Tremolo, bricht bei 2.8 s hart ab
    hum = np.zeros(n)
    for f, a in ((55, 0.35), (55.7, 0.3), (110.4, 0.18), (220, 0.06)):
        hum += a * (2 * ((tt * f) % 1) - 1)
    hum *= 0.6 + 0.4 * np.sin(2 * np.pi * 5.5 * tt)
    hum += 0.08 * np.sin(2 * np.pi * (880 + 120 * np.sin(2 * np.pi * 0.7 * tt)) * tt)  # Synth-Pfeifen
    out += 0.45 * hum * env(0.0, 2.8, 0.05, 0.03)
    # 2) Vorbeifliegende Autos: gefiltertes Rauschen mit Tonhöhen-Sweep
    for tc in (0.7, 1.75):
        e = np.exp(-((tt - tc) / 0.22) ** 2)
        sweep = np.sin(2 * np.pi * np.cumsum(lerp(600, 250, clamp_arr((tt - tc + 0.3) / 0.6))) / SR)
        out += 0.25 * e * sweep
    # 3) Whip-Whoosh 2.3-2.8 s
    noise = rng.standard_normal(n)
    wh = lowpass(noise[int(2.2 * SR):int(2.95 * SR)], 0.18)
    seg = np.zeros(n)
    seg[int(2.2 * SR):int(2.2 * SR) + len(wh)] = wh
    out += 0.9 * seg * np.exp(-((tt - 2.55) / 0.16) ** 2)
    # 4) Leise Gemütlichkeit nach dem Abbruch: Uhr-Ticken
    for tc in np.arange(3.05, 4.3, 0.5):
        out += 0.25 * np.sin(2 * np.pi * 2400 * tt) * np.exp(-np.clip(tt - tc, 0, None) * 120) * (tt >= tc)
    # 5) Türglocke "Bimm-Bamm": zwei Schläge, glockentypische Teiltöne
    for tc, f0 in ((4.33, 1318.5), (4.55, 1046.5)):
        on = tt >= tc
        dt = np.clip(tt - tc, 0, None)
        for ratio, amp, dec in ((1.0, 0.5, 2.2), (2.0, 0.22, 3.5), (2.76, 0.18, 4.5), (5.4, 0.08, 7)):
            out += on * amp * np.sin(2 * np.pi * f0 * ratio * dt) * np.exp(-dt * dec)
    # 6) Schwerer Metall-Schritt bei 4.75 s (Cliffhanger)
    dt = np.clip(tt - 4.75, 0, None)
    out += (tt >= 4.75) * 0.9 * np.sin(2 * np.pi * (35 + 60 * np.exp(-dt * 25)) * dt) * np.exp(-dt * 6)
    out += (tt >= 4.75) * 0.25 * rng.standard_normal(n) * np.exp(-dt * 40)

    out = out / np.max(np.abs(out)) * 0.89
    data = (out * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(data.tobytes())


def clamp_arr(x):
    return np.clip(x, 0, 1)


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        init()
        (BUILD / "stills").mkdir(exist_ok=True)
        for s in sys.argv[2:] or ["0.5", "2.5", "3.6", "4.85"]:
            i = int(float(s) * FPS)
            Image.frombytes("RGB", (W, H), render_frame(i)).save(BUILD / "stills" / f"s1_{float(s):05.2f}.png")
        print("stills ->", BUILD / "stills")
        return
    sfx = BUILD / "szene1_sfx.wav"
    make_sfx(sfx)
    out = BUILD / "szene1.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(sfx), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
           "-t", f"{DUR:.3f}", str(out)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(os.cpu_count(), initializer=init) as pool:
        for buf in pool.imap(render_frame, range(NFRAMES), chunksize=4):
            ff.stdin.write(buf)
    ff.stdin.close()
    ff.wait()
    print("done", out)


if __name__ == "__main__":
    main()
