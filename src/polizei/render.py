"""POV: POLIZEIKONTROLLE IN DEUTSCHLAND 2026 – TikTok cartoon sketch (~37 s, 9:16).

Based on a real case (Villingen-Schwenningen, Dec 2026: two men aged 18 and 19 with an illegal blue light
stopped cars, had papers shown and livestreamed it on TikTok – arrested). Gags are exaggerated.

Kevin is pulled over at night by an old Golf with a crooked blue light. Two teens: one films ("Yo Leute, wir
sind live!"), one plays the officer ("Führerschein und Fahrzeugpapiere, bitte."). "Seid ihr überhaupt schon
achtzehn?" – "Seit Dienstag." License gets bitten like a gold coin, "Chat sagt: Zehntausend Euro Strafe!",
breathalyser = a vape. A real patrol car rolls up: "Guten Abend. Hab euch live gesehen. Starker Content."
Handcuffs, fact card, "Leute… Stream endet gleich." Kevin drives off – blue light again: "Oh nein. Polizei." (loop)

Built on the Notaufnahme / Facharzt-Termin template (imported as libraries).

python3 render.py                        # -> ../../polizeikontrolle.mp4
SAFE=1 python3 render.py preview 1 4.5   # stills -> build/polizei/stills/ (red = TikTok UI zones)
"""
import importlib.util
import json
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
from cartoon import (upright, C, OUT, KEVIN, person_style, figure, mix, src, fs, ell, rrect, poly,  # noqa: E402
                     text, shadow)
from render import (Frame, clamp, lerp, ss, eo, back_out, kf, blink, np_view, boil,  # noqa: E402
                    GRAIN, W, H, FPS)
import timeline as ZT  # noqa: E402
import cartoon as CT  # noqa: E402


