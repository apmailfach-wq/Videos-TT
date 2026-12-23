"""Vector cast in the look of the creator's cinema video: bold ink outlines, big eyes.

Local units: feet at (0,0), y up is negative, a grown-up is ~ 620 units tall.
"""
import math
from PIL import ImageDraw, ImageFont

INK = (24, 18, 16)
SKIN, SKIN_D = (240, 200, 160), (222, 178, 136)
WHITE = (255, 255, 255)


GREEN = (74, 146, 84)
SILVER, SILVER_D, GINGER = (208, 198, 188), (164, 150, 138), (196, 134, 98)      # grandpa: grey with a rest of the family ginger

OMA, OMA_D = (232, 230, 236), (178, 174, 190)


def shade(c, k):
    return tuple(int(max(0, min(255, v * k))) for v in c)


def spline(pts, n=10):
    out, m = [], len(pts)
    for i in range(m):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                   + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    return out


class Cv:
    """drawing surface with offset + scale"""

    def __init__(self, im, ox=0.0, oy=0.0, s=1.0):
        self.im, self.d, self.ox, self.oy, self.s = im, ImageDraw.Draw(im), ox, oy, s

    def at(self, x, y, s=1.0):
        c = Cv.__new__(Cv)
        c.im, c.d, c.ox, c.oy, c.s = self.im, self.d, self.ox + x * self.s, self.oy + y * self.s, self.s * s
        return c

    def p(self, q):
        return (self.ox + q[0] * self.s, self.oy + q[1] * self.s)

    def line(self, pts, col, w, caps=True):
        w = max(1.0, w * self.s)
        P = [self.p(q) for q in pts]
        self.d.line(P, fill=col, width=int(round(w)), joint="curve")
        if caps and w > 2:
            for x, y in (P[0], P[-1]):
                self.d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=col)

    def poly(self, pts, fill, ol=INK, w=7):
        self.d.polygon([self.p(q) for q in pts], fill=fill)
        if ol:
            self.line(list(pts) + [pts[0], pts[1]], ol, w)

    def ell(self, x, y, rx, ry, fill, ol=INK, w=7):
        a, b = self.p((x, y))
        rx, ry, k = rx * self.s, ry * self.s, w * self.s / 2
        if ol:
            self.d.ellipse([a - rx - k, b - ry - k, a + rx + k, b + ry + k], fill=ol)
            rx, ry = rx - k, ry - k
        if rx > 0 and ry > 0:
            self.d.ellipse([a - rx, b - ry, a + rx, b + ry], fill=fill)

    def arc(self, x, y, rx, ry, a0, a1, col, w):
        self.line([(x + rx * math.cos(math.radians(a)), y + ry * math.sin(math.radians(a)))
                   for a in [a0 + (a1 - a0) * i / 14 for i in range(15)]], col, w)

    def rr(self, x0, y0, x1, y1, r, fill, ol=INK, w=7):
        a, b = self.p((x0, y0)), self.p((x1, y1))
        self.d.rounded_rectangle([*a, *b], radius=r * self.s, fill=fill, outline=ol,
                                 width=max(1, int(w * self.s)) if ol else 0)

    def text(self, x, y, s, path, size, col, anchor="mm", stroke=0, sc=INK):
        f = ImageFont.truetype(path, max(4, int(size * self.s)))
        self.d.text(self.p((x, y)), s, font=f, fill=col, anchor=anchor, stroke_width=int(stroke * self.s), stroke_fill=sc)


PEOPLE = {
    "jonas": dict(top=(242, 146, 34), leg=(48, 96, 164), hx=106, hy=108),
    "finn": dict(top=(52, 58, 74), leg=(38, 46, 66), hx=104, hy=106),
    "oma": dict(top=(122, 64, 124), leg=(74, 64, 98), hx=98, hy=98),
    "herbert": dict(top=(60, 116, 186), leg=(56, 60, 58), hx=104, hy=100),
}


def limb(c, pts, col, w=44):
    c.line(pts, INK, w + 13)
    c.line(pts, col, w)


