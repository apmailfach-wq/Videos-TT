"""DER MANN, DER DIE ZEIT ANHALTEN KONNTE – TikTok cartoon pilot #1.

python3 render.py                 # full video -> ../../der-mann-der-die-zeit-anhalten-konnte.mp4
python3 render.py preview 1 4.5   # stills -> build/zeit/stills/
"""
import math
import os
import random
import subprocess
import sys
from multiprocessing import Pool

import cairo
import numpy as np
from PIL import Image, ImageFilter

from cartoon import (C, OUT, KEVIN, OPA, TAU, person_style, figure, mix, src, fs, ell, rrect, poly,
                     text, shadow, fries, coffee, upright, hourglass, cart, pigeon, dog, droplets,
                     balloon, icecream, champagne, steak, lobster, tvbox, goldbox, watermelon, cheese,
                     sunglasses)
import timeline as TL

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
BUILD = os.path.join(ROOT, 'build', 'zeit')
OUT_MP4 = os.path.join(ROOT, os.environ.get('VIDEO_OUT', 'der-mann-der-die-zeit-anhalten-konnte.mp4'))

ENV = []  # Kino: keine Stimmen


# ------------------------------------------------------------------ math utils
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, k):
    return a + (b - a) * k


def ss(a, b, x):
    """smoothstep"""
    k = clamp((x - a) / (b - a)) if b != a else (1.0 if x >= b else 0.0)
    return k * k * (3 - 2 * k)


def eo(k):  # ease out cubic
    k = clamp(k)
    return 1 - (1 - k) ** 3


def back_out(k, s=1.70158):
    k = clamp(k) - 1
    return k * k * ((s + 1) * k + s) + 1


