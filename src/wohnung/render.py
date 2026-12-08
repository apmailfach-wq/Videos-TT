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
# v6: POV intro – hallway, ticket machine, door opens (1 s) -> "Küche. Bad. Schlafzimmer." – all the same corner
# v8: wide on the queue (skeleton "Bewerbung 2019"), Kevin pulls Nr. 347, pan to the door
PULL = 0.30          # Kevin pulls his ticket
LOOKSK = 0.70        # … and notices the skeleton in front of him
NB_OPEN, NB_SLAM = 1.20, 1.95   # neighbour peeks out: "PSST! RUHEZEIT!" – slams his door
PAN0, PAN1 = 2.00, 2.70   # camera glides along the queue to the door
RING = 2.75          # soft ding-dong
DOOR_OPEN = 3.05     # door swings open (-> +0.4), the Makler in the doorway
DOOR_T = 3.65        # cut into the flat
M7K, M7B, M7S = DOOR_T + 0.20, DOOR_T + 0.95, DOOR_T + 1.65   # Küche / Bad / Schlafzimmer
REVEAL = DOOR_T + 2.80    # cut to the wide: 30 applicants in 18 m²
M5B = REVEAL              # "Achtzehn Quadratmeter. Tausend Euro kalt."  (KALT M5B+2.59, end +3.23)
PAR1 = M5B + 3.25         # parrot on the Makler's shoulder: "KALT! KALT!"  (-> +1.28)
BIDS = PAR1 + 1.35        # bidding war (medium on shower + stove)
A1 = BIDS + 0.10          # Ganove: "Ich zahl zwölfhundert! Bar!"  (-> +2.48)
O1 = A1 + 2.55            # Oma: "Zweitausend! … Jeden Sonntag Kuchen!"  (-> +3.27)
BABY = O1 + 3.35          # young mother
MU1 = BABY + 0.05         # "Ich geb Ihnen mein Baby!"  (Baby +1.04-1.92)
M8A, M8B = MU1 + 1.95, MU1 + 2.75   # Makler: "Kinder?" … "Raus."
RAUS = M8B + 0.06
STAMPA = RAUS + 0.08      # ABGELEHNT stamp, mother flies out
KEHR = M8B + 1.00
K4 = KEHR + 0.05          # Kevin: "Ich… ich mach Kehrwoche! Für immer!"  (-> +3.12)
TWO = K4 + 3.25           # interview
M2A, K2A = TWO + 0.15, TWO + 1.55          # "Haustiere?" – "Nein."
DOG = TWO + 2.05      # a little dog pops out of Kevin's hoodie pocket
DW = TWO + 2.20       # "Wuff! Wuff!"  (Wuff +0.08 / +0.64, -> +1.40)
REACH = TWO + 3.00    # Makler steps over and reaches into Kevin's pocket
GRAB = TWO + 3.40     # … pulls the dog out by the scruff
M8C = TWO + 3.70      # Makler: "Raus."  (word +0.06)
RAUS2 = M8C + 0.06
SPIN0 = M8C + 0.25    # hammer-throw wind-up (two spins)
LAUNCH = SPIN0 + 0.50  # release – the dog flies through the window (0.6 s), glass breaks
CRASH = LAUNCH + 0.60
STAMPB = CRASH + 0.05  # ABGELEHNT, the parrot cheers
M2B = TWO + 6.00
K2B, M2C, K2C, M2D = [M2B + d for d in (0.85, 1.70, 2.65, 4.00)]   # K2C: "…Jetzt nicht mehr."
BERG = M2B + 5.30    # Herr von Bergen enters
B1 = BERG + 0.20     # "Ich bin der Neffe vom Vermieter."  (-> B1+2.18)
SWEET = B1 + 2.30
M3 = SWEET + 0.05    # "Herr von Bergen! Hier ist Ihr Schlüssel!"  (-> +3.04)
KTWO = M3 + 3.20
K3 = KTWO + 0.05     # "Und… wie sieht's bei mir aus?"  (-> +2.26)
M4 = K3 + 2.40       # "Wir melden uns."  (-> +1.76)
SHRED = M4 + 0.55
PAR2 = M4 + 1.85      # parrot: "Wir melden uns! Krraah!"  (Krraah +1.40, -> +2.18)
KOUT = PAR2 + 1.45    # Kevin outside, the door slams
SLAM = KOUT + 0.15
PING = KOUT + 0.90    # instant rejection e-mail
DJUMP = PING + 0.95   # the dog (with a plaster) jumps up on Kevin to comfort him
DOGH = PING + 1.55    # "Wuff!"
SNATCH = PING + 2.25  # the dog grabs Kevin's spare application folder with its mouth …
NEXT = PING + 2.60    # (mail card fades)
TROT0, TROT1 = SNATCH + 0.15, SNATCH + 0.95   # … trots to the door
RING2 = SNATCH + 1.15  # … hops up and rings
DOOR2 = RING2 + 0.25  # door opens again (-> +0.4)
PERF2 = DOOR2 + 0.55  # Makler looks at the dog + Kevin's folder: "Perfekt."
KEYG = PERF2 + 1.05   # the dog hops up and snatches the golden key
STAMPZ = KEYG + 0.25  # green ZUSAGE, the parrot cheers
KNEEL = STAMPZ + 0.25  # Kevin sinks to his knees (slow-mo), tear fountains
NEIN2 = KNEEL + 0.10  # Kevin: "…Nein."
SHADES = NEIN2 + 0.70  # deal-with-it sunglasses drop onto the dog
DIN = SHADES + 0.55   # the dog struts into its new flat …
DSLAM = DIN + 0.60    # … door slams in Kevin's face
CTA = DSLAM + 0.45    # comment / follow call-to-action
END = CTA + 1.90
SPLIT = BIDS - 0.10   # intro .. "KALT! KALT!" at 1.0x (a bit slower), the rest at SPEED

# (who, file, start, segment from, segment to)
VOICES = [('makler', 'm7.mp3', M7K, 0.10, 0.75), ('makler', 'm7.mp3', M7B, 1.45, 2.00),
          ('makler', 'm7.mp3', M7S, 2.65, None),
          ('makler', 'm5.mp3', M5B, 2.85, None),
          ('papagei', 'p1.mp3', PAR1, 0.12, 1.40),
          ('ganove', 'a1.mp3', A1, 0.0, None),
          ('oma', 'o1.mp3', O1, 0.0, 1.45), ('oma', 'o1.mp3', O1 + 1.5, 2.15, None),
          ('mutter', 'mu1.mp3', MU1, 0.0, None),
          ('makler', 'm8.mp3', M8A, 0.20, 0.85), ('makler', 'm8.mp3', M8B, 1.70, None),
          ('kevin', 'k4.mp3', K4, 0.0, None),
          ('makler', 'm2.mp3', M2A, 0.15, 1.60), ('kevin', 'k2.mp3', K2A, 0.0, 0.62),
          ('hund', 'd1.mp3', DW, 1.20, 2.60), ('makler', 'm8.mp3', M8C, 1.70, None),
          ('makler', 'm2.mp3', M2B, 1.70, 2.65), ('kevin', 'k2.mp3', K2B, 1.85, 2.80),
          ('makler', 'm2.mp3', M2C, 3.15, 4.10), ('kevin', 'k8.mp3', K2C, 1.66, 2.80),
          ('makler', 'm2.mp3', M2D, 5.15, None),
          ('bergen', 'b1.mp3', B1, 1.50, None),
          ('makler', 'm3.mp3', M3, 0.0, None),
          ('kevin', 'k3.mp3', K3, 0.0, 0.75), ('kevin', 'k3.mp3', K3 + 0.8, 1.10, None),
          ('makler', 'm4.mp3', M4, 0.0, None),
          ('papagei', 'p2.mp3', PAR2, 0.12, 2.30),
          ('hund', 'd1.mp3', DOGH, 1.80, 2.60),
          ('makler', 'm2.mp3', PERF2, 5.15, None), ('kevin', 'k2.mp3', NEIN2, 3.75, 4.60)]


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


def parrot(c, t, x, y, face=1, m=0.0, s=1.0, party=0.0):
    """Red macaw on the Makler's shoulder. m = beak open (voice envelope); it flaps while it screams."""
    c.save()
    c.translate(x, y)
    c.scale(s * face, s)
    m = max(m, 0.7 * party)
    flap = math.sin(t * 38) * m
    bob = -6 * m - 18 * party * abs(math.sin(t * 14))
    # long tail feathers hanging down behind the shoulder
    for k, col in enumerate(('#2a6fd6', '#e8c32a', '#c4231d')):
        poly(c, [(-14 + 7 * k, -20), (-2 + 7 * k, -20), (-30 + 9 * k, 78 - 6 * k), (-40 + 9 * k, 74 - 6 * k)])
        fs(c, C(col), 4)
    ell(c, 0, -40 + bob, 25, 40)                       # body
    fs(c, C('#e0332b'), 5)
    c.save()                                           # wing (flaps up when it talks)
    c.translate(-6, -52 + bob)
    c.rotate(-0.25 - 1.2 * max(0.0, flap) - 0.5 * m)
    ell(c, -6, 24, 15, 34)
    fs(c, C('#2fae5a'), 4)
    ell(c, -6, 44, 11, 14)
    fs(c, C('#2a6fd6'), 3)
    c.restore()
    hx, hy = 8 + 6 * m, -86 + bob
    ell(c, hx, hy, 23, 22)                             # head
    fs(c, C('#e0332b'), 5)
    ell(c, hx + 6, hy - 2, 11, 9)                      # white face patch
    fs(c, C('#ffffff'), 3)
    ell(c, hx + 8, hy - 3, 4.5, 4.5)
    src(c, OUT)
    c.fill()
    op = 0.55 * m                                      # beak: lower jaw opens
    c.save()
    c.translate(hx + 16, hy + 4)
    c.rotate(op)
    poly(c, [(0, 0), (20, 2), (4, 13)])
    fs(c, C('#3a3a3a'), 3)
    c.restore()
    c.new_path()
    c.move_to(hx + 14, hy - 8)
    c.curve_to(hx + 38, hy - 10, hx + 42, hy + 10, hx + 30, hy + 18)
    c.curve_to(hx + 28, hy + 8, hx + 22, hy + 4, hx + 14, hy + 4)
    c.close_path()
    fs(c, C('#f2ead8'), 4)
    for dx in (-8, 8):                                 # grey claws gripping the shoulder
        ell(c, dx, 0, 8, 5)
        fs(c, C('#8a8a8a'), 3)
    if party > 0:                                      # confetti
        for k in range(14):
            ph = (t * 1.3 + k * 0.071) % 1.0
            cx = -90 + (k * 53) % 200 + 12 * math.sin(t * 6 + k)
            cy = -190 + ph * 200
            c.save()
            c.translate(cx, cy)
            c.rotate(t * 9 + k)
            c.rectangle(-6, -3, 12, 6)
            src(c, C(['#ffe14d', '#ff4f8b', '#3d7dd8', '#2fae5a'][k % 4], party))
            c.fill()
            c.restore()
    c.restore()


def makler(ctx, t, x, face=-1, parrot_on=True, party=0.0, **kw):
    kw.setdefault('blink', blink(t, 0.9))
    kw.setdefault('mouth', mouth('makler', t))
    kw.setdefault('expr', 'smug')
    kw.setdefault('arm_f', (40, 70))
    kw.setdefault('hold_f', clipboard())
    kw.setdefault('arm_b', (8, 20))
    shadow(ctx, x, 4, 125)
    figure(ctx, MAKLER, x, 0, 1.0, face=face, **kw)
    if parrot_on:   # sits on the back shoulder, follows the lean
        sq = kw.get('squash', 1.0)
        ctx.save()
        ctx.translate(x, -256 * sq)
        ctx.rotate(math.radians(kw.get('lean', 0.0)) * face)
        parrot(ctx, t, -84 * face, -206 * sq, face=face, m=mouth('papagei', t), party=party)
        ctx.restore()


