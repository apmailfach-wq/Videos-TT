"""DAS WANDERGESCHENK – Familien-Serie Folge 4 (~29.7 s, 9:16).

Bescherung. Die Tante packt Kevins Geschenk aus: ein hässlicher Porzellan-Engel. "DEN hab ICH dir letztes Jahr
geschenkt!" – "Weil er dir SO gut gefallen hat!" – Oma dreht ihn um: Preisschild "KARSTADT 1987" –
"Moment… das ist MEIN Engel!" – "…ich hab ihn auch nur weitergeschenkt." Rückblende in Sepia: 1987 → 2024,
der Engel wandert hin und her und geht dabei kaputt. Alle nicken. "…Onkel Ralf hatte noch keinen." Gemeinsam
einpacken, "RAUS.", Kevin bringt ihn rüber – Onkel Ralf packt aus und sofort wieder ein: "Für Oma ❤️".
Frage: Weiterverschenken – OKAY oder NO-GO?

python3 render.py                       # -> ../../wandergeschenk.mp4 + -ohne-musik.mp4 + -nur-stimmen.mp4
python3 render.py extras                # nur die Zusatzfassungen neu muxen (ohne neu zu rendern)
SAFE=1 python3 render.py preview 1 7    # stills -> build/wandergeschenk/stills/
"""
import math
import os
import random
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'familie'))
import fam  # noqa: E402
from fam import (C, OUT, upright, fs, src, ell, rrect, poly, text, shadow, figure, clamp, lerp, ss, eo,  # noqa: E402
                 back_out, blink, Cam, W, H, SR, ZT, cairo, TAU)

# ------------------------------------------------------------------ timeline
RIP = 0.12           # paper rips, angel pops up
REVEAL = 0.30
T1 = 0.50            # Tante: "DEN hab ICH dir letztes Jahr geschenkt!"   (-> 2.90)
K1 = 2.00            # Kevin: "Weil er dir SO gut gefallen hat!"           (words 3.04 -> 5.36)
SH_OMA = 5.45
O1 = 5.50            # Oma: "Moment… das ist MEIN Engel!"                  (-> 8.62)
TURN = 5.55          # Oma turns the angel upside down
SH_DETAIL = 6.00     # controlled close-up: price sticker
SH_BACK = 7.55
SH_WAR = 8.75
T2 = 9.00            # Tante: "…ich hab ihn auch nur weitergeschenkt."     (-> 11.56)
FLASH = 11.75        # sepia flashback, 6 steps
STEP = 0.90
NOW = FLASH + 6 * STEP   # 17.15
NODS = (17.50, 17.75, 18.00)
SH_WHISPER = 18.20
O2 = 18.30           # Oma: "…Onkel Ralf hatte noch keinen."               (-> 20.38)
WRAP = 20.50
TAG = 21.55
RAUS = 22.10         # both: "RAUS."                                       (-> 23.27)
SH_OUT = 23.45
TOSS = 24.45
UNBOX = 24.95
REWRAP = 25.55
NEWTAG = 26.05
CARD = 26.75
END = 29.70

VOICES = [('t1', 'tante', 't1.mp3', T1, None), ('k1', 'kevin', 'k1.mp3', K1, None),
          ('o1', 'oma', 'o1.mp3', O1, None), ('t2', 'tante', 't2.mp3', T2, None),
          ('o2', 'oma', 'o2.mp3', O2, None),
          ('o_raus', 'oma', 'o_raus.mp3', RAUS, None), ('r_raus', 'tante', 'r_raus.mp3', RAUS + 0.02, None)]

SUB_LINES = [
    (T1, 'tante', 2.4, [('DEN', 0.08), ('hab', 0.32), ('ICH', 0.48), ('dir', 0.68), ('letztes', 0.88),
                        ('Jahr', 1.32), ('geschenkt!', 1.56)], {'DEN', 'ICH'}),
    (K1, 'kevin', 3.36, [('Weil', 1.04), ('er', 1.28), ('dir', 1.48), ('SO', 1.76), ('gut', 2.08),
                         ('gefallen', 2.32), ('hat!', 2.88)], {'SO'}),
    (O1, 'oma', 3.12, [('Moment…', 0.24), ('das', 1.48), ('ist', 1.72), ('MEIN', 2.0), ('Engel!', 2.4)],
     {'MEIN', 'Engel!'}),
    (T2, 'tante', 2.56, [('…ich', 0.24), ('hab', 0.56), ('ihn', 0.76), ('auch', 0.96), ('nur', 1.2),
                         ('weitergeschenkt.', 1.4)], {'weitergeschenkt.'}),
    (O2, 'oma', 2.08, [('…Onkel', 0.08), ('Ralf', 0.52), ('hatte', 0.88), ('noch', 1.24), ('keinen.', 1.44)],
     {'Ralf'}),
    (RAUS, 'both', 1.0, [('RAUS.', 0.24)], {'RAUS.'}),
]

