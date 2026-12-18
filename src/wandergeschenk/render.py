"""DAS WANDERGESCHENK – Familien-Serie Folge 4 (v2, ~40 s, 9:16).

Bescherung. Die Tante packt Kevins Geschenk aus: ein hässlicher Porzellan-Engel. "DEN hab ICH dir letztes Jahr
geschenkt!" – Kevin erstarrt, wird knallrot (Peinlich-o-Meter auf MAX), Gedankenblase: gestern Abend hat er ihn in der
Schublade gefunden. "Äh… weil… weil er dir SO gut gefallen hat?" – Oma dreht ihn um: Preisschild "KARSTADT 1987" –
"Moment… das ist MEIN Engel!" – "…ich hab ihn auch nur weitergeschenkt." Rückblende in Sepia: 1987 → 2024 (Röhren-TV,
DM → Euro, Handyfoto), der Engel geht dabei kaputt. Alle nicken. "…Onkel Ralf hatte noch keinen." Gemeinsam einpacken,
"RAUS.", Kevin bringt ihn rüber – Ralf packt aus und sofort wieder ein: "Für Oma ❤". Heiligabend 2026: Oma packt aus:
"Ach, wie schön… so einen wollte ich schon immer!" Der Engel zwinkert. Frage: Weiterverschenken – OKAY oder NO-GO?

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
FREEZE = 2.95        # Kevin's grin freezes (record scratch, crickets)
SH_KEV = 3.05        # controlled close-up on Kevin: blush, steam, darting eyes, Peinlich-o-Meter
METER0 = 3.15
SH_W2 = 4.55         # back to wide: Oma turns her head, strict look over the glasses
BUB0 = 4.65          # thought bubble: Kevin found the angel in his drawer
BUB_POP = 6.75
K2 = 6.30            # Kevin: "Äh… weil… weil er dir SO gut gefallen hat?"  (words 7.10 -> 10.38)
SH_OMA = 10.60
O1 = 10.65           # Oma: "Moment… das ist MEIN Engel!"                  (-> 13.77)
TURN = 10.70         # Oma turns the angel upside down
SH_DETAIL = 11.15    # controlled close-up: price sticker
SH_BACK = 12.70
SH_WAR = 13.90
T2 = 14.15           # Tante: "…ich hab ihn auch nur weitergeschenkt."     (-> 16.71)
FLASH = 16.90        # sepia flashback, 6 steps
STEP = 0.90
NOW = FLASH + 6 * STEP   # 22.30
NODS = (22.65, 22.90, 23.15)
SH_WHISPER = 23.35
O2 = 23.45           # Oma: "…Onkel Ralf hatte noch keinen."               (-> 25.53)
WRAP = 25.65
TAG = 26.70
RAUS = 27.25         # both: "RAUS."                                       (-> 28.42)
SH_OUT = 28.60
TOSS = 29.60
UNBOX = 30.10
REWRAP = 30.70
GWRAP0, GWRAP1 = REWRAP - 0.15, REWRAP + 0.3   # Ralf wraps the angel in green paper
GREEN, GREEN_RIB = '#2fae7a', '#e5484d'       # Oma's present = the green one
NEWTAG = 31.20
SH_LOOP = 32.15      # Heiligabend 2026: Oma unwraps Ralf's present
LOOP_RIP = 32.35
LOOP_REV = 32.50
O3 = 32.60           # Oma: "Ach, wie schön… so einen wollte ich schon immer!"  (-> 36.60)
LOOK = 34.00         # Kevin and Tante look at each other
WINK = 36.65         # the angel winks into the camera
CARD = 37.40
END = 40.00

VOICES = [('t1', 'tante', 't1.mp3', T1, None), ('k2', 'kevin', 'k2.mp3', K2, None),
          ('o1', 'oma', 'o1.mp3', O1, None), ('t2', 'tante', 't2.mp3', T2, None),
          ('o2', 'oma', 'o2.mp3', O2, None),
          ('o_raus', 'oma', 'o_raus.mp3', RAUS, None), ('r_raus', 'tante', 'r_raus.mp3', RAUS + 0.02, None),
          ('o3', 'oma', 'o3.mp3', O3, None)]

SUB_LINES = [
    (T1, 'tante', 2.4, [('DEN', 0.08), ('hab', 0.32), ('ICH', 0.48), ('dir', 0.68), ('letztes', 0.88),
                        ('Jahr', 1.32), ('geschenkt!', 1.56)], {'DEN', 'ICH'}),
    (K2, 'kevin', 4.08, [('Äh…', 0.80), ('weil…', 1.10), ('weil', 1.92), ('er', 2.12), ('dir', 2.24),
                         ('SO', 2.56), ('gut', 2.80), ('gefallen', 3.04), ('hat?', 3.52)], {'SO'}),
    (O1, 'oma', 3.12, [('Moment…', 0.24), ('das', 1.48), ('ist', 1.72), ('MEIN', 2.0), ('Engel!', 2.4)],
     {'MEIN', 'Engel!'}),
    (T2, 'tante', 2.56, [('…ich', 0.24), ('hab', 0.56), ('ihn', 0.76), ('auch', 0.96), ('nur', 1.2),
                         ('weitergeschenkt.', 1.4)], {'weitergeschenkt.'}),
    (O2, 'oma', 2.08, [('…Onkel', 0.08), ('Ralf', 0.52), ('hatte', 0.88), ('noch', 1.24), ('keinen.', 1.44)],
     {'Ralf'}),
    (RAUS, 'both', 1.0, [('RAUS.', 0.24)], {'RAUS.'}),
    (O3, 'oma', 4.0, [('Ach,', 0.08), ('wie', 0.48), ('schön…', 0.88), ('so', 1.92), ('einen', 2.16),
                      ('wollte', 2.44), ('ich', 2.72), ('schon', 2.84), ('immer!', 3.28)], {'immer!'}),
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
def angel(c, stage=5, s=1.0, wink=False):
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
    if wink:
        c.move_to(2, -22)
        c.curve_to(5, -28, 13, -28, 16, -22)
        src(c, OUT)
        c.set_line_width(3)
        c.stroke()
    else:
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


def held_angel(stage=5, rot=0.0, s=1.0, wink=False):
    def f(c):
        c.rotate(rot)
        c.translate(0, lerp(40, 190, rot / math.pi) * s)   # upside down: held by the head, base on top
        angel(c, stage, s, wink)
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


def green_wrap(c, p):
    """Angel disappears in rising green paper (p 0..1), then it is a green present with red ribbon."""
    if p >= 1:
        package(c, 210, 250, GREEN, GREEN_RIB)
        return
    angel(c, 5, 1.5)
    hh = 250 * ss(0.0, 0.8, p)
    if hh > 1:
        rrect(c, -105, -hh, 210, hh, 8)
        fs(c, C(GREEN), 5)
        src(c, C('#bdf0d6'))
        for k in range(int(hh // 45)):
            ell(c, -60 + (k % 3) * 60, -22 - k * 45, 7, 7)
            c.fill()
    if p > 0.8:
        k = back_out(clamp((p - 0.8) / 0.2))
        c.rectangle(-11, -250, 22, 250)
        src(c, C(GREEN_RIB))
        c.fill()
        for sx in (-1, 1):
            ell(c, sx * 30 * k, -262, 32 * k, 19 * k)
            fs(c, C(GREEN_RIB), 4)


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
    if t >= SH_LOOP:   # Heiligabend 2026: Oma unwraps her own angel
        if t < LOOP_REV:
            o.update(expr='grin', look=(0.3, -0.6), arm_f=(150, 10), hold_f=held_package(180, 160, GREEN, GREEN_RIB))
        else:
            wink = WINK <= t < WINK + 0.55
            o.update(expr='amazed', look=(0.3, -0.8), arm_f=(168, 8), hold_f=held_angel(5, 0.0, 1.35, wink))
        r.update(expr='bored', look=(-0.9, 0.0), arm_f=(30, 60))
        if t >= LOOK:
            r.update(expr='surprised', look=(-0.9, -0.1))
        return o, r
    if FREEZE <= t < SH_OMA:   # Kevin is exposed
        r.update(expr='smug', look=(-0.9, 0.1), arm_f=(30, 60))
        o.update(expr='surprised', look=(0.9, 0.0))
        if t >= SH_W2:   # Oma turns her head: strict look over the glasses
            o.update(expr='bored', brow_extra=12, look=(0.95, 0.15), lean=3 * ss(SH_W2, SH_W2 + 0.3, t))
        return o, r
    if t < SH_OMA:   # the angel stands on the table, Tante points at it
        if t < REVEAL:
            r.update(arm_f=(60, 30), hand_f='open', expr='grin', look=(-0.6, 0.4))
        else:
            r.update(arm_f=(85, 15), hand_f='point', expr='shout' if talking('tante', t) else 'shock',
                     look=(-0.6, 0.4), brow_extra=14 if talking('tante', t) else 0,
                     head_extra=fam.anger_mark(0.8))
        o.update(expr='surprised' if t > T1 + 0.5 else 'smug', look=(0.9, -0.1))
        if t > T1 + 2.2:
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
    kw.update(blush=blush(t), steam=steam(t))
    if t >= SH_LOOP:
        kw.update(expr='nervous' if t >= LOOK else 'smirk', look=(0.9, 0.0) if t >= LOOK else (-0.3, -0.6),
                  arm_f=(30, 60))
        return y, kw
    if t < T1 + 0.45:   # proud of his present
        hop = abs(math.sin(t * 7)) * 12
        kw.update(expr='grin', look=(0.9, 0.2), arm_f=(70, 15), hand_f='open')
        y -= hop
    elif t < FREEZE:   # the grin dies
        kw.update(expr='grin', mouth=0.0, look=(0.9, 0.0), arm_f=(lerp(70, 40, ss(T1 + 0.45, FREEZE, t)), 30))
    elif t < SH_W2:    # frozen, turning red, eyes darting, gulp
        dart = 0.85 if int(t * 6) % 2 else -0.85
        gulp = math.sin(math.pi * clamp((t - FREEZE - 0.7) / 0.25))
        kw.update(expr='grin' if t < FREEZE + 0.7 else 'nervous', mouth=0.0, look=(dart, 0.0),
                  arm_f=(25, 70), sweat_amt=0.7, squash=1 - 0.05 * gulp)
    elif t < K2 + 0.7:  # looks up into his thought bubble
        kw.update(expr='nervous', mouth=0.0, look=(0.0, -0.9), arm_f=(25, 70), sweat_amt=0.8)
    elif t < SH_OMA:   # stammering, scratching his head
        kw.update(expr='nervous', look=(0.8, 0.15), arm_f=SCRATCH, arm_b=(20, 60), sweat_amt=0.8,
                  squash=1 + 0.012 * math.sin(t * 9))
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


SCRATCH = (165, 40)


def blush(t):
    b = 0.75 * ss(FREEZE + 0.15, FREEZE + 1.0, t) + 0.25 * ss(BUB_POP - 0.1, BUB_POP + 0.2, t)
    return b * (1 - 0.65 * ss(K2 + 2.5, SH_OMA + 1.0, t)) * (1 - ss(SH_WAR, FLASH, t))


def steam(t):
    return ss(FREEZE + 0.6, FREEZE + 0.9, t) * (1 - ss(SH_W2 - 0.2, SH_W2, t)) + \
        ss(BUB_POP, BUB_POP + 0.15, t) * (1 - ss(BUB_POP + 0.9, BUB_POP + 1.2, t))


def kevin_fig(c, t, x=KEV_X, y=0.0, s=1.0, **kw):
    sw = kw.pop('sweat_amt', 0.0)
    bl = kw.pop('blush', 0.0)
    st = kw.pop('steam', 0.0)
    kw.setdefault('blink', blink(t, 0.3))
    if 'mouth' not in kw:
        kw['mouth'] = mouth('kevin', t)
    kw.setdefault('squash', 1 + 0.012 * math.sin(t * 2.6))
    sweat = fam.ks.sweat_drops(sw, t)
    extra = kw.pop('head_extra', None)

    def he(ctx, cx, cy, rx, ry, lw):
        if bl > 0.01:   # blush spreading over the whole face
            ctx.save()
            ell(ctx, cx, cy, rx, ry)
            ctx.clip()
            g = cairo.RadialGradient(cx, cy + ry * 0.25, rx * 0.1, cx, cy + ry * 0.2, rx * 1.15)
            g.add_color_stop_rgba(0, 1, 0.15, 0.15, 0.7 * bl)
            g.add_color_stop_rgba(min(1.0, 0.35 + 0.6 * bl), 1, 0.2, 0.2, 0.45 * bl)
            g.add_color_stop_rgba(1, 1, 0.2, 0.2, 0.0)
            ctx.set_source(g)
            ctx.paint()
            ctx.restore()
        if st > 0.01:   # steam out of the ears
            for side in (-1, 1):
                for k in range(3):
                    ph = (t * 1.8 + k / 3 + (0.15 if side > 0 else 0)) % 1.0
                    px = cx + side * (rx * 1.05 + 25 * ph)
                    py = cy - 10 - ph * 140
                    ell(ctx, px, py, 12 + 20 * ph, 12 + 20 * ph)
                    fs(ctx, (1, 1, 1, st * (1 - ph) * 0.85), 3, out=(0.3, 0.3, 0.35, st * (1 - ph) * 0.6))
        sweat(ctx, cx, cy, rx, ry, lw)
        if extra:
            extra(ctx, cx, cy, rx, ry, lw)
    figure(c, KEVIN, x, y, s, head_extra=he, **kw)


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
        if SH_LOOP <= t < LOOP_REV + 0.6 and t >= LOOP_RIP:   # torn paper flying off Oma's present
            lt = t - LOOP_RIP
            for i in range(8):
                rnd = random.Random(i * 13 + 7)
                c.save()
                c.translate(OMA_X + 60 + rnd.uniform(-300, 300) * lt, -900 + rnd.uniform(-800, -400) * lt + 1600 * lt * lt)
                c.rotate(lt * rnd.uniform(-8, 8))
                poly(c, [(-22, -14), (18, -18), (22, 10), (-6, 18)])
                fs(c, C(GREEN if i % 2 else GREEN_RIB), 3)
                c.restore()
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
        kevin_fig(c, t, KEV_X, y=ky, **kkw)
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
    if LOOP_REV <= t < LOOP_REV + 0.45:
        sx, sy = Cam(0, -430, 0.95).to_screen(OMA_X + 120, -1050)
        fam.radial_lines(F.ctx, sx, sy, 1 - (t - LOOP_REV) / 0.45, t, col=(1, 0.9, 0.4))



def shot_wink(F, t):   # short, controlled close-up: the angel winks into the camera
    cam = Cam(-237, -690, 2.3)
    table_scene(F, cam, t, bg_blur=2.0)
    if WINK <= t < WINK + 0.6:   # sparkle at the wink
        sx, sy = cam.to_screen(-205, -760)
        a = math.sin(math.pi * (t - WINK) / 0.6)
        F.ctx.save()
        F.ctx.translate(sx + 40, sy - 30)
        F.ctx.rotate(t * 3)
        for k in range(4):
            F.ctx.rotate(math.pi / 4)
            poly(F.ctx, [(0, -60 * a), (12, 0), (0, 60 * a), (-12, 0)])
            fs(F.ctx, (1, 0.95, 0.5, a), 4)
        F.ctx.restore()


def shot_kev(F, t):   # controlled close-up on Kevin's face, ~1.5 s
    table_scene(F, Cam(0, -600, 2.0), t, bg_blur=2.0)
    lt = t - SH_KEV
    if lt < 0.1:
        F.ctx.set_source_rgba(1, 1, 1, 0.4 * (1 - lt / 0.1))
        F.ctx.paint()


BUB_CAM = (0, -560, 0.95)


def shot_bubble(F, t):
    table_scene(F, Cam(*BUB_CAM), t)
    thought_bubble(F.ctx, t)


def thought_bubble(ctx, t):
    lt = t - BUB0
    if not 0 <= lt < BUB_POP - BUB0 + 0.3:
        return
    popped = t >= BUB_POP
    if popped:   # pop: little puffs
        pl = (t - BUB_POP) / 0.3
        for k in range(10):
            a = k / 10 * TAU
            r = 300 * pl
            ell(ctx, 540 + math.cos(a) * r * 1.3, 580 + math.sin(a) * r * 0.6, 26 * (1 - pl), 26 * (1 - pl))
            fs(ctx, (1, 1, 1, 1 - pl), 4)
        return
    k = back_out(clamp(lt / 0.3))
    sx, sy = Cam(*BUB_CAM).to_screen(KEV_X, -880)
    for i, (dx, dy, r) in enumerate(((10, 0, 16), (40, -45, 24), (80, -100, 32))):   # trail of little circles
        if lt > 0.05 * i:
            ell(ctx, sx + dx, sy + dy, r, r)
            fs(ctx, (1, 1, 1, 1), 5)
    ctx.save()
    ctx.translate(540, 580)
    ctx.scale(k, k)
    ctx.new_path()
    for i in range(14):
        a = i / 14 * TAU
        ell(ctx, math.cos(a) * 350, math.sin(a) * 135, 75, 75)
    ctx.new_sub_path()
    ell(ctx, 0, 0, 380, 160)
    src(ctx, OUT)
    ctx.set_line_width(14)
    ctx.stroke_preserve()
    src(ctx, (1, 1, 1, 1))
    ctx.fill()
    ctx.save()
    rrect(ctx, -380, -165, 760, 330, 120)
    ctx.clip()
    ctx.rectangle(-420, -200, 840, 400)
    src(ctx, C('#dce6f4'))
    ctx.fill()
    ctx.rectangle(-420, 110, 840, 100)
    src(ctx, C('#b9a07e'))
    ctx.fill()
    dx = -200
    rrect(ctx, dx - 110, -20, 220, 135, 8)
    fs(ctx, C('#8a5a34'), 5)
    op = 70 * ss(BUB0 + 0.3, BUB0 + 0.6, t)
    rrect(ctx, dx - 95 + op, 10, 190, 45, 6)
    fs(ctx, C('#a8703f'), 4)
    ell(ctx, dx + op, 32, 9, 9)
    fs(ctx, C('#d9b36a'), 3)
    rrect(ctx, dx - 95, 62, 190, 45, 6)
    fs(ctx, C('#a8703f'), 4)
    found = t >= BUB0 + 0.85
    wrap_p = ss(BUB0 + 1.35, BUB0 + 1.9, t)
    hold = None
    if found:
        def hold_fn(c):
            c.translate(0, 40)
            angel(c, 5, 1.6)
            if wrap_p > 0:   # newspaper around the angel
                hh = 300 * wrap_p
                rrect(c, -95, -hh, 190, hh, 6)
                fs(c, C('#e9e6dc'), 4)
                text(c, 'ZEITUNG', 0, -hh + 34, 26, C('#555555'))
                for j in range(int(hh // 34) - 1):
                    c.rectangle(-60, -hh + 50 + j * 34, 120, 6)
                    src(c, (0.5, 0.5, 0.5, 0.6))
                    c.fill()
        hold = upright(hold_fn)
    rummage = 10 * math.sin(t * 30) if BUB0 + 0.4 <= t < BUB0 + 0.85 else 0
    figure(ctx, KEVIN, 60, 160, 0.36, face=-1, expr='grin' if found else 'smirk', mouth=0.3 if found else 0.0,
           look=(0.8, 0.3) if not found else (0.2, -0.4), blink=blink(t, 0.3),
           arm_f=(110, 20) if found else (80 + rummage, 20), arm_b=(20, 60), hold_f=hold)
    if found and t < BUB0 + 1.3:   # sparkle "found it!"
        a = math.sin(math.pi * clamp((t - BUB0 - 0.85) / 0.45))
        for j, (px, py) in enumerate(((-30, -150), (40, -190), (-60, -90))):
            ctx.save()
            ctx.translate(px, py)
            ctx.rotate(t * 4 + j)
            poly(ctx, [(0, -20 * a), (5, 0), (0, 20 * a), (-5, 0)])
            fs(ctx, (1, 0.9, 0.3, a), 2)
            ctx.restore()
    ctx.restore()
    text(ctx, 'Gestern Abend…', -200, -95, 34, C('#3a3a3a'))
    ctx.restore()


def meter(ctx, t):
    """Peinlich-o-Meter (screen space, right side of the close-up)."""
    if not SH_KEV <= t < SH_W2:
        return
    lv = ss(METER0, METER0 + 1.0, t) + 0.02 * math.sin(t * 40) * (t > METER0 + 1.0)
    x, y0, y1 = 225, 600, 1080
    k = back_out(clamp((t - SH_KEV) / 0.25))
    ctx.save()
    ctx.translate(x, (y0 + y1) / 2)
    ctx.scale(k, k)
    ctx.translate(-x, -(y0 + y1) / 2)
    text(ctx, 'PEINLICH-', x, y0 - 70, 30, (1, 1, 1, 1), outline=OUT, ow=8)
    text(ctx, 'O-METER', x, y0 - 34, 30, (1, 1, 1, 1), outline=OUT, ow=8)
    rrect(ctx, x - 34, y0, 68, y1 - y0, 34)
    fs(ctx, C('#fbfbfb'), 7)
    h = (y1 - y0 - 40) * clamp(lv)
    g = cairo.LinearGradient(0, y1, 0, y0)
    g.add_color_stop_rgb(0, 1, 0.85, 0.2)
    g.add_color_stop_rgb(0.5, 1, 0.55, 0.1)
    g.add_color_stop_rgb(1, 0.9, 0.1, 0.1)
    rrect(ctx, x - 20, y1 - 20 - h, 40, h + 10, 20)
    ctx.set_source(g)
    ctx.fill()
    ell(ctx, x, y1 + 20, 52, 52)
    fs(ctx, C('#e5484d') if lv > 0.95 else C('#ffb347'), 7)
    for j in range(1, 5):
        yy = y1 - (y1 - y0) * j / 5
        ctx.move_to(x - 34, yy)
        ctx.line_to(x - 14, yy)
    src(ctx, OUT)
    ctx.set_line_width(5)
    ctx.stroke()
    if lv > 0.97 and int(t * 8) % 2 == 0:
        rrect(ctx, x - 70, y0 - 150, 140, 60, 18)
        fs(ctx, C('#e5484d'), 6)
        text(ctx, 'MAX', x, y0 - 104, 40, (1, 1, 1, 1))
    ctx.restore()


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
    def room(c):
        fam.room_back(c, t)
        if year <= 1993:   # old CRT TV
            c.save()
            c.translate(-500, -430)
            rrect(c, -120, -170, 240, 170, 16)
            fs(c, C('#6b4a2e'), 6)
            rrect(c, -95, -150, 150, 120, 22)
            fs(c, C('#5f7480'), 5)
            for j in range(2):
                ell(c, 85, -125 + j * 45, 12, 12)
                fs(c, C('#d9b36a'), 3)
            c.move_to(-20, -170)
            c.line_to(-70, -270)
            c.move_to(20, -170)
            c.line_to(70, -270)
            src(c, OUT)
            c.set_line_width(5)
            c.stroke()
            c.restore()
    F.draw(cam, room)
    F.blur(0.9)
    xs = {'oma': OMA_X, 'tante': TANTE_X, 'kevin': KEV_X}
    popped = lt >= 0.34
    held = held_angel(stage, 0.0, 1.35) if popped else None
    pose = {}
    for who in ('oma', 'tante', 'kevin'):
        d = dict(arm_f=(30, 60), arm_b=(20, 60))
        if who == giver:
            d.update(expr='smug', arm_f=(80, 10) if lt < 0.4 else (30, 60), hand_f='open' if lt < 0.4 else None)
            if year == 2011 and lt >= 0.4:   # Tante takes a photo with her phone
                d.update(arm_f=(125, 30), hand_f=None, hold_f=upright(phone), expr='grin')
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
    if year == 2011 and 0.6 <= lt < 0.72:   # camera flash
        F.ctx.set_source_rgba(1, 1, 1, 0.55 * (1 - (lt - 0.6) / 0.12))
        F.ctx.paint()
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


def phone(c):
    c.translate(0, -30)
    rrect(c, -26, -50, 52, 92, 9)
    fs(c, C('#2b2b2b'), 4)
    rrect(c, -20, -42, 40, 70, 4)
    src(c, C('#9fd3ff'))
    c.fill()


def euro_sticker(ctx, t):
    if not FLASH <= t < NOW:
        return
    k, lt = flash_state(t)
    if STEPS[k][0] != 2002 or lt < 0.34:
        return
    pop = back_out(clamp((lt - 0.34) / 0.2))
    ctx.save()
    ctx.translate(W / 2, 770)
    ctx.rotate(-0.04)
    ctx.scale(pop, pop)
    rrect(ctx, -230, -48, 460, 84, 16)
    fs(ctx, C('#ffffff'), 6, out=C('#e07b1a'))
    text(ctx, '12,95 DM', -100, 10, 40, C('#1b1b1b'))
    ctx.move_to(-195, -2)
    ctx.line_to(-5, -2)
    src(ctx, C('#e5484d'))
    ctx.set_line_width(7)
    ctx.stroke()
    text(ctx, '6,62 €', 120, 12, 46, C('#c9302c'))
    ctx.restore()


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

    def ralf_fig(c):
        """Ralf leans in the OPEN window (no mullion in front of his face) – strong emotions."""
        if not in_window:
            return
        c.save()
        c.translate(x0 + ww / 2 - 110, y0 + hh + 300)
        c.scale(1.2, 1.2)
        opened = UNBOX <= t < GWRAP0
        anger = 0.0
        shake = 0.0
        sweat = 0.0
        look = (-0.3, 0.1)
        if opened:
            hold = held_angel(5, 0.0, 1.5)
            if t < UNBOX + 0.3:           # horror
                ex, sweat, shake = 'panic', 0.8, 1.0
            else:                          # disgust / anger
                ex, anger = 'shout', clamp((t - UNBOX - 0.3) / 0.12)
                look = (-0.6, 0.0)
        elif t >= GWRAP0:                  # rewraps it in GREEN paper – for Oma
            gp = clamp((t - GWRAP0) / (GWRAP1 - GWRAP0))
            hold = upright(lambda cc: (cc.translate(0, 60), green_wrap(cc, gp)))
            ex = 'smirk' if gp < 1 else 'smug'
            look = (0.0, 0.6) if gp < 1 else (-0.7, 0.0)
        else:
            hold = upright(lambda cc: (cc.translate(0, 60), package(cc, 190, 170, '#d94f4f', '#ffd23f')))
            ex = 'amazed'                  # oh, a present!
        dx = math.sin(t * 70) * 9 * shake
        mark = fam.anger_mark(anger)

        def extra(cc, cx, cy, rx, ry, lw):
            ralf_extra(cc, cx, cy, rx, ry, lw)
            mark(cc, cx, cy, rx, ry, lw)
        figure(c, RALF, -60 + dx, 10, 1.0, face=1, expr=ex, look=look, arm_f=(95, 25), arm_b=(20, 60),
               hold_f=hold, blink=blink(t, 1.1), head_extra=extra, sweat=sweat)
        c.restore()

    def open_window(c):
        """Window with both sashes swung open: warm room, no cross in the middle."""
        rrect(c, x0 - 22, y0 - 22, ww + 44, hh + 44, 10)
        fs(c, C('#f4efe6'), 6)
        c.save()
        rrect(c, x0, y0, ww, hh, 4)
        c.clip()
        c.rectangle(x0, y0, ww, hh)
        src(c, C('#f2c97e'))
        c.fill()
        ralf_fig(c)
        c.restore()
        if in_window:   # Ralf's arms may reach over the sill
            pass
        for sx in (-1, 1):   # open sashes, seen at an angle
            xa = x0 - 22 if sx < 0 else x0 + ww + 22
            xb = xa + sx * 90
            poly(c, [(xa, y0 - 18), (xb, y0 + 20), (xb, y0 + hh - 20), (xa, y0 + hh + 18)])
            fs(c, C('#f4efe6'), 5)
            poly(c, [(xa + sx * 14, y0 + 6), (xb - sx * 12, y0 + 36), (xb - sx * 12, y0 + hh - 36),
                     (xa + sx * 14, y0 + hh - 6)])
            fs(c, C('#bcd7ea'), 4)

    def draw(c):
        open_window(c)
        shadow(c, kx, 4, 170)
        walking = walk_u < 1
        kw = dict(expr='nervous', look=(0.8, -0.1), arm_b=(20, 60))
        if not tossed:
            kw.update(arm_f=(100, 40), hold_f=held_package(150, 130, '#d94f4f', '#ffd23f'))
        elif t < UNBOX + 0.15:
            kw.update(arm_f=(140, 20), hand_f='open', expr='grin')
        elif t < REWRAP:
            kw.update(arm_f=(30, 60), expr='shock', look=(0.9, -0.3), sweat=0.9)
        elif t < NEWTAG:
            kw.update(arm_f=(30, 60), expr='nervous', look=(0.9, -0.3), sweat=0.5)
        else:   # 'Für Oma' – it comes back to his own family
            kw.update(arm_f=SCRATCH, expr='panic', look=(0.6, -0.4), sweat=1.0)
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
    if in_window and UNBOX <= t < GWRAP0:   # Ralf's reaction mark
        sx, sy = cam.to_screen(x0 + ww / 2 - 20, y0 + 40)
        k = back_out(clamp((t - UNBOX) / 0.2))
        F.ctx.save()
        F.ctx.translate(sx, sy)
        F.ctx.scale(k, k)
        F.ctx.rotate(-0.12)
        fam.bubble(F.ctx, 0, 0, '?!' if t < UNBOX + 0.3 else 'BÄH.', size=60, w=200)
        F.ctx.restore()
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


HOOK_SMALL = 'POV'
HOOK_BIG = 'Du schenkst es weiter'


def hook_ribbon(ctx, t):
    """Hook as a red Christmas ribbon: big gold sentence centred in the band, red 'POV' on a gold tag on top."""
    k = back_out(clamp(t / 0.3))
    cy = 345
    ctx.save()
    ctx.translate(W / 2, cy)
    ctx.scale(k, k)
    x0, x1, h = -412, 412, 120
    # swallow-tail ends (behind, darker)
    for sx in (-1, 1):
        xe = sx * 432
        poly(ctx, [(sx * 360, -h / 2 + 22), (xe, -h / 2 + 22), (sx * 416, 6 + 22), (xe, h / 2 + 22),
                   (sx * 360, h / 2 + 22)])
        fs(ctx, C('#8f1d1d'), 6)
    # main band with a slight wave
    ctx.new_path()
    ctx.move_to(x0, -h / 2)
    ctx.curve_to(-140, -h / 2 - 14, 140, -h / 2 - 14, x1, -h / 2)
    ctx.line_to(x1, h / 2)
    ctx.curve_to(140, h / 2 - 14, -140, h / 2 - 14, x0, h / 2)
    ctx.close_path()
    g = cairo.LinearGradient(0, -h / 2, 0, h / 2)
    g.add_color_stop_rgb(0, 0.88, 0.2, 0.2)
    g.add_color_stop_rgb(0.5, 0.78, 0.1, 0.12)
    g.add_color_stop_rgb(1, 0.6, 0.06, 0.08)
    ctx.set_source(g)
    ctx.fill_preserve()
    src(ctx, OUT)
    ctx.set_line_width(6)
    ctx.stroke()
    # gold edge lines
    for yy in (-h / 2 + 11, h / 2 - 11):
        ctx.move_to(x0 + 10, yy)
        ctx.curve_to(-140, yy - 14, 140, yy - 14, x1 - 10, yy)
    src(ctx, C('#f2c14e'))
    ctx.set_line_width(4)
    ctx.stroke()

    # big gold sentence, centred in the band (shrinks only if it would not fit)
    ctx.select_font_face('Inter', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    size = 80
    ctx.set_font_size(size)
    ext = ctx.text_extents(HOOK_BIG)
    if ext.x_advance > 790:
        size = size * 790 / ext.x_advance
        ctx.set_font_size(size)
        ext = ctx.text_extents(HOOK_BIG)
    y = -9 - (ext.y_bearing + ext.height / 2)      # visual centre on the band's wave (~ -9)
    ctx.move_to(-ext.x_advance / 2, y)
    ctx.text_path(HOOK_BIG)
    src(ctx, (0.25, 0.05, 0.03, 1))
    ctx.set_line_width(10)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke_preserve()
    gg = cairo.LinearGradient(0, y + ext.y_bearing, 0, y + ext.y_bearing + ext.height)
    gg.add_color_stop_rgb(0, 1.0, 0.93, 0.6)
    gg.add_color_stop_rgb(0.55, 0.96, 0.76, 0.25)
    gg.add_color_stop_rgb(1, 0.8, 0.55, 0.12)
    ctx.set_source(gg)
    ctx.fill()

    # bow loops behind a gold tag with a red "POV"
    ty = -h / 2 - 22
    for sx in (-1, 1):
        ctx.save()
        ctx.translate(0, ty + 4)
        ctx.rotate(sx * 0.3)
        ell(ctx, sx * 92, -4, 44, 24)
        fs(ctx, C('#e5484d'), 5)
        ctx.restore()
    ctx.select_font_face('Inter', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(44)
    pe = ctx.text_extents(HOOK_SMALL)
    tw, th = pe.x_advance + 44, 60
    rrect(ctx, -tw / 2, ty - th / 2, tw, th, 18)
    tg = cairo.LinearGradient(0, ty - th / 2, 0, ty + th / 2)
    tg.add_color_stop_rgb(0, 1.0, 0.9, 0.55)
    tg.add_color_stop_rgb(1, 0.9, 0.66, 0.2)
    ctx.set_source(tg)
    ctx.fill_preserve()
    src(ctx, OUT)
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.move_to(-pe.x_advance / 2 - pe.x_bearing / 2, ty - (pe.y_bearing + pe.height / 2))
    ctx.text_path(HOOK_SMALL)
    src(ctx, C('#c8102e'))
    ctx.fill()
    ctx.restore()


def counter_pill(ctx, t):
    if NEWTAG + 0.2 <= t < SH_LOOP:
        lt, txt = t - NEWTAG - 0.2, 'Weitergeschenkt: 24×'
    else:
        lt = None
    if lt is not None:
        k = back_out(clamp(lt / 0.2))
        ctx.save()
        ctx.translate(W / 2, 650)
        ctx.scale(k, k)
        rrect(ctx, -280, -46, 560, 72, 24)
        src(ctx, (0, 0, 0, 0.65))
        ctx.fill()
        text(ctx, txt, 0, 4, 44, (1, 1, 1, 1), outline=OUT, ow=8)
        ctx.restore()
    if SH_LOOP <= t < LOOP_REV + 1.0:
        lt = t - SH_LOOP
        k = back_out(clamp(lt / 0.25)) * (1 - ss(LOOP_REV + 0.75, LOOP_REV + 1.0, t))
        ctx.save()
        ctx.translate(W / 2, 520)
        ctx.rotate(-0.04)
        ctx.scale(k, k)
        rrect(ctx, -330, -70, 660, 120, 28)
        fs(ctx, C('#1b1b1b', 0.85), 8, out=C('#ffd23f'))
        text(ctx, 'Heiligabend 2026', 0, 14, 66, C('#ffd23f'), outline=(0, 0, 0, 1), ow=10)
        ctx.restore()


SHOTS = [(0.0, shot_wide), (SH_KEV, shot_kev), (SH_W2, shot_bubble), (BUB_POP + 0.3, shot_wide), (SH_OMA, shot_oma), (SH_DETAIL, shot_detail), (SH_BACK, shot_oma),
         (SH_WAR, shot_wide), (FLASH, shot_flash), (NOW, shot_wide), (SH_WHISPER, shot_oma), (WRAP, shot_wide),
         (SH_OUT, shot_out), (SH_LOOP, shot_wide), (WINK - 0.25, shot_wink),
         (WINK + 0.75, shot_wide)]


def post(F, t):
    ctx = F.ctx
    ctx.save()
    ctx.identity_matrix()
    fam.vignette(ctx)
    for ft, a in ((REVEAL, 0.35), (SH_WAR + 0.1, 0.4), (RAUS + 0.2, 0.4), (SH_LOOP, 0.4)):
        fam.flash(ctx, t, ft, a)
    if FLASH - 0.15 <= t < FLASH + 0.15 or NOW - 0.1 <= t < NOW + 0.1:   # rewind flash
        ctx.set_source_rgba(1, 0.95, 0.85, 0.6 * (1 - abs(t - (FLASH if t < NOW - 1 else NOW)) / 0.15))
        ctx.paint()
    hook_ribbon(ctx, t)
    year_pill(ctx, t)
    euro_sticker(ctx, t)
    counter_pill(ctx, t)
    meter(ctx, t)
    fam.question_card(ctx, t, CARD, 'OKAY', C('#7fe08a'), C('#0f3a17'),
                      'NO-GO', C('#ff8f8f'), C('#4d0f0f'), size=46, head='Weiterverschenken:')
    fam.subtitles(ctx, t)
    fam.safe_overlay(ctx)
    ctx.restore()
    fam.grain(F, t)


# ------------------------------------------------------------------ audio
def crickets(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    chirp = (np.sin(2 * np.pi * 26 * t) > 0.3) * (np.sin(2 * np.pi * 0.9 * t) > -0.2)
    return np.sin(2 * np.pi * 4300 * t) * chirp * 0.25 * np.minimum(1, t / 0.1)


def rise(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 300 + 900 * (t / dur) ** 1.5
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 * np.minimum(1, (dur - t) / 0.05)


def hiss(dur):
    n = int(max(0.1, dur) * SR)
    t = np.arange(n) / SR
    x = ZT.onepole(ZT.noise(n, 21), 6000) - ZT.onepole(ZT.noise(n, 21), 2500)
    return x * 2.0 * np.minimum(1, t / 0.1) * np.minimum(1, (t[-1] - t) / 0.2)


def slide():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    return ZT.onepole(ZT.noise(n, 31), 900) * 2.0 * np.sin(np.pi * t / 0.35)


def build_audio(path, music=True, sfx=True):
    n = int((END + 0.2) * SR)
    mixb = np.zeros((n, 2))
    put = fam.put_into(mixb, n)
    fam.voices_into(put)
    if not sfx:   # voices only
        return fam.write_wav(mixb, path)
    if music:
        fam.calm(put, 0.0, FREEZE, 0.14)
        fam.calm(put, BUB0, BUB_POP, 0.07, seed=5)
        fam.calm(put, K2, SH_WAR, 0.11, seed=6)
        put(fam.war_drums(FLASH - SH_WAR, bpm=140), SH_WAR, 0.22)
        x = fam.jingle(NOW - FLASH, bpm=168, seed=4)
        put(ZT.onepole(x, 2500), FLASH, 0.16)
        fam.calm(put, SH_WHISPER, WRAP, 0.06, seed=1)
        put(fam.jingle(RAUS - WRAP, bpm=150, seed=2), WRAP, 0.14)
        x = fam.jingle(SH_LOOP - SH_OUT + 0.05, seed=3)
        put(ZT.onepole(x, 1200) * 1.3, SH_OUT, 0.12)
        fam.calm(put, SH_LOOP, END, 0.13, seed=7)
    put(fam.wind(SH_LOOP - SH_OUT), SH_OUT, 0.10)
    # v2: Kevin's embarrassment
    put(ZT.scratch(), FREEZE, 0.45)
    put(crickets(SH_W2 - FREEZE + 0.3), FREEZE + 0.15, 0.22)
    put(ZT.whoosh(0.25), SH_KEV - 0.06, 0.3)
    put(ZT.gulp(), FREEZE + 0.7, 0.6)
    put(rise(1.0), METER0, 0.18)
    put(ZT.ding(2637), METER0 + 1.0, 0.35)
    put(ZT.ding(2637), METER0 + 1.25, 0.3)
    put(hiss(SH_W2 - FREEZE - 0.6), FREEZE + 0.6, 0.12)
    put(ZT.whoosh(0.25), SH_W2 - 0.06, 0.3)
    put(ZT.pop(700), BUB0, 0.45)
    put(slide(), BUB0 + 0.3, 0.35)
    put(fam.tick(), BUB0 + 0.45, 0.3)
    put(fam.tick(), BUB0 + 0.62, 0.3)
    put(ZT.ding(2093), BUB0 + 0.85, 0.35)
    put(fam.rip(60), BUB0 + 1.35, 0.3)
    put(fam.rip(61), BUB0 + 1.6, 0.3)
    put(ZT.pop(420), BUB_POP, 0.6)
    put(hiss(0.9), BUB_POP, 0.12)
    # v2: flashback details
    put(fam.tick(), FLASH + 3 * STEP + 0.6, 0.5)   # phone camera click (2011)
    put(ZT.ding(1760), FLASH + 2 * STEP + 0.36, 0.25)   # DM -> Euro
    # v2: loop ending
    put(ZT.whoosh(0.4), SH_LOOP - 0.15, 0.4)
    put(fam.rip(70), LOOP_RIP, 0.5)
    put(ZT.ding(1568), LOOP_REV, 0.4)
    put(ZT.pop(800), LOOP_REV + 0.05, 0.35)
    put(ZT.scratch(), LOOK, 0.3)
    put(ZT.ding(3136), WINK, 0.35)
    put(ZT.ding(3951), WINK + 0.12, 0.25)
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
