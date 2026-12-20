"""ECHTER BAUM ODER PLASTIKBAUM? – Familien-Serie (~24 s, 9:16).

Oma (echte Tanne) vs. Tante (Plastikbaum seit 1994), Kevin in der Mitte.
"Ein echter Baum muss nach Wald riechen!" – "Und ich sauge bis Ostern Nadeln, oder was?!" –
"Plastik ist doch kein Weihnachten!" – "Meiner hält seit 1994!" -> Omas Baum verliert alle Nadeln.
"KEVIN! Echt oder Plastik?!" – "Ähm… ich hab einfach 'ne Lichterkette um den Wäscheständer gemacht."
Beide: "Dann bist DU dieses Jahr der Baum." -> Kevin als Weihnachtsbaum (Lichterkette, Stern, Kugeln),
die zwei trinken Glühwein. Kevin: "…Frohe Weihnachten."  Frage: TEAM ECHT oder TEAM PLASTIK?

python3 render.py                     # -> ../../baum.mp4
SAFE=1 python3 render.py preview 1 7  # stills -> build/baum/stills/
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'familie'))
import fam  # noqa: E402
from fam import (C, OUT, upright, fs, src, ell, rrect, poly, text, shadow, figure, clamp, lerp, ss, eo,  # noqa: E402,F401
                 back_out, kf, blink, radial_lines, Cam, W, H, SR, ZT, cairo)

ks = fam.ks

# ------------------------------------------------------------------ timeline
TF = 1.1                 # Oma/Tante lines o1..r3 at 1.1x (…_f.mp3)
KF = 1.15                # Kevin k1 at 1.15x
SLAM = 0.0               # both trees pop up in the first frame
O1 = 0.05                # "Ein echter Baum muss nach Wald riechen!"
SH_OMA = 1.10
SH_TANTE = 2.65
R1 = 2.70                # "Und ich sauge bis Ostern Nadeln, oder was?!"
SH_WAR = 5.65
O2 = 5.70                # "Plastik ist doch kein Weihnachten!"
R2 = 7.95                # "Meiner hält seit 1994!"
NEEDLES = R2 + 1.12 / TF + 0.15   # Omas Tanne verliert alle Nadeln
DUO = 11.05              # both: "KEVIN! Echt oder Plastik?!"
K1 = 13.65               # "Ähm… ich hab einfach 'ne Lichterkette um den Wäscheständer gemacht."
RACK = K1 + 3.28 / KF    # thought bubble: Wäscheständer mit Lichterkette
STARE = 17.70            # record scratch, women look at each other
BOTH = 18.25             # both: "Dann bist DU dieses Jahr der Baum."
SH_TREE = 20.75          # Kevin as Christmas tree
K2 = 21.25               # "…Frohe Weihnachten."
CARD = 21.70
END = 24.40

VOICES = [('o1', 'oma', 'o1_f.mp3', O1, None), ('r1', 'tante', 'r1_f.mp3', R1, None),
          ('o2', 'oma', 'o2_f.mp3', O2, None), ('r2', 'tante', 'r2_f.mp3', R2, None),
          ('o3', 'oma', 'o3_f.mp3', DUO, None), ('r3', 'tante', 'r3_f.mp3', DUO + 0.02, None),
          ('k1', 'kevin', 'k1_f.mp3', K1, None),
          ('o4', 'oma', 'o4.mp3', BOTH, None), ('r4', 'tante', 'r4.mp3', BOTH - 0.06, None),
          ('k2', 'kevin', 'k2.mp3', K2, None)]


def _w(pairs, f):
    return [(w, round(s / f, 3)) for w, s in pairs]


SUB_LINES = [
    (O1, 'oma', 2.88 / TF, _w([('Ein', .08), ('echter', .40), ('Baum', .88), ('muss', 1.20), ('nach', 1.44),
                               ('Wald', 1.76), ('riechen!', 2.16)], TF), {'Wald'}),
    (R1, 'tante', 3.20 / TF, _w([('Und', .08), ('ich', .32), ('sauge', .56), ('bis', 1.00), ('Ostern', 1.16),
                                 ('Nadeln,', 1.68), ('oder', 2.24), ('was?!', 2.48)], TF), {'Ostern'}),
    (O2, 'oma', 2.40 / TF, _w([('Plastik', .08), ('ist', .56), ('doch', .72), ('kein', .92),
                               ('Weihnachten!', 1.20)], TF), {'Weihnachten!'}),
    (R2, 'tante', 3.28 / TF, _w([('Meiner', .16), ('hält', .56), ('seit', .84), ('1994!', 1.12)], TF), {'1994!'}),
    (DUO, 'both', 2.72 / TF, _w([('KEVIN!', .08), ('Echt', 1.0), ('oder', 1.44), ('Plastik?!', 1.68)], TF),
     {'KEVIN!'}),
    (K1, 'kevin', 4.56 / KF, _w([('Ähm…', .24), ('ich', 1.20), ('hab', 1.56), ('einfach', 1.76), ("'ne", 2.12),
                                 ('Lichterkette', 2.40), ('um', 3.04), ('den', 3.16), ('Wäscheständer', 3.28),
                                 ('gemacht.', 3.96)], KF), {'Wäscheständer'}),
    (BOTH, 'both', 2.30, [('Dann', .08), ('bist', .28), ('DU', .64), ('dieses', .88), ('Jahr', 1.28),
                          ('der', 1.44), ('Baum.', 1.60)], {'DU', 'Baum.'}),
    (K2, 'kevin', 1.60, [('…Frohe', .24), ('Weihnachten.', .72)], set()),
]

fam.setup('baum', VOICES, SUB_LINES)
mouth, talking = fam.mouth, fam.talking
OMA_X, TANTE_X, KEV_X, TABLE_Y, HEAD_Y = fam.OMA_X, fam.TANTE_X, fam.KEV_X, fam.TABLE_Y, fam.HEAD_Y

# hook ribbon from Folge 1, new teams
ks.HOOK_SMALL = 'POV'
ks.HOOK_L1 = [('Du sitzt zwischen', None)]
ks.HOOK_L2 = [('Team Echt', C('#9dff9d')), (' und ', None), ('Team Plastik', C('#9fe8ff'))]
ks.CARD = CARD
ks.KEVIN = dict(ks.KEVIN, hair_style='kevin_natural')   # natural haircut instead of spikes


def war(t):
    return clamp(0.5 * ss(SH_WAR, O2 + 0.3, t) + 0.5 * ss(R2, R2 + 0.4, t)) * (1 - ss(DUO + 2.4, K1, t))


# ------------------------------------------------------------------ props
REAL_X, PLAST_X, TREE_Y, TREE_S = -205.0, 205.0, -120.0, 0.95


def tag(c, txt, x, y, col, tc='#ffffff', size=34, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    tw = c.text_extents(txt).x_advance
    c.move_to(0, -size - 30)
    c.line_to(0, -size - 8)
    src(c, OUT)
    c.set_line_width(4)
    c.stroke()
    rrect(c, -tw / 2 - 16, -size - 10, tw + 32, size + 20, 12)
    fs(c, C(col), 5)
    text(c, txt, 0, 4, size, C(tc))
    c.restore()


def star(c, y, r=50, col='#ffd23f'):
    pts = []
    for j in range(10):
        a = -math.pi / 2 + j * math.pi / 5
        rr = r if j % 2 == 0 else r * 0.42
        pts.append((rr * math.cos(a), y + rr * math.sin(a)))
    poly(c, pts)
    fs(c, C(col), 5)


TIERS = ((300, -80), (240, -300), (170, -500))


def real_tree(c, t, pop=1.0, bare=0.0):
    """Natural fir: jagged dark tiers, straw stars, red balls. bare 0..1 -> needles gone."""
    c.save()
    c.translate(REAL_X, TREE_Y)
    c.scale(TREE_S * pop, TREE_S * pop)
    rrect(c, -26, -560, 52, 560, 8)                      # trunk (visible once bare)
    fs(c, C('#6b3d1f'), 5)
    rrect(c, -70, -20, 140, 40, 10)                      # red stand
    fs(c, C('#b5332b'), 5)
    full = 1 - bare
    # bare branches
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, yy in TIERS:
        for k in range(4):
            h = yy - 40 - k * 60
            ww = w * (1 - (k * 60 + 40) / 300) * 0.95
            for sx in (-1, 1):
                c.move_to(0, h - 20)
                c.line_to(sx * ww, h + 12)
                c.line_to(sx * ww * 1.05, h - 6)
    src(c, C('#5a3420'))
    c.set_line_width(9)
    c.stroke()
    if full > 0.01:
        rnd = random.Random(3)
        c.push_group()
        for w, yy in TIERS:
            pts = [(-w, yy)]
            n = 7
            for k in range(1, n + 1):                    # jagged lower edge
                x = -w + 2 * w * k / n
                pts.append((x - w / n, yy + 24 + rnd.uniform(-6, 8)))
                pts.append((x, yy))
            pts.append((w * 0.55, yy - 140))
            pts.append((w * 0.68, yy - 128))
            pts.append((0, yy - 300))
            pts.append((-w * 0.68, yy - 128))
            pts.append((-w * 0.55, yy - 140))
            poly(c, pts)
            fs(c, C('#1d6b3c'), 6)
            for k in range(9):                           # needle strokes
                x = rnd.uniform(-w * 0.6, w * 0.6)
                y = yy - rnd.uniform(20, 160)
                c.move_to(x, y)
                c.line_to(x + rnd.uniform(-18, 18), y + 18)
            src(c, C('#2f8a52'))
            c.set_line_width(5)
            c.stroke()
        for k in range(9):                               # straw stars + red balls
            bx = ((k * 61) % 300 - 150) * (1 - ((k * 41) % 560) / 760)
            by = -120 - (k * 41) % 560
            if k % 2:
                ell(c, bx, by, 17, 17)
                fs(c, C('#d62f2f'), 4)
            else:
                c.save()
                c.translate(bx, 0)
                star(c, by, 22, '#f2d27a')
                c.restore()
        star(c, -800, 52, '#f2d27a')
        c.pop_group_to_source()
        c.paint_with_alpha(full)
    c.restore()


def plastic_tree(c, t, pop=1.0, glow=0.0):
    """Perfectly symmetric shiny mint tree on a white foot, tag 'seit 1994'."""
    c.save()
    c.translate(PLAST_X, TREE_Y)
    c.scale(TREE_S * pop, TREE_S * pop)
    rrect(c, -14, -90, 28, 90, 4)
    fs(c, C('#b8b8b8'), 4)
    poly(c, [(-90, 0), (90, 0), (40, -26), (-40, -26)])
    fs(c, C('#f4f4f4'), 5)
    for w, yy in TIERS:
        poly(c, [(-w, yy), (w, yy), (0, yy - 300)])
        g = cairo.LinearGradient(-w, 0, w, 0)
        g.add_color_stop_rgb(0, 0.22, 0.78, 0.58)
        g.add_color_stop_rgb(0.45, 0.55, 0.98, 0.8)
        g.add_color_stop_rgb(1, 0.18, 0.66, 0.5)
        c.set_source(g)
        c.fill_preserve()
        src(c, OUT)
        c.set_line_width(6)
        c.stroke()
        c.move_to(-w * 0.55, yy - 20)                    # plastic shine
        c.line_to(-w * 0.15, yy - 220)
        src(c, (1, 1, 1, 0.55))
        c.set_line_width(10)
        c.stroke()
    cols = ['#ff5ad1', '#4cc9f0', '#ffd23f']
    for k in range(12):                                  # identical rows of baubles
        row, i = divmod(k, 4)
        yy = -150 - row * 210
        ww = 230 - row * 70
        bx = -ww + i * (2 * ww / 3)
        ell(c, bx, yy, 16, 16)
        fs(c, C(cols[(k + int(t * 2)) % 3]), 4)
    star(c, -800, 52, '#c0c6d0')
    if glow > 0:
        ell(c, 0, -400, 380, 460)
        src(c, (1, 1, 0.7, 0.18 * glow))
        c.fill()
    c.restore()


NEEDLE_P = [(random.Random(i).uniform(-230, 230), random.Random(i + 99).uniform(-760, -120),
             random.Random(i + 7).uniform(-1, 1)) for i in range(70)]


def falling_needles(c, t):
    lt = t - NEEDLES
    if not 0 <= lt < 1.6:
        return
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, (x, y, r) in enumerate(NEEDLE_P):
        d = clamp(lt - (k % 7) * 0.03)
        yy = TREE_Y + y * TREE_S + 1400 * d * d
        xx = REAL_X + x * TREE_S + 40 * r * d
        if yy > TABLE_Y + 120:
            continue
        a = r * 2 + lt * 6
        c.move_to(xx - 10 * math.cos(a), yy - 10 * math.sin(a))
        c.line_to(xx + 10 * math.cos(a), yy + 10 * math.sin(a))
        src(c, C('#2f8a52'))
        c.set_line_width(5)
        c.stroke()


def bare(t):
    return ss(NEEDLES, NEEDLES + 0.45, t)


def tree_pop(t, delay=0.0):
    return back_out(clamp((t - SLAM - delay) / 0.3)) if t < 0.6 else 1.0


def drying_rack(c, t, s=1.0):
    """Wäscheständer (A-frame) wrapped in fairy lights, one sock."""
    c.save()
    c.scale(s, s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for x0, x1 in ((-150, -60), (150, 60)):              # legs
        c.move_to(x0, 120)
        c.line_to(x1, -90)
    src(c, C('#d0d4da'))
    c.set_line_width(12)
    c.stroke()
    rrect(c, -170, -110, 340, 26, 8)                     # top with bars
    fs(c, C('#e8ebef'), 5)
    for k in range(5):
        x = -150 + k * 75
        c.move_to(x, -84)
        c.line_to(x, -60)
    src(c, C('#d0d4da'))
    c.set_line_width(6)
    c.stroke()
    rrect(c, 40, -84, 34, 70, 10)                        # sock
    fs(c, C('#ff9f1c'), 4)
    cols = ['#ffd23f', '#ff5a5f', '#3ddc97', '#4cc9f0']
    c.move_to(-160, -70)
    c.curve_to(-60, 20, 60, -40, 140, 40)
    c.curve_to(60, 110, -60, 40, -130, 100)
    src(c, C('#2a5a2a'))
    c.set_line_width(5)
    c.stroke()
    for k in range(10):
        u = k / 9
        x = lerp(-150, 140, u) if k < 6 else lerp(140, -130, (k - 5) / 4)
        y = lerp(-60, 40, u) if k < 6 else lerp(40, 100, (k - 5) / 4)
        on = 0.5 + 0.5 * math.sin(t * 7 + k * 1.9)
        ell(c, x, y, 18, 18)
        src(c, (*C(cols[k % 4])[:3], 0.35 * on))
        c.fill()
        ell(c, x, y, 8, 10)
        fs(c, C(cols[k % 4]), 3)
    c.restore()


def mug_hold(t, s=0.9):
    def f(c):
        c.translate(0, -20)
        c.save()
        c.scale(s, s)
        ell(c, 40, -10, 26, 30)
        c.set_line_width(16)
        src(c, OUT)
        c.stroke_preserve()
        c.set_line_width(9)
        src(c, C('#c9302c'))
        c.stroke()
        rrect(c, -38, -50, 76, 96, 14)
        fs(c, C('#d8382f'), 5)
        rrect(c, -34, -46, 68, 14, 6)
        src(c, C('#6b1220'))
        c.fill()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in (-14, 8):
            c.move_to(k, -58)
            for j in range(1, 5):
                c.line_to(k + 8 * math.sin(t * 5 + k + j * 0.9), -58 - j * 15)
            src(c, (1, 1, 1, 0.7))
            c.set_line_width(6)
            c.stroke()
        c.restore()
    return upright(f)


def room_back(c, t, wob=0.0):
    """Living room of Folge 1 without its tree (the trees are the topic here)."""
    c.rectangle(-2200, -2600, 4400, 2600)
    src(c, C('#c9874e'))
    c.fill()
    src(c, fam.mix(C('#c9874e'), (1, 1, 1, 1), 0.12))
    for xx in range(-2200, 2200, 120):
        c.rectangle(xx, -2600, 50, 2600)
    c.fill()
    c.rectangle(-2200, -420, 4400, 420)
    src(c, C('#7a4a2a'))
    c.fill()
    c.rectangle(-2200, -430, 4400, 22)
    src(c, C('#5a3420'))
    c.fill()
    c.rectangle(-2200, 0, 4400, 1800)
    src(c, C('#6b3d22'))
    c.fill()
    ks.window(c, -640, -1010, 300, 380, t)
    ks.string_lights(c, -1100, 1100, -980, t, sag=80)
    rrect(c, 760, -1120, 380, 1120, 8)
    fs(c, C('#8a5a34'), 6)
    ell(c, 800, -560, 18, 18)
    fs(c, C('#d9b36a'), 4)


def cookie_plate(c, t):
    ell(c, 0, 0, 120, 26)
    fs(c, C('#f4f4f4'), 5)
    for k, (x, col) in enumerate(((-60, '#d9a25a'), (-10, '#8a5a34'), (40, '#d9a25a'), (10, '#e8c98a'))):
        ell(c, x, -14 - (k == 3) * 18, 30, 14)
        fs(c, C(col), 4)


# ------------------------------------------------------------------ table scene
def women_kw(t):
    w = war(t)
    shake = math.sin(t * 16)
    fist = (lerp(30, 130 + 12 * shake, w), lerp(60, 70, w))
    idle = 'smirk' if w < 0.3 else 'shout'
    o = dict(lean=8 * w, arm_f=fist, expr='shout' if talking('oma', t) else idle,
             head_extra=fam.anger_mark(w), brow_extra=14 if talking('oma', t) else 0)
    r = dict(lean=8 * w, arm_f=(fist[0] + 6 * math.sin(t * 15), fist[1]),
             expr='shout' if talking('tante', t) else idle, head_extra=fam.anger_mark(w),
             brow_extra=14 if talking('tante', t) else 0)
    if t < 0.7:          # presenting their trees
        o.update(face=-1, arm_f=(70, 10), hand_f='point', expr='smug', look=(0.8, -0.2))
        r.update(face=1, arm_f=(70, 10), hand_f='point', expr='smug', look=(0.8, -0.2))
    if NEEDLES <= t < DUO:                       # needles gone: Oma shocked, Tante gloats
        o.update(face=-1, expr='shock', look=(0.9, -0.3), arm_f=(150, 40), lean=-6, head_extra=None)
        r.update(expr='laugh', arm_f=(105, 10), hand_f='point', lean=10)
        if t > NEEDLES + 0.9:
            o.update(face=1, expr='shout', look=(0.8, 0), arm_f=(130 + 12 * shake, 70), head_extra=fam.anger_mark(1))
    if DUO <= t < K1:                            # both point at Kevin
        o.update(face=1, arm_f=(105, 10), hand_f='point', expr='shout', lean=14)
        r.update(arm_f=(105, 10), hand_f='point', expr='shout', lean=14)
    if K1 <= t < BOTH:
        shock = t >= RACK + 0.15
        stare = t >= STARE
        ex = 'bored' if stare else ('shock' if shock else 'surprised')
        for d in (o, r):
            d.update(arm_f=(30, 60), arm_b=(20, 60), expr=ex, lean=0, look=(0.8, 0.15), head_extra=None,
                     hand_f=None, brow_extra=0)
            d.pop('face', None)
        if stare and t < STARE + 0.5:            # slow head turn to each other and back
            turn = math.sin(clamp((t - STARE) / 0.5) * math.pi)
            o['look'] = (lerp(0.8, -0.8, turn), 0.0)
            r['look'] = (lerp(0.8, -0.8, turn), 0.0)
    if t >= BOTH:
        o.update(arm_f=(115, 5), hand_f='point', expr='bored', lean=0, look=(0.9, 0), head_extra=None)
        r.update(arm_f=(115, 5), hand_f='point', expr='bored', lean=0, look=(0.9, 0), head_extra=None)
    return o, r


def kevin_kw(t):
    w = war(t)
    duck = lerp(150, 0, ss(DUO - 0.2, DUO + 0.2, t)) * ss(O2 + 0.2, O2 + 0.5, t)
    kw = dict(arm_b=(20, 60), arm_f=(25, 70), sweat_amt=clamp(w * 1.2))
    if t < 0.4:
        kw.update(expr='surprised', look=(0, 0.1))
    elif t < SH_WAR:
        kw.update(expr='bored', look=(-0.7, 0.0) if t < R1 - 0.2 else (0.7, 0.0))
    elif t < DUO:
        kw.update(expr='nervous', look=(-0.8, -0.1) if t < R2 else (0.8, -0.1))
        if t >= NEEDLES:
            kw.update(expr='shock', look=(-0.9, -0.4))
    elif t < K1:
        kw.update(expr='panic', look=(math.sin(t * 9), 0.0), sweat_amt=1.0)
    elif t < STARE:
        sheepish = t > K1 + 2.0 / KF
        kw.update(expr='grin' if sheepish else 'nervous', look=(0.0, 0.2), sweat_amt=0.5,
                  arm_f=(60, 110) if sheepish else (25, 70))
    elif t < BOTH:
        kw.update(expr='nervous', look=(0.0, 0.0), sweat_amt=0.7)
    else:
        kw.update(expr='shock', look=(0.0, -0.1), sweat_amt=1.0)
    return duck, kw


def table_scene(F, cam, t, bg_blur=0.9):
    w = war(t)
    wob = 0.05 * w * math.sin(t * 19)
    F.draw(cam, lambda c: room_back(c, t, wob))
    F.blur(bg_blur)
    okw, rkw = women_kw(t)
    duck, kkw = kevin_kw(t)

    def draw(c):
        real_tree(c, t, pop=tree_pop(t), bare=bare(t))
        plastic_tree(c, t, pop=tree_pop(t, 0.06))
        falling_needles(c, t)
        if t < 1.2:
            a = 1 - ss(0.9, 1.2, t)
            c.push_group()
            tag(c, 'ECHT', REAL_X - 60, TREE_Y - 840 * TREE_S, '#1d6b3c', rot=-0.08)
            tag(c, 'PLASTIK', PLAST_X + 60, TREE_Y - 840 * TREE_S, '#2fbf9a', rot=0.08)
            c.pop_group_to_source()
            c.paint_with_alpha(a)
        fam.oma(c, t, **okw)
        fam.tante(c, t, **rkw)
        fam.kevin(c, t, KEV_X, y=duck, **kkw)
        fam.table_front(c, t)
        c.save()
        c.translate(0, TABLE_Y + 5)
        cookie_plate(c, t)
        c.restore()
        fam.bolt(c, OMA_X + 70, HEAD_Y, TANTE_X - 70, HEAD_Y, t, ss(O2 + 0.3, O2 + 0.5, t) * (1 - ss(DUO - 0.1, DUO, t)))
        if NEEDLES + 0.3 <= t < NEEDLES + 1.5:   # tag on the plastic tree
            k = back_out(clamp((t - NEEDLES - 0.3) / 0.25))
            c.save()
            c.translate(PLAST_X + 120, TREE_Y - 420 * TREE_S)
            c.scale(k, k)
            tag(c, 'seit 1994', 0, 0, '#ffffff', tc='#1b1b1b', size=32, rot=0.12)
            c.restore()
    F.hero(cam, draw, ga=0.0)
    if SLAM <= t < SLAM + 0.3:
        radial_lines(F.ctx, W / 2, 1050, 1 - (t - SLAM) / 0.3, t, col=(1, 1, 1))


def shot_wide(F, t):
    table_scene(F, Cam(0, -470, 0.95), t)


def shot_oma(F, t):
    table_scene(F, Cam(-230, -500, lerp(1.18, 1.24, clamp((t - SH_OMA) / 1.6))), t, bg_blur=1.6)


def shot_tante(F, t):
    table_scene(F, Cam(230, -500, lerp(1.18, 1.24, clamp((t - SH_TANTE) / 3.0))), t, bg_blur=1.6)


def shot_duo(F, t):
    table_scene(F, Cam(0, -490, 1.02), t, bg_blur=1.2)


# ------------------------------------------------------------------ Kevin as the tree
LIGHT_COLS = ['#ffd23f', '#ff5a5f', '#3ddc97', '#4cc9f0', '#ff9f1c']


def kevin_tree_deco(c, t, x):
    """Fairy lights spiralling round Kevin, star on his head, baubles on his ears."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    pts = []
    for k in range(5):
        y0 = -150 - k * 85
        pts += [(x - 95, y0), (x + 95, y0 - 45)]
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    src(c, C('#2a5a2a'))
    c.set_line_width(9)
    c.stroke()
    blinkall = (int(t * 2.2) % 2) == 0
    for i in range(len(pts) - 1):
        for u in (0.2, 0.5, 0.8):
            bx = lerp(pts[i][0], pts[i + 1][0], u)
            by = lerp(pts[i][1], pts[i + 1][1], u) + 8
            j = i * 3 + int(u * 10)
            on = 1.0 if blinkall else 0.25
            col = C(LIGHT_COLS[j % 5])
            ell(c, bx, by, 24, 24)
            src(c, (*col[:3], 0.3 * on))
            c.fill()
            ell(c, bx, by, 10, 13)
            fs(c, fam.mix(col, (0.2, 0.2, 0.2, 1), 0.0 if blinkall else 0.55), 3)
    c.save()                                    # star on the head
    c.translate(x, 0)
    c.rotate(0.06 * math.sin(t * 3))
    star(c, -790, 60)
    c.restore()
    for sx in (-1, 1):                          # baubles on the ears
        ex, ey = x + sx * 92, -610
        c.move_to(ex, ey)
        c.line_to(ex + 4 * math.sin(t * 4 + sx), ey + 40)
        src(c, OUT)
        c.set_line_width(3)
        c.stroke()
        ell(c, ex + 4 * math.sin(t * 4 + sx), ey + 62, 22, 22)
        fs(c, C('#d62f2f' if sx < 0 else '#ffd23f'), 4)


