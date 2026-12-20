"""STEHT SCHIEF. – Familien-Serie (~35 s, 9:16).

Kevin stellt den Weihnachtsbaum auf, Oma sitzt im Sessel – mit leicht schiefem Kopf.
"Schief." – "Oma, der steckt noch im NETZ!" – Netz auf: Baum explodiert, füllt das Zimmer,
Tante klebt an der Wand. "Schief." – "Und zu groß isser och!" – Absägen, dann der
Links-Rechts-Krieg im Zeitraffer (Zifferblatt 18:00 -> 23:50, Adventskerzen brennen runter,
Mond wandert, Kugeln fliegen ab – eine trifft Kevin –, Oma schläft ein und sagt trotzdem
"Links.", Baum wird bei jedem Schnitt kleiner) bis zum 30-cm-Bäumchen. "Und…?" – "Schief." – Tante drückt Omas Kopf
gerade: "Mama. Dein KOPF ist schief." – Wasserwaage: kerzengerade. "…Ach. Dann war er ja
vorhin gerade." – Kevins Auge zuckt: "…Frohe Weihnachten." – Stern fällt ihm auf den Kopf. Kevin taumelt.
Oma: "Kevin. DU stehst schief." – Kevin kippt um wie ein gefällter Baum. RUMMS.
Karte: Wer sagt bei euch immer: STEHT SCHIEF? Markier ihn!

python3 render.py                       # -> ../../schief.mp4
SAFE=1 python3 render.py preview 1 5 9   # stills -> build/schief/stills/
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'familie'))
import fam  # noqa: E402
from fam import (C, OUT, upright, fs, src, ell, rrect, poly, text, shadow, figure, clamp, lerp, ss, eo,  # noqa: E402,F401
                 back_out, kf, blink, radial_lines, Cam, W, H, SR, ZT, cairo, mix)

ks = fam.ks
ks.KEVIN = dict(ks.KEVIN, hair_style='kevin_natural')
KEVIN, OMA, TANTE = ks.KEVIN, fam.OMA, fam.TANTE

# ------------------------------------------------------------------ timeline
O_S1 = 0.30              # "Schief."
K1 = 1.35                # "Oma, der steckt noch im NETZ!"
SH_SNIP = 3.70
SNIP = 4.05
BOOM = 4.15
SH_OMA1 = 5.00
O_S2 = 5.10              # "Schief."
SH_TANTE = 5.95
R1 = 6.00                # "Und zu groß isser och!"
SH_SAW = 8.05
SAW_DONE = 8.85
RIB_OUT = 9.00
LR0 = 9.15
CMDS = [(9.15, 'L'), (9.85, 'R'), (10.45, 'L'), (10.95, 'R'),
        (11.70, 'L'), (12.10, 'R'), (12.45, 'L'), (12.78, 'R'),
        (13.35, 'L'), (13.60, 'R'), (13.85, 'L'), (14.08, 'R'),
        (14.62, 'L'), (14.80, 'R'), (14.98, 'L'), (15.16, 'R'),
        (15.62, 'L'), (15.76, 'R'), (15.90, 'L'), (16.04, 'R')]
CUTS = [(11.30, 0.78), (12.98, 0.58), (14.30, 0.40), (15.40, 0.26), (16.25, 0.18)]
LR1 = 16.50              # silence
K2 = 17.00               # "Und…?"
SH_OMA2 = 18.20
O_S3 = 18.35             # "…Schief."
SH_WALK = 19.40
WALK0, WALK1 = 19.55, 20.65
R2 = 20.70               # "Mama. Dein KOPF ist schief."
PUSH = R2 + 1.52
SH_LEVEL = 23.70
SH_PILE = 24.60
O2 = 24.75               # "…Ach. Dann war er ja vorhin gerade."
SH_KEV = 27.55
K3 = 28.05               # "…Frohe Weihnachten."
STAR_FALL = 29.85
BONK = 30.20
SH_END = 30.70
O3 = 30.85               # "Kevin. DU stehst schief."
FALL = 33.10
LAND = FALL + 0.62
CARD = 34.40
END = 38.40
SLEEP = 12.30            # Oma nods off in the time-lapse
HIT_I = 4                # command whose flying bauble hits Kevin
N_ORN = 7

VOICES = [('o_s1', 'oma', 'o_schief.mp3', O_S1, None), ('k1', 'kevin', 'k1.mp3', K1, None),
          ('o_s2', 'oma', 'o_schief.mp3', O_S2, None), ('r1', 'tante', 'r1.mp3', R1, None),
          ('k2', 'kevin', 'k2.mp3', K2, None), ('o_s3', 'oma', 'o_schief.mp3', O_S3, None),
          ('r2', 'tante', 'r2.mp3', R2, None), ('o2', 'oma', 'o2.mp3', O2, None),
          ('k3', 'kevin', 'k3_frohe.mp3', K3, None), ('o3', 'oma', 'o3.mp3', O3, None)]
# fast commands: played by build_audio with speed-up; mouth envelope from the files at their start
for i, (ct, d) in enumerate(CMDS):
    VOICES.append((f'c{i}', 'oma' if d == 'L' else 'tante', 'o_links.mp3' if d == 'L' else 'r_rechts.mp3', ct, 0.8))

SUB_LINES = [
    (O_S1, 'oma', 0.75, [('Schief.', 0.12)], {'Schief.'}),
    (K1, 'kevin', 2.3, [('Oma,', .08), ('der', .80), ('steckt', .96), ('noch', 1.28), ('im', 1.44), ('NETZ!', 1.60)],
     {'NETZ!'}),
    (O_S2, 'oma', 0.75, [('Schief.', 0.12)], {'Schief.'}),
    (R1, 'tante', 2.0, [('Und', .08), ('zu', .36), ('groß', .56), ('isser', 1.12), ('och!', 1.36)], {'groß'}),
]
for ct, d in CMDS:
    SUB_LINES.append((ct, 'oma' if d == 'L' else 'tante', 0.35,
                      [('LINKS.' if d == 'L' else 'RECHTS!', 0.12 if d == 'L' else 0.14)], set()))
SUB_LINES += [
    (K2, 'kevin', 1.0, [('Und…?', 0.16)], set()),
    (O_S3, 'oma', 0.75, [('…Schief.', 0.12)], {'…Schief.'}),
    (R2, 'tante', 2.8, [('Mama.', .24), ('Dein', 1.20), ('KOPF', 1.52), ('ist', 1.84), ('schief.', 2.12)], {'KOPF'}),
    (O2, 'oma', 2.64, [('…Ach.', .08), ('Dann', .80), ('war', 1.04), ('er', 1.20), ('ja', 1.36), ('vorhin', 1.60),
                       ('gerade.', 1.92)], {'gerade.'}),
    (K3, 'kevin', 1.6, [('…Frohe', .24), ('Weihnachten.', .72)], set()),
    (O3, 'oma', 2.3, [('Kevin.', 0.0), ('DU', .96), ('stehst', 1.12), ('schief.', 1.60)], {'DU'}),
]

fam.setup('schief', VOICES, SUB_LINES)
mouth, talking = fam.mouth, fam.talking

ks.HOOK_SMALL = 'JEDES JAHR DASSELBE'
ks.HOOK_L1 = [('Baum aufstellen', None)]
ks.HOOK_L2 = [('mit ', None), ('Oma', C('#e6c6ff'))]
ks.CARD = RIB_OUT                      # ribbon fades out before the time-lapse

# ------------------------------------------------------------------ layout (world, floor y = 0)
CEIL = -960.0
OMA_X, SEAT_Y = -370.0, -230.0
TREE_X = 150.0
DOOR_X = 170.0
TANTE_X = 390.0
KEV_CROUCH_X = -20.0
KEV_STAND_X = 20.0
CLOCK = (400.0, -800.0, 52.0)
STAR_STUCK = (20.0, CEIL + 10)
PILE_X = 405.0
WIDE = (0.0, -458.0, 0.78)


def wide_cam(dx=0.0):
    return Cam(WIDE[0] + dx, WIDE[1], WIDE[2])


# ------------------------------------------------------------------ helpers copied from termin/render.py
def seated(ctx, st, x, seat_y, s=1.0, legs_fwd=120, **kw):
    leg = st['thigh'] + st['shin'] - 6
    oy = seat_y + leg * s
    fy = -seat_y / s - leg
    kw.setdefault('feet', ((legs_fwd - 20, fy), (legs_fwd + 30, fy)))
    figure(ctx, st, x, oy, s, bob=False, **kw)


def beard(g):
    def f(ctx, cx, cy, rx, ry, lw):
        if g <= 0.02:
            return
        col = C('#4a2816')
        L = 30 + 240 * g
        ctx.new_path()
        ctx.move_to(cx - rx * 0.78, cy + ry * 0.2)
        ctx.curve_to(cx - rx * 0.9, cy + ry * 0.8 + L * 0.3, cx - rx * 0.35, cy + ry * 0.7 + L, cx, cy + ry * 0.75 + L)
        ctx.curve_to(cx + rx * 0.35, cy + ry * 0.7 + L, cx + rx * 0.9, cy + ry * 0.8 + L * 0.3, cx + rx * 0.78, cy + ry * 0.2)
        ctx.curve_to(cx + rx * 0.4, cy + ry * 0.55, cx - rx * 0.4, cy + ry * 0.55, cx - rx * 0.78, cy + ry * 0.2)
        ctx.close_path()
        fs(ctx, col, lw)
        ell(ctx, cx - 26, cy + ry * 0.42, 34, 13, 0.25)
        ell(ctx, cx + 26, cy + ry * 0.42, 34, 13, -0.25)
        fs(ctx, mix(col, (0, 0, 0, 1), 0.12), lw * 0.7)
    return f


def wall_clock(ctx, x, y, r, tm):
    ell(ctx, x, y, r * 1.12, r * 1.12)
    fs(ctx, C('#3b3f46'), 6)
    ell(ctx, x, y, r, r)
    fs(ctx, C('#fbfaf6'), 4)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        ctx.move_to(x + math.sin(a) * r * 0.78, y - math.cos(a) * r * 0.78)
        ctx.line_to(x + math.sin(a) * r * 0.92, y - math.cos(a) * r * 0.92)
    src(ctx, OUT)
    ctx.set_line_width(4)
    ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for ang, ln, wd in ((tm / 12 * 2 * math.pi, 0.5, r * 0.12), (tm * 2 * math.pi, 0.76, r * 0.08)):
        ctx.move_to(x, y)
        ctx.line_to(x + math.sin(ang) * r * ln, y - math.cos(ang) * r * ln)
        src(ctx, OUT)
        ctx.set_line_width(wd)
        ctx.stroke()


def star_shape(c, x, y, r=50, col='#ffd23f', rot=0.0):
    pts = []
    for j in range(10):
        a = -math.pi / 2 + j * math.pi / 5 + rot
        rr = r if j % 2 == 0 else r * 0.42
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    poly(c, pts)
    fs(c, C(col), 5)


def stamp(ctx, t, t0, txt, x, y, size=96, col='#ffd23f', rot=-0.1, dur=0.55):
    lt = t - t0
    if not 0 <= lt < dur:
        return
    k = back_out(clamp(lt / 0.12)) * (1 + 0.6 * math.exp(-lt * 30))
    a = 1 - clamp((lt - dur + 0.15) / 0.15)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(k, k)
    text(ctx, txt, 0, size * 0.35, size, C(col, a), outline=(0, 0, 0, a), ow=14)
    ctx.restore()


# ------------------------------------------------------------------ state over time
def tree_scale(t):
    if t < SAW_DONE:
        return 1.0
    s = 1.0
    for ct, sc in CUTS:
        if t >= ct + 0.12:
            s = sc
    return s


def cut_index(t):
    return sum(1 for ct, _ in CUTS if t >= ct + 0.12) + (1 if t >= SAW_DONE else 0)


def tree_angle(t):
    """Swinging tree during the links/rechts war (degrees, + = right)."""
    if not LR0 <= t < LR1:
        return 0.0
    ang = 0.0
    for i, (ct, d) in enumerate(CMDS):
        if t < ct + 0.08:
            break
        target = -9.0 if d == 'L' else 9.0
        lt = t - ct - 0.08
        prev = ang
        k = 1 - math.exp(-lt * 14) * math.cos(lt * 22)
        ang = prev + (target - prev) * clamp(k, -0.3, 1.3)
    return ang * (1 - ss(LR1 - 0.3, LR1, t))


def oma_tilt(t):
    return -15.0 * (1 - back_out(clamp((t - PUSH) / 0.25)))


def time_of_day(t):
    return 18.0 + 5.83 * ss(LR0, LR1 - 0.2, t)


def beard_g(t):
    return 0.0                          # no beard any more (feedback): time shown by clock + candles


def asleep(t):
    return SLEEP <= t < LR1


def kev_rot(t):
    """Kevin's tilt around his feet at the end (degrees, + = falls right)."""
    if t < BONK + 0.3:
        return 0.0
    wob = 4 + 3 * ss(O3, FALL, t)
    r = wob + 2.5 * math.sin((t - BONK) * 3.2)
    if t >= FALL:
        u = clamp((t - FALL) / (LAND - FALL))
        r = lerp(r, 86, u * u * u)
        if t >= LAND:
            lt = t - LAND
            r = 86 - 5 * math.exp(-lt * 9) * abs(math.sin(lt * 18))
    return r


