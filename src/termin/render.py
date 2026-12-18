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
from cartoon import (upright, C, OUT, KEVIN, TAU, person_style, figure, mix, src, fs, ell, rrect, poly,  # noqa: E402
                     text, shadow, limb)
from render import (Cam, Frame, clamp, lerp, ss, eo, back_out, kf, noise1, blink, np_view, boil,  # noqa: E402
                    GRAIN, W, H, FPS, dust, radial_lines, speed_lines)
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
ASSETS = os.path.join(ROOT, 'assets', 'termin')
BUILD = os.path.join(ROOT, 'build', 'termin')
OUT_MP4 = os.path.join(ROOT, 'facharzt-termin.mp4')
SR = ZT.SR

# ------------------------------------------------------------------ timeline
K1 = 0.15            # "Hallo! Äh… ist ein Notfall."   (Notfall 2.11–2.87)
POINT = 1.05
SHOT_B = 2.95        # receptionist, typing
R3 = 3.00            # "Haben Sie eine Überweisung vom Hausarzt?"  (-> 5.96)
KSHOUT = 6.00        # Kevin close-up
K2 = 6.05            # "Ich hab 'nen PFEIL im Kopf!"  (PFEIL 6.85, -> 8.13)
SHOT_B2 = 8.25
R1 = 8.30            # "Nächster freier Termin… [sigh] im Oktober."  (im Oktober 10.86)
FLIP_A, FLIP_B = 8.90, 10.80
CAL = 10.80          # punch-in on the calendar: OKTOBER 2031
KCU = 11.55          # Kevin deadpan
TWO = 12.20          # two-shot
K3 = 12.35           # "Und… wenn ich privat versichert wäre?"  (privat 14.03, -> 15.55)
SWEET = 15.80        # receptionist transforms
R4 = 15.75           # "Oh! Herr Doktor hat SOFORT Zeit für Sie!"  (-> 18.87)
KCU2 = 19.00
K4 = 19.05           # "War nur Spaß."  (-> 20.57)
SNAP = 20.70         # straight back to bored
R5 = 20.75           # "Oktober."  (-> 21.95)
TL0 = 22.20          # time-lapse
PRIV_A, PRIV_B = 23.55, 26.95   # time-lapse pauses: private patient walks past
R6 = 23.70           # "Herr von Bergen! Der Doktor erwartet Sie schon!"  (-> 26.82)
SKEL = 28.55         # becomes a skeleton (poof)
TL1 = 29.20
R2 = 29.30           # "Herr Müller? … Der Doktor ist jetzt im Urlaub."  (Urlaub -> 32.58)
TURN = 29.65
JAW_SHOT = 32.65
JAW = 32.85
NEXT = 33.60         # next patient (axe)
A1 = 34.15           # "Hallo! Ist ein Notfall."  (-> 36.07)
R3B = 36.30          # "Haben Sie eine Überweisung…" – cut -> loop
END = 38.10