def dog(c, t, x, y, face=1, s=1.0, m=0.0, wag=1.0, plaster=False, rot=0.0, pose='stand', jump=0.0, carry=None,
        shades=None):
    """Small white Jack-Russell with brown patches. Feet at (x, y). m = mouth open.
    pose 'stand' | 'sit'; jump 0..1 = rearing up on the hind legs (paws on Kevin)."""
    c.save()
    c.translate(x, y)
    c.scale(s * face, s)
    c.rotate(rot)
    c.translate(-28, 0)
    c.rotate(-1.0 * jump)                                # rear up around the hind feet
    c.translate(28, 0)
    wg = math.sin(t * 26) * 0.5 * wag
    # tail
    c.save()
    c.translate(-40, -60)
    c.rotate(-0.9 + wg)
    c.move_to(0, 0)
    c.curve_to(-6, -20, -4, -38, 6, -48)
    src(c, OUT)
    c.set_line_width(13)
    c.stroke()
    c.move_to(0, 0)
    c.curve_to(-6, -20, -4, -38, 6, -48)
    src(c, C('#ffffff'))
    c.set_line_width(7)
    c.stroke()
    c.restore()
    sit = pose == 'sit'
    legs = [(-28, -34), (24, -34)] if not sit else [(-26, -26), (20, -30)]
    for lx, ly in legs:                                  # legs
        rrect(c, lx - 8, ly, 16, -ly, 6)
        fs(c, C('#ffffff'), 4)
    if sit:
        ell(c, -10, -56, 42, 34)
    else:
        ell(c, 0, -56, 48, 28)                          # body
    fs(c, C('#ffffff'), 5)
    ell(c, -14, -64, 18, 13)
    fs(c, C('#b8742e'), 3)
    hx, hy = 36, -96 if not sit else -104
    ell(c, hx, hy, 32, 29)                               # head
    fs(c, C('#ffffff'), 5)
    c.save()                                             # floppy brown ears
    for ex, rr in ((hx - 22, 0.5 + 0.25 * wg), (hx + 14, -0.3)):
        c.save()
        c.translate(ex, hy - 20)
        c.rotate(rr)
        ell(c, 0, 14, 11, 19)
        fs(c, C('#9c5a22'), 4)
        c.restore()
    c.restore()
    ell(c, hx - 4, hy - 6, 14, 12)                       # brown eye patch
    src(c, C('#c98a45'))
    c.fill()
    ell(c, hx + 22, hy + 10, 20, 13)                     # snout
    fs(c, C('#ffffff'), 4)
    if m > 0.05:                                         # open mouth + tongue
        ell(c, hx + 22, hy + 22, 12, 6 + 10 * m)
        fs(c, C('#6b1f1f'), 3)
        ell(c, hx + 22, hy + 26 + 6 * m, 7, 5 + 3 * m)
        src(c, C('#ff7f9a'))
        c.fill()
    ell(c, hx + 38, hy + 4, 7, 6)                        # nose
    src(c, OUT)
    c.fill()
    ell(c, hx - 2, hy - 6, 7, 8)                         # big eye
    fs(c, C('#ffffff'), 3)
    ell(c, hx, hy - 5, 4, 5)
    src(c, OUT)
    c.fill()
    if carry == 'key':                                   # golden key in the mouth
        c.save()
        c.translate(hx + 26, hy + 22)
        rrect(c, -6, -6, 80, 14, 5)
        fs(c, C('#f2c230'), 4)
        ell(c, -14, 1, 18, 18)
        fs(c, C('#f2c230'), 4)
        ell(c, -14, 1, 7, 7)
        src(c, OUT)
        c.fill()
        for kx_ in (52, 66):
            c.rectangle(kx_, 8, 8, 14)
            src(c, C('#f2c230'))
            c.fill_preserve()
            src(c, OUT)
            c.set_line_width(3)
            c.stroke()
        c.restore()
    elif carry is not None:                              # application folder in the mouth
        c.save()
        c.translate(hx + 28, hy + 26)
        c.rotate(0.15)
        rrect(c, -30, -8, 70, 54, 4)
        fs(c, C(carry), 4)
        rrect(c, -22, 4, 54, 12, 2)
        src(c, C('#ffffff', 0.9))
        c.fill()
        c.restore()
    if shades is not None:                               # deal-with-it pixel sunglasses
        oy = -(1 - shades) * 650
        c.save()
        c.translate(hx + 6, hy - 6 + oy)
        c.rectangle(-46, -8, 92, 10)
        for lx in (-40, 6):
            c.rectangle(lx, -2, 34, 16)
            c.rectangle(lx + 6, 14, 22, 6)
        src(c, OUT)
        c.fill()
        for lx in (-36, 10):
            c.rectangle(lx, 2, 6, 6)
            src(c, C('#ffffff'))
            c.fill()
        c.restore()
    if plaster:                                          # crossed plaster on the head
        for a in (0.6, -0.6):
            c.save()
            c.translate(hx - 8, hy - 26)
            c.rotate(a)
            rrect(c, -18, -6, 36, 12, 3)
            fs(c, C('#f2c9a0'), 3)
            c.restore()
    c.restore()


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
TOI_X = KX - 150      # toilet of the 3-in-1 corner
BED_X0, BED_X1 = KX - 270, KX - 10
FDOOR_X, FDOOR_W = FX + 425, 180
WIN2 = (FX + 255, -800, 140, 165)    # x, y, w, h of the small sky window


def flat(ctx, t, door_k=0.0):
    x0, x1 = FX - 1200, FX + 900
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
    # second little window (sky) – the dog gets thrown through it
    w2x, w2y, w2w, w2h = WIN2
    rrect(ctx, w2x - 12, w2y - 12, w2w + 24, w2h + 24, 6)
    fs(ctx, C('#f7f3ea'), 5)
    ctx.rectangle(w2x, w2y, w2w, w2h)
    src(ctx, C('#8fd3ff'))
    ctx.fill()
    ell(ctx, w2x + 40, w2y + 50, 30, 14)
    src(ctx, C('#ffffff', 0.9))
    ctx.fill()
    if t < CRASH:
        ctx.move_to(w2x + 25, w2y + w2h - 30)
        ctx.line_to(w2x + 70, w2y + 30)
        src(ctx, (1, 1, 1, 0.75))
        ctx.set_line_width(7)
        ctx.stroke()
    else:   # dog-shaped hole + cracks
        cx, cy = w2x + w2w / 2, w2y + w2h / 2
        ctx.save()
        ctx.translate(cx, cy)
        ctx.rotate(-0.5)
        ell(ctx, 0, 0, 42, 24)
        ell(ctx, 34, -16, 22, 20)
        ctx.new_sub_path()
        ell(ctx, -40, -10, 8, 18)
        src(ctx, C('#3f86c4'))
        ctx.fill()
        ctx.restore()
        for k in range(9):
            a = k * TAU / 9 + 0.3
            ctx.move_to(cx + 40 * math.cos(a), cy + 30 * math.sin(a))
            ctx.line_to(cx + 95 * math.cos(a), cy + 95 * math.sin(a))
        src(ctx, (1, 1, 1, 0.9))
        ctx.set_line_width(3)
        ctx.stroke()
    rrect(ctx, w2x - 12, w2y - 12, w2w + 24, w2h + 24, 6)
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
    # v5: the "3-room" corner – toilet, bed lying on toilet + stove, pillow next to the hotplates
    tx = TOI_X
    ctx.save()
    ctx.rectangle(tx - 74, -360, 148, 360)             # tiled pre-wall (the bed rests on it)
    src(ctx, C('#dde9ef'))
    ctx.fill()
    src(ctx, C('#b4c8d2'))
    ctx.set_line_width(3)
    for k in range(1, 4):
        ctx.move_to(tx - 74 + k * 37, -360)
        ctx.line_to(tx - 74 + k * 37, 0)
    for k in range(1, 8):
        ctx.move_to(tx - 74, -360 + k * 45)
        ctx.line_to(tx + 74, -360 + k * 45)
    ctx.stroke()
    ctx.rectangle(tx - 74, -360, 148, 360)
    src(ctx, OUT)
    ctx.set_line_width(5)
    ctx.stroke()
    rrect(ctx, tx - 36, -350, 72, 46, 6)               # wall flush plate, two buttons
    fs(ctx, C('#ffffff'), 4)
    for bx_, bw_ in ((tx - 28, 30), (tx + 4, 24)):
        rrect(ctx, bx_, -342, bw_, 30, 5)
        fs(ctx, C('#e3e8ec'), 3)
    ell(ctx, tx, -250, 56, 50)                         # lid, flipped up against the wall
    fs(ctx, C('#ecece6'), 5)
    ell(ctx, tx, -250, 36, 31)
    fs(ctx, C('#f9f9f6'), 3)
    ell(ctx, tx, -12, 60, 8)                           # shadow on the floor – it hangs freely
    src(ctx, (0, 0, 0, 0.18))
    ctx.fill()
    ctx.new_path()                                     # wall-hung bowl, gap to the floor
    ctx.move_to(tx - 74, -200)
    ctx.line_to(tx + 74, -200)
    ctx.curve_to(tx + 70, -150, tx + 40, -112, tx, -112)
    ctx.curve_to(tx - 40, -112, tx - 74, -140, tx - 74, -150)
    ctx.close_path()
    fs(ctx, C('#f7f7f4'), 5)
    rrect(ctx, tx - 78, -214, 156, 22, 10)            # seat
    fs(ctx, C('#e8e8e2'), 4)
    ell(ctx, tx, -205, 52, 7)                          # dark bowl opening
    src(ctx, C('#9fb4c4'))
    ctx.fill()
    # toilet brush in its holder
    bx = tx + 98
    ctx.move_to(bx, -60)
    ctx.line_to(bx + 6, -150)
    src(ctx, OUT)
    ctx.set_line_width(9)
    ctx.stroke()
    ctx.move_to(bx, -60)
    ctx.line_to(bx + 6, -150)
    src(ctx, C('#3d7dd8'))
    ctx.set_line_width(5)
    ctx.stroke()
    ell(ctx, bx + 7, -152, 8, 8)
    fs(ctx, C('#3d7dd8'), 3)
    rrect(ctx, bx - 24, -70, 48, 70, 8)
    fs(ctx, C('#f7f7f4'), 4)
    # toilet roll on the wall
    rrect(ctx, tx - 175, -330, 26, 60, 4)
    fs(ctx, C('#b9c3cc'), 3)
    ell(ctx, tx - 135, -300, 26, 30)
    fs(ctx, C('#ffffff'), 4)
    # bed lying across cistern + stove: wooden frame, fat quilt, big pillow right at the hotplate
    m0, m1 = BED_X0, BED_X1
    rrect(ctx, m0 - 30, -560, 34, 200, 8)                 # footboard
    fs(ctx, C('#a8743f'), 5)
    rrect(ctx, m0, -400, m1 - m0, 46, 8)                  # frame
    fs(ctx, C('#b98048'), 5)
    rrect(ctx, m0 + 4, -470, m1 - m0 - 8, 76, 18)         # mattress
    fs(ctx, C('#eaf1fb'), 5)
    ctx.new_path()                                         # puffy quilt
    ctx.move_to(m0 + 2, -440)
    n = 4
    qw = (m1 - m0) * 0.68
    for k in range(n):
        x0 = m0 + 2 + k * qw / n
        ctx.curve_to(x0 + qw / n * 0.2, -520, x0 + qw / n * 0.8, -520, x0 + qw / n, -470)
    ctx.line_to(m0 + 2 + qw, -398)
    ctx.line_to(m0 + 2, -398)
    ctx.close_path()
    fs(ctx, C('#d6453d'), 5)
    for k in range(5):
        ell(ctx, m0 + 30 + k * 40, -446, 8, 8)
        src(ctx, C('#ffffff', 0.8))
        ctx.fill()
    rrect(ctx, m1 - 120, -530, 112, 66, 26)               # pillow
    fs(ctx, C('#ffffff'), 5)
    ctx.move_to(m1 - 92, -498)
    ctx.curve_to(m1 - 70, -510, m1 - 50, -486, m1 - 30, -500)
    src(ctx, C('#d0d6e0'))
    ctx.set_line_width(4)
    ctx.stroke()
    # shower head right above the bed – drips onto the pillow
    hx = m1 - 60
    ctx.move_to(hx - 46, CEIL)
    ctx.line_to(hx - 46, -742)
    ctx.line_to(hx - 14, -742)
    src(ctx, C('#8a959f'))
    ctx.set_line_width(10)
    ctx.stroke()
    ell(ctx, hx - 46, -820, 14, 14)                       # valve
    fs(ctx, C('#c4231d'), 3)
    poly(ctx, [(hx - 20, -756), (hx + 30, -756), (hx + 46, -716), (hx - 36, -716)])
    fs(ctx, C('#b9c3cc'), 4)
    for k in range(4):
        ph = (t * 1.6 + k * 0.27) % 1.0
        dy = -712 + ph * ph * 190
        dxp = hx - 20 + k * 16
        ctx.new_path()
        ctx.move_to(dxp, dy - 12)
        ctx.curve_to(dxp + 7, dy, dxp + 6, dy + 8, dxp, dy + 8)
        ctx.curve_to(dxp - 6, dy + 8, dxp - 7, dy, dxp, dy - 12)
        fs(ctx, C('#7fd0ff'), 2)
    ell(ctx, m1 - 64, -500, 34, 12)                       # wet spot on the pillow
    src(ctx, C('#7fd0ff', 0.6))
    ctx.fill()
    # frying pan with an egg on the hotplate, right next to the pillow
    px = KX + 60
    ell(ctx, px, -376, 46, 14)
    fs(ctx, C('#2e2e30'), 4)
    rrect(ctx, px - 110, -382, 66, 12, 5)
    fs(ctx, C('#2e2e30'), 3)
    ell(ctx, px, -382, 22, 8)
    fs(ctx, C('#ffffff'), 3)
    ell(ctx, px + 3, -384, 8, 5)
    fs(ctx, C('#ffc21a'), 2)
    ctx.restore()

    # shower right next to the stove: blue tiles, curtain rod
    sx = SX
    ctx.rectangle(sx, -900, 170, 860)
    src(ctx, C('#cfe8f5'))
    ctx.fill()
    src(ctx, C('#9fc3d6'))
    ctx.set_line_width(3)
    for k in range(1, 4):
        ctx.move_to(sx + k * 170 / 4, -900)
        ctx.line_to(sx + k * 170 / 4, -40)
    for k in range(1, 16):
        ctx.move_to(sx, -900 + k * 860 / 16)
        ctx.line_to(sx + 170, -900 + k * 860 / 16)
    ctx.stroke()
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
    if BERG <= t < KOUT:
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



