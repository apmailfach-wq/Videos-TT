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
from render import KEV, OMA, RALF, TANTE, ctext, font, bubble, sweat, blush, combine  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
BUILD = os.path.join(ROOT, 'build', 'augen')
os.makedirs(BUILD, exist_ok=True)

LEA = person_style(31, hair_style='long', hair=C('#2a1a12'), top=C('#8bc34a'), top_kind='tshirt',
                   bottom=C('#2d3548'), skin=C('#f5cfb0'), detail=2, head_rx=90, head_ry=98,
                   eye_scale=0.95, torso=190, shoulder_w=70)

# Sitzplätze am Tisch (Welt-x, Blickrichtung, Skala)
SEAT_Y = 330
S = 0.95
POS = dict(lea=(-275, 1), kevin=(-80, 1), oma=(145, -1), ralf=(335, -1))
STYLE = dict(lea=LEA, kevin=KEV, oma=OMA, ralf=RALF)
WIDE = Cam(30, -215, 1.4)

# ------------------------------------------------------------------ Ablauf
# (start, ende, art, daten)
SHOTS = [
    (0.0, 2.3, 'wide', dict(say='Hallo, ich bin Lea!', who='lea', beat='hallo')),
    (2.3, 3.9, 'wide', dict(say='Ich esse übrigens vegan!', who='lea', beat='vegan')),
    (3.9, 6.5, 'eyes', dict(who='oma', line='„Hilfe.“', beat='hilfe')),
    (6.5, 8.2, 'wide', dict(say='Oma, ich helf dir nachher beim Abwasch!', who='lea', beat='abwasch')),
    (8.2, 10.8, 'eyes', dict(who='oma', line='„Die ist süß.“', beat='suess')),
    (10.8, 12.6, 'wide', dict(say='Mayo im Kartoffelsalat? Voll ungesund.', who='lea', beat='mayo')),
    (12.6, 15.2, 'eyes', dict(who='oma', line='„Die nervt.“', beat='nervt')),
    (15.2, 17.6, 'eyes', dict(who='kevin', line='„Hilfe.“', beat='kevin')),
]
END_CARD = 17.6
END = 20.0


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
    return x + 14 * S * face, SEAT_Y + S * hy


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


def room(ctx, t):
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


def table_front(ctx, t, beat):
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


# ------------------------------------------------------------------ Posen
def pose(who, beat, lt, t):
    a_in = min(1, lt / 0.25)
    wave = math.sin(lt * 12)
    d = dict(expr='calm', arm_f=(25, 70), arm_b=(20, 60), look=(0, 0.1), up=0.0)
    if who == 'lea':
        d.update(expr='talk' if (lt * 7) % 2 < 1.3 else 'grin', look=(0.9, 0))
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
    elif who == 'ralf':
        d.update(expr='calm', look=(0.9, 0.2))
        if beat in ('vegan', 'mayo'):
            d.update(expr='bored', look=(0.9, 0.0))
    d.pop('head_extra2', None)
    return d


def eye_pose(who, beat, lt, t):
    """Nahaufnahme: nur die Augen sprechen."""
    d = dict(expr='neutral', look=(0, 0), blink=0.0, brow_extra=0.0)
    if beat == 'hilfe':
        # Augen springen panisch hin und her, Mund lächelt tapfer weiter
        seq = [(0.0, (0.9, 0)), (0.5, (-0.9, 0)), (0.85, (0.9, 0)), (1.2, (0, -0.2)), (1.7, (-0.9, 0.3)),
               (2.1, (0, 0))]
        lk = seq[0][1]
        for tt, v in seq:
            if lt >= tt:
                lk = v
        d.update(expr='nervous', look=lk, head_extra=sweat(min(1, lt / 0.6), t), brow_extra=6)
    elif beat == 'suess':
        bl = 1.0 if 1.2 < lt < 1.32 else 0.0
        d.update(expr='grin', look=(0.85, 0.15), blink=bl, head_extra=blush(min(1, lt / 0.5)))
    elif beat == 'nervt':
        # halb geschlossen, Blick wandert langsam zu Kevin … und bleibt da
        k = eo(min(1, max(0, (lt - 0.4) / 1.0)))
        d.update(expr='bored', look=(0.9 - 1.8 * k, 0.0), brow_extra=-4)
    elif beat == 'kevin':
        seq = [(0.0, (0.9, 0)), (0.45, (-0.9, 0)), (0.9, (0.9, 0)), (1.3, (-0.9, 0)), (1.7, (0, -0.5))]
        lk = seq[0][1]
        for tt, v in seq:
            if lt >= tt:
                lk = v
        d.update(expr='nervous', look=lk, head_extra=sweat(1, t), brow_extra=8)
    return d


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
        figure(ctx, STYLE[who], x, SEAT_Y - up * 300, S, face=face, **d)
    table_front(ctx, t, beat)
    ctx.restore()


