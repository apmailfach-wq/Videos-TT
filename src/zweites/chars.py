"""Adult, cinematic 2D characters (cel shading, soft shadows) for 'Ein zweites Mal'.

All shapes are drawn in head units: head centre (0, 0), eyes at y≈0.08, chin at y≈1.08.
`portrait(spec)` returns an RGBA image plus the pixel position of the head centre.
"""
import json
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

INK = (28, 22, 24)

CAST = {
    # older brother – "DU"
    "du": dict(skin=(226, 182, 150), hair=(58, 40, 30), hair_hi=(104, 76, 58), iris=(96, 72, 46), style="short",
               jaw="male", stubble=0.55, brow_col=(50, 36, 28), bags=0.6, age=33),
    # younger brother – neurosurgeon
    "bro": dict(skin=(236, 196, 166), hair=(196, 156, 92), hair_hi=(236, 206, 140), iris=(80, 120, 150),
                style="side", jaw="male", stubble=0.0, brow_col=(150, 112, 62), bags=0.2, age=30),
    # younger brother as a teenager (flashback)
    "teen": dict(skin=(238, 198, 168), hair=(196, 156, 92), hair_hi=(236, 206, 140), iris=(80, 120, 150),
                 style="side", jaw="teen", stubble=0.0, brow_col=(150, 112, 62), bags=0.0, age=19),
    # older brother at 23 (flashback, photo)
    "du23": dict(skin=(230, 188, 156), hair=(58, 40, 30), hair_hi=(104, 76, 58), iris=(96, 72, 46), style="short",
                 jaw="male", stubble=0.0, brow_col=(50, 36, 28), bags=0.0, age=23),
    # mother of the patient
    "mom": dict(skin=(236, 200, 180), hair=(214, 212, 210), hair_hi=(250, 250, 248), iris=(84, 108, 128), style="curls",
                jaw="female", stubble=0.0, brow_col=(160, 152, 146), bags=1.0, age=70, lips=(170, 108, 110),
                glasses=(150, 110, 70)),
    # the patient (photo only)
    "son": dict(skin=(230, 186, 152), hair=(40, 30, 24), hair_hi=(90, 70, 56), iris=(70, 50, 30), style="short",
                jaw="male", stubble=0.2, brow_col=(36, 26, 20), bags=0.0, age=27),
    # his pregnant girlfriend (photo only)
    "gf": dict(skin=(240, 204, 178), hair=(120, 64, 40), hair_hi=(176, 110, 74), iris=(70, 110, 80), style="long",
               jaw="female", stubble=0.0, brow_col=(90, 50, 34), bags=0.0, age=26, lips=(196, 104, 100)),
    "cop": dict(skin=(222, 180, 148), hair=(40, 40, 44), hair_hi=(80, 80, 86), iris=(60, 60, 60), style="buzz",
                jaw="male", stubble=0.3, brow_col=(36, 36, 40), bags=0.3, age=45),
}

OUTFITS = {
    "hoodie": dict(base=(70, 82, 86), dark=(46, 54, 58), kind="hoodie"),
    "jacket": dict(base=(48, 52, 58), dark=(30, 32, 38), kind="jacket"),
    "scrubs": dict(base=(52, 104, 112), dark=(34, 74, 80), kind="scrubs"),
    "coat": dict(base=(238, 240, 242), dark=(196, 202, 210), kind="coat"),
    "wool": dict(base=(62, 66, 74), dark=(40, 42, 50), kind="wool"),
    "cardigan": dict(base=(178, 156, 128), dark=(140, 120, 96), kind="cardigan"),
    "knit": dict(base=(118, 50, 62), dark=(88, 36, 46), kind="knit"),
    "teenhood": dict(base=(150, 46, 44), dark=(104, 30, 30), kind="hoodie"),
    "police": dict(base=(40, 56, 86), dark=(26, 36, 58), kind="jacket"),
    "shirt": dict(base=(214, 218, 226), dark=(170, 176, 190), kind="shirt"),
    "dress": dict(base=(196, 150, 160), dark=(160, 116, 126), kind="shirt"),
}

EXPR = {
    # brow: (inner raise, outer raise, squeeze) · lid: openness · smile: mouth corners (-1 sad .. 1 happy)
    "neutral": dict(brow=(0.0, 0.0, 0.0), lid=1.0, smile=0.0),
    "serious": dict(brow=(-0.04, 0.01, 0.04), lid=0.82, smile=-0.25),
    "sad": dict(brow=(0.11, -0.05, 0.03), lid=0.78, smile=-0.7),
    "fear": dict(brow=(0.14, 0.05, 0.04), lid=1.18, smile=-0.45),
    "shock": dict(brow=(0.15, 0.1, 0.0), lid=1.28, smile=-0.2),
    "shame": dict(brow=(0.1, -0.06, 0.04), lid=0.55, smile=-0.75),
    "confident": dict(brow=(-0.02, 0.03, 0.0), lid=0.86, smile=0.55),
    "happy": dict(brow=(0.03, 0.03, 0.0), lid=0.78, smile=1.0),
    "despair": dict(brow=(0.17, -0.06, 0.05), lid=0.88, smile=-0.95),
    "grief": dict(brow=(0.16, -0.08, 0.05), lid=0.66, smile=-1.0),
    "torn": dict(brow=(0.12, -0.02, 0.05), lid=0.8, smile=-0.55),
}