def kf(t, keys, ease=ss):
    """Keyframe interpolation: keys = [(t0, v0), (t1, v1), ...] with scalars or tuples."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            k = ease(t0, t1, t) if ease is ss else ease(clamp((t - t0) / (t1 - t0)))
            if isinstance(v0, tuple):
                return tuple(lerp(a, b, k) for a, b in zip(v0, v1))
            return lerp(v0, v1, k)
    return keys[-1][1]


def noise1(t, seed=0):
    return (math.sin(t * 13.1 + seed) * 0.5 + math.sin(t * 27.7 + seed * 2.3) * 0.3
            + math.sin(t * 5.3 + seed * 0.7) * 0.2)


def mouth(who, t):
    return TL.mouth(ENV, who, t)


def blink(t, seed=0.0):
    ph = (t + seed) % 3.7
    return 1.0 if ph < 0.09 else 0.0


# ------------------------------------------------------------------ camera
class Cam:
    def __init__(self, cx, cy, z, rot=0.0):
        self.cx, self.cy, self.z, self.rot = cx, cy, z, rot

    def apply(self, ctx, par=1.0, parx=None):
        ctx.translate(W / 2, H / 2)
        ctx.rotate(self.rot)
        ctx.scale(self.z, self.z)
        px = self.cx * (par if parx is None else parx)
        ctx.translate(-px, -self.cy * par)

    def to_screen(self, x, y):
        dx, dy = (x - self.cx) * self.z, (y - self.cy) * self.z
        c, s = math.cos(self.rot), math.sin(self.rot)
        return W / 2 + dx * c - dy * s, H / 2 + dx * s + dy * c

    def shaken(self, amt, t):
        return Cam(self.cx + noise1(t * 3, 1) * amt / self.z, self.cy + noise1(t * 3, 5) * amt / self.z,
                   self.z, self.rot + noise1(t * 2, 9) * amt * 0.0004)


# ------------------------------------------------------------------ frame / layers
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
GRAIN = [np.random.RandomState(i).randint(-3, 4, size=(H, W, 1)).astype(np.int16) for i in range(6)]


def np_view(surf):
    surf.flush()
    return np.ndarray((H, W, 4), np.uint8, surf.get_data())


def grey_inplace(surf, amount, mask=None):
    """Frozen-time grade: desaturate to cool blue-grey. Alpha-aware (premultiplied)."""
    if amount <= 0.001 and mask is None:
        return
    a = np_view(surf)
    f = a[..., :3].astype(np.float32)
    al = a[..., 3:4].astype(np.float32)
    lum = f[..., 0:1] * 0.114 + f[..., 1:2] * 0.587 + f[..., 2:3] * 0.299
    tint = np.array([1.16, 1.0, 0.84], np.float32)  # BGR -> cool
    g = (lum * 0.78) * tint + al * (np.array([34, 26, 18], np.float32) / 255.0)
    k = amount if mask is None else (amount * mask)[..., None]
    out = f + (g - f) * k
    np.minimum(out, al, out=out)
    np.maximum(out, 0, out=out)
    a[..., :3] = out.astype(np.uint8)
    surf.mark_dirty()


def ring_mask(sx, sy, r, feather=60.0):
    d = np.sqrt((XX - sx) ** 2 + (YY - sy) ** 2)
    return np.clip((r - d) / feather + 0.5, 0, 1)


def contour_under(s, dst, px=3):
    """Bolder outer silhouette line (ink weight variation like hand-inked cartoons)."""
    a = np_view(s)
    al = Image.fromarray(np.ascontiguousarray(a[..., 3])).resize((W // 2, H // 2), Image.BILINEAR)
    al = al.filter(ImageFilter.MaxFilter(2 * px - 1)).resize((W, H), Image.BILINEAR)
    g = np.asarray(al)
    ol = np.zeros((H, W, 4), np.uint8)
    ol[..., 0] = (g.astype(np.uint16) * int(OUT[2] * 255) // 255).astype(np.uint8)
    ol[..., 1] = (g.astype(np.uint16) * int(OUT[1] * 255) // 255).astype(np.uint8)
    ol[..., 2] = (g.astype(np.uint16) * int(OUT[0] * 255) // 255).astype(np.uint8)
    ol[..., 3] = g
    os_ = cairo.ImageSurface.create_for_data(memoryview(ol), cairo.FORMAT_ARGB32, W, H)
    dst.set_source_surface(os_, 0, 0)
    dst.paint()


_BOIL = {}


def boil(surf, seed, amp=1.25):
    """Line boil: tiny smooth wobble that changes on every drawing (hand-drawn feel)."""
    if seed not in _BOIL:
        rs = np.random.RandomState(1000 + seed)
        f = []
        for _ in range(2):
            im = Image.fromarray(rs.uniform(-1, 1, (24, 14)).astype(np.float32), mode='F')
            f.append(np.asarray(im.resize((W, H), Image.BICUBIC)) * amp)

        _BOIL[seed] = f
    dx, dy = _BOIL[seed]
    a = np_view(surf)
    x = np.clip(XX + dx, 0, W - 1.001)
    y = np.clip(YY + dy, 0, H - 1.001)
    x0 = x.astype(np.int32)
    y0 = y.astype(np.int32)
    fx = (x - x0)[..., None]
    fy = (y - y0)[..., None]
    src_ = a.astype(np.float32)
    out = (src_[y0, x0] * (1 - fx) * (1 - fy) + src_[y0, x0 + 1] * fx * (1 - fy)
           + src_[y0 + 1, x0] * (1 - fx) * fy + src_[y0 + 1, x0 + 1] * fx * fy)
    a[...] = (out + 0.5).astype(np.uint8)
    surf.mark_dirty()


class Frame:
    def __init__(self):
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        self.ctx = cairo.Context(self.surf)
        self.ctx.set_line_join(cairo.LINE_JOIN_ROUND)

    def draw(self, cam, fn, par=1.0):
        ctx = self.ctx
        ctx.save()
        cam.apply(ctx, par)
        fn(ctx)
        ctx.restore()

    def layer(self, cam, fn, grey=0.0, mask=None):
        """Draw fn into its own layer, optionally grey it, composite on top."""
        if grey <= 0.001 and mask is None:
            return self.draw(cam, fn)
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.save()
        cam.apply(c)
        fn(c)
        c.restore()
        grey_inplace(s, grey, mask)
        self.ctx.set_source_surface(s, 0, 0)
        self.ctx.paint()

    def grey(self, amount, mask=None):
        grey_inplace(self.surf, amount, mask)

    def blur(self, r):
        """Depth of field: blur everything drawn so far (the background)."""
        if r < 0.5:
            return
        a = np_view(self.surf)
        im = Image.frombuffer('RGBA', (W, H), a.tobytes(), 'raw', 'RGBA', 0, 1)
        sm = im.resize((W // 2, H // 2), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r / 2))
        a[...] = np.asarray(sm.resize((W, H), Image.BILINEAR))
        self.surf.mark_dirty()

    def hero(self, cam, fn, glow=(1.0, 0.72, 0.3), ga=0.6, grey=0.0, mask=None):
        """Characters with power over time: own layer + warm aura."""
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.save()
        cam.apply(c)
        fn(c)
        c.restore()
        if grey > 0.001 or mask is not None:
            grey_inplace(s, grey, mask)
        contour_under(s, self.ctx)
        if ga > 0.01:
            a = np_view(s)
            al = Image.fromarray(np.ascontiguousarray(a[..., 3])).resize((W // 4, H // 4), Image.BILINEAR)
            al = al.filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BILINEAR)
            g = np.asarray(al).astype(np.float32) * ga
            if mask is not None:
                g *= (1 - mask) if grey > 0 else 1
            gl = np.empty((H, W, 4), np.uint8)
            gl[..., 0] = g * glow[2]
            gl[..., 1] = g * glow[1]
            gl[..., 2] = g * glow[0]
            gl[..., 3] = g
            gs = cairo.ImageSurface.create_for_data(memoryview(gl), cairo.FORMAT_ARGB32, W, H)
            self.ctx.save()
            self.ctx.set_operator(cairo.OPERATOR_ADD)
            self.ctx.set_source_surface(gs, 0, 0)
            self.ctx.paint()
            self.ctx.restore()
        self.ctx.set_source_surface(s, 0, 0)
        self.ctx.paint()


# ============================================================ STREET WORLD
STREET_SKY_TOP, STREET_SKY_BOT = C('#5aa7e6'), C('#ffd6a3')
BUILDINGS = []
_r = random.Random(42)
_x = -2400
_cols = ['#f3e3c3', '#f2b8a0', '#bfe3d0', '#f6d77a', '#a9cde8', '#e9c1d9', '#f0c79a', '#d4e6a5']
_shops = ['BÄCKEREI', 'DÖNER', 'APOTHEKE', 'CAFÉ', 'SPÄTI', 'BLUMEN', 'FRISEUR', 'KIOSK', 'BÄCKEREI', 'DÖNER']
for i in range(14):
    w = _r.choice([500, 540, 580])
    BUILDINGS.append(dict(x=_x, w=w, h=_r.randint(1250, 1750), col=C(_cols[i % len(_cols)]),
                          shop=_shops[i % len(_shops)], gable=_r.random() < 0.55, floors=_r.choice([3, 4])))
    _x += w + 6

BASE_Y = -170   # bottom of facades
ROW = {-1: (-120, 0.84), 0: (0, 1.0), 1: (230, 1.13)}


def draw_sky(ctx, cam):
    ctx.save()
    ctx.identity_matrix()
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *STREET_SKY_TOP[:3], 1)
    g.add_color_stop_rgba(0.75, *STREET_SKY_BOT[:3], 1)
    ctx.set_source(g)
    ctx.paint()
    # sun
    sx, sy = W * 0.82, H * 0.12
    g = cairo.RadialGradient(sx, sy, 10, sx, sy, 700)
    g.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.95)
    g.add_color_stop_rgba(0.12, 1, 0.9, 0.6, 0.55)
    g.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
    ctx.set_source(g)
    ctx.paint()
    ctx.restore()


def draw_building(ctx, b):
    x, w, h, col = b['x'], b['w'], b['h'], b['col']
    top = BASE_Y - h
    dark = mix(col, (0, 0, 0, 1), 0.18)
    # body
    ctx.rectangle(x, top, w, h)
    fs(ctx, col, 6)
    if b['gable']:
        steps = 4
        sw = w / (2 * steps + 1)
        pts = [(x, top)]
        for k in range(steps):
            pts += [(x + k * sw, top - (k + 1) * 70), (x + (k + 1) * sw, top - (k + 1) * 70)]
        pts += [(x + w - steps * sw, top - steps * 70)]
        for k in range(steps):
            pts += [(x + w - (steps - k) * sw, top - (steps - k) * 70),
                    (x + w - (steps - k - 1) * sw, top - (steps - k) * 70)]
        pts[-1] = (x + w, top - 70)
        pts += [(x + w, top)]
        poly(ctx, pts)
        fs(ctx, col, 6)
    else:
        poly(ctx, [(x - 14, top), (x + w / 2, top - 220), (x + w + 14, top)])
        fs(ctx, C('#b5553c'), 6)
        for k in range(1, 5):
            yy = top - 220 + k * 44
            half = (k * 44) / 220 * (w / 2 + 14)
            ctx.move_to(x + w / 2 - half, yy)
            ctx.line_to(x + w / 2 + half, yy)
        src(ctx, (0, 0, 0, 0.18))
        ctx.set_line_width(4)
        ctx.stroke()
    # cornice
    ctx.rectangle(x - 6, top - 8, w + 12, 24)
    fs(ctx, dark, 5)
    # windows
    fl = b['floors']
    fh = (h - 420) / fl
    for f in range(fl):
        for c in range(3):
            wx = x + w * (0.17 + c * 0.27)
            wy = top + 90 + f * fh
            ww, wh = w * 0.17, fh * 0.6
            rrect(ctx, wx - 10, wy - 10, ww + 20, wh + 24, 6)
            fs(ctx, mix(col, (1, 1, 1, 1), 0.35), 4)
            ctx.rectangle(wx, wy, ww, wh)
            g = cairo.LinearGradient(wx, wy, wx + ww, wy + wh)
            g.add_color_stop_rgba(0, 0.55, 0.75, 0.95, 1)
            g.add_color_stop_rgba(1, 0.25, 0.4, 0.6, 1)
            ctx.set_source(g)
            ctx.fill_preserve()
            src(ctx, OUT)
            ctx.set_line_width(4)
            ctx.stroke()
            ctx.move_to(wx + ww / 2, wy)
            ctx.line_to(wx + ww / 2, wy + wh)
            ctx.move_to(wx, wy + wh * 0.4)
            ctx.line_to(wx + ww, wy + wh * 0.4)
            src(ctx, (1, 1, 1, 0.9))
            ctx.set_line_width(5)
            ctx.stroke()
            ctx.move_to(wx + 8, wy + wh - 10)
            ctx.line_to(wx + ww * 0.4, wy + 10)
            src(ctx, (1, 1, 1, 0.25))
            ctx.set_line_width(10)
            ctx.stroke()
    # shop front
    sy = BASE_Y - 330
    rrect(ctx, x + 30, sy, w - 60, 330, 8)
    fs(ctx, mix(col, (0, 0, 0, 1), 0.35), 5)
    ctx.rectangle(x + 50, sy + 90, w - 220, 220)
    g = cairo.LinearGradient(0, sy + 90, 0, sy + 310)
    g.add_color_stop_rgba(0, 1, 0.92, 0.7, 1)
    g.add_color_stop_rgba(1, 0.85, 0.6, 0.35, 1)
    ctx.set_source(g)
    ctx.fill_preserve()
    src(ctx, OUT)
    ctx.set_line_width(4)
    ctx.stroke()
    rrect(ctx, x + w - 150, sy + 100, 90, 230, 6)
    fs(ctx, C('#5b3a26'), 4)
    # awning
    aw_y = sy + 20
    n = 8
    for k in range(n):
        ax = x + 40 + k * (w - 80) / n
        ctx.move_to(ax, aw_y)
        ctx.line_to(ax + (w - 80) / n, aw_y)
        ctx.line_to(ax + (w - 80) / n + 6, aw_y + 70)
        ctx.line_to(ax + 6, aw_y + 70)
        ctx.close_path()
        src(ctx, C('#e0443a') if k % 2 == 0 else C('#fff6e6'))
        ctx.fill()
    ctx.move_to(x + 40, aw_y)
    ctx.line_to(x + w - 40, aw_y)
    ctx.line_to(x + w - 34, aw_y + 70)
    ctx.line_to(x + 46, aw_y + 70)
    ctx.close_path()
    src(ctx, OUT)
    ctx.set_line_width(5)
    ctx.stroke()
    # sign
    rrect(ctx, x + 60, sy - 90, w - 120, 80, 10)
    fs(ctx, C('#1f2a44'), 5)
    text(ctx, b['shop'], x + w / 2, sy - 32, 46, C('#ffe38a'))


def draw_street_ground(ctx, cam):
    # sidewalk
    ctx.rectangle(-6000, BASE_Y, 14000, 470)
    src(ctx, C('#d9d2c5'))
    ctx.fill()
    ctx.set_line_width(3)
    src(ctx, (0, 0, 0, 0.12))
    for k in range(-60, 140):
        x0 = k * 120
        ctx.move_to(x0, BASE_Y)
        ctx.line_to(x0 - 60, BASE_Y + 470)
    for yy in (BASE_Y + 110, BASE_Y + 250, BASE_Y + 400):
        ctx.move_to(-6000, yy)
        ctx.line_to(8000, yy)
    ctx.stroke()
    # curb + road
    ctx.rectangle(-6000, BASE_Y + 470, 14000, 34)
    fs(ctx, C('#b8b0a2'), 5)
    ctx.rectangle(-6000, BASE_Y + 504, 14000, 2000)
    src(ctx, C('#6d6a70'))
    ctx.fill()
    r = random.Random(5)
    src(ctx, (0, 0, 0, 0.16))
    for row in range(14):
        yy = BASE_Y + 520 + row * 58
        off = (row % 2) * 40
        for k in range(-80, 120):
            ell(ctx, k * 80 + off, yy, 34, 22)
            ctx.fill()


def lamp(ctx, x):
    ctx.rectangle(x - 10, BASE_Y - 900, 20, 1000)
    fs(ctx, C('#2c3a4a'), 5)
    ctx.move_to(x, BASE_Y - 900)
    ctx.curve_to(x, BASE_Y - 980, x + 80, BASE_Y - 990, x + 110, BASE_Y - 950)
    src(ctx, OUT)
    ctx.set_line_width(16)
    ctx.stroke_preserve()
    src(ctx, C('#2c3a4a'))
    ctx.set_line_width(9)
    ctx.stroke()
    poly(ctx, [(x + 80, BASE_Y - 950), (x + 140, BASE_Y - 950), (x + 128, BASE_Y - 910), (x + 92, BASE_Y - 910)])
    fs(ctx, C('#ffe9a8'), 5)


# crowd: x at freeze, row, facing, walking speed (units/s before the freeze)
CROWD = [
    dict(x=-1350, row=-1, face=1, v=95, seed=21),
    dict(x=-980, row=0, face=1, v=0, seed=22, kind='dogowner'),
    dict(x=-640, row=-1, face=-1, v=105, seed=2),
    dict(x=-360, row=-1, face=1, v=90, seed=4),
    dict(x=255, row=-1, face=-1, v=0, seed=6, kind='sneezer'),
    dict(x=560, row=-1, face=1, v=115, seed=8, kind='phone'),
    dict(x=880, row=-1, face=-1, v=100, seed=31),
    dict(x=1300, row=0, face=-1, v=0, seed=9, kind='fries'),
    dict(x=1500, row=-1, face=1, v=110, seed=10),
    dict(x=1840, row=0, face=-1, v=70, seed=11, kind='coffee'),
    dict(x=2150, row=-1, face=-1, v=100, seed=12),
    dict(x=2500, row=0, face=1, v=95, seed=13),
    dict(x=-560, row=1, face=1, v=60, seed=14, kind='kid'),
    dict(x=2900, row=-1, face=-1, v=90, seed=15),
]
for c in CROWD:
    extra = {}
    if c.get('kind') == 'coffee':
        extra = dict(top_kind='suit', bottom_kind='skirt', legs=C('#e9b48c'), hair_style='bun',
                     top=C('#3f4a63'), bottom=C('#3f4a63'), hair=C('#2a1a12'), skin=C('#f3c6a5'))
    if c.get('kind') == 'fries':
        extra = dict(top_kind='tshirt', top=C('#2fae7a'), hair_style='cap', cap=C('#e0443a'),
                     skin=C('#e9b48c'), torso=215, shoulder_w=82)
    if c.get('kind') == 'kid':
        extra = dict(thigh=70, shin=66, torso=120, head_rx=74, head_ry=80, upper=64, fore=58,
                     shoulder_w=52, top=C('#ffb703'), hair_style='curly', hair=C('#6b3d1f'))
    if c.get('kind') == 'sneezer':
        extra = dict(top_kind='jacket', top=C('#556070'), hair_style='short', hair=C('#8c8c8c'))
    c['st'] = person_style(c['seed'], **extra)


def crowd_draw(ctx, c, t, freeze_t, owner=None):
    tt = min(t, freeze_t)
    y0, sc = ROW[c['row']]
    x = c['x'] + c['v'] * c['face'] * (tt - freeze_t)
    walk = (x * c['face']) / 34.0 if c['v'] > 0 else None
    kind = c.get('kind')
    st = c['st']
    shadow(ctx, x, y0 + 4, 120 * sc)
    kw = dict(walk=walk, face=c['face'], expr='neutral', blink=blink(tt, c['seed']))
    if walk is not None:
        sw = math.sin(walk) * 28
        kw.update(arm_b=(-sw, 16), arm_f=(sw, 16))
    if kind == 'fries':
        has = t < TL.FRIES_TAKEN
        kw.update(expr='chew', arm_f=(60, 60), arm_b=(10, 30),
                  hold_f=upright(lambda cc: (cc.translate(0, -10), fries(cc, 0.8))) if has else None,
                  hand_f=None if has else 'grip')
    elif kind == 'coffee':
        has = t < TL.COFFEE_TAKEN
        kw.update(expr='talk', mouth=0.3, arm_f=(40, 70), arm_b=(-150, -10), walk=None,
                  hold_f=upright(lambda cc: (cc.translate(0, -4), coffee(cc, 0.7, frozen_steam=True))) if has else None,
                  hold_b=lambda cc: (rrect(cc, -16, -70, 32, 64, 6), fs(cc, C('#222222'), 4)))
    elif kind == 'sneezer':
        pre = clamp((tt - (freeze_t - 1.0)) / 0.8)
        kw.update(expr='sneeze' if tt > freeze_t - 0.12 else 'surprised', head_tilt=-14 * pre + 10 * (tt > freeze_t - 0.12),
                  arm_f=(30, 100), arm_b=(-10, 20), mouth=0.5)
    elif kind == 'phone':
        kw.update(arm_f=(30, 150), hold_f=lambda cc: (rrect(cc, -15, -60, 30, 58, 6), fs(cc, C('#222222'), 4)), expr='talk',
                  mouth=0.2 + 0.2 * math.sin(tt * 12))
    elif kind == 'dogowner':
        kw.update(arm_f=(50, 10), expr='surprised')
    elif kind == 'kid':
        kw.update(expr='surprised', arm_f=(70, 40), arm_b=(-120, 30), walk=None)
    figure(ctx, st, x, y0, sc, **kw)
    if kind == 'sneezer' and t >= freeze_t - 0.1:
        k = clamp((tt - (freeze_t - 0.1)) / 0.1)
        hx, hy = x - 80 * sc, y0 - 620 * sc
        ctx.save()
        ctx.translate(hx, hy)
        ctx.scale(0.3 + 0.7 * k, 0.3 + 0.7 * k)
        droplets(ctx, 0, 0, 1.0, face=-1)
        ctx.restore()
    if kind == 'dogowner':
        jump = 120 + 60 * math.sin(tt * 6)
        dog(ctx, x + 260, y0, 0.9, jump=jump)
        ctx.move_to(x + 160, y0 - 360)
        ctx.curve_to(x + 220, y0 - 250, x + 300, y0 - 260 - jump, x + 320, y0 - 130 - jump)
        src(ctx, C('#d33b3b'))
        ctx.set_line_width(5)
        ctx.stroke()
    if kind == 'kid':
        fall = 0 if t < freeze_t else 0
        icecream(ctx, x + 150, y0 - 300 + (tt - freeze_t + 0.6) * 160 + fall, 0.9, sep=40)
        balloon(ctx, x - 140, y0 - 640 - (tt * 30) % 1, 0.9)


def draw_street(ctx, cam, t, freeze_t, skip=(), sky=True):
    # buildings with mild parallax
    ctx.save()
    ctx.translate(cam.cx * 0.18, cam.cy * 0.05)
    for b in BUILDINGS:
        draw_building(ctx, b)
    for lx in range(-2300, 6000, 900):
        lamp(ctx, lx)
    ctx.restore()
    draw_street_ground(ctx, cam)
    # pigeon
    px = -380 + 520 * min(t, freeze_t) + 1100
    pigeon(ctx, px - 1100 + 380, -1020 + 40 * math.sin(min(t, freeze_t) * 3), 0.9,
           flap=min(t, freeze_t) * 16, face=1)
    for c in sorted(CROWD, key=lambda c: c['row']):
        if c['row'] > 0 or id(c) in skip:
            continue
        crowd_draw(ctx, c, t, freeze_t)


def draw_street_front(ctx, t, freeze_t):
    for c in CROWD:
        if c['row'] > 0:
            crowd_draw(ctx, c, t, freeze_t)


def sun_rays(ctx, t, amt=1.0):
    ctx.save()
    ctx.identity_matrix()
    for k in range(5):
        a = -0.95 + k * 0.17 + 0.02 * math.sin(t * 0.7 + k)
        ctx.move_to(W * 0.85, -100)
        ctx.line_to(W * 0.85 + math.cos(a + math.pi / 2) * 3200 - 300, -100 + math.sin(a + math.pi / 2) * 3200)
        ctx.line_to(W * 0.85 + math.cos(a + math.pi / 2 + 0.06) * 3200 - 300, -100 + math.sin(a + math.pi / 2 + 0.06) * 3200)
        ctx.close_path()
        src(ctx, (1, 0.93, 0.7, 0.07 * amt))
        ctx.fill()
    ctx.restore()


# ============================================================ SUPERMARKET WORLD
SHELF_TOP, SHELF_BOT = -1180, -40
SHELVES = [-1060, -820, -580, -330, -80]
MARKET_PRODUCTS = []
_r = random.Random(9)
_pal = ['#e63946', '#f4a261', '#2a9d8f', '#457b9d', '#e9c46a', '#8ecae6', '#ffb4a2', '#90be6d', '#f28482',
        '#6d597a', '#ffd166', '#06d6a0', '#118ab2', '#ef476f']
for seg in range(-3, 10):
    x0 = seg * 700
    for si, sy in enumerate(SHELVES):
        x = x0 + 20
        while x < x0 + 680:
            kind = _r.choice(['box', 'box', 'bottle', 'can', 'jar'])
            w = {'box': _r.randint(50, 90), 'bottle': 34, 'can': 44, 'jar': 50}[kind]
            h = {'box': _r.randint(90, 160), 'bottle': _r.randint(130, 170), 'can': 70, 'jar': 80}[kind]
            col = _r.choice(_pal)
            n = _r.randint(2, 4)
            for k in range(n):
                MARKET_PRODUCTS.append((kind, x, sy, w, h, C(col)))
                x += w + 4
            x += 14


def draw_market(ctx, cam, t):
    # wall
    ctx.save()
    ctx.identity_matrix()
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, 0.86, 0.9, 0.93, 1)
    g.add_color_stop_rgba(1, 0.78, 0.82, 0.86, 1)
    ctx.set_source(g)
    ctx.paint()
    ctx.restore()
    # ceiling + lights
    ctx.rectangle(-6000, -2600, 16000, 1000)
    src(ctx, C('#eef1f4'))
    ctx.fill()
    for k in range(-6, 16):
        lx = k * 600
        rrect(ctx, lx - 180, -1640, 360, 34, 14)
        fs(ctx, C('#ffffff'), 4)
        g = cairo.RadialGradient(lx, -1620, 10, lx, -1620, 420)
        g.add_color_stop_rgba(0, 1, 1, 0.95, 0.55)
        g.add_color_stop_rgba(1, 1, 1, 0.95, 0)
        ctx.set_source(g)
        ctx.arc(lx, -1620, 420, 0, TAU)
        ctx.fill()
    # hanging signs
    for k, (sx, txt, col) in enumerate(((300, 'ANGEBOT -50%', '#e63946'), (1500, 'FEINKOST', '#2a9d8f'),
                                        (2700, 'GETRÄNKE', '#457b9d'), (4600, 'KASSE 1', '#1d3557'))):
        ctx.move_to(sx - 120, -1600)
        ctx.line_to(sx - 120, -1440)
        ctx.move_to(sx + 120, -1600)
        ctx.line_to(sx + 120, -1440)
        src(ctx, C('#555555'))
        ctx.set_line_width(4)
        ctx.stroke()
        rrect(ctx, sx - 210, -1450, 420, 110, 14)
        fs(ctx, C(col), 6)
        text(ctx, txt, sx, -1378, 46, C('#ffffff'))
    # shelving units (gap at the checkout area)
    for seg in range(-3, 6):
        x0 = seg * 700
        ctx.rectangle(x0, SHELF_TOP, 690, SHELF_BOT - SHELF_TOP)
        fs(ctx, C('#c9ced6'), 6)
        ctx.rectangle(x0 + 14, SHELF_TOP + 14, 662, SHELF_BOT - SHELF_TOP - 28)
        src(ctx, C('#aab2bd'))
        ctx.fill()
    for kind, x, sy, w, h, col in MARKET_PRODUCTS:
        if x > 4150:
            continue
        if kind == 'box':
            rrect(ctx, x, sy - h, w, h, 4)
            fs(ctx, col, 3.5)
            ctx.rectangle(x + 6, sy - h * 0.62, w - 12, h * 0.24)
            src(ctx, (1, 1, 1, 0.65))
            ctx.fill()
        elif kind == 'bottle':
            ctx.move_to(x + 12, sy - h)
            ctx.line_to(x + 22, sy - h)
            ctx.line_to(x + 22, sy - h * 0.7)
            ctx.line_to(x + w, sy - h * 0.55)
            ctx.line_to(x + w, sy)
            ctx.line_to(x, sy)
            ctx.line_to(x, sy - h * 0.55)
            ctx.line_to(x + 12, sy - h * 0.7)
            ctx.close_path()
            fs(ctx, col, 3.5)
        elif kind == 'can':
            rrect(ctx, x, sy - h, w, h, 8)
            fs(ctx, col, 3.5)
            ctx.rectangle(x + 4, sy - h * 0.6, w - 8, 10)
            src(ctx, (1, 1, 1, 0.6))
            ctx.fill()
        else:
            rrect(ctx, x, sy - h, w, h, 14)
            fs(ctx, col, 3.5)
            rrect(ctx, x - 3, sy - h - 12, w + 6, 18, 5)
            fs(ctx, C('#666666'), 3)
    for seg in range(-3, 6):
        x0 = seg * 700
        for sy in SHELVES:
            rrect(ctx, x0, sy, 690, 26, 4)
            fs(ctx, C('#e9edf2'), 4)
            for k in range(5):
                rrect(ctx, x0 + 30 + k * 130, sy + 4, 64, 20, 3)
                fs(ctx, C('#ffe14d') if (k + seg) % 3 else C('#ffffff'), 2.5)
    # checkout zone
    ctx.rectangle(4250, -1180, 1600, 1140)
    src(ctx, C('#dfe6ea'))
    ctx.fill()
    # exit doors with daylight
    ctx.rectangle(5300, -1000, 520, 960)
    g = cairo.LinearGradient(5300, -1000, 5820, -40)
    g.add_color_stop_rgba(0, 1, 0.98, 0.85, 1)
    g.add_color_stop_rgba(1, 0.75, 0.9, 1, 1)
    ctx.set_source(g)
    ctx.fill_preserve()
    src(ctx, OUT)
    ctx.set_line_width(8)
    ctx.stroke()
    ctx.move_to(5560, -1000)
    ctx.line_to(5560, -40)
    ctx.stroke()
    rrect(ctx, 5400, -1120, 320, 90, 10)
    fs(ctx, C('#2a9d8f'), 5)
    text(ctx, 'AUSGANG', 5560, -1058, 46, C('#ffffff'))
    # floor
    ctx.rectangle(-6000, -40, 16000, 3000)
    g = cairo.LinearGradient(0, -40, 0, 1400)
    g.add_color_stop_rgba(0, 0.93, 0.92, 0.88, 1)
    g.add_color_stop_rgba(1, 0.82, 0.8, 0.76, 1)
    ctx.set_source(g)
    ctx.fill()
    src(ctx, (0, 0, 0, 0.08))
    ctx.set_line_width(3)
    for k in range(-80, 160):
        ctx.move_to(k * 110, -40)
        ctx.line_to(k * 110 + (k * 110 - cam.cx) * 2.2, 1400)
    for yy in (40, 170, 360, 640, 1000):
        ctx.move_to(-6000, yy)
        ctx.line_to(10000, yy)
    ctx.stroke()
    # light reflections on floor
    for k in range(-6, 16):
        ell(ctx, k * 600, 160, 160, 26)
        src(ctx, (1, 1, 1, 0.25))
        ctx.fill()


def checkout(ctx, t):
    # counter
    rrect(ctx, 4380, -380, 620, 340, 12)
    fs(ctx, C('#3d5a80'), 6)
    rrect(ctx, 4360, -400, 660, 40, 10)
    fs(ctx, C('#293241'), 5)
    rrect(ctx, 4880, -520, 110, 120, 8)
    fs(ctx, C('#222222'), 5)
    rrect(ctx, 4892, -508, 86, 60, 4)
    src(ctx, C('#7fffd4'))
    ctx.fill()
    text(ctx, '0,00', 4935, -466, 26, C('#003322'))


MARKET_EXTRAS = [
    dict(x=420, row=-1, face=1, seed=41, kind='stocker'),
    dict(x=1180, row=-1, face=-1, seed=42, kind='reacher'),
    dict(x=1450, row=-1, face=1, seed=43, kind='slipper'),
    dict(x=3350, row=-1, face=-1, seed=44, kind='reacher'),
    dict(x=4700, row=-1, face=-1, seed=45, kind='cashier'),
    dict(x=4250, row=0, face=1, seed=46, kind='customer'),
]
for c in MARKET_EXTRAS:
    extra = {}
    if c['kind'] in ('stocker', 'slipper', 'cashier'):
        extra = dict(top_kind='apron', top=C('#f1f1f1'), apron=C('#d23b3b'), apron_txt='', hair_style='short')
    if c['kind'] == 'cashier':
        extra.update(hair_style='bun', hair=C('#d9a441'), skin=C('#f6cfae'))
    c['st'] = person_style(c['seed'], **extra)


def market_extra(ctx, c, t):
    y0, sc = ROW[c['row']]
    x = c['x']
    st = c['st']
    k = c['kind']
    if k == 'slipper':
        # employee frozen mid-air slipping on a wet floor, mop flying
        ctx.save()
        ctx.translate(x, y0 - 260)
        ctx.rotate(-1.25)
        figure(ctx, st, 0, 0, sc, expr='panic', arm_f=(160, 20), arm_b=(-150, 30),
               feet=((-30, 0), (70, -40)))
        ctx.restore()
        ctx.save()
        ctx.translate(x + 330, y0 - 620)
        ctx.rotate(0.9)
        rrect(ctx, -8, -220, 16, 330, 6)
        fs(ctx, C('#a06a3a'), 4)
        ell(ctx, 0, 120, 60, 26)
        fs(ctx, C('#e9e2c8'), 4)
        ctx.restore()
        # wet floor sign + puddle
        ell(ctx, x - 60, y0 + 6, 240, 30)
        src(ctx, (0.6, 0.85, 1, 0.55))
        ctx.fill()
        poly(ctx, [(x - 360, y0), (x - 300, y0 - 230), (x - 240, y0)])
        fs(ctx, C('#ffd60a'), 5)
        text(ctx, '!', x - 300, y0 - 60, 80, OUT)
        for i in range(10):
            ell(ctx, x - 160 + i * 34, y0 - 120 - (i % 3) * 60, 9, 12)
            fs(ctx, C('#9fd8ff'), 2)
        return
    shadow(ctx, x, y0 + 4, 120 * sc)
    if k == 'stocker':
        figure(ctx, st, x, y0, sc, face=c['face'], expr='bored', arm_f=(150, 20), arm_b=(120, 40),
               hold_f=lambda cc: (rrect(cc, -40, -70, 80, 60, 5), fs(cc, C('#f4a261'), 4)))
    elif k == 'reacher':
        figure(ctx, st, x, y0, sc, face=c['face'], expr='neutral', arm_f=(165, 5), arm_b=(20, 20),
               feet=((-30, 0), (40, -30)))
    elif k == 'cashier':
        figure(ctx, st, x, y0, sc, face=c['face'], expr='bored', arm_f=(70, 40), arm_b=(30, 40))
    elif k == 'customer':
        figure(ctx, st, x, y0, sc, face=c['face'], expr='talk', mouth=0.2, arm_f=(70, 60), arm_b=(10, 20),
               hold_f=lambda cc: (rrect(cc, -40, -20, 80, 50, 6), fs(cc, C('#8b5a2b'), 4)))


def market_world(ctx, cam, t):
    draw_market(ctx, cam, t)
    for c in MARKET_EXTRAS:
        if c['kind'] == 'cashier':
            market_extra(ctx, c, t)
    checkout(ctx, t)
    for c in MARKET_EXTRAS:
        if c['kind'] != 'cashier':
            market_extra(ctx, c, t)


# ============================================================ KEVIN / OPA helpers
def kevin(ctx, t, x, y=0, s=1.0, **kw):
    kw.setdefault('blink', blink(t, 0.3))
    if 'mouth' not in kw:
        kw['mouth'] = mouth('kevin', t)
    kw.setdefault('squash', 1 + 0.012 * math.sin(t * 2.6))
    kw['brow_extra'] = kw.get('brow_extra', 0) + 8 * kw['mouth']
    kw['head_tilt'] = kw.get('head_tilt', 0) + 3 * kw['mouth'] * math.sin(t * 9)
    shadow(ctx, x, y + 4, 140 * s)
    figure(ctx, KEVIN, x, y, s, **kw)


OPA_S = 0.9


def opa(ctx, t, x, y=0, s=OPA_S, **kw):
    kw.setdefault('blink', blink(t, 1.7))
    if 'mouth' not in kw:
        kw['mouth'] = mouth('opa', t)
    kw.setdefault('expr', 'calm')
    kw.setdefault('squash', 1 + 0.015 * math.sin(t * 2.1 + 1))
    kw['brow_extra'] = kw.get('brow_extra', 0) + 6 * kw['mouth']
    shadow(ctx, x, y + 4, 110 * s)
    figure(ctx, OPA, x, y, s, **kw)


def sand_left(t):
    # 10 seconds announced at "zehn Sekunden"; runs out at "abgelaufen"
    return clamp(1 - (t - TL.SAND_START) / (TL.SAND_END - TL.SAND_START), 0, 1)


def opa_hourglass(ctx, t, x, y, s, flip=0.0, raise_=0.0, glow=0.0):
    """Opa holding the hourglass with both hands in front of the belly (or raised)."""
    hx = x + 66 * s
    hy = y - lerp(230, 420, raise_) * s
    ctx.save()
    ctx.translate(hx, hy)
    ctx.rotate(flip * math.pi)
    hourglass(ctx, 0.62 * s / OPA_S * 0.78, sand=sand_left(t) if flip < 0.5 else 1.0, t=t, glow=glow,
              running=sand_left(t) > 0 and flip < 0.01)
    ctx.restore()
    return hx, hy


# ============================================================ effects
def time_ring(ctx, sx, sy, r, alpha, t):
    """Signature 'Zeit-Ring' shockwave: glowing ring with clock ticks."""
    if alpha <= 0:
        return
    ctx.save()
    ctx.identity_matrix()
    for k, (w, a) in enumerate(((70, 0.10), (36, 0.22), (14, 0.65), (5, 1.0))):
        ctx.new_path()
        ctx.arc(sx, sy, r, 0, TAU)
        ctx.set_source_rgba(0.75, 0.93, 1.0, a * alpha)
        ctx.set_line_width(w)
        ctx.stroke()
    for i in range(60):
        a = i / 60 * TAU + t * 0.8
        big = i % 5 == 0
        r0 = r - (34 if big else 18)
        ctx.move_to(sx + math.cos(a) * r0, sy + math.sin(a) * r0)
        ctx.line_to(sx + math.cos(a) * (r - 6), sy + math.sin(a) * (r - 6))
        ctx.set_source_rgba(1, 1, 1, (0.95 if big else 0.6) * alpha)
        ctx.set_line_width(7 if big else 3)
        ctx.stroke()
    ctx.restore()


def dust(ctx, t, n=70, frozen=True, seed=3, amt=1.0):
    r = random.Random(seed)
    ctx.save()
    ctx.identity_matrix()
    for i in range(n):
        x = r.uniform(0, W)
        y = r.uniform(0, H)
        rad = r.uniform(2, 6)
        if not frozen:
            y = (y - t * 40 * r.uniform(0.5, 1.5)) % H
        ell(ctx, x, y, rad, rad)
        ctx.set_source_rgba(1, 1, 1, r.uniform(0.25, 0.6) * amt)
        ctx.fill()
    ctx.restore()


def speed_lines(ctx, t, amt, horizontal=True, seed=1):
    r = random.Random(seed + int(t * 30))
    ctx.save()
    ctx.identity_matrix()
    for i in range(40):
        y = r.uniform(0, H)
        x = r.uniform(-200, W)
        L = r.uniform(200, 700)
        ctx.move_to(x, y)
        ctx.line_to(x + L, y)
        ctx.set_source_rgba(1, 1, 1, r.uniform(0.2, 0.6) * amt)
        ctx.set_line_width(r.uniform(3, 10))
        ctx.stroke()
    ctx.restore()


def radial_lines(ctx, cx, cy, amt, t, col=(1, 1, 1)):
    r = random.Random(int(t * 30))
    ctx.save()
    ctx.identity_matrix()
    for i in range(48):
        a = r.uniform(0, TAU)
        r0 = r.uniform(420, 620)
        ctx.move_to(cx + math.cos(a) * r0, cy + math.sin(a) * r0)
        ctx.line_to(cx + math.cos(a + 0.012) * 1600, cy + math.sin(a + 0.012) * 1600)
        ctx.line_to(cx + math.cos(a - 0.012) * 1600, cy + math.sin(a - 0.012) * 1600)
        ctx.close_path()
        ctx.set_source_rgba(*col, 0.5 * amt)
        ctx.fill()
    ctx.restore()


def hblur(surf, k):
    k = int(k)
    if k < 2:
        return
    a = np_view(surf)
    f = a.astype(np.float32)
    cs = np.cumsum(np.pad(f, ((0, 0), (k, k), (0, 0)), mode='edge'), axis=1)
    out = (cs[:, 2 * k:2 * k + W] - cs[:, 0:W]) / (2 * k)
    a[...] = np.clip(out, 0, 255).astype(np.uint8)
    surf.mark_dirty()


# ============================================================ SHOTS
FRZ = TL.FREEZE  # street freeze moment


def kevin_street_x(t):
    # S2a walk from 0 to 1080
    return kf(t, [(TL.S2A, 0.0), (TL.S2A + 0.15, 20.0), (TL.FRIES_REACH - 0.05, 800.0)], ease=ss)


def shot_hook(F, t):
    """0 – 2.85: shout, freeze, pull out."""
    pull = eo(clamp((t - (FRZ + 0.22)) / 0.45))
    crash = eo(t / 0.28)
    z = lerp(lerp(1.15, 1.85, crash) + 0.5 * ss(0.3, FRZ, t), 0.66, pull)
    cy = lerp(-560, -760, pull)
    cx = lerp(10, 280, pull)
    cam = Cam(cx, cy, z)
    shake = 36 * math.exp(-max(0, t - FRZ) * 5) if t > FRZ else 6 * ss(1.0, FRZ, t)
    cam = cam.shaken(shake, t)
    grey_amt = 1.0 if t >= FRZ else 0.0

    F.draw(Cam(cam.cx, cam.cy, cam.z, cam.rot), lambda c: draw_sky(c, cam))
    F.draw(cam, lambda c: draw_street(c, cam, t, FRZ))
    sun_rays(F.ctx, t, 1.0)
    F.draw(cam, lambda c: draw_street_front(c, t, FRZ))
    # wave of grey spreading out from Kevin
    kx, ky = cam.to_screen(0, -560)
    if t >= FRZ:
        R = (t - FRZ) * 5200
        F.grey(1.0, ring_mask(kx, ky, R, 90) if R < 3000 else None)

    arms = kf(t, [(0.0, 0.0), (0.75, 0.0), (1.05, 1.0)])
    expr = 'shout' if t < FRZ + 0.15 else 'amazed'
    look = (0, 0) if t < FRZ + 0.4 else (math.sin((t - FRZ) * 5) * 0.9, -0.2)
    F.blur(lerp(2.5, 0, pull) + 6 * (1 - crash))
    F.hero(cam, lambda c: kevin(c, t, 0, 0, 1.0, expr=expr,
                                arm_b=(lerp(10, -150, arms), lerp(20, -25, arms)),
                                arm_f=(lerp(-6, 150, arms), lerp(20, 25, arms)),
                                look=look, head_tilt=-4 * arms + noise1(t, 2) * 2 * (t < FRZ),
                                squash=1 + 0.03 * math.sin(t * 30) * (t < FRZ)),
           ga=0.6 * ss(FRZ, FRZ + 0.3, t))
    if t >= FRZ:
        R = (t - FRZ) * 5200
        time_ring(F.ctx, kx, ky, R, clamp(1.2 - R / 2600), t)
        dust(F.ctx, t, frozen=True, amt=clamp((t - FRZ) * 4))


def shot_walk(F, t):
    """2.85 – 5.05: Kevin struts through the frozen crowd, steals the fries.
    Acting beats: bouncy strut -> anticipation (lean back, arm cocks) -> snap reach with
    overshoot -> grab -> yank to chest -> eats one fry."""
    kx = kevin_street_x(t)
    R0, R1, GT = TL.FRIES_REACH - 0.15, TL.FRIES_REACH, TL.FRIES_TAKEN
    push = ss(R0 - 0.2, GT, t)
    cam = Cam(kx + 140 + 40 * push, -650 - 30 * push, 1.0 + 0.16 * push)
    F.draw(cam, lambda c: draw_sky(c, cam))
    F.draw(cam, lambda c: draw_street(c, cam, t, FRZ))
    F.draw(cam, lambda c: draw_street_front(c, t, FRZ))
    F.grey(1.0)
    walking = t < TL.FRIES_REACH - 0.05
    has_fries = t >= GT
    w = kx / 34.0
    if walking:
        sw = math.sin(w) * 38
        kw = dict(walk=w, stride=70, lift=42, lean=7 + 2 * math.sin(2 * w),
                  squash=1 + 0.035 * math.cos(2 * w),
                  arm_b=(-sw, 26 + abs(sw) * 0.5), arm_f=(sw, 26 + abs(sw) * 0.5),
                  head_tilt=5 * math.sin(w), expr='grin', look=(0.5, 0))
    else:
        cock = ss(R0, R0 + 0.1, t) * (1 - ss(R1, R1 + 0.04, t))   # anticipation
        snap = back_out(clamp((t - R1) / (GT - R1)), 1.4) * (1 - ss(GT + 0.02, GT + 0.16, t))
        yank = back_out(clamp((t - GT - 0.02) / 0.16), 1.6)
        eat = ss(GT + 0.22, GT + 0.36, t) * (1 - ss(TL.S2B - 0.1, TL.S2B, t) * 0)
        arm_f = (lerp(lerp(20, -35, cock), 100, snap), lerp(lerp(25, 70, cock), 0, snap))
        if has_fries:
            arm_f = (lerp(lerp(100, 28, yank), 20, eat), lerp(lerp(0, 95, yank), 135, eat))
        lean = lerp(-9 * cock, 5, snap) if not has_fries else lerp(5, -4, yank)
        kw = dict(arm_f=arm_f, arm_b=(lerp(-10, -40, cock) + 25 * snap, 30), lean=lean,
                  squash=1 - 0.05 * cock + 0.04 * snap,
                  head_tilt=lerp(-6 * cock, 6, snap) + (-8 * eat if has_fries else 0),
                  expr='smirk' if cock > 0.3 and snap < 0.3 else 'grin', look=(0.7, -0.1),
                  hand_f='open' if (snap > 0.2 and not has_fries) else None)
        if has_fries:
            kw['expr'] = 'chew' if eat > 0.5 else 'amazed'
            kw['look'] = (0.2, 0.3)
    if has_fries:
        kw['hold_f'] = upright(lambda c: (c.translate(0, -10), fries(c, 0.8, n_eaten=1)))
        if kw.get('expr') == 'chew':
            kw['mouth_item'] = lambda c: (c.rotate(0.3), rrect(c, -40, -6, 70, 12, 4), fs(c, C('#ffd54a'), 3))
    kw['mouth'] = 0.0
    F.blur(1.5 + 1.5 * push)
    F.hero(cam, lambda c: kevin(c, t, kx, 0, 1.0, **kw))
    dust(F.ctx, t)


def shot_coffee(F, t):
    """4.9 – 9.5: steals the coffee, laughs: 'Ab heute gelten MEINE Regeln!'"""
    kx = 1630
    punch = ss(TL.MEINE - 0.15, TL.MEINE + 0.1, t)
    z = lerp(1.5, 2.45, punch) + 0.02 * (t - TL.S2B)
    cam = Cam(lerp(1720, kx + 10, punch), lerp(-600, -640, punch), z)
    cam = cam.shaken(10 * punch * math.exp(-max(0, t - TL.MEINE) * 4), t)
    F.draw(cam, lambda c: draw_sky(c, cam))
    F.draw(cam, lambda c: draw_street(c, cam, t, FRZ))
    F.grey(1.0)
    grab = ss(TL.COFFEE_TAKEN - 0.2, TL.COFFEE_TAKEN, t)
    sip = ss(TL.SIP_A, TL.SIP_A + 0.2, t) - ss(TL.SIP_B, TL.SIP_B + 0.25, t)
    laugh = TL.K2 <= t < TL.K2 + 0.9
    thumbs = ss(TL.MEINE - 0.2, TL.MEINE, t)
    has_coffee = t >= TL.COFFEE_TAKEN
    expr = 'grin'
    if sip > 0.6:
        expr = 'sip'
    elif laugh:
        expr = 'laugh'
    elif t > TL.K2 + 0.9:
        expr = 'shout' if thumbs > 0.5 else 'grin'
    arm_f = (lerp(lerp(0, 85, grab), 60, ss(TL.COFFEE_TAKEN, TL.COFFEE_TAKEN + 0.2, t)),
             lerp(lerp(20, 10, grab), 140, sip))
    arm_f = (lerp(arm_f[0], 38, thumbs), lerp(arm_f[1], 125, thumbs))
    kw = dict(expr=expr, arm_f=arm_f, arm_b=(lerp(15, 30, thumbs), lerp(40, 20, thumbs)),
              hold_b=upright(lambda c: (c.translate(0, -10), fries(c, 0.8, n_eaten=1))),
              head_tilt=lerp(0, -10, sip) + (math.sin(t * 22) * 4 if laugh else 0),
              lean=-6 * sip + (math.sin(t * 22) * 2 if laugh else 0))
    if has_coffee:
        kw['hold_f'] = upright(lambda c: (c.translate(0, -4), c.rotate(-0.75 * sip), coffee(c, 0.7, steam=t)))
    F.blur(3.0 + 3 * punch)
    F.hero(cam, lambda c: kevin(c, t, kx, 0, 1.0, **kw))
    dust(F.ctx, t)
    if thumbs > 0.5:
        sx, sy = cam.to_screen(kx, -620)
        radial_lines(F.ctx, sx, sy, thumbs * clamp(1 - (t - TL.MEINE) * 0.8), t, col=(1, 0.85, 0.4))


def shot_whip(F, t):
    """Whip-pan from street into the supermarket."""
    k = clamp((t - TL.WHIP) / (TL.MARKET - TL.WHIP))
    if k < 0.5:
        cam = Cam(1630 + eo(k * 2) * 2400, -640, 2.0)
        F.draw(cam, lambda c: draw_sky(c, cam))
        F.draw(cam, lambda c: draw_street(c, cam, t, FRZ))
        F.grey(1.0)
    else:
        mk = (k - 0.5) * 2
        cam = Cam(-1600 + eo(mk) * 1300, -600, 1.0)
        F.draw(cam, lambda c: market_world(c, cam, t))
        F.grey(1.0)
    hblur(F.surf, 70 * math.sin(k * math.pi))
    speed_lines(F.ctx, t, math.sin(k * math.pi))


CART_ITEMS = [  # fn, offset in cart, scale, rot, grab time
    (champagne, -90, -330, 0.85, 0.25),
    (steak, 60, -300, 0.8, -0.2),
    (lobster, -20, -380, 0.75, 0.5),
    (tvbox, 30, -450, 0.85, -0.12),
    (goldbox, -110, -470, 0.75, 0.3),
    (watermelon, 120, -470, 0.7, 0.0),
    (cheese, -10, -560, 0.7, -0.25),
]


def cart_contents(t, n=None):
    out = []
    for i, (fn, ox, oy, sc, rot) in enumerate(CART_ITEMS):
        tg = TL.GRABS[i]
        if n is None and t < tg + 0.3:
            continue
        if n is not None and i >= n:
            continue
        out.append((fn, ox, oy, sc, rot))
    return out


def kevin_market_x(t):
    return kf(t, [(TL.MARKET, -700.0), (TL.LOTTO_POSE, 2380.0)], ease=lambda k: k)


def shot_run(F, t):
    """Supermarket montage: Kevin sprints with the cart, items fly in."""
    kx = kevin_market_x(t)
    pulse = sum(math.exp(-((t - g - 0.3) * 9) ** 2) for g in TL.GRABS)
    cam = Cam(kx + 330, -540, 1.05 + 0.06 * pulse)
    cam = cam.shaken(8 * pulse, t)
    F.draw(cam, lambda c: market_world(c, cam, t))
    F.grey(1.0)

    def fg(c):
        cx_ = kx + 330
        cart(c, cx_, 0, 0.95, contents=cart_contents(t), wheel=kx / 20)
        walk = kx / 24.0
        sw = math.sin(walk) * 30
        # grabbing: back arm swings up to the shelf then over
        g = 0.0
        for tg in TL.GRABS:
            g = max(g, ss(tg - 0.18, tg, t) - ss(tg + 0.05, tg + 0.22, t))
        kevin(c, t, kx, 0, 1.0, walk=walk, stride=70, lean=10, expr='laugh' if g > 0.3 else 'grin',
              arm_f=(78, -8), arm_b=(lerp(-sw, 170, g), lerp(20, 10, g)), mouth=0.3 + 0.3 * g)
        # flying items
        for i, (fn, ox, oy, sc, rot) in enumerate(CART_ITEMS):
            tg = TL.GRABS[i]
            if tg <= t < tg + 0.3:
                k = (t - tg) / 0.3
                sx_, sy_ = kx - 40, -900 + (i % 3) * 120
                ex_, ey_ = cx_ + ox * 0.95, oy * 0.95
                px = lerp(sx_, ex_, k)
                py = lerp(sy_, ey_, k) - math.sin(k * math.pi) * 260
                c.save()
                c.translate(px, py)
                c.rotate(k * 6 + i)
                fn(c, sc * 0.95)
                c.restore()
            if tg + 0.3 <= t < tg + 0.45:  # "pop" sparkle
                k = (t - tg - 0.3) / 0.15
                c.save()
                c.translate(cx_ + ox * 0.95, oy * 0.95)
                for j in range(8):
                    a = j / 8 * TAU
                    c.move_to(math.cos(a) * 40 * (1 + k), math.sin(a) * 40 * (1 + k))
                    c.line_to(math.cos(a) * 80 * (1 + k), math.sin(a) * 80 * (1 + k))
                src(c, (1, 0.95, 0.5, 1 - k))
                c.set_line_width(8)
                c.stroke()
                c.restore()
    F.blur(2.0)
    F.hero(cam, fg)
    speed_lines(F.ctx, t, 0.35)


KX = 2380.0          # Kevin's spot in the market for the rest of the film
CART_X = KX + 360
OPA_X = KX - 430


def market_static(F, cam, t, opa_visible=False):
    F.draw(cam, lambda c: market_world(c, cam, t))
    F.grey(1.0)


def kevin_lotto_kw(t):
    relax = ss(TL.LOTTO_POSE, TL.LOTTO_POSE + 0.35, t)
    return dict(expr='smug', arm_b=(lerp(30, -28, relax), lerp(20, 95, relax)),
                arm_f=(lerp(75, 62, relax), lerp(-8, 4, relax)), lean=-7 * relax,
                head_tilt=-6 * relax + math.sin(t * 2) * 1.5)


def shot_lotto(F, t):
    """'Das ist ja besser als Lotto!' – smug pose with the overloaded cart."""
    z = lerp(1.25, 1.42, ss(TL.LOTTO_POSE, TL.H1, t))
    cam = Cam(KX + 190, -620, z)
    market_static(F, cam, t)

    def fg(c):
        cart(c, CART_X, 0, 0.95, contents=cart_contents(t, n=7))
        kevin(c, t, KX, 0, 1.0, **kevin_lotto_kw(t))
    F.blur(3.5)
    F.hero(cam, fg)
    dust(F.ctx, t, seed=7)


def shot_throat(F, t):
    """Off-screen throat clear: Kevin's grin freezes, snap zoom on his face."""
    snap = back_out(clamp((t - TL.H1) / 0.25))
    z = lerp(1.42, 3.4, snap) + 0.08 * (t - TL.H1)
    cam = Cam(lerp(KX + 190, KX + 18, snap), lerp(-620, -700, snap), z)
    cam = cam.shaken(14 * math.exp(-max(0, t - TL.H1) * 6), t)
    market_static(F, cam, t)
    dart = 0
    if t > TL.H1 + 0.5:
        dart = 0.95 * (1 if int((t - TL.H1) * 2.2) % 2 == 0 else -1)
    kw = kevin_lotto_kw(t)
    kw.update(expr='shock' if t > TL.H1 + 0.08 else 'smug', mouth=0.0, look=(dart, 0),
              brow_extra=6 * math.sin(t * 18) * (t > TL.H1 + 0.08))
    F.blur(lerp(3.5, 8, snap))
    F.hero(cam, lambda c: (cart(c, CART_X, 0, 0.95, contents=cart_contents(t, n=7)), kevin(c, t, KX, 0, 1.0, **kw)))