def hand(c, x, y, ang, side):
    """ang: direction of the fingers in degrees (0 = down, 180 = up)"""
    r = math.radians(ang)
    dx, dy = math.sin(r), math.cos(r)
    f = [(x + dx * 34 + dy * o * 1.0, y + dy * 34 - dx * o) for o in (-14, 0, 14)]
    th = (x + dy * side * 30 + dx * 8, y - dx * side * 30 + dy * 8)
    for w, col in ((27, INK), (15, SKIN)):
        for q in f + [th]:
            c.line([(x, y), q], col, w)
    c.ell(x, y, 24, 24, SKIN, INK, 6)
    for q in f:
        c.line([(x, y), q], SKIN, 14)


def arm(c, side, a1, a2, col, holding=None):
    """angles in degrees away from the body, 0 = hanging down, 180 = up"""
    sx, sy = side * 70, -368
    ex = sx + side * math.sin(math.radians(a1)) * 88
    ey = sy + math.cos(math.radians(a1)) * 88
    hx = ex + side * math.sin(math.radians(a2)) * 88
    hy = ey + math.cos(math.radians(a2)) * 88
    hand(c, hx + side * math.sin(math.radians(a2)) * 16, hy + math.cos(math.radians(a2)) * 16, side * a2, -side)
    limb(c, [(sx, sy), (ex, ey), (hx, hy)], col)


def eyes(c, kind, look, iris=(112, 72, 34), dx=42, y=-6, big=1.0):
    for s in (-1, 1):
        x = s * dx
        if kind == "happy":
            c.arc(x, y + 8, 26, 26, 200, 340, INK, 8)
            continue
        if kind == "closed":
            c.arc(x, y, 26, 14, 20, 160, INK, 8)
            continue
        rx, ry = 29 * big, (40 if kind == "wide" else 34) * big
        c.ell(x, y, rx, ry, WHITE, INK, 7)
        px, py = x + look[0] * 11, y + look[1] * 12 + (6 if kind == "half" else 0)
        q = .8 if kind == "wide" else 1
        c.ell(px, py, 15 * q, 15 * q, iris, None)
        c.ell(px, py, 9 * q, 9 * q, (20, 14, 12), None)
        c.ell(px - 5, py - 6, 4, 4, WHITE, None)
        if kind == "half":
            a, b = c.p((x, y))
            c.d.chord([a - (rx - 3) * c.s, b - (ry - 3) * c.s, a + (rx - 3) * c.s, b + (ry - 3) * c.s], 182, 358, fill=SKIN_D)
            c.line([(x - rx + 1, y - 1), (x + rx - 1, y - 1)], INK, 7)


def mouth(c, kind, y=52, x=6):
    if kind == "smile":
        c.arc(x, y - 14, 34, 22, 25, 155, INK, 8)
    elif kind == "smirk":
        c.line([(x - 26, y + 4), (x + 6, y + 6), (x + 30, y - 8)], INK, 8)
    elif kind == "flat":
        c.line([(x - 20, y), (x + 20, y)], INK, 8)
    elif kind == "sad":
        c.arc(x, y + 16, 28, 18, 205, 335, INK, 8)
    elif kind in ("talk", "talk2"):
        h = 17 if kind == "talk" else 9
        c.ell(x, y, 24, h, (110, 26, 26), INK, 7)
        if h > 10:
            c.ell(x, y - 8, 15, 4, WHITE, None)
    elif kind == "o":
        c.ell(x, y + 6, 20, 26, (110, 26, 26), INK, 7)
    elif kind == "grin":
        c.poly([(x - 44, y - 14), (x + 44, y - 14), (x + 32, y + 14), (x, y + 24), (x - 32, y + 14)], WHITE, INK, 7)


