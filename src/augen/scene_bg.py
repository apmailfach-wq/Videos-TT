"""Realistischer (gemalter) Hintergrund + Tisch für den Augen-Trend.

Der statische Raum wird einmal hochaufgelöst gemalt und leicht weichgezeichnet
(Tiefenunschärfe wie bei einer echten Kamera). Animiert werden nur Lichter,
Schnee und Kerzen darüber.
"""
import math
import random

import cairo
import numpy as np
from PIL import Image, ImageFilter

from cartoon import C, OUT, fs, ell, rrect, poly, src

# Rasterbereich in Weltkoordinaten
X0, Y0, X1, Y1 = -640, -1160, 700, 330
RS = 3.0          # Pixel pro Welteinheit
WIN = (-400, -840, 290, 420)      # Fenster x, y, w, h
TREE = (410, -40, -1010)          # Baum: x, Fuß-y, Spitze-y

LIGHTS = []       # (x, y, farbe, phase) für animierte Lichterkette
_BG = None


def _lin(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, c in stops:
        g.add_color_stop_rgba(o, *c) if len(c) == 4 else g.add_color_stop_rgb(o, *c)
    return g


def _rad(cx, cy, r0, r1, stops, cx1=None, cy1=None):
    g = cairo.RadialGradient(cx, cy, r0, cx if cx1 is None else cx1, cy if cy1 is None else cy1, r1)
    for o, c in stops:
        g.add_color_stop_rgba(o, *c) if len(c) == 4 else g.add_color_stop_rgb(o, *c)
    return g


def tree_hw(y):
    """Halbe Baumbreite auf Höhe y (Etagen mit eingezogenen Spitzen)."""
    tx, yb, yt = TREE
    f = (y - yt) / (yb - yt)
    if f < 0 or f > 1:
        return 0
    p = (f * 5.2) % 1
    return 345 * f ** 0.95 * (0.66 + 0.34 * p ** 0.7) + 6


# ------------------------------------------------------------------ Wand
def _wall(ctx):
    ctx.rectangle(X0, Y0, X1 - X0, Y1 - Y0)
    ctx.set_source(_lin(0, Y0, 0, -250, [(0, (0.62, 0.47, 0.36)), (0.55, (0.86, 0.72, 0.56)),
                                          (1, (0.92, 0.79, 0.62))]))
    ctx.fill()
    # Damast-Muster
    rnd = random.Random(2)
    for gx in range(int(X0 / 60) - 1, int(X1 / 60) + 2):
        for gy in range(int(Y0 / 80) - 1, 0):
            x = gx * 60 + (30 if gy % 2 else 0)
            y = gy * 80
            ctx.save()
            ctx.translate(x, y)
            ctx.new_path()
            ctx.move_to(0, -22)
            ctx.curve_to(12, -10, 12, 10, 0, 22)
            ctx.curve_to(-12, 10, -12, -10, 0, -22)
            src(ctx, (0.55, 0.38, 0.25, 0.07 + 0.02 * rnd.random()))
            ctx.fill()
            ell(ctx, 0, 0, 3.5, 3.5)
            src(ctx, (1, 0.95, 0.8, 0.10))
            ctx.fill()
            ctx.restore()
    for k in range(int(X0 / 120) - 1, int(X1 / 120) + 2):
        ctx.rectangle(k * 120 - 2, Y0, 4, 900)
        src(ctx, (1, 0.96, 0.85, 0.10))
        ctx.fill()
    # Holzvertäfelung unten
    wy = -300
    ctx.rectangle(X0, wy, X1 - X0, Y1 - wy)
    ctx.set_source(_lin(0, wy, 0, 300, [(0, (0.42, 0.25, 0.14)), (1, (0.26, 0.14, 0.08))]))
    ctx.fill()
    rnd = random.Random(7)
    for k in range(260):     # Maserung
        y = wy + rnd.uniform(10, 600)
        x = rnd.uniform(X0, X1)
        ctx.move_to(x, y)
        ctx.curve_to(x + 40, y + rnd.uniform(-3, 3), x + 80, y + rnd.uniform(-3, 3), x + rnd.uniform(90, 200), y)
        src(ctx, (0.15, 0.07, 0.03, 0.12))
        ctx.set_line_width(1.6)
        ctx.stroke()
    for px in range(-640, 700, 230):
        rrect(ctx, px + 22, wy + 50, 186, 520, 6)
        src(ctx, (0.18, 0.09, 0.04, 0.35))
        ctx.set_line_width(5)
        ctx.stroke()
        rrect(ctx, px + 26, wy + 54, 186, 520, 6)
        src(ctx, (1, 0.8, 0.6, 0.10))
        ctx.set_line_width(2)
        ctx.stroke()
    # Zierleiste
    ctx.rectangle(X0, wy - 16, X1 - X0, 26)
    ctx.set_source(_lin(0, wy - 16, 0, wy + 10, [(0, (0.62, 0.40, 0.24)), (0.4, (0.80, 0.58, 0.38)),
                                                 (1, (0.30, 0.16, 0.08))]))
    ctx.fill()
    ctx.rectangle(X0, wy + 10, X1 - X0, 14)
    src(ctx, (0, 0, 0, 0.25))
    ctx.fill()


# ------------------------------------------------------------------ Fenster
def _window(ctx):
    wx, wy, ww, wh = WIN
    ctx.save()
    ctx.rectangle(wx, wy, ww, wh)
    ctx.clip()
    ctx.rectangle(wx, wy, ww, wh)
    ctx.set_source(_lin(0, wy, 0, wy + wh, [(0, (0.03, 0.05, 0.16)), (0.7, (0.12, 0.16, 0.34)),
                                             (1, (0.22, 0.24, 0.42))]))
    ctx.fill()
    rnd = random.Random(11)
    for k in range(60):
        ell(ctx, wx + rnd.uniform(0, ww), wy + rnd.uniform(0, wh * 0.5), 0.9, 0.9)
        src(ctx, (1, 1, 1, rnd.uniform(0.3, 0.9)))
        ctx.fill()
    mx, my = wx + ww * 0.72, wy + 70
    ell(ctx, mx, my, 120, 120)
    ctx.set_source(_rad(mx, my, 10, 120, [(0, (1, 1, 0.9, 0.35)), (1, (1, 1, 0.9, 0))]))
    ctx.fill()
    ell(ctx, mx, my, 24, 24)
    ctx.set_source(_rad(mx - 6, my - 6, 2, 26, [(0, (1, 1, 0.97)), (1, (0.86, 0.88, 0.95))]))
    ctx.fill()
    # Hügel
    ctx.move_to(wx, wy + wh * 0.62)
    ctx.curve_to(wx + 80, wy + wh * 0.52, wx + 180, wy + wh * 0.66, wx + ww, wy + wh * 0.55)
    ctx.line_to(wx + ww, wy + wh)
    ctx.line_to(wx, wy + wh)
    ctx.set_source(_lin(0, wy + wh * 0.5, 0, wy + wh, [(0, (0.80, 0.85, 0.95)), (1, (0.55, 0.62, 0.80))]))
    ctx.fill()
    # Häuser mit warmem Licht
    for hx, hw, hh in ((wx + 20, 60, 50), (wx + 95, 75, 62), (wx + 190, 55, 46)):
        base = wy + wh * 0.74
        ctx.rectangle(hx, base - hh, hw, hh)
        src(ctx, (0.20, 0.18, 0.28))
        ctx.fill()
        poly(ctx, [(hx - 8, base - hh), (hx + hw / 2, base - hh - 32), (hx + hw + 8, base - hh)])
        src(ctx, (0.93, 0.95, 1.0))
        ctx.fill()
        for k in range(2):
            fx = hx + 10 + k * (hw - 30)
            ctx.rectangle(fx, base - hh + 16, 12, 14)
            src(ctx, (1, 0.78, 0.35))
            ctx.fill()
            ell(ctx, fx + 6, base - hh + 23, 18, 16)
            src(ctx, (1, 0.75, 0.3, 0.18))
            ctx.fill()
    # Tannen im Schnee
    for fx, fh in ((wx + 165, 70), (wx + 255, 95), (wx + 8, 60)):
        base = wy + wh * 0.82
        for k in range(3):
            w = fh * (0.45 - k * 0.11)
            y0 = base - k * fh * 0.28
            poly(ctx, [(fx - w, y0), (fx + w, y0), (fx, y0 - fh * 0.45)])
            src(ctx, (0.10, 0.22, 0.20))
            ctx.fill()
            poly(ctx, [(fx - w * 0.6, y0 - fh * 0.16), (fx, y0 - fh * 0.45), (fx + w * 0.5, y0 - fh * 0.2)])
            src(ctx, (0.9, 0.93, 1, 0.85))
            ctx.fill()
    ctx.restore()
    # Rahmen + Sprossen
    for (x, y, w, h) in ((wx - 16, wy - 16, ww + 32, 16), (wx - 16, wy + wh, ww + 32, 16),
                         (wx - 16, wy, 16, wh), (wx + ww, wy, 16, wh),
                         (wx + ww / 2 - 6, wy, 12, wh), (wx, wy + wh * 0.45 - 6, ww, 12)):
        ctx.rectangle(x, y, w, h)
        ctx.set_source(_lin(x, y, x + w, y + h, [(0, (0.97, 0.95, 0.90)), (1, (0.80, 0.77, 0.72))]))
        ctx.fill()
    # Fensterbank mit Schnee außen
    ctx.rectangle(wx, wy + wh - 16, ww, 16)
    src(ctx, (0.95, 0.97, 1, 0.9))
    ctx.fill()
    ctx.rectangle(wx - 34, wy + wh + 12, ww + 68, 22)
    ctx.set_source(_lin(0, wy + wh + 12, 0, wy + wh + 34, [(0, (0.98, 0.96, 0.92)), (1, (0.72, 0.68, 0.62))]))
    ctx.fill()
    ctx.rectangle(wx - 34, wy + wh + 34, ww + 68, 20)
    src(ctx, (0, 0, 0, 0.2))
    ctx.fill()
    # Vorhänge (Samt mit Falten)
    for side in (-1, 1):
        cx0 = wx - 30 if side < 0 else wx + ww + 30
        ctx.new_path()
        top = wy - 70
        if side < 0:
            ctx.move_to(cx0 - 95, top)
            ctx.line_to(cx0 + 55, top)
            ctx.curve_to(cx0 + 40, wy + 140, cx0 - 10, wy + 210, cx0 + 25, wy + wh + 120)
            ctx.line_to(cx0 - 95, wy + wh + 120)
        else:
            ctx.move_to(cx0 + 95, top)
            ctx.line_to(cx0 - 55, top)
            ctx.curve_to(cx0 - 40, wy + 140, cx0 + 10, wy + 210, cx0 - 25, wy + wh + 120)
            ctx.line_to(cx0 + 95, wy + wh + 120)
        ctx.close_path()
        stops = []
        for k in range(9):
            stops.append((k / 8, (0.55, 0.06, 0.09) if k % 2 == 0 else (0.30, 0.02, 0.05)))
        ctx.set_source(_lin(cx0 - 95, 0, cx0 + 95, 0, stops))
        ctx.fill()
        # Raffhalter
        ell(ctx, cx0 + side * -8, wy + 205, 34, 12, rot=0.2 * side)
        ctx.set_source(_lin(0, wy + 195, 0, wy + 217, [(0, (1, 0.85, 0.4)), (1, (0.6, 0.4, 0.1))]))
        ctx.fill()
    # Volant
    ctx.rectangle(wx - 140, wy - 90, ww + 280, 40)
    ctx.set_source(_lin(0, wy - 90, 0, wy - 50, [(0, (0.6, 0.08, 0.1)), (1, (0.32, 0.02, 0.05))]))
    ctx.fill()
    ctx.rectangle(wx - 140, wy - 54, ww + 280, 6)
    src(ctx, (0.95, 0.75, 0.3))
    ctx.fill()


# ------------------------------------------------------------------ Bild an der Wand
def _painting(ctx):
    x, y, w, h = -40, -800, 230, 170
    ctx.rectangle(x - 8, y - 4, w + 30, h + 30)
    src(ctx, (0, 0, 0, 0.25))
    ctx.fill()
    ctx.rectangle(x - 18, y - 18, w + 36, h + 36)
    ctx.set_source(_lin(x - 18, y - 18, x + w + 18, y + h + 18,
                        [(0, (0.95, 0.78, 0.38)), (0.5, (0.62, 0.44, 0.16)), (1, (0.90, 0.72, 0.34))]))
    ctx.fill()
    ctx.rectangle(x, y, w, h)
    ctx.set_source(_lin(0, y, 0, y + h, [(0, (0.55, 0.65, 0.80)), (0.6, (0.85, 0.80, 0.75)),
                                         (1, (0.70, 0.62, 0.55))]))
    ctx.fill()
    ctx.move_to(x, y + h * 0.7)
    ctx.line_to(x + w * 0.3, y + h * 0.35)
    ctx.line_to(x + w * 0.5, y + h * 0.55)
    ctx.line_to(x + w * 0.75, y + h * 0.25)
    ctx.line_to(x + w, y + h * 0.6)
    ctx.line_to(x + w, y + h)
    ctx.line_to(x, y + h)
    ctx.set_source(_lin(0, y + h * 0.25, 0, y + h, [(0, (0.92, 0.94, 0.98)), (1, (0.45, 0.50, 0.55))]))
    ctx.fill()
    for k in range(7):
        fx = x + 20 + k * 32
        poly(ctx, [(fx - 9, y + h - 10), (fx + 9, y + h - 10), (fx, y + h - 46 - 6 * (k % 3))])
        src(ctx, (0.15, 0.28, 0.22))
        ctx.fill()


# ------------------------------------------------------------------ Girlande oben
def _top_garland(ctx):
    rnd = random.Random(5)
    pts = []
    for k in range(5):
        xa = X0 + k * 300
        for i in range(60):
            u = i / 60
            pts.append((xa + u * 300, -960 + 70 * math.sin(math.pi * u)))
    for (x, y) in pts:
        for j in range(5):
            a = rnd.uniform(0, math.tau)
            l = rnd.uniform(10, 22)
            ctx.move_to(x, y)
            ctx.line_to(x + math.cos(a) * l, y + math.sin(a) * l)
            g = rnd.uniform(0.15, 0.40)
            src(ctx, (g * 0.4, g, g * 0.5))
            ctx.set_line_width(2.4)
            ctx.stroke()
    for k in range(6):
        x = X0 + k * 300
        _bow(ctx, x, -955)
    for k in range(10):
        x = X0 + 150 + k * 150
        u = ((x - X0) % 300) / 300
        y = -960 + 70 * math.sin(math.pi * u) + 26
        _bauble(ctx, x, y, 15, [(0.85, 0.1, 0.12), (0.95, 0.75, 0.25)][k % 2])


def _bow(ctx, x, y):
    for s in (-1, 1):
        ctx.new_path()
        ctx.move_to(x, y)
        ctx.curve_to(x + s * 40, y - 30, x + s * 50, y + 20, x, y)
        ctx.set_source(_lin(x, y - 20, x, y + 20, [(0, (0.9, 0.15, 0.15)), (1, (0.5, 0.02, 0.05))]))
        ctx.fill()
        ctx.move_to(x, y)
        ctx.line_to(x + s * 22, y + 50)
        ctx.line_to(x + s * 8, y + 46)
        ctx.close_path()
        src(ctx, (0.6, 0.04, 0.07))
        ctx.fill()
    ell(ctx, x, y, 9, 9)
    src(ctx, (0.75, 0.08, 0.1))
    ctx.fill()


def _bauble(ctx, x, y, r, col):
    ctx.move_to(x, y - r - 30)
    ctx.line_to(x, y - r)
    src(ctx, (0.85, 0.7, 0.3, 0.8))
    ctx.set_line_width(1.5)
    ctx.stroke()
    ell(ctx, x + r * 0.25, y + r * 0.35, r * 1.02, r * 0.95)
    src(ctx, (0, 0, 0, 0.22))
    ctx.fill()
    ell(ctx, x, y, r, r)
    dark = tuple(c * 0.35 for c in col)
    light = tuple(min(1, c * 1.15 + 0.2) for c in col)
    ctx.set_source(_rad(x - r * 0.35, y - r * 0.4, r * 0.05, r * 1.15, [(0, light), (0.45, col), (1, dark)]))
    ctx.fill()
    ell(ctx, x - r * 0.38, y - r * 0.42, r * 0.28, r * 0.18, rot=-0.6)
    src(ctx, (1, 1, 1, 0.85))
    ctx.fill()
    ell(ctx, x + r * 0.4, y + r * 0.45, r * 0.2, r * 0.1, rot=-0.6)
    src(ctx, (1, 0.9, 0.7, 0.35))
    ctx.fill()
    rrect(ctx, x - r * 0.28, y - r - r * 0.25, r * 0.56, r * 0.32, 2)
    ctx.set_source(_lin(x - r * 0.3, 0, x + r * 0.3, 0, [(0, (0.6, 0.45, 0.15)), (0.5, (1, 0.9, 0.55)),
                                                         (1, (0.55, 0.4, 0.1))]))
    ctx.fill()


# ------------------------------------------------------------------ Baum
def _tree(ctx):
    tx, yb, yt = TREE
    rnd = random.Random(21)
    # Leuchten hinter dem Baum
    ell(ctx, tx, (yb + yt) / 2, 520, 620)
    ctx.set_source(_rad(tx, (yb + yt) / 2, 30, 600, [(0, (1, 0.8, 0.45, 0.35)), (1, (1, 0.8, 0.45, 0))]))
    ctx.fill()
    # Stamm
    ctx.rectangle(tx - 22, yb - 60, 44, 110)
    ctx.set_source(_lin(tx - 22, 0, tx + 22, 0, [(0, (0.25, 0.14, 0.07)), (0.5, (0.45, 0.28, 0.15)),
                                                  (1, (0.2, 0.1, 0.05))]))
    ctx.fill()

    def needles(n, lo, hi, lw):
        items = []
        for _ in range(n):
            y = rnd.uniform(yt + 15, yb)
            hw = tree_hw(y)
            u = rnd.uniform(-1, 1)
            x = tx + u * abs(u) ** 0.35 * hw
            edge = abs(x - tx) / max(hw, 1)
            lightk = 0.55 * (1 - (y - yt) / (yb - yt)) * 0.4 + 0.35 * edge + 0.25 * (x < tx) + rnd.uniform(-0.2, 0.2)
            lightk = max(lo, min(hi, lightk))
            items.append((lightk, x, y, edge))
        items.sort()
        for lightk, x, y, edge in items:
            side = 1 if x >= tx else -1
            a = math.pi / 2 - side * (0.6 + 0.5 * edge) + rnd.uniform(-0.5, 0.5)
            l = rnd.uniform(14, 30)
            ctx.move_to(x, y)
            ctx.line_to(x + math.cos(a) * l * 0.6 + side * l * 0.5, y + math.sin(a) * l * 0.5)
            g = 0.12 + 0.38 * lightk
            src(ctx, (g * 0.35, g, g * 0.45 + 0.03))
            ctx.set_line_width(lw)
            ctx.stroke()

    needles(9000, 0.0, 0.75, 3.2)
    # Girlande (goldene Perlenkette, spiralförmig)
    for i in range(5):
        ya = yt + 170 + i * 175
        for j in range(90):
            u = j / 89
            y = ya + u * 110 + 30 * math.sin(math.pi * u)
            hw = tree_hw(y) * 0.92
            x = tx - hw + 2 * hw * u
            ell(ctx, x, y, 4.5, 4.5)
            ctx.set_source(_rad(x - 1.5, y - 1.5, 0.3, 5, [(0, (1, 0.97, 0.75)), (1, (0.75, 0.55, 0.15))]))
            ctx.fill()
    # Kugeln
    cols = [(0.82, 0.08, 0.12), (0.95, 0.72, 0.2), (0.12, 0.25, 0.6), (0.82, 0.82, 0.88), (0.6, 0.05, 0.25)]
    placed = []
    for k in range(60):
        y = rnd.uniform(yt + 120, yb - 30)
        hw = tree_hw(y)
        x = tx + rnd.uniform(-0.85, 0.85) * hw
        if any((x - a) ** 2 + (y - b) ** 2 < 70 ** 2 for a, b in placed):
            continue
        placed.append((x, y))
        _bauble(ctx, x, y, rnd.uniform(14, 22), cols[len(placed) % len(cols)])
        if len(placed) >= 26:
            break
    needles(1800, 0.35, 0.9, 2.6)       # Zweige vor einigen Kugeln
    # Lichterkette
    LIGHTS.clear()
    for k in range(70):
        y = rnd.uniform(yt + 60, yb - 10)
        hw = tree_hw(y)
        x = tx + rnd.uniform(-0.95, 0.95) * hw
        col = [(1, 0.85, 0.5), (1, 0.75, 0.35), (1, 0.95, 0.8)][k % 3]
        LIGHTS.append((x, y, col, rnd.uniform(0, 6.28)))
        ell(ctx, x, y, 4, 5)
        src(ctx, col)
        ctx.fill()
    # Stern
    _star(ctx, tx, yt - 10, 46)


def _star(ctx, x, y, r):
    pts = [(x + r * (1 if k % 2 == 0 else 0.42) * math.cos(-math.pi / 2 + k * math.pi / 5),
            y + r * (1 if k % 2 == 0 else 0.42) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    poly(ctx, pts)
    ctx.set_source(_rad(x - r * 0.2, y - r * 0.3, 2, r, [(0, (1, 0.98, 0.8)), (0.6, (1, 0.8, 0.2)),
                                                         (1, (0.75, 0.5, 0.05))]))
    ctx.fill()


def _presents(ctx):
    for (x, y, w, h, c, rib) in ((260, -110, 120, 110, (0.75, 0.1, 0.12), (1, 0.85, 0.35)),
                                 (390, -80, 140, 85, (0.12, 0.35, 0.6), (0.95, 0.95, 1)),
                                 (540, -120, 110, 120, (0.9, 0.75, 0.2), (0.75, 0.1, 0.12))):
        ctx.rectangle(x, y, w, h)
        ctx.set_source(_lin(x, y, x + w, y + h, [(0, tuple(min(1, v * 1.2) for v in c)),
                                                 (1, tuple(v * 0.55 for v in c))]))
        ctx.fill()
        ctx.rectangle(x + w / 2 - 8, y, 16, h)
        ctx.rectangle(x, y + h / 2 - 8, w, 16)
        src(ctx, rib)
        ctx.fill()
        _bow(ctx, x + w / 2, y)


def get_bg():
    global _BG
    if _BG is not None:
        return _BG
    pw, ph = int((X1 - X0) * RS), int((Y1 - Y0) * RS)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, pw, ph)
    ctx = cairo.Context(surf)
    ctx.scale(RS, RS)
    ctx.translate(-X0, -Y0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    _wall(ctx)
    _painting(ctx)
    _window(ctx)
    _top_garland(ctx)
    _presents(ctx)
    _tree(ctx)
    # Licht: warm vom Tisch, dunkler zu den Rändern
    ctx.rectangle(X0, Y0, X1 - X0, Y1 - Y0)
    ctx.set_source(_rad(0, -150, 100, 1100, [(0, (1, 0.8, 0.5, 0.18)), (0.6, (0, 0, 0, 0.0)),
                                             (1, (0.05, 0.02, 0.0, 0.45))]))
    ctx.fill()
    surf.flush()
    img = Image.frombuffer('RGBA', (pw, ph), bytes(surf.get_data()), 'raw', 'BGRA', 0, 1)
    img = img.filter(ImageFilter.GaussianBlur(3.2))
    arr = np.frombuffer(img.tobytes('raw', 'BGRA'), np.uint8).copy()
    out = cairo.ImageSurface.create_for_data(memoryview(arr), cairo.FORMAT_ARGB32, pw, ph, pw * 4)
    _BG = (out, arr)
    return _BG


def room(ctx, t):
    surf, _ = get_bg()
    ctx.save()
    ctx.translate(X0, Y0)
    ctx.scale(1 / RS, 1 / RS)
    pat = cairo.SurfacePattern(surf)
    pat.set_extend(cairo.EXTEND_PAD)
    pat.set_filter(cairo.FILTER_BILINEAR)
    ctx.set_source(pat)
    ctx.paint()
    ctx.restore()
    # Schnee im Fenster
    wx, wy, ww, wh = WIN
    ctx.save()
    ctx.rectangle(wx, wy, ww, wh)
    ctx.clip()
    for i in range(45):
        r = random.Random(i)
        fx, fy, rr = r.random(), r.random(), r.uniform(1.5, 4)
        x = wx + fx * ww + 10 * math.sin(t * 1.3 + fy * 9)
        y = wy + (fy * wh + t * 45 * rr / 3) % wh
        ell(ctx, x, y, rr, rr)
        src(ctx, (1, 1, 1, 0.75))
        ctx.fill()
    ctx.restore()
    # Lichterkette funkelt (weicher Lichtschein)
    for x, y, col, ph in LIGHTS:
        a = 0.35 + 0.35 * (0.5 + 0.5 * math.sin(t * 2.6 + ph * 3))
        ell(ctx, x, y, 22, 22)
        ctx.set_source(_rad(x, y, 1, 22, [(0, (*col, a)), (1, (*col, 0))]))
        ctx.fill()
    tx, yb, yt = TREE
    a = 0.45 + 0.1 * math.sin(t * 3)
    ell(ctx, tx, yt - 10, 120, 120)
    ctx.set_source(_rad(tx, yt - 10, 5, 120, [(0, (1, 0.95, 0.7, a)), (1, (1, 0.9, 0.5, 0))]))
    ctx.fill()


# ------------------------------------------------------------------ Tisch
def _roast(ctx, gx, gy):
    # Platte
    ell(ctx, gx + 8, gy + 30, 205, 50)
    src(ctx, (0, 0, 0, 0.25))
    ctx.fill()
    ell(ctx, gx, gy + 20, 200, 48)
    ctx.set_source(_rad(gx - 50, gy + 5, 10, 220, [(0, (1, 1, 1)), (0.8, (0.92, 0.92, 0.95)), (1, (0.75, 0.75, 0.8))]))
    ctx.fill_preserve()
    src(ctx, (0.8, 0.65, 0.3))
    ctx.set_line_width(4)
    ctx.stroke()
    # Salat-Garnitur
    rnd = random.Random(4)
    for k in range(16):
        a = math.pi * (0.05 + 0.9 * k / 15)
        x = gx + math.cos(a) * 170
        y = gy + 14 - math.sin(a) * 26
        ell(ctx, x, y, 34, 16, rot=rnd.uniform(-0.4, 0.4))
        ctx.set_source(_lin(0, y - 16, 0, y + 16, [(0, (0.55, 0.8, 0.3)), (1, (0.2, 0.45, 0.12))]))
        ctx.fill()
    # Keulen hinten
    for sx in (-1, 1):
        ctx.save()
        ctx.translate(gx + sx * 118, gy - 40)
        ctx.rotate(sx * 0.75)
        ell(ctx, 0, 0, 46, 58)
        ctx.set_source(_rad(-15, -20, 4, 70, [(0, (0.95, 0.66, 0.30)), (0.6, (0.72, 0.38, 0.12)),
                                              (1, (0.40, 0.18, 0.05))]))
        ctx.fill()
        rrect(ctx, -9, -100, 18, 60, 8)
        ctx.set_source(_lin(-9, 0, 9, 0, [(0, (0.85, 0.80, 0.70)), (0.5, (1, 0.98, 0.92)), (1, (0.8, 0.74, 0.62))]))
        ctx.fill()
        # Papiermanschette
        ctx.new_path()
        ctx.move_to(-16, -88)
        for i in range(9):
            ctx.line_to(-16 + i * 4, -112 if i % 2 == 0 else -100)
        ctx.line_to(16, -88)
        ctx.close_path()
        src(ctx, (1, 1, 1))
        ctx.fill_preserve()
        src(ctx, (0.75, 0.75, 0.78))
        ctx.set_line_width(1.5)
        ctx.stroke()
        ctx.restore()
    # Körper
    ctx.new_path()
    ctx.move_to(gx - 155, gy - 5)
    ctx.curve_to(gx - 170, gy - 95, gx - 70, gy - 135, gx + 5, gy - 130)
    ctx.curve_to(gx + 95, gy - 126, gx + 170, gy - 90, gx + 155, gy - 8)
    ctx.curve_to(gx + 140, gy + 20, gx - 140, gy + 20, gx - 155, gy - 5)
    ctx.close_path()
    ctx.set_source(_rad(gx - 40, gy - 95, 8, 210, [(0, (0.98, 0.72, 0.36)), (0.35, (0.82, 0.47, 0.16)),
                                                   (0.75, (0.58, 0.28, 0.08)), (1, (0.35, 0.15, 0.04))]))
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    for k in range(70):     # knusprige Haut
        x = gx + rnd.uniform(-150, 150)
        y = gy + rnd.uniform(-125, 10)
        ell(ctx, x, y, rnd.uniform(4, 14), rnd.uniform(2, 7), rot=rnd.uniform(0, 3))
        src(ctx, (0.35, 0.15, 0.03, rnd.uniform(0.08, 0.25)))
        ctx.fill()
    for k in range(30):
        x = gx + rnd.uniform(-120, 100)
        y = gy + rnd.uniform(-120, -40)
        ell(ctx, x, y, rnd.uniform(2, 5), rnd.uniform(1, 3))
        src(ctx, (1, 0.95, 0.8, rnd.uniform(0.2, 0.6)))
        ctx.fill()
    # Flügel
    ctx.new_path()
    ctx.move_to(gx + 20, gy - 70)
    ctx.curve_to(gx + 80, gy - 85, gx + 130, gy - 50, gx + 120, gy - 15)
    ctx.curve_to(gx + 80, gy - 20, gx + 40, gy - 35, gx + 20, gy - 70)
    ctx.set_source(_rad(gx + 70, gy - 60, 4, 80, [(0, (0.9, 0.58, 0.24)), (1, (0.45, 0.2, 0.05))]))
    ctx.fill()
    ctx.restore()
    # Glanz
    ell(ctx, gx - 45, gy - 98, 62, 16, rot=-0.18)
    ctx.set_source(_rad(gx - 45, gy - 98, 2, 62, [(0, (1, 1, 0.95, 0.65)), (1, (1, 1, 0.9, 0))]))
    ctx.fill()
    # Orangenscheiben + Preiselbeeren
    for ox in (-120, 115):
        ell(ctx, gx + ox, gy + 22, 30, 12)
        src(ctx, (1, 0.6, 0.1))
        ctx.fill()
        ell(ctx, gx + ox, gy + 21, 24, 9)
        src(ctx, (1, 0.78, 0.35))
        ctx.fill()
    for k in range(14):
        x = gx + rnd.uniform(-160, 160)
        y = gy + 24 + rnd.uniform(-6, 10)
        ell(ctx, x, y, 6, 6)
        ctx.set_source(_rad(x - 2, y - 2, 0.5, 7, [(0, (1, 0.5, 0.5)), (1, (0.55, 0.02, 0.08))]))
        ctx.fill()


def _plate(ctx, x, y):
    ell(ctx, x + 5, y + 8, 94, 24)
    src(ctx, (0, 0, 0, 0.2))
    ctx.fill()
    ell(ctx, x, y, 92, 23)
    ctx.set_source(_rad(x - 30, y - 6, 4, 100, [(0, (1, 1, 1)), (1, (0.84, 0.84, 0.88))]))
    ctx.fill()
    ell(ctx, x, y, 92, 23)
    src(ctx, (0.85, 0.68, 0.3))
    ctx.set_line_width(2.5)
    ctx.stroke()
    ell(ctx, x, y - 1, 60, 14)
    src(ctx, (0.8, 0.8, 0.85, 0.6))
    ctx.set_line_width(2)
    ctx.stroke()
    for s in (-1, 1):       # Besteck
        rrect(ctx, x + s * 112 - 22, y - 3 + s * 2, 44, 7, 3)
        ctx.set_source(_lin(0, y - 4, 0, y + 6,
                            [(0, (0.6, 0.62, 0.66)), (0.5, (0.97, 0.97, 1)), (1, (0.55, 0.57, 0.6))]))
        ctx.fill()


def _glass(ctx, x, y, wine=True):
    ctx.new_path()
    ctx.move_to(x - 26, y - 100)
    ctx.curve_to(x - 30, y - 50, x - 10, y - 38, x, y - 38)
    ctx.curve_to(x + 10, y - 38, x + 30, y - 50, x + 26, y - 100)
    ctx.close_path()
    src(ctx, (0.85, 0.9, 1, 0.22))
    ctx.fill_preserve()
    src(ctx, (1, 1, 1, 0.55))
    ctx.set_line_width(2)
    ctx.stroke()
    if wine:
        ctx.new_path()
        ctx.move_to(x - 27, y - 72)
        ctx.curve_to(x - 25, y - 48, x - 10, y - 40, x, y - 40)
        ctx.curve_to(x + 10, y - 40, x + 25, y - 48, x + 27, y - 72)
        ctx.close_path()
        ctx.set_source(_lin(x - 27, 0, x + 27, 0, [(0, (0.35, 0.02, 0.06, 0.9)), (0.4, (0.7, 0.08, 0.15, 0.9)),
                                                   (1, (0.3, 0.0, 0.05, 0.9))]))
        ctx.fill()
    ctx.rectangle(x - 2, y - 40, 4, 34)
    src(ctx, (0.9, 0.95, 1, 0.5))
    ctx.fill()
    ell(ctx, x, y - 6, 18, 5)
    src(ctx, (0.9, 0.95, 1, 0.45))
    ctx.fill()
    ctx.move_to(x - 16, y - 94)
    ctx.curve_to(x - 18, y - 70, x - 12, y - 56, x - 8, y - 52)
    src(ctx, (1, 1, 1, 0.8))
    ctx.set_line_width(3)
    ctx.stroke()


def table_front(ctx, t, beat, POS):
    ctx.save()
    ctx.translate(0, 110)
    # Tischplatte (Leinen)
    rrect(ctx, -900, -95, 1800, 90, 18)
    ctx.set_source(_lin(0, -95, 0, -5, [(0, (0.93, 0.90, 0.84)), (1, (1, 0.99, 0.96))]))
    ctx.fill()
    # Tischläufer (Samt)
    ctx.rectangle(-900, -70, 1800, 34)
    ctx.set_source(_lin(0, -70, 0, -36, [(0, (0.45, 0.03, 0.06)), (1, (0.68, 0.08, 0.12))]))
    ctx.fill()
    for yy in (-70, -38):
        ctx.rectangle(-900, yy, 1800, 3)
        src(ctx, (0.95, 0.78, 0.35))
        ctx.fill()
    # Tischdecke vorne mit Falten
    ctx.rectangle(-900, -10, 1800, 1400)
    stops = []
    for k in range(17):
        stops.append((k / 16, (0.70, 0.10, 0.12) if k % 2 == 0 else (0.52, 0.05, 0.08)))
    ctx.set_source(_lin(-900, 0, 900, 0, stops))
    ctx.fill()
    ctx.rectangle(-900, -10, 1800, 600)
    ctx.set_source(_lin(0, -10, 0, 590, [(0, (0, 0, 0, 0.0)), (1, (0, 0, 0, 0.45))]))
    ctx.fill()
    # Goldborte mit Muster
    ctx.rectangle(-900, -10, 1800, 30)
    ctx.set_source(_lin(0, -10, 0, 20, [(0, (1, 0.88, 0.5)), (0.5, (0.85, 0.62, 0.2)), (1, (0.6, 0.4, 0.1))]))
    ctx.fill()
    for k in range(-30, 31):
        poly(ctx, [(k * 30, -4), (k * 30 + 9, 5), (k * 30, 14), (k * 30 - 9, 5)])
        src(ctx, (0.55, 0.05, 0.08, 0.8))
        ctx.fill()
    ctx.rectangle(-900, 20, 1800, 14)
    src(ctx, (0, 0, 0, 0.25))
    ctx.fill()
    # Gläser hinten
    for x in (-190, 330, 430):
        _glass(ctx, x, -60, wine=x != 430)
    # Braten
    gx, gy = -5, -88
    ctx.save()
    ctx.translate(gx, gy)
    ctx.scale(0.58, 0.58)
    ctx.translate(-gx, -gy)
    _roast(ctx, gx, gy)
    ctx.restore()
    # Kartoffelsalat in Glasschüssel
    bx, by = -330, -90
    ell(ctx, bx + 6, by + 34, 100, 16)
    src(ctx, (0, 0, 0, 0.22))
    ctx.fill()
    rnd = random.Random(3)
    for k in range(18):
        x = bx + rnd.uniform(-90, 90)
        y = by - 42 - rnd.uniform(0, 24) * (1 - abs(x - bx) / 110)
        rrect(ctx, x - 13, y - 10, 26, 20, 7)
        ctx.set_source(_rad(x - 4, y - 4, 1, 18, [(0, (1, 0.96, 0.75)), (1, (0.88, 0.74, 0.38))]))
        ctx.fill()
    for k in range(20):
        x = bx + rnd.uniform(-80, 80)
        y = by - 45 - rnd.uniform(0, 20)
        ctx.rectangle(x, y, 5, 2.5)
        src(ctx, (0.25, 0.55, 0.2))
        ctx.fill()
    poly(ctx, [(bx - 112, by - 42), (bx + 112, by - 42), (bx + 82, by + 32), (bx - 82, by + 32)])
    ctx.set_source(_lin(bx - 112, 0, bx + 112, 0, [(0, (0.75, 0.88, 1, 0.55)), (0.3, (1, 1, 1, 0.25)),
                                                   (0.7, (0.8, 0.9, 1, 0.3)), (1, (0.6, 0.75, 0.95, 0.6))]))
    ctx.fill_preserve()
    src(ctx, (1, 1, 1, 0.7))
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.move_to(bx - 90, by - 30)
    ctx.line_to(bx - 70, by + 22)
    src(ctx, (1, 1, 1, 0.7))
    ctx.set_line_width(5)
    ctx.stroke()
    # Kerzen in Messingleuchtern + Schein
    for cx in (-470, 520):
        ell(ctx, cx, -80, 42, 10)
        ctx.set_source(_lin(cx - 42, 0, cx + 42, 0, [(0, (0.55, 0.38, 0.1)), (0.45, (1, 0.88, 0.5)),
                                                     (1, (0.5, 0.33, 0.08))]))
        ctx.fill()
        rrect(ctx, cx - 10, -110, 20, 32, 5)
        ctx.fill()
        rrect(ctx, cx - 18, -240, 36, 132, 6)
        ctx.set_source(_lin(cx - 18, 0, cx + 18, 0, [(0, (0.85, 0.80, 0.70)), (0.4, (1, 0.98, 0.93)),
                                                     (1, (0.80, 0.74, 0.62))]))
        ctx.fill()
        ctx.move_to(cx + 8, -240)
        ctx.curve_to(cx + 12, -225, cx + 6, -215, cx + 10, -200)
        src(ctx, (1, 0.98, 0.92))
        ctx.set_line_width(6)
        ctx.stroke()
        fl = 1 + 0.12 * math.sin(t * 17 + cx) + 0.05 * math.sin(t * 31 + cx)
        ell(ctx, cx, -262, 70 * fl, 70 * fl)
        ctx.set_source(_rad(cx, -262, 4, 70 * fl, [(0, (1, 0.85, 0.5, 0.45)), (1, (1, 0.7, 0.3, 0))]))
        ctx.fill()
        ell(ctx, cx + 2 * math.sin(t * 9), -264, 12, 26 * fl)
        ctx.set_source(_rad(cx, -255, 2, 28, [(0, (1, 1, 0.9)), (0.5, (1, 0.8, 0.3)), (1, (1, 0.5, 0.1, 0.6))]))
        ctx.fill()
        ctx.move_to(cx, -240)
        ctx.line_to(cx, -250)
        src(ctx, (0.2, 0.15, 0.1))
        ctx.set_line_width(2.5)
        ctx.stroke()
    # Teller
    for who in ('lea', 'ralf'):
        x = POS[who][0]
        _plate(ctx, x + (40 if who != 'ralf' else 0), -55)
    # Lea: nur Salatblatt auf dem Teller
    ell(ctx, POS['lea'][0] + 40, -64, 36, 12, rot=0.2)
    ctx.set_source(_lin(0, -76, 0, -52, [(0, (0.6, 0.85, 0.35)), (1, (0.3, 0.55, 0.15))]))
    ctx.fill()
    ctx.move_to(POS['lea'][0] + 8, -60)
    ctx.line_to(POS['lea'][0] + 72, -68)
    src(ctx, (0.85, 0.95, 0.7, 0.8))
    ctx.set_line_width(2)
    ctx.stroke()
    ctx.restore()
