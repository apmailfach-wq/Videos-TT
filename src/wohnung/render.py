"""WOHNUNGSBESICHTIGUNG – TikTok cartoon sketch (~40 s, 9:16).

Door opens: an 18 m² flat crammed with applicants (one in the shower, Oma on the stove,
one hanging from the lamp). "Willkommen zur Besichtigung. 18 m², tausend Euro kalt."
Bidding war: "Zwölfhundert! Bar!" – "Zweitausend! Und ich backe jeden Sonntag Kuchen!" –
Kevin: "Ich mach Kehrwoche! Für immer!" Makler interview: Haustiere? Kinder? Freunde? – "Perfekt."
Herr von Bergen, der Neffe vom Vermieter, gets the key (red carpet). "Wir melden uns." (shredder)
One week later: Kevin in a suit rents out his Hochbett – first in the queue: the Makler.
"Haben Sie Freunde?"

Built on the Facharzt-Termin template (src/termin/render.py is imported as a library:
safe-zone camera, synth helpers).

python3 render.py                        # -> ../../wohnungssuche.mp4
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
                    GRAIN, W, H, FPS, radial_lines)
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
SPEED = float(os.environ.get('SPEED', '1.2'))   # final speed-up (snappier dialogue, pitch preserved)
RAW_MP4 = os.path.join(BUILD, 'raw.mp4')

# ------------------------------------------------------------------ timeline  (story time; output is SPEED x faster)
RING = 0.05          # soft ding-dong
DOOR_OPEN = 0.28     # door swings open -> Kevin in the doorway
TUMBLE = 0.36        # three squeezed applicants topple onto Kevin like dominoes
M5B = 0.65           # "Achtzehn Quadratmeter. Tausend Euro kalt."  (kalt -> 3.88)
BIDS = 3.95          # bidding war (medium on shower + stove)
A1 = 4.05            # Ganove: "Ich zahl zwölfhundert! Bar!"
O1 = 6.60            # Oma: "Zweitausend! Und ich backe jeden Sonntag Kuchen!"
KEHR = 10.55
K4 = 10.60           # Kevin: "Ich… ich mach Kehrwoche! Für immer!"
TWO = 13.85          # interview
M2A, K2A, M2B, K2B, M2C, K2C, M2D = 14.00, 15.40, 16.05, 16.90, 17.75, 18.70, 19.75
BERG = 21.05         # Herr von Bergen enters
B1 = 21.35           # "Guten Tag. Ich bin der Neffe vom Vermieter."
SWEET = 25.15
M3 = 25.20           # "Herr von Bergen! Hier ist Ihr Schlüssel!"
KTWO = 28.40
K3 = 28.45           # "Und… wie sieht's bei mir aus?"
M4 = 31.15           # "Wir melden uns."
SHRED = M4 + 0.55
LATER = 33.10        # one week later: Kevin rents out his Hochbett
K5 = 33.45           # "Hochbett. Achthundert warm. … Haben Sie Freunde?"  (Freunde K5+3.68)
FINAL = 37.00        # controlled close-up on the Makler for the punchline
M6 = K5 + 4.55       # Makler, kleinlaut: "[sigh] …Nein."  (Nein M6+0.96)
K6 = M6 + 1.85       # Kevin, eiskalt: "Perfekt."  (Perfekt K6+0.43)
BACKW = K6 - 0.10    # back to the two-shot for the callback
STAMP = K6 + 0.95    # ZUSAGE stamp
END = K6 + 2.45

# (who, file, start, segment from, segment to)
VOICES = [('makler', 'm5.mp3', M5B, 2.85, None),
          ('ganove', 'a1.mp3', A1, 0.0, None),
          ('oma', 'o1.mp3', O1, 0.0, None),
          ('kevin', 'k4.mp3', K4, 0.0, None),
          ('makler', 'm2.mp3', M2A, 0.15, 1.60), ('kevin', 'k2.mp3', K2A, 0.0, 0.62),
          ('makler', 'm2.mp3', M2B, 1.70, 2.65), ('kevin', 'k2.mp3', K2B, 1.85, 2.80),
          ('makler', 'm2.mp3', M2C, 3.15, 4.10), ('kevin', 'k2.mp3', K2C, 3.75, 4.60),
          ('makler', 'm2.mp3', M2D, 5.15, None),
          ('bergen', 'b1.mp3', B1, 0.0, None),
          ('makler', 'm3.mp3', M3, 0.0, None),
          ('kevin', 'k3.mp3', K3, 0.0, None),
          ('makler', 'm4.mp3', M4, 0.0, None),
          ('kevin', 'k5.mp3', K5, 0.0, None),
          ('makler', 'm6.mp3', M6, 0.0, None),
          ('kevin', 'k6.mp3', K6, 0.0, None)]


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
OMA = person_style(88, hair_style='bun', hair=C('#e4e4e4'), top=C('#b5487a'), top_kind='shirt',
                   bottom=C('#5a4a6a'), skin=C('#f3cdb0'), glasses=True, detail=2, head_rx=86, head_ry=92,
                   eye_scale=0.85, shoe=C('#7a2f2f'), shoe_accent=C('#d9b36a'), shoe_kind='slipper')
GANOVE = person_style(66, hair_style='cap', cap=C('#1d1d1d'), hair=C('#1b1b1b'), top=C('#2f2f35'),
                      top_kind='jacket', skin=C('#e2a982'), detail=2, head_rx=90, head_ry=96, eye_scale=0.85)
KEVIN_SUIT = dict(KEVIN, top=C('#2b2e36'), top_kind='suit', tie=C('#c4231d'), pocket=C('#c4231d'),
                  bottom=C('#2b2e36'), bottom_kind='suit', shoe=C('#151515'), shoe_accent=C('#151515'),
                  shoe_kind='oxford')
APPL = [person_style(s, detail=2) for s in (3, 8, 12, 19, 27, 34, 41, 52, 60, 77)]
FOLDER_COLS = ['#d94f4f', '#3d7dd8', '#2fae7a', '#e0b23a', '#7d4fd9', '#e36fa5', '#25a0b8', '#f5f1e6']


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


def cash(fan=1.0):
    def f(c):
        for i in range(5):
            c.save()
            c.translate(0, -30)
            c.rotate((i - 2) * 0.22 * fan)
            rrect(c, -34, -150, 68, 120, 6)
            fs(c, C('#7cc47a'), 3.5)
            ell(c, 0, -90, 18, 22)
            src(c, (0.25, 0.5, 0.25, 0.6))
            c.fill()
            c.restore()
    return upright(f)


def cake():
    def f(c):
        ell(c, 0, -40, 92, 22)
        fs(c, C('#ffffff'), 4)
        rrect(c, -78, -120, 156, 80, 12)
        fs(c, C('#c98a4b'), 5)
        rrect(c, -82, -132, 164, 30, 14)
        fs(c, C('#fff4f8'), 4)
        for k in range(5):
            ell(c, -60 + k * 30, -140, 11, 11)
            fs(c, C('#d61f3a'), 3)
    return upright(f)


def broom():
    def f(c):
        rrect(c, -9, -200, 18, 260, 8)
        fs(c, C('#b07a45'), 4)
        poly(c, [(-60, -200), (60, -200), (80, -280), (-80, -280)])
        fs(c, C('#e8c25a'), 4)
        src(c, (0.55, 0.4, 0.1, 0.8))
        c.set_line_width(3)
        for k in range(7):
            x = -55 + k * 18
            c.move_to(x, -205)
            c.line_to(x * 1.3, -275)
        c.stroke()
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


def kevin_suit(ctx, t, x, face=-1, **kw):
    kw.setdefault('blink', blink(t, 0.3))
    kw.setdefault('mouth', mouth('kevin', t))
    shadow(ctx, x, 4, 140)
    figure(ctx, KEVIN_SUIT, x, 0, 1.0, face=face, **kw)


# ------------------------------------------------------------------ street world (x ≈ 0)
DOOR_X, DOOR_W, DOOR_H = 150, 200, 430


def street(ctx, t, p=0.8, door_k=0.0, extras=True):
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
    if not extras:
        return
    # tree in a little grate + bench
    season, _, _ = T.season_of(p)
    ell(ctx, -40, 40, 90, 20)
    fs(ctx, C('#7a6a55'), 4)
    T.tree(ctx, -40, 40, 700, season, 0, t)


# ------------------------------------------------------------------ flat world (x ≈ FX)
FX = 4000
CEIL = -1080
KX = FX - 460        # kitchenette
SX = FX - 270        # shower
BULB_X = FX + 20
FDOOR_X, FDOOR_W = FX + 425, 180


def flat(ctx, t, door_k=0.0):
    x0, x1 = FX - 900, FX + 900
    ctx.rectangle(x0, -2400, x1 - x0, 2400)
    src(ctx, C('#e9e1cf'))
    ctx.fill()
    # damp stain
    ell(ctx, FX - 250, CEIL + 90, 120, 60)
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
    wx, wy = FX + 140, -1000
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
    bx, by = BULB_X + math.sin(sw) * 120, CEIL + 120
    ctx.move_to(BULB_X, CEIL)
    ctx.line_to(bx, by)
    src(ctx, OUT)
    ctx.set_line_width(4)
    ctx.stroke()
    ell(ctx, bx, by + 26, 22, 28)
    fs(ctx, C('#fff4b0'), 4)
    # kitchenette (far left)
    kx = KX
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
    # shower right next to the stove
    sx = SX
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
    rrect(ctx, FX + 340, -980, 250, 110, 10)
    fs(ctx, C('#ffffff'), 5)
    text(ctx, 'WOHNFLÄCHE', FX + 465, -940, 26, C('#555555'))
    text(ctx, '18 m²', FX + 465, -893, 42, C('#c4231d'))
    # door (right wall)
    T.door(ctx, FDOOR_X, FDOOR_W, 480, door_k)
    # red carpet for the landlord's nephew
    if BERG <= t < LATER:
        k = eo(clamp((t - BERG) / 0.45))
        xr = FDOOR_X + FDOOR_W
        xl = xr - 900 * k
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
    ctx.rectangle(SX, -874, 170, 834)
    src(ctx, (0.75, 0.9, 1.0, 0.33))
    ctx.fill()
    ctx.rectangle(SX, -874, 170, 834)
    src(ctx, (0.3, 0.4, 0.5, 0.8))
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.move_to(SX + 30, -820)
    ctx.line_to(SX + 70, -700)
    src(ctx, (1, 1, 1, 0.7))
    ctx.set_line_width(6)
    ctx.stroke()


BACK = [(FX - 165, 3), (FX - 75, 4), (FX + 315, 6)]
HANG_X = BULB_X


def oma(c, t, raise_k=0.0, look=(0.6, 0)):
    """Oma sitting on the stove, cake on her lap; raises the cake when she bids."""
    T.seated(c, OMA, KX + 95, -365, s=0.88, face=1, feet=((60, -40), (95, -30)),
             expr='shout' if mouth('oma', t) > 0.15 else 'smug', mouth=mouth('oma', t), look=look,
             blink=blink(t, 2.2), arm_f=(lerp(40, 150, raise_k), lerp(70, 30, raise_k)), hold_f=cake(),
             arm_b=(lerp(10, 120, raise_k), 30), hand_b='open' if raise_k > 0.5 else None)


def ganove(c, t, raise_k=0.0, look=(0.6, 0)):
    figure(c, GANOVE, SX + 85, -42, 0.9, face=1, expr='smug' if mouth('ganove', t) < 0.15 else 'shout',
           mouth=mouth('ganove', t), look=look, blink=blink(t, 3.1),
           arm_f=(lerp(30, 160, raise_k), lerp(40, 10, raise_k)), hold_f=cash(raise_k), arm_b=(5, 15))
    shower_glass(c)


def hanger(c, t, look=(0.4, 0.2)):
    """Guy hanging from the lamp (no room on the floor)."""
    sw = math.sin(t * 1.7) * 6
    c.save()
    c.translate(HANG_X, CEIL + 150)
    c.rotate(math.radians(sw * 0.4))
    figure(c, APPL[7], 0, 540, 0.82, face=1, expr='nervous', look=look, blink=blink(t, 4.4),
           arm_f=(178, 0), arm_b=(182, 0), hand_f='grip', hand_b='grip',
           feet=((-20, 10), (30, 25)), bob=False, hold_f=None)
    c.restore()


def crowd(c, t, look_right=0.0, bid=None):
    """Everyone crammed into the 18 m²: back row, the hanger, Oma on the stove, the Ganove in the shower."""
    lk = lerp(-0.3, 0.9, look_right)
    for i, (x, si) in enumerate(BACK):
        figure(c, APPL[si], x, -30, 0.88, face=1 if i < 2 else -1,
               expr='shock' if look_right > 0.5 else ['bored', 'nervous', 'bored'][i],
               look=(lk if i < 2 else -lk, -0.1), blink=blink(t, 1.3 + i), arm_f=(25, 40),
               hold_f=folder(FOLDER_COLS[(i * 3) % 8]), arm_b=(6, 16), lean=2 * math.sin(t * 1.3 + i))
    hanger(c, t)
    ganove(c, t, raise_k=bid.get('ganove', 0.0) if bid else 0.0, look=(lk, 0))
    oma(c, t, raise_k=bid.get('oma', 0.0) if bid else 0.0, look=(lk, 0))


# ------------------------------------------------------------------ overlay text
TITLE = 'POV: Wohnungsbesichtigung in Deutschland'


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


def bubble(ctx, cam, wx, wy, label, k, col='#ffe14d'):
    """Price shout bubble above a bidder (screen space, kept inside the safe area)."""
    if k <= 0.01:
        return
    sx, sy = cam.to_screen(wx, wy)
    s = back_out(clamp(k), 2.6)
    ctx.save()
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(54)
    tw = ctx.text_extents(label).x_advance
    bw = tw + 56
    sx = clamp(sx, SAFE_X0 + bw / 2 + 6, SAFE_X1 - bw / 2 - 6)
    sy = clamp(sy, SAFE_Y0 + 260, SAFE_Y1 - 300)
    ctx.translate(sx, sy)
    ctx.scale(s, s)
    ctx.rotate(-0.05)
    ctx.new_path()
    poly(ctx, [(-bw / 2, -50), (bw / 2, -50), (bw / 2, 40), (24, 40), (0, 76), (-12, 40), (-bw / 2, 40)])
    fs(ctx, C(col), 6)
    text(ctx, label, 0, 15, 54, C('#1d1d1d'))
    ctx.restore()


# ------------------------------------------------------------------ shots
WIDE = (FX + 80, -490, 0.78)


DOMINO = [(FX + 250, 0, 30.0), (FX + 315, 1, 22.0), (FX + 380, 2, 14.0)]   # (x, APPL idx, max lean °)
KEV_OPEN_X = FX + 540


def domino_k(t, i):
    """0 = standing pressed against the door, 1 = toppled onto Kevin (with a small settle bounce)."""
    u = clamp((t - TUMBLE - 0.06 * i) / 0.24)
    k = u * u
    if u >= 1:
        k = 1 + 0.08 * math.sin((t - TUMBLE - 0.06 * i - 0.24) * 22) * math.exp(-(t - TUMBLE - 0.06 * i - 0.24) * 7)
    return k


def door_people(c, t):
    for i, (x, si, amax) in enumerate(DOMINO):
        k = domino_k(t, i)
        c.save()
        c.translate(x, 0)
        c.rotate(math.radians(amax * k))
        figure(c, APPL[si], 0, 0, 0.88, face=1, expr='shock' if k > 0.3 else 'nervous',
               look=(0.6, -0.1), blink=blink(t, 0.5 + i), arm_f=(lerp(20, 120, k), lerp(40, 10, k)),
               hold_f=folder(FOLDER_COLS[(i * 2 + 1) % 8]), arm_b=(lerp(6, 150, k), 10),
               hand_b='open' if k > 0.3 else None, lean=0, bob=False, squash=1 + 0.03 * math.sin(t * 9 + i))
        c.restore()


def dust(ctx, t):
    k = clamp((t - TUMBLE - 0.25) / 0.6)
    if k <= 0 or k >= 1:
        return
    for j in range(7):
        x = FX + 330 + j * 45 + 60 * k * (j - 3) / 3
        y = -20 - 50 * k * (0.5 + 0.5 * math.sin(j * 2.1))
        r = 22 + 40 * k
        ell(ctx, x, y, r, r * 0.75)
        src(ctx, (0.9, 0.86, 0.78, 0.7 * (1 - k)))
        ctx.fill()


def shot_open(F, t):
    """Ding-dong – door opens – three squeezed applicants topple onto Kevin. '18 m². 1.000 € kalt.'"""
    cam = Cam(*WIDE)
    hit = TUMBLE + 0.24
    cam = cam.shaken(7 * math.exp(-max(0, t - hit) * 6) * (t > hit), t)
    door_k = ss(DOOR_OPEN, DOOR_OPEN + 0.12, t)
    F.draw(cam, lambda c: flat(c, t, door_k=door_k))
    F.blur(0.4)
    ring_look = ss(RING, RING + 0.2, t)
    imp = ss(hit - 0.05, hit + 0.05, t)
    shock = ss(M5B + 2.55, M5B + 2.75, t)
    bounce = math.exp(-max(0, t - hit) * 5) * (t > hit)

    def heroes(c):
        crowd(c, t, look_right=0.0)
        door_people(c, t)
        makler(c, t, FX + 120, face=1, look=(0.8, 0.1 * imp), arm_f=(30, 70),
               expr='bored' if imp > 0.5 else 'smug')
        if door_k > 0.55:
            kevin(c, t, KEV_OPEN_X, face=-1,
                  expr='shock' if (shock > 0.5 or 0.2 < t - hit < 1.0) else ('panic' if imp > 0.5 else 'neutral'),
                  look=(0.8, -0.1 - 0.3 * shock), arm_f=(lerp(20, 85, imp), lerp(40, 5, imp)),
                  hand_f='open' if imp > 0.5 else None, arm_b=(lerp(10, 60, imp), 20), hand_b='open',
                  sweat=max(imp, shock), lean=-6 * imp,
                  squash=(1 - 0.1 * imp + 0.08 * bounce * math.sin((t - hit) * 25)) *
                         (1 + 0.08 * shock * math.exp(-max(0, t - M5B - 2.55) * 4)))
    F.hero(cam, heroes, ga=0.0)
    F.draw(cam, lambda c: dust(c, t))
    if ring_look > 0 and t < DOOR_OPEN + 0.1:
        # "ding-dong" note above the door
        sx, sy = cam.to_screen(FX + 515, -640)
        k = back_out(clamp((t - RING) / 0.15))
        text(F.ctx, '♪ DING-DONG', sx - 60, sy, 44 * k, C('#ffe14d'), outline=(0, 0, 0, 1), ow=8)


def shot_bids(F, t):
    """Bidding war: the Ganove in the shower, then Oma on the stove."""
    cam = Cam(FX - 170, -400, 1.1)
    F.draw(cam, lambda c: flat(c, t))
    F.blur(1.2)
    g = ss(A1 + 0.5, A1 + 0.8, t) * (1 - ss(O1 - 0.1, O1 + 0.2, t))
    o = ss(O1 + 0.05, O1 + 0.35, t)
    F.hero(cam, lambda c: crowd(c, t, bid={'ganove': g, 'oma': o}), ga=0.0)
    if g > 0:
        F.hero(cam, lambda c: ganove(c, t, raise_k=g), glow=(0.5, 1.0, 0.5), ga=0.5 * g)
    if o > 0:
        F.hero(cam, lambda c: oma(c, t, raise_k=o), glow=(1.0, 0.6, 0.8), ga=0.5 * o)
    bubble(F.ctx, cam, SX + 85, -820, '1.200 €!', clamp((t - A1 - 0.6) / 0.25) * (t < O1 + 0.4))
    bubble(F.ctx, cam, KX + 95, -880, '2.000 € + KUCHEN!', clamp((t - O1 - 0.15) / 0.25), col='#ff9fbf')


def shot_kehr(F, t):
    """Kevin's desperate bid with a broom: 'Ich mach Kehrwoche! Für immer!'"""
    lt = t - K4
    cam = Cam(FX + 400, -345, 1.15)
    F.draw(cam, lambda c: (flat(c, t, door_k=1.0), crowd(c, t)))
    F.blur(2.4)
    up = back_out(clamp((lt - 1.1) / 0.25))
    interest = ss(K4 + 2.6, K4 + 2.9, t)
    F.hero(cam, lambda c: (makler(c, t, FX + 190, face=1, look=(0.9, -0.2),
                                  expr='amazed' if interest > 0.5 else 'smug',
                                  brow_extra=14 * interest),
                           kevin(c, t, FX + 515, face=-1, expr='panic' if lt < 2.3 else 'shout', look=(0.8, -0.2),
                                 sweat=1.0, arm_f=(lerp(30, 110, up), lerp(60, 20, up)), hold_f=broom(),
                                 arm_b=(lerp(20, 60, up), 30), squash=1 + 0.05 * math.sin(lt * 22) * up)),
           glow=(1.0, 0.85, 0.3), ga=0.25 * up)
    bubble(F.ctx, cam, FX + 330, -960, 'KEHRWOCHE ∞', clamp((t - K4 - 1.35) / 0.25), col='#9fe0ff')


