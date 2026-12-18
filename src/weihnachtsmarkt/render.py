"""WEIHNACHTSMARKT – TikTok cartoon sketch (~38 s, 9:16), format "Facharzt-Termin".

Kevin at the Glühwein stand: "Einen Glühwein noch – ich muss ja noch fahren!" – "Mit Schuss?" – "Na klar!"
Promille HUD climbs, double vision, tries to unlock his car with a Lebkuchenherz, police:
"Einmal pusten, Meister." 1,3 ‰ – "Ich hatte nur EINEN!" – "Ja. Pro Stunde." LAPPEN WEG!
Waits for a taxi ("ca. 10 Min."), time-lapse until he is a snowman on New Year's Eve.
"Wohin?" – "Zum Weihnachtsmarkt." -> cut back to the stand (loop).

python3 render.py                    # -> ../../weihnachtsmarkt.mp4
SAFE=1 python3 render.py preview 1 7 # stills -> build/weihnachtsmarkt/stills/
"""
import math
import os
import subprocess
import sys
import wave
from multiprocessing import Pool

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'zeit'))

import cairo  # noqa: E402
from cartoon import (upright, C, OUT, KEVIN, TAU, person_style, figure, mix, src, fs, ell, rrect, poly,  # noqa: E402
                     text, shadow)
from render import (Cam, Frame, clamp, lerp, ss, eo, back_out, kf, noise1, blink, np_view, boil,  # noqa: E402
                    GRAIN, W, H, FPS, radial_lines, speed_lines)
import timeline as ZT  # noqa: E402

SAFE_X0, SAFE_X1 = int(W * 0.10), int(W * 0.90)
SAFE_Y0, SAFE_Y1 = int(H * 0.12), int(H * 0.80)
SAFE_CY = (SAFE_Y0 + SAFE_Y1) / 2
_Cam = Cam


def Cam(cx, cy, z, rot=0.0):  # noqa: N802
    return _Cam(cx, cy + (H / 2 - SAFE_CY) / z, z, rot)


ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ASSETS = os.path.join(ROOT, 'assets', 'weihnachtsmarkt')
BUILD = os.path.join(ROOT, 'build', 'weihnachtsmarkt')
OUT_MP4 = os.path.join(ROOT, 'weihnachtsmarkt.mp4')
SR = ZT.SR

# ------------------------------------------------------------------ timeline
K1 = 0.30                     # "Einen Glühwein noch – ich muss ja noch fahren!"  (-> 3.07)
SH_V = 3.25
V1 = 3.35                     # "Mit Schuss?"  (-> 4.34)
SH_K = 4.40
K2 = 4.45                     # "Na klar!"  (-> 5.76)
CUPS = [6.00, 6.80, 7.60]     # montage
SH_DRUNK = 8.60
K3 = 8.80                     # "Ich bin total nüchtern! [hicks]"  (hicks 10.88, -> 11.57)
HICK = 10.90
SH_CAR = 11.75
HEART1, HEART2 = 13.70, 14.55
SH_POL = 15.40
SIREN = 15.40
P1 = 16.10                    # "Allgemeine Verkehrskontrolle. Einmal pusten, Meister."  (-> 19.42)
BLOW = 19.50
SH_DEV = 20.20                # breathalyzer close-up
DEV_HIT = 20.95
SH_TWO = 21.45
K4 = 21.55                    # "Ich hatte nur EINEN!"  (EINEN 22.51, -> 23.43)
P2 = 23.55                    # "Ja. Pro Stunde."  (-> 25.67)
STAMP = 25.75
SH_TAXI = 27.10
TL0, SNOWMAN, TL1 = 27.40, 31.60, 32.10
TAXI_IN, TAXI_STOP = 32.10, 33.10
TAXI_X = 570.0
T1 = 33.30                    # "Wohin?"  (-> 34.79)
K5 = 34.75                    # "[teeth chattering] Zum Weihnachtsmarkt."  (-> 37.52)
LOOP = 37.65
END = 37.95

VOICES = [('k1', 'kevin', 'k1.mp3', K1), ('v1', 'verk', 'v1.mp3', V1), ('k2', 'kevin', 'k2.mp3', K2),
          ('k3', 'kevin', 'k3.mp3', K3), ('p1', 'pol', 'p1.mp3', P1), ('k4', 'kevin', 'k4.mp3', K4),
          ('p2', 'pol', 'p2.mp3', P2), ('t1', 'taxi', 't1.mp3', T1), ('k5', 'kevin', 'k5.mp3', K5)]


def load_env():
    env = []
    for vid, who, fn, start in VOICES:
        x = ZT.decode(os.path.join(ASSETS, 'voice', fn), sr=24000)
        hop = 24000 // FPS
        n = len(x) // hop
        rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
        e = np.clip(rms / (np.percentile(rms, 92) + 1e-6), 0, 1.2)
        e = np.convolve(np.where(e < 0.12, 0, e), [0.25, 0.5, 0.25], mode='same')
        env.append((who, start, e))
    return env


ENV = load_env()


def mouth(who, t):
    for w, start, e in ENV:
        if w == who:
            i = int((t - start) * FPS)
            if 0 <= i < len(e):
                return min(1.0, float(e[i]) ** 0.75 * 0.95)
    return 0.0


def promille(t):
    p = 0.0
    for c, v in zip(CUPS, (0.3, 0.6, 1.1)):
        if t >= c + 0.35:
            p = v
    return p


def drunk(t):
    return clamp(promille(t) / 1.1)


# ------------------------------------------------------------------ characters
VERK = person_style(5, hair_style='bun', hair=C('#b3452b'), top=C('#7a1f2b'), top_kind='jacket',
                    skin=C('#f3c6a5'), detail=2, head_rx=92, head_ry=98, eye_scale=0.9, shoulder_w=72, torso=190)
POLIZIST = person_style(41, hair_style='cap', cap=C('#1f3550'), hair=C('#3a2a1e'), top=C('#1f3550'),
                        top_kind='jacket', bottom=C('#1f3550'), bottom_kind='jeans', shoe=C('#1b1b1b'),
                        shoe_accent=C('#1b1b1b'), skin=C('#f1c4a4'), detail=2, head_rx=94, head_ry=102,
                        eye_scale=0.85, mustache=True, torso=210, shoulder_w=82)
TAXIFAHRER = person_style(23, hair_style='short', hair=C('#9a9a9a'), top=C('#5a4a3a'), top_kind='jacket',
                          skin=C('#e9b48c'), detail=2, head_rx=94, head_ry=100, eye_scale=0.8, mustache=True)


def santa_hat(ctx, cx, cy, rx, ry, lw):
    ctx.save()
    ctx.translate(cx, cy - ry * 0.78)
    ctx.new_path()
    ctx.move_to(-rx * 0.95, 10)
    ctx.curve_to(-rx * 0.6, -ry * 0.9, rx * 0.5, -ry * 1.1, rx * 1.25, -ry * 0.35)
    ctx.line_to(rx * 0.95, 10)
    ctx.close_path()
    fs(ctx, C('#d8322b'), lw)
    rrect(ctx, -rx * 1.02, -6, rx * 2.04, 34, 16)
    fs(ctx, C('#fbfbfb'), lw)
    ell(ctx, rx * 1.28, -ry * 0.32, 22, 22)
    fs(ctx, C('#fbfbfb'), lw)
    ctx.restore()


