"""BMW M4 Competition (G82) in Sao Paulo yellow: side, front and top view, plus the lorry.

Local units: side view 560 long, origin = ground at the rear end, facing right. Front view 480 wide, origin = ground centre.
Bodies are drawn once per scale and cached; only the wheels are drawn per frame.
"""
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from cast import INK, Cv, spline

PAINT = (232, 208, 0)                                   # Sao Paulo yellow metallic
HI, MID, LOW, DEEP = (255, 247, 150), (240, 217, 14), (188, 160, 0), (96, 80, 4)
SHEEN, GLOSS = (255, 250, 170), (255, 255, 228)            # reflections on the paint
CREASE = (86, 70, 0)                                    # shadow lines
PLATE = "DENNIS"
CARBON, GLASS = (16, 17, 22), (30, 40, 62)
FONT = None


def dark_grey(plate):
    """metallic dark grey instead of yellow; call before anything is drawn (bodies are cached)"""
    globals().update(PAINT=(66, 71, 82), HI=(150, 159, 176), MID=(80, 86, 98), LOW=(45, 49, 58), DEEP=(18, 20, 26),
                     SHEEN=(150, 164, 190), GLOSS=(196, 208, 230), CREASE=(20, 22, 28), PLATE=plate)


def gfill(c, pts, stops, ol=INK, w=4, axis=1):
    """polygon with a linear gradient; stops = [(local y or x, colour), ...]"""
    P = [c.p(q) for q in pts]
    x0, y0 = int(min(p[0] for p in P)) - 1, int(min(p[1] for p in P)) - 1
    x1, y1 = int(max(p[0] for p in P)) + 2, int(max(p[1] for p in P)) + 2
    n, o, base = (y1 - y0, c.oy, y0) if axis else (x1 - x0, c.ox, x0)
    v = (np.arange(n) + base - o) / c.s
    g = np.stack([np.interp(v, [s[0] for s in stops], [s[1][k] for s in stops]) for k in range(3)], -1).astype(np.uint8)
    g = Image.fromarray(g[:, None] if axis else g[None]).resize((x1 - x0, y1 - y0))
    m = Image.new("L", g.size, 0)
    ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in P], fill=255)
    c.im.paste(g, (x0, y0), m)
    if ol:
        c.line(list(pts) + [pts[0], pts[1]], ol, w)


def soft(c, clip, pts, col, a, blur):
    """blurred reflection that stays inside the polygon clip"""
    m, k = Image.new("L", c.im.size, 0), Image.new("L", c.im.size, 0)
    ImageDraw.Draw(m).polygon([c.p(q) for q in pts], fill=a)
    ImageDraw.Draw(k).polygon([c.p(q) for q in clip], fill=255)
    c.im.paste(col, (0, 0, *c.im.size), ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(blur * c.s)), k))


def roundel(c, x, y, r, sq=1.0):
    c.ell(x, y, r * sq, r, (20, 22, 30), (190, 194, 204), r * .18)
    a, b = c.p((x, y))
    q = r * .62 * c.s
    for k in range(4):
        c.d.pieslice([a - q * sq, b - q, a + q * sq, b + q], k * 90, k * 90 + 90, fill=(240, 244, 250) if k % 2 else (40, 120, 210))


RW, FW, WY, WR = 122, 456, -42, 42


