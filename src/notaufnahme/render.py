"""NOTAUFNAHME IN DEUTSCHLAND – TikTok cartoon sketch (~36 s, 9:16).

Kevin hobbles in on crutches, leg bent like a lightning bolt: "Notfall! Mein Bein!" – "Versichertenkarte."
"Erst mal Fragebogen ausfüllen." – the questionnaire unfolds to the floor; last page: "Ist es ein Notfall?"
Waiting room ("Wartezeit: ca. 9 Std."): knife in the back reading the paper, pot stuck on a head, the skeleton
with Nr. 3. Time-lapse (day, night, day; beard). Private patient with a paper cut: "Der Herr Doktor kommt
SOFORT!" – stretcher, siren. Doctor, never looking up: "Ibuprofen. Viel trinken." – "Mein Bein ist
UMGEKNICKT!" – "…Dann ZWEI Ibuprofen." Loop: next patient with an anvil on his foot – "Versichertenkarte."

Built on the Facharzt-Termin template (src/termin/render.py is imported as a library).

python3 render.py                        # -> ../../notaufnahme.mp4
SAFE=1 python3 render.py preview 1 4.5   # stills -> build/notaufnahme/stills/ (red = TikTok UI zones)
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
                     text, shadow, limb)
from render import (Frame, clamp, lerp, ss, eo, back_out, kf, blink, np_view, boil,  # noqa: E402
                    GRAIN, W, H, FPS, radial_lines)
import timeline as ZT  # noqa: E402

_spec = importlib.util.spec_from_file_location('termin_lib', os.path.join(HERE, '..', 'termin', 'render.py'))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)

Cam = T.Cam
SAFE_X0, SAFE_X1, SAFE_Y0, SAFE_Y1 = T.SAFE_X0, T.SAFE_X1, T.SAFE_Y0, T.SAFE_Y1

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ASSETS = os.path.join(ROOT, 'assets', 'notaufnahme')
TERMIN_SFX = os.path.join(ROOT, 'assets', 'termin', 'sfx')
BUILD = os.path.join(ROOT, 'build', 'notaufnahme')
OUT_MP4 = os.path.join(ROOT, 'notaufnahme.mp4')
SR = ZT.SR

# ------------------------------------------------------------------ timeline (seconds)
K1 = 0.20            # Kevin: "Notfall! Mein Bein!"  (Notfall +0.19, Bein +1.45, end +1.80)
TWO = 2.10           # two-shot at the counter
R1 = 2.15            # Rezeption: "Versichertenkarte."  (+0.06 .. +1.46)
CARD = 3.65          # Kevin slaps his card on the reader
BEEP = 3.95
R2 = 4.10            # "Erst mal Fragebogen ausfüllen."  (+0.06 .. +2.08)
SLAP = 4.75          # the questionnaire stack lands on the counter
UNFOLD = 6.30        # Kevin lifts it – it unfolds down to the floor (leporello)
QCU = 7.30           # close-up: last page "Ist es ein Notfall?"
TICK = 8.15          # pen ticks "Ja"
WAIT = 9.00          # waiting room wide (readable pause)
LP0 = 9.90           # time-lapse
LP1 = 13.00          # pause: someone comes in
PRIV = 13.05         # reception: private patient walks in
P1 = 13.75           # "Papierschnitt. Ich bin privat versichert."  (+0.30, privat +2.35, end +3.32)
SWEET = 17.15        # receptionist transforms
R3 = 17.15           # "Der Herr Doktor kommt SOFORT!"  (SOFORT +1.38, end +1.85)
RUSH = 19.10         # stretcher + siren: in, scoop, out
GAPE = 20.55         # waiting room: everyone stares
LP2, LP3 = 21.45, 22.55   # time-lapse again
DOC = 22.55          # doctor's office
A1 = 22.80           # Arzt: "Ibuprofen. Viel trinken."  (+0.13, Viel +1.66, end +2.39)
K2 = 25.35           # Kevin: "Mein Bein ist UMGEKNICKT!"  (UMGEKNICKT +1.0, end +1.89)
LOOK = 27.30         # the doctor glances at the leg …
A2 = 27.85           # "…Dann ZWEI Ibuprofen."  (+0.29, ZWEI +0.8, end +1.90)
PRINT = 29.10        # prescription card
NEXT = 30.35         # reception: next patient (anvil on the foot)
N1 = 31.20           # "Notfall!"  (+0.16 .. +1.09)
R1B = 32.45          # "Versichertenkarte."  -> loop
CTA = 34.10
END = 36.00

VOICES = [('kevin', 'k1.mp3', K1), ('recep', 'r1.mp3', R1), ('recep', 'r2.mp3', R2), ('privat', 'p1.mp3', P1),
          ('recep', 'r3.mp3', R3), ('arzt', 'a1.mp3', A1), ('kevin', 'k2.mp3', K2), ('arzt', 'a2.mp3', A2),
          ('next', 'n1.mp3', N1), ('recep', 'r1.mp3', R1B)]


def load_env():
    env = []
    for who, fn, start in VOICES:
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
    best = 0.0
    for w, start, e in ENV:
        if w == who:
            i = int((t - start) * FPS)
            if 0 <= i < len(e):
                best = max(best, min(1.0, float(e[i]) ** 0.75 * 0.95))
    return best


# ------------------------------------------------------------------ characters
KEV = dict(KEVIN, zigzag=1.0)
RECEP = T.RECEP
PRIVAT = T.PRIVAT
SKELETON = dict(T.SKELETON, top=C('#8c8c8c'), top_kind='tshirt', bottom=C('#5e5e5e'))
ARZT = person_style(44, hair_style='gent', hair=C('#9a9a9a'), top=C('#fbfbfb'), top_kind='jacket',
                    bottom=C('#e4e7ea'), shoe=C('#f2f2f2'), skin=C('#f1c8a8'), glasses=True, detail=2,
                    head_rx=94, head_ry=100, eye_scale=0.85, shoulder_w=76, torso=200)
SANI1 = person_style(51, hair_style='cap', cap=C('#2e9e86'), top=C('#3fb59a'), top_kind='tshirt',
                     bottom=C('#3fb59a'), shoe=C('#f2f2f2'), detail=2, head_rx=90, head_ry=96)
SANI2 = person_style(53, hair_style='cap', cap=C('#2e9e86'), top=C('#3fb59a'), top_kind='tshirt',
                     bottom=C('#3fb59a'), shoe=C('#f2f2f2'), skin=C('#c98d64'), detail=2, head_rx=90, head_ry=96)
KNIFE = person_style(12, hair_style='short', hair=C('#6b3d1f'), top=C('#556070'), top_kind='shirt',
                     bottom=C('#2d3548'), skin=C('#f6cfae'), detail=2, head_rx=90, head_ry=98, eye_scale=0.9)
POTW = person_style(8, hair_style='long', hair=C('#d9a441'), top=C('#e36fa5'), top_kind='tshirt',
                    bottom=C('#26446e'), skin=C('#f3c6a5'), detail=2, head_rx=88, head_ry=96, eye_scale=0.9)
BERL = person_style(17, hair_style='cap', cap=C('#2b2b2b'), hair=C('#1b1b1b'), top=C('#2fae7a'), top_kind='tshirt',
                    bottom=C('#3a3a3a'), skin=C('#e9b48c'), detail=2, head_rx=96, head_ry=104, eye_scale=0.95)


def crutch(c, x, top_y=-452, lean=0.0):
    """Aluminium forearm crutch standing on the floor at x (lean = horizontal offset at the top)."""
    c.save()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for wd, col in ((22, OUT), (13, C('#c7ced6'))):
        c.move_to(x, 0)
        c.line_to(x + lean, top_y)
        src(c, col)
        c.set_line_width(wd)
        c.stroke()
    # rubber foot, grip, cuff
    rrect(c, x - 15, -26, 30, 28, 8)
    fs(c, C('#2b2b2b'), 4)
    gx, gy = x + lean * 0.62, top_y * 0.62
    rrect(c, gx - 6, gy - 12, 60, 24, 10)
    fs(c, C('#2b2b2b'), 4)
    c.new_path()
    c.arc(x + lean + 18, top_y + 6, 30, math.pi * 0.95, math.pi * 2.05)
    src(c, OUT)
    c.set_line_width(16)
    c.stroke_preserve()
    src(c, C('#7d8a96'))
    c.set_line_width(9)
    c.stroke()
    c.restore()


def kevin_kw(t, **kw):
    kw.setdefault('blink', blink(t, 0.3))
    if 'mouth' not in kw:
        kw['mouth'] = mouth('kevin', t)
    kw['brow_extra'] = kw.get('brow_extra', 0) + 8 * kw['mouth']
    kw.setdefault('sweat', 0.7)
    return kw


def kevin(c, t, x, y=0, s=1.0, face=1, crutches=True, beard_g=0.0, **kw):
    """Kevin on crutches, zigzag leg."""
    kw = kevin_kw(t, **kw)
    if beard_g > 0:
        kw['head_extra'] = T.beard(beard_g)
    if kw.get('walk') is None:
        kw.setdefault('feet', ((-40, 0), (90, 0)))
    shadow(c, x, y + 4, 140 * s)
    if crutches:                                   # both crutches behind the body: the zigzag leg stays visible
        crutch(c, x - face * 115, lean=face * 30)
        crutch(c, x + face * 40, lean=-face * 4)
    figure(c, KEV, x, y, s, face=face, **kw)


def receptionist(c, t, x=440, look_up=0.0, call=False, **kw):
    typing = 0 if call else 1
    k = math.sin(t * 38) * 10 * typing
    k2 = math.sin(t * 41 + 1) * 10 * typing
    args = dict(face=-1, expr='bored', mouth=mouth('recep', t), blink=blink(t, 1.1),
                look=(0.9 * (1 - look_up), 0.7 * (1 - look_up)), head_tilt=-6 + 6 * look_up,
                arm_f=(38 + k * 0.6, 72), arm_b=(34 + k2 * 0.6, 76))
    args.update(kw)
    shadow(c, x, 4, 120)
    figure(c, RECEP, x, 0, 1.0, **args)


# ------------------------------------------------------------------ props
def card_reader(c, lit=0.0):
    rrect(c, 230, -424, 70, 70, 10)
    fs(c, C('#3a3e45'), 4)
    rrect(c, 240, -414, 50, 26, 4)
    fs(c, mix(C('#93b2a2'), C('#5be36b'), lit), 3)
    ell(c, 290, -368, 6, 6)
    src(c, C('#5be36b') if lit > 0.5 else C('#d8322b'))
    c.fill()


def health_card(c):
    rrect(c, -64, -44, 128, 84, 10)
    fs(c, C('#2f7fb8'), 5)
    rrect(c, -50, -30, 30, 24, 4)
    fs(c, C('#e0b23a'), 3)
    text(c, 'eGK', 24, 10, 26, C('#ffffff'))


def clipboard_stack(n=14, w=150, h=200):
    def f(c):
        for k in range(n, 0, -1):
            rrect(c, -w / 2 + k * 2.2, -h - k * 3.2, w, h, 4)
            fs(c, C('#ffffff') if k % 2 else C('#f2efe6'), 3)
        rrect(c, -w / 2 - 12, -h - 14, w + 24, h + 26, 10)
        src(c, C('#a0743f'))
        c.fill()
        rrect(c, -w / 2, -h, w, h, 4)
        fs(c, C('#ffffff'), 3)
        rrect(c, -36, -h - 22, 72, 30, 6)
        fs(c, C('#b9c3cc'), 4)
        text(c, 'FRAGEBOGEN', 0, -h + 44, 20, C('#d8322b'))
        src(c, (0.55, 0.55, 0.6, 1))
        c.set_line_width(4)
        for k in range(6):
            c.move_to(-w / 2 + 18, -h + 74 + k * 20)
            c.line_to(w / 2 - 18 - (k % 3) * 18, -h + 74 + k * 20)
        c.stroke()
    return f


def leporello(c, hx, hy, k, n=22):
    """Endless questionnaire: zig-zag folded sheets falling from the hand (hx, hy) and running along the floor."""
    drop = hy * -1.0
    L = (drop + 900) * k
    sw, sh = 92, 120
    pts = []
    for i in range(n):
        d = i * 66
        if d > L:
            break
        if d < drop:
            x, y = hx, hy + d
            rot = 0.25 * (1 if i % 2 else -1) + 0.0
        else:
            x, y = hx - (d - drop) * 0.9, 20 + 18 * (i % 2)
            rot = 1.35 * (1 if i % 2 else -1)
        pts.append((x, y, rot, i))
    for x, y, rot, i in reversed(pts):
        c.save()
        c.translate(x, y)
        c.rotate(rot * 0.35)
        rrect(c, -sw / 2, -sh / 2, sw, sh, 3)
        fs(c, C('#ffffff') if i % 2 else C('#f1eee6'), 3)
        src(c, (0.6, 0.6, 0.65, 1))
        c.set_line_width(3)
        for j in range(4):
            c.move_to(-sw / 2 + 12, -sh / 2 + 22 + j * 22)
            c.line_to(sw / 2 - 12 - (j % 2) * 16, -sh / 2 + 22 + j * 22)
        c.stroke()
        c.restore()


def knife_in_back(c, x, face=1):
    """Kitchen knife sticking out of a seated man's back (seat at T.SEAT_Y)."""
    bx, by = x - face * 74, -470
    c.save()
    c.translate(bx, by)
    c.scale(face, 1)
    c.rotate(0.75)
    rrect(c, -150, -16, 120, 32, 12)
    fs(c, C('#3b2a1e'), 5)
    for k in range(3):
        ell(c, -122 + k * 34, 0, 5, 5)
        src(c, C('#c9c9c9'))
        c.fill()
    rrect(c, -34, -22, 16, 44, 4)
    fs(c, C('#9aa3ad'), 4)
    c.restore()