def shower_glass(ctx, t=0.0):
    """In front of the Ganove: running water from the head (splashing off his cap), curtain bunched right."""
    ctx.save()
    for k in range(7):
        x = SX + 86 + (k - 3) * 11
        ph = (t * 3.0 + k * 0.37) % 1.0
        ctx.move_to(x + 32, -856)
        ctx.line_to(x + (k - 3) * 6, -600)
        src(ctx, (0.55, 0.82, 1.0, 0.55))
        ctx.set_line_width(4)
        ctx.stroke()
        ell(ctx, lerp(x + 32, x + (k - 3) * 6, ph), -856 + ph * 256, 4, 9)
        src(ctx, (1, 1, 1, 0.8))
        ctx.fill()
    for k in range(6):   # splashes on the cap
        a = math.pi + (k + 0.5) * math.pi / 6
        r = 30 + 18 * ((t * 4 + k * 0.3) % 1)
        ell(ctx, SX + 86 + r * 1.8 * math.cos(a), -600 + r * math.sin(a), 5, 5)
        src(ctx, C('#9fe0ff', 0.9))
        ctx.fill()
    ctx.restore()
    rrect(ctx, SX - 10, -912, 190, 14, 6)                 # curtain rod
    fs(ctx, C('#b9c3cc'), 4)
    xs = [SX + 128 + k * 9 for k in range(6)]
    for k, x in enumerate(xs):                            # bunched curtain with ducks
        poly(ctx, [(x - 6, -900), (x + 6, -900), (x + 8 + 4 * math.sin(t * 2 + k), -60), (x - 8, -60)])
        fs(ctx, C('#ffe14d') if k % 2 else C('#ffd23a'), 3)
    for yy in (-760, -520, -280):
        ell(ctx, SX + 150, yy, 12, 9)
        fs(ctx, C('#ff9a1a'), 2)
    # thin glass panel
    ctx.rectangle(SX, -874, 120, 834)
    src(ctx, (0.75, 0.9, 1.0, 0.18))
    ctx.fill()
    ctx.move_to(SX + 30, -820)
    ctx.line_to(SX + 70, -700)
    src(ctx, (1, 1, 1, 0.6))
    ctx.set_line_width(6)
    ctx.stroke()


BACK = [(FX - 165, 3), (FX + 315, 6)]
MUM_X = FX - 75
MUTTER = person_style(71, hair_style='long', hair=C('#d9a441'), top=C('#e36fa5'), top_kind='tshirt',
                      bottom=C('#26446e'), skin=C('#f3c6a5'))
HANG_X = BULB_X


def umbrella():
    def f(c):
        c.move_to(0, 30)
        c.line_to(0, -170)
        src(c, OUT)
        c.set_line_width(7)
        c.stroke()
        c.new_path()
        c.arc(-12, 30, 12, 0, math.pi)
        src(c, OUT)
        c.set_line_width(6)
        c.stroke()
        c.new_path()
        c.move_to(-95, -150)
        c.curve_to(-90, -240, 90, -240, 95, -150)
        for k in range(4):                       # scalloped rim
            x0 = 95 - k * 47.5
            c.curve_to(x0 - 10, -168, x0 - 38, -168, x0 - 47.5, -150)
        c.close_path()
        fs(c, C('#3d7dd8'), 5)
        for k in (-1, 1):
            c.move_to(0, -220)
            c.curve_to(k * 20, -200, k * 40, -170, k * 47, -152)
        src(c, OUT)
        c.set_line_width(3)
        c.stroke()
    return upright(f)


def oma(c, t, raise_k=0.0, look=(0.6, 0)):
    """Oma sitting on the (wall-hung) WC under the dripping shower head – umbrella in one hand, cake on her
    lap. When she bids she jumps up, cake high – and flushes with her bum."""
    seat = -236 - 70 * raise_k
    T.seated(c, OMA, TOI_X, seat, s=0.84, face=1, legs_fwd=170,
             expr='shout' if mouth('oma', t) > 0.15 else 'smug', mouth=mouth('oma', t), look=look,
             blink=blink(t, 2.2), arm_f=(lerp(30, 140, raise_k), lerp(50, 4, raise_k)), hold_f=cake(),
             arm_b=(150, 15), hold_b=umbrella())
    if raise_k < 0.5:                             # bowl rim in front of her hips – she really sits on the WC
        c.new_path()
        c.move_to(TOI_X - 74, -214)
        c.line_to(TOI_X + 74, -214)
        c.curve_to(TOI_X + 70, -160, TOI_X + 40, -112, TOI_X, -112)
        c.curve_to(TOI_X - 40, -112, TOI_X - 74, -140, TOI_X - 74, -160)
        c.close_path()
        fs(c, C('#f7f7f4'), 5)
        rrect(c, TOI_X - 80, -226, 160, 20, 9)
        fs(c, C('#e8e8e2'), 4)
    if raise_k > 0.05:                            # flush! water splashing out of the bowl
        k = clamp((t - O1 - 0.05) / 1.0)
        for i in range(12):
            a = math.pi * (0.15 + 0.7 * i / 11)
            r = 40 + 160 * k
            ell(c, TOI_X - math.cos(a) * r * 0.9, -205 - math.sin(a) * r * (1.2 - k) + 140 * k * k, 10, 14)
            fs(c, C('#4fb8ff', 1 - k), 3)
            c.fill()


def pot_guy(c, t):
    """Big stew pot on the stove – an applicant hiding in it, breathing through a snorkel."""
    x = KX + 95
    rrect(c, x - 78, -505, 156, 140, 14)
    fs(c, C('#c43a3a'), 5)
    c.save()
    c.rectangle(x - 80, -700, 160, 200)
    c.clip()
    ell(c, x, -530, 46, 44)
    fs(c, C('#e0b08a'), 4)
    ell(c, x, -562, 48, 20)
    fs(c, C('#3a2a1a'), 4)
    for ex in (-16, 16):
        ell(c, x + ex, -538, 10, 11)
        fs(c, C('#ffffff'), 3)
        ell(c, x + ex + 3 * math.sin(t * 2), -537, 4, 5)
        src(c, OUT)
        c.fill()
    c.restore()
    rrect(c, x - 90, -515, 180, 22, 8)            # rim
    fs(c, C('#a12f2f'), 4)
    c.move_to(x + 30, -500)                       # snorkel
    c.line_to(x + 30, -620)
    c.curve_to(x + 30, -640, x + 44, -650, x + 52, -640)
    src(c, OUT)
    c.set_line_width(16)
    c.stroke()
    c.move_to(x + 30, -500)
    c.line_to(x + 30, -620)
    c.curve_to(x + 30, -640, x + 44, -650, x + 52, -640)
    src(c, C('#ff9a1a'))
    c.set_line_width(9)
    c.stroke()
    for k in range(3):                            # bubbles
        ph = (t * 0.9 + k * 0.33) % 1
        ell(c, x - 30 + 25 * k, -515 - ph * 60, 6 + 4 * ph, 6 + 4 * ph)
        src(c, C('#ffffff', 0.8 * (1 - ph)))
        c.fill()


def ganove(c, t, raise_k=0.0, look=(0.6, 0)):
    figure(c, GANOVE, SX + 85, -42, 0.9, face=1, expr='smug' if mouth('ganove', t) < 0.15 else 'shout',
           mouth=mouth('ganove', t), look=look, blink=blink(t, 3.1),
           arm_f=(lerp(30, 160, raise_k), lerp(40, 10, raise_k)), hold_f=cash(raise_k), arm_b=(5, 15))
    shower_glass(c, t)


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


def baby():
    def f(c):
        ell(c, 0, -70, 46, 62)
        fs(c, C('#a9d4f5'), 5)
        ell(c, 0, -128, 30, 28)
        fs(c, C('#f6cfae'), 4)
        for dx in (-10, 10):            # sleeping eyes
            c.move_to(dx - 6, -130)
            c.curve_to(dx - 3, -125, dx + 3, -125, dx + 6, -130)
        src(c, OUT)
        c.set_line_width(3)
        c.stroke()
        ell(c, 0, -114, 8, 6)           # pacifier
        fs(c, C('#ff7fae'), 3)
        c.move_to(-34, -60)
        c.line_to(34, -60)
        src(c, C('#ffffff'))
        c.set_line_width(5)
        c.stroke()
    return upright(f)


def mother(c, t, raise_k=0.0, look=(0.6, 0)):
    """Young mother in the back row; lifts her baby high – later gets thrown out."""
    f = clamp((t - RAUS - 0.12) / 0.4)
    if f >= 1:
        return
    m = mouth('mutter', t)
    c.save()
    if f > 0:
        e = f * f
        c.translate(lerp(0, 1300, e), -260 * math.sin(math.pi * min(1, f * 1.2)))
        c.translate(MUM_X, -200)
        c.rotate(-f * 5.5)
        c.translate(-MUM_X, 200)
    figure(c, MUTTER, MUM_X, -30, 0.88, face=1, expr='panic' if f > 0 else ('shout' if m > 0.15 else 'nervous'),
           mouth=m, look=look, blink=blink(t, 2.7), arm_f=(lerp(30, 168, raise_k), lerp(60, 8, raise_k)),
           hold_f=baby(), arm_b=(lerp(8, 140, raise_k), 25), hand_b='open' if raise_k > 0.5 else None,
           sweat=0.5 * raise_k, bob=False)
    c.restore()


def crowd(c, t, look_right=0.0, bid=None, mum=True):
    """Everyone crammed into the 18 m²: back row, the hanger, Oma on the stove, the Ganove in the shower."""
    lk = lerp(-0.3, 0.9, look_right)
    if mum:
        mother(c, t, look=(lk, -0.1))
    for i, (x, si) in enumerate(BACK):
        figure(c, APPL[si], x, -30, 0.88, face=1 if i < 1 else -1,
               expr='shock' if look_right > 0.5 else ['bored', 'bored'][i],
               look=(lk if i < 1 else -lk, -0.1), blink=blink(t, 1.3 + i), arm_f=(25, 40),
               hold_f=folder(FOLDER_COLS[(i * 3) % 8]), arm_b=(6, 16), lean=2 * math.sin(t * 1.3 + i))
    hanger(c, t)
    pot_guy(c, t)
    ganove(c, t, raise_k=bid.get('ganove', 0.0) if bid else 0.0, look=(lk, 0))
    oma(c, t, raise_k=bid.get('oma', 0.0) if bid else 0.0, look=(lk, 0))


# ------------------------------------------------------------------ overlay text
TITLE = 'POV: Wohnungsbesichtigung in Deutschland'


TITLE_POV = 'POV:'
TITLE_SUB = 'Wohnungsbesichtigung in Deutschland'
TITLE_YEL = (1.0, 0.90, 0.0)


