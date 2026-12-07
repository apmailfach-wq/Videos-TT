"""WOHNUNGSSUCHE – TikTok cartoon sketch (~43 s, 9:16).

Kevin finds an ad: "1-Zimmer, 450 € warm!" – a queue of hundreds in front of the house.
Viewing of an 18 m² flat (shower next to the stove, someone standing in the shower).
Makler wants Schufa, Gehaltsnachweise, Mietschuldenfreiheitsbescheinigung, Motivationsschreiben
and a video. Interview: Haustiere? Kinder? Freunde? – Nein. – "Perfekt."
Herr von Bergen ("der Neffe vom Vermieter") gets the key at once.
Kevin: "Und wie sieht's bei mir aus?" – "Wir melden uns." Time-lapse on the bench until
he is a skeleton. The phone pings: the same ad again (loop).

Built on the Facharzt-Termin template (src/termin/render.py is imported as a library:
safe-zone camera, beard/skull/tree/seated helpers, synths).

python3 render.py                 # -> ../../wohnungssuche.mp4
SAFE=1 python3 render.py preview 1 4.5   # stills -> build/wohnung/stills/ (red = TikTok UI zones)
"""
import importlib.util
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'zeit'))

import cairo  # noqa: E402
from cartoon import (upright, C, OUT, KEVIN, TAU, person_style, figure, mix, src, fs, ell, rrect, poly,  # noqa: E402
                     text, shadow)
from render import (Frame, clamp, lerp, ss, eo, back_out, kf, blink, np_view, boil,  # noqa: E402
                    GRAIN, W, H, FPS, radial_lines, speed_lines)
import timeline as ZT  # noqa: E402

_spec = importlib.util.spec_from_file_location('termin_lib', os.path.join(HERE, '..', 'termin', 'render.py'))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

# safe-zone camera (target lands in the centre of the TikTok safe area) – same as the template
Cam = T.Cam
SAFE_X0, SAFE_X1, SAFE_Y0, SAFE_Y1 = T.SAFE_X0, T.SAFE_X1, T.SAFE_Y0, T.SAFE_Y1

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ASSETS = os.path.join(ROOT, 'assets', 'wohnung')
BUILD = os.path.join(ROOT, 'build', 'wohnung')
OUT_MP4 = os.path.join(ROOT, 'wohnungssuche.mp4')
SR = ZT.SR

# ------------------------------------------------------------------ timeline
K1 = 0.20            # "Eine Wohnung! Vierhundertfünfzig Euro warm!"  (warm -> 3.56)
CARD0 = 0.25         # ad card pops (hook)
REVEAL = 2.45        # wide: queue of hundreds (cut during 'Euro warm!')
SEE = REVEAL + 1.15  # Kevin reaches the end of the queue and looks up
FLAT = 5.70          # viewing, wide
M1 = 5.90            # Makler list (Schufa 6.14 … Mietschulden… 8.78-10.94, Motivationsschreiben 12.22, Video 14.86)
MED = 8.70           # two-shot while the stack grows
DANCE = 14.75        # "…und ein Video" – Kevin dances for the camera
TWO = 17.25          # interview
M2A, K2A, M2B, K2B, M2C, K2C, M2D = 17.45, 18.85, 19.55, 20.45, 21.35, 22.35, 23.45
BERG = 24.85         # Herr von Bergen enters
B1 = 25.15           # "Guten Tag. Ich bin der Neffe vom Vermieter."  (-> 28.83)
SWEET = 28.95        # Makler melts
M3 = 29.00           # "Herr von Bergen! Hier ist Ihr Schlüssel!"  (Schlüssel 31.20)
KTWO = 32.25
K3 = 32.35           # "Und… wie sieht's bei mir aus?"  (-> 34.94)
M4 = 35.05           # "Wir melden uns."  (-> 36.85)
SLAM = 36.95         # door slams in Kevin's face
TL0 = 37.70          # time-lapse on the bench
SKEL = 41.30
TL1 = SKEL
PING = 41.95         # phone pings: the same ad again -> loop
END = 43.20

# (who, file, start, segment from, segment to)
VOICES = [('kevin', 'k1.mp3', K1, 0.0, None),
          ('makler', 'm1.mp3', M1, 0.0, None),
          ('makler', 'm2.mp3', M2A, 0.15, 1.60), ('kevin', 'k2.mp3', K2A, 0.0, 0.62),
          ('makler', 'm2.mp3', M2B, 1.70, 2.65), ('kevin', 'k2.mp3', K2B, 1.85, 2.80),
          ('makler', 'm2.mp3', M2C, 3.15, 4.10), ('kevin', 'k2.mp3', K2C, 3.75, 4.60),
          ('makler', 'm2.mp3', M2D, 5.15, None),
          ('bergen', 'b1.mp3', B1, 0.0, None),
          ('makler', 'm3.mp3', M3, 0.0, None),
          ('kevin', 'k3.mp3', K3, 0.0, None),
          ('makler', 'm4.mp3', M4, 0.0, None)]

# stack of documents Kevin is holding, by time
STACK = ([(M1 + 0.24, 1), (M1 + 0.6, 2), (M1 + 1.36, 3), (M1 + 1.8, 4), (M1 + 2.3, 5), (M1 + 6.32, 6)]
         + [(M1 + 6.6 + 0.18 * i, 7 + i) for i in range(7)])
SCROLL0, SCROLL1 = M1 + 2.88, M1 + 5.10   # 'Mietschuldenfreiheitsbescheinigung' = a paper roll across the floor


def _seg(x, a, b, sr):
    i0 = int(a * sr)
    i1 = len(x) if b is None else int(b * sr)
    return x[i0:i1]


def load_env():
    env = []
    for who, fn, start, a, b in VOICES:
        x = _seg(ZT.decode(os.path.join(ASSETS, 'voice', fn), sr=24000), a, b, 24000)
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


# ------------------------------------------------------------------ characters
MAKLER = person_style(23, hair_style='short', hair=C('#141414'), top=C('#6f7480'), top_kind='suit',
                      tie=C('#13a89e'), pocket=C('#13a89e'), bottom=C('#6f7480'), bottom_kind='suit',
                      shoe=C('#151515'), shoe_accent=C('#151515'), shoe_kind='oxford',
                      skin=C('#ecbb93'), detail=2, head_rx=88, head_ry=98, eye_scale=0.85,
                      thigh=134, shin=128, torso=200, shoulder_w=74)
BERGEN = T.PRIVAT
SKELETON = T.SKELETON
APPL = [person_style(s, detail=2) for s in (3, 8, 12, 19, 27, 34, 41, 52, 60, 77)]


def phone(glow=0.0):
    def f(c):
        rrect(c, -30, -118, 60, 108, 11)
        fs(c, C('#1d1f24'), 4)
        rrect(c, -23, -110, 46, 88, 6)
        src(c, mix(C('#6fa8d8'), C('#fff6b0'), glow))
        c.fill()
        if glow > 0.01:
            ell(c, 0, -66, 60 + 30 * glow, 70 + 30 * glow)
            src(c, (1, 0.95, 0.6, 0.35 * glow))
            c.fill()
    return upright(f)


FOLDER_COLS = ['#d94f4f', '#3d7dd8', '#2fae7a', '#e0b23a', '#7d4fd9', '#e36fa5', '#25a0b8', '#f5f1e6']


def stack(n, wob=0.0):
    def f(c):
        for i in range(n):
            ox = math.sin(i * 2.1) * 8 + wob * i * 1.5
            rrect(c, -62 + ox, -40 - 24 * (i + 1), 124, 24, 5)
            fs(c, C(FOLDER_COLS[i % len(FOLDER_COLS)]), 4)
            c.rectangle(-40 + ox, -40 - 24 * (i + 1) + 8, 50, 6)
            src(c, (1, 1, 1, 0.6))
            c.fill()
    return upright(f)


def folder(col):
    def f(c):
        rrect(c, -48, -100, 96, 70, 5)
        fs(c, C(col), 4)
    return upright(f)


