"""2D cartoon shots for 'Endstation Führerschein' (style of the creator's 'Du schenkst es weiter' video).

Every shot is fn(lt, dur, T) -> RGBA 1080x1920. Overlays (banner, captions) are added by render.py.
"""
import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

import people
from flat import (F_DJ, H, INK, SS, W, Cv, beam, bez, capsule_pts, clamp01, ease_back, ease_in, ease_io, ease_out,
                  ell_pts, font, glow, lerp, mixc, rot_pts, sepia, shade, smooth_closed, smooth_open, text_w)
from people import draw_person

CTX = people.CTX
YEL = (250, 214, 70)
RED = (214, 40, 46)
WARM = (255, 214, 140)
BLUE_L = (80, 150, 255)
CAR_C = (66, 112, 186)
GROUND = 1400  # rail / wheel contact line
STAGE = (540, 1060, 1.24)  # camera for the wide stage shots


# ------------------------------------------------------------------ helpers
def tri(T, f=1.0):
    return abs((T * f) % 2 - 1)


_BASE = {}


def base(key, cam, draw):
    k = (key, round(cam[0], 1), round(cam[1], 1), round(cam[2], 3))
    if k not in _BASE:
        cv = Cv(fill=(0, 0, 0, 255), cam=cam)
        draw(cv)
        if len(_BASE) > 40:
            _BASE.clear()
        _BASE[k] = cv.im
    cv = Cv(cam=cam)
    cv.im = _BASE[k].copy()
    cv.d = ImageDraw.Draw(cv.im, "RGBA")
    return cv


def gradient_rect(cv, x0, y0, x1, y1, top, bottom, steps=24):
    for i in range(steps):
        a = y0 + (y1 - y0) * i / steps
        b = y0 + (y1 - y0) * (i + 1) / steps + 1
        cv.rect(x0, a, x1, b, mixc(top, bottom, i / (steps - 1)), None)


# ------------------------------------------------------------------ car (generic hatchback, side view, faces right)
BODY = [(-440, -62), (-452, -150), (-430, -232), (-330, -340), (110, -346), (300, -232), (432, -205),
        (458, -132), (448, -62)]
WIN_R = [(-392, -238), (-326, -322), (-168, -326), (-168, -238)]
WIN_F = [(-148, -238), (-148, -328), (100, -330), (252, -238)]
WHEELS = (-268, 292)
WR = 66


def car_local(x, y, s, sag=0.0, tilt=0.0):
    def f(px, py):
        if tilt:
            ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
            px, py = px * ca - py * sa, px * sa + py * ca
        return (x + px * s, y + (py + sag) * s)
    return f


def draw_car(cv, x, y, s=1.0, T=0.0, occ=(), spin=0.0, flat=0.0, sag=0.0, tilt=0.0, beam_a=1.0, door=0.0,
             tree=0.0, tail=0.0, bounce=0.0, body_c=CAR_C, glass=True):
    """occ: list of (who, local_x, local_neck_y, scale, seed, kw)."""
    y = y - bounce
    body_sag = sag * 34 + flat * 16
    f = car_local(x, y, s, body_sag, tilt)
    fw = car_local(x, y, s, 0, 0)
    w = 5 * s
    # headlight beam (behind everything)
    if beam_a > 0:
        hx, hy = f(436, -182)
        cv.paste(beam(int(780 * s), int(420 * s)), hx + 380 * s, hy + 10 * s, alpha=beam_a)
    # tree pokes out of the rear window and over the roof (behind the body outline)
    if tree > 0:
        _tree_in_car(cv, f, s, tree)
    # body
    cv.poly([f(*p) for p in smooth_closed(BODY, 6)], body_c, INK, w)
    # lower dark skirt + bumpers
    cv.poly([f(-446, -100), f(452, -100), f(448, -62), f(-440, -62)], shade(body_c, -0.35), INK, w * 0.8)
    # windows + occupants (clipped)
    if glass:
        wins = [[f(*p) for p in WIN_R], [f(*p) for p in WIN_F]]
        xs = [p[0] for wpts in wins for p in wpts]
        ys = [p[1] for wpts in wins for p in wpts]
        sub = cv.sub(min(xs) - 4, min(ys) - 4, max(xs) + 4, max(ys) + 4)
        for wpts in wins:
            sub.poly(wpts, (44, 52, 66), None)
        for who, lx, ly, sc, seed, kw in occ:
            px, py = f(lx, ly)
            draw_person(sub, who, px, py, sc * s, T, seed=seed, **kw)
        for wpts in wins:  # glass tint + reflection
            sub.poly(wpts, (170, 210, 236, 46), None)
        cv.composite(sub, mask_pts=wins)
        for wpts in wins:
            cv.poly(wpts, None, INK, w)
        for a, b in ((-300, -120), (20, 200)):
            cv.poly([f(a, -330), f(a + 40, -330), f(b - 60, -238), f(b - 100, -238)], (255, 255, 255, 50), None)
    # door lines, handles, mirror, lights
    cv.line([f(-158, -236), f(-160, -100)], shade(body_c, -0.45), w * 0.8)
    cv.line([f(262, -232), f(250, -100)], shade(body_c, -0.45), w * 0.8)
    cv.line([f(-420, -150), f(440, -150)], shade(body_c, 0.18), w * 0.6)
    for hx in (-250, 120):
        cv.poly([f(hx, -200), f(hx + 50, -200), f(hx + 50, -190), f(hx, -190)], shade(body_c, 0.4), INK, 2.5 * s)
    cv.poly([f(250, -260), f(290, -262), f(292, -232), f(252, -236)], shade(body_c, -0.15), INK, 3.5 * s)
    cv.poly([f(*p) for p in ell_pts(428, -178, 22, 15)], (255, 246, 210), INK, 3.5 * s)
    cv.poly([f(-448, -212), f(-430, -214), f(-428, -168), f(-450, -166)], (220, 40, 46), INK, 3.5 * s)
    # tailgate (open -> swings up from the roof hinge)
    if tail > 0:
        hinge = (-330, -340)
        gate = [(-440, -62), (-452, -150), (-430, -232), (-330, -340)]
        gate = rot_pts(gate, hinge[0], hinge[1], 95 * tail)
        cv.poly([f(*p) for p in gate], shade(body_c, -0.1), INK, w)
    # open front door: dark gap + panel swung toward the camera
    if door > 0:
        gap = [f(-150, -236), f(258, -236), f(250, -100), f(-152, -100)]
        cv.poly(gap, (26, 24, 30), INK, w)
        d = door
        hx0, hy0 = f(258, -236)
        hx1, hy1 = f(250, -100)
        L = 380 * s * d
        panel = [(hx0, hy0), (hx0 + L, hy0 - 40 * s * d), (hx1 + L, hy1 + 50 * s * d), (hx1, hy1)]
        cv.poly(panel, shade(body_c, 0.05), INK, w)
        winp = [(hx0 + 8 * s, hy0 - 4), (hx0 + 8 * s, hy0 - 96 * s), (hx0 + L * 0.82, hy0 - 40 * s * d - 110 * s * d),
                (hx0 + L * 0.82, hy0 - 40 * s * d)]
        cv.poly(winp, (170, 210, 236, 120), INK, w)
    # wheels
    for wx in WHEELS:
        cx, cy = fw(wx, -WR)
        cy += (0 if flat < 0.5 else 14 * s)
        cv.poly([fw(wx - 92, -WR + 2), fw(wx - 80, -WR - 74), fw(wx, -WR - 96), fw(wx + 80, -WR - 74),
                 fw(wx + 92, -WR + 2)], (22, 20, 26), None)
        if flat > 0.5:
            cv.ellipse(cx, cy + 6 * s, WR * 1.18 * s, WR * 0.74 * s, (38, 36, 40), INK, w)
        else:
            cv.ellipse(cx, cy, WR * s, WR * s, (38, 36, 40), INK, w)
        rr = 40 * s * (0.8 if flat > 0.5 else 1)
        cv.ellipse(cx, cy, rr, rr * (0.75 if flat > 0.5 else 1), (196, 200, 210), INK, 3.5 * s)
        for k in range(5):
            a = spin + k * 2 * math.pi / 5
            cv.line([(cx, cy), (cx + math.cos(a) * rr * 0.85, cy + math.sin(a) * rr * 0.85 *
                                (0.75 if flat > 0.5 else 1))], (120, 126, 140), 4 * s)
        cv.ellipse(cx, cy, 10 * s, 10 * s, (150, 154, 166), INK, 2.5 * s)


def _tree_in_car(cv, f, s, a):
    base_p = (-300, -300)
    tip = (-560, -560 + 30 * (1 - a))
    for k in range(5):
        t = k / 5
        cx = lerp(base_p[0], tip[0], t)
        cy = lerp(base_p[1], tip[1], t)
        wdt = 110 * (1 - t * 0.7)
        ang = math.atan2(tip[1] - base_p[1], tip[0] - base_p[0])
        nx, ny = -math.sin(ang), math.cos(ang)
        p0 = (cx + nx * wdt, cy + ny * wdt)
        p1 = (cx - nx * wdt, cy - ny * wdt)
        p2 = (cx + math.cos(ang) * 110, cy + math.sin(ang) * 110)
        cv.poly([f(*p0), f(*p2), f(*p1)], mixc((40, 140, 64), (20, 96, 44), t), INK, 4 * s)
    for k, col in enumerate([(230, 50, 50), YEL, (80, 150, 240), (230, 50, 50), YEL]):
        t = 0.15 + k * 0.16
        cx = lerp(base_p[0], tip[0], t) + (20 if k % 2 else -20)
        cy = lerp(base_p[1], tip[1], t) + (15 if k % 2 else -10)
        px, py = f(cx, cy)
        cv.ellipse(px, py, 11 * s, 11 * s, col, INK, 2.5 * s)
    px, py = f(*tip)
    star = [(px + math.cos(math.radians(-90 + i * 36)) * (26 if i % 2 == 0 else 11) * s,
             py + math.sin(math.radians(-90 + i * 36)) * (26 if i % 2 == 0 else 11) * s) for i in range(10)]
    cv.poly(star, YEL, INK, 3 * s)


