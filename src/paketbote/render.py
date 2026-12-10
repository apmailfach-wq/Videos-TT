"""PAKET ZUGESTELLT – NERVEN VERLOREN! – Alltagklar1 TikTok cartoon sketch (~45 s, 9:16).

Kevin sits right next to his door waiting for a parcel. The Paketbote doesn't ring, sticks a
"Wir haben Sie leider nicht angetroffen" card on the door, takes a proof photo and leaves.
Paketshop: endless queue (camping man, skeleton at the front), opening hours 10–12, it is 12:01.
SMS: parcel goes back. Re-ordered – doorbell! – the Paketbote slaps the card on Kevin's forehead.

python3 render.py                   # -> ../../paket-zugestellt.mp4
python3 render.py preview 1 4.5     # stills -> build/paketbote/stills/
SAFE=1 python3 render.py preview 3  # with the TikTok no-go zones in red
"""
import math
import os
import subprocess
import sys
import wave
from multiprocessing import Pool

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'zeit'))

import cairo  # noqa: E402
import cartoon as _cartoon  # noqa: E402
_cartoon.shade_path = lambda *a, **k: None      # flat colours: no shadows on faces / clothes
from cartoon import (upright, C, OUT, KEVIN, TAU, person_style, figure, mix, src, fs, ell, rrect, poly,  # noqa: E402
                     text, shadow, coffee, sunglasses)
from render import (Cam, Frame, clamp, lerp, ss, eo, back_out, kf, noise1, blink, np_view, boil,  # noqa: E402
                    GRAIN, W, H, FPS, radial_lines, speed_lines)
import timeline as ZT  # noqa: E402  (synth helpers + decode)

# TikTok safe area: 12% top, 20% bottom, 10% left/right are covered by the app UI.
SAFE_X0, SAFE_X1 = int(W * 0.10), int(W * 0.90)
SAFE_Y0, SAFE_Y1 = int(H * 0.12), int(H * 0.80)
SAFE_CY = (SAFE_Y0 + SAFE_Y1) / 2
_Cam = Cam


def Cam(cx, cy, z, rot=0.0):  # noqa: N802
    """Camera whose target (cx, cy) lands in the centre of the TikTok safe area, not the frame centre."""
    return _Cam(cx, cy + (H / 2 - SAFE_CY) / z, z, rot)


ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ASSETS = os.path.join(ROOT, 'assets', 'paketbote')
BUILD = os.path.join(ROOT, 'build', 'paketbote')
OUT_MP4 = os.path.join(ROOT, os.environ.get('VIDEO_OUT', 'paket-zugestellt.mp4'))
SR = ZT.SR

# ------------------------------------------------------------------ timeline
K1 = 0.50            # "Heute kriegen die mich nicht! Ich sitze direkt an der Tür!"  (-> 4.26)
STAIR = 4.55         # stairwell, the Paketbote arrives
BOTE_STOP = 5.55
SLURP = 5.70
BELL_A, BELL_B = 6.05, 6.75      # finger hovers over the bell … and doesn't press
STICK = 7.05         # card on the door (klatsch)
NOTE_CU = 7.15       # short punch-in on the card
NOTE_CU_END = 8.05
PHOTO = 8.30         # proof photo (flash)
B1 = 8.55            # "Mission erfolgreich."  (-> 10.63)
SHADES = 9.85
LEAVE = 10.25
OPEN = 11.00         # door opens, Kevin comes out
GRAB = 12.35
LOOKCAM = 13.05
K2 = 13.25           # "ICH SITZE SEIT DREI STUNDEN HINTER DIESER TÜR!"  (-> 16.29)
RUN = 16.35
SHOP = 17.00         # Paketshop queue
K3 = 18.10           # "Wie lange dauert das hier?"  (-> 20.02)
M1 = 20.20           # "Ich warte seit gestern."  (-> 22.44)
GULP = 22.60
SKEL_SHOT = 23.25    # pan to the front of the queue: skeleton
SIGN = 24.75         # punch-in: opening hours
WATCH = 26.05        # wrist watch 12:00:57 -> 12:01
ROLL = 27.25
LOCK = 27.75         # clerk locks the door
KEY = 27.95
FLIP = 28.25
K4 = 28.95           # "Das ist doch nicht euer ERNST!"  (-> 31.03)
BUZZ = 31.20
PHONE = 31.55        # SMS close-up
PHONE_END = 34.40
K5 = 34.45           # "Ich war doch gerade beim Paket!"  (-> 36.45)
HOME2 = 36.75        # re-ordered, waiting again
DING = 38.05
JUMP = 38.25
OPEN2 = 38.65
CARD_OUT = 39.55
SLAP = 40.05
FACE_CU = 40.40
FACE_CU_END = 41.45
FROZEN = 41.45       # Bote leaves, Kevin frozen
BLACK = 43.05
END = 46.00

# Hold the readable inserts longer (card, opening hours, SMS, forehead card): shift everything after them.
_ORDER = ['K1', 'STAIR', 'BOTE_STOP', 'SLURP', 'BELL_A', 'BELL_B', 'STICK', 'NOTE_CU', 'NOTE_CU_END', 'PHOTO', 'B1',
          'SHADES', 'LEAVE', 'OPEN', 'GRAB', 'LOOKCAM', 'K2', 'RUN', 'SHOP', 'K3', 'M1', 'GULP', 'SKEL_SHOT', 'SIGN',
          'WATCH', 'ROLL', 'LOCK', 'KEY', 'FLIP', 'K4', 'BUZZ', 'PHONE', 'PHONE_END', 'K5', 'HOME2', 'DING', 'JUMP',
          'OPEN2', 'CARD_OUT', 'SLAP', 'FACE_CU', 'FACE_CU_END', 'FROZEN', 'BLACK', 'END']
for _from, _d in (('NOTE_CU_END', 1.1), ('WATCH', 0.9), ('PHONE_END', 0.75), ('FACE_CU_END', 0.95)):
    for _n in _ORDER[_ORDER.index(_from):]:
        globals()[_n] += _d
# Tighter cut: shorter holds, queue dialogue dropped, short CTA ending.
for _from, _d in (('NOTE_CU_END', -0.4), ('GRAB', -0.4), ('WATCH', -0.6), ('PHONE_END', -0.5), ('BLACK', 0.4)):
    for _n in _ORDER[_ORDER.index(_from):]:
        globals()[_n] += _d
_CUT = SKEL_SHOT - (SHOP + 1.5)
K3 = M1 = GULP = 1e6
for _n in _ORDER[_ORDER.index('SKEL_SHOT'):]:
    globals()[_n] -= _CUT
END = BLACK + 3.8

VOICES = [('k1', 'kevin', 'k1_a.mp3', K1), ('b1', 'bote', 'b1_b.mp3', B1), ('k2', 'kevin', 'k2_a.mp3', K2),
          ('k3', 'kevin', 'k3_a.mp3', K3), ('m1', 'mann', 'm1_a.mp3', M1), ('k4', 'kevin', 'k4_a.mp3', K4),
          ('k5', 'kevin', 'k5_b.mp3', K5)]


def load_env():
    env = []
    for vid, who, fn, start in VOICES:
        x = ZT.decode(os.path.join(ASSETS, 'voice', fn), sr=24000)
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
BOTE = person_style(9, hair_style='cap', cap=C('#2c4763'), hair=C('#3a2a20'), top=C('#2c4763'), top_kind='jacket',
                    bottom=C('#252d38'), shoe=C('#222222'), shoe_accent=C('#f2a33a'), skin=C('#e2b08c'),
                    stubble=True, detail=2, head_rx=94, head_ry=110, eye_scale=0.9, torso=215, thigh=138, shin=134,
                    shoulder_w=76, chest_text=['PAKET', 'DIENST'])
MANN = person_style(21, hair_style='cap', cap=C('#2f6b52'), hair=C('#6b4a33'), top=C('#c0442f'), top_kind='jacket',
                    bottom=C('#3a3f4c'), skin=C('#f0c09c'), detail=2, head_rx=96, head_ry=104, eye_scale=0.9)
CLERK = person_style(5, hair_style='bun', hair=C('#b3452b'), top=C('#8a4f9e'), top_kind='shirt',
                     skin=C('#f3c6a5'), glasses=True, detail=2, head_rx=90, head_ry=96, eye_scale=0.9)
SKELETON = dict(KEVIN, skin=C('#efe7cf'), stubble=False, hair_style='short', hair=C('#5a5048'),
                top=C('#7d8a96'), top_kind='jacket')
QUEUE = [person_style(s, detail=1) for s in (3, 14, 27, 40)]


def bote_head(shades=0.0, cap_logo=True):
    """Cap logo (yellow lightning), dark mustache and the 'Mission erfolgreich' sunglasses."""
    def f(ctx, cx, cy, rx, ry, lw):
        if cap_logo:
            ctx.new_path()
            x0, y0 = cx + 6, cy - ry * 0.98
            poly(ctx, [(x0 - 6, y0), (x0 + 16, y0), (x0 + 4, y0 + 22), (x0 + 18, y0 + 22), (x0 - 12, y0 + 52),
                       (x0 - 2, y0 + 30), (x0 - 16, y0 + 30)])
            fs(ctx, C('#f6c443'), lw * 0.5)
        ctx.new_path()
        mx, my = cx + 18, cy + ry * 0.42
        ctx.move_to(mx - 50, my + 10)
        ctx.curve_to(mx - 40, my - 16, mx - 8, my - 14, mx, my - 6)
        ctx.curve_to(mx + 8, my - 14, mx + 40, my - 16, mx + 50, my + 10)
        ctx.curve_to(mx + 26, my + 2, mx + 8, my + 4, mx, my + 2)
        ctx.curve_to(mx - 8, my + 4, mx - 26, my + 2, mx - 50, my + 10)
        ctx.close_path()
        fs(ctx, C('#3a2a20'), lw * 0.7)
        if shades > 0:
            ctx.save()
            ctx.translate(cx + 16, cy - ry * 0.05 - 160 * (1 - eo(shades)))
            sunglasses(ctx, 0.78)
            ctx.restore()
    return f


def beard_full(ctx, cx, cy, rx, ry, lw):
    col = C('#7a5a44')
    ctx.new_path()
    ctx.move_to(cx - rx * 0.86, cy + ry * 0.05)
    ctx.curve_to(cx - rx * 0.95, cy + ry * 1.05, cx - rx * 0.35, cy + ry * 1.45, cx + 10, cy + ry * 1.42)
    ctx.curve_to(cx + rx * 0.45, cy + ry * 1.45, cx + rx * 0.98, cy + ry * 1.05, cx + rx * 0.88, cy + ry * 0.05)
    ctx.curve_to(cx + rx * 0.5, cy + ry * 0.55, cx - rx * 0.4, cy + ry * 0.55, cx - rx * 0.86, cy + ry * 0.05)
    ctx.close_path()
    fs(ctx, col, lw)
    ell(ctx, cx + 14, cy + ry * 0.62, 26, 14)      # mouth gap stays visible
    src(ctx, C('#6b2a2a'))
    ctx.fill()


def headband(ctx, cx, cy, rx, ry, lw):
    """Kevin is ready this time: red sweatband."""
    ctx.new_path()
    ctx.move_to(cx - rx * 1.0, cy - ry * 0.42)
    ctx.curve_to(cx - rx * 0.3, cy - ry * 0.62, cx + rx * 0.4, cy - ry * 0.62, cx + rx * 1.02, cy - ry * 0.42)
    ctx.line_to(cx + rx * 1.0, cy - ry * 0.22)
    ctx.curve_to(cx + rx * 0.4, cy - ry * 0.4, cx - rx * 0.3, cy - ry * 0.4, cx - rx * 1.0, cy - ry * 0.2)
    ctx.close_path()
    fs(ctx, C('#e2392f'), lw * 0.8)
    for k in range(3):
        ell(ctx, cx - rx * 1.05 - k * 6, cy - ry * 0.32 + k * 26, 12, 22, 0.5)
        fs(ctx, C('#e2392f'), lw * 0.6)


def skull_face(ctx, cx, cy, rx, ry, lw):
    bone = C('#efe7cf')
    ell(ctx, cx, cy + ry * 0.18, rx * 0.9, ry * 0.7)
    src(ctx, bone)
    ctx.fill()
    for sx in (-1, 1):
        ell(ctx, cx + sx * rx * 0.38 + 14, cy + ry * 0.05, rx * 0.27, ry * 0.25)
        fs(ctx, C('#1e1414'), lw * 0.7)
    ctx.new_path()
    poly(ctx, [(cx + 14, cy + ry * 0.3), (cx + 1, cy + ry * 0.5), (cx + 27, cy + ry * 0.5)])
    fs(ctx, C('#1e1414'), lw * 0.6)
    ty = cy + ry * 0.62
    rrect(ctx, cx - rx * 0.42 + 14, ty, rx * 0.84, 26, 6)
    fs(ctx, bone, lw * 0.7)
    src(ctx, OUT)
    ctx.set_line_width(3)
    for k in range(1, 6):
        x = cx - rx * 0.42 + 14 + k * rx * 0.84 / 6
        ctx.move_to(x, ty)
        ctx.line_to(x, ty + 26)
    ctx.stroke()
    cobweb(ctx, cx - rx * 0.95, cy - ry * 1.05, 70, 1, 1)