def clipboard(check=0.0):
    def f(c):
        rrect(c, -58, -168, 116, 150, 8)
        fs(c, C('#9a6a3c'), 4)
        c.rectangle(-46, -150, 92, 122)
        src(c, (1, 1, 1, 1))
        c.fill()
        src(c, (0.6, 0.6, 0.65, 1))
        c.set_line_width(4)
        for k in range(5):
            c.move_to(-36, -126 + k * 20)
            c.line_to(30, -126 + k * 20)
        c.stroke()
        rrect(c, -22, -178, 44, 22, 6)
        fs(c, C('#b9c3cc'), 3)
        if check > 0.01:
            c.save()
            c.translate(0, -90)
            c.scale(check, check)
            c.move_to(-34, 0)
            c.line_to(-8, 28)
            c.line_to(40, -36)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            src(c, OUT)
            c.set_line_width(26)
            c.stroke_preserve()
            src(c, C('#2fc25a'))
            c.set_line_width(15)
            c.stroke()
            c.restore()
    return upright(f)


def big_key(s=1.0):
    def f(c):
        c.save()
        c.translate(0, -30)
        c.scale(s, s)
        gold = C('#f2c230')
        rrect(c, -14, -150, 28, 150, 6)
        fs(c, gold, 5)
        for y in (-40, -80):
            rrect(c, 10, y, 34, 20, 4)
            fs(c, gold, 4)
        ell(c, 0, -190, 56, 56)
        fs(c, gold, 6)
        ell(c, 0, -190, 22, 22)
        src(c, (1, 0.85, 0.95, 1))
        c.fill()
        ell(c, 0, -190, 22, 22)
        src(c, OUT)
        c.set_line_width(4)
        c.stroke()
        c.move_to(-30, -215)
        c.line_to(-14, -232)
        src(c, (1, 1, 1, 0.8))
        c.set_line_width(7)
        c.stroke()
        c.restore()
    return upright(f)


def kevin(ctx, t, x, y=0, s=1.0, **kw):
    kw.setdefault('blink', blink(t, 0.3))
    if 'mouth' not in kw:
        kw['mouth'] = mouth('kevin', t)
    kw.setdefault('squash', 1 + 0.012 * math.sin(t * 2.6))
    kw['brow_extra'] = kw.get('brow_extra', 0) + 8 * kw['mouth']
    shadow(ctx, x, y + 4, 140 * s)
    figure(ctx, KEVIN, x, y, s, **kw)


def makler(ctx, t, x, face=-1, **kw):
    kw.setdefault('blink', blink(t, 0.9))
    kw.setdefault('mouth', mouth('makler', t))
    kw.setdefault('expr', 'smug')
    kw.setdefault('arm_f', (40, 70))
    kw.setdefault('hold_f', clipboard())
    kw.setdefault('arm_b', (8, 20))
    shadow(ctx, x, 4, 125)
    figure(ctx, MAKLER, x, 0, 1.0, face=face, **kw)


def bergen(ctx, t, x, face=-1, **kw):
    kw.setdefault('blink', blink(t, 1.7))
    kw.setdefault('mouth', mouth('bergen', t))
    kw.setdefault('expr', 'smug')
    shadow(ctx, x, 4, 130)
    figure(ctx, BERGEN, x, 0, 1.02, face=face, **kw)


# ------------------------------------------------------------------ ad card (hook + loop)
def ad_card(ctx, cx, cy, k, t, price='450 € warm', pcol='#1f9a4a'):
    """Listing card as on a phone: 1-Zimmer, 450 € warm. k = pop 0..1."""
    if k <= 0.01:
        return
    s = back_out(clamp(k), 2.2)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(s, s)
    ctx.rotate(0.04)
    rrect(ctx, -190, -150, 380, 300, 26)
    src(ctx, (0, 0, 0, 0.25))
    ctx.save()
    ctx.translate(8, 10)
    ctx.fill()
    ctx.restore()
    rrect(ctx, -190, -150, 380, 300, 26)
    fs(ctx, C('#ffffff'), 6)
    # photo: bright cosy room
    ctx.save()
    rrect(ctx, -170, -132, 340, 130, 16)
    ctx.clip()
    ctx.rectangle(-170, -132, 340, 130)
    src(ctx, C('#ffe9b8'))
    ctx.fill()
    rrect(ctx, -40, -118, 120, 80, 6)
    fs(ctx, C('#9fd6ff'), 4)
    ell(ctx, 50, -98, 18, 18)
    src(ctx, C('#ffd23f'))
    ctx.fill()
    T.plant(ctx, -120, -10, 0.38)
    rrect(ctx, 90, -40, 70, 38, 8)
    fs(ctx, C('#e36f4f'), 3)
    ctx.restore()
    rrect(ctx, -170, -132, 340, 130, 16)
    src(ctx, OUT)
    ctx.set_line_width(4)
    ctx.stroke()
    rrect(ctx, 96, -124, 66, 36, 12)
    fs(ctx, C('#e2392f'), 3)
    text(ctx, 'NEU', 129, -97, 24, (1, 1, 1, 1))
    text(ctx, '1-Zimmer-Wohnung', 0, 40, 34, C('#2b2b2b'))
    text(ctx, price, 0, 96, 52 if len(price) < 11 else 46, C(pcol), outline=(1, 1, 1, 1), ow=4)
    text(ctx, 'zentral · hell · ruhig', 0, 132, 24, C('#7a7a7a'))
    ctx.restore()


# ------------------------------------------------------------------ street world (x ≈ 0)
DOOR_X, DOOR_W, DOOR_H = 150, 200, 430
TREE_X = -40
BENCH_X = -430
SEAT_Y = -150


def bench(ctx, x):
    for lx in (x - 150, x + 130):
        rrect(ctx, lx, SEAT_Y + 10, 20, -SEAT_Y - 10, 5)
        fs(ctx, C('#3d4148'), 4)
    for k in range(3):
        rrect(ctx, x - 190, SEAT_Y - 300 + k * 52, 380, 36, 8)
        fs(ctx, C('#8a5a33'), 4)
    rrect(ctx, x - 200, SEAT_Y - 10, 400, 34, 10)
    fs(ctx, C('#9b6a3e'), 5)