def hook_text(ctx, t):
    """Screaming-yellow title (compact) during the hook; from the bidding war on a slim one-line bar."""
    k = clamp((t - BIDS + 0.1) / 0.25)
    if k > 0:
        a = k
        ctx.save()
        ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(40)
        lab = 'POV: Wohnungsbesichtigung'
        bw = ctx.text_extents(lab).x_advance + 44
        rrect(ctx, W / 2 - bw / 2, 236, bw, 62, 24)
        src(ctx, (0, 0, 0, 0.6 * a))
        ctx.fill()
        text(ctx, lab, W / 2, 281, 40, (*TITLE_YEL, a), outline=(0, 0, 0, a), ow=8)
        ctx.restore()
    a = clamp(t / 0.12) * (1 - k)
    if a <= 0:
        return
    pop = 1 + 0.22 * math.exp(-t * 8) * math.sin(t * 30)
    ctx.save()
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    sub = 56
    ctx.set_font_size(sub)
    tw = ctx.text_extents('Wohnungsbesichtigung').x_advance
    if tw > 800:
        sub *= 800 / tw
        tw = 800
    bw = tw + 60
    rrect(ctx, W / 2 - bw / 2, 236, bw, 204, 28)
    src(ctx, (0, 0, 0, 0.72 * a))
    ctx.fill()
    ctx.save()
    ctx.translate(W / 2, 310)
    ctx.scale(pop, pop)
    text(ctx, TITLE_POV, 0, 0, 80, (*TITLE_YEL, a), outline=(0, 0, 0, a), ow=15)
    ctx.restore()
    text(ctx, 'Wohnungsbesichtigung', W / 2, 372, sub, (*TITLE_YEL, a), outline=(0, 0, 0, a), ow=13)
    text(ctx, 'in Deutschland', W / 2, 426, sub, (*TITLE_YEL, a), outline=(0, 0, 0, a), ow=13)
    ctx.restore()


def hud_pill(ctx, x, y, w, label, a=0.85, col=(1, 1, 1)):
    rrect(ctx, x, y, w, 76, 38)
    src(ctx, (0, 0, 0, 0.55))
    ctx.fill()
    text(ctx, label, x + w / 2, y + 54, 44, (col[0], col[1], col[2], a), outline=(0, 0, 0, a * 0.7), ow=8)


def bubble(ctx, cam, wx, wy, label, k, col='#ffe14d', size=54):
    """Price shout bubble above a bidder (screen space, kept inside the safe area)."""
    if k <= 0.01:
        return
    sx, sy = cam.to_screen(wx, wy)
    s = back_out(clamp(k), 2.6)
    ctx.save()
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    tw = ctx.text_extents(label).x_advance
    bw = tw + 56
    sx = clamp(sx, SAFE_X0 + bw / 2 + 6, SAFE_X1 - bw / 2 - 6)
    sy = clamp(sy, SAFE_Y0 + 370, SAFE_Y1 - 300)
    ctx.translate(sx, sy)
    ctx.scale(s, s)
    ctx.rotate(-0.05)
    ctx.new_path()
    poly(ctx, [(-bw / 2, -50), (bw / 2, -50), (bw / 2, 40), (24, 40), (0, 76), (-12, 40), (-bw / 2, 40)])
    fs(ctx, C(col), 6)
    text(ctx, label, 0, 15, size, C('#1d1d1d'))
    ctx.restore()


# ------------------------------------------------------------------ shots
WIDE = (FX + 80, -490, 0.78)


def door_wipe(ctx, t):
    """POV: the flat door swings open in the first 0.22 s."""
    k = eo(clamp(t / 0.22))
    if k >= 1:
        return
    w = W * (1 - k)
    ctx.save()
    ctx.rectangle(W - w, 0, w, H)
    src(ctx, C('#c9a77a'))
    ctx.fill()
    rrect(ctx, W - w + w * 0.15, 330, w * 0.7, 560, 18)
    fs(ctx, C('#b8956a'), 8)
    rrect(ctx, W - w + w * 0.15, 1000, w * 0.7, 500, 18)
    fs(ctx, C('#b8956a'), 8)
    ell(ctx, W - w + w * 0.12, 960, 24, 24)
    fs(ctx, C('#d8b443'), 5)
    ctx.restore()


# ------------------------------------------------------------------ Treppenhaus (POV intro + ending)
HX = 9000
HDOOR_W, HDOOR_H = 330, 660


def phone():
    def f(c):
        rrect(c, -26, -96, 52, 92, 8)
        fs(c, C('#202226'), 4)
        rrect(c, -20, -88, 40, 74, 4)
        src(c, C('#9fd6ff'))
        c.fill()
    return upright(f)


TICKET_X = HX + 1060
QUEUE = [(HX + 250, 3, 'bored'), (HX + 395, 8, 'nervous'), (HX + 685, 9, 'nervous')]
CAMP_X = HX + 540


def thermos():
    def f(c):
        rrect(c, -16, -70, 32, 74, 6)
        fs(c, C('#2fae5a'), 4)
        rrect(c, -18, -84, 36, 18, 5)
        fs(c, C('#555555'), 3)
    return upright(f)


def camper(c, t):
    """Camping in the queue: tent, folding chair, sleeping bag, thermos – sign 'TAG 14'."""
    x = CAMP_X
    poly(c, [(x - 150, 0), (x - 10, -330), (x + 130, 0)])       # tent behind
    fs(c, C('#ff8a1e'), 5)
    poly(c, [(x - 40, 0), (x - 10, -200), (x + 20, 0)])
    fs(c, C('#3a2a1a'), 4)
    c.move_to(x + 95, 0)                                         # sign on a stick
    c.line_to(x + 95, -690)
    src(c, OUT)
    c.set_line_width(9)
    c.stroke()
    c.move_to(x + 95, 0)
    c.line_to(x + 95, -690)
    src(c, C('#b98048'))
    c.set_line_width(5)
    c.stroke()
    rrect(c, x + 20, -780, 150, 92, 6)
    fs(c, C('#d9b98a'), 4)
    text(c, 'TAG 14', x + 95, -720, 40, C('#1d1d1d'))
    for sx in (-1, 1):                                           # folding chair
        c.move_to(x - 60, 0)
        c.line_to(x + 40, -160)
        c.move_to(x + 40, 0)
        c.line_to(x - 60, -160)
    src(c, C('#555555'))
    c.set_line_width(7)
    c.stroke()
    rrect(c, x - 70, -170, 120, 22, 6)
    fs(c, C('#3d7dd8'), 4)
    T.seated(c, APPL[5], x - 10, -160, s=0.9, face=-1, legs_fwd=110, expr='bored', look=(0.4, 0.1),
             blink=blink(t, 0.4), arm_f=(55, 60), hold_f=thermos(), arm_b=(8, 18))
    c.new_path()                                                 # sleeping bag over the legs
    c.move_to(x + 20, -190)
    c.curve_to(x - 60, -200, x - 140, -140, x - 130, 0)
    c.line_to(x - 60, 0)
    c.curve_to(x - 60, -80, x - 20, -120, x + 30, -130)
    c.close_path()
    fs(c, C('#2f6f4a'), 5)
SKEL_X = HX + 830
KEV_Q = HX + 975


def skeleton(c, t, x, s=0.95, jaw=0.0):
    """Skeleton with cobwebs still waiting in the queue – 'Bewerbung 2019'."""
    c.save()
    c.translate(x, 0)
    c.scale(-s, s)                      # faces left (towards the door)

    def bone(pts, w=16):
        c.new_path()
        c.move_to(*pts[0])
        for q in pts[1:]:
            c.line_to(*q)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        src(c, OUT)
        c.set_line_width(w)
        c.stroke_preserve()
        src(c, C('#f4f1e6'))
        c.set_line_width(w - 7)
        c.stroke()
    for sx in (-1, 1):                                   # legs + feet
        bone([(sx * 22, -300), (sx * 26, -160), (sx * 28, -26)])
        ell(c, sx * 28 + 14, -14, 24, 11)
        fs(c, C('#f4f1e6'), 4)
    ell(c, 0, -305, 50, 26)                              # pelvis
    fs(c, C('#f4f1e6'), 5)
    bone([(0, -310), (0, -478)], 14)                     # spine
    for k in range(4):                                   # ribs
        y = -448 + k * 26
        w = 56 - k * 6
        c.new_path()
        c.move_to(-w, y + 14)
        c.curve_to(-w, y - 8, w, y - 8, w, y + 14)
        src(c, OUT)
        c.set_line_width(11)
        c.stroke_preserve()
        src(c, C('#f4f1e6'))
        c.set_line_width(5)
        c.stroke()
    bone([(-58, -474), (58, -474)], 14)                  # shoulders
    bone([(-58, -474), (-66, -380), (-60, -290)], 13)    # back arm hanging
    # dusty folder 'Bewerbung 2019' held in front
    c.save()
    c.translate(70, -330)
    c.rotate(0.08)
    rrect(c, -10, -62, 120, 150, 6)
    fs(c, C('#a9a08c'), 4)
    c.scale(-1, 1)                                       # keep the text readable
    text(c, 'BEWERBUNG', -50, -14, 17, C('#3a3328'))
    text(c, '2019', -50, 28, 34, C('#3a3328'))
    c.restore()
    bone([(58, -474), (92, -392), (70, -332)], 13)       # front arm holding it
    # skull
    ell(c, 0, -548, 50, 54)
    fs(c, C('#f4f1e6'), 5)
    c.save()
    c.translate(0, 10 * jaw)
    rrect(c, -30, -510, 60, 30, 8)                       # jaw
    fs(c, C('#f4f1e6'), 4)
    for k in range(5):
        c.move_to(-20 + k * 10, -510)
        c.line_to(-20 + k * 10, -494)
    src(c, OUT)
    c.set_line_width(3)
    c.stroke()
    c.restore()
    for ex in (-20, 20):                                 # eye sockets
        ell(c, ex, -556, 14, 16)
        src(c, OUT)
        c.fill()
    poly(c, [(0, -536), (-7, -522), (7, -522)])
    src(c, OUT)
    c.fill()
    # cobwebs: skull <-> shoulder, arm <-> ribs
    c.save()
    src(c, (0.75, 0.75, 0.75, 0.85))
    c.set_line_width(2)
    for (ax, ay), (bx, by), (ox, oy) in (((-44, -520), (-58, -474), (-90, -520)),
                                          ((58, -474), (92, -392), (40, -400))):
        for k in range(1, 4):
            f = k / 4
            c.move_to(lerp(ax, ox, f), lerp(ay, oy, f))
            c.line_to(lerp(bx, ox, f), lerp(by, oy, f))
        for q in ((ax, ay), (bx, by)):
            c.move_to(ox, oy)
            c.line_to(*q)
    c.stroke()
    c.restore()
    # spider dangling from the skull
    sy = -470 + 30 * math.sin(t * 2.2)
    c.move_to(30, -590)
    c.line_to(30, sy)
    src(c, (0.3, 0.3, 0.3, 0.8))
    c.set_line_width(2)
    c.stroke()
    ell(c, 30, sy + 8, 9, 9)
    src(c, OUT)
    c.fill()
    for k in range(4):
        for sx in (-1, 1):
            c.move_to(30, sy + 8)
            c.line_to(30 + sx * 16, sy + k * 5)
    c.set_line_width(2)
    c.stroke()
    c.restore()


def ticket():
    def f(c):
        rrect(c, -30, -84, 60, 84, 4)
        fs(c, C('#fffdf3'), 3)
        text(c, 'Nr.', 0, -56, 18, C('#555555'))
        text(c, '347', 0, -20, 28, C('#1a1a1a'))
    return upright(f)


def ticket_machine(ctx, t, pulled=False):
    x, y = TICKET_X, -470
    rrect(ctx, x - 120, y - 120, 240, 64, 8)
    fs(ctx, C('#ffffff'), 4)
    text(ctx, 'BITTE NUMMER', x, y - 92, 26, C('#c4231d'))
    text(ctx, 'ZIEHEN', x, y - 64, 26, C('#c4231d'))
    rrect(ctx, x - 60, y - 40, 120, 170, 12)
    fs(ctx, C('#d6302b'), 5)
    rrect(ctx, x - 44, y - 24, 88, 46, 6)
    fs(ctx, C('#1a1a1a'), 3)
    text(ctx, '0012', x, y + 10, 30, C('#ff5a3c'))
    ctx.rectangle(x - 30, y + 60, 60, 8)
    src(ctx, C('#2a2a2a'))
    ctx.fill()
    if not pulled:   # the ticket hanging out
        rrect(ctx, x - 34, y + 66, 68, 92, 4)
        fs(ctx, C('#fffdf3'), 3)
        text(ctx, 'Nr.', x, y + 96, 20, C('#555555'))
        text(ctx, '347', x, y + 136, 32, C('#1a1a1a'))


BELL_X = HX + HDOOR_W / 2 + 40      # bell panel right of the door