def cheeks(amount):
    def f(ctx, cx, cy, rx, ry, lw):
        if amount <= 0.02:
            return
        for sx in (-1, 1):
            ell(ctx, cx + sx * rx * 0.52, cy + ry * 0.28, rx * 0.22, ry * 0.13)
            src(ctx, (0.92, 0.25, 0.3, 0.55 * amount))
            ctx.fill()
        # red nose
        ell(ctx, cx + rx * 0.08, cy + ry * 0.12, rx * 0.11, ry * 0.09)
        src(ctx, (0.9, 0.2, 0.25, 0.6 * amount))
        ctx.fill()
    return f


def snow_cap(amount):
    def f(ctx, cx, cy, rx, ry, lw):
        if amount <= 0.02:
            return
        ctx.new_path()
        ctx.move_to(cx - rx * 0.95, cy - ry * 0.55)
        ctx.curve_to(cx - rx * 0.7, cy - ry * (0.9 + 0.6 * amount), cx + rx * 0.7, cy - ry * (0.9 + 0.6 * amount),
                     cx + rx * 0.95, cy - ry * 0.55)
        ctx.close_path()
        fs(ctx, C('#fbfdff'), lw * 0.8)
    return f


def extras(*fns):
    def f(*a):
        for fn in fns:
            fn(*a)
    return f


# ------------------------------------------------------------------ props
def mug(ctx, s=1.0, steam=0.0):
    ctx.save()
    ctx.scale(s, s)
    ctx.new_path()
    ell(ctx, 40, -10, 26, 30)
    ctx.set_line_width(16)
    src(ctx, OUT)
    ctx.stroke_preserve()
    ctx.set_line_width(9)
    src(ctx, C('#c9302c'))
    ctx.stroke()
    rrect(ctx, -38, -50, 76, 96, 14)
    fs(ctx, C('#d8382f'), 5)
    rrect(ctx, -34, -46, 68, 14, 6)
    src(ctx, C('#6b1220'))
    ctx.fill()
    # white star
    pts = []
    for j in range(10):
        a = -math.pi / 2 + j * math.pi / 5
        r = 17 if j % 2 == 0 else 7
        pts.append((r * math.cos(a), 6 + r * math.sin(a)))
    poly(ctx, pts)
    src(ctx, C('#fff1c9'))
    ctx.fill()
    if steam > 0:
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in (-14, 8):
            ctx.move_to(k, -58)
            for j in range(1, 6):
                ctx.line_to(k + 8 * math.sin(steam * 5 + k + j * 0.9), -58 - j * 15)
            src(ctx, (1, 1, 1, 0.7))
            ctx.set_line_width(6)
            ctx.stroke()
    ctx.restore()


def mug_hold(steam):
    return upright(lambda c: (c.translate(0, -20), mug(c, 0.9, steam)))


def bottle(c):
    c.save()
    c.translate(0, -60)
    rrect(c, -26, -40, 52, 120, 14)
    fs(c, C('#6b3a1a'), 5)
    rrect(c, -10, -95, 20, 60, 6)
    fs(c, C('#6b3a1a'), 5)
    rrect(c, -22, -5, 44, 40, 6)
    fs(c, C('#f3e3b0'), 4)
    text(c, 'RUM', 0, 23, 18, C('#5a2a0a'))
    c.restore()


def heart_cookie(c):
    c.save()
    c.translate(0, -40)
    c.new_path()
    c.move_to(0, 60)
    c.curve_to(-120, -10, -80, -90, 0, -40)
    c.curve_to(80, -90, 120, -10, 0, 60)
    c.close_path()
    fs(c, C('#b8743a'), 5)
    text(c, 'Ich hab', 0, -8, 20, C('#ffffff'))
    text(c, 'dich lieb', 0, 16, 20, C('#ffffff'))
    c.restore()


def breathalyzer(c):
    c.save()
    c.translate(0, -50)
    rrect(c, -34, -70, 68, 130, 16)
    fs(c, C('#e7e9ec'), 5)
    rrect(c, -8, -120, 16, 55, 5)
    fs(c, C('#ffffff'), 4)
    rrect(c, -24, -50, 48, 30, 6)
    fs(c, C('#9fd6a6'), 3)
    c.restore()


# ------------------------------------------------------------------ worlds
SNOW = [((i * 7919) % 4000 - 2000, (i * 3571) % 2600 - 2300, 3 + (i % 5) * 1.6, 40 + (i % 7) * 12) for i in range(150)]


def sky(ctx, x0, x1, t, fireworks=0.0):
    g = cairo.LinearGradient(0, -2400, 0, 0)
    g.add_color_stop_rgb(0, 0.04, 0.06, 0.16)
    g.add_color_stop_rgb(1, 0.13, 0.17, 0.35)
    ctx.rectangle(x0, -2600, x1 - x0, 2600)
    ctx.set_source(g)
    ctx.fill()
    for k in range(60):
        sx = x0 + (k * 977) % max(1, int(x1 - x0))
        sy = -2400 + (k * 613) % 1500
        a = 0.4 + 0.4 * math.sin(t * 3 + k)
        ell(ctx, sx, sy, 3, 3)
        src(ctx, (1, 1, 1, a))
        ctx.fill()
    if fireworks > 0:
        for j, (fx, fy, col) in enumerate(((x0 + 500, -1900, (1, 0.35, 0.4)), (x1 - 600, -2050, (0.4, 0.8, 1)),
                                           (x0 + (x1 - x0) * 0.5, -2200, (1, 0.85, 0.3)))):
            ph = ((t * 0.9 + j * 0.37) % 1.0)
            r = 60 + 340 * eo(ph)
            a = fireworks * (1 - ph)
            for k in range(18):
                ang = k / 18 * TAU
                ell(ctx, fx + math.cos(ang) * r, fy + math.sin(ang) * r + 80 * ph * ph, 9, 9)
                src(ctx, (*col, a))
                ctx.fill()


def ground(ctx, x0, x1):
    ctx.rectangle(x0, 0, x1 - x0, 1800)
    src(ctx, C('#e8eef6'))
    ctx.fill()
    ctx.rectangle(x0, -10, x1 - x0, 20)
    src(ctx, C('#c9d4e3'))
    ctx.fill()
    src(ctx, (0.75, 0.8, 0.9, 0.5))
    ctx.set_line_width(3)
    for yy in (120, 320, 700):
        ctx.move_to(x0, yy)
        ctx.line_to(x1, yy)
    ctx.stroke()


def string_lights(ctx, x0, x1, y, t, sag=60):
    ctx.new_path()
    ctx.move_to(x0, y)
    ctx.curve_to(x0 + (x1 - x0) * 0.3, y + sag, x0 + (x1 - x0) * 0.7, y + sag, x1, y)
    src(ctx, OUT)
    ctx.set_line_width(4)
    ctx.stroke()
    cols = ['#ffd23f', '#ff5a5f', '#3ddc97', '#4cc9f0', '#ff9f1c']
    n = int((x1 - x0) / 70)
    for k in range(n + 1):
        u = k / max(1, n)
        bx = lerp(x0, x1, u)
        by = y + sag * 4 * u * (1 - u) * 0.75 + 14
        on = 0.6 + 0.4 * math.sin(t * 4 + k * 1.7)
        ell(ctx, bx, by, 22, 22)
        src(ctx, (*C(cols[k % 5])[:3], 0.25 * on))
        ctx.fill()
        ell(ctx, bx, by, 10, 13)
        fs(ctx, mix(C(cols[k % 5]), (1, 1, 1, 1), 0.3 * on), 3)


