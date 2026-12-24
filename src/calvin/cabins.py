"""Drivers seen through the windscreen: Dennis in the M4, Herbert in his lorry."""
import math
import random
from functools import lru_cache

from PIL import Image, ImageChops, ImageDraw, ImageFilter

import cars
from cars import CARBON, front_body, front_wheels, gfill, sym
from cast import INK, curve, person, spline
from stage import BLK, H, SS, W, bg_night, cv, finn_photo, glow, lerp, light

SKIN = (240, 200, 160)
MX, MY, MK = 540, 1660, 2.1                                                          # M4 front view: middle, ground, scale
PANE = [(MX + x * MK, MY + y * MK) for x, y in spline(sym([(0, -398), (92, -394), (130, -376), (158, -312), (182, -256), (176, -240), (0, -230)]), 6)]
TPANE = [(66, 654), (90, 632), (990, 632), (1014, 654), (1030, 1240), (1008, 1264), (72, 1264), (50, 1240)]


def layer():
    im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    return im, cv(im)


def cut(im, pane):
    """remove the glass area from a body layer"""
    m = Image.new("L", im.size, 255)
    ImageDraw.Draw(m).polygon([(x * SS, y * SS) for x, y in pane], fill=0)
    im.putalpha(ImageChops.multiply(im.getchannel("A"), m))


def shine(im, pane, bands, a):
    """pale reflections on the glass"""
    m, k = Image.new("L", (W, H), 0), Image.new("L", (W, H), 0)
    for b in bands:
        ImageDraw.Draw(m).polygon(b, fill=a)
    ImageDraw.Draw(k).polygon(pane, fill=255)
    m = ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(9)), k).resize(im.size)
    im.alpha_composite(Image.merge("RGBA", [Image.new("L", im.size, v) for v in (196, 214, 250)] + [m]))


def seat(c, x, col, stitch):
    c.rr(x - 150, 850, x + 150, 1340, 70, col, INK, 8)
    c.rr(x - 84, 728, x + 84, 880, 40, col, INK, 8)
    for s in (-1, 1):
        c.line(curve([(x + s * 104, 900), (x + s * 92, 1040), (x + s * 104, 1300)]), stitch, 5)
    return c


@lru_cache(maxsize=1)
def _m4():
    ins, c = layer()                                                                # cabin behind the driver
    gfill(c, PANE, [(820, (22, 24, 36)), (1180, (38, 42, 62))], None)
    c.poly(spline([(350, 858), (540, 850), (730, 858), (770, 960), (310, 960)], 6), (30, 40, 84), INK, 6)      # rear window
    for s in (-1, 1):
        c.line([(540 + s * 330, 1106), (540 + s * 250, 1090)], (60, 130, 255) if s < 0 else (255, 60, 70), 6)    # ambient light
    for x in (400, 650):                                                            # M bucket seats in red leather
        c.poly(spline([(x - 112, 1200), (x - 118, 1060), (x - 84, 990), (x - 62, 900), (x, 876), (x + 62, 900), (x + 84, 990), (x + 118, 1060), (x + 112, 1200)], 8),
               (30, 31, 40), INK, 7)
        c.poly(spline([(x - 74, 1200), (x - 78, 1070), (x - 50, 1000), (x, 990), (x + 50, 1000), (x + 78, 1070), (x + 74, 1200)], 8), (176, 26, 32), INK, 5)
        c.poly(spline([(x - 42, 960), (x - 30, 914), (x, 904), (x + 30, 914), (x + 42, 960), (x, 968)], 6), (176, 26, 32), INK, 5)
        for y in (1040, 1080, 1120, 1160):
            c.line([(x - 52, y), (x + 52, y)], (120, 14, 20), 5)
        for i, col in enumerate(((70, 160, 235), (30, 60, 150), (240, 240, 244))):
            c.poly([(x - 16 + i * 12, 924), (x - 7 + i * 12, 924), (x - 12 + i * 12, 944), (x - 21 + i * 12, 944)], col, None)
    out, c0 = layer()
    c = c0.at(MX, MY, MK)
    front_wheels(c)
    top = spline(sym([(0, -420), (88, -416), (136, -398), (172, -322), (204, -238)]), 6)
    gfill(c, top, [(-420, (112, 120, 142)), (-402, (40, 43, 54)), (-230, CARBON)], INK, 5)
    cut(out, PANE)
    c = cv(out).at(MX, MY, MK)
    c.line([((x - MX) / MK, (y - MY) / MK) for x, y in PANE + PANE[:2]], (8, 8, 12), 5)
    c.poly(sym([(0, -250), (120, -254), (178, -260), (184, -238), (0, -226)]), (16, 17, 23), INK, 3)      # dashboard edge
    for x0, x1 in ((-150, 10), (20, 160)):
        c.line([(x0, -240), (x1, -250)], (70, 76, 92), 2.4)
    c.rr(-27, -401, 27, -383, 7, (12, 13, 18), (62, 68, 84), 2.5)
    front_body(c, True, plate=False)
    c.poly(sym([(0, -30), (150, -28), (232, -34), (238, -14), (0, -8)]), (20, 22, 28), INK, 4)            # carbon splitter
    c.rr(-62, -36, 62, -11, 4, (244, 246, 250), INK, 3.5)
    c.rr(-62, -36, -50, -11, 3, (20, 70, 190), None)
    c.text(6, -23, cars.PLATE, BLK, 21, (16, 16, 20))
    shine(out, PANE, ([(300, 820), (370, 820), (262, 1190), (150, 1190)], [(396, 820), (414, 820), (318, 1190), (292, 1190)]), 50)
    return ins, out


