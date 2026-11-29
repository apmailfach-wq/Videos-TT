"""URTEIL MAL – feste Figuren (Dennis, Sabine, Richter) + Requisite Saugroboter.

Flacher, minimalistischer 2D-Look für Erwachsene. Jede Figur wird als RGBA-Sprite
(900 x 1000 Einheiten, Kopfmitte bei (450, 300)) gezeichnet; Tisch/Bank kommt in der
Szene davor, Tischkante liegt bei Sprite-y ~ 880.
Alle Folgen sollen genau diese Funktionen benutzen, damit die Figuren gleich aussehen.
"""
from functools import lru_cache
import math
from PIL import Image, ImageDraw

SS = 2            # Supersampling
SW, SH = 900, 1000
CX, HY = 450, 300

OUT = (34, 28, 30)          # dunkle Konturfarbe (Pupillen, Linien)

CHAR = {
    "D": dict(skin=(236, 192, 156), skin_d=(214, 166, 132), shirt=(98, 142, 196), shirt_d=(74, 112, 160),
              hair=(92, 62, 42), brow=(78, 52, 36), head=(122, 138), eye_rx=23),
    "S": dict(skin=(244, 206, 180), skin_d=(226, 178, 152), shirt=(128, 30, 52), shirt_d=(98, 20, 38),
              hair=(166, 64, 40), brow=(120, 46, 30), head=(108, 132), eye_rx=22, lip=(192, 36, 58)),
    "R": dict(skin=(230, 186, 152), skin_d=(206, 160, 128), shirt=(30, 30, 36), shirt_d=(16, 16, 20),
              hair=(206, 206, 212), brow=(176, 176, 182), head=(116, 140), eye_rx=20),
}

# brow: (links-innen, links-außen, rechts-innen, rechts-außen) dy (+ = runter)
EXPR = {
    "neutral":   dict(brow=(0, 0, 0, 0), lid=0.18, low=0.0, eye="n", idle="flat"),
    "angry":     dict(brow=(16, -6, 16, -6), lid=0.28, low=0.05, eye="n", idle="frown"),
    "determined": dict(brow=(12, -2, 12, -2), lid=0.2, low=0.0, eye="n", idle="flat"),
    "shocked":   dict(brow=(-22, -16, -22, -16), lid=0.0, low=0.0, eye="w", idle="o"),
    "hurt":      dict(brow=(-16, 8, -16, 8), lid=0.3, low=0.0, eye="n", idle="frown"),
    "desperate": dict(brow=(-22, 10, -22, 10), lid=0.15, low=0.0, eye="n", idle="frown", sweat=True),
    "smug":      dict(brow=(0, 2, -14, -20), lid=0.45, low=0.15, eye="n", idle="smirk"),
    "dry":       dict(brow=(2, 2, -16, -16), lid=0.4, low=0.05, eye="n", idle="flat"),
    "sweet":     dict(brow=(-8, -2, -8, -2), lid=0.0, low=0.0, eye="h", idle="smile", blush=True),
    "satisfied": dict(brow=(-4, -6, -4, -6), lid=0.0, low=0.0, eye="h", idle="smirk"),
    "stern":     dict(brow=(12, 0, 12, 0), lid=0.3, low=0.0, eye="n", idle="frown"),
    "raised":    dict(brow=(-14, -20, -14, -20), lid=0.1, low=0.0, eye="n", idle="flat"),
    "mimic":     dict(brow=(-12, -18, -12, -18), lid=0.5, low=0.0, eye="n", idle="smirk"),
}


