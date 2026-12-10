"""Der Bäcker im Jahr 2099 – kompletter Film (Szene 1-6), 1080x1920, 30 fps.

Szene 1 kommt aus scene1.py, Szene 2-6 spielen im Innenraum der Bäckerei und werden hier
vektoriell gezeichnet: jede Figur ist eine Zeichenfunktion in lokalen Koordinaten, die über
einen "Pen" (Welt -> Bildschirm, inkl. Kamera-Zoom) skaliert wird. Dadurch bleiben die
Outlines auch in Großaufnahmen scharf und der Stil ist in jeder Einstellung identisch.

  python3 voices.py                    # Dialogspuren -> build/baecker2099/voice/
  python3 film.py                      # -> build/baecker2099/baecker2099.mp4
  python3 film.py preview 6 9 15 ...   # Standbilder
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
from PIL import Image, ImageDraw, ImageFilter

import scene1 as S1
from scene1 import (CYB_RED, F_BLACK, F_BOLD, F_HAND, INK, NEON_C, NEON_M, NEON_Y, OUT, WARM, W, H, FPS,
                    SR, clamp01, ease_back, ease_in, ease_io, ease_out, font, lerp)

ROOT = S1.ROOT
BUILD = S1.BUILD
VOICE = BUILD / "voice"
STORY_DUR = 38.0          # Länge der "Erzählzeit", in der alle Cues unten angegeben sind
# Leerlauf nach den Dialogen wird herausgeschnitten (Erzählzeit-Intervalle) -> 36,0 s Film
CUTS = [(13.40, 13.90), (20.75, 21.45), (28.40, 29.20)]
DUR = STORY_DUR - sum(b - a for a, b in CUTS)
NFRAMES = int(round(DUR * FPS))


def story_time(t):
    """Filmzeit -> Erzählzeit (überspringt die Schnitte)."""
    for a, b in CUTS:
        if t >= a:
            t += b - a
    return t

# ---- Farben Innenraum / Figuren (Stil-Bibel, siehe PRODUKTION.md) -----------------------
METAL = (96, 104, 122)
METAL_D = (60, 65, 80)
METAL_L = (140, 150, 168)
SKIN = (242, 198, 166)
SKIN_D = (220, 168, 138)
HAIR = (196, 184, 222)
HAIR_D = (160, 148, 196)
BLOUSE = (238, 128, 168)
APRON = (150, 204, 238)
WALL = (252, 236, 210)
WOOD = (150, 92, 52)
WOOD_D = (110, 64, 34)
FLOOR_A = (196, 150, 104)
FLOOR_B = (232, 200, 150)
PIG = (255, 150, 190)
GLASS = (200, 236, 250)

# ---- Zeitplan (Sekunden) ------------------------------------------------------------
CUE = {"cyborg1": 8.70, "oma1": 16.50, "cyborg2": 22.40, "oma2": 33.95}
FREEZE = 36.50

CAPTIONS = {
    "cyborg1": ["Ein Croissant.", "Ich zahle mit meinem", "implantierten", "Quanten-Krypto-Chip."],
    "oma1": ["Nehmen wir nicht.", "Nur Bares", "ist Wahres,", "junger Mann."],
    "cyborg2": ["Sys… System-Fehler.", "Bar… Bargeld…", "existiert nicht mehr…"],
    "oma2": ["Fehlen noch", "2 Euro 48."],
}

# Welt-Layout Innenraum (Einheiten = Pixel in der Totalen, Zoom 1)
FLOOR_Y = 1380
CEIL_Y = 300
COUNTER = (560, 1130, 1110, 1460)
OMA_X, OMA_Y = 800, 1130
CROISSANT = (690, 1275)
SIGN = (575, 950, 765, 1130)
CYB_SC = 1.05


# ======================================================================================
# Pen: lokale Koordinaten -> Bildschirm
# ======================================================================================
class Pen:
    def __init__(self, d, ox, oy, sx, sy=None):
        self.d, self.ox, self.oy, self.sx = d, ox, oy, sx
        self.sy = sx if sy is None else sy
        self.k = abs(sx)

    def p(self, x, y):
        return (self.ox + self.sx * x, self.oy + self.sy * y)

    def box(self, x0, y0, x1, y1):
        a, b = self.p(x0, y0), self.p(x1, y1)
        return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))

    def w(self, base=OUT):
        return max(1, int(round(base * self.k ** 0.6)))

    def rect(self, b, fill, r=0, ow=OUT, outline=INK):
        bb = self.box(*b)
        if bb[2] - bb[0] < 1 or bb[3] - bb[1] < 1:
            return
        rr = min(r * self.k, (bb[2] - bb[0]) / 2, (bb[3] - bb[1]) / 2)
        wd = self.w(ow) if ow else 0
        if rr >= 1:
            self.d.rounded_rectangle(bb, rr, fill=fill, outline=outline if ow else None, width=wd)
        else:
            self.d.rectangle(bb, fill=fill, outline=outline if ow else None, width=wd)

    def ell(self, b, fill, ow=OUT, outline=INK):
        bb = self.box(*b)
        if bb[2] - bb[0] < 1 or bb[3] - bb[1] < 1:
            return
        self.d.ellipse(bb, fill=fill, outline=outline if ow else None, width=self.w(ow) if ow else 0)

    def circ(self, x, y, r, fill, ow=OUT, outline=INK):
        self.ell((x - r, y - r, x + r, y + r), fill, ow, outline)

    def poly(self, pts, fill, ow=OUT, outline=INK):
        self.d.polygon([self.p(*q) for q in pts], fill=fill, outline=outline if ow else None,
                       width=self.w(ow) if ow else 0)

    def line(self, pts, fill, width):
        self.d.line([self.p(*q) for q in pts], fill=fill, width=max(1, int(width * self.k)), joint="curve")

    def limb(self, pts, width, fill, ow=OUT):
        wd = max(2, int(width * self.k))
        o = self.w(ow)
        P = [self.p(*q) for q in pts]
        self.d.line(P, fill=INK, width=wd + 2 * o, joint="curve")
        for q in (P[0], P[-1]):
            r = (wd + 2 * o) / 2
            self.d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=INK)
        self.d.line(P, fill=fill, width=wd, joint="curve")
        for q in P[1:-1]:
            r = wd / 2
            self.d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=fill)

    def text(self, x, y, s, fpath, size, fill, stroke=0, anchor="mm"):
        sz = max(4, int(size * self.k))
        self.d.text(self.p(x, y), s, font=font(fpath, sz), fill=fill, anchor=anchor,
                    stroke_width=int(stroke * self.k ** 0.6), stroke_fill=INK)


def world_pen(d, cam):
    cx, cy, z = cam
    return Pen(d, W / 2 - cx * z, H / 2 - cy * z, z)


def local_pen(d, cam, fx, fy, sc, squash=1.0, flip=False):
    cx, cy, z = cam
    return Pen(d, W / 2 + (fx - cx) * z, H / 2 + (fy - cy) * z, sc * z, sc * z * squash * (-1 if flip else 1))


def ik(sh, target, l1, l2, bend=1):
    """2-Gelenk-IK: Ellbogenposition."""
    dx, dy = target[0] - sh[0], target[1] - sh[1]
    dist = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 1))
    a = math.atan2(dy, dx)
    cosb = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)
    b = math.acos(max(-1, min(1, cosb)))
    ang = a + bend * b
    el = (sh[0] + l1 * math.cos(ang), sh[1] + l1 * math.sin(ang))
    hand = (sh[0] + dist * math.cos(a), sh[1] + dist * math.sin(a))
    return el, hand


# ======================================================================================
# Audio-Hüllkurven (Mund/Visier bewegen sich zur Stimme)
# ======================================================================================
def read_wav(path):
    with wave.open(str(path)) as wf:
        x = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768
    return x


VOX = {}
ENV = {}


def load_voices():
    for lid in CUE:
        x = read_wav(VOICE / f"{lid}.wav")
        VOX[lid] = x
        hop = SR // FPS
        n = len(x) // hop + 1
        e = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
        e = np.clip(e / (np.percentile(e, 95) + 1e-9), 0, 1)
        ENV[lid] = e


def env(lid, t):
    e = ENV.get(lid)
    if e is None:
        return 0.0
    k = int((t - CUE[lid]) * FPS)
    return float(e[k]) if 0 <= k < len(e) else 0.0


def vdur(lid):
    return len(VOX[lid]) / SR if lid in VOX else 0.0


def caption_chunks(lid):
    """Teilt die Zeile anhand der gesprochenen (nicht stillen) Zeit auf -> Pausen werden respektiert."""
    e = ENV[lid]
    voiced = (e > 0.12).astype(float)
    cum = np.cumsum(voiced)
    total = cum[-1] if cum[-1] > 0 else 1
    chunks = CAPTIONS[lid]
    lens = np.array([len(c) for c in chunks], dtype=float)
    bounds = np.concatenate([[0], np.cumsum(lens) / lens.sum()])
    out = []
    for i, c in enumerate(chunks):
        f0 = int(np.searchsorted(cum, bounds[i] * total + (0.5 if i else 0)))
        f1 = int(np.searchsorted(cum, bounds[i + 1] * total))
        out.append((CUE[lid] + f0 / FPS, CUE[lid] + max(f1, f0 + 6) / FPS, c))
    return out


CAPS = []


# ======================================================================================
# Figuren
# ======================================================================================
def draw_cyborg(d, pen, st, t):
    """Lokale Koordinaten: Ursprung zwischen den Füßen, y negativ = oben. Höhe ~1080."""
    R = pen
    # Beine
    for sgn in (-1, 1):
        R.rect((sgn * 55 if sgn > 0 else -175, -410, 175 if sgn > 0 else -55, -50), METAL, r=18)
        R.rect((sgn * 45 if sgn > 0 else -185, -280, 185 if sgn > 0 else -45, -210), METAL_L, r=12, ow=7)
        R.rect((30 if sgn > 0 else -210, -75, 210 if sgn > 0 else -30, 0), METAL_D, r=22)
    R.rect((-215, -480, 215, -370), METAL_D, r=20)
    # Arme hinten? -> Arme werden nach dem Torso gezeichnet
    R.rect((-275, -890, 275, -440), METAL, r=70)
    for yy in (-520, -480):
        R.line([(-200, yy), (200, yy)], INK, 6)
    R.rect((-240, -470, 240, -440), (255, 60, 60) if st["visor_mode"] != "dim" else (120, 30, 30), r=10, ow=6)
    # Brust: Hohlraum + Klappe
    cav = (-170, -810, 170, -525)
    opn = st["plate"]
    if opn > 0.02:
        R.rect(cav, (36, 26, 40), r=20)
        # Häkeldeckchen + Sparschwein
        R.ell((-120, -585, 120, -540), (255, 255, 255), ow=6)
        for k in range(9):
            a = math.pi * k / 8
            R.circ(-120 + 240 * k / 8, -548 + 6 * math.sin(a * 3), 12, (255, 255, 255), ow=4)
        draw_pig(R, 0, -640, 1.0, t, st.get("pig_blink", 0))
        if st.get("pig_glow", 0) > 0:
            g = st["pig_glow"]
            R.rect((-160, -800, 160, -535), (255, 120, 200, int(70 * g)), r=20, ow=0)
        ang = opn * math.radians(105)
        xe = -170 + 340 * math.cos(ang)
        sk = 40 * math.sin(ang)
        col = METAL_L if math.cos(ang) > 0 else METAL_D
        R.poly([(-170, -810), (xe, -810 - sk), (xe, -525 + sk), (-170, -525)], col, ow=OUT)
    else:
        R.rect(cav, METAL_L, r=20)
        for (rx, ry) in ((-140, -780), (140, -780), (-140, -555), (140, -555)):
            R.circ(rx, ry, 11, METAL_D, ow=4)
        R.rect((-178, -760, -160, -700), METAL_D, ow=4)   # Scharnier
        R.rect((-178, -630, -160, -570), METAL_D, ow=4)
    # Schultern + Arme
    for side in (-1, 1):
        sh = (side * 300, -835)
        hand = st["hand_r"] if side > 0 else st["hand_l"]
        el, hd = ik(sh, hand, 240, 230, bend=side * (-1 if st.get("flip") else 1) * (1 if side > 0 else 1))
        R.limb([sh, el, hd], 80, METAL)
        R.circ(el[0], el[1], 42, METAL_D, ow=7)
        R.circ(sh[0], sh[1], 105, METAL_L)
        R.circ(sh[0], sh[1], 40, METAL, ow=6)
        R.circ(hd[0], hd[1], 58, METAL_D)
        if side > 0 and st.get("laser", 0) > 0:
            # Zeigefinger klappt aus
            dx, dy = st["laser_dir"]
            L = 70 * st["laser"]
            R.limb([hd, (hd[0] + dx * L, hd[1] + dy * L)], 26, METAL_L, ow=6)
            st["_finger"] = (hd[0] + dx * (L + 10), hd[1] + dy * (L + 10))
    # Kopf
    hy = st.get("head_dy", 0)
    R.rect((-55, -930 + hy, 55, -875), METAL_D, r=10)
    R.rect((-130, -1090 + hy, 130, -905 + hy), METAL, r=45)
    # Ohr-Ventile
    for side in (-1, 1):
        R.rect((side * 130 - (0 if side > 0 else 32), -1015 + hy, side * 130 + (32 if side > 0 else 0), -955 + hy),
               METAL_D, r=8, ow=7)
    # Visier
    vb = st["visor"]
    mode = st["visor_mode"]
    vx0, vy0, vx1, vy1 = -108, -1040 + hy, 108, -972 + hy
    base = (int(lerp(90, 255, vb)), int(lerp(10, 30, vb)), int(lerp(15, 40, vb)))
    if vb > 0.3:
        for k, a in ((40, 50), (24, 80)):
            R.rect((vx0 - k, vy0 - k, vx1 + k, vy1 + k), CYB_RED + (int(a * vb),), r=30 + k, ow=0)
    R.rect((vx0, vy0, vx1, vy1), base, r=28)
    if mode == "talk":
        e = st.get("talk", 0)
        for k in range(7):
            xx = vx0 + 22 + k * 28
            hh = 6 + 26 * e * (0.5 + 0.5 * math.sin(t * 40 + k * 1.7))
            R.rect((xx - 7, (vy0 + vy1) / 2 - hh / 2, xx + 7, (vy0 + vy1) / 2 + hh / 2), (255, 220, 220), ow=0)
    elif mode == "glitch":
        rnd = random.Random(int(t * 30))
        for k in range(4):
            yy = rnd.uniform(vy0 + 8, vy1 - 8)
            R.rect((vx0 + 10, yy - 3, vx1 - 10, yy + 3), rnd.choice([(255, 255, 255), NEON_C, (0, 0, 0)]), ow=0)
    elif mode == "loading":
        cx, cy = 0, (vy0 + vy1) / 2
        for k in range(8):
            a = t * 9 + k * math.pi / 4
            al = int(255 * (k + 1) / 8)
            R.circ(cx + 24 * math.cos(a), cy + 24 * math.sin(a), 6, (255, 255, 255, al), ow=0)
    else:
        R.rect((vx0 + 18, vy0 + 12, vx0 + 60, vy0 + 22), (255, 160, 160), r=5, ow=0)  # Glanz
    # Chip an der Schläfe
    ch = st.get("chip", 0)
    if ch > 0:
        R.circ(-95, -1062 + hy, 34, (60, 160, 255, int(120 * ch)), ow=0)
    R.circ(-95, -1062 + hy, 13, (60, 160, 255) if ch > 0 else (40, 80, 140), ow=5)


def draw_pig(R, x, y, s, t, blink=0):
    R.ell((x - 95 * s, y - 70 * s, x + 95 * s, y + 70 * s), PIG)
    R.poly([(x - 60 * s, y - 55 * s), (x - 40 * s, y - 100 * s), (x - 20 * s, y - 62 * s)], PIG, ow=6)
    R.poly([(x + 20 * s, y - 62 * s), (x + 40 * s, y - 100 * s), (x + 60 * s, y - 55 * s)], PIG, ow=6)
    R.ell((x + 55 * s, y - 15 * s, x + 120 * s, y + 35 * s), (255, 175, 205), ow=7)
    R.circ(x + 78 * s, y + 10 * s, 6 * s, INK, ow=0)
    R.circ(x + 98 * s, y + 10 * s, 6 * s, INK, ow=0)
    for ex in (x - 5 * s, x + 35 * s):
        R.circ(ex, y - 20 * s, 9 * s, INK, ow=0)
        if blink:
            R.circ(ex + 3 * s, y - 24 * s, 4 * s, (255, 255, 255), ow=0)
    R.rect((x - 35 * s, y - 72 * s, x + 5 * s, y - 62 * s), INK, ow=0)   # Münzschlitz
    for fx, fy in ((-50, 20), (-20, 40)):
        R.circ(x + fx * s, y + fy * s, 9 * s, (255, 255, 255), ow=3)


def draw_oma_body(R, st, t):
    """Lokal: Ursprung = Thekenoberkante unter der Oma, y negativ = oben."""
    # Oberkörper
    R.rect((-165, -335, 165, 160), BLOUSE, r=70)
    for (dx, dy) in ((-120, -250), (-60, -300), (110, -260), (130, -150), (-130, -120)):
        R.circ(dx, dy, 10, (255, 255, 255), ow=0)
    R.rect((-118, -255, 118, 160), APRON, r=26)
    for k in range(6):
        R.circ(-100 + k * 40, -255, 16, (255, 255, 255), ow=4)
    R.line([(-95, -255), (-60, -330)], INK, 14)
    R.line([(95, -255), (60, -330)], INK, 14)
    R.line([(-95, -255), (-60, -330)], APRON, 8)
    R.line([(95, -255), (60, -330)], APRON, 8)
    R.rect((-38, -380, 38, -320), SKIN, r=10)
    # Dauerwelle hinten
    for k in range(9):
        a = math.radians(160 + k * 27.5)
        R.circ(130 * math.cos(a), -470 + 115 * math.sin(a) - 10, 60, HAIR_D, ow=8)
    # Kopf
    R.ell((-118, -575, 118, -335), SKIN)
    for side in (-1, 1):
        R.ell((side * 118 - 22, -480, side * 118 + 22, -420), SKIN, ow=7)
        R.circ(side * 122, -410, 12, (255, 255, 255), ow=5)   # Perlenohrring
    # Dauerwelle vorne / oben
    for k in range(7):
        a = math.radians(195 + k * 25)
        R.circ(112 * math.cos(a), -490 + 92 * math.sin(a), 48, HAIR, ow=8)
    R.circ(0, -598, 52, HAIR, ow=8)
    # Wangen
    for side in (-1, 1):
        R.ell((side * 72 - 26, -425, side * 72 + 26, -398), (250, 150, 160), ow=0)
    # Augen
    over = st.get("over", 0)          # über die Brille schauen
    lid = st.get("lid", 0.55)         # 0 = offen, 1 = zu
    for side in (-1, 1):
        ex, ey = side * 46, -470
        R.ell((ex - 24, ey - 17, ex + 24, ey + 17), (255, 255, 255), ow=6)
        R.circ(ex + st.get("look_x", 0) * 8, ey + 4 - 9 * over + st.get("look_y", 0) * 8, 9, INK, ow=0)
        if lid > 0.02:   # Lid als Hautfläche von oben
            R.rect((ex - 26, ey - 19, ex + 26, ey - 19 + 36 * lid), SKIN_D, ow=0)
            R.line([(ex - 26, ey - 19 + 36 * lid), (ex + 26, ey - 19 + 36 * lid)], INK, 5)
        # Augenbraue
        R.line([(ex - 26, ey - 36 - 18 * over), (ex + 24, ey - 40 - 18 * over + side * 3)], HAIR_D, 9)
    # Brille (rutscht beim "Über-die-Brille-Schauen" nach unten)
    gy = -466 + 26 * over
    for side in (-1, 1):
        R.circ(side * 48, gy, 42, GLASS + (90,), ow=9)
    R.line([(-8, gy - 4), (8, gy - 4)], INK, 9)
    for side in (-1, 1):
        R.line([(side * 90, gy - 6), (side * 118, gy - 18)], INK, 8)
    # Nase
    R.ell((-20, -455 + 10 * over, 20, -410 + 10 * over), SKIN_D, ow=7)
    # Mund: kauen / sprechen
    talk = st.get("talk", 0)
    chew = st.get("chew", 0)
    mx = 10 * math.sin(chew * 2 * math.pi)
    mh = 6 + 8 * (0.5 + 0.5 * math.sin(chew * 4 * math.pi)) * (1 if chew else 0) + 38 * talk
    R.ell((mx - 34, -372 - mh / 2, mx + 34, -372 + mh / 2), (150, 40, 60), ow=7)
    # Kaugummiblase
    bub = st.get("bubble", 0)
    if bub > 0:
        rr = 15 + 130 * bub
        R.circ(mx, -372 + 6, rr, (255, 140, 200), ow=8)
        R.ell((mx - rr * 0.55, -372 - rr * 0.55, mx - rr * 0.2, -372 - rr * 0.25), (255, 215, 235), ow=0)
    splat = st.get("splat", 0)
    if splat > 0:
        for (sx, sy, sr) in ((-70, -470, 30), (60, -500, 26), (0, -400, 34), (-30, -540, 20), (85, -420, 22)):
            R.circ(sx, sy, sr * splat, (255, 140, 200), ow=6)


def draw_oma_arms(R, st, t):
    for side in (-1, 1):
        sh = (side * 140, -290)
        hand = st["hand_l"] if side < 0 else st["hand_r"]
        el, hd = ik(sh, hand, 150, 150, bend=-side)
        R.limb([sh, el, hd], 62, BLOUSE)
        R.limb([el, hd], 44, SKIN)
        R.circ(hd[0], hd[1], 30, SKIN)
        if side < 0 and st.get("point", 0):
            R.limb([hd, (hd[0] + 28, hd[1] + 30)], 16, SKIN, ow=6)


# ======================================================================================
# Innenraum
# ======================================================================================
def draw_room(d, cam, t, lamp_swing=0.0):
    R = world_pen(d, cam)
    # Decke + Balken
    R.rect((-400, -400, 1500, CEIL_Y), WOOD_D, ow=0)
    for bx in (-200, 160, 520, 880, 1240):
        R.rect((bx, CEIL_Y - 60, bx + 70, CEIL_Y + 10), WOOD)
    R.rect((-400, CEIL_Y - 10, 1500, CEIL_Y + 25), WOOD)
    # Tapete mit Blümchen
    R.rect((-400, CEIL_Y + 25, 1500, FLOOR_Y), WALL, ow=0)
    for gy in range(CEIL_Y + 90, FLOOR_Y - 40, 130):
        for gx in range(-360, 1500, 140):
            ox = 70 if (gy // 130) % 2 else 0
            x, y = gx + ox, gy
            for k in range(5):
                a = k * 2 * math.pi / 5
                R.circ(x + 13 * math.cos(a), y + 13 * math.sin(a), 9, (246, 170, 190), ow=0)
            R.circ(x, y, 6, (250, 214, 90), ow=0)
    # Holzvertäfelung unten
    R.rect((-400, FLOOR_Y - 230, 1500, FLOOR_Y), (186, 122, 70))
    for px in range(-380, 1500, 120):
        R.line([(px, FLOOR_Y - 220), (px, FLOOR_Y - 10)], WOOD_D, 6)
    # Fußboden Schachbrett
    R.rect((-400, FLOOR_Y, 1500, 2500), FLOOR_B, ow=0)
    for r in range(0, 9):
        for c in range(-4, 13):
            if (r + c) % 2 == 0:
                y0 = FLOOR_Y + r * 120
                R.rect((c * 120, y0, c * 120 + 120, y0 + 120), FLOOR_A, ow=0)
    R.line([(-400, FLOOR_Y), (1500, FLOOR_Y)], INK, OUT)
    # Tür (offen, draußen Neon)
    R.rect((30, 750, 300, FLOOR_Y + 5), WOOD_D)
    R.rect((52, 772, 278, FLOOR_Y), (40, 18, 80))
    R.rect((70, 800, 140, 1100), NEON_M, ow=6)
    R.rect((170, 860, 260, 1250), NEON_C, ow=6)
    R.rect((52, 772, 92, FLOOR_Y), (150, 85, 50))   # Türblatt (nach innen auf)
    R.ell((140, 708, 180, 748), NEON_Y, ow=6)          # Türglocke
    # Kuckucksuhr
    sw = 25 * math.sin(t * 2 * math.pi * 0.5)
    R.line([(470, 600), (470 + sw, 760)], INK, 6)
    R.circ(470 + sw, 770, 18, NEON_Y, ow=6)
    R.poly([(400, 470), (470, 400), (540, 470)], WOOD_D)
    R.rect((410, 470, 530, 600), WOOD)
    R.circ(470, 530, 40, (255, 255, 255), ow=7)
    R.line([(470, 530), (470, 502)], INK, 6)
    R.line([(470, 530), (492, 538)], INK, 6)
    # Regal mit Brot hinter der Theke
    for sy in (640, 860):
        R.rect((600, sy, 1100, sy + 26), WOOD)
    for k, bx in enumerate(range(630, 1080, 110)):
        R.ell((bx, 560, bx + 95, 640), (214, 150, 80) if k % 2 else (180, 110, 60))
        R.line([(bx + 25, 585), (bx + 40, 615)], INK, 5)
        R.line([(bx + 55, 585), (bx + 70, 615)], INK, 5)
    for bx in range(640, 1080, 120):
        R.ell((bx, 790, bx + 80, 860), (190, 116, 56))
        R.circ(bx + 40, 825, 14, WALL, ow=5)
    # Hängelampe
    a = lamp_swing
    lx, ly = 430 + 150 * math.sin(a), CEIL_Y + 150 * math.cos(a)
    R.line([(430, CEIL_Y), (lx, ly)], INK, 6)
    R.rect((lx - 60, ly, lx + 60, ly + 55), (60, 120, 80), r=30)
    R.ell((lx - 26, ly + 40, lx + 26, ly + 70), (255, 240, 170), ow=6)


def draw_counter(d, cam, t, laser_dot=None):
    R = world_pen(d, cam)
    x0, y0, x1, y1 = COUNTER
    R.rect((x0, y0 + 40, x1, y1), WOOD)
    R.rect((x0 + 25, y0 + 70, x1 - 25, y1 - 70), GLASS)
    # Gebäck in der Vitrine
    cx, cy = CROISSANT
    draw_croissant(R, cx, cy, 1.0)
    draw_croissant(R, cx + 150, cy + 10, 0.9)
    for bx in (900, 1000):
        R.ell((bx - 45, cy - 30, bx + 45, cy + 35), (214, 150, 80))
        R.line([(bx - 20, cy - 10), (bx + 20, cy - 10)], INK, 5)
    R.rect((x0 + 25, y0 + 70, x1 - 25, y0 + 110), (255, 255, 255, 120), ow=0)  # Glasreflex
    R.line([(x0 + 60, y0 + 140), (x0 + 120, y0 + 290)], (255, 255, 255), 10)
    R.rect((x0 - 15, y0, x1 + 15, y0 + 45), (232, 220, 196))   # Thekenplatte
    if laser_dot:
        lx, ly, a = laser_dot
        R.circ(lx, ly, 26, (255, 40, 40, int(110 * a)), ow=0)
        R.circ(lx, ly, 10, (255, 230, 230), ow=0)


def draw_croissant(R, x, y, s):
    for k, (dx, w, h) in enumerate(((-58, 46, 40), (58, 46, 40), (-28, 52, 56), (28, 52, 56), (0, 58, 66))):
        R.ell((x + dx * s - w * s / 2, y - h * s / 2, x + dx * s + w * s / 2, y + h * s / 2),
              (230, 160, 70) if k % 2 else (214, 140, 56), ow=6)


def draw_register_sign(d, cam, t, tap=0.0):
    R = world_pen(d, cam)
    # Kasse
    R.rect((955, 990, 1100, 1130), (190, 180, 160), r=12)
    R.rect((975, 1005, 1080, 1040), (60, 80, 60), r=6, ow=6)
    R.text(1028, 1023, "0,00", F_BOLD, 22, (120, 255, 140))
    for r in range(2):
        for c in range(3):
            R.rect((980 + c * 34, 1055 + r * 30, 1005 + c * 34, 1077 + r * 30), (240, 236, 226), r=4, ow=4)
    # Laminiertes, vergilbtes Schild
    x0, y0, x1, y1 = SIGN
    wob = 4 * math.sin(tap * 40) * math.exp(-tap * 3) if tap > 0 else 0
    R.rect((x0 + wob, y0, x1 + wob, y1), (246, 232, 160), r=10)
    R.rect((x0 + 10 + wob, y0 + 10, x1 - 10 + wob, y1 - 10), (250, 240, 186), r=6, ow=4)
    R.text((x0 + x1) / 2 + wob, y0 + 48, "KEINE", F_BLACK, 30, (200, 30, 40))
    R.text((x0 + x1) / 2 + wob, y0 + 84, "KARTE.", F_BLACK, 30, (200, 30, 40))
    R.text((x0 + x1) / 2 + wob, y0 + 128, "NUR BARGELD!", F_BLACK, 21, INK)
    for (tx, ty) in ((x0 + 6, y0 + 6), (x1 - 6, y0 + 6)):
        R.poly([(tx - 18 + wob, ty - 10), (tx + 18 + wob, ty + 10), (tx + 10 + wob, ty + 22),
                (tx - 26 + wob, ty + 2)], (255, 255, 255, 150), ow=0)


# ======================================================================================
# Zustände pro Zeitpunkt
# ======================================================================================
STOMPS = (5.25, 5.85, 6.45)
BONK = 6.62


def cyborg_state(t):
    st = {"visor": 0.85, "visor_mode": "normal", "plate": 0.0, "hand_l": (-330, -420), "hand_r": (330, -420),
          "fx": 340, "fy": 1610, "squash": 1.0, "flip": False, "head_dy": 0, "laser": 0, "chip": 0}
    if t < 6.6:  # Auftritt: durch die Tür, geduckt, wird größer
        k = ease_io((t - 5.0) / 1.5)
        st["fx"] = lerp(150, 340, k)
        st["fy"] = lerp(1390, 1610, k)
        st["sc"] = lerp(0.62, CYB_SC, k)
        st["squash"] = lerp(0.62, 0.9, k)
        for s in STOMPS:
            if t > s:
                st["fy"] += 0
        st["hand_l"], st["hand_r"] = (-300, -300), (300, -300)
    else:  # richtet sich auf (zu schnell -> Kopf an die Decke)
        k = ease_back((t - 6.45) / 0.3, 2.6)
        st["sc"] = CYB_SC
        st["squash"] = lerp(0.9, 1.0, k)
    # Brust raus / Visier pulsiert
    if 6.8 <= t < 7.5:
        st["hand_l"], st["hand_r"] = (-215, -500), (215, -500)
        st["visor"] = 0.75 + 0.25 * math.sin(t * 18)
    # Laser zeigen
    if 7.5 <= t < 8.7 + 0.2:
        k = ease_out((t - 7.5) / 0.35)
        st["hand_r"] = (lerp(330, 470, k), lerp(-420, -640, k))
        st["laser"] = ease_out((t - 7.6) / 0.2)
        st["laser_dir"] = (0.6, 0.8)
    # Dialog 1
    if t >= CUE["cyborg1"] and t < 13.9:
        st["visor_mode"] = "talk"
        st["talk"] = env("cyborg1", t)
        st["hand_r"] = (330, -420)
        tc = CUE["cyborg1"] + 0.70 * vdur("cyborg1")
        if tc - 0.4 < t < tc + 1.0:   # tippt an den Chip
            st["hand_r"] = (-40, -1080)
            st["chip"] = clamp01((t - tc + 0.1) / 0.15)
    # Eskalation
    if 21.6 <= t < 29.2:
        st["visor_mode"] = "glitch" if t < CUE["cyborg2"] + 0.4 or int(t * 7) % 5 == 0 else "loading"
        st["visor"] = 0.5 + 0.5 * (int(t * 15) % 2)
        st["head_dy"] = 6 * math.sin(t * 50) if int(t * 4) % 3 == 0 else 0
        st["hand_l"], st["hand_r"] = (-360, -470), (360, -470)
    # Seufzer, Klappe, Sparschwein
    if 29.2 <= t < 31.5:
        k = ease_io((t - 29.2) / 0.6)
        st["visor"] = lerp(0.9, 0.35, k)
        st["visor_mode"] = "dim" if t < 30.0 else "normal"
        st["head_dy"] = 20 * k
        st["hand_l"], st["hand_r"] = (-330, -380), (330, -380)
        if t >= 30.0:
            st["plate"] = ease_back((t - 30.0) / 0.6, 1.4)
            st["hand_r"] = (lerp(150, 360, ease_out((t - 30.0) / 0.5)), -640)
            st["pig_glow"] = clamp01((t - 30.6) / 0.3)
            st["pig_blink"] = 1 if 30.9 < t < 31.2 else 0
    # Kopfstand + Schütteln
    if t >= 31.5:
        st["plate"] = 1.0
        st["flip"] = True
        st["visor"] = 0.6
        st["hand_l"], st["hand_r"] = (-250, -1080), (250, -1080)
        k = ease_io((t - 31.5) / 0.4)
        st["flipk"] = k
        sh = 0
        if 31.9 < t < 33.6:
            sh = 26 * math.sin(t * 55)
        st["shake_x"] = sh
    return st


def oma_state(t):
    st = {"lid": 0.55, "chew": (t * 1.25) % 1, "talk": 0, "hand_l": (-120, -15), "hand_r": (120, -15)}
    if 15.1 <= t < 15.9:   # tippt aufs Schild
        tap = 0.5 + 0.5 * math.cos((t - 15.1) * 2 * math.pi * 2.6)
        st["hand_l"] = (-130, -150 - 35 * tap)
        st["point"] = 1
    if 15.9 <= t < 16.45:
        st["bubble"] = ease_out((t - 15.9) / 0.5)
        st["chew"] = 0
    if 16.45 <= t < 17.2:
        st["splat"] = 1 - ease_in((t - 16.9) / 0.3)
        st["chew"] = 0
        st["lid"] = 0.7
    if t >= CUE["oma1"] and t < 21.6:
        st["talk"] = env("oma1", t)
        st["chew"] = 0
        if t > CUE["oma1"] + 0.72 * vdur("oma1"):
            st["over"] = ease_out((t - CUE["oma1"] - 0.72 * vdur("oma1")) / 0.3)
            st["lid"] = 0.3
    if t >= 33.8:
        st["talk"] = env("oma2", t)
        st["chew"] = 0 if st["talk"] > 0.05 else st["chew"]
        st["look_x"] = -1
        st["look_y"] = 0.6
        st["lid"] = 0.6
    return st


def shake(t, times, amp=14, decay=10):
    v = 0.0
    for ti in times:
        if t > ti:
            v += amp * math.exp(-(t - ti) * decay) * math.sin((t - ti) * 70)
    return v


def camera(t):
    """(cx, cy, zoom) im Innenraum."""
    if t < 6.8:      # 2a Totale, Untersicht
        return 540, 1040, 1.0
    if t < 7.5:      # 2b Halbtotale
        k = ease_io((t - 6.8) / 0.7)
        return 380, 1000, lerp(1.3, 1.4, k)
    if t < 8.2:      # 2c Nahe auf den Arm
        return 520, 980, 1.9
    if t < 8.7:      # 2d Detail Croissant
        k = ease_out((t - 8.2) / 0.5)
        return CROISSANT[0], CROISSANT[1], lerp(2.8, 3.2, k)
    if t < 13.9:     # 2e Nahe Cyborg, Untersicht, langsamer Push-in
        k = ease_io((t - 8.7) / 5.2)
        return 360, lerp(900, 820, k), lerp(1.55, 1.8, k)
    if t < 15.1:     # 3a Nahe Oma
        return OMA_X, 760, 1.9
    if t < 15.9:     # 3b Detail Schild
        return 670, 1020, 2.5
    if t < 16.5:     # 3c Großaufnahme Kaugummiblase
        return OMA_X, 740, 3.0
    if t < 21.6:     # 3d Nahe Oma
        k = ease_io((t - 16.5) / 5.1)
        return OMA_X, 760, lerp(1.9, 2.15, k)
    if t < 29.2:     # 4 Crash-Zoom auf das Visier
        k = ease_out((t - 21.6) / 0.3)
        return lerp(360, 340, k), lerp(820, 485, k), lerp(1.8, 3.0, k)
    if t < 30.0:     # 5a Nahe, Seufzer
        return 350, 860, 1.7
    if t < 30.9:     # 5b Push-in auf die Brust
        k = ease_io((t - 30.0) / 0.9)
        return 340, lerp(860, 920, k), lerp(1.7, 2.4, k)
    if t < 31.5:     # 5c Großaufnahme Sparschwein
        return 340, 925, 3.4
    if t < 33.8:     # 5d Totale Kopfstand
        return 520, 1040, 1.0
    if t < 35.2:     # 6a Nahe Oma
        return OMA_X, 780, 1.9
    return 520, 1040, 1.0   # 6b Totale -> Freeze


# ======================================================================================
# Screen-Space-Overlays
# ======================================================================================
POPUPS = [(22.10, 60, 110, "ERROR 404", "BARGELD NOT FOUND"),
          (22.50, 420, 300, "ZAHLUNG", "FEHLGESCHLAGEN"),
          (22.90, 40, 480, "KRYPTO.EXE", "reagiert nicht"),
          (23.30, 400, 640, "NEU STARTEN?", "[ JA ]   [ NEIN ]")]


def draw_popup(img, x, y, title, body, k):
    if k <= 0:
        return
    w, h = 600, 230
    tile = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.rectangle((14, 14, w + 14, h + 14), fill=(0, 0, 0, 120))
    d.rectangle((0, 0, w, h), fill=(212, 208, 200), outline=INK, width=6)
    d.rectangle((6, 6, w - 6, 56), fill=(10, 40, 160))
    d.text((22, 31), title, font=font(F_BOLD, 30), fill=(255, 255, 255), anchor="lm")
    d.rectangle((w - 52, 14, w - 14, 50), fill=(212, 208, 200), outline=INK, width=3)
    d.text((w - 33, 32), "x", font=font(F_BOLD, 26), fill=INK, anchor="mm")
    d.ellipse((24, 90, 104, 170), fill=(220, 30, 30), outline=INK, width=5)
    d.text((64, 128), "!", font=font(F_BLACK, 52), fill=(255, 255, 255), anchor="mm")
    d.text((130, 132), body, font=font(F_BOLD, 34), fill=INK, anchor="lm")
    sz = (max(1, int(tile.width * k)), max(1, int(tile.height * k)))
    tile = tile.resize(sz, Image.BICUBIC)
    img.paste(tile, (int(x + w / 2 - sz[0] / 2), int(y + h / 2 - sz[1] / 2)), tile)


def draw_steam(d, cam, t, head_x, head_y, sc):
    R = world_pen(d, cam)
    for n in range(int((t - 22.6) / 0.09)):
        t0 = 22.6 + n * 0.09
        age = t - t0
        if age > 1.0 or age < 0:
            continue
        side = -1 if n % 2 else 1
        rnd = random.Random(n)
        x = head_x + side * (145 * sc + 90 * age + rnd.uniform(-10, 10))
        y = head_y - 260 * age - 120 * age * age + rnd.uniform(-10, 10)
        r = 14 + 55 * age
        a = int(230 * (1 - age))
        R.circ(x, y, r, (255, 255, 255, a), ow=4 if a > 150 else 0, outline=(180, 190, 210))
    if 23.0 < t < 28.8:   # Funken
        rnd = random.Random(int(t * 30))
        for _ in range(5):
            side = rnd.choice((-1, 1))
            x0 = head_x + side * 150 * sc
            y0 = head_y + rnd.uniform(-30, 30)
            ang = rnd.uniform(-1.2, 0.4)
            L = rnd.uniform(40, 90)
            R.line([(x0, y0), (x0 + side * L * math.cos(ang), y0 + L * math.sin(ang))], NEON_Y, 5)


def draw_coins(d, cam, t, chest_world):
    R = world_pen(d, cam)
    for k, t0 in enumerate((32.55, 32.9)):
        if t < t0:
            continue
        age = t - t0
        x = chest_world[0] + (40 if k else -30) + 60 * age * (1 if k else -1)
        y = chest_world[1] + 900 * age * age * 0.7
        floor = 1590 + 12 * k
        if y > floor:  # aufkommen, kleiner Hüpfer, liegen bleiben
            y = floor - max(0, 30 * math.sin(min(math.pi, (age - 0.55) * 9)) * math.exp(-(age - 0.55) * 4))
        R.ell((x - 22, y - 22, x + 22, y + 22), (205, 120, 60), ow=6)
        R.text(x, y, "1", F_BLACK, 20, (255, 220, 160))


def caption(img, t):
    d = ImageDraw.Draw(img)
    for t0, t1, txt, who in CAPS:
        if t0 <= t < t1:
            k = ease_back((t - t0) / 0.15, 2.0)
            size = max(6, int(76 * k))
            col = (255, 255, 255) if who.startswith("cyborg") else NEON_Y
            d.text((W / 2, 1430), txt, font=font(F_BLACK, size), fill=col, anchor="mm",
                   stroke_width=max(2, int(12 * k)), stroke_fill=INK)


VIGNETTE = None


def vignette():
    global VIGNETTE
    if VIGNETTE is None:
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
        VIGNETTE = np.clip(1.15 - r * 0.75, 0.35, 1)[:, :, None]
    return VIGNETTE


# ======================================================================================
# Frame
# ======================================================================================
def interior_frame(t, cam_t=None):
    ct = t if cam_t is None else cam_t
    cx, cy, z = camera(ct)
    # Erschütterungen (Schritte, Bonk, Schütteln, Fehler)
    sx = shake(t, STOMPS + (BONK,), 12) + shake(t, (21.6,), 18, 6)
    sy = shake(t, STOMPS, 10)
    if 21.9 < t < 28.8 and z > 2.5:
        sx += 4 * math.sin(t * 90)
    if 31.9 < t < 33.6:
        sx += 5 * math.sin(t * 61)
    cam = (cx + sx / z, cy + sy / z, z)
    img = Image.new("RGB", (W, H), WALL)
    d = ImageDraw.Draw(img, "RGBA")
    lamp = 0.0
    if t > BONK:
        lamp = 0.6 * math.sin((t - BONK) * 7) * math.exp(-(t - BONK) * 0.8)
    draw_room(d, cam, t, lamp)

    cst = cyborg_state(t)
    ost = oma_state(t)

    # Oma (hinter der Theke)
    R = local_pen(d, cam, OMA_X, OMA_Y, 1.0)
    draw_oma_body(R, ost, t)
    laser_dot = None
    if cst["laser"] > 0.5 and t < 8.9:
        j = random.Random(int(t * 30))
        laser_dot = (CROISSANT[0] + j.uniform(-6, 6), CROISSANT[1] - 10 + j.uniform(-6, 6), 1.0)
    draw_counter(d, cam, t, laser_dot)
    tap = (t - 15.3) if 15.3 < t < 16.2 else 0
    draw_register_sign(d, cam, t, tap)
    draw_oma_arms(R, ost, t)

    # Cyborg (im Gegenschuss auf die Oma ausgeblendet)
    sc = cst.get("sc", CYB_SC)
    if 13.9 <= t < 21.6 or 33.8 <= t < 35.2:
        pass
    elif cst["flip"]:
        k = cst.get("flipk", 1)
        # Übergang Stehen -> Kopfstand (Drehung wird als Squash gefaked)
        fx = 360 + cst.get("shake_x", 0)
        if k < 1:
            sq = abs(math.cos(k * math.pi))
            flip = k > 0.5
            fy = 1610 if not flip else 1610 - 1085 * sc
            Rc = local_pen(d, cam, fx, 1610 - (1085 * sc if flip else 0), sc, squash=max(0.05, sq), flip=flip)
        else:
            Rc = local_pen(d, cam, fx, 1610 - 1085 * sc, sc, flip=True)
        draw_cyborg(d, Rc, cst, t)
        chest_world = (fx, 1610 - 1085 * sc + 660 * sc)
        draw_coins(d, cam, t, chest_world)
    else:
        Rc = local_pen(d, cam, cst["fx"], cst["fy"], sc, squash=cst["squash"])
        draw_cyborg(d, Rc, cst, t)
        if cst["laser"] > 0.5 and "_finger" in cst and t < 8.9:
            f = Rc.p(*cst["_finger"])
            tgt = world_pen(d, cam).p(CROISSANT[0], CROISSANT[1] - 10)
            d.line([f, tgt], fill=(255, 40, 40, 90), width=max(4, int(24 * z)))
            d.line([f, tgt], fill=(255, 210, 210), width=max(2, int(5 * z)))
        if 22.6 < t < 29.2:
            hx = cst["fx"]
            hy = cst["fy"] + (-985 + cst.get("head_dy", 0)) * sc * cst["squash"]
            draw_steam(d, cam, t, hx, hy, sc)

    # Bonk-Sterne
    if BONK < t < BONK + 0.7:
        R2 = world_pen(d, cam)
        for k in range(4):
            a = (t - BONK) * 6 + k * math.pi / 2
            x, y = 340 + 140 * math.cos(a), 380 + 40 * math.sin(a)
            R2.text(x, y, "*", F_BLACK, 70, NEON_Y, stroke=6)
    return img


@lru_cache(maxsize=1)
def freeze_base():
    return interior_frame(FREEZE)


def render_frame(i):
    t = story_time(i / FPS)
    if t < 5.0:
        return S1.render_frame(i)
    if t >= FREEZE:
        base = freeze_base().copy()
        k = ease_out((t - FREEZE) / 0.25)
        arr = np.asarray(base, dtype=np.float32)
        grey = arr.mean(axis=2, keepdims=True)
        arr = arr * (1 - 0.65 * k) + grey * 0.65 * k
        arr = arr * (1 - k + k * vignette())
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        # Sticker
        ks = ease_back((t - FREEZE - 0.25) / 0.25, 2.0)
        if ks > 0:
            tile = Image.new("RGBA", (760, 260), (0, 0, 0, 0))
            td = ImageDraw.Draw(tile)
            td.rounded_rectangle((20, 20, 740, 240), 30, fill=NEON_Y, outline=INK, width=12)
            td.text((380, 130), "FEHLT: 2,48 €", font=font(F_BLACK, 78), fill=INK, anchor="mm")
            tile = tile.rotate(-7, resample=Image.BICUBIC, expand=True)
            sz = (max(1, int(tile.width * ks)), max(1, int(tile.height * ks)))
            tile = tile.resize(sz, Image.BICUBIC)
            img.paste(tile, (int(W / 2 - sz[0] / 2), int(380 - sz[1] / 2)), tile)
        caption(img, t)
        return img.tobytes()
    img = interior_frame(t)
    if 21.6 <= t < 29.2:
        for (t0, x, y, title, body) in POPUPS:
            draw_popup(img, x, y, title, body, ease_back((t - t0) / 0.18, 2.0))
    if 21.6 <= t < 21.68:   # Blitz beim Crash-Zoom
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), 0.6)
    caption(img, t)
    return img.tobytes()


def init():
    S1.init()
    load_voices()
    CAPS.clear()
    for lid in CUE:
        for t0, t1, c in caption_chunks(lid):
            CAPS.append((t0, t1, c, lid))


# ======================================================================================
# Ton
# ======================================================================================
def build_audio(path):
    n = int(STORY_DUR * SR)
    tt = np.arange(n) / SR
    sfx = np.zeros(n)
    rng = np.random.default_rng(42)

    def at(t0, sig, gain=1.0):
        i0 = int(t0 * SR)
        if i0 >= n:
            return
        m = min(len(sig), n - i0)
        sfx[i0:i0 + m] += gain * sig[:m]

    def seg(d):
        return np.arange(int(d * SR)) / SR

    def lp(x, a):
        y = np.empty_like(x)
        acc = 0.0
        for k in range(len(x)):
            acc += a * (x[k] - acc)
            y[k] = acc
        return y

    def noise(d):
        return rng.standard_normal(int(d * SR))

    def thump(f0=80, f1=35, d=0.45, dec=7):
        s = seg(d)
        ph = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-s * 25)) / SR
        return np.sin(ph) * np.exp(-s * dec)

    def metal(fs, d=0.6, dec=6):
        s = seg(d)
        return sum(np.sin(2 * np.pi * f * s) * np.exp(-s * dec * (1 + k * 0.6)) / (k + 1)
                   for k, f in enumerate(fs))

    def hiss(d, a=0.6):
        x = noise(d)
        return (x - lp(x, 0.25)) * a

    def sweep(f0, f1, d, kind="sin"):
        s = seg(d)
        f = f0 * (f1 / f0) ** (s / d)
        ph = 2 * np.pi * np.cumsum(f) / SR
        return np.sin(ph) if kind == "sin" else np.sign(np.sin(ph))

    # Szene 1 übernehmen
    tmp = BUILD / "_s1.wav"
    S1.make_sfx(tmp)
    s1 = read_wav(tmp)
    at(0, s1 * 0.9)

    # Raumton + Uhr (ab 5 s)
    room = lp(noise(STORY_DUR - 5), 0.02) * 0.6
    at(5.0, room * np.minimum(1, seg(STORY_DUR - 5) / 0.3))
    for tc in np.arange(5.5, FREEZE, 1.0):
        at(tc, metal([3100], 0.05, 80), 0.08)

    # Szene 2
    for s in STOMPS:
        at(s, thump(), 0.9)
        at(s, metal([520, 780, 1210], 0.4, 9), 0.25)
        at(s + 0.05, hiss(0.25) * np.exp(-seg(0.25) * 10), 0.35)
    at(6.47, metal([2400, 3100, 3700, 4500], 0.6, 7), 0.15)           # Geschirr klirrt
    at(BONK, thump(320, 140, 0.3, 14), 0.9)                            # BONK
    at(BONK, metal([900, 1350], 0.4, 10), 0.3)
    at(6.85, sweep(180, 420, 0.4, "sq") * np.exp(-seg(0.4) * 3), 0.12)  # Servo, Brust raus
    at(7.55, metal([2000], 0.06, 60), 0.6)                             # Klick
    at(7.55, sweep(300, 900, 0.2, "sq") * 0.5, 0.12)
    s = seg(1.3)
    at(7.65, (np.sin(2 * np.pi * 1800 * s) + np.sin(2 * np.pi * 1807 * s)) * 0.5 *
       np.minimum(1, s / 0.05) * np.minimum(1, (1.3 - s) / 0.1), 0.12)  # Laser-Summen
    tc = CUE["cyborg1"] + 0.70 * vdur("cyborg1")
    at(tc - 0.1, metal([1568, 2349, 3136], 0.6, 6), 0.3)              # Chip-"Bling"

    # Szene 3
    for k in range(int((15.9 - 13.9) / 0.8) + 1):                     # Kaugummi-Schmatzen
        x = noise(0.12)
        at(13.95 + k * 0.8, lp(x, 0.3) * np.exp(-seg(0.12) * 30), 0.35)
        at(14.35 + k * 0.8, lp(noise(0.08), 0.4) * np.exp(-seg(0.08) * 40), 0.25)
    for tp in (15.3, 15.6):
        at(tp, metal([3400, 5200], 0.05, 90), 0.5)
        at(tp, thump(400, 200, 0.06, 60), 0.4)
    at(15.9, sweep(220, 900, 0.5) * 0.4 * np.minimum(1, seg(0.5) / 0.1), 0.25)  # Blase dehnt sich
    at(16.45, noise(0.08) * np.exp(-seg(0.08) * 50), 0.8)                       # PLOPP
    at(16.45, thump(200, 80, 0.15, 25), 0.6)

    # Szene 4
    w = noise(0.35)
    at(21.45, lp(w, 0.2) * np.sin(np.pi * seg(0.35) / 0.35) * 1.5, 0.7)  # Crash-Zoom-Whoosh
    err = np.concatenate([sweep(784, 784, 0.14, "sq") * 0.6, np.zeros(int(0.03 * SR)),
                          sweep(523, 523, 0.38, "sq") * 0.6 * np.exp(-seg(0.38) * 4)])
    at(21.85, lp(err, 0.25), 0.55)                                      # generischer Fehlerton
    for k, (t0, *_r) in enumerate(POPUPS):
        at(t0, sweep(700 * 1.06 ** k, 350 * 1.06 ** k, 0.12) * np.exp(-seg(0.12) * 12), 0.4)
        at(t0 + 0.02, lp(sweep(659 * 1.06 ** k, 659 * 1.06 ** k, 0.18, "sq"), 0.2) * np.exp(-seg(0.18) * 10), 0.2)
    st = hiss(6.2, 0.9)
    s = seg(6.2)
    stenv = (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 0.9 * s))) * np.minimum(1, s / 0.2) * np.minimum(1, (6.2 - s) / 0.4)
    at(22.6, st * stenv, 0.35)                                          # Dampf
    for k in range(40):                                                  # Funken
        at(23.0 + rng.uniform(0, 5.8), noise(0.015) * np.exp(-seg(0.015) * 200), 0.25)

    # Szene 5
    s = seg(0.8)
    at(29.25, lp(noise(0.8), 0.08) * np.exp(-s * 2) * 1.6, 0.5)         # Hydraulik-Seufzer
    at(29.25, np.sin(2 * np.pi * np.cumsum(120 - 60 * s / 0.8) / SR) * np.exp(-s * 2), 0.35)
    at(30.0, hiss(0.6) * np.exp(-seg(0.6) * 5), 0.7)                    # Pssscht
    s = seg(0.55)
    at(30.05, np.sign(np.sin(2 * np.pi * np.cumsum(90 + 30 * np.sin(s * 40)) / SR)) * 0.3 *
       np.exp(-s * 3), 0.25)                                            # Knarren
    at(30.9, metal([2637, 3951, 5274], 1.0, 4), 0.35)                   # TING
    at(31.5, lp(noise(0.4), 0.15) * np.sin(np.pi * seg(0.4) / 0.4), 0.6)  # Umdrehen
    s = seg(1.7)
    rat = noise(1.7) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 11 * s)))
    at(31.9, lp(rat, 0.5) * 0.6, 0.45)                                  # Rasseln
    for k in range(18):
        at(31.9 + k * 0.09, metal([rng.uniform(800, 1600)], 0.1, 30), 0.12)
    for t0 in (32.55, 32.9):                                            # zwei Münzen
        land = t0 + 0.55
        at(land, metal([4100, 5600, 7300], 0.5, 9), 0.4)
        at(land + 0.12, metal([4100, 5600, 7300], 0.3, 12), 0.2)
        at(land + 0.2, metal([4300, 5900], 0.2, 16), 0.1)

    # Szene 6
    at(FREEZE - 0.05, sweep(1400, 250, 0.3) * 0.5 + lp(noise(0.3), 0.3) * 0.5, 0.5)  # Record-Scratch
    t0 = FREEZE + 0.15
    for k, (f, d) in enumerate(((233.1, 0.32), (220.0, 0.32), (207.7, 0.32), (196.0, 1.0))):
        s = seg(d)
        vib = 1 + (0.012 * np.sin(2 * np.pi * 5.5 * s) * np.minimum(1, s / 0.3) if k == 3 else 0)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        bright = np.sin(np.pi * np.clip(s / d, 0, 1)) ** 0.7
        tone = sum(np.sin(h * ph) * (bright ** (h * 0.5)) / h for h in range(1, 9))
        envl = np.minimum(1, s / 0.03) * np.minimum(1, (d - s) / 0.06)
        at(t0, tone * envl * 0.6, 0.7)
        t0 += d + 0.02

    # Stimmen + Ducking
    vox = np.zeros(n)
    for lid, c in CUE.items():
        x = VOX[lid]
        i0 = int(c * SR)
        m = min(len(x), n - i0)
        vox[i0:i0 + m] += x[:m] * (1.0 if lid.startswith("oma") else 1.15)
    envv = np.abs(vox)
    k = int(0.15 * SR)
    duck = np.convolve(envv, np.ones(k) / k, mode="same")
    duck = 1 - 0.55 * np.clip(duck / 0.05, 0, 1)
    mix = vox + sfx * 0.55 * duck
    keep = np.ones(n, dtype=bool)          # gleiche Schnitte wie im Bild, mit 10-ms-Blende
    for a, b in CUTS:
        i0, i1 = int(a * SR), int(b * SR)
        f = int(0.01 * SR)
        mix[i0 - f:i0] *= np.linspace(1, 0, f)
        mix[i1:i1 + f] *= np.linspace(0, 1, f)
        keep[i0:i1] = False
    mix = mix[keep]
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.95
    raw = BUILD / "_mix_raw.wav"
    with wave.open(str(raw), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mix * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), str(path)], check=True)


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        init()
        out = BUILD / "stills"
        out.mkdir(exist_ok=True)
        for s in sys.argv[2:]:
            i = int(float(s) * FPS)
            Image.frombytes("RGB", (W, H), render_frame(i)).save(out / f"f_{float(s):05.2f}.png")
        print("stills ->", out)
        return
    load_voices()
    audio = BUILD / "film_audio.wav"
    build_audio(audio)
    out = BUILD / "baecker2099.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(audio), "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
           "-t", f"{DUR:.3f}", str(out)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(os.cpu_count(), initializer=init) as pool:
        for i, buf in enumerate(pool.imap(render_frame, range(NFRAMES), chunksize=4)):
            ff.stdin.write(buf)
            if i % 150 == 0:
                print(f"frame {i}/{NFRAMES}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("done", out)


if __name__ == "__main__":
    main()