def wheel(c, x, y, r, badge):
    c.arc(x, y, r, r * .92, 180, 360, INK, 54)
    c.arc(x, y, r, r * .92, 180, 360, (40, 42, 54), 42)
    c.arc(x, y, r + 11, r * .92 + 11, 200, 340, (78, 84, 102), 5)
    if badge:
        c.rr(x - 7, y - r * .92 - 21, x + 7, y - r * .92 + 21, 2, (226, 40, 40), None)                        # red 12 o'clock mark


def in_car(t, who="jonas", passenger=None, limp=False, grab=False, still=False, **k):
    """the M4 comes straight at us at night, driver visible through the windscreen

    passenger = (name, options of person()); limp: hands off the wheel; grab: passenger holds the wheel; still: car stands"""
    real, t = t, 0.0 if still else t
    ins, out = _m4()
    im = bg_night(1010).copy()
    c = cv(im)
    c.poly([(480, 1008), (600, 1008), (1700, H), (-620, H)], (30, 32, 42), None)
    for s in (-1, 1):                                                               # edge lines and steel barriers
        c.poly([(540 + s * 50, 1008), (540 + s * 54, 1008), (540 + s * 930, H), (540 + s * 850, H)], (206, 210, 220), None)
        for (y0, y1, col) in ((0, .3, (150, 158, 176)), (.3, .55, (84, 90, 108)), (.55, .8, (166, 174, 190)), (.8, 1, (74, 80, 96))):
            c.poly([(540 + s * 70, 1002 + 5 * y0), (540 + s * 760, 1010 + 150 * y0), (540 + s * 760, 1010 + 150 * y1), (540 + s * 70, 1002 + 5 * y1)], col, None)
        for i in range(7):
            u = ((i / 7 + t * 2.6) % 1) ** 2.4
            x = 540 + s * (70 + 690 * u)
            c.poly([(x - 1 - 9 * u, 1006 + 150 * u), (x + 1 + 9 * u, 1006 + 150 * u), (x + 1 + 9 * u, 1010 + 250 * u), (x - 1 - 9 * u, 1010 + 250 * u)], (70, 75, 90), None)
    rnd = random.Random(2)
    for i in range(0 if still else 22):                                             # tunnel of light streaks out of the vanishing point
        an = rnd.uniform(-2.95, -.19)
        u = ((rnd.random() + t * rnd.uniform(1.1, 1.9)) % 1) ** 1.8
        r0, r1 = 210 + 900 * u, 210 + 900 * u + 30 + 260 * u
        c.line([(540 + r0 * math.cos(an), 1000 + r0 * math.sin(an)), (540 + r1 * math.cos(an), 1000 + r1 * math.sin(an))],
               tuple(int(v * (.25 + .6 * u)) for v in ((255, 226, 160), (120, 160, 255), (226, 234, 255), (255, 90, 70))[i % 4]), 2 + 6 * u)
    hop = math.sin(t * 41) * 2.5
    glow(im, 540, 1650, 620, 90, (0, 0, 0), 230)
    im.paste(ins, (0, round(hop * SS)), ins)
    glow(im, 650, 960, 230, 220, (86, 104, 190), 100)
    x = 650
    if passenger:
        glow(im, 400, 960, 200, 210, (86, 104, 190), 90)
        person(c.at(395, 1404 + hop, .9), passenger[0], t=real, legs=False, la=(12, 6), ra=(12, 6), **passenger[1])
        belt = curve([(395 - 74, 1066 + hop), (395 - 30, 1120 + hop), (395 + 40, 1200)])
        c.line(belt, INK, 23)
        c.line(belt, (196, 34, 40), 15)
    a = (14, 4) if limp else (39, 25)
    person(c.at(x, (1424 if limp else 1404) + hop, .9), who, t=real, legs=False, la=a, ra=a, **k)
    c.line(curve([(x + 74, 1066 + hop), (x + 30, 1120 + hop), (x - 40, 1200)]), INK, 23)
    c.line(curve([(x + 74, 1066 + hop), (x + 30, 1120 + hop), (x - 40, 1200)]), (196, 34, 40), 15)
    wheel(c.at(x, 1252 + hop, .72), 0, 0, 200, True)
    if grab:
        arm = curve([(452, 1096 + hop), (512, 1142 + hop), (572, 1112 + hop)])
        c.line(arm, INK, 52)
        c.line(arm, (44, 48, 62), 40)
    if grab:
        c.ell(588, 1104 + hop, 31, 27, SKIN, INK, 6)
        for o in (-8, 5):
            c.line([(588 + o, 1090 + hop), (590 + o, 1106 + hop)], (206, 160, 120), 3)
    for s in () if limp else (-1, 1):
        c.ell(x + s * 124, 1146 + hop, 29, 26, SKIN, INK, 6)
        for o in (-9, 3):
            c.line([(x + s * 124 + o, 1132 + hop), (x + s * 124 + o + s * 2, 1148 + hop)], (206, 160, 120), 3)
    im.paste(out, (0, round(hop * SS)), out)
    f = 1 + .06 * math.sin(t * 31)
    for s in (-1, 1):                                                               # laser lights
        glow(im, 540 + s * 335, 1332 + hop, 250 * f, 130 * f, (214, 228, 255), 150)
        glow(im, 540 + s * 330, 1332 + hop, 80 * f, 46 * f, (255, 255, 255), 200)
        light(im, [(540 + s * 290, 1690), (540 + s * 380, 1690), (540 + s * 620, 1960), (540 + s * 90, 1960)], (214, 226, 255), 52, 40)
    u = .9 if still else (t * 2.3) % 1                                                               # street lamps sweep over glass and bonnet
    if u < .5:
        y = lerp(790, 1330, u / .5)
        light(im, [(250, y), (830, y), (880, y + 44), (200, y + 44)], (255, 232, 176), 54, 18)
    return im, cv(im)


