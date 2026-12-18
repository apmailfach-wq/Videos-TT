"""RACLETTE ODER FONDUE? – Familien-Serie Folge 2 (~27 s, 9:16).

Silvester. Oma stellt das Raclette hin, Tante den Fondue-Topf. Kevin: "Bitte nicht dieses Jahr…"
"Raclette ist Tradition!" – "Raclette ist Käse mit Pfännchen-Gewurschtel!" – RUNDE 39 –
"Fondue ist Brot ertränken!" – "Und dein Raclette frisst den ganzen Strom!" -> Sicherung fliegt raus,
nur noch Augen im Dunkeln, Schmatzen. Licht an: Kevin mit Döner. "Ich hab vorher Döner gegessen." – "RAUS."
Draußen: Feuerwerk, Kevin isst glücklich, drinnen geht's weiter. TEAM RACLETTE oder TEAM FONDUE?

python3 render.py                     # -> ../../raclette.mp4
SAFE=1 python3 render.py preview 1 7  # stills -> build/raclette/stills/
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'familie'))
import fam  # noqa: E402
from fam import (C, OUT, upright, fs, src, ell, rrect, poly, text, shadow, figure, clamp, lerp, ss, eo,  # noqa: E402
                 back_out, kf, blink, radial_lines, Cam, W, H, SR, ZT, cairo)

# ------------------------------------------------------------------ timeline
SLAM = 0.40
K1 = 0.45            # "Bitte nicht dieses Jahr…"            (Bitte 1.57 -> 3.33)
SH_OMA = 3.45
O1 = 3.50            # "Raclette ist Tradition!"            (-> 5.74)
SH_TANTE = 5.85
R1 = 5.90            # "Raclette ist Käse mit Pfännchen-Gewurschtel!"  (-> 9.34)
SH_WAR = 9.45
BELL = 9.55
O2 = 10.30           # "Fondue ist Brot ertränken!"         (-> 12.78)
R2 = 12.95           # "Und dein Raclette frisst den ganzen Strom!"  (Strom 14.87 -> 15.83)
FLICK = 15.55
BLACK = 15.95        # fuse blows
LIGHT = 17.60        # lights back: Kevin with Döner
K2 = 17.95           # "Ich hab vorher Döner gegessen."      (-> 20.03)
STARE = 20.10
RAUS = 20.80         # both: "RAUS."  (-> 21.9)
SH_OUT = 22.10
REPLAY = 22.60       # muffled "Raclette ist Tradition!"
BITE = 23.50
CARD = 24.20
END = 27.20

VOICES = [('k1', 'kevin', 'k1.mp3', K1, None), ('o1', 'oma', 'o1.mp3', O1, None),
          ('r1', 'tante', 'r1.mp3', R1, None), ('o2', 'oma', 'o2.mp3', O2, None),
          ('r2', 'tante', 'r2.mp3', R2, None), ('k2', 'kevin', 'k2.mp3', K2, None),
          ('o_raus', 'oma', 'o_raus.mp3', RAUS, None), ('r_raus', 'tante', 'r_raus.mp3', RAUS + 0.02, None),
          ('o1_muff', 'oma', 'o1.mp3', REPLAY, None)]

SUB_LINES = [
    (K1, 'kevin', 2.88, [('Bitte', 1.12), ('nicht', 1.36), ('dieses', 1.64), ('Jahr…', 2.08)], {'Jahr…'}),
    (O1, 'oma', 2.24, [('Raclette', 0.14), ('ist', 0.72), ('Tradition!', 1.12)], {'Tradition!'}),
    (R1, 'tante', 3.44, [('Raclette', 0.24), ('ist', 0.84), ('Käse', 1.04), ('mit', 1.6),
                         ('Pfännchen-', 1.79), ('Gewurschtel!', 2.35)], {'Gewurschtel!'}),
    (O2, 'oma', 2.48, [('Fondue', 0.08), ('ist', 0.76), ('Brot', 0.96), ('ertränken!', 1.36)], {'ertränken!'}),
    (R2, 'tante', 2.88, [('Und', 0.08), ('dein', 0.2), ('Raclette', 0.48), ('frisst', 0.96), ('den', 1.32),
                         ('ganzen', 1.56), ('Strom!', 1.92)], {'Strom!'}),
    (K2, 'kevin', 2.08, [('Ich', 0.22), ('hab', 0.32), ('vorher', 0.48), ('Döner', 0.88), ('gegessen.', 1.28)],
     {'Döner'}),
    (RAUS, 'both', 1.0, [('RAUS.', 0.24)], {'RAUS.'}),
    (REPLAY, 'oma', 2.24, [('Raclette', 0.14), ('ist', 0.72), ('Tradition!', 1.12)], set()),
]

fam.setup('raclette', VOICES, SUB_LINES)
mouth, talking = fam.mouth, fam.talking
OMA_X, TANTE_X, KEV_X, TABLE_Y, HEAD_Y = fam.OMA_X, fam.TANTE_X, fam.KEV_X, fam.TABLE_Y, fam.HEAD_Y


def war(t):
    return clamp(0.5 * ss(SH_WAR, O2, t) + 0.5 * ss(R2, R2 + 0.4, t)) * (1 - ss(BLACK, BLACK + 0.05, t))


def dark(t):
    if FLICK <= t < BLACK:
        return 0.85 if int((t - FLICK) * 15) % 2 == 0 else 0.0
    return 0.93 if BLACK <= t < LIGHT else 0.0


# ------------------------------------------------------------------ props
def label(c, txt, y, col, size=30):
    c.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    tw = c.text_extents(txt).x_advance
    rrect(c, -tw / 2 - 16, y, tw + 32, size + 18, 12)
    fs(c, C('#ffffff'), 4, out=col)
    text(c, txt, 0, y + size + 4, size, col)


def raclette(c, t, heat=0.0, s=1.0):
    c.save()
    c.scale(s, s)
    for lx in (-140, 140):
        rrect(c, lx - 12, -40, 24, 40, 6)
        fs(c, C('#2a2a2e'), 4)
    rrect(c, -175, -150, 350, 115, 18)
    fs(c, C('#3b3f48'), 6)
    rrect(c, -190, -190, 380, 44, 14)            # stone plate
    fs(c, C('#8a8f99'), 6)
    for k, x in enumerate((-110, -40, 30, 100)):  # potatoes / veg on top
        ell(c, x, -198, 26, 16)
        fs(c, C('#e8c766') if k % 2 == 0 else C('#d9733a'), 4)
    for k, x in enumerate((-120, -40, 40, 120)):  # pans with melting cheese
        rrect(c, x - 34, -110, 68, 22, 6)
        fs(c, C('#1f1f22'), 4)
        drip = 8 + 10 * (0.5 + 0.5 * math.sin(t * 3 + k)) + 25 * heat
        rrect(c, x - 26, -112, 52, 10 + drip * 0.3, 5)
        fs(c, C('#ffd25a'), 3)
    label(c, 'RACLETTE', -78, C('#3b3f48'))
    if heat > 0.05:  # smoke
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in (-80, 20, 110):
            c.move_to(k, -215)
            for j in range(1, 6):
                c.line_to(k + 12 * math.sin(t * 5 + k + j), -215 - j * 22 * (0.6 + heat))
            src(c, (0.9, 0.9, 0.9, 0.6 * heat))
            c.set_line_width(10)
            c.stroke()
    c.restore()


def fondue(c, t, heat=0.0, s=1.0, flame=True):
    c.save()
    c.scale(s, s)
    # stand
    poly(c, [(-120, 0), (-90, -80), (90, -80), (120, 0)])
    fs(c, C('#2a2a2e'), 5)
    if flame:
        f = 1 + 0.2 * math.sin(t * 19)
        ell(c, 0, -92, 26 * f, 16)
        fs(c, C('#ff9f1c'), 3)
        ell(c, 0, -90, 12, 8)
        src(c, C('#4cc9f0'))
        c.fill()
    # pot
    c.new_path()
    c.move_to(-150, -230)
    c.curve_to(-150, -90, 150, -90, 150, -230)
    c.close_path()
    fs(c, C('#d8322b'), 6)
    ell(c, 0, -230, 150, 30)
    fs(c, C('#ffd25a'), 5)
    for k in range(4):  # bubbles
        ph = (t * (1.5 + heat * 3) + k * 0.31) % 1.0
        ell(c, -90 + k * 60, -232, 12 * ph + 4, 8 * ph + 3)
        fs(c, C('#ffe38a'), 3)
    for a, col in ((-0.5, '#3d7dd8'), (0.0, '#3ddc97'), (0.45, '#ff9f1c')):  # forks
        c.save()
        c.translate(30 * a / 0.5, -235)
        c.rotate(a)
        rrect(c, -4, -110, 8, 110, 3)
        fs(c, C('#c9ced6'), 3)
        rrect(c, -9, -140, 18, 40, 6)
        fs(c, C(col), 3)
        c.restore()
    label(c, 'FONDUE', -195, C('#8a1f1f'))
    c.restore()


def pan_hold():
    def f(c):
        c.translate(0, -10)
        rrect(c, -10, -6, 110, 12, 5)
        fs(c, C('#1f1f22'), 3)
        rrect(c, -60, -18, 70, 26, 6)
        fs(c, C('#2a2a2e'), 4)
        rrect(c, -54, -24, 58, 12, 5)
        fs(c, C('#ffd25a'), 3)
    return upright(f)


def fork_hold():
    def f(c):
        rrect(c, -4, -190, 8, 210, 3)
        fs(c, C('#c9ced6'), 3)
        rrect(c, -16, -230, 32, 32, 6)
        fs(c, C('#e9c27a'), 4)
    return upright(f)


def device_pos(t):
    step = kf(t, [(O2, 0.0), (O2 + 0.25, 1.0), (R2, 1.0), (R2 + 0.25, 2.0), (LIGHT - 0.01, 2.0), (LIGHT, -1.5)],
              ease=lambda k: back_out(k))
    xo = -215 + 35 * step
    drop = 0.0 if t >= SLAM else 160 * (1 - (t / SLAM) ** 2)
    return xo, -xo, drop


# ------------------------------------------------------------------ table scene
def women_kw(t):
    w = war(t)
    shake = math.sin(t * 16)
    arm = (lerp(30, 140 + 14 * shake, w), lerp(60, 40, w))
    idle = 'smirk' if w < 0.3 else 'shout'
    o = dict(lean=8 * w, arm_f=arm, expr='shout' if talking('oma', t) else idle, head_extra=fam.anger_mark(w),
             brow_extra=14 if talking('oma', t) else 0, hold_f=pan_hold() if w > 0.2 else None)
    r = dict(lean=8 * w, arm_f=(arm[0] - 6 * shake, arm[1]), expr='shout' if talking('tante', t) else idle,
             head_extra=fam.anger_mark(w), brow_extra=14 if talking('tante', t) else 0,
             hold_f=fork_hold() if w > 0.2 else None)
    if t < SLAM + 0.1:
        a = lerp(90, 45, clamp(t / SLAM))
        o.update(arm_f=(a, 20), arm_b=(a, 20), expr='smug')
        r.update(arm_f=(a, 20), arm_b=(a, 20), expr='smug')
    if t >= LIGHT:
        stare = t >= STARE
        ex = 'bored' if stare else 'shock'
        for d in (o, r):
            d.update(arm_f=(30, 60), arm_b=(20, 60), expr=ex, lean=0, look=(0.8, 0.15), head_extra=None,
                     hold_f=None, brow_extra=0)
        r['hold_f'] = fork_hold()
        r['arm_f'] = (40, 50)
    if t >= RAUS:
        o.update(arm_f=(125, 5), hand_f='point', expr='bored', look=(0.9, 0))
        r.update(face=1, arm_f=(100, 5), hand_f='point', expr='bored', look=(0.9, 0), hold_f=None)
    return o, r


def kevin_kw(t):
    w = war(t)
    duck = 150 * ss(O2 + 0.2, O2 + 0.5, t) * (1 - ss(BLACK - 0.1, BLACK, t))
    kw = dict(arm_b=(20, 60), arm_f=(25, 70), sweat_amt=clamp(w * 1.2))
    if t < SLAM + 0.2:
        kw.update(expr='surprised', look=(0, 0.1))
    elif t < SH_WAR:
        kw.update(expr='bored', look=(-0.7, 0.0) if O1 - 0.2 < t < R1 - 0.2 else (0.7, 0.0))
    elif t < BLACK:
        kw.update(expr='nervous', look=(-0.8, -0.1) if t < R2 else (0.8, -0.1))
    else:  # with Döner
        chewing = not talking('kevin', t)
        bite = ss(LIGHT + 0.05, LIGHT + 0.2, t) * (1 - ss(LIGHT + 0.45, LIGHT + 0.65, t))
        kw.update(expr='chew' if chewing else 'smirk', look=(0.0, 0.1), sweat_amt=0.0,
                  arm_f=(lerp(110, 150, bite), lerp(95, 120, bite)), hold_f=upright(lambda c: fam.doener(c, 1.15)))
        if chewing and t < RAUS:
            kw['mouth'] = 0.25 + 0.25 * math.sin(t * 18)
        if t >= STARE:
            kw.update(expr='nervous', mouth=0.0)
    return duck, kw


def table_scene(F, cam, t, bg_blur=0.9):
    w = war(t)
    wob = 0.05 * w * math.sin(t * 19)
    F.draw(cam, lambda c: fam.room_back(c, t, wob))
    F.blur(bg_blur)
    okw, rkw = women_kw(t)
    duck, kkw = kevin_kw(t)
    xo, xr, drop = device_pos(t)
    kev_x = KEV_X
    if t >= RAUS + 0.25:
        kev_x = KEV_X + 1600 * eo(clamp((t - RAUS - 0.25) / 0.6))

    def draw(c):
        fam.oma(c, t, **okw)
        fam.tante(c, t, **rkw)
        fam.kevin(c, t, kev_x, y=duck, **kkw)
        fam.table_front(c, t)
        c.save()
        c.translate(xo, TABLE_Y + 10 - drop)
        raclette(c, t, heat=w, s=1.0)
        c.restore()
        c.save()
        c.translate(xr, TABLE_Y + 10 - drop)
        fondue(c, t, heat=w, s=1.0)
        c.restore()
        fam.bolt(c, OMA_X + 70, HEAD_Y, TANTE_X - 70, HEAD_Y, t, ss(O2 + 0.3, O2 + 0.5, t) * (1 - ss(FLICK, BLACK, t)))
    F.hero(cam, draw, ga=0.0)
    if SLAM <= t < SLAM + 0.3:
        radial_lines(F.ctx, W / 2, 1050, 1 - (t - SLAM) / 0.3, t, col=(1, 1, 1))
    dk = dark(t)
    if dk > 0:
        ctx = F.ctx
        ctx.set_source_rgba(0.02, 0.02, 0.05, dk)
        ctx.paint()
        if t >= BLACK:
            # fondue burner keeps glowing (needs no electricity)
            bx, by = cam.to_screen(xr, TABLE_Y + 10 - 92)
            g = cairo.RadialGradient(bx, by, 4, bx, by, 120)
            g.add_color_stop_rgba(0, 1, 0.6, 0.2, 0.8)
            g.add_color_stop_rgba(1, 1, 0.6, 0.2, 0)
            ctx.set_source(g)
            ctx.arc(bx, by, 120, 0, 2 * math.pi)
            ctx.fill()
            lt = t - BLACK
            for k, (x, y, look) in enumerate(((OMA_X + 15, HEAD_Y, 0.6), (TANTE_X - 15, HEAD_Y, -0.6),
                                              (KEV_X, HEAD_Y + 20, math.sin(lt * 3)))):
                sx, sy = cam.to_screen(x, y)
                bl = (lt * 2.3 + k * 0.4) % 1.6 < 0.1
                half = k == 2 and lt > 0.7      # Kevin: content, half-closed eyes (munching)
                for ex in (-34, 34):
                    ell(ctx, sx + ex, sy, 24, 4 if bl else (14 if half else 28))
                    src(ctx, (1, 1, 1, 1))
                    ctx.fill()
                    if not bl:
                        ell(ctx, sx + ex + 9 * look, sy + (4 if half else 0), 9, 9 if not half else 6)
                        src(ctx, (0, 0, 0, 1))
                        ctx.fill()
            if lt > 0.6:
                a = clamp((lt - 0.6) / 0.15) * (1 - clamp((t - LIGHT + 0.15) / 0.15))
                sx, sy = cam.to_screen(KEV_X, HEAD_Y - 190)
                fam.bubble(ctx, sx, sy, '*schmatz*', a=a, size=48, w=320)


def shot_wide(F, t):
    table_scene(F, Cam(0, -430, 0.95), t)


def shot_oma(F, t):
    table_scene(F, Cam(-230, -470, lerp(1.22, 1.28, clamp((t - SH_OMA) / 2.4))), t, bg_blur=1.6)


def shot_tante(F, t):
    table_scene(F, Cam(230, -470, lerp(1.22, 1.28, clamp((t - SH_TANTE) / 3.5))), t, bg_blur=1.6)


def shot_kevin(F, t):
    table_scene(F, Cam(0, -450, 1.04), t, bg_blur=1.2)


# ------------------------------------------------------------------ outside
WIN = (-20, -860, 480, 500)


def outside_bg(ctx, t):
    fam.house_ext(ctx, t)
    g = cairo.LinearGradient(0, -2600, 0, -1180)
    g.add_color_stop_rgb(0, 0.03, 0.04, 0.12)
    g.add_color_stop_rgb(1, 0.12, 0.15, 0.32)
    ctx.rectangle(-2200, -2600, 4400, 1420)
    ctx.set_source(g)
    ctx.fill()
    fam.fireworks(ctx, -650, -1600, 1300, 420, t, amt=1.0, n=4)
    ctx.rectangle(-2200, -1210, 4400, 70)
    src(ctx, C('#5a3420'))
    ctx.fill()
    ctx.rectangle(-2200, -1240, 4400, 40)
    src(ctx, C('#fbfdff'))
    ctx.fill()


def shot_out(F, t):
    cam = Cam(0, -700, 0.80)
    F.draw(cam, lambda c: outside_bg(c, t))
    F.blur(0.5)
    x0, y0, ww, hh = WIN

    def interior(c):
        c.save()
        c.translate(x0 + ww / 2, y0 + hh + 40)
        c.scale(0.5, 0.5)
        shake = math.sin(t * 16)
        figure(c, fam.OMA, -330, 0, 1.0, face=1, expr='shout', mouth=mouth('oma', t), look=(0.8, 0),
               arm_f=(135 + 14 * shake, 40), arm_b=(20, 60), lean=10, blink=0.0, hold_f=pan_hold())
        figure(c, fam.TANTE, 330, 0, 1.0, face=-1, expr='shout', mouth=0.5 + 0.4 * math.sin(t * 11),
               look=(0.8, 0), arm_f=(135 - 14 * shake, 40), arm_b=(20, 60), lean=10, blink=0.0, hold_f=fork_hold())
        fam.bolt(c, -260, HEAD_Y, 260, HEAD_Y, t, 1.0, seed=5)
        rrect(c, -700, TABLE_Y - 30, 1400, 400, 10)
        fs(c, C('#fbfbfb'), 8)
        c.save()
        c.translate(-150, TABLE_Y + 10)
        raclette(c, t, heat=1.0, s=0.7)
        c.restore()
        c.save()
        c.translate(150, TABLE_Y + 10)
        fondue(c, t, heat=1.0, s=0.7)
        c.restore()
        c.restore()
    b = max(ss(BITE - 0.25, BITE, t) * (1 - ss(BITE + 0.35, BITE + 0.6, t)),
            ss(BITE + 1.4, BITE + 1.65, t) * (1 - ss(BITE + 2.0, BITE + 2.25, t)))
    chewing = (BITE + 0.3 < t < BITE + 1.3) or (BITE + 1.7 < t < BITE + 2.9)
    lt = t - SH_OUT
    ky = -40 * math.sin(clamp(lt / 0.25) * math.pi) if lt < 0.25 else 0.0
    kx = -300.0

    def draw(c):
        fam.window(c, x0, y0, ww, hh, t, inside=interior)
        shadow(c, kx, 4, 150)
        fam.kevin(c, t, kx, y=ky, expr='chew' if chewing else ('grin' if t > BITE else 'bored'),
                  mouth=(0.25 + 0.25 * math.sin(t * 18)) if chewing else 0.0, look=(0.2, -0.3) if t > BITE else (0.6, -0.1),
                  arm_f=(lerp(110, 150, b), lerp(95, 120, b)), hold_f=upright(lambda cc: fam.doener(cc, 1.1)),
                  arm_b=(20, 60), blink=fam.blink(t, 0.3))
        fam.snowfall(c, t, 0)
    F.hero(cam, draw, ga=0.0)
    # coloured firework light on the scene
    ph = (t * 0.8) % 1.0
    F.ctx.set_source_rgba(1, 0.6, 0.8, 0.10 * (1 - ph))
    F.ctx.paint()
    if lt < 0.12:
        F.ctx.set_source_rgba(1, 1, 1, 0.5 * (1 - lt / 0.12))
        F.ctx.paint()


SHOTS = [(0.0, shot_wide), (SH_OMA, shot_oma), (SH_TANTE, shot_tante), (SH_WAR, shot_wide),
         (LIGHT, shot_kevin), (STARE + 0.3, shot_wide), (SH_OUT, shot_out)]


def post(F, t):
    ctx = F.ctx
    ctx.save()
    ctx.identity_matrix()
    fam.vignette(ctx)
    if STARE <= t < RAUS:
        ctx.set_source_rgba(0.1, 0.15, 0.3, 0.18)
        ctx.paint()
    for ft, a in ((SLAM, 0.35), (O2 + 0.35, 0.5), (LIGHT, 0.5), (RAUS + 0.2, 0.4)):
        fam.flash(ctx, t, ft, a)
    fam.hook_text(ctx, t, 'Silvester in Deutschland:')
    fam.round_card(ctx, t, BELL, 'RUNDE 39')
    fam.question_card(ctx, t, CARD, 'RACLETTE', C('#ffd25a'), C('#5a3a0a'),
                      'FONDUE', C('#ff6b5a'), C('#ffffff'), size=44)
    fam.subtitles(ctx, t)
    fam.safe_overlay(ctx)
    ctx.restore()
    fam.grain(F, t)


# ------------------------------------------------------------------ audio
def fuse_pop():
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    buzz = np.sign(np.sin(2 * np.pi * 100 * t)) * 0.4 * (t < 0.25)
    pop = ZT.onepole(ZT.noise(n, 3), 2500) * np.exp(-np.maximum(0, t - 0.25) * 30) * (t >= 0.25) * 2
    return buzz + pop


def munch(seed):
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    return ZT.onepole(ZT.noise(n, seed), 1200) * np.sin(np.pi * t / 0.18) * 1.4


def click():
    m = 800
    return ZT.noise(m, 4) * np.exp(-np.arange(m) / 60) * 1.2


def clang():
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * t) for f in (1870, 2930, 4410)) * np.exp(-t * 7) * 0.25


def build_audio(path):
    n = int((END + 0.2) * SR)
    mixb = np.zeros((n, 2))
    put = fam.put_into(mixb, n)
    fam.voices_into(put)
    fam.calm(put, 0.0, SH_WAR, 0.15)
    put(fam.war_drums(FLICK - SH_WAR), SH_WAR, 0.35)
    x = fam.jingle(END - LIGHT + 0.2, seed=4)
    put(ZT.onepole(x, 1500) * 1.2, LIGHT + 0.2, 0.08)
    put(fam.wind(END - SH_OUT + 0.2), SH_OUT, 0.10)
    put(fam.thud(), SLAM, 1.0)
    put(fam.tock(), SLAM + 0.02, 0.5)
    put(ZT.whoosh(0.3), SH_OMA - 0.08, 0.3)
    put(ZT.whoosh(0.3), SH_TANTE - 0.08, 0.3)
    put(fam.bell(), BELL, 0.6)
    put(fam.bell(), BELL + 0.28, 0.6)
    for st in (O2, R2):
        put(fam.tock(), st + 0.05, 0.7)
        put(fam.thud(), st + 0.05, 0.35)
        put(clang(), st + 0.6, 0.5)
    for k, zt in enumerate(np.arange(O2 + 0.35, FLICK, 0.9)):
        put(fam.zap(k + 40), zt, 0.25, pan=(-0.3 if k % 2 else 0.3))
    put(fuse_pop(), FLICK + 0.1, 0.7)
    for k, mt in enumerate(np.arange(BLACK + 0.6, LIGHT - 0.05, 0.22)):
        put(munch(k + 60), mt, 0.6)
    put(click(), LIGHT - 0.05, 0.8)
    put(ZT.scratch(), STARE, 0.5)
    put(ZT.whoosh(0.45), RAUS + 0.25, 0.6)
    put(fam.thud(), SH_OUT, 0.8)
    for k, bt in enumerate(np.arange(SH_OUT + 0.3, END, 1.25)):
        put(fam.boom(k + 80), bt, 0.35, pan=(-0.5 if k % 2 else 0.5))
    for k, mt in enumerate(list(np.arange(BITE + 0.3, BITE + 1.3, 0.25)) + list(np.arange(BITE + 1.7, BITE + 2.9, 0.25))):
        put(munch(k + 90), mt, 0.35)
    return fam.write_wav(mixb, path)


if __name__ == '__main__':
    fam.run(SHOTS, post, build_audio, END)
