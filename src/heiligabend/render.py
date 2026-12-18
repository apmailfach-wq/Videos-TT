"""HEILIGABEND-RENNEN v2 – "Antworten oder trinken" (Alltagsklar, ~39 s, 9:16).

Regel: Peinliche Frage beantworten … oder einen Schluck trinken. Vier Promille-Zähler (Oma, Ralf, Kevin, Tante).
Hook = Blick nach vorn: 23:30, Kevin mit dem Kopf im Kartoffelsalat, Ralf glatzköpfig, Toupet im Glühwein, nur Oma
nüchtern (0,0 ‰) – "Warum?". Zurückspulen auf 18:00. Kevin trinkt bei jeder Frage ("So wenig?!"), dann fragt er zurück:
Tante exet, Ralfs Toupet rutscht beim Trinken in den Becher. Oma wird gefragt – und ANTWORTET ("Euer Opa … und sein
Bruder. Und der Postbote. Und der halbe Kegelclub."). Alle trinken vor Schock. "Ich hab nix zu verbergen." – "So, Kevin…
hast du eigentlich 'ne Freundin?" – Kevin kippt mit dem Gesicht in den Kartoffelsalat = Bild aus dem Hook (Loop).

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
REWIND = 2.30        # hook (flash-forward) -> rewind
T1 = 2.75            # Tante: "Na Kevin… immer noch keine Freundin?"            (Freundin 5.39, -> 6.05)
BTN0, BTN_PICK, BTN1 = 5.15, 5.75, 6.40   # ANTWORTEN / TRINKEN buttons, check jumps to TRINKEN
D1 = 6.00            # Kevin: Sekt
R1 = 6.55            # Ralf: "Und, was verdienste so?"   (cut 1.85)
D2 = 8.35            # Kevin: Schnaps, instantly
R3 = 8.85            # Ralf: "So wenig?!"                                       (wenig 9.57 -> 10.45)
TURN = 10.35         # pill: "Kevin fragt zurück!"
K3 = 10.40           # Kevin: "Tante Doris… wie alt bist du WIRKLICH?"         (WIRKLICH 13.13 -> 13.94)
TG = 13.95           # Tante exes her mug
K4 = 14.60           # Kevin: "Onkel Ralf… sind das deine echten Haare?"       (Haare 17.48 -> 17.96)
RD = 17.95           # Ralf drinks, head back
TOUPET = RD + 0.30   # toupet slips off ...
SPLASH = RD + 0.75   # ... into his mug
LAUGH = RD + 0.95
T6 = 19.05           # Tante: "Oma, und du? Wer war dein erster Freund?"      (Freund 21.90 -> 22.38)
O2 = 22.50           # Oma: "Euer Opa. … und sein Bruder. Und der Postbote. Und der halbe Kegelclub."
OPA_END = O2 + 0.96
BRUDER = O2 + 2.07
POSTBOTE = O2 + 3.45
KEGEL = O2 + 5.37
O2_END = O2 + 6.15
ALL = O2_END + 0.05  # everybody drinks in shock
O3 = ALL + 0.40      # Oma: (sips tea) "Ich hab nix zu verbergen. … So, Kevin… hast du eigentlich 'ne Freundin?"
VERB_END = O3 + 2.73
CROWN = VERB_END + 0.05
SO_KEVIN = O3 + 3.54
O3_END = O3 + 6.69
FACE = O3_END + 0.05     # Kevin's face drops into the potato salad (= hook picture)
CARD = FACE + 0.75
END = CARD + 2.8
HOOK_T = FACE + 0.6      # the hook shows the world at this moment

VOICES = [('t1', 'tante', 't1.mp3', T1, None), ('r1', 'ralf', 'r1.mp3', R1, 1.85),
          ('r3', 'ralf', 'r3.mp3', R3, None), ('k3', 'kevin', 'k3.mp3', K3, None),
          ('k4', 'kevin', 'k4.mp3', K4, None), ('t6', 'tante', 't6.mp3', T6, None),
          ('o2', 'oma', 'o2.mp3', O2, None), ('o3', 'oma', 'o3.mp3', O3, None)]

SUB_LINES = [
    (T1, 'tante', 3.3, [('Na', 0.06), ('Kevin…', 0.57), ('immer', 1.86), ('noch', 2.16), ('keine', 2.34),
                        ('Freundin?', 2.64)], {'Freundin?'}),
    (R1, 'ralf', 1.74, [('Und,', 0.09), ('was', 0.72), ('verdienste', 0.90), ('so?', 1.41)], {'verdienste'}),
    (R3, 'ralf', 1.6, [('So', 0.32), ('wenig?!', 0.72)], {'wenig?!'}),
    (K3, 'kevin', 3.54, [('Tante', 0.33), ('Doris…', 0.78), ('wie', 1.86), ('alt', 2.13), ('bist', 2.37),
                         ('du', 2.61), ('WIRKLICH?', 2.73)], {'WIRKLICH?'}),
    (K4, 'kevin', 3.36, [('Onkel', 0.16), ('Ralf…', 0.64), ('sind', 1.60), ('das', 1.92), ('deine', 2.04),
                         ('echten', 2.40), ('Haare?', 2.88)], {'echten', 'Haare?'}),
    (T6, 'tante', 3.33, [('Oma,', 0.15), ('und', 0.81), ('du?', 1.08), ('Wer', 1.83), ('war', 2.07),
                         ('dein', 2.22), ('erster', 2.52), ('Freund?', 2.85)], {'erster', 'Freund?'}),
    (O2, 'oma', 1.0, [('Euer', 0.09), ('Opa.', 0.45)], {'Opa.'}),
    (O2 + 1.80, 'oma', 2.4, [('…und', 0.06), ('sein', 0.27), ('Bruder.', 0.48), ('Und', 1.32), ('der', 1.53),
                             ('Postbote.', 1.65)], {'Bruder.', 'Postbote.'}),
    (O2 + 4.40, 'oma', 1.75, [('Und', 0.07), ('der', 0.43), ('halbe', 0.64), ('Kegelclub.', 0.97)],
     {'Kegelclub.'}),
    (O3, 'oma', 2.73, [('Ich', 1.26), ('hab', 1.47), ('nix', 1.65), ('zu', 1.95), ('verbergen.', 2.10)],
     {'nix', 'verbergen.'}),
    (O3 + 3.50, 'oma', 3.19, [('So,', 0.04), ('Kevin…', 0.58), ('hast', 1.69), ('du', 1.96), ('eigentlich', 2.05),
                              ("'ne", 2.47), ('Freundin?', 2.59)], {'Freundin?'}),
]

fam.ks.SUB_COL['ralf'] = C('#8fd0ff')
fam.setup('heiligabend', VOICES, SUB_LINES)
_mouth, _talking = fam.mouth, fam.talking
TABLE_Y = fam.TABLE_Y
KEVIN, OMA, TANTE = fam.ks.KEVIN, fam.OMA, fam.TANTE
OMA_X, RALF_X, KEV_X, TANTE_X = -600.0, -300.0, 0.0, 300.0
RALF = dict(fam.ks.person_style(5), hair_style='opa', top_kind='shirt', hair=C('#9a9a9a'), top=C('#556070'),
            detail=2, head_rx=90, head_ry=96, eye_scale=0.85, torso=200, shoulder_w=78)


def story_t(t):
    """The hook shows the end of the evening."""
    return HOOK_T if t < REWIND else t


def mouth(who, t):
    return _mouth(who, t) if t >= REWIND else 0.0


def talking(who, t):
    return _talking(who, t) if t >= REWIND else False


# ------------------------------------------------------------------ the race
DUR = 0.6
ALL_DUR = 1.0


def drink_phase(t, t0, dur=DUR):
    lt = (t - t0) / dur
    if not 0 <= lt < 1:
        return 0.0
    return ss(0.0, 0.3, lt) * (1 - ss(0.75, 1.0, lt))


def kev_p(t):
    return 0.2 * ss(D1 + 0.3, D1 + 0.55, t) + 0.2 * ss(D2 + 0.3, D2 + 0.55, t) + 1.2 * ss(ALL + 0.2, ALL + 0.9, t)


def tante_p(t):
    return 0.3 + 0.6 * ss(TG + 0.2, TG + 0.8, t) + 0.5 * ss(ALL + 0.2, ALL + 0.9, t)


def ralf_p(t):
    return 0.3 + 0.4 * ss(RD + 0.2, RD + 0.8, t) + 0.5 * ss(ALL + 0.2, ALL + 0.9, t)


def oma_p(t):
    return 0.0


def drunk(p):
    return clamp(p / 1.5)


# ------------------------------------------------------------------ props
def sekt_glass(c, fill=1.0):
    def body():
        c.move_to(-16, -110)
        c.line_to(16, -110)
        c.line_to(11, -40)
        c.curve_to(8, -30, -8, -30, -11, -40)
        c.close_path()
    c.new_path()
    body()
    fs(c, (0.88, 0.95, 1.0, 0.6), 4)
    if fill > 0:
        c.save()
        c.rectangle(-20, -40 - 62 * fill, 40, 62 * fill)
        c.clip()
        c.new_path()
        body()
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
        poly(c, [(-16, -4 - h), (16, -4 - h), (13, -4), (-13, -4)])
        src(c, (1, 1, 1, 0.85))
        c.fill()


def mug(c, fill=1.0, col='#c9302c', toupet=False):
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
    for k in range(3):
        ell(c, -14 + k * 14, -40 + (k % 2) * 12, 4, 4)
        src(c, (1, 1, 1, 0.9))
        c.fill()
    if fill > 0.2:
        ell(c, 0, -76, 26, 6)
        fs(c, C('#6e1420'), 2)
    if toupet:   # the toupet floating in the Glühwein
        c.new_path()
        c.move_to(-40, -76)
        c.curve_to(-38, -118, 38, -118, 40, -76)
        c.curve_to(14, -84, -14, -84, -40, -76)
        c.close_path()
        fs(c, C('#3a2216'), 5)
        for k in range(3):
            c.move_to(-22 + k * 18, -92)
            c.curve_to(-16 + k * 18, -104, -8 + k * 18, -100, -6 + k * 18, -90)
        src(c, (0.65, 0.45, 0.3, 0.9))
        c.set_line_width(4)
        c.stroke()


def tea(c):
    ell(c, 0, -4, 46, 10)
    fs(c, C('#f4f1ea'), 4)
    rrect(c, -28, -58, 56, 54, 14)
    fs(c, C('#f4f1ea'), 5)
    c.new_path()
    c.arc(30, -32, 13, -math.pi / 2, math.pi / 2)
    src(c, OUT)
    c.set_line_width(10)
    c.stroke_preserve()
    src(c, C('#f4f1ea'))
    c.set_line_width(4)
    c.stroke()
    for k in range(3):   # little flowers
        ell(c, -14 + k * 14, -30, 5, 5)
        src(c, C('#b77fe0'))
        c.fill()
    c.move_to(-26, -54)   # tea bag string
    c.curve_to(-36, -40, -34, -20, -40, -10)
    src(c, (0.4, 0.4, 0.4, 1))
    c.set_line_width(2)
    c.stroke()
    rrect(c, -48, -14, 14, 16, 2)
    fs(c, C('#e5c75a'), 2)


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
    text(c, label, 0, -68, 15, C('#7a1f1f'))
    c.restore()


def salad_bowl(c, s=1.0):
    """Kartoffelsalat bowl, origin = bottom centre."""
    rnd = random.Random(7)
    c.save()
    c.scale(s, s)
    c.new_path()
    c.move_to(-160, -120)
    c.curve_to(-140, -215, 140, -215, 160, -120)
    c.close_path()
    fs(c, C('#f6eec9'), 5)
    for k in range(16):
        bx = rnd.uniform(-125, 125)
        by = -130 - rnd.uniform(0, 60) * (1 - abs(bx) / 160)
        rrect(c, bx - 13, by - 11, 26, 22, 6)
        fs(c, [C('#e8c766'), C('#f0d27a'), C('#7fbf4a')][k % 3], 3)
    c.new_path()
    c.move_to(-180, -125)
    c.curve_to(-170, -20, -90, 0, 0, 0)
    c.curve_to(90, 0, 170, -20, 180, -125)
    c.close_path()
    fs(c, C('#fbfbfb'), 6)
    rrect(c, -186, -136, 372, 24, 12)
    fs(c, C('#2f5fb3'), 5)
    for k in range(5):
        ell(c, -120 + k * 60, -70, 12, 12)
        src(c, C('#2f5fb3'))
        c.fill()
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
        elif kind == 'toupetmug':
            mug(c, fill, toupet=True)
        elif kind == 'tea':
            tea(c)
        elif kind == 'bottle':
            c.translate(0, 60)
            bottle(c, s=0.8)
    return upright(f)


DRINK_ARM = (142, 140)


def drink_pose(kw, kind, ph, tilt=1.1, deep=1.0):
    kw['arm_f'] = (lerp(30, DRINK_ARM[0] + 6 * (deep - 1), ph), lerp(60, DRINK_ARM[1] + 10 * (deep - 1), ph))
    kw['hold_f'] = drink_item(kind, tilt=tilt * ph, fill=1 - 0.9 * ss(0.5, 1.0, ph))
    if ph > 0.6:
        kw['expr'] = 'sip'
        kw['mouth'] = 0.0
    kw['head_tilt'] = -9 * ph * deep


# ------------------------------------------------------------------ faces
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


def salad_bits(amount):
    def f(ctx, cx, cy, rx, ry, lw):
        if amount <= 0:
            return
        for k, (dx, dy) in enumerate(((-0.4, -0.9), (0.2, -1.05), (0.55, -0.8), (-0.1, -0.7))):
            rrect(ctx, cx + rx * dx - 11, cy + ry * dy - 9, 22, 18, 5)
            fs(ctx, C('#e8c766' if k % 2 else '#f6eec9'), 3)
    return f


def kevin_fig(c, t, x=KEV_X, y=0.0, s=1.0, **kw):
    bl = kw.pop('blush', 0.0)
    extra = kw.pop('extra', None)
    kw.setdefault('blink', blink(t, 0.3))
    if 'mouth' not in kw:
        kw['mouth'] = mouth('kevin', t)
    kw.setdefault('squash', 1 + 0.012 * math.sin(t * 2.6))
    sweat = fam.ks.sweat_drops(kw.pop('sweat_amt', 0.0), t)

    def he(ctx, cx, cy, rx, ry, lw):
        if bl > 0.01:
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
        rosy(bl)(ctx, cx, cy, rx, ry, lw)
        sweat(ctx, cx, cy, rx, ry, lw)
        if extra:
            extra(ctx, cx, cy, rx, ry, lw)
    figure(c, KEVIN, x, y, s, head_extra=he, **kw)


def face_drop(t):
    return eo(clamp((t - FACE) / 0.22))


def kevin_kw(t):
    d = drunk(kev_p(t))
    kw = dict(face=1, arm_b=(20, 60), arm_f=(30, 60), expr='bored', look=(0.85, 0.0), blush=0.9 * d,
              lean=6 * d * math.sin(t * 2.2))
    y = 0.0
    if talking('tante', t) or talking('ralf', t):
        kw['expr'] = 'nervous'
    if R1 - 0.1 <= t < TURN:
        kw.update(face=-1)
    for t0, kind in ((D1, 'sekt'), (D2, 'schnaps')):
        if t0 <= t < t0 + DUR:
            drink_pose(kw, kind, drink_phase(t, t0))
    if R3 + 0.3 <= t < TURN:   # "So wenig?!" – offended
        kw.update(face=-1, expr='bored', look=(0.85, 0.05), brow_extra=8)
    if TURN <= t < K4:   # attacks Tante
        kw.update(face=1, expr='smirk' if not talking('kevin', t) else 'talk', look=(0.9, 0.0), arm_f=(78, 42),
                  hand_f='point')
        if t >= TG:
            kw.update(expr='surprised', hand_f=None, arm_f=(30, 60))
    if K4 <= t < T6:     # attacks Ralf
        kw.update(face=-1, expr='smirk' if not talking('kevin', t) else 'talk', look=(0.9, 0.0), arm_f=(78, 42),
                  hand_f='point')
        if t >= RD:
            kw.update(hand_f=None, arm_f=(30, 60), expr='surprised')
        if t >= SPLASH:
            kw.update(expr='laugh', arm_f=(60, 100), hand_f='open')
    if T6 <= t < ALL:    # looks at Oma
        kw.update(face=-1, look=(0.9, 0.0), expr='grin' if t < BRUDER + 0.3 else 'surprised')
        if t >= POSTBOTE:
            kw['expr'] = 'shock'
        if t >= KEGEL:
            kw['expr'] = 'panic'
    if ALL <= t < ALL + ALL_DUR:   # the bottle
        ph = ss(ALL, ALL + 0.2, t) * (1 - ss(ALL + ALL_DUR - 0.2, ALL + ALL_DUR, t))
        kw.update(face=1, arm_f=(lerp(30, 150, ph), lerp(60, 150, ph)), hold_f=drink_item('bottle', 1.6 * ph),
                  expr='sip', mouth=0.0, head_tilt=-16 * ph)
    elif ALL + ALL_DUR <= t < FACE:
        kw.update(face=-1, expr='smirk', look=(0.9, 0.1))
        if t >= SO_KEVIN:
            kw.update(expr='nervous', look=(0.9, 0.0), sweat_amt=0.9, squash=0.97)
    if t >= FACE:   # face in the potato salad, out cold
        u = face_drop(t)
        y = 265 * u
        kw.update(face=1, expr='sip', mouth=0.0, look=(0.0, 0.5), arm_f=(30, 60), lean=0, head_tilt=0,
                  blink=1.0, extra=salad_bits(u))
    return y, kw


# ------------------------------------------------------------------ Onkel Ralf
def toupet_state(t):
    lt = t - TOUPET
    if lt < 0:
        return None
    u = clamp(lt / (SPLASH - TOUPET))
    return -60 * eo(u), 330 * u * u, -1.0 * eo(u)


def toupet(ctx, cx, cy, rx, ry, lw, t):
    st = toupet_state(t)
    if st is not None and t >= SPLASH:
        return
    dx, dy, rot = st if st else (0.0, 0.0, 0.0)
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
        x0 = -rx * 0.5 + k * rx * 0.3
        ctx.move_to(x0, -ry * 0.16)
        ctx.curve_to(x0 + rx * 0.1, -ry * 0.28, x0 + rx * 0.2, -ry * 0.2, x0 + rx * 0.25, -ry * 0.1)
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
    d = drunk(ralf_p(t))
    mugkind = 'toupetmug' if t >= SPLASH else 'gluehwein'
    kw = dict(face=1, expr='smug', look=(0.85, 0.0), arm_f=(30, 60), arm_b=(20, 60),
              hold_f=drink_item(mugkind), mouth=mouth('ralf', t), blink=blink(t, 1.1),
              lean=4 * d * math.sin(t * 1.9 + 1))
    if talking('ralf', t):
        kw.update(expr='talk' if mouth('ralf', t) > 0.2 else 'smug', arm_f=(75, 30), hold_f=None, hand_f='open')
    if R3 <= t < R3 + 1.7:   # pity
        kw.update(expr='shock' if mouth('ralf', t) > 0.2 else 'nervous', arm_f=(70, 30), hand_f='open', hold_f=None)
    if TURN <= t < K4:
        kw.update(expr='grin', look=(0.9, 0.0))
    if K4 <= t < RD:
        kw.update(expr='surprised' if t < K4 + 2.0 else 'nervous', look=(0.9, 0.0), sweat=0.6 if t > K4 + 2 else 0)
    if RD <= t < RD + 1.0:   # drinks, head back – the toupet slips
        ph = ss(RD, RD + 0.2, t) * (1 - ss(RD + 0.8, RD + 1.0, t))
        drink_pose(kw, mugkind, ph, tilt=1.4, deep=1.6)
    if RD + 1.0 <= t < ALL:   # bald, staring at his mug
        kw.update(expr='bored', look=(0.3, 0.7), sweat=0.5)
        if t >= T6:
            kw.update(look=(-0.9, 0.0), face=-1, expr='surprised' if t < POSTBOTE else 'shock')
            if t >= KEGEL:
                kw['expr'] = 'panic'
    if ALL <= t < ALL + ALL_DUR:
        ph = ss(ALL, ALL + 0.2, t) * (1 - ss(ALL + ALL_DUR - 0.2, ALL + ALL_DUR, t))
        drink_pose(kw, mugkind, ph, tilt=1.4, deep=1.6)
    elif t >= ALL + ALL_DUR:
        kw.update(expr='bored', look=(0.6, 0.3), lean=5 * math.sin(t * 1.7))
    kw['head_extra'] = ralf_extra(t, 0.35 + 0.65 * d)
    figure(c, RALF, RALF_X, 0, 1.0, **kw)


# ------------------------------------------------------------------ Tante Doris
def tante(c, t):
    d = drunk(tante_p(t))
    kw = dict(face=-1, expr='smug', look=(0.85, 0.0), arm_f=(30, 60), arm_b=(20, 60),
              hold_f=drink_item('gluehwein'), lean=4 * d * math.sin(t * 2.0 + 2),
              head_extra=rosy(0.4 + 0.6 * d), blink=blink(t, 2.4))
    if talking('tante', t):
        kw.update(expr='talk' if mouth('tante', t) > 0.2 else 'smirk', arm_f=(62, 45), hold_f=None, hand_f='point')
    if R1 <= t < TURN:
        kw.update(expr='smirk', look=(0.85, 0.0))
    if K3 <= t < TG:   # gets attacked
        kw.update(expr='surprised' if t < K3 + 2.6 else 'shock', look=(0.85, 0.0))
    if TG <= t < TG + 0.8:   # exes the mug without a word
        ph = ss(TG, TG + 0.15, t) * (1 - ss(TG + 0.65, TG + 0.8, t))
        drink_pose(kw, 'gluehwein', ph, tilt=1.5, deep=1.7)
    if TG + 0.8 <= t < T6:
        kw.update(expr='smirk', look=(0.85, 0.0))
        if t >= SPLASH:
            kw.update(expr='laugh')
    if T6 <= t < ALL:
        kw.update(look=(0.9, 0.0))
        if not talking('tante', t):
            kw.update(expr='grin' if t < BRUDER + 0.3 else 'surprised')
            if t >= POSTBOTE:
                kw.update(expr='shock', arm_f=(160, 50), hand_f='open', hold_f=None)
            if t >= KEGEL:
                kw['expr'] = 'panic'
    if ALL <= t < ALL + ALL_DUR:
        ph = ss(ALL, ALL + 0.15, t) * (1 - ss(ALL + ALL_DUR - 0.2, ALL + ALL_DUR, t))
        drink_pose(kw, 'gluehwein', ph, tilt=1.5, deep=1.7)
    elif t >= ALL + ALL_DUR:   # wasted, swaying
        kw.update(expr='smirk', look=(0.3 * math.sin(t * 3), 0.2), lean=7 * math.sin(t * 1.5 + 2))
    kw['mouth'] = kw.get('mouth', mouth('tante', t))
    figure(c, TANTE, TANTE_X, 0, 1.0, **kw)


# ------------------------------------------------------------------ Oma: sober, sweet, terrifying
def oma(c, t):
    kw = dict(face=1, expr='calm', look=(0.85, 0.0), arm_f=(30, 60), arm_b=(20, 60), hold_f=drink_item('tea'),
              mouth=mouth('oma', t), blink=blink(t, 1.7), lean=0.0)
    if talking('oma', t):
        kw['expr'] = 'talk' if mouth('oma', t) > 0.2 else 'calm'
    if T6 <= t < O2:   # everyone looks at her – she smiles
        kw.update(expr='smug', look=(0.4, -0.2))
    if O2 <= t < O2_END:
        kw.update(look=(0.3, -0.5) if t < OPA_END + 0.2 else (0.9, 0.0))
        if not talking('oma', t):
            kw['expr'] = 'smug' if t < OPA_END + 0.5 else 'calm'
    if O3 <= t < O3 + 1.2:   # sips her tea
        ph = ss(O3, O3 + 0.25, t) * (1 - ss(O3 + 0.95, O3 + 1.2, t))
        kw.update(arm_f=(lerp(30, 140, ph), lerp(60, 140, ph)), hold_f=drink_item('tea', 0.5 * ph), expr='sip',
                  mouth=0.0, head_tilt=-5 * ph)
    if VERB_END <= t < SO_KEVIN:
        kw.update(expr='smug', look=(0.9, 0.0))
    if t >= SO_KEVIN:
        kw.update(expr='smug' if not talking('oma', t) else 'talk', look=(0.9, 0.0))
    figure(c, OMA, OMA_X, 0, 1.0, **kw)


# ------------------------------------------------------------------ scene
def table_props(c, t):
    done = sum(1 for t0 in (D1, D2) if t >= t0 + DUR)
    for k, kind in enumerate(('sekt', 'schnaps')[:done]):
        c.save()
        c.translate(KEV_X + 150 + k * 44, TABLE_Y + 12)
        c.scale(0.7, 0.7)
        if kind == 'sekt':
            sekt_glass(c, 0.0)
        else:
            shot_glass(c, 0.0)
        c.restore()
    if t < ALL:   # the bottle waits
        c.save()
        c.translate(KEV_X - 150, TABLE_Y + 12)
        bottle(c, s=0.7)
        c.restore()
    elif t >= ALL + ALL_DUR:   # empty bottle lying on the table
        c.save()
        c.translate(KEV_X - 160, TABLE_Y - 10)
        c.rotate(-1.5)
        bottle(c, s=0.7)
        c.restore()
    c.save()   # Kartoffelsalat in front of Kevin
    c.translate(KEV_X, TABLE_Y + 14)
    salad_bowl(c, 0.62)
    c.restore()


def table_scene(F, cam, t, bg_blur=0.9):
    F.draw(cam, lambda c: fam.room_back(c, t))
    F.blur(bg_blur)
    ky, kkw = kevin_kw(t)

    def draw(c):
        oma(c, t)
        ralf(c, t)
        tante(c, t)
        if ky > 0:   # slumped: hide everything below the table edge
            c.save()
            c.rectangle(-3000, -3000, 6000, 3000 + TABLE_Y + 10)
            c.clip()
            kevin_fig(c, t, KEV_X, y=ky, **kkw)
            c.restore()
        else:
            kevin_fig(c, t, KEV_X, y=ky, **kkw)
        fam.table_front(c, t)
        table_props(c, t)
    F.hero(cam, draw, ga=0.0)


WIDE = (-150, -521, 0.78)
OMA_CU = (-520, -600, 1.12)


def shot_wide(F, t):
    st = story_t(t)
    cam = Cam(*WIDE)
    table_scene(F, cam, st)
    if SPLASH <= st < SPLASH + 0.45:
        sx, sy = cam.to_screen(RALF_X + 40, -560)
        fam.radial_lines(F.ctx, sx, sy, 1 - (st - SPLASH) / 0.45, st, col=(1, 0.9, 0.4))
    if st >= FACE + 0.1:   # zzz
        sx, sy = cam.to_screen(KEV_X + 110, -520)
        for k in range(3):
            ph = (st * 0.7 + k / 3) % 1.0
            text(F.ctx, 'Z', sx + 30 * k + 20 * ph, sy - 120 * ph - 30 * k, 30 + 14 * k, (1, 1, 1, 1 - ph),
                 outline=OUT, ow=6)
    if t < REWIND:   # hook: night tint
        F.ctx.set_source_rgba(0.05, 0.05, 0.2, 0.18)
        F.ctx.paint()


def shot_oma(F, t):
    table_scene(F, Cam(*OMA_CU), t, bg_blur=1.4)


SHOTS = [(0.0, shot_wide), (O2 - 0.05, shot_oma), (KEGEL + 0.55, shot_wide), (O3 + 1.25, shot_oma),
         (SO_KEVIN - 0.05, shot_wide)]


# ------------------------------------------------------------------ HUD
def safe_scale(ctx, k):
    k = max(k, 1e-3)
    ctx.scale(k, k)


def hook_ribbon(ctx, t):
    """Two-line red ribbon with the rule of the game, red 'POV' on a gold tag."""
    k = back_out(clamp(t / 0.3))
    ctx.save()
    ctx.translate(W / 2, 335)
    safe_scale(ctx, k)
    x0, x1, h = -420, 420, 150
    for sx in (-1, 1):
        xe = sx * 440
        poly(ctx, [(sx * 370, -h / 2 + 24), (xe, -h / 2 + 24), (sx * 424, 30), (xe, h / 2 + 24), (sx * 370, h / 2 + 24)])
        fs(ctx, C('#8f1d1d'), 6)
    ctx.new_path()
    ctx.move_to(x0, -h / 2)
    ctx.curve_to(-140, -h / 2 - 12, 140, -h / 2 - 12, x1, -h / 2)
    ctx.line_to(x1, h / 2)
    ctx.curve_to(140, h / 2 - 12, -140, h / 2 - 12, x0, h / 2)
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

    def line(txt, y, size, grad):
        ctx.select_font_face('Inter', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(size)
        ext = ctx.text_extents(txt)
        if ext.x_advance > 790:
            ctx.set_font_size(size * 790 / ext.x_advance)
            ext = ctx.text_extents(txt)
        ctx.move_to(-ext.x_advance / 2 - ext.x_bearing, y)
        ctx.text_path(txt)
        src(ctx, (0.25, 0.05, 0.03, 1))
        ctx.set_line_width(9)
        ctx.stroke_preserve()
        if grad:
            gg = cairo.LinearGradient(0, y + ext.y_bearing, 0, y)
            gg.add_color_stop_rgb(0, 1.0, 0.95, 0.65)
            gg.add_color_stop_rgb(1, 0.95, 0.72, 0.2)
            ctx.set_source(gg)
        else:
            src(ctx, (1, 1, 1, 1))
        ctx.fill()
    line('Peinliche Frage beantworten', -12, 50, False)
    line('… oder einen Schluck trinken!', 50, 58, True)
    ty = -h / 2 - 16
    ctx.select_font_face('Inter', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(38)
    pe = ctx.text_extents('POV')
    tw, th = pe.x_advance + 40, 52
    rrect(ctx, -tw / 2, ty - th / 2, tw, th, 16)
    fs(ctx, C('#ffd23f'), 5)
    ctx.move_to(-pe.x_advance / 2 - pe.x_bearing, ty - (pe.y_bearing + pe.height / 2))
    ctx.text_path('POV')
    src(ctx, C('#c8102e'))
    ctx.fill()
    ctx.restore()


def fmt(p):
    return f'{p:.1f}'.replace('.', ',') + ' ‰'


BOXES = [('OMA', '#d9b0ff', oma_p, 216), ('RALF', '#8fd0ff', ralf_p, 432), ('KEVIN', '#ffb14a', kev_p, 648),
         ('TANTE', '#7fe08a', tante_p, 864)]
BOX_Y = 528
POPS = {'KEVIN': (D1 + 0.55, D2 + 0.55, ALL + 0.9), 'TANTE': (TG + 0.8, ALL + 0.9), 'RALF': (RD + 0.8, ALL + 0.9),
        'OMA': ()}


def counter_box(ctx, x, y, label, col, p, w=200, h=120, pop=1.0, crown=0.0, ring=0.0):
    danger = p >= 1.1
    ctx.save()
    ctx.translate(x, y)
    safe_scale(ctx, pop)
    rrect(ctx, -w / 2, -h / 2, w, h, 22)
    fs(ctx, C('#7a0f14', 0.92) if danger else (0.06, 0.06, 0.08, 0.82), 6, out=C(col))
    text(ctx, label, 0, -h / 2 + 34, 28, C(col))
    text(ctx, fmt(p), 0, h / 2 - 20, 50, C('#ffe14d') if danger else (1, 1, 1, 1), outline=OUT, ow=7)
    bw = w - 36
    rrect(ctx, -bw / 2, h / 2 + 8, bw, 14, 7)
    src(ctx, (0, 0, 0, 0.55))
    ctx.fill()
    fr = clamp(p / 1.8)
    if fr > 0:
        rrect(ctx, -bw / 2, h / 2 + 8, bw * fr, 14, 7)
        src(ctx, C('#e5484d') if danger else C(col))
        ctx.fill()
    lx = -bw / 2 + bw * 1.1 / 1.8
    ctx.move_to(lx, h / 2 + 3)
    ctx.line_to(lx, h / 2 + 27)
    src(ctx, (1, 1, 1, 0.95))
    ctx.set_line_width(4)
    ctx.stroke()
    if ring > 0:   # red hand-drawn circle (hook)
        ctx.save()
        ctx.rotate(-0.08)
        ctx.scale(1.0, 0.72)
        ctx.new_path()
        ctx.arc(0, 8, 128, -2.6, -2.6 + 6.0 * ring)
        src(ctx, C('#ff2d3d'))
        ctx.set_line_width(10)
        ctx.stroke()
        ctx.restore()
    if crown > 0:
        ctx.save()
        ctx.translate(0, -h / 2 - 22)
        safe_scale(ctx, crown * 0.7)
        poly(ctx, [(-60, 22), (-70, -30), (-32, -2), (0, -42), (32, -2), (70, -30), (60, 22)])
        fs(ctx, C('#ffd23f'), 6)
        for xx in (-34, 0, 34):
            ell(ctx, xx, 8, 7, 7)
            src(ctx, C('#e5484d'))
            ctx.fill()
        ctx.restore()
    ctx.restore()


def hud(ctx, t):
    if t >= CARD + 0.2:
        return
    st = story_t(t)
    for label, col, fn, x in BOXES:
        p = fn(st)
        pop = 1.0
        for t0 in POPS[label]:
            if st >= t0:
                pop = max(pop, 1 + 0.16 * math.exp(-(st - t0) * 8))
        crown = back_out(clamp((st - CROWN) / 0.3)) if label == 'OMA' and st >= CROWN else 0.0
        ring = ss(0.5, 1.0, t) if (label == 'OMA' and t < REWIND) else 0.0
        counter_box(ctx, x, BOX_Y, label, col, p, pop=pop, crown=crown, ring=ring)
    if CROWN <= st and t >= REWIND:
        k = back_out(clamp((st - CROWN) / 0.3))
        ctx.save()
        ctx.translate(216, BOX_Y + 104)
        ctx.rotate(-0.06)
        safe_scale(ctx, k)
        rrect(ctx, -100, -28, 200, 50, 16)
        fs(ctx, C('#ffd23f'), 5)
        text(ctx, 'SIEGERIN', 0, 11, 30, C('#1b1b1b'))
        ctx.restore()


def hook_overlay(ctx, t):
    if t >= REWIND:
        return
    k = back_out(clamp((t - 0.1) / 0.3))
    ctx.save()
    ctx.translate(W / 2, 1300)
    ctx.rotate(-0.03)
    safe_scale(ctx, k)
    rrect(ctx, -420, -110, 840, 210, 34)
    fs(ctx, (0.05, 0.05, 0.08, 0.88), 7, out=C('#ffd23f'))
    text(ctx, 'Nur Oma ist nüchtern.', 0, -22, 62, (1, 1, 1, 1), outline=OUT, ow=9)
    text(ctx, 'WARUM?', 0, 70, 80, C('#ffd23f'), outline=OUT, ow=10)
    ctx.restore()
    ctx.save()
    ctx.translate(W / 2, 668)
    rrect(ctx, -100, -36, 200, 62, 20)
    fs(ctx, (0.05, 0.05, 0.08, 0.8), 5, out=(1, 1, 1, 1))
    text(ctx, '23:30', 0, 12, 42, (1, 1, 1, 1))
    ctx.restore()


def rewind_fx(ctx, t):
    lt = t - REWIND
    if not 0 <= lt < 1.25:
        return
    if lt < 0.45:   # VHS rewind
        rnd = random.Random(int(t * 30))
        ctx.set_source_rgba(1, 1, 1, 0.22 * (1 - lt / 0.45))
        ctx.paint()
        for _ in range(7):
            y = rnd.uniform(240, 1500)
            ctx.rectangle(0, y, W, rnd.uniform(4, 16))
            ctx.set_source_rgba(1, 1, 1, 0.35)
            ctx.fill()
        poly(ctx, [(200, 1300), (260, 1260), (260, 1340)])
        poly(ctx, [(260, 1300), (320, 1260), (320, 1340)])
        src(ctx, (1, 1, 1, 0.9))
        ctx.fill()
    a = 1 - ss(1.0, 1.25, lt)
    k = back_out(clamp(lt / 0.25))
    ctx.save()
    ctx.translate(W / 2, 730)
    ctx.rotate(0.03)
    safe_scale(ctx, k)
    rrect(ctx, -330, -62, 660, 112, 28)
    fs(ctx, (0.05, 0.05, 0.08, 0.88 * a), 6, out=C('#ffd23f', a))
    text(ctx, '18:00 · 5 Stunden vorher', 0, 14, 46, C('#ffd23f', a), outline=(0, 0, 0, a), ow=8)
    ctx.restore()


def buttons(ctx, t):
    if not BTN0 <= t < BTN1:
        return
    lt = t - BTN0
    out = ss(BTN1 - 0.15, BTN1, t)
    picked = t >= BTN_PICK
    for i, (label, x) in enumerate((('ANTWORTEN', 330), ('TRINKEN', 750))):
        k = back_out(clamp((lt - 0.08 * i) / 0.2)) * (1 - out)
        if k <= 0.01:
            continue
        ctx.save()
        ctx.translate(x, 760)
        safe_scale(ctx, k * (1.12 if (picked and i == 1) else (0.9 if picked else 1.0)))
        rrect(ctx, -180, -46, 360, 92, 46)
        if i == 0:
            fs(ctx, C('#9aa3b0') if picked else C('#ffffff'), 6)
            text(ctx, label, 0, 16, 40, C('#3a3a3a'))
            if picked:
                ctx.move_to(-150, 0)
                ctx.line_to(150, 0)
                src(ctx, C('#e5484d'))
                ctx.set_line_width(8)
                ctx.stroke()
        else:
            fs(ctx, C('#ffd23f') if picked else C('#ffffff'), 6)
            text(ctx, label, 0, 16, 40, C('#c9302c') if picked else C('#3a3a3a'))
            if picked:
                ctx.move_to(130, -6)
                ctx.line_to(150, 18)
                ctx.line_to(190, -36)
                src(ctx, OUT)
                ctx.set_line_width(16)
                ctx.stroke_preserve()
                src(ctx, C('#3fd16b'))
                ctx.set_line_width(8)
                ctx.stroke()
        ctx.restore()
    text(ctx, 'Bedenkzeit: 0,0 s', W / 2, 862, 34, (1, 1, 1, 0.95 * (1 - out)), outline=OUT, ow=7)


def turn_pill(ctx, t):
    lt = t - TURN
    if not 0 <= lt < 1.1:
        return
    k = back_out(clamp(lt / 0.2)) * (1 - ss(0.9, 1.1, lt))
    ctx.save()
    ctx.translate(W / 2, 740)
    ctx.rotate(-0.05)
    safe_scale(ctx, k)
    rrect(ctx, -300, -50, 600, 92, 28)
    fs(ctx, C('#1b1b1b', 0.9), 7, out=C('#ffb14a'))
    text(ctx, 'Kevin fragt zurück!', 0, 14, 48, C('#ffb14a'))
    ctx.restore()


def taxi_stamp(ctx, t):
    lt = t - (ALL + 0.75)
    if not 0 <= lt < 1.2:
        return
    a = 1 - ss(1.0, 1.2, lt)
    if lt < 0.5:
        ctx.set_source_rgba(0.9, 0.05, 0.1, 0.22 * (1 - lt / 0.5))
        ctx.paint()
    k = lerp(2.2, 1.0, eo(clamp(lt / 0.16)))
    ctx.save()
    ctx.translate(W / 2, 800)
    ctx.rotate(-0.12)
    ctx.scale(k, k)
    rrect(ctx, -330, -85, 660, 170, 24)
    src(ctx, (1, 1, 1, 0.85 * a))
    ctx.fill_preserve()
    src(ctx, (0.85, 0.08, 0.12, a))
    ctx.set_line_width(14)
    ctx.stroke()
    text(ctx, 'TAXI BESTELLEN!', 0, -2, 70, (0.85, 0.08, 0.12, a))
    text(ctx, 'für alle außer Oma', 0, 54, 34, (0.25, 0.25, 0.25, a))
    ctx.restore()


def footnote(ctx, t):
    if REWIND <= t < CARD:
        text(ctx, 'Promille grob geschätzt · nicht nachmachen ;)', W / 2, 1522, 24, (1, 1, 1, 0.75), outline=OUT, ow=5)


def post(F, t):
    ctx = F.ctx
    ctx.save()
    ctx.identity_matrix()
    fam.vignette(ctx)
    fam.flash(ctx, t, O2 - 0.05, 0.3)
    fam.flash(ctx, t, FACE + 0.2, 0.5)
    hook_ribbon(ctx, t)
    hud(ctx, t)
    hook_overlay(ctx, t)
    rewind_fx(ctx, t)
    buttons(ctx, t)
    turn_pill(ctx, t)
    taxi_stamp(ctx, t)
    fam.question_card(ctx, t, CARD - 0.004, 'ANTWORTEN', C('#7fe08a'), C('#0f3a17'),
                      'TRINKEN', C('#ffd23f'), C('#5a1010'), size=36, head='Und du?')
    footnote(ctx, t)
    if t >= REWIND:
        fam.subtitles(ctx, t)
    fam.safe_overlay(ctx)
    ctx.restore()
    fam.grain(F, t)


# ------------------------------------------------------------------ audio
def voices_into(put):
    pans = {'kevin': 0.0, 'oma': -0.35, 'tante': 0.3, 'ralf': -0.15}
    for vid, who, fn, start, cut in VOICES:
        v = ZT.decode(os.path.join(fam.EP['assets'], 'voice', fn))
        r = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2)) + 1e-6
        v = v * (0.2 / r)
        if cut:
            v = v[:int(cut * SR)]
            v = v * np.minimum(1, (len(v) - np.arange(len(v))) / (0.03 * SR))
        put(v, start, 1.0, pan=pans[who])


def glug(n_glugs=3):
    out = []
    for _ in range(n_glugs):
        out.append(ZT.gulp())
        out.append(np.zeros(int(0.05 * SR)))
    return np.concatenate(out)


def splash():
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    return ZT.onepole(ZT.noise(n, 77), 2500) * np.exp(-t * 9) * 1.6


def crickets(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    chirp = (np.sin(2 * np.pi * 26 * t) > 0.3) * (np.sin(2 * np.pi * 0.9 * t) > -0.2)
    return np.sin(2 * np.pi * 4300 * t) * chirp * 0.25 * np.minimum(1, t / 0.1)


def rewind_sound(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 1800 - 1200 * t / dur
    return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.12 + ZT.onepole(ZT.noise(n, 5), 4000) * 0.4


def snore(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.clip(np.sin(2 * np.pi * 0.7 * t), 0, 1) ** 2
    return ZT.onepole(ZT.noise(n, 9), 300) * env * 2.0


def build_audio(path, music=True, sfx=True):
    n = int((END + 0.2) * SR)
    mixb = np.zeros((n, 2))
    put = fam.put_into(mixb, n)
    voices_into(put)
    if not sfx:
        return fam.write_wav(mixb, path)
    if music:
        put(ZT.onepole(fam.jingle(REWIND, bpm=80, seed=21), 1500), 0.0, 0.12)
        put(fam.jingle(O2 - REWIND - 0.3, bpm=116, seed=11), REWIND + 0.3, 0.09)
        put(fam.jingle(END - O3_END, bpm=104, seed=14), O3_END, 0.11)
    put(snore(REWIND), 0.0, 0.35)
    put(rewind_sound(0.45), REWIND, 0.45)
    put(ZT.scratch(), REWIND, 0.35)
    put(ZT.pop(600), BTN0, 0.35)
    put(ZT.ding(2093), BTN_PICK, 0.4)
    for t0, kind in ((D1, 'sekt'), (D2, 'schnaps')):
        put(glug(1 if kind == 'schnaps' else 2), t0 + 0.15, 0.55)
        put(ZT.ding(1760), t0 + 0.5, 0.25)
    put(ZT.whoosh(0.3), TURN, 0.3)
    put(ZT.ding(1318), TURN + 0.05, 0.3)
    put(glug(4), TG + 0.12, 0.55)
    put(glug(3), RD + 0.15, 0.5)
    put(ZT.whoosh(0.35), TOUPET, 0.35)
    put(splash(), SPLASH, 0.6)
    put(crickets(T6 - LAUGH), LAUGH, 0.15)
    put(ZT.whoosh(0.25), O2 - 0.08, 0.25)
    put(ZT.ding(2637), OPA_END + 0.1, 0.2)
    put(ZT.whoosh(0.25), KEGEL + 0.5, 0.25)
    put(ZT.scratch(), KEGEL + 0.85, 0.5)
    put(glug(5), ALL + 0.15, 0.6)
    put(fam.thud(), ALL + 0.75, 0.7)
    put(fam.bell(880), ALL + 0.8, 0.3)
    put(ZT.ding(1568), CROWN, 0.4)
    put(ZT.ding(2093), CROWN + 0.15, 0.35)
    put(fam.thud(), FACE + 0.2, 0.8)
    put(splash(), FACE + 0.22, 0.35)
    put(snore(END - FACE - 0.6), FACE + 0.6, 0.3)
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