def _lib(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, '..', rel, 'render.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


T = _lib('termin_lib', 'termin')
N = _lib('notauf_lib', 'notaufnahme')

Cam = T.Cam
SAFE_X0, SAFE_X1, SAFE_Y0, SAFE_Y1 = T.SAFE_X0, T.SAFE_X1, T.SAFE_Y0, T.SAFE_Y1

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ASSETS = os.path.join(ROOT, 'assets', 'polizei')
BUILD = os.path.join(ROOT, 'build', 'polizei')
OUT_MP4 = os.path.join(ROOT, 'polizeikontrolle.mp4')
SR = ZT.SR
TIM = json.load(open(os.path.join(ASSETS, 'voice', 'timings.json'), encoding='utf-8'))

# ------------------------------------------------------------------ timeline (global seconds)
K1 = 0.10            # Kevin: "Oh nein. Polizei."  (close-up hook)  (file 0.08–2.12)
WALK = 2.25          # cut to wide: the two walk up to the window
T1A = 2.40           # Typ 1: "Yo Leute, wir sind live! Der hält echt an!"   (0.08–3.40)
WIN = 5.55           # window two-shot
T2A = 5.85           # Typ 2: "Allgemeine Verkehrskontrolle. Führerschein und Fahrzeugpapiere, bitte." (0.08–3.76)
K2 = 9.65            # Kevin: "Seid ihr überhaupt schon achtzehn?"  (2.96–4.51)
T2B = 11.30          # Typ 2: "Seit Dienstag."                    (4.72–5.60)
BITE = 12.35         # flashlight check + bite the licence
T1B = 13.45          # Typ 1: "Chat sagt: Zehntausend Euro Strafe!" (4.00–7.12)
K3 = 16.65           # Kevin: "Wofür?!"                           (5.12–5.88)
VAPE = 17.40
T2C = 17.50          # Typ 2: "Alkoholtest. Hier reinpusten."     (6.688–8.80)
BOING = 19.75
REAL = 20.45         # real patrol car rolls up
CP1 = 21.45          # Polizist: "Guten Abend. Hab euch live gesehen. Starker Content." (0.08–4.48)
UPS = CP1 + 2.75     # punch-in on the frozen teens: "Ups."
CUFF = 26.05         # handcuffs + fact card
FOLGEN = 26.45       # Typ 1 (cuffed, into his phone): "Leute, vergesst nicht zu folgen!"
DRIVE = 28.75        # Kevin drives off
K4 = 28.85           # Kevin: "[sigh] Endlich."                   (6.48–8.16)
AGAIN = 30.55        # blue light behind him again
K5 = 31.00           # Kevin: "Oh nein. Polizei."  -> loop        (0.08–2.12)
CTA = 31.20
END = 33.40

# (who, file, seg_start, seg_end, global_start)
VOICES = [('kevin', 'kevin.mp3', 0.0, 2.25, K1), ('typ1', 'typ1.mp3', 0.0, 3.55, T1A),
          ('typ2', 'typ2.mp3', 0.0, 3.85, T2A), ('kevin', 'kevin.mp3', 2.9, 4.6, K2),
          ('typ2', 'typ2.mp3', 4.66, 5.7, T2B), ('typ1', 'typ1.mp3', 3.95, 7.3, T1B),
          ('kevin', 'kevin.mp3', 5.08, 6.0, K3), ('typ2', 'typ2.mp3', 6.62, 8.9, T2C),
          ('cop', 'cop.mp3', 0.0, 4.55, CP1), ('typ1', 'folgen.mp3', 0.15, 2.2, FOLGEN),
          ('kevin', 'kevin.mp3', 6.42, 8.24, K4), ('kevin', 'kevin.mp3', 0.0, 2.25, K5)]


def _seg(fn, a, b, sr):
    p = os.path.join(ASSETS, 'voice', fn)
    if not os.path.exists(p):
        return None
    x = ZT.decode(p, sr=sr)
    x = x[int(a * sr):int(b * sr)].copy()
    f = min(len(x), int(0.02 * sr))
    if f:
        x[:f] *= np.linspace(0, 1, f)
        x[-f:] *= np.linspace(1, 0, f)
    return x


def load_env():
    env = []
    for who, fn, a, b, start in VOICES:
        x = _seg(fn, a, b, 24000)
        if x is None:
            continue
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
TYP1 = person_style(61, hair_style='cap', cap=C('#d8322b'), hair=C('#2a1a12'), top=C('#2b2f38'), top_kind='hoodie',
                    bottom=C('#3a3f4a'), bottom_kind='jeans', shoe=C('#fbfbfb'), shoe_accent=C('#111111'),
                    skin=C('#f1c39f'), detail=2, head_rx=94, head_ry=102, eye_scale=0.95, stubble=False,
                    thigh=126, shin=122, torso=196)
TYP2 = person_style(62, hair_style='short', hair=C('#d9a441'), top=C('#d7f23a'), top_kind='jacket',
                    bottom=C('#26446e'), bottom_kind='jeans', shoe=C('#2b2b2b'), skin=C('#f6cfae'), detail=2,
                    head_rx=92, head_ry=100, eye_scale=0.95, thigh=130, shin=126, torso=200, badge='POLIZEI?')
COP = person_style(63, hair_style='short', hair=C('#6b6b6b'), top=C('#23407a'), top_kind='jacket',
                   bottom=C('#1c2a4a'), bottom_kind='jeans', shoe=C('#151515'), skin=C('#efc2a0'), detail=2,
                   head_rx=96, head_ry=104, eye_scale=0.85, mustache=True, shoulder_w=84,
                   torso=214, chest_label='POLIZEI', label_kind='police')
TYP2['badge'] = None
TYP2.update(chest_label='POLIZEI', label_kind='paper')

_orig_torso = CT.draw_torso


def _torso(ctx, st, hip_y, sh_y, lw):
    """Torso + chest lettering: real uniform (silver POLIZEI + reflective stripes) or a taped paper sign."""
    _orig_torso(ctx, st, hip_y, sh_y, lw)
    lab = st.get('chest_label')
    if not lab:
        return
    sw = st['shoulder_w']
    if st.get('label_kind') == 'police':
        for y in (sh_y + 104, hip_y - 34):           # reflective stripes
            ctx.rectangle(-sw * 0.96, y, sw * 1.92, 20)
            src(ctx, C('#e9e23a'))
            ctx.fill()
            ctx.rectangle(-sw * 0.96, y + 7, sw * 1.92, 6)
            src(ctx, C('#dfe6ee'))
            ctx.fill()
        text(ctx, lab, -sw * 0.22, sh_y + 84, 27, C('#ffffff'), outline=C('#0e1a33'), ow=4)
        ell(ctx, -sw * 0.5, sh_y + 40, 13, 15)        # star badge
        fs(ctx, C('#f2c230'), 3)
    else:
        ctx.save()
        ctx.translate(-sw * 0.2, sh_y + 78)
        ctx.rotate(-0.09)
        rrect(ctx, -sw * 0.78, -34, sw * 1.56, 62, 3)
        fs(ctx, C('#fbfbf4'), 3)
        for tx in (-sw * 0.78, sw * 0.78):            # tape
            ctx.save()
            ctx.translate(tx, -34)
            ctx.rotate(0.6)
            ctx.rectangle(-14, -6, 28, 12)
            src(ctx, (0.95, 0.9, 0.7, 0.85))
            ctx.fill()
            ctx.restore()
        text(ctx, lab, 0, 10, 25, C('#141414'), font='DejaVu Sans')
        ctx.restore()


CT.draw_torso = _torso


def police_cap(ctx, cx, cy, rx, ry, lw):
    """Peaked police cap with band and gold star."""
    ctx.new_path()
    ctx.move_to(cx - rx * 0.98, cy - ry * 0.62)
    ctx.curve_to(cx - rx * 1.25, cy - ry * 1.25, cx + rx * 1.3, cy - ry * 1.32, cx + rx * 1.12, cy - ry * 0.66)
    ctx.close_path()
    fs(ctx, C('#23407a'), lw)
    rrect(ctx, cx - rx * 0.98, cy - ry * 0.78, rx * 2.0, ry * 0.24, 6)
    fs(ctx, C('#121c33'), lw * 0.8)
    ctx.new_path()                                   # visor
    ctx.move_to(cx + rx * 0.2, cy - ry * 0.56)
    ctx.curve_to(cx + rx * 0.9, cy - ry * 0.6, cx + rx * 1.35, cy - ry * 0.45, cx + rx * 1.3, cy - ry * 0.36)
    ctx.curve_to(cx + rx * 0.9, cy - ry * 0.42, cx + rx * 0.5, cy - ry * 0.46, cx + rx * 0.2, cy - ry * 0.5)
    ctx.close_path()
    fs(ctx, C('#0d0d0d'), lw * 0.8)
    ell(ctx, cx + rx * 0.35, cy - ry * 0.92, rx * 0.16, ry * 0.15)
    fs(ctx, C('#f2c230'), lw * 0.6)


# ------------------------------------------------------------------ props
@upright
def phone(c):
    rrect(c, -34, -70, 68, 120, 12)
    fs(c, C('#1b1b1f'), 5)
    rrect(c, -27, -62, 54, 98, 6)
    src(c, C('#7fd0ff'))
    c.fill()
    ell(c, 0, -92, 30, 30)                       # ring light
    src(c, (1, 1, 0.85, 0.9))
    c.set_line_width(9)
    c.stroke()


@upright
def phone_live(c):
    phone(c)
    rrect(c, -24, -58, 30, 14, 4)
    src(c, C('#fe2c55'))
    c.fill()


def licence(c):
    rrect(c, -55, -36, 110, 72, 10)
    fs(c, C('#f7b8d2'), 5)
    c.rectangle(-52, -33, 104, 18)
    src(c, C('#d9488f'))
    c.fill()
    rrect(c, -46, -10, 32, 40, 4)
    src(c, C('#c9d2e4'))
    c.fill()


@upright
def licence_up(c):
    licence(c)


def licence_bitten(c):
    licence(c)
    c.save()                                     # bite mark
    for k in range(3):
        ell(c, 40 - k * 18, -36, 11, 12)
        src(c, C('#20242b'))
        c.fill()
    c.restore()


@upright
def vape(c):
    rrect(c, -16, -64, 32, 100, 12)
    fs(c, C('#6a42c9'), 5)
    rrect(c, -9, -90, 18, 30, 6)
    fs(c, C('#2b2b2b'), 4)
    ell(c, 0, -10, 8, 8)
    src(c, C('#7fffd4'))
    c.fill()


def handcuffs(c, x, y, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for dx in (-34, 34):
        ell(c, dx, 0, 30, 30)
        src(c, OUT)
        c.set_line_width(15)
        c.stroke_preserve()
        src(c, C('#c9ced6'))
        c.set_line_width(8)
        c.stroke()
    c.restore()


def blue_light(c, x, y, t, s=1.0, tilt=0.0, on=True):
    """Magnetic dome light, glowing when on."""
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    c.scale(s, s)
    lit = on and int(t * 8) % 2 == 0
    if lit:
        g = cairo.RadialGradient(0, -40, 10, 0, -40, 380)
        g.add_color_stop_rgba(0, 0.3, 0.6, 1, 0.55)
        g.add_color_stop_rgba(1, 0.3, 0.6, 1, 0)
        c.set_source(g)
        c.arc(0, -40, 380, 0, math.tau)
        c.fill()
    rrect(c, -46, -14, 92, 18, 6)
    fs(c, C('#1b1b1b'), 4)
    c.new_path()
    c.arc(0, -14, 40, math.pi, 0)
    c.close_path()
    fs(c, C('#6fb8ff' if lit else '#2f6fd0'), 5)
    c.restore()


def light_bar(c, x, y, t, w=220):
    on = int(t * 8) % 2
    for k, (col, lit) in enumerate((('#2f6fd0', on), ('#2f6fd0', 1 - on))):
        if lit:
            g = cairo.RadialGradient(x - w / 4 + k * w / 2, y, 10, x - w / 4 + k * w / 2, y, 420)
            g.add_color_stop_rgba(0, 0.3, 0.6, 1, 0.5)
            g.add_color_stop_rgba(1, 0.3, 0.6, 1, 0)
            c.set_source(g)
            c.arc(x - w / 4 + k * w / 2, y, 420, 0, math.tau)
            c.fill()
    rrect(c, x - w / 2, y - 22, w, 40, 14)
    fs(c, C('#e9edf3'), 5)
    for k in range(2):
        lit = (on if k == 0 else 1 - on)
        rrect(c, x - w / 2 + 12 + k * (w / 2), y - 14, w / 2 - 24, 26, 8)
        fs(c, C('#8fcaff' if lit else '#2f6fd0'), 3)


# ------------------------------------------------------------------ cars (side view, face=1 -> front to the right)
CAR_KEVIN = dict(body='#d8443a', roof='#c23a31', trim='#2b2b2b')
CAR_GOLF = dict(body='#7f9a5a', roof='#6f8a4c', trim='#3b3b3b', rust=True)
CAR_POL = dict(body='#eef1f5', roof='#e3e7ee', trim='#2b2b2b', police=True)


def car(c, x, t, style, face=1, driver=None, wheel=0.0, beam=False, door_cut=False):
    """Compact hatchback, ~860 wide. driver(c) is drawn inside the cabin (before the door)."""
    c.save()
    c.translate(x, 0)
    c.scale(face, 1)
    if beam:                                     # headlight cone
        g = cairo.LinearGradient(400, -170, 1300, -170)
        g.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.45)
        g.add_color_stop_rgba(1, 1, 0.95, 0.7, 0)
        poly(c, [(410, -200), (1400, -420), (1400, 80), (410, -120)])
        c.set_source(g)
        c.fill()
    # cabin
    poly(c, [(-330, -330), (-250, -600), (170, -600), (300, -330)])
    fs(c, C(style['roof']), 6)
    poly(c, [(-300, -340), (-232, -566), (-40, -566), (-40, -340)])
    src(c, C('#20293a'))
    c.fill()
    poly(c, [(-20, -340), (-20, -566), (150, -566), (262, -340)])
    src(c, C('#20293a'))
    c.fill()
    if driver:
        c.save()
        c.rectangle(-600, -900, 1200, 560)        # only the cabin part shows (no legs under the car)
        c.clip()
        driver(c)
        c.restore()
    # body
    rrect(c, -430, -360, 860, 250, 60)
    fs(c, C(style['body']), 6)
    if style.get('police'):
        c.rectangle(-424, -270, 848, 60)
        src(c, C('#1f5fc2'))
        c.fill()
        c.rectangle(-424, -205, 848, 16)
        src(c, C('#9fd3ff'))
        c.fill()
        text(c, 'POLIZEI', -10, -225, 56, C('#ffffff'))
    if style.get('rust'):
        for (rx, ry, rr) in ((-300, -170, 26), (250, -150, 20), (-120, -300, 14)):
            ell(c, rx, ry, rr, rr * 0.7)
            src(c, C('#8b5a2b'))
            c.fill()
        rrect(c, -120, -250, 160, 60, 10)    # mismatched door
        src(c, C('#9db06f'))
        c.fill()
    c.move_to(-40, -350)
    c.line_to(-40, -130)
    src(c, OUT)
    c.set_line_width(5)
    c.stroke()
    rrect(c, 20, -300, 60, 16, 6)                # door handle
    src(c, C(style['trim']))
    c.fill()
    # lights
    rrect(c, 380, -320, 52, 40, 10)
    fs(c, C('#fff6c8'), 4)
    rrect(c, -432, -320, 36, 44, 8)
    fs(c, C('#e23a2a'), 4)
    rrect(c, -440, -150, 880, 40, 16)            # bumper strip
    fs(c, C(style['trim']), 5)
    # wheels
    for wx in (-260, 260):
        ell(c, wx, -100, 96, 96)
        fs(c, C('#1e1e1e'), 6)
        ell(c, wx, -100, 46, 46)
        fs(c, C('#c7ced6'), 4)
        for k in range(5):
            a = wheel + k * math.tau / 5
            c.move_to(wx, -100)
            c.line_to(wx + 40 * math.cos(a), -100 + 40 * math.sin(a))
        src(c, C('#7d8590'))
        c.set_line_width(5)
        c.stroke()
    c.restore()


def plate(c, x, y, label):
    rrect(c, x - 90, y - 24, 180, 48, 6)
    fs(c, C('#ffffff'), 4)
    c.rectangle(x - 88, y - 22, 22, 44)
    src(c, C('#1f4fbf'))
    c.fill()
    text(c, label, x + 10, y + 14, 30, C('#1d1d1d'))


# ------------------------------------------------------------------ world
def night_street(c, t):
    c.rectangle(-3000, -3200, 6000, 3200)
    g = cairo.LinearGradient(0, -2600, 0, -600)
    g.add_color_stop_rgb(0, 0.05, 0.07, 0.18)
    g.add_color_stop_rgb(1, 0.18, 0.16, 0.34)
    c.set_source(g)
    c.fill()
    ell(c, 900, -2150, 110, 110)                 # moon
    fs(c, C('#fff7d6'), 5)
    import random
    rnd = random.Random(5)
    for _ in range(60):
        sx, sy = rnd.uniform(-2600, 2600), rnd.uniform(-2600, -1500)
        ell(c, sx, sy, 4, 4)
        src(c, (1, 1, 1, 0.5 + 0.5 * abs(math.sin(t * 1.5 + sx))))
        c.fill()
    # houses
    x = -2800
    k = 0
    while x < 2800:
        w = 520 + (k * 137) % 260
        h = 900 + (k * 211) % 500
        rrect(c, x, -h - 120, w, h, 4)
        fs(c, C('#2a2f4a' if k % 2 else '#323858'), 5)
        poly(c, [(x - 20, -h - 120), (x + w / 2, -h - 380), (x + w + 20, -h - 120)])
        fs(c, C('#4a2f3a'), 5)
        for wy in range(-h - 40, -260, 190):
            for wx in range(int(x + 60), int(x + w - 120), 170):
                litw = (wx * 7 + wy * 3 + k) % 5 < 2
                rrect(c, wx, wy, 90, 110, 4)
                fs(c, C('#ffd77a' if litw else '#1b2033'), 4)
        x += w + 40
        k += 1
    # pavement + street lamp
    c.rectangle(-3000, -150, 6000, 150)
    src(c, C('#5a5d68'))
    c.fill()
    c.rectangle(-3000, -26, 6000, 26)
    src(c, C('#8a8d96'))
    c.fill()
    for lx in (-1500, 1300):
        c.rectangle(lx - 12, -1200, 24, 1060)
        src(c, C('#3a3f4a'))
        c.fill()
        rrect(c, lx - 70, -1240, 140, 40, 12)
        fs(c, C('#4a505c'), 4)
        g = cairo.RadialGradient(lx, -1180, 10, lx, -1180, 700)
        g.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.45)
        g.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
        c.set_source(g)
        c.arc(lx, -1180, 700, 0, math.tau)
        c.fill()
    c.rectangle(-3000, 0, 6000, 1600)            # road
    src(c, C('#33363f'))
    c.fill()
    for xx in range(-3000, 3000, 360):
        c.rectangle(xx, 330, 200, 22)
        src(c, C('#e8e8e8'))
        c.fill()


