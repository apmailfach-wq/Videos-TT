"""KARTOFFELSALAT-KRIEG – TikTok cartoon sketch (~29 s, 9:16), format "Weihnachtsmarkt".

Heiligabend. Oma (MAYO) and Tante (ESSIG & ÖL) slam their potato salads on the table, Kevin sits in
the middle: "Oh nein… nicht schon wieder." Bowls advance like chess pieces, RUNDE 38, lightning
between the two women. "KEVIN! Entscheide dich!" – "Ich… hab Nudelsalat mitgebracht." – "RAUS."
Outside in the snow Kevin happily eats his Nudelsalat, inside the war goes on.
Question card: TEAM MAYO oder TEAM ESSIG?

python3 render.py                    # -> ../../kartoffelsalat.mp4
SAFE=1 python3 render.py preview 1 7 # stills -> build/kartoffelsalat/stills/
"""
import math
import os
import random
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
from render import (Cam, Frame, clamp, lerp, ss, eo, back_out, kf, blink, np_view, boil,  # noqa: E402
                    GRAIN, W, H, FPS, radial_lines)
import timeline as ZT  # noqa: E402

SAFE_X0, SAFE_X1 = int(W * 0.10), int(W * 0.90)
SAFE_Y0, SAFE_Y1 = int(H * 0.12), int(H * 0.80)
SAFE_CY = (SAFE_Y0 + SAFE_Y1) / 2
_Cam = Cam


def Cam(cx, cy, z, rot=0.0):  # noqa: N802
    return _Cam(cx, cy + (H / 2 - SAFE_CY) / z, z, rot)


ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ASSETS = os.path.join(ROOT, 'assets', 'kartoffelsalat')
BUILD = os.path.join(ROOT, 'build', 'kartoffelsalat')
OUT_MP4 = os.path.join(ROOT, 'kartoffelsalat.mp4')
SR = ZT.SR

# ------------------------------------------------------------------ timeline
SLAM = 0.40                   # both bowls hit the table
K1 = 0.45                     # "[sigh] Oh nein… nicht schon wieder."  (Oh 1.17, -> 3.81)
SH_OMA = 3.85
O1 = 3.90                     # "Kartoffelsalat ohne Mayo ist kein Kartoffelsalat!"  (-> 7.58)
SH_TANTE = 7.65
R1 = 7.70                     # "Mayo ist was für Leute, die nicht kochen können!"  (-> 10.58)
SH_WAR = 10.70                # wide, RUNDE 38
BELL = 10.80
O2 = 11.55                    # "In MEINEM Haus wird Mayo gegessen!"  (-> 14.27)
R2 = 14.35                    # "Das Haus ist auch MEIN Erbe!"  (-> 16.75)
SH_DUO = 16.85
DUO = 16.95                   # both: "KEVIN! Entscheide dich!"  (-> 19.03)
K2 = 19.35                    # "Ich… hab Nudelsalat mitgebracht."  (Nudelsalat 20.87, -> 22.63)
REVEAL = 20.80
FREEZE = 22.72                # record scratch, deadpan stare
RAUS = 23.45                  # both: "RAUS."  (-> 24.57)
SH_OUT = 24.85
REPLAY = 25.30                # muffled o1 through the window, cut before the last word
REPLAY_CUT = 2.36
BITE = 27.10
CARD = 25.70
END = 29.60

VOICES = [('k1', 'kevin', 'k1.mp3', K1, None), ('o1', 'oma', 'o1.mp3', O1, None),
          ('r1', 'tante', 'r1.mp3', R1, None), ('o2', 'oma', 'o2.mp3', O2, None),
          ('r2', 'tante', 'r2.mp3', R2, None), ('o3', 'oma', 'o3.mp3', DUO, None),
          ('r3', 'tante', 'r3.mp3', DUO + 0.02, None), ('k2', 'kevin', 'k2.mp3', K2, None),
          ('o4', 'oma', 'o4.mp3', RAUS, None), ('r4', 'tante', 'r4.mp3', RAUS + 0.02, None),
          ('o1r', 'oma', 'o1.mp3', REPLAY, REPLAY_CUT)]


def load_env():
    env = []
    for vid, who, fn, start, cut in VOICES:
        x = ZT.decode(os.path.join(ASSETS, 'voice', fn), sr=24000)
        if cut:
            x = x[:int(cut * 24000)]
        hop = 24000 // FPS
        n = len(x) // hop
        rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
        e = np.clip(rms / (np.percentile(rms, 92) + 1e-6), 0, 1.2)
        e = np.convolve(np.where(e < 0.12, 0, e), [0.25, 0.5, 0.25], mode='same')
        env.append((who, start, e))
    return env


ENV = load_env()


def mouth(who, t):
    best = 0.0
    for w, start, e in ENV:
        if w == who:
            i = int((t - start) * FPS)
            if 0 <= i < len(e):
                best = max(best, min(1.0, float(e[i]) ** 0.75 * 0.95))
    return best


def talking(who, t):
    for w, start, e in ENV:
        if w == who and start <= t < start + len(e) / FPS:
            return True
    return False


