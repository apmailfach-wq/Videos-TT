"""Shared toolkit for the family series (Oma vs. Tante, Kevin in the middle).

Re-uses characters, room, effects and audio helpers from src/kartoffelsalat/render.py (Folge 1)
and adds generic pieces: per-episode voices, hook pill, round card, question card, props,
render/encode loop.  Each episode module calls setup() and then run().
"""
import importlib.util
import math
import os
import random
import subprocess
import sys
import wave
from multiprocessing import Pool

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'src', 'zeit'))

_spec = importlib.util.spec_from_file_location('ks', os.path.join(ROOT, 'src', 'kartoffelsalat', 'render.py'))
ks = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ks)

import cairo  # noqa: E402
from cartoon import upright, C, OUT, TAU, figure, mix, src, fs, ell, rrect, poly, text, shadow  # noqa: E402,F401
from render import (clamp, lerp, ss, eo, back_out, kf, blink, np_view, boil, GRAIN, W, H, FPS,  # noqa: E402,F401
                    radial_lines, Frame)
import timeline as ZT  # noqa: E402

Cam = ks.Cam
SR = ZT.SR
SAFE_X0, SAFE_X1, SAFE_Y0, SAFE_Y1 = ks.SAFE_X0, ks.SAFE_X1, ks.SAFE_Y0, ks.SAFE_Y1
OMA, TANTE = ks.OMA, ks.TANTE
OMA_X, TANTE_X, KEV_X, TABLE_Y, HEAD_Y = ks.OMA_X, ks.TANTE_X, ks.KEV_X, ks.TABLE_Y, ks.HEAD_Y
oma, tante, kevin = ks.oma, ks.tante, ks.kevin
mouth, talking = ks.mouth, ks.talking
anger_mark, bolt, room_back, table_front, window = ks.anger_mark, ks.bolt, ks.room_back, ks.table_front, ks.window
house_ext, snowfall, xmas_tree, bubble, subtitles = ks.house_ext, ks.snowfall, ks.xmas_tree, ks.bubble, ks.subtitles
jingle, war_drums, thud, tock, bell, zap, wind = ks.jingle, ks.war_drums, ks.thud, ks.tock, ks.bell, ks.zap, ks.wind
SUB_COL = ks.SUB_COL

EP = {}


def setup(name, voices, sub_lines):
    """voices: [(id, who, file, start, cut)]"""
    EP['name'] = name
    EP['assets'] = os.path.join(ROOT, 'assets', name)
    EP['build'] = os.path.join(ROOT, 'build', name)
    EP['out'] = os.path.join(ROOT, f'{name}.mp4')
    EP['voices'] = voices
    env = []
    for vid, who, fn, start, cut in voices:
        x = ZT.decode(os.path.join(EP['assets'], 'voice', fn), sr=24000)
        if cut:
            x = x[:int(cut * 24000)]
        hop = 24000 // FPS
        n = len(x) // hop
        rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
        e = np.clip(rms / (np.percentile(rms, 92) + 1e-6), 0, 1.2)
        e = np.convolve(np.where(e < 0.12, 0, e), [0.25, 0.5, 0.25], mode='same')
        env.append((who, start, e))
    ks.ENV[:] = env
    ks.SUB_LINES[:] = sub_lines


# ------------------------------------------------------------------ screen-space cards
def hook_text(ctx, t, txt):
    a = clamp(t / 0.12)
    pop = 1 + 0.18 * math.exp(-t * 9) * math.sin(t * 30)
    ctx.save()
    ctx.translate(W / 2, 320)
    ctx.scale(pop, pop)
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(52)
    tw = ctx.text_extents(txt).x_advance
    rrect(ctx, -tw / 2 - 30, -64, tw + 60, 88, 28)
    src(ctx, (0, 0, 0, 0.55 * a))
    ctx.fill()
    text(ctx, txt, 0, 0, 52, (1, 1, 1, a), outline=(0, 0, 0, a), ow=14)
    ctx.restore()


def round_card(ctx, t, t0, txt):
    lt = t - t0
    if not 0 <= lt < 1.05:
        return
    k = back_out(clamp(lt / 0.25))
    a = 1 - clamp((lt - 0.85) / 0.2)
    ctx.save()
    ctx.translate(W / 2, 560)
    ctx.rotate(-0.06)
    ctx.scale(k, k)
    rrect(ctx, -300, -95, 600, 190, 30)
    fs(ctx, C('#1b1b1b', a), 10, out=C('#ffd23f', a))
    text(ctx, txt, 0, 38, 110 if len(txt) < 10 else 84, C('#ffd23f', a), outline=(0, 0, 0, a), ow=10)
    ctx.restore()


