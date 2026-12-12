"""Shared engine for the "Alltagsbegleiter" story series (1080x1920, 30 fps).

Flat cartoon look with dark outlines, warm colours and soft light. Each scene
is drawn at 2x into a "world" image (2160x3840); a camera (zoom/pan/shake) crops
that world and scales it down, which gives anti-aliasing and smooth camera
moves for free. Big centred captions, a vignette and crossfades are added on
the final 1x frame. Frames are rendered in parallel and piped into ffmpeg.

The videos have no voice: the piano music is added in TikTok from its library,
so the file carries a silent AAC track only.
"""
import math
import os
import subprocess
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
W, H, FPS = 1080, 1920, 30
SS = 2                                  # supersampling factor of the world image
WW, WH = W * SS, H * SS

F_CAP = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
F_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_MED = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
F_HAND = str(ROOT / "fonts" / "Caveat_700Bold.ttf")

# palette
OUT = (52, 38, 40)             # outline ink
SKIN = (246, 208, 178)
SKIN_D = (226, 178, 146)
SKIN_M = (232, 186, 150)       # caregiver
HAIR_GREY = (222, 222, 228)
HAIR_GREY_D = (190, 190, 200)
HAIR_BROWN = (98, 66, 48)
JACKET = (58, 138, 88)         # (old green jacket, kept for reference)
JACKET_D = (42, 108, 68)
POLO = (34, 112, 150)          # the caregiver's petrol-blue polo shirt
POLO_D = (22, 82, 114)
POLO_L = (92, 160, 192)
CHEEK = (240, 156, 146)
WHITE = (255, 255, 255)
CREAM = (250, 244, 230)
YELLOW = (255, 210, 63)
WOOD = (150, 98, 62)
WOOD_D = (116, 74, 46)
WOOD_L = (182, 128, 84)


# ----------------------------------------------------------------- utilities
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


def ease_back(x, s=1.6):
    x = clamp01(x) - 1
    return x * x * ((s + 1) * x + s) + 1


def prog(t, a, b):
    return clamp01((t - a) / (b - a)) if b > a else float(t >= a)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_col(a, b, t):
    return tuple(int(round(lerp(x, y, t))) for x, y in zip(a, b))


def lerp_pt(a, b, t):
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t))


def keys(t, ks, ease=ease_io):
    """Piecewise interpolation over [(time, value), ...]; values may be tuples."""
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t <= t1:
            u = ease((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
            if isinstance(v0, tuple):
                return tuple(lerp(a, b, u) for a, b in zip(v0, v1))
            return lerp(v0, v1, u)
    return ks[-1][1]


def bezier(p0, p1, p2, n=24):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
             (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])
            for u in (i / n for i in range(n + 1))]


# --------------------------------------------------------------------- pen
class Pen:
    """ImageDraw wrapper working in logical 1080x1920 coordinates."""

    def __init__(self, im, s=SS, ox=0.0, oy=0.0):
        self.im = im
        self.d = ImageDraw.Draw(im)
        self.s = s
        self.ox, self.oy = ox, oy

    def T(self, x, y):
        return ((x - self.ox) * self.s, (y - self.oy) * self.s)

    def _w(self, w):
        return max(1, int(round(w * self.s))) if w else 0

    def poly(self, pts, fill, ol=OUT, w=5):
        self.d.polygon([self.T(*p) for p in pts], fill=fill,
                       outline=ol if w else None, width=self._w(w) if w else 1)

    def ell(self, cx, cy, rx, ry, fill, ol=OUT, w=5):
        x0, y0 = self.T(cx - rx, cy - ry)
        x1, y1 = self.T(cx + rx, cy + ry)
        self.d.ellipse([x0, y0, x1, y1], fill=fill, outline=ol if w else None,
                       width=self._w(w) if w else 1)

    def rect(self, x0, y0, x1, y1, fill, r=0, ol=OUT, w=5):
        a, b = self.T(x0, y0)
        c, d = self.T(x1, y1)
        if r:
            self.d.rounded_rectangle([a, b, c, d], radius=r * self.s, fill=fill,
                                     outline=ol if w else None, width=self._w(w) if w else 1)
        else:
            self.d.rectangle([a, b, c, d], fill=fill, outline=ol if w else None,
                             width=self._w(w) if w else 1)

    def line(self, pts, col, w, caps=True):
        P = [self.T(*p) for p in pts]
        ww = self._w(w)
        self.d.line(P, fill=col, width=ww, joint="curve")
        if caps:
            r = ww / 2
            for (x, y) in (P[0], P[-1]):
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    def stroke(self, pts, col, w, ow=5):
        """Thick line with an ink outline (arms, handles, steam...)."""
        self.line(pts, OUT, w + 2 * ow)
        self.line(pts, col, w)

    def arc(self, cx, cy, rx, ry, a0, a1, col=OUT, w=4):
        x0, y0 = self.T(cx - rx, cy - ry)
        x1, y1 = self.T(cx + rx, cy + ry)
        self.d.arc([x0, y0, x1, y1], a0, a1, fill=col, width=self._w(w))

    def text(self, x, y, s, f, size, fill, anchor="mm"):
        self.d.text(self.T(x, y), s, font=font(f, int(size * self.s)), fill=fill, anchor=anchor)


def ik(shoulder, hand, a, b, bend=1):
    """Two-bone IK: returns the elbow point."""
    dx, dy = hand[0] - shoulder[0], hand[1] - shoulder[1]
    d = max(1e-3, min(math.hypot(dx, dy), a + b - 1e-3))
    ang = math.atan2(dy, dx)
    c = clamp01((a * a + d * d - b * b) / (2 * a * d)) if d > abs(a - b) else 1.0
    off = math.acos(max(-1.0, min(1.0, c))) * bend
    return (shoulder[0] + a * math.cos(ang + off), shoulder[1] + a * math.sin(ang + off))