def orn_local(j, h, hw):
    bx = ((j * 61) % 100 - 50) / 100 * hw * (1 - ((j * 37) % 70) / 100)
    by = -h * (0.15 + ((j * 37) % 70) / 100)
    return bx, by


ORN_COLS = ['#d62f2f', '#ffd23f', '#4cc9f0']
KEV_HEAD_CROUCH = (-20.0, -500.0)       # where the bauble hits (tuned from stills)


def orn_flights():
    """(t0, j, start(x,y), dir) for each bauble flying off a swing."""
    out = []
    for k in range(N_ORN):
        ct, d = CMDS[k]
        t0 = ct + 0.12
        j = N_ORN - 1 - k
        s = tree_scale(t0)
        bx, by = orn_local(j, 820 * s, 240 * s)
        ang = math.radians(-9.0 if d == 'L' else 9.0)
        base = -46 * max(0.45, s)
        x = TREE_X + bx * math.cos(ang) - by * math.sin(ang)
        y = base + bx * math.sin(ang) + by * math.cos(ang)
        out.append((t0, j, (x, y), -1 if d == 'L' else 1, k))
    return out


ORN_FLIGHTS = orn_flights()


def orn_count(t):
    if t < LR0:
        return N_ORN
    return N_ORN - sum(1 for f in ORN_FLIGHTS if t >= f[0])