def xmas_tree(ctx, x, y, s, t):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    rrect(ctx, -30, -80, 60, 80, 6)
    fs(ctx, C('#6b3d1f'), 5)
    for k, (w, yy) in enumerate(((300, -80), (240, -300), (170, -500))):
        poly(ctx, [(-w, yy), (w, yy), (0, yy - 300)])
        fs(ctx, C('#1f7a4a'), 6)
    for k in range(16):
        bx = ((k * 53) % 360 - 180) * (1 - ((k * 37) % 600) / 800)
        by = -120 - (k * 37) % 600
        ell(ctx, bx, by, 13, 13)
        src(ctx, C(['#ffd23f', '#ff5a5f', '#4cc9f0'][k % 3]) if math.sin(t * 3 + k) > -0.3 else C('#2a2a2a'))
        ctx.fill()
    pts = []
    for j in range(10):
        a = -math.pi / 2 + j * math.pi / 5
        r = 50 if j % 2 == 0 else 20
        pts.append((r * math.cos(a), -800 + r * math.sin(a)))
    poly(ctx, pts)
    fs(ctx, C('#ffd23f'), 5)
    ctx.restore()


def snowfall(ctx, t, x0, amt=1.0, fast=1.0):
    for (sx, sy, r, sp) in SNOW:
        yy = (sy + t * sp * fast + 2400) % 2600 - 2400
        xx = x0 + sx + 30 * math.sin(t * 0.8 + sy)
        ell(ctx, xx, yy, r * 1.5, r * 1.5)
        src(ctx, (1, 1, 1, 0.75 * amt))
        ctx.fill()


# market stand
def stand_back(ctx, t, cups_on_counter=0):
    sky(ctx, -1800, 2400, t)
    xmas_tree(ctx, -1050, -40, 1.0, t)
    ground(ctx, -1800, 2400)
    # booth
    rrect(ctx, 120, -1150, 840, 1150, 0)
    fs(ctx, C('#8a5a34'), 6)
    src(ctx, mix(C('#8a5a34'), (0, 0, 0, 1), 0.18))
    ctx.set_line_width(4)
    for xx in range(160, 960, 70):
        ctx.move_to(xx, -1150)
        ctx.line_to(xx, -330)
    ctx.stroke()
    # roof with snow
    poly(ctx, [(60, -1130), (1020, -1130), (900, -1330), (180, -1330)])
    fs(ctx, C('#5a3420'), 6)
    ctx.new_path()
    ctx.move_to(170, -1330)
    for k in range(9):
        ctx.curve_to(170 + k * 82 + 20, -1380, 170 + k * 82 + 60, -1380, 170 + (k + 1) * 82, -1330)
    ctx.close_path()
    fs(ctx, C('#fbfdff'), 5)
    # sign
    rrect(ctx, 300, -1110, 480, 120, 20)
    fs(ctx, C('#f3e3b0'), 6)
    text(ctx, 'GLÜHWEIN', 540, -1035, 62, C('#8a1f2b'))
    text(ctx, '4,50 €', 540, -940, 44, C('#fbfbfb'), outline=OUT, ow=8)
    string_lights(ctx, 100, 980, -1150, t, sag=70)
    # pot with glühwein on the back shelf
    rrect(ctx, 760, -560, 150, 120, 20)
    fs(ctx, C('#9aa3ad'), 5)
    ell(ctx, 835, -560, 75, 18)
    fs(ctx, C('#7a1022'), 4)


def counter_front(ctx, n_cups=0, t=0.0):
    rrect(ctx, 100, -340, 880, 340, 8)
    fs(ctx, C('#6b3d22'), 6)
    rrect(ctx, 80, -360, 920, 40, 10)
    fs(ctx, C('#a8713e'), 6)
    src(ctx, mix(C('#6b3d22'), (0, 0, 0, 1), 0.2))
    ctx.set_line_width(4)
    for yy in (-260, -170, -80):
        ctx.move_to(110, yy)
        ctx.line_to(970, yy)
    ctx.stroke()
    # empty mugs stacked on the counter
    for k in range(n_cups):
        ctx.save()
        ctx.translate(200 + k * 95, -365)
        mug(ctx, 0.8)
        ctx.restore()


def verkaeuferin(ctx, t, x=560, **kw):
    args = dict(face=-1, expr='bored', mouth=mouth('verk', t), blink=blink(t, 1.1), look=(0.8, 0.1),
                arm_f=(30, 70), arm_b=(25, 70), head_extra=santa_hat)
    args.update(kw)
    figure(ctx, VERK, x, 0, 1.0, **args)


def kevin(ctx, t, x, y=0, s=1.0, d=0.0, **kw):
    kw.setdefault('blink', blink(t, 0.3))
    if 'mouth' not in kw:
        kw['mouth'] = mouth('kevin', t)
    kw.setdefault('squash', 1 + 0.012 * math.sin(t * 2.6))
    kw['brow_extra'] = kw.get('brow_extra', 0) + 8 * kw['mouth']
    kw['lean'] = kw.get('lean', 0) + d * 9 * math.sin(t * 2.3)
    kw['head_tilt'] = kw.get('head_tilt', 0) + d * 10 * math.sin(t * 1.7 + 1)
    he = kw.pop('head_extra', None)
    kw['head_extra'] = extras(cheeks(d), *(he if isinstance(he, tuple) else ((he,) if he else ())))
    shadow(ctx, x, y + 4, 140 * s)
    figure(ctx, KEVIN, x, y, s, **kw)


def car(ctx, x, col, taxi=False, t=0.0, lights=0.0):
    ctx.save()
    ctx.translate(x, 0)
    # body
    ctx.new_path()
    ctx.move_to(-430, -90)
    ctx.line_to(-430, -260)
    ctx.curve_to(-420, -300, -380, -310, -330, -312)
    ctx.line_to(-230, -320)
    ctx.line_to(-140, -470)
    ctx.line_to(200, -470)
    ctx.line_to(300, -320)
    ctx.line_to(400, -305)
    ctx.curve_to(440, -295, 450, -260, 450, -230)
    ctx.line_to(450, -90)
    ctx.close_path()
    fs(ctx, col, 6)
    # windows
    poly(ctx, [(-205, -330), (-125, -450), (20, -450), (20, -330)])
    fs(ctx, C('#9fc6e0'), 5)
    poly(ctx, [(45, -330), (45, -450), (185, -450), (265, -330)])
    fs(ctx, C('#9fc6e0'), 5)
    # door line + handle
    src(ctx, OUT)
    ctx.set_line_width(4)
    ctx.move_to(30, -320)
    ctx.line_to(30, -110)
    ctx.stroke()
    rrect(ctx, 70, -290, 50, 14, 6)
    fs(ctx, C('#d9dde2'), 3)
    # lights
    rrect(ctx, 405, -265, 40, 40, 10)
    fs(ctx, C('#fff3b0') if lights <= 0 else C('#fffbe0'), 4)
    rrect(ctx, -428, -260, 26, 50, 8)
    fs(ctx, C('#d8322b'), 4)
    if lights > 0:
        g = cairo.RadialGradient(470, -245, 10, 470, -245, 420)
        g.add_color_stop_rgba(0, 1, 0.97, 0.75, 0.55 * lights)
        g.add_color_stop_rgba(1, 1, 0.97, 0.75, 0)
        ctx.set_source(g)
        ctx.rectangle(440, -660, 460, 820)
        ctx.fill()
    # wheels
    for wx in (-270, 290):
        ell(ctx, wx, -90, 92, 92)
        fs(ctx, C('#2a2a2e'), 6)
        ell(ctx, wx, -90, 46, 46)
        fs(ctx, C('#c9ced6'), 4)
        a = t * 14
        for k in range(5):
            aa = a + k * TAU / 5
            ctx.move_to(wx, -90)
            ctx.line_to(wx + math.cos(aa) * 40, -90 + math.sin(aa) * 40)
        src(ctx, OUT)
        ctx.set_line_width(3)
        ctx.stroke()
    if taxi:
        rrect(ctx, -60, -530, 160, 60, 12)
        fs(ctx, C('#ffd23f'), 5)
        text(ctx, 'TAXI', 20, -486, 38, OUT)
    # snow on roof
    ctx.new_path()
    ctx.move_to(-140, -470)
    ctx.curve_to(-100, -500, 160, -500, 200, -470)
    ctx.close_path()
    fs(ctx, C('#fbfdff'), 4)
    ctx.restore()