def war(t):
    """Escalation level 0..1."""
    return clamp(0.35 * ss(SH_WAR, O2, t) + 0.35 * ss(R2, R2 + 0.4, t) + 0.3 * ss(DUO - 0.1, DUO + 0.2, t)) \
        * (1 - ss(FREEZE, FREEZE + 0.1, t))


# ------------------------------------------------------------------ characters
OMA = person_style(7, hair_style='bun', hair=C('#d6d6d6'), top=C('#7a3b6e'), top_kind='cardigan',
                   bottom=C('#4a3a5a'), bottom_kind='skirt', skin=C('#f3c6a5'), glasses=True, detail=2,
                   head_rx=94, head_ry=98, eye_scale=0.85, torso=180, shoulder_w=74)
TANTE = person_style(12, hair_style='curly', hair=C('#b3452b'), top=C('#2fae7a'), top_kind='shirt',
                     bottom=C('#2d3548'), skin=C('#f1c4a4'), detail=2, head_rx=92, head_ry=100,
                     eye_scale=0.9, torso=195, shoulder_w=76)
OMA_X, TANTE_X, KEV_X = -320.0, 320.0, 0.0
TABLE_Y = -265.0
HEAD_Y = -560.0              # approx. eye height of the standing adults (world)


def sweat_drops(amount, t):
    def f(ctx, cx, cy, rx, ry, lw):
        if amount <= 0.02:
            return
        for k, (dx, dy) in enumerate(((-0.95, -0.35), (0.98, -0.2), (0.9, -0.6))):
            ph = (t * 1.4 + k * 0.37) % 1.0
            yy = cy + ry * dy + ph * 60
            ctx.new_path()
            ctx.move_to(cx + rx * dx, yy - 22)
            ctx.curve_to(cx + rx * dx + 14, yy, cx + rx * dx + 10, yy + 14, cx + rx * dx, yy + 14)
            ctx.curve_to(cx + rx * dx - 10, yy + 14, cx + rx * dx - 14, yy, cx + rx * dx, yy - 22)
            ctx.close_path()
            fs(ctx, (0.55, 0.85, 1.0, amount * (1 - ph * 0.6)), 3)
    return f


def anger_mark(amount):
    def f(ctx, cx, cy, rx, ry, lw):
        if amount <= 0.02:
            return
        ctx.save()
        ctx.translate(cx + rx * 0.62, cy - ry * 0.8)
        ctx.scale(amount, amount)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for a in range(4):
            ctx.save()
            ctx.rotate(a * math.pi / 2)
            ctx.move_to(8, -24)
            ctx.curve_to(8, -8, 8, -8, 24, -8)
            ctx.restore()
        src(ctx, C('#e5484d'))
        ctx.set_line_width(9)
        ctx.stroke()
        ctx.restore()
    return f


def oma(ctx, t, **kw):
    a = dict(face=1, expr='smug', mouth=mouth('oma', t), blink=blink(t, 1.7), look=(0.8, 0.0),
             arm_f=(30, 60), arm_b=(20, 60))
    a.update(kw)
    x = a.pop('x', OMA_X)
    figure(ctx, OMA, x, a.pop('y', 0), a.pop('s', 1.0), **a)


def tante(ctx, t, **kw):
    a = dict(face=-1, expr='smug', mouth=mouth('tante', t), blink=blink(t, 2.4), look=(0.8, 0.0),
             arm_f=(30, 60), arm_b=(20, 60))
    a.update(kw)
    x = a.pop('x', TANTE_X)
    figure(ctx, TANTE, x, a.pop('y', 0), a.pop('s', 1.0), **a)


def kevin(ctx, t, x=KEV_X, y=0, s=1.0, **kw):
    kw.setdefault('blink', blink(t, 0.3))
    if 'mouth' not in kw:
        kw['mouth'] = mouth('kevin', t)
    kw.setdefault('squash', 1 + 0.012 * math.sin(t * 2.6))
    sw = kw.pop('sweat_amt', 0.0)
    kw['head_extra'] = sweat_drops(sw, t)
    figure(ctx, KEVIN, x, y, s, **kw)