def orn_pos(f, t):
    """Bauble position after release; None before. Parabola, then lies on the floor."""
    t0, j, (x0, y0), d, k = f
    lt = t - t0
    if lt < 0:
        return None
    if k == HIT_I:                                      # aimed at Kevin's head, bounces off
        hx, hy = KEV_HEAD_CROUCH
        T1 = 0.28
        if lt < T1:
            u = lt / T1
            return lerp(x0, hx + 15, u), lerp(y0, hy - 40, u) - 160 * math.sin(math.pi * u)
        lt -= T1
        x0, y0 = hx + 15, hy - 40
        vx, vy = 260.0, -520.0
    else:
        vx, vy = d * (380 + 50 * k), -460.0
    g = 2400.0
    floor = -14.0
    tl = (vy + math.sqrt(vy * vy + 2 * g * (floor - y0))) / g
    if lt < tl:
        return x0 + vx * lt, y0 + vy * lt + 0.5 * g * lt * lt
    lt2 = lt - tl                                       # small bounce, then rest
    xb = x0 + vx * tl
    bx = xb + vx * 0.25 * min(lt2, 0.3)
    hb = 60 * max(0.0, math.sin(min(lt2 / 0.3, 1) * math.pi))
    return bx, floor - hb


def hit_time():
    return ORN_FLIGHTS[HIT_I][0] + 0.28


# ------------------------------------------------------------------ props
def advent_wreath(c, t, x, y):
    """Wall shelf with an advent wreath; 4 candles burn down during the time-lapse."""
    rrect(c, x - 120, y, 240, 18, 4)
    fs(c, C('#8a5a34'), 5)
    for sx in (-90, 90):
        poly(c, [(x + sx - 8, y + 18), (x + sx + 8, y + 18), (x + sx, y + 50)])
        fs(c, C('#5a3420'), 3)
    burn = ss(LR0, LR1 - 0.3, t)
    for k in range(4):
        cx = x - 72 + k * 48
        hgt = lerp(120, 14, burn) * (1 - 0.06 * k)
        rrect(c, cx - 13, y - hgt, 26, hgt, 4)
        fs(c, C(['#c9302c', '#e9d9b0', '#c9302c', '#e9d9b0'][k]), 4)
        fl = 1 + 0.15 * math.sin(t * 23 + k * 2)
        ell(c, cx, y - hgt - 16 * fl, 8, 15 * fl)
        fs(c, C('#ffb703'), 3)
        ell(c, cx, y - hgt - 11, 3.5, 6)
        src(c, C('#fff3b0'))
        c.fill()
    # wreath
    for k in range(14):
        a = k / 14 * 2 * math.pi
        ell(c, x + math.cos(a) * 100, y - 4 + math.sin(a) * 12, 26, 14, a)
        fs(c, C('#1f6f3d' if k % 2 else '#2a7a46'), 3)
    for k in range(4):
        ell(c, x - 75 + k * 50, y + 6, 8, 8)
        fs(c, C('#d62f2f'), 3)


def moon(c, t):
    """Moon crossing the window during the time-lapse."""
    x0, y0, w, h = -470, -880, 210, 280
    u = ss(LR0 - 0.5, LR1, t)
    if t >= LR1:
        u = 1.0
    mx = lerp(x0 - 10, x0 + w + 10, u)
    my = y0 + 90 - 60 * math.sin(math.pi * u)
    c.save()
    rrect(c, x0, y0, w, h, 4)
    c.clip()
    ell(c, mx, my, 40, 40)
    fs(c, C('#fff6c8'), 4)
    ell(c, mx - 12, my - 8, 8, 8)
    src(c, C('#e8dca0'))
    c.fill()
    c.restore()
    rrect(c, x0 + w / 2 - 8, y0, 16, h, 0)              # window bars over the moon
    fs(c, C('#f4efe6'), 4)
    rrect(c, x0, y0 + h * 0.42 - 8, w, 16, 0)
    fs(c, C('#f4efe6'), 4)


def room_back(c, t):
    c.rectangle(-2200, -2600, 4400, 2600)
    src(c, C('#d9a06a'))
    c.fill()
    src(c, mix(C('#d9a06a'), (1, 1, 1, 1), 0.13))
    for xx in range(-2200, 2200, 110):
        c.rectangle(xx, -2600, 46, 2600)
    c.fill()
    c.rectangle(-2200, -340, 4400, 340)
    src(c, C('#8a5a34'))
    c.fill()
    c.rectangle(-2200, -352, 4400, 20)
    src(c, C('#5a3420'))
    c.fill()
    c.rectangle(-2200, 0, 4400, 1800)
    src(c, C('#6b4126'))
    c.fill()
    src(c, mix(C('#6b4126'), (0, 0, 0, 1), 0.15))
    c.set_line_width(3)
    for yy in (60, 170, 330, 560):
        c.move_to(-2200, yy)
        c.line_to(2200, yy)
    c.stroke()
    ks.window(c, -470, -880, 210, 280, t)                     # window behind Oma
    moon(c, t)
    advent_wreath(c, t, -130, -700)
    # door (open) on the right
    rrect(c, DOOR_X - 150, -820, 300, 820, 6)
    fs(c, C('#f0e6d6'), 6)
    rrect(c, DOOR_X - 130, -800, 260, 800, 4)
    fs(c, C('#3a2a22'), 4)
    wall_clock(c, *CLOCK, time_of_day(t))


def ceiling(c, t, crack=0.0):
    c.rectangle(-2200, -2600, 4400, 2600 + CEIL)
    src(c, C('#f3efe8'))
    c.fill()
    c.rectangle(-2200, CEIL - 26, 4400, 26)
    fs(c, C('#d8cfc2'), 4)
    if crack > 0:
        x0 = STAR_STUCK[0]
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for a, ln in ((-0.5, 90), (0.2, 120), (0.9, 70), (2.6, 100), (3.3, 80)):
            c.move_to(x0, CEIL)
            c.line_to(x0 + math.cos(a) * ln * crack, CEIL - 20 - abs(math.sin(a)) * 40 * crack)
        src(c, C('#7a6a5a'))
        c.set_line_width(5)
        c.stroke()