VOICES = [('k1', 'kevin', 'k1_a.mp3', K1), ('r3', 'recep', 'r3.mp3', R3), ('k2', 'kevin', 'k2.mp3', K2),
          ('r1', 'recep', 'r1_b.mp3', R1), ('k3', 'kevin', 'k3.mp3', K3), ('r4', 'recep', 'r4.mp3', R4),
          ('k4', 'kevin', 'k4.mp3', K4), ('r5', 'recep', 'r5.mp3', R5), ('r6', 'recep', 'r6.mp3', R6),
          ('r2', 'recep', 'r2_a.mp3', R2), ('a1', 'axe', 'a1.mp3', A1), ('r3b', 'recep', 'r3.mp3', R3B)]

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
PRIVAT = person_style(31, hair_style='gent', hair=C('#d4d6d9'), top=C('#23314f'), top_kind='suit',
                      tie=C('#8a1f2b'), pocket=C('#f3efe4'), bottom=C('#23314f'), bottom_kind='suit',
                      shoe=C('#6b3d1f'), shoe_accent=C('#6b3d1f'), shoe_kind='oxford',
                      skin=C('#f6d2b8'), detail=2, glasses=True, head_rx=90, head_ry=100, eye_scale=0.85)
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
    """A proper cartoon axe stuck in the top of the head: steel blade sunk in, wooden handle, grip wrap."""
    ex, ey = cx + rx * 0.18, cy - ry * 0.93          # entry point on the skull
    ang = -0.18
    ctx.save()
    # clip: everything outside the head ellipse, so the edge looks buried in the skull
    ctx.new_path()
    ctx.rectangle(-4000, -4000, 8000, 8000)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx * 0.97, ry * 0.97)
    ctx.arc_negative(0, 0, 1, TAU, 0)
    ctx.restore()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.clip()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.translate(ex, ey)
    ctx.rotate(ang)
    # handle: sticks out sideways (an axe that chopped down lands with its handle roughly horizontal)
    ctx.save()
    ctx.translate(0, -88)
    ctx.rotate(-math.pi / 2)
    ctx.scale(1, -1)
    ctx.new_path()
    ctx.move_to(-12, 0)
    ctx.curve_to(-18, -120, -6, -230, -15, -330)
    ctx.line_to(14, -332)
    ctx.curve_to(21, -230, 10, -120, 12, 0)
    ctx.close_path()
    g = cairo.LinearGradient(-16, 0, 16, 0)
    g.add_color_stop_rgb(0, 0.55, 0.33, 0.16)
    g.add_color_stop_rgb(0.45, 0.78, 0.52, 0.28)
    g.add_color_stop_rgb(1, 0.50, 0.30, 0.14)
    ctx.set_source(g)
    ctx.fill_preserve()
    src(ctx, OUT)
    ctx.set_line_width(lw * 0.8)
    ctx.stroke()
    for k, (y0, y1) in enumerate(((-50, -110), (-140, -210), (-80, -160))):
        ctx.move_to(-4 + 5 * k, y0)
        ctx.curve_to(-1 + 5 * k, (y0 + y1) / 2, -6 + 5 * k, (y0 + y1) / 2, -3 + 5 * k, y1)
    src(ctx, (0.35, 0.2, 0.08, 0.7))
    ctx.set_line_width(3)
    ctx.stroke()
    rrect(ctx, -18, -328, 36, 60, 8)
    fs(ctx, C('#2b2b2b'), lw * 0.8)
    for k in range(4):
        ctx.move_to(-17, -316 + k * 14)
        ctx.line_to(17, -308 + k * 14)
    src(ctx, (1, 1, 1, 0.25))
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.restore()
    # blade: fan shape, cutting edge curved downward (into the head)
    ctx.save()
    ctx.scale(0.8, 0.8)
    ctx.new_path()
    ctx.move_to(-30, -120)
    ctx.line_to(30, -120)
    ctx.line_to(32, -78)
    ctx.curve_to(60, -55, 92, -20, 100, 30)
    ctx.curve_to(40, 52, -40, 52, -100, 30)
    ctx.curve_to(-92, -20, -60, -55, -32, -78)
    ctx.close_path()
    g = cairo.LinearGradient(-100, -60, 100, 40)
    g.add_color_stop_rgb(0, 0.45, 0.50, 0.56)
    g.add_color_stop_rgb(0.5, 0.80, 0.85, 0.90)
    g.add_color_stop_rgb(1, 0.52, 0.57, 0.63)
    ctx.set_source(g)
    ctx.fill_preserve()
    src(ctx, OUT)
    ctx.set_line_width(lw)
    ctx.stroke()
    # bright bevel along the edge
    ctx.new_path()
    ctx.move_to(-86, 14)
    ctx.curve_to(-35, 32, 35, 32, 86, 14)
    src(ctx, (1, 1, 1, 0.85))
    ctx.set_line_width(9)
    ctx.stroke()
    # shine streak
    ctx.move_to(-48, -50)
    ctx.line_to(-20, -8)
    src(ctx, (1, 1, 1, 0.55))
    ctx.set_line_width(7)
    ctx.stroke()
    # eye/rivet where the handle goes through
    rrect(ctx, -32, -132, 64, 40, 9)
    fs(ctx, C('#6b737c'), lw * 0.8)
    ctx.restore()
    ctx.restore()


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
    # clock (second hand ticks in real time)
    wall_clock(ctx, 900, -1000, 72, 9.2 + t / 3600.0, sec=t)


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
    """Flat-screen monitor in 3/4 view, screen turned towards the receptionist, plus keyboard & mouse."""
    ctx.save()
    ctx.translate(62, 0)       # keep her face clear
    # stand
    rrect(ctx, 528, -438, 16, 78, 4)
    fs(ctx, C('#4a4f57'), 4)
    ell(ctx, 536, -356, 46, 9)
    fs(ctx, C('#3a3e45'), 4)
    # back shell / thickness (side facing the viewer)
    poly(ctx, [(548, -632), (574, -622), (574, -436), (548, -428)])
    fs(ctx, C('#2b2f36'), 5)
    # screen face, foreshortened
    poly(ctx, [(470, -650), (548, -632), (548, -428), (470, -414)])
    fs(ctx, C('#1d2026'), 5)
    g = cairo.LinearGradient(476, -640, 542, -425)
    g.add_color_stop_rgb(0, 0.55, 0.78, 0.95)
    g.add_color_stop_rgb(1, 0.30, 0.52, 0.78)
    ctx.set_source(g)
    poly(ctx, [(478, -638), (541, -623), (541, -437), (478, -425)])
    ctx.fill()
    # calendar-booking UI rows on the screen
    for k in range(7):
        y0 = -610 + k * 24
        ctx.move_to(484, y0 + (k * 0.0))
        ctx.line_to(534, y0 + 3)
        src(ctx, (1, 1, 1, 0.75) if k else (0.9, 0.2, 0.2, 0.9))
        ctx.set_line_width(7 if k == 0 else 4)
        ctx.stroke()
    # glare
    poly(ctx, [(484, -632), (500, -628), (486, -560), (480, -562)])
    src(ctx, (1, 1, 1, 0.35))
    ctx.fill()
    # power LED
    ell(ctx, 536, -440, 3, 3)
    src(ctx, C('#5be36b'))
    ctx.fill()
    ctx.restore()
    # keyboard + mouse on the counter
    poly(ctx, [(318, -352), (452, -352), (446, -366), (324, -366)])
    fs(ctx, C('#e6e6e2'), 4)
    for k in range(9):
        ctx.move_to(330 + k * 13, -361)
        ctx.line_to(338 + k * 13, -361)
    src(ctx, (0.45, 0.45, 0.45, 1))
    ctx.set_line_width(4)
    ctx.stroke()
    ell(ctx, 680, -360, 15, 8)
    fs(ctx, C('#e6e6e2'), 4)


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