def street(ctx, t, p=0.8, door_k=0.0):
    # sky
    g = cairo.LinearGradient(0, -2600, 0, 0)
    g.add_color_stop_rgb(0, 0.45, 0.68, 0.92)
    g.add_color_stop_rgb(1, 0.97, 0.86, 0.70)
    ctx.rectangle(-3000, -3000, 6000, 3000)
    ctx.set_source(g)
    ctx.fill()
    # neighbours
    for bx, bw, col in ((-2300, 1000, '#bfe3d0'), (1300, 1100, '#a9cde8')):
        ctx.rectangle(bx, -2300, bw, 2300)
        fs(ctx, C(col), 5)
        for wy in (-1900, -1450, -1000, -560):
            for wx in range(bx + 90, bx + bw - 150, 240):
                rrect(ctx, wx, wy, 130, 200, 6)
                fs(ctx, C('#dff1fb'), 4)
    # the Altbau
    x0, x1 = -1300, 1300
    ctx.rectangle(x0, -2400, x1 - x0, 2400)
    fs(ctx, C('#f2d8b0'), 6)
    ctx.rectangle(x0, -560, x1 - x0, 560)
    src(ctx, C('#e6c79a'))
    ctx.fill()
    for yy in (-560, -1100, -1640):
        rrect(ctx, x0, yy - 22, x1 - x0, 30, 6)
        fs(ctx, C('#fbe9cc'), 4)
    for wy in (-1000, -1540, -2080):
        for wx in range(x0 + 120, x1 - 200, 330):
            rrect(ctx, wx - 18, wy - 30, 176, 26, 6)
            fs(ctx, C('#fbe9cc'), 4)
            rrect(ctx, wx, wy, 140, 300, 6)
            fs(ctx, C('#cfe8f7'), 5)
            ctx.move_to(wx + 70, wy)
            ctx.line_to(wx + 70, wy + 300)
            ctx.move_to(wx, wy + 110)
            ctx.line_to(wx + 140, wy + 110)
            src(ctx, OUT)
            ctx.set_line_width(5)
            ctx.stroke()
            rrect(ctx, wx - 10, wy + 300, 160, 40, 8)
            fs(ctx, C('#b5553a'), 4)
            for k in range(4):
                ell(ctx, wx + 15 + k * 37, wy + 296, 18, 14)
                fs(ctx, C('#e2392f') if k % 2 else C('#ff9fbf'), 3)
    # entrance
    T.door(ctx, DOOR_X, DOOR_W, DOOR_H, door_k)
    rrect(ctx, DOOR_X + 40, -DOOR_H - 90, 120, 56, 8)
    fs(ctx, C('#24508f'), 4)
    text(ctx, '12', DOOR_X + 100, -DOOR_H - 48, 38, (1, 1, 1, 1))
    # doorbell panel with way too many names
    rrect(ctx, DOOR_X + DOOR_W + 30, -330, 70, 170, 6)
    fs(ctx, C('#c9ccd1'), 4)
    for k in range(8):
        ctx.rectangle(DOOR_X + DOOR_W + 40, -318 + k * 19, 50, 12)
        src(ctx, (1, 1, 1, 1))
        ctx.fill()
    # sidewalk + street
    ctx.rectangle(-3000, 0, 6000, 260)
    src(ctx, C('#cfc9bf'))
    ctx.fill()
    src(ctx, C('#b8b1a5'))
    ctx.set_line_width(3)
    for k in range(-3000, 3000, 200):
        ctx.move_to(k, 0)
        ctx.line_to(k - 60, 260)
    ctx.move_to(-3000, 120)
    ctx.line_to(3000, 120)
    ctx.stroke()
    rrect(ctx, -3000, 250, 6000, 30, 4)
    fs(ctx, C('#9a958c'), 4)
    ctx.rectangle(-3000, 280, 6000, 1400)
    src(ctx, C('#4a4d55'))
    ctx.fill()
    ctx.rectangle(-3000, 0, 6000, 8)
    src(ctx, C('#8a8478'))
    ctx.fill()
    # tree in a little grate + bench
    season, _, _ = T.season_of(p)
    ell(ctx, TREE_X, 40, 90, 20)
    fs(ctx, C('#7a6a55'), 4)
    T.tree(ctx, TREE_X, 40, 700, season, 0, t)
    bench(ctx, BENCH_X)


# ------------------------------------------------------------------ flat world (x ≈ FX)
FX = 4000
CEIL = -1080