def armchair(c, x):
    rrect(c, x - 140, -560, 260, 400, 50)           # back
    fs(c, C('#7d3c3c'), 6)
    rrect(c, x - 150, -250, 300, 110, 30)            # seat
    fs(c, C('#8f4646'), 6)
    for lx in (x - 125, x + 105):
        rrect(c, lx, -150, 22, 150, 6)
        fs(c, C('#4a2a1a'), 4)


def armchair_arm(c, x):
    rrect(c, x + 80, -330, 80, 200, 30)
    fs(c, C('#7d3c3c'), 6)


def fir(c, h, half_w, bend=0.0, ornaments=True, needles=1.0):
    """Fir tree drawn upward from (0, 0): trunk + 4 jagged tiers. bend: tip bent sideways (ceiling)."""
    rrect(c, -0.07 * half_w - 6, -h * 0.12, 0.14 * half_w + 12, h * 0.12, 4)
    fs(c, C('#6b3d1f'), 5)
    rnd = random.Random(int(h) + 7)
    tiers = 4
    for k in range(tiers):
        y0 = -h * (0.08 + 0.22 * k)
        w = half_w * (1 - 0.22 * k)
        top = -h * (0.42 + 0.2 * k) if k < tiers - 1 else -h
        tx = bend * (k / (tiers - 1)) ** 2 * h * 0.35
        pts = [(-w, y0)]
        n = 6
        for j in range(1, n + 1):
            x = -w + 2 * w * j / n
            pts.append((x - w / n, y0 + h * 0.025 + rnd.uniform(-2, 4)))
            pts.append((x, y0))
        pts.append((tx, top))
        poly(c, pts)
        fs(c, C('#1f6f3d'), 6)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for j in range(6):
            xx = rnd.uniform(-w * 0.6, w * 0.6)
            yy = y0 - rnd.uniform(0.02, 0.15) * h
            c.move_to(xx, yy)
            c.line_to(xx + rnd.uniform(-12, 12), yy + 12)
        src(c, C('#2f8a52'))
        c.set_line_width(4)
        c.stroke()
    n_orn = N_ORN if ornaments is True else int(ornaments or 0)
    for j in range(n_orn):
        bx, by = orn_local(j, h, half_w)
        ell(c, bx, by, max(5, h * 0.022), max(5, h * 0.022))
        fs(c, C(ORN_COLS[j % 3]), 3)


def stand(c, s=1.0):
    c.save()
    c.scale(s, s)
    poly(c, [(-80, 0), (80, 0), (55, -46), (-55, -46)])
    fs(c, C('#b5332b'), 5)
    for sx in (-1, 1):
        rrect(c, sx * 60 - 8, -60, 16, 24, 4)
        fs(c, C('#3b3f46'), 3)
    c.restore()


def netted_tree(c):
    poly(c, [(-60, 0), (60, 0), (85, -300), (70, -600), (20, -820), (-20, -820), (-70, -600), (-85, -300)])
    fs(c, C('#2a7a46'), 6)
    c.save()
    poly(c, [(-60, 0), (60, 0), (85, -300), (70, -600), (20, -820), (-20, -820), (-70, -600), (-85, -300)])
    c.clip()
    for k in range(-12, 12):
        c.move_to(-120, k * 70)
        c.line_to(120, k * 70 - 240)
        c.move_to(-120, k * 70 - 240)
        c.line_to(120, k * 70)
    src(c, (1, 1, 1, 0.75))
    c.set_line_width(4)
    c.stroke()
    c.restore()
    rrect(c, -10, 0, 20, 40, 4)
    fs(c, C('#6b3d1f'), 4)


def saw_prop():
    def f(c):
        rrect(c, -30, -30, 60, 60, 14)                 # handle
        fs(c, C('#c9302c'), 4)
        poly(c, [(20, -24), (230, -14), (230, 14), (20, 24)])
        fs(c, C('#d4d8de'), 4)
        c.move_to(30, 24)
        for k in range(10):
            c.line_to(40 + k * 20, 34)
            c.line_to(50 + k * 20, 20)
        src(c, OUT)
        c.set_line_width(3)
        c.stroke()
    return upright(f)


def scissors_prop(op):
    def f(c):
        for sgn in (-1, 1):
            c.save()
            c.rotate(sgn * (0.05 + 0.35 * op))
            poly(c, [(10, -6), (120, -2), (120, 2), (10, 6)])
            fs(c, C('#d4d8de'), 3)
            ell(c, -14, sgn * 14, 18, 12)
            fs(c, C('#e5484d'), 4)
            c.restore()
    return upright(f)


def pile(c, n):
    """Pile of sawn-off tree pieces next to Tante; grows with each cut."""
    rnd = random.Random(11)
    pieces = []
    for k in range(n * 5):
        row = k // 6
        pieces.append((rnd.uniform(-105, 105) * (1 - row * 0.12), -20 - row * 48 + rnd.uniform(-8, 8),
                       rnd.uniform(-0.6, 0.6), k % 3))
    for x, y, r, kind in pieces:
        c.save()
        c.translate(PILE_X + x, y)
        c.rotate(r)
        if kind == 0:
            rrect(c, -70, -18, 140, 36, 14)
            fs(c, C('#8a5a34'), 4)
            ell(c, 70, 0, 14, 18)
            fs(c, C('#e8c98a'), 3)
        else:
            poly(c, [(-80, 20), (80, 20), (0, -50)])
            fs(c, C('#1f6f3d' if kind == 1 else '#2a7a46'), 4)
        c.restore()


def spirit_level(c, t, a):
    c.save()
    rrect(c, -150, -36, 300, 72, 12)
    fs(c, C('#ffd23f', a), 5, out=(0, 0, 0, a))
    rrect(c, -50, -20, 100, 40, 18)
    fs(c, C('#b9f0c8', a), 4, out=(0, 0, 0, a))
    ell(c, 0, 0, 16, 14)
    fs(c, (1, 1, 1, a), 3, out=(0, 0, 0, a))
    for sx in (-1, 1):
        c.move_to(sx * 22, -20)
        c.line_to(sx * 22, 20)
    src(c, (0, 0, 0, a))
    c.set_line_width(3)
    c.stroke()
    c.restore()


# ------------------------------------------------------------------ characters
def kev(c, t, x, crouch=False, sit_floor=False, **kw):
    g = beard_g(t) if t >= LR0 else 0.0
    sw = kw.pop('sweat_amt', 0.0)
    dizzy = kw.pop('dizzy', 0.0)
    drops = ks.sweat_drops(sw, t)
    bf = beard(g)

    def extra(cc, cx, cy, rx, ry, lw):
        bf(cc, cx, cy, rx, ry, lw)
        drops(cc, cx, cy, rx, ry, lw)
        if dizzy > 0:
            for k in range(3):
                a = t * 5 + k * 2.1
                star_shape(cc, cx + math.cos(a) * rx * 1.1, cy - ry * 1.05 + math.sin(a) * 18, 16, '#ffd23f')
    kw.setdefault('blink', blink(t, 0.3))
    kw.setdefault('mouth', mouth('kevin', t))
    kw['head_extra'] = extra
    rot = kw.pop('rot', 0.0)
    after = kw.pop('after', None)
    c.save()
    if rot:
        c.translate(x, 0)
        c.rotate(math.radians(rot))
        c.translate(-x, 0)
    if crouch:
        seated(c, KEVIN, x, -170, legs_fwd=70, **kw)
    elif sit_floor:
        seated(c, KEVIN, x, -40, legs_fwd=170, **kw)
    else:
        figure(c, KEVIN, x, 0, 1.0, **kw)
    if after:
        after(c)
    c.restore()