fam.setup('wandergeschenk', VOICES, SUB_LINES)
mouth, talking = fam.mouth, fam.talking
OMA_X, TANTE_X, KEV_X, TABLE_Y, HEAD_Y = fam.OMA_X, fam.TANTE_X, fam.KEV_X, fam.TABLE_Y, fam.HEAD_Y
KEVIN, OMA, TANTE = fam.ks.KEVIN, fam.OMA, fam.TANTE

# who gives / who gets, damage stage after the step, pass counter
STEPS = [(1987, 'oma', 'tante', 0, 1), (1993, 'tante', 'oma', 1, 5), (2002, 'oma', 'tante', 2, 10),
         (2011, 'tante', 'oma', 3, 15), (2019, 'oma', 'tante', 4, 20), (2024, 'tante', 'kevin', 5, 23)]
PAPERS = [('#d94f4f', '#ffd23f'), ('#3d7dd8', '#fbfbfb'), ('#2fae7a', '#e5484d'), ('#7d4fd9', '#ffd23f'),
          ('#ff9f1c', '#3d7dd8'), ('#e36fa5', '#fbfbfb')]


def war(t):
    return ss(SH_WAR, SH_WAR + 0.3, t) * (1 - ss(T2 + 0.4, T2 + 0.8, t))


# ------------------------------------------------------------------ the angel
def angel(c, stage=5, s=1.0):
    """Kitschy porcelain angel, origin = bottom centre of the base. stage 0 (new) .. 5 (wrecked)."""
    c.save()
    c.scale(s, s)
    # wings (behind)
    for sx in (-1, 1):
        if stage >= 5 and sx > 0:      # right wing tip chipped off
            c.save()
            c.translate(sx * 40, -112)
            c.rotate(sx * 0.5)
            poly(c, [(0, -38), (30, -30), (22, -6), (36, 8), (6, 34), (-6, 10)])
            fs(c, C('#f4f1ff'), 4)
            c.restore()
            continue
        c.save()
        c.translate(sx * 40, -112)
        c.rotate(sx * 0.5)
        ell(c, sx * 10, 0, 36, 52)
        fs(c, C('#f4f1ff'), 4)
        for k in (-1, 0, 1):
            c.move_to(sx * 4, k * 16)
            c.line_to(sx * 30, k * 20 - 4)
        src(c, (0.6, 0.6, 0.75, 0.7))
        c.set_line_width(3)
        c.stroke()
        c.restore()
    if stage >= 1:  # tesa strip over the left wing
        c.save()
        c.translate(-52, -116)
        c.rotate(-0.7)
        rrect(c, -30, -9, 60, 18, 3)
        fs(c, (0.95, 0.92, 0.75, 0.75), 2)
        c.restore()
    # base
    ell(c, 0, -6, 50, 14)
    fs(c, C('#e8d9a8'), 4)
    # robe (pink with gold trim)
    c.new_path()
    c.move_to(-46, -10)
    c.curve_to(-40, -60, -26, -100, -18, -118)
    c.line_to(18, -118)
    c.curve_to(26, -100, 40, -60, 46, -10)
    c.curve_to(20, -2, -20, -2, -46, -10)
    c.close_path()
    fs(c, C('#f2a7c8'), 5)
    c.move_to(-44, -16)
    c.curve_to(-20, -8, 20, -8, 44, -16)
    src(c, C('#e0b23a'))
    c.set_line_width(6)
    c.stroke()
    # little arms + hymn book
    rrect(c, -22, -92, 44, 26, 5)
    fs(c, C('#c9302c'), 4)
    if stage >= 4:  # plaster on the robe
        c.save()
        c.translate(18, -48)
        c.rotate(0.6)
        rrect(c, -20, -8, 40, 16, 6)
        fs(c, C('#e8b98c'), 3)
        c.restore()
    # head (glued on crooked from stage 3)
    c.save()
    c.translate(0, -122)
    if stage >= 3:
        c.rotate(0.32)
    if stage >= 3:  # glue blob
        ell(c, 0, 0, 18, 7)
        fs(c, (1, 1, 0.85, 0.9), 2)
    ell(c, 0, -22, 25, 25)
    fs(c, C('#fbe0cf'), 4)
    for k in range(5):  # blonde curls
        ell(c, -20 + k * 10, -44 + 4 * math.sin(k * 2), 9, 9)
        fs(c, C('#f0c94a'), 3)
    # odd, slightly creepy face: one eye bigger
    ell(c, -9, -22, 5, 5)
    src(c, OUT)
    c.fill()
    ell(c, 9, -23, 7.5, 7.5)
    src(c, OUT)
    c.fill()
    ell(c, 10.5, -25, 2.2, 2.2)
    src(c, (1, 1, 1, 1))
    c.fill()
    for sx in (-1, 1):
        ell(c, sx * 15, -13, 5, 3.5)
        src(c, (1, 0.45, 0.55, 0.8))
        c.fill()
    c.arc(0, -14, 7, 0.2, math.pi - 0.2)
    src(c, OUT)
    c.set_line_width(2.5)
    c.stroke()
    # halo
    c.save()
    c.translate(0, -56)
    if stage >= 2:
        c.rotate(-0.45)
    c.new_path()
    if stage >= 2:   # bent halo
        c.move_to(-24, 0)
        c.curve_to(-24, -12, 6, -14, 10, -6)
        c.line_to(24, -10)
        c.curve_to(26, 6, -20, 10, -24, 0)
        c.close_path()
    else:
        c.save()
        c.scale(1, 0.32)
        c.arc(0, 0, 26, 0, TAU)
        c.restore()
    src(c, OUT)
    c.set_line_width(12)
    c.stroke_preserve()
    src(c, C('#ffd23f'))
    c.set_line_width(6)
    c.stroke()
    c.restore()
    c.restore()
    if stage == 0:   # brand-new sparkle
        for x, y in ((-60, -150), (58, -60)):
            c.move_to(x - 12, y)
            c.line_to(x + 12, y)
            c.move_to(x, y - 12)
            c.line_to(x, y + 12)
        src(c, (1, 1, 1, 0.9))
        c.set_line_width(4)
        c.stroke()
    c.restore()