# ------------------------------------------------------------------ backgrounds
def track_bed(cv, x0, x1, off=0.0):
    """gravel bed + a second (foreground) track below the rail line, so the lower frame is not empty"""
    gradient_rect(cv, x0, GROUND + 34, x1, 2400, (62, 56, 54), (34, 30, 32))
    rnd = random.Random(11)
    span = x1 - x0
    for _ in range(420):
        gx = x0 + (rnd.uniform(0, span) - off) % span
        gy = rnd.uniform(GROUND + 40, 2000)
        c = rnd.randint(70, 112)
        cv.dot(gx, gy, rnd.uniform(3, 7.5), (c, c - 6, c - 10))
    o = off % 150
    for xx in range(int(x0) - 150, int(x1) + 150, 150):  # sleepers of the foreground track
        sx = xx - o
        cv.poly([(sx, GROUND + 230), (sx + 90, GROUND + 230), (sx + 104, GROUND + 330), (sx - 14, GROUND + 330)],
                (92, 72, 56), INK, 3)
    for ry in (GROUND + 250, GROUND + 300):
        cv.rect(x0, ry - 9, x1, ry + 9, (178, 178, 188), INK, 3)
        cv.line([(x0, ry - 4), (x1, ry - 4)], (226, 226, 234), 3)


def bg_platform(cv):
    gradient_rect(cv, -400, -400, 1500, 380, (46, 38, 36), (70, 56, 50))
    cv.rect(-400, 370, 1500, 1010, (224, 200, 160), None)
    for yy in range(400, 1010, 52):
        cv.line([(-400, yy), (1500, yy)], (200, 176, 138), 2)
    for k, xx in enumerate(range(-400, 1500, 78)):
        cv.line([(xx, 380), (xx, 1005)], (200, 176, 138), 2)
    cv.rect(-400, 360, 1500, 384, (90, 72, 60), INK, 4)
    for xx in range(-300, 1500, 360):  # light panels + glow
        cv.rect(xx, 330, xx + 260, 352, (255, 244, 214), INK, 3, r=6)
        cv.paste(glow(300, (255, 230, 170), 2.0, 0.35), xx + 130, 420)
    # station sign
    # departure board
    if _PLATFORM_BOARD[0]:
        cv.rect(560, 600, 1010, 760, (26, 24, 28), INK, 5, r=12)
        cv.text(590, 645, "U  Hauptbahnhof", 38, (255, 178, 40), anchor="lm")
        cv.text(590, 715, "Nächste Bahn: ???", 34, (255, 178, 40), anchor="lm")
    # floor
    cv.rect(-400, 1005, 1500, 1100, (150, 144, 138), INK, 4)
    for xx in range(-400, 1500, 120):
        cv.line([(xx, 1005), (xx - 30, 1100)], (132, 126, 120), 2)
    cv.rect(-400, 1066, 1500, 1082, (246, 204, 40), None)
    cv.rect(-400, 1100, 1500, 1140, (96, 90, 86), INK, 4)
    # track pit
    gradient_rect(cv, -400, 1140, 1500, 1500, (40, 34, 36), (24, 22, 26))
    cv.rect(-400, GROUND, 1500, GROUND + 16, (170, 170, 178), INK, 3)
    for xx in range(-400, 1500, 70):
        cv.rect(xx, GROUND + 16, xx + 40, GROUND + 34, (80, 64, 52), INK, 2)
    track_bed(cv, -400, 1500)


def bg_tunnel(cv, off=0.0):
    gradient_rect(cv, -600, -400, 1700, 1400, (52, 56, 70), (30, 32, 42))
    cv.rect(-600, -400, 1700, 300, (24, 24, 32), None)
    cv.poly(smooth_open([(-600, 300), (540, 240), (1700, 300)]) + [(1700, 330), (-600, 330)], (36, 38, 50), INK, 4)
    o = off % 360
    for xx in range(-720, 1800, 360):  # wall segments
        cv.line([(xx - o, 330), (xx - o, 1390)], (24, 26, 34), 6)
    for xx in range(-540, 1900, 540):  # lamps
        lx = xx - (off % 540)
        cv.paste(glow(210, (255, 214, 140), 2.0, 0.55), lx, 560)
        cv.rect(lx - 46, 548, lx + 46, 572, (255, 236, 190), INK, 3, r=6)
    for yy in (700, 722):  # cables
        cv.line([(-600, yy), (1700, yy)], (20, 20, 26), 5)
    cv.line([(-600, 430), (1700, 430)], (16, 16, 20), 4)  # catenary
    for xx in range(-600, 1900, 180):
        dx = xx - (off % 180)
        cv.line([(dx, 400), (dx, 430)], (16, 16, 20), 3)
    cv.rect(-600, 1390, 1700, 1500, (34, 30, 30), None)
    cv.rect(-600, GROUND, 1700, GROUND + 16, (176, 176, 184), INK, 3)
    for xx in range(-600, 1800, 70):
        sx = xx - (off % 70)
        cv.rect(sx, GROUND + 16, sx + 40, GROUND + 34, (80, 64, 52), INK, 2)
    track_bed(cv, -600, 1700, off)


def bg_street(cv):
    gradient_rect(cv, -400, -400, 1500, 1260, (16, 22, 58), (66, 44, 86))
    rnd = random.Random(4)
    for _ in range(80):
        cv.dot(rnd.uniform(-300, 1400), rnd.uniform(-300, 700), rnd.uniform(1.5, 3.2), (255, 255, 240))
    cv.ellipse(860, 120, 60, 60, (250, 240, 200), INK, 4)
    x = -300
    while x < 1500:  # houses
        bw, bh = rnd.randint(170, 260), rnd.randint(420, 680)
        top = 1240 - bh
        col = rnd.choice([(78, 64, 96), (96, 70, 80), (70, 70, 104), (104, 84, 70)])
        cv.poly([(x, 1240), (x, top), (x + bw / 2, top - 110), (x + bw, top), (x + bw, 1240)], col, INK, 4)
        for wy in range(top + 50, 1190, 96):
            for wx in range(x + 28, x + bw - 50, 66):
                lit = rnd.random() < 0.45
                cv.rect(wx, wy, wx + 34, wy + 48, (255, 206, 120) if lit else (40, 38, 58), INK, 3)
        x += bw + rnd.randint(0, 12)
    for lx in (80, 470):
        cv.rect(lx - 7, 800, lx + 7, 1250, (40, 40, 48), INK, 3)
        cv.line([(lx, 806), (lx + 50, 800)], (40, 40, 48), 8)
        cv.paste(glow(220, (255, 214, 140), 2.0, 0.7), lx + 56, 820)
        cv.ellipse(lx + 56, 812, 22, 12, (255, 240, 200), INK, 3)
    cv.rect(-400, 1240, 1500, 2400, (52, 50, 58), None)
    cv.rect(-400, 1240, 1500, 1262, (96, 92, 98), INK, 3)
    cv.rect(-400, GROUND, 1500, GROUND + 12, (170, 170, 178), INK, 2)
    for x0 in range(-400, 1500, 150):
        cv.rect(x0, 1560, x0 + 80, 1572, (230, 230, 230), None)
    # tunnel portal (ramp down at the right)
    cv.poly([(700, 900), (1500, 900), (1500, GROUND + 40), (700, GROUND + 40)], (126, 122, 130), INK, 5)
    cv.poly(smooth_open([(750, GROUND + 40), (750, 1040), (800, 980), (1500, 980)]) + [(1500, GROUND + 40)],
            (8, 8, 12), INK, 5)
    cv.rect(700, 880, 1500, 930, (150, 146, 156), INK, 4)
    cv.rect(820, 770, 900, 850, (255, 206, 0), INK, 4, r=10)
    cv.text(860, 810, "U", 56, (30, 26, 24))


def bg_interior(cv, T):
    cv.rect(-200, -400, 1300, 2400, (34, 30, 32), None)
    # rear window with tunnel lamps rushing past
    cv.rect(120, 380, 960, 720, (30, 32, 44), INK, 6, r=60)
    for k in range(3):
        lx = 960 - ((T * 900 + k * 360) % 1080)
        if 120 < lx < 960:
            cv.paste(glow(120, (255, 214, 140), 2, 0.7), lx, 520)
    cv.rect(-200, 260, 1300, 380, (178, 168, 156), INK, 5)  # headliner
    cv.poly([(-200, 260), (120, 380), (100, 1100), (-200, 1300)], (60, 56, 60), INK, 6)
    cv.poly([(1280, 260), (960, 380), (980, 1100), (1280, 1300)], (60, 56, 60), INK, 6)


def mirror_freshener(cv, T):
    cv.line([(540, 260), (540, 300)], (40, 40, 44), 8)
    cv.rect(430, 296, 650, 350, (50, 50, 56), INK, 5, r=20)
    sw = math.sin(T * 3) * 10
    cv.line([(560, 350), (560 + sw * 0.3, 430)], (230, 230, 230), 2)
    cv.poly([(560 + sw, 430), (585 + sw, 500), (535 + sw, 500)], (60, 170, 80), INK, 3)


def dashboard(cv):
    cv.poly(smooth_open([(-200, 1380), (540, 1330), (1300, 1380)]) + [(1300, 2400), (-200, 2400)], (46, 44, 50),
            INK, 6)
    cv.rect(600, 1400, 860, 1480, (24, 24, 28), INK, 4, r=30)
    for k, cx in enumerate((660, 800)):
        cv.ellipse(cx, 1440, 30, 30, (230, 230, 240), INK, 3)
        cv.line([(cx, 1440), (cx + 20, 1425 + k * 25)], RED, 3)


def steering_wheel(cv, x, y, T):
    cv.ellipse(x, y, 210, 190, None, (26, 26, 30), 30)
    cv.ellipse(x, y, 210, 190, None, INK, 4)
    cv.ellipse(x, y, 160, 140, None, INK, 4)
    cv.poly([(x - 150, y), (x - 50, y - 20), (x + 50, y - 20), (x + 150, y), (x + 60, y + 60), (x - 60, y + 60)],
            (30, 30, 34), INK, 4)
    cv.ellipse(x, y + 10, 46, 40, (40, 40, 46), INK, 4)


# ------------------------------------------------------------------ overlays in the reference style
@lru_cache(maxsize=8)
def banner_img(tag, title, tag_bg=(250, 214, 70), tag_fg=(200, 30, 36)):
    cv = Cv()
    cx, cy = 540, 300
    tw = max(560, text_w(title, 58) + 90)
    # ribbon ends
    for sd in (-1, 1):
        ex = cx + sd * (tw / 2 + 20)
        cv.poly([(ex - sd * 60, cy - 20), (ex + sd * 40, cy - 20), (ex + sd * 10, cy + 28), (ex + sd * 40, cy + 74),
                 (ex - sd * 60, cy + 74)], (150, 20, 30), INK, 5)
    cv.rect(cx - tw / 2, cy - 42, cx + tw / 2, cy + 52, (204, 32, 40), INK, 5, r=6)
    cv.rect(cx - tw / 2 + 10, cy - 32, cx + tw / 2 - 10, cy + 42, None, (250, 200, 90), 4, r=4)
    cv.text(cx, cy + 6, title, 58, (255, 238, 180), stroke=3, stroke_fill=(120, 14, 20))
    # bow + tag
    for sd in (-1, 1):
        cv.ellipse(cx + sd * 62, cy - 50, 50, 22, (200, 30, 36), INK, 4, rot=sd * 12)
    tgw = text_w(tag, 40) + 44
    cv.rect(cx - tgw / 2, cy - 92, cx + tgw / 2, cy - 36, tag_bg, INK, 4, r=14)
    cv.text(cx, cy - 64, tag, 40, tag_fg)
    im = cv.finish()
    return im