def oma_draw(c, t, **kw):
    a = dict(face=1, expr='bored', mouth=mouth('oma', t), blink=blink(t, 1.7), look=(0.7, 0.0),
             arm_f=(20, 70), arm_b=(15, 70), head_tilt=oma_tilt(t))
    a.update(kw)
    seated(c, OMA, OMA_X, SEAT_Y, legs_fwd=110, **a)


def tante_draw(c, t, x=TANTE_X, **kw):
    a = dict(face=-1, expr='smug', mouth=mouth('tante', t), blink=blink(t, 2.4), look=(0.7, 0.0),
             arm_f=(30, 60), arm_b=(20, 60))
    a.update(kw)
    figure(c, TANTE, x, a.pop('y', 0), 1.0, **a)


def tante_x(t):
    if t < WALK0:
        return TANTE_X
    return lerp(TANTE_X, -175.0, ss(WALK0, WALK1, t))


# ------------------------------------------------------------------ the scene
def scene(F, cam, t):
    boom_k = clamp((t - BOOM) / 0.28)
    shake = 0.0
    if BOOM <= t < BOOM + 0.5:
        shake = 18 * (1 - (t - BOOM) / 0.5) * math.sin(t * 90)
    F.draw(cam, lambda c: (c.translate(shake, 0), room_back(c, t)))
    F.blur(0.8)
    lr = LR0 <= t < LR1
    cmd = None
    for ct, d in CMDS:
        if lr and ct <= t < ct + 0.6:
            cmd = d

    def draw(c):
        c.translate(shake, 0)
        armchair(c, OMA_X)
        tx = tante_x(t)
        if BOOM <= t < SAW_DONE:                            # pinned behind the giant tree
            tante_draw(c, t, x=tx, expr='shock', arm_f=(160, 10), arm_b=(160, 10))
        # ---------------- tree states
        if t < SH_SNIP:                                     # hook: wedged in the door frame
            c.save()
            c.translate(DOOR_X - 70, 0)
            c.rotate(-0.17 + 0.03 * math.sin(t * 20) * (t < 0.4))
            netted_tree(c)
            c.restore()
        elif t < BOOM:                                      # in the stand, still netted
            c.save()
            c.translate(TREE_X, 0)
            stand(c)
            c.translate(0, -40)
            netted_tree(c)
            c.restore()
        elif t < SAW_DONE:                                  # exploded giant
            k = back_out(boom_k)
            sawk = ss(SH_SAW + 0.2, SAW_DONE, t)
            c.save()
            c.translate(TREE_X + 20, 0)
            h = lerp(lerp(820, 1250, k), 860, sawk)
            hw = lerp(lerp(90, 600, k), 260, sawk)
            fir(c, h, hw, bend=lerp(0.9, 0.0, sawk) * k, ornaments=False)
            c.restore()
        else:                                               # normal -> shrinking, swinging
            s = tree_scale(t)
            c.save()
            c.translate(TREE_X, 0)
            stand(c, max(0.45, s))
            c.translate(0, -46 * max(0.45, s))
            c.rotate(math.radians(tree_angle(t)))
            squash = 1 - 0.65 * ss(LAND - 0.05, LAND + 0.05, t)     # Kevin lands on it
            c.scale(1 + 0.4 * (1 - squash), squash)
            fir(c, 820 * s, 240 * s, ornaments=orn_count(t))
            c.restore()
            for f in ORN_FLIGHTS:                           # baubles flying off / on the floor
                p = orn_pos(f, t)
                if p is None:
                    continue
                r = 820 * tree_scale(f[0]) * 0.022
                ell(c, p[0], p[1], r, r)
                fs(c, C(ORN_COLS[f[1] % 3]), 3)
            if t >= SH_LEVEL and t < SH_PILE:               # spirit level on the tiny tree
                c.save()
                c.translate(TREE_X, -46 * 0.45 - 820 * 0.18 - 50)
                c.scale(0.8, 0.8)
                spirit_level(c, t, clamp((t - SH_LEVEL - 0.15) / 0.15))
                c.restore()
        # ---------------- Oma
        okw = {}
        if talking('oma', t):
            okw.update(expr='talk' if t < LR0 or t > LR1 else 'shout', arm_f=(95, 10), hand_f='point')
        if lr and cmd == 'L':
            okw.update(expr='shout', arm_f=(105, 5), hand_f='point', lean=8)
        if t >= PUSH:
            okw.update(expr='surprised' if t < PUSH + 0.5 else 'bored', look=(0.8, 0.1))
        if t >= O2 and talking('oma', t):
            okw.update(expr='talk', arm_f=(40, 80), hand_f=None)
        if asleep(t):                                       # asleep – still commanding
            okw.update(blink=1.0, head_tilt=-24, look=(0.0, 0.3))
            if not (cmd == 'L'):
                okw.update(expr='calm', arm_f=(20, 70), hand_f=None, lean=-4)
        if LR1 <= t < LR1 + 0.45:                           # wakes with a jolt
            okw.update(expr='surprised', blink=0.0, lean=-6)
        if t >= BONK:
            okw.update(expr='bored', look=(0.8, -0.1))
        if t >= O3 and talking('oma', t):
            okw.update(expr='talk', arm_f=(95, 10), hand_f='point', head_tilt=-12)
        elif t >= O3:
            okw.update(head_tilt=-12)
        oma_draw(c, t, **okw)
        if asleep(t):                                       # Zzz bubble
            for k in range(3):
                ph = ((t - SLEEP) * 0.9 + k / 3) % 1
                text(c, 'Z', OMA_X + 40 + 70 * ph + k * 4, -760 - 160 * ph, 40 + 26 * ph,
                     (1, 1, 1, 1 - ph), outline=(0, 0, 0, 1 - ph), ow=6)
        armchair_arm(c, OMA_X)
        # ---------------- Tante
        walking = WALK0 <= t < WALK1
        tkw = {}
        if talking('tante', t):
            tkw.update(expr='shout', arm_f=(100, 10), hand_f='point')
        if lr and cmd == 'R':
            tkw.update(expr='shout', arm_f=(110, 5), hand_f='point', lean=8)
        elif asleep(t):
            tkw.update(expr='bored', look=(0.9, 0.0), arm_f=(80, 20), hand_f='point')
        if walking:
            tkw.update(walk=(t - WALK0) * 11, expr='bored', arm_f=(20, 30), arm_b=(20, 30))
        if t >= WALK1:
            push = ss(PUSH - 0.25, PUSH, t) * (1 - ss(PUSH + 0.35, PUSH + 0.6, t))
            tkw.update(expr='bored', look=(0.8, -0.1), arm_f=(lerp(30, 100, push), lerp(60, 5, push)),
                       hand_f='point' if push > 0.2 else None)
            if t >= O2:
                tkw.update(expr='smirk', look=(-0.6, 0))
        if BOOM <= t < SAW_DONE:                            # pinned by the tree
            tkw.update(expr='shock', arm_f=(160, 10), arm_b=(160, 10))
        if t >= SAW_DONE:
            pile(c, cut_index(t))
        if t >= SH_SNIP and not (BOOM <= t < SAW_DONE):
            tante_draw(c, t, x=tx, **tkw)
        # ---------------- Kevin
        if t < SH_SNIP:                                     # in the door, pushing the tree
            kk = dict(face=-1, expr='panic' if t < K1 else 'talk', look=(0.9, 0.0), arm_f=(80, 30), arm_b=(70, 30),
                      lean=10, sweat_amt=0.7)
            if talking('kevin', t):
                kk.update(expr='shout', look=(0.9, -0.1))
            kev(c, t, DOOR_X + 60, **kk)
        elif t < BOOM:                                      # scissors at the net
            op = 1 - abs(math.sin((t - SH_SNIP) * 9))
            kev(c, t, TREE_X - 190, face=1, expr='nervous', look=(0.8, -0.2), arm_f=(80, 10),
                hold_f=scissors_prop(op))
        elif t < SH_SAW:                                    # blown onto the floor
            kev(c, t, -110, sit_floor=True, face=1, expr='shock', look=(0.3, -0.5),
                arm_f=(150, 30), arm_b=(140, 30), dizzy=1.0 if t < BOOM + 1.6 else 0.0)
        elif t < SAW_DONE:                                  # sawing
            ph = math.sin((t - SH_SAW) * 22)
            kev(c, t, TREE_X - 230, face=1, expr='nervous', look=(0.8, 0.2), arm_f=(75 + 12 * ph, 20),
                hold_f=saw_prop(), sweat_amt=0.8)
        elif t < LR1:                                       # crouched at the stand / sawing
            sawing = any(ct - 0.35 <= t < ct + 0.12 for ct, _ in CUTS)
            if sawing:
                ph = math.sin(t * 26)
                kev(c, t, KEV_CROUCH_X, crouch=True, face=1, expr='panic', look=(0.8, 0.3),
                    arm_f=(70 + 14 * ph, 15), hold_f=saw_prop(), sweat_amt=1.0)
            elif hit_time() <= t < hit_time() + 0.5:     # PLING – bauble on the head
                kev(c, t, KEV_CROUCH_X, crouch=True, face=1, expr='shock', look=(0.0, -0.8),
                    arm_f=(150, 40), arm_b=(140, 40), head_tilt=8, blink=0.0, sweat_amt=1.0)
            else:
                lk = -0.9 if cmd == 'L' else (0.9 if cmd == 'R' else 0.5)
                tired = t > 13.5 and cmd is None
                kev(c, t, KEV_CROUCH_X, crouch=True, face=1, expr='bored' if tired else 'nervous',
                    look=(lk, -0.2), arm_f=(60, 30), arm_b=(55, 30), sweat_amt=1.0)
        else:                                               # standing, bearded, exhausted
            ex = 'calm'
            lk = (0.6, 0.2)
            if talking('kevin', t):
                ex = 'nervous'
            if O_S3 <= t < SH_WALK:
                ex = 'shock'
            if t >= PUSH:
                ex = 'nervous'
                lk = (-0.8, 0.0)
            if SH_KEV <= t:
                ex = 'nervous'
                lk = (0.03 * math.sin(t * 70), 0.0)        # twitching eyes
            if t >= BONK:
                ex = 'shock'
                lk = (0.0, -0.6)
            if t >= BONK + 0.6:
                ex = 'bored'
                lk = (0.1 * math.sin(t * 4), -0.2)
            arms = (15, 40)
            if t >= FALL:
                ex, lk, arms = 'shock', (0.6, 0.3), (lerp(15, 160, ss(FALL, FALL + 0.3, t)), 30)
            if t >= LAND:
                ex = 'shock'

            def star_on(cc):
                if t >= BONK:
                    star_shape(cc, KEV_STAND_X + 8, -745 + (6 * math.sin(t * 3) if t < FALL else 0), 46, rot=0.25)
            kev(c, t, KEV_STAND_X, face=1, expr=ex, look=lk, arm_f=arms, arm_b=arms,
                dizzy=1.0 if t >= BONK + 0.05 else 0.0, sweat_amt=0.4, rot=kev_rot(t), after=star_on)
        if BOOM <= t < SAW_DONE:                            # Tante's face poking out of the branches
            tx2 = tx

            def face_hole(cc):
                ell(cc, tx2 - 10, -640, 135, 150)
                cc.clip()
                tante_draw(cc, t, x=tx2, **tkw)
            c.save()
            face_hole(c)
            c.restore()
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            for k in range(5):
                yy = -760 + k * 55
                c.move_to(tx - 150, yy)
                c.line_to(tx + 130, yy + 25)
            src(c, C('#1f6f3d'))
            c.set_line_width(14)
            c.stroke()
        # ---------------- ceiling + star
        ceiling(c, t, crack=back_out(boom_k) if t >= BOOM else 0.0)
        if BOOM <= t < STAR_FALL:
            fly = eo(clamp((t - BOOM) / 0.3))
            sx = lerp(TREE_X + 20, STAR_STUCK[0], fly)
            sy = lerp(-900, STAR_STUCK[1], fly)
            star_shape(c, sx, sy, 46, rot=0.6 * fly + (0.04 * math.sin(t * 8) if t > BOOM + 0.3 else 0))
        elif STAR_FALL <= t < BONK:
            u = (t - STAR_FALL) / (BONK - STAR_FALL)
            star_shape(c, STAR_STUCK[0], lerp(STAR_STUCK[1], -730, u * u), 46, rot=0.6 + u * 3)
        # needles burst
        if BOOM <= t < BOOM + 0.9:
            lt = t - BOOM
            rnd = random.Random(5)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            for k in range(60):
                a = rnd.uniform(0, 2 * math.pi)
                v = rnd.uniform(400, 1100)
                x = TREE_X + math.cos(a) * v * lt
                y = -450 + math.sin(a) * v * lt + 900 * lt * lt
                c.move_to(x, y)
                c.line_to(x + 14 * math.cos(a), y + 14 * math.sin(a))
            src(c, C('#2f8a52'))
            c.set_line_width(5)
            c.stroke()
    F.hero(cam, draw, ga=0.0)
    if BOOM <= t < BOOM + 0.3:
        radial_lines(F.ctx, W / 2, 900, 1 - (t - BOOM) / 0.3, t, col=(1, 1, 1))