def shot_tick(F, t):
    """'Sie haben noch zehn Sekunden.' – sweat, gulp, slow turn."""
    u = t - TL.TICK_SHOT
    z = 3.0 + 0.18 * u
    rot = -0.05 * ss(0, 2.0, u)
    cam = Cam(KX + 10, -700, z, rot)
    market_static(F, cam, t)
    turn_k = ss(TL.TURN_A, TL.TURN_B, t)
    face = 1 if turn_k < 0.5 else -1
    turn = lerp(0, -1.0, turn_k) if face == 1 else lerp(1.0, 0.0, (turn_k - 0.5) * 2)
    kw = kevin_lotto_kw(t)
    lower = ss(TL.TICK_SHOT, TL.TICK_SHOT + 0.5, t)
    kw.update(expr='nervous', mouth=0.0, sweat=clamp(u / 1.6), turn=turn * 0.4, face=face,
              look=(-0.9 if face == 1 else 0.9, 0) if turn_k > 0.05 else (0, 0),
              arm_b=(lerp(kw['arm_b'][0], 10, lower), lerp(kw['arm_b'][1], 20, lower)),
              arm_f=(lerp(kw['arm_f'][0], 10, lower), lerp(kw['arm_f'][1], 30, lower)),
              squash=1 - 0.04 * math.exp(-((t - TL.GULP) * 10) ** 2))
    F.blur(8)
    F.hero(cam, lambda c: kevin(c, t, KX, 0, 1.0, **kw), ga=0.45)
    dust(F.ctx, t, seed=7)