def eyes_cam(who, lt):
    hx, hy = head_world(who)
    z0, z1 = WIDE.z, 3.0
    k = eo(min(1, lt / 0.22))
    z = z0 + (z1 - z0) * k
    cx = WIDE.cx + (hx - WIDE.cx) * k
    cy = WIDE.cy + (hy + 70 - WIDE.cy) * k
    # leichtes Nachziehen (Handkamera)
    return Cam(cx + 4 * math.sin(lt * 1.3), cy + 3 * math.sin(lt * 1.7), z * (1 + 0.025 * lt))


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
    lab = 'Oma, mit den Augen:' if who == 'oma' else 'Kevin, mit den Augen:'
    ctext(ctx, lab, 0, -70, 50, (1, 1, 1, 1), stroke=(0.05, 0.03, 0.05, 1), sw=10)
    ctext(ctx, line, 0, 50, 120, (1, 0.84, 0.2, 1), stroke=(0.08, 0.04, 0.02, 1), sw=14, maxw=900)
    ctx.restore()


def end_card(ctx, lt):
    k = back_out(min(1, lt / 0.3))
    ctx.save()
    ctx.translate(W / 2, 1290)
    ctx.scale(k, k)
    rrect(ctx, -440, -170, 880, 340, 40)
    ctx.set_source_rgba(0.08, 0.06, 0.12, 0.93)
    ctx.fill_preserve()
    ctx.set_source_rgba(1, 0.82, 0.2, 1)
    ctx.set_line_width(7)
    ctx.stroke()
    ctext(ctx, 'Welchen Blick hat', 0, -70, 66, (1, 1, 1, 1), maxw=800)
    ctext(ctx, 'DEINE Oma drauf?', 0, 20, 66, (1, 0.82, 0.2, 1), maxw=800)
    ctext(ctx, 'Hilfe · süß · nervt?', 0, 110, 42, (0.85, 0.85, 0.9, 1), maxw=800)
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
        x, face = POS[d['who']]
        hx, hy = head_world(d['who'])
        sx, sy = cam.to_screen(hx, hy - 150)
        k = back_out(min(1, max(0, lt - 0.1) / 0.2))
        font(ctx, 44)
        bw = ctx.text_extents(d['say']).width + 60
        bx = min(max(sx + 160, bw / 2 + 30), W - bw / 2 - 30)
        bubble(ctx, bx, 640, d['say'], sx + 20, sy - 30, k, 44)
    else:
        cam = eyes_cam(d['who'], lt)
        scene(ctx, cam, t, d['beat'], lt, close=d['who'])
        # Kino-Balken für den Close-up
        bar = 150 * eo(min(1, lt / 0.2))
        ctx.rectangle(0, 0, W, bar)
        ctx.rectangle(0, H - bar, W, bar)
        src(ctx, (0, 0, 0, 1))
        ctx.fill()
        if d['beat'] == 'suess':
            for k in range(6):
                ph = (lt * 0.6 + k / 6) % 1
                heart(ctx, 170 + k * 150 + 30 * math.sin(lt * 3 + k), 1150 - ph * 700, 34 + 10 * (k % 2),
                      (1, 0.35, 0.5, 1 - ph))
        if t < END_CARD:
            eye_caption(ctx, d['who'], d['line'], lt)
    if kind == 'wide':
        pill(ctx, 'Kevin bringt zum 1. Mal', 280, 46)
        pill(ctx, 'seine Freundin mit', 370, 46)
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
    N = int(END * FPS)
    out = os.path.join(BUILD, 'augen-weihnachtstisch.mp4')
    # ohne eigenen Ton (stille Spur), Trend-Sound kommt in TikTok drüber
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', out],
                          stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(frame, range(N), chunksize=6):
            ff.stdin.write(b)
    ff.stdin.close()
    ff.wait()
    print(out)