def shot_wide(F, t):
    scene(F, wide_cam(), t)


def shot_oma(F, t):
    scene(F, Cam(-210, -430, 1.02), t)


def shot_tante(F, t):
    scene(F, Cam(330, -500, 1.05), t)


def shot_level(F, t):
    scene(F, Cam(TREE_X, -230, 1.9), t)


def shot_pile(F, t):
    dx = lerp(0, 90, eo(clamp((t - SH_PILE) / 0.8)))
    scene(F, wide_cam(dx), t)


def shot_end(F, t):
    scene(F, Cam(120, -400, 0.62), t)


def shot_kev(F, t):
    scene(F, Cam(KEV_STAND_X - 110, -520, 1.12), t)


SHOTS = [(0.0, shot_wide), (SH_OMA1, shot_oma), (SH_TANTE, shot_wide), (SH_SAW, shot_wide),
         (SH_OMA2, shot_oma), (SH_WALK, shot_wide), (SH_PILE, shot_pile),
         (SH_KEV, shot_kev), (SH_END, shot_end)]


# ------------------------------------------------------------------ overlays
def end_card(ctx, t):
    """Debate card: Wer hatte recht? LINKS oder RECHTS – one-word comments."""
    lt = t - CARD
    if lt < 0:
        return
    k = back_out(clamp(lt / 0.3))
    ctx.save()
    ctx.translate(W / 2, 460)
    ctx.scale(k, k)
    rrect(ctx, -420, -180, 840, 350, 36)
    src(ctx, (0, 0, 0, 0.74))
    ctx.fill()
    text(ctx, 'Wer hatte recht?', 0, -95, 64, (1, 1, 1, 1), outline=OUT, ow=12)
    k2 = back_out(clamp((lt - 0.25) / 0.25))
    for sx, word, col in ((-1, 'LINKS', '#e6c6ff'), (1, 'RECHTS', '#7dff9a')):
        wig = 0.05 * math.sin(t * 7 + (0 if sx < 0 else 1.6))
        ctx.save()
        ctx.translate(-215 if sx < 0 else 228, 22)
        ctx.rotate(wig)
        ctx.scale(k2, k2)
        text(ctx, word, 0, 22, 64, C(col), outline=OUT, ow=12)
        ctx.restore()
        bob = 8 * math.sin(t * 8)                     # arrow pointing outwards
        ctx.save()
        ctx.translate(sx * 385 + sx * bob * 0.4, 14)
        ctx.scale(sx * k2 * 0.8, k2 * 0.8)
        poly(ctx, [(-22, -14), (0, -14), (0, -30), (26, 0), (0, 30), (0, 14), (-22, 14)])
        fs(ctx, C(col), 4)
        ctx.restore()
    text(ctx, 'oder', -8, 32, 34, (1, 1, 1, k2), outline=(0, 0, 0, k2), ow=8)
    a3 = clamp((lt - 0.6) / 0.2)
    text(ctx, 'Schreib\'s in die Kommentare!', 0, 128, 46, C('#ffd23f', a3), outline=(0, 0, 0, a3), ow=10)
    ctx.restore()


