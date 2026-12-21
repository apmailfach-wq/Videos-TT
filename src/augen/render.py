"""Trend „Eye trend“ am Weihnachtstisch: Kevin bringt zum ersten Mal seine Freundin Lea mit.
Oma sagt nur mit den Augen: „Hilfe.“ / „Die ist süß.“ / „Die nervt.“ – am Ende Kevin: „Hilfe.“
Ohne Stimme: den Trend-Sound in TikTok drüberlegen.
Figuren/Stil aus src/kino (gleiche Familie).
Aufruf: python3 render.py              -> build/augen/augen-weihnachtstisch.mp4
        python3 render.py still 2 5 9  -> build/augen/stills/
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
sys.path.insert(0, os.path.join(HERE, '..', 'kino'))
import cairo  # noqa: E402
from cartoon import C, figure, person_style, fs, ell, rrect, poly, src  # noqa: E402
from zrender import Cam, eo, back_out, blink, np_view, GRAIN, W, H, FPS  # noqa: E402
from render import KEV, OMA, RALF, TANTE, ctext, font, bubble, sweat, blush, combine, cigarette, anger_mark  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
BUILD = os.path.join(ROOT, 'build', 'augen')
os.makedirs(BUILD, exist_ok=True)

LEA = person_style(31, hair_style='bob', hair=C('#8a5530'), lashes=True, top=C('#8bc34a'), top_kind='tshirt',
                   bottom=C('#2d3548'), skin=C('#f5cfb0'), detail=2, head_rx=90, head_ry=98,
                   eye_scale=0.95, torso=190, shoulder_w=70)

# Sitzplätze am Tisch (Welt-x, Blickrichtung, Skala)
SEAT_Y = 330
S = 0.85
POS = dict(lea=(-215, 1), kevin=(-50, 1), oma=(120, -1), ralf=(282, -1))
STYLE = dict(lea=LEA, kevin=KEV, oma=OMA, ralf=RALF)
LIFT = dict(oma=45)   # Oma sitzt auf einem Kissen, damit man sie gut sieht
WIDE = Cam(33, -190, 1.33)

# ------------------------------------------------------------------ Ablauf
VOICE = os.path.join(ROOT, 'assets', 'augen', 'voice')
# (dauer, art, daten) – Dauer der Sprech-Shots = Länge der ElevenLabs-Aufnahme + Luft
_PLAN = [
    (3.0, 'hook', dict(who='oma', beat='hook')),
    (5.6, 'wide', dict(say='Oma, Opa … das ist Lea!', who='kevin', beat='intro', voice='k1.mp3',
                       say2='Hallo! Freut mich voll!', who2='lea', voice2='l0.mp3', split=3.05)),
    (2.45, 'wide', dict(say='Ich esse übrigens vegan.', who='lea', beat='vegan', voice='l1.mp3')),
    (2.6, 'eyes', dict(who='oma', line='„Hilfe.“', beat='hilfe')),
    (3.4, 'wide', dict(say='Und Rauchen find ich echt voll eklig.', who='lea', beat='rauchen', voice='l2.mp3')),
    (2.8, 'eyes', dict(who='ralf', line='„Die bleibt nicht lang.“', beat='opa')),
    (3.1, 'wide', dict(say='Oma, ich helf dir nachher beim Abwasch!', who='lea', beat='abwasch', voice='l3.mp3')),
    (2.6, 'eyes', dict(who='oma', line='„Die ist süß.“', beat='suess')),
    (4.4, 'wide', dict(say='Mayo im Kartoffelsalat? Voll ungesund.', who='lea', beat='mayo', voice='l4.mp3')),
    (2.6, 'eyes', dict(who='oma', line='„Die nervt.“', beat='nervt')),
    (3.5, 'wide', dict(say='Kevin, wann ziehen wir zusammen?', who='lea', beat='zusammen', voice='l5.mp3')),
    (2.9, 'eyes', dict(who='kevin', line='„HILFE.“', beat='kevin')),
]
SHOTS = []
_t = 0.0
for _dur, _kind, _d in _PLAN:
    SHOTS.append((_t, _t + _dur, _kind, _d))
    _t += _dur
END_CARD = _t
END = _t + 3.4


def shot_at(t):
    for i, (a, b, kind, d) in enumerate(SHOTS):
        if a <= t < b:
            return i, kind, d, t - a
    a, b, kind, d = SHOTS[-1]
    return len(SHOTS) - 1, kind, d, t - a


def head_world(who):
    st = STYLE[who]
    x, face = POS[who]
    hy = -(st['thigh'] + st['shin'] - 6) - st['torso'] - st['neck'] - st['head_ry'] * 0.82
    return x + 14 * S * face, SEAT_Y + S * hy - LIFT.get(who, 0)


# ------------------------------------------------------------------ Kulisse
def heart(ctx, x, y, r, col):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(r / 20, r / 20)
    ctx.new_path()
    ctx.move_to(0, 14)
    ctx.curve_to(-26, -4, -14, -26, 0, -12)
    ctx.curve_to(14, -26, 26, -4, 0, 14)
    ctx.close_path()
    fs(ctx, col, 3)
    ctx.restore()


SNOW = [(random.Random(i).uniform(0, 1), random.Random(i + 50).uniform(0, 1), random.Random(i + 9).uniform(3, 7))
        for i in range(40)]


def room_old(ctx, t):
    # Tapete
    ctx.rectangle(-1200, -2200, 2400, 2600)
    lg = cairo.LinearGradient(0, -1600, 0, 0)
    lg.add_color_stop_rgb(0, 0.95, 0.86, 0.72)
    lg.add_color_stop_rgb(1, 0.88, 0.74, 0.58)
    ctx.set_source(lg)
    ctx.fill()
    for k in range(-12, 13):
        ctx.rectangle(k * 100, -2200, 34, 2600)
        ctx.set_source_rgba(1, 1, 1, 0.12)
        ctx.fill()
    # Fenster mit Schnee
    wx, wy, ww, wh = -400, -900, 330, 380
    rrect(ctx, wx - 18, wy - 18, ww + 36, wh + 36, 14)
    fs(ctx, C('#f6f1e8'), 6)
    ctx.rectangle(wx, wy, ww, wh)
    g = cairo.LinearGradient(0, wy, 0, wy + wh)
    g.add_color_stop_rgb(0, 0.1, 0.16, 0.36)
    g.add_color_stop_rgb(1, 0.25, 0.32, 0.55)
    ctx.set_source(g)
    ctx.fill()
    ctx.save()
    ctx.rectangle(wx, wy, ww, wh)
    ctx.clip()
    for fx, fy, r in SNOW:
        ell(ctx, wx + fx * ww + 12 * math.sin(t * 1.5 + fy * 9), wy + ((fy * wh + t * 60 * (r / 5)) % wh), r, r)
        src(ctx, (1, 1, 1, 0.9))
        ctx.fill()
    ctx.restore()
    ctx.rectangle(wx + ww / 2 - 6, wy, 12, wh)
    ctx.rectangle(wx, wy + wh / 2 - 6, ww, 12)
    src(ctx, C('#f6f1e8'))
    ctx.fill()
    # Girlande
    ctx.new_path()
    ctx.move_to(-1000, -1000)
    for k in range(9):
        x0 = -1000 + k * 250
        ctx.curve_to(x0 + 60, -900, x0 + 190, -900, x0 + 250, -1000)
    src(ctx, C('#2e7d32'))
    ctx.set_line_width(30)
    ctx.stroke()
    for k in range(18):
        x0 = -1000 + k * 125
        yy = -1000 + 75 * (k % 2)
        ell(ctx, x0, yy + 10, 16, 16)
        on = (int(t * 3) + k) % 3 != 0
        src(ctx, C(['#ffd23f', '#ff5a5a', '#3ad1ff'][k % 3]) if on else C('#7a6a5a'))
        ctx.fill()
    # Weihnachtsbaum rechts
    tx, ty = 430, -60
    rrect(ctx, tx - 30, ty - 40, 60, 120, 8)
    fs(ctx, C('#7a4a22'), 6)
    for k, (w, y0) in enumerate(((330, -40), (270, -270), (200, -480), (130, -660))):
        poly(ctx, [(tx - w, ty + y0), (tx + w, ty + y0), (tx, ty + y0 - 300)])
        fs(ctx, C('#2f8f46') if k % 2 == 0 else C('#2a8040'), 6)
    for k in range(14):
        r = random.Random(k)
        lvl = r.uniform(0.05, 0.95)
        bx = tx + r.uniform(-1, 1) * 280 * (1 - lvl * 0.85)
        by = ty - 60 - lvl * 820
        ell(ctx, bx, by, 22, 22)
        fs(ctx, C(['#e53935', '#ffd23f', '#3ad1ff', '#e36fa5'][k % 4]), 5)
    poly(ctx, [(tx + 52 * math.cos(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45),
                ty - 1000 - 52 * math.sin(math.pi / 2 + k * math.pi / 5) * (1 if k % 2 == 0 else 0.45))
               for k in range(10)])
    fs(ctx, C('#ffd23f'), 5)


def table_front_old(ctx, t, beat):
    # Tischplatte
    ctx.save()
    ctx.translate(0, 110)
    rrect(ctx, -900, -90, 1800, 80, 20)
    fs(ctx, C('#fbfbf6'), 6)
    ctx.rectangle(-900, -40, 1800, 1400)
    src(ctx, C('#c0392b'))
    ctx.fill()
    for k in range(-9, 10):
        ctx.rectangle(k * 100 - 4, -40, 8, 1400)
        src(ctx, (1, 1, 1, 0.12))
        ctx.fill()
    ctx.rectangle(-900, -40, 1800, 26)
    src(ctx, C('#ffd23f'))
    ctx.fill()
    # Gänsebraten (vor Oma)
    gx, gy = 30, -95
    ctx.save()
    ctx.translate(gx, gy)
    ctx.scale(0.72, 0.72)
    ctx.translate(-gx, -gy)
    ell(ctx, gx, gy + 20, 190, 46)
    fs(ctx, C('#ffffff'), 6)
    ell(ctx, gx, gy - 30, 140, 82)
    fs(ctx, C('#b9651f'), 6)
    ell(ctx, gx - 30, gy - 62, 60, 24)
    src(ctx, (1, 0.9, 0.6, 0.45))
    ctx.fill()
    for sx in (-1, 1):
        ctx.save()
        ctx.translate(gx + sx * 125, gy - 70)
        ctx.rotate(sx * 0.6)
        rrect(ctx, -14, -50, 28, 60, 12)
        fs(ctx, C('#b9651f'), 5)
        ell(ctx, 0, -58, 18, 14)
        fs(ctx, C('#ffffff'), 5)
        ctx.restore()
    ctx.restore()
    # Kartoffelsalat (vor Lea/Kevin)
    bx, by = -330, -90
    poly(ctx, [(bx - 110, by - 40), (bx + 110, by - 40), (bx + 80, by + 30), (bx - 80, by + 30)])
    fs(ctx, C('#6fa8dc'), 6)
    for k in range(9):
        r = random.Random(k + 3)
        ell(ctx, bx + r.uniform(-85, 85), by - 50 - r.uniform(0, 22), 22, 16)
        fs(ctx, C('#f4e19c'), 4)
    # Kerzen
    for cx in (-470, 520):
        rrect(ctx, cx - 18, -230, 36, 150, 8)
        fs(ctx, C('#fff3e0'), 5)
        fl = 1 + 0.12 * math.sin(t * 17 + cx)
        ell(ctx, cx, -262, 13, 26 * fl)
        src(ctx, C('#ffb300'))
        ctx.fill()
        ell(ctx, cx, -256, 6, 12 * fl)
        src(ctx, C('#fff8e1'))
        ctx.fill()
    # Teller
    for who in ('lea', 'kevin', 'ralf'):
        x = POS[who][0]
        if who == 'kevin':
            continue
        ell(ctx, x + (40 if who != 'ralf' else 0), -55, 90, 22)
        fs(ctx, C('#ffffff'), 5)
    # Lea: nur Salatblatt auf dem Teller
    ell(ctx, POS['lea'][0] + 40, -66, 34, 12, rot=0.2)
    fs(ctx, C('#7cb342'), 4)
    ctx.restore()


import scene_bg  # noqa: E402


def room(ctx, t):
    scene_bg.room(ctx, t)


def table_front(ctx, t, beat):
    scene_bg.table_front(ctx, t, beat, POS)


# ------------------------------------------------------------------ Posen
def pose(who, beat, lt, t):
    a_in = min(1, lt / 0.25)
    wave = math.sin(lt * 12)
    d = dict(expr='calm', arm_f=(25, 70), arm_b=(20, 60), look=(0, 0.1), up=0.0)
    talking = (lt * 7) % 2 < 1.3 and lt < 2.9
    if who == 'lea':
        d.update(expr='talk' if talking else 'grin', look=(0.9, 0))
        if beat == 'intro':
            if lt < 3.05:
                d.update(expr='grin', look=(0.9, 0), head_extra=blush(0.6))
            else:
                l2 = lt - 3.05
                d.update(expr='talk' if (l2 * 7) % 2 < 1.3 and l2 < 2.2 else 'grin', look=(0.9, 0),
                         arm_f=(150 + 18 * wave, 40), up=0.1)
        elif beat == 'rauchen':
            d.update(expr='talk' if talking else 'smug', look=(0.95, -0.1), arm_f=(100, 10), hand_f='point')
        elif beat == 'zusammen':
            d.update(expr='talk' if talking else 'grin', look=(0.9, 0), head_extra=blush(1), arm_f=(60, 110))
        if beat == 'hallo':
            d.update(expr='grin', arm_f=(150 + 18 * wave, 40), up=0.1)
            if lt > 0.4:
                d['expr'] = 'talk' if (lt * 7) % 2 < 1.3 else 'grin'
        elif beat == 'abwasch':
            d.update(arm_f=(70, 60))
        elif beat == 'mayo':
            d.update(expr='talk' if (lt * 7) % 2 < 1.3 else 'smug', arm_f=(95, 30), hand_f='point')
    elif who == 'kevin':
        d.update(expr='grin', look=(-0.9, 0), head_extra=blush(1))
        if beat == 'intro':
            d.update(expr='talk' if talking else 'grin', look=(0.9, 0) if lt < 3.05 else (-0.9, 0),
                     arm_b=(70, 20), up=0.1)
        if beat == 'rauchen':
            d.update(expr='nervous', look=(0.9, 0), head_extra=sweat(0.8, t))
        if beat == 'zusammen':
            d.update(expr='shock', look=(-0.9, 0), head_extra=sweat(1, t))
        if beat in ('vegan', 'mayo'):
            d.update(expr='nervous', look=(0.9, 0), head_extra=sweat(0.8, t), head_extra2=None)
        if beat == 'abwasch':
            d.update(expr='grin', look=(0.9, 0), head_extra=blush(1))
    elif who == 'oma':
        d.update(expr='grin', look=(0.9, 0), arm_f=(40, 90))
        if beat == 'vegan':
            d.update(expr='grin' if lt < 0.5 else 'nervous', look=(0.9, 0))
        elif beat == 'abwasch':
            d.update(expr='surprised' if lt < 0.6 else 'grin', look=(0.9, 0), head_extra=blush(1))
        elif beat == 'mayo':
            d.update(expr='bored' if lt > 0.5 else 'surprised', look=(0.9, 0))
        elif beat == 'zusammen':
            d.update(expr='shock', look=(0.9, 0))
        elif beat == 'intro':
            d.update(expr='grin', look=(0.9, 0), head_extra=blush(0.8))
    elif who == 'ralf':
        d.update(expr='calm', look=(0.9, 0.2), mouth_item=cigarette)
        if beat in ('vegan', 'mayo'):
            d.update(expr='bored', look=(0.9, 0.0))
        if beat == 'rauchen':
            d.update(expr='bored' if lt > 0.8 else 'surprised', look=(0.95, 0.0))
        if beat == 'zusammen':
            d.update(expr='shock', look=(0.9, 0.0))
    d.pop('head_extra2', None)
    return d


def gloom(amount):
    """Blaue Schock-Streifen auf der Stirn (Manga-Stil)."""
    def f(ctx, cx, cy, rx, ry, lw):
        if amount <= 0.02:
            return
        g = cairo.LinearGradient(0, cy - ry, 0, cy - ry * 0.2)
        g.add_color_stop_rgba(0, 0.25, 0.35, 0.85, 0.55 * amount)
        g.add_color_stop_rgba(1, 0.25, 0.35, 0.85, 0.0)
        ell(ctx, cx, cy - ry * 0.45, rx * 0.8, ry * 0.5)
        ctx.set_source(g)
        ctx.fill()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(5):
            x = cx - rx * 0.4 + k * rx * 0.2
            ctx.move_to(x, cy - ry * 0.78)
            ctx.line_to(x, cy - ry * (0.42 + 0.06 * (k % 2)))
        src(ctx, (0.2, 0.25, 0.7, 0.8 * amount))
        ctx.set_line_width(5)
        ctx.stroke()
    return f


def sparkle(amount, t):
    """Glitzer + Herzchen um den Kopf."""
    def f(ctx, cx, cy, rx, ry, lw):
        if amount <= 0.02:
            return
        for k, (ax, ay) in enumerate(((-1.15, -0.6), (1.1, -0.75), (-1.2, 0.2), (1.2, 0.1))):
            sc = amount * (0.7 + 0.3 * math.sin(t * 8 + k * 2))
            x, y = cx + ax * rx, cy + ay * ry
            heart(ctx, x, y, 22 * sc, (1, 0.3, 0.5, 1)) if k % 2 == 0 else None
            if k % 2:
                poly(ctx, [(x, y - 26 * sc), (x + 7 * sc, y - 7 * sc), (x + 26 * sc, y), (x + 7 * sc, y + 7 * sc),
                           (x, y + 26 * sc), (x - 7 * sc, y + 7 * sc), (x - 26 * sc, y), (x - 7 * sc, y - 7 * sc)])
                src(ctx, (1, 0.9, 0.3, 1))
                ctx.fill()
    return f


def _seq(lt, seq):
    lk = seq[0][1]
    for tt, v in seq:
        if lt >= tt:
            lk = v
    return lk


# Zeitpunkt des Kamera-Rucks pro Blick
PUNCH = dict(hook=0.05, hilfe=0.45, opa=0.55, nervt=1.25, kevin=0.35)


def eye_pose(who, beat, lt, t):
    """Nahaufnahme: nur die Augen sprechen."""
    d = dict(expr='neutral', look=(0, 0), blink=0.0, brow_extra=0.0)
    if beat == 'hilfe':
        # erst Schock-Starre, dann Augen springen panisch, Mund lächelt tapfer
        if lt < 0.45:
            d.update(expr='surprised', look=(0.9, 0), brow_extra=4)
        else:
            k = min(1, (lt - 0.45) / 0.3)
            lk = _seq(lt, [(0.45, (-0.9, 0)), (0.7, (0.9, 0)), (0.95, (-0.9, 0.2)), (1.2, (0.9, -0.1)),
                           (1.5, (-0.9, 0.3)), (1.8, (0, -0.3))])
            d.update(expr='nervous', look=lk, brow_extra=14,
                     head_extra=combine(sweat(k, t), gloom(k)))
    elif beat == 'suess':
        # Augen werden groß, dann schmilzt sie: Augen zu, rot, Herzchen
        k = min(1, lt / 0.4)
        if lt < 0.7:
            d.update(expr='amazed', look=(0.85, 0.1), brow_extra=6, head_extra=blush(k))
        else:
            d.update(expr='laugh', look=(0.85, 0.1), brow_extra=8, lean=4 * math.sin(lt * 4),
                     head_extra=combine(blush(1.0), sparkle(min(1, (lt - 0.7) / 0.3), t)))
    elif beat == 'nervt':
        # großes Augenrollen … dann Todesblick zu Kevin
        if lt < 0.3:
            d.update(expr='bored', look=(0.9, 0.0))
        elif lt < 1.25:
            a = (lt - 0.3) / 0.95 * math.pi * 1.4
            d.update(expr='bored', look=(0.9 * math.cos(a), -0.9 * abs(math.sin(a))), brow_extra=8)
        else:
            k = min(1, (lt - 1.25) / 0.2)
            d.update(expr='glare', look=(-0.9, 0.05), brow_extra=-6 * k, head_extra=anger_mark(k))
    elif beat == 'hook':
        lk = _seq(lt, [(0.0, (0.9, 0)), (0.35, (-0.9, 0)), (0.7, (0.9, 0)), (1.05, (-0.9, 0.2)), (1.45, (0.9, 0)),
                       (1.9, (0, -0.2)), (2.4, (0.9, 0.1))])
        squint = lt > 2.4
        d.update(expr='glare' if squint else 'surprised', look=lk, brow_extra=-4 if squint else 10,
                 head_extra=sweat(min(1, lt / 0.6), t) if not squint else None)
    elif beat == 'opa':
        if lt < 0.55:
            d.update(expr='shock', look=(0.95, 0.0), brow_extra=6, mouth_item=cigarette)
        else:
            k = eo(min(1, (lt - 0.55) / 0.25))
            pulse = 0.85 + 0.25 * abs(math.sin(lt * 9))
            tw = 0.06 * math.sin(lt * 70) if 1.2 < lt < 1.5 else 0.0   # Augenzucken
            d.update(expr='glare', look=(0.95 + tw, 0.05), brow_extra=-8 * k, mouth_item=cigarette,
                     head_extra=combine(anger_mark(k * pulse), blush(0.9 * k)))
    elif beat == 'kevin':
        if lt < 0.35:
            d.update(expr='surprised', look=(0.9, 0), brow_extra=6)
        else:
            k = min(1, (lt - 0.35) / 0.3)
            lk = _seq(lt, [(0.35, (-0.9, 0)), (0.6, (0.9, 0)), (0.85, (-0.9, 0.2)), (1.1, (0.9, 0)),
                           (1.35, (-0.9, 0)), (1.7, (0, -0.6))])
            d.update(expr='shock' if lt > 1.7 else 'nervous', look=lk, brow_extra=16,
                     head_extra=combine(sweat(1, t), gloom(k)))
    return d


# ------------------------------------------------------------------ Ton
def build_audio(path):
    import wave
    SR = 44100

    def load(f):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                             capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.float32).copy()

    a = np.zeros(int(SR * (END + 0.5)))

    def add(x, t0, g=1.0):
        i = int(t0 * SR)
        e = min(len(a), i + len(x))
        a[i:e] += g * x[:e - i]

    def tone(f, dur, vol, decay=6):
        tt = np.arange(int(SR * dur)) / SR
        return vol * np.sin(2 * np.pi * f * tt) * np.exp(-decay * tt) * np.minimum(1, tt * 200)

    rng = np.random.default_rng(5)
    tt = np.arange(len(a)) / SR
    # leises Wohnzimmer-Ambiente + Glöckchen-Loop
    a += 0.01 * np.convolve(rng.standard_normal(len(a)), np.ones(200) / 200, 'same')
    for k in range(int(END / 1.6)):
        add(tone(1568 if k % 2 else 1318, 0.6, 0.035, 5), k * 1.6 + 0.3)
    for t0, t1, kind, d in SHOTS:
        if d.get('voice'):
            add(load(os.path.join(VOICE, d['voice'])), t0 + 0.12, 1.0)
        if d.get('voice2'):
            add(load(os.path.join(VOICE, d['voice2'])), t0 + d['split'] + 0.05, 1.0)
        if kind in ('eyes', 'hook'):
            # Whoosh + dramatischer „Dun-dun“-Stich beim Zoom auf die Augen
            n = int(SR * 0.35)
            w = rng.standard_normal(n) * np.sin(np.linspace(0, np.pi, n)) * 0.18
            add(np.convolve(w, np.ones(30) / 30, 'same'), t0)
            add(tone(110, 0.9, 0.45, 3) + tone(55, 0.9, 0.35, 3), t0 + 0.2)
            if d['beat'] in ('hilfe', 'nervt', 'kevin'):
                add(tone(82, 0.6, 0.4, 5) + tone(41, 0.6, 0.3, 5), t0 + PUNCH[d['beat']])
            if d['beat'] == 'opa':
                add(tone(70, 0.7, 0.5, 4) + tone(35, 0.7, 0.4, 4), t0 + 0.55)
                n = int(SR * 1.6)
                ttn = np.arange(n) / SR
                hiss = rng.standard_normal(n) * 0.07 * np.minimum(1, ttn / 0.15) * np.exp(-ttn)
                hiss = hiss - np.convolve(hiss, np.ones(8) / 8, 'same')
                add(hiss + 0.05 * np.sin(2 * np.pi * (1900 + 300 * ttn) * ttn) * np.exp(-ttn * 1.5), t0 + 0.65)
            if d['beat'] == 'suess':
                for k in range(3):
                    add(tone(1760 + 220 * k, 0.4, 0.15, 8), t0 + 0.4 + k * 0.12)
    add(tone(1046, 0.8, 0.3, 4) + tone(1568, 0.8, 0.18, 4), END_CARD)
    a = np.tanh(a * 1.1) * 0.9
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((a * 32767).astype(np.int16).tobytes())


# ------------------------------------------------------------------ Szene
def scene(ctx, cam, t, beat, lt, close=None):
    ctx.save()
    cam.apply(ctx)
    room(ctx, t)
    for who in ('lea', 'kevin', 'oma', 'ralf'):
        x, face = POS[who]
        if close == who:
            d = eye_pose(who, beat, lt, t)
            d.setdefault('arm_f', (25, 70))
            d.setdefault('arm_b', (20, 60))
            up = 0
        else:
            d = pose(who, beat if close is None else 'calm', lt, t)
            up = d.pop('up')
            if close is not None:
                d.update(blink=blink(t, len(who)))
        d.setdefault('blink', blink(t, 0.4 * len(who)))
        figure(ctx, STYLE[who], x, SEAT_Y - up * 300 - LIFT.get(who, 0), S, face=face, **d)
    table_front(ctx, t, beat)
    ctx.restore()


def eyes_cam(who, lt, beat=None):
    hx, hy = head_world(who)
    z0, z1 = WIDE.z, 3.05
    k = eo(min(1, lt / 0.22))
    z = z0 + (z1 - z0) * k
    cx = WIDE.cx + (hx - WIDE.cx) * k
    cy = WIDE.cy + (hy + 70 - WIDE.cy) * k
    # leichtes Nachziehen (Handkamera)
    sh = 0.0
    tp = PUNCH.get(beat)
    if tp is not None and lt > tp:
        z *= 1 + 0.14 * eo(min(1, (lt - tp) / 0.12))
        sh = 7 * max(0, 1 - (lt - tp) / 0.4)
    return Cam(cx + 4 * math.sin(lt * 1.3) + sh * math.sin(lt * 90), cy + 3 * math.sin(lt * 1.7) + sh * math.cos(lt * 77),
               z * (1 + 0.025 * lt))


def ear_steam(ctx, cam, lt):
    hx, hy = head_world('ralf')
    rx = RALF['head_rx'] * S
    for side in (-1, 1):
        for k in range(5):
            if lt * 1.6 < k / 5:
                continue
            ph = (lt * 1.6 + k / 5) % 1
            wx = hx + side * (rx * 0.98 + ph * 38)
            wy = hy + 20 - ph * 75 + 6 * math.sin(ph * 9 + k)
            sx = W / 2 + (wx - cam.cx) * cam.z
            sy = H / 2 + (wy - cam.cy) * cam.z
            r = (14 + 30 * ph) * cam.z / 3
            a = 0.95 * (1 - ph ** 2)
            ell(ctx, sx, sy, r, r)
            src(ctx, (0.97, 0.97, 1, a))
            ctx.fill_preserve()
            src(ctx, (0.45, 0.45, 0.52, a))
            ctx.set_line_width(5)
            ctx.stroke()


def red_band(ctx, y, h, rot, lines, size, col=(1, 0.86, 0.1, 1), k=1.0, gap=None):
    gap = gap or size * 1.05
    ctx.save()
    ctx.translate(W / 2, y)
    ctx.rotate(rot)
    ctx.scale(k, k)
    ctx.rectangle(-W, -h / 2 + 10, 2 * W, h)          # Schatten
    src(ctx, (0, 0, 0, 0.35))
    ctx.fill()
    ctx.rectangle(-W, -h / 2, 2 * W, h)
    src(ctx, (0.84, 0.08, 0.12, 1))
    ctx.fill()
    for yy in (-h / 2 + 7, h / 2 - 7):                 # gelbe Kanten
        ctx.rectangle(-W, yy - 3, 2 * W, 6)
        src(ctx, (1, 0.86, 0.1, 1))
        ctx.fill()
    y0 = -(len(lines) - 1) * gap / 2
    for i, ln in enumerate(lines):
        ctext(ctx, ln, 0, y0 + i * gap, size, col, stroke=(0.25, 0.0, 0.02, 1), sw=size * 0.14, maxw=820)
    ctx.restore()


def pill(ctx, s, y, size=50, bg=(0.08, 0.06, 0.12, 0.85), col=(1, 1, 1, 1)):
    font(ctx, size)
    w = ctx.text_extents(s).width + 70
    rrect(ctx, W / 2 - w / 2, y - size * 0.9, w, size * 1.8, size * 0.9)
    ctx.set_source_rgba(*bg)
    ctx.fill()
    ctext(ctx, s, W / 2, y, size, col)


def eye_caption(ctx, who, line, lt):
    k = back_out(min(1, max(0, lt - 0.2) / 0.25))
    if k <= 0:
        return
    ctx.save()
    ctx.translate(W / 2, 1330)
    ctx.scale(k, k)
    lab = {'oma': 'Oma', 'ralf': 'Opa', 'kevin': 'Kevin'}[who] + ', mit den Augen:'
    ctext(ctx, lab, 0, -70, 50, (1, 1, 1, 1), stroke=(0.05, 0.03, 0.05, 1), sw=10, maxw=800)
    ctext(ctx, line, 0, 50, 120, (1, 0.84, 0.2, 1), stroke=(0.08, 0.04, 0.02, 1), sw=14, maxw=800)
    ctx.restore()


def hook_text(ctx, lt):
    k = back_out(min(1, lt / 0.22))
    red_band(ctx, 420, 310, -0.035, ['WENN KEVIN', 'ZUM 1. MAL SEINE', 'FREUNDIN MITBRINGT …'], 84, k=k, gap=92)
    if lt > 0.8:
        k2 = back_out(min(1, (lt - 0.8) / 0.22))
        red_band(ctx, 1370, 260, 0.035, ['OMA SAGT ALLES', 'MIT DEN AUGEN'], 104, k=k2, gap=112)
    if lt > 1.8:
        k3 = back_out(min(1, (lt - 1.8) / 0.2))
        ctx.save()
        ctx.translate(W / 2, 1160)
        ctx.scale(k3, k3)
        font(ctx, 58)
        tw = ctx.text_extents('Warte auf Opas Blick …').width + 60
        rrect(ctx, -tw / 2, -50, tw, 100, 50)
        src(ctx, (0.06, 0.04, 0.08, 0.85))
        ctx.fill()
        ctext(ctx, 'Warte auf Opas Blick …', 0, 0, 58, (1, 1, 1, 1), stroke=(0.05, 0.03, 0.05, 1), sw=11, maxw=820)
        ctx.restore()


def end_card(ctx, lt):
    k = back_out(min(1, lt / 0.3))
    ctx.save()
    ctx.translate(W / 2, 1290)
    ctx.scale(k, k)
    rrect(ctx, -420, -180, 840, 370, 40)
    ctx.set_source_rgba(0.08, 0.06, 0.12, 0.93)
    ctx.fill_preserve()
    ctx.set_source_rgba(1, 0.82, 0.2, 1)
    ctx.set_line_width(7)
    ctx.stroke()
    ctext(ctx, 'Welcher Blick ist', 0, -95, 64, (1, 1, 1, 1), maxw=800)
    ctext(ctx, 'DEINE Oma?', 0, -10, 76, (1, 0.82, 0.2, 1), maxw=800)
    ctext(ctx, '1 = Hilfe   2 = süß   3 = nervt', 0, 70, 44, (1, 1, 1, 1), maxw=760)
    ctext(ctx, 'Schreib die Zahl in die Kommentare!', 0, 130, 36, (0.8, 0.8, 0.88, 1), maxw=760)
    ctx.restore()


def draw(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    i, kind, d, lt = shot_at(t)
    if kind == 'wide':
        # langsamer Push-in auf den Tisch
        cam = Cam(WIDE.cx, WIDE.cy, WIDE.z * (1 + 0.02 * lt))
        scene(ctx, cam, t, d['beat'], lt)
        who, say, l0 = d['who'], d['say'], lt
        if d.get('split') and lt >= d['split']:
            who, say, l0 = d['who2'], d['say2'], lt - d['split']
        hx, hy = head_world(who)
        sx, sy = cam.to_screen(hx, hy - 150)
        k = back_out(min(1, max(0, l0 - 0.1) / 0.2))
        size = 44
        font(ctx, size)
        while ctx.text_extents(say).width + 60 > 840 and size > 30:
            size -= 2
            font(ctx, size)
        bw = ctx.text_extents(say).width + 60
        bx = min(max(sx + 160, 120 + bw / 2), W - 120 - bw / 2)
        bubble(ctx, bx, 640, say, sx + 20, sy - 30, k, size)
    elif kind == 'hook':
        hx, hy = head_world('oma')
        cam = Cam(hx, hy + 55, 3.05 * (1 + 0.03 * lt))
        scene(ctx, cam, t, 'hook', lt, close='oma')
        hook_text(ctx, lt)
    else:
        cam = eyes_cam(d['who'], lt, d['beat'])
        scene(ctx, cam, t, d['beat'], lt, close=d['who'])
        # Kino-Balken für den Close-up
        bar = 150 * eo(min(1, lt / 0.2))
        ctx.rectangle(0, 0, W, bar)
        ctx.rectangle(0, H - bar, W, bar)
        src(ctx, (0, 0, 0, 1))
        ctx.fill()
        if d['beat'] == 'opa' and lt > 0.65:
            ear_steam(ctx, cam, lt - 0.65)
        if d['beat'] == 'suess':
            for k in range(6):
                ph = (lt * 0.6 + k / 6) % 1
                heart(ctx, 170 + k * 150 + 30 * math.sin(lt * 3 + k), 1150 - ph * 700, 34 + 10 * (k % 2),
                      (1, 0.35, 0.5, 1 - ph))
        if t < END_CARD:
            eye_caption(ctx, d['who'], d['line'], lt)
    if kind == 'wide':
        red_band(ctx, 330, 150, -0.02, ['KEVIN BRINGT ZUM 1. MAL', 'SEINE FREUNDIN MIT'], 46, gap=56)
    if t >= END_CARD:
        end_card(ctx, t - END_CARD)
    vg = cairo.RadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1250)
    vg.add_color_stop_rgba(0, 0, 0, 0, 0)
    vg.add_color_stop_rgba(1, 0, 0, 0, 0.2)
    ctx.set_source(vg)
    ctx.paint()
    arr = np_view(surf)
    rgb = arr[:, :, [2, 1, 0]].astype(np.int16) + GRAIN[int(t * FPS) % len(GRAIN)] // 2
    return np.clip(rgb, 0, 255).astype(np.uint8)


def frame(j):
    return draw((j // 2) * 2 / FPS).tobytes()


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        from PIL import Image
        os.makedirs(os.path.join(BUILD, 'stills'), exist_ok=True)
        for a in sys.argv[2:]:
            Image.fromarray(draw(float(a))).save(os.path.join(BUILD, 'stills', f's_{a}.png'))
        sys.exit()
    scene_bg.get_bg()
    N = int(END * FPS)
    out = os.path.join(BUILD, 'augen-weihnachtstisch.mp4')
    wav = os.path.join(BUILD, 'audio.wav')
    build_audio(wav)
    # ohne eigenen Ton (stille Spur), Trend-Sound kommt in TikTok drüber
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-i', wav,
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', out],
                          stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(frame, range(N), chunksize=6):
            ff.stdin.write(b)
    ff.stdin.close()
    ff.wait()
    print(out)