# ------------------------------------------------------------------ props
def bowl(ctx, kind, s=1.0):
    """Bowl with salad, origin = bottom centre."""
    rnd = random.Random(hash(kind) & 0xffff)
    body, rim, food, bits, label, lcol = {
        'mayo': (C('#fbfbfb'), C('#2f5fb3'), C('#f6eec9'), [C('#e8c766'), C('#f0d27a'), C('#d9b85a')], 'MAYO',
                 C('#2f5fb3')),
        'oel': (C('#cfe9df'), C('#2e8a5a'), C('#e8cf6a'), [C('#3b9a3b'), C('#d9b64a'), C('#f2dc80')], 'ESSIG & ÖL',
                C('#1f6a44')),
        'nudel': (C('#ffd7a8'), C('#e0782a'), C('#f2d36b'), [C('#e0a83a'), C('#ff6b6b'), C('#6fbf4a')], 'NUDELSALAT',
                  C('#b5531a')),
    }[kind]
    ctx.save()
    ctx.scale(s, s)
    # food mound
    ctx.new_path()
    ctx.move_to(-160, -120)
    ctx.curve_to(-140, -215, 140, -215, 160, -120)
    ctx.close_path()
    fs(ctx, food, 5)
    for k in range(16):
        bx = rnd.uniform(-125, 125)
        by = -130 - rnd.uniform(0, 60) * (1 - abs(bx) / 160)
        col = bits[k % len(bits)]
        if kind == 'nudel':
            ctx.save()
            ctx.translate(bx, by)
            ctx.rotate(rnd.uniform(0, 3))
            rrect(ctx, -16, -7, 32, 14, 7)
            fs(ctx, col if k % 3 else C('#f7e08a'), 3)
            ctx.restore()
        elif kind == 'oel' and k % 3 == 0:
            ell(ctx, bx, by, 6, 6)
            src(ctx, col)
            ctx.fill()
        else:
            rrect(ctx, bx - 13, by - 11, 26, 22, 6)
            fs(ctx, col, 3)
    if kind == 'oel':  # shine
        ell(ctx, -40, -170, 40, 10)
        src(ctx, (1, 1, 1, 0.55))
        ctx.fill()
    # bowl body
    ctx.new_path()
    ctx.move_to(-180, -125)
    ctx.curve_to(-170, -20, -90, 0, 0, 0)
    ctx.curve_to(90, 0, 170, -20, 180, -125)
    ctx.close_path()
    fs(ctx, body, 6)
    rrect(ctx, -186, -136, 372, 24, 12)
    fs(ctx, rim, 5)
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    size = 40 if len(label) < 8 else 30
    ctx.set_font_size(size)
    tw = ctx.text_extents(label).x_advance
    rrect(ctx, -tw / 2 - 16, -98, tw + 32, size + 18, 12)
    fs(ctx, C('#ffffff'), 4, out=lcol)
    text(ctx, label, 0, -98 + size + 4, size, lcol)
    ctx.restore()


def candle(ctx, x, t, grow=0.0):
    rrect(ctx, x - 18, -470, 36, 125, 6)
    fs(ctx, C('#f3e3b0'), 4)
    f = 1 + 0.15 * math.sin(t * 17 + x) + grow * 1.8
    ctx.new_path()
    ctx.move_to(x, -470 - 60 * f)
    ctx.curve_to(x + 20 * f ** 0.5, -480 - 20 * f, x + 14, -468, x, -468)
    ctx.curve_to(x - 14, -468, x - 20 * f ** 0.5, -480 - 20 * f, x, -470 - 60 * f)
    ctx.close_path()
    fs(ctx, C('#ffb23f') if grow < 0.5 else C('#ff6a3d'), 3)


