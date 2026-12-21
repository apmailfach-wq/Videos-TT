"""Figuren für „Kino 1927 vs. 2027“: dieselbe Familie wie in src/kino2 (Oma, Kevin, Tante, Opa Ralf),
einmal im 20er-Jahre-Look (oben, 1927) und einmal heute (unten, 2027) – plus neue Nebenfiguren."""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kino', 'lib'))
import cairo  # noqa: E402
from cartoon import C, OUT, figure, person_style, fs, ell, rrect, poly, src, mix  # noqa: E402,F401

_spec = importlib.util.spec_from_file_location('kino2r', os.path.join(HERE, '..', 'kino2', 'render.py'))
K2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K2)

OMA, KEV, TANTE, RALF = K2.OMA, K2.KEV, K2.TANTE, K2.RALF


# ------------------------------------------------------------------ Hüte & Kopfschmuck (head_extra)
def bowler(col='#2b2522'):
    def f(ctx, cx, cy, rx, ry, lw):
        ell(ctx, cx, cy - ry * 0.72, rx * 1.18, ry * 0.16)
        fs(ctx, C(col), lw)
        ctx.new_path()
        ctx.move_to(cx - rx * 0.78, cy - ry * 0.7)
        ctx.curve_to(cx - rx * 0.84, cy - ry * 1.55, cx + rx * 0.84, cy - ry * 1.55, cx + rx * 0.78, cy - ry * 0.7)
        ctx.close_path()
        fs(ctx, C(col), lw)
        ctx.rectangle(cx - rx * 0.79, cy - ry * 0.9, rx * 1.58, ry * 0.15)
        src(ctx, C('#6b5a4a'))
        ctx.fill()
        ctx.move_to(cx - rx * 0.4, cy - ry * 1.28)
        ctx.curve_to(cx - rx * 0.2, cy - ry * 1.38, cx + rx * 0.1, cy - ry * 1.38, cx + rx * 0.25, cy - ry * 1.33)
        src(ctx, (1, 1, 1, 0.35))
        ctx.set_line_width(lw * 1.2)
        ctx.stroke()
    return f


def flatcap(col='#6d5a44'):
    def f(ctx, cx, cy, rx, ry, lw):
        ctx.new_path()
        ctx.move_to(cx - rx * 1.02, cy - ry * 0.45)
        ctx.curve_to(cx - rx * 1.05, cy - ry * 1.35, cx + rx * 1.1, cy - ry * 1.4, cx + rx * 1.06, cy - ry * 0.5)
        ctx.close_path()
        fs(ctx, C(col), lw)
        ctx.new_path()
        ctx.move_to(cx + rx * 0.2, cy - ry * 0.52)
        ctx.curve_to(cx + rx * 0.9, cy - ry * 0.62, cx + rx * 1.45, cy - ry * 0.5, cx + rx * 1.45, cy - ry * 0.38)
        ctx.curve_to(cx + rx * 1.1, cy - ry * 0.3, cx + rx * 0.5, cy - ry * 0.36, cx + rx * 0.2, cy - ry * 0.42)
        ctx.close_path()
        fs(ctx, mix(C(col), (0, 0, 0, 1), 0.2), lw)
        ell(ctx, cx, cy - ry * 1.1, rx * 0.1, ry * 0.07)
        fs(ctx, mix(C(col), (0, 0, 0, 1), 0.3), lw * 0.7)
    return f