def held_angel(stage=5, rot=0.0, s=1.0):
    def f(c):
        c.rotate(rot)
        c.translate(0, lerp(40, 190, rot / math.pi) * s)   # upside down: held by the head, base on top
        angel(c, stage, s)
    return upright(f)


def package(c, w, h, col, rib, tag=None):
    fam.wrapped_gift(c, w, h, col, rib)
    if tag:
        c.save()
        c.translate(w / 2 - 10, -h * 0.55)
        c.rotate(0.25)
        rrect(c, 0, -26, 150, 52, 10)
        fs(c, C('#fffdf3'), 4)
        text(c, tag, 75, 10, 26, C('#c9302c'))
        c.restore()


def held_package(w=150, h=130, col='#d94f4f', rib='#ffd23f'):
    return upright(lambda c: (c.translate(0, 50), package(c, w, h, col, rib)))


def nod(t, t0):
    return math.sin(math.pi * clamp((t - t0) / 0.28))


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


# ------------------------------------------------------------------ table scene (present)
def women_kw(t):
    w = war(t)
    shake = math.sin(t * 16)
    o = dict(expr='smug', look=(0.8, 0.0))
    r = dict(expr='smug', look=(-0.8, 0.0))
    if t < SH_OMA:   # the angel stands on the table, Tante points at it
        if t < REVEAL:
            r.update(arm_f=(60, 30), hand_f='open', expr='grin', look=(-0.6, 0.4))
        else:
            r.update(arm_f=(85, 15), hand_f='point', expr='shout' if talking('tante', t) else 'shock',
                     look=(-0.6, 0.4), brow_extra=14 if talking('tante', t) else 0,
                     head_extra=fam.anger_mark(0.8))
        o.update(expr='surprised' if t > T1 + 0.5 else 'smug', look=(0.9, -0.1))
        if t > K1 + 1.0:
            r.update(look=(-0.7, 0.1))
    elif t < SH_WAR:  # Oma has it, turned upside down
        rot = math.pi * eo(clamp((t - TURN) / 0.35))
        o.update(arm_f=(168, 8), hold_f=held_angel(5, rot, 1.35), expr='shout' if talking('oma', t) else 'surprised',
                 look=(0.6, -0.4), brow_extra=10 if talking('oma', t) else 0)
        r.update(expr='nervous', look=(-0.9, 0.0))
    elif t < FLASH:   # lightning, Tante gets small
        o.update(arm_f=(168 + 4 * shake * w, 8), hold_f=held_angel(5, math.pi, 1.35), expr='shout',
                 lean=8 * w, head_extra=fam.anger_mark(w), look=(0.9, 0.0))
        r.update(expr='nervous', lean=-6, look=(-0.6, 0.3), arm_f=(20, 110))
    elif t < WRAP:   # present again: angel stands on the table, everyone stares, then nods
        o.update(expr='bored', look=(0.6, 0.5), arm_f=(30, 60))
        r.update(expr='bored', look=(-0.6, 0.5), arm_f=(30, 60))
        o['y'] = 14 * nod(t, NODS[0])
        r['y'] = 14 * nod(t, NODS[1])
        if t > NODS[0]:
            o.update(expr='smirk')
        if t > NODS[1]:
            r.update(expr='smirk')
        if t >= SH_WHISPER:
            o.update(expr='wink' if not talking('oma', t) else 'talk', look=(0.9, 0.0), arm_f=(60, 120))
            r.update(expr='smirk', look=(-0.9, 0.0))
    elif t < RAUS:   # wrapping together
        wig = math.sin(t * 14)
        o.update(expr='grin', look=(0.7, 0.4), arm_f=(75 + 10 * wig, 25))
        r.update(expr='grin', look=(-0.7, 0.4), arm_f=(75 - 10 * wig, 25))
    else:
        o.update(expr='bored', arm_f=(110, 5), hand_f='point', look=(0.9, 0.0))
        r.update(expr='bored', arm_f=(100, 5), hand_f='point', look=(-0.9, 0.0))
    return o, r