def police_wash(F, t, k=1.0):
    """Blue/red flicker over the whole frame."""
    if k <= 0:
        return
    ctx = F.ctx
    ctx.save()
    ctx.identity_matrix()
    on = int(t * 8) % 2
    x = W * (0.15 if on else 0.85)
    g = cairo.RadialGradient(x, H * 0.45, 50, x, H * 0.45, H * 0.8)
    col = (0.25, 0.5, 1.0) if on else (1.0, 0.2, 0.25)
    g.add_color_stop_rgba(0, *col, (0.16 if on else 0.08) * k)
    g.add_color_stop_rgba(1, *col, 0)
    ctx.set_source(g)
    ctx.paint()
    ctx.restore()


# ------------------------------------------------------------------ figures
def fig(c, st, who, t, x, y=0, s=1.0, **kw):
    if st is COP:
        kw.setdefault('head_extra', police_cap)
    kw.setdefault('blink', blink(t, hash(who) % 7 * 0.31))
    if 'mouth' not in kw:
        kw['mouth'] = mouth(who, t)
    kw['brow_extra'] = kw.get('brow_extra', 0) + 6 * kw['mouth']
    shadow(c, x, y + 4, 130 * s)
    figure(c, st, x, y, s, **kw)


def kevin_driver(t, expr='nervous', look=(0.8, 0.0), arm=(70, 60), hold=None, **kw):
    """Kevin seated behind the wheel (only head + torso show above the door)."""
    def draw(c):
        m = kw.pop('mouth', mouth('kevin', t))
        figure(c, KEVIN, -120, 60, 0.8, face=1, expr=expr, look=look, blink=blink(t, 0.3), mouth=m,
               brow_extra=8 * m, arm_f=arm, arm_b=(60, 70), hold_f=hold, bob=False, **kw)
        c.move_to(40, -430)                      # steering wheel
        c.line_to(110, -330)
        src(c, OUT)
        c.set_line_width(16)
        c.stroke()
    return draw