def shot_interview(F, t):
    """Haustiere? – Nein. Kinder? – Nein. Freunde? – …Nein. – Perfekt."""
    cam = Cam(FX + 350, -410, 0.95)
    F.draw(cam, lambda c: (flat(c, t, door_k=1.0), crowd(c, t)))
    F.blur(2.2)
    sad = ss(K2C - 0.2, K2C + 0.3, t)
    shake = 0.0
    for a in (K2A, K2B + 0.1):
        if a <= t < a + 0.6:
            shake = math.sin((t - a) * 30) * (1 - (t - a) / 0.6)
    perf = clamp((t - M2D - 0.2) / 0.3)
    F.hero(cam, lambda c: (kevin(c, t, FX + 515, face=-1, expr='bored' if sad > 0.5 else 'nervous',
                                 look=(lerp(0.8, 0.2, sad), lerp(-0.1, 0.6, sad)),
                                 head_tilt=12 * shake - 8 * sad, arm_f=(10, 20), arm_b=(8, 18),
                                 lean=-4 * sad,
                                 head_extra=tear(clamp((t - K2C - 0.4) / 1.2)) if sad > 0.5 else None),
                           makler(c, t, FX + 190, face=1, look=(0.7, 0.0), expr='grin' if perf > 0 else 'smug',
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
    """Herr von Bergen steps in, shoves Kevin aside – golden glow, red carpet."""
    lt = t - BERG
    cam = Cam(*WIDE)
    F.draw(cam, lambda c: flat(c, t, door_k=1.0))
    F.blur(0.4)
    look = ss(0.1, 0.4, lt)
    shove = back_out(clamp((lt - 0.45) / 0.3))
    kx = lerp(FX + 515, FX + 365, shove)
    F.hero(cam, lambda c: (crowd(c, t, look_right=look),
                           makler(c, t, FX + 190, face=1, expr='amazed' if lt > 0.35 else 'smug', look=(0.9, -0.2),
                                  squash=1 + 0.06 * math.sin(lt * 18) * math.exp(-lt * 3) * (lt > 0.35)),
                           kevin(c, t, kx, face=1 if shove > 0.5 else -1, expr='shock', look=(0.9, -0.1),
                                 arm_f=(40 * shove, 20), arm_b=(8, 18), lean=-10 * shove * math.exp(-(lt - 0.6) * 3),
                                 squash=1 - 0.08 * shove * math.exp(-max(0, lt - 0.6) * 5))), ga=0.0)
    x = kf(lt, [(0.0, FX + 760.0), (0.9, FX + 540.0)], ease=ss)
    walking = lt < 0.9
    w = x / 30.0
    sw = math.sin(w) * 24 if walking else 0
    F.hero(cam, lambda c: bergen(c, t, x, walk=w if walking else None, stride=50, lift=24, look=(0.7, -0.2),
                                 head_tilt=-6, arm_b=(-sw, 20), arm_f=(sw + 10, 25)),
           glow=(1.0, 0.82, 0.3), ga=0.75)


def shot_sweet(F, t):
    """Makler melts: 'Herr von Bergen! Hier ist Ihr Schlüssel!' – pink glow, hearts, giant golden key."""
    lt = t - SWEET
    pop = back_out(clamp(lt / 0.22), 2.5)
    cam = Cam(FX + 375, -355, 1.1)
    F.draw(cam, lambda c: flat(c, t, door_k=1.0))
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
    F.hero(cam, lambda c: (bergen(c, t, FX + 590, look=(0.6, -0.2), head_tilt=-6, arm_f=(25, 40), arm_b=(8, 20)),
                           makler(c, t, FX + 190, face=1, expr='grin', look=(0.6, -0.2), lean=10 * pop,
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
    """Kevin: 'Und… wie sieht's bei mir aus?' – Makler: 'Wir melden uns.' (shredder)"""
    cam = Cam(FX + 250, -410, 0.95)
    F.draw(cam, lambda c: (flat(c, t, door_k=1.0), crowd(c, t)))
    F.blur(2.2)
    point = ss(K3 + 1.1, K3 + 1.3, t)
    snap = ss(M4 + 0.2, M4 + 0.35, t)
    drop = ss(M4 + 0.15, SHRED, t)
    F.hero(cam, lambda c: (kevin(c, t, FX + 430, face=-1, expr='nervous', look=(0.8, -0.1),
                                 arm_f=(lerp(10, 80, point), lerp(20, 50, point)),
                                 hand_f='point' if point > 0.5 else None, arm_b=(8, 18), lean=4 * point),
                           shredder(c, t),
                           makler(c, t, FX + 190, face=1, expr='bored', look=(lerp(0.0, -0.8, snap), 0.2),
                                  arm_f=(lerp(40, 20, snap), lerp(70, 30, snap)), head_tilt=-6 + 6 * snap,
                                  arm_b=(lerp(8, -40, drop), 10), hold_b=folder('#d94f4f') if drop < 0.95 else None)),
           ga=0.0)


def shredder(c, t):
    """Aktenvernichter: Kevin's application goes in while the Makler says 'Wir melden uns'."""
    x = FX + 20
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


def queue_people(c, t, x0=20, shock=0.0):
    for i in range(6):
        x = x0 - i * 95
        st = APPL[(i + 2) % len(APPL)]
        shadow(c, x, 4, 110)
        figure(c, st, x, 0, 0.95, face=1, expr='bored' if i % 3 else 'nervous',
               look=(0.6 if i % 2 else -0.5 * shock, 0), blink=blink(t, i * 0.7),
               arm_f=(25, 40), hold_f=folder(FOLDER_COLS[i % 8]), arm_b=(6, 16), lean=-3 + 2 * math.sin(t + i))


def placard(c):
    rrect(c, -130, -930, 260, 220, 14)
    fs(c, C('#fffdf3'), 6)
    text(c, 'HOCHBETT', 0, -870, 44, C('#2b2b2b'))
    text(c, 'FREI', 0, -822, 40, C('#2b2b2b'))
    text(c, '800 € warm', 0, -746, 46, C('#c4231d'))


def shot_later(F, t):
    """One week later: Kevin in a suit rents out his Hochbett. First in the queue: the Makler."""
    lt = t - LATER
    cam = Cam(20, -520, 0.74)
    F.draw(cam, lambda c: (street(c, t, extras=False), placard(c)))
    F.blur(0.5)
    F.draw(cam, lambda c: [figure(c, APPL[(k + 5) % len(APPL)], 100 - k * 120, -120, 0.82, face=1,
                                  expr='bored', blink=blink(t, k), arm_f=(20, 30), arm_b=(6, 16))
                           for k in range(8)])
    F.hero(cam, lambda c: (queue_people(c, t, x0=-90),
                           makler(c, t, 110, face=1, expr='nervous', look=(0.8, -0.1), mouth=0.0,
                                  arm_f=(25, 40), hold_f=folder('#7d4fd9'), sweat=0.4),
                           kevin_suit(c, t, 330, face=-1, expr='smug', look=(0.8, 0.1), arm_f=(40, 70),
                                      hold_f=clipboard(), arm_b=(8, 20))), ga=0.0)
    hud_pill(F.ctx, 128, 392, 470, '1 WOCHE SPÄTER', col=(1, 0.86, 0.3))


def shot_final(F, t):
    """Punchline close-up (short, deliberate): 'Haben Sie Freunde?' – the Makler's face falls."""
    lt = t - FINAL
    hit = ss(K5 + 3.75, K5 + 3.95, t)
    z = lerp(1.35, 1.45, eo(clamp(lt / 0.4)))
    cam = Cam(200, -400, z)
    cam = cam.shaken(6 * hit * math.exp(-max(0, t - K5 - 3.95) * 5), t)
    F.draw(cam, lambda c: street(c, t, extras=False))
    F.blur(3)
    F.hero(cam, lambda c: (makler(c, t, 110, face=1, expr='shock' if hit > 0.5 else 'nervous', look=(0.8, -0.1),
                                  arm_f=(25, 40), hold_f=folder('#7d4fd9'), sweat=0.4 + 0.6 * hit,
                                  head_extra=tear(clamp((t - K5 - 4.1) / 1.0)) if hit > 0.5 else None,
                                  squash=1 - 0.05 * hit * math.exp(-max(0, t - K5 - 3.95) * 6)),
                           kevin_suit(c, t, 370, face=-1, expr='smug', look=(0.8, 0.1), arm_f=(15, 30),
                                      hold_f=clipboard(), arm_b=(8, 20))), ga=0.0)
    if hit > 0:
        radial_lines(F.ctx, W / 2, H * 0.45, 0.6 * hit * math.exp(-max(0, t - K5 - 3.95) * 2), t, col=(1, 1, 1))


def stamp(ctx, t):
    """Big red ZUSAGE stamp slamming onto the screen (screen space, inside the safe area)."""
    lt = t - STAMP
    if lt < 0:
        return
    k = clamp(lt / 0.12)
    sc = lerp(2.2, 1.0, k * k)
    a = clamp(lt / 0.06)
    ctx.save()
    ctx.translate(W / 2, SAFE_Y0 + 330)
    ctx.rotate(-0.16)
    ctx.scale(sc, sc)
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(110)
    tw = ctx.text_extents('ZUSAGE').x_advance
    rrect(ctx, -tw / 2 - 40, -95, tw + 80, 150, 18)
    ctx.set_source_rgba(1, 1, 1, 0.75 * a)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.82, 0.08, 0.08, a)
    ctx.set_line_width(12)
    ctx.stroke()
    text(ctx, 'ZUSAGE', 0, 22, 110, (0.82, 0.08, 0.08, a))
    ctx.restore()


def shot_callback(F, t):
    """Back to the two-shot: Kevin coldly 'Perfekt.' – ZUSAGE stamp. (callback to the interview)"""
    hit = ss(STAMP, STAMP + 0.08, t)
    cam = Cam(255, -440, 1.0)
    cam = cam.shaken(8 * hit * math.exp(-max(0, t - STAMP - 0.08) * 6), t)
    F.draw(cam, lambda c: street(c, t, extras=False))
    F.blur(1.5)
    perf = ss(K6 + 0.4, K6 + 0.6, t)
    joy = ss(STAMP + 0.1, STAMP + 0.3, t)
    F.hero(cam, lambda c: (makler(c, t, 110, face=1, expr='amazed' if joy > 0.5 else 'nervous', look=(0.8, -0.1),
                                  arm_f=(lerp(25, 140, joy), lerp(40, 20, joy)), hold_f=folder('#7d4fd9'),
                                  arm_b=(lerp(8, 150, joy), 20), hand_b='open' if joy > 0.5 else None,
                                  sweat=0.6 * (1 - joy),
                                  squash=1 + 0.06 * joy * math.sin((t - STAMP) * 20) * math.exp(-max(0, t - STAMP) * 3)),
                           kevin_suit(c, t, 400, face=-1, expr='smug', look=(0.8, 0.1),
                                      arm_f=(lerp(15, 40, perf), lerp(30, 45, perf)),
                                      hold_f=clipboard(check=hit), arm_b=(8, 20), head_tilt=-6 * perf)), ga=0.0)
    stamp(F.ctx, t)


SHOTS = [
    (0.0, shot_open),
    (BIDS, shot_bids),
    (KEHR, shot_kehr),
    (TWO, shot_interview),
    (BERG, shot_bergen),
    (SWEET, shot_sweet),
    (KTWO, shot_ask),
    (LATER, shot_later),
    (FINAL, shot_final),
    (BACKW, shot_callback),
]


# ------------------------------------------------------------------ subtitles (word-by-word, TikTok style)
# (clip start, speaker, end (rel), [(word, rel start), ...], emphasised words)
SUB_LINES = [
    (M5B, 'makler', 3.23, [('18', 0.11), ('Quadratmeter.', 0.59), ('1.000', 1.87), ('Euro', 2.27), ('KALT.', 2.59)],
     {'18', '1.000', 'KALT.'}),
    (A1, 'ganove', 2.48, [('Ich', 0.08), ('zahl', 0.40), ('1.200!', 0.64), ('BAR!', 1.76)], {'1.200!', 'BAR!'}),
    (O1, 'oma', 3.92, [('2.000!', 0.16), ('Und', 1.52), ('ich', 1.68), ('backe', 1.92), ('jeden', 2.24),
                       ('Sonntag', 2.64), ('Kuchen!', 3.12)], {'2.000!', 'Kuchen!'}),
    (K4, 'kevin', 3.12, [('Ich…', 0.08), ('ich', 0.80), ('mach', 1.04), ('KEHRWOCHE!', 1.24), ('Für', 2.24),
                         ('immer!', 2.48)], {'KEHRWOCHE!'}),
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
    (K5, 'kevin', 2.64, [('Hochbett.', 0.15), ('800', 1.20), ('warm.', 1.84)], {'800'}),
    (K5, 'kevin', 4.40, [('Haben', 3.30), ('Sie', 3.44), ('FREUNDE?', 3.68)], {'FREUNDE?'}),
    (M6, 'makler', 1.84, [('…Nein.', 0.96)], set()),
    (K6, 'kevin', 1.20, [('PERFEKT.', 0.43)], {'PERFEKT.'}),
]
SUB_COL = {'kevin': C('#ffb14a'), 'makler': C('#8fd0ff'), 'bergen': C('#ffd86b'), 'ganove': C('#b9f28a'),
           'oma': C('#ff9fbf')}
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
        v = ZT.onepole(ZT.onepole(ZT.noise(n, seed + k), 380 + 90 * k), 700)
        am = 0.5 + 0.5 * np.sin(2 * np.pi * (2.5 + k * 0.7) * t + k)
        x += v * am
    env = np.minimum(1, np.minimum(t / 0.9, (dur - t) / 0.5)).clip(0, 1) ** 1.5
    return x * env * 1.2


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


def doorbell():
    """Soft two-tone 'ding-dong'."""
    out = np.zeros(int(1.1 * SR))
    for f, at in ((659.3, 0.0), (523.3, 0.32)):
        n = int(0.75 * SR)
        t = np.arange(n) / SR
        x = (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 4.5)
        x *= np.minimum(1, t / 0.008)
        k = int(at * SR)
        out[k:k + n] += x * 0.5
    return out


def plumps(seed=0):
    """Soft body-on-body 'plumps' (low, rounded, no crack)."""
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    thud = np.sin(2 * np.pi * np.cumsum(95 + 40 * np.exp(-t * 30)) / SR) * np.exp(-t * 14)
    cloth = ZT.onepole(ZT.onepole(ZT.noise(n, 40 + seed), 600), 600) * 2.5 * np.exp(-t * 18)
    return (thud + cloth) * np.minimum(1, t / 0.004) * 0.6


def kaching():
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    k = ZT.onepole(ZT.noise(n, 5), 4000) * np.exp(-t * 25) * 1.5
    return k + ZT.ding(2637)[:n] * 0.8 + ZT.ding(3520)[:n] * 0.5


def sting():
    """Dramatic 'dun dun DUNN'."""
    out = np.zeros(int(1.8 * SR))
    for i, (f, at, d) in enumerate(((146.8, 0.0, 0.22), (138.6, 0.28, 0.22), (110.0, 0.56, 1.2))):
        n = int(d * SR)
        t = np.arange(n) / SR
        ph = 2 * np.pi * f * t
        x = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph) + 0.2 * np.sign(np.sin(ph))) * np.exp(-t * (3 if i < 2 else 1.6))
        k = int(at * SR)
        out[k:k + n] += x * 0.35
    return out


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
    music(0.0, BERG, 0.17, bpm=112)
    put(T.choir(SWEET - BERG, base=392.0), BERG + 0.05, 0.3)
    put(T.choir(KTWO - SWEET + 0.2), SWEET - 0.05, 0.42)
    for k in range(10):
        put(ZT.ding(2093 + 220 * (k % 4)) * 0.4, SWEET + k * 0.3, 0.25, (-0.6 + 0.13 * k))
    music(KTWO, LATER, 0.13, seed=5)
    music(LATER, FINAL + 0.1, 0.16, seed=7, bpm=96)
    music(STAMP, END, 0.14, seed=7, bpm=112)
    # sfx
    put(doorbell(), RING, 0.28)
    put(T.creak(), DOOR_OPEN - 0.02, 0.35)
    for i in range(3):
        put(plumps(i), TUMBLE + 0.24 + 0.06 * i, 0.4, 0.2)
    put(murmur(KEHR + 0.3 - DOOR_OPEN), DOOR_OPEN, 0.11)
    put(ZT.whoosh(0.3), BIDS - 0.1, 0.35)
    put(kaching(), A1 + 0.65, 0.45, -0.3)
    put(ZT.ding(1760), O1 + 0.2, 0.4, -0.4)
    put(T.boing(), O1 + 0.2, 0.3)
    put(ZT.whoosh(0.4), K4 + 1.1, 0.5)
    put(ZT.ding(1318) * 0.6, K4 + 1.35, 0.4)
    put(ZT.scratch(), TWO - 0.1, 0.25)
    put(crickets(1.0), K2C - 0.3, 0.6)
    put(ZT.ding(1318), M2D + 0.2, 0.45)
    put(ZT.whoosh(0.5), BERG - 0.05, 0.45)
    put(T.creak(), BERG, 0.5)
    put(T.boing(), BERG + 0.5, 0.35)
    put(ZT.ding(2637), M3 + 2.2, 0.4)
    sh = np.arange(int(0.9 * SR)) / SR
    put((np.sign(np.sin(2 * np.pi * 95 * sh)) * 0.25 + ZT.noise(len(sh), 88) * 0.35) * np.minimum(1, (0.9 - sh) / 0.1),
        SHRED + 0.05, 0.4, -0.3)
    put(ZT.whoosh(0.4), LATER - 0.1, 0.5)
    put(sting(), K5 + 3.72, 0.7)
    put(ZT.ding(1318) * 0.6, K6 + 0.45, 0.3)
    put(plumps(9) * 1.4, STAMP, 0.55)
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
    if len(sys.argv) > 1 and sys.argv[1] == 'speed':   # only redo the speed-up from build/wohnung/raw.mp4
        speed_up()
        return
    if len(sys.argv) > 1 and sys.argv[1] == 'audio':
        print(build_audio(os.path.join(BUILD, 'mix.wav')))
        return
    n = int(round(END * FPS))
    audio = build_audio(os.path.join(BUILD, 'mix.wav'))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
           '-r', str(FPS), '-i', '-', '-i', audio, '-map', '0:v', '-map', '1:a',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', RAW_MP4]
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
    speed_up()


def speed_up():
    """Whole sketch SPEED x faster (voices via atempo, so the pitch stays natural)."""
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', RAW_MP4, '-filter_complex',
                    f'[0:v]setpts=PTS/{SPEED}[v];[0:a]atempo={SPEED}[a]', '-map', '[v]', '-map', '[a]',
                    '-r', str(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                    '-profile:v', 'high', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT_MP4],
                   check=True)
    print('wrote', OUT_MP4)


if __name__ == '__main__':
    main()