def street_lamp(ctx, x, t):
    rrect(ctx, x - 14, -1300, 28, 1300, 8)
    fs(ctx, C('#3b4250'), 5)
    rrect(ctx, x - 60, -1360, 120, 70, 16)
    fs(ctx, C('#3b4250'), 5)
    ell(ctx, x, -1290, 40, 22)
    fs(ctx, C('#fff3b0'), 4)
    g = cairo.RadialGradient(x, -1280, 20, x, -1100, 700)
    g.add_color_stop_rgba(0, 1, 0.93, 0.6, 0.35)
    g.add_color_stop_rgba(1, 1, 0.93, 0.6, 0)
    ctx.set_source(g)
    ctx.rectangle(x - 700, -1300, 1400, 1400)
    ctx.fill()


def parking(ctx, t, fw=0.0):
    sky(ctx, -2000, 2600, t, fireworks=fw)
    # distant houses
    for k, (hx, hh) in enumerate(((-1500, 700), (-900, 900), (-300, 650), (300, 850), (900, 700), (1500, 950),
                                  (2100, 750))):
        rrect(ctx, hx, -hh - 150, 500, hh, 0)
        fs(ctx, C('#2a3150'), 5)
        for wy in range(-hh - 80, -260, 140):
            for wx in (hx + 70, hx + 210, hx + 350):
                lit = ((wx * 7 + wy * 3) // 50) % 3 != 0
                rrect(ctx, wx, wy, 80, 90, 6)
                src(ctx, C('#ffd98a') if lit else C('#1b2038'))
                ctx.fill()
    ctx.rectangle(-2000, -150, 4600, 160)
    src(ctx, C('#cfd8e6'))
    ctx.fill()
    ground(ctx, -2000, 2600)
    street_lamp(ctx, -560, t)


def taxi_sign(ctx, x, t, day):
    rrect(ctx, x - 12, -1050, 24, 1050, 6)
    fs(ctx, C('#9aa3ad'), 5)
    rrect(ctx, x - 130, -1160, 260, 110, 18)
    fs(ctx, C('#ffd23f'), 6)
    text(ctx, 'TAXI', x, -1082, 64, OUT)
    rrect(ctx, x - 150, -1020, 300, 110, 14)
    fs(ctx, C('#fbfbfb'), 5)
    text(ctx, 'Wartezeit:', x, -980, 34, OUT)
    text(ctx, 'ca. 10 Min.', x, -933, 40, C('#d8322b'))
    # date flip board
    rrect(ctx, x - 110, -880, 220, 130, 14)
    fs(ctx, C('#fbfbfb'), 5)
    rrect(ctx, x - 110, -880, 220, 42, 14)
    fs(ctx, C('#d8322b'), 5)
    text(ctx, 'DEZEMBER', x, -849, 26, C('#ffffff'))
    text(ctx, f'{day}.', x, -770, 66, OUT)


def snowman(ctx, x, t, m=0.0):
    ctx.save()
    ctx.translate(x, 0)
    shadow(ctx, 0, 4, 190)
    for r, cy in ((190, -170), (140, -470), (105, -700)):
        ell(ctx, 0, cy, r, r * 0.96)
        fs(ctx, C('#fbfdff'), 6)
    # orange hoodie scarf
    rrect(ctx, -120, -600, 240, 44, 20)
    fs(ctx, C('#f5891f'), 5)
    rrect(ctx, 60, -580, 46, 140, 16)
    fs(ctx, C('#f5891f'), 5)
    # kevin's hair on top
    ctx.new_path()
    ctx.move_to(-90, -760)
    for k in range(7):
        ctx.line_to(-90 + k * 30 + 15, -830 - (k % 2) * 30)
        ctx.line_to(-90 + (k + 1) * 30, -775)
    ctx.close_path()
    fs(ctx, C('#4a2816'), 5)
    # face
    shiver = math.sin(t * 60) * 3
    for ex in (-38, 38):
        ell(ctx, ex + shiver, -725, 13, 15)
        src(ctx, OUT)
        ctx.fill()
    poly(ctx, [(0, -700), (95, -688), (0, -676)])
    fs(ctx, C('#f08a24'), 4)
    rrect(ctx, -32 + shiver, -655, 64, 10 + 26 * m, 10)
    fs(ctx, C('#3a1a1a'), 4)
    for k in range(3):
        ell(ctx, 0, -520 + k * 60, 11, 11)
        src(ctx, OUT)
        ctx.fill()
    ctx.restore()


# ------------------------------------------------------------------ HUDs (screen space)
def hook_text(ctx, t):
    a = clamp(t / 0.12)
    pop = 1 + 0.18 * math.exp(-t * 9) * math.sin(t * 30)
    ctx.save()
    ctx.translate(W / 2, 320)
    ctx.scale(pop, pop)
    rrect(ctx, -430, -64, 860, 88, 28)
    src(ctx, (0, 0, 0, 0.55 * a))
    ctx.fill()
    text(ctx, 'Weihnachtsmarkt in Deutschland:', 0, 0, 50, (1, 1, 1, a), outline=(0, 0, 0, a), ow=14)
    ctx.restore()


def promille_hud(ctx, cam, x, y, t):
    p = promille(t)
    sx, sy = cam.to_screen(x, y)
    sx = clamp(sx, SAFE_X0 + 150, SAFE_X1 - 150)
    sy = max(sy, SAFE_Y0 + 230)
    bump = 0.0
    for c in CUPS:
        if 0.35 <= t - c < 0.75:
            bump = 0.3 * math.sin((t - c - 0.35) / 0.4 * math.pi)
    col = C('#3ddc97') if p < 0.3 else (C('#ffd23f') if p < 1.1 else C('#ff4d4d'))
    ctx.save()
    ctx.translate(sx, sy)
    ctx.scale(1 + bump, 1 + bump)
    rrect(ctx, -140, -50, 280, 92, 46)
    fs(ctx, (0, 0, 0, 0.6), 5, out=col)
    s = f'{p:.1f}'.replace('.', ',') + ' ‰'
    text(ctx, s, 0, 20, 58, col)
    ctx.restore()


def ff_hud(ctx, t, label='x1000', ox=494):
    a = 0.85 if int(t * 4) % 2 == 0 else 0.55
    ctx.save()
    ctx.translate(ox, 0)
    rrect(ctx, 128, 392, 330, 76, 38)
    src(ctx, (0, 0, 0, 0.5))
    ctx.fill()
    poly(ctx, [(160, 410), (198, 430), (160, 450)])
    poly(ctx, [(198, 410), (236, 430), (198, 450)])
    src(ctx, (1, 1, 1, a))
    ctx.fill()
    text(ctx, label, 345, 450, 52, (1, 1, 1, a), outline=(0, 0, 0, a * 0.7), ow=8)
    ctx.restore()


def stamp(ctx, t, t0, txt, sub=None, cx=W / 2 - 25, cy=880):
    k = clamp((t - t0) / 0.18)
    if k <= 0:
        return
    sc = lerp(2.0, 0.9, eo(k))
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(-0.14)
    ctx.scale(sc, sc)
    rrect(ctx, -380, -110, 760, 220 if sub else 170, 26)
    fs(ctx, C('#e5484d', k), 10, out=(1, 1, 1, k))
    text(ctx, txt, 0, 10 if sub else 28, 100, (1, 1, 1, k), outline=(0.4, 0, 0, k), ow=10)
    if sub:
        text(ctx, sub, 0, 80, 40, (1, 1, 1, k))
    ctx.restore()


def bubble(ctx, sx, sy, txt, a=1.0, size=56):
    ctx.save()
    ctx.translate(sx, sy)
    rrect(ctx, -150, -60, 300, 100, 40)
    fs(ctx, (1, 1, 1, a), 6, out=(0.1, 0.1, 0.1, a))
    text(ctx, txt, 0, 18, size, (0.1, 0.1, 0.1, a))
    ctx.restore()


def blue_light(ctx, t, amt):
    if amt <= 0:
        return
    ph = int(t * 6) % 2
    g = cairo.RadialGradient(0 if ph else W, 500, 50, 0 if ph else W, 500, 1100)
    col = (0.2, 0.45, 1.0)
    g.add_color_stop_rgba(0, *col, 0.45 * amt)
    g.add_color_stop_rgba(1, *col, 0)
    ctx.set_source(g)
    ctx.paint()


# ------------------------------------------------------------------ shots
def shot_stand_wide(F, t, intro=True):
    n_cups = sum(1 for c in CUPS if t >= c + 0.3)
    cam = Cam(220, -520, 0.74)
    F.draw(cam, lambda c: (stand_back(c, t), snowfall(c, t, 220)))
    F.blur(1.0)
    lt = t if intro else t - LOOP
    x = kf(lt, [(0.0, -560.0), (0.8, -170.0)], ease=ss) if (intro and t < 1.2) else -170.0
    walking = intro and lt < 0.8
    w = x / 34.0
    sw = math.sin(w) * 30 if walking else 0
    d = drunk(t) if intro else 0.0
    # montage: verkäuferin slides a cup, kevin drinks
    drink = 0.0
    for c in CUPS:
        drink = max(drink, ss(c + 0.05, c + 0.3, t) * (1 - ss(c + 0.55, c + 0.75, t)))
    kw = dict(walk=w if walking else None, stride=60, lift=34, arm_b=(-sw, 22),
              arm_f=(lerp(30, 150, drink), lerp(60, 120, drink)), hold_f=mug_hold(t),
              expr='grin' if d < 0.5 else 'smirk', look=(0.7, -0.1 - 0.4 * drink), head_tilt=-12 * drink)
    serve = 0.0
    for c in CUPS:
        serve = max(serve, ss(c - 0.25, c, t) * (1 - ss(c + 0.2, c + 0.45, t)))

    def draw(c):
        verkaeuferin(c, t, arm_f=(lerp(30, 95, serve), lerp(70, 20, serve)), expr='bored')
        counter_front(c, n_cups, t)
        kevin(c, t, x, d=d, **kw)
    F.hero(cam, draw, ga=0.0)
    if intro and t < SH_DRUNK:
        promille_hud(F.ctx, cam, x, -900, t)
    if CUPS[0] - 0.1 < t < SH_DRUNK:
        speed_lines(F.ctx, t, 0.25)


def shot_verk(F, t):
    cam = Cam(500, -640, 1.2)
    F.draw(cam, lambda c: (stand_back(c, t), snowfall(c, t, 500)))
    F.blur(1.6)
    lt = t - SH_V
    up = back_out(clamp((lt - 0.05) / 0.3))
    F.hero(cam, lambda c: (verkaeuferin(c, t, expr='smirk', look=(0.9, -0.1), arm_f=(lerp(30, 130, up), lerp(70, 30, up)),
                                        hold_f=upright(bottle), head_tilt=6),
                           counter_front(c, 0, t)), ga=0.0)


def shot_kevin_cu(F, t):
    cam = Cam(-230, -560, 1.2)
    F.draw(cam, lambda c: (stand_back(c, t), snowfall(c, t, -230)))
    F.blur(2.2)
    lt = t - SH_K
    pump = back_out(clamp((lt - 0.1) / 0.25))
    F.hero(cam, lambda c: kevin(c, t, -230, expr='grin', look=(0.6, -0.1), arm_f=(lerp(30, 160, pump), 20),
                                hand_f='open', arm_b=(20, 60), hold_b=mug_hold(t)), ga=0.0)


def shot_drunk(F, t):
    """Two-shot, Kevin hammered, the Verkäuferin seen double."""
    cam = Cam(180, -560, 0.86)
    F.draw(cam, lambda c: (stand_back(c, t), snowfall(c, t, 180)))
    F.blur(1.2)
    d = 1.0
    hk = clamp((t - HICK) / 0.3)
    hop = math.sin(hk * math.pi) * 40 if 0 < hk < 1 else 0
    off = 34 + 14 * math.sin(t * 2.0)

    def ghost(c, dx, a):
        c.push_group()
        verkaeuferin(c, t, x=560 + dx, expr='bored')
        c.pop_group_to_source()
        c.paint_with_alpha(a)

    def draw(c):
        ghost(c, -off, 0.55)
        ghost(c, off, 0.55)
        counter_front(c, 3, t)
        kevin(c, t, -150, y=-hop, d=d, expr='smirk', look=(0.5, 0.2), arm_f=(140, 40), hand_f='point',
              arm_b=(20, 60), hold_b=mug_hold(t), blink=0.0)
    F.hero(cam, draw, ga=0.0)
    promille_hud(F.ctx, cam, -150, -980, t)
    if HICK <= t < HICK + 0.7:
        sx, sy = cam.to_screen(-30, -820)
        bubble(F.ctx, sx + 120, sy, 'hicks!', a=1 - clamp((t - HICK - 0.5) / 0.2))


CAR_X = 520


def shot_car(F, t):
    lt = t - SH_CAR
    cam = Cam(260, -560, 0.80)
    F.draw(cam, lambda c: (parking(c, t), snowfall(c, t, 260)))
    F.blur(0.8)
    x = kf(lt, [(0.0, -750.0), (1.7, 40.0)], ease=lambda k: k)
    walking = lt < 1.7
    w = x / 30.0
    sw = math.sin(w) * 30 if walking else 0
    poke = 0.0
    for h in (HEART1, HEART2):
        poke = max(poke, ss(h - 0.25, h, t) * (1 - ss(h + 0.15, h + 0.45, t)))
    wob = 26 * math.sin(lt * 3.1) if walking else 0
    kw = dict(walk=w if walking else None, stride=50, lift=24, arm_b=(-sw, 22),
              arm_f=(lerp(sw, 95, 1 - walking * 1.0), 30) if walking else (lerp(60, 95, poke), lerp(40, 15, poke)),
              hold_f=upright(heart_cookie), expr='smirk', look=(0.8, 0.1), blink=0.0, lean=wob * 0.3)
    F.hero(cam, lambda c: (car(c, CAR_X, C('#3d7dd8')), kevin(c, t, x + wob * 0.5, d=1.0, **kw)), ga=0.0)
    for h in (HEART1, HEART2):
        if h <= t < h + 0.6:
            sx, sy = cam.to_screen(CAR_X - 300, -880)
            bubble(F.ctx, sx, sy, '???', a=1 - clamp((t - h - 0.4) / 0.2), size=64)


POL_X = -420


def shot_police(F, t):
    lt = t - SH_POL
    cam = Cam(-20, -560, 0.80)
    F.draw(cam, lambda c: (parking(c, t), snowfall(c, t, -20)))
    F.blur(0.8)
    px = kf(lt, [(0.0, -1100.0), (1.0, POL_X)], ease=ss)
    walking = lt < 1.0
    w = px / 32.0
    sw = math.sin(w) * 26 if walking else 0
    blow = ss(BLOW, BLOW + 0.25, t)
    pol_kw = dict(walk=w if walking else None, stride=56, lift=26, arm_b=(-sw, 20),
                  arm_f=(lerp(sw, 85, blow), lerp(20, 20, blow)), hold_f=upright(breathalyzer) if t > P1 + 1.5 else None,
                  expr='bored', mouth=mouth('pol', t), look=(0.8, 0), blink=blink(t, 2.2), head_tilt=-4)
    kev_kw = dict(expr='nervous' if t < BLOW else 'surprised', look=(-0.8, 0.0), face=-1,
                  arm_f=(30, 40), arm_b=(20, 40), hold_f=upright(heart_cookie), mouth=0.6 * blow if t < SH_DEV else None)
    if kev_kw['mouth'] is None:
        kev_kw.pop('mouth')
    F.hero(cam, lambda c: (car(c, CAR_X, C('#3d7dd8')),
                           shadow(c, px, 4, 140), figure(c, POLIZIST, px, 0, 1.05, **pol_kw),
                           kevin(c, t, 40, d=1.0, **kev_kw)), ga=0.0)
    blue_light(F.ctx, t, 1.0 - 0.5 * ss(SIREN + 1.5, SIREN + 2.5, t))
    if t < SH_DEV:
        promille_hud(F.ctx, cam, 40, -980, t)


def shot_device(F, t):
    lt = t - SH_DEV
    cam = Cam(-150, -620, 1.3)
    F.draw(cam, lambda c: (parking(c, t), snowfall(c, t, -150)))
    F.blur(3.0)
    ctx = F.ctx
    k = clamp((t - SH_DEV - 0.1) / (DEV_HIT - SH_DEV - 0.1))
    val = 1.3 * eo(k)
    ctx.save()
    ctx.translate(W / 2, 900)
    sc = lerp(0.9, 1.0, eo(clamp(lt / 0.2)))
    ctx.scale(sc, sc)
    rrect(ctx, -230, -380, 460, 760, 70)
    fs(ctx, C('#e7e9ec'), 10)
    rrect(ctx, -40, -560, 80, 200, 20)
    fs(ctx, C('#ffffff'), 8)
    rrect(ctx, -180, -300, 360, 220, 30)
    fs(ctx, C('#173322'), 8)
    col = C('#ff4d4d') if val >= 1.1 else C('#9fffb0')
    text(ctx, f'{val:.2f}'.replace('.', ','), 0, -150, 120, col)
    text(ctx, '‰', 0, -95, 44, col)
    text(ctx, 'POLIZEI', 0, 60, 60, C('#1f3550'))
    ell(ctx, 0, 200, 50, 50)
    fs(ctx, C('#3ddc97') if val < 1.1 else C('#ff4d4d'), 6)
    ctx.restore()
    if t >= DEV_HIT:
        radial_lines(ctx, W / 2, 750, clamp(1.1 - (t - DEV_HIT) * 1.6), t, col=(1, 0.3, 0.25))


def shot_two(F, t):
    cam = Cam(-180, -560, 0.92)
    F.draw(cam, lambda c: (parking(c, t), snowfall(c, t, -180)))
    F.blur(1.0)
    point = ss(K4 + 0.3, K4 + 0.5, t) * (1 - ss(P2, P2 + 0.2, t))
    pol_kw = dict(expr='bored', mouth=mouth('pol', t), look=(0.8, 0), blink=blink(t, 2.2), arm_f=(40, 60),
                  arm_b=(20, 40), hold_f=upright(breathalyzer), head_tilt=-4 + 6 * ss(P2, P2 + 0.3, t))
    kev_kw = dict(face=-1, expr='shout' if t < P2 else 'shock', look=(-0.8, -0.1),
                  arm_f=(lerp(30, 160, point), lerp(40, 10, point)), hand_f='point' if point > 0.5 else None,
                  arm_b=(20, 40))
    F.hero(cam, lambda c: (car(c, CAR_X, C('#3d7dd8')),
                           shadow(c, POL_X, 4, 140), figure(c, POLIZIST, POL_X, 0, 1.05, **pol_kw),
                           kevin(c, t, 40, d=1.0, **kev_kw)), ga=0.0)
    blue_light(F.ctx, t, 0.5)
    if t >= STAMP:
        stamp(F.ctx, t, STAMP, 'LAPPEN WEG!', 'ab 1,1 ‰ ist es eine Straftat', cy=560)


def snow_level(t):
    return clamp((t - TL0) / (SNOWMAN - TL0))


def shot_taxi(F, t):
    lp = snow_level(t)
    fast = t < TL1
    day = 24 + int(7 * clamp((t - TL0) / (TL1 - TL0 - 0.2)))
    fw = ss(TL1 - 0.6, TL1, t)
    cam = Cam(80, -560, 0.80)
    tx = kf(t, [(TAXI_IN, 1900.0), (TAXI_STOP, TAXI_X)], ease=eo)
    F.draw(cam, lambda c: (parking(c, t if not fast else t * 3, fw=fw), taxi_sign(c, -330, t, day),
                           snowfall(c, t * (6 if fast else 1), 80, amt=1.0)))
    F.blur(0.6)
    KX = -140

    def draw(c):
        if t < SNOWMAN:
            shiver = math.sin(t * 70) * 4 * lp
            kevin(c, t, KX + shiver, d=0.4 * (1 - lp), expr='bored' if lp < 0.6 else 'nervous', look=(0.6, 0),
                  arm_f=(15, 120), arm_b=(15, 120), head_extra=snow_cap(lp), blink=blink(t, 0.7))
            # snow pile growing over him
            hgt = 900 * lp
            c.new_path()
            c.move_to(KX - 260, 10)
            c.curve_to(KX - 230, -hgt * 0.8, KX - 120, -hgt, KX, -hgt)
            c.curve_to(KX + 120, -hgt, KX + 230, -hgt * 0.8, KX + 260, 10)
            c.close_path()
            fs(c, C('#fbfdff'), 6)
        else:
            snowman(c, KX, t, m=mouth('kevin', t))
        if t >= TAXI_IN:
            car(c, tx, C('#efe2b0'), taxi=True, t=(tx / 300.0), lights=1.0)
            # driver in the window
            c.save()
            c.rectangle(tx + 45, -450, 140, 120)
            c.clip()
            figure(c, TAXIFAHRER, tx + 120, 80, 0.8, face=-1, expr='bored', mouth=mouth('taxi', t),
                   look=(-0.8, 0), blink=blink(t, 3.1), arm_f=(20, 40), arm_b=(20, 40))
            c.restore()
    F.hero(cam, draw, ga=0.0)
    if SNOWMAN <= t < SNOWMAN + 0.35:
        poof = clamp((t - SNOWMAN) / 0.35)
        sx, sy = cam.to_screen(KX, -480)
        for k in range(14):
            a = k / 14 * TAU
            r = 60 + 300 * eo(poof)
            ell(F.ctx, sx + math.cos(a) * r, sy + math.sin(a) * r * 0.8, 70 * (1 - poof) + 10, 60 * (1 - poof) + 10)
            src(F.ctx, (1, 1, 1, 0.9 * (1 - poof)))
            F.ctx.fill()
    if fast:
        ff_hud(F.ctx, t)
    if fw > 0.5 and t < TAXI_STOP + 1.4:
        a = clamp((t - TL1) / 0.2) * (1 - clamp((t - TAXI_STOP - 1.2) / 0.2))
        rrect(F.ctx, 700 - 230, 420, 460, 90, 45)
        fs(F.ctx, C('#ffd23f', a), 6, out=(0, 0, 0, a))
        text(F.ctx, 'SILVESTER 2026', 700, 482, 50, (0.1, 0.1, 0.1, a))


SHOTS = [
    (0.0, shot_stand_wide),
    (SH_V, shot_verk),
    (SH_K, shot_kevin_cu),
    (CUPS[0] - 0.4, shot_stand_wide),
    (SH_DRUNK, shot_drunk),
    (SH_CAR, shot_car),
    (SH_POL, shot_police),
    (SH_DEV, shot_device),
    (SH_TWO, shot_two),
    (SH_TAXI, shot_taxi),
    (LOOP, lambda F, t: shot_stand_wide(F, t, intro=False)),
]

# ------------------------------------------------------------------ subtitles
SUB_LINES = [
    (K1, 'kevin', 2.72, [('Einen', 0.08), ('Glühwein', 0.4), ('noch', 0.92), ('–', 1.28), ('ich', 1.36), ('muss', 1.52),
                         ('ja', 1.72), ('noch', 1.84), ('fahren!', 2.2)], {'fahren!'}),
    (V1, 'verk', 1.04, [('Mit', 0.0), ('Schuss?', 0.32)], {'Schuss?'}),
    (K2, 'kevin', 1.12, [('Na', 0.16), ('klar!', 0.4)], set()),
    (K3, 'kevin', 2.72, [('Ich', 0.08), ('bin', 0.32), ('total', 0.8), ('nüchtern!', 1.2), ('*hicks*', 2.08)],
     {'nüchtern!'}),
    (P1, 'pol', 3.36, [('Allgemeine', 0.0), ('Verkehrskontrolle.', 0.56), ('Einmal', 1.84), ('pusten,', 2.2),
                       ('Meister.', 2.67)], {'pusten,'}),
    (K4, 'kevin', 1.84, [('Ich', 0.08), ('hatte', 0.32), ('nur', 0.6), ('EINEN!', 0.96)], {'EINEN!'}),
    (P2, 'pol', 2.08, [('Ja.', 0.16), ('Pro', 0.96), ('Stunde.', 1.2)], {'Stunde.'}),
    (T1, 'taxi', 1.44, [('Wohin?', 0.24)], set()),
    (K5, 'kevin', 2.72, [('Zum', 1.2), ('Weihnachtsmarkt.', 1.52)], {'Weihnachtsmarkt.'}),
]
SUB_COL = {'kevin': C('#ffb14a'), 'verk': C('#ff8fb0'), 'pol': C('#8fc8ff'), 'taxi': C('#7fe08a')}
SUB_SIZE = 62
SUB_Y = SAFE_Y1 - 150


def subtitles(ctx, t):
    cur = None
    for i, (st, who, end, words, emph) in enumerate(SUB_LINES):
        stop = st + end + 0.45
        if i + 1 < len(SUB_LINES):
            stop = min(stop, SUB_LINES[i + 1][0] + SUB_LINES[i + 1][3][0][1] - 0.05)
        if st + words[0][1] - 0.05 <= t < stop:
            cur = (st, who, words, emph)
    if cur is None:
        return
    st, who, words, emph = cur
    ctx.save()
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    space = SUB_SIZE * 0.3
    items = []
    for w, ws in words:
        size = SUB_SIZE * (1.18 if w in emph else 1.0)
        ctx.set_font_size(size)
        items.append((w, st + ws, size, ctx.text_extents(w).x_advance))
    maxw = (SAFE_X1 - SAFE_X0) - 40
    lines, line, lw_ = [], [], 0
    for it in items:
        add = it[3] + (space if line else 0)
        if line and lw_ + add > maxw:
            lines.append((line, lw_))
            line, lw_ = [], 0
            add = it[3]
        line.append(it)
        lw_ += add
    lines.append((line, lw_))
    lh = SUB_SIZE * 1.25
    y0 = SUB_Y - (len(lines) - 1) * lh
    bw = max(w for _, w in lines) + 60
    rrect(ctx, W / 2 - bw / 2, y0 - SUB_SIZE - 14, bw, lh * (len(lines) - 1) + SUB_SIZE + 46, 26)
    src(ctx, (0, 0, 0, 0.45))
    ctx.fill()
    active = None
    for w, ws, size, adv in items:
        if t >= ws:
            active = w
    for li, (line, width) in enumerate(lines):
        x = W / 2 - width / 2
        y = y0 + li * lh
        for w, ws, size, adv in line:
            k = clamp((t - ws) / 0.12)
            if k > 0:
                pop = 1 + 0.25 * (1 - k) if k < 1 else 1.0
                col = C('#ffe14d') if (w == active or w in emph) else SUB_COL[who]
                ctx.save()
                ctx.translate(x + adv / 2, y - size * 0.35)
                ctx.scale(pop, pop)
                ctx.translate(-(x + adv / 2), -(y - size * 0.35))
                ctx.set_font_size(size)
                ctx.move_to(x, y)
                ctx.text_path(w)
                ctx.set_source_rgba(0, 0, 0, k)
                ctx.set_line_width(12)
                ctx.set_line_join(cairo.LINE_JOIN_ROUND)
                ctx.stroke_preserve()
                ctx.set_source_rgba(col[0], col[1], col[2], k)
                ctx.fill()
                ctx.restore()
            x += adv + space
    ctx.restore()


def post(F, t):
    ctx = F.ctx
    ctx.save()
    ctx.identity_matrix()
    g = cairo.RadialGradient(W / 2, H * 0.47, H * 0.3, W / 2, H * 0.5, H * 0.8)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.03, 0.02, 0.05, 0.45)
    ctx.set_source(g)
    ctx.paint()
    for ft, a in ((DEV_HIT, 0.6), (STAMP, 0.5), (SNOWMAN, 0.6)):
        if ft <= t < ft + 0.1:
            ctx.set_source_rgba(1, 1, 1, a * (1 - (t - ft) / 0.1))
            ctx.paint()
    hook_text(ctx, t if t < LOOP else t - LOOP)
    subtitles(ctx, t)
    if os.environ.get('SAFE'):
        ctx.set_source_rgba(1, 0, 0, 0.25)
        ctx.rectangle(0, 0, W, SAFE_Y0)
        ctx.rectangle(0, SAFE_Y1, W, H - SAFE_Y1)
        ctx.rectangle(0, SAFE_Y0, SAFE_X0, SAFE_Y1 - SAFE_Y0)
        ctx.rectangle(SAFE_X1, SAFE_Y0, W - SAFE_X1, SAFE_Y1 - SAFE_Y0)
        ctx.fill()
    ctx.restore()
    a = np_view(F.surf)
    gidx = int(t * FPS) % len(GRAIN)
    a[..., :3] = np.clip(a[..., :3].astype(np.int16) + GRAIN[gidx], 0, 255).astype(np.uint8)
    F.surf.mark_dirty()