def pot_head(lid=0.0):
    def f(c, cx, cy, rx, ry, lw):
        top = cy - ry * 1.05
        c.save()
        c.translate(cx, cy)
        c.rotate(-0.08)
        c.translate(-cx, -cy)
        rrect(c, cx - rx * 1.08, top, rx * 2.16, ry * 0.95, 18)
        g = cairo.LinearGradient(cx - rx, 0, cx + rx, 0)
        g.add_color_stop_rgb(0, 0.55, 0.58, 0.62)
        g.add_color_stop_rgb(0.45, 0.88, 0.9, 0.93)
        g.add_color_stop_rgb(1, 0.5, 0.53, 0.57)
        c.set_source(g)
        c.fill_preserve()
        src(c, OUT)
        c.set_line_width(lw)
        c.stroke()
        rrect(c, cx - rx * 1.16, top + ry * 0.82, rx * 2.32, 24, 10)
        fs(c, C('#b9c3cc'), lw * 0.8)
        for sx in (-1, 1):
            rrect(c, cx + sx * rx * 1.08 - (40 if sx < 0 else 0), top + ry * 0.3, 40, 22, 8)
            fs(c, C('#2b2b2b'), lw * 0.8)
        c.restore()
    return f


def newspaper(flip=0.0):
    def f(c):
        c.save()
        c.translate(0, -30)
        c.scale(0.72 * (1 - 0.6 * abs(math.sin(flip * math.pi))), 0.72)
        rrect(c, -150, -190, 300, 220, 4)
        fs(c, C('#f4f1e8'), 4)
        text(c, 'TAGESZEITUNG', 0, -146, 30, C('#1d1d1d'))
        src(c, (0.45, 0.45, 0.48, 1))
        c.set_line_width(5)
        for k in range(5):
            c.move_to(-130, -108 + k * 24)
            c.line_to(-14, -108 + k * 24)
            c.move_to(14, -108 + k * 24)
            c.line_to(130, -108 + k * 24)
        c.stroke()
        c.restore()
    return f


