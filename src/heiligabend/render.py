"""HEILIGABEND-RENNEN – Jede peinliche Frage = ein Schluck (Alltagsklar, ~40 s, 9:16).

Kevin sitzt zwischen Onkel Ralf und Tante Doris. Jede Stichelei = Kevin trinkt. Oben laufen zwei Promille-Zähler
(Kevin vs. Tante) wie im Glühwein-Rennen, dazu eine Uhr und ein Fragen-Zähler. Schnellfeuer-Fragen, Kevin reißt die
1,1-‰-Linie ("TAXI BESTELLEN!"), wird mutig und stichelt zurück (Toupet!). Twist: Oma am Tischende hat bei jeder Frage
mitgetrunken (2,3 ‰) – und fragt Kevin nach seiner Freundin. Loop. Frage-Karte.

python3 render.py                       # -> ../../heiligabend-rennen.mp4 (+ -ohne-musik, -nur-stimmen)
python3 render.py extras                # nur die Zusatzfassungen neu muxen
SAFE=1 python3 render.py preview 1 7    # stills -> build/heiligabend/stills/
"""
import math
import os
import random
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'familie'))
import fam  # noqa: E402
from fam import (C, OUT, upright, fs, src, ell, rrect, poly, text, figure, clamp, lerp, ss, eo,  # noqa: E402
                 back_out, blink, Cam, W, H, SR, ZT, cairo)

OUTNAME = 'heiligabend-rennen'

# ------------------------------------------------------------------ timeline
CLINK = 0.10
T1 = 0.25            # Tante: "Na Kevin… immer noch keine Freundin?"           (-> 3.95)
D1 = 3.75            # Kevin: Sekt
R1 = 4.35            # Ralf: "Und, was verdienste so? Mit deinem… Internet-Ding?"  (-> 8.3)
TS1 = 6.10           # Tante sips
D2 = 8.05            # Kevin: Schnaps
T2 = 8.35            # Tante: "Du bist aber dick geworden!" (giggle first)     (-> 11.6)
D3 = 11.30           # Kevin: Glühwein
T3 = 12.05           # Tante: "Wann wird denn geheiratet?"                     (-> 13.6)
D4 = 13.55           # Kevin: Sekt  -> overtakes Tante
R2 = 14.05           # Ralf: "Was macht eigentlich das Studium?"              (-> 15.8)
D5 = 15.75           # Kevin: Schnaps
T4 = 16.10           # Tante: "Hast du zugenommen?"                            (-> 18.0)
K1 = 17.95           # Kevin: "Das hast du schon gefragt! [hic]"               (-> 20.3)
CHUG0, CHUG1 = 20.15, 21.35   # Kevin drinks from the bottle
LINE11 = 20.75       # crosses 1,1 promille -> TAXI BESTELLEN!
K2 = 21.90           # Kevin: "Tante Doris… wann kommst DU eigentlich mal pünktlich? [hic] Und Onkel Ralf… dein Toupet rutscht."
PUENKT = K2 + 3.00
RALF_TURN = K2 + 4.15
TOUPET = K2 + 5.90   # the toupet slides off
SILENCE = K2 + 6.85
TGULP = SILENCE + 0.15   # Tante downs her mug in shock
T5 = SILENCE + 0.95  # Tante: "…Ich hol mir noch'n Glühwein."               (-> +2.1)
SH_OMA = T5 + 2.05   # cut: Oma at the end of the table
O1 = SH_OMA + 0.30   # Oma: "Ich hab bei jeder Frage mitgetrunken… [hic] Kevin, hast du eigentlich 'ne Freundin?"
OMA_KEVIN = O1 + 3.42
GRAB = O1 + 5.75     # Kevin reaches for the bottle again (loop)
CARD = GRAB + 0.65
END = CARD + 3.2

VOICES = [('t1', 'tante', 't1.mp3', T1, None), ('r1', 'ralf', 'r1.mp3', R1, None),
          ('t2', 'tante', 't2.mp3', T2, None), ('t3', 'tante', 't3.mp3', T3, None),
          ('r2', 'ralf', 'r2.mp3', R2, None), ('t4', 'tante', 't4.mp3', T4, None),
          ('k1', 'kevin', 'k1.mp3', K1, None), ('k2', 'kevin', 'k2.mp3', K2, None),
          ('t5', 'tante', 't5.mp3', T5, None), ('o1', 'oma', 'o1.mp3', O1, None)]

SUB_LINES = [
    (T1, 'tante', 3.3, [('Na', 0.06), ('Kevin…', 0.57), ('immer', 1.86), ('noch', 2.16), ('keine', 2.34),
                        ('Freundin?', 2.64)], {'Freundin?'}),
    (R1, 'ralf', 3.66, [('Und,', 0.09), ('was', 0.72), ('verdienste', 0.90), ('so?', 1.41), ('Mit', 1.92),
                        ('deinem…', 2.13), ('Internet-Ding?', 2.73)], {'verdienste', 'Internet-Ding?'}),
    (T2, 'tante', 2.91, [('Du', 1.20), ('bist', 1.41), ('aber', 1.68), ('dick', 1.92), ('geworden!', 2.22)],
     {'dick'}),
    (T3, 'tante', 1.53, [('Wann', 0.18), ('wird', 0.39), ('denn', 0.54), ('geheiratet?', 0.69)], {'geheiratet?'}),
    (R2, 'ralf', 1.68, [('Was', 0.12), ('macht', 0.33), ('eigentlich', 0.54), ('das', 0.90), ('Studium?', 1.05)],
     {'Studium?'}),
    (T4, 'tante', 1.77, [('Hast', 0.24), ('du', 0.60), ('zugenommen?', 0.75)], {'zugenommen?'}),
    (K1, 'kevin', 1.83, [('Das', 0.06), ('hast', 0.30), ('du', 0.54), ('SCHON', 0.63), ('gefragt!', 0.90)],
     {'SCHON'}),
    (K2, 'kevin', 3.66, [('Tante', 0.06), ('Doris…', 0.45), ('wann', 1.41), ('kommst', 1.65), ('DU', 2.07),
                         ('eigentlich', 2.34), ('mal', 2.82), ('pünktlich?', 3.00)], {'DU', 'pünktlich?'}),
    (K2 + 4.2, 'kevin', 2.6, [('Und', 0.06), ('Onkel', 0.33), ('Ralf…', 0.63), ('dein', 1.47), ('Toupet', 1.68),
                              ('rutscht.', 2.13)], {'Toupet'}),
    (T5, 'tante', 1.77, [('…Ich', 0.15), ('hol', 0.45), ('mir', 0.69), ("noch'n", 0.84), ('Glühwein.', 1.11)],
     {'Glühwein.'}),
    (O1, 'oma', 2.7, [('Ich', 0.03), ('hab', 0.30), ('bei', 0.51), ('JEDER', 0.78), ('Frage', 1.32),
                      ('mitgetrunken…', 1.77)], {'JEDER', 'mitgetrunken…'}),
    (O1 + 3.4, 'oma', 2.27, [('Kevin,', 0.02), ('hast', 0.80), ('du', 1.07), ('eigentlich', 1.16), ("'ne", 1.49),
                             ('Freundin?', 1.64)], {'Freundin?'}),
]

