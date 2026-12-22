"""„Kino – 1927 vs. 2027“ (Teil 1), ca. 37 s, 1080x1920, im Stil der „Aus dem Kino“-Videos (src/kino2):
gleiche Familie (Oma, Kevin, Tante, Opa Ralf), gleiche Cartoon-Bibliothek, kein Sprecher – nur Texte und Sounds.
Oben läuft immer 1927 (sepia, Filmkorn, Kratzer, wackelig), unten 2027 (dunkel, Neon).

Aufruf: python3 render.py              -> kino-1927-vs-2027.mp4 (+ Variante ohne Effekt-Sounds)
        python3 render.py still 2 8    -> build/kino3/stills/
        python3 render.py ton          -> nur Ton neu mischen, Bild aus build/kino3/video.mp4
"""
import math
import os
import random
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from chars import (K2, OMA, KEV, TANTE, RALF, OMA27, KEV27, TANTE27, RALF27, HAT, HILDE, ALBERT,  # noqa: E402
                   bowler, combine, cairo, C, OUT, figure, fs, ell, rrect, poly, src, mix)
from zrender import back_out, blink, np_view, W, H, FPS  # noqa: E402
from cartoon import upright  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
BUILD = os.path.join(ROOT, 'build', 'kino3')
os.makedirs(BUILD, exist_ok=True)

ctext, bubble, seat_row, back_head = K2.ctext, K2.bubble, K2.seat_row, K2.back_head
sweat, tears, blush, cigarette, popcorn_bucket = K2.sweat, K2.tears, K2.blush, K2.cigarette, K2.popcorn_bucket

# ------------------------------------------------------------------ Layout (TikTok-Safe-Zone: x 108–972, y 230–1536)
TOP_H = 900          # 1927: y 0–900
BOT_Y = 920          # 2027: y 920–1920
TOP_CAP_Y = 800
BOT_CAP_Y = 1462

# ------------------------------------------------------------------ Ablauf (richtet sich nach Jans Stimme)
import json  # noqa: E402

CHAPTERS = [
    dict(key='ticket', title='DAS TICKET', ids=('t1', 't2'),
         top='10 Pfennig, ein Zettel aus Papier', bot='In die Kamera schauen. Fertig.'),
    dict(key='film', title='DER FILM', ids=('f1', 'f2'),
         top='Kein Ton, nur Schwarz-Weiß', bot='Du sitzt nicht vor dem Film. Du bist IM Film.'),
    dict(key='ton', title='DER TON', ids=('s1', 's2'),
         top='Ein Pianist spielt live daneben', bot='Sound nur für dich, ohne Kopfhörer'),
    dict(key='snacks', title='SNACKS', ids=('n1', 'n2'),
         top='Bonbons aus der Papiertüte', bot='Geschmack per App, die Drohne liefert'),
    dict(key='sitz', title='DER SITZ', ids=('b1', 'b2'),
         top='Harte Holzbank', bot='Der Sitz bewegt sich mit dem Film'),
]
VOICE = json.load(open(os.path.join(BUILD, 'voice.json')))
LEADIN = 0.25


def vst(sid):
    return VOICE['segs'][sid]['start']


def vwd(sid, word, occ=0):
    n = 0
    for w in VOICE['words']:
        if w['seg'] == sid and w['text'].lower().startswith(word.lower()):
            if n == occ:
                return w['start']
            n += 1
    raise KeyError((sid, word))


HOOK = vst('t1') - LEADIN
END_T = vst('e1') - LEADIN
END = VOICE['total'] + 1.4
for _i, _c in enumerate(CHAPTERS):
    x1, x2 = _c['ids']
    _c['t'] = vst(x1) - LEADIN
    _c['bi'] = vst(x2) - vst(x1)
for _i, _c in enumerate(CHAPTERS):
    _c['dur'] = (CHAPTERS[_i + 1]['t'] if _i + 1 < len(CHAPTERS) else END_T) - _c['t']
# Zeitverzerrung unten: echte Zeit seit Sprecher-Einsatz -> Animationszeit der Szene
_T2, _N2 = vst('t2'), vst('n2')
CHAPTERS[0]['warp'] = [(0, 0), (vwd('t2', 'Fertig') - _T2, 1.45)]
CHAPTERS[3]['warp'] = [(0, 0), (vwd('n2', 'App') - _N2, 0.45), (vwd('n2', 'Drohne') - _N2 + 0.2, 1.55),
                       (vwd('n2', 'liefert') - _N2 + 0.35, 2.05), (vwd('n2', 'zieht') - _N2, 2.2),
                       (vwd('n2', 'Rauchmelder') - _N2, 2.75), (vwd('n2', 'Roboter') - _N2 - 0.1, 3.0),
                       (vwd('n2', 'Erwischt') - _N2, 3.35)]
for _c in CHAPTERS:
    _c.setdefault('warp', [(0, 0)])
EV = dict(hook_opa=vwd('hook', 'pass'), q=vwd('e1', 'Wie'), comments=vwd('e1', "Schreib"),
          teil2=vst('e2'), opa=vwd('e2', 'Opa'), follow=vwd('e2', 'Folge'))


def warp(pts, x):
    """Stückweise linear, nach dem letzten Punkt Steigung 1."""
    if x <= pts[0][0]:
        return x - pts[0][0] + pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / max(1e-6, x1 - x0)
    return pts[-1][1] + x - pts[-1][0]


def unwarp(pts, y):
    return warp([(b, a) for a, b in pts], y)


def segment(t):
    if t < HOOK:
        return 'hook', None, t
    if t >= END_T:
        return 'end', None, t - END_T
    for c in CHAPTERS:
        if c['t'] <= t < c['t'] + c['dur']:
            return 'chapter', c, t - c['t']
    return 'end', None, t - END_T


def k_in(lt, d0, dur=0.22):
    return back_out(min(1, (lt - d0) / dur)) if lt > d0 else 0.0


def ss01(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def head_xy(st, x, y, s):
    return x, y + s * (-(st['thigh'] + st['shin'] - 6) - st['torso'] - st['neck'] - 0.82 * st['head_ry'])


# ------------------------------------------------------------------ Text-Helfer
def font(ctx, size, family='DejaVu Sans', italic=False, bold=True):
    ctx.select_font_face(family, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


def stext(ctx, s, x, y, size, col, family='DejaVu Sans', italic=False, maxw=None, stroke=None, sw=8):
    font(ctx, size, family, italic)
    ext = ctx.text_extents(s)
    if maxw and ext.width > maxw:
        size *= maxw / ext.width
        font(ctx, size, family, italic)
        ext = ctx.text_extents(s)
    ctx.move_to(x - ext.width / 2 - ext.x_bearing, y + size * 0.36)
    ctx.text_path(s)
    if stroke:
        src(ctx, stroke)
        ctx.set_line_width(sw)
        ctx.stroke_preserve()
    src(ctx, col)
    ctx.fill()


def wrap(ctx, s, size, maxw, family='DejaVu Sans', italic=False):
    font(ctx, size, family, italic)
    words, lines, cur = s.split(), [], ''
    for w in words:
        tt = (cur + ' ' + w).strip()
        if cur and ctx.text_extents(tt).width > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = tt
    lines.append(cur)
    return lines


def pil_to_surface(im):
    im = im.convert('RGBA')
    a = np.asarray(im).astype(np.float32)
    al = a[..., 3:4] / 255.0
    bgra = np.dstack([a[..., 2:3] * al, a[..., 1:2] * al, a[..., 0:1] * al, a[..., 3:4]]).astype(np.uint8)
    bgra = np.ascontiguousarray(bgra)
    surf = cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, im.width, im.height)
    return surf


_EMO = {}


def emoji(ctx, ch, x, y, size):
    if ch not in _EMO:
        f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
        im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor='mm')
        im = im.crop(im.getbbox())
        _EMO[ch] = pil_to_surface(im)
    s = _EMO[ch]
    k = size / max(s.get_width(), s.get_height())
    ctx.save()
    ctx.translate(x - s.get_width() * k / 2, y - s.get_height() * k / 2)
    ctx.scale(k, k)
    ctx.set_source_surface(s, 0, 0)
    ctx.paint()
    ctx.restore()


# ------------------------------------------------------------------ Neon-Helfer
def glow(ctx, col, w, core=True):
    """Aktuellen Pfad als Neonröhre zeichnen."""
    path = ctx.copy_path()
    for ww, a in ((w * 5, 0.06), (w * 3, 0.12), (w * 1.8, 0.3), (w, 1.0)):
        ctx.new_path()
        ctx.append_path(path)
        ctx.set_source_rgba(col[0], col[1], col[2], a)
        ctx.set_line_width(ww)
        ctx.stroke()
    if core:
        ctx.new_path()
        ctx.append_path(path)
        ctx.set_source_rgba(1, 1, 1, 0.8)
        ctx.set_line_width(max(1.5, w * 0.35))
        ctx.stroke()
    ctx.new_path()


CYAN = (0.2, 0.95, 1.0)
MAGENTA = (1.0, 0.25, 0.8)
LIME = (0.35, 1.0, 0.45)
NEONRED = (1.0, 0.25, 0.3)
YEL = (1, 0.84, 0.2, 1)
INK = (0.06, 0.03, 0.08, 1)


def neon_bg(ctx, t, grid=True, floor_y=1560):
    lg = cairo.LinearGradient(0, BOT_Y, 0, H)
    lg.add_color_stop_rgb(0, 0.03, 0.03, 0.10)
    lg.add_color_stop_rgb(0.6, 0.07, 0.03, 0.16)
    lg.add_color_stop_rgb(1, 0.02, 0.02, 0.06)
    ctx.rectangle(0, BOT_Y, W, H - BOT_Y)
    ctx.set_source(lg)
    ctx.fill()
    # Sterne/Partikel
    r = random.Random(7)
    for i in range(46):
        x = r.uniform(0, W)
        y = r.uniform(BOT_Y + 20, floor_y - 40)
        tw = 0.4 + 0.6 * abs(math.sin(t * r.uniform(1, 3) + i))
        ell(ctx, x, y, 2.2, 2.2)
        ctx.set_source_rgba(0.7, 0.9, 1, 0.5 * tw)
        ctx.fill()
    if grid:
        # perspektivisches Neon-Gitter am Boden
        vx, vy = W / 2, floor_y - 120
        ctx.save()
        ctx.rectangle(0, floor_y - 20, W, H - floor_y + 20)
        ctx.clip()
        for k in range(-9, 10):
            ctx.move_to(vx + k * 40, floor_y - 20)
            ctx.line_to(vx + k * 260, H)
            ctx.set_source_rgba(*MAGENTA, 0.35)
            ctx.set_line_width(2.5)
            ctx.stroke()
        ph = (t * 0.8) % 1
        for k in range(8):
            f = ((k + ph) / 8) ** 2
            y = floor_y - 20 + f * (H - floor_y + 20)
            ctx.move_to(0, y)
            ctx.line_to(W, y)
            ctx.set_source_rgba(*MAGENTA, 0.15 + 0.35 * f)
            ctx.set_line_width(2 + 2 * f)
            ctx.stroke()
        ctx.restore()
        ctx.move_to(0, floor_y - 20)
        ctx.line_to(W, floor_y - 20)
        glow(ctx, MAGENTA, 3)


