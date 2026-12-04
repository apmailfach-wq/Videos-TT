"""FACHARZT-TERMIN – TikTok cartoon sketch (~15 s, 9:16).

Kevin walks into a doctor's practice with an arrow through his head.
"Nächster freier Termin … im Oktober" – the calendar flips to OKTOBER 2031.
Time-lapse in the waiting room until he is a skeleton.
"Herr Müller? Der Doktor ist jetzt im Urlaub." – jaw drops. Next patient: axe in head (loop).

python3 render.py                 # -> ../../facharzt-termin.mp4
python3 render.py preview 1 4.5   # stills -> build/termin/stills/
"""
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
from cartoon import (C, OUT, KEVIN, TAU, person_style, figure, mix, src, fs, ell, rrect, poly,  # noqa: E402
                     text, shadow, limb)
from render import (Cam, Frame, clamp, lerp, ss, eo, back_out, kf, noise1, blink, np_view, boil,  # noqa: E402
                    GRAIN, W, H, FPS, dust, radial_lines, speed_lines)
import timeline as ZT  # noqa: E402  (synth helpers + decode)

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ASSETS = os.path.join(ROOT, 'assets', 'termin')
BUILD = os.path.join(ROOT, 'build', 'termin')
OUT_MP4 = os.path.join(ROOT, 'facharzt-termin.mp4')
SR = ZT.SR

# ------------------------------------------------------------------ timeline
K1 = 0.15            # "Hallo! Äh… ist ein Notfall."   (Äh 1.11, Notfall 2.11–2.87)
POINT = 1.05
SHOT_B = 2.70        # receptionist, typing
R1 = 2.80            # "Nächster freier Termin… [sigh] im Oktober."
FLIP_A, FLIP_B = 3.45, 5.30
CAL = 5.30           # punch-in on the calendar
KCU = 6.05           # Kevin close-up, deadpan
TL0 = 6.80           # time-lapse
SKEL = 9.25          # becomes a skeleton (poof)
TL1 = 9.90
R2 = 10.00           # "Herr Müller? … Der Doktor ist jetzt im Urlaub."
TURN = 10.35
JAW_SHOT = 13.35
JAW = 13.55
NEXT = 14.30         # next patient (axe) – loop back
END = 15.30

VOICES = [('k1', 'kevin', 'k1_a.mp3', K1), ('r1', 'recep', 'r1_b.mp3', R1), ('r2', 'recep', 'r2_a.mp3', R2)]

MONTHS = ['JANUAR', 'FEBRUAR', 'MÄRZ', 'APRIL', 'MAI', 'JUNI', 'JULI', 'AUGUST', 'SEPTEMBER',
          'OKTOBER', 'NOVEMBER', 'DEZEMBER']
PAGES = [(m, y) for y in range(2026, 2032) for m in range(12)]
PAGES = PAGES[PAGES.index((11, 2026)):PAGES.index((9, 2031)) + 1]   # DEZEMBER 2026 -> OKTOBER 2031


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
SKELETON = dict(KEVIN, skin=C('#efe7cf'), stubble=False)
RECEP = person_style(5, hair_style='bun', hair=C('#b3452b'), top=C('#f7f7f7'), top_kind='shirt',
                     skin=C('#f3c6a5'), glasses=True, detail=2, head_rx=92, head_ry=98, eye_scale=0.9,
                     shoulder_w=72, torso=190)
AXEGUY = person_style(17, hair_style='short', hair=C('#1b1b1b'), top=C('#2fae7a'), top_kind='tshirt',
                      skin=C('#e9b48c'), detail=2, head_rx=96, head_ry=104, eye_scale=0.95)


def arrow_head(wob=0.0):
    """Arrow straight through the head (head_extra callback)."""
    def f(ctx, cx, cy, rx, ry, lw):
        ctx.save()
        ctx.translate(cx, cy - ry * 0.32)
        ctx.rotate(-0.12 + 0.05 * wob)
        sh = C('#9a6a3c')
        # tail side with fletching
        rrect(ctx, -rx - 175, -7, 175 - rx * 0.12 + rx * 0.1, 14, 5)
        fs(ctx, sh, lw * 0.8)
        for k, col in ((0, '#e2392f'), (1, '#fbfbfb')):
            ox = -rx - 165 + k * 34
            ctx.new_path()
            poly(ctx, [(ox, -6), (ox + 40, -6), (ox + 22, -34), (ox - 16, -34)])
            fs(ctx, C(col), lw * 0.7)
            ctx.new_path()
            poly(ctx, [(ox, 6), (ox + 40, 6), (ox + 22, 34), (ox - 16, 34)])
            fs(ctx, C(col), lw * 0.7)
        # tip side
        rrect(ctx, rx * 0.9, -7, 120, 14, 5)
        fs(ctx, sh, lw * 0.8)
        ctx.new_path()
        poly(ctx, [(rx * 0.9 + 110, -26), (rx * 0.9 + 170, 0), (rx * 0.9 + 110, 26), (rx * 0.9 + 124, 0)])
        fs(ctx, C('#b9c3cc'), lw * 0.8)
        # little bump / plaster
        ctx.restore()
    return f