fam.ks.SUB_COL['ralf'] = C('#8fd0ff')
fam.setup('heiligabend', VOICES, SUB_LINES)
mouth, talking = fam.mouth, fam.talking
TABLE_Y, HEAD_Y = fam.TABLE_Y, fam.HEAD_Y
KEVIN, OMA, TANTE = fam.ks.KEVIN, fam.OMA, fam.TANTE
RALF_X, KEV_X, TANTE_X, OMA_X = -320.0, 0.0, 320.0, -860.0
RALF = dict(fam.ks.person_style(5), hair_style='opa', top_kind='shirt', hair=C('#9a9a9a'), top=C('#556070'),
            detail=2, head_rx=90, head_ry=96, eye_scale=0.85, torso=200, shoulder_w=78)

# ------------------------------------------------------------------ the race
DUR = 0.75   # one sip
KEV_DRINKS = [(D1, 'sekt', 0.2), (D2, 'schnaps', 0.2), (D3, 'gluehwein', 0.3), (D4, 'sekt', 0.15),
              (D5, 'schnaps', 0.15)]
TANTE_DRINKS = [(TS1, 0.1), (TGULP, 0.6)]
QUESTIONS = [T1 + 0.6, R1 + 0.7, T2 + 1.3, T3 + 0.2, R2 + 0.2, T4 + 0.3, OMA_KEVIN]


def drink_phase(t, t0, dur=DUR):
    """0 = arm down, 1 = glass at the mouth (tilted)."""
    lt = (t - t0) / dur
    if not 0 <= lt < 1:
        return 0.0
    return ss(0.0, 0.3, lt) * (1 - ss(0.75, 1.0, lt))


def kev_promille(t):
    p = 0.0
    for t0, _, add in KEV_DRINKS:
        p += add * ss(t0 + 0.35, t0 + 0.7, t)
    p += 0.4 * ss(CHUG0 + 0.2, CHUG1 - 0.1, t)
    p += 0.15 * ss(GRAB + 0.3, GRAB + 0.9, t)
    return p


def tante_promille(t):
    p = 0.5
    for t0, add in TANTE_DRINKS:
        p += add * ss(t0 + 0.3, t0 + 0.8, t)
    return p


OMA_FINAL = 2.3


def oma_promille(t):
    return OMA_FINAL * ss(SH_OMA + 0.15, SH_OMA + 1.3, t)


def drunk(p):
    return clamp(p / 1.4)


def questions(t):
    return sum(1 for q in QUESTIONS if t >= q)


# ------------------------------------------------------------------ props
def sekt_glass(c, fill=1.0):
    c.new_path()
    c.move_to(-16, -110)
    c.line_to(16, -110)
    c.line_to(11, -40)
    c.curve_to(8, -30, -8, -30, -11, -40)
    c.close_path()
    fs(c, (0.88, 0.95, 1.0, 0.6), 4)
    if fill > 0:
        c.save()
        c.rectangle(-20, -40 - 62 * fill, 40, 62 * fill)
        c.clip()
        c.move_to(-16, -110)
        c.line_to(16, -110)
        c.line_to(11, -40)
        c.curve_to(8, -30, -8, -30, -11, -40)
        c.close_path()
        src(c, C('#f2d45c'))
        c.fill()
        c.restore()
    rrect(c, -3, -34, 6, 30, 2)
    fs(c, (0.88, 0.95, 1.0, 0.9), 3)
    ell(c, 0, -4, 20, 5)
    fs(c, (0.88, 0.95, 1.0, 0.9), 3)


def shot_glass(c, fill=1.0):
    poly(c, [(-18, -56), (18, -56), (14, 0), (-14, 0)])
    fs(c, (0.88, 0.95, 1.0, 0.6), 4)
    if fill > 0:
        h = 46 * fill
        poly(c, [(-16 + 2 * (1 - fill), -4 - h), (16 - 2 * (1 - fill), -4 - h), (13, -4), (-13, -4)])
        src(c, (1, 1, 1, 0.85))
        c.fill()


def mug(c, fill=1.0, col='#c9302c'):
    rrect(c, -30, -78, 60, 78, 10)
    fs(c, C(col), 5)
    c.new_path()
    c.arc(34, -42, 18, -math.pi / 2, math.pi / 2)
    src(c, OUT)
    c.set_line_width(13)
    c.stroke_preserve()
    src(c, C(col))
    c.set_line_width(6)
    c.stroke()
    for k in range(3):   # white stars
        ell(c, -14 + k * 14, -40 + (k % 2) * 12, 4, 4)
        src(c, (1, 1, 1, 0.9))
        c.fill()
    if fill > 0.2:
        ell(c, 0, -76, 26, 6)
        fs(c, C('#6e1420'), 2)