def opa_kw(t, **kw):
    base = dict(arm_f=(40, 95), arm_b=(30, 90), expr='calm')
    base.update(kw)
    return base


def shot_reveal(F, t):
    """'Ä-ähm… WER sind Sie?!' – Kevin sees nobody… tilt down to the tiny old man."""
    tilt = ss(TL.TILT_A, TL.TILT_B, t)
    two = t >= TL.WER
    if not two:
        cam = Cam(lerp(KX - 260, OPA_X + 60, tilt), lerp(-720, -330, tilt), lerp(1.7, 1.75, tilt))
    else:
        u = t - TL.WER
        cam = Cam(KX - 230, -470, 1.22 + 0.03 * u)
        cam = cam.shaken(10 * math.exp(-u * 6), t)
    market_static(F, cam, t)

    def fg(c):
        opa(c, t, OPA_X, 0, **opa_kw(t, look=(0.6, -0.5)))
        opa_hourglass(c, t, OPA_X, 0, OPA_S)
        kw = dict(face=-1, expr='nervous' if not two else 'shock', sweat=1.0,
                  look=(0.1, 0.1 + 0.9 * tilt) if not two else (0.3, 0.9),
                  head_tilt=lerp(0, 14, tilt) if not two else 18, arm_b=(10, 20), arm_f=(10, 30))
        if two:
            kw.update(arm_f=(30, 90), lean=-6)
        kevin(c, t, KX, 0, 1.0, **kw)
    F.blur(4.5)
    F.hero(cam, fg)
    dust(F.ctx, t, seed=7)