def mix(a, b, t):
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


class U:
    """Unit pen: unit coords -> pixels."""

    def __init__(self, size, k, ox, oy, mode="RGBA"):
        self.im = Image.new(mode, size, 0 if mode == "L" else (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.k, self.ox, self.oy = k, ox, oy

    def p(self, x, y):
        return (self.ox + x * self.k, self.oy + y * self.k)

    def poly(self, pts, fill):
        self.d.polygon([self.p(*q) for q in pts], fill=fill)

    def ell(self, cx, cy, rx, ry, fill):
        x, y = self.p(cx, cy)
        self.d.ellipse([x - rx * self.k, y - ry * self.k, x + rx * self.k, y + ry * self.k], fill=fill)

    def line(self, pts, fill, w):
        q = [self.p(*a) for a in pts]
        ww = max(1, int(round(w * self.k)))
        self.d.line(q, fill=fill, width=ww, joint="curve")
        r = ww / 2
        for x, y in (q[0], q[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def bez(p0, p1, p2, n=14):
    out = []
    for i in range(n):
        t = i / (n - 1)
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


def ell_pts(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))
            for a in np.linspace(a0, a1, n)]


def head_outline(jaw):
    if jaw == "female":
        top = ell_pts(0, -0.05, 0.74, 0.95, 180, 360, 26)
        right = [(0.74, 0.2), (0.7, 0.45)] + bez((0.66, 0.6), (0.48, 0.95), (0.0, 1.05), 10)
        w = 0.74
    elif jaw == "teen":
        top = ell_pts(0, -0.05, 0.77, 0.95, 180, 360, 26)
        right = [(0.77, 0.2), (0.73, 0.45)] + bez((0.7, 0.58), (0.5, 0.98), (0.0, 1.04), 10)
        w = 0.77
    else:
        top = ell_pts(0, -0.05, 0.79, 0.95, 180, 360, 26)
        right = [(0.79, 0.2), (0.77, 0.45), (0.72, 0.64), (0.55, 0.88), (0.3, 1.02), (0.14, 1.08), (0.0, 1.09)]
        w = 0.79
    left = [(-x, y) for x, y in reversed(right)]
    return top + right + left[1:], w


def body_shape(kind):
    """Shoulders/torso polygon in head units (neck base ≈ y 1.25)."""
    return [(-0.42, 1.3), (0.42, 1.3), (1.15, 1.48), (1.62, 1.75), (1.85, 2.4), (1.95, 3.4), (2.0, 5.2), (2.05, 9.5),
            (-2.05, 9.5), (-2.0, 5.2), (-1.95, 3.4), (-1.85, 2.4), (-1.62, 1.75), (-1.15, 1.48)]


def eye_shape(cx, cy, open_, side, w=0.235, h=0.16):
    """Almond: inner corner -> outer corner (upper lid), back along lower lid."""
    xi, xo = cx - side * w, cx + side * w
    up = bez((xi, cy + 0.005), (cx - side * 0.01, cy - h * 1.9 * open_), (xo, cy - 0.012), 14)
    lo = bez((xo, cy - 0.012), (cx + side * 0.01, cy + h * 1.15 * max(0.35, open_)), (xi, cy + 0.005), 14)
    return up, lo


@lru_cache(20)
def portrait_cached(key):
    return _portrait(json.loads(key))


def portrait(**spec):
    return portrait_cached(json.dumps(spec, sort_keys=True))


def _portrait(sp):
    who = CAST[sp["who"]]
    R = sp["r"]                              # pixels per head unit (final)
    ss = 2 if R < 300 else 1
    k = R * ss
    ext = sp.get("ext", (2.3, 1.5, 2.3, 4.2))   # left, top, right, bottom
    W, H = int((ext[0] + ext[2]) * k), int((ext[1] + ext[3]) * k)
    ox, oy = ext[0] * k, ext[1] * k
    ex = dict(EXPR[sp.get("expr", "neutral")])
    skin = tuple(sp.get("skin", who["skin"]))
    if sp.get("pale"):
        skin = mix(skin, (214, 210, 200), 0.55)
    sk_d = mix(shade(skin, 0.78), (120, 70, 90), 0.12)
    sk_dd = shade(sk_d, 0.82)
    sk_l = mix(skin, (255, 246, 236), 0.35)
    look = sp.get("look", (0.0, 0.0))
    turn = sp.get("turn", 0.0)               # -1..1 small head yaw (feature shift)
    tilt = sp.get("tilt", 0.0)               # head down (+) shifts features
    mouth_open = sp.get("mouth", 0.0)
    blink = sp.get("blink", 0.0)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def layer():
        return U((W, H), k, ox, oy)

    def mask():
        return U((W, H), k, ox, oy, "L")

    fx = turn * 0.09
    fy = tilt * 0.06
    outline, hw = head_outline(who["jaw"])
    oc = OUTFITS[sp.get("outfit", "hoodie")]

    # ---------------- back hair (bun / long)
    if who["style"] == "bun":
        L = layer()
        L.ell(0.55 * (1 if turn >= 0 else -1) * 0.2, -0.55, 0.42, 0.36, who["hair"])
        L.ell(-0.62, 0.1, 0.2, 0.28, who["hair"])
        out.alpha_composite(L.im)
    if who["style"] == "long":
        L = layer()
        L.poly([(-0.95, -0.3), (0.95, -0.3), (1.05, 1.5), (0.7, 1.9), (-0.7, 1.9), (-1.05, 1.5)], who["hair"])
        out.alpha_composite(L.im)

    # ---------------- body / clothes
    L = layer()
    L.poly([(-0.36, 0.6), (0.36, 0.6), (0.4, 1.55), (-0.4, 1.55)], skin)          # neck
    L.poly([(0.08, 0.6), (0.36, 0.6), (0.4, 1.55), (0.12, 1.55)], sk_d)           # neck shadow side
    L.poly([(-0.36, 0.85), (0.36, 0.85), (0.36, 1.08), (-0.36, 1.08)], sk_dd)    # under-jaw shadow
    body = body_shape(oc["kind"])
    L.poly(body, oc["base"])
    kind = oc["kind"]
    if kind == "hoodie":
        L.poly([(-0.75, 1.35), (-0.3, 1.25), (0.3, 1.25), (0.75, 1.35), (0.55, 1.7), (-0.55, 1.7)], oc["dark"])
        L.poly([(-0.42, 1.28), (0.42, 1.28), (0.3, 1.55), (-0.3, 1.55)], shade(oc["base"], 0.6))
        for sx in (-0.18, 0.2):
            L.line([(sx, 1.6), (sx * 1.15, 2.45)], (220, 220, 214), 0.035)
    elif kind in ("scrubs",):
        L.poly([(-0.42, 1.42), (0.42, 1.42), (0.0, 2.05)], skin)
        L.poly([(0.0, 2.05), (0.42, 1.42), (0.3, 1.42), (0.0, 1.92)], sk_d)
        L.line([(-0.46, 1.4), (0.0, 2.1), (0.46, 1.4)], oc["dark"], 0.05)
        L.poly([(0.7, 2.7), (1.2, 2.7), (1.2, 3.25), (0.7, 3.25)], oc["dark"])
    elif kind == "coat":
        L.poly([(-0.5, 1.42), (0.5, 1.42), (0.0, 2.5)], (44, 62, 92))
        L.poly([(-0.5, 1.42), (0.0, 2.5), (-0.05, 5.2), (-1.0, 5.2), (-0.85, 2.3)], oc["base"])
        L.poly([(0.5, 1.42), (0.0, 2.5), (0.05, 5.2), (1.0, 5.2), (0.85, 2.3)], oc["base"])
        L.line([(0.5, 1.42), (0.85, 2.3), (0.0, 2.5)], shade(oc["dark"], 0.85), 0.025)
        L.line([(-0.5, 1.42), (-0.85, 2.3), (0.0, 2.5)], shade(oc["dark"], 0.85), 0.025)
        L.poly([(-1.35, 2.75), (-0.8, 2.75), (-0.8, 3.1), (-1.35, 3.1)], (250, 252, 255))
        L.poly([(-1.35, 2.75), (-0.8, 2.75), (-0.8, 2.85), (-1.35, 2.85)], (60, 110, 170))
        if sp.get("stetho", True):
            L.line([(-0.42, 1.5), (-0.75, 2.2), (-0.55, 2.9)], (70, 74, 84), 0.04)
            L.line([(0.42, 1.5), (0.7, 2.1)], (70, 74, 84), 0.04)
    elif kind in ("jacket", "wool"):
        L.poly([(-0.75, 1.3), (-0.38, 1.25), (-0.2, 2.0), (-0.6, 2.2)], oc["dark"])
        L.poly([(0.75, 1.3), (0.38, 1.25), (0.2, 2.0), (0.6, 2.2)], oc["dark"])
        L.poly([(-0.3, 1.35), (0.3, 1.35), (0.0, 2.1)], (40, 40, 44) if sp["who"] != "bro" else (44, 62, 92))
        L.line([(0.0, 2.1), (0.0, 5.2)], shade(oc["dark"], 0.7), 0.03)
    elif kind == "cardigan":
        L.poly([(-0.42, 1.38), (0.42, 1.38), (0.0, 2.3)], (236, 230, 220))
        L.poly([(-0.42, 1.38), (0.0, 2.3), (0.0, 5.2), (-0.15, 5.2)], oc["dark"])
        for y in (2.6, 3.1, 3.6):
            L.ell(0.05, y, 0.045, 0.045, (110, 88, 66))
    elif kind == "shirt":
        L.poly([(-0.42, 1.38), (0.42, 1.38), (0.2, 1.75), (-0.2, 1.75)], oc["dark"])
    elif kind == "knit":          # round-neck jumper over a white blouse collar, thin necklace
        L.ell(0, 1.38, 0.52, 0.3, shade(oc["base"], 0.8))
        L.ell(0, 1.36, 0.44, 0.24, (240, 236, 228))
        L.poly([(-0.36, 1.3), (0.0, 1.55), (-0.08, 1.66), (-0.42, 1.44)], (250, 248, 242))
        L.poly([(0.36, 1.3), (0.0, 1.55), (0.08, 1.66), (0.42, 1.44)], (250, 248, 242))
        L.poly([(-0.36, 1.3), (0.36, 1.3), (0.0, 1.55)], skin)
        L.line(bez((-0.5, 1.5), (0.0, 2.15), (0.5, 1.5), 16), (226, 214, 180), 0.022)
        L.ell(0, 1.84, 0.06, 0.07, (232, 222, 196))
        for y in (2.6, 3.4, 4.2):   # knit ribs
            L.line([(-1.7, y), (1.7, y)], shade(oc["base"], 0.9), 0.02)
    if sp.get("cuffs_on_shoulder"):
        pass
    out.alpha_composite(L.im)

    # ---------------- ears
    L = layer()
    for s in (-1, 1):
        L.ell(s * (hw - 0.02) + fx * 0.3, 0.2 + fy, 0.13, 0.22, skin if s < 0 else sk_d)
        L.ell(s * (hw - 0.0) + fx * 0.3, 0.2 + fy, 0.06, 0.13, sk_dd)
    out.alpha_composite(L.im)

    # ---------------- head with soft cel shading
    hm = mask()
    hm.poly(outline, 255)
    head = Image.new("RGBA", (W, H), skin + (255,))
    shadow = mask()
    shadow.poly(outline, 255)
    lit = mask()
    lit.ell(-0.32 + fx, -0.15, 0.95, 1.28, 255)
    sh = ImageChops.subtract(shadow.im, lit.im).filter(ImageFilter.GaussianBlur(0.05 * k))
    head.paste(Image.new("RGBA", (W, H), sk_d + (255,)), (0, 0), sh)
    soft = mask()
    soft.ell(-0.32 + fx, 0.2 + fy, 0.27, 0.17, 100)           # eye socket shadows
    soft.ell(0.37 + fx, 0.2 + fy, 0.27, 0.17, 130)
    soft.ell(0.02 + fx, 0.62 + fy, 0.17, 0.05, 140)            # under nose
    soft.ell(0.0 + fx, 0.98, 0.3, 0.07, 150)                    # under lip/chin
    soft.ell(-0.52 + fx, 0.5 + fy, 0.18, 0.12, 60)            # cheek
    soft_im = soft.im.filter(ImageFilter.GaussianBlur(0.08 * k))
    head.paste(Image.new("RGBA", (W, H), sk_dd + (255,)), (0, 0), soft_im.point(lambda v: v // 2))
    hl = mask()
    hl.ell(-0.42 + fx, -0.45, 0.22, 0.14, 110)                  # forehead highlight
    hl.ell(-0.1 + fx, 0.4 + fy, 0.05, 0.1, 120)                 # nose bridge
    hl.ell(-0.5 + fx, 0.35 + fy, 0.12, 0.06, 70)
    head.paste(Image.new("RGBA", (W, H), sk_l + (255,)), (0, 0), hl.im.filter(ImageFilter.GaussianBlur(0.05 * k)))
    if sp.get("flush"):                                          # crying flush on nose/cheeks
        fl = mask()
        fl.ell(0.0 + fx, 0.42 + fy, 0.12, 0.1, 120)
        fl.ell(-0.42 + fx, 0.42 + fy, 0.18, 0.1, 80)
        fl.ell(0.42 + fx, 0.42 + fy, 0.18, 0.1, 80)
        head.paste(Image.new("RGBA", (W, H), (214, 120, 120, 255)), (0, 0),
                   fl.im.filter(ImageFilter.GaussianBlur(0.06 * k)))
    # stubble
    if who["stubble"] > 0:
        rng = np.random.default_rng(3)
        st = mask()
        for _ in range(int(900 * who["stubble"])):
            x, y = rng.uniform(-0.8, 0.8), rng.uniform(0.45, 1.1)
            if (x / 0.78) ** 2 + ((y - 0.45) / 0.68) ** 2 > 1:
                continue
            if abs(x) < 0.2 and 0.62 < y < 0.86:
                continue
            st.ell(x + fx, y + fy * 0.5, 0.006, 0.006, 255)
        st_im = st.im.filter(ImageFilter.GaussianBlur(0.006 * k)).point(lambda v: int(v * 0.28))
        head.paste(Image.new("RGBA", (W, H), shade(who["hair"], 0.9) + (255,)), (0, 0), st_im)
        jaw = mask()
        jaw.poly([(x, y) for x, y in outline if y > 0.45], 70)
        jaw.ell(fx, 0.75, 0.17, 0.1, 0)
        head.paste(Image.new("RGBA", (W, H), shade(who["hair"], 1.1) + (255,)), (0, 0),
                   jaw.im.filter(ImageFilter.GaussianBlur(0.05 * k)).point(lambda v: int(v * who["stubble"] * 0.9)))
    if who["age"] > 45:  # wrinkles
        W2 = layer()
        for s in (-1, 1):
            W2.line(bez((s * 0.2 + fx, 0.58 + fy), (s * 0.3 + fx, 0.72 + fy), (s * 0.27 + fx, 0.86 + fy), 8),
                    sk_dd + (80,), 0.01)
            W2.line([(s * 0.5 + fx, 0.13 + fy), (s * 0.56 + fx, 0.16 + fy)], sk_dd + (140,), 0.01)
        W2.line([(-0.25 + fx, -0.42), (0.25 + fx, -0.42)], sk_dd + (90,), 0.01)
        if who["age"] > 60:   # old age: forehead furrows, crow's feet, deeper folds, lip lines, sagging jowls
            for i, yy in enumerate((-0.52, -0.32)):
                W2.line(bez((-0.3 + fx, yy + 0.02), (fx, yy - 0.03), (0.3 + fx, yy + 0.02), 10), sk_dd + (85,), 0.01)
            for s in (-1, 1):
                ox_ = s * 0.56 + fx
                for a in (-0.06, 0.0, 0.06):
                    W2.line([(ox_, 0.07 + fy + a * 0.6), (ox_ + s * 0.09, 0.07 + fy + a * 1.6)], sk_dd + (120,), 0.009)
                W2.line(bez((s * 0.2 + fx, 0.58 + fy), (s * 0.33 + fx, 0.74 + fy), (s * 0.3 + fx, 0.92 + fy), 8),
                        sk_dd + (110,), 0.014)
                W2.line(bez((s * 0.3 + fx, 0.86 + fy), (s * 0.36 + fx, 0.98 + fy), (s * 0.3 + fx, 1.08 + fy), 8),
                        sk_dd + (90,), 0.012)
                W2.line(bez((s * 0.2 + fx, 0.28 + fy), (s * 0.33 + fx, 0.33 + fy), (s * 0.45 + fx, 0.3 + fy), 8),
                        sk_dd + (90,), 0.01)
                for dx in (0.05, 0.11):
                    W2.line([(s * dx + fx, 0.66 + fy), (s * dx + fx, 0.71 + fy)], sk_dd + (70,), 0.006)
        head.alpha_composite(W2.im)
    out.paste(head, (0, 0), hm.im)

    # ---------------- eyes
    F = layer()
    ey = 0.07 + fy
    lid = (0.35 + 0.65 * ex["lid"]) * (1 - blink)
    bi, bo, bq = ex["brow"]
    for s in (-1, 1):
        cx = s * 0.325 + fx * (1.15 if s > 0 else 0.85)
        if who["bags"] > 0:
            F.line(bez((cx - 0.17, ey + 0.17), (cx, ey + 0.23), (cx + 0.17, ey + 0.17), 10),
                   sk_dd + (int(130 * who["bags"]),), 0.012)
        if lid < 0.12:
            F.line(bez((cx - s * 0.215, ey + 0.01), (cx, ey + 0.06), (cx + s * 0.215, ey - 0.005), 12), INK, 0.028)
            continue
        up, lo = eye_shape(cx, ey, lid, s)
        sclera = (244, 240, 234) if not sp.get("red_eyes") else (240, 214, 210)
        F.poly(up + lo, sclera)
        # iris clipped to almond
        em = U((W, H), k, ox, oy, "L")
        em.poly(up + lo, 255)
        ir = U((W, H), k, ox, oy)
        ix, iy = cx + look[0] * 0.1, ey + look[1] * 0.06
        ir.ell(ix, iy, 0.125, 0.125, shade(who["iris"], 0.7))
        ir.ell(ix, iy, 0.112, 0.112, who["iris"])
        ir.ell(ix + 0.015, iy + 0.025, 0.075, 0.075, mix(who["iris"], (255, 255, 255), 0.18))
        ir.ell(ix, iy, 0.056 * sp.get("pupil", 1.0), 0.056 * sp.get("pupil", 1.0), (12, 10, 12))
        ir.poly(up + [(up[-1][0], up[-1][1] - 0.2), (up[0][0], up[0][1] - 0.2)], (0, 0, 0, 70))  # lid shadow
        F.im.paste(ir.im, (0, 0), ImageChops.multiply(em.im, ir.im.getchannel("A")))
        F.ell(ix - 0.042, iy - 0.05, 0.032 * (1.4 if sp.get("tears") else 1), 0.032 * (1.4 if sp.get("tears") else 1),
              (255, 255, 255))
        if sp.get("tears"):
            F.line(bez((cx - 0.14, ey + 0.055), (cx, ey + 0.09), (cx + 0.14, ey + 0.055), 8), (255, 255, 255, 170), 0.013)
        F.ell(ix + 0.04, iy + 0.03, 0.011, 0.011, (255, 255, 255, 200))
        # lids
        F.line(up, INK, 0.032)
        F.line([up[-1], (up[-1][0] + s * 0.035, up[-1][1] - 0.025)], INK, 0.016)
        F.line(lo[3:-2], shade(sk_dd, 0.85) if not sp.get("red_eyes") else (200, 110, 110), 0.011)
        crease = bez((cx - s * 0.18, ey - 0.08), (cx, ey - 0.13 - 0.2 * min(1.1, lid)), (cx + s * 0.21, ey - 0.07), 12)
        F.line(crease, shade(sk_dd, 0.9) + (190,), 0.011)
        if sp.get("tears", 0) > 0:
            F.line(lo[2:-2], (210, 236, 255, 230), 0.016)
            F.ell(cx + s * 0.07, ey + 0.105, 0.028, 0.016, (235, 248, 255, 230))
    # brows
    for s in (-1, 1):
        cx = s * 0.325 + fx * (1.15 if s > 0 else 0.85)
        yb = ey - 0.36
        inner = (cx - s * (0.2 - bq), yb - bi * 1.3 + 0.005)
        mid = (cx + s * 0.02, yb - 0.035 - (bi + bo) * 0.4)
        outer = (cx + s * 0.25, yb + 0.03 - bo)
        top = bez(inner, mid, outer, 12)
        bot = [(x, y + 0.045 * (1 - i / 11) + 0.012) for i, (x, y) in enumerate(top)]
        F.poly(top + list(reversed(bot)), who["brow_col"])
    # nose
    ny = 0.5 + fy
    F.line(bez((0.07 + fx, 0.15 + fy), (0.11 + fx, 0.35 + fy), (0.08 + fx, ny - 0.02), 10), sk_dd + (180,), 0.016)
    F.line(bez((-0.09 + fx, ny - 0.01), (-0.06 + fx, ny + 0.045), (-0.02 + fx, ny + 0.03), 8), shade(sk_dd, 0.8), 0.014)
    F.line(bez((0.09 + fx, ny - 0.01), (0.07 + fx, ny + 0.045), (0.03 + fx, ny + 0.03), 8), shade(sk_dd, 0.8), 0.014)
    F.ell(-0.01 + fx, ny - 0.03, 0.035, 0.02, sk_l + (160,))
    # mouth
    my = 0.76 + fy * 0.8
    lipc = who.get("lips", mix(skin, (170, 90, 90), 0.45))
    mw = 0.17 if who["jaw"] != "female" else 0.15
    sm = ex["smile"]
    o = mouth_open
    cy_ = my - sm * 0.03
    if o > 0.04:
        hgt = 0.03 + o * 0.2
        top = bez((-mw * 0.9 + fx, cy_), (fx, my - 0.035), (mw * 0.9 + fx, cy_), 12)
        bot = bez((mw * 0.9 + fx, cy_), (fx, my + hgt), (-mw * 0.9 + fx, cy_), 12)
        F.poly(top + bot, (64, 26, 30))
        if o > 0.3:
            F.poly(bez((-mw * 0.6 + fx, my - 0.02), (fx, my - 0.035), (mw * 0.6 + fx, my - 0.02), 8)
                   + [(mw * 0.55 + fx, my + 0.0), (-mw * 0.55 + fx, my + 0.0)], (232, 226, 218))
        F.line(top, lipc, 0.03)
        F.line(bot[1:-1], mix(lipc, skin, 0.2), 0.04)
        F.line(top, shade(lipc, 0.6), 0.01)
    else:
        line = bez((-mw + fx, cy_ + 0.01), (fx, my - 0.005 + sm * 0.025), (mw + fx, cy_ + 0.01), 14)
        F.poly(bez((-mw * 0.95 + fx, cy_ + 0.005), (fx, my - 0.06), (mw * 0.95 + fx, cy_ + 0.005), 12)
               + list(reversed(line)), lipc)
        F.poly(line + bez((mw * 0.9 + fx, cy_ + 0.02), (fx, my + 0.09), (-mw * 0.9 + fx, cy_ + 0.02), 12),
               mix(lipc, skin, 0.3))
        F.line(line, shade(lipc, 0.5), 0.015)
        F.ell(fx - 0.02, my + 0.045, 0.06, 0.012, (255, 240, 236, 90))
    if sm < -0.6:
        F.line(bez((-0.08 + fx, my + 0.17), (fx, my + 0.2), (0.08 + fx, my + 0.17), 8), sk_dd + (150,), 0.012)
        for sx in (-1, 1):
            F.line(bez((sx * mw + fx, cy_ + 0.01), (sx * (mw + 0.04) + fx, cy_ + 0.05), (sx * (mw + 0.03) + fx,
                       cy_ + 0.1), 6), sk_dd + (140,), 0.01)
    out.alpha_composite(F.im)

    # tear streaks
    if sp.get("tears", 0) > 1:
        T = layer()
        for s in (-1, 1) if sp.get("tears") > 2 else (1,):
            cx = s * 0.325 + fx
            T.line(bez((cx + s * 0.06, ey + 0.13), (cx + s * 0.12, ey + 0.38), (cx + s * 0.08, ey + 0.64), 12),
                   (220, 240, 255, 150), 0.02)
            T.ell(cx + s * 0.06, ey + 0.64, 0.02, 0.03, (230, 246, 255, 220))
        out.alpha_composite(T.im)

    # rim light on shadow side (cinematic)
    if sp.get("rim"):
        col = tuple(sp["rim"])
        rm = mask()
        rm.poly(outline, 255)
        rm2 = mask()
        rm2.poly([(x - 0.06, y) for x, y in outline], 255)
        rim = ImageChops.subtract(rm.im, rm2.im).filter(ImageFilter.GaussianBlur(0.012 * k))
        rim = ImageChops.multiply(rim, Image.linear_gradient("L").rotate(90).resize((W, H)))
        out.paste(Image.new("RGBA", (W, H), col + (255,)), (0, 0), rim)

    # ---------------- hair (front)
    Hh = layer()
    hc, hh = who["hair"], who["hair_hi"]
    style = who["style"]
    if style in ("short", "buzz"):
        lift = 0.06 if style == "short" else -0.02
        top = ell_pts(0, -0.08, hw + 0.04, 0.98 + lift, 180, 360, 28)
        hairline = [(hw + 0.02, -0.05), (hw - 0.06, -0.28), (0.45, -0.52), (0.15, -0.6), (-0.1, -0.56), (-0.3, -0.62),
                    (-0.55, -0.48), (-hw + 0.04, -0.28), (-hw - 0.02, -0.05)]
        Hh.poly(top + hairline, hc)
        if style == "short":
            rng = np.random.default_rng(7)
            for i in range(9):                       # chunky tufts on the silhouette
                a = math.radians(200 + i * 17)
                x, y = (hw + 0.02) * math.cos(a), -0.08 + (1.02 + lift) * math.sin(a)
                Hh.poly([(x - 0.09, y + 0.05), (x + 0.03, y - 0.035), (x + 0.1, y + 0.06)], hc)
            for x0, y0 in ((-0.42, -0.6), (-0.16, -0.66), (0.12, -0.6), (0.38, -0.54)):   # fringe locks
                Hh.poly([(x0 - 0.1, y0 - 0.05), (x0 + 0.14, y0 - 0.05), (x0 + 0.12, y0 + 0.11)], hc)
            for i in range(7):                       # highlight locks
                x0 = -0.55 + i * 0.16
                Hh.poly(bez((x0, -0.92), (x0 + 0.12, -0.84), (x0 + 0.18, -0.68), 6)
                        + bez((x0 + 0.13, -0.7), (x0 + 0.06, -0.84), (x0 - 0.06, -0.9), 6), hh + (150,))
            for i in range(8):
                x0 = rng.uniform(-0.6, 0.5)
                Hh.line(bez((x0, -0.95), (x0 + 0.1, -0.85), (x0 + 0.16, -0.66), 6), shade(hc, 0.7) + (200,), 0.012)
        Hh.poly([(hw - 0.06, -0.3), (hw + 0.04, -0.1), (hw + 0.02, 0.15), (hw - 0.04, 0.1)], hc)
        Hh.poly([(-hw + 0.06, -0.3), (-hw - 0.04, -0.1), (-hw - 0.02, 0.15), (-hw + 0.04, 0.1)], hc)
    elif style == "side":
        top = ell_pts(0.02, -0.1, hw + 0.06, 1.04, 180, 360, 28)
        hairline = [(hw + 0.04, -0.02), (hw - 0.02, -0.3), (0.5, -0.5), (0.2, -0.56), (-0.15, -0.66), (-0.45, -0.6),
                    (-hw + 0.02, -0.35), (-hw - 0.03, -0.02)]
        Hh.poly(top + hairline, hc)
        for i in range(7):
            x0 = -0.55 + i * 0.17
            Hh.line(bez((x0 - 0.05, -0.95), (x0 + 0.15, -0.85), (x0 + 0.25, -0.62), 10), hh + (170,), 0.025)
        Hh.line(bez((-0.25, -1.08), (-0.28, -0.9), (-0.2, -0.7), 8), shade(hc, 0.7), 0.02)
    elif style == "curls":       # short permed white curls (classic older lady)
        top = ell_pts(0, -0.1, hw + 0.1, 1.02, 180, 360, 28)
        hairline = [(hw + 0.1, 0.18), (hw - 0.02, -0.3), (0.42, -0.5), (0.1, -0.56), (-0.2, -0.54), (-0.46, -0.48),
                    (-hw + 0.02, -0.3), (-hw - 0.1, 0.18)]
        Hh.poly(top + hairline, hc)
        rng = np.random.default_rng(11)
        for i in range(16):                          # puffy curls around the silhouette
            a = math.radians(172 + i * 13)
            x, y = (hw + 0.1) * math.cos(a), -0.1 + 1.02 * math.sin(a)
            Hh.ell(x, y, 0.17, 0.15, hc)
        for s in (-1, 1):                            # side puffs over the ears
            Hh.ell(s * (hw + 0.04), 0.0, 0.2, 0.24, hc)
            Hh.ell(s * (hw + 0.02), 0.2, 0.15, 0.15, hc)
        for x0, y0 in ((-0.4, -0.52), (-0.12, -0.58), (0.16, -0.56), (0.42, -0.48)):   # fringe curls
            Hh.ell(x0, y0, 0.15, 0.11, hc)
        for i in range(18):                          # curl highlights / swirls
            x0, y0 = rng.uniform(-0.75, 0.75), rng.uniform(-1.05, -0.5)
            Hh.line(bez((x0 - 0.06, y0 + 0.03), (x0, y0 - 0.06), (x0 + 0.06, y0 + 0.02), 6), hh + (110,), 0.018)
            Hh.line(bez((x0 - 0.05, y0 + 0.07), (x0 + 0.02, y0 + 0.1), (x0 + 0.07, y0 + 0.05), 6),
                    shade(hc, 0.8) + (90,), 0.012)
    elif style in ("bun", "long"):
        top = ell_pts(0, -0.08, hw + 0.05, 0.98, 180, 360, 28)
        hairline = [(hw + 0.04, 0.15), (hw - 0.05, -0.25), (0.4, -0.55), (0.02, -0.62), (-0.02, -0.62), (-0.4, -0.55),
                    (-hw + 0.05, -0.25), (-hw - 0.04, 0.15)]
        Hh.poly(top + hairline, hc)
        for s in (-1, 1):
            for j in range(4):
                Hh.line(bez((s * 0.04, -0.98), (s * (0.4 + j * 0.08), -0.85), (s * (0.62 + j * 0.04), -0.3 + j * 0.08), 10),
                        hh + (140,), 0.018)
        if style == "bun":
            Hh.line(bez((0.65, -0.2), (0.75, 0.1), (0.68, 0.38), 8), hc, 0.03)   # loose strand
    if who.get("glasses"):        # thin reading glasses
        gc = who["glasses"] + (255,)
        fy_ = tilt * 0.06
        for s in (-1, 1):
            gx = s * 0.33 + turn * 0.09 * (1.15 if s > 0 else 0.85)
            Hh.line(ell_pts(gx, 0.1 + fy_, 0.27, 0.2, 0, 360, 40), gc, 0.028)
            Hh.line([(s * 0.6 + turn * 0.09, 0.06 + fy_), (s * (hw - 0.02), 0.0 + fy_)], gc, 0.026)
        Hh.line(bez((-0.07 + turn * 0.09, 0.08 + fy_), (turn * 0.09, 0.03 + fy_), (0.07 + turn * 0.09, 0.08 + fy_), 6), gc, 0.026)
    # hair shadow side
    out.alpha_composite(Hh.im)
    sh2 = layer()
    sh2.ell(0.62, -0.5, 0.4, 0.5, (0, 0, 0, 25 if style == "curls" else 60))
    hmask = Hh.im.getchannel("A")
    shl = sh2.im.filter(ImageFilter.GaussianBlur(0.08 * k))
    out.paste(Image.new("RGBA", (W, H), (0, 0, 0, 255)), (0, 0),
              ImageChops.multiply(hmask, shl.getchannel("A")))

    if ss > 1:
        out = out.resize((W // ss, H // ss), Image.LANCZOS)
    return out, (ext[0] * R, ext[1] * R)


def put(base, x, y, **spec):
    im, (ax, ay) = portrait(**spec)
    base.alpha_composite(im, (int(round(x - ax)), int(round(y - ay))))
    return im


if __name__ == "__main__":
    import sys
    tiles = []
    for who, outfit, expr, extra in [("du", "hoodie", "serious", {}), ("du", "scrubs", "shock", {"pupil": 0.8}),
                                     ("bro", "coat", "confident", {}), ("bro", "wool", "despair",
                                                                         {"pale": 1, "tears": 2, "red_eyes": 1}),
                                     ("mom", "cardigan", "grief", {"tears": 3, "flush": 1, "red_eyes": 1, "mouth": 0.5}),
                                     ("teen", "teenhood", "fear", {"pupil": 0.7})]:
        canvas = Image.new("RGBA", (420, 640), (40, 46, 56, 255))
        put(canvas, 210, 230, who=who, outfit=outfit, expr=expr, r=150, rim=(160, 200, 255), **extra)
        tiles.append(canvas)
    sheet = Image.new("RGB", (420 * len(tiles), 640))
    for i, t in enumerate(tiles):
        sheet.paste(t.convert("RGB"), (i * 420, 0))
    sheet.save(sys.argv[1])
