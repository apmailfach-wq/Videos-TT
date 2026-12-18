"""BESCHERUNG – VOR ODER NACH DEM ESSEN? – Familien-Serie Folge 3 (~26 s, 9:16).

Heiligabend, 17:59. Kevin: "Ist schon Bescherung?" – Oma: "Erst wird gegessen, dann gibt's Geschenke!" –
Tante: "Der Junge wartet seit sechs Stunden!" – "Die Gans wird kalt!" (Thermometer fällt, Eiszapfen) –
"Die Gans war eh zu trocken!" Während die beiden streiten, verschwindet Kevin: Papier reißt, Fetzen fliegen,
der Geschenkeberg schrumpft. Schnitt zum Baum: alles ausgepackt. "Oma… ich hab dir Essig und Öl geschenkt."
– "RAUS." Draußen packt Kevin sein letztes Geschenk aus: Nudelsalat. VOR oder NACH dem Essen?

python3 render.py                     # -> ../../bescherung.mp4
SAFE=1 python3 render.py preview 1 7  # stills -> build/bescherung/stills/
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'familie'))
import fam  # noqa: E402
from fam import (C, OUT, upright, fs, src, ell, rrect, poly, text, shadow, figure, clamp, lerp, ss, eo,  # noqa: E402
                 back_out, blink, Cam, W, H, SR, ZT, cairo, TAU)

# ------------------------------------------------------------------ timeline
K1 = 0.35            # "Ist schon Bescherung?"                  (-> 1.79)
SH_OMA = 1.95
O1 = 2.00            # "Erst wird gegessen, dann gibt's Geschenke!"  (-> 5.12)
SH_TANTE = 5.25
R1 = 5.30            # "Der Junge wartet seit sechs Stunden!"   (-> 8.02)
SH_WAR = 8.15
SNEAK = 8.40         # Kevin ducks away under the table
O2 = 8.75            # "Die Gans wird kalt!"                     (-> 10.75)
RIP0 = 9.40          # paper ripping off-screen
R2 = 10.95           # "Die Gans war eh zu trocken!"             (-> 13.27)
RIP1 = 13.30
NOTICE = 13.45       # silence, both look at the empty chair
SH_TREE = 14.15
K2 = 14.35           # "Oma… ich hab dir Essig und Öl geschenkt."  (Essig 16.47 -> 18.03)
GIFT_UP = 16.35
SH_STARE = 18.15
RAUS = 18.85         # both: "RAUS."  (-> 19.95)
SH_EXIT = 20.10
SH_OUT = 20.85
REPLAY = 21.35       # muffled "Die Gans wird kalt!"
CARD = 22.20
UNWRAP = 23.10
END = 26.20

VOICES = [('k1', 'kevin', 'k1.mp3', K1, None), ('o1', 'oma', 'o1.mp3', O1, None),
          ('r1', 'tante', 'r1.mp3', R1, None), ('o2', 'oma', 'o2.mp3', O2, None),
          ('r2', 'tante', 'r2.mp3', R2, None), ('k2', 'kevin', 'k2.mp3', K2, None),
          ('o_raus', 'oma', 'o_raus.mp3', RAUS, None), ('r_raus', 'tante', 'r_raus.mp3', RAUS + 0.02, None),
          ('o2_muff', 'oma', 'o2.mp3', REPLAY, None)]

SUB_LINES = [
    (K1, 'kevin', 1.44, [('Ist', 0.08), ('schon', 0.28), ('Bescherung?', 0.6)], {'Bescherung?'}),
    (O1, 'oma', 3.12, [('Erst', 0.08), ('wird', 0.44), ('gegessen,', 0.64), ('dann', 1.56), ("gibt's", 1.92),
                       ('Geschenke!', 2.24)], {'gegessen,'}),
    (R1, 'tante', 2.72, [('Der', 0.08), ('Junge', 0.32), ('wartet', 0.64), ('seit', 1.0), ('sechs', 1.28),
                         ('Stunden!', 1.68)], {'Stunden!'}),
    (O2, 'oma', 2.0, [('Die', 0.08), ('Gans', 0.4), ('wird', 0.76), ('kalt!', 1.12)], {'kalt!'}),
    (R2, 'tante', 2.32, [('Die', 0.08), ('Gans', 0.32), ('war', 0.64), ('eh', 0.96), ('zu', 1.2),
                         ('trocken!', 1.4)], {'trocken!'}),
    (K2, 'kevin', 3.68, [('Oma…', 0.24), ('ich', 1.28), ('hab', 1.56), ('dir', 1.84), ('Essig', 2.12), ('und', 2.52),
                         ('Öl', 2.68), ('geschenkt.', 2.88)], {'Essig', 'Öl'}),
    (RAUS, 'both', 1.0, [('RAUS.', 0.24)], {'RAUS.'}),
    (REPLAY, 'oma', 2.0, [('Die', 0.08), ('Gans', 0.4), ('wird', 0.76), ('kalt!', 1.12)], set()),
]

fam.setup('bescherung', VOICES, SUB_LINES)
mouth, talking = fam.mouth, fam.talking
OMA_X, TANTE_X, KEV_X, TABLE_Y, HEAD_Y = fam.OMA_X, fam.TANTE_X, fam.KEV_X, fam.TABLE_Y, fam.HEAD_Y
KEVIN = fam.ks.KEVIN
RIPS = list(np.arange(RIP0, RIP1, 0.55))
PILE_X = 520


def war(t):
    return clamp(0.5 * ss(SH_WAR, O2, t) + 0.5 * ss(R2 + 0.3, R2 + 0.6, t)) * (1 - ss(RIP1, NOTICE, t))


def frost(t):
    return clamp(0.5 * ss(O2 + 0.3, O2 + 1.8, t) + 0.5 * ss(R2, R2 + 2.0, t))


# ------------------------------------------------------------------ props
def gans(c, t, fr=0.0):
    rrect(c, -230, -40, 460, 46, 22)
    fs(c, C('#fbfbfb'), 5)
    ell(c, 0, -110, 175, 95)
    fs(c, fam.mix(C('#b8682e'), C('#cfe8ff'), 0.55 * fr), 6)
    ell(c, -50, -150, 60, 22)
    src(c, (1, 1, 1, 0.35))
    c.fill()
    for sx in (-1, 1):  # drumsticks with paper frills
        c.save()
        c.translate(sx * 150, -120)
        c.rotate(sx * -0.5)
        ell(c, 0, 0, 55, 38)
        fs(c, fam.mix(C('#a75a26'), C('#cfe8ff'), 0.55 * fr), 5)
        rrect(c, sx * 40, -10, sx * 50, 20, 6)
        fs(c, C('#f3e3b0'), 4)
        poly(c, [(sx * 88, -18), (sx * 112, -26), (sx * 106, 0), (sx * 112, 26), (sx * 88, 18)])
        fs(c, C('#ffffff'), 3)
        c.restore()
    if fr < 0.3:  # steam
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in (-60, 10, 80):
            c.move_to(k, -215)
            for j in range(1, 4):
                c.line_to(k + 10 * math.sin(t * 5 + k + j), -215 - j * 14)
            src(c, (1, 1, 1, 0.6 * (1 - fr / 0.3)))
            c.set_line_width(8)
            c.stroke()
    if fr > 0.05:  # icicles + frost sparkle
        for k in range(7):
            x = -190 + k * 63
            ln = (25 + 20 * ((k * 37) % 3)) * fr
            poly(c, [(x - 10, 2), (x + 10, 2), (x, 2 + ln)])
            fs(c, C('#dff2ff'), 3)
        for k in range(6):
            ph = (t * 2 + k * 0.33) % 1.0
            x, y = -140 + k * 55, -170 + 30 * math.sin(k * 2.1)
            a = fr * math.sin(ph * math.pi)
            c.move_to(x - 12, y)
            c.line_to(x + 12, y)
            c.move_to(x, y - 12)
            c.line_to(x, y + 12)
            src(c, (1, 1, 1, a))
            c.set_line_width(4)
            c.stroke()
    # thermometer flag
    temp = round(68 - 64 * fr)
    rrect(c, 96, -330, 8, 150, 3)
    fs(c, C('#c9ced6'), 3)
    rrect(c, 104, -330, 150, 66, 14)
    col = C('#e5484d') if fr < 0.4 else (C('#ff9f1c') if fr < 0.75 else C('#4cc9f0'))
    fs(c, col, 4)
    text(c, f'{temp}°C', 179, -283, 40, C('#ffffff'), outline=OUT, ow=6)


def wall_clock(c, x, y, t):
    ell(c, x, y, 78, 78)
    fs(c, C('#fbf6ea'), 6)
    for k in range(12):
        a = k / 12 * TAU
        c.move_to(x + math.cos(a) * 60, y + math.sin(a) * 60)
        c.line_to(x + math.cos(a) * 68, y + math.sin(a) * 68)
    src(c, OUT)
    c.set_line_width(4)
    c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    hang = -math.pi / 2 + (5 + 59 / 60) / 12 * TAU       # 17:59 hour hand
    mang = -math.pi / 2 + 59 / 60 * TAU + 0.02 * math.sin(t * 25) * (t > SH_WAR)
    sang = -math.pi / 2 + (int(t * 2) % 60) / 60 * TAU
    for ang, ln, lw, col in ((hang, 36, 9, OUT), (mang, 55, 6, OUT), (sang, 58, 3, C('#e5484d'))):
        c.move_to(x, y)
        c.line_to(x + math.cos(ang) * ln, y + math.sin(ang) * ln)
        src(c, col)
        c.set_line_width(lw)
        c.stroke()


GIFT_COLS = [('#e5484d', '#ffd23f'), ('#3d7dd8', '#fbfbfb'), ('#2fae7a', '#e5484d'), ('#7d4fd9', '#ffd23f'),
             ('#ff9f1c', '#3d7dd8'), ('#e36fa5', '#fbfbfb')]


def gift_pile(c, t):
    left = 6 - sum(1 for r in RIPS if t >= r + 0.2)
    spots = [(-90, 0, 150, 120), (60, 0, 140, 140), (-20, -120, 160, 100), (-80, -220, 110, 90),
             (50, -140, 100, 100), (-10, -310, 90, 80)]
    for k in range(left):
        dx, dy, w, h = spots[k]
        c.save()
        c.translate(PILE_X + dx, dy - 265 if k else -265)
        c.translate(0, 0)
        fam.wrapped_gift(c, w, h, *GIFT_COLS[k])
        c.restore()


def paper_bits(c, t):
    """Torn wrapping paper flying out from behind the pile."""
    if not RIP0 <= t < RIP1 + 1.2:
        return
    for i in range(int((RIP1 - RIP0) / 0.09)):
        ts = RIP0 + i * 0.09
        lt = t - ts
        if not 0 <= lt < 1.1:
            continue
        rnd = random.Random(i * 7 + 3)
        vx, vy = rnd.uniform(-650, 250), rnd.uniform(-1300, -800)
        x = PILE_X + vx * lt
        y = -420 + vy * lt + 1500 * lt * lt
        c.save()
        c.translate(x, y)
        c.rotate(lt * rnd.uniform(-9, 9))
        col = GIFT_COLS[i % 6][0] if i % 3 else GIFT_COLS[i % 6][1]
        poly(c, [(-24, -16), (20, -20), (26, 12), (-6, 20), (-22, 10)])
        fs(c, C(col), 3)
        c.restore()


def bottle_gift(c):
    c.save()
    c.translate(0, -40)
    rrect(c, -34, -90, 68, 150, 18)
    fs(c, C('#c9e3a0'), 5)
    rrect(c, -12, -140, 24, 55, 6)
    fs(c, C('#c9e3a0'), 5)
    rrect(c, -30, -50, 60, 56, 8)
    fs(c, C('#ffffff'), 3)
    text(c, 'ESSIG', 0, -26, 17, C('#1f6a44'))
    text(c, '& ÖL', 0, -4, 17, C('#1f6a44'))
    for sx in (-1, 1):
        ell(c, sx * 26, -142, 26, 14)
        fs(c, C('#e5484d'), 4)
    c.restore()


def bobble_hat(ctx, cx, cy, rx, ry, lw):
    ctx.new_path()
    ctx.move_to(cx - rx * 1.0, cy - ry * 0.45)
    ctx.curve_to(cx - rx * 0.9, cy - ry * 1.55, cx + rx * 0.9, cy - ry * 1.55, cx + rx * 1.0, cy - ry * 0.45)
    ctx.close_path()
    fs(ctx, C('#e5484d'), lw)
    rrect(ctx, cx - rx * 1.05, cy - ry * 0.62, rx * 2.1, ry * 0.3, 12)
    fs(ctx, C('#fbfbfb'), lw)
    ell(ctx, cx, cy - ry * 1.35, rx * 0.3, rx * 0.3)
    fs(ctx, C('#fbfbfb'), lw)


def kevin_hat(ctx, t, x, y=0, **kw):
    kw.setdefault('blink', blink(t, 0.3))
    if 'mouth' not in kw:
        kw['mouth'] = mouth('kevin', t)
    figure(ctx, KEVIN, x, y, 1.0, head_extra=bobble_hat, **kw)


# ------------------------------------------------------------------ table scene
def women_kw(t):
    w = war(t)
    shake = math.sin(t * 16)
    fist = (lerp(30, 130 + 12 * shake, w), lerp(60, 70, w))
    idle = 'smirk' if w < 0.3 else 'shout'
    o = dict(lean=8 * w, arm_f=fist, expr='shout' if talking('oma', t) else idle, head_extra=fam.anger_mark(w),
             brow_extra=14 if talking('oma', t) else 0)
    r = dict(lean=8 * w, arm_f=(fist[0] + 6 * math.sin(t * 15), fist[1]),
             expr='shout' if talking('tante', t) else idle, head_extra=fam.anger_mark(w),
             brow_extra=14 if talking('tante', t) else 0)
    if O1 <= t < O1 + 3.2:   # Oma points at the goose
        o.update(arm_f=(95, 10), hand_f='point')
    if R2 + 1.2 <= t < R2 + 2.4:   # Oma gasps at the insult
        o.update(expr='shock', head_extra=fam.anger_mark(1.0))
    if NOTICE <= t < SH_TREE:
        for d in (o, r):
            d.update(expr='surprised', arm_f=(30, 60), lean=0, look=(0.9, 0.2), head_extra=None, brow_extra=0)
        o['look'] = (0.9, 0.3)
        r['look'] = (-0.9, 0.3)
    if t >= SH_STARE:
        for d in (o, r):
            d.update(expr='bored', arm_f=(30, 60), lean=0, look=(0.9, 0.0), head_extra=None, brow_extra=0)
        r.update(face=1)
    if t >= RAUS:
        o.update(arm_f=(110, 5), hand_f='point')
        r.update(arm_f=(100, 5), hand_f='point')
    return o, r


def kevin_kw(t):
    duck = 480 * ss(SNEAK, SNEAK + 0.5, t)
    kw = dict(arm_b=(20, 60), sweat_amt=0.0)
    if t < SH_OMA:
        hop = abs(math.sin(t * 9)) * 30
        kw.update(expr='grin', look=(0.9, -0.1), arm_f=(150 + 15 * math.sin(t * 18), 30), hand_f='open',
                  arm_b=(150 - 15 * math.sin(t * 18), 30))
        return duck - hop, kw
    if t < R1 - 0.2:
        kw.update(expr='nervous', look=(-0.7, 0.0), arm_f=(25, 70))
    else:
        kw.update(expr='smirk', look=(0.8, 0.0), arm_f=(25, 70))
    return duck, kw


def room(c, t, wob=0.0):
    fam.room_back(c, t, wob)
    wall_clock(c, -330, -870, t)
    gift_pile(c, t)


def table_scene(F, cam, t, bg_blur=0.9):
    w = war(t)
    F.draw(cam, lambda c: room(c, t, 0.05 * w * math.sin(t * 19)))
    F.blur(bg_blur)
    okw, rkw = women_kw(t)
    duck, kkw = kevin_kw(t)

    def draw(c):
        fam.oma(c, t, **okw)
        fam.tante(c, t, **rkw)
        if duck < 470:
            fam.kevin(c, t, KEV_X, y=duck, **kkw)
        fam.table_front(c, t)
        c.save()
        c.translate(0, TABLE_Y + 8)
        gans(c, t, frost(t))
        c.restore()
        fam.bolt(c, OMA_X + 70, HEAD_Y, TANTE_X - 70, HEAD_Y, t, ss(R2 + 0.4, R2 + 0.6, t) * (1 - ss(RIP1 - 0.1, RIP1, t)))
        paper_bits(c, t)
    F.hero(cam, draw, ga=0.0)
    if NOTICE + 0.15 <= t < SH_TREE:
        a = clamp((t - NOTICE - 0.15) / 0.12)
        for x in (OMA_X + 40, TANTE_X - 40):
            sx, sy = cam.to_screen(x, HEAD_Y - 230)
            fam.bubble(F.ctx, sx, sy, '?', a=a, size=70, w=110)


def shot_wide(F, t):
    table_scene(F, Cam(0, -430, 0.95), t)


def shot_oma(F, t):
    table_scene(F, Cam(-230, -470, lerp(1.22, 1.28, clamp((t - SH_OMA) / 3.2))), t, bg_blur=1.6)


def shot_tante(F, t):
    table_scene(F, Cam(230, -470, lerp(1.22, 1.28, clamp((t - SH_TANTE) / 2.8))), t, bg_blur=1.6)


# ------------------------------------------------------------------ tree corner
def paper_mountain(c, t):
    rnd = random.Random(11)
    for k in range(26):
        x = rnd.uniform(-330, 330)
        y = -rnd.uniform(0, 170) * (1 - abs(x) / 420)
        col = GIFT_COLS[k % 6][k % 2]
        c.save()
        c.translate(x, y)
        c.rotate(rnd.uniform(-1, 1))
        poly(c, [(-50, -30), (40, -42), (56, 18), (-10, 40), (-46, 20)])
        fs(c, C(col), 4)
        c.restore()
    for x, w, h, col in ((-250, 130, 90, '#3d7dd8'), (240, 150, 70, '#2fae7a')):  # open boxes
        rrect(c, x - w / 2, -h, w, h, 6)
        fs(c, C(col), 5)
        poly(c, [(x - w / 2, -h), (x - w / 2 - 40, -h - 50), (x - w / 2 + 20, -h - 40)])
        fs(c, C(col), 4)


def shot_tree(F, t, exit_=False):
    cam = Cam(560, -450, 0.95)
    F.draw(cam, lambda c: (fam.room_back(c, t), wall_clock(c, -330, -870, t)))
    F.blur(1.0)
    kx = 520.0
    if exit_:
        kx = 520 + 1300 * eo(clamp((t - SH_EXIT - 0.1) / 0.5))
    up = back_out(clamp((t - GIFT_UP) / 0.3))
    kw = dict(expr='nervous' if t < GIFT_UP else 'grin', look=(-0.6, 0.0),
              arm_f=(lerp(30, 120, up), lerp(70, 40, up)), arm_b=(20, 60),
              hold_f=upright(bottle_gift) if up > 0 else None)
    if exit_:
        kw.update(expr='panic', arm_f=(160, 20), arm_b=(160, 20), hold_f=None)

    def draw(c):
        shadow(c, kx, 4, 150)
        kevin_hat(c, t, kx, face=-1 if not exit_ else 1, **kw)
        c.save()
        c.translate(520, 6)
        paper_mountain(c, t)
        c.restore()
    F.hero(cam, draw, ga=0.0)
    if not exit_ and t - SH_TREE < 0.12:
        F.ctx.set_source_rgba(1, 1, 1, 0.4 * (1 - (t - SH_TREE) / 0.12))
        F.ctx.paint()


# ------------------------------------------------------------------ outside
WIN = (-20, -860, 480, 500)


def shot_out(F, t):
    cam = Cam(0, -600, 0.84)
    F.draw(cam, lambda c: fam.house_ext(c, t))
    F.blur(0.5)
    x0, y0, ww, hh = WIN

    def interior(c):
        c.save()
        c.translate(x0 + ww / 2, y0 + hh + 40)
        c.scale(0.5, 0.5)
        shake = math.sin(t * 16)
        figure(c, fam.OMA, -330, 0, 1.0, face=1, expr='shout', mouth=mouth('oma', t), look=(0.8, 0),
               arm_f=(130 + 12 * shake, 70), arm_b=(20, 60), lean=10, blink=0.0)
        figure(c, fam.TANTE, 330, 0, 1.0, face=-1, expr='shout', mouth=0.5 + 0.4 * math.sin(t * 11),
               look=(0.8, 0), arm_f=(130 - 12 * shake, 70), arm_b=(20, 60), lean=10, blink=0.0)
        fam.bolt(c, -260, HEAD_Y, 260, HEAD_Y, t, 1.0, seed=5)
        rrect(c, -700, TABLE_Y - 30, 1400, 400, 10)
        fs(c, C('#fbfbfb'), 8)
        c.save()
        c.translate(0, TABLE_Y + 8)
        gans(c, t, 1.0)
        c.restore()
        c.restore()
    lt = t - SH_OUT
    ky = -40 * math.sin(clamp(lt / 0.25) * math.pi) if lt < 0.25 else 0.0
    kx = -300.0
    up = back_out(clamp((t - UNWRAP) / 0.3))
    hold = upright(lambda cc: (cc.translate(0, 30), fam.ks.bowl(cc, 'nudel', 0.55))) if up > 0 else \
        upright(lambda cc: fam.wrapped_gift(cc, 120, 100, '#e36fa5', '#fbfbfb'))

    def draw(c):
        fam.window(c, x0, y0, ww, hh, t, inside=interior)
        shadow(c, kx, 4, 170)
        for k, (dx, w, h) in enumerate(((-150, 120, 90), (130, 110, 120), (-60, 90, 70))):
            c.save()
            c.translate(kx + dx, 0)
            fam.wrapped_gift(c, w, h, *GIFT_COLS[k + 1])
            c.restore()
        kevin_hat(c, t, kx, y=ky, expr='grin' if t > UNWRAP else 'smirk', mouth=0.3 if t > UNWRAP + 0.1 else 0.0,
                  look=(0.2, -0.2), arm_f=(lerp(60, 120, up), lerp(70, 40, up)), arm_b=(20, 60), hold_f=hold)
        fam.snowfall(c, t, 0)
    F.hero(cam, draw, ga=0.0)
    if UNWRAP <= t < UNWRAP + 0.5:
        sx, sy = cam.to_screen(kx + 120, -760)
        fam.radial_lines(F.ctx, sx, sy, 1 - (t - UNWRAP) / 0.5, t, col=(1, 0.9, 0.4))
    if lt < 0.12:
        F.ctx.set_source_rgba(1, 1, 1, 0.5 * (1 - lt / 0.12))
        F.ctx.paint()


SHOTS = [(0.0, shot_wide), (SH_OMA, shot_oma), (SH_TANTE, shot_tante), (SH_WAR, shot_wide),
         (SH_TREE, shot_tree), (SH_STARE, shot_wide), (SH_EXIT, lambda F, t: shot_tree(F, t, exit_=True)),
         (SH_OUT, shot_out)]


def post(F, t):
    ctx = F.ctx
    ctx.save()
    ctx.identity_matrix()
    fam.vignette(ctx)
    if SH_STARE <= t < RAUS:
        ctx.set_source_rgba(0.1, 0.15, 0.3, 0.18)
        ctx.paint()
    for ft, a in ((R2 + 0.45, 0.5), (RAUS + 0.2, 0.4)):
        fam.flash(ctx, t, ft, a)
    fam.hook_text(ctx, t, 'Heiligabend, 17:59 Uhr:')
    fam.question_card(ctx, t, CARD, 'VORHER', C('#ffd23f'), C('#3a2a0a'),
                      'NACHHER', C('#7fb8ff'), C('#0f2a4d'), size=44, head='Bescherung bei dir:')
    fam.subtitles(ctx, t)
    fam.safe_overlay(ctx)
    ctx.restore()
    fam.grain(F, t)


# ------------------------------------------------------------------ audio
def tiktak(dur, bpm=120):
    n = int(dur * SR)
    out = np.zeros(n + SR)
    step = 60 / bpm
    k = 0
    while k * step < dur:
        x = fam.tick() * (1.0 if k % 2 == 0 else 0.7)
        if k % 2:
            x = ZT.onepole(x, 1200) * 2
        i = int(k * step * SR)
        out[i:i + len(x)] += x
        k += 1
    return out[:n]


def freeze_snd():
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * t) * 0.15 for f in (2093, 2637, 3136)) * np.exp(-t * 2) * \
        (0.5 + 0.5 * np.sin(2 * np.pi * 7 * t))


def build_audio(path):
    n = int((END + 0.2) * SR)
    mixb = np.zeros((n, 2))
    put = fam.put_into(mixb, n)
    fam.voices_into(put)
    fam.calm(put, 0.0, SH_WAR, 0.15)
    put(tiktak(RIP1 - SH_WAR), SH_WAR, 0.35)
    put(fam.war_drums(RIP1 - R2, bpm=140), R2, 0.25)
    fam.calm(put, SH_TREE, SH_STARE, 0.08, seed=2)
    x = fam.jingle(END - SH_OUT + 0.2, seed=3)
    put(ZT.onepole(x, 1200) * 1.3, SH_OUT, 0.12)
    put(fam.wind(END - SH_OUT + 0.2), SH_OUT, 0.10)
    put(ZT.whoosh(0.3), SH_OMA - 0.08, 0.3)
    put(ZT.whoosh(0.3), SH_TANTE - 0.08, 0.3)
    put(ZT.whoosh(0.35), SNEAK, 0.35)
    put(freeze_snd(), O2 + 0.4, 0.35)
    for k, r in enumerate(RIPS):
        put(fam.rip(k + 20), r, 0.5, pan=0.5)
    put(fam.zap(41), R2 + 0.45, 0.3)
    put(fam.zap(42), R2 + 1.4, 0.25)
    put(ZT.scratch(), RIP1 + 0.05, 0.4)
    put(ZT.whoosh(0.3), SH_TREE - 0.08, 0.35)
    put(ZT.ding(1568), GIFT_UP + 0.05, 0.4)
    put(ZT.scratch(), SH_STARE, 0.4)
    put(ZT.whoosh(0.45), SH_EXIT + 0.1, 0.6)
    put(fam.thud(), SH_OUT, 0.8)
    put(ZT.ding(2093), UNWRAP + 0.05, 0.45)
    put(ZT.ding(2637), UNWRAP + 0.2, 0.35)
    return fam.write_wav(mixb, path)


if __name__ == '__main__':
    fam.run(SHOTS, post, build_audio, END)