def shot_abgelaufen(F, t):
    """'Ihre Zeit ist abgelaufen.' – hourglass raised; insert of the last grain."""
    insert = t >= TL.INSERT_A
    raise_ = ss(TL.H2, TL.H2 + 0.5, t)
    if not insert:
        cam = Cam(OPA_X + 120, -420, 1.55 + 0.05 * (t - TL.H2))
    else:
        u = t - TL.INSERT_A
        hx, hy = OPA_X + 66 * OPA_S, -lerp(230, 420, 1.0) * OPA_S
        cam = Cam(hx, hy, 4.2 + 0.25 * u)
    market_static(F, cam, t)

    def fg(c):
        opa(c, t, OPA_X, 0, **opa_kw(t, arm_f=(lerp(40, 150, raise_), lerp(95, 30, raise_)),
                                     arm_b=(lerp(30, 140, raise_), lerp(90, 40, raise_)), look=(0.6, -0.6)))
        opa_hourglass(c, t, OPA_X, 0, OPA_S, raise_=raise_, glow=0.4 if insert else 0.0)
        kevin(c, t, KX, 0, 1.0, face=-1, expr='nervous', sweat=1.0, look=(0.3, 0.8), head_tilt=16,
              arm_b=(10, 20), arm_f=(30, 90))
    F.blur(9 if insert else 4.5)
    F.hero(cam, fg, ga=0.75 if insert else 0.6)
    if insert and sand_left(t) <= 0:
        # little "stop" flash when the last grain lands
        k = clamp((t - TL.SAND_END) / 0.2)
        F.ctx.save()
        F.ctx.identity_matrix()
        F.ctx.set_source_rgba(1, 1, 1, 0.35 * (1 - k))
        F.ctx.paint()
        F.ctx.restore()
    dust(F.ctx, t, seed=7)