def hallway(ctx, t, door_k=0.0, inside=None, pulled=False):
    ctx.rectangle(HX - 2000, -3000, 4000, 3000)
    src(ctx, C('#e3d6b8'))
    ctx.fill()
    ctx.rectangle(HX - 2000, -330, 4000, 330)          # oil-paint dado, typisch Treppenhaus
    src(ctx, C('#9fb38a'))
    ctx.fill()
    ctx.rectangle(HX - 2000, -338, 4000, 10)
    src(ctx, C('#6f8460'))
    ctx.fill()
    ctx.rectangle(HX - 2000, 0, 4000, 1600)            # tiles
    src(ctx, C('#a39382'))
    ctx.fill()
    src(ctx, C('#8d7e6e'))
    ctx.set_line_width(3)
    for k in range(-20, 21):
        ctx.move_to(HX + k * 110, 0)
        ctx.line_to(HX + k * 150, 600)
    for yy in (60, 150, 270):
        ctx.move_to(HX - 2000, yy)
        ctx.line_to(HX + 2000, yy)
    ctx.stroke()
    ctx.rectangle(HX - 2000, -10, 4000, 14)
    src(ctx, C('#6a5a48'))
    ctx.fill()
    # door frame + opening
    x0 = HX - HDOOR_W / 2
    rrect(ctx, x0 - 22, -HDOOR_H - 22, HDOOR_W + 44, HDOOR_H + 22, 6)
    fs(ctx, C('#f4efe4'), 5)
    ctx.rectangle(x0, -HDOOR_H, HDOOR_W, HDOOR_H)
    src(ctx, C('#e9e1cf'))
    ctx.fill()
    if inside is not None and door_k > 0.01:
        ctx.save()
        ctx.rectangle(x0, -HDOOR_H, HDOOR_W, HDOOR_H)
        ctx.clip()
        inside(ctx)
        ctx.restore()
    # door panel (swings inward -> gets narrower)
    pw = HDOOR_W * math.cos(door_k * 1.4)
    if pw > 4:
        rrect(ctx, x0, -HDOOR_H, pw, HDOOR_H, 5)
        fs(ctx, C('#a9744a'), 5)
        sx = pw / HDOOR_W
        for yy, hh in ((-HDOOR_H + 40, 260), (-HDOOR_H + 330, 280)):
            rrect(ctx, x0 + 34 * sx, yy, (HDOOR_W - 68) * sx, hh, 8)
            fs(ctx, C('#966339'), 4)
        if sx > 0.6:   # paper sign taped to the door
            ctx.save()
            ctx.translate(x0, 0)
            ctx.scale(sx, 1)
            rrect(ctx, 22, -HDOOR_H + 70, HDOOR_W - 44, 236, 6)
            fs(ctx, C('#fffdf3'), 4)
            text(ctx, 'BESICHTIGUNG', HDOOR_W / 2, -HDOOR_H + 116, 32, C('#333333'))
            text(ctx, '3-ZIMMER-', HDOOR_W / 2, -HDOOR_H + 170, 46, C('#c4231d'))
            text(ctx, 'WOHNUNG', HDOOR_W / 2, -HDOOR_H + 222, 46, C('#c4231d'))
            text(ctx, 'heute 14:00', HDOOR_W / 2, -HDOOR_H + 280, 30, C('#333333'))
            ctx.restore()
        ell(ctx, x0 + pw - 30, -HDOOR_H * 0.46, 13, 13)
        fs(ctx, C('#d8b443'), 3)
    # doorbell panel with far too many names
    bx = BELL_X
    rrect(ctx, bx, -490, 118, 236, 6)
    fs(ctx, C('#c9ccd1'), 4)
    for k, nm in enumerate(('Müller', 'Müller', 'Schmidt', 'Müller', 'Müller', 'Meier', 'Müller', 'Müller')):
        ctx.rectangle(bx + 8, -480 + k * 28, 84, 22)
        src(ctx, (1, 1, 1, 1))
        ctx.fill()
        text(ctx, nm, bx + 50, -463 + k * 28, 16, C('#333333'))
        ell(ctx, bx + 104, -469 + k * 28, 6, 6)
        src(ctx, C('#7a7a7a'))
        ctx.fill()
    # Hausordnung above the flat door
    hx0, hy0, hw, hh = HX - 240, -965, 480, 200
    rrect(ctx, hx0, hy0, hw, hh, 6)
    fs(ctx, C('#fffdf3'), 5)
    text(ctx, 'HAUSORDNUNG', HX, hy0 + 44, 36, C('#c4231d'))
    for i, line in enumerate(('Ruhezeit: 13–15 & 22–6 Uhr', 'Lachen nur mit Genehmigung', 'Duschen: mittwochs')):
        text(ctx, line, HX, hy0 + 92 + i * 40, 28, C('#222222'))
    # neighbour's door (right, next to the ticket machine) – peeks out during the intro
    nx0 = HX + 1185
    gap = 70 * ss(NB_OPEN, NB_OPEN + 0.15, t) * (1 - ss(NB_SLAM - 0.08, NB_SLAM, t))
    rrect(ctx, nx0 - 14, -654, 220, 654, 5)
    fs(ctx, C('#f4efe4'), 5)
    ctx.rectangle(nx0, -640, 200, 640)
    src(ctx, C('#2a2420'))
    ctx.fill()
    if gap > 1:
        ctx.save()
        ctx.rectangle(nx0, -640, gap, 640)
        ctx.clip()
        hxp, hyp = nx0 + 40, -500
        ell(ctx, hxp, hyp, 46, 52)                       # grumpy pensioner
        fs(ctx, C('#f0c2a0'), 4)
        ell(ctx, hxp - 10, hyp - 44, 40, 16)
        fs(ctx, C('#f4f1ea'), 4)
        for ex in (-14, 14):
            ell(ctx, hxp + ex, hyp - 6, 13, 13)
            fs(ctx, C('#ffffff'), 4)
            ell(ctx, hxp + ex - 4, hyp - 6, 5, 5)
            src(ctx, OUT)
            ctx.fill()
        ctx.move_to(hxp - 30, hyp - 26)
        ctx.line_to(hxp - 4, hyp - 18)
        ctx.move_to(hxp + 30, hyp - 26)
        ctx.line_to(hxp + 4, hyp - 18)
        ctx.move_to(hxp - 12, hyp + 28)
        ctx.line_to(hxp + 12, hyp + 28)
        src(ctx, OUT)
        ctx.set_line_width(5)
        ctx.stroke()
        ctx.restore()
    rrect(ctx, nx0 + gap, -640, 200, 640, 5)
    fs(ctx, C('#8a6a4a'), 5)
    ell(ctx, nx0 + gap + 30, -300, 11, 11)
    fs(ctx, C('#d8b443'), 3)
    ticket_machine(ctx, t, pulled)
    # doormat
    rrect(ctx, HX - 190, 8, 380, 50, 10)
    fs(ctx, C('#7a5a3a'), 4)
    text(ctx, 'WARTELISTE', HX, 46, 30, C('#e8d8b8'))


def door_inside(t, lk=0.0, ly=0.15, mxo=0.0, key=0.0, party=0.0):
    """What you see through the open door: the Makler, applicants squeezed behind him."""
    def f(c):
        c.rectangle(HX - 400, -1200, 800, 1300)
        src(c, C('#e9e1cf'))
        c.fill()
        for i, (dx, si) in enumerate(((-120, 1), (125, 9), (-40, 5), (60, 0))):
            figure(c, APPL[si], HX + dx, -20 - 30 * (i % 2), 0.92, face=1 if dx < 0 else -1, expr='nervous',
                   look=(0.0, 0.2), blink=blink(t, i * 0.6), arm_f=(20, 30), arm_b=(6, 16),
                   lean=6 * math.sin(t * 2 + i))
        if key > 0:
            makler(c, t, HX + 5 + mxo, face=1, expr='grin', look=(0.6, 0.6), arm_f=(lerp(55, 45, key), lerp(35, 0, key)),
                   hold_f=big_key(0.45) if key < 1 else None, hand_f='open' if key >= 1 else None,
                   arm_b=(8, 20), hold_b=clipboard(), party=party)
        else:
            makler(c, t, HX + 5 + mxo, face=1, expr='smug', look=(0.0 + lk, ly), arm_f=(55, 35), hand_f='open',
                   hold_f=None, arm_b=(8, 20), hold_b=clipboard(), party=party)
    return f


def shot_door(F, t):
    """Treppenhaus: the queue (skeleton 'Bewerbung 2019'), Kevin pulls Nr. 347 – pan to the door, ding-dong,
    the Makler grins, a crowd squeezed behind him."""
    door_k = ss(DOOR_OPEN, DOOR_OPEN + 0.4, t)
    push = eo(clamp((t - (DOOR_T - 0.22)) / 0.22))
    pan = ss(PAN0, PAN1, t)
    cam = Cam(lerp(HX + 530, HX + 60, pan), lerp(-330, -420, pan), lerp(0.56, lerp(1.15, 1.5, push), pan))
    pulled = t >= PULL
    F.draw(cam, lambda c: hallway(c, t, door_k, inside=door_inside(t), pulled=pulled))
    look = ss(LOOKSK, LOOKSK + 0.15, t)
    reach = ss(PULL - 0.25, PULL, t) * (1 - ss(PULL + 0.1, PULL + 0.35, t))

    def heroes(c):
        camper(c, t)
        for i, (qx, si, ex) in enumerate(QUEUE):
            figure(c, APPL[si], qx, 0, 0.92, face=-1, expr=ex, look=(0.5, 0.0), blink=blink(t, 0.7 * i + 0.3),
                   arm_f=(25, 40), hold_f=folder(FOLDER_COLS[(i * 3 + 1) % 8]), arm_b=(6, 16),
                   lean=2 * math.sin(t * 1.4 + i))
        skeleton(c, t, SKEL_X, jaw=ss(LOOKSK + 0.2, LOOKSK + 0.3, t) * (1 - ss(LOOKSK + 0.6, LOOKSK + 0.7, t)))
        nbk = NB_OPEN + 0.1 < t < NB_SLAM + 0.25
        kevin(c, t, KEV_Q, face=1 if (look < 0.5 or nbk) else -1,
              expr='nervous' if nbk else ('shock' if look > 0.5 else 'nervous'),
              look=(0.7, -0.1) if look < 0.5 else (0.8, 0.0), sweat=0.8 * look,
              arm_f=(lerp(30, 85, reach), lerp(30, 10, reach)) if look < 0.5 else (40, 60),
              hold_f=ticket() if pulled else None, arm_b=(8, 18),
              squash=1 + 0.06 * look * math.exp(-max(0, t - LOOKSK) * 5))
    F.hero(cam, heroes, ga=0.0)
    nb = clamp((t - NB_OPEN - 0.1) / 0.15) * (t < NB_SLAM + 0.05)
    bubble(F.ctx, cam, HX + 1200, -940, 'PSST! RUHEZEIT!', nb, col='#ffffff', size=40)
    if RING <= t < RING + 0.5:
        sx, sy = 290, 640
        k = back_out(clamp((t - RING) / 0.15))
        text(F.ctx, '♪ DING-DONG', sx, sy, 46 * max(k, 0.01), C('#ffe600'), outline=(0, 0, 0, 1), ow=8)


def email_card(ctx, t):
    k = clamp((t - PING) / 0.18)
    a = 1 - clamp((t - NEXT) / 0.25)
    if k <= 0 or a <= 0:
        return
    s = back_out(k, 2.2)
    x0, y0, w, h = 330, 570, 636, 400
    ctx.save()
    ctx.translate(x0 + w / 2, y0 + h / 2)
    ctx.scale(s, s)
    ctx.translate(-(x0 + w / 2), -(y0 + h / 2))
    rrect(ctx, x0, y0, w, h, 26)
    ctx.set_source_rgba(1, 1, 1, 0.97 * a)
    ctx.fill_preserve()
    ctx.set_source_rgba(0, 0, 0, a)
    ctx.set_line_width(6)
    ctx.stroke()
    rrect(ctx, x0, y0, w, 74, 26)
    ctx.set_source_rgba(0.16, 0.42, 0.85, a)
    ctx.fill()
    text(ctx, '✉  Neue E-Mail', x0 + 30, y0 + 50, 34, (1, 1, 1, a), align=0.0)
    text(ctx, 'Betreff: ABSAGE', x0 + 30, y0 + 128, 40, (0.8, 0.1, 0.1, a), align=0.0)
    for i, line in enumerate(('Leider haben wir uns für', 'einen anderen Bewerber', 'entschieden.')):
        text(ctx, line, x0 + 26, y0 + 188 + i * 52, 40, (0.1, 0.1, 0.1, a), align=0.0)
    text(ctx, 'gesendet vor 0 Sekunden', x0 + 30, y0 + h - 22, 26, (0.45, 0.45, 0.45, a), align=0.0)
    ctx.restore()


