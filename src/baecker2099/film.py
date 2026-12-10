"""Der Bäcker im Jahr 2099 – kompletter Film (Szene 1-6), 1080x1920, 30 fps, 36 s.

Alles wird per Code gezeichnet (nur die Stimmen kommen von ElevenLabs, siehe voices.py).
Szene 1 kommt aus scene1.py, Szene 2-6 spielen im Innenraum der Bäckerei.

Look:
  * Vektor-Figuren in lokalen Koordinaten, über einen "Pen" (Welt -> Bildschirm inkl. Zoom)
    skaliert -> scharfe Outlines auch in Großaufnahmen.
  * Cel-Shading: jede Fläche bekommt automatisch einen harten Schatten unten rechts und eine
    Glanzkante oben links (Masken-Verschiebung, Licht kommt immer von oben links).
  * Tiefenunschärfe auf dem Raum in Nahaufnahmen, Bloom auf hellen Flächen (Visier, Neon,
    Laser), Farb-/Licht-Grading mit Vignette, Filmkorn.
  * Speedlines, Impact-Frame, Comic-Lautschrift, Staubwolken, Dampf, Funken.

  python3 voices.py                    # Dialogspuren -> build/baecker2099/voice/
  python3 film.py                      # -> build/baecker2099/baecker2099.mp4
  python3 film.py preview 6 9 15 ...   # Standbilder (Filmzeit)
"""
import math
import os
import random
import subprocess
import sys
import wave
from functools import lru_cache
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