def neon_seat_row(ctx, y, n=5, x0=40, x1=1040, h=260, col=MAGENTA):
    step = (x1 - x0) / n
    for k in range(n):
        cx = x0 + (k + 0.5) * step
        rrect(ctx, cx - step * 0.45, y, step * 0.9, h, 46)
        src(ctx, (0.09, 0.07, 0.16, 1))
        ctx.fill_preserve()
        glow(ctx, col, 3, core=False)
        rrect(ctx, cx - step * 0.33, y + 22, step * 0.66, 70, 26)
        src(ctx, (0.05, 0.04, 0.1, 1))
        ctx.fill_preserve()
        ctx.set_source_rgba(*col, 0.5)
        ctx.set_line_width(2)
        ctx.stroke()


def neon_light(ctx, col, a, y0=BOT_Y, y1=H):
    """Farbiger Raumlicht-Schimmer über den Figuren (wie das Leinwandlicht im Original)."""
    ctx.rectangle(0, y0, W, y1 - y0)
    ctx.set_source_rgba(col[0], col[1], col[2], a)
    ctx.fill()


# ------------------------------------------------------------------ 1927-Kulissen
WOOD = C('#8a5a33')
WOOD_D = C('#5e3a1e')


def old_wall(ctx, stripes=True):
    lg = cairo.LinearGradient(0, 0, 0, TOP_H)
    lg.add_color_stop_rgb(0, 0.30, 0.20, 0.14)
    lg.add_color_stop_rgb(1, 0.46, 0.31, 0.2)
    ctx.rectangle(0, 0, W, TOP_H)
    ctx.set_source(lg)
    ctx.fill()
    if stripes:
        for k in range(0, W, 60):
            ctx.rectangle(k, 0, 26, TOP_H)
            ctx.set_source_rgba(1, 0.9, 0.7, 0.06)
            ctx.fill()
        # Holzvertäfelung
        ctx.rectangle(0, 640, W, TOP_H - 640)
        src(ctx, WOOD_D)
        ctx.fill()
        for k in range(0, W, 120):
            rrect(ctx, k + 12, 660, 96, 200, 8)
            src(ctx, mix(WOOD_D, (0, 0, 0, 1), 0.2))
            ctx.set_line_width(5)
            ctx.stroke()


def old_hall(ctx, t, screen=(150, 250, 780, 430), curtains=True):
    ctx.set_source_rgb(0.12, 0.08, 0.06)
    ctx.rectangle(0, 0, W, TOP_H)
    ctx.fill()
    x, y, w, h = screen
    g = cairo.RadialGradient(x + w / 2, y + h / 2, 50, x + w / 2, y + h / 2, 700)
    g.add_color_stop_rgba(0, 1, 0.95, 0.85, 0.22)
    g.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, TOP_H)
    ctx.fill()
    rrect(ctx, x, y, w, h, 6)
    fl = 0.9 + 0.08 * math.sin(t * 37) * math.sin(t * 11)
    src(ctx, (0.93 * fl, 0.9 * fl, 0.84 * fl, 1))
    ctx.fill_preserve()
    src(ctx, OUT)
    ctx.set_line_width(8)
    ctx.stroke()
    if curtains:
        for side in (-1, 1):
            x0 = x - 110 if side < 0 else x + w - 10
            for k in range(5):
                ctx.rectangle(x0 + k * 24, y - 70, 25, h + 260)
                ctx.set_source_rgb(0.55 - 0.1 * (k % 2), 0.08, 0.1)
                ctx.fill()
        # Volant oben
        for k in range(14):
            ell(ctx, x - 100 + k * (w + 200) / 13, y - 70, 52, 34)
            src(ctx, C('#8e1b26'))
            ctx.fill()
        ctx.rectangle(x - 120, 0, w + 240, y - 70)
        src(ctx, C('#7a1520'))
        ctx.fill()


def old_seats(ctx, y, n=5, s=0.8):
    ctx.save()
    ctx.translate(W / 2, 0)
    seat_row(ctx, y, s, n=n, x0=-560, x1=560)
    ctx.restore()


# ------------------------------------------------------------------ Requisiten
@upright
def paper_ticket(ctx):
    ctx.save()
    ctx.translate(-8, -46)
    ctx.rotate(-0.15)
    rrect(ctx, -78, -42, 156, 84, 6)
    fs(ctx, C('#f1e6c8'), 5)
    for k in range(9):
        ell(ctx, -78 + 4, -34 + k * 8.5, 3, 3)
        src(ctx, C('#8a7a5a'))
        ctx.fill()
    stext(ctx, 'KINO', 6, -18, 22, (0.35, 0.18, 0.1, 1))
    stext(ctx, '10 Pf', 6, 14, 34, (0.6, 0.1, 0.1, 1))
    ctx.restore()