def shot_tree(F, t):
    cam = Cam(0, -560, 0.78)
    F.draw(cam, lambda c: room_back(c, t))
    F.blur(0.9)
    lt = t - SH_TREE
    sip_o = ss(0.9, 1.2, lt) * (1 - ss(1.9, 2.2, lt))
    sip_r = ss(1.3, 1.6, lt) * (1 - ss(2.3, 2.6, lt))

    def draw(c):
        # the two discarded trees in the background
        c.save()
        c.translate(-620, -40)
        c.rotate(-0.25)
        rrect(c, -18, -420, 36, 420, 8)
        fs(c, C('#6b3d1f'), 5)
        c.restore()
        shadow(c, KEV_X, 4, 160)
        fam.kevin(c, t, KEV_X, expr='bored' if not talking('kevin', t) else 'nervous', look=(0.0, 0.1),
                  arm_f=(95, 15), arm_b=(95, 15), sweat_amt=0.0, blink=fam.blink(t, 0.3))
        kevin_tree_deco(c, t, KEV_X)
        for who, x, face, sip in ((fam.OMA, -330, 1, sip_o), (fam.TANTE, 330, -1, sip_r)):
            shadow(c, x, 4, 150)
            figure(c, who, x, 0, 1.0, face=face, expr='sip' if sip > 0.5 else 'smug',
                   mouth=0.0, look=(0.6, -0.1), blink=fam.blink(t, 1.7 if face > 0 else 2.4),
                   arm_f=(lerp(35, 140, sip), lerp(95, 120, sip)), arm_b=(20, 60), hold_f=mug_hold(t))
    F.hero(cam, draw, ga=0.0)
    if lt < 0.12:
        F.ctx.set_source_rgba(1, 1, 1, 0.6 * (1 - lt / 0.12))
        F.ctx.paint()