def arm(p, shoulder, hand, sleeve, skin=SKIN, length=(130, 125), w=44, bend=1, hand_r=22, hand_kind="open",
        thumb_side=None, short=False):
    """Tapered two-bone arm (upper arm wider than forearm), sleeve cuff, short wrist and a hand
    that turns with the forearm. `hand` is the wrist point."""
    # pick the elbow side that hangs down and outward, like a relaxed real arm
    cands = [ik(shoulder, hand, length[0], length[1], b_) for b_ in (1, -1)]
    el = max(cands, key=lambda e: e[1] + 0.6 * (e[0] - shoulder[0]) * bend)
    wf = w * 0.8
    ow = 5
    if short:
        # short sleeve: bare arm from just above the elbow, same skin and hand as everyone else
        hem = lerp_pt(shoulder, el, 0.6)
        wb = w * 0.78                                   # one width for upper and lower arm
        p.line([shoulder, el, hand], OUT, wb + 2 * ow)
        p.line([shoulder, hem], OUT, w * 1.06 + 2 * ow)
        p.line([shoulder, el, hand], skin, wb)
        p.line([shoulder, hem], sleeve, w * 1.06)
        ang = math.atan2(hand[1] - el[1], hand[0] - el[0])
        draw_hand(p, hand[0], hand[1], hand_r, skin, hand_kind, ang, bend if thumb_side is None else thumb_side)
        return el
    # cuff a little before the wrist so a bit of skin shows
    cuff = lerp_pt(el, hand, 0.86)
    # outlines first (one pass for the whole limb, so no seam at the elbow), then fills
    p.line([shoulder, el, hand], OUT, w + 2 * ow)       # upper and lower arm equally thick
    p.line([el, hand], skin, w * 0.9)
    p.line([shoulder, el, cuff], sleeve, w)
    # soft fold at the elbow
    fx, fy = el
    dxu, dyu = el[0] - shoulder[0], el[1] - shoulder[1]
    lu = math.hypot(dxu, dyu) or 1
    nx, ny = -dyu / lu, dxu / lu
    p.line([(fx - nx * w * 0.25 - dxu / lu * 8, fy - ny * w * 0.25 - dyu / lu * 8),
            (fx + nx * w * 0.05, fy + ny * w * 0.05)], lerp_col(sleeve, OUT, 0.35), 3, caps=False)
    ang = math.atan2(hand[1] - el[1], hand[0] - el[0])
    if thumb_side is None:
        thumb_side = bend          # palm towards the body: thumb on the inner side of a hanging arm
    draw_hand(p, hand[0], hand[1], hand_r, skin, hand_kind, ang, thumb_side)
    return el


def _rot_ellipse(cx, cy, rx, ry, ang, n=28):
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + rx * math.cos(u) * ca - ry * math.sin(u) * sa, cy + rx * math.cos(u) * sa + ry * math.sin(u) * ca)
            for u in (i / n * math.pi * 2 for i in range(n))]


HAND_SCALE = 1.25        # hands a little bigger than anatomically "correct" - reads better in cartoon


def draw_hand(p, x, y, r, skin, kind="open", ang=math.pi / 2, thumb_side=1):
    """Hand at the wrist point (x, y), pointing along `ang` (radians)."""
    if kind == "none":
        return
    r *= HAND_SCALE
    ca, sa = math.cos(ang), math.sin(ang)
    nx, ny = -sa * thumb_side, ca * thumb_side             # thumb side normal
    if kind == "fist":
        cx, cy = x + ca * r * 0.75, y + sa * r * 0.75
        p.poly(_rot_ellipse(cx, cy, r * 0.95, r * 1.0, ang), skin)
        for i in range(3):
            k = (i - 1) * r * 0.42
            bx, by = cx + ca * r * 0.55 + nx * k, cy + sa * r * 0.55 + ny * k
            p.line([(bx - ca * r * 0.28, by - sa * r * 0.28), (bx, by)], OUT, 3, caps=False)
        tx, ty = cx + nx * r * 0.7, cy + ny * r * 0.7
        p.poly(_rot_ellipse(tx, ty, r * 0.5, r * 0.3, ang + 0.4 * thumb_side), skin, w=4)
    else:
        cx, cy = x + ca * r * 0.95, y + sa * r * 0.95
        p.poly(_rot_ellipse(cx, cy, r * 1.15, r * 0.88, ang), skin)
        # finger separations
        for i in (-1, 1):
            k = i * r * 0.3
            bx, by = cx + ca * r * 1.05 + nx * k, cy + sa * r * 1.05 + ny * k
            p.line([(bx - ca * r * 0.45, by - sa * r * 0.45), (bx, by)], SKIN_D, 3, caps=False)
        tx, ty = x + ca * r * 0.65 + nx * r * 0.85, y + sa * r * 0.65 + ny * r * 0.85
        p.poly(_rot_ellipse(tx, ty, r * 0.55, r * 0.3, ang + 0.6 * thumb_side), skin, w=4)


# ------------------------------------------------------------- motion
def ease_settle(x, s=0.9):
    """Ease-in-out with a small overshoot at the end (follow-through)."""
    x = clamp01(x)
    if x < 0.5:
        return 4 * x ** 3
    return ease_back((x - 0.5) * 2, s) * 0.5 + 0.5