def bottle(c, label='SEKT', col='#2b6e3a', lab='#f4e3b0', s=1.0):
    c.save()
    c.scale(s, s)
    c.new_path()
    c.move_to(-28, 0)
    c.line_to(-28, -120)
    c.curve_to(-28, -150, -10, -160, -10, -185)
    c.line_to(-10, -215)
    c.line_to(10, -215)
    c.line_to(10, -185)
    c.curve_to(10, -160, 28, -150, 28, -120)
    c.line_to(28, 0)
    c.close_path()
    fs(c, C(col), 5)
    rrect(c, -11, -232, 22, 24, 4)
    fs(c, C('#e0b23a'), 4)
    rrect(c, -24, -100, 48, 50, 5)
    fs(c, C(lab), 3)
    text(c, label, 0, -68, 13 if len(label) > 5 else 15, C('#7a1f1f'))
    c.restore()


def drink_item(kind, tilt=0.0, fill=1.0):
    def f(c):
        c.translate(0, 34)
        c.rotate(-tilt)
        if kind == 'sekt':
            sekt_glass(c, fill)
        elif kind == 'schnaps':
            shot_glass(c, fill)
        elif kind == 'gluehwein':
            mug(c, fill)
        elif kind == 'bottle':
            c.translate(0, 60)
            bottle(c, s=0.8)
        elif kind == 'eier':
            c.translate(0, 60)
            bottle(c, 'EIERLIKÖR', '#f2d25c', '#fffdf3', s=0.8)
    return upright(f)


DRINK_ARM = (142, 140)


def drink_pose(kw, kind, ph, rest=(30, 60), hold_rest=True):
    """Blend arm from resting (glass in hand on the table) to the mouth."""
    if ph <= 0 and not hold_rest:
        return
    a0, a1 = rest
    kw['arm_f'] = (lerp(a0, DRINK_ARM[0], ph), lerp(a1, DRINK_ARM[1], ph))
    kw['hold_f'] = drink_item(kind, tilt=1.1 * ph, fill=1 - 0.9 * ss(0.5, 1.0, ph))
    if ph > 0.6:
        kw['expr'] = 'sip'
        kw['mouth'] = 0.0
    kw['head_tilt'] = -9 * ph


# ------------------------------------------------------------------ drunk faces
def rosy(amount, nose=True):
    def f(ctx, cx, cy, rx, ry, lw):
        if amount < 0.02:
            return
        for sx in (-1, 1):
            ell(ctx, cx + sx * rx * 0.52, cy + ry * 0.22, rx * 0.24, ry * 0.14)
            src(ctx, (1, 0.25, 0.3, 0.55 * amount))
            ctx.fill()
        if nose:
            ell(ctx, cx + rx * 0.06, cy + ry * 0.06, rx * 0.13, ry * 0.11)
            src(ctx, (0.95, 0.2, 0.25, 0.6 * amount))
            ctx.fill()
    return f


def combine(*fns):
    def f(*a):
        for fn in fns:
            if fn:
                fn(*a)
    return f


def hiccup_bubble(ctx, sx, sy, t, t0, txt='hicks!'):
    lt = t - t0
    if not 0 <= lt < 0.75:
        return
    k = back_out(clamp(lt / 0.18))
    a = 1 - ss(0.55, 0.75, lt)
    ctx.save()
    ctx.translate(sx, sy - 40 * lt)
    ctx.scale(max(k, 1e-3), max(k, 1e-3))
    ctx.rotate(-0.12)
    rrect(ctx, -95, -42, 190, 70, 30)
    fs(ctx, (1, 1, 1, a), 5, out=(0.1, 0.1, 0.1, a))
    text(ctx, txt, 0, 10, 38, (0.75, 0.15, 0.2, a))
    ctx.restore()


KEV_HIC = [K1 + 1.95, K2 + 3.85]
OMA_HIC = [O1 + 2.85]


def kevin_fig(c, t, x=KEV_X, y=0.0, s=1.0, **kw):
    bl = kw.pop('blush', 0.0)
    kw.setdefault('blink', blink(t, 0.3))
    if 'mouth' not in kw:
        kw['mouth'] = mouth('kevin', t)
    kw.setdefault('squash', 1 + 0.012 * math.sin(t * 2.6))
    sweat = fam.ks.sweat_drops(kw.pop('sweat_amt', 0.0), t)

    def he(ctx, cx, cy, rx, ry, lw):
        if bl > 0.01:   # red, glowing face
            ctx.save()
            ell(ctx, cx, cy, rx, ry)
            ctx.clip()
            g = cairo.RadialGradient(cx, cy + ry * 0.25, rx * 0.1, cx, cy + ry * 0.2, rx * 1.15)
            g.add_color_stop_rgba(0, 1, 0.15, 0.15, 0.35 * bl)
            g.add_color_stop_rgba(0.6, 1, 0.2, 0.2, 0.18 * bl)
            g.add_color_stop_rgba(1, 1, 0.2, 0.2, 0.0)
            ctx.set_source(g)
            ctx.paint()
            ctx.restore()
        rosy(bl, nose=True)(ctx, cx, cy, rx, ry, lw)
        sweat(ctx, cx, cy, rx, ry, lw)
    figure(c, KEVIN, x, y, s, head_extra=he, **kw)


def hic_jump(t, times):
    j = 0.0
    for h in times:
        j = max(j, math.sin(math.pi * clamp((t - h) / 0.22)))
    return j