def number_ticket(n):
    def f(c):
        rrect(c, -50, -120, 100, 74, 8)
        fs(c, C('#fff6c9'), 4)
        text(c, f'Nr. {n}', 0, -72, 30, C('#d8322b'))
    return f


def anvil(c, x, y=0.0):
    c.save()
    c.translate(x, y)
    c.scale(1.35, 1.35)
    poly(c, [(-80, 0), (80, 0), (60, -30), (40, -30), (40, -80), (110, -100), (130, -130), (-130, -130),
             (-110, -100), (-40, -80), (-40, -30), (-60, -30)])
    fs(c, C('#3b3f46'), 6)
    poly(c, [(-120, -126), (120, -126), (104, -110), (-104, -110)])
    src(c, (1, 1, 1, 0.25))
    c.fill()
    text(c, '100 kg', 0, -46, 26, C('#ffffff'))
    c.restore()


def stretcher(c, x, privat_on=True, t=0.0):
    """Hospital stretcher (wheels), private patient lying on it holding up his plastered finger."""
    for wx in (x - 150, x + 150):
        ell(c, wx, -26, 26, 26)
        fs(c, C('#2b2b2b'), 4)
        c.move_to(wx, -26)
        c.line_to(wx, -200)
        src(c, OUT)
        c.set_line_width(10)
        c.stroke()
    if privat_on:
        c.save()
        c.translate(x - 40, -230)
        c.rotate(-math.pi / 2)
        figure(c, PRIVAT, 0, 0, 0.9, face=1, expr='smug', look=(0.4, -0.3), blink=0.0, bob=False,
               arm_f=(150 + 8 * math.sin(t * 9), 10), hand_f='point', arm_b=(10, 10))
        c.restore()
    rrect(c, x - 230, -230, 460, 34, 10)
    fs(c, C('#f2f2f2'), 5)
    rrect(c, x - 250, -238, 60, 18, 8)
    fs(c, C('#c7ced6'), 4)


def plaster_finger(c):
    rrect(c, -12, -10, 24, 14, 4)
    fs(c, C('#f2c9a0'), 3)


def rezept_card(ctx, t):
    k = clamp((t - PRINT) / 0.25)
    if k <= 0 or t >= NEXT:
        return
    s = back_out(k, 2.2)
    ctx.save()
    ctx.translate(W / 2, 700)
    ctx.rotate(-0.06)
    ctx.scale(s, s)
    rrect(ctx, -300, -170, 600, 340, 14)
    fs(ctx, C('#fbe3ea'), 6)
    rrect(ctx, -300, -170, 600, 70, 14)
    src(ctx, C('#d8322b'))
    ctx.fill()
    text(ctx, 'REZEPT', 0, -118, 46, C('#ffffff'))
    text(ctx, '2× IBUPROFEN', 0, 0, 70, C('#1d1d1d'))
    text(ctx, '+ viel trinken', 0, 80, 44, C('#3d5a9a'))
    ctx.restore()


# ------------------------------------------------------------------ worlds
def reception(c, t, door_k=0.0):
    T.reception(c, t, page=0, door_k=door_k)
    rrect(c, 60, -1080, 450, 100, 16)                      # "NOTAUFNAHME" instead of "ANMELDUNG"
    fs(c, C('#d8322b'), 5)
    text(c, 'NOTAUFNAHME', 285, -1012, 50, C('#ffffff'))
    c.save()                                               # red cross on the door frame
    c.translate(-425, -760)
    rrect(c, -50, -16, 100, 32, 4)
    rrect(c, -16, -50, 32, 100, 4)
    src(c, C('#d8322b'))
    c.fill()
    c.restore()


def counter(c, lit=0.0, stack=False):
    T.counter_front(c)
    T.monitor(c)
    card_reader(c, lit)
    if stack:
        c.save()
        c.translate(420, -352)
        clipboard_stack()(c)
        c.restore()


WX = T.WX
SEAT = T.SEAT_Y
S_KNIFE, S_KEV, S_POT, S_SKEL = WX - 450, WX - 150, WX + 150, WX + 450


def day_night_window(c, x, y, w, h, hour):
    """Window: sky follows the hour of day (sun by day, moon + stars at night)."""
    hh = hour % 24
    day = clamp((hh - 6) / 1.5) * (1 - clamp((hh - 19) / 1.5))
    sky = mix(C('#16204a'), C('#8fd0ff'), day)
    rrect(c, x - 18, y - 18, w + 36, h + 36, 8)
    fs(c, C('#f7f3ea'), 5)
    c.save()
    c.rectangle(x, y, w, h)
    c.clip()
    src(c, sky)
    c.paint()
    if day > 0.5:
        a = (hh - 6) / 13
        ell(c, x + w * (0.1 + 0.8 * a), y + h * (0.55 - 0.4 * math.sin(a * math.pi)), 30, 30)
        fs(c, C('#ffe14d'), 3)
    else:
        ell(c, x + w * 0.7, y + h * 0.25, 26, 26)
        fs(c, C('#f4f1d0'), 3)
        ell(c, x + w * 0.7 + 12, y + h * 0.25 - 8, 22, 22)
        src(c, sky)
        c.fill()
        for k in range(9):
            ell(c, x + (k * 67) % w, y + (k * 41) % (h * 0.6), 3, 3)
            src(c, (1, 1, 1, 0.9))
            c.fill()
    gy = y + h * 0.78                                       # rooftops
    for k in range(4):
        c.rectangle(x + k * w / 4 + 6, gy - 40 - (k % 2) * 30, w / 4 - 12, 200)
        src(c, mix(C('#c9b8a0'), C('#2a2f4a'), 1 - day))
        c.fill()
        c.rectangle(x + k * w / 4 + 22, gy - 20 - (k % 2) * 30, 18, 18)
        src(c, C('#ffe9a8') if day < 0.5 else C('#8aa4bd'))
        c.fill()
    c.restore()
    c.rectangle(x + w / 2 - 6, y, 12, h)
    c.rectangle(x, y + h / 2 - 6, w, 12)
    src(c, C('#f7f3ea'))
    c.fill()
    c.rectangle(x, y, w, h)
    src(c, OUT)
    c.set_line_width(4)
    c.stroke()