# ------------------------------------------------------------------ render
DRAW_FPS = 15


def base_time(i):
    k = i // (FPS // DRAW_FPS)
    return k / DRAW_FPS, k * (FPS // DRAW_FPS)


def draw_base(tb, key):
    F = Frame()
    shot = SHOTS[0][1]
    for st, fn in SHOTS:
        if tb >= st:
            shot = fn
    shot(F, tb)
    boil(F.surf, (key // 2) % 4)
    return F


def render_pair(j):
    out, cache = [], {}
    for i in (2 * j, 2 * j + 1):
        tb, key = base_time(i)
        if key not in cache:
            cache[key] = np_view(draw_base(tb, key).surf).copy()
        F = Frame()
        np_view(F.surf)[...] = cache[key]
        F.surf.mark_dirty()
        post(F, i / FPS)
        out.append(np_view(F.surf)[..., [2, 1, 0]].tobytes())
    return out


# ------------------------------------------------------------------ audio
def jingle(dur, bpm=112, seed=0):
    """Cosy christmas-market muzak: plucked I-vi-IV-V + sleigh bells."""
    n = int(dur * SR)
    out = np.zeros(n + SR)
    beat = 60 / bpm
    prog = [(130.8, [261.6, 329.6, 392.0]), (110.0, [220.0, 261.6, 329.6]),
            (87.3, [174.6, 220.0, 261.6]), (98.0, [196.0, 246.9, 293.7])]
    tpos, i = 0.0, 0
    while tpos < dur:
        bass, ch = prog[(i // 8) % 4]
        k = int(tpos * SR)
        if i % 4 == 0:
            s = ZT.pluck(bass, 0.5, seed=i) * 0.7
            out[k:k + len(s)] += s
        s = ZT.pluck(ch[i % 3] * 2, 0.35, seed=i + 7, bright=0.7) * 0.25
        out[k:k + len(s)] += s
        bell = ZT.noise(int(0.06 * SR), i + seed) * ZT.env_ad(int(0.06 * SR), 0.001, 0.02) * 0.08
        bell = np.diff(bell, prepend=0) * 3
        out[k:k + len(bell)] += bell
        tpos += beat / 2
        i += 1
    return out[:n]


def tick_fast(dur):
    n = int(dur * SR)
    out = np.zeros(n)
    step = int(SR / 14)
    click = np.sin(2 * np.pi * 2400 * np.arange(300) / SR) * np.exp(-np.arange(300) / 40)
    for k in range(0, n - 300, step):
        out[k:k + 300] += click * (0.5 if (k // step) % 2 else 0.35)
    return out


def boing(dur=0.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 180 + 90 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5) * 0.6


def gulp():
    n = int(0.22 * SR)
    t = np.arange(n) / SR
    f = 260 - 140 * t / 0.22
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.22) * 0.5


def siren(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = np.where((t * 1.6) % 1 < 0.5, 440.0, 585.0)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.25 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3
    env = np.minimum(1, t / 0.3) * np.minimum(1, (dur - t) / 0.6).clip(0, 1)
    return ZT.onepole(x, 2500) * env * 0.8


def poof_snd():
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    return ZT.onepole(ZT.noise(n, 21), 900) * 3 * np.exp(-t * 7)


def thud():
    n = int(0.4 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 70 * t) * np.exp(-t * 9) + ZT.onepole(ZT.noise(n, 5), 600) * np.exp(-t * 25)) * 0.9


def bang(seed):
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    return ZT.onepole(ZT.noise(n, seed), 1400) * np.exp(-t * 9) * 2.0


def engine(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 55 + 25 * np.exp(-t * 2)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3
    return ZT.onepole(x, 400) * np.minimum(1, (dur - t) / 0.4).clip(0, 1)


def tape_stop(dur=0.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 300 * (1 - t / dur) ** 2 + 30
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - t / dur) * 0.5


def build_audio(path):
    n = int((END + 0.2) * SR)
    mixb = np.zeros((n, 2))

    def put(x, at, g=1.0, pan=0.0):
        if x.ndim == 1:
            x = np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1)
        k = int(at * SR)
        if k >= n:
            return
        m = min(len(x), n - k)
        mixb[k:k + m] += x[:m] * g

    for vid, who, fn, start in VOICES:
        v = ZT.decode(os.path.join(ASSETS, 'voice', fn))
        r = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2)) + 1e-6
        put(v * (0.2 / r), start, 1.0)

    def calm(t0, t1, g, seed=0):
        x = jingle(t1 - t0 + 0.05, seed=seed)
        x *= np.minimum(1, ((t1 - t0) - np.arange(len(x)) / SR) / 0.05).clip(0, 1)
        put(x, t0, g)
    calm(0.0, SH_CAR, 0.22)
    calm(SH_CAR, SH_POL, 0.14, seed=3)
    calm(SH_TWO + 0.5, TL0, 0.10, seed=5)
    put(jingle((TL1 - TL0) * 3 + 0.1)[::3][:int((TL1 - TL0) * SR)], TL0, 0.2)
    put(tick_fast(TL1 - TL0), TL0, 0.25)
    calm(TL1, END + 0.2, 0.16, seed=2)
    # sfx
    put(ZT.whoosh(0.3), SH_V - 0.05, 0.4)
    for c in CUPS:
        put(ZT.whoosh(0.25), c - 0.25, 0.35)
        put(gulp(), c + 0.15, 0.6)
        put(ZT.ding(1568 + 200 * CUPS.index(c)), c + 0.35, 0.35)
    put(boing(0.4), HICK, 0.6)
    put(boing(), HEART1, 0.6)
    put(boing(), HEART2, 0.6)
    put(siren(3.2), SIREN, 0.35)
    put(ZT.scratch(), SH_POL - 0.05, 0.3)
    put(ZT.whoosh(0.35), SH_DEV - 0.15, 0.5)
    put(tick_fast(DEV_HIT - SH_DEV - 0.1), SH_DEV + 0.1, 0.2)
    put(ZT.ding(1046), DEV_HIT, 0.5)
    put(thud(), STAMP + 0.1, 0.9)
    put(ZT.whoosh(0.4), TL0 - 0.1, 0.5)
    put(tape_stop(), TL1 - 0.3, 0.4)
    put(poof_snd(), SNOWMAN, 0.6)
    for k, bt in enumerate((TL1 - 0.4, TL1 + 0.3, TL1 + 1.1, TL1 + 2.0, TL1 + 3.1, TL1 + 4.2)):
        put(bang(k + 30), bt, 0.25, pan=(-0.5 if k % 2 else 0.5))
    put(engine(TAXI_STOP - TAXI_IN + 0.3), TAXI_IN, 0.35)
    put(ZT.whoosh(0.3), LOOP - 0.1, 0.4)
    mixb = np.tanh(mixb * 1.1) * 0.9
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pcm = (np.clip(mixb, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path


def main():
    os.makedirs(BUILD, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        os.makedirs(os.path.join(BUILD, 'stills'), exist_ok=True)
        for ts in sys.argv[2:]:
            i = int(round(float(ts) * FPS))
            data = render_pair(i // 2)[i % 2]
            arr = np.frombuffer(data, np.uint8).reshape(H, W, 3)
            p = os.path.join(BUILD, 'stills', f'still_{float(ts):05.2f}.png')
            Image.fromarray(arr).save(p)
            print(p)
        return
    n = int(round(END * FPS))
    audio = build_audio(os.path.join(BUILD, 'mix.wav'))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
           '-r', str(FPS), '-i', '-', '-i', audio, '-map', '0:v', '-map', '1:a',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT_MP4]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(int(os.environ.get('JOBS', os.cpu_count() or 2))) as pool:
        k = 0
        for pair in pool.imap(render_pair, range((n + 1) // 2), chunksize=2):
            for data in pair:
                if k < n:
                    p.stdin.write(data)
                k += 1
            if k % 150 == 0:
                print(f'frame {k}/{n}', flush=True)
    p.stdin.close()
    p.wait()
    print('wrote', OUT_MP4)


if __name__ == '__main__':
    main()
