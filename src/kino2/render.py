"""„Aus dem Kino“ Teil 2: Weihnachten & Silvester – was ist erlaubt?
Gleiche Familie (Oma, Kevin, Tante, Opa) und gleiche Bibliothek wie src/kino.
Aufruf: python3 render.py            -> build/kino2/kino-teil2-weihnachten-silvester.mp4
        python3 render.py still 2 8  -> build/kino2/stills/
"""
import math
import os
import random
import subprocess
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kino', 'lib'))
import cairo  # noqa: E402
from cartoon import C, OUT, KEVIN, figure, person_style, fs, ell, rrect, poly, text, src, mix  # noqa: E402
from zrender import Cam, ss, eo, back_out, blink, np_view, boil, GRAIN, W, H, FPS  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
EPISODE = int(os.environ.get('EPISODE', '2'))
BUILD = os.path.join(ROOT, 'build', 'kino2' if EPISODE == 2 else 'kino1')
os.makedirs(BUILD, exist_ok=True)

KEV = dict(KEVIN, hair_style='kevin_natural')
OMA = person_style(7, hair_style='oma_bun', hair=C('#dcdcdf'), top=C('#7a3b6e'), top_kind='cardigan',
                   bottom=C('#4a3a5a'), bottom_kind='skirt', skin=C('#f3c6a5'), glasses=True, detail=2,
                   head_rx=94, head_ry=98, eye_scale=0.85, torso=180, shoulder_w=74,
                   wrinkles=2)
TANTE = person_style(12, hair_style='curly', hair=C('#b3452b'), top=C('#2fae7a'), top_kind='shirt',
                     bottom=C('#2d3548'), skin=C('#f1c4a4'), detail=2, head_rx=92, head_ry=100,
                     eye_scale=0.9, torso=195, shoulder_w=76)

RALF = person_style(21, hair_style='gent', hair=C('#dedee2'), top=C('#3d6fb5'), top_kind='shirt',
                    bottom=C('#3a3a3a'), skin=C('#efbd98'), detail=2, head_rx=98, head_ry=102,
                    eye_scale=0.9, torso=200, shoulder_w=84, mustache=True, belly=True,
                    normal_brows=True, mustache_col=C('#d4d4d8'), wrinkles=2)

# ------------------------------------------------------------------ Ablauf
# (start, typ, daten)
CARDS = [
    dict(title='HEILIGABEND', val='KEIN Feiertag', old='gesetzlich ein normaler Arbeitstag', good=False, react='arbeit'),
    dict(title='WEIHNACHTSGELD', val='KEIN Gesetz', old='nur per Vertrag oder Tarif', good=False, react='geld'),
    dict(title='GESCHENK IM LADEN', title2='UMTAUSCHEN?', val='KEIN RECHT', old='nur aus Kulanz', good=False, react='umtausch'),
    dict(title='ONLINE GEKAUFT?', val='14 TAGE', old='Widerruf ab Erhalt der Ware', good=True, react='cheer2'),
    dict(title='GUTSCHEIN', val='3 JAHRE', old='gültig ab Ende des Kaufjahres', good=True, react='gutschein'),
    dict(title='TANNENBAUM IM WALD', title2='ABSÄGEN?', val='DIEBSTAHL', old='§ 242 StGB', good=False, react='saege'),
    dict(title='BÖLLER KAUFEN', val='ab 29.12.', old='und nur ab 18 Jahren', good=False, react='weint'),
    dict(title='BÖLLERN ERLAUBT', val='31.12. + 1.1.', old='sonst droht Bußgeld', good=False, react='boo'),
    dict(title='BÖLLERN VERBOTEN', title2='IN DER NÄHE VON', lines=['Kirchen', 'Krankenhäusern', 'Kinder- & Altenheimen',
         'Fachwerkhäusern'], good=False, react='kirche'),
    dict(title='ILLEGALE BÖLLER', title2='(ohne Zulassung)', val='STRAFTAT', old='bis zu 3 Jahre Haft möglich', good=False,
         react='polen'),
]
CARDS_1 = [
    dict(title='MINDESTLOHN', val='14,60 €', old='vorher 13,90 €', good=True, react='cheer'),
    dict(title='MINIJOB-GRENZE', val='633 €', old='vorher 603 €', good=True, react='cheer2'),
    dict(title='DEUTSCHLANDTICKET', val='66,80 €', old='vorher 63 €', good=False, react='boo'),
    dict(title='ZIGARETTEN', val='≈ 9 €', old='Ø Packung · vorher 8,05 €', good=False, react='ralf'),
    dict(title='BRIEFPORTO', val='1,15 €', old='vorher 95 Cent', good=False, react='oma'),
    dict(title='KINDERLOS?', val='0,9 %', old='Pflege-Zuschlag · vorher 0,6 %', good=False, react='kinderlos'),
    dict(title='HOMÖOPATHIE', val='zahlt die Kasse', val2='NICHT MEHR', old='', good=None, react='split'),
]
if EPISODE == 1:
    CARDS = CARDS_1
SCREEN_DUR = 2.0
CROWD_DUR = 1.85
INTRO = 1.6   # Cold Open: Familie starrt geschockt auf die Leinwand
for _i, _c in enumerate(CARDS):
    _c['t'] = INTRO + _i * (SCREEN_DUR + CROWD_DUR)
END_CARD = INTRO + len(CARDS) * (SCREEN_DUR + CROWD_DUR)
END = END_CARD + 3.2


def segment(t):
    """-> (kind, card_index, local_t)"""
    if t < INTRO:
        return 'intro', 0, t
    for i, c in enumerate(CARDS):
        nxt = CARDS[i + 1]['t'] if i + 1 < len(CARDS) else END
        if c['t'] <= t < nxt:
            lt = t - c['t']
            if lt < SCREEN_DUR:
                return 'screen', i, lt
            return 'crowd', i, lt - SCREEN_DUR
    return 'crowd', len(CARDS) - 1, t - CARDS[-1]['t'] - SCREEN_DUR