HOUR_T = [(hr, next(tt for tt in np.arange(LR0, LR1, 0.01) if time_of_day(tt) >= hr)) for hr in range(19, 24)]


def clock_overlay(ctx, t):
    """Big analog clock face at the top of the safe area; hands race 18:00 -> 23:50."""
    hh = time_of_day(t)
    a = ss(LR0, LR0 + 0.3, t) * (1 - ss(LR1 - 0.3, LR1, t))
    pop = back_out(clamp((t - LR0) / 0.3))
    cx, cy, r = W / 2, 420, 118
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(pop, pop)
    ell(ctx, 0, 0, r * 1.14, r * 1.14)
    fs(ctx, C('#b5332b', a), 8, out=(0, 0, 0, a))
    ell(ctx, 0, 0, r, r)
    fs(ctx, (0.99, 0.98, 0.95, a), 5, out=(0, 0, 0, a))
    for k in range(12):
        ang = k / 12 * 2 * math.pi
        if k % 3 == 0:
            num = str(12 if k == 0 else k)
            text(ctx, num, math.sin(ang) * r * 0.72, -math.cos(ang) * r * 0.72 + 13, 36, (0, 0, 0, a))
        else:
            ctx.move_to(math.sin(ang) * r * 0.78, -math.cos(ang) * r * 0.78)
            ctx.line_to(math.sin(ang) * r * 0.9, -math.cos(ang) * r * 0.9)
            src(ctx, (0, 0, 0, a))
            ctx.set_line_width(5)
            ctx.stroke()
    # elapsed sector (how long it has been going)
    a0 = (18.0 / 12) * 2 * math.pi - math.pi / 2
    a1 = (hh / 12) * 2 * math.pi - math.pi / 2
    if a1 > a0 + 0.01:
        ctx.move_to(0, 0)
        ctx.arc(0, 0, r * 0.62, a0, a1)
        ctx.close_path()
        src(ctx, (0.84, 0.18, 0.18, 0.22 * a))
        ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for ang, ln, wd in ((hh / 12 * 2 * math.pi, 0.48, 12), (hh * 2 * math.pi, 0.8, 7)):
        ctx.move_to(0, 0)
        ctx.line_to(math.sin(ang) * r * ln, -math.cos(ang) * r * ln)
        src(ctx, (0, 0, 0, a))
        ctx.set_line_width(wd)
        ctx.stroke()
    ell(ctx, 0, 0, 10, 10)
    fs(ctx, C('#b5332b', a), 3, out=(0, 0, 0, a))
    ctx.restore()
    # "+1 STUNDE" pops whenever an hour passes
    for hr, th in HOUR_T:
        if True:
            stamp(ctx, t, th, "+1 STUNDE", cx + (60 if hr % 2 else -60), cy + 175, size=50,
                  col='#ffffff', rot=0.12 * (1 if hr % 2 else -1), dur=0.5)


def post(F, t):
    ctx = F.ctx
    ctx.save()
    ctx.identity_matrix()
    fam.vignette(ctx)
    if LR0 <= t < LR1:                                       # time-lapse tint + clock card
        ctx.set_source_rgba(0.1, 0.1, 0.3, 0.10 * ss(LR0, LR0 + 1, t))
        ctx.paint()
        clock_overlay(ctx, t)
    for ft, a in ((BOOM, 0.6), (PUSH, 0.3), (BONK, 0.4)):
        fam.flash(ctx, t, ft, a)
    ks.hook_ribbon(ctx, t)
    stamp(ctx, t, BOOM + 0.05, 'BOOM!', W / 2, 640, size=130, col='#ffd23f', rot=-0.12)
    stamp(ctx, t, SH_SAW + 0.15, 'RITSCH!', W / 2 + 120, 640, size=96, col='#ffffff', rot=0.1, dur=0.7)
    for ct, _ in CUTS:
        stamp(ctx, t, ct, 'RITSCH!', W / 2 + 140, 700, size=80, col='#ffffff', rot=0.12, dur=0.45)
    stamp(ctx, t, PUSH, '*KLICK*', W / 2 - 150, 600, size=70, col='#ffffff', rot=-0.08, dur=0.6)
    stamp(ctx, t, BONK, 'BONK!', W / 2 - 60, 560, size=110, col='#ffd23f', rot=-0.1, dur=0.6)
    stamp(ctx, t, hit_time(), 'PLING!', W / 2 - 150, 700, size=90, col='#4cc9f0', rot=-0.15, dur=0.6)
    stamp(ctx, t, LR1, '!', W / 2 - 330, 640, size=110, col='#ffffff', rot=-0.1, dur=0.5)
    stamp(ctx, t, LAND, 'RUMMS!', W / 2 + 60, 720, size=130, col='#ffd23f', rot=0.1, dur=0.9)
    if SH_LEVEL + 0.35 <= t < SH_PILE:                       # check mark: perfectly straight
        k = back_out(clamp((t - SH_LEVEL - 0.35) / 0.2))
        ctx.save()
        ctx.translate(W / 2, 560)
        ctx.scale(k, k)
        text(ctx, 'KERZENGERADE ✓', 0, 0, 72, C('#7dff9a'), outline=OUT, ow=12)
        ctx.restore()
    end_card(ctx, t)
    fam.subtitles(ctx, t)
    fam.safe_overlay(ctx)
    ctx.restore()
    fam.grain(F, t)