def tear_fountains(c, t, x, y, k):
    """Two cartoon tear fountains squirting out of Kevin's eyes."""
    if k <= 0:
        return
    for side in (-1, 1):
        for i in range(6):
            ph = (t * 1.8 + i / 6) % 1.0
            px = x + side * (30 + 300 * ph)
            py = y - 360 * ph + 620 * ph * ph
            ell(c, px, py, 13, 17)
            fs(c, C('#6fc8ff', k), 3)


def shot_out(F, t):
    """Kevin is out, the door slams – instant rejection mail – the dog comforts him … then grabs Kevin's
    spare folder, rings – 'Perfekt.' – the DOG gets the key (ZUSAGE). Kevin on his knees: '…Nein.'
    Deal-with-it shades, the dog struts in, door slams."""
    lt = t - KOUT
    door_k = 1 - ss(KOUT + 0.02, SLAM, t)
    door_k = max(door_k, ss(DOOR2, DOOR2 + 0.4, t) * (1 - ss(DSLAM - 0.12, DSLAM, t)))
    hit = ss(SLAM, SLAM + 0.05, t)
    hit2 = ss(DSLAM, DSLAM + 0.05, t)
    cam = Cam(HX + 60, -380, 0.95)
    cam = cam.shaken(7 * hit * math.exp(-max(0, t - SLAM) * 6) * (t < PING) +
                     8 * hit2 * math.exp(-max(0, t - DSLAM) * 6), t)
    ly = lerp(0.15, 0.7, ss(DOOR2, DOOR2 + 0.3, t))
    keyk = clamp((t - KEYG + 0.5) / 0.3) if t < KEYG + 0.12 else 1.0
    keyk = keyk if t >= KEYG - 0.5 else 0.0
    party = clamp((t - STAMPZ) / 0.1) * (1 - clamp((t - STAMPZ - 1.4) / 0.3))
    F.draw(cam, lambda c: hallway(c, t, door_k, pulled=True,
                                  inside=door_inside(t, lk=0.6, ly=ly, mxo=-30 if t > DOOR2 - 0.2 else 0.0,
                                                     key=keyk, party=party)))
    kx = lerp(HX - 60, HX - 255, back_out(clamp(lt / 0.3)))
    read = ss(PING + 0.05, PING + 0.3, t) * (1 - ss(DOOR2, DOOR2 + 0.3, t))    # drops the phone when the door opens
    sad = ss(PING + 0.7, PING + 0.9, t)
    robbed = ss(SNATCH, SNATCH + 0.15, t)
    has_folder = t < SNATCH + 0.05
    kn = ss(KNEEL, KNEEL + 0.45, t)
    jmp = back_out(clamp((t - DJUMP) / 0.3)) * (1 - ss(SNATCH - 0.1, SNATCH + 0.05, t))
    trot = ss(TROT0, TROT1, t)
    dx = lerp(lerp(HX - 120, HX - 175, back_out(clamp((t - DJUMP) / 0.3))), BELL_X + 55, trot)
    dx = lerp(dx, HX + 125, ss(DOOR2 + 0.1, DOOR2 + 0.5, t))
    dx = lerp(dx, HX - 30, ss(DIN, DIN + 0.5, t))
    hop = max(0.0, math.sin(math.pi * clamp((t - (RING2 - 0.2)) / 0.45)))
    hop2 = max(0.0, math.sin(math.pi * clamp((t - (KEYG - 0.2)) / 0.45)))
    walking = (TROT0 <= t < TROT1) or (DOOR2 + 0.1 <= t < DOOR2 + 0.5) or (DIN <= t < DIN + 0.5)
    has_key = t >= KEYG + 0.05

    def heroes(c):
        if t >= KEYG + 0.05:                     # Kevin's folder dropped on the floor
            rrect(c, HX + 170, -30, 80, 30, 4)
            fs(c, C('#3d7dd8'), 4)
        if kn > 0:
            kevin(c, t, kx, y=110 * kn, face=1, expr='panic', look=(0.3, -0.6 * kn),
                  feet=((-60, -110 * kn), (70, -110 * kn)), head_tilt=-14 * kn,
                  arm_f=(lerp(40, 165, kn), 20), arm_b=(lerp(40, 160, kn), 20), hand_f='open', hand_b='open',
                  sweat=0.0)
            tear_fountains(c, t, kx + 10, -560 + 110 * kn, kn)
        else:
            kevin(c, t, kx, face=1,
                  expr='shock' if (robbed > 0.5 and t < TROT1 + 0.4) or t > PERF2 + 0.3 else
                  ('bored' if sad > 0.5 else ('nervous' if read > 0.5 else 'shock')),
                  look=(0.3 + 0.6 * robbed, 0.6 * read * (1 - robbed) + 0.3 * robbed),
                  arm_f=(lerp(20, 70, read), lerp(30, 95, read)), hold_f=phone() if read > 0.05 else None,
                  arm_b=(lerp(8, 95, robbed * (1 - ss(TROT1, TROT1 + 0.4, t))), 18),
                  hand_b='open' if robbed > 0.5 else None,
                  hold_b=folder('#3d7dd8') if has_folder else None,
                  sweat=0.6 * (1 - sad), lean=-8 * hit * math.exp(-max(0, t - SLAM) * 4),
                  head_tilt=-8 * sad, head_extra=tear(clamp((t - PING - 0.9) / 1.1)) if sad > 0.5 else None)
        if dx > HX - 10 or t < DIN:
            face = -1 if (t < SNATCH + 0.1 or t >= DOOR2 + 0.1) else 1
            h = max(hop, hop2)
            sitting = ((t < DJUMP) or (TROT1 < t < RING2 - 0.2) or (DOOR2 + 0.5 < t < KEYG - 0.2)
                       or (KEYG + 0.3 < t < DIN)) and h <= 0
            dog(c, t, dx, -200 * h, face=face, s=lerp(0.9, 1.15, ss(DOOR2, DOOR2 + 0.5, t)), m=mouth('hund', t),
                wag=1.4 + 1.5 * has_key, plaster=True,
                pose='sit' if sitting else 'stand', jump=0.9 * max(jmp, h),
                carry='key' if has_key else ('#3d7dd8' if t >= SNATCH + 0.05 else None),
                shades=ss(SHADES, SHADES + 0.35, t) if t >= SHADES else None,
                rot=0.08 * math.sin(t * 20) if walking else 0.0)
        if DJUMP + 0.25 <= t < SNATCH:
            hk = back_out(clamp((t - DJUMP - 0.25) / 0.25))
            T.heart(c, HX - 205, -470 - 60 * clamp((t - DJUMP - 0.25) / 1.5), 36 * hk, C('#ff4f8b'))
    F.hero(cam, heroes, ga=0.0)
    email_card(F.ctx, t)
    if RING2 <= t < RING2 + 0.5:
        sx, sy = 750, 640
        k = back_out(clamp((t - RING2) / 0.15))
        text(F.ctx, '♪ DING-DONG', sx, sy, 46 * max(k, 0.01), C('#ffe600'), outline=(0, 0, 0, 1), ow=8)
    if STAMPZ <= t < KNEEL + 1.0:
        stamp(F.ctx, t, STAMPZ, 'ZUSAGE', y=560, col=(0.1, 0.62, 0.22))


def cta(ctx, t):
    """Last 1.9 s: comment prompt + pulsing '+ Folgen' (screen space, inside the safe area)."""
    k = clamp((t - CTA) / 0.2)
    if k <= 0:
        return
    s = back_out(k, 2.0)
    ctx.save()
    ctx.rectangle(0, 0, W, H)
    src(ctx, (0, 0, 0, 0.45 * k))
    ctx.fill()
    ctx.translate(W / 2, 830)
    ctx.scale(s, s)
    rrect(ctx, -400, -200, 800, 330, 30)
    src(ctx, (0.08, 0.07, 0.1, 0.92))
    ctx.fill_preserve()
    src(ctx, C('#ffe600'))
    ctx.set_line_width(6)
    ctx.stroke()
    text(ctx, 'Wie viele waren bei', 0, -120, 50, C('#ffffff'), outline=(0, 0, 0, 1), ow=8)
    text(ctx, 'EURER Besichtigung?', 0, -55, 56, C('#ffe600'), outline=(0, 0, 0, 1), ow=9)
    text(ctx, "Schreib's in die", 0, 25, 44, C('#ffffff'), outline=(0, 0, 0, 1), ow=7)
    text(ctx, 'Kommentare!  \u2193', 0, 80, 44, C('#ffffff'), outline=(0, 0, 0, 1), ow=7)
    ctx.restore()
    # pulsing follow button with an arrow towards TikTok's follow "+" (right side)
    p = 1 + 0.07 * math.sin((t - CTA) * 10)
    ctx.save()
    ctx.translate(540, 1170)
    ctx.scale(s * p, s * p)
    rrect(ctx, -170, -50, 340, 100, 50)
    src(ctx, C('#fe2c55'))
    ctx.fill_preserve()
    src(ctx, C('#ffffff'))
    ctx.set_line_width(5)
    ctx.stroke()
    text(ctx, '+ Folgen', 0, 18, 54, C('#ffffff'))
    ctx.restore()
    ax = 740 + 18 * math.sin((t - CTA) * 10)
    ctx.save()
    ctx.move_to(ax, 1170)
    ctx.line_to(ax + 150, 1170)
    src(ctx, C('#ffffff', k))
    ctx.set_line_width(14)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    poly(ctx, [(ax + 190, 1170), (ax + 140, 1130), (ax + 140, 1210)])
    src(ctx, C('#ffffff', k))
    ctx.fill()
    ctx.restore()


HOOK_CAM = (FX - 385, -400, 1.0)
HOOK_MX = FX - 70


def shot_hook(F, t):
    """'Küche.' – 'Bad.' – 'Schlafzimmer.' – the Makler points at the SAME corner three times."""
    cam = Cam(*HOOK_CAM)
    F.draw(cam, lambda c: flat(c, t))
    F.blur(0.6)
    jab = 0.0
    for w0 in (M7K + 0.06, M7B + 0.07, M7S + 0.07):
        if w0 <= t < w0 + 0.35:
            jab = math.sin((t - w0) / 0.35 * math.pi)
    F.hero(cam, lambda c: makler(c, t, HOOK_MX, face=-1, expr='smug', look=(0.9, 0.15),
                                 arm_f=(84 + 8 * jab, 2), hand_f='point', hold_f=None,
                                 arm_b=(8, 20), hold_b=clipboard(), lean=4 * jab), ga=0.0)
    ctx = F.ctx
    bubble(ctx, cam, KX + 175, -540, 'KÜCHE', clamp((t - M7K - 0.06) / 0.2), col='#ffe14d')
    bubble(ctx, cam, TOI_X - 110, -300, 'BAD', clamp((t - M7B - 0.07) / 0.2), col='#9fe0ff')
    bubble(ctx, cam, BED_X0 + 70, -596, 'SCHLAFZIMMER', clamp((t - M7S - 0.07) / 0.2), col='#ff9fbf', size=44)


REVEAL_CAM = (FX - 100, -470, 0.68)
KEV_IN_X = FX + 430


def shot_reveal(F, t):
    """Cut wide: 30 applicants crammed into 18 m², all staring at Kevin. '18 m². 1.000 € kalt.'"""
    lt = t - REVEAL
    cam = Cam(*REVEAL_CAM)
    kalt = M5B + 2.59
    hit = ss(kalt, kalt + 0.1, t)
    cam = cam.shaken(6 * hit * math.exp(-max(0, t - kalt - 0.1) * 6), t)
    F.draw(cam, lambda c: flat(c, t, door_k=1.0))
    F.blur(0.4)
    stare = ss(0.0, 0.25, lt)
    F.hero(cam, lambda c: (crowd(c, t, look_right=0.8 * stare),
                           makler(c, t, FX + 190, face=1, look=(0.8, -0.1), arm_f=(30, 70)),
                           kevin(c, t, KEV_IN_X, face=-1, expr='shock', look=(0.8, -0.1 - 0.3 * hit),
                                 arm_f=(20, 40), arm_b=(150, 10), hand_b='open', sweat=0.4 + 0.6 * hit,
                                 squash=1 + 0.1 * hit * math.exp(-max(0, t - kalt) * 4))), ga=0.0)
    bubble(F.ctx, cam, FX + 190, -800, '1.000 € KALT', clamp((t - kalt) / 0.2), col='#ffe14d')


def shot_bids(F, t):
    """Bidding war: the Ganove in the shower, then Oma on the WC."""
    cam = Cam(FX - 400, -400, 1.0)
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
    bubble(F.ctx, cam, TOI_X + 330, -930, '2.000 € + KUCHEN!', clamp((t - O1 - 0.15) / 0.25), col='#ff9fbf')