def beard(g):
    """Growing beard + messy hair (time-lapse), g in 0..1."""
    def f(ctx, cx, cy, rx, ry, lw):
        if g <= 0.02:
            return
        col = mix(C('#4a2816'), C('#d9d4c8'), clamp((g - 0.45) / 0.55))
        L = 40 + 330 * g
        ctx.new_path()
        ctx.move_to(cx - rx * 0.78, cy + ry * 0.2)
        ctx.curve_to(cx - rx * 0.9, cy + ry * 0.8 + L * 0.3, cx - rx * 0.35, cy + ry * 0.7 + L, cx, cy + ry * 0.75 + L)
        ctx.curve_to(cx + rx * 0.35, cy + ry * 0.7 + L, cx + rx * 0.9, cy + ry * 0.8 + L * 0.3, cx + rx * 0.78, cy + ry * 0.2)
        ctx.curve_to(cx + rx * 0.4, cy + ry * 0.55, cx - rx * 0.4, cy + ry * 0.55, cx - rx * 0.78, cy + ry * 0.2)
        ctx.close_path()
        fs(ctx, col, lw)
        # mustache
        ell(ctx, cx - 26, cy + ry * 0.42, 34, 13, 0.25)
        ell(ctx, cx + 26, cy + ry * 0.42, 34, 13, -0.25)
        fs(ctx, mix(col, (0, 0, 0, 1), 0.12), lw * 0.7)
        ctx.set_line_width(3)
        src(ctx, mix(col, (0, 0, 0, 1), 0.35))
        for k in range(6):
            x = cx - rx * 0.5 + k * rx * 0.2
            ctx.move_to(x, cy + ry * 0.75)
            ctx.line_to(x + 6, cy + ry * 0.75 + L * 0.7)
        ctx.stroke()
    return f


def skull(jaw=0.0, turn=0.0):
    def f(ctx, cx, cy, rx, ry, lw):
        bone = C('#efe7cf')
        # face plate covering the cartoon face features
        ell(ctx, cx, cy + ry * 0.18, rx * 0.9, ry * 0.7)
        src(ctx, bone)
        ctx.fill()
        ex = turn * 18
        for sx in (-1, 1):
            ell(ctx, cx + sx * rx * 0.38 + ex, cy + ry * 0.05, rx * 0.27, ry * 0.25)
            fs(ctx, C('#1e1414'), lw * 0.7)
        ctx.new_path()
        poly(ctx, [(cx + ex, cy + ry * 0.3), (cx - 13 + ex, cy + ry * 0.5), (cx + 13 + ex, cy + ry * 0.5)])
        fs(ctx, C('#1e1414'), lw * 0.6)
        # upper teeth
        ty = cy + ry * 0.62
        rrect(ctx, cx - rx * 0.42 + ex, ty, rx * 0.84, 26, 6)
        fs(ctx, bone, lw * 0.7)
        src(ctx, OUT)
        ctx.set_line_width(3)
        for k in range(1, 6):
            x = cx - rx * 0.42 + ex + k * rx * 0.84 / 6
            ctx.move_to(x, ty)
            ctx.line_to(x, ty + 26)
        ctx.stroke()
        # cracks
        ctx.move_to(cx + rx * 0.5, cy - ry * 0.55)
        ctx.line_to(cx + rx * 0.38, cy - ry * 0.4)
        ctx.line_to(cx + rx * 0.46, cy - ry * 0.28)
        ctx.set_line_width(3)
        ctx.stroke()
        # jaw (falls off)
        if jaw < 1.5:
            ctx.save()
            jy = ty + 30 + 520 * jaw * jaw
            ctx.translate(cx + ex + 30 * jaw, jy)
            ctx.rotate(0.9 * jaw)
            ctx.new_path()
            ctx.move_to(-rx * 0.6, -4)
            ctx.curve_to(-rx * 0.6, 50, rx * 0.6, 50, rx * 0.6, -4)
            ctx.close_path()
            fs(ctx, bone, lw)
            rrect(ctx, -rx * 0.4, -6, rx * 0.8, 22, 6)
            fs(ctx, bone, lw * 0.7)
            ctx.restore()
    return f


def axe_head(ctx, cx, cy, rx, ry, lw):
    ctx.save()
    ctx.translate(cx + rx * 0.25, cy - ry * 0.85)
    ctx.rotate(0.5)
    rrect(ctx, -9, -260, 18, 260, 7)
    fs(ctx, C('#8a5a2e'), lw * 0.8)
    ctx.new_path()
    ctx.move_to(-10, -40)
    ctx.curve_to(-70, -40, -95, 0, -88, 40)
    ctx.line_to(-10, 30)
    ctx.close_path()
    fs(ctx, C('#aeb8c2'), lw)
    ctx.restore()
    # a little blood-free cartoon star
    ell(ctx, cx + rx * 0.05, cy - ry * 0.75, 16, 10)
    src(ctx, (1, 1, 1, 0.6))
    ctx.fill()