def badge_box(cv, x, y, text, size=96, p=1.0):
    """Dark box with yellow border (like the '1987' year badge)."""
    if p <= 0:
        return
    sc = lerp(0.6, 1.0, ease_back(clamp01(p / 0.25)))
    tw = text_w(text, size) + 70
    h = size * 1.45
    sub = Cv()
    sub.rect(540 - tw / 2, 960 - h / 2, 540 + tw / 2, 960 + h / 2, (34, 26, 20), (240, 190, 60), 7, r=24)
    sub.text(540, 962, text, size, YEL)
    im = sub.im.crop((int((540 - tw / 2 - 10) * SS), int((960 - h / 2 - 10) * SS), int((540 + tw / 2 + 10) * SS),
                      int((960 + h / 2 + 10) * SS)))
    cv.paste(im, x, y, sc, clamp01(p / 0.1))


def outline_text(cv, x, y, text, size, fill=(255, 255, 255), p=1.0, stroke=6):
    if p <= 0:
        return
    cv.text(x, y, text, size * lerp(0.7, 1, ease_back(clamp01(p / 0.25))), fill, stroke=stroke, stroke_fill=INK)


def stamp(cv, x, y, lines, p, rot=-8, col=RED, size=100):
    if p <= 0:
        return
    sub = Cv()
    tw = max(text_w(l, size) for l in lines) + 80
    h = size * 1.2 * len(lines) + 50
    sub.rect(540 - tw / 2, 960 - h / 2, 540 + tw / 2, 960 + h / 2, (252, 248, 240), col, 12, r=20)
    for i, l in enumerate(lines):
        sub.text(540, 960 - h / 2 + 25 + size * 0.6 + i * size * 1.2, l, size, col)
    im = sub.im.crop((int((540 - tw / 2 - 20) * SS), int((960 - h / 2 - 20) * SS), int((540 + tw / 2 + 20) * SS),
                      int((960 + h / 2 + 20) * SS)))
    sc = lerp(2.0, 1.0, ease_out(clamp01(p / 0.2)))
    cv.paste(im, x, y, sc, clamp01(p / 0.1), rot=rot)


def info_pill(cv, x, y, text, p, size=34, bg=(252, 250, 244), fg=(40, 30, 26)):
    if p <= 0:
        return
    tw = text_w(text, size) + 56
    sub = Cv()
    sub.rect(540 - tw / 2, 960 - size, 540 + tw / 2, 960 + size, bg, INK, 4, r=size)
    sub.text(540, 962, text, size, fg)
    im = sub.im.crop((int((540 - tw / 2 - 8) * SS), int((960 - size - 8) * SS), int((540 + tw / 2 + 8) * SS),
                      int((960 + size + 8) * SS)))
    cv.paste(im, x, y, lerp(0.7, 1, ease_back(clamp01(p / 0.25))), clamp01(p / 0.1))


def burst(cv, x, y, text, p, size=90):
    if p <= 0 or p >= 1:
        return
    sc = lerp(0.4, 1.0, ease_back(clamp01(p * 3)))
    pts = []
    for k in range(24):
        r = (230 if k % 2 == 0 else 140) * sc
        a = k * math.pi / 12
        pts.append((x + math.cos(a) * r, y + math.sin(a) * r * 0.8))
    a = 1 - ease_in(p)
    cv.poly(pts, YEL + (int(255 * a),), INK + (int(255 * a),), 6)
    cv.text(x, y, text, size * sc, RED + (int(255 * a),), stroke=5, stroke_fill=INK + (int(255 * a),))


def uturn(cv, x, y, s, col):
    cv.line(ell_pts(x, y - 20 * s, 40 * s, 40 * s, n=20, a0=180, a1=360), col, 16 * s)
    cv.line([(x - 40 * s, y - 20 * s), (x - 40 * s, y + 60 * s)], col, 16 * s)
    cv.line([(x + 40 * s, y - 20 * s), (x + 40 * s, y + 10 * s)], col, 16 * s)
    cv.poly([(x + 14 * s, y + 6 * s), (x + 66 * s, y + 6 * s), (x + 40 * s, y + 46 * s)], col, None)


def navi_panel(cv, x, y, text, typed=1.0, alert=0.0, wdt=600, p=1.0, size=50):
    if p <= 0:
        return
    col = mixc((40, 220, 200), (240, 70, 70), alert)
    h = 230 * size / 50
    cv.rect(x - wdt / 2, y - h / 2, x + wdt / 2, y + h / 2, (16, 20, 28), col, 8, r=36)
    uturn(cv, x - wdt / 2 + 110, y + 5, 1.3, col)
    n = int(len(text) * typed)
    words = text[:n]
    lines, cur = [], ""
    for wd in words.split(" "):
        t = (cur + " " + wd).strip()
        if cur and text_w(t, size) > wdt - 240:
            lines.append(cur)
            cur = wd
        else:
            cur = t
    if cur:
        lines.append(cur)
    for i, l in enumerate(lines):
        cv.text(x - wdt / 2 + 205, y - (len(lines) - 1) * size * 0.64 + i * size * 1.28, l, size, (255, 255, 255),
                anchor="lm")


# ------------------------------------------------------------------ S1: tunnel rush (front view)
def shot_tunnel_rush(lt, dur, T, title=True, navi=True):
    """hook: from frame 1 the car is already racing through the rail tunnel, driver in panic"""
    k = ease_out(clamp01(lt / 0.9))
    z = lerp(2.1, 1.25, k)
    cam = (CAR_X + lerp(110, 0, k), GROUND - lerp(300, 360, k), z)
    cv = Cv(fill=(0, 0, 0, 255), cam=cam)
    off = lt * 2600 + 300
    bg_tunnel(cv, off)
    rnd = random.Random(int(lt * 30))
    for _ in range(10):  # speed streaks
        y = rnd.uniform(GROUND - 900, GROUND - 40)
        x = rnd.uniform(-200, 1300)
        cv.line([(x, y), (x + rnd.uniform(160, 420), y)], (255, 255, 255, rnd.randint(40, 110)), rnd.uniform(3, 7))
    bump = abs(math.sin(lt * 23)) * 7
    occ = [occ_front(worry=1.0, sweat=1.0, red=0.6, gaze=(1.0, -0.1), smile=-0.5, raise_=1.0)]
    draw_car(cv, CAR_X, GROUND, 0.92, T, occ, spin=lt * 36, bounce=bump, tilt=math.sin(lt * 17) * 1.2)
    for wx in (CAR_X - 300 * 0.92, CAR_X + 250 * 0.92):  # sparks from rims on the rails
        for _ in range(9):
            ang = math.radians(rnd.uniform(160, 205))
            ln = rnd.uniform(40, 150)
            x0, y0 = wx + rnd.uniform(-20, 20), GROUND - 4
            cv.line([(x0, y0), (x0 + math.cos(ang) * ln, y0 + math.sin(ang) * ln * 0.5 - rnd.uniform(0, 40))],
                    rnd.choice([(255, 214, 90), (255, 160, 50), (255, 250, 200)]), rnd.uniform(3, 6))
        cv.paste(glow(140, (255, 180, 70), 2.0, 0.6), wx, GROUND - 10)
    im = cv.finish()
    c2 = Cv()
    if navi:
        p = clamp01((lt - 0.2) / 0.2)
        navi_panel(c2, 540, 1525, "Bitte wenden.", clamp01((lt - 0.3) / 0.45), 0.5 + 0.5 * math.sin(lt * 9),
                   wdt=600, p=p)
    if title:
        p = clamp01(lt / 0.15)
        badge_box(c2, 540, 470, "DAS IST", 84, p)
        badge_box(c2, 540, 610, "WIRKLICH PASSIERT", 84, p - 0.08)
    im.alpha_composite(c2.finish())
    sh = math.sin(lt * 50) * 5
    return im.transform(im.size, Image.AFFINE, (1, 0, sh, 0, 1, sh * 0.5), resample=Image.BILINEAR)


def _tunnel_pov(lt, dur, T, title=True, navi=True):
    cv = Cv(fill=(10, 10, 14, 255))
    vx, vy = 540, 900
    for sd in (-1, 1):
        cv.poly([(vx + sd * 6, vy), (vx + sd * 14, vy), (vx + sd * 520, 2000), (vx + sd * 430, 2000)],
                (150, 150, 158), INK, 3)
    for k in range(14):
        z = ((k - lt * 3.0) % 14) / 14 + 0.02
        sc = 0.06 / z
        if sc > 3.0:
            continue
        a = int(255 * clamp01(1.6 - sc * 0.4) * clamp01(sc * 2.5))
        rw, rh = 760 * sc, 920 * sc
        arch = smooth_open([(vx - rw / 2, vy + rh * 0.45), (vx - rw / 2, vy - rh * 0.1), (vx, vy - rh * 0.55),
                            (vx + rw / 2, vy - rh * 0.1), (vx + rw / 2, vy + rh * 0.45)], 8)
        cv.line(arch, (86, 80, 86, a), max(2, 16 * sc))
        cv.line(arch, (20, 18, 20, a), max(1, 4 * sc))
        for sd in (-1, 1):
            cv.ellipse(vx + sd * rw * 0.45, vy - rh * 0.12, 14 * sc, 9 * sc, (255, 226, 160, a), None)
        cv.rect(vx - rw * 0.42, vy + rh * 0.43, vx + rw * 0.42, vy + rh * 0.43 + max(2, 12 * sc), (70, 56, 46, a),
                None)
    cv.paste(glow(380, (255, 220, 150), 2.0, 0.45), vx, vy)
    for sd in (-1, 1):  # headlight cones from below
        b = beam(900, 700).rotate(-90 + sd * 8, expand=True)
        cv.paste(b, vx + sd * 200, 1500, 1.0, 0.85)
    if navi:
        p = clamp01((lt - 0.35) / 0.25)
        navi_panel(cv, 540, 1180, "Bitte wenden.", clamp01((lt - 0.45) / 0.5),
                   0.5 + 0.5 * math.sin(lt * 9), wdt=560, p=p)
    if title:
        p = clamp01(lt / 0.2)
        badge_box(cv, 540, 560, "DAS IST", 70, p)
        badge_box(cv, 540, 690, "WIRKLICH PASSIERT", 70, p - 0.08)
    im = cv.finish()
    sh = math.sin(lt * 50) * 4
    return im.transform(im.size, Image.AFFINE, (1, 0, sh, 0, 1, sh * 0.5), resample=Image.BILINEAR)