SEASONS = ['WINTER', 'FRÜHLING', 'SOMMER', 'HERBST']


def season_of(p):
    """p = years since Jan 2026 (fractional). Returns (season index, blend to next, year)."""
    month = (p % 1) * 12                      # 0 = Jan
    sk = ((month + 1) % 12) / 3               # Dec-Feb winter, Mar-May spring, ...
    return int(sk) % 4, sk - int(sk), 2026 + int(p)


def tree(ctx, x, y, h, season, blend, t):
    """Tree standing at (x, y) ground, height h, drawn for the given season."""
    trunk = C('#6b4a33')
    ctx.new_path()
    ctx.move_to(x - 14, y)
    ctx.curve_to(x - 10, y - h * 0.3, x - 8, y - h * 0.5, x - 6, y - h * 0.62)
    ctx.line_to(x + 6, y - h * 0.62)
    ctx.curve_to(x + 8, y - h * 0.5, x + 10, y - h * 0.3, x + 14, y)
    ctx.close_path()
    fs(ctx, trunk, 4)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for (dx, dy, ex, ey, wd) in ((0, 0.55, -0.32, 0.82, 9), (0, 0.5, 0.34, 0.8, 9), (0, 0.6, 0.04, 0.98, 8),
                                 (-0.18, 0.7, -0.38, 0.95, 5), (0.2, 0.68, 0.42, 0.93, 5)):
        ctx.move_to(x + dx * h, y - dy * h)
        ctx.line_to(x + ex * h, y - ey * h)
        src(ctx, OUT)
        ctx.set_line_width(wd + 6)
        ctx.stroke_preserve()
        src(ctx, trunk)
        ctx.set_line_width(wd)
        ctx.stroke()
    blobs = [(-0.22, 0.8, 0.26), (0.22, 0.8, 0.26), (0, 0.92, 0.3), (-0.05, 0.72, 0.26)]
    if season == 0:   # winter: bare, snow on branches
        for (dx, dy, ex, ey, wd) in ((0, 0.55, -0.32, 0.82, 9), (0, 0.5, 0.34, 0.8, 9), (0, 0.6, 0.04, 0.98, 8)):
            ell(ctx, x + ex * h, y - ey * h - 4, 14, 6)
            src(ctx, (1, 1, 1, 1))
            ctx.fill()
        return
    col = {1: C('#9ee07a'), 2: C('#2f9a52'), 3: C('#e3862c')}[season]
    scale = {1: 0.75, 2: 1.0, 3: 0.9}[season]
    for bx, by, r in blobs:
        ell(ctx, x + bx * h, y - by * h, r * h * scale, r * h * 0.8 * scale)
        fs(ctx, col, 4)
    if season == 1:   # spring blossoms
        for k in range(14):
            a = k * 2.4
            ell(ctx, x + math.cos(a) * h * 0.3 * ((k % 4) / 4 + 0.3), y - h * 0.83 + math.sin(a) * h * 0.18, 7, 7)
            src(ctx, C('#ffb6d0'))
            ctx.fill()
    if season == 2:   # summer: apples
        for k in range(6):
            a = k * 1.9
            ell(ctx, x + math.cos(a) * h * 0.25, y - h * 0.82 + math.sin(a) * h * 0.15, 9, 9)
            fs(ctx, C('#e2392f'), 2)
    if season == 3:   # autumn: falling leaves
        for k in range(8):
            ph = (t * 0.9 + k * 0.137) % 1
            lx = x + (k - 3.5) * h * 0.11 + math.sin(t * 5 + k) * 14
            ly = y - h * 0.7 + ph * h * 0.7
            ell(ctx, lx, ly, 9, 5, rot=t * 4 + k)
            src(ctx, C('#d4561e') if k % 2 else C('#f0a830'))
            ctx.fill()