@lru_cache(maxsize=12)
def _side(k, tail):
    im = Image.new("RGBA", (int(620 * k), int(210 * k)), (0, 0, 0, 0))
    c = Cv(im, 30 * k, 195 * k, k)
    body = spline([(16, -28), (5, -52), (3, -84), (8, -114), (46, -122), (100, -124), (240, -121), (384, -116), (450, -109), (512, -97),
                   (546, -82), (559, -62), (557, -36), (544, -25), (300, -22), (60, -22)], 8)
    # greenhouse with carbon roof
    roof = spline([(66, -121), (116, -141), (176, -160), (240, -167), (290, -163), (334, -145), (388, -114), (240, -112), (120, -112)], 8)
    gfill(c, roof, [(-168, (74, 80, 96)), (-160, (34, 36, 46)), (-120, CARBON)], INK, 5)
    dlo = spline([(122, -119), (140, -132), (184, -149), (238, -156), (282, -152), (318, -137), (352, -116), (240, -116), (146, -115)], 6)
    gfill(c, dlo, [(-156, (92, 116, 158)), (-140, (52, 66, 98)), (-116, (20, 26, 42))], (8, 8, 12), 4)
    soft(c, dlo, [(196, -158), (226, -158), (196, -112), (160, -112)], (190, 210, 245), 90, 2)
    c.line([(248, -156), (254, -114)], (12, 12, 16), 8, caps=False)
    # paint
    gfill(c, body, [(-125, HI), (-114, MID), (-96, PAINT), (-80, LOW), (-68, MID), (-50, LOW), (-26, DEEP)], INK, 5)
    soft(c, body, [(20, -108), (300, -108), (500, -96), (552, -78), (552, -72), (470, -90), (300, -100), (20, -100)], GLOSS, 210, 2)
    soft(c, body, [(150, -62), (420, -60), (420, -44), (150, -46)], CREASE, 170, 4)          # hollow in the door
    soft(c, body, [(60, -88), (150, -100), (200, -84), (110, -76)], SHEEN, 150, 6)      # wide rear arch
    soft(c, body, [(400, -88), (460, -98), (512, -84), (440, -78)], SHEEN, 130, 6)
    c.line([(14, -101), (130, -101), (300, -98), (420, -93)], LOW, 2.4)
    for p in ([(250, -115), (247, -80), (254, -34)], [(394, -113), (384, -84), (388, -36)], [(400, -112), (470, -103), (522, -90)]):
        c.line(p, CREASE, 2.6)
    c.rr(262, -92, 290, -86, 3, (30, 28, 12), None)
    c.poly([(396, -84), (424, -80), (420, -70), (400, -72)], CARBON, None)                         # gill
    c.line([(400, -78), (420, -75)], (150, 156, 170), 2)
    c.poly([(166, -34), (412, -34), (418, -20), (160, -20)], CARBON, INK, 3)                       # sill
    c.line([(172, -31), (408, -31)], (74, 78, 92), 2)
    c.poly([(5, -44), (74, -40), (76, -21), (18, -21)], CARBON, INK, 3)                            # diffuser
    c.poly([(500, -44), (558, -50), (557, -30), (538, -20), (502, -20)], CARBON, INK, 3)           # front apron
    c.poly([(544, -80), (556, -72), (560, -50), (549, -46)], (10, 10, 14), INK, 3)                 # kidney seen from the side
    for y in (-72, -65, -58):
        c.line([(548, y), (557, y + 1)], (92, 96, 110), 1.6)
    gfill(c, [(494, -91), (536, -81), (545, -71), (504, -77)], [(-91, (250, 252, 255)), (-72, (140, 160, 190))], INK, 3)
    c.line([(502, -83), (538, -75)], WHITE, 3)
    red = (255, 40, 30) if tail else (150, 18, 20)
    c.poly([(4, -100), (50, -96), (46, -88), (24, -86), (22, -78), (4, -80)], red, INK, 3)
    c.line([(8, -94), (44, -92)], (255, 150, 130) if tail else (214, 60, 56), 3)
    c.poly([(6, -117), (44, -127), (50, -121), (12, -112)], CARBON, INK, 3)                        # lip spoiler
    for x in (23, 34):
        c.ell(x, -33, 4.4, 4.4, (8, 8, 10), (150, 154, 166), 3)
    c.poly([(338, -122), (346, -136), (366, -134), (370, -120)], CARBON, INK, 3)                   # M mirror
    roundel(c, 534, -92, 4)
    for x in (RW, FW):
        c.ell(x, WY + 1, WR + 7, WR + 6, (8, 8, 11), None)
    return im


WHITE = (255, 255, 255)


def wheel(c, x, y, r, spin, fast):
    c.ell(x, y, r, r, (17, 17, 21), (6, 6, 8), 4)
    c.ell(x, y, r * .8, r * .8, (26, 28, 34), (110, 114, 126), 2.6)
    c.ell(x, y, r * .6, r * .6, (74, 78, 88), (44, 46, 54), 2)                                     # disc
    c.arc(x, y, r * .55, r * .55, 150, 215, (30, 96, 200), r * .2)                                 # blue M caliper
    if fast:
        for q, col in ((.72, (92, 96, 108)), (.5, (62, 66, 76)), (.34, (100, 104, 116))):
            c.arc(x, y, r * q, r * q, 0, 360, col, r * .07)
    for k in range(5):
        a = spin + k * math.tau / 5
        for o in (-.2, .2):
            c.line([(x + r * .1 * math.cos(a), y + r * .1 * math.sin(a)), (x + r * .75 * math.cos(a + o), y + r * .75 * math.sin(a + o))],
                   (150, 154, 168) if not fast else (112, 116, 130), r * .085)
    c.ell(x, y, r * .14, r * .14, (210, 214, 224), None)