def question_card(ctx, t, t0, a_lab, a_col, a_tc, b_lab, b_col, b_tc, size=42, head='Und bei dir?'):
    lt = t - t0
    if lt < 0:
        return
    ctx.save()
    k1 = back_out(clamp(lt / 0.3))
    ctx.translate(W / 2, 500)
    ctx.scale(k1, k1)
    rrect(ctx, -410, -82, 820, 260, 36)
    src(ctx, (0, 0, 0, 0.6))
    ctx.fill()
    text(ctx, head, 0, -18, 50, (1, 1, 1, 1), outline=OUT, ow=10)
    wig = 0.06 * math.sin(t * 6)
    for sx, label, col, tc, dl in ((-205, a_lab, a_col, a_tc, 0.25), (205, b_lab, b_col, b_tc, 0.45)):
        kk = back_out(clamp((lt - dl) / 0.25))
        if kk <= 0:
            continue
        ctx.save()
        ctx.translate(sx, 90)
        ctx.rotate(wig if sx < 0 else -wig)
        ctx.scale(kk, kk)
        rrect(ctx, -170, -50, 340, 100, 50)
        fs(ctx, col, 7)
        text(ctx, label, 0, 16, size, tc)
        ctx.restore()
    ko = clamp((lt - 0.35) / 0.15)
    if ko > 0:
        ell(ctx, 0, 90, 46, 46)
        fs(ctx, C('#ffd23f', ko), 6, out=(0, 0, 0, ko))
        text(ctx, 'oder', 0, 101, 28, (0.1, 0.1, 0.1, ko))
    ctx.restore()


def safe_overlay(ctx):
    if os.environ.get('SAFE'):
        ctx.set_source_rgba(1, 0, 0, 0.25)
        ctx.rectangle(0, 0, W, SAFE_Y0)
        ctx.rectangle(0, SAFE_Y1, W, H - SAFE_Y1)
        ctx.rectangle(0, SAFE_Y0, SAFE_X0, SAFE_Y1 - SAFE_Y0)
        ctx.rectangle(SAFE_X1, SAFE_Y0, W - SAFE_X1, SAFE_Y1 - SAFE_Y0)
        ctx.fill()


def vignette(ctx):
    g = cairo.RadialGradient(W / 2, H * 0.47, H * 0.3, W / 2, H * 0.5, H * 0.8)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.03, 0.02, 0.05, 0.45)
    ctx.set_source(g)
    ctx.paint()


def grain(F, t):
    a = np_view(F.surf)
    gidx = int(t * FPS) % len(GRAIN)
    a[..., :3] = np.clip(a[..., :3].astype(np.int16) + GRAIN[gidx], 0, 255).astype(np.uint8)
    F.surf.mark_dirty()


def flash(ctx, t, ft, a, dur=0.1):
    if ft <= t < ft + dur:
        ctx.set_source_rgba(1, 1, 1, a * (1 - (t - ft) / dur))
        ctx.paint()


# ------------------------------------------------------------------ props
def fireworks(ctx, x0, y0, w, h, t, amt=1.0, n=3):
    cols = [(1, 0.35, 0.4), (0.4, 0.8, 1), (1, 0.85, 0.3), (0.6, 1, 0.5)]
    for j in range(n):
        ph = (t * 0.8 + j * 0.37) % 1.0
        cyc = int(t * 0.8 + j * 0.37)
        rnd = random.Random(cyc * 13 + j)
        fx = x0 + w * rnd.uniform(0.2, 0.8)
        fy = y0 + h * rnd.uniform(0.2, 0.5)
        col = cols[(cyc + j) % 4]
        r = (0.1 + 0.9 * eo(ph)) * min(w, h) * 0.55
        a = amt * (1 - ph)
        for k in range(16):
            ang = k / 16 * TAU
            ell(ctx, fx + math.cos(ang) * r, fy + math.sin(ang) * r + h * 0.08 * ph * ph, 10, 10)
            src(ctx, (*col, a))
            ctx.fill()


def doener(c, s=1.0):
    c.save()
    c.scale(s, s)
    c.rotate(-0.3)
    c.new_path()
    c.move_to(-70, -40)
    c.curve_to(-60, 60, 60, 60, 70, -40)
    c.close_path()
    fs(c, C('#e9c27a'), 5)
    for k, col in enumerate(('#5fbf4a', '#e5484d', '#f6f1e6', '#a5642e')):
        ell(c, -40 + k * 27, -42, 22, 16)
        fs(c, C(col), 3)
    rrect(c, -78, -10, 156, 70, 20)
    fs(c, C('#fbfbfb'), 4)
    text(c, 'DÖNER', 0, 33, 26, C('#c9302c'))
    c.restore()