def season_window(ctx, x, y, w, h, p, t=0.0):
    """Window onto the street; p = years since Jan 2026. Seasons are drawn so they read at a glance."""
    season, blend, year = season_of(p)
    sky = [C('#c9d6e2'), C('#a9dcff'), C('#5fb8ff'), C('#f2c48d')][season]
    ground = [C('#ffffff'), C('#8fd46a'), C('#59b54c'), C('#c99a4a')][season]
    rrect(ctx, x - 18, y - 18, w + 36, h + 36, 8)
    fs(ctx, C('#f7f3ea'), 5)
    ctx.save()
    ctx.rectangle(x, y, w, h)
    ctx.clip()
    src(ctx, sky)
    ctx.paint()
    gy = y + h * 0.78
    # sun (summer strong, spring/autumn soft), clouds in winter/autumn
    if season in (1, 2, 3):
        ell(ctx, x + w * 0.2, y + h * 0.18, 34 if season == 2 else 26, 34 if season == 2 else 26)
        fs(ctx, C('#ffe14d') if season == 2 else C('#ffeaa0'), 3)
    if season in (0, 3):
        for cx_, cy_ in ((0.25, 0.16), (0.7, 0.1)):
            for dx in (-28, 0, 28):
                ell(ctx, x + w * cx_ + dx, y + h * cy_ + (0 if dx else -10), 30, 20)
                src(ctx, (0.95, 0.95, 0.97, 1) if season == 0 else (0.85, 0.82, 0.8, 1))
                ctx.fill()
    # distant house
    hx = x + w * 0.04
    ctx.rectangle(hx, gy - 70, 90, 70)
    fs(ctx, C('#e9d8c0'), 3)
    poly(ctx, [(hx - 10, gy - 68), (hx + 45, gy - 112), (hx + 100, gy - 68)])
    fs(ctx, C('#c4533c'), 3)
    if season == 0:
        poly(ctx, [(hx - 10, gy - 68), (hx + 45, gy - 112), (hx + 100, gy - 68), (hx + 45, gy - 100)])
        src(ctx, (1, 1, 1, 1))
        ctx.fill()
    ctx.rectangle(hx + 30, gy - 50, 26, 24)
    fs(ctx, C('#ffe9a8'), 2)
    # ground
    ctx.rectangle(x, gy, w, h - (gy - y))
    src(ctx, ground)
    ctx.fill()
    ctx.move_to(x, gy)
    ctx.line_to(x + w, gy)
    src(ctx, OUT)
    ctx.set_line_width(3)
    ctx.stroke()
    if season == 1:  # flowers
        for k in range(7):
            ell(ctx, x + 20 + k * w / 7, gy + 18 + (k % 2) * 10, 6, 6)
            src(ctx, [C('#ff6fa0'), C('#ffd54d'), C('#ffffff')][k % 3])
            ctx.fill()
    tree(ctx, x + w * 0.66, gy + 4, h * 0.75, season, blend, t)
    if season == 0:  # snowman + snowfall
        sx_ = x + w * 0.3
        for r, oy in ((26, -22), (19, -60), (13, -89)):
            ell(ctx, sx_, gy + oy, r, r)
            fs(ctx, C('#ffffff'), 3)
        poly(ctx, [(sx_ + 4, gy - 89), (sx_ + 22, gy - 86), (sx_ + 4, gy - 84)])
        src(ctx, C('#f08a24'))
        ctx.fill()
        for k in range(22):
            px = x + (k * 53 + t * 40) % w
            py = y + (k * 97 + t * 160) % h
            ell(ctx, px, py, 5, 5)
            src(ctx, (1, 1, 1, 0.95))
            ctx.fill()
    ctx.restore()
    # window frame cross
    ctx.rectangle(x + w / 2 - 6, y, 12, h)
    ctx.rectangle(x, y + h / 2 - 6, w, 12)
    src(ctx, C('#f7f3ea'))
    ctx.fill()
    ctx.rectangle(x, y, w, h)
    src(ctx, OUT)
    ctx.set_line_width(4)
    ctx.stroke()
    # season + year plate under the window, readable on a phone (hidden while the private patient passes)
    if PRIV_A <= t < PRIV_B:
        return
    rrect(ctx, x + w / 2 - 150, y + h + 30, 300, 62, 12)
    fs(ctx, C('#2c4a40'), 4)
    text(ctx, f'{SEASONS[season]} {year}', x + w / 2, y + h + 74, 34, C('#ffffff'))


def wall_clock(ctx, x, y, r, tm, sec=None):
    """Classic station-style wall clock: dark rim, white dial, ticks, numerals, hands, red second hand."""
    ell(ctx, x + 6, y + 8, r * 1.12, r * 1.12)          # soft drop shadow on the wall
    src(ctx, (0, 0, 0, 0.12))
    ctx.fill()
    ell(ctx, x, y, r * 1.12, r * 1.12)
    fs(ctx, C('#3b3f46'), 6)                              # rim
    ell(ctx, x, y, r, r)
    fs(ctx, C('#fbfaf6'), 4)                              # dial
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
    season_window(ctx, WX + 110, -1080, 270, 320, 0.95 + lapse * 4.8, t)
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
    ctx.translate(W / 2, 320)
    ctx.scale(pop, pop)
    rrect(ctx, -400, -66, 800, 92, 28)
    src(ctx, (0, 0, 0, 0.55 * a))
    ctx.fill()
    text(ctx, 'Facharzt in Deutschland:', 0, 0, 57, (1, 1, 1, a), outline=(0, 0, 0, a), ow=14)
    ctx.restore()