def seated(ctx, st, x, seat_y, s=1.0, legs_fwd=120, **kw):
    """Figure sitting with hips on a chair seat at seat_y (floor = 0)."""
    leg = st['thigh'] + st['shin'] - 6
    oy = seat_y + leg * s
    fy = -seat_y / s - leg
    kw.setdefault('feet', ((legs_fwd - 20, fy), (legs_fwd + 30, fy)))
    figure(ctx, st, x, oy, s, bob=False, **kw)


# ------------------------------------------------------------------ worlds
WALL = C('#cfe6dc')
WALL2 = C('#a8d3c3')
FLOOR = C('#e8dcc6')


def room(ctx, x0, x1, wall, wall2, floor):
    ctx.rectangle(x0, -2200, x1 - x0, 2200)
    src(ctx, wall)
    ctx.fill()
    ctx.rectangle(x0, -330, x1 - x0, 330)
    src(ctx, wall2)
    ctx.fill()
    ctx.rectangle(x0, -345, x1 - x0, 22)
    fs(ctx, mix(wall2, (1, 1, 1, 1), 0.4), 4)
    ctx.rectangle(x0, 0, x1 - x0, 1600)
    src(ctx, floor)
    ctx.fill()
    src(ctx, mix(floor, (0, 0, 0, 1), 0.08))
    ctx.set_line_width(3)
    for k in range(int(x0) // 160 * 160, int(x1), 160):
        ctx.move_to(k, 0)
        ctx.line_to(k - 380, 1600)
    for yy in (90, 260, 520, 900):
        ctx.move_to(x0, yy)
        ctx.line_to(x1, yy)
    ctx.stroke()
    ctx.rectangle(x0, -12, x1 - x0, 14)
    src(ctx, mix(wall2, (0, 0, 0, 1), 0.25))
    ctx.fill()


def door(ctx, x, w, h, open_k, label=None):
    rrect(ctx, x - 14, -h - 14, w + 28, h + 14, 6)
    fs(ctx, C('#f7f3ea'), 5)
    ctx.rectangle(x, -h, w, h)
    src(ctx, C('#3b3530'))
    ctx.fill()
    pw = w * math.cos(open_k * 1.35)
    rrect(ctx, x, -h, max(pw, 6), h, 4)
    fs(ctx, C('#d8c09a'), 5)
    if pw > 60:
        rrect(ctx, x + pw * 0.18, -h + 60, pw * 0.64, 170, 6)
        fs(ctx, C('#bfe1f2'), 4)
        ell(ctx, x + pw - 26, -h * 0.48, 11, 11)
        fs(ctx, C('#c9a640'), 3)
    if label:
        text(ctx, label, x + w / 2, -h - 40, 34, C('#2c4a40'))


def plant(ctx, x, y, s=1.0, wilt=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    leaf = mix(C('#3fa463'), C('#a68a4a'), wilt)
    for k in range(7):
        a = -1.25 + k * 0.42
        droop = wilt * 1.1 * (1 if a > 0 else -1)
        ctx.save()
        ctx.translate(0, -150)
        ctx.rotate(a + droop * 0.6)
        ell(ctx, 0, -70 + wilt * 40, 26, 80 - wilt * 25)
        fs(ctx, leaf, 4)
        ctx.restore()
    ctx.new_path()
    poly(ctx, [(-70, -160), (70, -160), (52, 0), (-52, 0)])
    fs(ctx, C('#d8794a'), 5)
    ctx.restore()


def calendar(ctx, x, y, w, h, page, flip=0.0, sx=1.0):
    """Wall calendar; page = index into PAGES, flip = 0..1 of the page tearing off."""
    rrect(ctx, x - 8, y - 30, w + 16, h + 38, 8)
    fs(ctx, C('#2d2d2d'), 4)
    for k in range(4):
        ell(ctx, x + w * (0.2 + 0.2 * k), y - 14, 8, 8)
        fs(ctx, C('#cccccc'), 3)

    def pg(i, ox=0.0, oy=0.0, rot=0.0, a=1.0):
        m, yr = PAGES[max(0, min(len(PAGES) - 1, i))]
        ctx.save()
        ctx.translate(x + w / 2 + ox, y + oy)
        ctx.rotate(rot)
        rrect(ctx, -w / 2, 0, w, h, 6)
        fs(ctx, (1, 1, 1, a), 4)
        ctx.rectangle(-w / 2 + 4, 4, w - 8, h * 0.26)
        src(ctx, C('#e2392f', a))
        ctx.fill()
        text(ctx, MONTHS[m], 0, h * 0.2, h * 0.12, (1, 1, 1, a))
        text(ctx, str(yr), 0, h * 0.72, h * 0.34, C('#1d1d1d', a))
        ctx.restore()
    pg(page + 1 if flip > 0 else page)
    if flip > 0:
        pg(page, ox=flip * w * 1.2, oy=-flip * h * 0.6 + flip * flip * h * 1.4, rot=flip * 1.8, a=1 - flip * 0.3)


def reception(ctx, t, page=0, flip=0.0, door_k=0.0):
    room(ctx, -1400, 1400, WALL, WALL2, FLOOR)
    # window light stripes
    ctx.save()
    for k in range(3):
        ctx.new_path()
        poly(ctx, [(-60 + k * 170, -1300), (40 + k * 170, -1300), (300 + k * 170, 0), (200 + k * 170, 0)])
        src(ctx, (1, 1, 0.9, 0.08))
        ctx.fill()
    ctx.restore()
    door(ctx, -560, 270, 640, door_k, 'EINGANG')
    # sign + posters
    rrect(ctx, 60, -1080, 450, 100, 16)
    fs(ctx, C('#2c7a63'), 5)
    text(ctx, 'ANMELDUNG', 285, -1012, 56, C('#ffffff'))
    rrect(ctx, -180, -980, 220, 290, 6)
    fs(ctx, C('#fff8e6'), 4)
    text(ctx, 'Bitte', -70, -900, 34, C('#2c4a40'))
    text(ctx, 'Karte', -70, -850, 34, C('#2c4a40'))
    text(ctx, 'bereit-', -70, -800, 34, C('#2c4a40'))
    text(ctx, 'halten!', -70, -750, 34, C('#e2392f'))
    rrect(ctx, -545, -560, 240, 70, 6)
    fs(ctx, C('#f2f2f2'), 3)
    text(ctx, 'Dr. Sommer', -425, -515, 30, C('#2c4a40'))
    calendar(ctx, 560, -930, 210, 230, page, flip)
    plant(ctx, -780, 0, 1.0)
    # clock
    ell(ctx, 900, -1000, 70, 70)
    fs(ctx, C('#ffffff'), 5)


def counter_front(ctx):
    # counter top + front
    rrect(ctx, 60, -350, 760, 40, 10)
    fs(ctx, C('#f4f0e8'), 5)
    ctx.rectangle(80, -312, 720, 312)
    fs(ctx, C('#2c7a63'), 5)
    ctx.rectangle(80, -230, 720, 26)
    src(ctx, C('#3d9a7e'))
    ctx.fill()
    # bell + flyers on counter
    ell(ctx, 160, -356, 30, 14)
    fs(ctx, C('#d0b040'), 4)
    rrect(ctx, 210, -380, 70, 34, 4)
    fs(ctx, C('#ffffff'), 3)


def monitor(ctx):
    rrect(ctx, 500, -620, 40, 230, 8)
    fs(ctx, C('#30343b'), 5)
    rrect(ctx, 470, -392, 110, 30, 6)
    fs(ctx, C('#30343b'), 4)


def receptionist(ctx, t, x=440, look_up=0.0, call=False, **kw):
    typing = 0 if call else 1
    k = math.sin(t * 38) * 10 * typing
    k2 = math.sin(t * 41 + 1) * 10 * typing
    args = dict(face=-1, expr='bored', mouth=mouth('recep', t), blink=blink(t, 1.1),
                look=(0.9 * (1 - look_up), 0.7 * (1 - look_up)), head_tilt=-6 + 6 * look_up,
                arm_f=(38 + k * 0.6, 72), arm_b=(34 + k2 * 0.6, 76))
    args.update(kw)
    shadow(ctx, x, 4, 120)
    figure(ctx, RECEP, x, 0, 1.0, **args)


def kevin(ctx, t, x, y=0, s=1.0, **kw):
    kw.setdefault('blink', blink(t, 0.3))
    if 'mouth' not in kw:
        kw['mouth'] = mouth('kevin', t)
    kw.setdefault('squash', 1 + 0.012 * math.sin(t * 2.6))
    kw['brow_extra'] = kw.get('brow_extra', 0) + 8 * kw['mouth']
    shadow(ctx, x, y + 4, 140 * s)
    figure(ctx, KEVIN, x, y, s, **kw)


# waiting room
WX = 3000
SEAT_Y = -150


def chair(ctx, x, web=0.0):
    rrect(ctx, x - 110, SEAT_Y - 400, 30, 400, 10)
    fs(ctx, C('#5c6773'), 5)
    rrect(ctx, x - 110, SEAT_Y - 400, 200, 210, 30)
    fs(ctx, C('#2f7fb8'), 5)
    rrect(ctx, x - 120, SEAT_Y - 10, 230, 40, 14)
    fs(ctx, C('#2f7fb8'), 5)
    for lx in (x - 95, x + 85):
        rrect(ctx, lx, SEAT_Y + 28, 16, -SEAT_Y - 28, 6)
        fs(ctx, C('#5c6773'), 4)
    if web > 0:
        cobweb(ctx, x - 110, SEAT_Y + 30, 90 * web, 1)


def cobweb(ctx, x, y, r, dirx=1, diry=1):
    ctx.save()
    src(ctx, (1, 1, 1, 0.75))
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


def season_window(ctx, x, y, w, h, ph):
    """ph cycles 0..1 = one year: spring, summer, autumn, winter."""
    sky = [C('#9fd6ff'), C('#6ec1ff'), C('#f0b77a'), C('#b8c7d6')]
    k = (ph % 1) * 4
    i = int(k) % 4
    c = mix(sky[i], sky[(i + 1) % 4], k - int(k))
    rrect(ctx, x - 16, y - 16, w + 32, h + 32, 8)
    fs(ctx, C('#f7f3ea'), 5)
    ctx.save()
    ctx.rectangle(x, y, w, h)
    ctx.clip()
    src(ctx, c)
    ctx.paint()
    # sun / moon sweeping fast
    sa = ph * 4 * math.pi
    ell(ctx, x + w / 2 + math.cos(sa) * w * 0.4, y + h * 0.55 - math.sin(sa) * h * 0.4, 34, 34)
    src(ctx, C('#ffe36b'))
    ctx.fill()
    # tree
    rrect(ctx, x + w * 0.62, y + h * 0.45, 26, h * 0.6, 6)
    src(ctx, C('#6b4a33'))
    ctx.fill()
    leaves = [C('#9be07a'), C('#3fa463'), C('#e08a2c'), None][i]
    if leaves:
        ell(ctx, x + w * 0.66, y + h * 0.38, w * 0.3, h * 0.22)
        fs(ctx, leaves, 4)
    if i == 3:  # snow
        for s_ in range(14):
            px = x + (s_ * 53 + ph * 900) % w
            py = y + (s_ * 97 + ph * 2600) % h
            ell(ctx, px, py, 5, 5)
            src(ctx, (1, 1, 1, 0.9))
            ctx.fill()
        ctx.rectangle(x, y + h - 26, w, 26)
        src(ctx, (1, 1, 1, 1))
        ctx.fill()
    ctx.restore()
    ctx.rectangle(x + w / 2 - 6, y, 12, h)
    ctx.rectangle(x, y + h / 2 - 6, w, 12)
    src(ctx, C('#f7f3ea'))
    ctx.fill()


def wall_clock(ctx, x, y, r, tm):
    ell(ctx, x, y, r, r)
    fs(ctx, C('#ffffff'), 6)
    for k in range(12):
        a = k / 12 * TAU
        ctx.move_to(x + math.sin(a) * r * 0.78, y - math.cos(a) * r * 0.78)
        ctx.line_to(x + math.sin(a) * r * 0.9, y - math.cos(a) * r * 0.9)
    src(ctx, OUT)
    ctx.set_line_width(4)
    ctx.stroke()
    for ang, ln, wd in ((tm / 12 * TAU, 0.5, 8), (tm * TAU, 0.78, 5)):
        ctx.move_to(x, y)
        ctx.line_to(x + math.sin(ang) * r * ln, y - math.cos(ang) * r * ln)
        ctx.set_line_width(wd)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()


def waiting_room(ctx, t, lapse=0.0):
    room(ctx, WX - 1400, WX + 1400, C('#f3e6c4'), C('#e0c98f'), C('#dccfb6'))
    # doorway on the left (receptionist leans in later)
    ctx.rectangle(WX - 520, -700, 220, 700)
    src(ctx, C('#cfe6dc'))
    ctx.fill()
    rrect(ctx, WX - 536, -716, 252, 716, 4)
    src(ctx, C('#f7f3ea'))
    ctx.set_line_width(14)
    ctx.stroke()
    season_window(ctx, WX + 230, -1060, 330, 420, lapse * 4.2)
    wall_clock(ctx, WX - 380, -890, 62, 10.25 + lapse * 1800)
    rrect(ctx, WX - 250, -960, 340, 220, 8)
    fs(ctx, C('#fff8e6'), 4)
    text(ctx, 'Wartezeit:', WX - 80, -885, 42, C('#2c4a40'))
    text(ctx, 'ca. 10 Min.', WX - 80, -805, 52, C('#e2392f'))
    for cx in (WX + 300,):
        chair(ctx, cx, web=lapse)
    chair(ctx, WX + 20, web=0)
    # magazine table
    rrect(ctx, WX + 520, -260, 300, 26, 8)
    fs(ctx, C('#b98a5a'), 5)
    for k in range(int(1 + lapse * 7)):
        rrect(ctx, WX + 560 + (k % 2) * 30, -290 - k * 16, 170, 16, 3)
        fs(ctx, C(['#e36fa5', '#3d7dd8', '#e0b23a', '#ffffff'][k % 4]), 3)
    rrect(ctx, WX + 650, -234, 18, 234, 6)
    fs(ctx, C('#8a6a44'), 4)
    plant(ctx, WX + 640, -300 - lapse * 0, 0.6, wilt=clamp(lapse * 1.3))
    if lapse > 0:
        cobweb(ctx, WX - 1400 + 2, -2195 + 2, 220 * lapse, 1, 1)
        cobweb(ctx, WX + 1398, -1300, 260 * lapse, -1, 1)
        cobweb(ctx, WX + 230, -1060, 130 * lapse, 1, 1)
        # dust layer
        ctx.rectangle(WX - 1400, -2200, 2800, 3800)
        src(ctx, (0.55, 0.45, 0.3, 0.12 * lapse))
        ctx.fill()


# ------------------------------------------------------------------ overlay text
def hook_text(ctx, t):
    a = clamp(t / 0.12)
    pop = 1 + 0.18 * math.exp(-t * 9) * math.sin(t * 30)
    ctx.save()
    ctx.translate(W / 2, 330)
    ctx.scale(pop, pop)
    rrect(ctx, -440, -70, 880, 100, 30)
    src(ctx, (0, 0, 0, 0.55 * a))
    ctx.fill()
    text(ctx, 'Facharzt in Deutschland:', 0, 0, 64, (1, 1, 1, a), outline=(0, 0, 0, a), ow=14)
    ctx.restore()


# ------------------------------------------------------------------ shots
def shot_enter(F, t, who='kevin'):
    """Reception wide: door opens, patient walks in."""
    t0 = 0.0 if who == 'kevin' else NEXT
    lt = t - t0
    door_k = ss(0.0, 0.25, lt) * (1 - ss(0.9, 1.3, lt))
    cam = Cam(120 + 30 * ss(1.0, 2.6, lt), -560, 1.12 + 0.05 * ss(1.0, 2.6, lt))
    F.draw(cam, lambda c: reception(c, t, page=0, door_k=door_k))
    F.blur(1.2)
    x = kf(lt, [(0.0, -430.0), (0.85, -110.0)], ease=ss)
    walking = lt < 0.85
    w = x / 34.0
    if who == 'kevin':
        pointing = ss(POINT - t0, POINT - t0 + 0.15, lt)
        sw = math.sin(w) * 30 if walking else 0
        kw = dict(walk=w if walking else None, stride=60, lift=34,
                  arm_b=(-sw, 22), arm_f=(lerp(sw, 110, pointing), lerp(22, 60, pointing)),
                  hand_f='point' if pointing > 0.5 else None, expr='grin' if lt < 1.0 else 'nervous',
                  head_tilt=4 * math.sin(w) if walking else -4, look=(0.7, -0.1),
                  head_extra=arrow_head(math.sin(lt * 18) * math.exp(-lt * 2) if walking else 0))
        F.hero(cam, lambda c: (receptionist(c, t), counter_front(c), monitor(c), kevin(c, t, x, **kw)), ga=0.0)
    else:
        sw = math.sin(w) * 30 if walking else 0
        kw = dict(walk=w if walking else None, stride=60, lift=34, arm_b=(-sw, 22), arm_f=(sw, 22),
                  expr='grin', look=(0.7, 0), blink=blink(t, 2.0), head_extra=axe_head)
        F.hero(cam, lambda c: (receptionist(c, t), counter_front(c), monitor(c),
                               shadow(c, x, 4, 130), figure(c, AXEGUY, x, 0, 1.0, **kw)), ga=0.0)


def flip_state(t):
    k = clamp((t - FLIP_A) / (FLIP_B - FLIP_A))
    k = k ** 1.6                       # accelerate
    pos = k * (len(PAGES) - 1)
    page = int(pos)
    flip = pos - page if page < len(PAGES) - 1 else 0.0
    return page, flip


def shot_recep(F, t):
    """Receptionist, not looking up, typing. Calendar behind her flips through the years."""
    page, flip = flip_state(t)
    z = 1.55 + 0.1 * ss(SHOT_B, CAL, t)
    cam = Cam(500, -720, z)
    F.draw(cam, lambda c: reception(c, t, page=page, flip=flip))
    F.blur(0.8)
    F.hero(cam, lambda c: (receptionist(c, t), counter_front(c), monitor(c),
                           kevin(c, t, -80, expr='nervous', arm_f=(110, 60), hand_f='point', look=(0.7, -0.1),
                                 head_extra=arrow_head())), ga=0.0)
    if page > 0:
        speed_lines(F.ctx, t, 0.35 * (1 - ss(FLIP_B - 0.2, FLIP_B, t)))


def shot_cal(F, t):
    page = len(PAGES) - 1
    hit = t - CAL
    z = lerp(4.2, 3.4, eo(clamp(hit / 0.25))) * (1 + 0.04 * math.exp(-hit * 6) * math.sin(hit * 40))
    cam = Cam(665, -815, z)
    F.draw(cam, lambda c: reception(c, t, page=page))
    radial_lines(F.ctx, W / 2, H / 2, clamp(1.1 - hit * 1.2), t, col=(1, 0.3, 0.25))


def shot_kcu(F, t):
    """Kevin close-up: deadpan stare, arrow wobbles once."""
    lt = t - KCU
    cam = Cam(-60, -620, 2.15 + 0.08 * lt)
    F.draw(cam, lambda c: reception(c, t, page=len(PAGES) - 1))
    F.blur(3)
    wob = math.sin(lt * 26) * math.exp(-max(0, lt - 0.15) * 4) * (lt > 0.15)
    F.hero(cam, lambda c: kevin(c, t, -80, expr='bored', look=(0, 0), blink=1.0 if 0.35 < lt < 0.43 else 0.0,
                               arm_f=(10, 20), head_extra=arrow_head(wob * 3)), ga=0.0)


def lapse_k(t):
    return clamp((t - TL0) / (SKEL - TL0))


def sit_kw(t, lapse):
    slump = ss(0.0, 0.6, lapse)
    return dict(expr='bored', mouth=0.0, look=(0.2 * math.sin(t * 9), 0.3), head_tilt=-8 * slump + 4 * math.sin(t * 7),
                lean=-4 - 6 * slump, arm_f=(25, 40 + 30 * slump), arm_b=(20, 35), blink=blink(t, 0.7))


def shot_lapse(F, t):
    lp = lapse_k(t)
    cam = Cam(WX + 40, -560, 1.25 + 0.1 * lp)
    F.draw(cam, lambda c: waiting_room(c, t, lapse=lp))
    F.blur(0.6)
    if t < SKEL:
        g = ss(0.1, 0.95, lp)
        kw = sit_kw(t, lp)
        F.hero(cam, lambda c: (seated(c, KEVIN, WX + 20, SEAT_Y, head_extra=lambda *a: (beard(g)(*a), arrow_head()(*a)),
                                      **kw)), ga=0.0)
    else:
        kw = sit_kw(t, 1.0)
        kw.update(expr='neutral', blink=0.0, arm_f=(15, 60))
        F.hero(cam, lambda c: seated(c, SKELETON, WX + 20, SEAT_Y,
                                     head_extra=lambda *a: (skull()(*a), arrow_head()(*a)), **kw), ga=0.0)
        poof = clamp((t - SKEL) / 0.35)
        if poof < 1:
            sx, sy = cam.to_screen(WX + 20, -560)
            ctx = F.ctx
            for k in range(14):
                a = k / 14 * TAU
                r = 60 + 280 * eo(poof)
                ell(ctx, sx + math.cos(a) * r, sy + math.sin(a) * r * 0.8, 70 * (1 - poof) + 10, 60 * (1 - poof) + 10)
                src(ctx, (0.85, 0.8, 0.7, 0.9 * (1 - poof)))
                ctx.fill()
    # fast-forward HUD
    ctx = F.ctx
    if t < TL1:
        a = 0.85 if int(t * 4) % 2 == 0 else 0.55
        poly(ctx, [(700, 455), (750, 487), (700, 519)])
        poly(ctx, [(750, 455), (800, 487), (750, 519)])
        src(ctx, (1, 1, 1, a))
        ctx.fill()
        text(ctx, 'x1000', 920, 510, 64, (1, 1, 1, a), outline=(0, 0, 0, a * 0.7), ow=9)


def shot_recall(F, t):
    lt = t - TL1
    cam = Cam(WX - 150 + 80 * ss(0, 3.4, lt), -560, 1.22 + 0.12 * ss(0, 3.4, lt))
    F.draw(cam, lambda c: waiting_room(c, t, lapse=1.0))
    F.blur(0.6)
    turn = ss(TURN, TURN + 0.25, t)
    kw = sit_kw(t, 1.0)
    kw.update(expr='neutral', blink=0.0, arm_f=(15, 60), head_tilt=-8 + 10 * turn)
    lean_in = back_out(clamp((t - R2 + 0.15) / 0.3))

    def draw(c):
        # receptionist peeking through the doorway
        c.save()
        c.rectangle(WX - 520, -2000, 220, 2000)
        c.clip()
        figure(c, RECEP, WX - 640 + 170 * lean_in, 0, 1.0, face=1, expr='bored', mouth=mouth('recep', t),
               blink=blink(t, 1.3), look=(0.8, 0.1), arm_f=(60, 20), arm_b=(10, 20), lean=8, head_tilt=8)
        c.restore()
        seated(c, SKELETON, WX + 20, SEAT_Y, face=-1 if turn > 0.5 else 1,
               head_extra=lambda *a: (skull(turn=0.0)(*a), arrow_head()(*a)), **kw)
    F.hero(cam, draw, ga=0.0)


def shot_jaw(F, t):
    lt = t - JAW_SHOT
    cam = Cam(WX - 10, -560, 2.3 + 0.05 * lt)
    cam = cam.shaken(16 * math.exp(-max(0, t - JAW - 0.1) * 6) * (t > JAW + 0.1), t)
    F.draw(cam, lambda c: waiting_room(c, t, lapse=1.0))
    F.blur(3)
    jaw = clamp((t - JAW) / 0.28)
    kw = sit_kw(t, 1.0)
    kw.update(expr='neutral', blink=0.0, arm_f=(15, 60), head_tilt=2)
    F.hero(cam, lambda c: seated(c, SKELETON, WX + 20, SEAT_Y, face=-1,
                                 head_extra=lambda *a: (skull(jaw=jaw * 1.2)(*a), arrow_head()(*a)), **kw), ga=0.0)


SHOTS = [
    (0.0, shot_enter),
    (SHOT_B, shot_recep),
    (CAL, shot_cal),
    (KCU, shot_kcu),
    (TL0, shot_lapse),
    (TL1, shot_recall),
    (JAW_SHOT, shot_jaw),
    (NEXT, lambda F, t: shot_enter(F, t, who='axe')),
]


def post(F, t):
    ctx = F.ctx
    ctx.save()
    ctx.identity_matrix()
    g = cairo.RadialGradient(W / 2, H * 0.47, H * 0.3, W / 2, H * 0.5, H * 0.8)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.03, 0.02, 0.05, 0.45)
    ctx.set_source(g)
    ctx.paint()
    # flash on the calendar hit & the skeleton poof
    for ft, a in ((CAL, 0.7), (SKEL, 0.6)):
        if ft <= t < ft + 0.1:
            ctx.set_source_rgba(1, 1, 1, a * (1 - (t - ft) / 0.1))
            ctx.paint()
    hook_text(ctx, t)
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
        if key not in cache:
            cache[key] = np_view(draw_base(tb, key).surf).copy()
        F = Frame()
        np_view(F.surf)[...] = cache[key]
        F.surf.mark_dirty()
        post(F, i / FPS)
        out.append(np_view(F.surf)[..., [2, 1, 0]].tobytes())
    return out


# ------------------------------------------------------------------ audio
def muzak(dur, bpm=96, seed=0, bright=0.6):
    """Waiting-room bossa: soft chords + plucked bass."""
    n = int(dur * SR)
    out = np.zeros(n + SR)
    beat = 60 / bpm
    prog = [(110.0, [261.6, 329.6, 392.0]), (146.8, [293.7, 349.2, 440.0]),
            (98.0, [246.9, 293.7, 392.0]), (130.8, [261.6, 329.6, 392.0])]
    tpos, i = 0.0, 0
    while tpos < dur:
        bass, ch = prog[(i // 4) % 4]
        k = int(tpos * SR)
        if i % 4 in (0, 2):
            s = ZT.pluck(bass, 0.5, seed=i) * 0.8
            out[k:k + len(s)] += s
        if i % 4 in (1, 3):
            m = int(0.35 * SR)
            tt = np.arange(m) / SR
            s = sum(np.sin(2 * np.pi * f * tt) for f in ch) * ZT.env_ad(m, 0.01, 0.18) * 0.12
            out[k:k + m] += s
        hat = ZT.noise(int(0.03 * SR), i) * ZT.env_ad(int(0.03 * SR), 0.001, 0.008) * 0.06
        out[k:k + len(hat)] += hat
        tpos += beat / 2
        i += 1
    return out[:n]


def tick_fast(dur):
    n = int(dur * SR)
    out = np.zeros(n)
    step = int(SR / 14)
    click = np.sin(2 * np.pi * 2400 * np.arange(300) / SR) * np.exp(-np.arange(300) / 40)
    for k in range(0, n - 300, step):
        out[k:k + 300] += click * (0.5 if (k // step) % 2 else 0.35)
    return out


def typing(dur, seed=4):
    n = int(dur * SR)
    out = np.zeros(n)
    rs = np.random.RandomState(seed)
    k = 0
    while k < n - 900:
        c = ZT.noise(900, rs.randint(999)) * np.exp(-np.arange(900) / 120) * rs.uniform(0.25, 0.45)
        out[k:k + 900] += c
        k += int(SR * rs.uniform(0.06, 0.13))
    return out


def page_flick(seed):
    m = int(0.05 * SR)
    return ZT.noise(m, seed) * ZT.env_ad(m, 0.002, 0.015) * 0.5


def boing(dur=0.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 180 + 90 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5) * 0.6


def creak(dur=0.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 260 + 120 * t / dur
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    return saw * (0.5 + 0.5 * np.sin(2 * np.pi * 31 * t)) * np.sin(np.pi * t / dur) * 0.22


def poof_snd():
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    return ZT.onepole(ZT.noise(n, 21), 900) * 3 * np.exp(-t * 7)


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
    # music: calm muzak, fast-forward chipmunk version during time-lapse
    calm = muzak(TL0 + 0.05)
    calm *= np.minimum(1, (TL0 - np.arange(len(calm)) / SR) / 0.05)
    put(calm, 0.0, 0.28)
    fast = muzak((TL1 - TL0) * 3, bpm=96)[::3]
    put(fast, TL0, 0.22)
    put(tick_fast(TL1 - TL0), TL0, 0.25)
    put(muzak(END - TL1 + 0.3, bpm=96, seed=2) * 0.8, TL1, 0.18 * 1.0)
    # sfx
    door = ZT.decode(os.path.join(ASSETS, 'sfx', 'door_a.mp3'))
    put(door, 0.0, 0.8)
    put(door, NEXT, 0.8)
    put(typing(1.9), SHOT_B, 0.5, 0.3)
    for k in range(40):
        tt = FLIP_A + (FLIP_B - FLIP_A) * (k / 40) ** (1 / 1.6)
        put(page_flick(k), tt, 0.5, -0.2)
    put(ZT.whoosh(0.35) * 0.8, CAL - 0.2, 0.6)
    put(ZT.ding(1046), CAL, 0.5)
    put(boing(), KCU + 0.15, 0.5)
    put(ZT.whoosh(0.4), TL0 - 0.1, 0.6)
    put(poof_snd(), SKEL, 0.6)
    put(creak(), TURN, 0.8)
    bones = ZT.decode(os.path.join(ASSETS, 'sfx', 'bones_a.mp3'))
    put(bones, JAW, 0.9)
    mix = np.tanh(mix * 1.1) * 0.9
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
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