def shot_stillstand(F, t):
    """'Ab jetzt stehen SIE still.' – hourglass flip, Kevin turns to grey stone."""
    u = t - TL.STILL_SHOT
    flip = ss(TL.SIE - 0.05, TL.SIE + 0.3, t)
    frozen_at = TL.KEVIN_FREEZE
    cam = Cam(KX - 200, -470, 1.18 + 0.05 * u)
    if t > frozen_at:
        cam = cam.shaken(30 * math.exp(-(t - frozen_at) * 5), t)
    F.draw(cam, lambda c: market_world(c, cam, t))
    F.grey(1.0)
    panic = ss(TL.STILL_SHOT, TL.STILL_SHOT + 0.4, t)
    tt = min(t, frozen_at)  # Kevin's own clock stops
    kw = dict(face=-1, expr='panic', sweat=1.0, look=(0.3, 0.8), head_tilt=16,
              arm_b=(lerp(10, -160, panic), lerp(20, 10, panic)), arm_f=(lerp(30, 160, panic), lerp(90, 10, panic)),
              mouth=0.6 + 0.25 * math.sin(tt * 30), squash=1 + 0.02 * math.sin(tt * 40), lean=-4)
    hx, hy = OPA_X + 66 * OPA_S, -lerp(230, 420, 1.0) * OPA_S
    sx, sy = cam.to_screen(hx, hy)
    F.blur(4.5)
    if t < frozen_at:
        F.hero(cam, lambda c: (cart(c, CART_X, 0, 0.95, contents=cart_contents(t, n=7)),
                               kevin(c, tt, KX, 0, 1.0, **kw)), ga=0.55)
    else:
        R = (t - frozen_at) * 4200
        F.hero(cam, lambda c: (cart(c, CART_X, 0, 0.95, contents=cart_contents(t, n=7)),
                                kevin(c, tt, KX, 0, 1.0, **kw)),
                grey=1.0, mask=ring_mask(sx, sy, R, 80), ga=0.55 * (1 - ss(frozen_at, frozen_at + 0.4, t)))

    def fg(c):
        opa(c, t, OPA_X, 0, **opa_kw(t, arm_f=(150, 30), arm_b=(140, 40), look=(0.6, -0.6),
                                     expr='smirk' if t > TL.SIE else 'calm'))
        opa_hourglass(c, t, OPA_X, 0, OPA_S, raise_=1.0, flip=flip, glow=flip * (1 - ss(frozen_at, frozen_at + 0.6, t)))
    F.hero(cam, fg, glow=(1.0, 0.85, 0.4), ga=0.6 + 0.4 * flip)
    if t > frozen_at:
        R = (t - frozen_at) * 4200
        time_ring(F.ctx, sx, sy, R, clamp(1.2 - R / 2600), t)
    dust(F.ctx, t, seed=7)