@lru_cache(maxsize=2)
def _lorry(dx):
    def P(p):
        return [(x + dx, y) for x, y in p]
    ins, c0 = layer()
    c = c0.at(dx, 0)
    gfill(c, TPANE, [(632, (34, 32, 42)), (1264, (24, 26, 38))], None)
    for i in range(17):                                                             # curtain of the sleeping berth
        x = 74 + i * 58
        gfill(c, [(x, 640), (x + 58, 640), (x + 58, 1264), (x, 1264)], [(x, (58, 40, 48)), (x + 26, (92, 62, 70)), (x + 58, (46, 32, 40))], None, axis=0)
    c.rr(60, 632, 1020, 676, 0, (40, 38, 48), None)
    for x in (290, 640):
        seat(c, x, (66, 72, 90), (150, 158, 178))
    out, c0 = layer()
    c = c0.at(dx, 0)
    c.rr(6, 360, 1074, 1960, 74, (0, 0, 0), INK, 10)
    gfill(c, spline([(20, 420), (90, 372), (540, 356), (990, 372), (1060, 420), (1074, 900), (1076, 1940), (4, 1940), (6, 900)], 8),
          [(356, (150, 24, 20)), (430, (228, 60, 46)), (640, (196, 34, 26)), (1290, (184, 30, 24)), (1420, (122, 18, 16)), (1900, (44, 8, 8))], INK, 9)
    gfill(c, [(40, 566), (1040, 566), (1062, 634), (18, 634)], [(566, (30, 32, 42)), (634, (12, 13, 18))], INK, 7)       # sun visor
    for x in (110, 324, 756, 970):
        c.rr(x - 26, 590, x + 26, 612, 8, (255, 184, 60), INK, 5)
    gfill(c, [(90, 1420), (990, 1420), (960, 1900), (120, 1900)], [(1420, (30, 32, 42)), (1900, (8, 8, 12))], INK, 8)
    for y in range(1452, 1900, 42):
        c.line([(120, y), (960, y)], (58, 62, 76), 7)
    c.rr(300, 1322, 780, 1396, 12, (238, 241, 247), INK, 6)
    c.text(540, 1360, "NACHTFRACHT", BLK, 54, (32, 60, 130))
    cut(out, P(TPANE))
    c = cv(out).at(dx, 0)
    c.line(TPANE + TPANE[:2], (8, 8, 12), 18)
    gfill(c, [(60, 1222), (1020, 1222), (1026, 1262), (54, 1262)], [(1222, (44, 46, 58)), (1262, (14, 15, 20))], INK, 5)   # dashboard edge
    for x0, x1 in ((120, 420), (440, 740), (700, 980)):
        c.line([(x0, 1276), (x1, 1252)], (6, 6, 10), 14)
        c.line([(x0, 1274), (x1, 1249)], (76, 82, 98), 3)
    for i, col in enumerate(((240, 200, 40), (230, 60, 50), (70, 140, 230), (240, 240, 240), (80, 180, 100), (240, 200, 40), (230, 60, 50))):
        x = 200 + i * 112
        c.poly([(x - 26, 642), (x + 26, 642), (x, 690)], col, INK, 4)               # pennants
    if dx == 0:
        for s in (-1, 1):
            c.rr(540 + s * 520 - 36, 760, 540 + s * 520 + 36, 1040, 18, CARBON, INK, 8)
    shine(out, P(TPANE), (P([(120, 632), (250, 632), (120, 1264), (50, 1264), (50, 980)]), P([(290, 632), (322, 632), (200, 1264), (162, 1264)])), 40)
    return ins, out