def kevin_kw(t):
    kw = dict(arm_b=(20, 60), sweat_amt=0.0)
    y = 0.0
    if t < SH_OMA:
        hop = abs(math.sin(t * 7)) * 14 if talking('kevin', t) else 0
        kw.update(expr='grin', look=(0.9, 0.2) if t < K1 + 1.0 else (0.9, -0.1), arm_f=(70, 15), hand_f='open')
        y -= hop
    elif t < FLASH:
        kw.update(expr='nervous', look=(-0.6, -0.3), arm_f=(25, 70), sweat_amt=0.9, squash=0.94)
    elif t < WRAP:
        kw.update(expr='bored', look=(0.0, 0.6), arm_f=(30, 60))
        y = 14 * nod(t, NODS[2])
        if t > NODS[2]:
            kw.update(expr='smirk')
        if t >= SH_WHISPER:
            kw.update(look=(-0.9, 0.0))
    elif t < RAUS:
        wig = math.sin(t * 18)
        kw.update(expr='grin', look=(0.0, 0.6), arm_f=(70 + 12 * wig, 20), arm_b=(70 - 12 * wig, 20))
    else:
        kw.update(expr='nervous', look=(0.5, -0.2), arm_f=(110, 40), arm_b=(20, 60),
                  hold_f=held_package(150, 130, '#d94f4f', '#ffd23f'))
    return y, kw