def coupe(c, spin=0.0, tail=False, driver=False, fast=False):
    k = round(c.s, 3)
    im = _side(k, tail)
    c.im.paste(im, (int(round(c.ox - 30 * k)), int(round(c.oy - 195 * k))), im)
    if driver:
        c.ell(300, -132, 11, 12, (214, 174, 136), None)
        c.arc(299, -136, 10, 9, 175, 350, (70, 44, 24), 6)
    for x in (RW, FW):
        wheel(c, x, WY, WR, spin, fast)


# ------------------------------------------------------------------ front view
def sym(p):
    return p + [(-x, y) for x, y in reversed(p) if x]


def front_wheels(c):
    for s in (-1, 1):
        c.rr(s * 205 - 34, -96, s * 205 + 34, 0, 12, (14, 14, 18), INK, 5)


def front_body(c, on, plate=True):
    """bonnet, lights, kidneys and bumper of the M4, 484 wide, ground at y = 0"""
    for s in (-1, 1):                                                                              # mirrors
        c.poly([(s * 186, -252), (s * 206, -270), (s * 246, -268), (s * 250, -244), (s * 200, -238)], CARBON, INK, 5)
    body = spline(sym([(0, -232), (120, -238), (190, -240), (228, -208), (240, -160), (242, -96), (232, -44), (190, -30), (0, -28)]), 6)
    gfill(c, body, [(-242, HI), (-222, MID), (-188, PAINT), (-168, LOW), (-140, MID), (-90, PAINT), (-28, DEEP)], INK, 6)
    soft(c, body, sym([(0, -226), (150, -232), (180, -212), (0, -204)]), GLOSS, 170, 5)
    for s in (-1, 1):                                                                              # bonnet creases
        soft(c, body, [(s * 60, -234), (s * 84, -234), (s * 88, -178), (s * 74, -178)], CREASE, 150, 3)
        soft(c, body, [(s * 84, -234), (s * 100, -234), (s * 100, -178), (s * 90, -178)], SHEEN, 170, 3)
        soft(c, body, [(s * 214, -190), (s * 240, -160), (s * 240, -100), (s * 226, -110)], SHEEN, 120, 5)
    for s in (-1, 1):
        lamp = [(s * 86, -160), (s * 150, -170), (s * 222, -184), (s * 234, -164), (s * 214, -142), (s * 98, -136)]
        gfill(c, lamp, [(-184, (52, 58, 74)), (-136, (12, 13, 18))], INK, 5)
        col = (250, 252, 255) if on else (120, 126, 142)
        for x in (112, 168):                                                                       # two angular light signatures
            c.line([(s * (x + 38), -(152 + (x - 100) * .16)), (s * x, -(146 + (x - 100) * .12)), (s * (x + 6), -141), (s * (x + 34), -(142 + (x - 100) * .08))],
                   col, 5)
            c.ell(s * (x + 22), -(148 + (x - 100) * .12), 6, 5, col, None)
        kid = spline([(s * 9, -176), (s * 40, -182), (s * 70, -172), (s * 78, -120), (s * 62, -66), (s * 20, -58), (s * 9, -70)], 6)
        gfill(c, kid, [(-182, (34, 36, 44)), (-58, (5, 5, 8))], (8, 8, 10), 8)
        for i in range(8):
            y = -166 + i * 13
            x1 = 72 - max(0, i - 4) * 5
            c.line([(s * 15, y), (s * x1, y + 2)], (96, 100, 114), 3)
            c.line([(s * 15, y + 4), (s * x1, y + 6)], (44, 46, 56), 2)
        gfill(c, [(s * 106, -116), (s * 226, -124), (s * 234, -92), (s * 196, -56), (s * 118, -60)], [(-124, (28, 30, 38)), (-56, (6, 6, 9))], INK, 4)
        c.line([(s * 118, -88), (s * 222, -100)], (62, 66, 78), 4)
    c.poly(sym([(0, -52), (150, -50), (226, -46), (216, -22), (0, -18)]), CARBON, INK, 4)
    c.line([(-214, -38), (214, -38)], (76, 80, 94), 3)
    if plate:
        c.rr(-74, -92, 74, -62, 5, (244, 246, 250), INK, 4)                                            # number plate
        c.rr(-74, -92, -60, -62, 4, (20, 70, 190), None)
        c.text(7, -77, PLATE, FONT, 25, (16, 16, 20))
    roundel(c, 0, -198, 12)
    for i, col in enumerate(((60, 160, 230), (20, 50, 130), (226, 40, 40))):                       # M badge
        c.poly([(44 + i * 6, -128), (49 + i * 6, -128), (46 + i * 6, -116), (41 + i * 6, -116)], col, None)