def kevin_kw(t):
    p = kev_promille(t)
    d = drunk(p)
    kw = dict(face=1, arm_b=(20, 60), expr='nervous' if t < CHUG0 else 'smirk', look=(0.85, 0.0),
              blush=0.9 * d, lean=5 * d * math.sin(t * 2.2))
    y = -16 * hic_jump(t, KEV_HIC)
    # who is talking -> look at them
    if talking('ralf', t):
        kw.update(face=-1, look=(0.85, 0.0))
    if t < CLINK + 0.4:   # clinking glasses
        kw.update(expr='grin', arm_f=(80, 20), hold_f=drink_item('sekt'))
        return y, kw
    # sips
    for t0, kind, _ in KEV_DRINKS:
        if t0 <= t < t0 + DUR:
            drink_pose(kw, kind, drink_phase(t, t0))
            return y, kw
    if CHUG0 <= t < CHUG1:   # bottle, longer
        ph = ss(CHUG0, CHUG0 + 0.25, t) * (1 - ss(CHUG1 - 0.2, CHUG1, t))
        kw.update(arm_f=(lerp(30, 150, ph), lerp(60, 150, ph)), hold_f=drink_item('bottle', 1.6 * ph),
                  expr='sip', mouth=0.0, head_tilt=-16 * ph)
        return y, kw
    if K1 <= t < CHUG0:
        kw.update(face=1, expr='shout' if talking('kevin', t) else 'bored', look=(0.85, 0.1),
                  arm_f=(60, 40), hand_f='open', brow_extra=10)
    elif K2 <= t < RALF_TURN:   # brave: points at Tante
        kw.update(face=1, expr='smug' if not talking('kevin', t) else 'talk', look=(0.9, 0.0), arm_f=(78, 42),
                  hand_f='point', lean=4 + 4 * d * math.sin(t * 2.2))
        if t >= PUENKT:
            kw['expr'] = 'smirk'
    elif RALF_TURN <= t < SILENCE:   # turns to Ralf
        kw.update(face=-1, expr='smug' if not talking('kevin', t) else 'talk', look=(0.9, -0.05), arm_f=(78, 42),
                  hand_f='point')
    elif SILENCE <= t < SH_OMA:
        kw.update(face=1, expr='smirk', look=(0.0, 0.1), arm_f=(30, 60))
    elif t >= SH_OMA:
        kw.update(face=-1, expr='smirk', look=(0.9, 0.0), arm_f=(30, 60))
        if t >= OMA_KEVIN:
            kw.update(expr='nervous', look=(0.9, 0.05), sweat_amt=0.8)
        if t >= GRAB:
            ph = ss(GRAB, GRAB + 0.25, t)
            kw.update(arm_f=(lerp(30, 150, ph), lerp(60, 150, ph)), hold_f=drink_item('bottle', 1.6 * ph),
                      expr='sip', mouth=0.0, head_tilt=-16 * ph)
    else:   # between questions: glum, glass in hand
        kw.update(arm_f=(30, 60))
        if t >= D3 + DUR:
            kw['expr'] = 'bored'
        if talking('tante', t) or talking('ralf', t):
            kw['expr'] = 'nervous'
    return y, kw


# ------------------------------------------------------------------ Onkel Ralf (toupet)
def toupet_state(t):
    """(dx, dy, rot) offset of the toupet; None while still on the head."""
    lt = t - TOUPET
    if lt < 0:
        return 0.0, 0.0, 0.0
    u = clamp(lt / 0.55)
    dx = -70 * eo(u)
    dy = 260 * u * u
    return dx, dy, -1.2 * eo(u)


def toupet(ctx, cx, cy, rx, ry, lw, t):
    dx, dy, rot = toupet_state(t)
    if dy > 200:
        return
    ctx.save()
    ctx.translate(cx + dx, cy - ry * 0.80 + dy)
    ctx.scale(1.08, 1.25)
    ctx.rotate(rot)
    ctx.new_path()
    ctx.move_to(-rx * 0.85, ry * 0.18)
    ctx.curve_to(-rx * 0.9, -ry * 0.42, rx * 0.9, -ry * 0.42, rx * 0.85, ry * 0.18)
    ctx.curve_to(rx * 0.5, ry * 0.02, rx * 0.2, ry * 0.2, 0, ry * 0.05)
    ctx.curve_to(-rx * 0.2, ry * 0.2, -rx * 0.5, ry * 0.02, -rx * 0.85, ry * 0.18)
    ctx.close_path()
    fs(ctx, C('#3a2216'), lw)
    for k in range(4):
        ctx.move_to(-rx * 0.5 + k * rx * 0.3, -ry * 0.16)
        ctx.curve_to(-rx * 0.4 + k * rx * 0.3, -ry * 0.28, -rx * 0.3 + k * rx * 0.3, -ry * 0.2, -rx * 0.25 + k * rx * 0.3, -ry * 0.1)
    src(ctx, (0.65, 0.45, 0.3, 0.9))
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.restore()


def ralf_extra(t, rosy_amt):
    def f(ctx, cx, cy, rx, ry, lw):
        rosy(rosy_amt)(ctx, cx, cy, rx, ry, lw)
        ctx.new_path()   # moustache
        ctx.move_to(cx - rx * 0.42, cy + ry * 0.28)
        ctx.curve_to(cx - rx * 0.2, cy + ry * 0.12, cx + rx * 0.2, cy + ry * 0.12, cx + rx * 0.42, cy + ry * 0.28)
        ctx.curve_to(cx + rx * 0.2, cy + ry * 0.2, cx - rx * 0.2, cy + ry * 0.2, cx - rx * 0.42, cy + ry * 0.28)
        ctx.close_path()
        fs(ctx, C('#5a4636'), lw * 0.8)
        toupet(ctx, cx, cy, rx, ry, lw, t)
    return f