def ticket_free(ctx, x, y, rot=0.0, k=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(k, k)
    rrect(ctx, -78, -42, 156, 84, 6)
    fs(ctx, C('#f1e6c8'), 5)
    stext(ctx, 'KINO', 0, -18, 22, (0.35, 0.18, 0.1, 1))
    stext(ctx, '10 Pf', 0, 14, 34, (0.6, 0.1, 0.1, 1))
    ctx.restore()


@upright
def coin(ctx):
    ell(ctx, 0, -30, 22, 22)
    fs(ctx, C('#c9a14a'), 4)
    stext(ctx, '10', 0, -30, 18, (0.4, 0.28, 0.08, 1))


@upright
def candy_bag(ctx):
    ctx.save()
    ctx.translate(0, -80)
    poly(ctx, [(-52, -70), (52, -70), (64, 80), (-64, 80)])
    fs(ctx, C('#d8b98a'), 5)
    pts = [(-52 + k * 13, -70 - (12 if k % 2 else 0)) for k in range(9)]
    poly(ctx, pts + [(52, -60), (-52, -60)])
    fs(ctx, C('#cfae7c'), 4)
    stext(ctx, 'BON', 4, 0, 26, (0.45, 0.2, 0.12, 1))
    stext(ctx, 'BONS', 4, 32, 26, (0.45, 0.2, 0.12, 1))
    ctx.restore()


def candy(ctx, x, y, rot, col='#e8574a'):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    for sx in (-1, 1):
        poly(ctx, [(sx * 16, 0), (sx * 36, -14), (sx * 36, 14)])
        fs(ctx, C('#f4efe6'), 3)
    ell(ctx, 0, 0, 20, 15)
    fs(ctx, C(col), 3)
    ctx.move_to(-8, -10)
    ctx.line_to(4, 12)
    src(ctx, (1, 1, 1, 0.8))
    ctx.set_line_width(4)
    ctx.stroke()
    ctx.restore()


@upright
def phone(ctx):
    ctx.save()
    ctx.translate(0, -60)
    rrect(ctx, -36, -66, 72, 132, 12)
    fs(ctx, C('#1a1a22'), 5)
    rrect(ctx, -28, -56, 56, 110, 6)
    src(ctx, (0.1, 0.5, 0.6, 1))
    ctx.fill()
    emoji(ctx, '🍿', 0, -20, 30)
    rrect(ctx, -20, 14, 40, 18, 9)
    src(ctx, (0.35, 1, 0.5, 1))
    ctx.fill()
    ctx.restore()


def drone(ctx, x, y, t, s=1.0, tilt=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(tilt)
    ctx.scale(s, s)
    for sx in (-1, 1):
        ctx.move_to(sx * 40, 0)
        ctx.line_to(sx * 120, -26)
        src(ctx, OUT)
        ctx.set_line_width(16)
        ctx.stroke()
        ctx.move_to(sx * 40, 0)
        ctx.line_to(sx * 120, -26)
        src(ctx, C('#3a3f4c'))
        ctx.set_line_width(9)
        ctx.stroke()
        # Rotor (dreht: wechselnde Breite)
        rw = 70 + 20 * math.sin(t * 60 + sx)
        ell(ctx, sx * 120, -36, rw, 10)
        ctx.set_source_rgba(0.8, 0.95, 1, 0.45)
        ctx.fill()
        ell(ctx, sx * 120, -30, 9, 9)
        fs(ctx, C('#222630'), 4)
    rrect(ctx, -62, -26, 124, 52, 22)
    fs(ctx, C('#2c313d'), 6)
    rrect(ctx, -40, -12, 80, 18, 9)
    src(ctx, (0.05, 0.05, 0.08, 1))
    ctx.fill()
    for k, col in enumerate((CYAN, MAGENTA)):
        on = (int(t * 6) + k) % 2
        ell(ctx, -26 + k * 52, -3, 7, 7)
        ctx.set_source_rgba(*col, 1 if on else 0.35)
        ctx.fill()
    ell(ctx, 0, 30, 14, 10)
    fs(ctx, C('#111318'), 4)
    ctx.restore()


# ------------------------------------------------------------------ Opas Kippe: 1927 qualmt sie, 2027 Vape
def smoking_cig(t):
    """Zigarette mit aufsteigendem Rauch (Kopf-Koordinaten, -y = oben)."""
    def f(ctx):
        cigarette(ctx)
        tx, ty = 40 + 72 * math.cos(0.25), 6 + 72 * math.sin(0.25)
        ell(ctx, tx, ty, 9, 9)
        src(ctx, (1, 0.55, 0.2, 0.35 + 0.25 * abs(math.sin(t * 7))))
        ctx.fill()
        for i in range(7):
            p = (t * 0.45 + i / 7) % 1
            x = tx + 10 + 40 * p + 16 * math.sin(p * 9 + i)
            y = ty - 20 - 260 * p
            r = 10 + 30 * p
            ell(ctx, x, y, r, r * 0.85)
            ctx.set_source_rgba(0.92, 0.92, 0.95, 0.55 * (1 - p) * min(1, p * 6))
            ctx.fill()
    return f


def vape(t, forced=None, big=1.0):
    """E-Zigarette mit leuchtender LED und Dampfwolke alle ~2 s.
    forced: eigene Phase 0..1 für einen einzelnen Riesenzug (big = Größe der Wolke)."""
    def f(ctx):
        ctx.save()
        ctx.translate(36, 8)
        ctx.rotate(0.12)
        rrect(ctx, 0, -13, 110, 26, 10)
        fs(ctx, C('#2c3140'), 3)
        rrect(ctx, -6, -6, 14, 12, 4)
        fs(ctx, C('#111318'), 3)
        rrect(ctx, 30, -4, 40, 8, 4)
        src(ctx, (0.45, 0.5, 0.6, 1))
        ctx.fill()
        ph = (t % 2.0) / 2.0 if forced is None else forced
        pull = ph < 0.2
        ell(ctx, 98, 0, 6, 6)
        ctx.set_source_rgba(0.2, 0.95, 1.0, 1.0 if pull else 0.45)
        ctx.fill()
        if pull:
            ell(ctx, 98, 0, 14, 14)
            ctx.set_source_rgba(0.2, 0.95, 1.0, 0.3)
            ctx.fill()
        ctx.restore()
        # Dampf: dicke Wolke nach dem Zug
        q = (ph - 0.2) / 0.8
        if 0 < q < 1:
            for i in range(6):
                d = q * (0.7 + 0.15 * i)
                x = 20 + 220 * d * big + 20 * math.sin(i * 2.3)
                y = 10 - (120 * d + 25 * i * d) * big * 1.3
                r = (22 + 60 * d + 6 * i) * (1 + 0.6 * (big - 1))
                ell(ctx, x, y, r, r * 0.8)
                ctx.set_source_rgba(0.95, 0.97, 1.0, 0.8 * (1 - q) ** 0.7)
                ctx.fill_preserve()
                ctx.set_source_rgba(0.6, 0.9, 1.0, 0.35 * (1 - q))
                ctx.set_line_width(3)
                ctx.stroke()
    return f


# ------------------------------------------------------------------ Kapitel 1: Ticket
def top_ticket(ctx, t, lt):
    old_wall(ctx)
    # Hilde in der Kasse
    figure(ctx, HILDE, 770, 935, 0.74, face=-1, expr='grin' if lt > 0.6 else 'neutral', look=(-0.8, 0.2),
           blink=blink(t, 1.3), arm_f=(80 if 0.6 < lt < 1.4 else 20, 20), arm_b=(15, 30))
    # Kassenhäuschen (Fenster ausgespart)
    ctx.new_path()
    ctx.rectangle(560, 360, 420, 560)
    ctx.new_sub_path()
    ctx.move_to(650, 640)
    ctx.line_to(650, 500)
    ctx.arc(770, 500, 120, math.pi, 0)
    ctx.line_to(890, 640)
    ctx.close_path()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    src(ctx, WOOD)
    ctx.fill_preserve()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    src(ctx, OUT)
    ctx.set_line_width(7)
    ctx.stroke()
    for k in range(4):
        ctx.move_to(560, 700 + k * 50)
        ctx.line_to(980, 700 + k * 50)
        src(ctx, mix(WOOD, (0, 0, 0, 1), 0.25))
        ctx.set_line_width(3)
        ctx.stroke()
    rrect(ctx, 620, 628, 300, 26, 6)
    fs(ctx, WOOD_D, 6)
    rrect(ctx, 650, 300, 240, 70, 10)
    fs(ctx, C('#2a1a10'), 6)
    stext(ctx, 'KASSE', 770, 335, 44, (0.95, 0.85, 0.55, 1))
    rrect(ctx, 650, 690, 240, 64, 8)
    fs(ctx, C('#f1e6c8'), 5)
    stext(ctx, 'Eintritt 10 Pf', 770, 722, 30, (0.35, 0.15, 0.1, 1), maxw=210)
    # Opa (1927) kauft
    if lt < 0.75:
        kw = dict(arm_f=(92, 8), hold_f=coin, expr='neutral')
    elif lt < 1.5:
        kw = dict(arm_f=(85, 15), expr='surprised')
    else:
        kw = dict(arm_f=(150 + 8 * math.sin(lt * 9), 25), hold_f=paper_ticket, expr='grin')
    figure(ctx, RALF27, 300, 1015, 0.86, face=1, look=(0.9, -0.1), blink=blink(t, 0.4),
           arm_b=(15, 30), head_extra=HAT['ralf'], mouth_item=smoking_cig(t), **kw)
    # Münze fliegt rein, Ticket kommt raus
    if 0.55 < lt < 0.95:
        p = ss01((lt - 0.55) / 0.4)
        ell(ctx, 480 + 180 * p, 560 + 50 * p - 60 * math.sin(p * math.pi), 20, 20)
        fs(ctx, C('#c9a14a'), 4)
    if 0.9 < lt < 1.5:
        p = ss01((lt - 0.9) / 0.6)
        ticket_free(ctx, 700 - 200 * p, 605 - 20 * p, -0.1 * p, 0.8 + 0.2 * p)


def scan_brackets(ctx, cx, cy, r, col, k=1.0):
    for sx in (-1, 1):
        for sy in (-1, 1):
            ctx.move_to(cx + sx * r, cy + sy * (r - 50))
            ctx.line_to(cx + sx * r, cy + sy * r)
            ctx.line_to(cx + sx * (r - 50), cy + sy * r)
    glow(ctx, col, 5 * k)


def bot_ticket(ctx, t, lb):
    neon_bg(ctx, t)
    ok = lb > 1.45
    col = LIME if ok else CYAN
    # Scanner-Säule
    rrect(ctx, 790, 1250, 46, 400, 14)
    src(ctx, (0.12, 0.12, 0.2, 1))
    ctx.fill_preserve()
    glow(ctx, col, 2.5, core=False)
    rrect(ctx, 720, 1100, 190, 150, 18)
    src(ctx, (0.04, 0.06, 0.1, 1))
    ctx.fill_preserve()
    glow(ctx, col, 4)
    ell(ctx, 815, 1120, 8, 8)
    ctx.set_source_rgba(*col, 1)
    ctx.fill()
    if ok:
        stext(ctx, '✔', 815, 1170, 70, (*LIME, 1))
        stext(ctx, 'WILLKOMMEN', 815, 1225, 20, (*LIME, 1))
    else:
        # Gesichts-Icon
        ell(ctx, 815, 1172, 28, 34)
        ctx.set_source_rgba(*CYAN, 0.9)
        ctx.set_line_width(4)
        ctx.stroke()
        stext(ctx, 'SCAN …' if lb > 0 else 'BEREIT', 815, 1227, 20, (*CYAN, 1))
    # Lichtschranke
    for k in range(3):
        y = 1330 + k * 70
        ctx.move_to(836, y)
        ctx.line_to(1010, y)
        if ok:
            ctx.set_source_rgba(*LIME, 0.0 if lb > 1.9 else 0.6)
            ctx.set_line_width(3)
            ctx.stroke()
        else:
            glow(ctx, NEONRED, 2.5, core=False)
    # Kevin
    kx, ky, ks = 430, 1660, 0.86
    if ok:
        kw = dict(expr='grin', arm_f=(155 + 6 * math.sin(lb * 10), 25), hand_f='fist', head_extra=blush(1))
    elif lb > 0:
        kw = dict(expr='neutral', arm_f=(18, 30))
    else:
        kw = dict(expr='calm', arm_f=(18, 30))
    figure(ctx, KEV, kx, ky, ks, face=1, look=(0.9, -0.15), blink=0 if 0 < lb < 1.4 else blink(t, 0.7),
           arm_b=(14, 30), **kw)
    neon_light(ctx, col, 0.05)
    hx, hy = head_xy(KEV, kx, ky, ks)
    if lb > 0:
        scan_brackets(ctx, hx, hy, 130, col)
        if not ok:
            p = (lb * 1.5) % 1
            yy = hy - 110 + 220 * p
            ctx.move_to(hx - 125, yy)
            ctx.line_to(hx + 125, yy)
            glow(ctx, CYAN, 4)
            for i in range(-3, 4):
                for j in range(-3, 4):
                    ell(ctx, hx + i * 32 + 10, hy + j * 32, 3.5, 3.5)
                    ctx.set_source_rgba(*CYAN, 0.55)
                    ctx.fill()
        else:
            k = k_in(lb, 1.45, 0.25)
            ctx.save()
            ctx.translate(hx + 175, hy - 140)
            ctx.scale(k, k)
            ell(ctx, 0, 0, 52, 52)
            fs(ctx, C('#2fbf5a'), 6)
            stext(ctx, '✔', 0, 2, 64, (1, 1, 1, 1))
            ctx.restore()


# ------------------------------------------------------------------ Kapitel 2: Film
def top_film(ctx, t, lt):
    old_hall(ctx, t, screen=(150, 240, 780, 470))
    # Zwischentitel
    x, y, w, h = 190, 275, 700, 400
    rrect(ctx, x, y, w, h, 4)
    src(ctx, (0.05, 0.04, 0.04, 1))
    ctx.fill()
    for inset, lw in ((16, 4), (28, 2)):
        rrect(ctx, x + inset, y + inset, w - 2 * inset, h - 2 * inset, 10)
        src(ctx, (0.95, 0.93, 0.88, 1))
        ctx.set_line_width(lw)
        ctx.stroke()
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = x + w / 2 + sx * (w / 2 - 50), y + h / 2 + sy * (h / 2 - 50)
            ell(ctx, cx, cy, 9, 9)
            src(ctx, (0.95, 0.93, 0.88, 1))
            ctx.fill()
            ctx.arc(cx, cy, 20, 0, math.tau)
            ctx.set_line_width(2)
            ctx.stroke()
    k = k_in(lt, 0.15, 0.3)
    if k > 0:
        ctx.save()
        ctx.translate(x + w / 2, y + h / 2)
        ctx.scale(k, k)
        stext(ctx, 'Ich liebe dich!', 0, -10, 84, (0.97, 0.95, 0.9, 1), family='Liberation Serif', italic=True,
              maxw=600)
        ctx.move_to(-150, 70)
        ctx.curve_to(-60, 50, 60, 90, 150, 70)
        ctx.set_line_width(3)
        ctx.stroke()
        ctx.restore()
    # Familie von hinten (1927)
    bob = 4 * math.sin(t * 4)
    for xx, kind, sc in ((200, 'oma', 0.62), (420, 'kevin', 0.68), (660, 'tante', 0.66), (890, 'ralf', 0.68)):
        back_head(ctx, xx, 840 + (bob if kind in ('oma', 'tante') else -bob), sc, kind if kind != 'ralf' else 'x')
    # Hut-Silhouetten
    ctx.save()
    ctx.translate(890, 840 - bob)
    ctx.scale(0.68, 0.68)
    ell(ctx, 0, -100, 135, 24)
    src(ctx, (0.05, 0.04, 0.07, 1))
    ctx.fill()
    ell(ctx, 0, -140, 92, 66)
    ctx.fill()
    ctx.restore()
    # Oma seufzt: Herzchen
    for i in range(4):
        tt = lt - 0.9 - i * 0.35
        if tt > 0:
            hx = 200 + 30 * math.sin(tt * 5 + i)
            hy = 700 - tt * 160
            stext(ctx, '♥', hx, hy, 46, (0.85, 0.15, 0.2, max(0, 1 - tt / 1.6)))


def ring(ctx, cx, cy, rx, ry, rot, phase, col, front):
    """Lichtring um die Figur; front=True zeichnet nur die vordere Hälfte."""
    n = 60
    for i in range(n):
        a0 = i / n * math.tau + phase
        a1 = (i + 1) / n * math.tau + phase
        mid = (a0 + a1) / 2
        is_front = math.sin(mid) > 0
        if is_front != front:
            continue
        pts = []
        for a in (a0, a1):
            x, y = rx * math.cos(a), ry * math.sin(a)
            pts.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
        bright = 0.35 + 0.65 * (((i / n) * 3) % 1)
        ctx.move_to(*pts[0])
        ctx.line_to(*pts[1])
        ctx.set_source_rgba(*col, bright * (1 if front else 0.55))
        ctx.set_line_width(9 if front else 6)
        ctx.stroke()
        ctx.move_to(*pts[0])
        ctx.line_to(*pts[1])
        ctx.set_source_rgba(*col, 0.12)
        ctx.set_line_width(26)
        ctx.stroke()


def bot_film(ctx, t, lb):
    neon_bg(ctx, t, grid=lb < 0.3)
    on = ss01(lb / 0.6)
    # Warp-Streifen nach außen
    cx, cy = 540, 1250
    if on > 0:
        r = random.Random(3)
        for i in range(60):
            a = r.uniform(0, math.tau)
            sp = r.uniform(0.5, 1.4)
            d = ((lb * 0.9 * sp + r.random()) % 1)
            r0, r1 = 80 + d * 700, 80 + d * 700 + 60 * d * sp * on
            col = (CYAN, MAGENTA, (1, 0.85, 0.3))[i % 3]
            ctx.move_to(cx + math.cos(a) * r0, cy + math.sin(a) * r0 * 0.8)
            ctx.line_to(cx + math.cos(a) * r1, cy + math.sin(a) * r1 * 0.8)
            ctx.set_source_rgba(*col, 0.8 * on * d)
            ctx.set_line_width(4)
            ctx.stroke()
    spin = lb * (1.0 + 2.0 * on)
    rings = [(380, 80, -0.25, CYAN, 0), (340, 70, 0.3, MAGENTA, 2), (410, 95, 0.05, (1, 0.85, 0.3), 4)]
    for rx, ry, rot, col, ph in rings:
        ring(ctx, cx, cy + 30, rx * (0.6 + 0.4 * on), ry, rot, spin + ph, col, False)
    fly = 40 * on + 12 * math.sin(lb * 3) * on
    kx, ky, ks = 540, 1665 - fly, 0.86
    if lb > 0:
        kw = dict(expr='amazed', arm_f=(125 + 8 * math.sin(lb * 4), 20), arm_b=(125 + 8 * math.sin(lb * 4 + 1), 20),
                  look=(0.3 * math.sin(lb * 2), -0.4))
    else:
        kw = dict(expr='calm', arm_f=(18, 30), arm_b=(14, 30), look=(0, -0.3))
    figure(ctx, KEV, kx, ky, ks, face=1, blink=blink(t, 2.1), **kw)
    for rx, ry, rot, col, ph in rings:
        ring(ctx, cx, cy + 30, rx * (0.6 + 0.4 * on), ry, rot, spin + ph, col, True)
    neon_light(ctx, CYAN, 0.04)


# ------------------------------------------------------------------ Kapitel 3: Ton
NOTES = '♪♫♪♬♫♪'


def top_ton(ctx, t, lt):
    old_hall(ctx, t, screen=(115, 250, 400, 300), curtains=False)
    # Leinwand-Flimmern: kleines Herz im Film
    stext(ctx, '♥', 315, 400, 70, (0.3, 0.25, 0.2, 0.6))
    # Pianist Albert hinter dem Klavier
    play = lt > 0
    a1 = 78 + (10 * math.sin(lt * 18) if play else 0)
    a2 = 82 + (10 * math.sin(lt * 18 + 2) if play else 0)
    figure(ctx, ALBERT, 790, 925, 0.82, face=-1, expr='smug' if play else 'calm', look=(-0.6, 0.4),
           blink=blink(t, 0.9), arm_f=(a1, 18), arm_b=(a2, 18), head_tilt=4 * math.sin(lt * 6))
    # Klavier
    rrect(ctx, 500, 610, 520, 300, 14)
    fs(ctx, C('#4a2a16'), 7)
    rrect(ctx, 520, 590, 480, 44, 8)
    fs(ctx, C('#f4efe2'), 5)
    for k in range(1, 20):
        x = 520 + k * 480 / 20
        ctx.move_to(x, 592)
        ctx.line_to(x, 632)
        src(ctx, OUT)
        ctx.set_line_width(2)
        ctx.stroke()
    pressed = int(lt * 9) % 20 if play else -1
    for k in range(20):
        if k % 7 in (2, 6):
            continue
        x = 520 + (k + 0.7) * 480 / 20
        rrect(ctx, x - 6, 590, 12, 24, 2)
        src(ctx, OUT)
        ctx.fill()
    if pressed >= 0:
        for p in (pressed, (pressed + 7) % 20):
            rrect(ctx, 520 + p * 480 / 20 + 2, 594, 480 / 20 - 4, 36, 3)
            src(ctx, (0.85, 0.8, 0.6, 1))
            ctx.fill()
    for k in range(3):
        rrect(ctx, 545 + k * 155, 670, 125, 200, 10)
        src(ctx, mix(C('#4a2a16'), (0, 0, 0, 1), 0.25))
        ctx.set_line_width(5)
        ctx.stroke()
    # Noten fliegen
    if play:
        for i in range(10):
            tt = (lt * 0.8 + i / 10) % 1
            if lt < i * 0.12:
                continue
            x = 700 - 380 * tt + 40 * math.sin(tt * 8 + i)
            y = 600 - 380 * tt
            stext(ctx, NOTES[i % len(NOTES)], x, y, 64, (0.1, 0.07, 0.05, 1 - tt), stroke=(1, 0.95, 0.85, 1 - tt),
                  sw=6)
    # Kopf im Vordergrund (Opa mit Melone, wippt mit)
    wob = 10 * math.sin(lt * 9) if play else 0
    back_head(ctx, 230, 900 + abs(wob) * 0.5, 0.62, 'x')
    ctx.save()
    ctx.translate(230, 900 + abs(wob) * 0.5)
    ctx.rotate(math.radians(wob * 0.5))
    ctx.scale(0.62, 0.62)
    ell(ctx, 0, -100, 135, 24)
    src(ctx, (0.05, 0.04, 0.07, 1))
    ctx.fill()
    ell(ctx, 0, -140, 92, 66)
    ctx.fill()
    ctx.restore()


def bot_ton(ctx, t, lb):
    neon_bg(ctx, t)
    neon_seat_row(ctx, 1360, n=4, x0=300, x1=1080, h=300, col=CYAN)
    # Schall-Emitter an der Wand
    rrect(ctx, 150, 1040, 80, 300, 30)
    src(ctx, (0.08, 0.08, 0.16, 1))
    ctx.fill_preserve()
    glow(ctx, CYAN, 3, core=False)
    for k in range(3):
        pul = 0.5 + 0.5 * math.sin(t * 8 - k)
        ell(ctx, 190, 1110 + k * 80, 22, 22)
        ctx.set_source_rgba(*CYAN, 0.3 + 0.7 * pul * (lb > 0))
        ctx.fill()
    on = lb > 0
    groove = math.sin(lb * 11) if on else 0
    tx, ty, ts = 560, 1720, 0.84
    figure(ctx, TANTE, tx, ty, ts, face=-1, expr='laugh' if on else 'calm', look=(-0.4, 0),
           blink=blink(t, 0.5), arm_f=(40 + 25 * groove if on else 20, 80), arm_b=(20, 60),
           head_tilt=7 * groove, head_extra=blush(1) if on else None)
    ox, oy, os_ = 850, 1720, 0.78
    figure(ctx, OMA, ox, oy, os_, face=-1, expr='nervous' if on and lb > 0.6 else 'calm', look=(-0.9, 0),
           blink=blink(t, 1.7), arm_f=(20, 60), arm_b=(20, 60))
    neon_seat_row(ctx, 1500, n=4, x0=300, x1=1080, h=320, col=MAGENTA)
    neon_light(ctx, CYAN, 0.04)
    hx, hy = head_xy(TANTE, tx, ty, ts)
    ex, ey = hx + 18, hy + 6
    if on:
        sx, sy = 232, 1190
        dx, dy = ex - sx, ey - sy
        L = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        # Strahl
        ctx.move_to(sx, sy - 20)
        ctx.line_to(ex, ey - 6)
        ctx.line_to(ex, ey + 6)
        ctx.line_to(sx, sy + 20)
        ctx.close_path()
        ctx.set_source_rgba(*CYAN, 0.08)
        ctx.fill()
        for i in range(7):
            p = (lb * 1.4 + i / 7) % 1
            px, py = sx + dx * p, sy + dy * p
            r = 40 - 24 * p
            ctx.new_path()
            ctx.arc(px, py, r, ang - 0.9, ang + 0.9)
            ctx.set_source_rgba(*CYAN, 0.9 * math.sin(p * math.pi))
            ctx.set_line_width(5)
            ctx.stroke()
        # Musiknoten um die Tante
        for i in range(4):
            tt = (lb * 0.9 + i / 4) % 1
            stext(ctx, '♪♫'[i % 2], hx - 130 + i * 70, hy - 150 - tt * 80, 40,
                  (*((CYAN, MAGENTA)[i % 2]), 1 - tt))
        # „nur für dich“: Kopfhörer durchgestrichen
        k = k_in(lb, 0.5)
        if k > 0:
            ctx.save()
            ctx.translate(hx - 190, hy - 60)
            ctx.scale(k, k)
            emoji(ctx, '🎧', 0, 0, 74)
            ctx.move_to(-42, 42)
            ctx.line_to(42, -42)
            src(ctx, (1, 0.25, 0.3, 1))
            ctx.set_line_width(10)
            ctx.stroke()
            ctx.restore()
        # Oma hört nichts
        bubble(ctx, 800, 1010, 'Ich hör nix!', 850, 1090, k_in(lb, 0.9), 40)


# ------------------------------------------------------------------ Kapitel 4: Snacks
CANDY_COLS = ['#e8574a', '#f2b632', '#5aa0e8', '#53c27a']


def top_snacks(ctx, t, lt):
    old_hall(ctx, t, screen=(150, 240, 780, 300))
    old_seats(ctx, 600, n=5, s=0.62)
    ox, oy, s = 330, 1020, 0.86
    kx = 720
    figure(ctx, OMA27, ox, oy, s, face=1, expr='grin', look=(0.9, 0), blink=blink(t, 0.4),
           arm_f=(70 + 6 * math.sin(lt * 5), 40), hold_f=candy_bag, head_extra=HAT['oma'])
    chew = lt > 0.9
    figure(ctx, KEV27, kx, oy, s, face=-1, expr='chew' if chew and int(lt * 6) % 2 else ('grin' if chew else 'neutral'),
           look=(-0.9, 0.1), blink=blink(t, 1.1), arm_f=(30, 70), head_extra=HAT['kevin'],
           mouth=0.4 if chew and int(lt * 6) % 2 else 0)
    # Bonbons hüpfen aus der Tüte zu Kevin
    hx, hy = head_xy(KEV27, kx, oy, s)
    for i in range(5):
        tt = lt - 0.2 - i * 0.42
        if 0 < tt < 0.5:
            p = tt / 0.5
            bx, by = 480 + (hx - 480) * p, 600 + (hy + 50 - 600) * p - 180 * math.sin(p * math.pi)
            candy(ctx, bx, by, p * 8 + i, CANDY_COLS[i % 4])
    old_seats(ctx, 790, n=4, s=0.75)


def bot_snacks(ctx, t, lb):
    neon_bg(ctx, t)
    neon_seat_row(ctx, 1300, n=4, x0=60, x1=1020, h=260, col=CYAN)
    kx, ky, ks = 360, 1700, 0.86
    got = lb > 2.05
    CAUGHT = 3.3
    if lb > CAUGHT + 0.2:
        kw = dict(expr='laugh', arm_f=(100, 5), hand_f='point', look=(0.9, 0), head_extra=blush(1))
    elif got:
        kw = dict(expr='laugh', arm_f=(150 + 10 * math.sin(lb * 10), 25), hand_f='open', head_extra=blush(1))
    elif lb > 0:
        kw = dict(expr='grin' if lb < 1.0 else 'amazed', arm_f=(62, 95), hold_f=phone,
                  look=(0.3, 0.6) if lb < 1.0 else (0.6, -0.8))
    else:
        kw = dict(expr='calm', arm_f=(62, 95), hold_f=phone, look=(0.3, 0.6))
    figure(ctx, KEV, kx, ky, ks, face=1, blink=blink(t, 1.6), arm_b=(18, 40), **kw)
    # Opa duckt sich vor der Drohne
    duck = ss01((lb - 1.0) / 0.3) * (1 - ss01((lb - 1.9) / 0.4))
    rx, ry = 780, 1700 + 15 * duck
    if lb < 2.2:
        okw = dict(expr='shock' if duck > 0.2 else 'calm', look=(0.3, -0.9) if duck else (-0.5, 0),
                   arm_f=(160 if duck > 0.2 else 20, 50), arm_b=(150 if duck > 0.2 else 20, 50),
                   lean=-6 * duck, mouth_item=vape(t), head_extra=sweat(duck, t))
    elif lb < CAUGHT:
        # Riesenzug
        okw = dict(expr='smirk', look=(-0.5, -0.3), arm_f=(20, 60), arm_b=(20, 60),
                   mouth_item=vape(t, forced=(lb - 2.2) / 1.3, big=2.4))
    else:
        # erwischt: Vape weg, unschuldig an die Decke gucken
        okw = dict(expr='nervous', look=(0.6 * math.sin((lb - CAUGHT) * 3), -0.9), arm_f=(15, 30),
                   arm_b=(-35, 70), head_extra=sweat(1, t))
    figure(ctx, RALF, rx, ry, 0.82, face=-1, blink=blink(t, 0.8), **okw)
    neon_seat_row(ctx, 1500, n=4, x0=60, x1=1020, h=320, col=MAGENTA)
    neon_light(ctx, MAGENTA, 0.04)
    # Holo-App über dem Handy
    hk = k_in(lb, 0.05, 0.3) * (1 - ss01((lb - 0.95) / 0.25))
    if hk > 0:
        ctx.save()
        ctx.translate(590, 1080)
        ctx.scale(hk, hk)
        rrect(ctx, -130, -90, 260, 180, 20)
        ctx.set_source_rgba(0.05, 0.15, 0.2, 0.85)
        ctx.fill_preserve()
        glow(ctx, CYAN, 3, core=False)
        stext(ctx, 'GESCHMACK', 0, -58, 22, (*CYAN, 1))
        for i, (nm, on) in enumerate((('Karamell', lb > 0.45), ('Chili', False), ('Trüffel', False))):
            y = -18 + i * 38
            rrect(ctx, -105, y - 15, 210, 30, 15)
            ctx.set_source_rgba(*((0.3, 1, 0.5) if on else (0.3, 0.4, 0.5)), 0.9 if on else 0.5)
            ctx.fill()
            stext(ctx, nm + (' ✔' if on else ''), 0, y, 20, (0.03, 0.05, 0.08, 1) if on else (0.9, 0.95, 1, 1))
        ctx.restore()
    # Drohne fliegt mit Popcorn rein
    if lb > 0.9:
        p = ss01((lb - 0.9) / 0.9)
        dx = 1250 - (1250 - 540) * p
        dy = 1065 + 14 * math.sin(lb * 6)
        drop = ss01((lb - 1.8) / 0.25)
        if lb > 2.4:
            dx -= (lb - 2.4) * 900
            dy -= (lb - 2.4) * 300
        bx, by = dx - 10, dy + 100 + 40 * drop
        if not got:
            ctx.move_to(dx, dy + 20)
            ctx.line_to(bx, by - 80)
            src(ctx, (0.7, 0.8, 0.9, 0.8))
            ctx.set_line_width(3)
            ctx.stroke()
            ctx.save()
            ctx.translate(bx, by)
            popcorn_bucket(ctx, 0.75)
            ctx.restore()
        drone(ctx, dx, dy, t, 0.9, tilt=-0.15 * (1 - p) + (0.25 if lb > 2.4 else 0))
    if got:
        hx, hy = head_xy(KEV, kx, ky, ks)
        ctx.save()
        ctx.translate(hx + 170, hy + 40)
        popcorn_bucket(ctx, 0.9)
        ctx.restore()
        K2.popcorn_burst(ctx, hx + 150, hy - 20, lb - 2.05, spread=0.5, n=24)
    # Rauchmelder + Robo-Platzanweiser
    if lb > 1.5:
        smoke_detector(ctx, 600, 960, t, lb > 2.75)
    if lb > 2.95:
        p = ss01((lb - 2.95) / 0.45)
        robo(ctx, 1220 - 335 * p, 1110 + 10 * math.sin(lb * 4), t, point=ss01((lb - 3.3) / 0.2))
        bubble(ctx, 620, 1060, 'Rauchen verboten!', 860, 1110, k_in(lb, 3.35), 44)


def smoke_detector(ctx, x, y, t, alarm):
    rrect(ctx, x - 34, y - 6, 68, 16, 6)
    fs(ctx, C('#d9dde6'), 4)
    ell(ctx, x, y + 14, 46, 18)
    fs(ctx, C('#eef1f6'), 4)
    on = alarm and int(t * 8) % 2 == 0
    ell(ctx, x, y + 16, 8, 8)
    ctx.set_source_rgba(1, 0.15, 0.2, 1 if on else 0.35)
    ctx.fill()
    if alarm:
        for k in range(3):
            p = (t * 2.5 + k / 3) % 1
            ell(ctx, x, y + 16, 30 + 110 * p, 12 + 50 * p)
            ctx.set_source_rgba(1, 0.2, 0.25, 0.7 * (1 - p))
            ctx.set_line_width(5)
            ctx.stroke()
        if on:
            ctx.rectangle(0, BOT_Y, W, H - BOT_Y)
            ctx.set_source_rgba(1, 0.1, 0.15, 0.07)
            ctx.fill()


def robo(ctx, x, y, t, point=1.0):
    """Robo-Platzanweiser (neue Figur): schwebende Kapsel mit Visier-Gesicht, zeigt auf den Täter."""
    ctx.save()
    ctx.translate(x, y)
    g = cairo.RadialGradient(0, 200, 5, 0, 200, 110)
    g.add_color_stop_rgba(0, *CYAN, 0.55)
    g.add_color_stop_rgba(1, *CYAN, 0)
    ctx.set_source(g)
    ell(ctx, 0, 200, 110, 30)
    ctx.fill()
    # Zeigearm (nach links zu Opa)
    ang = math.radians(-10 - 15 * point)
    ex, ey = -150 * math.cos(ang), 40 + 150 * math.sin(ang)
    for w, col in ((24, OUT), (14, C('#c9d2e0'))):
        ctx.move_to(-50, 50)
        ctx.line_to(ex, ey)
        src(ctx, col)
        ctx.set_line_width(w)
        ctx.stroke()
    ell(ctx, ex, ey, 20, 20)
    fs(ctx, C('#ffffff'), 5)
    ctx.move_to(ex - 10, ey)
    ctx.line_to(ex - 40, ey - 6)
    src(ctx, OUT)
    ctx.set_line_width(14)
    ctx.stroke()
    ctx.move_to(ex - 10, ey)
    ctx.line_to(ex - 40, ey - 6)
    src(ctx, C('#ffffff'))
    ctx.set_line_width(7)
    ctx.stroke()
    # Körper
    rrect(ctx, -70, -20, 140, 190, 60)
    fs(ctx, C('#f4f6fb'), 6)
    rrect(ctx, -40, 60, 80, 34, 10)
    src(ctx, C('#1b1f2b'))
    ctx.fill()
    stext(ctx, 'KINO', 0, 77, 22, (*CYAN, 1))
    # Kopf
    ell(ctx, 0, -70, 80, 66)
    fs(ctx, C('#f4f6fb'), 6)
    rrect(ctx, -60, -100, 120, 58, 26)
    src(ctx, C('#141824'))
    ctx.fill()
    for sx in (-1, 1):
        ell(ctx, sx * 26, -70, 13, 10)
        ctx.set_source_rgba(1, 0.3, 0.35, 1)
        ctx.fill()
        ctx.move_to(sx * 12, -88)
        ctx.line_to(sx * 42, -96)
        ctx.set_source_rgba(1, 0.3, 0.35, 1)
        ctx.set_line_width(5)
        ctx.stroke()
    ctx.move_to(0, -136)
    ctx.line_to(0, -170)
    src(ctx, OUT)
    ctx.set_line_width(6)
    ctx.stroke()
    on = int(t * 6) % 2 == 0
    ell(ctx, 0, -176, 12, 12)
    fs(ctx, (1, 0.2, 0.25, 1) if on else C('#7a1a22'), 4)
    ctx.restore()


# ------------------------------------------------------------------ Kapitel 5: Sitz
def top_sitz(ctx, t, lt):
    old_hall(ctx, t, screen=(150, 240, 780, 300))
    # Lehne
    for k in range(2):
        rrect(ctx, 120, 560 + k * 80, 840, 56, 8)
        fs(ctx, WOOD, 6)
    squirm = math.sin(lt * 9) if lt > 0.3 else 0
    ox = 420 + 18 * squirm
    figure(ctx, RALF27, ox, 1030, 0.86, face=1, expr='panic' if lt > 0.3 else 'calm', look=(0, -0.3),
           blink=blink(t, 0.4), arm_f=(40, 120) if lt > 0.3 else (20, 50), arm_b=(30, 100), lean=7 * squirm,
           head_extra=combine(HAT['ralf'], sweat(1 if lt > 0.3 else 0, t)), mouth_item=None)
    figure(ctx, TANTE27, 760, 1030, 0.82, face=-1, expr='laugh' if lt > 0.8 else 'calm', look=(-0.9, 0),
           blink=blink(t, 1.2), arm_f=(40, 100) if lt > 0.8 else (20, 60), arm_b=(30, 90),
           head_extra=HAT['tante'])
    # Sitzbrett + Bankbeine
    rrect(ctx, 120, 770, 840, 56, 8)
    fs(ctx, C('#9a6a3e'), 7)
    for k in range(3):
        ctx.move_to(150 + k * 30, 785 + k * 12)
        ctx.line_to(900 - k * 40, 785 + k * 12)
        src(ctx, mix(WOOD, (0, 0, 0, 1), 0.3))
        ctx.set_line_width(3)
        ctx.stroke()
    for x in (170, 880):
        rrect(ctx, x, 820, 40, 120, 6)
        fs(ctx, WOOD_D, 6)
    # AUA!
    k = k_in(lt, 0.45)
    if k > 0:
        ctx.save()
        ctx.translate(ox + 330, 330)
        ctx.scale(k, k)
        ctx.rotate(-0.12)
        stext(ctx, 'AUA!', 0, 0, 92, YEL, stroke=INK, sw=12)
        ctx.restore()
        for i in range(3):
            a = lt * 4 + i * 2.1
            stext(ctx, '✦', ox + 140 * math.cos(a), 440 + 40 * math.sin(a), 44, YEL, stroke=INK, sw=5)


def bot_sitz(ctx, t, lb):
    neon_bg(ctx, t)
    on = lb > 0
    ang = (math.radians(10) * math.sin(lb * 6) + math.radians(3) * math.sin(lb * 31)) * ss01(lb / 0.3) if on else 0
    lift = (25 * math.sin(lb * 4.5) * ss01(lb / 0.3)) if on else 0
    px, py = 540, 1500
    # Hydraulik
    for sx in (-1, 1):
        ctx.move_to(px + sx * 120, 1690)
        ctx.line_to(px + sx * 120 + 30 * math.sin(ang) * 8, py + 100 - lift + sx * 160 * math.sin(ang))
        src(ctx, OUT)
        ctx.set_line_width(26)
        ctx.stroke()
        ctx.move_to(px + sx * 120, 1690)
        ctx.line_to(px + sx * 120 + 30 * math.sin(ang) * 8, py + 100 - lift + sx * 160 * math.sin(ang))
        src(ctx, C('#8a93a6'))
        ctx.set_line_width(16)
        ctx.stroke()
    rrect(ctx, 300, 1680, 480, 40, 14)
    src(ctx, (0.1, 0.1, 0.18, 1))
    ctx.fill_preserve()
    glow(ctx, CYAN, 3, core=False)
    ctx.save()
    ctx.translate(px, py - lift)
    ctx.rotate(ang)
    ctx.translate(-px, -py)
    # Sitzschale
    rrect(ctx, 350, 1020, 380, 500, 110)
    src(ctx, (0.1, 0.07, 0.18, 1))
    ctx.fill_preserve()
    glow(ctx, MAGENTA, 4, core=False)
    rrect(ctx, 385, 1055, 310, 280, 90)
    src(ctx, (0.15, 0.1, 0.26, 1))
    ctx.fill()
    if on:
        kw = dict(expr='laugh' if int(lb * 2) % 2 == 0 else 'shout', arm_f=(158 + 10 * math.sin(lb * 12), 25),
                  arm_b=(150 + 10 * math.sin(lb * 12 + 1), 25), head_extra=blush(1), hand_f='open')
    else:
        kw = dict(expr='calm', arm_f=(30, 80), arm_b=(30, 80))
    figure(ctx, RALF, 540, 1665, 0.84, face=1, look=(0, -0.2), blink=blink(t, 0.8), **kw)
    # Sitzfläche + Armlehnen vorne
    rrect(ctx, 320, 1430, 440, 215, 40)
    src(ctx, (0.12, 0.08, 0.22, 1))
    ctx.fill_preserve()
    glow(ctx, MAGENTA, 4, core=False)
    for sx in (-1, 1):
        rrect(ctx, px + sx * 225 - 40, 1340, 80, 140, 30)
        src(ctx, (0.1, 0.07, 0.18, 1))
        ctx.fill_preserve()
        glow(ctx, CYAN, 3, core=False)
    ctx.restore()
    neon_light(ctx, MAGENTA, 0.05)
    if on:
        # Bewegungslinien
        for i in range(5):
            y = 1080 + i * 90
            ph = (lb * 3 + i * 0.3) % 1
            for sx in (-1, 1):
                x0 = px + sx * (280 + 40 * ph)
                ctx.move_to(x0, y)
                ctx.line_to(x0 + sx * 90, y + 14 * math.sin(ang * 10))
                ctx.set_source_rgba(1, 1, 1, 0.6 * (1 - ph))
                ctx.set_line_width(5)
                ctx.stroke()
        K2.popcorn_burst(ctx, px, 1150, (lb % 1.3), spread=0.9, n=22)
        if lb > 0.4:
            k = k_in(lb, 0.4)
            ctx.save()
            ctx.translate(800, 1050)
            ctx.scale(k, k)
            ctx.rotate(0.12)
            stext(ctx, 'WOOOH!', 0, 0, 76, (*CYAN, 1), stroke=INK, sw=12)
            ctx.restore()


# ------------------------------------------------------------------ Hook & Ende: Familie im Saal
def top_family(ctx, t, lt, expr='shock'):
    old_hall(ctx, t, screen=(220, 150, 640, 220))
    old_seats(ctx, 430, n=6, s=0.6)
    for st, who, x, face in ((OMA27, 'oma', 205, 1), (KEV27, 'kevin', 425, 1), (TANTE27, 'tante', 655, -1),
                             (RALF27, 'ralf', 875, -1)):
        e = expr if not isinstance(expr, dict) else expr[who]
        figure(ctx, st, x, 1000, 0.84, face=face, expr=e, look=(0, -0.5), blink=blink(t, 0.3 * len(who)),
               head_extra=HAT[who], arm_f=(20, 60), arm_b=(20, 60),
               mouth_item=smoking_cig(t) if who == 'ralf' else None)
    old_seats(ctx, 690, n=4, s=0.9)
    # Projektorstrahl kommt von vorne (wir sind die Leinwand)
    beam = cairo.RadialGradient(W / 2, 40, 10, W / 2, 40, 900)
    beam.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.18)
    beam.add_color_stop_rgba(1, 1, 0.95, 0.8, 0)
    poly(ctx, [(W / 2 - 30, 40), (W / 2 + 30, 40), (W, TOP_H), (0, TOP_H)])
    ctx.set_source(beam)
    ctx.fill()


def bot_family(ctx, t, lb, expr='amazed', fy=1690):
    neon_bg(ctx, t, grid=False)
    neon_seat_row(ctx, fy - 470, n=6, x0=20, x1=1060, h=240, col=CYAN)
    for st, who, x, face in ((OMA, 'oma', 200, 1), (KEV, 'kevin', 420, 1), (TANTE, 'tante', 660, -1),
                             (RALF, 'ralf', 880, -1)):
        e = expr if not isinstance(expr, dict) else expr[who]
        figure(ctx, st, x, fy, 0.84, face=face, expr=e, look=(0, -0.5), blink=blink(t, 0.4 * len(who)),
               arm_f=(20, 60), arm_b=(20, 60), mouth_item=None)
    neon_seat_row(ctx, fy - 230, n=4, x0=40, x1=1040, h=300, col=MAGENTA)
    neon_light(ctx, CYAN, 0.06)


# ------------------------------------------------------------------ Overlays
def year_badge(ctx, y, txt, old):
    if old:
        rrect(ctx, 130, y - 36, 190, 72, 10)
        src(ctx, (0.1, 0.07, 0.05, 0.9))
        ctx.fill_preserve()
        src(ctx, (0.95, 0.9, 0.78, 1))
        ctx.set_line_width(3)
        ctx.stroke()
        stext(ctx, txt, 225, y, 46, (0.95, 0.9, 0.78, 1), family='Liberation Serif')
    else:
        rrect(ctx, 130, y - 36, 190, 72, 36)
        src(ctx, (0.03, 0.03, 0.1, 0.85))
        ctx.fill_preserve()
        glow(ctx, CYAN, 3, core=False)
        stext(ctx, txt, 225, y, 44, (0.85, 1, 1, 1))


def top_caption(ctx, txt, k):
    """Stummfilm-Zwischentitel als Untertitel (wird mit dem Bild sepia)."""
    if k <= 0.01:
        return
    lines = wrap(ctx, txt, 46, 700, family='Liberation Serif', italic=True)
    h = 60 * len(lines) + 40
    ctx.save()
    ctx.translate(W / 2, TOP_CAP_Y)
    ctx.scale(k, k)
    rrect(ctx, -400, -h / 2, 800, h, 6)
    src(ctx, (0.05, 0.04, 0.03, 0.94))
    ctx.fill()
    rrect(ctx, -388, -h / 2 + 12, 776, h - 24, 4)
    src(ctx, (0.95, 0.93, 0.88, 1))
    ctx.set_line_width(2.5)
    ctx.stroke()
    for i, ln in enumerate(lines):
        stext(ctx, ln, 0, -h / 2 + 50 + i * 60, 46, (0.97, 0.95, 0.9, 1), family='Liberation Serif', italic=True,
              maxw=720)
    ctx.restore()


def bot_caption(ctx, txt, k):
    if k <= 0.01:
        return
    lines = wrap(ctx, txt, 48, 720)
    h = 64 * len(lines) + 36
    ctx.save()
    ctx.translate(W / 2, BOT_CAP_Y)
    ctx.scale(k, k)
    rrect(ctx, -410, -h / 2, 820, h, 30)
    src(ctx, (0.03, 0.03, 0.09, 0.9))
    ctx.fill_preserve()
    glow(ctx, CYAN, 3, core=False)
    for i, ln in enumerate(lines):
        if 'IM' in ln.split():
            # „IM“ hervorheben
            font(ctx, 48)
            pre, post = ln.split('IM', 1)
            wp, wi = ctx.text_extents(pre).x_advance, ctx.text_extents('IM').x_advance
            wt = ctx.text_extents(ln).x_advance
            x0 = -wt / 2
            y = -h / 2 + 50 + i * 64
            for part, col, dx in ((pre, (1, 1, 1, 1), 0), ('IM', YEL, wp), (post, (1, 1, 1, 1), wp + wi)):
                ctx.move_to(x0 + dx, y + 48 * 0.36)
                ctx.text_path(part)
                src(ctx, col)
                ctx.fill()
        else:
            stext(ctx, ln, 0, -h / 2 + 50 + i * 64, 48, (1, 1, 1, 1), maxw=760)
    ctx.restore()


def chapter_pill(ctx, txt, k=1.0):
    if k <= 0.01:
        return
    font(ctx, 40)
    w = ctx.text_extents(txt).width + 80
    ctx.save()
    ctx.translate(W / 2, (TOP_H + BOT_Y) / 2)
    ctx.scale(k, k)
    rrect(ctx, -w / 2, -40, w, 80, 40)
    src(ctx, (0.08, 0.06, 0.12, 0.95))
    ctx.fill_preserve()
    src(ctx, YEL)
    ctx.set_line_width(5)
    ctx.stroke()
    stext(ctx, txt, 0, 0, 40, (1, 1, 1, 1), maxw=760)
    ctx.restore()


def hook_text(ctx, lt):
    ctx.rectangle(0, 0, W, H)
    ctx.set_source_rgba(0, 0, 0, 0.35)
    ctx.fill()
    k = max(0.02, back_out(min(1, lt / 0.25)))
    ctx.save()
    ctx.translate(W / 2, 880)
    ctx.scale(k, k)
    ctext(ctx, 'So hat sich', 0, -190, 88, (1, 1, 1, 1), stroke=INK, sw=14, maxw=820)
    ctext(ctx, 'KINO', 0, -40, 190, YEL, stroke=INK, sw=20, maxw=820)
    ctext(ctx, 'in 100 Jahren', 0, 110, 88, (1, 1, 1, 1), stroke=INK, sw=14, maxw=820)
    ctext(ctx, 'verändert', 0, 215, 88, (1, 1, 1, 1), stroke=INK, sw=14, maxw=820)
    ctx.restore()
    k2 = k_in(lt, 0.7, 0.25)
    if k2 > 0:
        txt = '1927 vs. 2027  ·  Teil 1'
        font(ctx, 46)
        w = ctx.text_extents(txt).width + 80
        ctx.save()
        ctx.translate(W / 2, 1230)
        ctx.scale(k2, k2)
        rrect(ctx, -w / 2, -46, w, 92, 46)
        src(ctx, (0.08, 0.06, 0.12, 0.92))
        ctx.fill()
        ctext(ctx, txt, 0, 0, 46, (1, 1, 1, 1), maxw=780)
        ctx.restore()
    k3 = k_in(lt, EV['hook_opa'], 0.25)
    if k3 > 0:
        ctx.save()
        ctx.translate(W / 2, 1350)
        ctx.scale(k3, k3)
        ctx.rotate(-0.03)
        rrect(ctx, -390, -50, 780, 100, 50)
        src(ctx, C('#fe2c55'))
        ctx.fill()
        ctext(ctx, 'Achte bei den Snacks auf Opa!', 30, 0, 42, (1, 1, 1, 1), maxw=640)
        emoji(ctx, '👀', -330, 0, 64)
        ctx.restore()


def opa_silhouette(t, shake=0.0):
    """Opa als Schattenriss mit Neon-Rand (Teaser für Teil 2)."""
    sw, sh = 520, 760
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw, sh)
    c2 = cairo.Context(surf)
    c2.set_line_join(cairo.LINE_JOIN_ROUND)
    figure(c2, RALF, sw / 2 + shake, sh - 10, 0.78, face=1, expr='panic', look=(0, -0.6),
           arm_f=(165, 40), arm_b=(160, 40), head_extra=sweat(1, t))
    c2.set_operator(cairo.OPERATOR_ATOP)
    c2.set_source_rgba(0.35, 0.1, 0.6, 0.45)
    c2.paint()
    return surf