# ------------------------------------------------------------------ S2: onto the tracks
def shot_street(lt, dur, T, t_direkt=4.0):
    z = 1 + 0.8 * ease_in(clamp01((lt - t_direkt) / max(0.3, dur - t_direkt)))
    cam = (lerp(540, 860, clamp01((z - 1) / 0.8)), lerp(960, 1200, clamp01((z - 1) / 0.8)), z)
    cv = base("street", cam, bg_street) if z < 1.001 else Cv(fill=(0, 0, 0, 255), cam=cam)
    if z >= 1.001:
        bg_street(cv)
    x = lerp(-500, 470, ease_io(clamp01(lt / (t_direkt + 0.2)))) + max(0, lt - t_direkt - 0.2) * 560
    bump = math.sin(clamp01((lt - 1.4) / 0.4) * math.pi) * 24 if 1.4 < lt < 1.8 else 0
    tilt = math.sin(clamp01((lt - 1.4) / 0.5) * math.pi) * -2.5 if 1.4 < lt < 1.9 else 0
    occ = [("fahrer", 60, -238, 0.46, 1, dict(gaze=(0.8, 0)))]
    draw_car(cv, x, GROUND, 0.66, T, occ, spin=lt * 8, bounce=bump, tilt=tilt)
    # darkness swallows the car inside the portal
    for k in range(30):
        xx = 760 + k * 9
        cv.rect(xx, 1000, xx + 9, GROUND + 40, (8, 8, 12, int(clamp01(k / 14) * 255)), None)
    cv.text(0, 0, "", 10)
    badge_box(cv, 540, 470, "19.12.2026", 84, lt - 0.1)
    outline_text(cv, 540, 600, "Stuttgart · Olgaeck · kurz vor 2 Uhr", 40, p=lt - 0.3, stroke=5)
    return cv.finish()


# ------------------------------------------------------------------ S3: past the stops, tyres burst
def stop_sign(cv, x, y, name, blur=False):
    cv.rect(x - 290, y - 60, x + 290, y + 60, (250, 250, 246), INK, 5, r=14)
    cv.rect(x - 272, y - 44, x - 188, y + 44, (255, 206, 0), INK, 4, r=10)
    cv.text(x - 230, y, "U", 56, (30, 26, 24))
    if blur:
        for k in range(3):
            cv.rect(x - 160, y - 14 + k * 0, x + 250 - k * 60, y + 14, (180, 180, 186), None, r=12)
    else:
        cv.text(x - 160, y, name, 50, (30, 26, 24), anchor="lm")


def shot_stops(lt, dur, T, t_bis=3.0, t_platt=4.6, t_pol=5.3):
    slow = clamp01((lt - t_platt) / 0.8)
    off = lt * 2400 if lt < t_platt else t_platt * 2400 + (lt - t_platt) * 2400 * (1 - ease_out(slow) * 0.7)
    cv = Cv(fill=(0, 0, 0, 255), cam=STAGE)
    bg_tunnel(cv, off)
    n = 4
    for k in range(n):
        ts = 0.3 + k * (t_platt - 0.9) / (n - 1)
        if k < n - 1:
            x = W + 400 - (lt - ts) * 2400
        else:
            x = lerp(W + 400, 600, ease_out(clamp01((lt - ts) / 0.6)))
        if -400 < x < W + 400:
            stop_sign(cv, x, 850, "Hauptbahnhof", blur=k < n - 1)
    if lt < t_platt:  # speed lines
        rnd = random.Random(int(T * 30))
        for _ in range(14):
            yy = rnd.uniform(330, 1350)
            xx = rnd.uniform(-200, W)
            cv.line([(xx, yy), (xx + rnd.uniform(200, 500), yy)], (255, 240, 210, rnd.randint(40, 110)), 3)
    flat = 1.0 if lt > t_platt else 0.0
    shake = math.sin(lt * 50) * 5 if flat else math.sin(lt * 31) * 2
    occ = [("fahrer", 60, -238, 0.46, 1, dict(gaze=(0.9, 0), worry=1.0 if flat else 0.0,
                                               mouth=0.8 if t_platt < lt < t_platt + 0.4 else None))]
    draw_car(cv, 440 + shake, GROUND, 0.86, T, occ, spin=off / 70, flat=flat, bounce=abs(shake) * 0.4,
             tilt=-1.2 if flat else 0)
    burst(cv, 790, 1230, "PENG!", (lt - t_platt) / 0.55)
    if lt > t_pol:
        on = (lt * 3) % 1 < 0.5
        cv.paste(glow(800, (60, 120, 255), 1.6, 0.6), 0 if on else W, 900)
        p = lt - t_pol
        badge_box(cv, 540, 1060, "VERDACHT: ALKOHOL", 64, p)
        info_pill(cv, 540, 1180, "Keine Verletzten · keine Bahn unterwegs", p - 0.8, 32)
    return cv.finish()


# ------------------------------------------------------------------ S4: freeze + "frei erfunden"
_FREEZE = {}


def shot_freeze(lt, dur, T, src=None):
    if "f" not in _FREEZE:
        _FREEZE["f"] = src() if src else Image.new("RGBA", (W, H), (20, 20, 20, 255))
    im = sepia(_FREEZE["f"], clamp01(lt / 0.15))
    cv = Cv()
    rnd = random.Random(int(T * 30))
    for _ in range(5):
        xx = rnd.uniform(0, W)
        cv.line([(xx, 0), (xx + rnd.uniform(-20, 20), H)], (255, 255, 255, rnd.randint(40, 110)), 2)
    stamp(cv, 480, 820, ["AB HIER", "FREI ERFUNDEN"], lt - 0.12, rot=-7, size=86)
    o = cv.finish()
    im.alpha_composite(o)
    return im


# ------------------------------------------------------------------ platform stage (part 2)
WAITERS = [("p1", 110, 0.5, 2), ("p3", 255, 0.48, 3), ("p2", 830, 0.5, 4), ("p4", 975, 0.5, 5)]
NECK_Y = 1082 - 6.05 * 50  # feet on the floor for scale 0.5


def platform_people(cv, T, skip=(), tree=True, looks=None):
    for who, x, s, seed in WAITERS:
        if who in skip:
            continue
        kw = dict(legs=True)
        if looks is not None:
            kw["gaze"] = looks
        draw_person(cv, who, x, 1082 - 6.05 * 100 * s, s, T, seed=seed, **kw)
    if tree:
        tx, ty = 1040, 1082
        cv.rect(tx - 14, ty - 60, tx + 14, ty, (110, 70, 40), INK, 4)
        for k in range(4):
            yy = ty - 60 - k * 70
            cv.poly([(tx, yy - 110), (tx - 95 + k * 14, yy), (tx + 95 - k * 14, yy)], (34, 130, 60), INK, 4)
        cv.poly([(tx, ty - 410), (tx + 12, ty - 380), (tx - 12, ty - 380)], YEL, INK, 3)


def oma_kw(T, lt, **kw):
    d = dict(seed=0)
    d.update(kw)
    return d


def shot_platform_wait(lt, dur, T):
    cam = (540, 1000, 1.2 - 0.08 * ease_io(lt / max(dur, 0.1)))
    cv = Cv(fill=(0, 0, 0, 255), cam=cam)
    bg_platform(cv)
    platform_people(cv, T)
    look = (lt % 2.0) < 0.9
    draw_person(cv, "oma", 560, 1082 - 6.05 * 52, 0.52, T, seed=0, legs=True,
                arms=(30, -100, 8, 4) if look else (8, 4, 8, 4), hands=("relax", "relax"),
                look_down=0.9 if look else 0.0, gaze=(-0.6, 0.6) if look else None, smile=-0.3)
    a = clamp01((lt - (dur - 0.9)) / 0.9)
    if a > 0:
        cv.paste(glow(500, (255, 220, 150), 1.6, 0.8), -80 + a * 260, 1250, alpha=a)
    return cv.finish()


CAR_X = 520


def occ_front(who="fahrer", **kw):
    d = dict(gaze=(0.3, 0.1))
    d.update(kw)
    return (who, 70, -232, 0.46, 1, d)


def stage(cam, T, lt, car_x=CAR_X, occ=(), door=0.0, oma=None, skip=("p2",), car_kw=None, people_kw=None):
    cv = Cv(fill=(0, 0, 0, 255), cam=cam)
    bg_platform(cv)
    platform_people(cv, T, skip=skip, **(people_kw or {}))
    if oma:
        draw_person(cv, "oma", oma[0], oma[1], 0.52, T, seed=0, legs=True, **oma[2])
    draw_car(cv, car_x, GROUND, 0.92, T, occ, door=door, **(car_kw or {}))
    return cv


def shot_car_arrive(lt, dur, T, t_door=0.35):
    stop = ease_out(clamp01(lt / 0.55))
    x = lerp(-600, CAR_X, stop)
    occ = [occ_front(worry=0.6, gaze=(0.9, -0.2))]
    oma_x = lerp(560, 770, ease_io(clamp01(lt / 0.5)))
    om = (oma_x, 1082 - 6.05 * 52, dict(arms=(10, 4, 70, 20) if lt > t_door else (8, 4, 8, 4),
                                        hands=("relax", "open"), gaze=(0.2, 0.8), smile=-0.2))
    cv = stage(STAGE, T, lt, car_x=x, occ=occ, door=ease_back(clamp01((lt - t_door) / 0.3)), oma=om,
               car_kw=dict(spin=stop * 12, tilt=math.sin(clamp01((lt - 0.5) / 0.4) * math.pi) * 1.4))
    return cv.finish()