# ------------------------------------------------------------------ overlays
TITLE_YEL = (1.0, 0.9, 0.0)


def hook_text(ctx, t):
    """0–WALK: huge POV title + curiosity line. Afterwards: big two-line POV pill at the top."""
    k = clamp((t - WALK) / 0.2)
    ctx.save()
    if k > 0:
        rrect(ctx, W / 2 - 420, 232, 840, 132, 30)
        src(ctx, (0, 0, 0, 0.62 * k))
        ctx.fill()
        text(ctx, 'POV: Polizeikontrolle', W / 2, 290, 50, (*TITLE_YEL, k), outline=(0, 0, 0, k), ow=9)
        text(ctx, 'in Deutschland 2026', W / 2, 346, 44, (*TITLE_YEL, k), outline=(0, 0, 0, k), ow=8)
        lab2 = 'Echter Fall · überspitzt nachgestellt'
        rrect(ctx, W / 2 - 290, 374, 580, 46, 20)
        src(ctx, (0.85, 0.1, 0.15, 0.85 * k))
        ctx.fill()
        text(ctx, lab2, W / 2, 407, 28, (1, 1, 1, k))
    ctx.restore()
    a = clamp(t / 0.08) * (1 - k)
    if a <= 0:
        return
    pop = 1 + 0.22 * math.exp(-t * 7) * math.sin(t * 28)
    ctx.save()
    ctx.translate(W / 2, 340)
    ctx.scale(pop, pop)
    rrect(ctx, -432, -100, 864, 200, 34)
    src(ctx, (0, 0, 0, 0.68 * a))
    ctx.fill()
    text(ctx, 'POV: Polizeikontrolle', 0, -18, 66, (*TITLE_YEL, a), outline=(0, 0, 0, a), ow=12)
    text(ctx, 'in Deutschland 2026', 0, 64, 62, (*TITLE_YEL, a), outline=(0, 0, 0, a), ow=12)
    ctx.restore()
    b = clamp((t - 0.45) / 0.12) * (1 - k)            # curiosity line
    if b <= 0:
        return
    s2 = back_out(clamp((t - 0.45) / 0.25), 2.5)
    ctx.save()
    ctx.translate(W / 2, 560)
    ctx.scale(s2, s2)
    ctx.rotate(-0.03)
    rrect(ctx, -420, -70, 840, 150, 26)
    src(ctx, (1, 1, 1, 0.95 * b))
    ctx.fill()
    text(ctx, 'Die \u201ePolizei\u201c war 18 \u2026', 0, -8, 54, (0.1, 0.1, 0.12, b))
    text(ctx, 'und hat LIVE gestreamt', 0, 58, 54, (0.95, 0.1, 0.25, b))
    ctx.restore()