# ------------------------------------------------------------------ shots
def shot_enter(F, t, who='kevin'):
    """Reception wide: door opens, patient walks in."""
    t0 = 0.0 if who == 'kevin' else NEXT
    lt = t - t0
    door_k = ss(0.0, 0.25, lt) * (1 - ss(0.9, 1.3, lt))
    cam = Cam(50, -520, 0.74)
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
                  expr='grin', look=(0.7, 0), blink=blink(t, 2.0), head_extra=axe_head, mouth=mouth('axe', t))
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
    cam = Cam(560, -640, 1.15)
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
    z = lerp(2.75, 2.55, eo(clamp(hit / 0.25)))
    cam = Cam(665, -815, z)
    F.draw(cam, lambda c: reception(c, t, page=page))
    radial_lines(F.ctx, W / 2, H / 2, clamp(1.1 - hit * 1.2), t, col=(1, 0.3, 0.25))


def shot_kcu(F, t):
    """Kevin close-up: deadpan stare, arrow wobbles once."""
    lt = t - KCU
    cam = Cam(-100, -390, 1.45)
    F.draw(cam, lambda c: reception(c, t, page=len(PAGES) - 1))
    F.blur(3)
    wob = math.sin(lt * 26) * math.exp(-max(0, lt - 0.15) * 4) * (lt > 0.15)
    F.hero(cam, lambda c: kevin(c, t, -80, expr='bored', look=(0, 0), blink=1.0 if 0.35 < lt < 0.43 else 0.0,
                               arm_f=(10, 20), head_extra=arrow_head(wob * 3)), ga=0.0)


LP_PAUSE = 0.42


def lapse_k(t):
    if t < PRIV_A:
        return LP_PAUSE * clamp((t - TL0) / (PRIV_A - TL0))
    if t < PRIV_B:
        return LP_PAUSE
    return LP_PAUSE + (1 - LP_PAUSE) * clamp((t - PRIV_B) / (SKEL - PRIV_B))


def gold_card(c):
    rrect(c, -70, -125, 140, 90, 10)
    fs(c, C('#e8c04a'), 5)
    text(c, 'PRIVAT', 0, -69, 30, C('#5a3d00'))


def sit_kw(t, lapse):
    slump = ss(0.0, 0.6, lapse)
    return dict(expr='bored', mouth=0.0, look=(0.2 * math.sin(t * 9), 0.3), head_tilt=-8 * slump + 4 * math.sin(t * 7),
                lean=-4 - 6 * slump, arm_f=(25, 40 + 30 * slump), arm_b=(20, 35), blink=blink(t, 0.7))


def shot_lapse(F, t):
    lp = lapse_k(t)
    cam = Cam(WX - 60, -520, 0.90)
    F.draw(cam, lambda c: waiting_room(c, t, lapse=lp))
    F.blur(0.6)
    if t < SKEL:
        g = ss(0.1, 0.95, lp)
        kw = sit_kw(t, lp)
        pk = clamp((t - PRIV_A) / (PRIV_B - PRIV_A - 0.4))
        px = lerp(WX - 470, WX + 760, pk)
        if PRIV_A <= t < PRIV_B:
            kw.update(expr='nervous', look=(clamp((px - WX - 20) / 260, -1, 1), -0.1),
                      head_tilt=clamp((px - WX - 20) / 300, -1, 1) * 8, blink=blink(t, 0.2))
        lean_in = back_out(clamp((t - PRIV_A) / 0.3)) * (1 - ss(PRIV_B - 0.35, PRIV_B - 0.05, t))

        def draw(c):
            if lean_in > 0.01:
                c.save()
                c.rectangle(WX - 520, -2000, 220, 2000)
                c.clip()
                figure(c, RECEP, WX - 640 + 170 * lean_in, 0, 1.0, face=1, expr='grin', mouth=mouth('recep', t),
                       blink=blink(t, 1.3), look=(0.9, 0.0), arm_f=(150, 20), arm_b=(10, 20), lean=8, head_tilt=8,
                       hand_f='open')
                c.restore()
            seated(c, KEVIN, WX + 20, SEAT_Y, head_extra=lambda *a: (beard(g)(*a), arrow_head()(*a)), **kw)
        F.hero(cam, draw, ga=0.0)
        if PRIV_A <= t < PRIV_B:
            w = px / 30.0
            sw = math.sin(w) * 26
            F.hero(cam, lambda c: (shadow(c, px, 70, 130),
                                   figure(c, PRIVAT, px, 70, 1.02, walk=w, stride=56, lift=26, expr='smug',
                                          look=(0.6, -0.3), head_tilt=-7, arm_b=(-sw, 20),
                                          arm_f=(35, 30), hold_f=upright(gold_card), blink=0.0)),
                   glow=(1.0, 0.82, 0.3), ga=0.75)
            sx, sy = cam.to_screen(px, -680) if hasattr(cam, 'to_screen') else (None, None)
            if sx is not None:
                pa = ss(PRIV_A, PRIV_A + 0.2, t) * (1 - ss(PRIV_B - 0.6, PRIV_B - 0.4, t))
                sx = clamp(sx, SAFE_X0 + 255, SAFE_X1 - 255)
                rrect(F.ctx, sx - 250, sy - 60, 500, 90, 45)
                fs(F.ctx, C('#e8c04a', pa), 6)
                text(F.ctx, 'PRIVATPATIENT', sx, sy + 2, 52, C('#3a2700', pa))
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
        paused = PRIV_A <= t < PRIV_B
        a = 0.85 if (int(t * 4) % 2 == 0 or paused) else 0.55
        rrect(ctx, 128, 392, 330, 76, 38)
        src(ctx, (0, 0, 0, 0.5))
        ctx.fill()
        poly(ctx, [(160, 410), (198, 430), (160, 450)])
        if not paused:
            poly(ctx, [(198, 410), (236, 430), (198, 450)])
        src(ctx, (1, 1, 1, a))
        ctx.fill()
        text(ctx, 'x1' if paused else 'x1000', 345, 450, 52, (1, 1, 1, a), outline=(0, 0, 0, a * 0.7), ow=8)