SHOTS = [(0.0, shot_wide), (SH_OMA, shot_oma), (SH_TANTE, shot_tante), (SH_WAR, shot_wide),
         (DUO, shot_duo), (STARE, shot_wide), (SH_TREE, shot_tree)]


# ------------------------------------------------------------------ screen-space overlays
def rack_bubble(ctx, t):
    lt = t - RACK
    if not 0 <= lt < STARE - RACK:
        return
    k = back_out(clamp(lt / 0.25))
    cx, cy = W / 2, 600
    ctx.save()
    for j, (dx, dy, r) in enumerate(((150, 200, 14), (120, 160, 22))):     # thought dots
        ell(ctx, cx + dx, cy + dy, r * k, r * k)
        fs(ctx, (1, 1, 1, 1), 4)
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    ell(ctx, 0, 0, 225, 135)
    fs(ctx, (1, 1, 1, 0.97), 6)
    ctx.translate(0, 10)
    drying_rack(ctx, t, 0.58)
    ctx.restore()


def post(F, t):
    ctx = F.ctx
    ctx.save()
    ctx.identity_matrix()
    fam.vignette(ctx)
    if STARE <= t < BOTH:
        ctx.set_source_rgba(0.1, 0.15, 0.3, 0.18)
        ctx.paint()
    for ft, a in ((SLAM, 0.35), (O2 + 0.35, 0.5), (NEEDLES, 0.35), (DUO, 0.4)):
        fam.flash(ctx, t, ft, a)
    ks.hook_ribbon(ctx, t)
    rack_bubble(ctx, t)
    fam.question_card(ctx, t, CARD, 'TEAM ECHT', C('#3ddc97'), C('#0f3d26'),
                      'TEAM PLASTIK', C('#9fe8ff'), C('#0d3a52'), size=36)
    fam.subtitles(ctx, t)
    fam.safe_overlay(ctx)
    ctx.restore()
    fam.grain(F, t)