def xmas_tree(ctx, x, y, s, t, wob=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(wob)
    ctx.scale(s, s)
    rrect(ctx, -30, -80, 60, 80, 6)
    fs(ctx, C('#6b3d1f'), 5)
    for w, yy in ((300, -80), (240, -300), (170, -500)):
        poly(ctx, [(-w, yy), (w, yy), (0, yy - 300)])
        fs(ctx, C('#1f7a4a'), 6)
    for k in range(16):
        bx = ((k * 53) % 360 - 180) * (1 - ((k * 37) % 600) / 800)
        by = -120 - (k * 37) % 600
        ell(ctx, bx, by, 15, 15)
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


def string_lights(ctx, x0, x1, y, t, sag=60):
    ctx.new_path()
    ctx.move_to(x0, y)
    ctx.curve_to(x0 + (x1 - x0) * 0.3, y + sag, x0 + (x1 - x0) * 0.7, y + sag, x1, y)
    src(ctx, C('#2a5a2a'))
    ctx.set_line_width(14)
    ctx.stroke()
    cols = ['#ffd23f', '#ff5a5f', '#3ddc97', '#4cc9f0', '#ff9f1c']
    n = int((x1 - x0) / 80)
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


def window(ctx, x0, y0, w, h, t, inside=None):
    """Window; inside=None -> night snow view, else callable drawing a warm interior."""
    rrect(ctx, x0 - 22, y0 - 22, w + 44, h + 44, 10)
    fs(ctx, C('#f4efe6'), 6)
    ctx.save()
    rrect(ctx, x0, y0, w, h, 4)
    ctx.clip()
    if inside is None:
        g = cairo.LinearGradient(0, y0, 0, y0 + h)
        g.add_color_stop_rgb(0, 0.06, 0.09, 0.22)
        g.add_color_stop_rgb(1, 0.18, 0.24, 0.45)
        ctx.set_source(g)
        ctx.paint()
        for k in range(24):
            sx = x0 + (k * 97) % int(w)
            sy = y0 + ((k * 53) + t * (40 + k % 5 * 12)) % h
            ell(ctx, sx, sy, 5, 5)
            src(ctx, (1, 1, 1, 0.8))
            ctx.fill()
    else:
        ctx.rectangle(x0, y0, w, h)
        src(ctx, C('#f2c97e'))
        ctx.fill()
        inside(ctx)
    ctx.restore()
    rrect(ctx, x0 + w / 2 - 8, y0, 16, h, 0)
    fs(ctx, C('#f4efe6'), 4)
    rrect(ctx, x0, y0 + h * 0.42 - 8, w, 16, 0)
    fs(ctx, C('#f4efe6'), 4)


# ------------------------------------------------------------------ worlds
def room_back(ctx, t, wob=0.0):
    # wallpaper
    ctx.rectangle(-2200, -2600, 4400, 2600)
    src(ctx, C('#c9874e'))
    ctx.fill()
    src(ctx, mix(C('#c9874e'), (1, 1, 1, 1), 0.12))
    for xx in range(-2200, 2200, 120):
        ctx.rectangle(xx, -2600, 50, 2600)
    ctx.fill()
    # wainscot
    ctx.rectangle(-2200, -420, 4400, 420)
    src(ctx, C('#7a4a2a'))
    ctx.fill()
    ctx.rectangle(-2200, -430, 4400, 22)
    src(ctx, C('#5a3420'))
    ctx.fill()
    # floor
    ctx.rectangle(-2200, 0, 4400, 1800)
    src(ctx, C('#6b3d22'))
    ctx.fill()
    window(ctx, -640, -1010, 300, 380, t)
    string_lights(ctx, -1100, 1100, -900, t, sag=80)
    # door on the right (for the RAUS)
    rrect(ctx, 760, -1120, 380, 1120, 8)
    fs(ctx, C('#8a5a34'), 6)
    ell(ctx, 800, -560, 18, 18)
    fs(ctx, C('#d9b36a'), 4)
    xmas_tree(ctx, 600, -40, 0.75, t, wob)


def table_front(ctx, t, grow=0.0):
    # table top + cloth
    rrect(ctx, -1100, TABLE_Y - 30, 2200, 60, 10)
    fs(ctx, C('#fbfbfb'), 6)
    ctx.new_path()
    ctx.move_to(-1100, TABLE_Y)
    ctx.line_to(1100, TABLE_Y)
    ctx.line_to(1100, -110)
    for k in range(22, -1, -1):
        xx = -1100 + k * 100
        ctx.curve_to(xx + 70, -60, xx + 30, -60, xx, -110)
    ctx.close_path()
    fs(ctx, C('#fbfbfb'), 6)
    # red runner
    ctx.rectangle(-1100, TABLE_Y + 40, 2200, 70)
    src(ctx, C('#c9302c'))
    ctx.fill()
    src(ctx, C('#ffd23f'))
    for xx in range(-1100, 1100, 60):
        ell(ctx, xx + 30, TABLE_Y + 75, 7, 7)
        ctx.fill()


def bowl_pos(t):
    """x offsets of the two bowls (oma, tante) and their drop height."""
    step = kf(t, [(O2, 0.0), (O2 + 0.25, 1.0), (R2, 1.0), (R2 + 0.25, 2.0), (DUO, 2.0), (DUO + 0.25, 3.0)],
              ease=lambda k: back_out(k))
    xo = -215 + 35 * step
    drop = 0.0 if t >= SLAM else 160 * (1 - (t / SLAM) ** 2)
    return xo, -xo, drop


def bolt(ctx, x0, y0, x1, y1, t, amt, seed=0):
    if amt <= 0.02:
        return
    rnd = random.Random(int(t * 15) * 31 + seed)
    pts = [(x0, y0)]
    n = 9
    for k in range(1, n):
        u = k / n
        pts.append((lerp(x0, x1, u) + rnd.uniform(-12, 12), lerp(y0, y1, u) + rnd.uniform(-38, 38)))
    pts.append((x1, y1))
    ctx.save()
    ctx.set_line_join(cairo.LINE_JOIN_MITER)
    for lw, col in ((30, (1, 0.9, 0.3, 0.25 * amt)), (16, (0.1, 0.1, 0.1, amt)), (9, (1, 0.93, 0.35, amt))):
        ctx.new_path()
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        src(ctx, col)
        ctx.set_line_width(lw)
        ctx.stroke()
    ctx.restore()


# ------------------------------------------------------------------ HUDs (screen space)
def hook_text(ctx, t):
    a = clamp(t / 0.12)
    pop = 1 + 0.18 * math.exp(-t * 9) * math.sin(t * 30)
    ctx.save()
    ctx.translate(W / 2, 320)
    ctx.scale(pop, pop)
    rrect(ctx, -400, -64, 800, 88, 28)
    src(ctx, (0, 0, 0, 0.55 * a))
    ctx.fill()
    text(ctx, 'Heiligabend in Deutschland:', 0, 0, 52, (1, 1, 1, a), outline=(0, 0, 0, a), ow=14)
    ctx.restore()


def round_card(ctx, t):
    lt = t - BELL
    if not 0 <= lt < 1.05:
        return
    k = back_out(clamp(lt / 0.25))
    a = 1 - clamp((lt - 0.85) / 0.2)
    ctx.save()
    ctx.translate(W / 2, 560)
    ctx.rotate(-0.06)
    ctx.scale(k, k)
    rrect(ctx, -300, -95, 600, 190, 30)
    fs(ctx, C('#1b1b1b', a), 10, out=C('#ffd23f', a))
    text(ctx, 'RUNDE 38', 0, 38, 110, C('#ffd23f', a), outline=(0, 0, 0, a), ow=10)
    ctx.restore()


def question_card(ctx, t):
    lt = t - CARD
    if lt < 0:
        return
    ctx.save()
    k1 = back_out(clamp(lt / 0.3))
    ctx.translate(W / 2, 500)
    ctx.scale(k1, k1)
    rrect(ctx, -410, -82, 820, 260, 36)
    src(ctx, (0, 0, 0, 0.6))
    ctx.fill()
    text(ctx, 'Und bei dir?', 0, -18, 50, (1, 1, 1, 1), outline=OUT, ow=10)
    wig = 0.06 * math.sin(t * 6)
    for sx, label, col, tc, dl in ((-205, 'TEAM MAYO', C('#f6eec9'), C('#2f5fb3'), 0.25),
                                   (205, 'TEAM ESSIG', C('#3ddc97'), C('#0f3d26'), 0.45)):
        kk = back_out(clamp((lt - dl) / 0.25))
        if kk <= 0:
            continue
        ctx.save()
        ctx.translate(sx, 90)
        ctx.rotate(wig if sx < 0 else -wig)
        ctx.scale(kk, kk)
        rrect(ctx, -170, -50, 340, 100, 50)
        fs(ctx, col, 7)
        text(ctx, label, 0, 16, 42, tc)
        ctx.restore()
    ko = clamp((lt - 0.35) / 0.15)
    if ko > 0:
        ell(ctx, 0, 90, 46, 46)
        fs(ctx, C('#ffd23f', ko), 6, out=(0, 0, 0, ko))
        text(ctx, 'oder', 0, 101, 28, (0.1, 0.1, 0.1, ko))
    ctx.restore()


def bubble(ctx, sx, sy, txt, a=1.0, size=56, w=300):
    ctx.save()
    ctx.translate(sx, sy)
    rrect(ctx, -w / 2, -60, w, 100, 40)
    fs(ctx, (1, 1, 1, a), 6, out=(0.1, 0.1, 0.1, a))
    text(ctx, txt, 0, 18, size, (0.1, 0.1, 0.1, a))
    ctx.restore()


# ------------------------------------------------------------------ shots
def kevin_state(t):
    """Kevin at the table: duck amount, sweat, expression, arm pose."""
    w = war(t)
    duck = \
        lerp(150, 50, ss(DUO - 0.2, DUO + 0.1, t)) * ss(O2 + 0.2, O2 + 0.5, t) * (1 - ss(K2 - 0.1, REVEAL, t))
    sweat = clamp(w * 1.2) if t < FREEZE else 0.6
    if t < SH_WAR:
        expr = 'bored'
        look = (-0.7 if (O1 - 0.2 < t < R1 - 0.2) else 0.7, 0.0) if t > SH_OMA else (0.0, 0.1)
    elif t < DUO:
        expr = 'nervous'
        look = (-0.8, -0.1) if t < R2 else (0.8, -0.1)
    elif t < K2:
        expr = 'panic'
        look = (math.sin(t * 9), 0.0)
    elif t < FREEZE:
        expr = 'nervous' if t < REVEAL else 'grin'
        look = (0.0, 0.2)
    else:
        expr = 'nervous'
        look = (0.0, 0.0)
    lift = back_out(clamp((t - REVEAL) / 0.3)) if t >= REVEAL else 0.0
    kw = dict(expr=expr, look=look, arm_b=(20, 60),
              arm_f=(lerp(25, 115, lift), lerp(70, 40, lift)),
              hold_f=upright(lambda c: (c.translate(0, 30), bowl(c, 'nudel', 0.55))) if lift > 0 else None,
              sweat_amt=sweat)
    if t < SLAM + 0.2:
        kw['expr'] = 'surprised'
    return duck, kw


def women_kw(t):
    w = war(t)
    shake = math.sin(t * 16)
    fist = (lerp(30, 130 + 12 * shake, w), lerp(60, 70, w))
    idle = 'smirk' if w < 0.3 else 'shout'
    o = dict(lean=8 * w, arm_f=fist, expr='shout' if talking('oma', t) else idle, head_extra=anger_mark(w),
             brow_extra=14 if talking('oma', t) else 0)
    r = dict(lean=8 * w, arm_f=(fist[0] + 6 * math.sin(t * 15), fist[1]),
             expr='shout' if talking('tante', t) else idle, head_extra=anger_mark(w),
             brow_extra=14 if talking('tante', t) else 0)
    if t < SLAM + 0.1:  # putting the bowls down
        a = lerp(90, 45, clamp(t / SLAM))
        o.update(arm_f=(a, 20), arm_b=(a, 20), expr='smug')
        r.update(arm_f=(a, 20), arm_b=(a, 20), expr='smug')
    if SH_DUO <= t < K2:  # both point at Kevin
        o.update(arm_f=(105, 10), hand_f='point', expr='shout', lean=14)
        r.update(arm_f=(105, 10), hand_f='point', expr='shout', lean=14)
    if K2 <= t < RAUS:
        shock = t >= REVEAL + 0.15
        stare = t >= FREEZE
        ex = 'bored' if stare else ('shock' if shock else 'surprised')
        o.update(arm_f=(30, 60), arm_b=(20, 60), expr=ex, lean=0, look=(0.8, 0.15), head_extra=None)
        r.update(arm_f=(30, 60), arm_b=(20, 60), expr=ex, lean=0, look=(0.8, 0.15), head_extra=None)
        if stare and t < FREEZE + 0.5:   # slow head turn to each other and back
            turn = math.sin(clamp((t - FREEZE) / 0.5) * math.pi)
            o['look'] = (lerp(0.8, -0.8, turn), 0.0)
            r['look'] = (lerp(0.8, -0.8, turn), 0.0)
    if t >= RAUS:
        o.update(arm_f=(125, 5), hand_f='point', expr='bored', lean=0, look=(0.9, 0), head_extra=None)
        r.update(face=1, arm_f=(100, 5), hand_f='point', expr='bored', lean=0, look=(0.9, 0), head_extra=None)
    return o, r


def table_scene(F, cam, t, bg_blur=0.9):
    w = war(t)
    wob = 0.05 * w * math.sin(t * 19)
    F.draw(cam, lambda c: room_back(c, t, wob))
    F.blur(bg_blur)
    duck, kkw = kevin_state(t)
    okw, rkw = women_kw(t)
    xo, xr, drop = bowl_pos(t)
    kev_x = KEV_X
    if t >= RAUS + 0.25:
        kev_x = KEV_X + 1600 * eo(clamp((t - RAUS - 0.25) / 0.6))  # Kevin zooms out of the door

    def draw(c):
        oma(c, t, **okw)
        tante(c, t, **rkw)
        kevin(c, t, kev_x, y=duck, **kkw)
        table_front(c, t, grow=w)
        for x, kind in ((xo, 'mayo'), (xr, 'oel')):
            c.save()
            c.translate(x, TABLE_Y + 10 - drop)
            bowl(c, kind, 0.92)
            c.restore()
        bolt(c, OMA_X + 70, HEAD_Y, TANTE_X - 70, HEAD_Y, t, ss(O2 + 0.3, O2 + 0.5, t) * (1 - ss(DUO - 0.1, DUO, t)))
    F.hero(cam, draw, ga=0.0)
    if SLAM <= t < SLAM + 0.3:
        radial_lines(F.ctx, W / 2, 1050, 1 - (t - SLAM) / 0.3, t, col=(1, 1, 1))


def shot_wide(F, t):
    table_scene(F, Cam(0, -430, 0.95), t)


def shot_oma(F, t):
    lt = t - SH_OMA
    z = lerp(1.22, 1.28, clamp(lt / 3.5))
    table_scene(F, Cam(-230, -470, z), t, bg_blur=1.6)


def shot_tante(F, t):
    lt = t - SH_TANTE
    z = lerp(1.22, 1.28, clamp(lt / 3.0))
    table_scene(F, Cam(230, -470, z), t, bg_blur=1.6)


def shot_duo(F, t):
    table_scene(F, Cam(0, -450, 1.02), t, bg_blur=1.2)


def house_ext(ctx, t):
    # night sky
    g = cairo.LinearGradient(0, -2400, 0, 0)
    g.add_color_stop_rgb(0, 0.04, 0.06, 0.16)
    g.add_color_stop_rgb(1, 0.13, 0.17, 0.35)
    ctx.rectangle(-2200, -2600, 4400, 2600)
    ctx.set_source(g)
    ctx.fill()
    for k in range(50):
        ell(ctx, -2000 + (k * 977) % 4000, -2400 + (k * 613) % 1100, 3, 3)
        src(ctx, (1, 1, 1, 0.4 + 0.4 * math.sin(t * 3 + k)))
        ctx.fill()
    # house wall
    ctx.rectangle(-2200, -1500, 4400, 1500)
    src(ctx, C('#d9c4a0'))
    ctx.fill()
    src(ctx, mix(C('#d9c4a0'), (0, 0, 0, 1), 0.08))
    for yy in range(-1500, 0, 90):
        ctx.rectangle(-2200, yy, 4400, 6)
    ctx.fill()
    # roof edge with snow
    ctx.rectangle(-2200, -1560, 4400, 80)
    src(ctx, C('#5a3420'))
    ctx.fill()
    ctx.rectangle(-2200, -1600, 4400, 50)
    src(ctx, C('#fbfdff'))
    ctx.fill()
    # light spill from the window
    g = cairo.RadialGradient(260, -560, 40, 260, -300, 800)
    g.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.35)
    g.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
    ctx.set_source(g)
    ctx.rectangle(-600, -1200, 1700, 1400)
    ctx.fill()
    # snow ground
    ctx.rectangle(-2200, -20, 4400, 1800)
    src(ctx, C('#e8eef6'))
    ctx.fill()
    ctx.new_path()
    ctx.move_to(-2200, -20)
    for k in range(23):
        ctx.curve_to(-2200 + k * 200 + 70, -60, -2200 + k * 200 + 130, -60, -2200 + (k + 1) * 200, -20)
    ctx.line_to(2400, 40)
    ctx.line_to(-2200, 40)
    ctx.close_path()
    fs(ctx, C('#fbfdff'), 5)