def head(c, who, eye="open", mth="smile", look=(0, 0), t=0.0, bandage=False, brow=None, sweat=False, hurt=False, bed=False):
    P = PEOPLE[who]
    hx, hy = P["hx"], P["hy"]
    if eye in ("open", "half", "wide") and (t * .37 + len(who) * .21) % 1 < .035:
        eye = "closed"
    grey, grey_d = (222, 226, 228), (176, 182, 188)
    hair, red = (84, 52, 28), (192, 72, 38)
    if who == "oma":               # soft waves behind the head and a pinned-up bun
        c.poly(spline([(-96, 44), (-118, 24), (-112, -6), (-128, -34), (-112, -62), (-108, -92), (-76, -108), (-48, -128), (0, -126), (48, -128), (78, -108),
                       (110, -92), (113, -62), (128, -34), (112, -6), (118, 24), (96, 44), (60, 20), (-60, 20)], 8), OMA_D, INK, 7)
        c.poly(spline([(-42, -118), (-50, -146), (-30, -174), (4, -182), (38, -172), (54, -144), (44, -116), (0, -108)], 8), OMA, INK, 7)
        for p, col in (([(-36, -134), (-20, -164), (14, -168), (36, -148), (30, -128)], OMA_D), ([(-22, -130), (-10, -150), (12, -152), (22, -138), (10, -126)], OMA_D),
                       ([(-38, -148), (-16, -174), (16, -175)], WHITE), ([(40, -160), (52, -178), (64, -176)], OMA_D), ([(-34, -166), (-46, -180), (-58, -176)], OMA_D)):
            c.line(curve(p), col, 4)
        c.line([(-58, -128), (62, -158)], INK, 10)
        c.line([(-58, -128), (62, -158)], (186, 120, 70), 5)
        c.ell(64, -159, 8, 8, (222, 70, 90), INK, 4)
    for s in (-1, 1):
        c.ell(s * hx, 2, 17, 24, SKIN)
    c.ell(0, 0, hx, hy, SKIN)
    a, b = c.p((0, 0))
    if who == "jonas":     # stubble
        c.d.chord([a - (hx - 5) * c.s, b - (hy - 5) * c.s, a + (hx - 5) * c.s, b + (hy - 5) * c.s], 22, 158,
                  fill=(222, 180, 140))
    if who in ("finn", "herbert"):      # the family freckles
        for q, y in ((-66, 14), (-54, 20), (-76, 22), (60, 14), (72, 20), (52, 22)):
            c.ell(q, y, 3, 3, (206, 140, 96), None)
    for s in (-1, 1):
        if who != "finn":
            c.ell(s * 68, 34, 20, 12, (238, 168, 142), None)
    if who in ("finn", "herbert"):      # same round nose
        r = 14 if who == "finn" else 17
        c.ell(3, 21, r + 2, r - 1, (232, 164, 128), (196, 128, 94), 4)
        c.ell(-2, 16, 4, 3, (250, 206, 178), None)
    else:
        c.line([(6, 8), (16, 24), (4, 28)], (196, 146, 106), 6)
    if hurt:               # black eye, scratches
        c.ell(44, -4, 52, 50, (206, 150, 142), None)
        c.ell(45, -2, 45, 44, (150, 92, 136), None)
        c.ell(48, 10, 36, 32, (108, 62, 116), None)
        for i in range(3):
            c.line([(-86 + i * 13, 24), (-74 + i * 13, 46)], (196, 52, 48), 4.5)
        c.line([(-30, 82), (-14, 90)], (196, 52, 48), 4)
    dx = 42
    eyes(c, eye, look, {"oma": (92, 140, 190), "finn": GREEN, "herbert": GREEN}.get(who, (112, 72, 34)), dx=dx, y=-10)
    if who == "oma":
        for s in (-1, 1):
            c.arc(s * dx, -10, 40, 41, 0, 360, (60, 42, 34), 9)
        c.arc(0, -6, 8, 8, 180, 360, (60, 42, 34), 8)
        for s in (-1, 1):
            c.arc(s * 48 + 4, 56, 10, 22, 100, 200 if s > 0 else 260, SKIN_D, 5)
    if who == "herbert":
        for q in (-1, 1):                                   # age lines
            c.arc(q * 42, -2, 46, 40, 58, 118, SKIN_D, 4)
            c.line([(q * 84, -14), (q * 93, -20)], SKIN_D, 4)
            c.line([(q * 84, -6), (q * 94, -6)], SKIN_D, 4)
        mouth(c, mth, 72 if mth != "grin" else 70, 2)
        c.poly(spline([(2, 40), (24, 36), (44, 45), (53, 60), (32, 58), (2, 51), (-28, 58), (-49, 60), (-40, 45), (-20, 36)], 8), SILVER, INK, 5)
        for q in (-1, 1):                                   # short trimmed moustache with single hairs
            for x0, x1, y1 in ((8, 13, 51), (19, 27, 54), (31, 41, 56)):
                c.line([(2 + q * x0, 42), (2 + q * x1, y1)], SILVER_D if x0 != 19 else GINGER, 3)
    else:
        mouth(c, mth, 56)
    if who == "jonas":
        c.poly(spline([(-112, 4), (-116, -56), (-92, -112), (-36, -146), (34, -146), (92, -112), (116, -58), (112, 0),
                       (96, -40), (74, -66), (30, -46), (6, -62), (-40, -46), (-72, -68), (-96, -38)]), hair)
        c.arc(4, -84, 60, 38, 222, 300, (140, 108, 78), 8)
        for q in (-50, -14, 26, 60):
            c.line([(q, -78), (q + 18, -118)], (56, 34, 18), 5)
    elif who == "finn":            # short sides, fringe, cap worn backwards
        for q in (-1, 1):
            c.poly([(q * 106, -6), (q * 111, -58), (q * 88, -66), (q * 90, -34), (q * 97, -4)], red, INK, 5)
        c.poly(spline([(-110, -52), (-104, -110), (-54, -154), (6, -162), (66, -150), (106, -106), (111, -52), (60, -66), (0, -70),
                       (-60, -66)], 8), (30, 33, 42), INK, 7)
        c.poly(spline([(-44, -70), (-38, -100), (0, -114), (40, -100), (46, -70), (0, -74)], 6), red, INK, 6)
        c.line([(-46, -70), (0, -75), (48, -70)], (30, 33, 42), 15)
        c.arc(4, -96, 74, 50, 205, 262, (74, 80, 98), 7)
    elif who == "oma":             # side parting, two wavy wings, single strands
        c.poly(spline([(-26, -114), (10, -120), (62, -108), (98, -76), (112, -34), (116, 8), (104, 30), (92, 8), (94, -22), (78, -48), (44, -66), (4, -84)], 8), OMA, INK, 5)
        c.poly(spline([(-18, -116), (-54, -110), (-92, -80), (-110, -36), (-115, 8), (-104, 30), (-92, 6), (-92, -24), (-76, -52), (-48, -74), (-22, -92)], 8), OMA, INK, 5)
        for p, col in (([(-10, -106), (34, -96), (74, -66), (96, -24), (104, 14)], OMA_D), ([(0, -96), (40, -82), (72, -56), (88, -30)], OMA_D),
                       ([(14, -112), (58, -98), (92, -64), (106, -22)], WHITE), ([(-30, -104), (-66, -84), (-92, -46), (-103, 10)], OMA_D),
                       ([(-28, -92), (-58, -72), (-82, -44)], OMA_D), ([(-40, -108), (-78, -82), (-101, -40)], WHITE)):
            c.line(curve(p), col, 4)
        for q in (-1, 1):          # loose curls and pearl earrings
            c.ell(q * 105, 34, 13, 15, OMA, INK, 5)
            c.arc(q * 106, 34, 6, 7, 20, 290, OMA_D, 3)
            c.ell(q * 100, 56, 6, 6, (250, 246, 236), INK, 3.5)
    elif who == "herbert":         # short, combed to the side, receding at the temples
        for q in (-1, 1):
            c.poly(spline([(q * 99, 6), (q * 110, -20), (q * 111, -62), (q * 98, -96), (q * 82, -84), (q * 88, -48), (q * 92, -14)], 6), SILVER_D, (92, 78, 68), 3)
            for i in range(3):
                c.line([(q * (92 + i * 5), -78 + i * 6), (q * (97 + i * 3), -22)], SILVER, 3)
        top = spline([(-94, -70), (-98, -102), (-70, -134), (-18, -152), (44, -148), (88, -122), (103, -84), (92, -64), (76, -80), (50, -90),
                      (14, -84), (-18, -88), (-44, -82), (-60, -94), (-78, -78)], 8)
        c.poly(top, SILVER, INK, 6)
        for i, col in enumerate((SILVER_D, (236, 230, 222), SILVER_D, GINGER, (236, 230, 222), SILVER_D, SILVER_D)):
            x = -66 + i * 23
            c.line(curve([(x - 14, -100 - (3 - abs(i - 3)) * 1.5), (x + 6, -122 - (3 - abs(i - 3)) * 4), (x + (30 if i < 5 else 18), -119 - (3 - abs(i - 3)) * 3)]), col, 3.5)
        for y in (-70, -58):
            c.arc(4, y + 44, 74, 40, 248, 292, SKIN_D, 3.5)
    if brow or who in ("herbert", "oma", "finn"):
        k = {"angry": 14, "worry": -14}.get(brow, 0)
        bc = GINGER if who == "herbert" else grey_d if who == "oma" else red if who == "finn" else (56, 34, 18)
        for s in (-1, 1):
            c.line([(s * (dx + 24), -62 - k * .5), (s * (dx - 20), -62 + k * .7)], bc, 13 if who in ("finn", "herbert") else 9)
    if bandage:
        c.poly([(-104, -34), (-96, -76), (96, -76), (104, -34)], (244, 244, 240))
        c.line([(-98, -56), (98, -52)], (206, 208, 210), 5)
        c.rr(48, 38 if hurt else 18, 84, 58 if hurt else 38, 6, (236, 206, 160), INK, 4)
    if hurt:
        c.line([(-100, -70), (-20, -36)], (206, 208, 210), 4)
        c.ell(-54, -58, 21, 13, (206, 44, 48), None)
        c.ell(-46, -50, 12, 9, (164, 22, 32), None)
        c.line([(-22, 10), (24, 10)], INK, 19)                        # broken nose
        c.line([(-22, 10), (24, 10)], (246, 246, 242), 12)
        c.line([(24, 56), (32, 66)], (190, 30, 36), 6)                # split lip
    if bed:                                                           # oxygen
        for w, col in ((9, INK), (5, (170, 226, 244))):
            c.line(curve([(-hx - 2, 14), (-70, 36), (-20, 37), (4, 35), (28, 37), (74, 36), (hx + 2, 14)]), col, w)
        c.ell(-6, 32, 4, 6, (170, 226, 244), None)
        c.ell(14, 32, 4, 6, (170, 226, 244), None)
    if sweat:
        for x, y in ((-88, -58), (96, -30)):
            y += (t * 40) % 24
            c.poly(spline([(x, y - 18), (x + 10, y + 4), (x, y + 13), (x - 10, y + 4)]), (120, 196, 240), INK, 4)