def ralf(c, t):
    kw = dict(face=1, expr='smug', look=(0.85, 0.0), arm_f=(30, 60), arm_b=(20, 60),
              hold_f=drink_item('gluehwein'), mouth=mouth('ralf', t), blink=blink(t, 1.1),
              lean=2.5 * math.sin(t * 1.9 + 1))
    if talking('ralf', t):
        kw.update(expr='talk' if mouth('ralf', t) > 0.2 else 'smug', arm_f=(75, 30), hold_f=None, hand_f='open')
    elif t < CLINK + 0.4:
        kw.update(arm_f=(80, 20), expr='grin')
    elif T1 <= t < R1 or T2 <= t < R2:
        kw.update(expr='smirk')
    if K2 <= t < RALF_TURN:
        kw.update(expr='grin', look=(0.85, 0.0))
    if RALF_TURN <= t < TOUPET:
        kw.update(expr='surprised', look=(0.85, 0.0))
    if TOUPET <= t < SH_OMA + 30:
        if t < TOUPET + 0.6:
            kw.update(expr='shock', arm_f=(lerp(30, 165, ss(TOUPET, TOUPET + 0.25, t)), 60), hold_f=None,
                      hand_f='open')
        else:
            kw.update(expr='panic' if t < SH_OMA else 'nervous', arm_f=(165, 60), hold_f=None, hand_f='open',
                      sweat=0.8, look=(0.3, 0.6) if t < SH_OMA else (-0.8, 0.0))
    if t >= SH_OMA and t < TOUPET:
        kw['look'] = (-0.8, 0.0)
    kw['head_extra'] = ralf_extra(t, 0.45)
    figure(c, RALF, RALF_X, 0, 1.0, **kw)


def toupet_on_table(c, t):
    dx, dy, rot = toupet_state(t)
    if t < TOUPET or dy <= 200:
        return
    c.save()
    c.translate(RALF_X + 20, TABLE_Y - 8)
    c.rotate(0.25)
    c.new_path()
    c.move_to(-75, 0)
    c.curve_to(-80, -45, 80, -45, 75, 0)
    c.curve_to(30, -10, -30, -10, -75, 0)
    c.close_path()
    fs(c, C('#3a2216'), 6)
    c.restore()


# ------------------------------------------------------------------ Tante Doris
def tante(c, t):
    p = tante_promille(t)
    d = drunk(p)
    kw = dict(face=-1, expr='smug', look=(0.85, 0.0), arm_f=(30, 60), arm_b=(20, 60),
              hold_f=drink_item('gluehwein'), lean=3 * d * math.sin(t * 2.0 + 2),
              head_extra=rosy(0.4 + 0.6 * d))
    if talking('tante', t):
        kw.update(expr='talk' if mouth('tante', t) > 0.2 else 'smirk', arm_f=(62, 45), hold_f=None, hand_f='point')
        if T2 <= t < T2 + 1.15:   # giggling first
            kw.update(expr='laugh', arm_f=(120, 120), hand_f='open')
    elif t < CLINK + 0.4:
        kw.update(arm_f=(80, 20), expr='grin')
    for t0, _ in TANTE_DRINKS[:1]:
        if t0 <= t < t0 + DUR:
            drink_pose(kw, 'gluehwein', drink_phase(t, t0))
    if D4 + 0.4 <= t < D4 + 1.6:   # Kevin overtakes: she looks surprised
        kw.update(expr='surprised', look=(0.85, 0.0))
    if K2 <= t < RALF_TURN:   # gets attacked
        kw.update(expr='surprised' if t < PUENKT else 'shock', look=(0.85, 0.0), hold_f=drink_item('gluehwein'),
                  arm_f=(30, 60))
    if RALF_TURN <= t < TGULP:
        kw.update(expr='shock', look=(0.85, 0.0), arm_f=(30, 60))
    if TGULP <= t < TGULP + 0.9:   # downs the whole mug
        ph = ss(TGULP, TGULP + 0.2, t) * (1 - ss(TGULP + 0.7, TGULP + 0.9, t))
        kw.update(arm_f=(lerp(30, DRINK_ARM[0] + 8, ph), lerp(60, DRINK_ARM[1] + 10, ph)),
                  hold_f=drink_item('gluehwein', 1.5 * ph, 1 - ss(0.3, 1.0, ph)), expr='sip', mouth=0.0,
                  head_tilt=-15 * ph)
    elif TGULP + 0.9 <= t:
        kw.update(expr='nervous' if not talking('tante', t) else 'talk', look=(0.3, 0.3), arm_f=(30, 60),
                  hold_f=drink_item('gluehwein', 0.0, 0.0))
    kw['mouth'] = kw.get('mouth', mouth('tante', t))
    kw['blink'] = blink(t, 2.4)
    figure(c, TANTE, TANTE_X, 0, 1.0, **kw)


# ------------------------------------------------------------------ Oma at the end of the table
def oma(c, t):
    p = oma_promille(t) if t >= SH_OMA else 1.0
    d = drunk(p)
    kw = dict(face=1, expr='smirk', look=(0.85, 0.0), arm_f=(30, 60), arm_b=(20, 60),
              hold_f=drink_item('eier'), mouth=mouth('oma', t), blink=blink(t, 1.7),
              lean=7 * d * math.sin(t * 1.6), head_tilt=6 * d * math.sin(t * 1.3 + 1),
              head_extra=rosy(0.5 + 0.5 * d))
    if t >= SH_OMA:
        if talking('oma', t):
            kw['expr'] = 'talk' if mouth('oma', t) > 0.2 else 'smirk'
        if SH_OMA <= t < SH_OMA + 0.5:   # raises the bottle: cheers!
            kw.update(arm_f=(130, 30), expr='grin')
        if t >= OMA_KEVIN:
            kw.update(look=(0.9, -0.05), arm_f=(90, 20), hand_f='point', hold_f=None)
            if not talking('oma', t):
                kw['expr'] = 'wink'
    y = -14 * hic_jump(t, OMA_HIC)
    figure(c, OMA, OMA_X, y, 1.0, **kw)


def oma_bottles(c):
    for k, (x, rot) in enumerate(((-170, -1.45), (-60, 0.0), (55, 0.0))):
        c.save()
        c.translate(OMA_X + x + 120, TABLE_Y + 10 if rot == 0 else TABLE_Y - 18)
        c.rotate(rot)
        bottle(c, 'EIERLIKÖR', '#f2d25c', '#fffdf3', s=0.7)
        c.restore()