SNOW = [((i * 7919) % 4000 - 2000, (i * 3571) % 2600 - 2300, 3 + (i % 5) * 1.6, 40 + (i % 7) * 12) for i in range(150)]


def snowfall(ctx, t, x0):
    for (sx, sy, r, sp) in SNOW:
        yy = (sy + t * sp + 2400) % 2600 - 2400
        xx = x0 + sx + 30 * math.sin(t * 0.8 + sy)
        ell(ctx, xx, yy, r * 1.5, r * 1.5)
        src(ctx, (1, 1, 1, 0.75))
        ctx.fill()


WIN = (-20, -860, 480, 500)   # x0, y0, w, h of the window outside


def shot_out(F, t):
    cam = Cam(0, -600, 0.84)
    F.draw(cam, lambda c: house_ext(c, t))
    F.blur(0.6)
    x0, y0, ww, hh = WIN

    def interior(c):
        c.save()
        c.translate(x0 + ww / 2, y0 + hh + 40)
        c.scale(0.5, 0.5)
        c.translate(0, 0)
        # mini room: both still fighting
        shake = math.sin(t * 16)
        figure(c, OMA, -330, 0, 1.0, face=1, expr='shout', mouth=mouth('oma', t), look=(0.8, 0),
               arm_f=(130 + 12 * shake, 70), arm_b=(20, 60), lean=10, blink=0.0)
        figure(c, TANTE, 330, 0, 1.0, face=-1, expr='shout', mouth=0.5 + 0.4 * math.sin(t * 11),
               look=(0.8, 0), arm_f=(130 - 12 * shake, 70), arm_b=(20, 60), lean=10, blink=0.0)
        bolt(c, -260, HEAD_Y, 260, HEAD_Y, t, 1.0, seed=5)
        rrect(c, -700, TABLE_Y - 30, 1400, 400, 10)
        fs(c, C('#fbfbfb'), 8)
        for x, kind in ((-120, 'mayo'), (120, 'oel')):
            c.save()
            c.translate(x, TABLE_Y + 10)
            bowl(c, kind, 0.7)
            c.restore()
        c.restore()
    lt = t - SH_OUT
    bite = ss(BITE - 0.25, BITE, t) * (1 - ss(BITE + 0.35, BITE + 0.6, t))
    bite2 = ss(BITE + 1.0, BITE + 1.25, t) * (1 - ss(BITE + 1.6, BITE + 1.85, t))
    b = max(bite, bite2)
    happy = t >= BITE + 0.35
    chewing = BITE + 0.3 < t < BITE + 2.6
    land = clamp(lt / 0.25)
    kx = -300.0
    ky = -40 * math.sin(land * math.pi) if lt < 0.25 else 0.0

    def draw(c):
        window(c, x0, y0, ww, hh, t, inside=interior)
        shadow(c, kx, 4, 150)
        kevin(c, t, kx, y=ky, face=1, expr=('chew' if chewing else 'grin') if happy else 'bored',
              mouth=(0.25 + 0.25 * math.sin(t * 18)) if chewing else 0.0,
              look=(0.0, 0.1) if happy else (0.6, -0.1),
              arm_f=(lerp(55, 150, b), lerp(50, 120, b)), hand_f='point' if b > 0.1 else None,
              arm_b=(40, 70), hold_b=upright(lambda cc: (cc.translate(0, 30), bowl(cc, 'nudel', 0.55))),
              blink=0.0 if happy and not chewing else blink(t, 0.3))
        snowfall(c, t, 0)
    F.hero(cam, draw, ga=0.0)
    if lt < 0.12:
        F.ctx.set_source_rgba(1, 1, 1, 0.5 * (1 - lt / 0.12))
        F.ctx.paint()