def wait_display(c, x, y, hours):
    rrect(c, x - 230, y - 70, 460, 140, 12)
    fs(c, C('#1d1d1d'), 5)
    text(c, 'WARTEZEIT', x, y - 22, 34, C('#ffb14a'))
    text(c, f'ca. {hours} Std.', x, y + 46, 54, C('#ff4b3a'))


def lapse_of(t):
    """0..1 during the first time-lapse, 1..1.35 during the second one."""
    if t < LP0:
        return 0.0
    if t < LP1:
        return clamp((t - LP0) / (LP1 - LP0)) ** 1.2
    if t < LP2:
        return 1.0
    return 1.0 + 0.35 * clamp((t - LP2) / (LP3 - LP2))


def waiting_room(c, t, lp):
    T.room(c, WX - 1400, WX + 1400, C('#f3e6c4'), C('#e0c98f'), C('#dccfb6'))
    day_night_window(c, WX - 470, -1080, 300, 300, 10.25 + lp * 30)
    T.wall_clock(c, WX - 30, -990, 70, 10.25 + lp * 30, sec=t * (60 if lp > 0 else 1))
    wait_display(c, WX + 330, -990, 9 + int(lp * 24))
    for x in (S_KNIFE, S_KEV, S_POT, S_SKEL):
        T.chair(c, x, web=clamp(lp) if x in (S_SKEL, S_KEV) else 0.0)
    T.plant(c, WX + 640, 0, 0.8, wilt=clamp(lp * 1.2))
    if lp > 0:
        T.cobweb(c, WX - 600, -1180, 220 * clamp(lp), 1, 1)
        T.cobweb(c, WX + 620, -1180, 200 * clamp(lp), -1, 1)


def office(c, t):
    T.room(c, -1400, 1400, C('#dbe9f3'), C('#b9d3e6'), C('#e6e2d8'))
    for k, (x, lab) in enumerate(((-420, 'DIPLOM'), (-170, 'DOKTOR'))):
        rrect(c, x - 90, -1060, 180, 130, 6)
        fs(c, C('#c9a640'), 5)
        rrect(c, x - 74, -1046, 148, 102, 4)
        fs(c, C('#fffaf0'), 3)
        text(c, lab, x, -985, 26, C('#3d3d3d'))
    # wall poster: "Ibuprofen hilft!"
    rrect(c, 140, -1100, 300, 170, 10)
    fs(c, C('#ffffff'), 4)
    text(c, 'IBUPROFEN', 290, -1040, 40, C('#d8322b'))
    text(c, 'hilft immer!', 290, -980, 34, C('#3d5a9a'))
    T.wall_clock(c, 610, -1010, 60, 9.0 + t / 3600, sec=t)
    T.plant(c, -650, 0, 0.8)


DESK_X0, DESK_X1 = 300, 700


def desk(c, t, paper=0.0):
    # monitor (seen from the side/back), keyboard, printer
    rrect(c, 560, -560, 26, 200, 6)
    fs(c, C('#2b2f36'), 5)
    rrect(c, 555, -372, 40, 14, 4)
    fs(c, C('#3a3e45'), 4)
    rrect(c, 470, -340, 80, 18, 4)
    fs(c, C('#e6e6e2'), 3)
    rrect(c, 610, -400, 110, 56, 8)                       # printer
    fs(c, C('#d9dde1'), 4)
    if paper > 0:
        rrect(c, 625, -400 - 60 * paper, 80, 60 * paper + 6, 2)
        fs(c, C('#fbe3ea'), 3)
    rrect(c, DESK_X0, -340, DESK_X1 - DESK_X0, 26, 6)
    fs(c, C('#b98a5a'), 5)
    rrect(c, DESK_X0 + 20, -316, DESK_X1 - DESK_X0 - 40, 316, 6)
    fs(c, C('#a0743f'), 5)


# ------------------------------------------------------------------ overlay text
TITLE_YEL = (1.0, 0.9, 0.0)


def hook_text(ctx, t):
    k = clamp((t - 2.0) / 0.25)
    if k > 0:
        ctx.save()
        ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        lab = 'POV: Notaufnahme in Deutschland'
        ctx.set_font_size(38)
        bw = ctx.text_extents(lab).x_advance + 44
        rrect(ctx, W / 2 - bw / 2, 236, bw, 60, 24)
        src(ctx, (0, 0, 0, 0.6 * k))
        ctx.fill()
        text(ctx, lab, W / 2, 279, 38, (*TITLE_YEL, k), outline=(0, 0, 0, k), ow=8)
        ctx.restore()
    a = clamp(t / 0.1) * (1 - k)
    if a <= 0:
        return
    pop = 1 + 0.2 * math.exp(-t * 8) * math.sin(t * 30)
    ctx.save()
    ctx.translate(W / 2, 330)
    ctx.scale(pop, pop)
    rrect(ctx, -400, -88, 800, 176, 30)
    src(ctx, (0, 0, 0, 0.62 * a))
    ctx.fill()
    text(ctx, 'POV:', 0, -28, 60, (*TITLE_YEL, a), outline=(0, 0, 0, a), ow=10)
    text(ctx, 'Notaufnahme in Deutschland', 0, 48, 54, (*TITLE_YEL, a), outline=(0, 0, 0, a), ow=10)
    ctx.restore()


def ff_hud(ctx, t):
    on = (LP0 <= t < LP1) or (LP2 <= t < LP3)
    if not on:
        return
    a = 0.9 if int(t * 4) % 2 == 0 else 0.6
    rrect(ctx, 128, 330, 330, 76, 38)
    src(ctx, (0, 0, 0, 0.5))
    ctx.fill()
    poly(ctx, [(160, 348), (198, 368), (160, 388)])
    poly(ctx, [(198, 348), (236, 368), (198, 388)])
    src(ctx, (1, 1, 1, a))
    ctx.fill()
    text(ctx, 'x1000', 345, 388, 52, (1, 1, 1, a), outline=(0, 0, 0, a * 0.7), ow=8)


def pill(ctx, x, y, label, col, a=1.0, size=48, fg='#1d1d1d'):
    ctx.save()
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    tw = ctx.text_extents(label).x_advance
    x = clamp(x, SAFE_X0 + tw / 2 + 40, SAFE_X1 - tw / 2 - 40)
    rrect(ctx, x - tw / 2 - 30, y - size * 0.95, tw + 60, size * 1.5, size * 0.75)
    fs(ctx, C(col, a), 6, out=(0.11, 0.07, 0.06, a))
    text(ctx, label, x, y, size, C(fg, a))
    ctx.restore()


def cta(ctx, t):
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
    rrect(ctx, -410, -200, 820, 330, 30)
    src(ctx, (0.08, 0.07, 0.1, 0.92))
    ctx.fill_preserve()
    src(ctx, C('#ffe600'))
    ctx.set_line_width(6)
    ctx.stroke()
    text(ctx, 'Wie lange habt IHR in der', 0, -120, 46, C('#ffffff'), outline=(0, 0, 0, 1), ow=8)
    text(ctx, 'Notaufnahme gewartet?', 0, -55, 56, C('#ffe600'), outline=(0, 0, 0, 1), ow=9)
    text(ctx, "Schreib's in die", 0, 25, 44, C('#ffffff'), outline=(0, 0, 0, 1), ow=7)
    text(ctx, 'Kommentare!  ↓', 0, 80, 44, C('#ffffff'), outline=(0, 0, 0, 1), ow=7)
    ctx.restore()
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
    ctx.set_line_width(10)
    ctx.stroke()
    poly(ctx, [(ax + 150, 1145), (ax + 190, 1170), (ax + 150, 1195)])
    ctx.fill()
    ctx.restore()