class Pen:
    def __init__(self, k, w=SW, h=SH):
        self.k = k
        self.img = Image.new("RGBA", (int(w * k), int(h * k)), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def P(self, x, y):
        return (x * self.k, y * self.k)

    def ell(self, cx, cy, rx, ry, fill, outline=None, w=0):
        k = self.k
        self.d.ellipse([(cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k],
                       fill=fill, outline=outline, width=max(1, int(w * k)) if outline else 0)

    def poly(self, pts, fill):
        self.d.polygon([self.P(*p) for p in pts], fill=fill)

    def line(self, pts, fill, w, caps=True):
        self.d.line([self.P(*p) for p in pts], fill=fill, width=max(1, int(w * self.k)), joint="curve")
        if caps:
            for p in (pts[0], pts[-1]):
                self.ell(p[0], p[1], w / 2, w / 2, fill)

    def rr(self, x0, y0, x1, y1, r, fill):
        k = self.k
        self.d.rounded_rectangle([x0 * k, y0 * k, x1 * k, y1 * k], radius=r * k, fill=fill)

    def arc(self, cx, cy, rx, ry, a0, a1, fill, w):
        k = self.k
        self.d.arc([(cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k], a0, a1, fill=fill,
                   width=max(1, int(w * k)))

    def chord(self, cx, cy, rx, ry, a0, a1, fill):
        k = self.k
        self.d.chord([(cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k], a0, a1, fill=fill)

    def pie(self, cx, cy, rx, ry, a0, a1, fill):
        k = self.k
        self.d.pieslice([(cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k], a0, a1, fill=fill)


def bez(p0, p1, p2, n=14):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- Körper / Arme
def hand(pen, x, y, c, r=34, point=None):
    cd = c["skin_d"]
    if point is not None:                       # Zeigefinger in Richtung (dx, dy)
        dx, dy = point
        n = math.hypot(dx, dy) or 1
        pen.line([(x, y), (x + dx / n * 64, y + dy / n * 64)], cd, 24)
        pen.line([(x, y), (x + dx / n * 60, y + dy / n * 60)], c["skin"], 18)
    pen.ell(x, y, r, r * 0.92, cd)
    pen.ell(x - 2, y - 3, r - 4, r * 0.92 - 4, c["skin"])


def arm(pen, sh, el, hd, c, w=66, point=None):
    pen.line([sh, el, hd], c["shirt_d"], w + 6)
    pen.line([sh, el, hd], c["shirt"], w)
    hand(pen, hd[0], hd[1], c, point=point)


def torso(pen, who, c):
    s, sd = c["skin"], c["skin_d"]
    if who == "D":
        pen.rr(CX - 52, 395, CX + 52, 520, 30, sd)                       # Hals
        pen.poly([(CX - 225, 560), (CX - 150, 500), (CX + 150, 500), (CX + 225, 560),
                  (CX + 265, 1000), (CX - 265, 1000)], c["shirt"])
        pen.ell(CX, 880, 250, 170, c["shirt"])                            # Bäuchlein
        pen.poly([(CX - 60, 500), (CX, 585), (CX + 60, 500)], sd)         # offener Kragen
        pen.poly([(CX - 70, 492), (CX - 8, 590), (CX - 30, 600), (CX - 100, 512)], (232, 236, 242))
        pen.poly([(CX + 70, 492), (CX + 8, 590), (CX + 30, 600), (CX + 100, 512)], (232, 236, 242))
        pen.line([(CX, 600), (CX, 1000)], c["shirt_d"], 5, caps=False)   # Knopfleiste
        for y in (660, 760, 860):
            pen.ell(CX + 12, y, 6, 6, (230, 232, 238))
    elif who == "S":
        pen.rr(CX - 42, 395, CX + 42, 520, 26, sd)
        pen.poly([(CX - 205, 560), (CX - 140, 505), (CX + 140, 505), (CX + 205, 560),
                  (CX + 240, 1000), (CX - 240, 1000)], c["shirt"])
        pen.poly([(CX - 70, 505), (CX, 650), (CX + 70, 505)], (246, 240, 232))   # Top
        pen.poly([(CX - 70, 505), (CX - 20, 690), (CX - 105, 600), (CX - 120, 520)], c["shirt_d"])  # Revers
        pen.poly([(CX + 70, 505), (CX + 20, 690), (CX + 105, 600), (CX + 120, 520)], c["shirt_d"])
        pen.ell(CX, 548, 9, 9, (226, 182, 74))                            # Kettenanhänger
        pen.arc(CX, 470, 52, 80, 30, 150, (226, 182, 74), 3)
    else:
        pen.rr(CX - 50, 395, CX + 50, 520, 30, sd)
        pen.poly([(CX - 235, 565), (CX - 160, 500), (CX + 160, 500), (CX + 235, 565),
                  (CX + 280, 1000), (CX - 280, 1000)], c["shirt"])
        pen.poly([(CX - 62, 500), (CX, 640), (CX + 62, 500)], (246, 246, 248))   # Hemd
        pen.poly([(CX - 14, 520), (CX + 14, 520), (CX + 20, 640), (CX, 662), (CX - 20, 640)], (232, 232, 236))
        pen.poly([(CX - 62, 500), (CX - 120, 1000), (CX - 165, 1000), (CX - 115, 500)], (52, 34, 58))  # Samtbesatz
        pen.poly([(CX + 62, 500), (CX + 120, 1000), (CX + 165, 1000), (CX + 115, 500)], (52, 34, 58))


def arms(pen, who, pose, c):
    L, R = (CX - 185, 565), (CX + 185, 565)
    if who == "S":
        L, R = (CX - 168, 565), (CX + 168, 565)
    if pose == "point":          # zeigt nach rechts (zu Sabine / Roboter)
        arm(pen, L, (CX - 230, 790), (CX - 140, 880), c)
        arm(pen, R, (CX + 270, 650), (CX + 340, 570), c, point=(1, -0.3))
    elif pose == "open":         # Hände ratlos hoch
        arm(pen, L, (CX - 280, 760), (CX - 330, 600), c)
        arm(pen, R, (CX + 280, 760), (CX + 330, 600), c)
    elif pose == "fist":
        arm(pen, L, (CX - 250, 800), (CX - 180, 870), c)
        arm(pen, R, (CX + 280, 720), (CX + 300, 560), c)
    elif pose == "cross":        # Arme verschränkt
        pen.line([L, (CX - 215, 760)], c["shirt_d"], 70)
        pen.line([L, (CX - 212, 760)], c["shirt"], 64)
        pen.line([R, (CX + 215, 760)], c["shirt_d"], 70)
        pen.line([R, (CX + 212, 760)], c["shirt"], 64)
        pen.rr(CX - 245, 690, CX + 245, 790, 50, c["shirt_d"])
        pen.rr(CX - 240, 694, CX + 240, 784, 46, c["shirt"])
        pen.line([(CX - 200, 735), (CX + 200, 745)], c["shirt_d"], 4, caps=False)
        hand(pen, CX + 150, 712, c, r=30)
        hand(pen, CX - 150, 768, c, r=30)
    elif pose == "wave":         # abwinkende Hand
        pen.line([L, (CX - 215, 760)], c["shirt_d"], 70)
        pen.line([L, (CX - 212, 760)], c["shirt"], 64)
        pen.rr(CX - 245, 700, CX + 120, 790, 46, c["shirt"])
        hand(pen, CX + 100, 745, c, r=30)
        arm(pen, R, (CX + 250, 760), (CX + 260, 590), c, w=62)
    elif pose == "pet":          # streichelt nach links (Roboter liegt links von ihr)
        arm(pen, R, (CX + 230, 790), (CX + 140, 880), c, w=62)
        arm(pen, L, (CX - 260, 760), (CX - 400, 860), c, w=62)
    elif pose == "gavel":
        hand(pen, CX - 40, 870, c); hand(pen, CX + 30, 875, c)
        pen.line([L, (CX - 160, 800), (CX - 60, 870)], c["shirt"], 70)
        pen.line([R, (CX + 290, 620)], c["shirt"], 70)
        gx, gy = CX + 300, 520
        pen.line([(gx, gy + 70), (gx, gy - 70)], (120, 76, 40), 16)
        pen.rr(gx - 70, gy - 110, gx + 70, gy - 60, 18, (96, 58, 30))
        pen.rr(gx - 70, gy - 110, gx + 70, gy - 95, 10, (140, 92, 52))
        hand(pen, gx, gy + 20, c)
    elif pose == "strike":
        pen.line([L, (CX - 160, 800), (CX - 60, 870)], c["shirt"], 70)
        hand(pen, CX - 60, 870, c)
        pen.line([R, (CX + 270, 780), (CX + 250, 860)], c["shirt"], 70)
        pen.line([(CX + 250, 860), (CX + 160, 860)], (120, 76, 40), 16)
        pen.rr(CX + 100, 820, CX + 150, 890, 14, (96, 58, 30))
        hand(pen, CX + 250, 860, c)
    else:                        # rest: Hände auf dem Tisch
        if who == "R":
            pen.line([L, (CX - 210, 790), (CX - 50, 870)], c["shirt"], 70)
            pen.line([R, (CX + 210, 790), (CX + 50, 870)], c["shirt"], 70)
            hand(pen, CX - 38, 868, c); hand(pen, CX + 38, 872, c)
        else:
            arm(pen, L, (CX - 235, 790), (CX - 140, 880), c)
            arm(pen, R, (CX + 235, 790), (CX + 140, 880), c)


# ---------------------------------------------------------------- Kopf
def eye(pen, who, ex, ey, side, e, blink, gaze, c):
    rx = c["eye_rx"]
    ry = rx * 0.86
    style = e["eye"]
    if style == "h":                                    # glücklich geschlossen
        pen.arc(ex, ey + 8, rx, ry, 200, 340, OUT, 7)
        return
    if blink:
        pen.arc(ex, ey - 6, rx, ry * 0.6, 20, 160, OUT, 6)
        return
    if style == "w":
        rx, ry = rx * 1.18, ry * 1.25
    k = pen.k
    pad = 4
    w, h = int((2 * rx + 2 * pad) * k), int((2 * ry + 2 * pad) * k)
    tmp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    cx, cy = w / 2, h / 2
    td.ellipse([pad * k, pad * k, w - pad * k, h - pad * k], fill=(250, 250, 248))
    pr = (rx * (0.42 if style == "w" else 0.55)) * k
    px, py = cx + gaze[0] * rx * 0.38 * k, cy + gaze[1] * ry * 0.3 * k
    td.ellipse([px - pr, py - pr, px + pr, py + pr], fill=OUT)
    td.ellipse([px - pr * 0.35 + pr * 0.3, py - pr * 0.75, px + pr * 0.35 + pr * 0.3, py - pr * 0.05],
               fill=(255, 255, 255))
    lid = e["lid"]
    if lid > 0:                                         # Oberlid
        tilt_in, tilt_out = e["brow"][0 if side == "L" else 2], e["brow"][1 if side == "L" else 3]
        a = lid + max(0, tilt_in) * 0.012
        b = lid + max(0, tilt_out) * 0.012
        if side == "L":
            yl, yr = b, a
        else:
            yl, yr = a, b
        y0 = pad * k
        td.polygon([(0, 0), (w, 0), (w, y0 + yr * 2 * ry * k), (0, y0 + yl * 2 * ry * k)], fill=c["skin"])
        td.line([(0, y0 + yl * 2 * ry * k), (w, y0 + yr * 2 * ry * k)], fill=OUT, width=int(5 * k))
    if e["low"] > 0:
        y = h - pad * k - e["low"] * 2 * ry * k
        td.polygon([(0, h), (w, h), (w, y), (0, y)], fill=c["skin"])
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).ellipse([pad * k, pad * k, w - pad * k, h - pad * k], fill=255)
    pen.img.paste(tmp, (int((ex - rx - pad) * k), int((ey - ry - pad) * k)), mask)
    pen.ell(ex, ey, rx, ry, None, outline=mix(c["skin_d"], OUT, 0.5), w=3)
    if who == "S":                                      # Wimpern außen
        if side == "L":
            pen.line([(ex - rx + 2, ey - ry * 0.5), (ex - rx - 12, ey - ry - 4)], OUT, 4)
        else:
            pen.line([(ex + rx - 2, ey - ry * 0.5), (ex + rx + 12, ey - ry - 4)], OUT, 4)


def brows(pen, who, e, c):
    b = e["brow"]
    wdt = {"D": 13, "S": 9, "R": 17}[who]
    base = {"D": 248, "S": 252, "R": 250}[who]
    for side, ex in (("L", CX - 48), ("R", CX + 48)):
        di, do = (b[0], b[1]) if side == "L" else (b[2], b[3])
        inner = (ex + (14 if side == "L" else -14), base + di)
        outer = (ex + (-30 if side == "L" else 30), base + do + 4)
        mid = ((inner[0] + outer[0]) / 2, (inner[1] + outer[1]) / 2 - 6)
        pen.line(bez(outer, mid, inner, 8), c["brow"], wdt)


def mouth(pen, who, kind, level, c, var=0):
    mx, my = CX, {"D": 380, "S": 372, "R": 384}[who]
    dark, tongue = (82, 30, 36), (206, 92, 98)
    lip = c.get("lip")
    if level <= 0:
        col = lip or mix(c["skin_d"], OUT, 0.55)
        wl = 7 if lip else 6
        if kind == "smile":
            pen.arc(mx, my - 16, 34, 22, 20, 160, col, wl + 1)
        elif kind == "smirk":
            pen.line(bez((mx - 30, my + 2), (mx + 4, my + 6), (mx + 32, my - 10)), col, wl)
        elif kind == "frown":
            pen.arc(mx, my + 16, 30, 16, 205, 335, col, wl)
        elif kind == "o":
            pen.ell(mx, my + 4, 14, 18, dark)
        else:
            pen.line(bez((mx - 28, my), (mx, my + 3), (mx + 28, my)), col, wl)
        if lip and kind not in ("o",):
            pen.ell(mx, my - 4, 18, 4, mix(lip, (255, 255, 255), 0.0))
        return
    wmul = 1.0 if var % 2 == 0 else 0.78
    rw = {1: 20, 2: 26, 3: 31}[level] * wmul * (1.12 if who == "D" else 1.0)
    rh = {1: 8, 2: 15, 3: 22}[level] / (wmul ** 0.5)
    if kind == "smirk" and level == 1:
        rw *= 0.9
    pen.ell(mx, my + rh * 0.4, rw, rh, dark)
    if level >= 2:
        pen.chord(mx, my + rh * 0.4, rw, rh, 200, 340, (246, 244, 238))
    pen.chord(mx, my + rh * 0.4 + 2, rw * 0.7, rh * 0.8, 20, 160, tongue)
    if lip:
        pen.ell(mx, my + rh * 0.4, rw + 4, rh + 4, None, outline=lip, w=6)


def head(pen, who, e, level, blink, gaze, var, c):
    s, sd = c["skin"], c["skin_d"]
    hw, hh = c["head"]
    if who == "S":                                       # Hinterkopf-Haare (Bob)
        pen.ell(CX, HY - 6, hw + 34, hh + 18, c["hair"])
        pen.rr(CX - hw - 34, HY, CX + hw + 34, HY + 128, 40, c["hair"])
    if who == "R":
        pen.ell(CX - hw + 6, HY - 4, 34, 54, c["hair"]); pen.ell(CX + hw - 6, HY - 4, 34, 54, c["hair"])
    # Ohren
    if who != "S":
        for sx in (-1, 1):
            pen.ell(CX + sx * (hw - 2), HY + 8, 22, 32, sd)
            pen.ell(CX + sx * (hw - 2), HY + 8, 14, 22, s)
    pen.ell(CX, HY, hw, hh, s)
    if who == "D":                                        # Bartschatten
        pen.chord(CX, HY + 2, hw - 3, hh - 3, 25, 155, (224, 180, 148))
        pen.ell(CX - 62, HY + 58, 34, 26, s); pen.ell(CX + 62, HY + 58, 34, 26, s)
    if who == "R":                                        # Altersfalten
        pen.arc(CX, HY - 92, 46, 12, 200, 340, sd, 4)
        pen.arc(CX, HY - 76, 36, 10, 200, 340, sd, 4)
    # Haare vorn
    if who == "D":
        pts = []
        for i in range(0, 21):
            a = math.pi + i / 20 * math.pi
            r = 1.04 + (0.06 if i % 2 else 0.0)
            pts.append((CX + math.cos(a) * hw * r, HY - 8 + math.sin(a) * hh * r))
        pts += bez((CX + hw - 6, HY - 70), (CX + 60, HY - 70), (CX + 20, HY - 92), 8)
        pts += bez((CX + 20, HY - 92), (CX - 10, HY - 70), (CX - hw + 6, HY - 74), 8)
        pen.poly(pts, c["hair"])
        pen.rr(CX - hw - 2, HY - 80, CX - hw + 22, HY + 6, 10, c["hair"])
        pen.rr(CX + hw - 22, HY - 80, CX + hw + 2, HY + 6, 10, c["hair"])
    elif who == "S":
        pts = [(CX - hw - 8, HY + 40)]
        pts += bez((CX - hw - 8, HY - 40), (CX - hw + 10, HY - hh - 20), (CX + 10, HY - hh - 12), 12)
        pts += bez((CX + 10, HY - hh - 12), (CX + hw + 20, HY - hh), (CX + hw + 10, HY - 10), 12)
        pts += bez((CX + hw + 10, HY - 10), (CX + 40, HY - 80), (CX - 60, HY - 90), 12)   # Seitenscheitel
        pts += bez((CX - 60, HY - 90), (CX - hw + 4, HY - 70), (CX - hw + 2, HY + 40), 8)
        pen.poly(pts, c["hair"])
        pen.poly([(CX - hw - 34, HY + 10), (CX - hw + 8, HY - 10), (CX - hw + 18, HY + 128), (CX - hw - 34, HY + 128)], c["hair"])
        pen.poly([(CX + hw + 34, HY + 10), (CX + hw - 8, HY - 10), (CX + hw - 18, HY + 128), (CX + hw + 34, HY + 128)], c["hair"])
        for sx in (-1, 1):                               # Ohrringe
            pen.ell(CX + sx * (hw - 4), HY + 140, 9, 9, (226, 182, 74))
    # Augen, Brauen
    eye(pen, who, CX - 48, HY + 4, "L", e, blink, gaze, c)
    eye(pen, who, CX + 48, HY + 4, "R", e, blink, gaze, c)
    brows(pen, who, e, c)
    if who == "R":                                       # Brille
        for sx in (-1, 1):
            pen.d.rounded_rectangle([p * pen.k for p in (CX + sx * 48 - 36, HY - 26, CX + sx * 48 + 36, HY + 32)],
                                    radius=14 * pen.k, outline=(44, 40, 44), width=int(6 * pen.k))
        pen.line([(CX - 12, HY - 4), (CX + 12, HY - 4)], (44, 40, 44), 6)
    # Nase
    if who == "D":
        pen.ell(CX + 2, HY + 44, 20, 22, sd)
        pen.ell(CX - 1, HY + 40, 16, 18, s)
    elif who == "S":
        pen.line(bez((CX + 4, HY + 16), (CX + 14, HY + 46), (CX - 6, HY + 54), 6), sd, 6)
    else:
        pen.line(bez((CX + 2, HY + 10), (CX + 20, HY + 52), (CX - 8, HY + 62), 6), sd, 8)
    if e.get("blush"):
        pen.ell(CX - 78, HY + 52, 22, 12, (240, 160, 150)); pen.ell(CX + 78, HY + 52, 22, 12, (240, 160, 150))
    mouth(pen, who, e["idle"], level, c, var)
    if e.get("sweat"):
        sx, sy = CX + hw - 10, HY - 60
        pen.poly([(sx, sy - 26), (sx - 14, sy + 4), (sx + 14, sy + 4)], (150, 205, 240))
        pen.ell(sx, sy + 6, 14, 14, (150, 205, 240))
        pen.ell(sx - 4, sy + 2, 4, 5, (235, 248, 255))


@lru_cache(maxsize=4096)
def sprite(who, scale, expr="neutral", level=0, blink=False, pose="rest", gaze=(0.0, 0.0), var=0):
    c = CHAR[who]
    e = EXPR[expr]
    pen = Pen(scale * SS)
    if who == "S":
        pass
    torso(pen, who, c)
    if pose not in ("cross", "wave", "pet") or who != "S":
        pass
    behind = pose in ("rest", "fist", "strike") or (who == "R" and pose == "gavel")
    if behind:
        arms(pen, who, pose, c)
    head(pen, who, e, level, blink, gaze, var, c)
    if not behind:
        arms(pen, who, pose, c)
    img = pen.img.resize((int(SW * scale), int(SH * scale)), Image.LANCZOS)
    return img


# ---------------------------------------------------------------- Saugroboter „Schätzelein“
@lru_cache(maxsize=512)
def robot(scale, led=1.0, crown=False, kiss=False, cushion=True, hearts=0, stuck=False):
    """Draws the robot centred in a 700x520 box; returns RGBA scaled."""
    W0, H0 = 700, 520
    pen = Pen(scale * SS, W0, H0)
    cx, cy = 350, 300
    if cushion:
        pen.ell(cx, cy + 120, 300, 70, (120, 24, 48))
        pen.ell(cx, cy + 100, 290, 70, (176, 40, 74))
        pen.ell(cx - 60, cy + 85, 120, 22, (198, 70, 100))
        for sx in (-1, 1):
            pen.line([(cx + sx * 285, cy + 110), (cx + sx * 300, cy + 160)], (226, 182, 74), 10)
            pen.ell(cx + sx * 300, cy + 168, 12, 16, (226, 182, 74))
    pen.ell(cx, cy + 42, 220, 78, (34, 36, 42))                 # Seite
    pen.rr(cx - 220, cy - 10, cx + 220, cy + 42, 4, (34, 36, 42))
    pen.ell(cx, cy - 10, 220, 78, (78, 84, 96))                 # Deckel
    pen.ell(cx, cy - 16, 196, 64, (96, 104, 118))
    pen.ell(cx, cy - 24, 52, 20, (60, 64, 74))                  # Knopf
    pen.ell(cx, cy - 28, 40, 14, (120, 128, 142))
    pen.chord(cx, cy + 40, 220, 78, 20, 160, (52, 56, 64))     # Bumper
    g = mix((40, 70, 80), (40, 230, 240), led)
    pen.rr(cx - 70, cy + 52, cx - 30, cy + 70, 8, g)            # LED-„Augen“
    pen.rr(cx + 30, cy + 52, cx + 70, cy + 70, 8, g)
    if kiss:
        for dx, rot in ((-6, 0), (8, 0)):
            pass
        pen.ell(cx + 96, cy - 26, 26, 14, (205, 30, 60)); pen.ell(cx + 96, cy - 8, 24, 12, (205, 30, 60))
        pen.line([(cx + 72, cy - 17), (cx + 120, cy - 17)], (140, 18, 40), 3)
    if crown:
        bx, by = cx, cy - 66
        pen.poly([(bx - 70, by + 22), (bx - 80, by - 50), (bx - 38, by - 10), (bx, by - 64), (bx + 38, by - 10),
                  (bx + 80, by - 50), (bx + 70, by + 22)], (240, 192, 60))
        pen.rr(bx - 72, by + 4, bx + 72, by + 26, 6, (214, 160, 40))
        for x in (-40, 0, 40):
            pen.ell(bx + x, by + 15, 7, 7, (200, 40, 70))
    img = pen.img.resize((int(W0 * scale), int(H0 * scale)), Image.LANCZOS)
    return img