SHOTS = [
    (0.0, shot_wide),
    (SH_OMA, shot_oma),
    (SH_TANTE, shot_tante),
    (SH_WAR, shot_wide),
    (SH_DUO, shot_duo),
    (SH_OUT, shot_out),
]

# ------------------------------------------------------------------ subtitles
SUB_LINES = [
    (K1, 'kevin', 3.36, [('Oh', 0.72), ('nein…', 1.04), ('nicht', 2.0), ('schon', 2.24), ('wieder.', 2.56)],
     {'nein…'}),
    (O1, 'oma', 3.68, [('Kartoffelsalat', 0.07), ('ohne', 1.04), ('Mayo', 1.36), ('ist', 1.76), ('kein', 2.08),
                       ('Kartoffelsalat!', 2.36)], {'Mayo'}),
    (R1, 'tante', 2.88, [('Mayo', 0.16), ('ist', 0.56), ('was', 0.72), ('für', 0.88), ('Leute,', 1.04), ('die', 1.33),
                         ('nicht', 1.44), ('kochen', 1.72), ('können!', 2.08)], {'kochen'}),
    (O2, 'oma', 2.72, [('In', 0.08), ('MEINEM', 0.32), ('Haus', 0.72), ('wird', 1.08), ('Mayo', 1.44),
                       ('gegessen!', 1.84)], {'MEINEM'}),
    (R2, 'tante', 2.40, [('Das', 0.08), ('Haus', 0.40), ('ist', 0.72), ('auch', 0.92), ('MEIN', 1.28),
                         ('Erbe!', 1.6)], {'Erbe!'}),
    (DUO, 'both', 2.08, [('KEVIN!', 0.08), ('Entscheide', 0.88), ('dich!', 1.52)], {'KEVIN!'}),
    (K2, 'kevin', 3.28, [('Ich…', 0.16), ('hab', 1.04), ('Nudelsalat', 1.52), ('mitgebracht.', 2.24)],
     {'Nudelsalat'}),
    (RAUS, 'both', 1.0, [('RAUS.', 0.24)], {'RAUS.'}),
    (REPLAY, 'oma', 2.2, [('Kartoffelsalat', 0.07), ('ohne', 1.04), ('Mayo', 1.36), ('ist', 1.76), ('kein–', 2.08)],
     set()),
]
SUB_COL = {'kevin': C('#ffb14a'), 'oma': C('#d9b0ff'), 'tante': C('#7fe08a'), 'both': C('#ff8f8f')}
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
    if FREEZE <= t < RAUS:  # freeze tint
        ctx.set_source_rgba(0.1, 0.15, 0.3, 0.18)
        ctx.paint()
    for ft, a in ((SLAM, 0.35), (O2 + 0.35, 0.5), (DUO, 0.45), (RAUS + 0.2, 0.4)):
        if ft <= t < ft + 0.1:
            ctx.set_source_rgba(1, 1, 1, a * (1 - (t - ft) / 0.1))
            ctx.paint()
    hook_text(ctx, t)
    round_card(ctx, t)
    question_card(ctx, t)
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
def jingle(dur, bpm=104, seed=0):
    """Cosy christmas muzak: plucked I-vi-IV-V + sleigh bells."""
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