# ------------------------------------------------------------------ scene
def table_props(c, t):
    """Kevin's next drinks waiting on the table (the empties pile up in front of him)."""
    done = sum(1 for t0, _, _ in KEV_DRINKS if t >= t0 + DUR)
    for k in range(done):
        kind = KEV_DRINKS[k][1]
        c.save()
        c.translate(KEV_X - 150 + k * 52, TABLE_Y + 12)
        c.scale(0.7, 0.7)
        if kind == 'sekt':
            sekt_glass(c, 0.0)
        elif kind == 'schnaps':
            shot_glass(c, 0.0)
        else:
            mug(c, 0.0)
        c.restore()
    if t < CHUG0:   # the bottle waits
        c.save()
        c.translate(KEV_X + 130, TABLE_Y + 12)
        bottle(c, s=0.75)
        c.restore()


def table_scene(F, cam, t, bg_blur=0.9):
    F.draw(cam, lambda c: fam.room_back(c, t))
    F.blur(bg_blur)
    ky, kkw = kevin_kw(t)

    def draw(c):
        oma(c, t)
        ralf(c, t)
        tante(c, t)
        kevin_fig(c, t, KEV_X, y=ky, **kkw)
        fam.table_front(c, t)
        oma_bottles(c)
        table_props(c, t)
        toupet_on_table(c, t)
    F.hero(cam, draw, ga=0.0)
    return cam


WIDE = (0, -500, 0.95)
OMA_CAM = (-430, -540, 0.80)


def shot_wide(F, t):
    cam = Cam(*WIDE)
    table_scene(F, cam, t)
    for h in KEV_HIC:
        sx, sy = cam.to_screen(KEV_X + 150, -880)
        hiccup_bubble(F.ctx, sx, sy, t, h)
    if TOUPET <= t < TOUPET + 0.45:
        sx, sy = cam.to_screen(RALF_X, -800)
        fam.radial_lines(F.ctx, sx, sy, 1 - (t - TOUPET) / 0.45, t, col=(1, 0.9, 0.4))


def shot_oma(F, t):
    lt = t - SH_OMA
    cam = Cam(OMA_CAM[0], OMA_CAM[1], lerp(0.84, 0.80, eo(clamp(lt / 0.6))))
    table_scene(F, cam, t)
    for h in OMA_HIC:
        sx, sy = cam.to_screen(OMA_X + 140, -880)
        hiccup_bubble(F.ctx, sx, sy, t, h)
    if lt < 0.4:
        fam.radial_lines(F.ctx, *cam.to_screen(OMA_X, -650), 1 - lt / 0.4, t, col=(1, 0.9, 0.4))


SHOTS = [(0.0, shot_wide), (SH_OMA, shot_oma)]


# ------------------------------------------------------------------ HUD
HOOK_SMALL = 'POV'
HOOK_BIG = 'Jede Frage = ein Schluck'


def hook_ribbon(ctx, t):
    """Red ribbon with the rule of the game, red 'POV' on a gold tag."""
    k = back_out(clamp(t / 0.3))
    ctx.save()
    ctx.translate(W / 2, 330)
    ctx.scale(max(k, 1e-3), max(k, 1e-3))
    x0, x1, h = -412, 412, 112
    for sx in (-1, 1):
        xe = sx * 432
        poly(ctx, [(sx * 360, -h / 2 + 22), (xe, -h / 2 + 22), (sx * 416, 28), (xe, h / 2 + 22), (sx * 360, h / 2 + 22)])
        fs(ctx, C('#8f1d1d'), 6)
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
    ctx.select_font_face('Inter', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    size = 72
    ctx.set_font_size(size)
    ext = ctx.text_extents(HOOK_BIG)
    if ext.x_advance > 780:
        size = size * 780 / ext.x_advance
        ctx.set_font_size(size)
        ext = ctx.text_extents(HOOK_BIG)
    y = -9 - (ext.y_bearing + ext.height / 2)
    ctx.move_to(-ext.x_advance / 2, y)
    ctx.text_path(HOOK_BIG)
    src(ctx, (0.25, 0.05, 0.03, 1))
    ctx.set_line_width(10)
    ctx.stroke_preserve()
    gg = cairo.LinearGradient(0, y + ext.y_bearing, 0, y + ext.y_bearing + ext.height)
    gg.add_color_stop_rgb(0, 1.0, 0.95, 0.65)
    gg.add_color_stop_rgb(1, 0.95, 0.72, 0.2)
    ctx.set_source(gg)
    ctx.fill()
    ty = -h / 2 - 18
    ctx.set_font_size(40)
    pe = ctx.text_extents(HOOK_SMALL)
    tw, th = pe.x_advance + 40, 54
    rrect(ctx, -tw / 2, ty - th / 2, tw, th, 16)
    fs(ctx, C('#ffd23f'), 5)
    ctx.move_to(-pe.x_advance / 2 - pe.x_bearing / 2, ty - (pe.y_bearing + pe.height / 2))
    ctx.text_path(HOOK_SMALL)
    src(ctx, C('#c8102e'))
    ctx.fill()
    ctx.restore()


def fmt(p):
    return f'{p:.1f}'.replace('.', ',') + ' ‰'


def counter_box(ctx, x, y, label, col, p, leader=False, w=300, h=138, big=1.0, fsz=66):
    danger = p >= 1.1
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(big, 1e-3), max(big, 1e-3))
    rrect(ctx, -w / 2, -h / 2, w, h, 26)
    fs(ctx, C('#7a0f14', 0.92) if danger else (0.06, 0.06, 0.08, 0.82), 6, out=C(col))
    text(ctx, label, 0, -h / 2 + 40, 32, C(col))
    text(ctx, fmt(p), 0, h / 2 - 22, fsz, C('#ffe14d') if danger else (1, 1, 1, 1), outline=OUT, ow=8)
    # fill bar against the 1,1 line
    bw = w - 50
    rrect(ctx, -bw / 2, h / 2 + 10, bw, 16, 8)
    src(ctx, (0, 0, 0, 0.55))
    ctx.fill()
    fr = clamp(p / 1.6)
    if fr > 0:
        rrect(ctx, -bw / 2, h / 2 + 10, bw * fr, 16, 8)
        src(ctx, C('#e5484d') if danger else C(col))
        ctx.fill()
    lx = -bw / 2 + bw * 1.1 / 1.6
    ctx.move_to(lx, h / 2 + 4)
    ctx.line_to(lx, h / 2 + 32)
    src(ctx, (1, 1, 1, 0.95))
    ctx.set_line_width(4)
    ctx.stroke()
    if leader:
        rrect(ctx, -58, -h / 2 - 26, 116, 38, 14)
        fs(ctx, C('#ffd23f'), 4)
        text(ctx, 'VORNE', 0, -h / 2 + 2, 24, C('#1b1b1b'))
    ctx.restore()