def _close_fahrer(lt, dur, T, **kw):
    z = 4.5 + 0.2 * lt
    fx, fy = CAR_X + 70 * 0.92, GROUND - 232 * 0.92 + 10
    occ = [occ_front(worry=1.0, red=0.55 + 0.2 * clamp01(lt), sweat=1.0, gaze=(0.6, -0.3), smile=-0.4)]
    oma = (770, 1082 - 6.05 * 52, dict(arms=(10, 4, 70, 20), hands=("relax", "open"), smile=-0.2))
    cv = stage((fx, fy, z), T, lt, occ=occ, door=1.0, oma=oma)
    return cv.finish()


def _close_oma(lt, dur, T, **kw):
    z = 3.0 + 0.15 * lt
    ox, oy = 770, 1082 - 6.05 * 52
    oma = (ox, oy, dict(arms=(10, 4, 95, 60), hands=("relax", "thumb"), angry=0.7, gaze=(-0.4, 0.3), smile=-0.3,
                        tilt=-4))
    _PLATFORM_BOARD[0] = False
    cv = stage((ox - 20, oy + 40, z), T, lt, occ=[occ_front(worry=0.8)], door=1.0, oma=oma)
    _PLATFORM_BOARD[0] = True
    return cv.finish()


def shot_slide_over(lt, dur, T):
    p = ease_io(clamp01(lt / 0.6))
    occ = [("fahrer", lerp(70, -270, p), -232, 0.46, 1, dict(worry=0.8, gaze=(-0.5, 0))),
           ("oma", lerp(260, 70, p), lerp(-160, -232, p), 0.46, 0, dict(smile=0.4, gaze=(0.9, 0)))]
    cv = stage(STAGE, T, lt, occ=occ, door=1 - ease_io(clamp01((lt - 0.45) / 0.3)))
    return cv.finish()


CROWD = [("p1", -360, -226, 0.4, 2), ("p3", -230, -222, 0.4, 3), ("p4", -300, -205, 0.38, 5),
         ("p2", -200, -200, 0.38, 4), ("p1", 160, -214, 0.38, 6), ("p3", -390, -200, 0.36, 7),
         ("p4", 210, -196, 0.36, 8), ("p2", -120, -196, 0.36, 9)]


def shot_squeeze(lt, dur, T, t_slam=1.4, hop_dt=0.16):
    n = min(len(CROWD), int(lt / hop_dt))
    hop = (lt % hop_dt) / hop_dt
    sag = clamp01(n / len(CROWD)) * 0.9
    slam = lt > t_slam
    bounce = 0.0
    if n < len(CROWD):
        bounce = math.sin(hop * math.pi) * 8
    elif slam:
        bounce = math.sin((lt - t_slam) * 30) * 16 * math.exp(-(lt - t_slam) * 4)
    occ = [("fahrer", -270, -232, 0.46, 1, dict(worry=0.9)), ("oma", 70, -232, 0.46, 0, dict(smile=0.5))]
    occ += [(w, x, y, s, sd, dict(squash=0.85, tilt=(sd % 3 - 1) * 8)) for w, x, y, s, sd in CROWD[:n]]
    gone = {CROWD[i][0] for i in range(min(n, 4))}
    cv = Cv(fill=(0, 0, 0, 255), cam=STAGE)
    bg_platform(cv)
    platform_people(cv, T, skip=tuple(gone) + ("p2",), tree=n < 3)
    draw_car(cv, CAR_X, GROUND, 0.92, T, occ, sag=sag, bounce=bounce, tree=clamp01((lt - hop_dt * 3) / 0.3),
             tail=0.0 if slam else clamp01(lt / 0.3))
    if n < len(CROWD):  # someone hopping in right now
        who = CROWD[n][0]
        hx = lerp(860 if n % 2 else 200, CAR_X - 100, hop)
        hy = lerp(800, 1050, hop) - math.sin(hop * math.pi) * 220
        draw_person(cv, who, hx, hy, 0.42, T, seed=n, arms=(150, 160, 150, 160), hands=("open", "open"),
                    legs=True, mouth=0.6)
    cnt = min(10, 2 + n)
    info_pill(cv, CAR_X, 1290, f"Fahrgäste: {cnt}  ·  Sitzplätze: 5", 1.0, 30,
              bg=(250, 214, 70) if cnt > 5 else (252, 250, 244))
    if slam:
        stamp(cv, 540, 860, ["KOFFERRAUM ZU!"], lt - t_slam, rot=6, size=64, col=RED)
    # loudspeaker
    cv.poly([(80, 560), (120, 560), (170, 520), (170, 640), (120, 600), (80, 600)], (60, 60, 66), INK, 4)
    for k in range(3):
        cv.line(ell_pts(170, 580, 30 + k * 22, 40 + k * 26, n=10, a0=-50, a1=50), (255, 255, 255, 200), 4)
    return cv.finish()


# ------------------------------------------------------------------ S7: interior, ticket inspector
def panic_meter(cv, x, y, level):
    cv.text(x, y - 290, "PANIK-", 30, (255, 255, 255), stroke=4)
    cv.text(x, y - 252, "O-METER", 30, (255, 255, 255), stroke=4)
    cv.rect(x - 28, y - 230, x + 28, y + 40, (250, 250, 250), INK, 6, r=28)
    hgt = 250 * level
    col = mixc((250, 200, 40), (230, 40, 30), level)
    cv.rect(x - 15, y + 20 - hgt, x + 15, y + 30, col, None, r=14)
    cv.ellipse(x, y + 70, 48, 48, col, INK, 6)
    for k in range(6):
        cv.line([(x + 28, y - 200 + k * 40), (x + 44, y - 200 + k * 40)], INK, 4)


def shot_interior(lt, dur, T, t_kon1=0.2, t_fah2=1.4, t_kon2=2.6, t_quiet=3.8):
    quiet = lt > t_quiet
    q = lt - t_quiet
    z = 1.0 + (0.9 * ease_io(clamp01(q / 1.4)) if quiet else 0)
    cam = (lerp(540, 330, clamp01((z - 1) / 0.9)), lerp(960, 1050, clamp01((z - 1) / 0.9)), z)
    cv = Cv(fill=(0, 0, 0, 255), cam=cam)
    bg_interior(cv, T)
    # back row, crammed + tree branches
    rows = [("p1", 220, 0.55, 2), ("p3", 400, 0.55, 3), ("p2", 690, 0.55, 4), ("p4", 860, 0.55, 5)]
    look_drv = quiet or (t_kon2 < lt)
    for i, (who, x, s, sd) in enumerate(rows):
        draw_person(cv, who, x, 880, s, T, seed=sd, gaze=(-0.8, 0.3) if look_drv else None, squash=0.9)
    for k in range(6):
        bx = 150 + k * 150
        cv.poly([(bx, 560), (bx + 80, 420 + (k % 2) * 40), (bx + 170, 560)], (34, 124, 56), INK, 4)
    for k in range(8):
        cv.ellipse(190 + k * 100, 530 - (k % 3) * 30, 11, 11, [(230, 50, 50), YEL, (80, 150, 240)][k % 3], INK, 2.5)
    # inspector rises between the front seats
    rise = ease_back(clamp01((lt + 0.1) / 0.45))
    kon_arm = (40, -120, 10, 4) if lt > t_kon1 else (8, 4, 8, 4)
    draw_person(cv, "kontr", 540, lerp(1600, 930, rise), 0.82, T, seed=9, arms=kon_arm,
                hands=("open", "relax"), hold=(-1, "scanner"), gaze=(-0.9, 0.4), raise_=0.6 if lt > t_kon2 else 0)
    mirror_freshener(cv, T)
    # front row: driver (left, now passenger seat) and Oma at the wheel
    for sx in (270, 810):
        cv.rect(sx - 210, 1120, sx + 210, 1700, (50, 46, 50), INK, 6, r=120)
    panic = clamp01((lt - t_kon2) / 2.2) if lt > t_kon2 else 0
    draw_person(cv, "fahrer", 270, 1240, 1.0, T, seed=1, worry=1.0 if lt > t_fah2 - 0.2 else 0.4,
                red=0.2 + 0.7 * panic, sweat=1.0 if lt > t_kon2 else 0.0, gaze=(0.8, -0.3) if not quiet else (0.2, 0.6),
                smile=-0.5, look_down=0.5 if quiet else 0.0)
    draw_person(cv, "oma", 810, 1240, 1.0, T, seed=0, arms=(-10, -60, -10, -60), hands=("fist", "fist"),
                gaze=(-0.9, 0.0) if quiet else (-0.4, -0.4), tilt=6 if quiet else 0, smile=0.1 if not quiet else -0.2)
    steering_wheel(cv, 810, 1560, T)
    dashboard(cv)
    if lt > t_kon2:
        panic_meter(cv, 90, 1000, panic)
    return cv.finish()


# ------------------------------------------------------------------ S8: blue light, cop takes the licence
def shot_cop(lt, dur, T):
    cv = Cv(fill=(0, 0, 0, 255), cam=STAGE)
    bg_tunnel(cv, 300)
    on = (lt * 4) % 1 < 0.5
    cv.paste(glow(700, (60, 120, 255), 1.6, 0.7), 1000 if on else 120, 760)
    occ = [("fahrer", -270, -232, 0.46, 1, dict(worry=1.0, red=0.6)), ("oma", 70, -232, 0.46, 0, dict(smile=0.2))]
    occ += [(w, x, y, s, sd, dict(squash=0.85)) for w, x, y, s, sd in CROWD]
    draw_car(cv, 430, GROUND, 0.9, T, occ, sag=0.9, flat=1.0, tree=1.0, beam_a=0.6)
    p = ease_io(clamp01((lt - 0.2) / 0.5))
    cop_arm = (70, 70, 8, 4) if lt < 0.75 else (40, -10, 8, 4)
    draw_person(cv, "cop", 905, GROUND - 6.05 * 55, 0.55, T, seed=4, legs=True, arms=cop_arm,
                hands=("open", "relax"), hold=(-1, "card") if lt > 0.7 else None, gaze=(-0.9, 0.2), smile=0.0)
    if 0 < p < 1:
        x = lerp(500, 800, p)
        y = lerp(1180, 1000, p) - math.sin(p * math.pi) * 160
        cv.rect(x - 32, y - 20, x + 32, y + 20, (246, 160, 190), INK, 3, r=5)
    return cv.finish()