# ------------------------------------------------------------------ props
NOTE_LINES = ['Wir haben Sie', 'leider nicht', 'angetroffen.']


def notice_card(ctx, w=170, h=210, sx=1.0, lines=NOTE_LINES, big=False, size=None):
    """Yellow 'Benachrichtigungskarte', centred on the origin."""
    size = size or w * 0.106
    ctx.save()
    ctx.scale(sx, 1)
    rrect(ctx, -w / 2 + 6, -h / 2 + 8, w, h, 6)
    src(ctx, (0, 0, 0, 0.18))
    ctx.fill()
    rrect(ctx, -w / 2, -h / 2, w, h, 6)
    fs(ctx, C('#ffe066'), 4)
    hb = h * (0.16 if big else 0.2)
    ctx.rectangle(-w / 2 + 3, -h / 2 + 3, w - 6, hb)
    src(ctx, C('#e2392f'))
    ctx.fill()
    if abs(sx) > 0.35:
        text(ctx, 'BENACHRICHTIGUNG', 0, -h / 2 + hb * 0.72, w * 0.08, C('#ffffff'))
        lh = size * 1.22
        y0 = -h / 2 + hb + 10 + size
        for i, ln in enumerate(lines):
            text(ctx, ln, 0, y0 + i * lh, size, C('#1d1d1d'))
        if not big:
            by = y0 + len(lines) * lh - 6
            rrect(ctx, -w * 0.38, by, 18, 18, 3)
            fs(ctx, C('#ffffff'), 2)
            ctx.move_to(-w * 0.38 + 3, by + 9)
            ctx.line_to(-w * 0.38 + 8, by + 15)
            ctx.line_to(-w * 0.38 + 17, by + 1)
            src(ctx, C('#2a5bd7'))
            ctx.set_line_width(3)
            ctx.stroke()
            ctx.move_to(-w * 0.12, by + 12)
            for k in range(6):
                ctx.line_to(-w * 0.1 + k * 14, by + 12 + (-8 if k % 2 else 4))
            ctx.stroke()
    ctx.restore()


@upright
def card_in_hand(ctx):
    ctx.save()
    ctx.translate(0, -20)
    notice_card(ctx, 120, 150)
    ctx.restore()


def phone_prop(ctx):
    rrect(ctx, -26, -52, 52, 96, 10)
    fs(ctx, C('#202329'), 4)
    rrect(ctx, -20, -46, 40, 80, 6)
    src(ctx, C('#6fc3ff'))
    ctx.fill()


def phone_flash(k):
    def f(ctx):
        phone_prop(ctx)
        if k > 0:
            ell(ctx, 0, -2, 70 * k, 70 * k)
            src(ctx, (1, 1, 0.9, 0.85 * k))
            ctx.fill()
    return f