# ------------------------------------------------------------------ shots
REC_CAM = (60, -420, 0.84)
TWO_CAM = (190, -430, 0.86)


def shot_enter(F, t):
    """Reception wide: Kevin hobbles in on crutches, leg like a lightning bolt. 'Notfall! Mein Bein!'"""
    door_k = 1 - ss(0.8, 1.2, t)
    cam = Cam(*REC_CAM)
    F.draw(cam, lambda c: reception(c, t, door_k=door_k))
    F.blur(1.2)
    x = kf(t, [(0.0, -380.0), (1.3, -120.0)], ease=ss)
    walking = t < 1.3
    w = t * 7.0
    hop = abs(math.sin(w)) * 26 if walking else 0.0
    shout = ss(K1 + 0.1, K1 + 0.25, t)
    point = ss(K1 + 1.3, K1 + 1.45, t)
    F.hero(cam, lambda c: (receptionist(c, t), counter(c),
                           kevin(c, t, x, y=-hop, expr='panic' if shout > 0.5 else 'nervous', look=(0.7, -0.1),
                                 lean=8 * math.sin(w) if walking else 4,
                                 arm_f=(lerp(15, 60, point), lerp(10, 50, point)), hand_f='point' if point > 0.5 else None,
                                 arm_b=(15, 10), squash=1 + 0.04 * math.sin(t * 20) * shout)), ga=0.0)


def shot_counter(F, t):
    """Two-shot at the counter: 'Versichertenkarte.' – card – 'Erst mal Fragebogen ausfüllen.' – leporello."""
    cam = Cam(*TWO_CAM)
    hit = ss(SLAP, SLAP + 0.06, t)
    cam = cam.shaken(5 * hit * math.exp(-max(0, t - SLAP) * 7) * (t < UNFOLD), t)
    F.draw(cam, lambda c: reception(c, t))
    F.blur(0.8)
    give = ss(CARD - 0.25, CARD, t) * (1 - ss(BEEP + 0.25, BEEP + 0.5, t))
    lit = ss(BEEP, BEEP + 0.05, t)
    stack_drop = clamp((t - (SLAP - 0.2)) / 0.2)
    on_counter = SLAP - 0.2 <= t < UNFOLD
    take = t >= UNFOLD
    unfold = clamp((t - UNFOLD - 0.1) / 0.8)
    kx = -70

    def draw(c):
        receptionist(c, t, arm_f=(lerp(38, 80, ss(SLAP - 0.3, SLAP - 0.1, t) * (1 - ss(SLAP + 0.2, SLAP + 0.4, t))), 30)
                     if SLAP - 0.4 < t < SLAP + 0.4 else (38 + math.sin(t * 38) * 6, 72))
        T.counter_front(c)
        T.monitor(c)
        card_reader(c, lit)
        if on_counter:
            c.save()
            c.translate(lerp(380, 210, eo(stack_drop)), -352 - 200 * (1 - stack_drop) ** 2)
            clipboard_stack()(c)
            c.restore()
        if give > 0.02:
            arm = dict(arm_f=(lerp(20, 88, give), lerp(20, 8, give)), hold_f=upright(health_card))
        elif take:
            arm = dict(arm_f=(lerp(70, 150, unfold), lerp(40, 10, unfold)), hold_f=upright(clipboard_stack(n=4)))
        else:
            arm = dict(arm_f=(15, 10))
        kevin(c, t, kx, expr='shock' if take else ('panic' if t < R1 + 0.3 else 'nervous'),
              look=(0.8, -0.1 - 0.4 * unfold), arm_b=(15, 10), **arm)
        if take:
            hx = kx + 150 + 50 * unfold
            leporello(c, hx, lerp(-460, -620, unfold), unfold)
    F.hero(cam, draw, ga=0.0)
    if t >= UNFOLD + 0.3:
        sx, sy = cam.to_screen(-260, -760)
        pill(F.ctx, sx, sy, 'SEITE 1 VON 14', '#ffffff', a=ss(UNFOLD + 0.3, UNFOLD + 0.45, t), size=42)


def shot_form(F, t):
    """Close-up of the last page: 'Ist es ein Notfall?  ☐ Ja  ☐ Nein' – Kevin ticks 'Ja'."""
    cam = Cam(*TWO_CAM)
    F.draw(cam, lambda c: reception(c, t))
    F.blur(7)
    ctx = F.ctx
    lt = t - QCU
    s = lerp(0.85, 1.0, eo(clamp(lt / 0.2)))
    ctx.save()
    ctx.translate(W / 2, 880)
    ctx.rotate(-0.03)
    ctx.scale(s, s)
    rrect(ctx, -380, -460, 760, 900, 10)
    fs(ctx, C('#ffffff'), 6)
    text(ctx, 'PATIENTENFRAGEBOGEN', 0, -395, 40, C('#2c4a40'))
    text(ctx, 'Seite 14 von 14', 0, -345, 34, C('#d8322b'))
    src(ctx, (0.72, 0.72, 0.76, 1))
    ctx.set_line_width(6)
    for k in range(8):
        ctx.move_to(-320, -290 + k * 36)
        ctx.line_to(320 - (k % 3) * 70, -290 + k * 36)
    ctx.stroke()
    text(ctx, 'Frage 287:', 0, 40, 40, C('#3d5a9a'))
    text(ctx, 'Ist es ein Notfall?', 0, 120, 64, C('#1d1d1d'))
    for bx, lab in ((-200, 'Ja'), (110, 'Nein')):
        rrect(ctx, bx - 40, 210, 70, 70, 6)
        fs(ctx, C('#ffffff'), 6)
        text(ctx, lab, bx + 90, 266, 56, C('#1d1d1d'))
    tk = clamp((t - TICK) / 0.25)
    if tk > 0:
        ctx.move_to(-225, 245)
        ctx.line_to(-225 + 30 * min(1, tk * 2), 245 + 30 * min(1, tk * 2))
        if tk > 0.5:
            ctx.line_to(-195 + 70 * (tk - 0.5) * 2, 275 - 110 * (tk - 0.5) * 2)
        src(ctx, C('#1f4fb5'))
        ctx.set_line_width(14)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    # pen
    px = lerp(120, -150, ss(QCU + 0.2, TICK, t)) + (70 * tk if tk < 1 else 70)
    py = lerp(420, 250, ss(QCU + 0.2, TICK, t)) - 60 * tk
    ctx.save()
    ctx.translate(px, py)
    ctx.rotate(0.6)
    rrect(ctx, -12, 0, 24, 220, 10)
    fs(ctx, C('#1f4fb5'), 5)
    poly(ctx, [(-12, 0), (12, 0), (0, -34)])
    fs(ctx, C('#f2d7a8'), 4)
    ctx.restore()
    ctx.restore()