def _close_oma_watch(lt, dur, T, **kw):
    z = 1.85 + 0.08 * lt
    car_x = 430
    ox, oy = car_x + 70 * 0.9, GROUND - 232 * 0.9 + 20
    cv = Cv(fill=(0, 0, 0, 255), cam=(ox, oy, z))
    bg_tunnel(cv, 300)
    on = (lt * 4) % 1 < 0.5
    cv.paste(glow(700, (60, 120, 255), 1.6, 0.7), car_x + 500 if on else car_x - 400, 760)
    look = lt > 0.25
    occ = [("fahrer", -270, -232, 0.46, 1, dict(worry=1.0)),
           ("oma", 70, -232, 0.46, 0, dict(arms=(30, -110, 8, 4) if look else (8, 4, 8, 4),
                                           look_down=0.9 if look and lt < 1.6 else 0.0,
                                           gaze=(-0.5, 0.7) if look and lt < 1.6 else (0.9, 0.0), smile=0.1))]
    occ += [(w, x, y, s, sd, dict(squash=0.85)) for w, x, y, s, sd in CROWD]
    draw_car(cv, car_x, GROUND, 0.9, T, occ, sag=0.9, flat=1.0, tree=1.0, beam_a=0.0)
    im = cv.finish()
    # watch inset (like the reference close-up inserts)
    p = ease_back(clamp01((lt - 0.3) / 0.3))
    if p > 0:
        c2 = Cv()
        r = 150 * p
        cx, cy = 820, 1120
        c2.ellipse(cx, cy, r + 18, r + 18, (210, 170, 70), INK, 6)
        c2.ellipse(cx, cy, r, r, (252, 248, 236), INK, 4)
        for k in range(12):
            a = math.radians(k * 30)
            c2.line([(cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78),
                     (cx + math.cos(a) * r * 0.9, cy + math.sin(a) * r * 0.9)], INK, 5)
        ah, am = math.radians(-90 + 2 * 30 - 1), math.radians(-90 + 58 * 6)
        c2.line([(cx, cy), (cx + math.cos(ah) * r * 0.5, cy + math.sin(ah) * r * 0.5)], INK, 10)
        c2.line([(cx, cy), (cx + math.cos(am) * r * 0.75, cy + math.sin(am) * r * 0.75)], INK, 6)
        c2.ellipse(cx, cy, 10, 10, RED, INK, 3)
        im.alpha_composite(c2.finish())
    return im


def _watch(*a, **k):  # kept for render.py compatibility
    return None


def shot_close(who, extra=None, **kw):
    if who == "fahrer":
        return _close_fahrer
    if extra is not None:
        return _close_oma_watch
    return _close_oma


# ------------------------------------------------------------------ S9: tow truck
def shot_tow(lt, dur, T):
    cv = Cv(fill=(0, 0, 0, 255), cam=STAGE)
    bg_tunnel(cv, 0)
    on = (lt * 2.5) % 1 < 0.5
    cv.paste(glow(360, (255, 150, 40), 1.8, 0.8 if on else 0.3), 880, 820)
    # tow truck (facing left)
    cv.rect(620, 1130, 1120, 1330, (240, 184, 30), INK, 6, r=24)
    cv.rect(820, 900, 1100, 1140, (232, 172, 24), INK, 6, r=34)
    cv.rect(850, 930, 1060, 1040, (60, 90, 130), INK, 5, r=18)
    cv.rect(890, 860, 990, 900, (255, 150, 40) if on else (150, 90, 30), INK, 4, r=8)
    for wx in (730, 1010):
        cv.ellipse(wx, GROUND - 66, 66, 66, (38, 36, 40), INK, 5)
        cv.ellipse(wx, GROUND - 66, 36, 36, (196, 200, 210), INK, 3.5)
    lift = ease_io(clamp01((lt - 0.3) / 1.6))
    bx, by = 600, 1180 - 230 * lift
    cv.line([(760, 1150), (bx - 40, by - 140)], (70, 70, 78), 26)
    cv.line([(760, 1150), (bx - 40, by - 140)], INK, 4)
    cv.line([(bx - 40, by - 140), (bx - 40, by - 20)], INK, 5)
    cv.line(ell_pts(bx - 40, by, 22, 22, n=12, a0=-30, a1=200), (130, 130, 140), 9)
    draw_car(cv, 230, GROUND - 210 * lift, 0.8, T, (), flat=1.0, tilt=-13 * lift, beam_a=0.0, glass=True)
    p = clamp01((lt - 0.15) / 0.3)
    if p > 0:
        sw = math.sin(lt * 4) * 3 * math.exp(-lt)
        sub = Cv()
        stop_sign(sub, 540, 960, "Endstation")
        im = sub.im.crop((int(240 * SS), int(890 * SS), int(840 * SS), int(1030 * SS)))
        cv.paste(im, 540, 700, lerp(0.5, 1.25, ease_back(p)), p, rot=sw)
    info_pill(cv, 540, 860, "Echt: Führerschein weg · Bergung bis ca. 8:15 Uhr", lt - 1.2, 30)
    return cv.finish()


# ------------------------------------------------------------------ S10: black + navi
def shot_black_navi(lt, dur, T):
    cv = Cv(fill=(0, 0, 0, 255))
    p = clamp01((lt - 0.15) / 0.3)
    navi_panel(cv, 540, 900, "Ich hab doch gesagt: Bitte wenden.", clamp01((lt - 0.2) / 1.6),
               0.6 + 0.4 * math.sin(lt * 8) if lt > 1.8 else 0.0, wdt=900, p=p)
    return cv.finish()


# ------------------------------------------------------------------ overlays used by render.py
PART1 = {"shot_tunnel_rush", "street", "stops", "loop"}
NO_BANNER = {"freeze", "black_navi"}


def overlay(frame, T, shot_name):
    if shot_name in NO_BANNER:
        return
    if shot_name in PART1:
        im = banner_img("ECHTER FALL", "Endstation Führerschein", (250, 250, 246), RED)
    else:
        im = banner_img("FREI ERFUNDEN", "Du wartest auf die letzte Bahn")
    frame.alpha_composite(im)


# captions: dark translucent box, words appear as spoken, colour per speaker, key words bigger
CAP_COL = {"erz": (255, 222, 80), "oma": (206, 168, 255), "fahrer": (150, 232, 150), "kontr": (255, 150, 120),
           "pol": (130, 196, 255), "durch": (255, 255, 255), "navi": (120, 240, 220)}
EMPH = {"alkohol.", "hauptbahnhof?", "rüber!", "kofferraum", "fahrschein?", "führerschein?", "pünktlich.",
        "endstation.", "führerschein", "bahntunnel."}
CAP_SIZE = 58
BOX = (60, 1250, 920, 1420)
PAGES = []


def init_caps(TL, total, skip=("navi1", "navi2")):
    PAGES.clear()
    maxw = BOX[2] - BOX[0] - 60
    for l in TL["lines"]:
        if l["id"] in skip:
            continue
        words = [dict(text=w["text"], a=l["start"] + w["start"]) for w in l["words"]]
        page, rows, row_w = [], 1, 0
        for wd in words:
            sz = CAP_SIZE * (1.18 if wd["text"].lower() in EMPH else 1.0)
            ww = text_w(wd["text"] + " ", sz)
            if row_w + ww > maxw:
                if rows == 2:
                    PAGES.append((l, page))
                    page, rows, row_w = [], 1, 0
                else:
                    rows += 1
                    row_w = 0
            page.append(dict(wd, size=sz, row=rows - 1, x=row_w))
            row_w += ww
        if page:
            PAGES.append((l, page))
    out = []
    for i, (l, pg) in enumerate(PAGES):
        a = pg[0]["a"]
        nxt = PAGES[i + 1][1][0]["a"] if i + 1 < len(PAGES) else total
        out.append((l, pg, a, min(nxt, l["start"] + l["dur"] + 0.5)))
    PAGES[:] = out


def draw_caps(frame, T):
    for l, pg, a, b in PAGES:
        if a <= T < b:
            cv = Cv(blend=False)
            col = CAP_COL.get(l["speaker"], (255, 255, 255))
            p = clamp01((T - a) / 0.12)
            cv.rect(BOX[0], BOX[1], BOX[2], BOX[3], (36, 24, 18, int(178 * p)), None, r=22)
            for wd in pg:
                if T + 0.02 < wd["a"]:
                    continue
                q = clamp01((T - wd["a"]) / 0.1)
                y = BOX[1] + 52 + wd["row"] * 70
                cv.text(BOX[0] + 30 + wd["x"], y, wd["text"], wd["size"] * lerp(0.85, 1, q), col, anchor="lm",
                        stroke=3, stroke_fill=(30, 20, 16))
            frame.alpha_composite(cv.finish())
            return


# ================================================================== v3: underground cut-away, portal, hook, finale
def tunnel_interior(cv, x0, x1, top, off=0.0, bottom=GROUND - 10):
    """inside of a U-Bahn tunnel seen from the side: ring segments, lamps, catenary, cables, exit signs, signals"""
    h = bottom - top
    gradient_rect(cv, x0, top, x1, bottom, (66, 70, 86), (38, 40, 52))
    cb = top + 0.07 * h
    cv.rect(x0, top, x1, cb, (28, 28, 36), None)
    cv.line([(x0, cb), (x1, cb)], INK, 4)
    o = off % 300
    for xx in range(int(x0) - 300, int(x1) + 300, 300):  # ring segments + bolts
        sx = xx - o
        cv.line([(sx, cb), (sx, bottom - 0.08 * h)], (30, 32, 42), 7)
        cv.line([(sx + 7, cb), (sx + 7, bottom - 0.08 * h)], (84, 88, 104), 2)
        for k in range(4):
            cv.dot(sx + 20, top + 0.16 * h + k * 0.19 * h, 4, (96, 100, 116))
    ly = top + 0.14 * h
    for xx in range(int(x0) - 540, int(x1) + 540, 540):  # lamps
        lx = xx - (off % 540)
        cv.paste(glow(int(min(240, 0.35 * h + 70)), (255, 214, 140), 2.0, 0.55), lx, ly + 24)
        cv.rect(lx - 46, ly - 10, lx + 46, ly + 12, (255, 236, 190), INK, 3, r=6)
    cy = top + 0.25 * h  # catenary
    cv.line([(x0, cy - 0.05 * h), (x1, cy - 0.05 * h)], (16, 16, 20), 3)
    cv.line([(x0, cy), (x1, cy)], (16, 16, 20), 4)
    for xx in range(int(x0) - 180, int(x1) + 180, 180):
        dx = xx - (off % 180)
        cv.line([(dx, cy - 0.05 * h), (dx, cy)], (16, 16, 20), 2)
    ty = top + 0.42 * h  # cable tray
    for xx in range(int(x0) - 240, int(x1) + 240, 240):
        dx = xx - (off % 240)
        cv.line([(dx, ty - 16), (dx, ty + 6)], (20, 20, 26), 5)
        for k, col in enumerate(((22, 22, 28), (130, 44, 34), (34, 64, 120))):
            cv.line(smooth_open([(dx, ty + k * 9), (dx + 120, ty + k * 9 + 16), (dx + 240, ty + k * 9)], 6), col, 5)
    sy = top + 0.62 * h
    for xx in range(int(x0) - 1080, int(x1) + 1080, 1080):  # green emergency exit signs
        dx = xx - (off % 1080) + 420
        cv.rect(dx - 72, sy - 34, dx + 72, sy + 34, (28, 168, 88), INK, 4, r=6)
        wc = (255, 255, 255)
        cv.dot(dx - 40, sy - 17, 7, wc)
        cv.line([(dx - 40, sy - 9), (dx - 44, sy + 8)], wc, 5)
        cv.line([(dx - 44, sy + 8), (dx - 32, sy + 22)], wc, 4)
        cv.line([(dx - 44, sy + 8), (dx - 56, sy + 20)], wc, 4)
        cv.line([(dx - 42, sy - 3), (dx - 28, sy + 2)], wc, 4)
        cv.poly([(dx + 4, sy - 10), (dx + 34, sy - 10), (dx + 34, sy - 22), (dx + 58, sy), (dx + 34, sy + 22),
                 (dx + 34, sy + 10), (dx + 4, sy + 10)], wc, None)
    gy = top + 0.5 * h
    for xx in range(int(x0) - 1620, int(x1) + 1620, 1620):  # signals
        dx = xx - (off % 1620) + 950
        cv.rect(dx - 6, gy + 40, dx + 6, bottom, (40, 40, 48), INK, 3)
        cv.rect(dx - 28, gy - 64, dx + 28, gy + 44, (22, 22, 26), INK, 4, r=12)
        cv.paste(glow(70, (255, 60, 50), 2.0, 0.7), dx, gy - 34)
        cv.dot(dx, gy - 34, 14, (255, 70, 56))
        cv.dot(dx, gy + 12, 14, (50, 30, 30))
    cv.rect(x0, bottom - 0.08 * h, x1, bottom, (94, 92, 98), INK, 4)  # escape walkway
    cv.rect(x0, bottom - 0.08 * h, x1, bottom - 0.08 * h + 8, (246, 204, 40), None)