def torso(c, who, t=0.0):
    P = PEOPLE[who]
    col = P["top"]
    if who == "herbert":
        pts = spline([(-78, -398), (0, -408), (78, -398), (112, -300), (108, -196), (0, -180), (-108, -196), (-112, -300)])
    elif who == "oma":
        pts = [(-76, -400), (76, -400), (84, -200), (-84, -200)]
    else:
        pts = spline([(-82, -396), (0, -404), (82, -396), (90, -290), (86, -186), (0, -180), (-86, -186), (-90, -290)])
    c.poly(pts, col)
    x1 = 100 if who == "herbert" else 80
    c.d.polygon([c.p(q) for q in ((26, -396), (72, -394), (x1, -300), (x1 - 2, -196), (22, -190))], fill=shade(col, .88))
    if who == "herbert":           # shirt collar over the jumper
        for q in (-1, 1):
            c.poly([(0, -384), (q * 44, -406), (q * 58, -374), (q * 26, -352)], (206, 216, 232), INK, 5)
        c.arc(0, -262, 78, 80, 20, 160, shade(col, .8), 5)
    if who == "jonas":
        c.poly([(-44, -262), (44, -262), (58, -206), (-58, -206)], col, INK, 5)
        c.arc(0, -400, 46, 30, 0, 180, shade(col, .72), 16)
        for s in (-1, 1):
            c.line([(s * 20, -372), (s * 22, -312)], (252, 240, 222), 6)
    elif who == "finn":
        c.poly([(-34, -404), (34, -404), (24, -184), (-24, -184)], (236, 238, 242), INK, 5)      # white tee under a bomber jacket
        c.arc(0, -404, 32, 22, 0, 180, SKIN, 14)
        c.arc(0, -398, 40, 46, 12, 168, (214, 218, 228), 6)
        c.rr(-86, -204, -24, -184, 4, (30, 33, 42), INK, 4)
        c.rr(24, -204, 86, -184, 4, (30, 33, 42), INK, 4)