def laugh_face(ctx, x, y, r):
    ell(ctx, x, y, r, r)
    fs(ctx, C('#ffd23a'), 4)
    for sx in (-1, 1):
        ctx.move_to(x + sx * r * 0.55, y - r * 0.25)
        ctx.line_to(x + sx * r * 0.2, y - r * 0.1)
        ctx.line_to(x + sx * r * 0.55, y + r * 0.02)
    src(ctx, OUT)
    ctx.set_line_width(4)
    ctx.stroke()
    ctx.new_path()
    ctx.arc(x, y + r * 0.15, r * 0.5, 0, math.pi)
    ctx.close_path()
    fs(ctx, C('#7a1f2b'), 3)
    for sx in (-1, 1):                            # tears
        ell(ctx, x + sx * r * 0.85, y, r * 0.18, r * 0.3)
        src(ctx, C('#6fc3ff'))
        ctx.fill()


def live_hud(ctx, t, t0, t1, flood=0.0, x=W - 290, y=490):
    """Phone-stream overlay: LIVE pill, eye, floating hearts/laugh faces."""
    if not (t0 <= t < t1):
        return
    a = ss(t0, t0 + 0.15, t) * (1 - ss(t1 - 0.15, t1, t))
    ctx.save()
    rrect(ctx, x - 150, y - 40, 300, 80, 24)
    src(ctx, (0, 0, 0, 0.55 * a))
    ctx.fill()
    rrect(ctx, x - 135, y - 26, 110, 52, 12)
    src(ctx, C('#fe2c55', a))
    ctx.fill()
    text(ctx, 'LIVE', x - 80, y + 14, 34, (1, 1, 1, a))
    text(ctx, f'{int(1200 + 900 * (t - t0) + 4000 * flood):,}'.replace(',', '.'), x + 60, y + 14, 32, (1, 1, 1, a))
    n = int(4 + 22 * flood)
    for k in range(n):
        u = ((t - t0) * (0.6 + 0.08 * (k % 5)) + k * 0.137) % 1
        px = x + 60 + 70 * math.sin(k * 1.9 + u * 5)
        py = y + 700 - 600 * u
        if k % 3 == 0:
            laugh_face(ctx, px, py, 30)
        else:
            T.heart(ctx, px, py, 24, C('#fe2c55' if k % 2 else '#ff7aa8', 1 - u))
    ctx.restore()


CHAT = [(WALK + 1.2, 'lena_04', 'Bro hat echt angehalten xD'),
        (T2A + 1.4, 'maxi.k', 'Kevin zittert lol'),
        (T2B + 0.5, 'jonas_', 'SEIT DIENSTAG ???'),
        (BITE + 0.8, 'sarah.m', 'Er beißt in den Führerschein?!'),
        (T2C + 0.9, 'tim_ok', 'Vape als Alkoholtest bruh'),
        (BOING + 0.1, 'blaulicht_fan', 'ECHTE Polizei incoming...')]


def chat(ctx, t):
    """TikTok-live style comments, bottom left, newest at the bottom."""
    if not (WALK + 1.0 <= t < REAL + 1.6):
        return
    vis = [c for c in CHAT if c[0] <= t][-3:]
    end_a = 1 - ss(REAL + 1.3, REAL + 1.6, t)
    ctx.save()
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for k, (t0, user, msg) in enumerate(reversed(vis)):
        y = 960 - k * 84
        a = (1.0 - 0.28 * k) * clamp((t - t0) / 0.12) * end_a
        ctx.set_font_size(34)
        w = max(ctx.text_extents(msg).x_advance, ctx.text_extents(user).x_advance * 0.8) + 40
        x0 = SAFE_X0 + 6
        rrect(ctx, x0, y - 62, w, 74, 18)
        src(ctx, (0, 0, 0, 0.55 * a))
        ctx.fill()
        text(ctx, user, x0 + 20, y - 34, 24, (0.75, 0.85, 1, a), align=0.0)
        text(ctx, msg, x0 + 20, y + 0, 34, (1, 1, 1, a), align=0.0)
    ctx.restore()


def fact_card(ctx, t):
    if not (FOLGEN + 2.0 <= t < AGAIN + 0.25):
        return
    k = back_out(clamp((t - FOLGEN - 2.0) / 0.25), 1.8)
    ctx.save()
    ctx.translate(W / 2, 640)
    ctx.scale(k, k)
    rrect(ctx, -420, -170, 840, 360, 28)
    src(ctx, (0.08, 0.07, 0.1, 0.92))
    ctx.fill_preserve()
    src(ctx, C('#ffe600'))
    ctx.set_line_width(6)
    ctx.stroke()
    text(ctx, 'ECHTER FALL', 0, -105, 50, C('#ffe600'), outline=(0, 0, 0, 1), ow=8)
    text(ctx, 'Villingen-Schwenningen, Dez. 2026', 0, -40, 36, C('#ffffff'))
    text(ctx, '18 & 19 Jahre · TikTok-Livestream', 0, 12, 36, C('#ffffff'))
    text(ctx, 'Festnahme · Amtsanmaßung (§ 132 StGB):', 0, 70, 32, C('#ffffff'))
    text(ctx, 'bis zu 2 Jahre Haft', 0, 132, 48, C('#ff5a5a'), outline=(0, 0, 0, 1), ow=8)
    ctx.restore()


def cta(ctx, t):
    k = clamp((t - CTA) / 0.2)
    if k <= 0:
        return
    s = back_out(k, 2.0)
    ctx.save()
    ctx.translate(W / 2, 640)
    ctx.scale(s, s)
    rrect(ctx, -400, -120, 800, 230, 30)
    src(ctx, (0.08, 0.07, 0.1, 0.9))
    ctx.fill_preserve()
    src(ctx, C('#ffe600'))
    ctx.set_line_width(6)
    ctx.stroke()
    text(ctx, 'Hättest DU angehalten?', 0, -30, 54, C('#ffe600'), outline=(0, 0, 0, 1), ow=9)
    text(ctx, "Schreib's in die Kommentare! ↓", 0, 50, 40, C('#ffffff'), outline=(0, 0, 0, 1), ow=7)
    ctx.restore()


# ------------------------------------------------------------------ shots
WIDE = (-100, -560, 0.5)
TWO = (250, -450, 0.78)