def war_drums(dur, bpm=128):
    """Tense low toms on every beat, getting louder."""
    n = int(dur * SR)
    out = np.zeros(n + SR)
    beat = 60 / bpm
    tpos, i = 0.0, 0
    while tpos < dur:
        k = int(tpos * SR)
        m = int(0.3 * SR)
        tt = np.arange(m) / SR
        f = 90 - 40 * tt / 0.3
        hit = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 12) * (1.0 if i % 2 == 0 else 0.6)
        out[k:k + m] += hit * (0.5 + 0.5 * tpos / dur)
        tpos += beat
        i += 1
    return out[:n]


def thud():
    n = int(0.4 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 70 * t) * np.exp(-t * 9) + ZT.onepole(ZT.noise(n, 5), 600) * np.exp(-t * 25)) * 0.9


def tock():
    n = int(0.15 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * 520 * t) * np.exp(-t * 40) * 0.8 + ZT.onepole(ZT.noise(n, 9), 2000) * np.exp(-t * 60)


def bell(freq=1250):
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * freq * r * t) * a for r, a in ((1, 1), (2.76, 0.5), (5.4, 0.25)))
    return x * np.exp(-t * 4) * 0.4


def zap(seed):
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    buzz = np.sign(np.sin(2 * np.pi * (120 + 60 * np.sin(t * 90)) * t)) * 0.3
    return (ZT.onepole(ZT.noise(n, seed), 3000) * 1.2 + buzz) * np.exp(-t * 9)