def sitters(c, t, lp, gape=0.0, kevin_look=0.0):
    """The waiting room regulars + Kevin."""
    fast = lp > 0 and (LP0 <= t < LP1 or LP2 <= t < LP3)
    jit = (lambda a: a * math.sin(t * 40)) if fast else (lambda a: 0.0)
    # knife man reading (faces right, knife in his back)
    flip = ((t * 2.0) % 1.0) if fast else 0.0
    lower = gape
    T.seated(c, KNIFE, S_KNIFE, SEAT, face=1, expr='shock' if gape > 0.5 else 'calm', look=(-0.9 * gape, 0.2),
             blink=blink(t, 1.7), arm_f=(lerp(55, 30, lower), lerp(85, 90, lower)), hold_f=upright(newspaper(flip)),
             arm_b=(lerp(50, 25, lower), lerp(85, 80, lower)), head_tilt=jit(4), mouth=0.5 * gape)
    knife_in_back(c, S_KNIFE, face=1)
    # Kevin with growing beard
    g = clamp(lp / 1.35) * 0.42
    if kevin_look > 0:
        kw = dict(expr='shock', look=(-0.95, -0.05), mouth=0.85, sweat=0.4)
    else:
        kw = dict(expr='bored', look=(0.2 * math.sin(t * 9) if fast else 0.0, 0.3), mouth=0.0,
                  head_tilt=-6 * clamp(lp) + jit(5))
    crutch(c, S_KEV + 150, lean=-30)
    T.seated(c, KEV, S_KEV, SEAT, face=1, legs_fwd=150, blink=blink(t, 0.7), arm_f=(25, 40), arm_b=(20, 35),
             head_extra=T.beard(g) if g > 0.02 else None, lean=-4 - 4 * clamp(lp), **kw)
    # woman with the pot on her head (falls asleep during the lapse)
    asleep = clamp(lp * 3) * (1 - gape)
    T.seated(c, POTW, S_POT, SEAT, face=1, expr='calm' if asleep > 0.5 else ('shock' if gape > 0.5 else 'nervous'),
             blink=1.0 if asleep > 0.5 else blink(t, 2.3), look=(-0.9 * gape, 0.1), arm_f=(30, 50), arm_b=(25, 45),
             head_tilt=10 * asleep + jit(3), head_extra=pot_head(), mouth=0.5 * gape)
    if asleep > 0.5:
        for k in range(3):
            ph = (t * 0.8 + k / 3) % 1
            text(c, 'z' if k < 2 else 'Z', S_POT + 110 + 60 * ph, -760 - 160 * ph, 40 + 20 * k, C('#3d5a9a', 1 - ph))
    # skeleton, ticket Nr. 3
    T.seated(c, SKELETON, S_SKEL, SEAT, face=1, expr='neutral', blink=0.0, arm_f=(10, 70), arm_b=(15, 60),
             head_extra=T.skull(jaw=0.25 * gape, turn=-gape))
    c.save()
    c.translate(S_SKEL + 30, -170)
    number_ticket(3)(c)
    c.restore()
    T.cobweb(c, S_SKEL - 110, -720, 120, 1, 1)


WAIT_CAM = (WX, -430, 0.74)


def shot_wait(F, t):
    lp = lapse_of(t)
    cam = Cam(*WAIT_CAM)
    F.draw(cam, lambda c: waiting_room(c, t, lp))
    F.blur(0.6)
    F.hero(cam, lambda c: sitters(c, t, lp), ga=0.0)


def shot_gape(F, t):
    lp = 1.0
    cam = Cam(*WAIT_CAM)
    F.draw(cam, lambda c: waiting_room(c, t, lp))
    F.blur(0.6)
    gape = back_out(clamp((t - GAPE) / 0.2))
    F.hero(cam, lambda c: sitters(c, t, lp, gape=gape, kevin_look=1.0), ga=0.0)
    sx, sy = cam.to_screen(S_KEV, -830)
    pill(F.ctx, sx, sy, '?!', '#ffe14d', a=clamp((t - GAPE) / 0.15), size=64)


def shot_lapse2(F, t):
    shot_wait(F, t)


def shot_priv(F, t):
    """Reception: the private patient strolls in (golden glow), shows his paper cut."""
    lt = t - PRIV
    door_k = ss(0.0, 0.25, lt) * (1 - ss(0.9, 1.3, lt))
    cam = Cam(*REC_CAM)
    F.draw(cam, lambda c: reception(c, t, door_k=door_k))
    F.blur(1.2)
    x = kf(lt, [(0.0, -420.0), (0.8, -110.0)], ease=ss)
    walking = lt < 0.8
    w = x / 30.0
    sw = math.sin(w) * 26 if walking else 0.0
    show = ss(P1 + 0.1, P1 + 0.3, t)
    look_up = ss(P1 + 2.2, P1 + 2.5, t)
    F.hero(cam, lambda c: (receptionist(c, t, look_up=look_up, expr='amazed' if look_up > 0.5 else 'bored'),
                           counter(c)), ga=0.0)
    F.hero(cam, lambda c: (shadow(c, x, 4, 130),
                           figure(c, PRIVAT, x, 0, 1.02, walk=w if walking else None, stride=56, lift=26, expr='smug',
                                  look=(0.6, -0.3), head_tilt=-7, mouth=mouth('privat', t), blink=blink(t, 0.4),
                                  arm_b=(-sw, 20), arm_f=(lerp(sw, 150, show), lerp(20, 10, show)),
                                  hand_f='point' if show > 0.5 else None,
                                  hold_f=upright(plaster_finger) if show > 0.5 else None)),
           glow=(1.0, 0.82, 0.3), ga=0.75)
    sx, sy = cam.to_screen(x, -760)
    pa = ss(PRIV + 0.1, PRIV + 0.3, t)
    pill(F.ctx, sx, sy, 'PRIVATPATIENT', '#e8c04a', a=pa, size=46, fg='#3a2700')


def shot_sweet(F, t):
    """'Der Herr Doktor kommt SOFORT!' – pink glow, sparkles, hearts."""
    lt = t - SWEET
    pop = back_out(clamp(lt / 0.22), 2.5)
    cam = Cam(440, -580, lerp(1.3, 1.4, pop))
    F.draw(cam, lambda c: reception(c, t))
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
                           T.counter_front(c)), glow=(1.0, 0.6, 0.85), ga=0.8)
    for k in range(16):
        ph = (lt * 1.6 + k * 0.37) % 1
        x = SAFE_X0 + (k * 263) % (SAFE_X1 - SAFE_X0)
        y = H * 0.78 - ph * H * 0.6
        if k % 3 == 0:
            T.heart(ctx, x, y, 26 + 8 * math.sin(k), C('#ff4f8b', 0.9 * (1 - ph)))
        else:
            T.sparkle(ctx, x, y, 30 * (1 - ph) + 8, 0.95 * (1 - ph))