def end_text(ctx, t, lt):
    ctx.rectangle(0, 0, W, H)
    ctx.set_source_rgba(0, 0, 0, min(0.6, lt * 1.2))
    ctx.fill()
    tq, tc, t2, to, tf = EV['q'], EV['comments'], EV['teil2'], EV['opa'], EV['follow']
    # Frage mit Glitch
    k = k_in(t, tq - 0.05, 0.3)
    if k > 0:
        m = ss01((t - t2) / 0.35)
        y = 620 - 300 * m
        sc = k * (1 - 0.42 * m)
        ctx.save()
        ctx.translate(W / 2, y)
        ctx.scale(sc, sc)
        g = 10 * (1 if int(t * 15) % 5 == 0 else 0.25)
        for txt, yy, size, col in (('Wie sieht Kino', -80, 96, (1, 1, 1, 1)), ('2127 aus?', 50, 150, YEL)):
            ctext(ctx, txt, -g, yy, size, (*CYAN, 0.75), maxw=860)
            ctext(ctx, txt, g, yy, size, (*MAGENTA, 0.75), maxw=860)
            ctext(ctx, txt, 0, yy, size, col, stroke=INK, sw=16, maxw=860)
        ctx.restore()
    # Kommentar-Karte (fliegt beim Teil-2-Teaser raus)
    k2 = k_in(t, tc - 0.05, 0.3) * (1 - ss01((t - t2) / 0.25))
    if k2 > 0.01:
        ctx.save()
        ctx.translate(W / 2, 930)
        ctx.scale(k2, k2)
        rrect(ctx, -400, -110, 800, 220, 40)
        ctx.set_source_rgba(0.08, 0.06, 0.12, 0.94)
        ctx.fill_preserve()
        src(ctx, YEL)
        ctx.set_line_width(7)
        ctx.stroke()
        ctext(ctx, "Schreib's in die", -40, -38, 62, (1, 1, 1, 1), maxw=600)
        ctext(ctx, 'Kommentare!', -40, 42, 62, YEL, maxw=600)
        emoji(ctx, '👇', 310, 10 + 10 * math.sin(t * 8), 90)
        ctx.restore()
    # Teaser Teil 2
    k3 = k_in(t, t2 + 0.1, 0.35)
    if k3 > 0:
        ctx.save()
        ctx.translate(W / 2, 900)
        ctx.scale(k3, k3)
        pw, ph = 760, 560
        rrect(ctx, -pw / 2, -ph / 2, pw, ph, 30)
        src(ctx, (0.03, 0.02, 0.07, 0.97))
        ctx.fill_preserve()
        ctx.save()
        ctx.clip()
        r = random.Random(int(t * 15))
        for i in range(40):     # Bildrauschen
            yy = r.uniform(-ph / 2, ph / 2)
            ctx.rectangle(-pw / 2, yy, pw, r.uniform(1, 4))
            ctx.set_source_rgba(1, 1, 1, r.uniform(0.02, 0.08))
            ctx.fill()
        g = 14 * (1 if int(t * 12) % 4 == 0 else 0.3)
        for dx, col in ((-g, (*CYAN, 0.35)), (g, (*MAGENTA, 0.35)), (0, (0.6, 0.4, 1, 0.45))):
            ctext(ctx, '2127', dx, -10, 250, col, maxw=700)
        ctx.restore()
        rrect(ctx, -pw / 2, -ph / 2, pw, ph, 30)
        glow(ctx, MAGENTA, 4)
        # TEIL 2 Plakette
        rrect(ctx, -150, -ph / 2 - 45, 300, 90, 45)
        src(ctx, C('#fe2c55'))
        ctx.fill()
        ctext(ctx, 'TEIL 2', 0, -ph / 2, 54, (1, 1, 1, 1))
        # Opa als Schattenriss + Fragezeichen
        ko = k_in(t, to - 0.05, 0.3)
        if ko > 0:
            flick = 1 if int(t * 10) % 7 else 0.4
            sil = opa_silhouette(t, 6 * math.sin(t * 40))
            ctx.save()
            rrect(ctx, -pw / 2, -ph / 2, pw, ph, 30)
            ctx.clip()
            sc = 0.66 * ko
            ctx.translate(-120 - 260 * sc, ph / 2 - 90 - 760 * sc)
            ctx.scale(sc, sc)
            for ox, oy, col in ((-9, 0, CYAN), (9, 0, MAGENTA)):
                ctx.set_source_rgba(*col, 0.55 * flick)
                ctx.mask_surface(sil, ox, oy)
            ctx.set_source_surface(sil, 0, 0)
            ctx.paint_with_alpha(0.6 + 0.4 * flick)
            ctx.restore()
            for i, (qx, qy, qs) in enumerate(((150, -110, 150), (260, 20, 100), (80, 90, 80))):
                kk = k_in(t, to + 0.15 * i, 0.25)
                if kk > 0:
                    ctx.save()
                    ctx.translate(qx, qy + 8 * math.sin(t * 4 + i))
                    ctx.scale(kk, kk)
                    ctext(ctx, '?', 0, 0, qs, YEL, stroke=INK, sw=12)
                    ctx.restore()
        blinkon = int(t * 2.5) % 2 == 0
        ctext(ctx, 'kommt bald …', 0, ph / 2 - 50, 48, (1, 1, 1, 0.95 if blinkon else 0.55))
        ctx.restore()
    # Folgen
    k4 = k_in(t, tf - 0.05, 0.3)
    if k4 > 0:
        ctx.save()
        ctx.translate(W / 2, 1300)
        ctx.scale(k4, k4)
        ctext(ctx, 'Folge mir, bevor es alle tun.', 0, 0, 60, (1, 1, 1, 1), stroke=INK, sw=12, maxw=840)
        pk = 1 + 0.06 * math.sin(t * 9)
        ctx.translate(0, 120)
        ctx.scale(pk, pk)
        rrect(ctx, -160, -48, 320, 96, 48)
        src(ctx, C('#fe2c55'))
        ctx.fill()
        ctext(ctx, '+ Folgen', 0, 0, 48, (1, 1, 1, 1))
        ctx.restore()