def cab(t, photo=True, dx=0, **k):
    """Herbert behind the big windscreen; the photo on the dashboard is the clue to the ending"""
    ins, out = _lorry(dx)
    im = bg_night(980).copy()
    c = cv(im)
    c.rr(-10, 980, W + 10, H, 0, (16, 18, 27), None)
    if dx:                                                                          # road beside the lorry
        for i in range(5):
            y = 1000 + ((t * .8 + i / 5) % 1) ** 2 * 900
            c.poly([(930 + (y - 1000) * .12, y), (940 + (y - 1000) * .14, y), (950 + (y - 1000) * .16, y + 40 + (y - 1000) * .1),
                    (934 + (y - 1000) * .13, y + 40 + (y - 1000) * .1)], (190, 194, 206), None)
    im.paste(ins, (0, 0), ins)
    x = 640 + dx
    b = math.sin(t * 9) * 2
    glow(im, x, 900, 360, 330, (226, 160, 96), 80)                                  # warm cabin lamp
    person(c.at(x, 1482 + b, 1.16), "herbert", t=t, legs=False, la=(39, 25), ra=(39, 25), **k)
    c.line(curve([(x + 104, 1040), (x + 40, 1130), (x - 70, 1250)]), INK, 32)
    c.line(curve([(x + 104, 1040), (x + 40, 1130), (x - 70, 1250)]), (52, 56, 72), 22)
    wheel(c, x, 1330, 262, False)
    for s in (-1, 1):
        c.ell(x + s * 196, 1208, 39, 35, SKIN, INK, 8)
        for o in (-13, 3):
            c.line([(x + s * 196 + o, 1188), (x + s * 196 + o + s * 3, 1210)], (206, 160, 120), 4)
    im.paste(out, (0, 0), out)
    if photo:
        finn_photo(c.at(232 + dx, 1130, .8))
    return im, cv(im)