import scene1 as S1
from scene1 import (CYB_RED, F_BLACK, F_BOLD, F_HAND, INK, NEON_C, NEON_M, NEON_Y, OUT, W, H, FPS,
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


# ---- Farben (Stil-Bibel, siehe PRODUKTION.md) ------------------------------------------
METAL = (104, 112, 134)
METAL_D = (62, 66, 86)
METAL_L = (156, 166, 188)
HAZ = (255, 196, 40)
BRONZE = (196, 132, 70)
SKIN = (246, 200, 166)
SKIN_D = (222, 164, 134)
HAIR = (190, 178, 220)
HAIR_D = (150, 138, 190)
BLOUSE = (244, 150, 178)
ROSE = (214, 60, 100)
LEAF = (80, 170, 100)
APRON = (140, 196, 238)
WALL = (252, 234, 206)
WOOD = (158, 98, 56)
WOOD_D = (112, 66, 36)
FLOOR_A = (190, 140, 96)
FLOOR_B = (236, 204, 156)
PIG = (255, 150, 190)
GLASS = (200, 236, 250)
SHADOW_TINT = (70, 40, 120)

# ---- Zeitplan (Erzählzeit, Sekunden) --------------------------------------------------
CUE = {"cyborg1": 8.70, "oma1": 16.50, "cyborg2": 22.40, "oma2": 33.95}
FREEZE = 36.50

CAPTIONS = {
    "cyborg1": ["Ein Croissant.", "Ich zahle mit meinem", "implantierten", "Quanten-Krypto-Chip."],
    "oma1": ["Nehmen wir nicht.", "Nur Bares", "ist Wahres,", "junger Mann."],
    "cyborg2": ["System-Fehler…", "Bar-Bar-Bargeld…", "existiert…", "nicht mehr…"],
    "oma2": ["Fehlen noch", "2 Euro 48."],
}

# Welt-Layout Innenraum (Einheiten = Pixel in der Totalen, Zoom 1)
FLOOR_Y = 1380
CEIL_Y = 300
COUNTER = (560, 1130, 1110, 1460)
OMA_X, OMA_Y = 800, 1130
CROISSANT = (690, 1275)
SIGN = (575, 950, 765, 1130)
CARD_REST = (870, 1121)
CYB_SC = 1.05
STOMPS = (5.25, 5.85, 6.45)
BONK = 6.62


def shade_col(c):
    return tuple(int(c[i] * 0.68 + SHADOW_TINT[i] * 0.12) for i in range(3))


def light_col(c):
    return tuple(int(c[i] + (255 - c[i]) * 0.55) for i in range(3))


# ======================================================================================
# Pen: lokale Koordinaten -> Bildschirm, mit automatischem Cel-Shading
# ======================================================================================
class Pen:
    def __init__(self, img, ox, oy, sx, sy=None, shade=True):
        self.img = img
        self.d = ImageDraw.Draw(img, "RGBA")
        self.ox, self.oy, self.sx = ox, oy, sx
        self.sy = sx if sy is None else sy
        self.k = abs(sx)
        self.shade = shade

    def p(self, x, y):
        return (self.ox + self.sx * x, self.oy + self.sy * y)

    def box(self, x0, y0, x1, y1):
        a, b = self.p(x0, y0), self.p(x1, y1)
        return (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))

    def w(self, base=OUT):
        return max(1, int(round(base * self.k ** 0.6)))

    def _cel(self, bb, maskfn, fill, strength=1.0):
        """Schatten unten rechts + Glanzkante oben links über eine verschobene Formmaske."""
        if not self.shade or len(fill) != 3:
            return
        bw, bh = bb[2] - bb[0], bb[3] - bb[1]
        mn = min(bw, bh)
        if mn < 14 or bw * bh > 2.2e6:
            return
        x0, y0 = int(bb[0]) - 2, int(bb[1]) - 2
        w, h = int(bw) + 6, int(bh) + 6
        if x0 > W or y0 > H or x0 + w < 0 or y0 + h < 0:
            return
        m = Image.new("L", (w, h), 0)
        maskfn(ImageDraw.Draw(m), -x0, -y0)
        k = int(max(3, min(70, 0.17 * mn * strength)))
        sh = Image.new("L", (w, h), 0)
        sh.paste(m, (-k, -k))
        self.img.paste(shade_col(fill), (x0, y0), ImageChops.subtract(m, sh))
        kh = max(2, int(k * 0.32))
        hi = Image.new("L", (w, h), 0)
        hi.paste(m, (kh, kh))
        self.img.paste(light_col(fill), (x0, y0), ImageChops.subtract(m, hi).point(lambda v: v * 50 // 100))

    def rect(self, b, fill, r=0, ow=OUT, outline=INK, cel=1.0):
        bb = self.box(*b)
        if bb[2] - bb[0] < 1 or bb[3] - bb[1] < 1:
            return
        rr = max(0, min(r * self.k, (bb[2] - bb[0]) / 2 - 0.5, (bb[3] - bb[1]) / 2 - 0.5))
        self.d.rounded_rectangle(bb, rr, fill=fill)
        if cel:
            self._cel(bb, lambda md, dx, dy: md.rounded_rectangle(
                (bb[0] + dx, bb[1] + dy, bb[2] + dx, bb[3] + dy), rr, fill=255), fill, cel)
        if ow:
            self.d.rounded_rectangle(bb, rr, outline=outline, width=self.w(ow))

    def ell(self, b, fill, ow=OUT, outline=INK, cel=1.0):
        bb = self.box(*b)
        if bb[2] - bb[0] < 1 or bb[3] - bb[1] < 1:
            return
        self.d.ellipse(bb, fill=fill)
        if cel:
            self._cel(bb, lambda md, dx, dy: md.ellipse(
                (bb[0] + dx, bb[1] + dy, bb[2] + dx, bb[3] + dy), fill=255), fill, cel)
        if ow:
            self.d.ellipse(bb, outline=outline, width=self.w(ow))

    def circ(self, x, y, r, fill, ow=OUT, outline=INK, cel=1.0):
        self.ell((x - r, y - r, x + r, y + r), fill, ow, outline, cel)

    def poly(self, pts, fill, ow=OUT, outline=INK, cel=1.0):
        P = [self.p(*q) for q in pts]
        self.d.polygon(P, fill=fill)
        if cel:
            xs, ys = [q[0] for q in P], [q[1] for q in P]
            self._cel((min(xs), min(ys), max(xs), max(ys)),
                      lambda md, dx, dy: md.polygon([(q[0] + dx, q[1] + dy) for q in P], fill=255), fill, cel)
        if ow:
            self.d.polygon(P, outline=outline, width=self.w(ow))

    def line(self, pts, fill, width):
        self.d.line([self.p(*q) for q in pts], fill=fill, width=max(1, int(width * self.k)), joint="curve")

    def limb(self, pts, width, fill, ow=OUT, cel=1.0):
        wd = max(2, int(width * self.k))
        o = self.w(ow)
        P = [self.p(*q) for q in pts]

        def stroke(dd, dx, dy, ww, col):
            Q = [(q[0] + dx, q[1] + dy) for q in P]
            dd.line(Q, fill=col, width=ww, joint="curve")
            for q in Q:
                r = ww / 2
                dd.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=col)

        stroke(self.d, 0, 0, wd + 2 * o, INK)
        stroke(self.d, 0, 0, wd, fill)
        if cel:
            xs, ys = [q[0] for q in P], [q[1] for q in P]
            bb = (min(xs) - wd / 2, min(ys) - wd / 2, max(xs) + wd / 2, max(ys) + wd / 2)
            self._cel(bb, lambda md, dx, dy: stroke(md, dx, dy, wd, 255), fill, cel * 0.8)

    def text(self, x, y, s, fpath, size, fill, stroke=0, anchor="mm"):
        sz = max(4, int(size * self.k))
        self.d.text(self.p(x, y), s, font=font(fpath, sz), fill=fill, anchor=anchor,
                    stroke_width=int(stroke * self.k ** 0.6), stroke_fill=INK)


def world_pen(img, cam, shade=True):
    cx, cy, z = cam
    return Pen(img, W / 2 - cx * z, H / 2 - cy * z, z, shade=shade)


def local_pen(img, cam, fx, fy, sc, squash=1.0, flip=False):
    cx, cy, z = cam
    return Pen(img, W / 2 + (fx - cx) * z, H / 2 + (fy - cy) * z, sc * z, sc * z * squash * (-1 if flip else 1))


def ik(sh, target, l1, l2, bend=1):
    """2-Gelenk-IK: Ellbogen- und Handposition."""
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
        return np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768


VOX, ENV, CAPS = {}, {}, []


def load_voices():
    for lid in CUE:
        x = read_wav(VOICE / f"{lid}.wav")
        VOX[lid] = x
        hop = SR // FPS
        n = len(x) // hop + 1
        e = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
        ENV[lid] = np.clip(e / (np.percentile(e, 95) + 1e-9), 0, 1)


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
    cum = np.cumsum((e > 0.12).astype(float))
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


def cannon_times():
    d = vdur("cyborg1") or 4.6
    return CUE["cyborg1"] + 0.40 * d, CUE["cyborg1"] + 0.93 * d   # Verwandlung, Schuss


# ======================================================================================
# Figuren
# ======================================================================================
def draw_visor_face(R, mode, t, hy, st):
    vx0, vy0, vx1, vy1 = -104, -1040 + hy, 104, -972 + hy
    cy = (vy0 + vy1) / 2
    W2 = (255, 235, 235)
    if mode == "talk":
        e = st.get("talk", 0)
        for k in range(7):
            xx = vx0 + 22 + k * 27
            hh = 6 + 30 * e * (0.5 + 0.5 * math.sin(t * 40 + k * 1.7))
            R.rect((xx - 7, cy - hh / 2, xx + 7, cy + hh / 2), W2, ow=0, cel=0)
    elif mode == "heart":
        pul = 1 + 0.18 * math.sin(t * 22)
        for ex in (-48, 48):
            s = 15 * pul
            R.circ(ex - s * 0.55, cy - s * 0.35, s * 0.62, (255, 120, 200), ow=0, cel=0)
            R.circ(ex + s * 0.55, cy - s * 0.35, s * 0.62, (255, 120, 200), ow=0, cel=0)
            R.poly([(ex - s * 1.15, cy - s * 0.1), (ex + s * 1.15, cy - s * 0.1), (ex, cy + s * 1.2)],
                   (255, 120, 200), ow=0, cel=0)
    elif mode == "dizzy":
        for ex in (-48, 48):
            for k in range(14):
                a = t * 14 + k * 0.55
                r = 3 + k * 1.6
                R.circ(ex + r * math.cos(a), cy + r * math.sin(a) * 0.8, 3.2, W2, ow=0, cel=0)
    elif mode == "proud":
        for ex in (-48, 48):
            R.line([(ex - 20, cy + 8), (ex, cy - 12), (ex + 20, cy + 8)], W2, 7)
    elif mode == "angry":
        R.poly([(-80, cy - 14), (-18, cy + 2), (-18, cy + 14), (-80, cy + 6)], W2, ow=0, cel=0)
        R.poly([(80, cy - 14), (18, cy + 2), (18, cy + 14), (80, cy + 6)], W2, ow=0, cel=0)
    elif mode == "error":
        R.text(0, cy + 2, "404", F_BLACK, 44, W2)
    elif mode == "glitch":
        rnd = random.Random(int(t * 30))
        for k in range(4):
            yy = rnd.uniform(vy0 + 8, vy1 - 8)
            R.rect((vx0 + 10, yy - 3, vx1 - 10, yy + 3), rnd.choice([(255, 255, 255), NEON_C, (0, 0, 0)]),
                   ow=0, cel=0)
        R.text(rnd.uniform(-40, 40), cy, rnd.choice(["?!", "404", "ERR", "$?"]), F_BLACK, 34, W2)
    elif mode == "loading":
        for k in range(8):
            a = t * 9 + k * math.pi / 4
            R.circ(24 * math.cos(a), cy + 24 * math.sin(a), 6, (255, 255, 255, int(255 * (k + 1) / 8)),
                   ow=0, cel=0)
    elif mode == "sad":
        for ex in (-48, 48):
            R.line([(ex - 22, cy - 8), (ex + 22, cy - 8)], W2, 7)
            R.line([(ex, cy - 8), (ex, cy + 14)], W2, 7)
    elif mode == "question":
        R.text(0, cy + 2, "?", F_BLACK, 56, W2)
    elif mode == "dim":
        pass
    else:   # normal: bedrohlich schräge Augen
        R.poly([(-82, cy - 10), (-20, cy - 2), (-22, cy + 12), (-80, cy + 8)], W2, ow=0, cel=0)
        R.poly([(82, cy - 10), (20, cy - 2), (22, cy + 12), (80, cy + 8)], W2, ow=0, cel=0)
    if mode == "sad":   # Tränen (laufen im Kopfstand nach oben!)
        for ex in (-48, 48):
            for k in range(4):
                ph = (t * 1.6 + k * 0.25 + (0.5 if ex > 0 else 0)) % 1
                R.circ(ex + 6 * math.sin(k * 2.1), vy1 + 20 + ph * 140, 11 * (1 - ph * 0.4), (90, 200, 255),
                       ow=4, cel=0)


def draw_cyborg(R, st, t):
    """Lokale Koordinaten: Ursprung zwischen den Füßen, y negativ = oben. Höhe ~1090."""
    hy = st.get("head_dy", 0)
    for sgn in (-1, 1):   # Beine
        def X(a, b):
            return (a, b) if sgn > 0 else (-b, -a)
        a0, a1 = X(60, 175)
        R.rect((a0, -470, a1, -330), METAL_L, r=20)
        b0, b1 = X(55, 185)
        R.rect((b0, -340, b1, -80), METAL, r=22)
        k0, k1 = X(40, 200)
        R.rect((k0, -400, k1, -300), METAL_D, r=34)
        R.circ(sgn * 120, -350, 20, METAL_L, ow=6)
        f0, f1 = X(25, 225)
        R.rect((f0, -95, f1, 0), METAL_D, r=28)
        for kx in range(4):
            xx = f0 + 25 + kx * (f1 - f0 - 50) / 3
            R.rect((xx - 10, -18, xx + 10, 0), INK, ow=0, cel=0)
    R.rect((-220, -520, 220, -430), METAL_D, r=24)
    belt = (255, 60, 60) if st["visor_mode"] != "dim" else (120, 30, 30)
    R.rect((-200, -490, 200, -462), belt, r=10, ow=6, cel=0)
    R.rect((-290, -905, 290, -480), METAL, r=90)   # Torso
    R.poly([(-210, -600), (210, -600), (170, -500), (-170, -500)], METAL_L)
    cav = (-170, -840, 170, -575)
    opn = st["plate"]
    if opn > 0.02:   # Brustklappe offen: Häkeldeckchen + Sparschwein
        R.rect(cav, (40, 28, 44), r=20, cel=0)
        R.ell((-125, -640, 125, -590), (255, 255, 255), ow=6)
        for k in range(9):
            R.circ(-125 + 250 * k / 8, -598, 13, (255, 255, 255), ow=4, cel=0)
        draw_pig(R, 0, -690, 1.0, t, st.get("pig_blink", 0))
        if st.get("pig_glow", 0) > 0:
            R.rect((-160, -830, 160, -585), (255, 120, 200, int(70 * st["pig_glow"])), r=20, ow=0, cel=0)
        ang = opn * math.radians(105)
        xe = -170 + 340 * math.cos(ang)
        sk = 40 * math.sin(ang)
        R.poly([(-170, -840), (xe, -840 - sk), (xe, -575 + sk), (-170, -575)],
               METAL_L if math.cos(ang) > 0 else METAL_D)
    else:
        R.rect(cav, METAL_L, r=22)
        for (rx, ry) in ((-142, -812), (142, -812), (-142, -603), (142, -603)):
            R.circ(rx, ry, 11, METAL_D, ow=4, cel=0)
        R.rect((-182, -790, -162, -730), METAL_D, ow=4, cel=0)
        R.rect((-182, -680, -162, -620), METAL_D, ow=4, cel=0)
        R.rect((-60, -700, 60, -680), METAL_D, r=8, ow=5, cel=0)
    for side in (-1, 1):   # Arme
        sh = (side * 310, -840)
        hand = st["hand_r"] if side > 0 else st["hand_l"]
        el, hd = ik(sh, hand, 240, 235, bend=side)
        R.limb([sh, el], 70, METAL_L)
        R.line([(sh[0] + 25, sh[1] + 40), (el[0] + 25, el[1])], (210, 214, 224), 12)   # Hydraulik
        if side > 0 and st.get("cannon", 0) > 0.02:
            draw_cannon(R, el, hd, st["cannon"], st, t)
        else:
            R.limb([el, hd], 120, METAL)
            R.circ(el[0], el[1], 46, METAL_D, ow=7)
            R.circ(hd[0], hd[1], 64, METAL_D)
            for k in range(3):
                a = math.atan2(hd[1] - el[1], hd[0] - el[0]) + (k - 1) * 0.55
                R.circ(hd[0] + 52 * math.cos(a), hd[1] + 52 * math.sin(a), 22, METAL_D, ow=6)
        x0, x1 = (185, 425) if side > 0 else (-425, -185)   # Schulterpanzer mit Warnstreifen
        R.rect((x0, -955, x1, -760), METAL_D, r=70)
        bx0 = 215 if side > 0 else -395
        R.rect((bx0, -925, bx0 + 180, -885), HAZ, r=8, ow=6, cel=0)
        for k in range(4):
            xx = bx0 + 18 + k * 44
            R.poly([(xx, -885), (xx + 18, -925), (xx + 34, -925), (xx + 16, -885)], INK, ow=0, cel=0)
        if side > 0 and st.get("laser", 0) > 0:
            dx, dy = st["laser_dir"]
            L = 70 * st["laser"]
            R.limb([hd, (hd[0] + dx * L, hd[1] + dy * L)], 26, METAL_L, ow=6)
            st["_finger"] = (hd[0] + dx * (L + 10), hd[1] + dy * (L + 10))
    # Kopf (winzig)
    R.rect((-55, -935 + hy, 55, -890), METAL_D, r=10)
    R.rect((-128, -1095 + hy, 128, -915 + hy), METAL_L, r=46)
    R.rect((-70, -950 + hy, 70, -925 + hy), METAL, r=8, ow=5, cel=0)
    for k in range(4):
        R.line([(-45 + k * 30, -947 + hy), (-45 + k * 30, -928 + hy)], INK, 4)
    for side in (-1, 1):   # Ohr-Ventilräder
        R.rect((side * 128 - (0 if side > 0 else 26), -1010 + hy, side * 128 + (26 if side > 0 else 0), -975 + hy),
               METAL_D, ow=6, cel=0)
        wx, wy = side * 170, -992 + hy
        spin = st.get("valve_spin", 0)
        R.circ(wx, wy, 30, BRONZE, ow=7)
        for k in range(3):
            a = spin + k * math.pi / 3
            R.line([(wx - 26 * math.cos(a), wy - 26 * math.sin(a)), (wx + 26 * math.cos(a), wy + 26 * math.sin(a))],
                   INK, 5)
        R.circ(wx, wy, 8, INK, ow=0, cel=0)
    vb = st["visor"]   # Visier mit Glow + Emotion
    vx0, vy0, vx1, vy1 = -104, -1040 + hy, 104, -972 + hy
    base = (int(lerp(90, 255, vb)), int(lerp(10, 36, vb)), int(lerp(15, 48, vb)))
    if vb > 0.3:
        for k, a in ((44, 45), (26, 80)):
            R.rect((vx0 - k, vy0 - k, vx1 + k, vy1 + k), CYB_RED + (int(a * vb),), r=30 + k, ow=0, cel=0)
    R.rect((vx0, vy0, vx1, vy1), base, r=28, cel=0)
    draw_visor_face(R, st["visor_mode"], t, hy, st)
    R.rect((vx0 + 16, vy0 + 9, vx0 + 56, vy0 + 17), (255, 190, 190, 170), r=4, ow=0, cel=0)
    ch = st.get("chip", 0)
    if ch > 0:
        R.circ(-80, -1068 + hy, 36, (60, 160, 255, int(120 * ch)), ow=0, cel=0)
    R.circ(-80, -1068 + hy, 13, (80, 180, 255) if ch > 0 else (40, 80, 140), ow=5, cel=0)


def draw_cannon(R, el, hd, can, st, t):
    """Unterarm verwandelt sich in eine riesige Karten-Kanone."""
    ux, uy = hd[0] - el[0], hd[1] - el[1]
    L0 = math.hypot(ux, uy) or 1
    ux, uy = ux / L0, uy / L0
    nx, ny = -uy, ux
    L = L0 + 140 * can
    hw = 60 + 45 * can
    rec = st.get("recoil", 0)
    bx, by = el[0] - ux * 30 * rec, el[1] - uy * 30 * rec

    def P(a, b):
        return (bx + ux * a + nx * b, by + uy * a + ny * b)

    R.poly([P(-30, -hw), P(L, -hw), P(L, hw), P(-30, hw)], METAL_D)
    R.poly([P(20, -hw + 12), P(L - 40, -hw + 12), P(L - 40, -hw + 36), P(20, -hw + 36)], HAZ, ow=5, cel=0)
    for k in range(4):
        R.poly([P(30 + k * 40, -hw + 12), P(46 + k * 40, -hw + 12), P(30 + k * 40, -hw + 36),
                P(14 + k * 40, -hw + 36)], INK, ow=0, cel=0)
    mx, my = P(L, 0)
    chg = st.get("charge", 0)
    if chg > 0:
        g = chg * (0.7 + 0.3 * math.sin(t * 50))
        R.circ(mx, my, 80 + 50 * g, (80, 220, 255, int(90 * g)), ow=0, cel=0)
    R.circ(mx, my, hw * 0.9, METAL)
    R.rect((mx - 40, my - 8, mx + 40, my + 8), INK, r=4, ow=0, cel=0)   # Kartenschlitz
    if chg > 0:
        R.circ(mx, my, hw * 0.55, (140, 240, 255, int(220 * chg)), ow=0, cel=0)
    st["_muzzle"] = (mx, my, ux, uy)


def draw_pig(R, x, y, s, t, blink=0):
    R.ell((x - 95 * s, y - 70 * s, x + 95 * s, y + 70 * s), PIG)
    R.poly([(x - 60 * s, y - 55 * s), (x - 40 * s, y - 100 * s), (x - 20 * s, y - 62 * s)], PIG, ow=6)
    R.poly([(x + 20 * s, y - 62 * s), (x + 40 * s, y - 100 * s), (x + 60 * s, y - 55 * s)], PIG, ow=6)
    R.ell((x + 55 * s, y - 15 * s, x + 120 * s, y + 35 * s), (255, 175, 205), ow=7)
    R.circ(x + 78 * s, y + 10 * s, 6 * s, INK, ow=0, cel=0)
    R.circ(x + 98 * s, y + 10 * s, 6 * s, INK, ow=0, cel=0)
    for ex in (x - 5 * s, x + 35 * s):
        R.circ(ex, y - 20 * s, 10 * s, INK, ow=0, cel=0)
        R.circ(ex + 3 * s, y - 24 * s, 4 * s if not blink else 6 * s, (255, 255, 255), ow=0, cel=0)
    R.rect((x - 35 * s, y - 72 * s, x + 5 * s, y - 62 * s), INK, ow=0, cel=0)
    for fx, fy in ((-50, 20), (-20, 40), (-60, -15)):
        R.circ(x + fx * s, y + fy * s, 9 * s, (255, 255, 255), ow=3, cel=0)


ROSES = [(-150, -250), (-80, -300), (130, -280), (160, -170), (-165, -140), (150, -60), (-150, -30),
         (175, 60), (-170, 80)]


def draw_oma_body(R, st, t):
    """Lokal: Ursprung = Thekenoberkante unter der Oma, y negativ = oben."""
    R.rect((-215, -345, 215, 200), BLOUSE, r=120)   # rundlicher Oberkörper, Rosenbluse
    for (dx, dy) in ROSES:
        R.ell((dx - 12, dy + 8, dx + 14, dy + 22), LEAF, ow=4, cel=0)
        R.circ(dx, dy, 19, ROSE, ow=5, cel=0)
        R.line([(dx - 8, dy - 2), (dx + 2, dy - 9), (dx + 8, dy + 2)], (255, 160, 190), 4)
    R.poly([(-75, -345), (0, -300), (-20, -275), (-95, -320)], (255, 255, 255), ow=6, cel=0)
    R.poly([(75, -345), (0, -300), (20, -275), (95, -320)], (255, 255, 255), ow=6, cel=0)
    R.rect((-150, -265, 150, 200), APRON, r=30)   # Schürze mit Spitze
    for k in range(9):
        R.circ(-140 + k * 35, -265, 15, (255, 255, 255), ow=4, cel=0)
    for side in (-1, 1):
        for k in range(6):
            R.circ(side * 150, -235 + k * 45, 12, (255, 255, 255), ow=4, cel=0)
        R.limb([(side * 120, -265), (side * 80, -340)], 26, APRON, ow=6, cel=0)
    R.rect((-40, -385, 40, -330), SKIN, r=10, cel=0)
    for k in range(10):   # Dauerwelle hinten
        a = math.radians(155 + k * 25)
        R.circ(140 * math.cos(a), -490 + 120 * math.sin(a), 64, HAIR_D, ow=8)
    R.ell((-128, -590, 128, -335), SKIN)   # Kopf + Doppelkinn
    R.ell((-90, -390, 90, -318), SKIN, ow=8)
    R.line([(-55, -352), (0, -342), (55, -352)], SKIN_D, 6)
    for side in (-1, 1):
        R.ell((side * 126 - 24, -490, side * 126 + 24, -425), SKIN, ow=7)
        R.circ(side * 130, -413, 14, (255, 255, 255), ow=5)
    for k in range(8):   # Dauerwelle vorne mit Locken-Kringeln
        a = math.radians(190 + k * 23)
        cx, cy = 118 * math.cos(a), -500 + 98 * math.sin(a)
        R.circ(cx, cy, 52, HAIR, ow=8)
    R.circ(0, -612, 56, HAIR, ow=8)
    for side in (-1, 1):
        R.ell((side * 78 - 30, -432, side * 78 + 30, -400), (250, 140, 150), ow=0, cel=0)
    over = st.get("over", 0)   # Augen mit schweren Lidern + Tränensäcken
    lid = st.get("lid", 0.6)
    for side in (-1, 1):
        ex, ey = side * 48, -478
        R.ell((ex - 26, ey - 18, ex + 26, ey + 18), (255, 255, 255), ow=6, cel=0)
        R.circ(ex + st.get("look_x", 0) * 9, ey + 5 - 10 * over + st.get("look_y", 0) * 8, 10, INK, ow=0, cel=0)
        if lid > 0.02:
            R.rect((ex - 28, ey - 21, ex + 28, ey - 21 + 38 * lid), SKIN_D, ow=0, cel=0)
            R.line([(ex - 28, ey - 21 + 38 * lid), (ex + 28, ey - 19 + 38 * lid)], INK, 6)
        R.line([(ex - 20, ey + 24), (ex, ey + 30), (ex + 20, ey + 24)], SKIN_D, 5)
        R.line([(ex - 28, ey - 40 - 20 * over), (ex + 26, ey - 44 - 20 * over + side * 4)], HAIR_D, 10)
    gy = -472 + 28 * over   # Brille rutscht beim Über-die-Brille-Schauen
    for side in (-1, 1):
        R.circ(side * 50, gy, 43, GLASS + (80,), ow=7, cel=0)
        R.line([(side * 50 - 22, gy - 20), (side * 50 - 6, gy - 30)], (255, 255, 255), 5)
    R.line([(-8, gy - 4), (8, gy - 4)], INK, 7)
    for side in (-1, 1):
        R.line([(side * 92, gy - 6), (side * 124, gy - 18)], INK, 6)
    R.ell((-24, -462 + 10 * over, 24, -410 + 10 * over), SKIN_D, ow=7)   # Knollennase
    talk = st.get("talk", 0)
    chew = st.get("chew", 0)
    mx = 10 * math.sin(chew * 2 * math.pi)
    mh = 5 + 8 * (0.5 + 0.5 * math.sin(chew * 4 * math.pi)) * (1 if chew else 0) + 38 * talk
    R.ell((mx - 32, -384 - mh / 2, mx + 32, -384 + mh / 2), (150, 40, 60), ow=7, cel=0)
    if talk < 0.1:   # Schmollfalten
        R.line([(mx - 36, -380), (mx - 44, -372)], INK, 5)
        R.line([(mx + 36, -380), (mx + 44, -372)], INK, 5)
    bub = st.get("bubble", 0)
    if bub > 0:
        rr = 15 + 140 * bub
        R.circ(mx, -378, rr, (255, 140, 200))
        R.ell((mx - rr * 0.55, -378 - rr * 0.6, mx - rr * 0.15, -378 - rr * 0.3), (255, 220, 240), ow=0, cel=0)
    splat = st.get("splat", 0)
    if splat > 0:
        for (sx, sy, sr) in ((-70, -478, 32), (60, -505, 28), (0, -400, 36), (-30, -548, 22), (85, -425, 24),
                             (40, -470, 18)):
            R.circ(sx, sy, sr * splat, (255, 140, 200), ow=6, cel=0)


def draw_oma_arms(R, st, t):
    for side in (-1, 1):
        sh = (side * 165, -290)
        hand = st["hand_l"] if side < 0 else st["hand_r"]
        el, hd = ik(sh, hand, 150, 150, bend=-side)
        R.limb([sh, el], 80, BLOUSE)
        R.limb([el, hd], 56, SKIN)
        R.circ(hd[0], hd[1], 34, SKIN)
        if side < 0 and st.get("point", 0):
            R.limb([hd, (hd[0] + 30, hd[1] + 32)], 18, SKIN, ow=6, cel=0)


# ======================================================================================
# Innenraum
# ======================================================================================
def draw_room(img, cam, t, lamp_swing=0.0):
    R = world_pen(img, cam)
    R.rect((-400, -400, 1500, CEIL_Y), WOOD_D, ow=0, cel=0)
    for bx in (-200, 160, 520, 880, 1240):
        R.rect((bx, CEIL_Y - 60, bx + 70, CEIL_Y + 10), WOOD)
    R.rect((-400, CEIL_Y - 10, 1500, CEIL_Y + 25), WOOD, cel=0)
    R.rect((-400, CEIL_Y + 25, 1500, FLOOR_Y), WALL, ow=0, cel=0)
    R.rect((-400, CEIL_Y + 25, 1500, CEIL_Y + 120), (120, 70, 40, 40), ow=0, cel=0)
    for gy in range(CEIL_Y + 90, FLOOR_Y - 40, 130):
        for gx in range(-360, 1500, 140):
            x, y = gx + (70 if (gy // 130) % 2 else 0), gy
            for k in range(5):
                a = k * 2 * math.pi / 5
                R.circ(x + 13 * math.cos(a), y + 13 * math.sin(a), 9, (246, 176, 196), ow=0, cel=0)
            R.circ(x, y, 6, (250, 214, 90), ow=0, cel=0)
    # Fenster mit Neon-Stadt draußen
    wx0, wy0, wx1, wy1 = 330, 470, 545, 780
    R.rect((wx0 - 18, wy0 - 18, wx1 + 18, wy1 + 18), WOOD)
    R.rect((wx0, wy0, wx1, wy1), (40, 16, 86), cel=0)
    for (bx, bh, col) in ((340, 180, NEON_M), (395, 260, NEON_C), (455, 150, NEON_Y), (500, 220, NEON_M)):
        R.rect((bx, wy1 - bh, bx + 48, wy1), (70, 40, 130), ow=4, cel=0)
        for wy in range(wy1 - bh + 18, wy1 - 10, 34):
            R.rect((bx + 10, wy, bx + 22, wy + 14), col, ow=0, cel=0)
    carx = wx0 - 60 + ((t * 160) % 330)
    R.rect((carx, 560, carx + 60, 585), (255, 80, 140), r=10, ow=4, cel=0)
    R.line([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], WOOD, 12)
    R.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], WOOD, 12)
    for k in range(5):
        R.circ(wx0 + 22 + k * 43, wy0 + 10, 22, (255, 255, 255), ow=4, cel=0)
    R.rect((wx0 - 30, wy1 + 14, wx1 + 30, wy1 + 40), WOOD)
    R.rect((wx0 + 10, wy1 - 25, wx0 + 60, wy1 + 14), (210, 90, 50))
    R.circ(wx0 + 35, wy1 - 45, 22, (255, 90, 120), ow=5)
    # Holzvertäfelung + Schachbrettboden
    R.rect((-400, FLOOR_Y - 230, 1500, FLOOR_Y), (186, 122, 70), cel=0)
    for px in range(-380, 1500, 120):
        R.line([(px, FLOOR_Y - 220), (px, FLOOR_Y - 10)], WOOD_D, 6)
    R.rect((-400, FLOOR_Y, 1500, 2600), FLOOR_B, ow=0, cel=0)
    for r in range(0, 10):
        for c in range(-4, 13):
            if (r + c) % 2 == 0:
                y0 = FLOOR_Y + r * 120
                R.rect((c * 120, y0, c * 120 + 120, y0 + 120), FLOOR_A, ow=0, cel=0)
    R.rect((-400, FLOOR_Y, 1500, FLOOR_Y + 60), (90, 50, 30, 60), ow=0, cel=0)
    R.line([(-400, FLOOR_Y), (1500, FLOOR_Y)], INK, OUT)
    # Tür (offen, draußen Neon)
    R.rect((30, 750, 300, FLOOR_Y + 5), WOOD_D)
    R.rect((52, 772, 278, FLOOR_Y), (40, 18, 80), cel=0)
    R.rect((70, 800, 140, 1100), NEON_M, ow=6, cel=0)
    R.rect((170, 860, 260, 1250), NEON_C, ow=6, cel=0)
    R.rect((52, 772, 92, FLOOR_Y), (150, 85, 50))
    R.ell((140, 708, 180, 748), NEON_Y, ow=6)
    # Easter Eggs über der Tür: Mitarbeiterin des Monats + Kalender 1987
    R.rect((60, 360, 270, 600), (230, 190, 90), r=6)
    R.rect((80, 380, 250, 530), (250, 240, 220), ow=6, cel=0)
    R.circ(165, 455, 40, SKIN, ow=6, cel=0)
    for k in range(5):
        R.circ(120 + k * 22, 418, 18, HAIR, ow=4, cel=0)
    R.line([(140, 452), (190, 452)], INK, 5)
    R.text(165, 565, "MITARBEITERIN", F_BOLD, 17, INK)
    R.text(165, 585, "DES MONATS", F_BOLD, 15, INK)
    R.rect((110, 625, 220, 730), (255, 255, 255), r=4)
    R.rect((110, 625, 220, 655), (220, 40, 50), r=4, ow=5, cel=0)
    R.text(165, 690, "1987", F_BLACK, 26, INK)
    # Kuckucksuhr
    sw = 25 * math.sin(t * 2 * math.pi * 0.5)
    R.line([(860, 470), (860 + sw, 545)], INK, 6)
    R.circ(860 + sw, 552, 14, NEON_Y, ow=5)
    R.poly([(800, 360), (860, 305), (920, 360)], WOOD_D)
    R.rect((808, 360, 912, 470), WOOD)
    R.circ(860, 412, 34, (255, 255, 255), ow=6, cel=0)
    R.line([(860, 412), (860, 388)], INK, 5)
    R.line([(860, 412), (878, 420)], INK, 5)
    # Regal mit Brot
    for sy in (640, 860):
        R.rect((600, sy, 1100, sy + 26), WOOD)
    for k, bx in enumerate(range(630, 1080, 110)):
        R.ell((bx, 562, bx + 95, 642), (214, 150, 80) if k % 2 else (180, 110, 60))
        R.line([(bx + 25, 585), (bx + 40, 615)], INK, 5)
        R.line([(bx + 55, 585), (bx + 70, 615)], INK, 5)
    for bx in range(640, 1080, 120):
        R.ell((bx, 790, bx + 80, 860), (190, 116, 56))
        R.circ(bx + 40, 825, 14, WALL, ow=5, cel=0)
    # Schild über der Kasse
    R.rect((935, 895, 1105, 975), (255, 255, 255), r=8)
    R.text(1020, 922, "KEIN WLAN.", F_BLACK, 19, (200, 30, 40))
    R.text(1020, 950, "Redet miteinander!", F_HAND, 26, INK)
    # Hängelampe
    lx, ly = 430 + 150 * math.sin(lamp_swing), CEIL_Y + 150 * math.cos(lamp_swing)
    R.line([(430, CEIL_Y), (lx, ly)], INK, 6)
    R.rect((lx - 62, ly, lx + 62, ly + 58), (60, 130, 90), r=30)
    R.ell((lx - 26, ly + 42, lx + 26, ly + 72), (255, 244, 180), ow=6, cel=0)
    return lx, ly


def draw_light(img, cam, t, lamp):
    """Lichtstrahl aus dem Fenster, Lampenkegel, Staubpartikel."""
    R = world_pen(img, cam, shade=False)
    R.poly([(330, 470), (545, 470), (900, 1800), (300, 1800)], (150, 230, 255, 26), ow=0, cel=0)
    lx, ly = lamp
    R.poly([(lx - 50, ly + 60), (lx + 50, ly + 60), (lx + 330, ly + 900), (lx - 330, ly + 900)],
           (255, 236, 170, 26), ow=0, cel=0)
    rnd = random.Random(5)
    for k in range(26):
        x = rnd.uniform(340, 800) + 20 * math.sin(t * 0.7 + k)
        y = (rnd.uniform(500, 1700) - t * 18 * (1 + k % 3)) % 1300 + 500
        R.circ(x, y, rnd.uniform(3, 6), (255, 255, 230, 120), ow=0, cel=0)


def draw_card(R, x, y, rot):
    """Winzige Bezahlkarte (Gag: aus der Riesenkanone kommt nur das)."""
    c, s = math.cos(rot), math.sin(rot)
    pts = [(x + c * dx - s * dy, y + s * dx + c * dy) for dx, dy in ((-22, -14), (22, -14), (22, 14), (-22, 14))]
    R.poly(pts, (80, 200, 255), ow=4, cel=0)
    R.circ(x - 6 * c, y - 6 * s, 3, HAZ, ow=0, cel=0)


def draw_croissant(R, x, y, s):
    for k, (dx, w, h) in enumerate(((-58, 46, 40), (58, 46, 40), (-28, 52, 56), (28, 52, 56), (0, 58, 66))):
        R.ell((x + dx * s - w * s / 2, y - h * s / 2, x + dx * s + w * s / 2, y + h * s / 2),
              (234, 164, 72) if k % 2 else (214, 140, 56), ow=6)


def draw_counter(img, cam, t, laser_dot=None, card=None):
    R = world_pen(img, cam)
    x0, y0, x1, y1 = COUNTER
    R.rect((x0, y0 + 40, x1, y1), WOOD)
    R.rect((x0 + 25, y0 + 70, x1 - 25, y1 - 70), GLASS, cel=0)
    cx, cy = CROISSANT
    draw_croissant(R, cx, cy, 1.0)
    draw_croissant(R, cx + 150, cy + 10, 0.9)
    for bx in (900, 1000):
        R.ell((bx - 45, cy - 30, bx + 45, cy + 35), (214, 150, 80))
        R.line([(bx - 20, cy - 10), (bx + 20, cy - 10)], INK, 5)
    R.rect((x0 + 25, y0 + 70, x1 - 25, y0 + 110), (255, 255, 255, 110), ow=0, cel=0)
    R.line([(x0 + 60, y0 + 140), (x0 + 120, y0 + 290)], (255, 255, 255), 10)
    R.line([(x0 + 100, y0 + 140), (x0 + 130, y0 + 210)], (255, 255, 255), 6)
    R.rect((x0 - 15, y0, x1 + 15, y0 + 45), (234, 222, 198))
    if card is not None:
        draw_card(R, *card)
    if laser_dot:
        lx, ly, a = laser_dot
        R.circ(lx, ly, 26, (255, 40, 40, int(110 * a)), ow=0, cel=0)
        R.circ(lx, ly, 10, (255, 230, 230), ow=0, cel=0)


def draw_register_sign(img, cam, t, tap=0.0):
    R = world_pen(img, cam)
    R.rect((955, 990, 1100, 1130), (196, 184, 160), r=12)
    R.rect((975, 1005, 1080, 1040), (50, 74, 54), r=6, ow=6, cel=0)
    R.text(1028, 1023, "0,00 DM", F_BOLD, 18, (120, 255, 140))
    for r in range(2):
        for c in range(3):
            R.rect((980 + c * 34, 1055 + r * 30, 1005 + c * 34, 1077 + r * 30), (240, 236, 226), r=4, ow=4, cel=0)
    R.limb([(1100, 1060), (1135, 1035)], 10, METAL_D, ow=4, cel=0)   # Kurbel
    R.circ(1138, 1032, 10, (200, 40, 40), ow=4, cel=0)
    x0, y0, x1, y1 = SIGN   # laminiertes, vergilbtes Schild
    wob = 4 * math.sin(tap * 40) * math.exp(-tap * 3) if tap > 0 else 0
    R.rect((x0 + wob, y0, x1 + wob, y1), (246, 230, 150), r=10)
    R.rect((x0 + 10 + wob, y0 + 10, x1 - 10 + wob, y1 - 10), (250, 240, 186), r=6, ow=4, cel=0)
    R.text((x0 + x1) / 2 + wob, y0 + 44, "KEINE", F_BLACK, 30, (200, 30, 40))
    R.text((x0 + x1) / 2 + wob, y0 + 78, "KARTE.", F_BLACK, 30, (200, 30, 40))
    R.text((x0 + x1) / 2 + wob, y0 + 116, "NUR BARGELD!", F_BLACK, 21, INK)
    R.text((x0 + x1) / 2 + wob, y0 + 152, "(auch kein Krypto)", F_HAND, 20, (90, 70, 60))
    for (tx, ty) in ((x0 + 6, y0 + 6), (x1 - 6, y0 + 6)):
        R.poly([(tx - 18 + wob, ty - 10), (tx + 18 + wob, ty + 10), (tx + 10 + wob, ty + 22),
                (tx - 26 + wob, ty + 2)], (255, 255, 255, 150), ow=0, cel=0)


# ======================================================================================
# Zustände pro Zeitpunkt (Erzählzeit)
# ======================================================================================
def cyborg_state(t):
    st = {"visor": 0.85, "visor_mode": "normal", "plate": 0.0, "hand_l": (-340, -430), "hand_r": (340, -430),
          "fx": 340, "fy": 1610, "squash": 1.0, "flip": False, "head_dy": 0, "laser": 0, "chip": 0,
          "valve_spin": 0}
    if t < 6.6:   # Auftritt: geduckt durch die Tür, wird größer
        k = ease_io((t - 5.0) / 1.5)
        st["fx"] = lerp(150, 340, k)
        st["fy"] = lerp(1390, 1610, k)
        st["sc"] = lerp(0.62, CYB_SC, k)
        st["squash"] = lerp(0.62, 0.9, k)
        st["hand_l"], st["hand_r"] = (-320, -300), (320, -300)
        st["visor_mode"] = "angry"
    else:   # richtet sich zu schnell auf -> Kopf an die Decke
        k = ease_back((t - 6.45) / 0.3, 2.6)
        st["sc"] = CYB_SC
        st["squash"] = lerp(0.9, 1.0, k)
        if t < 7.3:
            st["visor_mode"] = "dizzy"
    if 6.8 <= t < 7.5:
        st["hand_l"], st["hand_r"] = (-225, -530), (225, -530)
        st["visor"] = 0.75 + 0.25 * math.sin(t * 18)
    if 7.5 <= t < 8.9:   # Laser + Herzaugen beim Croissant
        k = ease_out((t - 7.5) / 0.35)
        st["hand_r"] = (lerp(340, 480, k), lerp(-430, -650, k))
        st["laser"] = ease_out((t - 7.6) / 0.2)
        st["laser_dir"] = (0.6, 0.8)
        st["visor_mode"] = "heart"
    tz, tf = cannon_times()
    if CUE["cyborg1"] <= t < 13.9:   # Dialog 1 + Karten-Kanone
        st["visor_mode"] = "talk"
        st["talk"] = env("cyborg1", t)
        if t >= tz:
            st["cannon"] = ease_back((t - tz) / 0.4, 1.8)
            k = ease_out((t - tz) / 0.4)
            st["hand_r"] = (lerp(340, 470, k), lerp(-430, -980, k))
            st["charge"] = clamp01((t - tz - 0.4) / max(0.1, tf - tz - 0.4)) if t < tf else 0
            st["chip"] = st["charge"]
            if t >= tf:
                st["recoil"] = math.exp(-(t - tf) * 8)
                st["visor_mode"] = "proud" if t < tf + 0.25 else "question"
    if 21.6 <= t < 29.2:   # Eskalation
        if t < CUE["cyborg2"]:
            st["visor_mode"] = "glitch"
        else:
            st["visor_mode"] = "talk" if env("cyborg2", t) > 0.1 else ("error" if int(t * 3) % 2 else "loading")
        st["visor"] = 0.5 + 0.5 * (int(t * 15) % 2)
        st["head_dy"] = 6 * math.sin(t * 50) if int(t * 4) % 3 == 0 else 0
        st["hand_l"], st["hand_r"] = (-370, -470), (370, -470)
        st["valve_spin"] = (t - 22.6) * 25 if t > 22.6 else 0
    if 29.2 <= t < 31.5:   # Seufzer, Klappe, Sparschwein
        k = ease_io((t - 29.2) / 0.6)
        st["visor"] = lerp(0.9, 0.45, k)
        st["visor_mode"] = "sad" if t < 30.0 else "question" if t < 30.9 else "heart"
        st["head_dy"] = 20 * k
        st["hand_l"], st["hand_r"] = (-340, -390), (340, -390)
        if t >= 30.0:
            st["plate"] = ease_back((t - 30.0) / 0.6, 1.4)
            st["hand_r"] = (lerp(150, 370, ease_out((t - 30.0) / 0.5)), -680)
            st["pig_glow"] = clamp01((t - 30.6) / 0.3)
            st["pig_blink"] = 1 if 30.9 < t < 31.2 else 0
    if t >= 31.5:   # Kopfstand + Schütteln
        st["plate"] = 1.0
        st["flip"] = True
        st["visor"] = 0.7
        st["visor_mode"] = "dizzy" if t < 33.6 else "sad"
        st["hand_l"], st["hand_r"] = (-260, -1090), (260, -1090)
        st["flipk"] = ease_io((t - 31.5) / 0.4)
        st["shake_x"] = 26 * math.sin(t * 55) if 31.9 < t < 33.6 else 0
    return st


def oma_state(t):
    st = {"lid": 0.6, "chew": (t * 1.25) % 1, "talk": 0, "hand_l": (-130, -15), "hand_r": (130, -15)}
    if 13.9 <= t < 14.7:   # schaut kurz auf die Mini-Karte, unbeeindruckt
        st["look_y"], st["look_x"] = 1.2, -0.6
    if 15.1 <= t < 15.9:   # tippt aufs Schild
        tap = 0.5 + 0.5 * math.cos((t - 15.1) * 2 * math.pi * 2.6)
        st["hand_l"] = (-140, -150 - 35 * tap)
        st["point"] = 1
    if 15.9 <= t < 16.45:
        st["bubble"] = ease_out((t - 15.9) / 0.5)
        st["chew"] = 0
    if 16.45 <= t < 17.2:
        st["splat"] = 1 - ease_in((t - 16.9) / 0.3)
        st["chew"] = 0
        st["lid"] = 0.75
    if CUE["oma1"] <= t < 21.6:
        st["talk"] = env("oma1", t)
        st["chew"] = 0
        if t > CUE["oma1"] + 0.72 * vdur("oma1"):
            st["over"] = ease_out((t - CUE["oma1"] - 0.72 * vdur("oma1")) / 0.3)
            st["lid"] = 0.3
    if t >= 33.8:
        st["talk"] = env("oma2", t)
        st["chew"] = 0 if st["talk"] > 0.05 else st["chew"]
        st["look_x"], st["look_y"], st["lid"] = -1, 0.6, 0.65
    return st


def shake(t, times, amp=14, decay=10):
    v = 0.0
    for ti in times:
        if t > ti:
            v += amp * math.exp(-(t - ti) * decay) * math.sin((t - ti) * 70)
    return v


def camera(t):
    """(cx, cy, zoom) im Innenraum (Erzählzeit)."""
    if t < 6.8:      # 2a Totale, Untersicht
        return 540, 1040, 1.0
    if t < 7.5:      # 2b Halbtotale
        return 380, 1000, lerp(1.3, 1.4, ease_io((t - 6.8) / 0.7))
    if t < 8.2:      # 2c Nahe auf Arm + Herzaugen
        return 520, 900, 1.6
    if t < 8.7:      # 2d Detail Croissant
        return CROISSANT[0], CROISSANT[1], lerp(2.8, 3.2, ease_out((t - 8.2) / 0.5))
    if t < 13.9:     # 2e Nahe Cyborg, Untersicht, Push-in (Kanone im Bild)
        k = ease_io((t - 8.7) / 5.2)
        return lerp(600, 640, k), lerp(880, 850, k), lerp(1.26, 1.32, k)
    if t < 15.1:     # 3a Nahe Oma (Mini-Karte liegt vor ihr)
        return OMA_X - 30, 820, 1.75
    if t < 15.9:     # 3b Detail Schild
        return 670, 1030, 2.4
    if t < 16.5:     # 3c Großaufnahme Kaugummiblase
        return OMA_X, 740, 3.0
    if t < 21.6:     # 3d Nahe Oma
        return OMA_X, 760, lerp(1.9, 2.15, ease_io((t - 16.5) / 5.1))
    if t < 29.2:     # 4 Crash-Zoom auf das Visier
        k = ease_out((t - 21.6) / 0.3)
        return lerp(360, 340, k), lerp(820, 485, k), lerp(1.8, 3.0, k)
    if t < 30.0:     # 5a Nahe, Seufzer
        return 350, 860, 1.7
    if t < 30.9:     # 5b Push-in auf die Brust
        k = ease_io((t - 30.0) / 0.9)
        return 340, lerp(860, 920, k), lerp(1.7, 2.4, k)
    if t < 31.5:     # 5c Großaufnahme Sparschwein
        return 340, 935, 3.4
    if t < 33.8:     # 5d Totale Kopfstand
        return 520, 1040, 1.0
    if t < 35.2:     # 6a Nahe Oma
        return OMA_X, 780, 1.9
    return 520, 1040, 1.0   # 6b Totale -> Freeze


# ======================================================================================
# Screen-Space-Effekte
# ======================================================================================
POPUPS = [(22.10, 40, 110, "ERROR 404", "BARGELD NOT FOUND", None),
          (22.50, 330, 300, "KURS-RECHNER", "1 Croissant = 0,00004 BTC", None),
          (22.90, 30, 480, "KRYPTO.EXE", "reagiert nicht", None),
          (23.30, 360, 650, "UPDATE", "99 % – noch 3 Jahre", 0.99)]


def draw_popup(img, x, y, title, body, bar, k):
    if k <= 0:
        return
    w, h = 690, 230
    tile = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.rectangle((14, 14, w + 14, h + 14), fill=(0, 0, 0, 120))
    d.rectangle((0, 0, w, h), fill=(212, 208, 200), outline=INK, width=6)
    d.rectangle((6, 6, w - 6, 56), fill=(10, 40, 160))
    d.text((22, 31), title, font=font(F_BOLD, 30), fill=(255, 255, 255), anchor="lm")
    d.rectangle((w - 52, 14, w - 14, 50), fill=(212, 208, 200), outline=INK, width=3)
    d.text((w - 33, 32), "x", font=font(F_BOLD, 26), fill=INK, anchor="mm")
    if bar is None:
        d.ellipse((24, 90, 104, 170), fill=(220, 30, 30), outline=INK, width=5)
        d.text((64, 128), "!", font=font(F_BLACK, 52), fill=(255, 255, 255), anchor="mm")
        d.text((128, 132), body, font=font(F_BOLD, 30), fill=INK, anchor="lm")
    else:
        d.rectangle((30, 90, w - 30, 140), fill=(255, 255, 255), outline=INK, width=4)
        d.rectangle((36, 96, 36 + (w - 72) * bar, 134), fill=(40, 190, 60))
        d.text((w / 2, 185), body, font=font(F_BOLD, 30), fill=INK, anchor="mm")
    sz = (max(1, int(tile.width * k)), max(1, int(tile.height * k)))
    tile = tile.resize(sz, Image.BICUBIC)
    img.paste(tile, (int(x + w / 2 - sz[0] / 2), int(y + h / 2 - sz[1] / 2)), tile)


def speedlines(img, cx, cy, k, col=(255, 255, 255), seed=1, n=46):
    if k <= 0:
        return
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(seed)
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        r0 = rnd.uniform(380, 620)
        wdt = rnd.uniform(0.006, 0.02)
        d.polygon([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)),
                   (cx + 1500 * math.cos(a - wdt), cy + 1500 * math.sin(a - wdt)),
                   (cx + 1500 * math.cos(a + wdt), cy + 1500 * math.sin(a + wdt))], fill=col + (int(200 * k),))