def shot_recall(F, t):
    lt = t - TL1
    cam = Cam(WX - 60, -520, 0.90)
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
    cam = Cam(WX + 30, -400, 1.45)
    cam = cam.shaken(6 * math.exp(-max(0, t - JAW - 0.1) * 6) * (t > JAW + 0.1), t)
    F.draw(cam, lambda c: waiting_room(c, t, lapse=1.0))
    F.blur(3)
    jaw = clamp((t - JAW) / 0.28)
    kw = sit_kw(t, 1.0)
    kw.update(expr='neutral', blink=0.0, arm_f=(15, 60), head_tilt=2)
    F.hero(cam, lambda c: seated(c, SKELETON, WX + 20, SEAT_Y, face=-1,
                                 head_extra=lambda *a: (skull(jaw=jaw * 1.2)(*a), arrow_head()(*a)), **kw), ga=0.0)


def shot_kshout(F, t):
    """Kevin close-up: 'Ich hab 'nen PFEIL im Kopf!'"""
    lt = t - KSHOUT
    pfeil = ss(K2 + 0.75, K2 + 0.85, t)
    cam = Cam(-100, -390, 1.45)
    cam = cam.shaken(5 * pfeil * math.exp(-max(0, t - K2 - 0.85) * 5), t)
    F.draw(cam, lambda c: reception(c, t, page=0))
    F.blur(3)
    F.hero(cam, lambda c: kevin(c, t, -80, expr='shout' if pfeil > 0.5 else 'shock', look=(0.6, 0),
                               arm_f=(lerp(30, 115, ss(0, 0.2, lt)), lerp(20, 55, ss(0, 0.2, lt))), hand_f='point',
                               arm_b=(lerp(10, -40, pfeil), lerp(20, 60, pfeil)), hand_b='open',
                               head_extra=arrow_head(math.sin(t * 30) * pfeil)), ga=0.0)


def shot_two(F, t):
    """Two-shot: Kevin leans on the counter, sly: '…wenn ich privat versichert wäre?'"""
    lt = t - TWO
    cam = Cam(190, -480, 0.86)
    F.draw(cam, lambda c: reception(c, t, page=len(PAGES) - 1))
    F.blur(0.8)
    sly = ss(K3 + 1.6, K3 + 1.9, t)
    F.hero(cam, lambda c: (receptionist(c, t),
                           counter_front(c), monitor(c),
                           kevin(c, t, -70, expr='smirk', look=(0.8, 0.1), lean=6 + 4 * sly,
                                 arm_f=(lerp(60, 75, sly), lerp(60, 40, sly)), arm_b=(15, 30),
                                 brow_extra=10 * sly + 6 * math.sin(t * 14) * sly,
                                 head_extra=arrow_head())), ga=0.0)


def sparkle(ctx, x, y, r, a):
    ctx.save()
    ctx.translate(x, y)
    ctx.new_path()
    for k in range(8):
        ang = k / 8 * TAU
        rr = r if k % 2 == 0 else r * 0.25
        ctx.line_to(math.cos(ang) * rr, math.sin(ang) * rr)
    ctx.close_path()
    src(ctx, (1, 1, 1, a))
    ctx.fill()
    ctx.restore()


def heart(ctx, x, y, r, col):
    ctx.save()
    ctx.translate(x, y)
    ctx.new_path()
    ctx.move_to(0, r * 0.9)
    ctx.curve_to(-r * 1.6, -r * 0.2, -r * 0.6, -r * 1.3, 0, -r * 0.45)
    ctx.curve_to(r * 0.6, -r * 1.3, r * 1.6, -r * 0.2, 0, r * 0.9)
    ctx.close_path()
    fs(ctx, col, 4)
    ctx.restore()