def rails(cv, x0, x1, off=0.0):
    cv.rect(x0, GROUND - 10, x1, GROUND + 34, (40, 34, 34), None)
    cv.rect(x0, GROUND, x1, GROUND + 16, (176, 176, 184), INK, 3)
    for xx in range(int(x0), int(x1) + 70, 70):
        sx = xx - (off % 70)
        cv.rect(sx, GROUND + 16, sx + 40, GROUND + 34, (80, 64, 52), INK, 2)


def bg_tunnel(cv, off=0.0):
    cv.rect(-600, -400, 1700, 480, (20, 20, 26), None)
    tunnel_interior(cv, -600, 1700, 480, off)
    rails(cv, -600, 1700, off)
    track_bed(cv, -600, 1700, off)


_HOUSES = []


def _houses():
    if not _HOUSES:
        rnd = random.Random(4)
        x = 0
        while x < 1800:
            bw, bh = rnd.randint(170, 260), rnd.randint(330, 560)
            col = rnd.choice([(78, 64, 96), (96, 70, 80), (70, 70, 104), (104, 84, 70)])
            _HOUSES.append((x, bw, bh, col, [rnd.random() < 0.45 for _ in range(60)]))
            x += bw + rnd.randint(0, 12)
    return _HOUSES


def city_strip(cv, x0, x1, street_y, off=0.0, moon=(860, None)):
    gradient_rect(cv, x0, -600, x1, street_y, (16, 22, 58), (70, 46, 88))
    rnd = random.Random(7)
    for _ in range(90):
        cv.dot(rnd.uniform(x0, x1), rnd.uniform(-500, street_y - 560), rnd.uniform(1.5, 3.2), (255, 255, 240))
    cv.ellipse(moon[0], moon[1] if moon[1] is not None else street_y - 760, 56, 56, (250, 240, 200), INK, 4)
    P = 1800
    for k in range(-2, 3):
        base = k * P - (off % P)
        for hx, bw, bh, col, lits in _houses():
            x = base + hx
            if x > x1 or x + bw < x0:
                continue
            top = street_y - bh
            cv.poly([(x, street_y), (x, top), (x + bw / 2, top - 100), (x + bw, top), (x + bw, street_y)], col, INK, 4)
            i = 0
            for wy in range(int(top + 46), int(street_y - 60), 92):
                for wx in range(int(x + 28), int(x + bw - 50), 66):
                    cv.rect(wx, wy, wx + 34, wy + 46, (255, 206, 120) if lits[i % 60] else (40, 38, 58), INK, 3)
                    i += 1
    for xx in range(-600, 2400, 600):  # street lamps
        lx = xx - (off % 600)
        cv.rect(lx - 6, street_y - 330, lx + 6, street_y, (40, 40, 48), INK, 3)
        cv.line([(lx, street_y - 324), (lx + 46, street_y - 330)], (40, 40, 48), 8)
        cv.paste(glow(190, (255, 214, 140), 2.0, 0.6), lx + 52, street_y - 310)
        cv.ellipse(lx + 52, street_y - 318, 20, 11, (255, 240, 200), INK, 3)


def earth(cv, x0, x1, y0, y1, off=0.0, seed=3):
    gradient_rect(cv, x0, y0, x1, y1, (108, 78, 54), (66, 46, 36), steps=12)
    rnd = random.Random(seed)
    span = x1 - x0
    for _ in range(int(span * (y1 - y0) / 7000)):
        sx = x0 + (rnd.uniform(0, span) - off) % span
        sy = rnd.uniform(y0 + 10, y1 - 10)
        r = rnd.uniform(4, 11)
        c = rnd.randint(124, 156)
        cv.ellipse(sx, sy, r * 1.4, r, (c, c - 34, c - 60), None)


def street_surface(cv, x0, x1, y):
    cv.rect(x0, y, x1, y + 30, (92, 90, 96), INK, 3)
    cv.rect(x0, y + 30, x1, y + 40, (60, 58, 64), None)


def tube(cv, x0, x1, top, off=0.0):
    """cut-away tunnel tube with concrete shell; below it earth again"""
    cv.rect(x0, top - 26, x1, top, (138, 136, 144), INK, 4)
    tunnel_interior(cv, x0, x1, top, off)
    rails(cv, x0, x1, off)
    cv.rect(x0, GROUND + 34, x1, GROUND + 62, (138, 136, 144), INK, 4)
    earth(cv, x0, x1, GROUND + 62, 2600, off, seed=9)


def sparks(cv, rnd, wx, y=GROUND - 4, n=9, scale=1.0):
    for _ in range(n):
        ang = math.radians(rnd.uniform(160, 205))
        ln = rnd.uniform(40, 150) * scale
        cv.line([(wx, y), (wx + math.cos(ang) * ln, y + math.sin(ang) * ln * 0.5 - rnd.uniform(0, 40) * scale)],
                rnd.choice([(255, 214, 90), (255, 160, 50), (255, 250, 200)]), rnd.uniform(3, 6))
    cv.paste(glow(int(140 * scale), (255, 180, 70), 2.0, 0.6), wx, y - 6)


# ------------------------------------------------------------------ S1 (v3): hook = face close-up -> reveal "under the city"
HOOK_CAR_S = 0.74


def shot_tunnel_rush(lt, dur, T, title=True, navi=True):
    off = lt * 2800 + 300
    k = ease_io(clamp01((lt - 0.3) / 0.6))
    car_x = 470
    fx, fy = car_x + 70 * HOOK_CAR_S, GROUND - 232 * HOOK_CAR_S - 10
    z = lerp(3.2, 1.5, k)
    cam = (lerp(fx, 540, k), lerp(fy, 965, k), z)
    cv = Cv(fill=(0, 0, 0, 255), cam=cam)
    city_strip(cv, -700, 1800, 820, off * 0.1)
    street_surface(cv, -700, 1800, 820)
    earth(cv, -700, 1800, 860, 1060, off * 0.5)
    for xx in range(-700, 1800, 900):  # pipes in the ground
        cv.rect(-700, 905, 1800, 930, (64, 112, 168), INK, 3)
    tube(cv, -700, 1800, 1060, off)
    rnd = random.Random(int(lt * 30))
    for _ in range(10):
        y = rnd.uniform(1080, GROUND - 30)
        x = rnd.uniform(-300, 1400)
        cv.line([(x, y), (x + rnd.uniform(160, 420), y)], (255, 255, 255, rnd.randint(40, 110)), rnd.uniform(3, 7))
    bump = abs(math.sin(lt * 23)) * 6
    occ = [occ_front(worry=1.0, sweat=1.0, red=0.6, gaze=(1.0, -0.1), smile=-0.5, raise_=1.0)]
    draw_car(cv, car_x, GROUND, HOOK_CAR_S, T, occ, spin=lt * 36, bounce=bump, tilt=math.sin(lt * 17) * 1.2)
    for wx in (car_x - 300 * HOOK_CAR_S, car_x + 250 * HOOK_CAR_S):
        sparks(cv, rnd, wx + rnd.uniform(-15, 15))
    im = cv.finish()
    c2 = Cv()
    if title:
        p1 = clamp01(lt / 0.12)
        y1 = lerp(520, 700, k)
        badge_box(c2, 540, y1, "MIT DEM AUTO", 100, p1)
        badge_box(c2, 540, y1 + 150, "IN DEN U-BAHN-TUNNEL", 74, (lt - 0.45) / 0.6)
    if navi:
        navi_panel(c2, 490, 1490, "Bitte wenden.", clamp01((lt - 0.3) / 0.45), 0.5 + 0.5 * math.sin(lt * 9),
                   wdt=600, p=clamp01((lt - 0.2) / 0.2))
    im.alpha_composite(c2.finish())
    sh = math.sin(lt * 50) * 5
    return im.transform(im.size, Image.AFFINE, (1, 0, sh, 0, 1, sh * 0.5), resample=Image.BILINEAR)


# ------------------------------------------------------------------ S2 (v3): the complete U-Bahn entrance (ramp + portal)
P_STREET = 1060
RA, RB, PX = 40, 600, 640
P_TOP = GROUND - 240  # tube ceiling behind the portal
STREET_CAR_S = 0.66


def _ramp_y(x):
    if x <= RA:
        return P_STREET
    if x >= RB:
        return GROUND
    return lerp(P_STREET, GROUND, ease_io((x - RA) / (RB - RA)) * 0.25 + (x - RA) / (RB - RA) * 0.75)