def opa_exit_x(t):
    return kf(t, [(TL.H3, OPA_X), (TL.PAT, KX - 70), (TL.PAT + 0.55, KX - 70), (TL.PUSH, CART_X - 300),
                  (TL.END, CART_X + 120)], ease=ss)


def shot_finale(F, t):
    """'Immer diese Anfänger.' – Opa pats the frozen Kevin and rolls off with the cart."""
    u = t - TL.H3
    ox = opa_exit_x(t)
    pushing = t >= TL.PUSH
    cam = Cam(lerp(KX + 60, KX + 330, ss(TL.PUSH, TL.END, t)), -500, 1.05 + 0.02 * u)
    F.draw(cam, lambda c: market_world(c, cam, t))
    F.grey(1.0)
    frozen_t = TL.KEVIN_FREEZE
    kw = dict(face=-1, expr='panic', sweat=1.0, look=(0.3, 0.8), head_tilt=16,
              arm_b=(-160, 10), arm_f=(160, 10), mouth=0.6 + 0.25 * math.sin(frozen_t * 30),
              squash=1 + 0.02 * math.sin(frozen_t * 40), lean=-4)
    cart_x = CART_X if not pushing else ox + 300
    F.blur(3.0)
    F.layer(cam, lambda c: kevin(c, frozen_t, KX, 0, 1.0, **kw), grey=1.0)

    def fg(c):
        cart(c, cart_x, 0, 0.95, contents=cart_contents(t, n=7), wheel=cart_x / 20)
        moving = (TL.H3 + 0.05 < t < TL.PAT) or pushing
        pat = TL.PAT < t < TL.PAT + 0.55
        if pushing:
            okw = opa_kw(t, arm_f=(150, -10), arm_b=(140, 0), expr='smirk')
        elif pat:
            k = (t - TL.PAT) / 0.55
            okw = opa_kw(t, arm_f=(120 + 25 * math.sin(k * TAU * 2), 10), expr='smirk', look=(0.3, -0.9))
        else:
            okw = opa_kw(t, expr='smirk')
        if t > TL.LOOKBACK:
            okw.update(face=-1, expr='wink' if t > TL.LOOKBACK + 0.35 else 'smirk', look=(0.6, 0))
        if moving:
            okw.update(walk=ox / 9.0, stride=26, lift=14)
        hg_x = ox
        opa(c, t, ox, 0, **okw)
        if not pushing:
            opa_hourglass(c, t, ox, 0, OPA_S, flip=1.0, raise_=0.0)
        else:
            c.save()
            c.translate(ox - 40, -250)
            c.rotate(math.pi)
            hourglass(c, 0.4, sand=1.0, running=False)
            c.restore()
    F.hero(cam, fg, glow=(1.0, 0.85, 0.4), ga=0.6)
    dust(F.ctx, t, seed=7)