def shot_sweet(F, t):
    """'Oh! Herr Doktor hat SOFORT Zeit für Sie!' – pink glow, sparkles, hearts."""
    lt = t - SWEET
    pop = back_out(clamp(lt / 0.22), 2.5)
    cam = Cam(440, -580, lerp(1.3, 1.4, pop))
    F.draw(cam, lambda c: reception(c, t, page=len(PAGES) - 1))
    ctx = F.ctx
    ctx.save()
    g = cairo.RadialGradient(W / 2, H * 0.45, 50, W / 2, H * 0.45, H * 0.7)
    g.add_color_stop_rgba(0, 1, 0.85, 0.95, 0.85)
    g.add_color_stop_rgba(1, 1, 0.45, 0.7, 0.75)
    ctx.set_source(g)
    ctx.paint()
    ctx.restore()
    radial_lines(ctx, W / 2, H * 0.45, 0.8, t, col=(1, 1, 1))
    F.hero(cam, lambda c: (receptionist(c, t, call=True, expr='grin', look=(0.4, -0.15), head_tilt=6 * math.sin(lt * 5),
                                        arm_f=(lerp(38, 95, pop), lerp(72, 110, pop)),
                                        arm_b=(lerp(34, 92, pop), lerp(76, 112, pop)), hand_f='open', hand_b='open',
                                        squash=1 + 0.05 * math.sin(lt * 9) * math.exp(-lt * 2)),
                           counter_front(c)), glow=(1.0, 0.6, 0.85), ga=0.8)
    for k in range(16):
        ph = (lt * 1.6 + k * 0.37) % 1
        x = (k * 263) % W
        y = H * 0.9 - ph * H * 0.8
        if k % 3 == 0:
            heart(ctx, x, y, 26 + 8 * math.sin(k), C('#ff4f8b', 0.9 * (1 - ph)))
        else:
            sparkle(ctx, x, y, 30 * (1 - ph) + 8, 0.95 * (1 - ph))


def shot_kcu2(F, t):
    """Kevin deadpan: 'War nur Spaß.'"""
    lt = t - KCU2
    cam = Cam(-100, -390, 1.45)
    F.draw(cam, lambda c: reception(c, t, page=len(PAGES) - 1))
    F.blur(3)
    F.hero(cam, lambda c: kevin(c, t, -80, expr='smirk' if lt > 0.15 else 'bored', look=(0.2, 0),
                               arm_f=(10, 20), head_extra=arrow_head()), ga=0.0)


def shot_snap(F, t):
    """Straight back to bored: 'Oktober.'"""
    lt = t - SNAP
    cam = Cam(560, -640, 1.15)
    F.draw(cam, lambda c: reception(c, t, page=len(PAGES) - 1))
    F.blur(0.8)
    F.hero(cam, lambda c: (receptionist(c, t), counter_front(c), monitor(c)), ga=0.0)
    if lt < 0.25:  # leftover sparkles fading
        for k in range(6):
            sparkle(F.ctx, 200 + k * 140, 700 + (k % 2) * 200, 26, 0.9 * (1 - lt / 0.25))


SHOTS = [
    (0.0, shot_enter),
    (SHOT_B, shot_recep),
    (KSHOUT, shot_kshout),
    (SHOT_B2, shot_recep),
    (CAL, shot_cal),
    (KCU, shot_kcu),
    (TWO, shot_two),
    (SWEET, shot_sweet),
    (KCU2, shot_kcu2),
    (SNAP, shot_snap),
    (TL0, shot_lapse),
    (TL1, shot_recall),
    (JAW_SHOT, shot_jaw),
    (NEXT, lambda F, t: shot_enter(F, t, who='axe')),
]