def parcel(ctx, label=None, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    rrect(ctx, -95, 10, 190, 150, 5)
    fs(ctx, C('#c99a5b'), 5)
    ctx.rectangle(-95, 70, 190, 22)
    src(ctx, C('#e8d9a8'))
    ctx.fill()
    if label:
        rrect(ctx, -60, 100, 120, 44, 4)
        fs(ctx, C('#ffffff'), 3)
        text(ctx, label, 0, 133, 28, C('#1d1d1d'))
    ctx.restore()


def cup_in_hand(steam):
    """Coffee cup gripped around its middle (the fist sits on the cup, not under it)."""
    @upright
    def f(ctx):
        ctx.save()
        ctx.translate(0, 16)
        coffee(ctx, 0.62, steam=steam)
        ctx.restore()
    return f


thermos_cup = cup_in_hand(0.6)


# ------------------------------------------------------------------ helpers
def seated(ctx, st, x, seat_y, s=1.0, legs_fwd=120, **kw):
    """Figure sitting with hips on a chair seat at seat_y (floor = 0)."""
    leg = st['thigh'] + st['shin'] - 6
    oy = seat_y + leg * s
    fy = -seat_y / s - leg
    kw.setdefault('feet', ((legs_fwd - 20, fy), (legs_fwd + 30, fy)))
    figure(ctx, st, x, oy, s, bob=False, **kw)


def kevin(ctx, t, x, y=0, s=1.0, sit=False, **kw):
    kw.setdefault('blink', blink(t, 0.3))
    if 'mouth' not in kw:
        kw['mouth'] = mouth('kevin', t)
    kw.setdefault('squash', 1 + 0.012 * math.sin(t * 2.6))
    kw['brow_extra'] = kw.get('brow_extra', 0) + 8 * kw['mouth']
    if sit:
        kw.pop('squash', None)
        seated(ctx, KEVIN, x, SEAT_Y, s, **kw)
        return
    shadow(ctx, x, y + 4, 140 * s)
    figure(ctx, KEVIN, x, y, s, **kw)


def bote(ctx, t, x, y=0, s=1.0, shades=0.0, **kw):
    kw.setdefault('blink', blink(t, 1.7))
    kw.setdefault('mouth', mouth('bote', t) * 0.7)
    kw.setdefault('expr', 'bored')
    kw['head_extra'] = bote_head(shades)
    shadow(ctx, x, y + 4, 140 * s)
    figure(ctx, BOTE, x, y, s, **kw)


def cobweb(ctx, x, y, r, dirx=1, diry=1):
    ctx.save()
    src(ctx, (1, 1, 1, 0.8))
    ctx.set_line_width(2.5)
    for k in range(6):
        a = k / 5 * math.pi / 2
        ctx.move_to(x, y)
        ctx.line_to(x + dirx * r * math.cos(a), y + diry * r * math.sin(a))
    for rr in (0.35, 0.65, 0.95):
        ctx.move_to(x + dirx * r * rr, y)
        for k in range(1, 6):
            a = k / 5 * math.pi / 2
            ctx.line_to(x + dirx * r * rr * math.cos(a) * 0.92, y + diry * r * rr * math.sin(a) * 0.92)
    ctx.stroke()
    ctx.restore()


def wall_clock(ctx, x, y, r, tm, sec=None):
    """Wall clock: rim, dial, ticks, numerals, hands, red second hand ticking."""
    ell(ctx, x + 6, y + 8, r * 1.12, r * 1.12)
    src(ctx, (0, 0, 0, 0.12))
    ctx.fill()
    ell(ctx, x, y, r * 1.12, r * 1.12)
    fs(ctx, C('#3b3f46'), 6)
    ell(ctx, x, y, r, r)
    fs(ctx, C('#fbfaf6'), 4)
    for k in range(60):
        a = k / 60 * TAU
        big = k % 5 == 0
        r0 = r * (0.80 if big else 0.88)
        ctx.move_to(x + math.sin(a) * r0, y - math.cos(a) * r0)
        ctx.line_to(x + math.sin(a) * r * 0.94, y - math.cos(a) * r * 0.94)
        src(ctx, OUT)
        ctx.set_line_width(5 if big else 2)
        ctx.stroke()
    for n, k in ((12, 0), (3, 3), (6, 6), (9, 9)):
        a = k / 12 * TAU
        text(ctx, str(n), x + math.sin(a) * r * 0.6, y - math.cos(a) * r * 0.6 + r * 0.11, r * 0.30, OUT)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    src(ctx, OUT)
    for ang, ln, wd in ((tm / 12 * TAU, 0.48, r * 0.11), (tm * TAU, 0.74, r * 0.07)):
        ctx.move_to(x - math.sin(ang) * r * 0.1, y + math.cos(ang) * r * 0.1)
        ctx.line_to(x + math.sin(ang) * r * ln, y - math.cos(ang) * r * ln)
        ctx.set_line_width(wd)
        ctx.stroke()
    sa = (int(sec) / 60 * TAU) if sec is not None else (tm * 60 % 1) * TAU
    ctx.move_to(x - math.sin(sa) * r * 0.18, y + math.cos(sa) * r * 0.18)
    ctx.line_to(x + math.sin(sa) * r * 0.82, y - math.cos(sa) * r * 0.82)
    src(ctx, C('#d8322b'))
    ctx.set_line_width(r * 0.035 + 1)
    ctx.stroke()
    ell(ctx, x, y, r * 0.08, r * 0.08)
    src(ctx, C('#d8322b'))
    ctx.fill()


def room(ctx, x0, x1, wall, wall2, floor, dado=330, floor_lines=True):
    ctx.rectangle(x0, -2400, x1 - x0, 2400)
    src(ctx, wall)
    ctx.fill()
    ctx.rectangle(x0, -dado, x1 - x0, dado)
    src(ctx, wall2)
    ctx.fill()
    ctx.rectangle(x0, -dado - 14, x1 - x0, 20)
    fs(ctx, mix(wall2, (1, 1, 1, 1), 0.35), 4)
    ctx.rectangle(x0, 0, x1 - x0, 1600)
    src(ctx, floor)
    ctx.fill()
    if floor_lines:
        src(ctx, mix(floor, (0, 0, 0, 1), 0.1))
        ctx.set_line_width(3)
        for k in range(int(x0) // 150 * 150, int(x1), 150):
            ctx.move_to(k, 0)
            ctx.line_to(k - 380, 1600)
        for yy in (90, 260, 520, 900):
            ctx.move_to(x0, yy)
            ctx.line_to(x1, yy)
        ctx.stroke()
    ctx.rectangle(x0, -14, x1 - x0, 16)
    src(ctx, mix(wall2, (0, 0, 0, 1), 0.25))
    ctx.fill()


# ================================================================== WORLD 1: Kevin's hallway (inside)
SEAT_Y = -175
DOOR_X, DOOR_W, DOOR_H = 300, 300, 720
FLUR_WALL, FLUR_WALL2, FLUR_FLOOR = C('#f1e2c2'), C('#dcc596'), C('#c99a66')


def office_chair(ctx, x, wob=0.0):
    ctx.save()
    ctx.translate(x, 0)
    ctx.rotate(wob)
    for dx in (-80, 0, 80):                       # star base + castors
        ctx.move_to(0, -70)
        ctx.line_to(dx, -22)
        src(ctx, OUT)
        ctx.set_line_width(14)
        ctx.stroke()
        ell(ctx, dx, -14, 15, 15)
        fs(ctx, C('#2b2b2b'), 4)
    rrect(ctx, -12, -165, 24, 100, 6)
    fs(ctx, C('#8a9099'), 4)
    rrect(ctx, -170, -560, 52, 330, 22)            # backrest behind Kevin
    fs(ctx, C('#3a3f48'), 5)
    rrect(ctx, -150, -250, 16, 90, 6)
    fs(ctx, C('#8a9099'), 4)
    rrect(ctx, -140, SEAT_Y - 8, 270, 42, 16)
    fs(ctx, C('#3a3f48'), 5)
    ctx.restore()


def apt_door_inside(ctx, open_k, beyond=None):
    x, w, h = DOOR_X, DOOR_W, DOOR_H
    rrect(ctx, x - 22, -h - 22, w + 44, h + 22, 6)
    fs(ctx, C('#f7f3ea'), 5)
    ctx.rectangle(x, -h, w, h)
    src(ctx, C('#3b3530'))
    ctx.fill()
    if open_k > 0 and beyond is not None:
        ctx.save()
        ctx.rectangle(x, -h, w, h)
        ctx.clip()
        beyond(ctx)
        ctx.restore()
    # leaf hinged at the right, swinging into the room (towards the viewer)
    pw = w * math.cos(open_k * 1.45)
    if pw > 4:
        bulge = 40 * math.sin(open_k * 1.45)
        ctx.new_path()
        poly(ctx, [(x + w - pw, -h - bulge), (x + w, -h), (x + w, 0), (x + w - pw, bulge * 0.3)])
        fs(ctx, C('#fbf8f1'), 5)
        if pw > 80:
            for yy in (-h + 60, -h * 0.5 + 20):
                rrect(ctx, x + w - pw * 0.85, yy, pw * 0.7, h * 0.36, 6)
                src(ctx, mix(C('#fbf8f1'), (0, 0, 0, 1), 0.07))
                ctx.set_line_width(4)
                ctx.stroke()
            ell(ctx, x + w - pw * 0.5, -h * 0.74, 9, 9)               # peephole
            fs(ctx, C('#c9a640'), 3)
            rrect(ctx, x + w - pw * 0.92, -h * 0.47, 58, 16, 7)        # handle
            fs(ctx, C('#c9c9c9'), 4)


def flur(ctx, t, open_k=0.0, beyond=None, ready=False):
    room(ctx, -1500, 1500, FLUR_WALL, FLUR_WALL2, FLUR_FLOOR)
    # wallpaper stripes
    src(ctx, (1, 1, 1, 0.18))
    for k in range(-1500, 1500, 90):
        ctx.rectangle(k, -2400, 30, 2400 - 345)
    ctx.fill()
    apt_door_inside(ctx, open_k, beyond)
    # doormat + shoes
    rrect(ctx, DOOR_X + 10, -8, DOOR_W - 20, 30, 8)
    fs(ctx, C('#8a5a3a'), 4)
    # coat hooks
    rrect(ctx, -820, -900, 300, 26, 8)
    fs(ctx, C('#9b6a3f'), 4)
    for k, col in enumerate(('#2f6db0', '#5a5a5a', '#d9a441')):
        hx = -790 + k * 110
        ctx.new_path()
        ctx.move_to(hx, -880)
        ctx.curve_to(hx - 60, -820, hx - 70, -560, hx - 50, -480)
        ctx.line_to(hx + 50, -480)
        ctx.curve_to(hx + 70, -560, hx + 60, -820, hx, -880)
        ctx.close_path()
        fs(ctx, C(col), 5)
    # framed picture + clock
    for nx, ny, half, top in ((-230, -985, 90, -900), (60, -985, 0, -925)):      # nails + hanging strings
        if half:
            ctx.move_to(nx - half, top)
            ctx.line_to(nx, ny)
            ctx.line_to(nx + half, top)
        else:
            ctx.move_to(nx, ny)
            ctx.line_to(nx, top)
        src(ctx, C('#5b4636'))
        ctx.set_line_width(3)
        ctx.stroke()
        ell(ctx, nx, ny, 7, 7)
        fs(ctx, C('#8d8d8d'), 3)
    rrect(ctx, -350, -900, 240, 170, 6)
    fs(ctx, C('#7a5236'), 6)
    rrect(ctx, -332, -882, 204, 134, 4)
    fs(ctx, C('#fff8e6'), 3)
    text(ctx, 'Trautes Heim,', -230, -830, 25, C('#e2392f'))
    text(ctx, 'Glück allein', -230, -786, 25, C('#2c4a40'))
    wall_clock(ctx, 60, -868, 56, 9.0 + (t if not ready else t + 3600 * 3) / 3600.0, sec=t)
    # light switch + parcel-tracking calendar marker
    rrect(ctx, DOOR_X + DOOR_W + 50, -560, 46, 70, 6)
    fs(ctx, C('#ffffff'), 3)
    if ready:
        # Kevin's camp by the door: sleeping bag, energy drinks, binoculars
        rrect(ctx, -480, -110, 300, 110, 50)
        fs(ctx, C('#3f7f4a'), 5)
        for k in range(4):
            rrect(ctx, -150 + k * 34, -70 - (k % 2) * 4, 26, 70, 6)
            fs(ctx, C('#1fb5d6' if k % 2 else '#f0c419'), 3)
        rrect(ctx, -620, -40, 130, 40, 6)
        fs(ctx, C('#c99a5b'), 4)
        text(ctx, 'PIZZA', -555, -10, 24, C('#7a2a1a'))


# ================================================================== WORLD 2: stairwell (outside the door)
S_DOOR_X, S_DOOR_W, S_DOOR_H = 130, 320, 740


def stair_door(ctx, open_k, note=0.0):
    """Kevin's door seen from the stairwell; opens inwards (leaf narrows towards the left hinge)."""
    x, w, h = S_DOOR_X, S_DOOR_W, S_DOOR_H
    rrect(ctx, x - 24, -h - 24, w + 48, h + 24, 4)
    fs(ctx, C('#e9e1cf'), 5)
    ctx.rectangle(x, -h, w, h)
    src(ctx, C('#e6d3ae'))                      # Kevin's hallway behind
    ctx.fill()
    ctx.rectangle(x, -h, w, 60)
    src(ctx, C('#cdb98f'))
    ctx.fill()
    pw = w * math.cos(open_k * 1.25)
    if pw > 4:
        ctx.new_path()
        poly(ctx, [(x, -h), (x + pw, -h + 30 * (1 - pw / w)), (x + pw, -30 * (1 - pw / w)), (x, 0)])
        fs(ctx, C('#7b4f31'), 5)
        if pw > 60:
            for yy in (-h + 50, -h * 0.5 + 30):
                rrect(ctx, x + pw * 0.14, yy, pw * 0.72, h * 0.36, 6)
                src(ctx, mix(C('#7b4f31'), (0, 0, 0, 1), 0.25))
                ctx.set_line_width(5)
                ctx.stroke()
            ell(ctx, x + pw * 0.5, -h * 0.76, 10, 10)
            fs(ctx, C('#d8b552'), 3)
            rrect(ctx, x + pw * 0.86 - 50, -h * 0.47, 58, 16, 7)
            fs(ctx, C('#d8b552'), 4)
            rrect(ctx, x + pw * 0.5 - 60, -h * 0.66, 120, 38, 5)          # name plate
            fs(ctx, C('#e9d9a0'), 3)
            text(ctx, 'SCHMIDT', x + pw * 0.5, -h * 0.66 + 28, 22, C('#3a2a20'))
        if note > 0:
            sx = pw / w
            ctx.save()
            ctx.translate(x + pw * 0.5, -470)
            ctx.rotate(-0.04)
            notice_card(ctx, 230, 280, sx=sx)
            ctx.restore()


def doorbell(ctx, press=0.0):
    x, y = S_DOOR_X + S_DOOR_W + 70, -470
    rrect(ctx, x - 34, y - 60, 68, 120, 8)
    fs(ctx, C('#cfcfcf'), 4)
    ell(ctx, x, y + 20, 16, 16)
    fs(ctx, C('#f7f3ea'), 3)
    rrect(ctx, x - 26, y - 46, 52, 30, 3)
    fs(ctx, C('#ffffff'), 2)
    text(ctx, 'Schmidt', x, y - 25, 14, C('#1d1d1d'))


def treppe(ctx, t, open_k=0.0, note=0.0):
    room(ctx, -1500, 1500, C('#eee6cf'), C('#7fa88a'), C('#bfb6a6'), dado=560, floor_lines=False)
    # terrazzo speckles
    rs = np.random.RandomState(4)
    for _ in range(160):
        ell(ctx, rs.uniform(-1500, 1500), rs.uniform(10, 900), rs.uniform(3, 7), rs.uniform(2, 5))
        src(ctx, (0.35, 0.32, 0.3, 0.35))
        ctx.fill()
    # staircase going up on the left + banister
    for k in range(9):
        x0 = -1400 + k * 70
        y0 = -k * 60
        ctx.rectangle(x0, y0 - 60, 260, 60)
        fs(ctx, C('#b3a998'), 4)
    ctx.move_to(-1400, -900)
    ctx.line_to(-760, -1440)
    src(ctx, C('#6b3d1f'))
    ctx.set_line_width(22)
    ctx.stroke()
    for k in range(9):
        x0 = -1380 + k * 70
        ctx.move_to(x0, -k * 60 - 60)
        ctx.line_to(x0, -k * 60 - 60 - 520)
    src(ctx, OUT)
    ctx.set_line_width(7)
    ctx.stroke()
    # wall lamp + window
    rrect(ctx, -380, -1250, 200, 260, 8)
    fs(ctx, C('#cfe8f5'), 6)
    ctx.move_to(-280, -1250)
    ctx.line_to(-280, -990)
    ctx.move_to(-380, -1120)
    ctx.line_to(-180, -1120)
    src(ctx, OUT)
    ctx.set_line_width(6)
    ctx.stroke()
    ell(ctx, 760, -1080, 50, 30)
    fs(ctx, C('#fff3b0'), 5)
    stair_door(ctx, open_k, note)
    doorbell(ctx)
    rrect(ctx, S_DOOR_X + 20, -10, S_DOOR_W - 40, 26, 8)        # doormat
    fs(ctx, C('#9a6a3c'), 4)
    text(ctx, 'HALLO', S_DOOR_X + S_DOOR_W / 2, 12, 20, C('#e9d9a0'))


# ================================================================== WORLD 3: street with Paketshop
SHOP_DOOR_X, SHOP_DOOR_W, SHOP_DOOR_H = 640, 280, 780
QX = {'skel': 600, 'q0': 420, 'q1': 240, 'q2': 60, 'q3': -120, 'mann': -350, 'kevin': -610}


def sign_card(ctx, closed=0.0):
    """Hanging GEÖFFNET/GESCHLOSSEN sign on the shop door; closed = flip progress."""
    x, y = SHOP_DOOR_X + SHOP_DOOR_W / 2, -630
    ctx.move_to(x - 50, y - 70)
    ctx.line_to(x, y - 110)
    ctx.line_to(x + 50, y - 70)
    src(ctx, OUT)
    ctx.set_line_width(3)
    ctx.stroke()
    sx = abs(math.cos(closed * math.pi))
    shut = closed > 0.5
    ctx.save()
    ctx.translate(x, y - 40)
    ctx.scale(max(sx, 0.03), 1)
    rrect(ctx, -105, -30, 210, 60, 8)
    fs(ctx, C('#e2392f') if shut else C('#2f9d5a'), 4)
    if sx > 0.3:
        text(ctx, 'GESCHLOSSEN' if shut else 'GEÖFFNET', 0, 12, 26 if shut else 30, C('#ffffff'))
    ctx.restore()


HOURS_X = SHOP_DOOR_X + SHOP_DOOR_W + 190


def hours_sign(ctx):
    x, y = HOURS_X, -560
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1.25, 1.25)
    ctx.translate(-x, -y)
    _hours_sign(ctx, x, y)
    ctx.restore()


def _hours_sign(ctx, x, y):
    rrect(ctx, x - 128, y - 82, 256, 164, 8)
    fs(ctx, C('#ffffff'), 4)
    text(ctx, 'ÖFFNUNGSZEITEN', x, y - 46, 23, C('#1d1d1d'))
    ctx.move_to(x - 96, y - 34)
    ctx.line_to(x + 96, y - 34)
    src(ctx, C('#e2392f'))
    ctx.set_line_width(4)
    ctx.stroke()
    text(ctx, 'Mo–Fr:', x, y + 4, 27, C('#1d1d1d'))
    text(ctx, '10:00–12:00 Uhr', x, y + 48, 24, C('#e2392f'))


def shop_door(ctx, t, closed=0.0, blind=0.0, clerk=None):
    x, w, h = SHOP_DOOR_X, SHOP_DOOR_W, SHOP_DOOR_H
    rrect(ctx, x - 16, -h - 16, w + 32, h + 16, 4)
    fs(ctx, C('#5c6773'), 5)
    ctx.rectangle(x, -h, w, h)
    src(ctx, C('#cfe6ef'))
    ctx.fill()
    # inside: shelves with parcels
    for k in range(3):
        ctx.rectangle(x + 10, -h + 160 + k * 160, w - 20, 10)
        src(ctx, C('#9a8a78'))
        ctx.fill()
        for j in range(3):
            rrect(ctx, x + 24 + j * 82, -h + 100 + k * 160, 66, 58, 3)
            fs(ctx, C('#c99a5b'), 3)
    if clerk is not None:
        ctx.save()
        ctx.rectangle(x, -h, w, h)
        ctx.clip()
        clerk(ctx)
        ctx.restore()
    # glass sheen
    ctx.new_path()
    poly(ctx, [(x + 20, -h), (x + 70, -h), (x + 10, -h + 260), (x, -h + 220)])
    src(ctx, (1, 1, 1, 0.35))
    ctx.fill()
    if blind > 0:
        ctx.rectangle(x, -h, w, h * blind)
        src(ctx, C('#d8d2c4'))
        ctx.fill_preserve()
        src(ctx, OUT)
        ctx.set_line_width(4)
        ctx.stroke()
        src(ctx, mix(C('#d8d2c4'), (0, 0, 0, 1), 0.15))
        ctx.set_line_width(3)
        for yy in range(int(-h + 30), int(-h + h * blind), 30):
            ctx.move_to(x, yy)
            ctx.line_to(x + w, yy)
        ctx.stroke()
    ctx.rectangle(x, -h, w, h)
    src(ctx, OUT)
    ctx.set_line_width(5)
    ctx.stroke()
    rrect(ctx, x + 22, -h * 0.5, 16, 70, 6)          # handle
    fs(ctx, C('#c9c9c9'), 4)
    sign_card(ctx, closed)


def street(ctx, t, closed=0.0, blind=0.0, clerk=None):
    g = cairo.LinearGradient(0, -2400, 0, -1100)
    g.add_color_stop_rgb(0, *C('#79b8ec')[:3])
    g.add_color_stop_rgb(1, *C('#cfe7f7')[:3])
    ctx.set_source(g)
    ctx.rectangle(-2000, -2600, 4000, 1600)
    ctx.fill()
    # facade
    ctx.rectangle(-2000, -2200, 4000, 2200)
    src(ctx, C('#e9c98f'))
    ctx.fill()
    for k in range(-5, 6):                      # flats upstairs
        for yy in (-2100, -1650):
            rrect(ctx, k * 330 - 90, yy, 180, 260, 6)
            fs(ctx, C('#bfe1f2'), 5)
            ctx.move_to(k * 330, yy)
            ctx.line_to(k * 330, yy + 260)
            src(ctx, OUT)
            ctx.set_line_width(4)
            ctx.stroke()
    ctx.rectangle(-2000, -1150, 4000, 1150)
    src(ctx, C('#f3e2bd'))
    ctx.fill()
    # shop sign band
    rrect(ctx, -420, -1110, 1400, 150, 12)
    fs(ctx, C('#c8302a'), 6)
    text(ctx, 'KIOSK • PAKETSHOP', 280, -1012, 74, C('#ffffff'), outline=OUT, ow=6)
    # shop window with posters
    rrect(ctx, -420, -900, 1020, 640, 6)
    fs(ctx, C('#cfe6ef'), 6)
    for i, (lab, col, xx) in enumerate((('LOTTO', '#e0b23a', -330), ('Zeitungen', '#3d7dd8', -60),
                                         ('Pakete hier!', '#2f9d5a', 250))):
        rrect(ctx, xx, -840, 230, 150, 8)
        fs(ctx, C(col), 4)
        text(ctx, lab, xx + 115, -755, 34 if len(lab) < 8 else 28, C('#ffffff'))
    for k in range(4):                          # stacked parcels behind the glass
        rrect(ctx, -380 + k * 150, -420 - (k % 2) * 60, 130, 110, 4)
        fs(ctx, C('#c99a5b'), 4)
    rrect(ctx, -420, -270, 1020, 270, 0)
    fs(ctx, C('#7d5b3d'), 6)
    shop_door(ctx, t, closed, blind, clerk)
    hours_sign(ctx)
    # sidewalk
    ctx.rectangle(-2000, 0, 4000, 1600)
    src(ctx, C('#c9c4bb'))
    ctx.fill()
    src(ctx, mix(C('#c9c4bb'), (0, 0, 0, 1), 0.12))
    ctx.set_line_width(3)
    for k in range(-2000, 2000, 170):
        ctx.move_to(k, 0)
        ctx.line_to(k - 300, 1600)
    for yy in (120, 330, 700):
        ctx.move_to(-2000, yy)
        ctx.line_to(2000, yy)
    ctx.stroke()
    ctx.rectangle(-2000, -10, 4000, 14)
    src(ctx, C('#8a8a8a'))
    ctx.fill()


def camping_chair(ctx, x):
    for dx in (-90, 80):
        ctx.move_to(x + dx, 0)
        ctx.line_to(x - dx * 0.6, -170)
        src(ctx, C('#5c6773'))
        ctx.set_line_width(12)
        ctx.stroke()
    rrect(ctx, x - 150, -480, 50, 320, 18)
    fs(ctx, C('#2f6b52'), 5)
    rrect(ctx, x - 130, SEAT_Y - 10, 250, 44, 16)
    fs(ctx, C('#2f6b52'), 5)


def mann_camp(ctx, t, x):
    """Camping man in his chair: lantern, rolled sleeping bag."""
    rrect(ctx, x - 330, -90, 160, 90, 40)
    fs(ctx, C('#3d7dd8'), 5)
    rrect(ctx, x + 200, -110, 60, 110, 10)
    fs(ctx, C('#3b3f46'), 4)
    ell(ctx, x + 230, -60, 22, 34)
    fs(ctx, C('#ffd75a'), 3)
    camping_chair(ctx, x)


def queue(ctx, t, skel_x=None):
    for i, key in enumerate(('q3', 'q2', 'q1', 'q0')):
        st = QUEUE[i]
        x = QX[key]
        ph = t * 0.7 + i
        shadow(ctx, x, 4, 120)
        kw = dict(expr='bored', blink=blink(t, i * 0.9), look=(0.4, 0.4), head_tilt=4 * math.sin(ph),
                  arm_f=(40, 90) if i % 2 == 0 else (10, 18), hold_f=upright(phone_prop) if i % 2 == 0 else None)
        figure(ctx, st, x, 0, 0.96, **kw)
    sx = QX['skel'] if skel_x is None else skel_x
    shadow(ctx, sx, 4, 120)
    figure(ctx, SKELETON, sx, 0, 0.96, expr='neutral', blink=0.0, arm_f=(38, 92), hold_f=card_in_hand,
           head_extra=skull_face, head_tilt=-6)
    cobweb(ctx, sx - 90, -320, 80, -1, 1)


def mann(ctx, t, **kw):
    x = QX['mann']
    mann_camp(ctx, t, x)
    kw.setdefault('expr', 'bored')
    kw.setdefault('mouth', mouth('mann', t))
    kw.setdefault('blink', blink(t, 2.2))
    kw.setdefault('arm_f', (30, 95))
    kw.setdefault('hold_f', thermos_cup)
    kw.setdefault('look', (-0.5, 0.1))
    seated(ctx, MANN, x, SEAT_Y, face=1, head_extra=beard_full, **kw)
    # blanket over the legs
    ctx.new_path()
    poly(ctx, [(x - 70, SEAT_Y - 30), (x + 170, SEAT_Y - 26), (x + 190, -40), (x + 40, -30), (x - 60, -60)])
    fs(ctx, C('#8a4f9e'), 5)
    src(ctx, (1, 1, 1, 0.35))
    ctx.set_line_width(5)
    for k in range(3):
        ctx.move_to(x - 40 + k * 70, SEAT_Y - 28)
        ctx.line_to(x - 30 + k * 80, -50)
    ctx.stroke()


def clerk_fn(t):
    def f(ctx):
        lt = t - LOCK
        x = kf(lt, [(0.0, SHOP_DOOR_X + 420), (0.2, SHOP_DOOR_X + 160), (1.6, SHOP_DOOR_X + 160),
                    (2.4, SHOP_DOOR_X + 520)])
        walking = lt < 0.2 or lt > 1.6
        reach = ss(0.15, 0.25, lt) * (1 - ss(1.4, 1.6, lt))
        figure(ctx, CLERK, x, 0, 0.95, face=-1, expr='bored', blink=blink(t, 0.5), look=(0.3, 0.2),
               walk=x / 30 if walking else None, arm_f=(lerp(10, 75, reach), lerp(18, 30, reach)),
               hand_f='point' if reach > 0.5 else None)
    return f


# ------------------------------------------------------------------ overlay text
def pill(ctx, lines, y, a=1.0, size=57, col=(1, 1, 1)):
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    wmax = max(ctx.text_extents(s).x_advance for s in lines)
    lh = size * 1.22
    hgt = lh * len(lines) + 30
    rrect(ctx, W / 2 - wmax / 2 - 36, y - size - 14, wmax + 72, hgt, 28)
    src(ctx, (0, 0, 0, 0.55 * a))
    ctx.fill()
    for i, s in enumerate(lines):
        text(ctx, s, W / 2, y + i * lh, size, (*col, a), outline=(0, 0, 0, a), ow=14)


def pov_banner(ctx, lines, top=250, maxw=780):
    """Hook banner: red rounded box, heavy white/yellow caps (TikTok POV style)."""
    ctx.save()
    ctx.select_font_face('Inter Display Black', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    size = 84
    ctx.set_font_size(size)
    wmax = max(ctx.text_extents(t).x_advance for t, _ in lines)
    size = min(size, size * maxw / wmax)
    ctx.set_font_size(size)
    wmax = max(ctx.text_extents(t).x_advance for t, _ in lines)
    lh = size * 1.08
    bw, bh = wmax + 76, lh * len(lines) + 44
    rrect(ctx, W / 2 - bw / 2 + 6, top + 8, bw, bh, 30)
    src(ctx, (0, 0, 0, 0.25))
    ctx.fill()
    rrect(ctx, W / 2 - bw / 2, top, bw, bh, 30)
    src(ctx, C('#d23f34'))
    ctx.fill()
    for i, (t, col) in enumerate(lines):
        ext = ctx.text_extents(t)
        ctx.move_to(W / 2 - ext.x_advance / 2, top + 22 + size * 0.86 + i * lh)
        src(ctx, C(col))
        ctx.show_text(t)
    ctx.restore()


def pov_line(ctx, parts, top=252, maxw=800):
    """Same red POV style, one line with coloured segments (stays on top during the video)."""
    ctx.save()
    ctx.select_font_face('Inter Display Black', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(60)
    w = sum(ctx.text_extents(t).x_advance for t, _ in parts)
    size = min(60, 60 * maxw / w)
    ctx.set_font_size(size)
    w = sum(ctx.text_extents(t).x_advance for t, _ in parts)
    bw, bh = w + 60, size * 1.0 + 40
    rrect(ctx, W / 2 - bw / 2 + 5, top + 6, bw, bh, 24)
    src(ctx, (0, 0, 0, 0.25))
    ctx.fill()
    rrect(ctx, W / 2 - bw / 2, top, bw, bh, 24)
    src(ctx, C('#d23f34'))
    ctx.fill()
    x = W / 2 - w / 2
    for t, col in parts:
        ctx.move_to(x, top + 20 + size * 0.84)
        src(ctx, C(col))
        ctx.show_text(t)
        x += ctx.text_extents(t).x_advance
    ctx.restore()


def title_text(ctx, t):
    if t >= BLACK:
        return
    if t < STAIR:
        a = 1.0
        pop = 1 + 0.18 * math.exp(-t * 9) * math.sin(t * 30)
        ctx.save()
        ctx.translate(W / 2, 0)
        ctx.scale(pop, pop)
        ctx.translate(-W / 2, 0)
        pov_banner(ctx, [('POV: DU WARTEST', '#ffffff'), ('AUF DEIN PAKET', '#ffd84a'),
                         ('DIREKT AN DER TÜR', '#ffd84a')])
        ctx.restore()
    else:
        pov_banner(ctx, [('POV: DEIN PAKET', '#ffffff'), ('IN DEUTSCHLAND', '#ffd84a')], maxw=600)
    if HOME2 <= t < DING + 0.2:
        a = clamp((t - HOME2) / 0.12) * (1 - ss(DING, DING + 0.2, t))
        rrect(ctx, W / 2 - 330, 1290, 660, 84, 30)
        fs(ctx, C('#e8c04a', a), 6)
        text(ctx, 'Neu bestellt. Tag 2.', W / 2, 1352, 52, C('#3a2700', a))


# ------------------------------------------------------------------ shots
def chair_x(t):
    return kf(t, [(0.0, -180.0), (0.3, -20.0), (0.5, 10.0), (0.65, -5.0)], ease=lambda k: eo(k))


def shot_flur(F, t):
    """Kevin rolls up to the door on his office chair. Coffee + phone. 'Heute kriegen die mich nicht!'"""
    cam = Cam(120, -390, 0.86)
    F.draw(cam, lambda c: flur(c, t))
    F.blur(0.8)
    x = chair_x(t)
    roll = t < 0.5
    slosh = math.sin(t * 30) * math.exp(-max(0, t - 0.45) * 6) * (t > 0.45)
    sip = ss(4.30, 4.45, t) * (1 - ss(4.75, 4.9, t)) if t < STAIR else 0
    kw = dict(expr='smug' if t > 0.7 else 'grin', look=(0.8, 0.0), lean=-6 - 4 * slosh,
              arm_f=(lerp(45, 70, sip), lerp(85, 150, sip)), hold_f=cup_in_hand(t),
              arm_b=(20, 80), hold_b=upright(phone_prop), head_tilt=4 * slosh)
    if K1 + 1.85 < t < K1 + 3.8:      # "Ich sitze direkt an der Tür!" – pats the door frame
        kw['arm_b'] = (lerp(20, 95, ss(K1 + 1.85, K1 + 2.1, t)), 20)
        kw['hold_b'] = None
        kw['hand_b'] = 'point'
    F.hero(cam, lambda c: (office_chair(c, x, wob=0.04 * slosh), kevin(c, t, x, sit=True, legs_fwd=130, **kw)), ga=0.0)
    if roll:
        speed_lines(F.ctx, t, 0.6 * (1 - t / 0.5))


def bote_x(t):
    return kf(t, [(STAIR, -1150.0), (BOTE_STOP, -150.0), (LEAVE, -150.0), (LEAVE + 0.9, -1250.0)], ease=ss)


def shot_treppe(F, t):
    """Stairwell: the Paketbote doesn't ring. Card on the door, proof photo, 'Mission erfolgreich.'"""
    push = ss(NOTE_CU, NOTE_CU + 0.35, t) * (1 - ss(NOTE_CU_END - 0.35, NOTE_CU_END, t))
    cam = Cam(lerp(20, 60, push), lerp(-385, -430, push), lerp(0.90, 1.32, push))
    note = 1.0 if t >= STICK else 0.0
    F.draw(cam, lambda c: treppe(c, t, note=note))
    F.blur(0.6)
    x = bote_x(t)
    walking = t < BOTE_STOP or t > LEAVE
    face = -1 if t > LEAVE else 1
    sw = math.sin(x / 34) * 28 if walking else 0
    bell = ss(BELL_A, BELL_A + 0.3, t) * (1 - ss(BELL_B, BELL_B + 0.2, t))
    stick = ss(STICK - 0.3, STICK, t) * (1 - ss(STICK + 0.25, STICK + 0.5, t))
    photo = ss(PHOTO - 0.35, PHOTO - 0.1, t) * (1 - ss(PHOTO + 0.6, PHOTO + 0.9, t))
    flash = clamp(1 - abs(t - PHOTO) / 0.08) if abs(t - PHOTO) < 0.08 else 0.0
    sneak = t < BOTE_STOP
    kw = dict(walk=x / 34 if walking else None, stride=45 if sneak else 60, lift=62 if sneak else 30,
              lean=12 if sneak else 0, look=(0.8, 0.0), arm_b=(-sw * 0.3 + 30, 70),
              hold_b=lambda c: parcel(c, s=0.75), face=face)
    if sneak:
        kw.update(arm_f=(70, 60), hand_f='open')
    if bell > 0:
        kw.update(arm_f=(lerp(10, 82, bell), lerp(18, 4, bell)), hand_f='point', look=(0.9, -0.3))
    elif stick > 0:
        kw.update(arm_f=(lerp(10, 88, stick), lerp(18, 6, stick)), hand_f='open', look=(0.9, -0.1))
    elif photo > 0:
        kw.update(arm_f=(lerp(10, 88, photo), lerp(18, 2, photo)), hold_f=upright(phone_flash(flash)), look=(0.9, -0.1))
    elif not sneak:
        kw.update(arm_f=(sw, 18))
    shades = ss(SHADES, SHADES + 0.25, t)
    F.hero(cam, lambda c: bote(c, t, x, shades=shades, **kw), ga=0.0)
    ctx = F.ctx
    if STAIR + 0.15 <= t < BOTE_STOP + 0.1:
        a = clamp((t - STAIR - 0.15) / 0.1)
        sx, sy = cam.to_screen(x, -860)
        sx = max(sx, 330)
        text(ctx, '*schleich* *schleich*', sx, sy + 8 * math.sin(t * 20), 44, C('#ffffff', a), outline=(0, 0, 0, a), ow=8)
    if SLURP <= t < SLURP + 0.9:      # Kevin is right behind the door …
        a = clamp((t - SLURP) / 0.1) * (1 - ss(SLURP + 0.7, SLURP + 0.9, t))
        sx, sy = cam.to_screen(S_DOOR_X + S_DOOR_W * 0.5, -250)
        text(ctx, '*schlürf*', sx, sy - 20 * (t - SLURP), 50, C('#7b4f31', a), outline=(1, 1, 1, a), ow=10)
    if STICK <= t < STICK + 0.35:
        a = 1 - (t - STICK) / 0.35
        sx, sy = cam.to_screen(S_DOOR_X + 230, -560)
        text(ctx, 'KLATSCH!', sx, sy, 62, C('#e2392f', a), outline=(1, 1, 1, a), ow=12)
    if flash > 0:
        ctx.set_source_rgba(1, 1, 1, 0.6 * flash)
        ctx.paint()


def shot_note_cu(F, t):
    """Short, controlled punch-in on the card – then straight back."""
    lt = t - NOTE_CU
    z = lerp(2.55, 2.45, eo(lt / 0.8))
    cam = Cam(S_DOOR_X + S_DOOR_W * 0.5, -470, z)
    F.draw(cam, lambda c: treppe(c, t, note=1.0))


def kevin_out_x(t):
    return kf(t, [(OPEN, S_DOOR_X + 200.0), (OPEN + 0.5, S_DOOR_X - 140.0)], ease=ss)


def shot_open(F, t):
    """Door opens, Kevin comes out, looks around, finds the card, reads it, looks at us."""
    lt = t - OPEN
    open_k = ss(OPEN, OPEN + 0.3, t) * 0.62
    grabbed = t >= GRAB
    note = 0.0 if grabbed else 1.0
    zin = ss(LOOKCAM, LOOKCAM + 0.25, t)
    cam = Cam(lerp(20, S_DOOR_X - 140, zin), lerp(-385, -430, zin), lerp(0.90, 1.05, zin))
    shout = ss(K2, K2 + 0.15, t)
    cam = cam.shaken(9 * shout * (1 - ss(K2 + 2.9, K2 + 3.1, t)), t)
    F.draw(cam, lambda c: treppe(c, t, open_k=open_k, note=note))
    F.blur(0.6)
    x = kevin_out_x(t)
    looking = OPEN + 0.5 < t < GRAB - 0.2
    face = -1 if (looking and math.sin((t - OPEN) * 7) > 0) else 1
    reading = ss(GRAB + 0.1, GRAB + 0.3, t)
    kw = dict(expr='grin', look=(0.8, -0.1), face=face, walk=x / 30 if lt < 0.5 else None,
              arm_b=(20, 85), hold_b=cup_in_hand(t), arm_f=(10, 18))
    if t > GRAB - 0.25:
        kw.update(face=1, expr='neutral', look=(0.9, -0.2),
                  arm_f=(lerp(70, 55, reading), lerp(10, 100, reading)), hand_f=None if grabbed else 'open')
        if grabbed:
            kw['hold_f'] = card_in_hand
    if t > LOOKCAM:
        kw.update(expr='shock', look=(-0.1, 0.0), turn=-0.5)
    if t > K2:
        sp = mouth('kevin', t)
        kw.update(expr='shout', turn=-0.5, look=(0, 0), sweat=0.6, hold_f=None, hand_f='point',
                  arm_b=(lerp(20, 140, shout), lerp(85, 120, shout)), arm_f=(lerp(55, 96, shout), lerp(100, 88, shout)),
                  hold_b=cup_in_hand(t), squash=1 + 0.03 * sp,
                  brow_extra=10, head_tilt=3 * math.sin(t * 40) * shout)
    F.hero(cam, lambda c: kevin(c, t, x, **kw), ga=0.0)


def shot_run(F, t):
    """Wind-up and zip off (dust cloud), card flutters down."""
    lt = t - RUN
    cam = Cam(20, -385, 0.90)
    F.draw(cam, lambda c: treppe(c, t, open_k=0.62))
    F.blur(0.6)
    windup = lt < 0.3
    x = S_DOOR_X - 140 if windup else lerp(S_DOOR_X - 140, -1600, eo((lt - 0.3) / 0.25))
    if x > -1500:
        F.hero(cam, lambda c: kevin(c, t, x, face=-1, walk=lt * 60, stride=80, lift=50, lean=-14,
                                    expr='shout', mouth=0.3, look=(0.9, 0), arm_f=(70, 120), arm_b=(-60, 40)),
                   ga=0.0)
    ctx = F.ctx
    if lt > 0.3:
        sx, sy = cam.to_screen(S_DOOR_X - 140, -60)
        for k in range(7):
            r = 60 + 40 * k * eo(lt - 0.3)
            ell(ctx, sx - k * 90 * eo(lt), sy - 30 * (k % 2), r, r * 0.7)
            src(ctx, (0.85, 0.8, 0.72, 0.85 * (1 - clamp((lt - 0.3) / 0.4))))
            ctx.fill()
        speed_lines(ctx, t, 0.5 * (1 - clamp((lt - 0.3) / 0.3)))


def kevin_shop_x(t):
    return kf(t, [(SHOP, -1500.0), (SHOP + 0.6, QX['kevin'] - 30.0), (SHOP + 0.8, float(QX['kevin']))], ease=lambda k: eo(k))


def shop_scene(t, kevin_kw, skel=True, closed=0.0, blind=0.0, clerk=False, extra=None):
    def draw(c):
        queue(c, t)
        mann(c, t)
        kevin(c, t, kevin_shop_x(t), **kevin_kw)
        if extra:
            extra(c)
    return draw


def shot_shop(F, t):
    """Kevin arrives at the end of a monster queue. Camping man: 'Ich warte seit gestern.'"""
    lt = t - SHOP
    two = ss(K3 - 0.4, K3 - 0.1, t)
    pan = kf(t, [(SHOP, 430.0), (SHOP + 0.9, -170.0)])
    cam = Cam(lerp(pan, -480, two), lerp(-560, -410, two), lerp(0.62, 0.92, two))
    F.draw(cam, lambda c: street(c, t))
    F.blur(0.5)
    x = kevin_shop_x(t)
    arriving = lt < 0.6
    pant = ss(SHOP + 0.7, SHOP + 0.9, t) * (1 - ss(K3 - 0.1, K3 + 0.1, t))
    gulp = ss(GULP, GULP + 0.12, t)
    kw = dict(expr='shock' if arriving else 'nervous', look=(0.8, 0.1), walk=x / 30 if arriving else None,
              stride=80, lift=50, lean=-12 if arriving else 18 * pant, sweat=0.8,
              arm_f=(lerp(10, -20, pant), lerp(18, 60, pant)), arm_b=(lerp(8, -25, pant), lerp(18, 60, pant)),
              head_tilt=6 * pant * math.sin(t * 18))
    if t > K3 - 0.1:
        kw.update(expr='nervous', look=(0.9, 0.2), lean=4, arm_f=(70, 40), hand_f='open')
    if t > M1:
        kw.update(expr='shock', look=(0.9, 0.2), arm_f=(15, 30), hand_f=None)
    if t > GULP:
        kw.update(expr='nervous', look=(0.0, 0.0), turn=-0.5, squash=1 - 0.03 * math.sin(clamp((t - GULP) / 0.3) * math.pi))
    mk = dict(look=(-0.9, 0.0)) if t > K3 + 0.6 else {}
    F.hero(cam, lambda c: (queue(c, t), mann(c, t, **mk), kevin(c, t, x, **kw)), ga=0.0)
    ctx = F.ctx
    if GULP + 0.05 <= t < GULP + 0.6:
        a = 1 - (t - GULP - 0.05) / 0.55
        sx, sy = cam.to_screen(x + 90, -760)
        text(ctx, '*schluck*', sx, sy, 54, C('#ffffff', a), outline=(0, 0, 0, a), ow=10)


def shot_skel(F, t):
    """Pan to the front of the queue: a skeleton holding its Abholschein."""
    lt = t - SKEL_SHOT
    cam = Cam(lerp(-200, QX['skel'] + 40, eo(lt / 0.5)), -420, lerp(0.92, 1.1, eo(lt / 0.5)))
    F.draw(cam, lambda c: street(c, t))
    F.blur(0.5)
    F.hero(cam, lambda c: (queue(c, t), mann(c, t)), ga=0.0)


def shot_sign(F, t):
    lt = t - SIGN
    z = lerp(1.2, 1.24, eo(lt / 2.0))
    cam = Cam(SHOP_DOOR_X + 330, -470, z)
    F.draw(cam, lambda c: street(c, t))
    F.blur(0.5)
    F.hero(cam, lambda c: (queue(c, t), mann(c, t)), ga=0.0)


KCAM = (-560, -500, 1.0)       # Kevin medium shot at the end of the queue (head low enough for badges)


def clock_badge(ctx, t):
    lt = t - WATCH
    sec = 57 + min(3, int((lt + 0.05) / 0.4))
    rolled = t >= ROLL
    label = '12:01 Uhr' if rolled else f'12:00:{sec:02d}'
    k = back_out(clamp((t - ROLL) / 0.2)) if rolled else back_out(clamp(lt / 0.2))
    ctx.save()
    ctx.translate(W / 2, 530)
    ctx.scale(max(k, 0.01), max(k, 0.01))
    rrect(ctx, -250, -70, 500, 120, 34)
    src(ctx, (0, 0, 0, 0.7))
    ctx.fill()
    # little clock icon
    ell(ctx, -195, -10, 38, 38)
    fs(ctx, C('#fbfaf6'), 6)
    ang = (0 if rolled else sec) / 60 * TAU
    ctx.move_to(-195, -10)
    ctx.line_to(-195, -40)
    ctx.move_to(-195, -10)
    ctx.line_to(-195 + math.sin(ang) * 30, -10 - math.cos(ang) * 30)
    src(ctx, C('#d8322b'))
    ctx.set_line_width(5)
    ctx.stroke()
    text(ctx, label, -135, 12, 62 if rolled else 58, C('#ff4d4d') if rolled else C('#ffffff'),
         outline=OUT, ow=10, align=0.0)
    ctx.restore()
    if rolled and t < ROLL + 0.12:
        ctx.set_source_rgba(1, 0.2, 0.2, 0.3 * (1 - (t - ROLL) / 0.12))
        ctx.paint()


def shot_watch(F, t):
    """Kevin looks at his watch: 12:00:57 … 12:01 – whole scene stays visible."""
    cam = Cam(*KCAM)
    F.draw(cam, lambda c: street(c, t))
    F.blur(1.5)
    raise_k = ss(WATCH, WATCH + 0.25, t)
    kw = dict(expr='nervous' if t < ROLL else 'shock', look=(0.5, 0.7), sweat=0.7,
              arm_f=(lerp(10, 0, raise_k), lerp(18, 150, raise_k)), hand_f='fist', arm_b=(10, 18))
    F.hero(cam, lambda c: (queue(c, t), mann(c, t, look=(-0.6, 0.0)), kevin(c, t, QX['kevin'], **kw)), ga=0.0)
    clock_badge(F.ctx, t)


def watch_insert(F, t):
    """(unused) Kevin's wrist, analog watch with ticking second hand: 12:00:57 … 12:01."""
    ctx = F.ctx
    F.draw(Cam(-480, -410, 0.92), lambda c: street(c, t))
    F.blur(6)
    ctx.set_source_rgba(0, 0, 0, 0.25)
    ctx.paint()
    lt = t - WATCH
    sec = 57 + min(3, int((lt + 0.05) / 0.4))
    rolled = t >= ROLL
    cx, cy = W / 2, 860
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(-0.12)
    ctx.scale(0.95, 0.95)
    # sleeve + wrist + hand
    rrect(ctx, -700, -95, 520, 190, 60)
    fs(ctx, KEVIN['top'], 8)
    rrect(ctx, -220, -78, 420, 156, 70)
    fs(ctx, KEVIN['skin'], 7)
    ell(ctx, 230, 0, 120, 100)
    fs(ctx, KEVIN['skin'], 7)
    # strap
    rrect(ctx, -70, -110, 140, 220, 20)
    fs(ctx, C('#3a2a20'), 6)
    r = 165
    ell(ctx, 0, 0, r * 1.12, r * 1.12)
    fs(ctx, C('#b9c3cc'), 8)
    ell(ctx, 0, 0, r, r)
    fs(ctx, C('#fbfaf6'), 5)
    for k in range(60):
        a = k / 60 * TAU
        big = k % 5 == 0
        r0 = r * (0.80 if big else 0.88)
        ctx.move_to(math.sin(a) * r0, -math.cos(a) * r0)
        ctx.line_to(math.sin(a) * r * 0.94, -math.cos(a) * r * 0.94)
        src(ctx, OUT)
        ctx.set_line_width(6 if big else 2.5)
        ctx.stroke()
    for n, k in ((12, 0), (3, 3), (6, 6), (9, 9)):
        a = k / 12 * TAU
        text(ctx, str(n), math.sin(a) * r * 0.62, -math.cos(a) * r * 0.62 + r * 0.11, r * 0.28, OUT)
    minute = 1 if rolled else 0
    hr_ang = (12 + minute / 60) / 12 * TAU
    mn_ang = minute / 60 * TAU
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for ang, ln, wd in ((hr_ang, 0.48, 16), (mn_ang, 0.76, 10)):
        ctx.move_to(-math.sin(ang) * 14, math.cos(ang) * 14)
        ctx.line_to(math.sin(ang) * r * ln, -math.cos(ang) * r * ln)
        src(ctx, OUT)
        ctx.set_line_width(wd)
        ctx.stroke()
    sa = (0 if rolled else sec) / 60 * TAU
    ctx.move_to(-math.sin(sa) * 30, math.cos(sa) * 30)
    ctx.line_to(math.sin(sa) * r * 0.84, -math.cos(sa) * r * 0.84)
    src(ctx, C('#d8322b'))
    ctx.set_line_width(5)
    ctx.stroke()
    ell(ctx, 0, 0, 12, 12)
    src(ctx, C('#d8322b'))
    ctx.fill()
    ctx.restore()
    # digital readout under the watch
    label = '12:01' if rolled else f'12:00:{sec:02d}'
    k = back_out(clamp((t - ROLL) / 0.2)) if rolled else 1.0
    ctx.save()
    ctx.translate(W / 2, 1110)
    ctx.scale(k, k)
    rrect(ctx, -230, -78, 460, 112, 30)
    src(ctx, (0, 0, 0, 0.6))
    ctx.fill()
    text(ctx, label + (' Uhr' if rolled else ''), 0, 10, 72 if rolled else 64,
         C('#ff4d4d') if rolled else C('#ffffff'), outline=OUT, ow=10)
    ctx.restore()
    if rolled and t < ROLL + 0.12:
        ctx.set_source_rgba(1, 0.2, 0.2, 0.4 * (1 - (t - ROLL) / 0.12))
        ctx.paint()


def shot_lock(F, t):
    """Clerk locks the door at 12:01 sharp, flips the sign, blind comes down."""
    cam = Cam(470, -490, 0.66)
    closed = ss(FLIP, FLIP + 0.3, t)
    blind = ss(FLIP + 0.25, FLIP + 0.65, t) * 0.55
    F.draw(cam, lambda c: street(c, t, closed=closed, blind=blind, clerk=clerk_fn(t)))
    F.blur(0.5)
    kw = dict(expr='shock', look=(0.9, -0.1), arm_f=(15, 30), arm_b=(10, 18))
    F.hero(cam, lambda c: (queue(c, t), mann(c, t), kevin(c, t, QX['kevin'], **kw)), ga=0.0)
    if KEY <= t < KEY + 0.4:
        sx, sy = cam.to_screen(SHOP_DOOR_X + 40, -460)
        text(F.ctx, '*klick*', sx, sy - 40, 52, C('#ffffff', 1 - (t - KEY) / 0.4), outline=(0, 0, 0, 1 - (t - KEY) / 0.4), ow=10)


def shot_rage(F, t):
    """'Das ist doch nicht euer ERNST!' – Kevin medium shot, closed shop behind."""
    lt = t - K4
    cam = Cam(*KCAM)
    cam = cam.shaken(7 * ss(K4 + 1.1, K4 + 1.2, t) * (1 - ss(K4 + 1.9, K4 + 2.1, t)), t)
    F.draw(cam, lambda c: street(c, t, closed=1.0, blind=0.55))
    F.blur(1.5)
    up = ss(K4, K4 + 0.25, t)
    phone_out = ss(BUZZ, BUZZ + 0.3, t)
    kw = dict(expr='shout', look=(0, 0), turn=-0.5, arm_f=(lerp(15, 155, up), lerp(30, 12, up)),
              arm_b=(lerp(10, -155, up), lerp(18, -12, up)), hand_f='fist', hand_b='fist', brow_extra=12,
              head_tilt=3 * math.sin(t * 30) * up)
    if t > K4 + 2.1:
        kw.update(expr='nervous', arm_f=(lerp(15, 45, phone_out), lerp(30, 120, phone_out)), hand_f=None,
                  hold_f=upright(phone_prop) if phone_out > 0.3 else None, arm_b=(10, 18), hand_b=None,
                  look=(0.6, 0.6), turn=0.0)
    F.hero(cam, lambda c: (queue(c, t), mann(c, t, look=(-0.6, 0.0)), kevin(c, t, QX['kevin'], **kw)), ga=0.0)
    if BUZZ <= t < PHONE:
        sx, sy = cam.to_screen(QX['kevin'] + 150, -520)
        for k in range(3):
            ctx = F.ctx
            ctx.arc(sx, sy, 30 + k * 20, -0.6, 0.6)
            src(ctx, (1, 1, 1, 0.9))
            ctx.set_line_width(6)
            ctx.stroke()


def wrap(ctx, s, size, maxw):
    ctx.set_font_size(size)
    out, line = [], ''
    for w in s.split():
        cand = (line + ' ' + w).strip()
        if ctx.text_extents(cand).x_advance > maxw and line:
            out.append(line)
            line = w
        else:
            line = cand
    out.append(line)
    return out


def shot_sms(F, t):
    """Kevin reads the SMS on his phone; the message appears as a big bubble above him."""
    cam = Cam(*KCAM)
    F.draw(cam, lambda c: street(c, t, closed=1.0, blind=0.55))
    F.blur(1.5)
    kw = dict(expr='nervous', arm_f=(45, 120), hold_f=upright(phone_prop), arm_b=(10, 18),
              look=(0.6, 0.6), sweat=0.6)
    F.hero(cam, lambda c: (queue(c, t), mann(c, t, look=(-0.6, 0.0)), kevin(c, t, QX['kevin'], **kw)), ga=0.0)
    ctx = F.ctx
    lt = t - PHONE
    k = back_out(clamp(lt / 0.25))
    ctx.save()
    ctx.translate(W / 2, 455)
    ctx.scale(max(k, 0.01), max(k, 0.01))
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    msg = 'Leider konnten wir Sie nicht antreffen. Ihr Paket geht zurück an den Absender.'
    lines = wrap(ctx, msg, 40, 720)
    bh = 92 + len(lines) * 52
    rrect(ctx, -410, 0, 820, bh, 36)
    fs(ctx, C('#ffffff'), 6)
    ell(ctx, -350, 44, 24, 24)
    fs(ctx, C('#c8302a'), 3)
    text(ctx, 'P', -350, 54, 26, C('#ffffff'))
    text(ctx, 'PAKETDIENST · SMS', -312, 56, 30, C('#c8302a'), align=0.0)
    for i, ln in enumerate(lines):
        text(ctx, ln, -370, 122 + i * 52, 40, C('#1d1d1d'), align=0.0)
    # tail pointing down to Kevin's phone
    ctx.move_to(-150, bh - 3)
    ctx.line_to(-200, bh + 50)
    ctx.line_to(-90, bh - 3)
    fs(ctx, C('#ffffff'), 6)
    ctx.restore()


def phone_insert(F, t):
    """(unused) Kevin's phone, big and readable: SMS from the Paketdienst."""
    ctx = F.ctx
    F.draw(Cam(-560, -430, 1.0), lambda c: street(c, t, closed=1.0, blind=0.55))
    F.blur(6)
    ctx.set_source_rgba(0, 0, 0, 0.3)
    ctx.paint()
    lt = t - PHONE
    k = back_out(clamp(lt / 0.25))
    ctx.save()
    ctx.translate(W / 2, 1000 + 40 * (1 - k))
    ctx.scale(lerp(0.75, 0.92, k), lerp(0.75, 0.92, k))
    rrect(ctx, -330, -560, 660, 1120, 70)
    fs(ctx, C('#1b1d22'), 8)
    rrect(ctx, -300, -530, 600, 1060, 50)
    src(ctx, C('#f2f2f7'))
    ctx.fill()
    rrect(ctx, -300, -530, 600, 150, 50)
    src(ctx, C('#e4e4ea'))
    ctx.fill()
    ell(ctx, 0, -470, 34, 34)
    fs(ctx, C('#c8302a'), 3)
    text(ctx, 'P', 0, -457, 36, C('#ffffff'))
    text(ctx, 'PAKETDIENST', 0, -405, 30, C('#1d1d1d'))
    text(ctx, 'Heute 12:03', 0, -330, 26, C('#8a8a8a'))
    msg = 'Leider konnten wir Sie nicht antreffen. Ihr Paket geht zurück an den Absender.'
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    lines = wrap(ctx, msg, 40, 460)
    bh = len(lines) * 54 + 50
    show = clamp((lt - 0.25) / 0.2)
    if show > 0:
        rrect(ctx, -270, -290, 520, bh, 32)
        src(ctx, C('#e5e5ea', show))
        ctx.fill()
        for i, ln in enumerate(lines):
            text(ctx, ln, -240, -230 + i * 54, 40, C('#1d1d1d', show), align=0.0)
    rrect(ctx, -250, 430, 500, 60, 30)
    fs(ctx, C('#ffffff'), 3)
    text(ctx, 'Nachricht', -200, 470, 26, C('#9a9a9a'), align=0.0)
    ctx.restore()


def shot_sms_react(F, t):
    """'Ich war doch gerade beim Paket!' – behind him the Paketbote carries his parcel away."""
    cam = Cam(*KCAM)
    F.draw(cam, lambda c: street(c, t, closed=1.0, blind=0.55))
    F.blur(1.5)
    grab_x = QX['kevin'] + 215.0
    bx = kf(t, [(K5 - 0.1, 750.0), (K5 + 0.75, grab_x), (HOME2 - 0.45, grab_x), (HOME2, grab_x - 40)], ease=lambda k: k)
    walking = t < K5 + 0.75 or t > HOME2 - 0.45
    grab = ss(K5 + 0.6, K5 + 0.8, t)
    kw = dict(expr='shout', look=(0.9, 0.0), arm_b=(25, 55), hold_b=upright(phone_prop), brow_extra=8,
              arm_f=(lerp(15, 82, grab), lerp(30, 8, grab)), hand_f='fist' if grab > 0.5 else 'open',
              lean=-6 * grab)

    def draw(c):
        queue(c, t)
        mann(c, t, look=(-0.6, 0.0))
        bote(c, t, bx, y=30, s=0.96, face=-1, walk=bx / 30 if walking else None, stride=55, lift=26,
             shades=1.0, mouth=0.0, look=(-0.9 if grab > 0.5 else 0.9, 0.0),
             arm_f=(40, 90), hold_f=upright(lambda cc: parcel(cc, 'KEVIN', 0.9)), arm_b=(30, 70))
        kevin(c, t, QX['kevin'], **kw)
    F.hero(cam, draw, ga=0.0)


def treppe_beyond(t, bote_kw):
    """What Kevin sees through the open door: stairwell + Paketbote."""
    def f(c):
        c.save()
        c.translate(DOOR_X + DOOR_W / 2, 0)
        c.rectangle(-400, -2000, 800, 2000)
        src(c, C('#eee6cf'))
        c.fill()
        c.rectangle(-400, -560, 800, 560)
        src(c, C('#7fa88a'))
        c.fill()
        c.rectangle(-400, -8, 800, 20)
        src(c, C('#bfb6a6'))
        c.fill()
        c.restore()
    return f


KX2 = 150.0      # where Kevin stands after jumping up
BX2 = 500.0      # Paketbote in the doorway


def forehead_card(ctx, cx, cy, rx, ry, lw):
    ctx.save()
    ctx.translate(cx + rx * 0.16, cy - ry * 0.74)
    ctx.rotate(-0.07)
    notice_card(ctx, 250, 150, lines=['WIR HABEN SIE', 'LEIDER NICHT', 'ANGETROFFEN.'], big=True, size=25)
    ctx.restore()


def finale(F, t, cam, blur=0.6):
    """Re-ordered. Ding-dong! Kevin jumps up, rips the door open … card slapped on his forehead."""
    open_k = ss(OPEN2, OPEN2 + 0.2, t)
    slap = t >= SLAP
    hit = clamp((t - SLAP) / 0.25)
    F.draw(cam, lambda c: flur(c, t, open_k=open_k, beyond=treppe_beyond(t, None), ready=True))
    F.blur(blur)
    # ---- Kevin
    if t < JUMP:
        kw = dict(expr='neutral', look=(0.9, 0.0), arm_f=(40, 90), arm_b=(30, 70), lean=6, head_extra=headband,
                  blink=0.0 if t > DING else blink(t, 0.3))
        if t > DING:
            kw.update(expr='shock', look=(0.9, -0.3))

        def kdraw(c):
            office_chair(c, -20)
            kevin(c, t, -20, sit=True, legs_fwd=130, **kw)
    else:
        jk = clamp((t - JUMP) / 0.35)
        kx = lerp(-20, KX2, ss(0, 1, jk))
        jumpy = math.sin(jk * math.pi) * 110
        reach = ss(OPEN2 - 0.2, OPEN2, t) * (1 - ss(OPEN2 + 0.25, OPEN2 + 0.45, t))
        kw = dict(expr='grin', look=(0.9, -0.1), mouth=0.0, head_extra=headband, walk=None if jk >= 1 else jk * 6,
                  arm_f=(lerp(150, 80, reach), lerp(20, -5, reach)), arm_b=(140, 25), hand_f='open', hand_b='open')
        if t > OPEN2 + 0.4:
            kw.update(arm_f=(62, 30), arm_b=(55, 30), lean=6)                # "for me?!" – arms out
        if slap:
            frozen = t > FROZEN + 0.9
            kw.update(expr='neutral' if frozen else 'grin', look=(0.0, 0.0),
                      head_extra=lambda *a: (headband(*a), forehead_card(*a)),
                      head_tilt=-7 * (1 - hit) - 2, lean=6 - 8 * (1 - hit), squash=1.0,
                      arm_f=(lerp(62, 12, hit), lerp(30, 8, hit)), arm_b=(lerp(55, 10, hit), lerp(30, 8, hit)),
                      blink=1.0 if FROZEN + 0.6 < t < FROZEN + 0.74 else 0.0)

        def kdraw(c):
            office_chair(c, -20)
            kevin(c, t, kx, y=-jumpy, **kw)
    # ---- Paketbote (only once the door is open; clipped so he never shows through the wall)
    card_k = ss(CARD_OUT, CARD_OUT + 0.3, t)
    windup = ss(SLAP - 0.2, SLAP - 0.08, t)
    strike = ss(SLAP - 0.08, SLAP, t) * (1 - ss(SLAP + 0.1, SLAP + 0.28, t))
    leaving = t > FROZEN + 1.1
    snap = ss(FROZEN + 0.1, FROZEN + 0.35, t) * (1 - ss(FROZEN + 0.85, FROZEN + 1.05, t))
    snap_flash = clamp(1 - abs(t - (FROZEN + 0.6)) / 0.08) if abs(t - (FROZEN + 0.6)) < 0.08 else 0.0
    step = ss(SLAP - 0.3, SLAP - 0.06, t) * (1 - ss(SLAP + 0.12, SLAP + 0.4, t))
    bx = BX2 - 135 * step
    if leaving:
        bx = kf(t, [(FROZEN + 1.1, BX2), (FROZEN + 2.0, BX2 + 560)], ease=ss)
    bkw = dict(face=-1, look=(0.9, -0.15), arm_b=(10, 18), mouth=0.0,
               arm_f=(lerp(lerp(10, 45, card_k), 30, windup), lerp(lerp(8, 70, card_k), 110, windup)),
               hold_f=card_in_hand if (card_k > 0.3 and t < SLAP - 0.05) else None)
    if strike > 0:
        bkw.update(arm_f=(lerp(30, 150, strike), lerp(110, 0, strike)), hand_f='open', hold_f=None)
    if snap > 0 and not leaving:
        bkw.update(arm_f=(lerp(10, 86, snap), lerp(18, 4, snap)), hold_f=upright(phone_flash(snap_flash)),
                   look=(-0.9, -0.1))
    if leaving:
        bkw.update(face=1, walk=bx / 30, stride=55, lift=26, arm_f=(10, 18), look=(0.9, 0.0))

    def bdraw(c):
        if open_k < 0.25:
            return
        c.save()
        c.rectangle(-3000, -3000, DOOR_X + DOOR_W + 3000, 3100)
        c.clip()
        bote(c, t, bx, **bkw)
        c.restore()
    F.hero(cam, lambda c: (kdraw(c), bdraw(c)), ga=0.0)
    ctx = F.ctx
    if DING <= t < DING + 0.8:
        a = 1 - (t - DING) / 0.8
        text(ctx, 'DING DONG!', W / 2 + 220, 560 - 30 * (t - DING), 56, C('#ffe14d', a), outline=(0, 0, 0, a), ow=12)
    if snap_flash > 0:
        ctx.set_source_rgba(1, 1, 1, 0.55 * snap_flash)
        ctx.paint()
    if FROZEN + 0.6 <= t < FROZEN + 1.5:
        a = clamp((t - FROZEN - 0.6) / 0.1) * (1 - ss(FROZEN + 1.3, FROZEN + 1.5, t))
        rrect(ctx, W / 2 - 300, 470, 600, 92, 30)
        fs(ctx, C('#2e9d52', a), 6, out=(0, 0, 0, a))
        text(ctx, 'ZUGESTELLT ✓', W / 2, 536, 58, C('#ffffff', a), outline=(0, 0, 0, a), ow=8)
    if slap and t < SLAP + 0.15:
        hx, hy = cam.to_screen(KX2 + 20, -660)
        radial_lines(ctx, hx, hy, 1 - (t - SLAP) / 0.15, t, col=(1, 1, 1))
        text(ctx, 'KLATSCH!', W / 2, 560, 86, C('#e2392f'), outline=(1, 1, 1, 1), ow=14)


def shot_home2(F, t):
    cam = Cam(160, -390, 0.86)
    hit = clamp((t - SLAP) / 0.25)
    cam = cam.shaken(10 * (1 - hit) * (t >= SLAP), t)
    finale(F, t, cam)


def shot_face_cu(F, t):
    """Controlled close-up: the card on Kevin's forehead (the punchline)."""
    lt = t - FACE_CU
    z = lerp(1.1, 1.14, eo(lt / 2.0))
    finale(F, t, Cam(KX2 + 70, -555, z), blur=1.2)


def shot_frozen(F, t):
    """Bote walks off without a word. Kevin frozen. Pause."""
    finale(F, t, Cam(160, -390, 0.86))


TAP = 1.9          # (relative to BLACK) finger taps the follow "+"


def shot_black(F, t):
    """End card: question for the comments + follow button with a tapping finger."""
    ctx = F.ctx
    ctx.set_source_rgb(0.02, 0.02, 0.03)
    ctx.paint()
    lt = t - BLACK - 0.15
    if lt < 0:
        return
    k = max(0.01, back_out(clamp(lt / 0.3), 2.2))
    ctx.save()
    ctx.translate(W / 2, 560)
    ctx.scale(k, k)
    text(ctx, 'WEM IST DAS', 0, -50, 92, C('#ffffff'), outline=C('#e2392f'), ow=10)
    text(ctx, 'SCHON PASSIERT?!', 0, 70, 74, C('#ffe14d'), outline=C('#e2392f'), ow=10)
    ctx.restore()
    # comment prompt with speech-bubble icon
    a = clamp((lt - 0.45) / 0.25)
    if a > 0:
        bx, by = W / 2 - 360, 790
        rrect(ctx, bx - 38, by - 34, 76, 60, 18)
        fs(ctx, C('#ffffff', a), 4)
        poly(ctx, [(bx - 14, by + 24), (bx - 26, by + 46), (bx + 6, by + 24)])
        fs(ctx, C('#ffffff', a), 4)
        for d in (-18, 0, 18):
            ell(ctx, bx + d, by - 4, 5, 5)
            src(ctx, (0.1, 0.1, 0.1, a))
            ctx.fill()
        text(ctx, 'Schreib’s in die Kommentare!', W / 2 + 50, 806, 42, C('#ffffff', a), outline=(0, 0, 0, a), ow=6)
    # follow button
    f = clamp((lt - 0.9) / 0.3)
    if f > 0:
        sc = back_out(f)
        tapped = lt >= TAP
        squish = 1 - 0.12 * math.exp(-max(0, lt - TAP) * 14) * (lt >= TAP)
        cx, cy = W / 2, 1060
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(sc * squish, sc * squish)
        ell(ctx, 0, 0, 104, 104)
        fs(ctx, C('#ffffff'), 6)
        ell(ctx, 0, 0, 92, 92)
        fs(ctx, C('#f28c28'), 4)
        parcel(ctx, None, 0.42)                     # little parcel as avatar
        ell(ctx, 0, 104, 40, 40)
        fs(ctx, C('#ffffff') if tapped else C('#fe2c55'), 5)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_width(10)
        if tapped:
            ctx.move_to(-17, 104)
            ctx.line_to(-4, 117)
            ctx.line_to(19, 90)
            src(ctx, C('#fe2c55'))
        else:
            ctx.move_to(-18, 104)
            ctx.line_to(18, 104)
            ctx.move_to(0, 86)
            ctx.line_to(0, 122)
            src(ctx, C('#ffffff'))
        ctx.stroke()
        ctx.restore()
        # pulsing ring before the tap
        if not tapped:
            pr = (lt * 1.6) % 1.0
            ell(ctx, cx, cy + 104, 40 + 50 * pr, 40 + 50 * pr)
            src(ctx, (1, 0.17, 0.33, 0.6 * (1 - pr)))
            ctx.set_line_width(6)
            ctx.stroke()
        # finger: comes in from below right, taps, stays
        fk = ss(TAP - 0.5, TAP - 0.05, lt) * (1 - ss(TAP + 0.35, TAP + 0.75, lt))
        if fk > 0:
            fx = lerp(cx + 300, cx + 14, fk)
            fy = lerp(cy + 480, cy + 128, fk)
            ctx.save()
            ctx.translate(fx, fy)
            ctx.rotate(-0.35)
            rrect(ctx, -22, -10, 44, 150, 22)          # index finger
            fs(ctx, KEVIN['skin'], 6)
            rrect(ctx, -46, 90, 96, 120, 40)           # fist
            fs(ctx, KEVIN['skin'], 6)
            rrect(ctx, -52, 190, 108, 90, 16)          # orange sleeve
            fs(ctx, KEVIN['top'], 6)
            ctx.restore()
        if tapped and lt < TAP + 0.18:
            radial_lines(ctx, cx, cy + 104, 1 - (lt - TAP) / 0.18, t, col=(1, 1, 1))
        ta = clamp((lt - 1.1) / 0.25)
        label = 'Gefolgt! Danke!' if tapped else 'Drück auf + und folg mir!'
        text(ctx, label, W / 2, 1400, 60, C('#ffe14d', ta), outline=(0, 0, 0, ta), ow=10)


SHOTS = [
    (0.0, shot_flur),
    (STAIR, shot_treppe),
    (OPEN, shot_open),
    (RUN, shot_run),
    (SHOP, shot_shop),
    (SKEL_SHOT, shot_skel),
    (SIGN, shot_sign),
    (WATCH, shot_watch),
    (LOCK, shot_lock),
    (K4 - 0.05, shot_rage),
    (PHONE, shot_sms),
    (PHONE_END, shot_sms_react),
    (HOME2, shot_home2),
    (FACE_CU, shot_face_cu),
    (FACE_CU_END, shot_frozen),
    (BLACK, shot_black),
]


# ------------------------------------------------------------------ subtitles (word-by-word, TikTok style)
# (clip start, speaker, end (rel), [(word, rel start), ...], emphasised words)
SUB_LINES = [
    (K1, 'kevin', 3.76, [('Heute', 0.08), ('kriegen', 0.48), ('die', 0.88), ('mich', 1.01), ('nicht!', 1.2),
                         ('Ich', 1.84), ('sitze', 2.0), ('direkt', 2.48), ('an', 2.84), ('der', 2.96), ('Tür!', 3.12)],
     {'Tür!'}),
    (B1, 'bote', 2.08, [('Mission', 0.24), ('erfolgreich.', 0.88)], {'erfolgreich.'}),
    (K2, 'kevin', 3.04, [('ICH', 0.08), ('SITZE', 0.32), ('SEIT', 0.64), ('DREI', 0.92), ('STUNDEN', 1.36),
                         ('HINTER', 1.84), ('DIESER', 2.13), ('TÜR!', 2.4)], {'DREI', 'STUNDEN'}),
    (K3, 'kevin', 1.92, [('Wie', 0.16), ('lange', 0.4), ('dauert', 0.72), ('das', 1.16), ('hier?', 1.32)], set()),
    (M1, 'mann', 2.08, [('Ich', 0.24), ('warte', 0.52), ('seit', 0.92), ('gestern.', 1.2)], {'gestern.'}),
    (K4, 'kevin', 2.08, [('Das', 0.14), ('ist', 0.24), ('doch', 0.48), ('nicht', 0.64), ('euer', 0.84),
                         ('ERNST!', 1.2)], {'ERNST!'}),
    (K5, 'kevin', 2.0, [('Ich', 0.08), ('war', 0.24), ('doch', 0.4), ('gerade', 0.64), ('beim', 0.92),
                        ('Paket!', 1.12)], {'Paket!'}),
]
SUB_COL = {'kevin': C('#ffb14a'), 'bote': C('#8fd0ff'), 'mann': C('#7fe08a')}
SUB_SIZE = 62
SUB_Y = SAFE_Y1 - 150     # baseline of the last line, inside the safe area
NO_SUBS = [(PHONE, PHONE_END), (WATCH, LOCK)]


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
    items = []
    for w, ws in words:
        size = SUB_SIZE * (1.18 if w in emph else 1.0)
        ctx.set_font_size(size)
        items.append((w, st + ws, size, ctx.text_extents(w).x_advance))
    maxw = (SAFE_X1 - SAFE_X0) - 40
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
    bw = max(w for _, w in lines) + 60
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
    if t < BLACK:
        g = cairo.RadialGradient(W / 2, H * 0.47, H * 0.3, W / 2, H * 0.5, H * 0.8)
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(1, 0.03, 0.02, 0.05, 0.45)
        ctx.set_source(g)
        ctx.paint()
        for ft, a in ((SLAP, 0.75),):
            if ft <= t < ft + 0.1:
                ctx.set_source_rgba(1, 1, 1, a * (1 - (t - ft) / 0.1))
                ctx.paint()
    title_text(ctx, t)
    if not any(a <= t < b for a, b in NO_SUBS):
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


def shot_at(t):
    shot = SHOTS[0][1]
    for st, fn in SHOTS:
        if t >= st:
            shot = fn
    return shot


def draw_base(tb, key):
    F = Frame()
    shot_at(tb)(F, tb)
    boil(F.surf, (key // 2) % 4)
    return F


def render_pair(j):
    out, cache = [], {}
    for i in (2 * j, 2 * j + 1):
        tb, key = base_time(i)
        # hard cuts land exactly on the cut frame, not one drawing late
        t = i / FPS
        if shot_at(t) is not shot_at(tb):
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
def tone(freq, dur, kind='sine', a=0.005, d=0.3):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(np.broadcast_to(freq, n)) / SR
    if kind == 'saw':
        x = 2 * ((ph / (2 * np.pi)) % 1) - 1
    elif kind == 'square':
        x = np.sign(np.sin(ph))
    else:
        x = np.sin(ph)
    return x * ZT.env_ad(n, a, d)


def ding_dong():
    a = ZT.ding(1318.5) * 0.9
    b = ZT.ding(1046.5) * 0.9
    out = np.zeros(int(1.6 * SR))
    out[:len(a)] += a
    k = int(0.42 * SR)
    out[k:k + len(b)] += b[:len(out) - k]
    return out


def slap_snd():
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    crack = ZT.noise(n, 31) * np.exp(-t * 60)
    thump = np.sin(2 * np.pi * 90 * t) * np.exp(-t * 18)
    return crack * 0.9 + thump * 0.8


def shutter():
    out = np.zeros(int(0.2 * SR))
    for k, at in enumerate((0.0, 0.07)):
        m = int(0.03 * SR)
        c = ZT.noise(m, 40 + k) * np.exp(-np.arange(m) / 120)
        i = int(at * SR)
        out[i:i + m] += c
    return out


def buzz(dur=0.9):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sign(np.sin(2 * np.pi * 150 * t)) * 0.4 * (np.sin(2 * np.pi * 5 * t) > 0)
    return ZT.lowpass(x, 0.08) * 1.4


def tick(seed=0):
    m = int(0.02 * SR)
    return np.sin(2 * np.pi * 3200 * np.arange(m) / SR) * np.exp(-np.arange(m) / 90) * 0.6


def key_click():
    out = np.zeros(int(0.25 * SR))
    for at, f in ((0.0, 2400), (0.09, 1800)):
        m = int(0.04 * SR)
        c = (np.sin(2 * np.pi * f * np.arange(m) / SR) + ZT.noise(m, f) * 0.5) * np.exp(-np.arange(m) / 150)
        i = int(at * SR)
        out[i:i + m] += c * 0.7
    return out


def roll_rumble(dur=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = ZT.onepole(ZT.noise(n, 5), 300) * 4 * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t))
    return x * np.minimum(1, (dur - t) / 0.1)


def steps(n_steps, gap=0.32, seed=0):
    out = np.zeros(int((n_steps * gap + 0.3) * SR))
    for k in range(n_steps):
        m = int(0.08 * SR)
        tt = np.arange(m) / SR
        s = (np.sin(2 * np.pi * 110 * tt) * 0.8 + ZT.noise(m, seed + k) * 0.3) * np.exp(-tt * 45)
        i = int(k * gap * SR)
        out[i:i + m] += s
    return out


def sting():
    """Dun-dun-DUUUN."""
    out = np.zeros(int(2.6 * SR))
    for at, f, d in ((0.0, 146.8, 0.25), (0.28, 138.6, 0.25), (0.56, 130.8, 1.2)):
        x = sum(tone(f * m, d + 0.3, 'saw', 0.01, d * 0.8) * a for m, a in ((1, 0.6), (1.5, 0.3), (2, 0.25)))
        i = int(at * SR)
        out[i:i + len(x)] += ZT.lowpass(x, 0.15) * 1.3
    return out


def sad_trombone():
    out = np.zeros(int(2.6 * SR))
    notes = [(392.0, 0.0, 0.45), (370.0, 0.5, 0.45), (349.2, 1.0, 0.45), (329.6, 1.5, 1.0)]
    for f, at, d in notes:
        n = int(d * SR)
        tt = np.arange(n) / SR
        vib = 1 + (0.02 * np.sin(2 * np.pi * 6 * tt) if d > 0.6 else 0)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        x = (2 * ((ph / (2 * np.pi)) % 1) - 1)
        x = ZT.lowpass(x, 0.12) * np.minimum(1, tt / 0.04) * np.minimum(1, (d - tt) / 0.08)
        i = int(at * SR)
        out[i:i + n] += x * 1.3
    return out


def crickets(dur):
    n = int(dur * SR)
    out = np.zeros(n + int(0.5 * SR))
    t = np.arange(int(0.12 * SR)) / SR
    chirp = np.sin(2 * np.pi * 4600 * t) * (np.sin(2 * np.pi * 40 * t) > 0) * np.sin(np.pi * t / 0.12)
    for at in np.arange(0.1, dur - 0.2, 0.55):
        for k in range(2):
            i = int((at + k * 0.15) * SR)
            out[i:i + len(chirp)] += chirp * 0.25
    return out


def groan():
    """Queue groans: a few detuned low 'ohhh' voices."""
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for f in (140, 165, 190, 120):
        f0 = f * (1 - 0.15 * t / 1.2)
        ph = 2 * np.pi * np.cumsum(f0) / SR
        x += np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)
    return ZT.lowpass(x, 0.06) * np.sin(np.pi * t / 1.2) * 0.25


def build_audio(path):
    n = int((END + 0.2) * SR)
    mix = np.zeros((n, 2))

    def put(x, at, g=1.0, pan=0.0):
        if x.ndim == 1:
            x = np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1)
        k = int(at * SR)
        if k >= n:
            return
        m = min(len(x), n - k)
        mix[k:k + m] += x[:m] * g

    for vid, who, fn, start in VOICES:
        v = ZT.decode(os.path.join(ASSETS, 'voice', fn))
        r = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2)) + 1e-6
        put(v * (0.2 / r), start, 1.0)

    def music(t0, t1, g, sparse=False, seed=0):
        x = ZT.groove(t1 - t0, bpm=118, seed=seed, sparse=sparse)
        put(x, t0, g)
    music(0.0, K2 - 0.1, 0.30)
    music(SHOP - 0.2, DING - 0.1, 0.26, seed=2)
    # sfx
    put(ZT.whoosh(0.45), 0.0, 0.7)
    put(roll_rumble(0.5), 0.0, 0.5)
    put(ZT.scratch() * 0.5, 0.42, 0.35)
    put(ZT.slurp(), SLURP, 0.55, -0.2)
    put(steps(3), STAIR + 0.05, 0.6)
    put(ZT.pop(700), BELL_A + 0.3, 0.4)
    put(slap_snd() * 0.6, STICK, 0.7)
    put(shutter(), PHOTO - 0.02, 0.8)
    put(ZT.ding(2637) * 0.3, PHOTO, 0.25)
    put(ZT.whoosh(0.3), SHADES, 0.4)
    put(steps(3), LEAVE, 0.5)
    put(ZT.whoosh(0.3), OPEN, 0.4)
    put(sting(), LOOKCAM - 0.05, 0.45)
    put(ZT.scratch(), K2 - 0.25, 0.5)
    put(ZT.whoosh(0.5), RUN + 0.3, 0.8)
    put(steps(6, 0.1), SHOP, 0.6)
    put(ZT.gulp(), GULP, 0.9)
    put(ZT.whoosh(0.35), SKEL_SHOT, 0.4)
    put(ZT.ding(1568) * 0.4, SIGN, 0.4)
    for k in range(4):
        put(tick(), WATCH + 0.05 + k * 0.4, 0.7)
    put(sting()[: int(0.9 * SR)], ROLL, 0.5)
    put(key_click(), KEY, 0.9)
    put(ZT.whoosh(0.2), FLIP, 0.4)
    put(groan(), FLIP + 0.1, 0.7)
    put(buzz(), BUZZ, 0.6)
    put(ZT.pop(520), PHONE + 0.25, 0.4)
    put(ZT.whoosh(0.4), HOME2 - 0.1, 0.5)
    put(ding_dong(), DING, 0.75)
    put(ZT.whoosh(0.3), JUMP, 0.5)
    put(ZT.whoosh(0.35), OPEN2, 0.6)
    put(slap_snd(), SLAP, 1.0)
    put(shutter(), FROZEN + 0.58, 0.8)
    put(crickets(BLACK - FROZEN), FROZEN + 0.3, 0.5)
    put(sad_trombone(), BLACK + 0.3, 0.45)
    put(ZT.pop(900), BLACK + 0.15 + TAP, 0.8)
    put(ZT.ding(1760) * 0.5, BLACK + 0.2 + TAP, 0.5)
    put(ZT.pop(600), BLACK + 1.05, 0.5)
    mix = np.tanh(mix * 1.1) * 0.9
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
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
    p.stdin.close()
    p.wait()
    print(OUT_MP4)


if __name__ == '__main__':
    main()