def car_on_ramp(x, s):
    half = 235 * s
    yr, yf = _ramp_y(x - half), _ramp_y(x + half)
    return (yr + yf) / 2, math.degrees(math.atan2(yf - yr, 2 * half))


def bg_portal(cv, off_in=0.0):
    city_strip(cv, -1000, 4400, P_STREET, 0, moon=(980, 300))
    earth(cv, -1000, 4400, P_STREET, 2600, 0, seed=5)
    cv.rect(-1000, GROUND + 160, 4400, GROUND + 190, (64, 112, 168), INK, 3)
    cv.rect(-1000, GROUND + 260, 4400, GROUND + 276, (40, 40, 44), INK, 2)
    cv.rect(-1000, GROUND + 290, 4400, GROUND + 306, (190, 90, 40), INK, 2)
    # far retaining wall of the ramp trough
    cv.poly([(RA, P_STREET), (PX, P_STREET), (PX, GROUND + 34), (RB, GROUND + 34)], (120, 116, 124), INK, 4)
    for k in range(1, 6):
        xx = RA + k * (PX - RA) / 6
        cv.line([(xx, P_STREET + 4), (xx, _ramp_y(xx) - 4)], (100, 96, 104), 3)
    # tube behind the portal
    cv.rect(PX, P_TOP - 26, 4400, P_TOP, (138, 136, 144), INK, 4)
    tunnel_interior(cv, PX, 4400, P_TOP, off_in)
    rails(cv, PX - 40, 4400, off_in)
    cv.rect(PX - 40, GROUND + 34, 4400, GROUND + 62, (138, 136, 144), INK, 4)
    # ramp surface with rails
    pts = [(x, _ramp_y(x)) for x in range(RA, RB + 1, 20)]
    cv.poly(pts + [(RB, GROUND + 34), (RA, P_STREET + 34)], (40, 34, 34), None)
    for x in range(RA + 10, RB, 46):
        y = _ramp_y(x)
        cv.rect(x, y + 14, x + 26, y + 30, (80, 64, 52), INK, 2)
    cv.line(pts, (176, 176, 184), 14)
    cv.line([(x, y - 7) for x, y in pts], INK, 3)
    # streets left of the ramp and on top of the tunnel
    street_surface(cv, -1000, RA, P_STREET)
    street_surface(cv, PX - 10, 4400, P_STREET)
    # portal head wall with railing + U sign
    cv.rect(PX - 14, P_STREET - 90, PX + 54, P_TOP, (156, 152, 162), INK, 5)
    cv.rect(PX - 24, P_STREET - 104, PX + 64, P_STREET - 86, (176, 172, 182), INK, 4)
    for k in range(8):
        xx = PX + 70 + k * 40
        cv.line([(xx, P_STREET), (xx, P_STREET - 70)], (60, 60, 68), 5)
    cv.line([(PX + 60, P_STREET - 70), (PX + 380, P_STREET - 70)], (60, 60, 68), 6)
    cv.rect(PX + 150, P_STREET - 330, PX + 164, P_STREET, (50, 50, 58), INK, 3)
    cv.rect(PX + 100, P_STREET - 430, PX + 214, P_STREET - 316, (255, 206, 0), INK, 5, r=14)
    cv.text(PX + 157, P_STREET - 373, "U", 84, (30, 26, 24))
    # hazard stripes on the portal edge
    for k in range(5):
        y0 = P_TOP + 6 + k * 46
        cv.poly([(PX - 14, y0), (PX + 4, y0), (PX + 4, y0 + 22), (PX - 14, y0 + 22)], (246, 204, 40), None)


def shot_street(lt, dur, T, t_direkt=4.0, t_turn=None):
    t_turn = t_direkt - 0.5 if t_turn is None else t_turn
    s = STREET_CAR_S
    if lt < t_turn:
        x = lerp(-120, RA - 60, ease_out(clamp01(lt / t_turn)) * 0.5 + clamp01(lt / t_turn) * 0.5)
    elif lt < t_turn + 0.8:
        x = lerp(RA - 60, RB + 160, ease_in(clamp01((lt - t_turn) / 0.8)))
    else:
        x = RB + 160 + (lt - t_turn - 0.8) * 900
    y, tilt = car_on_ramp(x, s)
    e = ease_io(clamp01((lt - t_turn + 0.4) / 1.3))
    zw = lerp(1.02, 1.08, clamp01(lt / max(0.5, t_turn)))
    cam = (lerp(520, x + 40, e), lerp(1180, y - 140, e), lerp(zw, 1.6, e))
    cv = Cv(fill=(0, 0, 0, 255), cam=cam)
    bg_portal(cv, max(0, x - RB) * 0.0)
    rnd = random.Random(int(lt * 30))
    bump = 0
    if t_turn - 0.05 < lt < t_turn + 0.25:
        bump = math.sin(clamp01((lt - t_turn + 0.05) / 0.3) * math.pi) * 18
    occ = [("fahrer", 60, -238, 0.46, 1, dict(gaze=(0.9, 0.3 if lt > t_turn else 0), worry=1.0 if lt > t_turn else 0,
                                              smile=0.3 if lt < t_turn else -0.3))]
    draw_car(cv, x, y, s, T, occ, spin=lt * 10, bounce=bump, tilt=tilt)
    if lt > t_turn + 0.75:
        sparks(cv, rnd, x - 300 * s, y - 2, 7, 0.8)
        sparks(cv, rnd, x + 250 * s, y - 2, 7, 0.8)
    # label pointing at the entrance during the wide shot
    pl = clamp01((lt - 0.6) / 0.25) * (1 - e)
    if pl > 0.02:
        info_pill(cv, PX + 150, P_STREET + 80, "← U-Bahn-Einfahrt", pl, 34)
    im = cv.finish()
    c2 = Cv()
    pd = 1 - e
    if pd > 0.02:
        badge_box(c2, 300, 470, "19.12.2026", 84, (lt - 0.05) * pd)
        outline_text(c2, 540, 600, "Stuttgart · Olgaeck · kurz vor 2 Uhr", 40, p=(lt - 0.25) * pd, stroke=5)
    im.alpha_composite(c2.finish())
    return im


# ------------------------------------------------------------------ S5b (v3): driver close-up from Oma's POV through the open door
def _close_fahrer(lt, dur, T, **kw):
    z = 1.0 + 0.05 * lt
    wob = math.sin(T * 1.7) * 6
    cv = Cv(fill=CAR_C + (255,), cam=(540 + wob, 1000, z))
    cv.rect(70, 300, 1010, 1760, (38, 34, 38), INK, 8, r=90)  # door opening
    cv.rect(150, 420, 930, 900, (58, 62, 78), INK, 6, r=50)  # far window: tunnel wall
    lx = 930 - ((T * 60) % 900)
    cv.paste(glow(160, (255, 214, 140), 2.0, 0.6), lx, 520)
    cv.line([(150, 640), (930, 640)], (24, 24, 30), 5)
    cv.rect(250, 820, 650, 1760, (62, 58, 64), INK, 6, r=70)  # seat back
    cv.rect(330, 690, 570, 830, (70, 66, 72), INK, 6, r=40)  # headrest
    look_oma = (lt % 1.6) < 0.7
    draw_person(cv, "fahrer", 450, 1110, 1.35, T, seed=1, worry=1.0, sweat=1.0, red=0.55 + 0.2 * clamp01(lt),
                gaze=(0.9, 0.0) if look_oma else (-0.2, -0.5), smile=-0.4, raise_=0.8,
                arms=(30, -100, 30, -100), hands=("open", "open"))
    cv.rect(70, 1560, 1010, 1760, (48, 44, 50), INK, 6)  # door sill
    cv.rect(-200, 1760, 1300, 2400, CAR_C, INK, 6)
    return cv.finish()


_PLATFORM_BOARD = [True]


# ------------------------------------------------------------------ S10 (v3): navi finale on the dashboard of the towed car
def shot_black_navi(lt, dur, T):
    sw = math.sin(lt * 2.4) * 3.5
    z = 1.0 + 0.06 * lt
    cv = Cv(fill=(0, 0, 0, 255), cam=(540, 960, z))
    gradient_rect(cv, -300, -400, 1400, 2400, (26, 24, 30), (12, 12, 16))
    on = (lt * 2.5) % 1 < 0.5
    cv.paste(glow(900, (255, 150, 40), 1.6, 0.55 if on else 0.2), 140, 380)
    cv.paste(glow(700, (255, 150, 40), 1.6, 0.2 if on else 0.5), 960, 1500)
    for k in range(3):  # tunnel lamps sliding by in the windscreen
        lx = 1300 - ((lt * 500 + k * 520) % 1600)
        cv.paste(glow(150, (255, 214, 140), 2.0, 0.5), lx, 300)
    dashboard(cv)
    # the device, swinging in its holder
    dev = Cv()
    dev.rect(80, 360, 1000, 1500, (22, 22, 26), INK, 8, r=60)
    dev.rect(120, 400, 960, 1460, (30, 38, 56), None, r=40)
    for k in range(7):
        dev.line([(120, 520 + k * 140), (960, 470 + k * 150)], (48, 60, 84), 16)
    for k in range(5):
        dev.line([(200 + k * 190, 400), (160 + k * 200, 1460)], (48, 60, 84), 14)
    route = smooth_open([(540, 1460), (540, 1180), (560, 1020), (620, 960), (700, 1000), (720, 1120), (720, 1460)], 8)
    dev.line(route, (70, 160, 255), 26)
    dev.poly([(540, 1240), (510, 1300), (570, 1300)], (255, 255, 255), INK, 3)
    alert = 0.6 + 0.4 * math.sin(lt * 9) if lt > 1.7 else 0.0
    navi_panel(dev, 540, 660, "Ich hab doch gesagt: Bitte wenden.", clamp01((lt - 0.15) / 1.4), alert, wdt=840,
               size=66)
    if lt > 1.9:
        dev.rect(260, 1290, 820, 1390, (16, 20, 28), (120, 240, 220), 4, r=30)
        a0 = (lt * 400) % 360
        dev.line(ell_pts(330, 1340, 26, 26, n=14, a0=a0, a1=a0 + 270), (120, 240, 220), 7)
        dev.text(380, 1340, "Route wird neu berechnet …", 34, (255, 255, 255), anchor="lm")
    im = dev.im.crop((int(60 * SS), int(340 * SS), int(1020 * SS), int(1520 * SS)))
    cv.paste(im, 540, 900, 1.0, clamp01(lt / 0.12), rot=sw)
    return cv.finish()