def table_items(c, t):
    """The angel / the package on the table in the present (after the flashback)."""
    if t < SH_OMA:   # opening: gift box -> angel on the table
        c.save()
        c.translate(170, TABLE_Y + 8)
        if t < REVEAL:
            package(c, 220, 190, '#3d7dd8', '#fbfbfb')
        else:
            angel(c, 5, 1.7 * back_out(clamp((t - REVEAL) / 0.2)))
        c.restore()
        return
    if not NOW <= t < RAUS:
        return
    c.save()
    c.translate(0, TABLE_Y + 8)
    p = ss(WRAP + 0.1, WRAP + 0.9, t)
    if p < 1:
        angel(c, 5, 1.25)
    if p > 0:   # wrapping paper rises around the angel
        hh = 240 * p
        rrect(c, -95, -hh, 190, hh, 8)
        fs(c, C('#d94f4f'), 5)
        src(c, C('#ffd23f'))
        for k in range(int(hh // 40)):
            ell(c, -60 + (k % 3) * 60, -20 - k * 40, 7, 7)
            c.fill()
        if p > 0.85:
            k = back_out(clamp((t - WRAP - 0.8) / 0.25))
            c.rectangle(-10, -240, 20, 240)
            src(c, C('#ffd23f'))
            c.fill()
            for sx in (-1, 1):
                ell(c, sx * 28 * k, -252, 30 * k, 18 * k)
                fs(c, C('#ffd23f'), 4)
    c.restore()


def table_scene(F, cam, t, bg_blur=0.9):
    w = war(t)
    F.draw(cam, lambda c: fam.room_back(c, t, 0.05 * w * math.sin(t * 19)))
    F.blur(bg_blur)
    okw, rkw = women_kw(t)
    ky, kkw = kevin_kw(t)

    def draw(c):
        fam.oma(c, t, **okw)
        fam.tante(c, t, **rkw)
        fam.kevin(c, t, KEV_X, y=ky, **kkw)
        fam.table_front(c, t)
        table_items(c, t)
        fam.bolt(c, OMA_X + 70, HEAD_Y, TANTE_X - 70, HEAD_Y, t, w)
        if RIP <= t < RIP + 0.8:   # paper scraps
            for i in range(9):
                rnd = random.Random(i * 5 + 1)
                lt = t - RIP
                x = 170 + rnd.uniform(-300, 300) * lt
                y = TABLE_Y - 100 + rnd.uniform(-900, -500) * lt + 1600 * lt * lt
                c.save()
                c.translate(x, y)
                c.rotate(lt * rnd.uniform(-8, 8))
                poly(c, [(-22, -14), (18, -18), (22, 10), (-6, 18)])
                fs(c, C('#3d7dd8' if i % 2 else '#fbfbfb'), 3)
                c.restore()
    F.hero(cam, draw, ga=0.0)
    if REVEAL <= t < REVEAL + 0.45:
        sx, sy = cam.to_screen(170, TABLE_Y - 150)
        fam.radial_lines(F.ctx, sx, sy, 1 - (t - REVEAL) / 0.45, t, col=(1, 0.9, 0.4))
    if TAG <= t < RAUS:
        sx, sy = cam.to_screen(0, TABLE_Y + 150)
        k = back_out(clamp((t - TAG) / 0.25))
        F.ctx.save()
        F.ctx.translate(sx, sy)
        F.ctx.scale(k, k)
        fam.bubble(F.ctx, 0, 0, 'Für Ralf ❤', size=52, w=330)
        F.ctx.restore()


def shot_wide(F, t):
    table_scene(F, Cam(0, -430, 0.95), t)


def shot_oma(F, t):
    if t >= SH_WHISPER:   # gentle push-in, all three stay in frame
        table_scene(F, Cam(-40, -440, lerp(0.95, 1.0, clamp((t - SH_WHISPER) / 2.2))), t)
        return
    table_scene(F, Cam(-50, -455, lerp(0.99, 1.01, clamp((t - SH_OMA) / 2.5))), t, bg_blur=1.2)


# ------------------------------------------------------------------ close-up: the price sticker
def shot_detail(F, t):
    lt = t - SH_DETAIL
    F.draw(Cam(-260, -560, 1.7), lambda c: fam.room_back(c, t))
    F.blur(4.0)
    ctx = F.ctx
    sc = lerp(1.0, 1.05, clamp(lt / 1.5))
    k = back_out(clamp(lt / 0.2))
    ctx.save()
    ctx.translate(W / 2, 700)
    ctx.scale(k * sc, k * sc)
    # upside-down angel body hanging below the base
    ctx.save()
    ctx.scale(2.3, 2.3)
    ctx.rotate(math.pi)
    angel(ctx, 5)
    ctx.restore()
    # Oma's hands + lilac sleeves from the sides
    for sx in (-1, 1):
        ctx.save()
        ctx.translate(sx * 255, 10)
        rrect(ctx, 20 if sx > 0 else -260, -55, 240, 110, 40)
        fs(ctx, C('#7a3b6e'), 7)
        ell(ctx, 0, 0, 70, 62)
        fs(ctx, C('#f3c6a5'), 7)
        ctx.restore()
    # base seen from below (big oval) with sticker + stamp
    ell(ctx, 0, 0, 250, 140)
    fs(ctx, C('#efe3bb'), 8)
    ell(ctx, 0, 0, 220, 116)
    src(ctx, (0.85, 0.78, 0.55, 0.5))
    ctx.set_line_width(4)
    ctx.stroke()
    for sx in (-1, 1):   # fingers over the rim
        for f in range(3):
            ell(ctx, sx * 222, -40 + f * 34, 30, 16)
            fs(ctx, C('#f3c6a5'), 5)
    ctx.save()
    ctx.rotate(-0.05)
    rrect(ctx, -170, -95, 340, 130, 14)
    fs(ctx, C('#ffffff'), 6, out=C('#e07b1a'))
    text(ctx, 'KARSTADT', 0, -38, 58, C('#c9302c'))
    text(ctx, '12,95 DM', 0, 18, 50, C('#1b1b1b'))
    ctx.restore()
    sk = back_out(clamp((lt - 0.45) / 0.2))
    if sk > 0:
        ctx.save()
        ctx.translate(95, 82)
        ctx.rotate(-0.2)
        ctx.scale(sk, sk)
        rrect(ctx, -105, -42, 210, 84, 14)
        src(ctx, (0.85, 0.1, 0.15, 0.92))
        ctx.set_line_width(8)
        ctx.stroke()
        text(ctx, '1987', 0, 22, 62, (0.85, 0.1, 0.15, 0.95))
        ctx.restore()
    ctx.restore()
    if lt < 0.1:
        ctx.set_source_rgba(1, 1, 1, 0.5 * (1 - lt / 0.1))
        ctx.paint()


# ------------------------------------------------------------------ flashback (sepia)
YOUNG = {1987: '#4a3424', 1993: '#5e4632', 2002: '#8a7a6a'}


def styled(base, year):
    if year in YOUNG and base is OMA:
        st = dict(base)
        st['hair'] = C(YOUNG[year])
        return st
    return base


def sepia(F):
    a = fam.np_view(F.surf)
    b, g, r = a[..., 0].astype(np.float32), a[..., 1].astype(np.float32), a[..., 2].astype(np.float32)
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    a[..., 2] = np.clip(lum * 1.05 + 28, 0, 255).astype(np.uint8)
    a[..., 1] = np.clip(lum * 0.88 + 14, 0, 255).astype(np.uint8)
    a[..., 0] = np.clip(lum * 0.66, 0, 255).astype(np.uint8)
    F.surf.mark_dirty()


def flash_state(t):
    k = min(5, int((t - FLASH) / STEP))
    return k, t - (FLASH + k * STEP)


def shot_flash(F, t):
    cam = Cam(0, -430, 0.95)
    k, lt = flash_state(t)
    year, giver, getter, stage, _ = STEPS[k]
    F.draw(cam, lambda c: fam.room_back(c, t))
    F.blur(0.9)
    xs = {'oma': OMA_X, 'tante': TANTE_X, 'kevin': KEV_X}
    popped = lt >= 0.34
    held = held_angel(stage, 0.0, 1.35) if popped else None
    pose = {}
    for who in ('oma', 'tante', 'kevin'):
        d = dict(arm_f=(30, 60), arm_b=(20, 60))
        if who == giver:
            d.update(expr='smug', arm_f=(80, 10) if lt < 0.4 else (30, 60), hand_f='open' if lt < 0.4 else None)
        elif who == getter:
            if popped:
                d.update(expr='grin' if lt < 0.6 else 'bored', arm_f=(115, 35), hold_f=held)
            else:
                d.update(expr='surprised', arm_f=(70, 30))
        else:
            d.update(expr='calm')
        pose[who] = d
    look = lambda who: (0.9 if xs[who] < xs[getter if who == giver else giver] else -0.9, 0.0)  # noqa: E731
    kscale = {1987: None, 1993: None, 2002: 0.5, 2011: 0.72, 2019: 0.9, 2024: 1.0}[year]

    def draw(c):
        figure(c, styled(OMA, year), OMA_X, 0, 1.0, face=1, mouth=0.0, blink=blink(t, 1.7), look=look('oma'),
               **pose['oma'])
        figure(c, TANTE, TANTE_X, 0, 1.0, face=-1, mouth=0.0, blink=blink(t, 2.4), look=look('tante'),
               **pose['tante'])
        if kscale:
            ky = -170 if year == 2002 else 0
            if year == 2002:   # high chair
                rrect(c, -110, TABLE_Y - 40, 220, 40, 8)
                fs(c, C('#d9b36a'), 5)
                for sx in (-1, 1):
                    rrect(c, sx * 95 - 10, TABLE_Y, 20, -TABLE_Y, 6)
                    fs(c, C('#d9b36a'), 5)
            kd = dict(pose['kevin'])
            figure(c, KEVIN, KEV_X, ky, kscale, face=1, mouth=0.0, blink=blink(t, 0.3),
                   look=look('kevin') if 'kevin' in (giver, getter) else (0.0, 0.0), **kd)
        fam.table_front(c, t)
        if not popped:   # gift slides across the table
            u = eo(clamp(lt / 0.3))
            x = lerp(xs[giver], xs[getter], u)
            c.save()
            c.translate(x * 0.75, TABLE_Y + 8)
            package(c, 120, 100, *PAPERS[k])
            c.restore()
        elif lt < 0.7:  # torn paper
            for i in range(6):
                rnd = random.Random(k * 17 + i)
                pl = lt - 0.34
                c.save()
                c.translate(xs[getter] * 0.75 + rnd.uniform(-200, 200) * pl, TABLE_Y - 200 - 900 * pl + 2200 * pl * pl)
                c.rotate(pl * rnd.uniform(-9, 9))
                poly(c, [(-20, -12), (16, -16), (20, 8), (-6, 16)])
                fs(c, C(PAPERS[k][0]), 3)
                c.restore()
    F.hero(cam, draw, ga=0.0)
    sepia(F)
    # film flicker + scratches
    rnd = random.Random(int(t * 15))
    F.ctx.set_source_rgba(1, 0.95, 0.8, 0.06 * rnd.random())
    F.ctx.paint()
    for _ in range(2):
        x = rnd.uniform(150, 930)
        F.ctx.move_to(x, 0)
        F.ctx.line_to(x + rnd.uniform(-10, 10), H)
        F.ctx.set_source_rgba(0.2, 0.15, 0.1, 0.25)
        F.ctx.set_line_width(2)
        F.ctx.stroke()


def year_pill(ctx, t):
    if not FLASH <= t < NOW:
        return
    k, lt = flash_state(t)
    year, _, _, _, count = STEPS[k]
    pop = 1 + 0.25 * math.exp(-lt * 10)
    ctx.save()
    ctx.translate(W / 2, 520)
    ctx.scale(pop, pop)
    rrect(ctx, -190, -90, 380, 125, 30)
    fs(ctx, C('#1b1b1b', 0.85), 8, out=C('#ffd23f'))
    text(ctx, str(year), 0, 8, 96, C('#ffd23f'), outline=(0, 0, 0, 1), ow=10)
    ctx.restore()
    shown = count if lt >= 0.34 else (STEPS[k - 1][4] if k else 0)
    ctx.save()
    ctx.translate(W / 2, 650)
    rrect(ctx, -270, -46, 540, 72, 24)
    src(ctx, (0, 0, 0, 0.6))
    ctx.fill()
    text(ctx, f'Weitergeschenkt: {shown}×', 0, 4, 44, (1, 1, 1, 1), outline=OUT, ow=8)
    ctx.restore()


# ------------------------------------------------------------------ outside: Onkel Ralf
RALF = dict(fam.ks.person_style(5), hair_style='short', top_kind='shirt', hair=C('#6b5a4a'), top=C('#556070'))


def ralf_extra(ctx, cx, cy, rx, ry, lw):   # moustache
    ctx.new_path()
    ctx.move_to(cx - rx * 0.42, cy + ry * 0.28)
    ctx.curve_to(cx - rx * 0.2, cy + ry * 0.12, cx + rx * 0.2, cy + ry * 0.12, cx + rx * 0.42, cy + ry * 0.28)
    ctx.curve_to(cx + rx * 0.2, cy + ry * 0.2, cx - rx * 0.2, cy + ry * 0.2, cx - rx * 0.42, cy + ry * 0.28)
    ctx.close_path()
    fs(ctx, C('#5a4636'), lw * 0.8)
WIN = (-60, -830, 560, 560)


def silhouette(c, fn, col=(0.16, 0.1, 0.12, 1)):
    c.push_group()
    fn(c)
    pat = c.pop_group()
    c.set_source_rgba(*col)
    c.mask(pat)


def shot_out(F, t):
    cam = Cam(60, -600, 0.84)
    F.draw(cam, lambda c: fam.house_ext(c, t))
    F.blur(0.5)
    x0, y0, ww, hh = WIN
    lt = t - SH_OUT
    walk_u = clamp(lt / 0.9)
    kx = lerp(-950, -320, eo(walk_u))
    tossed = t >= TOSS
    in_window = t >= TOSS + 0.3

    def interior(c):
        if not in_window:
            return
        c.save()
        c.translate(x0 + ww / 2, y0 + hh + 40)
        c.scale(0.76, 0.76)
        opened = UNBOX <= t < REWRAP
        if opened:
            hold = held_angel(5, 0.0, 1.5)
            ex = 'shock' if t < UNBOX + 0.35 else 'bored'
        else:
            hold = upright(lambda cc: (cc.translate(0, 60), package(cc, 190, 170, '#d94f4f', '#ffd23f')))
            ex = 'smirk' if t >= REWRAP else 'neutral'
        figure(c, RALF, -140, 10, 1.0, face=1, expr=ex, look=(-0.3, 0.1), arm_f=(95, 25), arm_b=(20, 60),
               hold_f=hold, blink=blink(t, 1.1), head_extra=ralf_extra)
        c.restore()

    def draw(c):
        fam.window(c, x0, y0, ww, hh, t, inside=interior)
        shadow(c, kx, 4, 170)
        walking = walk_u < 1
        kw = dict(expr='nervous', look=(0.8, -0.1), arm_b=(20, 60))
        if not tossed:
            kw.update(arm_f=(100, 40), hold_f=held_package(150, 130, '#d94f4f', '#ffd23f'))
        elif t < UNBOX + 0.15:
            kw.update(arm_f=(140, 20), hand_f='open', expr='grin')
        elif t < REWRAP:
            kw.update(arm_f=(30, 60), expr='shock', look=(0.9, -0.3))
        else:
            kw.update(arm_f=(30, 60), expr='bored', look=(0.9, -0.3))
        figure(c, KEVIN, kx, 0, 1.0, face=1, walk=(lt * 9) if walking else None, blink=blink(t, 0.3),
               mouth=0.0, head_extra=bobble_hat, **kw)
        if tossed and not in_window:   # package flies into the window
            u = (t - TOSS) / 0.3
            px = lerp(kx + 120, x0 + ww / 2, u)
            py = lerp(-640, -560, u) - 260 * math.sin(math.pi * u)
            c.save()
            c.translate(px, py)
            c.rotate(u * 5)
            package(c, 120, 105, '#d94f4f', '#ffd23f')
            c.restore()
        fam.snowfall(c, t, 0)
    F.hero(cam, draw, ga=0.0)
    if UNBOX <= t < UNBOX + 0.45:
        sx, sy = cam.to_screen(x0 + ww / 2, y0 + hh * 0.45)
        fam.radial_lines(F.ctx, sx, sy, 1 - (t - UNBOX) / 0.45, t, col=(1, 0.9, 0.4))
    if t >= NEWTAG:   # the new tag – the circle closes
        sx, sy = cam.to_screen(x0 + ww / 2, y0 + hh + 150)
        k = back_out(clamp((t - NEWTAG) / 0.25))
        F.ctx.save()
        F.ctx.translate(sx, sy)
        F.ctx.scale(k, k)
        fam.bubble(F.ctx, 0, 0, 'Für Oma ❤', size=56, w=350)
        F.ctx.restore()
    if lt < 0.12:
        F.ctx.set_source_rgba(1, 1, 1, 0.5 * (1 - lt / 0.12))
        F.ctx.paint()


def stamp_2026(ctx, t):
    if not NEWTAG + 0.2 <= t < CARD:
        return
    lt = t - NEWTAG - 0.2
    k = back_out(clamp(lt / 0.2))
    ctx.save()
    ctx.translate(W / 2, 520)
    ctx.rotate(-0.08)
    ctx.scale(k, k)
    rrect(ctx, -250, -70, 500, 120, 28)
    fs(ctx, C('#1b1b1b', 0.85), 8, out=C('#ffd23f'))
    text(ctx, '2026 · 24×', 0, 14, 70, C('#ffd23f'), outline=(0, 0, 0, 1), ow=10)
    ctx.restore()


SHOTS = [(0.0, shot_wide), (SH_OMA, shot_oma), (SH_DETAIL, shot_detail), (SH_BACK, shot_oma),
         (SH_WAR, shot_wide), (FLASH, shot_flash), (NOW, shot_wide), (SH_WHISPER, shot_oma), (WRAP, shot_wide),
         (SH_OUT, shot_out)]


def post(F, t):
    ctx = F.ctx
    ctx.save()
    ctx.identity_matrix()
    fam.vignette(ctx)
    for ft, a in ((REVEAL, 0.35), (SH_WAR + 0.1, 0.4), (RAUS + 0.2, 0.4)):
        fam.flash(ctx, t, ft, a)
    if FLASH - 0.15 <= t < FLASH + 0.15 or NOW - 0.1 <= t < NOW + 0.1:   # rewind flash
        ctx.set_source_rgba(1, 0.95, 0.85, 0.6 * (1 - abs(t - (FLASH if t < NOW - 1 else NOW)) / 0.15))
        ctx.paint()
    fam.hook_text(ctx, t, 'Bescherung in Deutschland:')
    year_pill(ctx, t)
    stamp_2026(ctx, t)
    fam.question_card(ctx, t, CARD, 'OKAY', C('#7fe08a'), C('#0f3a17'),
                      'NO-GO', C('#ff8f8f'), C('#4d0f0f'), size=46, head='Weiterverschenken:')
    fam.subtitles(ctx, t)
    fam.safe_overlay(ctx)
    ctx.restore()
    fam.grain(F, t)


# ------------------------------------------------------------------ audio
def build_audio(path, music=True, sfx=True):
    n = int((END + 0.2) * SR)
    mixb = np.zeros((n, 2))
    put = fam.put_into(mixb, n)
    fam.voices_into(put)
    if not sfx:   # voices only
        return fam.write_wav(mixb, path)
    if music:
        fam.calm(put, 0.0, SH_WAR, 0.14)
        put(fam.war_drums(FLASH - SH_WAR, bpm=140), SH_WAR, 0.22)
        x = fam.jingle(NOW - FLASH, bpm=168, seed=4)
        put(ZT.onepole(x, 2500), FLASH, 0.16)
        fam.calm(put, SH_WHISPER, WRAP, 0.06, seed=1)
        put(fam.jingle(RAUS - WRAP, bpm=150, seed=2), WRAP, 0.14)
        x = fam.jingle(END - SH_OUT + 0.2, seed=3)
        put(ZT.onepole(x, 1200) * 1.3, SH_OUT, 0.12)
    put(fam.wind(END - SH_OUT + 0.2), SH_OUT, 0.10)
    put(fam.rip(1), RIP, 0.5, pan=0.4)
    put(ZT.ding(1568), REVEAL, 0.4)
    put(ZT.whoosh(0.3), SH_OMA - 0.08, 0.3)
    put(ZT.whoosh(0.25), TURN, 0.25)
    put(ZT.whoosh(0.3), SH_DETAIL - 0.08, 0.35)
    put(ZT.ding(1046), SH_DETAIL + 0.1, 0.3)
    put(fam.thud(), SH_DETAIL + 0.47, 0.5)          # stamp "1987"
    put(ZT.whoosh(0.3), SH_BACK - 0.08, 0.3)
    put(fam.zap(41), SH_WAR + 0.1, 0.3)
    put(fam.zap(42), SH_WAR + 1.1, 0.2)
    put(ZT.scratch(), FLASH - 0.15, 0.45)            # rewind
    for k in range(6):
        ts = FLASH + k * STEP
        put(ZT.whoosh(0.3), ts, 0.3, pan=0.3 if k % 2 else -0.3)
        put(fam.rip(10 + k), ts + 0.3, 0.4)
        put(ZT.pop(600 + 90 * k), ts + 0.34, 0.5)
        put(fam.tick(), ts + 0.34, 0.4)
    put(ZT.scratch(), NOW - 0.1, 0.4)
    for k, nt in enumerate(NODS):
        put(ZT.ding(1318 + 262 * k), nt, 0.3)
    put(ZT.whoosh(0.3), SH_WHISPER - 0.08, 0.25)
    for k in range(4):
        put(fam.rip(30 + k), WRAP + 0.1 + k * 0.22, 0.35, pan=0.3 * (k % 2 * 2 - 1))
    put(ZT.ding(2093), TAG, 0.35)
    put(ZT.whoosh(0.45), SH_OUT - 0.2, 0.5)
    put(fam.thud(), SH_OUT, 0.6)
    put(ZT.whoosh(0.35), TOSS, 0.45)
    put(fam.bell(), TOSS + 0.35, 0.3)
    put(fam.rip(40), UNBOX - 0.05, 0.4)
    put(ZT.ding(1568), UNBOX + 0.05, 0.35)
    put(fam.rip(41), REWRAP, 0.4)
    put(ZT.ding(2093), NEWTAG, 0.4)
    put(ZT.ding(2637), NEWTAG + 0.2, 0.3)
    return fam.write_wav(mixb, path)


def extra_versions():
    """Remux the rendered video with other mixes (no re-render): for a TikTok sound on top."""
    for name, kw in (('ohne-musik', dict(music=False)), ('nur-stimmen', dict(music=False, sfx=False))):
        wav = build_audio(os.path.join(fam.EP['build'], f'mix_{name}.wav'), **kw)
        out = os.path.join(fam.ROOT, f'wandergeschenk-{name}.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', fam.EP['out'], '-i', wav, '-map', '0:v',
                        '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                        '-movflags', '+faststart', out], check=True)
        print('wrote', out)


if __name__ == '__main__':
    if sys.argv[1:] == ['extras']:   # python3 render.py extras  -> only the extra audio versions
        extra_versions()
    else:
        fam.run(SHOTS, post, build_audio, END)
        if len(sys.argv) == 1:
            extra_versions()