def curve(p, n=8):
    """open smooth line through the points"""
    q = [p[0]] + list(p) + [p[-1]]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            u = i / n
            out.append(tuple(.5 * (2 * y + (z - x) * u + (2 * x - 5 * y + 4 * z - v) * u * u + (3 * y - x - 3 * z + v) * u ** 3) for x, y, z, v in zip(a, b, c, d)))
    return out + [tuple(p[-1])]


GOWN = (148, 200, 212)


def person(c, who, la=(12, 6), ra=(12, 6), eye="open", mth="smile", look=(0, 0), t=0.0, legs=True, tilt=0.0,
           bandage=False, brow=None, sweat=False, front=(False, False), hop=0.0, shadow=True, hurt=False, bed=False):
    """la/ra: (upper, lower) arm angles for the viewer's left / right arm. front: draw arm over the head"""
    P = PEOPLE[who]
    if shadow and legs:
        c.ell(0, 4, 118, 16, (6, 7, 16), None)
    c = c.at(0, -hop)
    br = math.sin(t * 2.6 + len(who)) * 3
    if legs:
        if who == "oma":
            for s in (-1, 1):
                limb(c, [(s * 32, -110), (s * 32, -20)], SKIN, 30)
                c.rr(s * 32 - 30 + s * 6, -22, s * 32 + 30 + s * 6, 6, 13, (110, 56, 44))
            c.poly([(-84, -206), (84, -206), (106, -78), (-106, -78)], P["leg"])
        else:
            for s in (-1, 1):
                limb(c, [(s * 36, -200), (s * 38, -26)], P["leg"], 50)
                c.rr(s * 38 - 36 + s * 8, -28, s * 38 + 36 + s * 8, 6, 15,
                     WHITE if who != "herbert" else (92, 62, 44))
    body = c.at(0, br * .5)
    for side, a, fr in ((-1, la, front[0]), (1, ra, front[1])):
        if a and not fr and a[0] < 40:
            arm(body, side, a[0], a[1], GOWN if bed else P["top"])
    c.rr(-24, -432, 24, -380, 8, SKIN_D)
    torso(body, who, t)
    if bed:
        pts = spline([(-82, -396), (0, -404), (82, -396), (90, -290), (86, -186), (0, -180), (-86, -186), (-90, -290)])
        body.poly(pts, GOWN)
        body.d.polygon([body.p(q) for q in ((26, -396), (72, -394), (80, -300), (78, -196), (22, -190))], fill=shade(GOWN, .9))
        body.rr(-85, -300, 85, -236, 6, (244, 245, 240), INK, 5)      # ribs are strapped
        for y in (-284, -268, -252):
            body.line([(-78, y), (78, y - 5)], (204, 208, 212), 3)
    for side, a, fr in ((-1, la, front[0]), (1, ra, front[1])):
        if a and not fr and a[0] >= 40:
            arm(body, side, a[0], a[1], GOWN if bed else P["top"])
    head(c.at(tilt, -500 + br), who, eye, mth, look, t, bandage, brow, sweat, hurt, bed)
    if hurt:
        import ward
        ward.neck_brace(body)
        if not bed:
            ward.arm_cast(body)
    for side, a, fr in ((-1, la, front[0]), (1, ra, front[1])):
        if fr:
            arm(body, side, a[0], a[1], GOWN if bed else P["top"])