# ------------------------------------------------------------------ Hilfen
def font(ctx, size, bold=True):
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


def ctext(ctx, s, x, y, size, col, stroke=None, sw=8, maxw=None):
    font(ctx, size)
    ext = ctx.text_extents(s)
    if maxw and ext.width > maxw:
        size = size * maxw / ext.width
        font(ctx, size)
        ext = ctx.text_extents(s)
    ctx.move_to(x - ext.width / 2 - ext.x_bearing, y + size * 0.36)
    ctx.text_path(s)
    if stroke:
        ctx.set_source_rgba(*stroke)
        ctx.set_line_width(sw)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke_preserve()
    ctx.set_source_rgba(*col)
    ctx.fill()


def hook_pill(ctx, t):
    s = '10 Regeln: Weihnachten & Silvester' if EPISODE == 2 else 'Ab 1. Januar 2027: 7 Änderungen'
    font(ctx, 42)
    w = ctx.text_extents(s).width + 70
    rrect(ctx, W / 2 - w / 2, 262, w, 92, 46)
    ctx.set_source_rgba(0.08, 0.06, 0.12, 0.82)
    ctx.fill()
    ctext(ctx, s, W / 2, 307, 42, (1, 1, 1, 1), maxw=780)


# ------------------------------------------------------------------ Leinwand-Shot
def back_head(ctx, x, y, s, kind):
    """Hinterkopf-Silhouette im Vordergrund."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    col = (0.05, 0.04, 0.07, 1)
    ell(ctx, 0, 0, 105, 118)
    ctx.set_source_rgba(*col)
    ctx.fill()
    if kind == 'oma':
        ell(ctx, 0, -120, 42, 36)
        ctx.fill()
    if kind == 'tante':
        for a in range(9):
            ang = math.pi * (1.05 + a / 8 * 0.9)
            ell(ctx, math.cos(ang) * 100, math.sin(ang) * 108, 34, 34)
            ctx.fill()
    if kind == 'kevin':
        poly(ctx, [(-80, -70), (-40, -128), (0, -100), (40, -132), (82, -72)])
        ctx.fill()
    # Schultern
    rrect(ctx, -190, 90, 380, 300, 120)
    ctx.fill()
    ctx.restore()


def screen_shot(ctx, t, ci, lt):
    c = CARDS[ci]
    # Saal dunkel
    ctx.set_source_rgb(0.07, 0.05, 0.09)
    ctx.paint()
    # Vorhänge
    for side in (-1, 1):
        x0 = 0 if side < 0 else W - 150
        for k in range(6):
            xx = x0 + k * 25
            ctx.rectangle(xx, 380, 26, 1000)
            ctx.set_source_rgb(*(0.55 - 0.08 * (k % 2), 0.06, 0.1))
            ctx.fill()
    # Leinwand mit Licht
    sx0, sy0, sw, sh = 150, 430, 780, 860
    glow = cairo.RadialGradient(W / 2, 860, 100, W / 2, 860, 700)
    glow.add_color_stop_rgba(0, 1, 1, 1, 0.20)
    glow.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.set_source(glow)
    ctx.paint()
    rrect(ctx, sx0, sy0, sw, sh, 12)
    bg = (0.97, 0.97, 0.99) if c['good'] is not False else (0.99, 0.95, 0.95)
    ctx.set_source_rgb(*bg)
    ctx.fill_preserve()
    ctx.set_source_rgb(0.1, 0.1, 0.12)
    ctx.set_line_width(8)
    ctx.stroke()
    # Inhalt (poppt rein)
    k = 1.0 if ci == 0 else back_out(min(1, lt / 0.25))
    ctx.save()
    ctx.translate(W / 2, 860)
    ctx.scale(k, k)
    ctx.translate(-W / 2, -860)
    if c.get('title2'):
        ctext(ctx, c['title'], W / 2, 560, 60, (0.12, 0.12, 0.16, 1), maxw=700)
        ctext(ctx, c['title2'], W / 2, 640, 60, (0.12, 0.12, 0.16, 1), maxw=700)
    else:
        ctext(ctx, c['title'], W / 2, 600, 64, (0.12, 0.12, 0.16, 1), maxw=700)
    ctext(ctx, f'TEIL {EPISODE}  ·  {ci + 1} / {len(CARDS)}', W / 2, 480, 36, (0.55, 0.55, 0.62, 1))
    if c['good'] is True:
        col = (0.13, 0.66, 0.3, 1)
        arrow = '▲'
    elif c['good'] is False:
        col = (0.88, 0.16, 0.18, 1)
        arrow = '▲'
    else:
        col = (0.55, 0.2, 0.75, 1)
        arrow = ''
    if c.get('lines'):
        for k, ln in enumerate(c['lines']):
            kk = back_out(min(1, max(0, lt - 0.25 - 0.3 * k) / 0.2))
            if kk > 0:
                ctext(ctx, '✘ ' + ln, W / 2, 790 + k * 105, 62 * kk, col, maxw=700)
    elif c.get('val2'):
        ctext(ctx, c['val'], W / 2, 790, 70, (0.12, 0.12, 0.16, 1), maxw=700)
        ctext(ctx, c['val2'], W / 2, 930, 108, col, maxw=720)
        # Globuli
        for i in range(7):
            gx = W / 2 - 180 + i * 60
            ell(ctx, gx, 1080 + 12 * math.sin(i * 1.7 + t * 6), 20, 20)
            fs(ctx, C('#ffffff'), 4)
        ctx.move_to(W / 2 - 230, 1130)
        ctx.line_to(W / 2 + 230, 1030)
        ctx.set_source_rgba(0.88, 0.16, 0.18, 1)
        ctx.set_line_width(16)
        ctx.stroke()
    else:
        ctext(ctx, c['val'], W / 2, 860, 150, col, maxw=680)
        mark = '✔' if c['good'] else '✘'
        ctext(ctx, mark, W / 2, 1010, 90, col)
        ctext(ctx, c['old'], W / 2, 1130, 52, (0.35, 0.35, 0.4, 1), maxw=700)
    ctx.restore()
    # Köpfe im Vordergrund
    bob = 6 * math.sin(t * 5)
    back_head(ctx, 170, 1580 + bob, 0.95, 'oma')
    back_head(ctx, 420, 1555 - bob, 1.05, 'kevin')
    back_head(ctx, 670, 1565 + bob * 0.5, 1.0, 'tante')
    back_head(ctx, 920, 1580 - bob * 0.5, 1.05, 'ralf')
    # Projektorstrahl
    beam = cairo.LinearGradient(W / 2, 1920, W / 2, 400)
    beam.add_color_stop_rgba(0, 1, 1, 0.9, 0.10)
    beam.add_color_stop_rgba(1, 1, 1, 0.9, 0.0)
    poly(ctx, [(W / 2 - 40, 1920), (W / 2 + 40, 1920), (sx0 + sw, sy0), (sx0, sy0)])
    ctx.set_source(beam)
    ctx.fill()


# ------------------------------------------------------------------ Publikum
CROWD = []
rnd = random.Random(4)
for row, (yy, sc, n) in enumerate([(-190, 0.62, 7), (-110, 0.74, 6)]):
    for k in range(n):
        x = -640 + (k + 0.5) * 1280 / n + rnd.uniform(-30, 30)
        CROWD.append(dict(x=x, y=yy, s=sc, st=person_style(100 + row * 10 + k), ph=rnd.uniform(0, 6), row=row))

SEAT_RED = C('#9e1b2a')
SEAT_DARK = C('#6e111c')


def seat_row(ctx, y, s, n=9, x0=-700, x1=700):
    """Reihe Kinosessel-Lehnen (Oberkante bei y)."""
    step = (x1 - x0) / n
    for k in range(n):
        cx = x0 + (k + 0.5) * step
        rrect(ctx, cx - step * 0.46, y, step * 0.92, 420 * s, 50 * s)
        fs(ctx, SEAT_RED, 5)
        rrect(ctx, cx - step * 0.36, y + 22 * s, step * 0.72, 120 * s, 30 * s)
        ctx.set_source_rgba(*SEAT_DARK)
        ctx.fill()


def popcorn_bucket(ctx, s=1.0):
    ctx.save()
    ctx.scale(s, s)
    for i in range(9):
        ell(ctx, -48 + i * 12, -78 + 8 * math.sin(i * 2.1), 18, 16)
        fs(ctx, C('#fff3c4'), 4)
    poly(ctx, [(-60, -70), (60, -70), (44, 70), (-44, 70)])
    fs(ctx, C('#ffffff'), 5)
    for i in range(3):
        poly(ctx, [(-44 + i * 40, -70), (-24 + i * 40, -70), (-18 + i * 34, 70), (-34 + i * 34, 70)], close=True)
        ctx.set_source_rgba(*C('#e23b3b'))
        ctx.fill()
    ctx.restore()


POP = [(random.Random(i).uniform(-1, 1), random.Random(i + 99).uniform(0.6, 1.4), random.Random(i + 7).uniform(0, 1))
       for i in range(40)]


def popcorn_burst(ctx, x, y, lt, dirx=0.0, spread=1.0, n=40):
    for i, (a, v, ph) in enumerate(POP[:n]):
        tt = lt - ph * 0.15
        if tt <= 0:
            continue
        px = x + (a * 380 * spread + dirx * 500) * tt * v
        py = y - 900 * tt * v + 1300 * tt * tt
        ell(ctx, px, py, 16, 14, rot=tt * 6 + i)
        fs(ctx, C('#fff3c4'), 3)


CONF = [(random.Random(i * 3).uniform(-560, 560), random.Random(i * 5).uniform(0, 1), i % 5) for i in range(70)]
CONF_COLS = ['#ffd23f', '#3ad1ff', '#ff5fa2', '#7cf07c', '#ffffff']


def confetti(ctx, lt, y0=-1500):
    for x, ph, ci in CONF:
        yy = y0 + ((lt * 650 + ph * 1400) % 1500)
        ctx.save()
        ctx.translate(x + 30 * math.sin(lt * 4 + ph * 9), yy)
        ctx.rotate(lt * 5 + ph * 10)
        ctx.rectangle(-10, -5, 20, 10)
        ctx.set_source_rgba(*C(CONF_COLS[ci]))
        ctx.fill()
        ctx.restore()


def bolt(ctx, x0, y0, x1, y1, t, seed=0):
    r = random.Random(int(t * 15) + seed)
    pts = [(x0, y0)]
    for k in range(1, 8):
        f = k / 8
        pts.append((x0 + (x1 - x0) * f + r.uniform(-24, 24), y0 + (y1 - y0) * f + r.uniform(-40, 40)))
    pts.append((x1, y1))
    for w, col in ((26, (1, 0.85, 0.2, 0.35)), (12, (1, 0.95, 0.3, 1)), (4, (1, 1, 1, 1))):
        poly(ctx, pts, close=False)
        ctx.set_source_rgba(*col)
        ctx.set_line_width(w)
        ctx.stroke()


def anger_mark(amount):
    def f(ctx, cx, cy, rx, ry, lw):
        if amount <= 0.02:
            return
        ctx.save()
        ctx.translate(cx + rx * 0.62, cy - ry * 0.8)
        ctx.scale(amount, amount)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for a in range(4):
            ctx.save()
            ctx.rotate(a * math.pi / 2)
            ctx.move_to(8, -24)
            ctx.curve_to(8, -8, 8, -8, 24, -8)
            ctx.restore()
        src(ctx, C('#e5484d'))
        ctx.set_line_width(9)
        ctx.stroke()
        ctx.restore()
    return f


def tears(amount, t):
    def f(ctx, cx, cy, rx, ry, lw):
        if amount <= 0.02:
            return
        for sx in (-0.38, 0.36):
            x = cx + 14 + sx * rx
            ctx.new_path()
            ctx.move_to(x - 10, cy + ry * 0.12)
            ctx.curve_to(x - 14, cy + ry * 0.6, x + 14, cy + ry * 0.6, x + 10, cy + ry * 0.12)
            ctx.close_path()
            src(ctx, (0.45, 0.78, 1.0, 0.9 * amount))
            ctx.fill()
            for k in range(3):
                ph = (t * 2.2 + k / 3 + sx) % 1
                ell(ctx, x + (k - 1) * 18 * ph, cy + ry * (0.6 + ph * 1.1), 9, 13)
                src(ctx, (0.45, 0.78, 1.0, amount * (1 - ph)))
                ctx.fill()
    return f


def sweat(amount, t):
    def f(ctx, cx, cy, rx, ry, lw):
        if amount <= 0.02:
            return
        for k, (dx, dy) in enumerate(((-0.95, -0.35), (0.98, -0.2), (0.9, -0.6))):
            ph = (t * 1.6 + k * 0.37) % 1.0
            yy = cy + ry * dy + ph * 60
            ctx.new_path()
            ctx.move_to(cx + rx * dx, yy - 22)
            ctx.curve_to(cx + rx * dx + 14, yy, cx + rx * dx + 10, yy + 14, cx + rx * dx, yy + 14)
            ctx.curve_to(cx + rx * dx - 10, yy + 14, cx + rx * dx - 14, yy, cx + rx * dx, yy - 22)
            ctx.close_path()
            fs(ctx, (0.55, 0.85, 1.0, amount * (1 - ph * 0.6)), 3)
    return f


def blush(amount):
    def f(ctx, cx, cy, rx, ry, lw):
        for dx in (-0.48, 0.5):
            ell(ctx, cx + 14 + dx * rx, cy + 0.34 * ry, 0.22 * rx, 0.13 * ry)
            src(ctx, (0.95, 0.25, 0.25, 0.55 * amount))
            ctx.fill()
    return f


def combine(*fns):
    def f(*a):
        for fn in fns:
            if fn:
                fn(*a)
    return f


def cigarette(ctx):
    ctx.save()
    ctx.translate(40, 6)
    ctx.rotate(0.25)
    rrect(ctx, 0, -7, 70, 14, 5)
    fs(ctx, C('#ffffff'), 3)
    rrect(ctx, 0, -7, 20, 14, 4)
    src(ctx, C('#e8a15a'))
    ctx.fill()
    ell(ctx, 72, 0, 6, 6)
    src(ctx, C('#ff5a2a'))
    ctx.fill()
    ctx.restore()


def bubble(ctx, x, y, txt, tail_x, tail_y, k=1.0, size=46, col=(1, 1, 1)):
    """Sprechblase in Bildschirmkoordinaten (bleibt in der TikTok-Safe-Zone)."""
    if k <= 0.01:
        return
    font(ctx, size)
    while ctx.text_extents(txt).width + 60 > 820 and size > 30:
        size -= 2
        font(ctx, size)
    w = ctx.text_extents(txt).width + 60
    x = min(max(x, 125 + w / 2), W - 125 - w / 2)
    h = size + 44
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, k)
    poly(ctx, [(-24, h / 2 - 6), (24, h / 2 - 6), (tail_x - x, tail_y - y)])
    ctx.set_source_rgb(*col)
    ctx.fill_preserve()
    ctx.set_source_rgb(0.1, 0.1, 0.12)
    ctx.set_line_width(5)
    ctx.stroke()
    rrect(ctx, -w / 2, -h / 2, w, h, h / 2)
    ctx.set_source_rgb(*col)
    ctx.fill_preserve()
    ctx.stroke()
    poly(ctx, [(-22, h / 2 - 8), (22, h / 2 - 8), (0, h / 2 + 4)])
    ctx.set_source_rgb(*col)
    ctx.fill()
    ctext(ctx, txt, 0, 0, size, (0.1, 0.1, 0.12, 1))
    ctx.restore()


def saw(ctx, s=1.0):
    """Fuchsschwanz-Säge, Griff unten."""
    ctx.save()
    ctx.scale(s, s)
    pts = [(-26, -40), (26, -40), (36, -330), (-10, -330)]
    teeth = [(-26 - 0.0 * k, -40 - k * 29) for k in range(11)]
    ctx.new_path()
    ctx.move_to(26, -40)
    ctx.line_to(36, -330)
    ctx.line_to(-10, -330)
    for k in range(10, -1, -1):
        y = -40 - k * 29
        x = -10 - 16 * (330 + y) / 290 * 0 - (k % 1)
        ctx.line_to(-12 - 16 * (1 - (330 + y) / 290) * 0.5 - 14, y + 14)
        ctx.line_to(-12 - 16 * (1 - (330 + y) / 290) * 0.5, y)
    ctx.close_path()
    fs(ctx, C('#c9ced6'), 5)
    ctx.move_to(14, -70)
    ctx.line_to(22, -300)
    src(ctx, (1, 1, 1, 0.7))
    ctx.set_line_width(6)
    ctx.stroke()
    rrect(ctx, -40, -50, 90, 110, 30)
    fs(ctx, C('#b5651d'), 5)
    rrect(ctx, -16, -20, 42, 50, 16)
    src(ctx, C('#3a2210'))
    ctx.fill()
    ctx.restore()


def voucher(ctx):
    """Alter Gutschein in Omas Hand."""
    ctx.save()
    ctx.rotate(2.85)
    rrect(ctx, -20, -150, 190, 115, 12)
    fs(ctx, C('#ffe082'), 5)
    rrect(ctx, -8, -138, 166, 91, 8)
    src(ctx, C('#e53935'))
    ctx.set_line_width(4)
    ctx.stroke()
    ctext(ctx, 'GUTSCHEIN', 75, -112, 26, (0.55, 0.1, 0.1, 1))
    ctext(ctx, '2023', 75, -70, 36, (0.15, 0.1, 0.1, 1))
    ctx.restore()


def boeller_box(ctx, s=1.0):
    """Verdächtige Böllerkiste ohne Zulassung."""
    ctx.save()
    ctx.scale(s, s)
    rrect(ctx, -110, -90, 220, 180, 10)
    fs(ctx, C('#d32f2f'), 6)
    poly(ctx, [(-110, -90), (110, -90), (80, -120), (-80, -120)])
    fs(ctx, C('#b71c1c'), 6)
    ctext(ctx, 'XXL', 0, -35, 58, (1, 0.9, 0.2, 1), stroke=(0.1, 0.05, 0.05, 1), sw=6)
    ctext(ctx, 'KRACHER', 0, 35, 30, (1, 1, 1, 1))
    for k in range(3):
        rrect(ctx, -70 + k * 55, -150, 30, 50, 6)
        fs(ctx, C('#ffd23f'), 4)
    ctx.restore()


def crowd_pose(kind, lt, ph):
    """Hintergrund-Publikum."""
    if kind in ('cheer', 'cheer2', 'gutschein'):
        a = 150 + 15 * math.sin(lt * 14 + ph)
        return dict(expr='laugh', arm_f=(a, 20), arm_b=(a, 20), up=40 * abs(math.sin(lt * 7 + ph)))
    if kind == 'boo':
        return dict(expr='shout', arm_f=(70, 90), arm_b=(30, 60), up=0)
    if kind in ('oma',):
        return dict(expr='bored', arm_f=(20, 60), arm_b=(20, 60), up=0)
    if kind == 'intro':
        return dict(expr='shock', arm_f=(20, 60), arm_b=(20, 60), up=0)
    if kind in ('umtausch', 'saege', 'weint', 'arbeit', 'geld', 'kirche', 'polen'):
        return dict(expr='laugh' if ph > 2 else 'surprised', arm_f=(40 + 10 * math.sin(lt * 12 + ph), 80),
                    arm_b=(20, 60), up=0)
    if kind in ('ralf', 'kinderlos'):
        return dict(expr='laugh', arm_f=(40 + 10 * math.sin(lt * 12 + ph), 80), arm_b=(20, 60), up=0)
    if kind == 'split':
        return dict(expr='shock' if ph > 3 else 'laugh', arm_f=(160 if ph < 3 else 30, 20), arm_b=(20, 60), up=0)
    return dict(expr='calm', arm_f=(20, 60), arm_b=(20, 60), up=0)


def main_kw(who, kind, lt, t):
    """Pose der Hauptfiguren. up = wie weit aufgestanden (0 sitzt, 1 steht)."""
    jump = abs(math.sin(lt * 9 + len(who)))
    shake = math.sin(lt * 30)
    wave = math.sin(lt * 16 + len(who))
    a_in = min(1, lt / 0.2)
    d = dict(expr='calm', arm_f=(20, 60), arm_b=(20, 60), up=0.0, look=(0, 0.2), lean=0)
    if kind == 'cheer':
        d.update(expr='laugh', arm_f=(155 + 14 * wave, 25), arm_b=(150 + 14 * wave, 25),
                 up=a_in * (0.7 + 0.35 * jump), head_extra=blush(1))
        if who == 'kevin':
            d.update(expr='shout')
        if who == 'ralf':
            d.update(expr='grin', mouth_item=None)
    elif kind == 'cheer2':
        d.update(expr='grin', arm_f=(150 + 18 * wave, 30), arm_b=(25, 60), up=a_in * (0.5 + 0.4 * jump))
        if who == 'kevin':
            d.update(expr='laugh', arm_f=(160, 20), arm_b=(160, 20), up=1.05 + 0.2 * jump, head_extra=blush(1))
    elif kind == 'boo':
        d.update(expr='shout', arm_f=(145 + 16 * shake, 70), arm_b=(20, 60), up=a_in * 0.6,
                 head_extra=anger_mark(a_in))
        if who == 'tante':
            d.update(arm_f=(130 + 40 * min(1, lt / 0.3), 30), hand_f='open')   # wirft Popcorn
    elif kind == 'ralf':
        if who == 'ralf':
            d.update(expr='panic', arm_f=(165 + 8 * shake, 40), arm_b=(165 - 8 * shake, 40), up=a_in * 0.7,
                     head_extra=tears(a_in, t), lean=-4)
        elif who == 'oma':
            d.update(expr='smug', look=(0.9, 0.0), arm_f=(60, 90))
        else:
            d.update(expr='laugh', look=(0.9 if who == 'kevin' else 0.9, 0), arm_f=(40, 100), arm_b=(30, 90),
                     up=0.15 * jump)
    elif kind == 'oma':
        if who == 'oma':
            d.update(expr='shout', arm_f=(150 + 14 * shake, 70), arm_b=(20, 60), up=a_in, lean=6,
                     head_extra=combine(anger_mark(a_in), blush(1)))
        else:
            d.update(expr='bored', look=(-0.9, 0.0), arm_f=(20, 60))
    elif kind == 'kinderlos':
        if who == 'kevin':
            d.update(expr='panic', arm_f=(160, 50), arm_b=(160, 50), up=a_in * 0.5,
                     head_extra=sweat(1, t), look=(0, -0.2))
        elif who == 'oma':
            d.update(expr='smug', arm_f=(100, 5), hand_f='point', look=(0.9, 0), lean=6)
        else:
            d.update(expr='laugh', arm_f=(40, 100), arm_b=(30, 90), look=(-0.9, 0), up=0.15 * jump)
    elif kind == 'intro':
        d.update(expr='shock', look=(0, -0.6), lean=-3)
        if who == 'ralf':
            d.update(expr='nervous', look=(0.8, 0.2), head_extra=sweat(1, t), **({'mouth_item': None} if EPISODE == 2 else {}))
    elif kind == 'arbeit':
        if who == 'kevin':
            d.update(expr='panic', arm_f=(165 + 6 * shake, 35), arm_b=(165 - 6 * shake, 35), up=a_in * 0.6,
                     head_extra=sweat(1, t))
        elif who == 'oma':
            d.update(expr='smug', look=(0.9, 0), arm_f=(60, 90))
        elif who == 'tante':
            d.update(expr='laugh', look=(-0.9, 0), arm_f=(40, 100), arm_b=(30, 90), up=0.12 * jump)
        else:
            d.update(expr='grin', look=(-0.9, 0))
    elif kind == 'geld':
        if who == 'tante':
            d.update(expr='panic', arm_f=(160 + 6 * shake, 40), arm_b=(160 - 6 * shake, 40), up=a_in * 0.5,
                     head_extra=tears(a_in, t), look=(0, -0.3))
        elif who == 'kevin':
            d.update(expr='nervous', look=(0.9, 0), head_extra=sweat(0.7, t))
        elif who == 'oma':
            d.update(expr='bored', look=(0.9, 0))
        else:
            d.update(expr='shock', look=(-0.9, 0))
    elif kind == 'gutschein':
        if who == 'oma':
            d.update(expr='laugh', arm_f=(160 + 10 * wave, 15), arm_b=(150 + 10 * wave, 25), up=a_in * (0.8 + 0.3 * jump),
                     hold_f=voucher, head_extra=blush(1))
        elif who == 'kevin':
            d.update(expr='amazed', look=(-0.9, -0.3))
        else:
            d.update(expr='grin', look=(-0.9, -0.2), arm_f=(150 + 10 * wave, 30), up=0.3 * jump)
    elif kind == 'kirche':
        if who == 'oma':
            d.update(expr='smug', arm_f=(100, 5), hand_f='point', look=(0.9, 0), lean=6)
        elif who == 'kevin':
            d.update(expr='shock', look=(-0.9, 0), arm_f=(160, 50), arm_b=(160, 50), up=a_in * 0.4)
        elif who == 'tante':
            d.update(expr='laugh', look=(-0.9, 0), arm_f=(40, 100), arm_b=(30, 90), up=0.12 * jump)
        else:
            d.update(expr='bored', look=(-0.9, 0))
    elif kind == 'polen':
        if who == 'ralf':
            d.update(expr='nervous', look=(0.7 * math.sin(lt * 4), -0.8), arm_f=(15, 30), arm_b=(10, 20),
                     head_extra=sweat(1, t), **({'mouth_item': None} if EPISODE == 2 else {}))
        elif who == 'kevin':
            d.update(expr='smirk', look=(0.9, 0.1))
        elif who == 'oma':
            d.update(expr='shout', look=(0.9, 0), arm_f=(150 + 14 * shake, 70), up=a_in * 0.5,
                     head_extra=anger_mark(a_in))
        else:
            d.update(expr='shock', look=(0.9, 0.3), lean=-4)
    elif kind == 'umtausch':
        if who == 'oma':
            d.update(expr='shock', arm_f=(75, 115), arm_b=(165 - 6 * shake, 35), up=a_in * 0.6,
                     head_extra=sweat(1, t), lean=-3)
        elif who == 'kevin':
            d.update(expr='smirk', look=(-0.9, 0.1), arm_f=(30, 90))
        elif who == 'tante':
            d.update(expr='laugh', look=(-0.9, 0), arm_f=(40, 100), arm_b=(30, 90), up=0.12 * jump)
        else:
            d.update(expr='bored', look=(0.9, 0.1))
    elif kind == 'saege':
        if who == 'ralf':
            # Opa: unschuldig pfeifen, Blick zur Decke
            d.update(expr='nervous', look=(0.6 * math.sin(lt * 3), -0.9), arm_f=(15, 30), arm_b=(10, 20),
                     head_extra=sweat(min(1, lt / 0.4), t), mouth_item=None)
        elif who == 'kevin':
            d.update(expr='shock', look=(0.9, 0.2), lean=-4)
        elif who == 'oma':
            d.update(expr='smug', look=(0.9, 0.1), arm_f=(60, 90))
        else:
            d.update(expr='surprised', look=(0.9, 0.3) if lt < 0.9 else (-0.9, 0.0), face=1)
    elif kind == 'weint':
        if who == 'kevin':
            d.update(expr='panic', arm_f=(160 + 6 * shake, 40), arm_b=(160 - 6 * shake, 40), up=a_in * 0.4,
                     head_extra=tears(a_in, t), look=(0, -0.4))
        elif who == 'oma':
            d.update(expr='smug', look=(0.9, 0), arm_f=(60, 90))
        elif who == 'tante':
            d.update(expr='laugh', look=(-0.9, 0), arm_f=(40, 100), arm_b=(30, 90), up=0.12 * jump)
        else:
            d.update(expr='grin', look=(-0.9, 0))
    elif kind == 'split':
        if who == 'oma':
            d.update(expr='laugh', arm_f=(155 + 14 * wave, 25), arm_b=(150, 25), up=0.85 * a_in, head_extra=blush(1))
        elif who == 'tante':
            d.update(expr='panic', arm_f=(160, 20), arm_b=(160, 20), up=0.6 * a_in, lean=-6,
                     head_extra=tears(a_in, t))
        else:
            d.update(expr='nervous', arm_f=(165, 60), arm_b=(165, 60), up=0.0, look=(-0.6, -0.4),
                     head_extra=sweat(1, t))
    return d


def crowd_shot(ctx, t, ci, lt, cam_shake=0.0, kind=None):
    kind = kind or CARDS[ci]['react']
    # Hintergrund: Rückwand + Projektorfenster
    ctx.set_source_rgb(0.09, 0.06, 0.11)
    ctx.paint()
    cam = Cam(0, -520, 1.13)
    if cam_shake:
        cam = cam.shaken(cam_shake, t)
    ctx.save()
    cam.apply(ctx)
    # Wand
    ctx.rectangle(-900, -1500, 1800, 1200)
    lg = cairo.LinearGradient(0, -1500, 0, -300)
    lg.add_color_stop_rgb(0, 0.12, 0.08, 0.16)
    lg.add_color_stop_rgb(1, 0.2, 0.12, 0.22)
    ctx.set_source(lg)
    ctx.fill()
    # Projektorfenster + Strahl (zum Zuschauer)
    rrect(ctx, -60, -1180, 120, 70, 10)
    ctx.set_source_rgba(1, 1, 0.85, 0.95)
    ctx.fill()
    beam = cairo.RadialGradient(0, -1145, 20, 0, -1145, 900)
    beam.add_color_stop_rgba(0, 1, 1, 0.85, 0.22)
    beam.add_color_stop_rgba(1, 1, 1, 0.85, 0)
    poly(ctx, [(-50, -1145), (50, -1145), (700, -300), (-700, -300)])
    ctx.set_source(beam)
    ctx.fill()
    # Hintere Reihen
    for row in (0, 1):
        seat_row(ctx, -470 + row * 90 - 40, 0.6 + row * 0.12, n=7 + row)
        for cr in CROWD:
            if cr['row'] != row:
                continue
            p = crowd_pose(kind, lt, cr['ph'])
            up = p.pop('up')
            figure(ctx, cr['st'], cr['x'], cr['y'] + 260 * cr['s'] - up, cr['s'], blink=blink(t, cr['ph']), **p)
        ctx.rectangle(-900, -1500, 1800, 2000)
        ctx.set_source_rgba(0.08, 0.04, 0.12, 0.28)
        ctx.fill()
    seat_row(ctx, -300, 0.95, n=5, x0=-620, x1=620)
    # Hauptfiguren (sitzen: tief, stehen: hoch)
    for who, st, x, face in (('oma', OMA, -258, 1), ('kevin', KEV, -86, 1), ('tante', TANTE, 86, -1),
                             ('ralf', RALF, 258, -1)):
        d = main_kw(who, kind, lt, t)
        up = d.pop('up')
        face = d.pop('face', face)
        y = 290 - up * 280
        if who == 'ralf' and kind != 'ralf' and 'mouth_item' not in d:
            d['mouth_item'] = cigarette
        figure(ctx, st, x, y, 0.86, face=face, blink=blink(t, 0.3 * len(who)), **d)
        if who == 'ralf' and kind == 'ralf':
            # Kippe fällt aus dem Mund
            ctx.save()
            ctx.translate(x - 30, y - 560 + 900 * min(lt, 0.6) ** 2 * 2)
            ctx.rotate(lt * 8)
            cigarette(ctx)
            ctx.restore()
        if who == 'kevin' and kind == 'split':
            # Popcorn-Eimer als Helm
            ctx.save()
            ctx.translate(x, y - 655)
            ctx.rotate(math.pi)
            popcorn_bucket(ctx, 1.3)
            ctx.restore()
    if kind == 'polen':
        # Kiste lugt hinter Opa hervor und wird hektisch weggeschoben
        push = min(1, max(0, lt - 0.9) / 0.5)
        ctx.save()
        ctx.translate(172 + 40 * push, -150 + 320 * push * push)
        ctx.rotate(0.08 + 0.3 * push)
        boeller_box(ctx, 0.85)
        ctx.restore()
    if kind == 'intro' and EPISODE == 2:
        ctx.save()
        ctx.translate(372, 30)
        ctx.rotate(-0.06)
        saw(ctx, 1.15)
        ctx.restore()
    if kind == 'saege':
        # Säge rutscht Opa aus der Hand und fällt hinter die Sessel
        fall = max(0.0, lt - 0.45)
        ctx.save()
        ctx.translate(372 + 60 * fall, 30 + 1800 * fall * fall)
        ctx.rotate(-0.06 + 2.4 * min(fall, 0.5))
        saw(ctx, 1.15)
        ctx.restore()
    # Vordere Sessel-Reihe verdeckt die Beine
    seat_row(ctx, -40, 1.25, n=4, x0=-760, x1=760)
    # Effekte
    if kind in ('cheer', 'cheer2'):
        confetti(ctx, lt)
    if kind == 'cheer':
        popcorn_burst(ctx, 0, -650, lt, spread=1.4)
    if kind == 'boo':
        popcorn_burst(ctx, 330, -750, lt - 0.15, dirx=-0.2, spread=0.6, n=30)
    if kind == 'split' and lt > 0.35:
        bolt(ctx, -265, -470, 70, -470, t)
    ctx.restore()
    # Leinwandlicht auf den Gesichtern
    flick = 0.025 + 0.02 * math.sin(t * 23) * math.sin(t * 7)
    col = (0.4, 0.9, 0.5) if CARDS[ci]['good'] is True else (1.0, 0.35, 0.35) if CARDS[ci]['good'] is False else (0.75, 0.45, 1.0)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source_rgba(*col, flick + 0.05 * (kind in ('cheer', 'cheer2')) * abs(math.sin(t * 10)))
    ctx.fill()
    # Sprechblasen
    def pop(d0):
        return back_out(min(1, (lt - d0) / 0.2)) if lt > d0 else 0
    if kind == 'arbeit':
        bubble(ctx, 520, 600, 'Ich muss ARBEITEN?!', 430, 860, pop(0.35), 50)
    if kind == 'geld':
        bubble(ctx, 560, 600, 'Und mein Weihnachtsgeld?!', 650, 860, pop(0.35), 46)
    if kind == 'gutschein':
        bubble(ctx, 520, 600, 'Mein Gutschein von 2023 gilt noch!', 220, 820, pop(0.4), 40)
    if kind == 'kirche':
        bubble(ctx, 520, 600, 'Ich wohn neben der Kirche!', 220, 880, pop(0.35), 44)
    if kind == 'polen' and t < END_CARD:
        bubble(ctx, 600, 600, 'Die sind … äh … vom Weihnachtsmarkt!', 860, 860, pop(0.4), 44)
    if kind == 'umtausch':
        bubble(ctx, 520, 600, 'Ich hab den Bon weggeworfen!', 230, 900, pop(0.4), 42)
    if kind == 'saege':
        bubble(ctx, 600, 600, 'Ich hab nix gemacht …', 860, 860, pop(1.0), 44)
        if 0.75 < lt < 1.6:
            ctext(ctx, 'KLONK!', 840, 1500, 80, (1, 0.85, 0.2, 1), stroke=(0.1, 0.05, 0.05, 1), sw=10)
    if kind == 'weint':
        bubble(ctx, 520, 600, 'Erst ab dem 29.?!', 430, 860, pop(0.4), 50)
    if kind == 'oma':
        bubble(ctx, 520, 600, 'Wer schreibt noch Briefe?', 230, 860, pop(0.4), 44)
    if kind == 'ralf':
        bubble(ctx, 700, 600, 'MEINE KIPPEN!', 830, 830, pop(0.35), 50)
    if kind == 'kinderlos':
        bubble(ctx, 420, 600, "Dann such dir 'ne Frau!", 250, 850, pop(0.4), 42)
    if kind == 'split' and t < END_CARD:
        bubble(ctx, 640, 580, 'MEINE GLOBULI!', 640, 800, pop(0.5), 50)
    if kind == 'boo' and lt > 0.3 and t < END_CARD:
        ctext(ctx, 'BUUUH!', W / 2, 500, 110, (1, 0.3, 0.3, 1), stroke=(0.1, 0.05, 0.05, 1), sw=12)
    if kind in ('cheer', 'cheer2') and lt > 0.15:
        ctext(ctx, 'JAAAA!', W / 2, 500, 120, (1, 0.85, 0.2, 1), stroke=(0.15, 0.08, 0.02, 1), sw=12)


def intro_text(ctx, lt):
    k = back_out(min(1, lt / 0.25))
    ctx.save()
    ctx.translate(W / 2, 520)
    ctx.scale(k, k)
    l1, l2, l3 = ('10 Regeln für', 'WEIHNACHTEN', '& SILVESTER') if EPISODE == 2 else \
        ('7 Änderungen ab', '1. JANUAR', '2027')
    ctext(ctx, l1, 0, -110, 84, (1, 1, 1, 1), stroke=(0.06, 0.03, 0.08, 1), sw=14, maxw=820)
    ctext(ctx, l2, 0, 0, 112, (1, 0.84, 0.2, 1), stroke=(0.06, 0.03, 0.08, 1), sw=16, maxw=820)
    ctext(ctx, l3, 0, 115, 112, (1, 0.84, 0.2, 1), stroke=(0.06, 0.03, 0.08, 1), sw=16, maxw=820)
    ctx.restore()
    if lt > 0.6:
        k2 = back_out(min(1, (lt - 0.6) / 0.25))
        ctx.save()
        ctx.translate(W / 2, 800)
        ctx.scale(k2, k2)
        ctext(ctx, 'Opa bricht gleich zwei davon …' if EPISODE == 2 else 'Nr. 4 trifft Opa besonders hart …', 0, 0, 52, (1, 1, 1, 1), stroke=(0.06, 0.03, 0.08, 1), sw=10,
              maxw=820)
        ctx.restore()


def end_card(ctx, t, lt):
    k = back_out(min(1, lt / 0.3))
    ctx.save()
    ctx.translate(W / 2, 1010)
    ctx.scale(k, k)
    rrect(ctx, -410, -170, 820, 340, 40)
    ctx.set_source_rgba(0.08, 0.06, 0.12, 0.93)
    ctx.fill_preserve()
    ctx.set_source_rgba(1, 0.82, 0.2, 1)
    ctx.set_line_width(7)
    ctx.stroke()
    q1, q2 = ('Welche Nummer', 'war neu für dich?') if EPISODE == 2 else ('Was trifft', 'DICH am meisten?')
    ctext(ctx, q1, 0, -80, 70, (1, 1, 1, 1), maxw=740)
    ctext(ctx, q2, 0, 10, 70, (1, 0.82, 0.2, 1), maxw=740)
    ctext(ctx, f'Schreib die Zahl (1–{len(CARDS)}) in die Kommentare!', 0, 105, 38, (0.85, 0.85, 0.9, 1), maxw=740)
    ctx.restore()


def draw(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    kind, ci, lt = segment(t)
    if kind == 'intro':
        crowd_shot(ctx, t, 0, lt, 5 if lt < 0.3 else 0, kind='intro')
        intro_text(ctx, lt)
    elif kind == 'screen':
        screen_shot(ctx, t, ci, lt)
    else:
        shake = 6 if CARDS[ci]['react'] in ('cheer', 'split') and lt < 0.6 else 0
        crowd_shot(ctx, t, ci, lt, shake)
    if kind != 'intro':
        hook_pill(ctx, t)
    if t >= END_CARD:
        end_card(ctx, t, t - END_CARD)
    # Vignette
    vg = cairo.RadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1250)
    vg.add_color_stop_rgba(0, 0, 0, 0, 0)
    vg.add_color_stop_rgba(1, 0, 0, 0, 0.22)
    ctx.set_source(vg)
    ctx.paint()
    arr = np_view(surf)
    rgb = arr[:, :, [2, 1, 0]].astype(np.int16) + GRAIN[int(t * FPS) % len(GRAIN)] // 2
    return np.clip(rgb, 0, 255).astype(np.uint8)


def frame(j):
    # gezeichnet „on twos“ (15 fps), Ausgabe 30 fps
    return draw((j // 2) * 2 / FPS).tobytes()


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        from PIL import Image
        os.makedirs(os.path.join(BUILD, 'stills'), exist_ok=True)
        for a in sys.argv[2:]:
            Image.fromarray(draw(float(a))).save(os.path.join(BUILD, 'stills', f's_{a}.png'))
        sys.exit()
    N = int(END * FPS)
    wav = os.path.join(BUILD, 'audio.wav')
    import audio
    audio.build(wav, CARDS, SCREEN_DUR, END_CARD, END)
    out = os.path.join(BUILD, 'kino-teil2-weihnachten-silvester.mp4' if EPISODE == 2 else 'kino-gesetze-2027.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '19',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out],
                          stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(frame, range(N), chunksize=6):
            ff.stdin.write(b)
    ff.stdin.close()
    ff.wait()
    print(out)
