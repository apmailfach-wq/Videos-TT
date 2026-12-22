"""Drivers seen through the windscreen: Dennis in the M4, Herbert in his lorry."""
import math
import random
from functools import lru_cache

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from cars import CARBON, gfill, roundel
from cast import INK, curve, person, spline
from stage import BLK, H, SS, W, bg_night, cv, finn_photo, glow, lerp, light

SKIN = (240, 200, 160)
PANE = spline([(228, 652), (380, 634), (540, 630), (700, 634), (852, 652), (926, 850), (1006, 1130), (1034, 1262), (540, 1290), (46, 1262), (74, 1130), (154, 850)], 8)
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
    gfill(c, PANE, [(630, (20, 22, 32)), (1290, (34, 38, 56))], None)
    c.poly(spline([(330, 700), (540, 690), (750, 700), (800, 850), (280, 850)], 6), (26, 34, 72), INK, 8)      # rear window
    for s in (-1, 1):
        c.poly([(540 + s * 356, 730), (540 + s * 392, 860), (540 + s * 440, 1060), (540 + s * 330, 1060), (540 + s * 316, 760)], (24, 31, 66), INK, 7)
        c.line(curve([(540 + s * 330, 1110), (540 + s * 400, 1120), (540 + s * 460, 1150)]), (60, 130, 255) if s < 0 else (255, 60, 70), 6)
    for x in (300, 640):
        seat(c, x, (40, 42, 54), (240, 205, 30))
        c.rr(x - 30, 780, x + 30, 806, 8, (28, 30, 40), None)
        for i, col in enumerate(((70, 160, 235), (30, 60, 150), (226, 44, 44))):
            c.poly([(x - 20 + i * 13, 784), (x - 10 + i * 13, 784), (x - 14 + i * 13, 802), (x - 24 + i * 13, 802)], col, None)
    out, c = layer()                                                                # bodywork around the glass
    roof = spline([(200, 640), (330, 596), (540, 584), (750, 596), (880, 640), (960, 850), (1050, 1130), (1090, 1300), (-10, 1300), (30, 1130), (120, 850)], 8)
    gfill(c, roof, [(584, (84, 90, 108)), (640, (28, 30, 38)), (1300, (14, 15, 20))], INK, 9)
    hood = [(-20, 1330), (60, 1282), (540, 1306), (1020, 1282), (1100, 1330), (1100, 1930), (-20, 1930)]
    gfill(c, hood, [(1282, (252, 226, 40)), (1345, (214, 184, 6)), (1480, (150, 126, 2)), (1640, (92, 76, 2)), (1920, (34, 28, 2))], INK, 9)
    c.poly([(40, 1262), (540, 1288), (1040, 1262), (1056, 1294), (540, 1322), (24, 1294)], (12, 13, 18), INK, 5)
    for s in (-1, 1):
        for dx, col, wd in ((0, (92, 76, 0), 8), (9, (255, 238, 120), 4)):
            c.line(curve([(540 + s * (330 + dx), 1318), (540 + s * (290 + dx), 1500), (540 + s * (236 + dx), 1900)]), col, wd)
        c.poly(spline([(540 + s * 470, 1130), (540 + s * 500, 1096), (540 + s * 570, 1086), (540 + s * 580, 1190), (540 + s * 520, 1206), (540 + s * 476, 1180)], 6),
               CARBON, INK, 8)                                                      # M mirrors
        c.line([(540 + s * 494, 1120), (540 + s * 560, 1108)], (90, 96, 114), 5)
    cut(out, PANE)
    c = cv(out)
    c.line(PANE + PANE[:2], (8, 8, 12), 13)
    for x0, x1 in ((230, 560), (590, 930)):                                          # wipers
        c.line([(x0, 1268), (x1, 1246)], (6, 6, 10), 13)
        c.line([(x0, 1266), (x1, 1243)], (70, 76, 92), 3)
    c.rr(452, 640, 628, 704, 22, (12, 13, 18), (62, 68, 84), 5)                      # rear-view mirror from the back
    c.rr(526, 626, 554, 648, 4, (12, 13, 18), None)
    roundel(c, 540, 1800, 40, 1.1)
    shine(out, PANE, ([(250, 630), (330, 630), (150, 1290), (30, 1290)], [(360, 630), (384, 630), (214, 1290), (184, 1290)]), 46)
    return ins, out


def wheel(c, x, y, r, badge):
    c.arc(x, y, r, r * .92, 180, 360, INK, 54)
    c.arc(x, y, r, r * .92, 180, 360, (40, 42, 54), 42)
    c.arc(x, y, r + 11, r * .92 + 11, 200, 340, (78, 84, 102), 5)
    if badge:
        c.rr(x - 7, y - r * .92 - 21, x + 7, y - r * .92 + 21, 2, (226, 40, 40), None)                        # red 12 o'clock mark


def in_car(t, who="jonas", **k):
    """Dennis behind the windscreen of the M4, night flying past"""
    ins, out = _m4()
    im = bg_night(1010).copy()
    c = cv(im)
    c.rr(-10, 1010, W + 10, H, 0, (16, 18, 27), None)
    rnd = random.Random(2)
    for i in range(16):                                                             # lights shoot past on both sides
        s = 1 if i % 2 else -1
        u = (rnd.random() + t * rnd.uniform(1.0, 1.8)) % 1
        y = lerp(rnd.uniform(700, 980), 960, u)
        x = 540 + s * lerp(900, 330, u ** .6)
        L = lerp(260, 20, u)
        c.line([(x, y), (x + s * L, lerp(y, y - 30, .5))], ((255, 236, 170), (255, 190, 90), (226, 234, 255), (255, 80, 60))[i % 4], lerp(11, 2, u))
    im.paste(ins, (0, 0), ins)
    glow(im, 640, 900, 330, 330, (86, 104, 190), 110)
    x = 640
    person(c.at(x, 1482, 1.2), who, t=t, legs=False, la=(39, 25), ra=(39, 25), **k)
    c.line(curve([(x + 104, 1040), (x + 40, 1130), (x - 70, 1250)]), INK, 32)         # seat belt
    c.line(curve([(x + 104, 1040), (x + 40, 1130), (x - 70, 1250)]), (52, 56, 72), 22)
    wheel(c, x, 1322, 232, True)
    for s in (-1, 1):
        c.ell(x + s * 196, 1206, 39, 35, SKIN, INK, 8)
        for o in (-13, 3):
            c.line([(x + s * 196 + o, 1186), (x + s * 196 + o + s * 3, 1208)], (206, 160, 120), 4)
    im.paste(out, (0, 0), out)
    u = (t * 1.9) % 1                                                               # street lamps sweep over glass and bonnet
    if u < .6:
        y = lerp(620, 1900, u / .6)
        light(im, [(140, y), (940, y), (1000, y + 90), (80, y + 90)], (255, 226, 160), 46, 26)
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