def shot_baby(F, t):
    """'Ich geb Ihnen mein Baby!' – 'Kinder?' … 'RAUS.' – ABGELEHNT."""
    cam = Cam(FX + 60, -380, 1.05)
    F.draw(cam, lambda c: (flat(c, t, door_k=1.0), crowd(c, t, mum=False)))
    F.blur(2.2)
    up = back_out(clamp((t - MU1 - 1.0) / 0.25))
    out = t >= RAUS
    hit = ss(STAMPA, STAMPA + 0.08, t)
    cam = cam.shaken(7 * hit * math.exp(-max(0, t - STAMPA - 0.08) * 6), t)
    look_baby = ss(M8A - 0.1, M8A + 0.1, t)
    F.hero(cam, lambda c: (mother(c, t, raise_k=up, look=(0.7, -0.3 * up)),
                           makler(c, t, FX + 190, face=1 if out else -1,
                                  expr='bored' if not out else 'smug', look=(0.8, lerp(0.0, -0.4, look_baby)),
                                  arm_f=(80, 4) if out else (40, 70), hand_f='point' if out else None,
                                  hold_f=None if out else clipboard(), arm_b=(8, 20),
                                  hold_b=clipboard() if out else None)), ga=0.0)
    if RAUS + 0.1 < t < RAUS + 0.6:
        speed_lines(F.ctx, t)
    stamp(F.ctx, t, STAMPA, 'ABGELEHNT')


def speed_lines(ctx, t):
    ctx.save()
    for k in range(9):
        y = SAFE_Y0 + 200 + k * 95 + 30 * math.sin(t * 40 + k)
        x0 = SAFE_X0 + (k * 97 + t * 3000) % 500
        ctx.move_to(x0, y)
        ctx.line_to(x0 + 240, y)
    src(ctx, (1, 1, 1, 0.7))
    ctx.set_line_width(7)
    ctx.stroke()
    ctx.restore()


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


KEV_IV = FX + 515
POCKET = (KEV_IV - 14, -296)     # Kevin's hoodie pocket (Kevin faces left)


def held_dog(t, s=0.8):
    """The dog dangling by its scruff from the Makler's fist (stays upright)."""
    def f(c):
        c.save()
        c.rotate(0.18 * math.sin(t * 11))
        dog(c, t, -28 * s, 122 * s, face=1, s=s, m=0.25 + 0.25 * math.sin(t * 7), wag=0.3)
        c.restore()
    return upright(f)


def makler_x(t):
    x = lerp(FX + 190, FX + 320, ss(REACH, REACH + 0.35, t))
    return lerp(x, FX + 190, ss(CRASH + 0.25, M2B - 0.1, t))


def makler_hand(x, ang):
    a = math.radians(ang)
    return x + 49 + 194 * math.sin(a), -438 + 194 * math.cos(a)


SPIN_DEG = 770.0      # two spins, released at 150 deg (up-forward)


def pocket_dog(c, t):
    """The dog in Kevin's hoodie pocket: pops out on 'Nein.', barks; the Makler grabs it and throws it out."""
    if t < DOG:
        return
    px, py = POCKET
    if t < GRAB:
        pop = back_out(clamp((t - DOG) / 0.22), 2.4)
        sink = 0.25 * ss(REACH + 0.2, GRAB, t)           # it ducks when the hand comes
        c.save()
        c.rectangle(px - 200, py - 400, 400, 400 + 6)
        c.clip()
        dog(c, t, px + 10, py + 92 - 104 * (pop - sink), face=-1, s=0.82, m=mouth('hund', t), wag=1.0, pose='sit')
        c.restore()
        rrect(c, px - 62, py, 124, 64, 14)               # pocket front
        fs(c, mix(KEVIN['top'], (0, 0, 0, 1), 0.12), 5)
        for dx in (-26, 12):                             # paws on the rim
            ell(c, px + dx, py + 2 + 30 * sink, 12, 9)
            fs(c, C('#ffffff'), 4)
        return
    if t < LAUNCH:
        return                                           # in the Makler's fist
    f = clamp((t - LAUNCH) / (CRASH - LAUNCH))
    w2x, w2y, w2w, w2h = WIN2
    tx, ty = w2x + w2w / 2, w2y + w2h / 2 + 50
    if f >= 1:
        if t < CRASH + 0.3:                              # impact star
            T.sparkle(c, tx, ty - 50, 110 * (1 - (t - CRASH) / 0.3) + 20, 1.0)
        return
    x0, y0 = makler_hand(makler_x(LAUNCH), 100 + SPIN_DEG)
    y0 += 90
    cx, cy = tx + 120, -1150                             # high lob, then down into the window
    x = (1 - f) ** 2 * x0 + 2 * (1 - f) * f * cx + f * f * tx
    y = (1 - f) ** 2 * y0 + 2 * (1 - f) * f * cy + f * f * ty
    dog(c, t, x, y, face=-1, s=lerp(0.8, 0.55, f), m=0.9, wag=2.0, rot=-f * 9.0)


def shot_interview(F, t):
    """Haustiere? – Nein. – *Wuff!* – the Makler grabs the dog: RAUS. (hammer throw through the window) –
    Kinder? – Nein. – Freunde? – …Jetzt nicht mehr. – Perfekt."""
    cam = Cam(FX + 350, -410, 0.95)
    F.draw(cam, lambda c: (flat(c, t, door_k=1.0), crowd(c, t)))
    F.blur(2.2)
    sad = ss(K2C - 0.2, K2C + 0.3, t)
    shake = 0.0
    for a in (K2B + 0.1,):
        if a <= t < a + 0.6:
            shake = math.sin((t - a) * 30) * (1 - (t - a) / 0.6)
    perf = clamp((t - M2D - 0.2) / 0.3)
    caught = ss(DOG + 0.05, DOG + 0.2, t) * (1 - ss(LAUNCH, LAUNCH + 0.1, t))     # Kevin busted
    gone = LAUNCH <= t < M2B - 0.2          # Kevin stares after his dog
    hit = ss(STAMPB, STAMPB + 0.08, t)
    cam = cam.shaken(7 * hit * math.exp(-max(0, t - STAMPB - 0.08) * 6), t)
    mx = makler_x(t)
    moving = (REACH < t < REACH + 0.35) or (CRASH + 0.25 < t < M2B - 0.1)
    party = clamp((t - CRASH) / 0.1) * (1 - clamp((t - CRASH - 1.2) / 0.3))
    # Makler arm: reach -> hold the dog up ("Raus.") -> two spins -> release -> follow-through
    mk = dict(arm_f=(lerp(40, 75, perf), lerp(70, 40, perf)), hold_f=clipboard(back_out(perf)), hold_b=None,
              hand_f=None, expr='grin' if perf > 0 else ('bored' if caught > 0.5 else 'smug'), lean=0.0,
              look=(0.7, 0.3 * caught))
    if REACH <= t < GRAB:
        k = ss(REACH, REACH + 0.3, t)
        mk.update(arm_f=(lerp(40, 43, k), lerp(70, 0, k)), hold_f=None, hold_b=clipboard(), hand_f='open',
                  expr='bored', look=(0.7, 0.6), lean=6 * k)
    elif GRAB <= t < SPIN0:
        k = ss(GRAB, GRAB + 0.25, t)
        mk.update(arm_f=(lerp(43, 100, k), 0), hold_f=held_dog(t), hold_b=clipboard(), expr='bored',
                  look=(0.5, -0.2))
    elif SPIN0 <= t < LAUNCH:
        k = clamp((t - SPIN0) / (LAUNCH - SPIN0))
        mk.update(arm_f=(100 + SPIN_DEG * k * k, 0), hold_f=held_dog(t), hold_b=clipboard(), expr='shout',
                  look=(0.6, -0.4), lean=-6)
    elif LAUNCH <= t < CRASH + 0.5:
        k = ss(LAUNCH, CRASH + 0.5, t)
        mk.update(arm_f=(lerp(150, 40, k), lerp(0, 70, k)), hold_f=None, hold_b=clipboard(), hand_f='open',
                  expr='smug', look=(-0.3, -0.7))
    elif CRASH + 0.5 <= t < M2B:
        mk.update(arm_f=(40, 70), hold_f=clipboard(), expr='smug', look=(0.7, 0.0))
    kev_expr = 'bored' if sad > 0.5 else ('shock' if gone else ('panic' if caught > 0.5 else 'nervous'))
    if gone:
        klook = (0.6, -0.8)
    elif sad > 0.5:
        klook = (0.55, -0.7)            # staring at the broken window
    else:
        klook = (lerp(0.8, 0.4, caught), lerp(-0.1, 0.6, caught))
    F.hero(cam, lambda c: (kevin(c, t, KEV_IV, face=-1, expr=kev_expr, look=klook,
                                 head_tilt=12 * shake - 8 * sad, arm_f=(lerp(10, 60, caught), lerp(20, 60, caught)),
                                 arm_b=(lerp(8, 150, float(gone)), 10), hand_b='open' if gone else None,
                                 lean=-4 * sad, sweat=0.8 * caught,
                                 head_extra=tear(clamp((t - K2C - 0.3) / 1.2)) if sad > 0.5 else None),
                           pocket_dog(c, t),
                           makler(c, t, mx, face=1, walk=mx / 30.0 if moving else None, party=party,
                                  brow_extra=10 * math.sin(t * 3) * (M2A < t < M2D), **mk)), ga=0.0)
    if SPIN0 + 0.05 < t < LAUNCH + 0.1:
        speed_lines(F.ctx, t)
    if STAMPB <= t < M2B - 0.15:
        stamp(F.ctx, t, STAMPB, 'ABGELEHNT', y=1150)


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