# ------------------------------------------------------------------ audio
def speed(x, f):
    idx = np.arange(0, len(x) - 1, f)
    if x.ndim == 1:
        return np.interp(idx, np.arange(len(x)), x)
    return np.stack([np.interp(idx, np.arange(len(x)), x[:, ch]) for ch in range(x.shape[1])], 1)


def boing():
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    f = 220 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * 0.8


def boom_snd():
    n = int(1.3 * SR)
    t = np.arange(n) / SR
    return (ZT.onepole(ZT.noise(n, 9), 900) * 3 + np.sin(2 * np.pi * 45 * t) * 0.9) * np.exp(-t * 3.2)


def saw_snd(dur, seed=1):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = ZT.noise(n, seed)
    x = x - ZT.onepole(x, 2500)
    env = 0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 4.2 * t))
    return x * env * np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.03) * 1.4


def snip_snd():
    m = int(0.12 * SR)
    t = np.arange(m) / SR
    return ZT.noise(m, 3) * np.exp(-t * 60) * 1.4


def click_snd():
    m = 900
    return ZT.noise(m, 4) * np.exp(-np.arange(m) / 70) * 1.3


def build_audio(path):
    n = int((END + 0.2) * SR)
    mixb = np.zeros((n, 2))
    put = fam.put_into(mixb, n)
    # voices (commands handled separately with speed-up)
    pans = {'kevin': 0.0, 'oma': -0.3, 'tante': 0.3}
    for vid, who, fn, start, cut in fam.EP['voices']:
        v = ZT.decode(os.path.join(fam.EP['assets'], 'voice', fn))
        r = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2)) + 1e-6
        v = v * (0.2 / r)
        if vid.startswith('c'):
            i = int(vid[1:])
            f = 1.0 if i < 4 else (1.15 if i < 8 else (1.3 if i < 12 else 1.5))
            v = speed(v[:int(0.8 * SR)], f)
        put(v, start, 1.0, pan=pans[who])
    # music: calm jingle, then accelerating jingle in the time-lapse, silence, calm at the end
    fam.calm(put, 0.0, BOOM, 0.14)
    fam.calm(put, BOOM + 0.6, SH_SAW, 0.10, seed=2)
    x = fam.jingle(10.0, seed=5)
    tl = np.arange(int((LR1 - LR0) * SR)) / SR
    rate = 1 + 1.4 * (tl / (LR1 - LR0)) ** 1.5
    pos = np.cumsum(rate)
    pos = pos[pos < len(x) - 1]
    xs = np.interp(pos, np.arange(len(x)), x)
    put(xs, LR0, 0.14)
    fam.calm(put, CARD - 0.3, END + 0.1, 0.12, seed=3)
    # sfx
    put(boing(), 0.05, 0.7)
    put(fam.thud(), 0.05, 0.6)
    for st in (SH_SNIP, SH_OMA1, SH_TANTE, SH_SAW, SH_OMA2, SH_WALK, SH_PILE, SH_KEV, SH_END):
        put(ZT.whoosh(0.3), st - 0.08, 0.25)
    put(snip_snd(), SNIP - 0.15, 0.6)
    put(snip_snd(), SNIP, 0.8)
    put(boom_snd(), BOOM, 0.9)
    put(fam.thud(), BOOM + 0.05, 0.8)
    put(saw_snd(SAW_DONE - SH_SAW - 0.1), SH_SAW + 0.1, 0.45)
    put(ZT.pop(380), SAW_DONE, 0.6)
    for ct, _ in CUTS:
        put(saw_snd(0.42, seed=int(ct * 10)), ct - 0.35, 0.45)
        put(fam.thud(), ct + 0.12, 0.5)
    for k, (ct, d) in enumerate(CMDS):
        put(ZT.whoosh(0.18), ct + 0.08, 0.18, pan=(-0.4 if d == 'L' else 0.4))
    put(ZT.scratch(), LR1 - 0.05, 0.45)
    for k in range(int((LR1 - LR0) * 2)):
        put(fam.tick(), LR0 + k * 0.5, 0.15)
    for k, st in enumerate(np.arange(WALK0 + 0.05, WALK1, 0.29)):     # Tante's footsteps
        put(fam.tock(), st, 0.45, pan=(-0.2 if k % 2 else 0.2))
        put(fam.thud(), st, 0.25)
    put(click_snd(), PUSH, 0.9)
    put(boing(), PUSH + 0.02, 0.35)
    put(ZT.ding(1568), SH_LEVEL + 0.35, 0.5)
    put(fam.tick(), SH_KEV + 0.3, 0.4)
    put(fam.tick(), SH_KEV + 0.55, 0.4)
    put(ZT.whoosh(0.35), STAR_FALL, 0.4)
    put(fam.tock(), BONK, 1.0)
    put(boing(), BONK + 0.02, 0.6)
    put(fam.bell(), BONK + 0.3, 0.35)
    # baubles: clink on take-off and landing, PLING on Kevin
    for f in ORN_FLIGHTS:
        if f[4] == HIT_I:
            put(ZT.ding(2093), hit_time(), 0.7)
            put(ZT.ding(2637), hit_time() + 0.03, 0.4)
            put(boing(), hit_time() + 0.02, 0.3)
        else:
            for tt in np.arange(f[0] + 0.1, f[0] + 1.2, 0.02):
                p = orn_pos(f, tt)
                if p and p[1] >= -15:
                    put(ZT.ding(1760 + 200 * f[1]), tt, 0.22)
                    break
    put(ZT.pop(600), LR1, 0.5)                                  # Oma wakes
    put(ZT.whoosh(0.6), FALL + 0.1, 0.5)                        # Kevin topples
    put(boom_snd(), LAND, 0.7)
    put(fam.thud(), LAND, 1.0)
    put(fam.thud(), LAND + 0.12, 0.5)
    return fam.write_wav(mixb, path)


if __name__ == '__main__':
    fam.run(SHOTS, post, build_audio, END)