def clock(t):
    m = 18 * 60 + int((t / END) * 330)
    return f'{m // 60:02d}:{m % 60:02d}'


def hud(ctx, t):
    if t >= CARD + 0.2:
        return
    kp, tp = kev_promille(t), tante_promille(t)
    pop_k = 1 + 0.14 * max([math.exp(-max(0.0, t - (t0 + 0.7)) * 8) * (t >= t0 + 0.35) for t0, _, _ in KEV_DRINKS]
                           + [0.0])
    counter_box(ctx, 265, 520, 'KEVIN', '#ffb14a', kp, leader=kp > tp + 0.01 and t < SH_OMA, big=pop_k)
    counter_box(ctx, 815, 520, 'TANTE', '#7fe08a', tp, leader=tp > kp + 0.01 and t < SH_OMA)
    if t >= SH_OMA + 0.1:
        oma_counter(ctx, t)
        return
    # clock + question counter in the middle
    ctx.save()
    ctx.translate(W / 2, 505)
    rrect(ctx, -92, -50, 184, 120, 22)
    fs(ctx, (0.06, 0.06, 0.08, 0.8), 5, out=C('#ffffff'))
    text(ctx, clock(t), 0, 2, 44, (1, 1, 1, 1))
    q = questions(t)
    text(ctx, f'Fragen: {q}', 0, 50, 28, C('#ff8f8f'))
    ctx.restore()
    # overtaking moment
    lt = t - (D4 + 0.55)
    if 0 <= lt < 1.3:
        k = back_out(clamp(lt / 0.2)) * (1 - ss(1.1, 1.3, lt))
        ctx.save()
        ctx.translate(265, 680)
        ctx.rotate(-0.08)
        ctx.scale(max(k, 1e-3), max(k, 1e-3))
        rrect(ctx, -150, -40, 300, 76, 20)
        fs(ctx, C('#ffd23f'), 6)
        text(ctx, 'ÜBERHOLT!', 0, 14, 44, C('#c9302c'))
        ctx.restore()


def oma_counter(ctx, t):
    if not SH_OMA + 0.1 <= t < CARD + 0.2:
        return
    lt = t - SH_OMA - 0.1
    k = back_out(clamp(lt / 0.3))
    ctx.save()
    ctx.translate(W / 2, 535)
    ctx.scale(max(k, 1e-3), max(k, 1e-3))
    counter_box(ctx, 0, 0, 'OMA', '#d9b0ff', oma_promille(t), w=232, h=170, big=1.0, fsz=56)
    if t > SH_OMA + 1.35:   # crown
        kk = back_out(clamp((t - SH_OMA - 1.35) / 0.25))
        ctx.save()
        ctx.translate(0, -100)
        ctx.scale(0.7, 0.7)
        ctx.scale(max(kk, 1e-3), max(kk, 1e-3))
        poly(ctx, [(-70, 24), (-80, -34), (-38, -4), (0, -48), (38, -4), (80, -34), (70, 24)])
        fs(ctx, C('#ffd23f'), 6)
        for x in (-40, 0, 40):
            ell(ctx, x, 8, 8, 8)
            src(ctx, C('#e5484d'))
            ctx.fill()
        ctx.restore()
        text(ctx, 'SIEGERIN', 0, 150, 44, C('#ffd23f'), outline=OUT, ow=9)
    ctx.restore()


def taxi_stamp(ctx, t):
    lt = t - LINE11
    if not 0 <= lt < 1.25:
        return
    a = 1 - ss(1.05, 1.25, lt)
    if lt < 0.6:   # red flash over the screen
        ctx.set_source_rgba(0.9, 0.05, 0.1, 0.25 * (1 - lt / 0.6))
        ctx.paint()
    k = lerp(2.2, 1.0, eo(clamp(lt / 0.16)))
    ctx.save()
    ctx.translate(W / 2, 860)
    ctx.rotate(-0.12)
    ctx.scale(max(k, 1e-3), max(k, 1e-3))
    rrect(ctx, -330, -95, 660, 190, 24)
    src(ctx, (1, 1, 1, 0.85 * a))
    ctx.fill_preserve()
    src(ctx, (0.85, 0.08, 0.12, a))
    ctx.set_line_width(14)
    ctx.stroke()
    text(ctx, 'TAXI BESTELLEN!', 0, -8, 70, (0.85, 0.08, 0.12, a))
    text(ctx, 'ab 1,1 ‰ absolut fahruntüchtig', 0, 56, 32, (0.25, 0.25, 0.25, a))
    ctx.restore()