def wide_scene(c, t, golf_x=-620, kevin_x=420, kevin_wheel=0.0, people=None, police=None, golf_light=True,
               k_expr='nervous', k_look=(-0.8, 0.0)):
    night_street(c, t)
    car(c, golf_x, t, CAR_GOLF, face=1, beam=True)
    blue_light(c, golf_x + 40, -590, t, 1.7, tilt=-0.22, on=golf_light)
    if police is not None:
        px = police
        c.save()
        c.translate(0, 140)
        car(c, px, t, CAR_POL, face=1, beam=True)
        light_bar(c, px - 40, -615, t)
        c.restore()
    car(c, kevin_x, t, CAR_KEVIN, face=1, wheel=kevin_wheel,
        driver=kevin_driver(t, expr=k_expr, look=k_look, arm=(70, 60)))
    if people:
        people(c)


def shot_closeup(F, t):
    """Hook: punch-in on Kevin's panicking face, blue/red light flicker."""
    z = 1.85 + 0.35 * eo(clamp(t / 2.2))
    cam = Cam(300, -390, z).shaken(5 + 6 * math.exp(-t * 3), t)
    F.draw(cam, lambda c: night_street(c, t))
    F.blur(2.0)
    F.hero(cam, lambda c: car(c, 420, t, CAR_KEVIN, face=1,
                              driver=kevin_driver(t, expr='panic', look=(-0.9, -0.1), arm=(70, 60), sweat=1.0)),
           ga=0.0)
    police_wash(F, t, 1.6)


def shot_hook(F, t):
    """Wide night street: Kevin's car stopped, the Golf with a crooked blue light behind. 'Oh nein. Polizei.'"""
    cam = Cam(*WIDE)
    F.draw(cam, lambda c: night_street(c, t))
    walk = clamp((t - WALK) / 2.6)

    def people(c):
        if t >= WALK:
            x1 = lerp(-900, 140, eo(walk))
            x2 = lerp(-1100, -80, eo(walk))
            w = (t - WALK) * 7
            moving = walk < 1
            fig(c, TYP2, 'typ2', t, x1, face=1, walk=w if moving else None, expr='smug', look=(0.8, 0),
                arm_f=(20, 20), arm_b=(20, 20))
            fig(c, TYP1, 'typ1', t, x2, face=1, walk=w + 1 if moving else None, expr='grin', look=(0.8, -0.2),
                arm_f=(120, 70), hold_f=phone_live, arm_b=(20, 20))
    F.hero(cam, lambda c: wide_scene(c, t, people=people, k_expr='panic' if t < 2.4 else 'nervous'), ga=0.0)
    police_wash(F, t, 0.8)
    live_hud(F.ctx, t, T1A + 1.4, WIN, 0.2)
    if WALK + 0.3 <= t:
        sx, sy = cam.to_screen(-580, -700)
        N.badge(F.ctx, clamp(sx, SAFE_X0 + 280, SAFE_X1 - 280), sy - 60, 'Blaulicht online: 12,99 €', '#ffd23a',
                back_out(clamp((t - WALK - 0.3) / 0.2), 3.0), rot=-0.12, size=36, fg='#1d1d1d')


PUNCH = [(T2B, T2B + 1.0, (430, -620, 1.45)),          # "Seit Dienstag."
         (BITE + 0.5, BITE + 1.3, (380, -600, 1.5)),     # bite
         (K3 - 0.05, K3 + 0.8, (-220, -500, 1.55)),      # "Wofür?!"
         (VAPE + 0.6, VAPE + 1.5, (360, -600, 1.35)),    # vape held out
         (BOING - 0.05, REAL, (-220, -500, 1.4))]        # deadpan stare


def shot_window(F, t):
    """Two-shot at the driver window: Typ 2 asks for papers, Typ 1 films, Kevin hands over the licence."""
    cam = Cam(*TWO)
    for p0, p1, pc in PUNCH:                     # hard punch-in cuts on the jokes
        if p0 <= t < p1:
            cam = Cam(pc[0], pc[1], pc[2] * (1 + 0.04 * (t - p0)))
    hit = ss(BITE + 0.55, BITE + 0.6, t)
    cam = cam.shaken(6 * hit * math.exp(-max(0, t - BITE - 0.55) * 7), t)
    F.draw(cam, lambda c: night_street(c, t))
    F.blur(0.8)
    give = ss(T2A + 2.4, T2A + 2.9, t)
    has = t >= T2A + 3.2
    bite = ss(BITE, BITE + 0.5, t) * (1 - ss(BITE + 0.9, BITE + 1.2, t))
    torch = ss(BITE - 0.2, BITE, t) * (1 - ss(BITE + 0.4, BITE + 0.6, t))
    vape_k = ss(VAPE + 0.2, VAPE + 0.6, t)
    stare = t >= BOING

    def draw(c):
        if t < T2A + 3.2:
            k_arm, k_hold = (lerp(70, 105, give), lerp(60, 10, give)), (licence_up if give > 0.3 else None)
        else:
            k_arm, k_hold = (70, 60), None
        k_expr = 'smug' if K2 - 0.1 < t < T2B + 0.3 else ('shock' if K3 - 0.1 < t < K3 + 0.9 else
                                                            ('bored' if stare else 'nervous'))
        car(c, -100, t, CAR_KEVIN, face=1,
            driver=kevin_driver(t, expr=k_expr, look=(0.9, -0.2), arm=k_arm, hold=k_hold))
        # Typ 1 behind, filming
        laugh = T1B < t < T1B + 3.3
        fig(c, TYP1, 'typ1', t, 700, face=-1, expr='laugh' if laugh else 'grin', look=(-0.8, -0.1),
            arm_f=(125, 75), hold_f=phone_live, arm_b=(20, 25), lean=-4)
        # Typ 2 at the window
        if vape_k > 0:
            a2 = dict(arm_f=(lerp(30, 95, vape_k), lerp(40, 10, vape_k)), hold_f=vape)
        elif has and bite > 0:
            a2 = dict(arm_f=(lerp(60, 110, bite), lerp(60, 120, bite)), hold_f=upright(licence_bitten)
                      if t > BITE + 0.6 else licence_up)
        elif has:
            a2 = dict(arm_f=(60, 60), hold_f=licence_up)
        else:
            a2 = dict(arm_f=(20, 20))
        if torch > 0:
            a2['arm_b'] = (lerp(20, 80, torch), 20)
            a2['hold_b'] = phone
        else:
            a2.setdefault('arm_b', (20, 20))
        e2 = 'smug' if T2B - 0.1 < t < T2B + 1.0 else ('chew' if bite > 0.5 else 'neutral')
        fig(c, TYP2, 'typ2', t, 430, face=-1, expr=e2, look=(-0.8, 0.0), lean=-6, **a2)
        if torch > 0:                            # torch beam on the licence
            g = cairo.RadialGradient(370, -560, 5, 370, -560, 160)
            g.add_color_stop_rgba(0, 1, 1, 0.8, 0.5 * torch)
            g.add_color_stop_rgba(1, 1, 1, 0.8, 0)
            c.set_source(g)
            c.arc(370, -560, 160, 0, math.tau)
            c.fill()
    F.hero(cam, draw, ga=0.0)
    police_wash(F, t, 0.5)
    live_hud(F.ctx, t, WIN, REAL, 1.0 if T1B < t < T1B + 3.4 else 0.25)
    if BITE + 0.6 <= t < BITE + 1.4:
        sx, sy = cam.to_screen(370, -760)
        N.badge(F.ctx, clamp(sx, SAFE_X0 + 160, SAFE_X1 - 160), clamp(sy, SAFE_Y0 + 360, SAFE_Y1 - 400), 'ECHT?', '#ffd23a',
                back_out(clamp((t - BITE - 0.6) / 0.2), 3.0), rot=0.1, size=60, fg='#1d1d1d')
    if T1B + 1.0 <= t < K3 + 0.6:
        sx, sy = cam.to_screen(700, -980)
        N.badge(F.ctx, clamp(sx, SAFE_X0 + 220, SAFE_X1 - 220), clamp(sy, SAFE_Y0 + 380, SAFE_Y1 - 400), '10.000 € ?!', '#ff3b2f',
                back_out(clamp((t - T1B - 1.0) / 0.2), 3.0), rot=-0.08, size=60)
    if BOING <= t < REAL:
        sx, sy = cam.to_screen(-20, -640)
        N.badge(F.ctx, clamp(sx, SAFE_X0 + 160, SAFE_X1 - 160), clamp(sy, SAFE_Y0 + 360, SAFE_Y1 - 400), '…', '#ffffff',
                back_out(clamp((t - BOING) / 0.2), 3.0), size=70, fg='#1d1d1d')