@lru_cache(maxsize=4)
def _front(k, on):
    im = Image.new("RGBA", (int(560 * k), int(400 * k)), (0, 0, 0, 0))
    c = Cv(im, 280 * k, 380 * k, k)
    front_wheels(c)
    top = spline(sym([(0, -356), (84, -353), (126, -336), (176, -262), (196, -232)]), 6)
    gfill(c, top, [(-356, (86, 92, 108)), (-342, (34, 36, 46)), (-230, CARBON)], INK, 5)
    ws = sym([(0, -336), (108, -331), (164, -250), (0, -240)])
    gfill(c, ws, [(-336, (110, 136, 182)), (-296, (48, 62, 94)), (-240, (14, 18, 30))], (8, 8, 12), 5)
    soft(c, ws, [(-40, -340), (20, -340), (-60, -236), (-130, -236)], (190, 210, 245), 80, 4)
    front_body(c, on)
    return im


def front(c, on):
    k = round(c.s, 3)
    im = _front(k, on)
    c.im.paste(im, (int(round(c.ox - 280 * k)), int(round(c.oy - 380 * k))), im)


def top_view(c, brake=False):
    """seen from above, nose up, 80 x 200 units"""
    c.poly(spline([(-34, -92), (0, -100), (34, -92), (40, -50), (38, 30), (40, 70), (34, 96), (0, 100), (-34, 96), (-40, 70), (-38, 30),
                   (-40, -50)], 6), PAINT, INK, 5)
    c.line([(-16, -88), (-22, -42)], LOW, 3)
    c.line([(16, -88), (22, -42)], LOW, 3)
    c.poly([(-30, -34), (0, -42), (30, -34), (26, -8), (-26, -8)], GLASS, INK, 3)
    c.rr(-27, -6, 27, 44, 8, CARBON, None)
    c.poly([(-26, 46), (26, 46), (30, 70), (-30, 70)], GLASS, INK, 3)
    for s in (-1, 1):
        c.poly([(s * 18, -94), (s * 34, -88), (s * 36, -76), (s * 22, -86)], WHITE, None)
        c.rr(s * 27 - 9, 90, s * 27 + 9, 97, 2, (255, 50, 40) if brake else (150, 20, 20), None)
        c.rr(s * 45 - 5, -30, s * 45 + 5, -20, 3, CARBON, None)


# ------------------------------------------------------------------ lorry, 716 long, facing right
def truck(c, blink=False, tail=True):
    gfill(c, [(0, -270), (556, -270), (556, -64), (0, -64)], [(-270, (226, 231, 240)), (-240, (190, 197, 212)), (-150, (158, 166, 184)), (-64, (104, 111, 130))], INK, 6)
    for x in range(40, 556, 40):
        c.line([(x, -262), (x, -72)], (150, 158, 176), 1.6)
    c.text(278, -168, "NACHTFRACHT", FONT, 56, (32, 60, 130))
    c.rr(0, -66, 556, -52, 2, (44, 48, 60), INK, 3)
    c.rr(230, -52, 470, -26, 4, (58, 62, 76), INK, 3)                                              # side guard
    for x in range(20, 556, 88):
        c.rr(x, -64, x + 14, -56, 2, (255, 168, 40), None)
    c.poly([(556, -52), (716, -52), (716, -40), (556, -40)], (30, 32, 40), INK, 3)
    gfill(c, spline([(584, -40), (582, -150), (584, -250), (614, -280), (668, -276), (700, -216), (714, -140), (716, -44)], 6),
          [(-280, (236, 82, 62)), (-190, (206, 40, 28)), (-40, (112, 16, 14))], INK, 6)
    gfill(c, [(622, -214), (664, -214), (690, -146), (622, -146)], [(-214, (100, 122, 164)), (-146, (22, 28, 46))], INK, 5)
    c.poly([(694, -214), (704, -210), (714, -148), (700, -148)], GLASS, INK, 3)
    c.line([(612, -140), (612, -50)], (90, 12, 12), 3)
    c.rr(626, -132, 648, -126, 2, (40, 12, 12), None)
    c.rr(700, -222, 716, -172, 4, CARBON, INK, 3)
    c.rr(694, -92, 720, -70, 4, (255, 246, 210), INK, 3)
    for x in (64, 132, 200, 520, 664):
        c.ell(x, -34, 34, 34, (16, 16, 20), (6, 6, 8), 4)
        c.ell(x, -34, 19, 19, (120, 126, 138), (60, 64, 74), 3)
        c.ell(x, -34, 7, 7, (40, 42, 50), None)
    if tail:
        c.rr(-7, -92, 10, -58, 3, (255, 48, 36), INK, 3)
    if blink:
        c.rr(-8, -118, 10, -96, 3, (255, 176, 20), INK, 3)