def shot_rush(F, t):
    """Two paramedics race in with a stretcher (siren), scoop the private patient, race out."""
    lt = t - RUSH
    cam = Cam(*REC_CAM)
    F.draw(cam, lambda c: reception(c, t))
    F.blur(1.2)
    sx_in = kf(lt, [(0.0, 900.0), (0.45, -60.0), (0.85, -60.0), (1.3, 1100.0)], ease=eo)
    on = lt >= 0.6
    run = lt < 0.45 or lt >= 0.85
    w = lt * 26

    def draw(c):
        receptionist(c, t, call=True, expr='grin', look=(-0.6, 0.0), arm_f=(150, 20), hand_f='open', arm_b=(20, 30))
        counter(c)
        if not on:
            figure(c, PRIVAT, -110, 0, 1.02, face=1, expr='smug', look=(0.6, -0.3), blink=0.0, arm_f=(150, 10),
                   hand_f='point', arm_b=(10, 20))
        stretcher(c, sx_in, privat_on=on, t=t)
        for dx, st in ((-300, SANI1), (300, SANI2)):
            figure(c, st, sx_in + dx, 0, 1.0, face=-1 if lt < 0.85 else 1, walk=w if run else None, stride=70,
                   lift=40, expr='shout', look=(0.8, 0), arm_f=(80, 20), arm_b=(70, 30), lean=10 if run else 0,
                   blink=0.0)
    F.hero(cam, draw, ga=0.0)
    if run:
        ctx = F.ctx
        ctx.save()
        for k in range(8):
            y = SAFE_Y0 + 380 + k * 90 + 20 * math.sin(t * 40 + k)
            x0 = SAFE_X0 + (k * 97 + t * 3000) % 500
            ctx.move_to(x0, y)
            ctx.line_to(x0 + 240, y)
        src(ctx, (1, 1, 1, 0.7))
        ctx.set_line_width(7)
        ctx.stroke()
        ctx.restore()
    # blue light flash
    if int(t * 6) % 2 == 0:
        F.ctx.save()
        F.ctx.rectangle(0, 0, W, H)
        src(F.ctx, (0.2, 0.4, 1.0, 0.12))
        F.ctx.fill()
        F.ctx.restore()


OFF_CAM = (110, -430, 0.80)
KEV_OFF = -300
DOC_X = 260


def shot_doc(F, t):
    """Doctor never looks up: 'Ibuprofen. Viel trinken.' – 'Mein Bein ist UMGEKNICKT!' – '…Dann ZWEI Ibuprofen.'"""
    shout = ss(K2 + 0.95, K2 + 1.05, t)
    cam = Cam(*OFF_CAM)
    cam = cam.shaken(8 * shout * math.exp(-max(0, t - K2 - 1.05) * 5) * (t < LOOK), t)
    F.draw(cam, lambda c: office(c, t))
    F.blur(0.8)
    look = ss(LOOK, LOOK + 0.12, t) * (1 - ss(LOOK + 0.42, LOOK + 0.52, t))
    typ = 1 - look
    k = math.sin(t * 38) * 8 * typ
    paper = clamp((t - PRINT + 0.4) / 0.4)
    point = ss(K2, K2 + 0.2, t)

    def draw(c):
        T.seated(c, ARZT, DOC_X, -150, face=1, legs_fwd=140, expr='bored', mouth=mouth('arzt', t),
                 blink=blink(t, 1.9), look=(lerp(0.9, -0.9, look), lerp(0.3, 0.9, look)),
                 head_tilt=lerp(-4, 8, look), arm_f=(70 + k * 0.5, 60), arm_b=(64 + k * 0.5, 64))
        # office chair base
        rrect(c, DOC_X - 70, -150, 140, 28, 10)
        fs(c, C('#2b2b2b'), 4)
        c.move_to(DOC_X, -122)
        c.line_to(DOC_X, -30)
        src(c, OUT)
        c.set_line_width(14)
        c.stroke()
        for dx in (-60, 0, 60):
            ell(c, DOC_X + dx, -18, 16, 16)
            fs(c, C('#2b2b2b'), 3)
        desk(c, t, paper)
        kevin(c, t, KEV_OFF, face=1, beard_g=0.42, expr='shout' if shout > 0.5 else ('panic' if t >= K2 else 'shock'),
              look=(0.8, lerp(-0.1, 0.5, point * (1 - shout))), arm_f=(lerp(15, 40, point), lerp(10, 90, point)),
              hand_f='point' if point > 0.5 else None, arm_b=(lerp(15, 60, shout), lerp(10, 60, shout)),
              squash=1 + 0.05 * math.sin(t * 22) * shout)
    F.hero(cam, draw, ga=0.0)
    if look > 0.3:
        sx, sy = cam.to_screen(KEV_OFF + 60, -140)
        ctx = F.ctx
        ctx.save()
        ctx.arc(sx, sy, 120, 0, TAU)
        src(ctx, C('#ffe14d', 0.9 * look))
        ctx.set_line_width(10)
        ctx.stroke()
        ctx.restore()


def shot_next(F, t):
    """Reception again: next patient drags himself in, anvil on his foot. 'Notfall!' – 'Versichertenkarte.'"""
    lt = t - NEXT
    door_k = ss(0.0, 0.25, lt) * (1 - ss(1.1, 1.5, lt))
    cam = Cam(*REC_CAM)
    F.draw(cam, lambda c: reception(c, t, door_k=door_k))
    F.blur(1.2)
    x = kf(lt, [(0.0, -430.0), (1.0, -150.0)], ease=ss)
    walking = lt < 1.0
    w = lt * 8
    point = ss(N1 + 0.1, N1 + 0.25, t)

    def draw(c):
        receptionist(c, t)
        counter(c)
        fx = x + 60
        shadow(c, x, 4, 140)
        figure(c, BERL, x, -abs(math.sin(w)) * 14 if walking else 0, 1.0, face=1,
               feet=((-40 + 30 * math.sin(w) if walking else -40, 0), (60, 0)),
               expr='panic' if mouth('next', t) > 0.1 else 'nervous', mouth=mouth('next', t), blink=blink(t, 1.4),
               look=(0.7, 0.3 * point), arm_f=(lerp(20, 50, point), lerp(30, 70, point)),
               hand_f='point' if point > 0.5 else None, arm_b=(25, 40), sweat=0.8, lean=-6)
        anvil(c, fx + 6, 0)
    F.hero(cam, draw, ga=0.0)


SHOTS = [
    (0.0, shot_enter),
    (TWO, shot_counter),
    (QCU, shot_form),
    (WAIT, shot_wait),
    (PRIV, shot_priv),
    (SWEET, shot_sweet),
    (RUSH, shot_rush),
    (GAPE, shot_gape),
    (LP2, shot_lapse2),
    (DOC, shot_doc),
    (NEXT, shot_next),
]