def shot_real(F, t):
    """Wide: a real patrol car rolls in silently behind the Golf, the officer walks up showing his phone."""
    cam = Cam(-330, -560, 0.5)
    ups = UPS <= t < UPS + 0.9
    if ups:
        cam = Cam(95, -600, 1.3).shaken(10 * math.exp(-(t - UPS) * 6), t)
    F.draw(cam, lambda c: night_street(c, t))
    roll = eo(clamp((t - REAL) / 1.2))
    px = lerp(-2600, -1000, roll)
    cop_walk = clamp((t - REAL - 1.1) / 1.0)
    frozen = t > CP1 + 0.4

    def people(c):
        cx = lerp(-1000, -330, eo(cop_walk))
        fig(c, TYP1, 'typ1', t, 0, face=-1 if frozen else 1, expr='shock' if frozen else 'grin',
            look=(-0.8, 0), arm_f=(lerp(125, 40, ss(CP1 + 0.4, CP1 + 0.8, t)), 60), hold_f=phone_live,
            arm_b=(20, 25))
        fig(c, TYP2, 'typ2', t, 190, face=-1 if frozen else 1, expr='shock' if frozen else 'smug',
            look=(-0.8, 0), arm_f=(60, 60) if not frozen else (150, 20), arm_b=(150, 20) if frozen else (20, 20),
            hold_f=vape if not frozen else None)
        if t > REAL + 1.0:
            w = (t - REAL - 1.1) * 6
            fig(c, COP, 'cop', t, cx, face=1, walk=w if cop_walk < 1 else None, expr='calm', look=(0.8, 0),
                arm_f=(lerp(20, 100, ss(CP1, CP1 + 0.4, t)), lerp(20, 30, ss(CP1, CP1 + 0.4, t))),
                hold_f=phone_live, arm_b=(15, 20))
    F.hero(cam, lambda c: wide_scene(c, t, people=people, police=px, k_expr='amazed', k_look=(-0.9, 0)), ga=0.0)
    police_wash(F, t, 1.0)
    if ups:
        N.badge(F.ctx, W / 2, 620, 'Ups.', '#ffffff', back_out(clamp((t - UPS) / 0.15), 3.0), rot=-0.08,
                size=110, fg='#1d1d1d')
    elif CP1 + 1.6 <= t:
        sx, sy = cam.to_screen(-330, -1050)
        N.badge(F.ctx, clamp(sx, SAFE_X0 + 200, SAFE_X1 - 200), max(sy, SAFE_Y0 + 280), 'LIVE gesehen', '#fe2c55',
                back_out(clamp((t - CP1 - 1.6) / 0.2), 3.0), rot=-0.06, size=52)


def shot_cuff(F, t):
    """Medium shot: both teens in handcuffs, Typ 1 still filming; officer beside them."""
    cam = Cam(260, -330, 0.78)
    F.draw(cam, lambda c: night_street(c, t))
    F.blur(1.0)
    talk = FOLGEN <= t < FOLGEN + 2.2

    def draw(c):
        car(c, -1050, t, CAR_POL, face=1)
        light_bar(c, -1090, -615, t)
        fig(c, COP, 'cop', t, -140, face=1, expr='smirk', look=(0.8, 0), arm_f=(30, 40), arm_b=(15, 20))
        fig(c, TYP2, 'typ2', t, 300, face=-1, expr='nervous', look=(-0.6, 0.2), arm_f=(-10, 10), arm_b=(-10, 10),
            sweat=0.8)
        handcuffs(c, 300, -250, 0.9)
        fig(c, TYP1, 'typ1', t, 620, face=-1, expr='grin' if talk else 'nervous', look=(-0.2, 0.0 if talk else 0.3),
            arm_f=(125, 75) if talk else (60, 80), arm_b=(55, 85),
            hold_f=phone_live, sweat=0.8)
        handcuffs(c, 560, -470, 0.8)
    F.hero(cam, draw, ga=0.0)
    police_wash(F, t, 0.6)
    live_hud(F.ctx, t, FOLGEN - 0.3, DRIVE, 0.6 if talk else 0.0)