def wind(dur):
    n = int(dur * SR)
    x = ZT.onepole(ZT.noise(n, 77), 500) * 2.0
    t = np.arange(n) / SR
    return x * (0.6 + 0.4 * np.sin(t * 1.3)) * np.minimum(1, t / 0.3)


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

    pans = {'kevin': 0.0, 'oma': -0.25, 'tante': 0.25}
    for vid, who, fn, start, cut in VOICES:
        v = ZT.decode(os.path.join(ASSETS, 'voice', fn))
        r = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2)) + 1e-6
        v = v * (0.2 / r)
        g = 1.0
        if cut:
            v = v[:int(cut * SR)]
            v = v * np.minimum(1, (len(v) - np.arange(len(v))) / (0.03 * SR))
            v = ZT.onepole(v, 900) * 1.6   # muffled through the window
            g = 0.55
        if vid in ('o3', 'r3', 'o4', 'r4'):
            g = 0.8
        put(v, start, g, pan=pans[who])

    def calm(t0, t1, g, seed=0):
        x = jingle(t1 - t0 + 0.05, seed=seed)
        x *= np.minimum(1, ((t1 - t0) - np.arange(len(x)) / SR) / 0.05).clip(0, 1)
        put(x, t0, g)
    calm(0.0, SH_WAR, 0.15)
    put(war_drums(FREEZE - SH_WAR), SH_WAR, 0.35)
    x = jingle(END - SH_OUT + 0.2, seed=3)
    put(ZT.onepole(x, 1200) * 1.3, SH_OUT, 0.13)
    put(wind(END - SH_OUT + 0.2), SH_OUT, 0.12)
    # sfx
    put(thud(), SLAM, 1.0)
    put(tock(), SLAM + 0.02, 0.5)
    put(ZT.whoosh(0.3), SH_OMA - 0.08, 0.3)
    put(ZT.whoosh(0.3), SH_TANTE - 0.08, 0.3)
    put(bell(), BELL, 0.6)
    put(bell(), BELL + 0.28, 0.6)
    for st in (O2, R2, DUO):
        put(tock(), st + 0.05, 0.7)
        put(thud(), st + 0.05, 0.35)
    for k, zt in enumerate(np.arange(O2 + 0.35, FREEZE - 0.3, 0.9)):
        put(zap(k + 40), zt, 0.25, pan=(-0.3 if k % 2 else 0.3))
    put(ZT.ding(1568), REVEAL + 0.05, 0.4)
    put(ZT.scratch(), FREEZE, 0.6)
    put(ZT.whoosh(0.45), RAUS + 0.25, 0.6)
    put(thud(), SH_OUT, 0.8)          # door slams
    put(ZT.ding(2093), BITE + 0.3, 0.25)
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