# ------------------------------------------------------------------ subtitles (word-by-word, TikTok style)
# (clip start, speaker, end (rel), [(word, rel start or None), ...], emphasised words)
SUB_LINES = [
    (K1, 'kevin', 2.72, [('Hallo!', 0.16), ('Äh…', 0.96), ('ist', 1.55), ('ein', 1.75), ('Notfall.', 1.96)], {'Notfall.'}),
    (R3, 'recep', 2.96, [('Haben', 0.24), ('Sie', 0.5), ('eine', 0.66), ('Überweisung', 0.92), ('vom', 1.75),
                         ('Hausarzt?', 2.0)], {'Überweisung'}),
    (K2, 'kevin', 2.08, [('Ich', 0.24), ('hab', 0.42), ("'nen", 0.6), ('PFEIL', 0.8), ('im', 1.2), ('Kopf!!', 1.45)],
     {'PFEIL'}),
    (R1, 'recep', 3.84, [('Nächster', 0.16), ('freier', 0.8), ('Termin…', 1.3), ('im', 2.56), ('Oktober.', 2.9)],
     {'Oktober.'}),
    (K3, 'kevin', 3.2, [('Und…', 0.5), ('wenn', 1.04), ('ich', 1.4), ('privat', 1.68), ('versichert', 2.15),
                        ('wäre?', 2.75)], {'privat'}),
    (R4, 'recep', 3.12, [('Oh!', 0.16), ('Herr', 0.8), ('Doktor', 1.0), ('hat', 1.3), ('SOFORT', 1.48), ('Zeit', 2.2),
                         ('für', 2.55), ('Sie!', 2.75)], {'SOFORT'}),
    (K4, 'kevin', 1.52, [('War', 0.16), ('nur', 0.5), ('Spaß.', 0.85)], set()),
    (R5, 'recep', 1.2, [('Oktober.', 0.16)], {'Oktober.'}),
    (R6, 'recep', 3.12, [('Herr', 0.08), ('von', 0.4), ('Bergen!', 0.6), ('Der', 1.5), ('Doktor', 1.7),
                         ('erwartet', 2.1), ('Sie', 2.55), ('schon!', 2.7)], set()),
    (R2, 'recep', 3.28, [('Herr', 0.08), ('Müller?', 0.4), ('Der', 1.3), ('Doktor', 1.52), ('ist', 1.95),
                         ('jetzt', 2.15), ('im', 2.45), ('Urlaub.', 2.64)], {'Urlaub.'}),
    (A1, 'axe', 1.92, [('Hallo!', 0.08), ('Ist', 0.85), ('ein', 1.05), ('Notfall.', 1.24)], {'Notfall.'}),
    (R3B, 'recep', 2.96, [('Haben', 0.24), ('Sie', 0.5), ('eine', 0.66), ('Überweisung', 0.92)], {'Überweisung'}),
]
SUB_COL = {'kevin': C('#ffb14a'), 'recep': C('#ff8fb0'), 'axe': C('#7fe08a')}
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
    items = []
    for w, ws in words:
        size = SUB_SIZE * (1.18 if w in emph else 1.0)
        ctx.set_font_size(size)
        items.append((w, st + ws, size, ctx.text_extents(w).x_advance))
    # greedy wrap within the safe width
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
    # backing pill for readability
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


def choir(dur, base=523.25):
    """Angelic 'aaah' pad."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t)
    x = np.zeros(n)
    for f, a in ((base, 1.0), (base * 1.25, 0.8), (base * 1.5, 0.7), (base * 2, 0.35)):
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        x += a * (np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph))
    env = np.minimum(1, t / 0.12) * np.minimum(1, (dur - t) / 0.5).clip(0, 1)
    return x * env * 0.12


def tape_stop(dur=0.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 300 * (1 - t / dur) ** 2 + 30
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - t / dur) * 0.5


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
    # music: calm muzak; chipmunk fast-forward version during the time-lapse
    def calm_until(t0, t1, g, seed=0):
        x = muzak(t1 - t0 + 0.05, seed=seed)
        x *= np.minimum(1, ((t1 - t0) - np.arange(len(x)) / SR) / 0.05).clip(0, 1)
        put(x, t0, g)
    calm_until(0.0, TL0, 0.26)
    for a_, b_ in ((TL0, PRIV_A), (PRIV_B, TL1)):
        put(muzak((b_ - a_) * 3 + 0.1, bpm=96)[::3][:int((b_ - a_) * SR)], a_, 0.22)
        put(tick_fast(b_ - a_), a_, 0.25)
    calm_until(PRIV_A, PRIV_B, 0.2, seed=3)
    put(tape_stop(), PRIV_A - 0.25, 0.5)
    put(ZT.whoosh(0.3), PRIV_B - 0.1, 0.5)
    calm_until(TL1, END + 0.2, 0.16, seed=2)
    # sfx
    door = ZT.decode(os.path.join(ASSETS, 'sfx', 'door_a.mp3'))
    put(door, 0.0, 0.8)
    put(door, NEXT, 0.8)
    put(typing(2.9), SHOT_B, 0.45, 0.3)
    put(typing(2.4, seed=9), SHOT_B2, 0.45, 0.3)
    put(typing(1.4, seed=5), SNAP, 0.45, 0.3)
    for k in range(40):
        tt = FLIP_A + (FLIP_B - FLIP_A) * (k / 40) ** (1 / 1.6)
        put(page_flick(k), tt, 0.5, -0.2)
    put(ZT.whoosh(0.35) * 0.8, CAL - 0.2, 0.6)
    put(ZT.ding(1046), CAL, 0.5)
    put(boing(), KCU + 0.15, 0.5)
    put(ZT.whoosh(0.3), K2 + 0.7, 0.4)
    put(choir(2.9), SWEET - 0.05, 0.42)
    for k in range(10):
        put(ZT.ding(2093 + 220 * (k % 4)) * 0.4, SWEET + k * 0.27, 0.25, (-0.6 + 0.13 * k))
    put(ZT.scratch(), SNAP - 0.05, 0.5)
    put(ZT.whoosh(0.4), TL0 - 0.1, 0.6)
    put(choir(1.2, base=392.0), PRIV_A + 0.05, 0.25)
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