def flat(ctx, t, door_k=0.0):
    x0, x1 = FX - 900, FX + 900
    ctx.rectangle(x0, -2400, x1 - x0, 2400)
    src(ctx, C('#e9e1cf'))
    ctx.fill()
    # damp stain
    ell(ctx, FX + 420, CEIL + 90, 120, 60)
    src(ctx, (0.55, 0.45, 0.25, 0.18))
    ctx.fill()
    # ceiling
    ctx.rectangle(x0, -2400, x1 - x0, 2400 + CEIL)
    src(ctx, C('#cfc4ad'))
    ctx.fill()
    ctx.rectangle(x0, CEIL - 10, x1 - x0, 20)
    fs(ctx, C('#f5efe2'), 4)
    # floor
    ctx.rectangle(x0, 0, x1 - x0, 1600)
    src(ctx, C('#b98d5c'))
    ctx.fill()
    src(ctx, C('#a47a4c'))
    ctx.set_line_width(3)
    for yy in (70, 170, 330, 560):
        ctx.move_to(x0, yy)
        ctx.line_to(x1, yy)
    ctx.stroke()
    ctx.rectangle(x0, -14, x1 - x0, 16)
    src(ctx, C('#8a6a44'))
    ctx.fill()
    # tiny window with a view of a brick wall
    wx, wy = FX - 60, -1000
    rrect(ctx, wx - 12, wy - 12, 184, 214, 6)
    fs(ctx, C('#f7f3ea'), 5)
    ctx.rectangle(wx, wy, 160, 190)
    src(ctx, C('#a5483a'))
    ctx.fill()
    src(ctx, C('#7f3127'))
    ctx.set_line_width(3)
    for r in range(6):
        y = wy + 15 + r * 32
        ctx.move_to(wx, y)
        ctx.line_to(wx + 160, y)
        for k in range(4):
            xx = wx + 20 + k * 45 + (22 if r % 2 else 0)
            ctx.move_to(xx, y)
            ctx.line_to(xx, y + 32)
    ctx.stroke()
    ctx.move_to(wx + 80, wy)
    ctx.line_to(wx + 80, wy + 190)
    src(ctx, OUT)
    ctx.set_line_width(5)
    ctx.stroke()
    # bare bulb
    sw = math.sin(t * 1.7) * 0.06
    bx, by = FX + 230 + math.sin(sw) * 120, CEIL + 120
    ctx.move_to(FX + 230, CEIL)
    ctx.line_to(bx, by)
    src(ctx, OUT)
    ctx.set_line_width(4)
    ctx.stroke()
    ell(ctx, bx, by + 26, 22, 28)
    fs(ctx, C('#fff4b0'), 4)
    # kitchenette (far left)
    kx = FX - 520
    rrect(ctx, kx, -330, 180, 330, 6)
    fs(ctx, C('#f3f0e8'), 5)
    rrect(ctx, kx + 20, -300, 140, 90, 6)
    fs(ctx, C('#2b2b2b'), 4)
    for k in range(4):
        ell(ctx, kx + 45 + (k % 2) * 90, -350 - (k // 2) * 0, 32, 9)
    rrect(ctx, kx - 6, -360, 192, 30, 6)
    fs(ctx, C('#d9d4c8'), 4)
    for k in range(2):
        ell(ctx, kx + 50 + k * 80, -362, 30, 8)
        fs(ctx, C('#3a3a3a'), 3)
    # pot
    rrect(ctx, kx + 92, -440, 80, 72, 10)
    fs(ctx, C('#c43a3a'), 4)
    rrect(ctx, kx + 84, -450, 96, 16, 6)
    fs(ctx, C('#a12f2f'), 3)
    # upper cupboard + price tag
    rrect(ctx, kx, -800, 180, 210, 8)
    fs(ctx, C('#f3f0e8'), 5)
    ctx.move_to(kx + 90, -800)
    ctx.line_to(kx + 90, -590)
    src(ctx, OUT)
    ctx.set_line_width(4)
    ctx.stroke()
    ctx.save()
    ctx.translate(kx + 90, -650)
    ctx.rotate(-0.06 + 0.03 * math.sin(t * 2))
    ctx.move_to(0, 0)
    ctx.line_to(0, 20)
    ctx.stroke()
    rrect(ctx, -105, 20, 210, 92, 10)
    fs(ctx, C('#ffd84a'), 5)
    text(ctx, 'ABLÖSE', 0, 55, 28, C('#2b2b2b'))
    text(ctx, '3.000 €', 0, 98, 40, C('#c4231d'))
    ctx.restore()
    # shower right next to the stove
    sx = FX - 330
    rrect(ctx, sx, -40, 170, 40, 6)
    fs(ctx, C('#f4f7fa'), 4)
    rrect(ctx, sx, -900, 170, 26, 4)
    src(ctx, C('#b9c3cc'))
    ctx.fill()
    ctx.move_to(sx + 140, -900)
    ctx.line_to(sx + 140, -980)
    src(ctx, C('#8a959f'))
    ctx.set_line_width(8)
    ctx.stroke()
    ell(ctx, sx + 120, -870, 34, 14)
    fs(ctx, C('#b9c3cc'), 4)
    # sign: Wohnfläche
    rrect(ctx, FX + 260, -980, 250, 110, 10)
    fs(ctx, C('#ffffff'), 5)
    text(ctx, 'WOHNFLÄCHE', FX + 385, -940, 26, C('#555555'))
    text(ctx, '18 m²', FX + 385, -893, 42, C('#c4231d'))
    # door (right wall)
    T.door(ctx, FX + 560, 200, 480, door_k)
    # red carpet for the landlord's nephew
    if BERG <= t < SLAM:
        k = eo(clamp((t - BERG) / 0.45))
        xr = FX + 760
        xl = xr - 760 * k
        poly(ctx, [(xr, 6), (xl, 6), (xl - 40, 96), (xr - 40, 96)])
        fs(ctx, C('#c4161c'), 4)
        for yy in (20, 82):
            ctx.move_to(xl - (yy - 6) * 0.45, yy)
            ctx.line_to(xr - (yy - 6) * 0.45, yy)
        src(ctx, C('#f2c230'))
        ctx.set_line_width(5)
        ctx.stroke()
        if k < 1:
            ell(ctx, xl - 20, 50, 30, 50)
            fs(ctx, C('#9e1015'), 4)


def shower_glass(ctx):
    sx = FX - 330
    ctx.rectangle(sx, -874, 170, 834)
    src(ctx, (0.75, 0.9, 1.0, 0.33))
    ctx.fill()
    ctx.rectangle(sx, -874, 170, 834)
    src(ctx, (0.3, 0.4, 0.5, 0.8))
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.move_to(sx + 30, -820)
    ctx.line_to(sx + 70, -700)
    src(ctx, (1, 1, 1, 0.7))
    ctx.set_line_width(6)
    ctx.stroke()


APPL_POS = [(FX + 40, 3), (FX + 125, 4), (FX + 210, 5), (FX + 295, 6)]


def applicants(c, t, look_right=0.0):
    """Back row: crammed applicants with folders, plus one guy standing in the shower."""
    s = 0.9
    # the one in the shower
    st = APPL[1]
    lk = lerp(-0.4, 0.9, look_right)
    figure(c, st, FX - 245, -42, s, face=1, expr='amazed' if look_right > 0.5 else 'nervous',
           look=(lk, 0), blink=blink(t, 3.1), arm_f=(30, 40), hold_f=folder('#3d7dd8'), arm_b=(5, 15))
    shower_glass(c)
    for i, (x, si) in enumerate(APPL_POS):
        st = APPL[si]
        figure(c, st, x, -30, s, face=-1 if i % 2 else 1,
               expr=('shock' if look_right > 0.5 else ['bored', 'nervous', 'grin', 'bored'][i]),
               look=(lk if i % 2 == 0 else -lk, -0.1), blink=blink(t, 1.3 + i),
               arm_f=(25, 40), hold_f=folder(FOLDER_COLS[(i * 3) % 8]), arm_b=(6, 16),
               lean=2 * math.sin(t * 1.3 + i))


def stack_n(t):
    n = 0
    for at, k in STACK:
        if t >= at:
            n = k
    return n


# ------------------------------------------------------------------ overlay text
TITLE = 'Wohnungssuche in Deutschland:'


def hook_text(ctx, t):
    a = clamp(t / 0.12)
    pop = 1 + 0.18 * math.exp(-t * 9) * math.sin(t * 30)
    ctx.save()
    ctx.translate(W / 2, 320)
    ctx.scale(pop, pop)
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    size = 57
    ctx.set_font_size(size)
    tw = ctx.text_extents(TITLE).x_advance
    if tw > 760:
        size = size * 760 / tw
        tw = 760
    rrect(ctx, -tw / 2 - 40, -66, tw + 80, 92, 28)
    src(ctx, (0, 0, 0, 0.55 * a))
    ctx.fill()
    text(ctx, TITLE, 0, 0, size, (1, 1, 1, a), outline=(0, 0, 0, a), ow=14)
    ctx.restore()


def hud_pill(ctx, x, y, w, label, a=0.85, col=(1, 1, 1)):
    rrect(ctx, x, y, w, 76, 38)
    src(ctx, (0, 0, 0, 0.55))
    ctx.fill()
    text(ctx, label, x + w / 2, y + 54, 44, (col[0], col[1], col[2], a), outline=(0, 0, 0, a * 0.7), ow=8)


# ------------------------------------------------------------------ shots
def shot_hook(F, t):
    """Kevin on the street, phone: 'Eine Wohnung! 450 € warm!'"""
    cam = Cam(-120, -345, 1.15)
    F.draw(cam, lambda c: street(c, t))
    F.blur(1.5)
    joy = ss(K1 + 0.3, K1 + 0.5, t)
    hop = abs(math.sin((t - K1 - 2.8) * 9)) * 26 * (K1 + 2.8 < t < K1 + 3.5)
    F.hero(cam, lambda c: kevin(c, t, -360, -hop, expr='amazed' if t < K1 + 2.6 else 'grin', look=(0.6, -0.3),
                               arm_f=(lerp(30, 45, joy), lerp(95, 105, joy)), hold_f=phone(0.6 * joy),
                               arm_b=(lerp(8, 140, ss(K1 + 2.7, K1 + 2.9, t)), 30),
                               hand_b='open' if t > K1 + 2.75 else None,
                               squash=1 + 0.04 * math.sin(t * 12) * joy), ga=0.0)
    ad_card(F.ctx, 735, 700, clamp((t - CARD0) / 0.3), t)


def queue_people(c, t, shock=0.0):
    xs = [60, -35, -130, -225, -320, -415]
    for i, x in enumerate(xs):
        st = APPL[(i + 2) % len(APPL)]
        shadow(c, x, 4, 110)
        figure(c, st, x, 0, 0.95, face=1, expr='bored' if i % 3 else 'nervous',
               look=(0.6 if i % 2 else -0.5 * shock, 0), blink=blink(t, i * 0.7),
               arm_f=(25, 40), hold_f=folder(FOLDER_COLS[i % 8]), arm_b=(6, 16), lean=-3 + 2 * math.sin(t + i))


def shot_reveal(F, t):
    """Wide: the queue reaches all the way down the street."""
    lt = t - REVEAL
    cam = Cam(-40, -520, 0.74)
    F.draw(cam, lambda c: street(c, t))
    F.blur(0.6)
    # second, deeper row (the queue goes on and on)
    F.draw(cam, lambda c: [figure(c, APPL[(k + 5) % len(APPL)], 300 - k * 120, -120, 0.82, face=1,
                                  expr='bored', blink=blink(t, k), arm_f=(20, 30), arm_b=(6, 16))
                           for k in range(9)])
    st = t - SEE
    jump = back_out(clamp((st - 0.05) / 0.25)) if st > 0 else 0.0
    x = kf(lt, [(0.0, -800.0), (1.1, -510.0)], ease=ss)
    walking = lt < 1.1
    w = x / 32.0
    sw = math.sin(w) * 28 if walking else 0
    if st < 0:
        kw = dict(expr='grin', look=(0.7, -0.2), walk=w if walking else None, stride=60, lift=34,
                  arm_b=(-sw + 140 * ss(0.1, 0.25, lt), 30), hand_b='open', arm_f=(30, 95), hold_f=phone(0.6))
    else:
        kw = dict(expr='shock', look=(0.9, -0.3), sweat=jump, arm_f=(20, 40), hold_f=phone(),
                  arm_b=(lerp(8, 30, jump), 20), squash=1 + 0.08 * math.sin(st * 20) * math.exp(-st * 4))
    F.hero(cam, lambda c: (queue_people(c, t), kevin(c, t, x, **kw)), ga=0.0)
    if st > 0:
        n = int(lerp(312, 847, eo(clamp(st / 1.4))))
        hud_pill(F.ctx, 128, 392, 420, f'BEWERBER: {n}', col=(1, 0.86, 0.3))


def shot_flat(F, t):
    """Viewing: the 18 m² flat. Makler reads the list, Kevin's stack of papers grows."""
    cam = Cam(FX + 0, -480, 0.8)
    F.draw(cam, lambda c: flat(c, t))
    F.blur(0.5)
    n = stack_n(t)
    F.hero(cam, lambda c: (applicants(c, t), makler(c, t, FX + 400, arm_f=(20, 60)), paper_scroll(c, t),
                           kevin(c, t, FX - 60, expr='nervous' if n else 'grin', look=(0.8, -0.1),
                                 arm_f=(70, 15) if n else (20, 40), hold_f=stack(n) if n else None,
                                 arm_b=(60, 20) if n else (8, 18)),
                           ), ga=0.0)


def shot_med(F, t):
    """Two-shot while the paper stack grows taller with every word."""
    cam = Cam(FX + 150, -410, 0.95)
    F.draw(cam, lambda c: (flat(c, t), applicants(c, t)))
    F.blur(2.2)
    n = stack_n(t)
    k_last = max([at for at, _ in STACK if at <= t] or [0])
    bump = math.exp(-(t - k_last) * 8)
    shake = clamp((n - 5) / 6)
    F.hero(cam, lambda c: (makler(c, t, FX + 400, look=(0.6, 0.1), arm_f=(20, 60)),
                           paper_scroll(c, t),
                           kevin(c, t, FX - 60 + 4 * math.sin(t * 40) * shake,
                                 expr='panic' if n >= 7 or SCROLL0 < t < SCROLL1 + 0.5 else 'nervous',
                                 look=(0.8, -0.2) if t < SCROLL0 else (0.2, 0.7) if t < SCROLL1 + 0.3 else (0.3, -0.6),
                                 sweat=clamp((n - 2) / 3), arm_f=(70, 15),
                                 hold_f=stack(n, wob=math.sin(t * 7) * (1 + 3 * shake)),
                                 arm_b=(60, 20), squash=1 - 0.03 * bump - 0.04 * shake,
                                 lean=-3 * math.sin(t * 9) * shake)), ga=0.0)


def paper_scroll(c, t):
    """The Mietschuldenfreiheitsbescheinigung: one endless sheet pouring out of Kevin's hands into a paper heap."""
    if t < SCROLL0:
        return
    k = eo(clamp((t - SCROLL0) / (SCROLL1 - SCROLL0)))
    paper = C('#fbf8ef')
    line = (0.6, 0.6, 0.65, 1)
    n = int(16 * k)
    px, fh = FX + 170, 17
    top_heap = -n * fh
    # strip from the hands down to the heap
    x0, top = FX + 95, -380
    c.rectangle(x0, top, 80, max(0, top_heap - top + 10))
    fs(c, paper, 4)
    src(c, line)
    c.set_line_width(3)
    for y in range(int(top) + 20, int(top_heap) - 5, 22):
        c.move_to(x0 + 12, y)
        c.line_to(x0 + 66, y)
    c.stroke()
    # zig-zag folded heap growing upward
    for i in range(n):
        y = -i * fh
        sx = 12 if i % 2 else -12
        poly(c, [(px - 70 + sx, y), (px + 70 + sx, y), (px + 70 - sx, y - fh), (px - 70 - sx, y - fh)])
        fs(c, paper, 3.5)
        c.move_to(px - 40, y - fh / 2)
        c.line_to(px + 40, y - fh / 2)
        src(c, line)
        c.set_line_width(2.5)
        c.stroke()

def shot_dance(F, t):
    """'…und ein Video, warum Sie die Wohnung verdienen' – Kevin dances, filmed on the Makler's phone."""
    lt = t - DANCE
    cam = Cam(FX - 60, -330, 1.2)
    F.draw(cam, lambda c: (flat(c, t), applicants(c, t)))
    F.blur(3)
    b = lt * 2 * math.pi * 128 / 60 / 2
    up = math.sin(b)
    F.hero(cam, lambda c: kevin(c, t, FX - 60 + 30 * math.sin(b / 2), -abs(up) * 30,
                               expr='grin' if int(lt * 4) % 3 else 'laugh', look=(0.0, 0), sweat=0.8,
                               arm_f=(lerp(30, 160, (up + 1) / 2), lerp(80, 20, (up + 1) / 2)),
                               arm_b=(lerp(160, 30, (up + 1) / 2), lerp(20, 80, (up + 1) / 2)),
                               hand_f='open', hand_b='open', head_tilt=10 * math.sin(b),
                               lean=8 * math.sin(b / 2), walk=b, stride=30, lift=40), ga=0.0)
    # phone-camera overlay
    ctx = F.ctx
    a = 0.95
    x0, y0, x1, y1 = SAFE_X0 + 20, SAFE_Y0 + 150, SAFE_X1 - 20, SAFE_Y1 - 270
    src(ctx, (1, 1, 1, a))
    ctx.set_line_width(10)
    L = 70
    for (x, y, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        ctx.move_to(x + dx * L, y)
        ctx.line_to(x, y)
        ctx.line_to(x, y + dy * L)
    ctx.stroke()
    if int(lt * 2.5) % 2 == 0:
        ell(ctx, x0 + 50, y0 + 50, 18, 18)
        src(ctx, C('#ff2b2b'))
        ctx.fill()
    text(ctx, 'REC', x0 + 115, y0 + 66, 44, (1, 1, 1, a), outline=(0, 0, 0, 0.6), ow=6)
    text(ctx, f'00:{int(lt) + 7:02d}', x1 - 90, y0 + 66, 40, (1, 1, 1, a), outline=(0, 0, 0, 0.6), ow=6)


def shot_interview(F, t):
    """Haustiere? – Nein. Kinder? – Nein. Freunde? – …Nein. – Perfekt."""
    cam = Cam(FX + 150, -410, 0.95)
    F.draw(cam, lambda c: (flat(c, t), applicants(c, t)))
    F.blur(2.2)
    sad = ss(K2C - 0.2, K2C + 0.3, t)
    shake = 0.0
    for a in (K2A, K2B + 0.1):
        if a <= t < a + 0.6:
            shake = math.sin((t - a) * 30) * (1 - (t - a) / 0.6)
    perf = clamp((t - M2D - 0.2) / 0.3)
    F.hero(cam, lambda c: (kevin(c, t, FX - 60, expr='bored' if sad > 0.5 else 'nervous',
                                 look=(lerp(0.8, 0.2, sad), lerp(-0.1, 0.6, sad)),
                                 head_tilt=12 * shake - 8 * sad, arm_f=(10, 20), arm_b=(8, 18),
                                 lean=-4 * sad,
                                 head_extra=tear(clamp((t - K2C - 0.4) / 1.2)) if sad > 0.5 else None),
                           makler(c, t, FX + 400, look=(0.7, 0.0), expr='grin' if perf > 0 else 'smug',
                                  arm_f=(lerp(40, 75, perf), lerp(70, 40, perf)), hold_f=clipboard(back_out(perf)),
                                  brow_extra=10 * math.sin(t * 3) * (M2A < t < M2D))), ga=0.0)


def tear(k):
    def f(ctx, cx, cy, rx, ry, lw):
        if k <= 0:
            return
        y = cy + ry * 0.05 + k * ry * 0.7
        ctx.new_path()
        ctx.move_to(cx + rx * 0.42, y - 22)
        ctx.curve_to(cx + rx * 0.42 + 16, y, cx + rx * 0.42 + 12, y + 14, cx + rx * 0.42, y + 14)
        ctx.curve_to(cx + rx * 0.42 - 12, y + 14, cx + rx * 0.42 - 16, y, cx + rx * 0.42, y - 22)
        fs(ctx, C('#7fd0ff'), 3)
    return f


def shot_bergen(F, t):
    """Herr von Bergen walks in – golden glow, everybody stares."""
    lt = t - BERG
    cam = Cam(FX + 160, -480, 0.8)
    door_k = 1.0 - ss(1.6, 2.0, lt)
    F.draw(cam, lambda c: flat(c, t, door_k=door_k))
    F.blur(0.5)
    look = ss(0.1, 0.4, lt)
    F.hero(cam, lambda c: (applicants(c, t, look_right=look),
                           kevin(c, t, FX - 60, expr='shock' if lt < 1.2 else 'nervous', look=(0.9, -0.1),
                                 arm_f=(10, 20), arm_b=(8, 18)),
                           makler(c, t, FX + 400, face=1 if lt > 0.35 else -1,
                                  expr='amazed' if lt > 0.35 else 'smug', look=(0.8, -0.1),
                                  squash=1 + 0.06 * math.sin(lt * 18) * math.exp(-lt * 3) * (lt > 0.35))), ga=0.0)
    x = kf(lt, [(0.0, FX + 820.0), (1.1, FX + 560.0)], ease=ss)
    walking = lt < 1.1
    w = x / 30.0
    sw = math.sin(w) * 24 if walking else 0
    F.hero(cam, lambda c: bergen(c, t, x, walk=w if walking else None, stride=50, lift=24, look=(0.7, -0.2),
                                 head_tilt=-6, arm_b=(-sw, 20), arm_f=(sw + 10, 25)),
           glow=(1.0, 0.82, 0.3), ga=0.75)


def shot_sweet(F, t):
    """Makler melts: 'Herr von Bergen! Hier ist Ihr Schlüssel!' – pink glow, hearts, giant golden key."""
    lt = t - SWEET
    pop = back_out(clamp(lt / 0.22), 2.5)
    cam = Cam(FX + 490, -355, 1.1)
    F.draw(cam, lambda c: flat(c, t))
    ctx = F.ctx
    ctx.save()
    g = cairo.RadialGradient(W / 2, H * 0.45, 50, W / 2, H * 0.45, H * 0.7)
    g.add_color_stop_rgba(0, 1, 0.85, 0.95, 0.85)
    g.add_color_stop_rgba(1, 1, 0.45, 0.7, 0.75)
    ctx.set_source(g)
    ctx.paint()
    ctx.restore()
    radial_lines(ctx, W / 2, H * 0.45, 0.8, t, col=(1, 1, 1))
    key_s = lerp(0.55, 0.95, back_out(clamp((t - M3 - 2.15) / 0.3), 2.0))
    F.hero(cam, lambda c: (bergen(c, t, FX + 690, look=(0.6, -0.2), head_tilt=-6, arm_f=(25, 40), arm_b=(8, 20)),
                           makler(c, t, FX + 290, face=1, expr='grin', look=(0.6, -0.2), lean=10 * pop,
                                  head_tilt=6 * math.sin(lt * 5), arm_f=(lerp(40, 62, pop), lerp(70, 35, pop)),
                                  hold_f=big_key(key_s), arm_b=(lerp(8, 60, pop), 60), hand_b='open',
                                  squash=1 + 0.05 * math.sin(lt * 9) * math.exp(-lt * 2))),
           glow=(1.0, 0.6, 0.85), ga=0.8)
    for k in range(16):
        ph = (lt * 1.6 + k * 0.37) % 1
        x = SAFE_X0 + (k * 263) % (SAFE_X1 - SAFE_X0)
        y = SAFE_Y1 - ph * (SAFE_Y1 - SAFE_Y0) * 0.9
        if k % 3 == 0:
            T.heart(ctx, x, y, 26 + 8 * math.sin(k), C('#ff4f8b', 0.9 * (1 - ph)))
        else:
            T.sparkle(ctx, x, y, 30 * (1 - ph) + 8, 0.95 * (1 - ph))


def shot_ask(F, t):
    """Kevin: 'Und… wie sieht's bei mir aus?' – Makler: 'Wir melden uns.'"""
    cam = Cam(FX + 175, -410, 0.95)
    F.draw(cam, lambda c: (flat(c, t), applicants(c, t)))
    F.blur(2.2)
    point = ss(K3 + 1.1, K3 + 1.3, t)
    snap = ss(M4 + 0.2, M4 + 0.35, t)
    drop = ss(M4 + 0.15, SHRED, t)
    F.hero(cam, lambda c: (kevin(c, t, FX - 60, expr='nervous', look=(0.8, -0.1),
                                 arm_f=(lerp(10, 80, point), lerp(20, 50, point)),
                                 hand_f='point' if point > 0.5 else None, arm_b=(8, 18), lean=4 * point),
                           shredder(c, t),
                           makler(c, t, FX + 400, expr='bored', look=(lerp(0.0, 0.8, snap), 0.2),
                                  arm_f=(lerp(40, 20, snap), lerp(70, 30, snap)), head_tilt=-6 + 6 * snap,
                                  arm_b=(lerp(8, -40, drop), 10), hold_b=folder('#d94f4f') if drop < 0.95 else None)),
           ga=0.0)


SHRED = M4 + 0.55


def shredder(c, t):
    """Aktenvernichter: Kevin's application goes in while the Makler says 'Wir melden uns'."""
    x = FX + 540
    k = clamp((t - SHRED) / 0.7)
    if 0 < k < 1:   # folder sinking into the slot
        c.save()
        c.rectangle(x - 100, -600, 200, 600 - 200)
        c.clip()
        rrect(c, x - 48, -330 + 150 * k, 96, 70, 5)
        fs(c, C('#d94f4f'), 4)
        c.restore()
    rrect(c, x - 70, -200, 140, 200, 10)
    fs(c, C('#3d4148'), 5)
    rrect(c, x - 76, -215, 152, 40, 10)
    fs(c, C('#2b2d33'), 5)
    c.rectangle(x - 50, -198, 100, 6)
    src(c, (0, 0, 0, 1))
    c.fill()
    ell(c, x + 50, -195, 7, 7)
    src(c, C('#ff3b2b') if 0 < k < 1.2 else C('#3aa655'))
    c.fill()
    # window with the shreds
    rrect(c, x - 52, -170, 104, 110, 8)
    fs(c, C('#cfd8df'), 3)
    n = int(14 * clamp((t - SHRED - 0.15) / 0.8))
    for i in range(n):
        xx = x - 44 + (i * 37) % 88
        c.rectangle(xx, -80 - (i // 3) * 16 + 4 * math.sin(t * 30 + i), 8, 16)
        src(c, C('#d94f4f') if i % 2 else C('#fbf8ef'))
        c.fill()
    text(c, 'ABSAGEN', x, -16, 26, C('#ffffff'), outline=(0, 0, 0, 1), ow=5)


PAPERS = [(-80, 0.0, 1), (40, 0.1, -1), (130, 0.05, 1), (-160, 0.15, -1), (220, 0.2, 1)]


def shot_slam(F, t):
    """Door slams in Kevin's face, his papers flutter down."""
    lt = t - SLAM
    door_k = 1.0 - ss(0.0, 0.12, lt)
    cam = Cam(120, -440, 0.9)
    cam = cam.shaken(10 * math.exp(-max(0, lt - 0.12) * 7) * (lt > 0.12), t)
    F.draw(cam, lambda c: street(c, t, door_k=door_k))
    F.blur(0.6)
    F.hero(cam, lambda c: kevin(c, t, 20, expr='shock' if lt < 0.45 else 'bored', look=(0.8, -0.1),
                               arm_f=(20, 30), arm_b=(8, 18), blink=1.0 if 0.12 < lt < 0.2 else 0.0,
                               squash=1 - 0.05 * math.exp(-max(0, lt - 0.12) * 9) * (lt > 0.12)), ga=0.0)

    def papers(c):
        for x, d, sgn in PAPERS:
            k = clamp((lt - 0.12 - d) / 0.7)
            if k <= 0:
                continue
            px = 60 + x + sgn * 40 * math.sin(k * 6)
            py = -650 + 640 * k
            c.save()
            c.translate(px, py)
            c.rotate(sgn * math.sin(k * 5) * 0.8)
            c.rectangle(-36, -24, 72, 48)
            fs(c, C('#ffffff'), 3)
            c.restore()
    F.draw(cam, papers)


def lapse_p(t):
    return lerp(0.8, 4.55, clamp((t - TL0) / (SKEL - TL0)))


def shot_lapse(F, t):
    """Time-lapse on the bench: seasons, beard, skeleton – then the phone pings (loop)."""
    p = lapse_p(t)
    lk = clamp((t - TL0) / (SKEL - TL0))
    cam = Cam(-230, -430, 0.9)
    F.draw(cam, lambda c: street(c, t, p=p))
    # people rushing past (fast-forward ghosts)
    if t < TL1:
        k = int(t * 15)

        def ghosts(c):
            rs = np.random.RandomState(k)
            for j in range(2):
                x = rs.uniform(-150, 380)
                c.push_group()
                figure(c, APPL[rs.randint(len(APPL))], x, -60, 0.9, face=1 if rs.rand() < 0.5 else -1,
                       walk=rs.uniform(0, 6), stride=55, lift=26, expr='bored')
                c.pop_group_to_source()
                c.paint_with_alpha(0.45)
        F.draw(cam, ghosts)
    F.blur(0.6)
    ping = ss(PING, PING + 0.1, t)
    hold = phone(ping)
    if t < SKEL:
        g = ss(0.1, 0.95, lk)
        slump = ss(0.0, 0.6, lk)
        kw = dict(expr='bored', mouth=0.0, look=(0.3, 0.6), head_tilt=8 + 4 * math.sin(t * 7) * (t < TL1),
                  lean=-2 - 5 * slump, arm_f=(35, 95), hold_f=hold, arm_b=(20, 35), blink=blink(t, 0.7))
        F.hero(cam, lambda c: T.seated(c, KEVIN, BENCH_X, SEAT_Y, head_extra=T.beard(g), **kw), ga=0.0)
    else:
        jolt = back_out(clamp((t - PING - 0.05) / 0.25))
        kw = dict(expr='neutral', blink=0.0, mouth=0.0, look=(0.3, 0.6), head_tilt=lerp(8, -4, jolt),
                  lean=-7 + 7 * jolt, arm_f=(lerp(35, 50, jolt), lerp(95, 110, jolt)), hold_f=hold, arm_b=(20, 35),
                  squash=1 + 0.06 * math.sin((t - PING) * 22) * math.exp(-max(0, t - PING) * 3) * (t > PING))
        F.hero(cam, lambda c: T.seated(c, SKELETON, BENCH_X, SEAT_Y,
                                       head_extra=T.skull(jaw=0.0), **kw), ga=0.0)
        poof = clamp((t - SKEL) / 0.35)
        if poof < 1:
            sx, sy = cam.to_screen(BENCH_X, -520)
            ctx = F.ctx
            for j in range(14):
                a = j / 14 * TAU
                r = 60 + 280 * eo(poof)
                ell(ctx, sx + math.cos(a) * r, sy + math.sin(a) * r * 0.8, 70 * (1 - poof) + 10,
                    60 * (1 - poof) + 10)
                src(ctx, (0.85, 0.8, 0.7, 0.9 * (1 - poof)))
                ctx.fill()
    ctx = F.ctx
    if t < TL1:
        a = 0.85 if int(t * 4) % 2 == 0 else 0.55
        rrect(ctx, 128, 392, 330, 76, 38)
        src(ctx, (0, 0, 0, 0.5))
        ctx.fill()
        poly(ctx, [(160, 410), (198, 430), (160, 450)])
        poly(ctx, [(198, 410), (236, 430), (198, 450)])
        src(ctx, (1, 1, 1, a))
        ctx.fill()
        text(ctx, 'x1000', 345, 450, 52, (1, 1, 1, a), outline=(0, 0, 0, a * 0.7), ow=8)
    season, _, year = T.season_of(p)
    hud_pill(ctx, SAFE_X1 - 20 - 390, 392, 390, f'{T.SEASONS[season]} {year}')
    if t >= PING:
        ad_card(ctx, 735, 760, clamp((t - PING - 0.05) / 0.3), t, price='1.450 € warm', pcol='#d42a1f')
        if t < PING + 0.6:
            radial_lines(ctx, 735, 760, 1 - (t - PING) / 0.6, t, col=(1, 0.9, 0.4))


SHOTS = [
    (0.0, shot_hook),
    (REVEAL, shot_reveal),
    (FLAT, shot_flat),
    (MED, shot_med),
    (DANCE, shot_dance),
    (TWO, shot_interview),
    (BERG, shot_bergen),
    (SWEET, shot_sweet),
    (KTWO, shot_ask),
    (SLAM, shot_slam),
    (TL0, shot_lapse),
]


# ------------------------------------------------------------------ subtitles (word-by-word, TikTok style)
# (clip start, speaker, end (rel), [(word, rel start), ...], emphasised words)
SUB_LINES = [
    (K1, 'kevin', 3.36, [('Eine', 0.27), ('Wohnung!', 0.40), ('450', 1.36), ('Euro', 2.48), ('warm!', 2.80)],
     {'450', 'warm!'}),
    (M1, 'makler', 2.64, [('Schufa,', 0.24), ('Gehaltsnachweise,', 1.36)], set()),
    (M1, 'makler', 5.04, [('Mietschuldenfreiheits-', 2.88), ('bescheinigung…', 4.0)],
     {'Mietschuldenfreiheits-', 'bescheinigung…'}),
    (M1, 'makler', 7.92, [('Und', 5.6), ('ein', 6.08), ('Motivationsschreiben.', 6.32)], {'Motivationsschreiben.'}),
    (M1, 'makler', 11.12, [('Und', 8.59), ('ein', 8.72), ('VIDEO,', 8.96), ('warum', 9.44), ('Sie', 9.76),
                           ('die', 9.88), ('Wohnung', 10.0), ('verdienen.', 10.32)], {'VIDEO,'}),
    (M2A, 'makler', 1.25, [('Haustiere?', 0.17)], set()),
    (K2A, 'kevin', 0.48, [('Nein.', 0.0)], set()),
    (M2B, 'makler', 0.66, [('Kinder?', 0.2)], set()),
    (K2B, 'kevin', 0.71, [('Nein.', 0.17)], set()),
    (M2C, 'makler', 0.73, [('Freunde?', 0.21)], set()),
    (K2C, 'kevin', 0.89, [('…Nein.', 0.25)], set()),
    (M2D, 'makler', 1.09, [('Perfekt.', 0.21)], {'Perfekt.'}),
    (B1, 'bergen', 3.68, [('Guten', 0.24), ('Tag.', 0.56), ('Ich', 1.6), ('bin', 1.84), ('der', 2.0), ('Neffe', 2.16),
                          ('vom', 2.48), ('Vermieter.', 2.72)], {'Neffe', 'Vermieter.'}),
    (M3, 'makler', 3.04, [('Herr', 0.15), ('von', 0.48), ('Bergen!', 0.72), ('Hier', 1.68), ('ist', 1.92),
                          ('Ihr', 2.05), ('Schlüssel!', 2.2)], {'Schlüssel!'}),
    (K3, 'kevin', 2.56, [('Und…', 0.16), ('wie', 1.2), ("sieht's", 1.4), ('bei', 1.68), ('mir', 1.84), ('aus?', 2.08)],
     set()),
    (M4, 'makler', 1.76, [('Wir', 0.32), ('melden', 0.64), ('uns.', 0.96)], {'uns.'}),
]
SUB_COL = {'kevin': C('#ffb14a'), 'makler': C('#8fd0ff'), 'bergen': C('#ffd86b')}
SUB_SIZE = 62
SUB_Y = SAFE_Y1 - 150     # baseline of the last line, inside the safe area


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
    maxw = (SAFE_X1 - SAFE_X0) - 60
    items = []
    for w, ws in words:
        size = SUB_SIZE * (1.18 if w in emph else 1.0)
        ctx.set_font_size(size)
        adv = ctx.text_extents(w).x_advance
        if adv > maxw:            # monster words (Mietschuldenfreiheitsbescheinigung) shrink to fit
            size *= maxw / adv
            adv = maxw
        items.append((w, st + ws, size, adv))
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
    bw = max(w for _, w in lines) + 50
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
                col = C('#ffe14d') if (w == active) else SUB_COL[who]
                if w in emph and t >= ws:
                    col = C('#ffe14d')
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
    for ft, a in ((SKEL, 0.6), (PING, 0.35)):
        if ft <= t < ft + 0.1:
            ctx.set_source_rgba(1, 1, 1, a * (1 - (t - ft) / 0.1))
            ctx.paint()
    hook_text(ctx, t)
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
        t = i / FPS
        # never show the previous shot's drawing after a cut
        for st, _ in SHOTS:
            if tb < st <= t:
                tb, key = t, i
        if key not in cache:
            cache[key] = np_view(draw_base(tb, key).surf).copy()
        F = Frame()
        np_view(F.surf)[...] = cache[key]
        F.surf.mark_dirty()
        post(F, t)
        out.append(np_view(F.surf)[..., [2, 1, 0]].tobytes())
    return out


# ------------------------------------------------------------------ audio
def murmur(dur, seed=5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k in range(6):
        v = ZT.onepole(ZT.noise(n, seed + k), 500 + 150 * k)
        am = 0.5 + 0.5 * np.sin(2 * np.pi * (2.5 + k * 0.7) * t + k)
        x += v * am
    env = np.minimum(1, np.minimum(t / 0.3, (dur - t) / 0.4)).clip(0, 1)
    return x * env * 1.2


def beat(dur, bpm=128):
    n = int(dur * SR)
    out = np.zeros(n + SR)
    step = 60 / bpm
    k = 0
    while k * step < dur:
        i = int(k * step * SR)
        m = int(0.18 * SR)
        tt = np.arange(m) / SR
        kick = np.sin(2 * np.pi * np.cumsum(55 + 120 * np.exp(-tt * 30)) / SR) * np.exp(-tt * 14)
        out[i:i + m] += kick * 0.9
        j = i + int(step / 2 * SR)
        hm = int(0.04 * SR)
        out[j:j + hm] += ZT.noise(hm, k) * ZT.env_ad(hm, 0.001, 0.01) * 0.3
        if k % 2 == 1:
            sm = int(0.12 * SR)
            out[i:i + sm] += ZT.onepole(ZT.noise(sm, 50 + k), 3000) * np.exp(-np.arange(sm) / SR * 25) * 1.4
        f = [220, 220, 262, 196][(k // 2) % 4]
        bm = int(step * 0.5 * SR)
        out[i:i + bm] += np.sign(np.sin(2 * np.pi * f / 2 * np.arange(bm) / SR)) * ZT.env_ad(bm, 0.005, 0.1) * 0.12
        k += 1
    return out[:n]


def crickets(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    chirp = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 30 * t) > 0.3)
    gate = (np.sin(2 * np.pi * 1.6 * t) > 0.55)
    return chirp * gate * 0.12


def notif():
    a = ZT.ding(1568) * 0.7
    b = ZT.ding(2093) * 0.6
    k = int(0.12 * SR)
    out = np.zeros(len(b) + k)
    out[:len(a)] += a
    out[k:k + len(b)] += b
    return out


def slam_snd():
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    thud = np.sin(2 * np.pi * np.cumsum(70 + 80 * np.exp(-t * 25)) / SR) * np.exp(-t * 9)
    crack = ZT.onepole(ZT.noise(n, 33), 2500) * 4 * np.exp(-t * 30)
    return (thud + crack) * 0.9


def paper_thud(seed):
    m = int(0.12 * SR)
    t = np.arange(m) / SR
    return ZT.onepole(ZT.noise(m, seed), 700) * 4 * np.exp(-t * 35)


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

    rms = {}
    for who, fn, start, a, b in VOICES:
        if fn not in rms:
            v = ZT.decode(os.path.join(ASSETS, 'voice', fn))
            rms[fn] = (v, np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2)) + 1e-6)
        v, r = rms[fn]
        s = _seg(v, a, b, SR).copy()
        f = int(0.01 * SR)
        s[:f] *= np.linspace(0, 1, f)
        s[-f:] *= np.linspace(1, 0, f)
        put(s * (0.2 / r), start, 1.0)

    def music(t0, t1, g, seed=0, bpm=104):
        x = T.muzak(t1 - t0 + 0.05, bpm=bpm, seed=seed)
        x *= np.minimum(1, ((t1 - t0) - np.arange(len(x)) / SR) / 0.08).clip(0, 1)
        put(x, t0, g)
    music(0.0, DANCE, 0.2)
    put(beat(TWO - DANCE + 0.1), DANCE, 0.5)
    music(TWO, BERG, 0.16, seed=2)
    put(T.choir(SWEET - BERG, base=392.0), BERG + 0.05, 0.3)
    put(T.choir(KTWO - SWEET + 0.2), SWEET - 0.05, 0.42)
    for k in range(10):
        put(ZT.ding(2093 + 220 * (k % 4)) * 0.4, SWEET + k * 0.3, 0.25, (-0.6 + 0.13 * k))
    music(KTWO, SLAM, 0.14, seed=5)
    put(T.muzak((TL1 - TL0) * 3 + 0.1, bpm=104)[::3][:int((TL1 - TL0) * SR)], TL0, 0.22)
    put(T.tick_fast(SKEL - TL0), TL0, 0.25)
    # sfx
    put(notif(), CARD0, 0.6, 0.2)
    put(murmur(FLAT - REVEAL + 0.3), REVEAL, 0.25)
    put(ZT.whoosh(0.3), REVEAL - 0.15, 0.5)
    put(T.tape_stop(), SEE - 0.1, 0.35)
    put(T.boing(), SEE + 0.05, 0.4)
    for k in range(10):
        put(ZT.pop(900 + 40 * k) * 0.5, SEE + 0.1 + k * 0.13, 0.35, -0.4)
    # paper roll unrolling
    roll = ZT.onepole(ZT.noise(int((SCROLL1 - SCROLL0) * SR), 77), 1500) * 1.6
    roll *= np.linspace(1, 0.3, len(roll))
    put(roll, SCROLL0, 0.45, -0.3)
    # shredder
    sh = np.arange(int(0.9 * SR)) / SR
    put((np.sign(np.sin(2 * np.pi * 95 * sh)) * 0.25 + ZT.noise(len(sh), 88) * 0.35) * np.minimum(1, (0.9 - sh) / 0.1),
        SHRED + 0.05, 0.4, 0.4)
    put(ZT.whoosh(0.5), BERG - 0.05, 0.45)
    put(murmur(DANCE - FLAT, seed=9), FLAT, 0.1)
    for at, k in STACK:
        put(paper_thud(k), at, 0.7)
    put(ZT.scratch(), DANCE - 0.1, 0.35)
    put(np.sin(2 * np.pi * 1000 * np.arange(int(0.15 * SR)) / SR) * 0.25, DANCE + 0.05, 0.6)
    put(crickets(1.0), K2C - 0.3, 0.6)
    put(ZT.ding(1318), M2D + 0.2, 0.45)
    put(ZT.whoosh(0.3), BERG + 0.2, 0.4)
    put(T.creak(), BERG, 0.6)
    put(ZT.ding(2637), M3 + 2.2, 0.4)
    put(slam_snd(), SLAM + 0.1, 1.0)
    put(ZT.whoosh(0.4), TL0 - 0.1, 0.6)
    put(T.tape_stop(), SKEL - 0.2, 0.25)
    put(T.poof_snd(), SKEL, 0.6)
    put(notif(), PING, 0.7, 0.2)
    put(T.boing(), PING + 0.08, 0.3)
    mixb = np.tanh(mixb * 1.1) * 0.9
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pcm = (np.clip(mixb, -1, 1) * 32767).astype(np.int16)
    import wave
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
    if len(sys.argv) > 1 and sys.argv[1] == 'audio':
        print(build_audio(os.path.join(BUILD, 'mix.wav')))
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
            if k % 60 == 0:
                print(f'frame {k}/{n}', flush=True)
    p.stdin.close()
    p.wait()
    print('wrote', OUT_MP4)


if __name__ == '__main__':
    main()