COMIC = [  # (Erzählzeit, Text, x, y, Rotation, Farbe, Dauer)
    (BONK, "BONK!", 600, 330, 10, NEON_Y, 0.7),
    (16.45, "PLOPP!", 760, 520, -12, (255, 140, 200), 0.6),
    (22.70, "ZISCH!", 820, 1120, 8, (255, 255, 255), 0.8),
    (30.90, "TING!", 760, 600, -8, NEON_Y, 0.55),
    (33.10, "KLING!", 280, 1360, -10, NEON_Y, 0.5),
    (33.45, "KLING!", 760, 1420, 9, NEON_Y, 0.5),
]


@lru_cache(maxsize=32)
def comic_tile(txt, rot, col):
    tile = Image.new("RGBA", (680, 280), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((340, 140), txt, font=font(F_BLACK, 118), fill=col, anchor="mm",
                              stroke_width=15, stroke_fill=INK)
    return tile.rotate(rot, resample=Image.BICUBIC, expand=True)


def draw_comic(img, t, extra=()):
    for (t0, txt, x, y, rot, col, dur) in tuple(COMIC) + tuple(extra):
        if t0 <= t < t0 + dur:
            k = ease_back((t - t0) / 0.16, 2.4) * (1 - 0.15 * (t - t0) / dur)
            tile = comic_tile(txt, rot, col)
            sz = (max(1, int(tile.width * k)), max(1, int(tile.height * k)))
            tl = tile.resize(sz, Image.BICUBIC)
            img.paste(tl, (int(x - sz[0] / 2), int(y - sz[1] / 2)), tl)


def caption(img, t):
    d = ImageDraw.Draw(img)
    for t0, t1, txt, who in CAPS:
        if t0 <= t < t1:
            k = ease_back((t - t0) / 0.15, 2.0)
            col = (255, 255, 255) if who.startswith("cyborg") else NEON_Y
            d.text((W / 2, 1430), txt, font=font(F_BLACK, max(6, int(76 * k))), fill=col, anchor="mm",
                   stroke_width=max(2, int(12 * k)), stroke_fill=INK)


# ======================================================================================
# Post-Processing: Bloom, Licht-Grading, Vignette, Filmkorn
# ======================================================================================
_POST = {}


def post_maps():
    if not _POST:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W * 0.45) / (W * 0.75)) ** 2 + ((yy - H * 0.42) / (H * 0.62)) ** 2)
        vig = np.clip(1.12 - 0.55 * r ** 1.6, 0.45, 1.08)[:, :, None]
        _POST["in"] = vig * np.array([1.05, 1.0, 0.92], dtype=np.float32)
        _POST["city"] = vig * np.array([0.96, 1.0, 1.08], dtype=np.float32)
        rng = np.random.default_rng(3)
        _POST["grain"] = [rng.normal(0, 4.5, (H, W, 1)).astype(np.float32) for _ in range(4)]
    return _POST