# ------------------------------------------------------------------ audio
def rustle(dur=1.2, seed=5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = ZT.noise(n, seed)
    x = x - ZT.onepole(x, 1500)
    env = np.minimum(1, t / 0.05) * np.exp(-t * 2.2)
    grit = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 23 * t + 3 * np.sin(2 * np.pi * 3 * t)))
    return x * env * grit * 1.6


def sad_trombone():
    out = []
    for f0, d in ((392, 0.32), (370, 0.32), (349, 0.32), (330, 0.9)):
        n = int(d * SR)
        t = np.arange(n) / SR
        vib = 1 + (0.012 * np.sin(2 * np.pi * 6 * t) if d > 0.5 else 0)
        ph = 2 * np.pi * np.cumsum(f0 * vib) / SR
        x = sum(np.sin(ph * h) / h for h in range(1, 7))
        out.append(ZT.onepole(x, 1800) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.08) * 0.4)
    return np.concatenate(out)


def build_audio(path):
    n = int((END + 0.2) * SR)
    mixb = np.zeros((n, 2))
    put = fam.put_into(mixb, n)
    fam.voices_into(put)
    fam.calm(put, 0.0, SH_WAR, 0.15)
    put(fam.war_drums(DUO - SH_WAR), SH_WAR, 0.33)
    fam.calm(put, SH_TREE, END + 0.1, 0.12, seed=3)
    put(fam.thud(), SLAM, 1.0)
    put(fam.thud(), SLAM + 0.06, 0.7)
    for st in (SH_OMA, SH_TANTE, SH_WAR):
        put(ZT.whoosh(0.3), st - 0.08, 0.3)
    put(fam.tock(), O2 + 0.05, 0.7)
    put(fam.thud(), O2 + 0.05, 0.35)
    for k, zt in enumerate(np.arange(O2 + 0.35, DUO, 0.9)):
        put(fam.zap(k + 40), zt, 0.22, pan=(-0.3 if k % 2 else 0.3))
    put(rustle(), NEEDLES, 0.7, pan=-0.3)
    put(fam.bell(), NEEDLES + 0.35, 0.4, pan=0.3)
    put(fam.tock(), DUO, 0.8)
    put(fam.thud(), DUO, 0.5)
    put(fam.bell(), RACK + 0.05, 0.35)
    put(ZT.scratch(), STARE, 0.5)
    put(ZT.whoosh(0.45), SH_TREE - 0.15, 0.6)
    put(fam.bell(), SH_TREE + 0.05, 0.45)
    put(sad_trombone(), K2 + 1.25, 0.35)
    for k, bt in enumerate(np.arange(SH_TREE, END, 1 / 2.2)):
        put(fam.tick(), bt, 0.25)
    return fam.write_wav(mixb, path)


if __name__ == '__main__':
    fam.run(SHOTS, post, build_audio, END)