def cloche(col='#8a4b6e', flower='#f2d5a0'):
    def f(ctx, cx, cy, rx, ry, lw):
        ctx.new_path()
        ctx.move_to(cx - rx * 1.12, cy - ry * 0.18)
        ctx.curve_to(cx - rx * 1.2, cy - ry * 1.5, cx + rx * 1.2, cy - ry * 1.5, cx + rx * 1.12, cy - ry * 0.18)
        ctx.curve_to(cx + rx * 0.6, cy - ry * 0.42, cx - rx * 0.6, cy - ry * 0.42, cx - rx * 1.12, cy - ry * 0.18)
        ctx.close_path()
        fs(ctx, C(col), lw)
        ctx.new_path()
        ctx.move_to(cx - rx * 1.0, cy - ry * 0.5)
        ctx.curve_to(cx - rx * 0.5, cy - ry * 0.72, cx + rx * 0.5, cy - ry * 0.72, cx + rx * 1.0, cy - ry * 0.5)
        src(ctx, mix(C(col), (0, 0, 0, 1), 0.35))
        ctx.set_line_width(lw * 2.2)
        ctx.stroke()
        for k in range(5):
            a = k / 5 * math.tau
            ell(ctx, cx + rx * 0.72 + math.cos(a) * 16, cy - ry * 0.62 + math.sin(a) * 16, 12, 12)
            fs(ctx, C(flower), lw * 0.6)
        ell(ctx, cx + rx * 0.72, cy - ry * 0.62, 9, 9)
        fs(ctx, C('#c0392b'), lw * 0.6)
    return f


def headband(col='#1f1f28', feather='#f4efe6'):
    def f(ctx, cx, cy, rx, ry, lw):
        ctx.new_path()
        ctx.move_to(cx - rx * 1.0, cy - ry * 0.42)
        ctx.curve_to(cx - rx * 0.5, cy - ry * 0.68, cx + rx * 0.5, cy - ry * 0.68, cx + rx * 1.0, cy - ry * 0.42)
        src(ctx, OUT)
        ctx.set_line_width(lw * 4.6)
        ctx.stroke()
        ctx.move_to(cx - rx * 1.0, cy - ry * 0.42)
        ctx.curve_to(cx - rx * 0.5, cy - ry * 0.68, cx + rx * 0.5, cy - ry * 0.68, cx + rx * 1.0, cy - ry * 0.42)
        src(ctx, C(col))
        ctx.set_line_width(lw * 3)
        ctx.stroke()
        ctx.new_path()
        ctx.move_to(cx - rx * 0.55, cy - ry * 0.62)
        ctx.curve_to(cx - rx * 0.9, cy - ry * 1.3, cx - rx * 0.5, cy - ry * 1.7, cx - rx * 0.2, cy - ry * 1.85)
        ctx.curve_to(cx - rx * 0.3, cy - ry * 1.4, cx - rx * 0.35, cy - ry * 1.0, cx - rx * 0.4, cy - ry * 0.64)
        ctx.close_path()
        fs(ctx, C(feather), lw * 0.8)
        ell(ctx, cx - rx * 0.48, cy - ry * 0.62, 14, 14)
        fs(ctx, C('#e8c547'), lw * 0.7)
    return f


def combine(*fns):
    def f(*a):
        for fn in fns:
            if fn:
                fn(*a)
    return f


# ------------------------------------------------------------------ 1927-Versionen der Familie
OMA27 = dict(OMA, top=C('#5e4a6e'), top_kind='dress', pearls=True)
KEV27 = dict(KEV, top=C('#e8e2d4'), top_kind='shirt', bottom=C('#5a4a3a'), stubble=False)
TANTE27 = dict(TANTE, top=C('#3f6e5a'), top_kind='dress', pearls=True)
RALF27 = dict(RALF, top=C('#4a4440'), top_kind='suit', tie=C('#7a2a2a'))
HAT = dict(oma=cloche(), kevin=flatcap(), tante=headband(), ralf=bowler())

# ------------------------------------------------------------------ neue Nebenfiguren
# Hilde, Kartenverkäuferin 1927
HILDE = person_style(51, hair_style='bob', hair=C('#2a1a12'), top=C('#7a2f3a'), top_kind='dress',
                     skin=C('#f3c9a8'), detail=2, head_rx=90, head_ry=96, eye_scale=0.9, lashes=True)
# Herr Albert, Kinopianist 1927
ALBERT = person_style(52, hair_style='gent', hair=C('#1e1a18'), top=C('#25232a'), top_kind='suit',
                      tie=C('#f4f4f4'), skin=C('#efc09c'), detail=2, head_rx=92, head_ry=98, eye_scale=0.85,
                      mustache=True, mustache_col=C('#1e1a18'), normal_brows=True)