def post(img, kind, i):
    m = post_maps()
    arr = np.asarray(img, dtype=np.float32)
    sa = np.asarray(img.resize((W // 4, H // 4), Image.BILINEAR), dtype=np.float32)
    bright = np.clip((sa.max(axis=2, keepdims=True) - 175) / 80, 0, 1) * sa
    bl = Image.fromarray(bright.astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))
    bl = np.asarray(bl.resize((W, H), Image.BILINEAR), dtype=np.float32)
    arr = arr * m[kind] + bl * (0.75 if kind == "city" else 0.55) + m["grain"][i % 4]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


# ======================================================================================
# Frame
# ======================================================================================
def draw_steam(img, cam, t, head_x, head_y, sc):
    R = world_pen(img, cam, shade=False)
    for n in range(int((t - 22.6) / 0.08)):
        age = t - (22.6 + n * 0.08)
        if age > 1.0 or age < 0:
            continue
        side = -1 if n % 2 else 1
        rnd = random.Random(n)
        x = head_x + side * (170 * sc + 90 * age + rnd.uniform(-10, 10))
        y = head_y - 260 * age - 120 * age * age + rnd.uniform(-10, 10)
        a = int(235 * (1 - age))
        R.circ(x, y, 16 + 60 * age, (255, 255, 255, a), ow=4 if a > 150 else 0, outline=(170, 180, 205), cel=0)
    if 23.0 < t < 28.8:
        rnd = random.Random(int(t * 30))
        for _ in range(6):
            side = rnd.choice((-1, 1))
            x0 = head_x + side * 170 * sc
            y0 = head_y + rnd.uniform(-30, 30)
            ang = rnd.uniform(-1.2, 0.4)
            L = rnd.uniform(40, 100)
            R.line([(x0, y0), (x0 + side * L * math.cos(ang), y0 + L * math.sin(ang))], NEON_Y, 5)


def draw_dust(img, cam, age, fx, fy, sc):
    R = world_pen(img, cam, shade=False)
    for k in range(7):
        side = -1 if k % 2 else 1
        R.circ(fx + side * (120 + 260 * age * (1 + k * 0.15)) * sc, fy - 20 - 60 * age * (k % 3),
               (30 + 70 * age) * sc, (235, 220, 200, int(200 * (1 - age / 0.6))), ow=0, cel=0)


def draw_coins(img, cam, t, chest_world):
    R = world_pen(img, cam)
    for k, t0 in enumerate((32.55, 32.9)):
        if t < t0:
            continue
        age = t - t0
        x = chest_world[0] + (40 if k else -30) + 60 * age * (1 if k else -1)
        y = chest_world[1] + 630 * age * age
        floor = 1590 + 12 * k
        if y > floor:
            y = floor - max(0, 30 * math.sin(min(math.pi, (age - 0.55) * 9)) * math.exp(-(age - 0.55) * 4))
        R.ell((x - 24, y - 24, x + 24, y + 24), (214, 128, 64), ow=6)
        R.text(x, y, "1", F_BLACK, 22, (255, 225, 170))


def interior_frame(t):
    cx, cy, z = camera(t)
    tz, tf = cannon_times()
    sx = shake(t, STOMPS + (BONK,), 12) + shake(t, (21.6,), 18, 6) + shake(t, (tf,), 16, 9)
    sy = shake(t, STOMPS, 10)
    if 21.9 < t < 28.8 and z > 2.5:
        sx += 4 * math.sin(t * 90)
    if 31.9 < t < 33.6:
        sx += 5 * math.sin(t * 61)
    cam = (cx + sx / z, cy + sy / z, z)

    img = Image.new("RGB", (W, H), WALL)
    lamp = 0.6 * math.sin((t - BONK) * 7) * math.exp(-(t - BONK) * 0.8) if t > BONK else 0.0
    lamp_pos = draw_room(img, cam, t, lamp)
    if z >= 1.35:   # Tiefenunschärfe
        img = img.filter(ImageFilter.GaussianBlur(min(7, (z - 1.15) * 3.2)))
    draw_light(img, cam, t, lamp_pos)

    cst = cyborg_state(t)
    ost = oma_state(t)
    R = local_pen(img, cam, OMA_X, OMA_Y, 1.0)
    draw_oma_body(R, ost, t)
    laser_dot = None
    if cst["laser"] > 0.5 and t < 8.9:
        j = random.Random(int(t * 30))
        laser_dot = (CROISSANT[0] + j.uniform(-6, 6), CROISSANT[1] - 10 + j.uniform(-6, 6), 1.0)
    card = (CARD_REST[0], CARD_REST[1], 0.15) if t >= 13.9 else None
    draw_counter(img, cam, t, laser_dot, card)
    draw_register_sign(img, cam, t, (t - 15.3) if 15.3 < t < 16.2 else 0)
    draw_oma_arms(R, ost, t)

    sc = cst.get("sc", CYB_SC)
    if 13.9 <= t < 21.6 or 33.8 <= t < 35.2:
        pass   # Gegenschuss auf die Oma: Cyborg ist nicht im Bild
    elif cst["flip"]:
        k = cst.get("flipk", 1)
        fx = 360 + cst.get("shake_x", 0)
        top = 1610 - 1095 * sc
        if k < 1:
            flip = k > 0.5
            Rc = local_pen(img, cam, fx, top if flip else 1610, sc, squash=max(0.05, abs(math.cos(k * math.pi))),
                           flip=flip)
        else:
            Rc = local_pen(img, cam, fx, top, sc, flip=True)
        draw_cyborg(Rc, cst, t)
        draw_coins(img, cam, t, (fx, top + 690 * sc))
        if t >= 34.9:   # Sparschwein hält ein "PLEITE"-Schild hoch
            k2 = ease_back((t - 34.9) / 0.25, 2.0)
            Rw = world_pen(img, cam)
            px, py = fx + 150, top + 600 * sc
            Rw.line([(px - 40, py + 60), (px, py - 40 * k2)], WOOD_D, 8)
            Rw.rect((px - 95 * k2, py - 120 * k2, px + 95 * k2, py - 40 * k2), (255, 255, 255), r=8)
            if k2 > 0.5:
                Rw.text(px, py - 80 * k2, "PLEITE", F_BLACK, 34 * k2, (200, 30, 40))
    else:
        Rc = local_pen(img, cam, cst["fx"], cst["fy"], sc, squash=cst["squash"])
        draw_cyborg(Rc, cst, t)
        if cst["laser"] > 0.5 and "_finger" in cst and t < 8.9:
            f = Rc.p(*cst["_finger"])
            tgt = world_pen(img, cam).p(CROISSANT[0], CROISSANT[1] - 10)
            d = ImageDraw.Draw(img, "RGBA")
            d.line([f, tgt], fill=(255, 40, 40, 90), width=max(4, int(26 * z)))
            d.line([f, tgt], fill=(255, 220, 220), width=max(2, int(6 * z)))
        if "_muzzle" in cst and tf <= t < 13.9:   # Mini-Karte trudelt aus der Riesenkanone
            mx, my, ux, uy = cst["_muzzle"]
            age = t - tf
            dist = 110 + 260 * age
            Pw = Rc.p(mx + ux * dist, my + uy * dist + 700 * age * age)
            s2 = z * sc
            draw_card(Pen(img, 0, 0, s2, shade=False), Pw[0] / s2, Pw[1] / s2, age * 14)
        if 22.6 < t < 29.2:
            hy = cst["fy"] + (-992 + cst.get("head_dy", 0)) * sc * cst["squash"]
            draw_steam(img, cam, t, cst["fx"], hy, sc)
        for s in STOMPS:
            if s < t < s + 0.6:
                draw_dust(img, cam, t - s, cst["fx"], cst["fy"], sc)

    if BONK < t < BONK + 0.7:   # Sterne
        R2 = world_pen(img, cam)
        for k in range(5):
            a = (t - BONK) * 6 + k * 2 * math.pi / 5
            R2.text(340 + 150 * math.cos(a), 380 + 45 * math.sin(a), "*", F_BLACK, 70, NEON_Y, stroke=6)
    return img


@lru_cache(maxsize=1)
def freeze_base():
    return post(interior_frame(FREEZE), "in", 0)


def render_frame(i):
    t = story_time(i / FPS)
    if t < 5.0:
        img = Image.frombytes("RGB", (W, H), S1.render_frame(int(round(t * FPS))))
        return post(img, "city", i).tobytes()
    if t >= FREEZE:
        k = ease_out((t - FREEZE) / 0.25)
        arr = np.asarray(freeze_base(), dtype=np.float32)
        arr = arr * (1 - 0.65 * k) + arr.mean(axis=2, keepdims=True) * 0.65 * k
        img = Image.fromarray(np.clip(arr * (1 - 0.25 * k), 0, 255).astype(np.uint8))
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
    tz, tf = cannon_times()
    if 21.6 <= t < 22.3:   # Speedlines: Crash-Zoom, Kanonen-Schuss, Sparschwein-Reveal
        speedlines(img, W / 2, 1050, 1 - (t - 21.6) / 0.7, seed=int(t * 30))
    if tf <= t < tf + 0.35:
        speedlines(img, W * 0.7, H * 0.45, 1 - (t - tf) / 0.35, (120, 230, 255), seed=int(t * 30))
    if 30.9 <= t < 31.4:
        speedlines(img, W / 2, H / 2, 1 - (t - 30.9) / 0.5, (255, 200, 230), seed=int(t * 30))
    img = post(img, "in", i)
    if 21.6 <= t < 29.2:
        for (t0, x, y, title, body, bar) in POPUPS:
            draw_popup(img, x, y, title, body, bar, ease_back((t - t0) / 0.18, 2.0))
    if 21.6 <= t < 21.68:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), 0.6)
    if BONK <= t < BONK + 0.07:   # Impact-Frame: invertiert, harter Kontrast
        g = ImageOps.autocontrast(ImageOps.invert(img.convert("L")), cutoff=8)
        img = Image.merge("RGB", (g, g, g))
    draw_comic(img, t, ((tf, "WUMMS!", 600, 520, -8, NEON_C, 0.5), (tf + 0.55, "…pling.", 820, 1180, 6,
                                                                       (255, 255, 255), 0.6)))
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
        return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-s * 25)) / SR) * np.exp(-s * dec)

    def metal(fs, d=0.6, dec=6):
        s = seg(d)
        return sum(np.sin(2 * np.pi * f * s) * np.exp(-s * dec * (1 + k * 0.6)) / (k + 1) for k, f in enumerate(fs))

    def hiss(d, a=0.6):
        x = noise(d)
        return (x - lp(x, 0.25)) * a

    def sweep(f0, f1, d, kind="sin"):
        s = seg(d)
        ph = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (s / d)) / SR
        return np.sin(ph) if kind == "sin" else np.sign(np.sin(ph))

    tmp = BUILD / "_s1.wav"
    S1.make_sfx(tmp)
    at(0, read_wav(tmp) * 0.9)

    room = lp(noise(STORY_DUR - 5), 0.02) * 0.6
    at(5.0, room * np.minimum(1, seg(STORY_DUR - 5) / 0.3))
    for tc in np.arange(5.5, FREEZE, 1.0):
        at(tc, metal([3100], 0.05, 80), 0.08)

    # Szene 2
    for s in STOMPS:
        at(s, thump(), 0.9)
        at(s, metal([520, 780, 1210], 0.4, 9), 0.25)
        at(s + 0.05, hiss(0.25) * np.exp(-seg(0.25) * 10), 0.35)
    at(6.47, metal([2400, 3100, 3700, 4500], 0.6, 7), 0.15)
    at(BONK, thump(320, 140, 0.3, 14), 1.0)
    at(BONK, metal([900, 1350], 0.4, 10), 0.35)
    at(BONK + 0.1, sweep(1800, 2600, 0.5) * (0.5 + 0.5 * np.sin(2 * np.pi * 12 * seg(0.5))) *
       np.exp(-seg(0.5) * 3), 0.12)                                   # Vögelchen kreisen
    at(6.85, sweep(180, 420, 0.4, "sq") * np.exp(-seg(0.4) * 3), 0.12)
    at(7.55, metal([2000], 0.06, 60), 0.6)
    at(7.55, sweep(300, 900, 0.2, "sq") * 0.5, 0.12)
    s = seg(1.3)
    at(7.65, (np.sin(2 * np.pi * 1800 * s) + np.sin(2 * np.pi * 1807 * s)) * 0.5 *
       np.minimum(1, s / 0.05) * np.minimum(1, (1.3 - s) / 0.1), 0.12)
    at(7.7, sweep(600, 1200, 0.25) * np.exp(-seg(0.25) * 6), 0.15)     # Herzaugen
    tz, tf = cannon_times()                                            # Karten-Kanone
    at(tz, sweep(150, 500, 0.4, "sq") * np.exp(-seg(0.4) * 2), 0.18)
    for k in range(4):
        at(tz + k * 0.09, metal([1400 + k * 200], 0.08, 40), 0.35)
    dch = max(0.2, tf - tz - 0.4)
    s = seg(dch)
    at(tz + 0.4, np.sin(2 * np.pi * np.cumsum(300 + 1500 * (s / dch) ** 2) / SR) * np.minimum(1, s / 0.2), 0.12)
    at(tf, thump(120, 40, 0.5, 6), 1.0)
    at(tf, lp(noise(0.4), 0.3) * np.exp(-seg(0.4) * 8), 0.6)
    at(tf + 0.55, metal([2600, 3900], 0.25, 18), 0.25)                 # ... pling.

    # Szene 3
    for k in range(int((15.9 - 13.9) / 0.8) + 1):
        at(13.95 + k * 0.8, lp(noise(0.12), 0.3) * np.exp(-seg(0.12) * 30), 0.35)
        at(14.35 + k * 0.8, lp(noise(0.08), 0.4) * np.exp(-seg(0.08) * 40), 0.25)
    for tp in (15.3, 15.6):
        at(tp, metal([3400, 5200], 0.05, 90), 0.5)
        at(tp, thump(400, 200, 0.06, 60), 0.4)
    at(15.9, sweep(220, 900, 0.5) * 0.4 * np.minimum(1, seg(0.5) / 0.1), 0.25)
    at(16.45, noise(0.08) * np.exp(-seg(0.08) * 50), 0.8)
    at(16.45, thump(200, 80, 0.15, 25), 0.6)

    # Szene 4
    at(21.45, lp(noise(0.35), 0.2) * np.sin(np.pi * seg(0.35) / 0.35) * 1.5, 0.7)
    err = np.concatenate([sweep(784, 784, 0.14, "sq") * 0.6, np.zeros(int(0.03 * SR)),
                          sweep(523, 523, 0.38, "sq") * 0.6 * np.exp(-seg(0.38) * 4)])
    at(21.85, lp(err, 0.25), 0.55)
    for k, p in enumerate(POPUPS):
        at(p[0], sweep(700 * 1.06 ** k, 350 * 1.06 ** k, 0.12) * np.exp(-seg(0.12) * 12), 0.4)
        at(p[0] + 0.02, lp(sweep(659 * 1.06 ** k, 659 * 1.06 ** k, 0.18, "sq"), 0.2) * np.exp(-seg(0.18) * 10), 0.2)
    s = seg(6.2)
    stenv = (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 0.9 * s))) * np.minimum(1, s / 0.2) * np.minimum(1, (6.2 - s) / 0.4)
    at(22.6, hiss(6.2, 0.9) * stenv, 0.35)
    for k in range(40):
        at(23.0 + rng.uniform(0, 5.8), noise(0.015) * np.exp(-seg(0.015) * 200), 0.25)

    # Szene 5
    s = seg(0.8)
    at(29.25, lp(noise(0.8), 0.08) * np.exp(-s * 2) * 1.6, 0.5)
    at(29.25, np.sin(2 * np.pi * np.cumsum(120 - 60 * s / 0.8) / SR) * np.exp(-s * 2), 0.35)
    at(30.0, hiss(0.6) * np.exp(-seg(0.6) * 5), 0.7)
    s = seg(0.55)
    at(30.05, np.sign(np.sin(2 * np.pi * np.cumsum(90 + 30 * np.sin(s * 40)) / SR)) * 0.3 * np.exp(-s * 3), 0.25)
    at(30.9, metal([2637, 3951, 5274], 1.0, 4), 0.35)
    at(30.95, sweep(400, 1600, 0.6) * np.exp(-seg(0.6) * 3), 0.1)
    at(31.5, lp(noise(0.4), 0.15) * np.sin(np.pi * seg(0.4) / 0.4), 0.6)
    s = seg(1.7)
    at(31.9, lp(noise(1.7) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 11 * s))), 0.5) * 0.6, 0.45)
    for k in range(18):
        at(31.9 + k * 0.09, metal([rng.uniform(800, 1600)], 0.1, 30), 0.12)
    for t0 in (32.55, 32.9):
        land = t0 + 0.55
        at(land, metal([4100, 5600, 7300], 0.5, 9), 0.4)
        at(land + 0.12, metal([4100, 5600, 7300], 0.3, 12), 0.2)
        at(land + 0.2, metal([4300, 5900], 0.2, 16), 0.1)

    # Szene 6
    at(34.9, sweep(500, 900, 0.15) * np.exp(-seg(0.15) * 10), 0.2)
    at(FREEZE - 0.05, sweep(1400, 250, 0.3) * 0.5 + lp(noise(0.3), 0.3) * 0.5, 0.5)
    t0 = FREEZE + 0.15
    for k, (f, d) in enumerate(((233.1, 0.32), (220.0, 0.32), (207.7, 0.32), (196.0, 1.0))):
        s = seg(d)
        vib = 1 + (0.012 * np.sin(2 * np.pi * 5.5 * s) * np.minimum(1, s / 0.3) if k == 3 else 0)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        bright = np.sin(np.pi * np.clip(s / d, 0, 1)) ** 0.7
        tone = sum(np.sin(h * ph) * (bright ** (h * 0.5)) / h for h in range(1, 9))
        at(t0, tone * np.minimum(1, s / 0.03) * np.minimum(1, (d - s) / 0.06) * 0.6, 0.7)
        t0 += d + 0.02

    # Stimmen + Ducking
    vox = np.zeros(n)
    for lid, c in CUE.items():
        x = VOX[lid]
        i0 = int(c * SR)
        m = min(len(x), n - i0)
        vox[i0:i0 + m] += x[:m] * (1.0 if lid.startswith("oma") else 1.15)
    k = int(0.15 * SR)
    duck = 1 - 0.55 * np.clip(np.convolve(np.abs(vox), np.ones(k) / k, mode="same") / 0.05, 0, 1)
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
            Image.frombytes("RGB", (W, H), render_frame(i)).save(out / f"g_{float(s):05.2f}.png")
        print("stills ->", out)
        return
    load_voices()
    audio = BUILD / "film_audio.wav"
    build_audio(audio)
    out = BUILD / "baecker2099.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(audio), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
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