# ------------------------------------------------------------------ 1927-Filmlook
YY, XX = np.mgrid[0:TOP_H, 0:W].astype(np.float32)
_v = np.sqrt(((XX - W / 2) / (W * 0.62)) ** 2 + ((YY - TOP_H / 2) / (TOP_H * 0.6)) ** 2)
VIG_TOP = np.clip(1.15 - 0.55 * _v ** 2, 0.25, 1.0)[..., None]
GRAIN_TOP = [np.random.RandomState(40 + i).normal(0, 7, size=(TOP_H // 2, W // 2)).astype(np.float32)
             for i in range(6)]
GRAIN_TOP = [np.kron(g, np.ones((2, 2), np.float32))[..., None] for g in GRAIN_TOP]


def old_film(arr, t, fi):
    """arr: BGRA-View (H, W, 4) -> obere Hälfte sepia, Korn, Kratzer, Flackern, Wackeln."""
    reg = arr[:TOP_H, :, :3].astype(np.float32)
    lum = reg[..., 0:1] * 0.114 + reg[..., 1:2] * 0.587 + reg[..., 2:3] * 0.299
    r = random.Random(fi * 13 + 5)
    flick = 0.93 + 0.1 * r.random()
    lum = (lum * 0.86 + 16) * flick
    lum = lum + GRAIN_TOP[fi % len(GRAIN_TOP)]
    lum = lum * VIG_TOP
    out = np.concatenate([lum * 0.68, lum * 0.92 + 4, lum * 1.08 + 12], axis=2)   # BGR
    # Kratzer
    for _ in range(r.randint(1, 3)):
        x = r.randint(40, W - 40)
        y0 = r.randint(0, TOP_H // 2)
        y1 = r.randint(y0 + 100, TOP_H)
        out[y0:y1, x:x + 2] = out[y0:y1, x:x + 2] * 0.5 + 120
    # Staub
    for _ in range(r.randint(0, 4)):
        x, y = r.randint(30, W - 30), r.randint(30, TOP_H - 30)
        rr = r.randint(2, 6)
        out[y - rr:y + rr, x - rr:x + rr] *= 0.35
    out = np.clip(out, 0, 255).astype(np.uint8)
    # Wackeln (Bildstand)
    dy = r.randint(-4, 4) + (r.choice([0] * 12 + [-12, 12]))
    dx = r.randint(-3, 3)
    out = np.roll(out, (dy, dx), axis=(0, 1))
    arr[:TOP_H, :, :3] = out


def neon_bloom(arr):
    reg = arr[BOT_Y:, :, :3]
    im = Image.fromarray(reg[..., ::-1])
    small = im.resize((W // 4, (H - BOT_Y) // 4), Image.BILINEAR)
    a = np.asarray(small).astype(np.float32)
    sat = a.max(axis=2) - a.min(axis=2)
    mask = np.clip((a.max(axis=2) - 150) / 105, 0, 1) * np.clip(sat / 120, 0.2, 1)
    b = Image.fromarray((a * mask[..., None]).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))
    b = np.asarray(b.resize(im.size, Image.BILINEAR)).astype(np.float32)[..., ::-1]
    out = reg.astype(np.float32)
    out = 255 - (255 - out) * (255 - b * 0.9) / 255
    arr[BOT_Y:, :, :3] = np.clip(out, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ Frame
TOP_FN = dict(ticket=top_ticket, film=top_film, ton=top_ton, snacks=top_snacks, sitz=top_sitz)
BOT_FN = dict(ticket=bot_ticket, film=bot_film, ton=bot_ton, snacks=bot_snacks, sitz=bot_sitz)


def draw(t, fi=None):
    fi = int(t * FPS) if fi is None else fi
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    kind, ch, lt = segment(t)
    # ---- oben: 1927
    ctx.save()
    ctx.rectangle(0, 0, W, TOP_H)
    ctx.clip()
    if kind == 'hook':
        top_family(ctx, t, lt, expr=dict(oma='shock', kevin='amazed', tante='surprised', ralf='shock'))
    elif kind == 'end':
        top_family(ctx, t, lt, expr=dict(oma='surprised', kevin='nervous', tante='amazed', ralf='glare'))
    else:
        TOP_FN[ch['key']](ctx, t, lt)
    if kind != 'hook':
        year_badge(ctx, 280, '1927', True)
    if kind == 'chapter':
        top_caption(ctx, ch['top'], k_in(lt, 0.1))
        if lt > ch['bi']:   # Aufmerksamkeit nach unten
            ctx.rectangle(0, 0, W, TOP_H)
            ctx.set_source_rgba(0, 0, 0, 0.28 * ss01((lt - ch['bi']) / 0.3))
            ctx.fill()
    ctx.restore()
    # ---- unten: 2027
    ctx.save()
    ctx.rectangle(0, BOT_Y, W, H - BOT_Y)
    ctx.clip()
    if kind == 'hook':
        bot_family(ctx, t, lt, expr=dict(oma='amazed', kevin='grin', tante='amazed', ralf='surprised'), fy=1790)
    elif kind == 'end':
        bot_family(ctx, t, lt, expr=dict(oma='nervous', kevin='amazed', tante='surprised', ralf='smirk'), fy=1830)
    else:
        lb = lt - ch['bi']
        BOT_FN[ch['key']](ctx, t, warp(ch['warp'], lb))
        bot_caption(ctx, ch['bot'], k_in(lb, 0.1))
        if lb < 0:
            ctx.rectangle(0, BOT_Y, W, H - BOT_Y)
            ctx.set_source_rgba(0, 0, 0, 0.5 * (1 - ss01((lb + 0.3) / 0.3)))
            ctx.fill()
    if kind != 'hook':
        year_badge(ctx, 990, '2027', False)
    ctx.restore()
    arr = np_view(surf)
    old_film(arr, t, fi)
    neon_bloom(arr)
    surf.mark_dirty()
    # ---- Trennlinie + Kapitel
    lg = cairo.LinearGradient(0, TOP_H, 0, BOT_Y)
    lg.add_color_stop_rgb(0, 0.35, 0.25, 0.15)
    lg.add_color_stop_rgb(1, 0.1, 0.05, 0.2)
    ctx.rectangle(0, TOP_H, W, BOT_Y - TOP_H)
    ctx.set_source(lg)
    ctx.fill()
    ctx.move_to(0, BOT_Y - 1)
    ctx.line_to(W, BOT_Y - 1)
    glow(ctx, MAGENTA, 2, core=False)
    if kind == 'chapter':
        i = CHAPTERS.index(ch)
        chapter_pill(ctx, f'{i + 1} / 5  ·  {ch["title"]}', k_in(lt, 0.0, 0.2))
    if kind == 'hook':
        hook_text(ctx, lt)
    if kind == 'end':
        end_text(ctx, t, lt)
    surf.flush()
    a = np_view(surf)
    return np.ascontiguousarray(a[:, :, [2, 1, 0]])


def frame(j):
    # Figuren „on twos“ (15 fps) wie in den anderen Kino-Videos
    tb = (j // 2) * 2 / FPS
    return draw(tb, j // 2).tobytes()


def mux(video_only, wav, out):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', video_only, '-i', wav, '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-ar', '48000', '-b:a', '192k',
                    '-shortest', '-movflags', '+faststart', out], check=True)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        os.makedirs(os.path.join(BUILD, 'stills'), exist_ok=True)
        for a in sys.argv[2:]:
            Image.fromarray(draw(float(a))).save(os.path.join(BUILD, 'stills', f's_{a}.png'))
        sys.exit()
    N = int(END * FPS)
    vid = os.path.join(BUILD, 'video.mp4')
    if sys.argv[1:] != ['ton']:
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                               '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '23',
                               '-pix_fmt', 'yuv420p', '-movflags', '+faststart', vid], stdin=subprocess.PIPE)
        with Pool(4) as p:
            for i, b in enumerate(p.imap(frame, range(N), chunksize=6)):
                ff.stdin.write(b)
                if i % 150 == 0:
                    print(f'frame {i}/{N}', flush=True)
        ff.stdin.close()
        ff.wait()
    import audio
    wav = os.path.join(BUILD, 'audio.wav')
    audio.build(wav, os.path.join(BUILD, 'voice.wav'), CHAPTERS, unwarp, HOOK, END_T, END, EV,
                whisper=(vwd('n2', 'Opa', 1), vwd('n2', 'Rauchmelder') - 0.15))
    mux(vid, wav, os.path.join(ROOT, 'kino-1927-vs-2027.mp4'))
    print('fertig: kino-1927-vs-2027.mp4')