def wrapped_gift(c, w, h, col, ribbon='#ffd23f'):
    rrect(c, -w / 2, -h, w, h, 8)
    fs(c, C(col), 5)
    c.rectangle(-9, -h, 18, h)
    src(c, C(ribbon))
    c.fill()
    for sx in (-1, 1):
        ell(c, sx * 22, -h - 12, 24, 14)
        fs(c, C(ribbon), 4)


# ------------------------------------------------------------------ audio helpers
def put_into(mixb, n):
    def put(x, at, g=1.0, pan=0.0):
        if x.ndim == 1:
            x = np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1)
        k = int(at * SR)
        if k >= n or k < 0:
            return
        m = min(len(x), n - k)
        mixb[k:k + m] += x[:m] * g
    return put


def voices_into(put):
    pans = {'kevin': 0.0, 'oma': -0.25, 'tante': 0.25}
    for vid, who, fn, start, cut in EP['voices']:
        v = ZT.decode(os.path.join(EP['assets'], 'voice', fn))
        r = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2)) + 1e-6
        v = v * (0.2 / r)
        g = 1.0
        if cut:
            v = v[:int(cut * SR)]
            v = v * np.minimum(1, (len(v) - np.arange(len(v))) / (0.03 * SR))
        if vid.endswith('_muff'):
            v = ZT.onepole(v, 900) * 1.6
            g = 0.55
        if 'raus' in vid:
            g = 0.8
        put(v, start, g, pan=pans[who])


def calm(put, t0, t1, g, seed=0):
    x = jingle(t1 - t0 + 0.05, seed=seed)
    x *= np.minimum(1, ((t1 - t0) - np.arange(len(x)) / SR) / 0.05).clip(0, 1)
    put(x, t0, g)


def rip(seed=0):
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    x = ZT.noise(n, seed) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 38 * t)))
    return ZT.onepole(x, 3500) * np.minimum(1, t / 0.02) * np.exp(-t * 5) * 1.5


def tick():
    m = 600
    return np.sin(2 * np.pi * 1800 * np.arange(m) / SR) * np.exp(-np.arange(m) / 90) * 0.7


def boom(seed):
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    return (ZT.onepole(ZT.noise(n, seed), 700) * 2.5 + np.sin(2 * np.pi * 50 * t) * 0.6) * np.exp(-t * 4)


def write_wav(mixb, path):
    mixb = np.tanh(mixb * 1.1) * 0.9
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pcm = (np.clip(mixb, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path


# ------------------------------------------------------------------ render loop
DRAW_FPS = 15
_R = {}


def _base(tb, key):
    F = Frame()
    shot = _R['shots'][0][1]
    for st, fn in _R['shots']:
        if tb >= st:
            shot = fn
    shot(F, tb)
    boil(F.surf, (key // 2) % 4)
    return F


def render_pair(j):
    out, cache = [], {}
    for i in (2 * j, 2 * j + 1):
        k = i // (FPS // DRAW_FPS)
        tb, key = k / DRAW_FPS, k * (FPS // DRAW_FPS)
        if key not in cache:
            cache[key] = np_view(_base(tb, key).surf).copy()
        F = Frame()
        np_view(F.surf)[...] = cache[key]
        F.surf.mark_dirty()
        _R['post'](F, i / FPS)
        out.append(np_view(F.surf)[..., [2, 1, 0]].tobytes())
    return out


def run(shots, post, build_audio, end):
    _R.update(shots=shots, post=post)
    build = EP['build']
    os.makedirs(build, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        os.makedirs(os.path.join(build, 'stills'), exist_ok=True)
        for ts in sys.argv[2:]:
            i = int(round(float(ts) * FPS))
            data = render_pair(i // 2)[i % 2]
            arr = np.frombuffer(data, np.uint8).reshape(H, W, 3)
            p = os.path.join(build, 'stills', f'still_{float(ts):05.2f}.png')
            Image.fromarray(arr).save(p)
            print(p)
        return
    n = int(round(end * FPS))
    audio = build_audio(os.path.join(build, 'mix.wav'))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
           '-r', str(FPS), '-i', '-', '-i', audio, '-map', '0:v', '-map', '1:a',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', EP['out']]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(int(os.environ.get('JOBS', os.cpu_count() or 2))) as pool:
        k = 0
        for pair in pool.imap(render_pair, range((n + 1) // 2), chunksize=2):
            for data in pair:
                if k < n:
                    p.stdin.write(data)
                k += 1
            if k % 150 == 0:
                print(f'frame {k}/{n}', flush=True)
    p.stdin.close()
    p.wait()
    print('wrote', EP['out'])