SHOTS = [
    (0.0, shot_hook),
    (TL.S2A, shot_walk),
    (TL.S2B, shot_coffee),
    (TL.WHIP, shot_whip),
    (TL.MARKET, shot_run),
    (TL.LOTTO_POSE, shot_lotto),
    (TL.H1, shot_throat),
    (TL.TICK_SHOT, shot_tick),
    (TL.REVEAL, shot_reveal),
    (TL.H2, shot_abgelaufen),
    (TL.STILL_SHOT, shot_stillstand),
    (TL.H3, shot_finale),
]


# ============================================================ post
def post(F, t):
    ctx = F.ctx
    ctx.save()
    ctx.identity_matrix()
    market = t >= TL.MARKET - 0.15
    # colour grade wash
    if not market:
        ctx.set_source_rgba(1.0, 0.75, 0.45, 0.06)
    else:
        ctx.set_source_rgba(0.55, 0.85, 1.0, 0.05)
    ctx.paint()
    # vignette
    g = cairo.RadialGradient(W / 2, H * 0.47, H * 0.28, W / 2, H * 0.5, H * 0.78)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.02, 0.0, 0.05, 0.55)
    ctx.set_source(g)
    ctx.paint()
    # tension: darker edges while the clock ticks
    ten = ss(TL.H1, TL.TICK_SHOT, t) * (1 - ss(TL.STILL_SHOT + 2.4, TL.H3, t))
    if ten > 0:
        g = cairo.RadialGradient(W / 2, H * 0.42, H * 0.2, W / 2, H * 0.45, H * 0.65)
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(1, 0, 0.02, 0.08, 0.5 * ten)
        ctx.set_source(g)
        ctx.paint()
    # freeze flashes
    for ft, dur, a in ((TL.FREEZE, 0.12, 0.9), (TL.KEVIN_FREEZE, 0.12, 0.8)):
        if ft <= t < ft + dur:
            ctx.set_source_rgba(0.9, 0.97, 1, a * (1 - (t - ft) / dur))
            ctx.paint()
    # fade in from black only for the very first frames (hard hook) / fade out at the end
    if t > TL.END - 0.12:
        ctx.set_source_rgba(0, 0, 0, clamp((t - (TL.END - 0.12)) / 0.12))
        ctx.paint()
    ctx.restore()
    a = np_view(F.surf)
    # chromatic 'hit' on each freeze
    for ft in (TL.FREEZE, TL.KEVIN_FREEZE):
        if ft <= t < ft + 0.25:
            d = int(round(18 * (1 - (t - ft) / 0.25)))
            if d > 0:
                a[..., 2] = np.roll(a[..., 2], d, axis=1)
                a[..., 0] = np.roll(a[..., 0], -d, axis=1)
    # grain
    gidx = int(t * FPS) % len(GRAIN)
    rgb = a[..., :3].astype(np.int16) + GRAIN[gidx]
    a[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    F.surf.mark_dirty()


DRAW_FPS = 15  # characters & world animated "on twos" like hand-drawn cartoons
SMOOTH = [(TL.WHIP, TL.MARKET)]  # whip-pan stays on ones


def base_time(i):
    t = i / FPS
    if any(a <= t < b for a, b in SMOOTH):
        return t, i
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


def render_frame(i):
    tb, key = base_time(i)
    F = draw_base(tb, key)
    post(F, i / FPS)
    a = np_view(F.surf)
    return a[..., [2, 1, 0]].tobytes()  # BGRA -> RGB


def render_pair(j):
    """Frames 2j and 2j+1 share one drawing when on twos."""
    out = []
    cache = {}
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


def main():
    os.makedirs(BUILD, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        os.makedirs(os.path.join(BUILD, 'stills'), exist_ok=True)
        for ts in sys.argv[2:]:
            t = float(ts)
            data = render_frame(int(round(t * FPS)))
            arr = np.frombuffer(data, np.uint8).reshape(H, W, 3)
            p = os.path.join(BUILD, 'stills', f'still_{t:05.2f}.png')
            from PIL import Image
            Image.fromarray(arr).save(p)
            print(p)
        return
    n = int(round(TL.END * FPS))
    audio = TL.build_audio(os.path.join(BUILD, 'mix.wav'))
    tmp = os.path.join(BUILD, 'video_noaudio.mp4')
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