# ------------------------------------------------------------------ subtitles
SUB_LINES = [
    (K1, 'kevin', 1.8, [('Notfall!', 0.19), ('Mein', 1.08), ('Bein!', 1.45)], {'Notfall!', 'Bein!'}),
    (R1, 'recep', 1.45, [('Versichertenkarte.', 0.06)], {'Versichertenkarte.'}),
    (R2, 'recep', 2.05, [('Erst', 0.06), ('mal', 0.30), ('Fragebogen', 0.55), ('ausfüllen.', 1.35)], {'Fragebogen'}),
    (P1, 'privat', 3.3, [('Papierschnitt.', 0.30), ('Ich', 1.87), ('bin', 2.10), ('PRIVAT', 2.35),
                         ('versichert.', 2.80)], {'Papierschnitt.', 'PRIVAT'}),
    (R3, 'recep', 1.85, [('Der', 0.12), ('Herr', 0.32), ('Doktor', 0.50), ('kommt', 1.05), ('SOFORT!', 1.38)],
     {'SOFORT!'}),
    (A1, 'arzt', 2.35, [('Ibuprofen.', 0.13), ('Viel', 1.66), ('trinken.', 1.90)], {'Ibuprofen.'}),
    (K2, 'kevin', 1.85, [('Mein', 0.08), ('Bein', 0.40), ('ist', 0.72), ('UMGEKNICKT!', 1.00)], {'UMGEKNICKT!'}),
    (A2, 'arzt', 1.9, [('…Dann', 0.29), ('ZWEI', 0.80), ('Ibuprofen.', 1.12)], {'ZWEI'}),
    (N1, 'next', 1.05, [('Notfall!', 0.16)], {'Notfall!'}),
    (R1B, 'recep', 1.45, [('Versichertenkarte.', 0.06)], {'Versichertenkarte.'}),
]
T.SUB_LINES[:] = SUB_LINES
T.SUB_COL.update({'kevin': C('#ffb14a'), 'recep': C('#ff8fb0'), 'privat': C('#e8c04a'), 'arzt': C('#8fd6ff'),
                  'next': C('#7fe08a')})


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
    ff_hud(ctx, t)
    rezept_card(ctx, t)
    if t < CTA:
        T.subtitles(ctx, t)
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
        if key not in cache:
            cache[key] = np_view(draw_base(tb, key).surf).copy()
        F = Frame()
        np_view(F.surf)[...] = cache[key]
        F.surf.mark_dirty()
        post(F, i / FPS)
        out.append(np_view(F.surf)[..., [2, 1, 0]].tobytes())
    return out


# ------------------------------------------------------------------ audio
def plumps(seed=0):
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    thud = np.sin(2 * np.pi * np.cumsum(95 + 40 * np.exp(-t * 30)) / SR) * np.exp(-t * 14)
    cloth = ZT.onepole(ZT.onepole(ZT.noise(n, 40 + seed), 600), 600) * 2.5 * np.exp(-t * 18)
    return (thud + cloth) * np.minimum(1, t / 0.004) * 0.6


def clack(seed=0):
    n = int(0.08 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 900 * t) * 0.5 + ZT.noise(n, seed) * 0.6) * np.exp(-t * 70) * 0.6


def beep():
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    return np.sign(np.sin(2 * np.pi * 1760 * t)) * 0.18 * np.minimum(1, (0.18 - t) / 0.02)


def paper_rustle(dur, seed=3):
    n = int(dur * SR)
    nz = ZT.noise(n, seed)
    hp = nz - ZT.onepole(nz, 1500)
    am = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 9 * np.arange(n) / SR))
    return hp * am * 0.5 * np.minimum(1, (dur - np.arange(n) / SR) / 0.1)


def scribble(dur=0.3):
    n = int(dur * SR)
    nz = ZT.noise(n, 9)
    return (nz - ZT.onepole(nz, 3000)) * 0.4 * np.sin(np.pi * np.arange(n) / n)


def siren(dur):
    """German 'Tatü-Tata' two-tone horn."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = np.where((t * 1.6) % 1 < 0.5, 440.0, 587.0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.35 + np.sin(2 * ph) * 0.2
    env = np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.2)
    return ZT.onepole(x, 2500) * env


def scrape(dur):
    n = int(dur * SR)
    nz = ZT.noise(n, 13)
    x = ZT.onepole(nz, 700) * 3
    am = 0.5 + 0.5 * np.sin(2 * np.pi * 4 * np.arange(n) / SR)
    return x * am * np.minimum(1, (dur - np.arange(n) / SR) / 0.1)


def printer(dur=0.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return (np.sign(np.sin(2 * np.pi * 120 * t)) * 0.12 + ZT.noise(n, 31) * 0.08) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * t))


def build_audio(path):
    n = int((END + 0.2) * SR)
    mx = np.zeros((n, 2))

    def put(x, at, g=1.0, pan=0.0):
        if x.ndim == 1:
            x = np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1)
        k = int(at * SR)
        if k >= n:
            return
        m = min(len(x), n - k)
        mx[k:k + m] += x[:m] * g

    for who, fn, start in VOICES:
        v = ZT.decode(os.path.join(ASSETS, 'voice', fn))
        r = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2)) + 1e-6
        put(v * (0.2 / r), start, 1.0)

    def music(t0, t1, g, seed=0, bpm=96):
        x = T.muzak(t1 - t0 + 0.05, seed=seed, bpm=bpm)
        x *= np.minimum(1, ((t1 - t0) - np.arange(len(x)) / SR) / 0.08).clip(0, 1)
        put(x, t0, g)
    music(0.0, LP0, 0.2)
    for a_, b_ in ((LP0, LP1), (LP2, LP3)):
        put(T.muzak((b_ - a_) * 3 + 0.1, bpm=96)[::3][:int((b_ - a_) * SR)], a_, 0.22)
        put(T.tick_fast(b_ - a_), a_, 0.25)
    put(T.tape_stop(), LP1 - 0.25, 0.5)
    music(PRIV, SWEET, 0.16, seed=3)
    put(T.choir(1.9), SWEET - 0.05, 0.4)
    for k in range(7):
        put(ZT.ding(2093 + 220 * (k % 4)) * 0.4, SWEET + k * 0.27, 0.25, (-0.6 + 0.18 * k))
    put(siren(1.5), RUSH, 0.32)
    put(ZT.whoosh(0.4), RUSH, 0.6)
    put(ZT.whoosh(0.4), RUSH + 0.85, 0.6)
    put(T.boing(), GAPE, 0.5)
    put(ZT.whoosh(0.4), LP2 - 0.1, 0.5)
    put(T.tape_stop(), LP3 - 0.25, 0.4)
    music(DOC, NEXT, 0.13, seed=5)
    music(NEXT, END + 0.2, 0.17, seed=2)
    # sfx
    door = ZT.decode(os.path.join(TERMIN_SFX, 'door_a.mp3'))
    put(door, 0.0, 0.7)
    put(door, PRIV, 0.7)
    put(door, NEXT, 0.7)
    for k in range(5):
        put(clack(k), 0.05 + k * 0.28, 0.5, -0.2)
    put(T.typing(R2 - TWO), TWO, 0.35, 0.3)
    put(T.typing(1.4, seed=9), NEXT, 0.35, 0.3)
    put(T.typing(1.6, seed=6), R1B - 0.2, 0.35, 0.3)
    put(plumps(1), CARD, 0.5)
    put(beep(), BEEP, 0.5)
    put(plumps(5) * 1.4, SLAP, 0.9)
    put(ZT.whoosh(0.3), SLAP - 0.2, 0.4)
    put(paper_rustle(0.9), UNFOLD + 0.1, 0.55)
    put(ZT.whoosh(0.3), QCU - 0.1, 0.4)
    put(scribble(0.3), TICK, 0.7)
    put(T.typing(A1 + 2.5 - DOC, seed=11), DOC, 0.3, 0.3)
    put(T.boing(), K2 + 1.0, 0.35)
    put(ZT.scratch(), LOOK - 0.05, 0.35)
    put(printer(0.7), PRINT - 0.4, 0.5)
    put(ZT.ding(1568), PRINT, 0.3)
    put(scrape(1.0), NEXT + 0.05, 0.35)
    put(ZT.ding(1568), CTA, 0.35)
    put(ZT.ding(2093), CTA + 0.12, 0.3)
    mx = np.tanh(mx * 1.1) * 0.9
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pcm = (np.clip(mx, -1, 1) * 32767).astype(np.int16)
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