def question_card(ctx, t):
    lt = t - CARD
    if lt < 0:
        return
    k = back_out(clamp(lt / 0.3))
    ctx.save()
    ctx.translate(W / 2, 640)
    ctx.scale(max(k, 1e-3), max(k, 1e-3))
    rrect(ctx, -420, -150, 840, 330, 40)
    fs(ctx, (0.06, 0.06, 0.08, 0.88), 8, out=C('#ffd23f'))
    text(ctx, 'Welche Frage kam', 0, -60, 60, (1, 1, 1, 1), outline=OUT, ow=10)
    text(ctx, 'bei DIR an Heiligabend?', 0, 12, 56, C('#ffd23f'), outline=OUT, ow=10)
    bob = 10 * math.sin(t * 7)
    ctx.save()
    ctx.translate(0, 110 + bob)
    poly(ctx, [(-26, -30), (26, -30), (26, 0), (48, 0), (0, 44), (-48, 0), (-26, 0)])
    fs(ctx, C('#ff8f8f'), 6)
    ctx.restore()
    text(ctx, 'Kommentare', -190, 125, 36, (1, 1, 1, 0.9))
    text(ctx, 'Kommentare', 190, 125, 36, (1, 1, 1, 0.9))
    ctx.restore()


def footnote(ctx, t):
    if t >= CARD:
        return
    text(ctx, 'Promille grob geschätzt · nicht nachmachen ;)', W / 2, 1520, 24, (1, 1, 1, 0.75), outline=OUT, ow=5)


def post(F, t):
    ctx = F.ctx
    ctx.save()
    ctx.identity_matrix()
    fam.vignette(ctx)
    fam.flash(ctx, t, SH_OMA, 0.4)
    hook_ribbon(ctx, t)
    hud(ctx, t)
    taxi_stamp(ctx, t)
    question_card(ctx, t)
    footnote(ctx, t)
    fam.subtitles(ctx, t)
    fam.safe_overlay(ctx)
    ctx.restore()
    fam.grain(F, t)


# ------------------------------------------------------------------ audio
def voices_into(put):
    pans = {'kevin': 0.0, 'oma': -0.3, 'tante': 0.25, 'ralf': -0.2}
    for vid, who, fn, start, cut in VOICES:
        v = ZT.decode(os.path.join(fam.EP['assets'], 'voice', fn))
        r = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2)) + 1e-6
        put(v * (0.2 / r), start, 1.0, pan=pans[who])


def clink():
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((2730, 5), (3920, 7), (5110, 9)))
    return x * 0.4


def glug(n_glugs=3):
    out = []
    for k in range(n_glugs):
        out.append(ZT.gulp())
        out.append(np.zeros(int(0.05 * SR)))
    return np.concatenate(out)


def counter_tick(up=True):
    return ZT.ding(1760 if up else 1318)


def crickets(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    chirp = (np.sin(2 * np.pi * 26 * t) > 0.3) * (np.sin(2 * np.pi * 0.9 * t) > -0.2)
    return np.sin(2 * np.pi * 4300 * t) * chirp * 0.25 * np.minimum(1, t / 0.1)


def build_audio(path, music=True, sfx=True):
    n = int((END + 0.2) * SR)
    mixb = np.zeros((n, 2))
    put = fam.put_into(mixb, n)
    voices_into(put)
    if not sfx:
        return fam.write_wav(mixb, path)
    if music:
        put(fam.jingle(CHUG0, bpm=112, seed=11), 0.0, 0.10)
        put(fam.jingle(LINE11 + 1.2 - CHUG0, bpm=150, seed=12), CHUG0, 0.12)
        put(fam.jingle(SILENCE - LINE11 - 1.2, bpm=120, seed=13), LINE11 + 1.2, 0.08)
        put(fam.jingle(END - SH_OMA, bpm=96, seed=14), SH_OMA, 0.11)
    put(clink(), CLINK, 0.35)
    for t0, kind, _ in KEV_DRINKS:
        put(ZT.whoosh(0.2), t0, 0.15)
        put(glug(1 if kind == 'schnaps' else 2), t0 + 0.25, 0.55)
        put(counter_tick(), t0 + 0.6, 0.3)
        put(fam.thud(), t0 + DUR - 0.05, 0.25)
    put(glug(6), CHUG0 + 0.25, 0.55)
    put(counter_tick(), TS1 + 0.6, 0.18)
    put(ZT.ding(2093), D4 + 0.55, 0.35)
    put(ZT.ding(2637), D4 + 0.7, 0.3)
    put(fam.thud(), LINE11, 0.7)
    put(fam.bell(880), LINE11 + 0.05, 0.35)
    put(ZT.whoosh(0.4), TOUPET, 0.4)
    put(fam.thud(), TOUPET + 0.55, 0.6)
    put(ZT.scratch(), SILENCE - 0.05, 0.4)
    put(crickets(TGULP + 0.9 - SILENCE), SILENCE + 0.1, 0.2)
    put(glug(4), TGULP + 0.2, 0.5)
    put(ZT.scratch(), SH_OMA - 0.1, 0.45)
    put(ZT.whoosh(0.3), SH_OMA - 0.1, 0.35)
    put(ZT.ding(1568), SH_OMA + 1.35, 0.4)
    put(ZT.ding(2093), SH_OMA + 1.5, 0.35)
    put(ZT.whoosh(0.3), GRAB, 0.3)
    put(glug(3), GRAB + 0.3, 0.5)
    put(ZT.pop(700), CARD, 0.45)
    return fam.write_wav(mixb, path)


def extra_versions():
    for name, kw in (('ohne-musik', dict(music=False)), ('nur-stimmen', dict(music=False, sfx=False))):
        wav = build_audio(os.path.join(fam.EP['build'], f'mix_{name}.wav'), **kw)
        out = os.path.join(fam.ROOT, f'{OUTNAME}-{name}.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', fam.EP['out'], '-i', wav, '-map', '0:v',
                        '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                        '-movflags', '+faststart', out], check=True)
        print('wrote', out)


fam.EP['out'] = os.path.join(fam.ROOT, f'{OUTNAME}.mp4')

if __name__ == '__main__':
    if sys.argv[1:] == ['extras']:
        extra_versions()
    else:
        fam.run(SHOTS, post, build_audio, END)
        if len(sys.argv) == 1:
            extra_versions()