def shot_drive(F, t):
    """Kevin drives off, relieved – then a blue light behind him again. 'Oh nein. Polizei.' (loop)"""
    cam = Cam(150, -560, 0.5)
    F.draw(cam, lambda c: night_street(c, t))
    lt = t - DRIVE
    x = 420 + 300 * eo(clamp(lt / 1.6))
    again = t >= AGAIN
    gx = lerp(-2400, -520, eo(clamp((t - AGAIN) / 0.8)))

    def draw(c):
        night_street(c, t)
        if again:
            car(c, gx, t, CAR_GOLF, face=1, beam=True)
            blue_light(c, gx + 40, -590, t, 1.7, tilt=-0.22)
        expr = 'calm' if not again else ('shock' if t < K5 + 0.2 else 'panic')
        car(c, x, t, CAR_KEVIN, face=1, wheel=lt * 4 if lt < 1.6 else 1.6 * 4,
            driver=kevin_driver(t, expr=expr, look=(-0.9 if again else 0.8, 0.0)))
    F.hero(cam, draw, ga=0.0)
    police_wash(F, t, 0.9 if again else 0.0)


SHOTS = [
    (0.0, shot_closeup),
    (WALK, shot_hook),
    (WIN, shot_window),
    (REAL, shot_real),
    (CUFF, shot_cuff),
    (DRIVE, shot_drive),
]

# ------------------------------------------------------------------ subtitles (word offsets relative to start)


def _words(who, a, b, emph=(), key=None):
    out = []
    for ws, we, w in TIM[key or who]['words']:
        if a <= ws < b and not w.startswith('['):
            out.append((w, ws - a))
    return out, set(emph)


def _line(start, who, a, b, emph=(), key=None):
    words, em = _words(who, a, b, emph, key)
    return (start, who, words[-1][1] + 0.6, words, em)


SUB_LINES = [
    _line(K1, 'kevin', 0.0, 2.25, {'Polizei.'}),
    _line(T1A, 'typ1', 0.0, 3.55, {'live!'}),
    _line(T2A, 'typ2', 0.0, 3.85, {'Führerschein'}),
    _line(K2, 'kevin', 2.9, 4.6, {'achtzehn?'}),
    _line(T2B, 'typ2', 4.66, 5.7, {'Dienstag.'}),
    _line(T1B, 'typ1', 3.95, 7.3, {'Zehntausend'}),
    _line(K3, 'kevin', 5.08, 6.0, {'Wofür?!'}),
    _line(T2C, 'typ2', 6.62, 8.9, {'reinpusten.'}),
    _line(CP1, 'cop', 0.0, 4.55, {'live', 'Content.'}),
    _line(FOLGEN, 'typ1', 0.15, 2.2, {'folgen!'}, key='folgen'),
    _line(K4, 'kevin', 6.42, 8.24, {'Endlich.'}),
    _line(K5, 'kevin', 0.0, 2.25, {'Polizei.'}),
]
T.SUB_LINES[:] = SUB_LINES
T.SUB_COL.update({'kevin': C('#ffb14a'), 'typ1': C('#ff6b6b'), 'typ2': C('#d7f23a'), 'cop': C('#8fd6ff')})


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
    chat(ctx, t)
    fact_card(ctx, t)
    T.subtitles(ctx, t)
    cta(ctx, t)
    if t > END - 0.1:                            # flash into the loop
        ctx.set_source_rgba(1, 1, 1, clamp((t - (END - 0.1)) / 0.1) * 0.6)
        ctx.paint()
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
def engine(dur, rev=0.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 38 + 30 * rev * np.minimum(1, t / max(dur, 0.1))
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 + ZT.onepole(ZT.noise(n, 71), 300) * 1.5
    return ZT.onepole(x, 500) * np.minimum(1, t / 0.2) * np.minimum(1, (dur - t) / 0.3)


def chomp():
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 180 * t) * 0.6 + ZT.noise(n, 5) * 0.5) * np.exp(-t * 30)


def click():
    n = int(0.06 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 80) * 0.6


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

    for who, fn, a, b, start in VOICES:
        v = _seg(fn, a, b, SR)
        r = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2)) + 1e-6
        put(v * (0.2 / r), start, 1.0)

    def music(t0, t1, g, seed=0, bpm=96):
        x = T.muzak(t1 - t0 + 0.05, seed=seed, bpm=bpm)
        x *= np.minimum(1, ((t1 - t0) - np.arange(len(x)) / SR) / 0.08).clip(0, 1)
        put(x, t0, g)
    music(0.0, REAL, 0.14, seed=7, bpm=104)
    music(CUFF, END + 0.2, 0.14, seed=2)
    put(engine(2.4), 0.0, 0.25)                       # idling
    put(N.siren(1.2) * 0.6, 0.0, 0.22)                # fake "Tatü" (it is just a light, but a short honk)
    for k in range(4):
        put(N.plumps(k), WALK + 0.3 + k * 0.45, 0.25)  # footsteps
    put(ZT.whoosh(0.4), WIN - 0.1, 0.35)
    put(ZT.ding(1568), T2A + 2.9, 0.25)                # licence handed over
    put(click(), BITE - 0.15, 0.5)                    # torch on
    put(chomp(), BITE + 0.55, 0.8)
    for k in range(3):
        put(ZT.ding(1760 + 200 * k) * 0.4, T1B + 0.2 + k * 0.2, 0.25)   # chat pings
    put(T.boing(), BOING, 0.5)
    for p0, _, _ in PUNCH:
        put(ZT.whoosh(0.25), p0 - 0.05, 0.22)
    for t0, _, _ in CHAT:
        put(ZT.pop(900), t0, 0.12)
    put(ZT.whoosh(0.3), UPS - 0.05, 0.3)
    put(T.tape_stop(), REAL - 0.25, 0.4)
    put(engine(1.4, 0.3) * 0.6, REAL, 0.35)
    put(N.siren(0.6), REAL + 1.0, 0.15)               # one polite blip
    put(ZT.scratch(), UPS, 0.45)
    for k in range(2):
        put(click() * 1.5, CUFF + 0.1 + k * 0.18, 0.7)
    put(ZT.ding(1047), CUFF + 0.3, 0.3)
    put(engine(1.8, 1.0), DRIVE, 0.35)
    put(N.siren(1.6), AGAIN, 0.25)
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
            if k % 120 == 0:
                print(f'frame {k}/{n}', flush=True)
    p.stdin.close()
    p.wait()
    print('wrote', OUT_MP4)


if __name__ == '__main__':
    main()