def move(t, ks, bow=0.18, ease=ease_settle):
    """Hand path through keyframes [(time, (x, y)), ...]. Between keys the hand travels on an arc
    that sags downward (like a real arm swinging), with soft acceleration and a little settle."""
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, a), (t1, b) in zip(ks, ks[1:]):
        if t <= t1:
            u = ease((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
            dx, dy = b[0] - a[0], b[1] - a[1]
            d = math.hypot(dx, dy)
            if d < 1:
                return (lerp(a[0], b[0], u), lerp(a[1], b[1], u))
            nx, ny = -dy / d, dx / d
            if ny < 0:
                nx, ny = -nx, -ny
            c = ((a[0] + b[0]) / 2 + nx * d * bow, (a[1] + b[1]) / 2 + ny * d * bow)
            return ((1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u * u * b[0],
                    (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u * u * b[1])
    return ks[-1][1]


def idle(t, seed=0.0, amp=6.0):
    """Small breathing / life motion offset for a hand at rest."""
    return (math.sin(t * 1.3 + seed) * amp * 0.6 + math.sin(t * 2.9 + seed * 3) * amp * 0.25,
            math.sin(t * 1.7 + seed * 2) * amp)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


# ---------------------------------------------------------------- figures
def _lift(shoulder, hand, sc):
    """Shoulder rises a little when the hand is raised high."""
    k = clamp01((shoulder[1] + 230 * sc - hand[1]) / (220 * sc))
    return (shoulder[0], shoulder[1] - k * 9 * sc)

def oma(p, x, y, sc=1.0, look=0.0, smile=0.6, eyes="open", hands=None, dress=(92, 72, 132),
        brooch=None, tilt=0.0, blink=False, thumbs=(None, None)):
    """Old woman, front view. (x, y) = base of the neck. hands = (left_hand, right_hand)
    as absolute points (viewer's left / right), or None for arms hanging down."""
    def L(dx, dy):
        return (x + dx * sc, y + dy * sc)

    # back of the arms first (they hang behind the torso edges)
    shL, shR = L(-100, 42), L(100, 42)
    if hands is None:
        hands = (L(-128, 300), L(128, 300))
    shL, shR = _lift(shL, hands[0], sc), _lift(shR, hands[1], sc)
    # neck
    p.rect(*L(-24, -34), *L(24, 12), SKIN_D, w=4)
    # torso
    p.poly([L(-66, 0), L(66, 0), L(108, 26), L(128, 80), L(146, 460), L(-146, 460), L(-128, 80), L(-108, 26)], dress)
    # buttons / dress detail
    for i in range(3):
        p.ell(*L(0, 90 + i * 58), 7 * sc, 7 * sc, lerp_col(dress, WHITE, 0.55), w=3)
    # round white collar
    p.ell(*L(-34, 16), 42 * sc, 24 * sc, CREAM, w=4)
    p.ell(*L(34, 16), 42 * sc, 24 * sc, CREAM, w=4)
    if brooch:
        bx, by, glow = brooch
        draw_brooch(p, bx, by, 17 * sc, glow)
    # arms
    arm(p, shL, hands[0], dress, SKIN, (128 * sc, 122 * sc), 42 * sc, bend=-1, hand_r=21 * sc, thumb_side=thumbs[0])
    arm(p, shR, hands[1], dress, SKIN, (128 * sc, 122 * sc), 42 * sc, bend=1, hand_r=21 * sc, thumb_side=thumbs[1])

    hx, hy = L(look * 8 + tilt * 6, -112)
    oma_hair_back(p, hx, hy, sc, look)
    # ears
    p.ell(hx - 70 * sc, hy + 12 * sc, 14 * sc, 18 * sc, SKIN, w=4)
    p.ell(hx + 70 * sc, hy + 12 * sc, 14 * sc, 18 * sc, SKIN, w=4)
    oma_hair_sides(p, hx, hy, sc)
    # face
    p.ell(hx, hy + 10 * sc, 68 * sc, 76 * sc, SKIN)
    oma_hair_front(p, hx, hy, sc, look)
    fx = hx + look * 15 * sc
    ey = hy + 8 * sc
    # cheeks
    for s in (-1, 1):
        p.ell(fx + s * 40 * sc, ey + 30 * sc, 14 * sc, 9 * sc, CHEEK, w=0)
    # eyes
    for s in (-1, 1):
        ex = fx + s * 26 * sc
        if eyes == "happy":
            p.arc(ex, ey + 4 * sc, 10 * sc, 8 * sc, 200, 340, OUT, 4 * sc)
        elif eyes == "closed" or blink:
            p.arc(ex, ey - 2 * sc, 10 * sc, 7 * sc, 20, 160, OUT, 4 * sc)
        else:
            p.ell(ex + look * 3 * sc, ey, 6.5 * sc, 7.5 * sc, OUT, w=0)
            p.ell(ex + look * 3 * sc + 2 * sc, ey - 3 * sc, 2 * sc, 2 * sc, WHITE, w=0)
        # glasses
        p.ell(ex, ey, 22 * sc, 20 * sc, None, (110, 80, 66), 3 * sc)
        # brows
        p.arc(ex, ey - 30 * sc, 14 * sc, 6 * sc, 200, 340, HAIR_GREY_D, 4 * sc)
        # crow's feet
        p.line([(ex + s * 26 * sc, ey + 2 * sc), (ex + s * 34 * sc, ey - 2 * sc)], SKIN_D, 2 * sc)
    p.line([(fx - 5 * sc, ey), (fx + 5 * sc, ey)], (110, 80, 66), 3 * sc)
    # nose
    p.arc(fx + look * 4 * sc, ey + 22 * sc, 8 * sc, 7 * sc, 300, 80, SKIN_D, 4 * sc)
    # mouth
    my = ey + 48 * sc
    if smile >= 0:
        p.arc(fx + look * 4 * sc, my - 6 * sc, 20 * sc, (4 + 12 * smile) * sc, 15, 165, OUT, 4 * sc)
    else:
        p.arc(fx, my + 6 * sc, 16 * sc, 6 * sc, 200, 340, OUT, 4 * sc)


HAIR_GREY_L = (244, 244, 248)


def _scallops(pts, depth, n=8):
    """Smooth wavy line through pts: each segment bulges by `depth` (positive = downwards)."""
    out = []
    for a, b in zip(pts, pts[1:]):
        c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + depth)
        out += bezier(a, c, b, n)[:-1]
    out.append(pts[-1])
    return out


def _wavy_dome(hx, hy, sc, r, a0, a1, waves=11, amp=4.0, sy=1.08, n=60):
    pts = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        rr = (r + amp * math.sin(a * waves)) * sc
        pts.append((hx + rr * math.cos(a), hy - 6 * sc + rr * math.sin(a) * sy))
    return pts


def oma_hair_back(p, hx, hy, sc, look=0.0):
    """Soft grey hair hugging the skull, a small twisted bun at the back of the head."""
    # bun, set back and slightly to the side, partly hidden behind the hair
    bx, by = hx + (14 - look * 10) * sc, hy - 84 * sc
    p.ell(bx, by, 36 * sc, 29 * sc, HAIR_GREY)
    for k in range(3):
        p.arc(bx - 2 * sc, by + 2 * sc, (28 - k * 8) * sc, (20 - k * 6) * sc, 190 + k * 30, 330 + k * 20, HAIR_GREY_D, 3 * sc)
    # wavy dome from ear to ear, a little fuller at the sides
    dome = _wavy_dome(hx, hy, sc, 80, math.pi * 0.94, math.pi * 2.06)
    dome += [(hx + 80 * sc, hy + 28 * sc), (hx, hy + 20 * sc), (hx - 80 * sc, hy + 28 * sc)]
    p.poly(dome, HAIR_GREY)


def oma_hair_sides(p, hx, hy, sc):
    """Soft wavy volume at the temples, falling half over the ears."""
    for s_ in (-1, 1):
        cx, cy = hx + s_ * 72 * sc, hy + 2 * sc
        pts = []
        for i in range(41):
            a = -math.pi / 2 + math.pi * i / 40          # outer half, top -> bottom
            rr = 1 + 0.08 * math.sin(a * 6 + 1)
            pts.append((cx + s_ * 24 * sc * rr * math.cos(a), cy + 44 * sc * math.sin(a)))
        pts += [(cx - s_ * 10 * sc, cy + 40 * sc), (cx - s_ * 12 * sc, cy - 40 * sc)]
        p.poly(pts, HAIR_GREY)
        for k in range(2):
            p.line(bezier((cx - s_ * 4 * sc, cy - 34 * sc + k * 34 * sc), (cx + s_ * 22 * sc, cy - 22 * sc + k * 34 * sc),
                          (cx + s_ * 4 * sc, cy - 6 * sc + k * 34 * sc), 12), HAIR_GREY_D, 3 * sc)


def oma_hair_front(p, hx, hy, sc, look=0.0):
    """Hairline with a side parting; waves swept to both sides, strand lines and a highlight."""
    px = hx + (22 + look * 12) * sc                    # side parting
    top = _wavy_dome(hx, hy, sc, 77, math.pi * 1.0, math.pi * 2.0, waves=9, amp=2.5, n=40)
    lower = _scallops([(hx + 70 * sc, hy - 4 * sc), (hx + 54 * sc, hy - 30 * sc), (px, hy - 52 * sc)], 7 * sc)
    lower += _scallops([(px, hy - 52 * sc), (px - 26 * sc, hy - 36 * sc), (hx - 22 * sc, hy - 38 * sc),
                        (hx - 46 * sc, hy - 26 * sc), (hx - 70 * sc, hy - 4 * sc)], 9 * sc)
    p.poly(top + lower, HAIR_GREY)
    # strands following the sweep from the parting
    for k, (ex, ey_, cxo) in enumerate(((-68, -20, -20), (-42, -50, 0), (62, -28, 44))):
        p.line(bezier((px, hy - (70 - k * 2) * sc), (hx + cxo * sc, hy - 86 * sc + k * 6 * sc), (hx + ex * sc, hy + ey_ * sc), 18),
               HAIR_GREY_D, 3 * sc)
    # parting line + highlight
    p.line([(px, hy - 52 * sc), (px + 4 * sc, hy - 80 * sc)], HAIR_GREY_D, 3 * sc)
    p.line(bezier((hx - 50 * sc, hy - 58 * sc), (hx - 20 * sc, hy - 82 * sc), (px - 8 * sc, hy - 78 * sc), 14), HAIR_GREY_L, 6 * sc)


def oma_back(p, x, y, sc=1.0, dress=(92, 72, 132)):
    """Old woman seen from behind (shoulders + grey bun), (x, y) = neck base."""
    def L(dx, dy):
        return (x + dx * sc, y + dy * sc)
    p.poly([L(-70, 0), L(70, 0), L(120, 30), L(150, 90), L(170, 600), L(-170, 600), L(-150, 90), L(-120, 30)], dress)
    p.ell(*L(-36, 12), 44 * sc, 22 * sc, CREAM, w=4)
    p.ell(*L(36, 12), 44 * sc, 22 * sc, CREAM, w=4)
    hx, hy = L(0, -110)
    for s_ in (-1, 1):
        p.ell(hx + s_ * 84 * sc, hy + 34 * sc, 13 * sc, 18 * sc, SKIN, w=4)
    # wavy back of the head, a bit narrower at the nape
    dome = _wavy_dome(hx, hy + 6 * sc, sc, 86, math.pi * 0.9, math.pi * 2.1, waves=13, amp=4)
    dome += _scallops([(hx + 70 * sc, hy + 60 * sc), (hx + 30 * sc, hy + 88 * sc), (hx - 30 * sc, hy + 88 * sc),
                       (hx - 70 * sc, hy + 60 * sc)], 8 * sc)
    p.poly(dome, HAIR_GREY)
    # strands swept up towards the bun
    bx, by = hx, hy - 52 * sc
    for k in range(-2, 3):
        p.line(bezier((hx + k * 20 * sc, hy + 74 * sc), (hx + k * 30 * sc, hy + 14 * sc), (bx + k * 6 * sc, by + 16 * sc), 16),
               HAIR_GREY_D, 3 * sc)
    # twisted bun (small, high on the back of the head)
    bx, by = hx, hy - 60 * sc
    p.ell(bx, by, 32 * sc, 26 * sc, HAIR_GREY)
    for k in range(2):
        p.arc(bx, by + 2 * sc, (22 - k * 9) * sc, (16 - k * 6) * sc, 180 + k * 40, 340 + k * 30, HAIR_GREY_D, 3 * sc)
    p.line(bezier((bx - 22 * sc, by - 10 * sc), (bx - 4 * sc, by - 24 * sc), (bx + 16 * sc, by - 18 * sc), 12), HAIR_GREY_L, 4 * sc)


def draw_brooch(p, x, y, r, glow=0.0):
    for i in range(6):
        a = i * math.pi / 3
        p.ell(x + math.cos(a) * r * 0.75, y + math.sin(a) * r * 0.75, r * 0.5, r * 0.5, (226, 182, 86), w=3)
    p.ell(x, y, r * 0.55, r * 0.55, (196, 52, 70), w=3)
    if glow > 0:
        sparkle(p, x + r * 0.9, y - r * 0.9, r * 2.6 * glow, WHITE)


def sparkle(p, x, y, r, col=WHITE):
    if r <= 1:
        return
    pts = []
    for i in range(8):
        a = i * math.pi / 4 - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.22
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    p.poly(pts, col, w=0)


def begleiter(p, x, y, sc=1.0, brow=0.0, mouth="neutral", eyes="open", hands=None, hand_kinds=("open", "open"),
              look=0.0, sweat=0.0, thumbs=(None, None)):
    """The caregiver: young man, petrol-blue polo shirt (short sleeves) with name tag. (x, y) = neck base.
    Skin and hands are drawn exactly like Oma's. brow: 0 neutral .. 1 angry, -1 worried/shocked."""
    def L(dx, dy):
        return (x + dx * sc, y + dy * sc)

    shL, shR = L(-112, 46), L(112, 46)
    if hands is None:
        hands = (L(-136, 300), L(136, 300))
    shL, shR = _lift(shL, hands[0], sc), _lift(shR, hands[1], sc)
    p.rect(*L(-28, -36), *L(28, 14), SKIN_D, w=4)
    # polo shirt
    p.poly([L(-72, 0), L(72, 0), L(118, 24), L(140, 80), L(150, 760), L(-150, 760), L(-140, 80), L(-118, 24)], POLO)
    # soft side shading
    p.poly([L(96, 120), L(136, 110), L(146, 760), L(110, 760)], POLO_D, w=0)
    # neck opening + placket with buttons
    p.poly([L(-30, -2), L(30, -2), L(16, 40), L(-16, 40)], SKIN_D, w=4)
    p.rect(*L(-16, 30), *L(16, 140), POLO_D, r=4 * sc, w=4)
    for i in range(2):
        p.ell(*L(0, 62 + i * 46), 6 * sc, 6 * sc, WHITE, w=3)
    # collar flaps
    p.poly([L(-74, 0), L(-30, -4), L(-12, 46), L(-58, 54)], POLO_L, w=4)
    p.poly([L(74, 0), L(30, -4), L(12, 46), L(58, 54)], POLO_L, w=4)
    # name tag (no real name - privacy)
    p.rect(*L(36, 120), *L(126, 170), WHITE, r=6 * sc, w=4)
    p.rect(*L(36, 120), *L(126, 133), POLO_D, r=4 * sc, w=0)
    p.text(*L(81, 152), "Alltags-", F_BOLD, 12 * sc, OUT)
    p.text(*L(81, 164), "begleiter", F_BOLD, 12 * sc, OUT)
    arm(p, shL, hands[0], POLO, SKIN, (136 * sc, 128 * sc), 48 * sc, bend=-1, hand_r=21 * sc * 1.08,
        hand_kind=hand_kinds[0], short=True, thumb_side=thumbs[0])
    arm(p, shR, hands[1], POLO, SKIN, (136 * sc, 128 * sc), 48 * sc, bend=1, hand_r=21 * sc * 1.08,
        hand_kind=hand_kinds[1], short=True, thumb_side=thumbs[1])

    hx, hy = L(look * 8, -116)
    p.ell(hx - 72 * sc, hy + 12 * sc, 15 * sc, 20 * sc, SKIN, w=4)
    p.ell(hx + 72 * sc, hy + 12 * sc, 15 * sc, 20 * sc, SKIN, w=4)
    p.ell(hx, hy + 6 * sc, 72 * sc, 82 * sc, SKIN)
    # hair
    p.poly([(hx - 76 * sc, hy + 4 * sc), (hx - 78 * sc, hy - 40 * sc), (hx - 50 * sc, hy - 78 * sc),
            (hx, hy - 92 * sc), (hx + 52 * sc, hy - 80 * sc), (hx + 80 * sc, hy - 44 * sc),
            (hx + 76 * sc, hy + 4 * sc), (hx + 62 * sc, hy - 30 * sc), (hx + 20 * sc, hy - 46 * sc),
            (hx - 10 * sc, hy - 36 * sc), (hx - 50 * sc, hy - 44 * sc), (hx - 64 * sc, hy - 24 * sc)], HAIR_BROWN)
    fx = hx + look * 16 * sc
    ey = hy + 6 * sc
    # stubble shadow
    p.ell(fx, ey + 52 * sc, 44 * sc, 22 * sc, lerp_col(SKIN, HAIR_BROWN, 0.12), w=0)
    for s in (-1, 1):
        ex = fx + s * 28 * sc
        if eyes == "wide":
            p.ell(ex, ey, 14 * sc, 15 * sc, WHITE, w=4)
            p.ell(ex, ey, 5 * sc, 5 * sc, OUT, w=0)
        elif eyes == "closed":
            p.arc(ex, ey - 2 * sc, 11 * sc, 7 * sc, 20, 160, OUT, 4 * sc)
        else:
            p.ell(ex + look * 3 * sc, ey, 7 * sc, 8 * sc, OUT, w=0)
            p.ell(ex + look * 3 * sc + 2 * sc, ey - 3 * sc, 2 * sc, 2 * sc, WHITE, w=0)
        # brows: inner end goes down when angry (brow>0), up when shocked (brow<0)
        inner = (ex - s * 14 * sc, ey - 26 * sc + brow * 10 * sc)
        outer = (ex + s * 16 * sc, ey - 30 * sc - brow * 4 * sc)
        p.line([inner, outer], HAIR_BROWN, 7 * sc)
    p.arc(fx + look * 4 * sc, ey + 24 * sc, 8 * sc, 7 * sc, 300, 80, SKIN_D, 4 * sc)
    my = ey + 50 * sc
    if mouth == "frown":
        p.arc(fx, my + 8 * sc, 20 * sc, 9 * sc, 205, 335, OUT, 5 * sc)
    elif mouth == "o":
        p.ell(fx, my, 9 * sc, 12 * sc, (120, 50, 52), w=4)
    elif mouth == "tight":
        p.line([(fx - 16 * sc, my), (fx + 16 * sc, my)], OUT, 5 * sc)
    else:
        p.arc(fx, my - 6 * sc, 18 * sc, 8 * sc, 20, 160, OUT, 4 * sc)
    if sweat > 0:
        sx, sy = hx + 62 * sc, hy - 30 * sc + sweat * 30 * sc
        p.poly([(sx, sy - 18 * sc), (sx + 10 * sc, sy), (sx, sy + 9 * sc), (sx - 10 * sc, sy)], (150, 210, 240), w=3)


# ------------------------------------------------------------------ props
def cup(p, x, y, sc=1.0, col=WHITE, fill=0.0, rim=(70, 120, 170)):
    """Tea cup on saucer; (x, y) = bottom centre of the saucer."""
    def L(dx, dy):
        return (x + dx * sc, y + dy * sc)
    p.ell(*L(0, -6), 72 * sc, 14 * sc, col)
    p.arc(*L(52, -48), 22 * sc, 20 * sc, 270, 110, OUT, 12 * sc)
    p.arc(*L(52, -48), 22 * sc, 20 * sc, 270, 110, col, 6 * sc)
    p.poly([L(-50, -76), L(50, -76), L(40, -20), L(28, -10), L(-28, -10), L(-40, -20)], col)
    p.ell(*L(0, -76), 50 * sc, 11 * sc, (240, 236, 228) if fill <= 0 else (150, 90, 50))
    if 0 < fill < 1:
        p.ell(*L(0, -76), 50 * sc, 11 * sc, (240, 236, 228))
        p.ell(*L(0, -76 + (1 - fill) * 6), 46 * sc * (0.6 + 0.4 * fill), 9 * sc * (0.6 + 0.4 * fill), (150, 90, 50), w=0)
    p.line([L(-46, -64), L(46, -64)], rim, 4 * sc, caps=False)


def steam(p, x, y, t, sc=1.0, alpha_col=(255, 255, 255), n=3):
    for i in range(n):
        ph = (t * 0.7 + i / n) % 1.0
        yy = y - ph * 120 * sc
        xx = x + (i - (n - 1) / 2) * 22 * sc + math.sin(t * 3 + i * 2) * 10 * sc
        r = (10 + ph * 6) * sc
        col = lerp_col(alpha_col, (235, 225, 210), ph)
        if ph < 0.85:
            p.line(bezier((xx, yy + 40 * sc), (xx + 18 * sc * math.sin(i + t * 2), yy + 20 * sc), (xx, yy)),
                   col, r * 0.6)


def cake(p, x, y, sc=1.0):
    """Cake on a stand; (x, y) = bottom of the stand."""
    def L(dx, dy):
        return (x + dx * sc, y + dy * sc)
    p.poly([L(-30, 0), L(30, 0), L(12, -40), L(-12, -40)], (230, 230, 236))
    p.ell(*L(0, -44), 120 * sc, 18 * sc, (236, 236, 242))
    # cake body with one slice missing (front-right)
    p.rect(*L(-96, -140), *L(96, -56), (236, 196, 140))
    p.ell(*L(0, -56), 96 * sc, 16 * sc, (236, 196, 140))
    p.rect(*L(-94, -112), *L(94, -96), (196, 80, 96), w=0)
    p.ell(*L(0, -140), 96 * sc, 18 * sc, (252, 240, 230))
    for i in range(7):
        a = i / 7 * math.pi * 2
        p.ell(x + math.cos(a) * 66 * sc, y - 144 * sc + math.sin(a) * 10 * sc, 10 * sc, 10 * sc, (200, 40, 60), w=3)
    for i in range(10):
        p.ell(*L(-86 + i * 19, -132), 10 * sc, 8 * sc, (252, 240, 230), w=0)


def teapot(p, x, y, sc=1.0, ang=0.0, col=(240, 244, 248), deco=(70, 120, 170)):
    """Teapot centred at (x, y); ang in degrees (positive tilts the spout down, spout points right).
    Returns the spout tip."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def R(dx, dy):
        return (x + (dx * ca - dy * sa) * sc, y + (dx * sa + dy * ca) * sc)
    # handle
    p.stroke([R(-66, -30), R(-104, -24), R(-104, 22), R(-66, 30)], col, 12 * sc)
    # spout
    p.poly([R(50, 10), R(98, -40), R(118, -52), R(110, -38), R(66, 34)], col)
    body = [R(70 * math.cos(a), 56 * math.sin(a) + 6) for a in (i / 32 * math.pi * 2 for i in range(32))]
    p.poly(body, col)
    p.poly([R(-40, -42), R(40, -42), R(30, -60), R(-30, -60)], col)
    p.ell(*R(0, -66), 10 * sc, 8 * sc, col, w=4)
    p.line([R(-60, 0), R(60, 0)], deco, 5 * sc, caps=False)
    for i in range(3):
        p.ell(*R(-30 + i * 30, 22), 7 * sc, 7 * sc, deco, w=0)
    return R(118, -52)


def window(p, x0, y0, x1, y1, sky_top, sky_bot, t=0.0, night=0.0, frame=True):
    """Window with sky, tree and roofs."""
    steps = 24
    for i in range(steps):
        ya = y0 + (y1 - y0) * i / steps
        yb = y0 + (y1 - y0) * (i + 1) / steps
        p.rect(x0, ya, x1, yb + 1, lerp_col(sky_top, sky_bot, i / (steps - 1)), w=0)
    if night > 0.5:
        for (sx, sy) in ((0.2, 0.15), (0.7, 0.1), (0.45, 0.25), (0.85, 0.3), (0.3, 0.38)):
            sparkle(p, x0 + (x1 - x0) * sx, y0 + (y1 - y0) * sy, 9, (255, 248, 220))
        p.ell(x0 + (x1 - x0) * 0.72, y0 + (y1 - y0) * 0.2, 34, 34, (255, 246, 214), w=0)
        p.ell(x0 + (x1 - x0) * 0.72 + 14, y0 + (y1 - y0) * 0.2 - 8, 30, 30, sky_top, w=0)
    # roofs
    roof = lerp_col((176, 120, 110), (60, 56, 80), night)
    wall = lerp_col((230, 214, 196), (80, 80, 104), night)
    yb = y1 - (y1 - y0) * 0.28
    for i, (a, b) in enumerate(((0.0, 0.4), (0.38, 0.75), (0.7, 1.0))):
        xa, xb = x0 + (x1 - x0) * a, x0 + (x1 - x0) * b
        top = yb - 30 - 30 * (i % 2)
        p.rect(xa, top, xb, y1, wall, w=0)
        p.poly([(xa - 10, top), ((xa + xb) / 2, top - 70), (xb + 10, top)], roof, w=0)
        lit = (255, 220, 140) if night > 0.5 else lerp_col((150, 190, 220), (110, 120, 150), night)
        p.rect(xa + 24, top + 30, xa + 54, top + 66, lit, w=0)
    # tree
    tree = lerp_col((110, 168, 96), (48, 70, 70), night)
    sway = math.sin(t * 1.2) * 6
    p.rect(x0 + 60, y1 - 200, x0 + 80, y1, lerp_col((120, 90, 70), (50, 44, 50), night), w=0)
    for (dx, dy, r) in ((70, 260, 70), (30, 220, 54), (110, 220, 56), (70, 180, 52)):
        p.ell(x0 + dx + sway, y1 - dy, r, r, tree, w=0)
    if frame:
        window_frame(p, x0, y0, x1, y1)


def window_frame(p, x0, y0, x1, y1):
    p.rect(x0, y0, x1, y1, None, ol=(250, 248, 244), w=22)
    p.rect(x0 - 11, y0 - 11, x1 + 11, y1 + 11, None, ol=OUT, w=5)
    p.rect(x0 + 11, y0 + 11, x1 - 11, y1 - 11, None, ol=OUT, w=4)
    mx, my = (x0 + x1) / 2, y0 + (y1 - y0) * 0.42
    p.rect(mx - 8, y0, mx + 8, y1, (250, 248, 244), w=4)
    p.rect(x0, my - 8, x1, my + 8, (250, 248, 244), w=4)
    # sill
    p.rect(x0 - 40, y1 + 6, x1 + 40, y1 + 36, (250, 248, 244), r=6)


def curtain(p, x, y0, y1, w, col, t, side=1):
    """Curtain hanging from y0; side=-1 left curtain, 1 right curtain. Sways with t."""
    sway = math.sin(t * 1.4 + side) * 14
    dark = lerp_col(col, OUT, 0.18)
    pts = [(x, y0), (x + side * w, y0)]
    pts += [(x + side * (w * 0.62) + sway, y1)]
    pts += [(x + sway * 0.3 - side * 10, y1)]
    p.poly(pts, col)
    for i in range(1, 4):
        fx0 = x + side * w * i / 4
        fx1 = x + side * (w * 0.62) * i / 4 + sway * (0.3 + 0.7 * i / 4)
        p.line([(fx0, y0 + 10), (fx1, y1 - 10)], dark, 4)
    p.rect(min(x, x + side * w) - 20, y0 - 18, max(x, x + side * w) + 20, y0 + 4, WOOD_D, r=8)


def wallpaper(p, col, stripe, step=72, sw=26, y0=0, y1=H):
    p.rect(0, y0, W, y1, col, w=0)
    for x in range(0, W + step, step):
        p.rect(x, y0, x + sw, y1, stripe, w=0)


def photo_frame(p, x, y, w, h, col=WOOD_D, people=1, bg=(206, 224, 232)):
    p.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, col, r=4)
    p.rect(x - w / 2 + 10, y - h / 2 + 10, x + w / 2 - 10, y + h / 2 - 10, bg, w=3)
    for i in range(people):
        px = x + (i - (people - 1) / 2) * w * 0.32
        hr = min(w, h) * 0.13
        p.ell(px, y + h / 2 - 10 - hr * 1.6, hr * 1.5, hr * 1.6, (160, 120, 150), w=3)
        p.ell(px, y - hr * 0.6, hr, hr * 1.05, SKIN, w=3)
        p.arc(px, y - hr * 0.9, hr * 1.1, hr * 1.05, 180, 360, HAIR_BROWN, hr * 0.6)


# ------------------------------------------------------------------ captions
def _parse(text):
    words = []
    for w_ in text.split():
        hl = w_.startswith("*") or "*" in w_
        words.append((w_.replace("*", ""), hl))
    return words


@lru_cache(maxsize=64)
def caption_image(text, size=92, max_w=960, col=WHITE, hl_col=YELLOW):
    words = _parse(text)
    while True:
        f = font(F_CAP, size)
        space = f.getlength(" ")
        lines, cur, cw = [], [], 0
        for wd, hl in words:
            wl = f.getlength(wd)
            if cur and cw + space + wl > max_w:
                lines.append(cur)
                cur, cw = [], 0
            cur.append((wd, hl, wl))
            cw += (space if len(cur) > 1 else 0) + wl
        lines.append(cur)
        if len(lines) <= 3 or size <= 56:
            break
        size -= 4
    lh = int(size * 1.22)
    pad = 40
    bw = max_w + pad * 2
    bh = lh * len(lines) + pad * 2
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    widest = max(sum(w_ for _, _, w_ in ln) + space * (len(ln) - 1) for ln in lines)
    d.rounded_rectangle([bw / 2 - widest / 2 - 30, pad - 14, bw / 2 + widest / 2 + 30, bh - pad + 14],
                        radius=34, fill=(16, 12, 14, 105))
    stroke = max(5, size // 11)
    for li, ln in enumerate(lines):
        tw = sum(w_ for _, _, w_ in ln) + space * (len(ln) - 1)
        x = (bw - tw) / 2
        y = pad + li * lh + lh / 2
        for wd, hl, wl in ln:
            d.text((x, y), wd, font=f, fill=hl_col if hl else col, anchor="lm",
                   stroke_width=stroke, stroke_fill=(18, 14, 16))
            x += wl + space
    # soft drop shadow
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    a = im.split()[3].filter(ImageFilter.GaussianBlur(10))
    sh.putalpha(a.point(lambda v: int(v * 0.55)))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (0, 8))
    out.alpha_composite(im)
    return out


def draw_caption(frame, text, t_local, cy, animate=True):
    img = caption_image(text)
    u = 1.0 if not animate else clamp01(t_local / 0.22)
    s = lerp(0.86, 1.0, ease_back(u)) if animate else 1.0
    if s != 1.0:
        img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BICUBIC)
    if u < 1.0:
        a = img.split()[3].point(lambda v: int(v * u))
        img = img.copy()
        img.putalpha(a)
    frame.alpha_composite(img, (int(W / 2 - img.width / 2), int(cy - img.height / 2)))


@lru_cache(maxsize=1)
def vignette(strength=110):
    m = Image.new("L", (W // 4, H // 4), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([-W // 8, -H // 16, W // 4 + W // 8, H // 4 + H // 16], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(40)).resize((W, H), Image.BILINEAR)
    a = m.point(lambda v: int((255 - v) / 255 * strength))
    v = Image.new("RGBA", (W, H), (20, 10, 16, 0))
    v.putalpha(a)
    return v


# ------------------------------------------------------------------ camera
def camera(world, zoom=1.0, cx=W / 2, cy=H / 2, shake=(0.0, 0.0)):
    """Crop the 2x world around (cx, cy) in logical coords and scale to 1080x1920."""
    bw, bh = WW / zoom, WH / zoom
    x0 = cx * SS - bw / 2 + shake[0] * SS
    y0 = cy * SS - bh / 2 + shake[1] * SS
    x0 = min(max(x0, 0), WW - bw)
    y0 = min(max(y0, 0), WH - bh)
    return world.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + bw, y0 + bh))


def new_world(col=(0, 0, 0)):
    return Image.new("RGB", (WW, WH), col)


# ------------------------------------------------------------------ video
class Video:
    """scenes: [(start, end, fn(t_local, t_global) -> RGB 1080x1920 image)],
    captions: [(start, end, text)], fade: crossfade seconds at scene starts."""

    def __init__(self, scenes, captions, duration, caption_y=600, fade=0.25, hard_cuts=(), caption_ys=None,
                 vignette_strength=110, audio=None, timewarp=None, transitions=None, sfx=None):
        self.scenes = scenes
        self.captions = captions
        self.duration = duration
        self.caption_y = caption_y
        self.caption_ys = caption_ys or {}
        self.fade = fade
        self.hard_cuts = set(hard_cuts)
        self.vig = vignette_strength
        self.audio = audio                  # voiceover file (None = silent track)
        self.sfx = sfx or []                # [(file, video_time, gain_db, max_len or None)]
        self.transitions = transitions or {}  # {scene_start: "fade" | "whip" | "flash" | "cut"}
        self.timewarp = timewarp            # [(t_video, t_story), ...] so the picture follows the voice

    def story_time(self, t):
        if not self.timewarp:
            return t
        ks = self.timewarp
        if t <= ks[0][0]:
            return ks[0][1]
        for (a0, b0), (a1, b1) in zip(ks, ks[1:]):
            if t <= a1:
                return b0 + (b1 - b0) * (t - a0) / (a1 - a0)
        return ks[-1][1]

    def video_time(self, s):
        """Inverse of story_time: story time -> video time."""
        if not self.timewarp:
            return s
        ks = self.timewarp
        if s <= ks[0][1]:
            return ks[0][0]
        for (a0, b0), (a1, b1) in zip(ks, ks[1:]):
            if s <= b1:
                return a0 + (a1 - a0) * (s - b0) / (b1 - b0)
        return ks[-1][0]

    def scene_frame(self, i, t):
        s, e, fn = self.scenes[i]
        return fn(t - s, t).convert("RGBA")

    def frame(self, t):
        t = self.story_time(t)
        idx = max(i for i, (s, _, _) in enumerate(self.scenes) if t >= s - 1e-9)
        s = self.scenes[idx][0]
        kind = self.transitions.get(s, "cut" if s in self.hard_cuts else "fade")
        img = self.scene_frame(idx, t)
        if idx > 0 and kind == "fade" and t - s < self.fade:
            prev = self.scene_frame(idx - 1, t)
            img = Image.blend(prev, img, ease_io((t - s) / self.fade))
        elif idx > 0 and kind == "whip" and t - s < WHIP:
            # fast swipe: old shot flies out to the left, new one in from the right, motion-blurred
            u = ease_io((t - s) / WHIP)
            prev = self.scene_frame(idx - 1, t)
            off = int(u * W)
            canvas = Image.new("RGBA", (W, H))
            canvas.paste(_hblur(prev, 1 - abs(u - 0.5) * 2), (-off, 0))
            canvas.paste(_hblur(img, 1 - abs(u - 0.5) * 2), (W - off, 0))
            img = canvas
        elif kind == "flash" and t - s < 0.3:
            a = 1 - (t - s) / 0.3
            img = Image.blend(img, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.9 * a * a)
        if self.vig:
            img.alpha_composite(vignette(self.vig))
        for ci, (cs, ce, text) in enumerate(self.captions):
            if cs - 1e-9 <= t < ce:
                cy = self.caption_ys.get(ci, self.caption_y)
                draw_caption(img, text, t - cs, cy, animate=ci > 0)   # the very first text stands at 0:00
        return img.convert("RGB")

    def render(self, out, preview=None, workers=None):
        out = Path(out)
        if preview:
            sd = out.parent / "build" / "stills"
            sd.mkdir(parents=True, exist_ok=True)
            for ts in preview:
                self.frame(float(ts)).save(sd / f"{out.stem}_{float(ts):05.2f}.png")
            print("stills ->", sd)
            return
        n = int(round(self.duration * FPS))
        cmd = ["ffmpeg", "-y", "-loglevel", "error",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
               "-f", "lavfi", "-i", f"anullsrc=channel_layout=stereo:sample_rate=44100:d={self.duration}"]
        if self.audio or self.sfx:
            # voice: gentle high-pass, light compression, loudness for TikTok; padded with silence.
            # sound effects: leading silence trimmed, faded out, placed at their video time, mixed under the voice
            fc, mix = [], ["[1:a]"]
            k = 2
            if self.audio:
                cmd += ["-i", str(self.audio)]
                fc.append(f"[{k}:a]highpass=f=80,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=120,"
                          "loudnorm=I=-15:TP=-1.5:LRA=9,aresample=44100,aformat=channel_layouts=stereo[v]")
                mix.append("[v]")
                k += 1
            for j, (f, at, gain, ln) in enumerate(self.sfx):
                cmd += ["-i", str(f)]
                ch = (f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo,"
                      "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.02")
                if ln:
                    ch += f",atrim=end={ln},afade=t=out:st={max(0.0, ln - min(0.4, ln * 0.4))}:d={min(0.4, ln * 0.4)}"
                ms = int(round(max(0.0, at) * 1000))
                ch += f",volume={gain}dB,adelay={ms}|{ms}[x{j}]"
                fc.append(ch)
                mix.append(f"[x{j}]")
                k += 1
            fc.append("".join(mix) + f"amix=inputs={len(mix)}:duration=first:normalize=0,"
                      "alimiter=limit=0.89:level=false[a]")
            cmd += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-t", str(self.duration), "-movflags", "+faststart", str(out)]
        ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        _VIDEO[0] = self
        with Pool(workers or os.cpu_count()) as pool:
            for k, buf in enumerate(pool.imap(_render_idx, range(n), chunksize=6)):
                ff.stdin.write(buf)
                if k % 60 == 0:
                    print(f"  frame {k}/{n}", flush=True)
        ff.stdin.close()
        ff.wait()
        print("wrote", out)


WHIP = 0.28


def _hblur(img, amount):
    """Cheap horizontal motion blur."""
    if amount <= 0.05:
        return img
    k = max(2, int(48 * amount))
    return img.resize((max(8, W // k), H), Image.BILINEAR).resize((W, H), Image.BILINEAR)


def burst(p, x, y, r0, r1, n=10, col=WHITE, w=10, rot=0.0):
    """Impact / pop lines radiating from (x, y)."""
    for i in range(n):
        a = rot + i / n * math.pi * 2
        p.line([(x + math.cos(a) * r0, y + math.sin(a) * r0), (x + math.cos(a) * r1, y + math.sin(a) * r1)], col, w)


_VIDEO = [None]


def _render_idx(i):
    return _VIDEO[0].frame(i / FPS).tobytes()