def shredder(c, t, x=FX + 20, t0=None, col='#d94f4f'):
    """Aktenvernichter: an application goes in while somebody says 'Wir melden uns'."""
    t0 = SHRED if t0 is None else t0
    k = clamp((t - t0) / 0.7)
    if 0 < k < 1:   # folder sinking into the slot
        c.save()
        c.rectangle(x - 100, -600, 200, 600 - 200)
        c.clip()
        rrect(c, x - 48, -330 + 150 * k, 96, 70, 5)
        fs(c, C(col), 4)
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
    n = int(14 * clamp((t - t0 - 0.15) / 0.8))
    for i in range(n):
        xx = x - 44 + (i * 37) % 88
        c.rectangle(xx, -80 - (i // 3) * 16 + 4 * math.sin(t * 30 + i), 8, 16)
        src(c, C(col) if i % 2 else C('#fbf8ef'))
        c.fill()
    text(c, 'ABSAGEN', x, -16, 26, C('#ffffff'), outline=(0, 0, 0, 1), ow=5)


def stamp(ctx, t, t0, label='ZUSAGE', y=None, col=(0.82, 0.08, 0.08)):
    """Big red stamp slamming onto the screen (screen space, inside the safe area)."""
    lt = t - t0
    if lt < 0:
        return
    k = clamp(lt / 0.12)
    sc = lerp(2.2, 1.0, k * k)
    a = clamp(lt / 0.06)
    ctx.save()
    ctx.translate(W / 2, SAFE_Y0 + 450 if y is None else y)
    ctx.rotate(-0.16)
    ctx.scale(sc, sc)
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    size = 110
    ctx.set_font_size(size)
    tw = ctx.text_extents(label).x_advance
    if tw > 640:
        size *= 640 / tw
        tw = 640
    rrect(ctx, -tw / 2 - 40, -95, tw + 80, 150, 18)
    ctx.set_source_rgba(1, 1, 1, 0.75 * a)
    ctx.fill_preserve()
    ctx.set_source_rgba(*col, a)
    ctx.set_line_width(12)
    ctx.stroke()
    text(ctx, label, 0, 22, size, (*col, a))
    ctx.restore()


SHOTS = [
    (0.0, shot_door),
    (DOOR_T, shot_hook),
    (REVEAL, shot_reveal),
    (BIDS, shot_bids),
    (BABY, shot_baby),
    (KEHR, shot_kehr),
    (TWO, shot_interview),
    (BERG, shot_bergen),
    (SWEET, shot_sweet),
    (KTWO, shot_ask),
    (KOUT, shot_out),
]


# ------------------------------------------------------------------ subtitles (word-by-word, TikTok style)
# (clip start, speaker, end (rel), [(word, rel start), ...], emphasised words)
SUB_LINES = [
    (M7K, 'makler', 0.60, [('Küche.', 0.06)], {'Küche.'}),
    (M7B, 'makler', 0.55, [('Bad.', 0.07)], {'Bad.'}),
    (M7S, 'makler', 1.03, [('Schlafzimmer.', 0.07)], {'Schlafzimmer.'}),
    (M5B, 'makler', 3.23, [('18', 0.11), ('Quadratmeter.', 0.59), ('1.000', 1.87), ('Euro', 2.27), ('KALT.', 2.59)],
     {'18', '1.000', 'KALT.'}),
    (PAR1, 'papagei', 1.28, [('KALT!', 0.04), ('KALT!', 0.68)], {'KALT!'}),
    (A1, 'ganove', 2.48, [('Ich', 0.08), ('zahl', 0.40), ('1.200!', 0.64), ('BAR!', 1.76)], {'1.200!', 'BAR!'}),
    (O1, 'oma', 3.27, [('2.000!', 0.16), ('Jeden', 1.59), ('Sonntag', 1.99), ('Kuchen!', 2.47)],
     {'2.000!', 'Kuchen!'}),
    (MU1, 'mutter', 1.92, [('Ich', 0.08), ('geb', 0.36), ('Ihnen', 0.52), ('mein', 0.76), ('BABY!', 1.04)], {'BABY!'}),
    (M8A, 'makler', 0.60, [('Kinder?', 0.04)], set()),
    (M8B, 'makler', 0.86, [('RAUS.', 0.06)], {'RAUS.'}),
    (K4, 'kevin', 3.12, [('Ich…', 0.08), ('ich', 0.80), ('mach', 1.04), ('KEHRWOCHE!', 1.24), ('Für', 2.24),
                         ('immer!', 2.48)], {'KEHRWOCHE!'}),
    (M2A, 'makler', 1.25, [('Haustiere?', 0.17)], set()),
    (K2A, 'kevin', 0.48, [('Nein.', 0.0)], set()),
    (DW, 'hund', 1.30, [('WUFF!', 0.08), ('WUFF!', 0.64)], {'WUFF!'}),
    (M8C, 'makler', 0.86, [('RAUS.', 0.06)], {'RAUS.'}),
    (M2B, 'makler', 0.66, [('Kinder?', 0.2)], set()),
    (K2B, 'kevin', 0.71, [('Nein.', 0.17)], set()),
    (M2C, 'makler', 0.73, [('Freunde?', 0.21)], set()),
    (K2C, 'kevin', 1.05, [('…Jetzt', 0.12), ('nicht', 0.50), ('mehr.', 0.78)], {'mehr.'}),
    (M2D, 'makler', 1.09, [('Perfekt.', 0.21)], {'Perfekt.'}),
    (B1, 'bergen', 2.18, [('Ich', 0.10), ('bin', 0.34), ('der', 0.50), ('Neffe', 0.66), ('vom', 0.98),
                          ('Vermieter.', 1.22)], {'Neffe', 'Vermieter.'}),
    (M3, 'makler', 3.04, [('Herr', 0.15), ('von', 0.48), ('Bergen!', 0.72), ('Hier', 1.68), ('ist', 1.92),
                          ('Ihr', 2.05), ('Schlüssel!', 2.2)], {'Schlüssel!'}),
    (K3, 'kevin', 2.26, [('Und…', 0.16), ('wie', 0.90), ("sieht's", 1.10), ('bei', 1.38), ('mir', 1.54), ('aus?', 1.78)],
     set()),
    (M4, 'makler', 1.76, [('Wir', 0.32), ('melden', 0.64), ('uns.', 0.96)], {'uns.'}),
    (PAR2, 'papagei', 2.18, [('Wir', 0.04), ('melden', 0.28), ('uns!', 0.76), ('KRRAAH!', 1.40)], {'uns!', 'KRRAAH!'}),
    (DOGH, 'hund', 0.70, [('Wuff!', 0.04)], set()),
    (PERF2, 'makler', 1.09, [('Perfekt.', 0.21)], {'Perfekt.'}),
    (NEIN2, 'kevin', 0.89, [('…NEIN.', 0.25)], {'…NEIN.'}),
]
SUB_COL = {'kevin': C('#ffb14a'), 'makler': C('#8fd0ff'), 'bergen': C('#ffd86b'), 'ganove': C('#b9f28a'),
           'oma': C('#ff9fbf'), 'mutter': C('#ffb3e6'), 'papagei': C('#7dff6a'), 'hund': C('#f0c38e')}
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
    cta(ctx, t)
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


def wahwah():
    """Sad trombone 'wah wah wah waaah'."""
    out = np.zeros(int(2.0 * SR))
    for i, (f, at, d) in enumerate(((293.7, 0.0, 0.3), (277.2, 0.33, 0.3), (261.6, 0.66, 0.3), (246.9, 0.99, 0.9))):
        n = int(d * SR)
        t = np.arange(n) / SR
        vib = 1 + (0.02 * np.sin(2 * np.pi * 6 * t) if i == 3 else 0)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        x = (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph)) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.08)
        k = int(at * SR)
        out[k:k + n] += ZT.onepole(x, 1800) * 0.3
    return out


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


def flush():
    """Toilet flush: rushing water swell + gurgle."""
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    nz = ZT.noise(n, 55)
    w = ZT.onepole(nz, 1800) - ZT.onepole(nz, 250)
    env = np.minimum(1, t / 0.08) * np.exp(-np.maximum(0, t - 0.5) * 3.5)
    g = np.sin(2 * np.pi * (180 + 120 * np.sin(2 * np.pi * 7 * t)) * t) * 0.25 * np.exp(-np.maximum(0, t - 0.8) * 6) * (t > 0.6)
    return (w * 1.6 + g) * env


def glass():
    """Window shattering: bright noise burst + a few tinkling high dings."""
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    nz = ZT.noise(n, 77)
    hp = nz - ZT.onepole(nz, 2500)
    x = hp * np.exp(-t * 9) * 0.9
    for k, (f, d) in enumerate(((3520, 0.05), (4186, 0.12), (2960, 0.2), (4699, 0.3), (3951, 0.42))):
        dg = ZT.ding(f) * 0.35
        i = int(d * SR)
        m = min(len(dg), n - i)
        x[i:i + m] += dg[:m]
    return x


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
    put(murmur(DOOR_T), 0.0, 0.07)                     # queue murmuring in the stairwell
    put(ZT.ding(1760) * 0.5, PULL, 0.25)               # ticket
    put(plumps(31) * 0.6, LOOKSK + 0.2, 0.3)           # skeleton jaw clack
    put(T.boing(), LOOKSK + 0.05, 0.2)
    put(ZT.whoosh(0.5), PAN0, 0.2)
    put(T.choir(SWEET - BERG, base=392.0), BERG + 0.05, 0.3)
    put(T.choir(KTWO - SWEET + 0.2), SWEET - 0.05, 0.42)
    for k in range(10):
        put(ZT.ding(2093 + 220 * (k % 4)) * 0.4, SWEET + k * 0.3, 0.25, (-0.6 + 0.13 * k))
    music(KTWO, KOUT, 0.13, seed=5)
    # sfx – soft start (no slams)
    put(doorbell(), RING, 0.28)
    put(T.creak(), DOOR_OPEN, 0.3)
    put(ZT.whoosh(0.3), DOOR_T - 0.05, 0.25)
    for w0, f in ((M7K + 0.06, 1318), (M7B + 0.07, 1568), (M7S + 0.07, 1760)):
        put(ZT.ding(f) * 0.6, w0, 0.3)
    put(ZT.whoosh(0.3), REVEAL - 0.05, 0.3)
    put(murmur(KEHR + 0.3 - REVEAL), REVEAL, 0.11)
    put(kaching(), M5B + 2.62, 0.35)
    put(ZT.whoosh(0.3), BIDS - 0.1, 0.35)
    put(kaching(), A1 + 0.65, 0.45, -0.3)
    put(ZT.ding(1760), O1 + 0.2, 0.4, -0.4)
    put(flush(), O1 + 0.1, 0.5, -0.4)
    put(plumps(33) * 0.8, NB_SLAM, 0.4, 0.4)          # neighbour's door
    put(T.boing(), O1 + 0.2, 0.3)
    put(ZT.ding(2093) * 0.6, MU1 + 1.05, 0.35)
    put(crickets(0.7), M8A + 0.4, 0.5)
    put(plumps(9) * 1.4, STAMPA, 0.55)
    put(ZT.whoosh(0.5), RAUS + 0.12, 0.5)
    put(T.boing(), RAUS + 0.3, 0.25)
    put(ZT.whoosh(0.4), K4 + 1.1, 0.5)
    put(ZT.ding(1318) * 0.6, K4 + 1.35, 0.4)
    put(ZT.scratch(), TWO - 0.1, 0.25)
    put(T.boing(), DOG, 0.35)
    put(T.boing(), GRAB, 0.3)
    put(ZT.whoosh(0.25), SPIN0, 0.4)
    put(ZT.whoosh(0.25), SPIN0 + 0.25, 0.45)
    put(ZT.whoosh(0.5), LAUNCH - 0.05, 0.55)
    for k in range(6):
        put(ZT.ding(2093 + 262 * (k % 3)) * 0.4, CRASH + 0.15 + k * 0.12, 0.25, 0.4)   # parrot party
    put(glass(), CRASH, 0.55)
    put(plumps(11) * 1.4, STAMPB, 0.5)
    put(T.boing(), DJUMP, 0.25)
    put(ZT.ding(2093) * 0.6, DJUMP + 0.25, 0.3)
    put(crickets(1.0), K2C - 0.3, 0.6)
    put(ZT.ding(1318), M2D + 0.2, 0.45)
    put(ZT.whoosh(0.5), BERG - 0.05, 0.45)
    put(T.creak(), BERG, 0.5)
    put(T.boing(), BERG + 0.5, 0.35)
    put(ZT.ding(2637), M3 + 2.2, 0.4)
    sh = np.arange(int(0.9 * SR)) / SR
    shred_snd = (np.sign(np.sin(2 * np.pi * 95 * sh)) * 0.25 + ZT.noise(len(sh), 88) * 0.35) * np.minimum(1, (0.9 - sh) / 0.1)
    put(shred_snd, SHRED + 0.05, 0.4, -0.3)
    # ending: door slams, instant rejection mail, loop
    put(ZT.whoosh(0.3), KOUT - 0.05, 0.3)
    put(plumps(4) * 1.3, SLAM, 0.5)
    put(notif(), PING, 0.4)
    put(wahwah(), PING + 1.0, 0.4)
    for k in range(5):
        put(plumps(20 + k) * 0.35, TROT0 + k * 0.17, 0.15, 0.3)     # paws
    put(ZT.whoosh(0.3), SNATCH, 0.3)
    put(T.boing(), RING2 - 0.2, 0.25)
    put(T.boing(), KEYG - 0.15, 0.3)
    put(kaching(), KEYG + 0.05, 0.4)
    put(plumps(13) * 1.4, STAMPZ, 0.5)
    for k in range(6):
        put(ZT.ding(2093 + 262 * (k % 3)) * 0.4, STAMPZ + 0.15 + k * 0.12, 0.25, 0.2)
    put(plumps(14), KNEEL + 0.35, 0.4)
    put(wahwah(), NEIN2 + 0.75, 0.4)
    put(ZT.whoosh(0.4), SHADES, 0.3)
    put(ZT.ding(880) * 0.8, SHADES + 0.35, 0.4)
    put(ZT.ding(1318) * 0.6, SHADES + 0.4, 0.35)
    for k in range(3):
        put(plumps(40 + k) * 0.35, DIN + k * 0.17, 0.15)
    put(plumps(4) * 1.3, DSLAM, 0.5)
    put(ZT.ding(1568), CTA, 0.35)
    put(ZT.ding(2093), CTA + 0.12, 0.3)
    put(doorbell(), RING2, 0.28)
    put(T.creak(), DOOR2, 0.3)
    music(PERF2 - 0.1, END, 0.17, bpm=112)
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
    """Intro up to SPLIT at 1.0x (a bit slower), the rest SPEED x faster (atempo keeps the pitch)."""
    sp = SPLIT
    fc = (f'[0:v]trim=0:{sp},setpts=PTS-STARTPTS[v0];[0:v]trim={sp},setpts=(PTS-STARTPTS)/{SPEED}[v1];'
          f'[0:a]atrim=0:{sp},asetpts=PTS-STARTPTS[a0];[0:a]atrim={sp},asetpts=PTS-STARTPTS,atempo={SPEED}[a1];'
          f'[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', RAW_MP4, '-filter_complex',
                    fc, '-map', '[v]', '-map', '[a]',
                    '-r', str(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                    '-profile:v', 'high', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT_MP4],
                   check=True)
    print('wrote', OUT_MP4)


if __name__ == '__main__':
    main()
