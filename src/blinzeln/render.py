"""'Wer blinzelt, arbeitet an Heiligabend' – Cartoon-Staring-Contest (25 s, 1080x1920, 30 fps).

python3 render.py preview 1.0 6.0 ...   -> build/blinzeln/stills/
python3 render.py                       -> ../../blinzeln-video.mp4 (needs build/blinzeln/audio.wav)
"""
import json, math, os, subprocess, sys
from pathlib import Path

import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build" / "blinzeln"
BUILD.mkdir(parents=True, exist_ok=True)
W, H, FPS, DUR = 1080, 1920, 30, 25.0
A = (540.0, 820.0)            # screen anchor of the camera focus point

FONT_BLACK = str(ROOT / "fonts" / "Unbounded_900Black.ttf")
FONT_BOLD = str(ROOT / "fonts" / "Unbounded_700Bold.ttf")

# ---------------------------------------------------------------- helpers
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x

def ss(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)

def ramp(t, t0, t1):
    return ss((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t0)

def kf(t, keys):
    """Smooth keyframe interpolation: keys = [(time, value), ...]."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = ss((t - t0) / (t1 - t0))
            if isinstance(v0, tuple):
                return tuple(a + (b - a) * u for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * u
    return keys[-1][1]

def hexc(h, a=1.0):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)

def src(ctx, c, a=None):
    r, g, b, aa = hexc(c) if isinstance(c, str) else c
    ctx.set_source_rgba(r, g, b, aa if a is None else a)

def ellipse(ctx, cx, cy, rx, ry):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()

def fill_stroke(ctx, fill, lw=8, line=None):
    line = line or INK
    src(ctx, fill); ctx.fill_preserve()
    src(ctx, line); ctx.set_line_width(lw); ctx.stroke()

def noise1(t, seed=0.0):
    return (math.sin(t * 1.7 + seed) * 0.5 + math.sin(t * 3.1 + seed * 2.3) * 0.3
            + math.sin(t * 7.3 + seed * 0.7) * 0.2)

INK = "#2a1a14"
SKIN, SKIN_SH, LID = "#f3c39c", "#dc9c76", "#e6ad86"

# ---------------------------------------------------------------- timeline
# Dialogue lines: (start, end, speaker, text, key word index)
LINES = [
    (0.10, 1.95, "chef", "Wer blinzelt, arbeitet an Heiligabend.", 3),
    (5.50, 6.80, "chef", "Ich sehe dich.", 1),
    (10.70, 12.20, "chef", "Trockene Augen, hm?", 0),
    (18.35, 19.05, "chef", "KEVIN!", 0),
    (19.35, 21.00, "kevin", "Ich hab doch gar nicht mitgespielt!", 4),
    (21.40, 23.70, "chef", "Und du … hast auch geblinzelt.", 5),
]
TIMINGS_FILE = BUILD / "timings.json"
ENVELOPE_FILE = BUILD / "envelope.json"


def load_lines():
    """Use real word timings from tts.py when present, else spread evenly."""
    out = []
    real = json.loads(TIMINGS_FILE.read_text()) if TIMINGS_FILE.exists() else None
    for i, (t0, t1, who, text, key) in enumerate(LINES):
        words = text.split()
        if real:
            r = real[i]
            t0 = r["start"]; t1 = r["start"] + r["duration"]
            wt = r.get("words") or []
            real_idx = [k for k, w in enumerate(words) if any(ch.isalnum() for ch in w)]
            if len(wt) == len(real_idx):
                times = [None] * len(words)
                for k, w in zip(real_idx, wt):
                    times[k] = t0 + w["start"]
                for k in range(len(words) - 2, -1, -1):   # punctuation-only token -> next word's time
                    if times[k] is None:
                        times[k] = times[k + 1]
            else:
                times = [t0 + (t1 - t0) * 0.85 * k / len(words) for k in range(len(words))]
        else:
            times = [t0 + (t1 - t0) * 0.85 * k / len(words) for k in range(len(words))]
        out.append(dict(t0=t0, t1=t1, who=who, words=words, times=times, key=key))
    return out

LINE_DATA = load_lines()
ENV = json.loads(ENVELOPE_FILE.read_text()) if ENVELOPE_FILE.exists() else None


def talk(t, who):
    """Mouth opening 0..1 for a speaker at time t."""
    if ENV:
        arr = ENV[who]
        i = int(t * FPS)
        return arr[i] if 0 <= i < len(arr) else 0.0
    for L in LINE_DATA:
        if L["who"] == who and L["t0"] <= t <= L["t1"]:
            k = (t - L["t0"]) * 9.0
            return clamp(0.25 + 0.55 * abs(math.sin(k)) + 0.2 * math.sin(k * 2.3), 0, 1)
    return 0.0


def countdown_value(t):
    if t < 2.0:
        return None
    return max(0, 15 - int(t - 2.0))

KEVIN_STOP = 16.0
KEVIN_BLINK = 16.42
BLOW = 8.55
YELL = 18.35
BOX_FALL = 18.62
WINK = 23.95

# ---------------------------------------------------------------- camera
def cam_focus(world_pt, screen_pt, z):
    return (world_pt[0] - (screen_pt[0] - A[0]) / z, world_pt[1] - (screen_pt[1] - A[1]) / z)

KEVIN_WORLD_STOP = (-330.0, -790.0)      # Kevin's head (world) when standing still
KEVIN_SCALE = 1.55
CLOSE = (1.62, (0.0, -40.0))
MEDIUM = (0.80, cam_focus((0, 0), (560, 1270), 0.80))
KEVSHOT = (1.0, cam_focus((KEVIN_WORLD_STOP[0] + 150, KEVIN_WORLD_STOP[1] + 120), (500, 820), 1.0))
YELLSHOT = (0.98, cam_focus((0, 60), (610, 1170), 0.98))
XCLOSE = (1.78, (0.0, -30.0))


def camera(t):
    if t < 2.0:
        # hook: smash-zoom from the whole face straight into the eyes
        z, f = CLOSE[0] * (0.5 + 0.5 * ss(t / 0.3)) + 0.03 * t, CLOSE[1]
    elif t < 12.75:
        z = kf(t, [(2.0, 1.68), (8.0, 1.95), (12.75, 2.05)])
        f = (0.0, kf(t, [(2.0, -40.0), (8.0, -45.0), (8.4, -20.0), (9.6, -20.0), (10.6, -45.0)]))
    elif t < 18.3:
        u = ramp(t, 12.75, 13.55)
        z = CLOSE[0] + (MEDIUM[0] - CLOSE[0]) * u
        # interpolate in screen-consistent manner
        f = (MEDIUM[1][0] * u, -45 + (MEDIUM[1][1] + 45) * u)
        z *= 1 + 0.035 * ramp(t, 13.6, 18.3)
    elif t < 19.05:
        u = ramp(t, 18.3, 18.5)
        z = MEDIUM[0] * 1.035 + (YELLSHOT[0] - MEDIUM[0] * 1.035) * u
        f = tuple(m + (y - m) * u for m, y in zip(MEDIUM[1], YELLSHOT[1]))
    elif t < 21.0:
        u = ramp(t, 19.05, 19.35)
        z = YELLSHOT[0] + (KEVSHOT[0] - YELLSHOT[0]) * u
        f = tuple(m + (y - m) * u for m, y in zip(YELLSHOT[1], KEVSHOT[1]))
        z *= 1 + 0.03 * ramp(t, 19.35, 21.0)
    else:
        z = XCLOSE[0] + 0.12 * ramp(t, 21.0, 25.0)
        f = XCLOSE[1]
    # shake
    sh = 0.0
    if BLOW + 0.1 < t < BLOW + 0.95:
        sh = 16 * math.sin(math.pi * (t - BLOW - 0.1) / 0.85)
    if YELL < t < YELL + 0.7:
        sh = 26 * (1 - (t - YELL) / 0.7)
    if BOX_FALL + 0.5 < t < BOX_FALL + 0.9:
        sh = max(sh, 8 * (1 - (t - BOX_FALL - 0.5) / 0.4))
    dx = sh * noise1(t * 9, 1.0)
    dy = sh * noise1(t * 9, 4.0)
    # gentle handheld drift
    dx += 3 * noise1(t * 0.6, 7.0); dy += 3 * noise1(t * 0.5, 3.0)
    return z, f, (dx, dy)


def world_to_screen(p, cam):
    z, f, (dx, dy) = cam
    return (A[0] + z * (p[0] - f[0]) + dx, A[1] + z * (p[1] - f[1]) + dy)


def apply_cam(ctx, cam):
    z, f, (dx, dy) = cam
    ctx.translate(A[0] + dx, A[1] + dy); ctx.scale(z, z); ctx.translate(-f[0], -f[1])

# ---------------------------------------------------------------- background
BG_SCALE = 1.5


def build_background():
    bw, bh = int(W * BG_SCALE), int(H * BG_SCALE)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, bw, bh)
    c = cairo.Context(s)
    c.scale(BG_SCALE, BG_SCALE)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc("#bba78c")[:3]); g.add_color_stop_rgb(1, *hexc("#8f7a62")[:3])
    c.set_source(g); c.rectangle(0, 0, W, H); c.fill()
    # back wall panels
    src(c, "#a8937a"); c.rectangle(0, 1180, W, 30); c.fill()
    src(c, "#6f6a66"); c.rectangle(0, 1210, W, H); c.fill()       # concrete floor
    # left: pallet racking with boxes
    for ux in (-40, 250, 540):
        src(c, "#e07b2a"); c.rectangle(ux, 60, 34, 1180); c.fill()
    for by in (260, 560, 860, 1150):
        src(c, "#2f5d8a"); c.rectangle(-60, by, 640, 30); c.fill()
    import random
    rnd = random.Random(4)
    for by in (260, 560, 860, 1150):
        x = -30
        while x < 560:
            bwid = rnd.randint(90, 170); bhei = rnd.randint(110, 230)
            col = rnd.choice(["#c89b63", "#b5854f", "#d4aa72", "#a87a46"])
            src(c, col); c.rectangle(x, by - bhei, bwid, bhei); c.fill()
            src(c, "#e9d6a8", 0.7); c.rectangle(x + bwid * 0.42, by - bhei, bwid * 0.16, bhei); c.fill()
            x += bwid + rnd.randint(4, 16)
    # right: office corner
    src(c, "#e8e2d6"); c.rectangle(640, 220, 360, 420); c.fill()          # window frame
    g = cairo.LinearGradient(0, 240, 0, 620)
    g.add_color_stop_rgb(0, *hexc("#1d2d55")[:3]); g.add_color_stop_rgb(1, *hexc("#3f5f93")[:3])
    c.set_source(g); c.rectangle(660, 240, 320, 380); c.fill()
    for _ in range(60):
        src(c, "#ffffff", 0.8); c.arc(rnd.uniform(660, 980), rnd.uniform(240, 620), rnd.uniform(2, 5), 0, 7); c.fill()
    src(c, "#e8e2d6"); c.rectangle(812, 240, 16, 380); c.fill(); c.rectangle(660, 420, 320, 14); c.fill()
    # wall calendar "24"
    src(c, "#fbfaf4"); c.rectangle(1010, 300, 130, 160); c.fill()
    src(c, "#c0292b"); c.rectangle(1010, 300, 130, 40); c.fill()
    src(c, "#c0292b"); c.set_line_width(6); c.arc(1075, 400, 40, 0, 7); c.stroke()
    # desk + monitor
    src(c, "#7a5536"); c.rectangle(620, 900, 520, 40); c.fill()
    src(c, "#5c3f28"); c.rectangle(650, 940, 30, 280); c.fill(); c.rectangle(1080, 940, 30, 280); c.fill()
    src(c, "#2b2b30"); c.rectangle(720, 680, 280, 190); c.fill()
    src(c, "#8fd0ff"); c.rectangle(735, 695, 250, 160); c.fill()
    src(c, "#2b2b30"); c.rectangle(840, 870, 40, 30); c.fill()
    # small christmas tree on desk
    src(c, "#2e7d4f"); c.move_to(1040, 640); c.line_to(1110, 900); c.line_to(970, 900); c.close_path(); c.fill()
    # light-string wire along the rack top
    src(c, "#2a3a2a", 0.8); c.set_line_width(4)
    c.move_to(-40, 230); c.curve_to(150, 320, 350, 320, 560, 240); c.stroke()
    c.move_to(-40, 530); c.curve_to(150, 600, 350, 600, 560, 530); c.stroke()
    img = Image.frombuffer("RGBA", (bw, bh), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB")
    img = img.filter(ImageFilter.GaussianBlur(22))
    arr = np.asarray(img.convert("RGBA"))[:, :, [2, 1, 0, 3]].copy()
    return cairo.ImageSurface.create_for_data(arr, cairo.FORMAT_ARGB32, bw, bh), arr

# bokeh bulbs (in unscaled bg coordinates)
def _bulbs():
    pts = []
    cols = ["#ffd36b", "#ff5a4f", "#6bff8f", "#ffe9a8", "#ffb347", "#7fc8ff"]
    for k, (y0, y1) in enumerate(((230, 320), (530, 600))):
        for i in range(10):
            u = i / 9
            x = -40 + 600 * u
            # cubic sag approximation
            y = (1 - u) ** 3 * y0 + 3 * (1 - u) ** 2 * u * y1 + 3 * (1 - u) * u * u * y1 + u ** 3 * (y0 + 10)
            pts.append((x, y + 14, cols[(i + k * 3) % len(cols)], i * 1.7 + k))
    for i in range(7):   # tree lights
        pts.append((985 + (i * 37) % 110, 690 + i * 30, cols[i % len(cols)], i * 2.1))
    return pts
BULBS = _bulbs()


def draw_background(ctx, cam, t):
    z, f, (dx, dy) = cam
    par = 0.22
    s = 1.0 + 0.18 * (z - 0.8)
    ox = -(f[0] - MEDIUM[1][0]) * z * par
    oy = -(f[1] - MEDIUM[1][1]) * z * par
    ctx.save()
    ctx.translate(W / 2 + ox + dx * 0.5, H / 2 + oy + dy * 0.5)
    ctx.scale(s, s)
    ctx.translate(-W / 2, -H / 2)
    ctx.save(); ctx.scale(1 / BG_SCALE, 1 / BG_SCALE)
    ctx.set_source_surface(BG_SURF, 0, 0); ctx.paint(); ctx.restore()
    for (x, y, col, ph) in BULBS:
        tw = 0.65 + 0.35 * math.sin(t * 2.2 + ph)
        r = 26
        g = cairo.RadialGradient(x, y, 0, x, y, r * 2.2)
        cr, cg, cb, _ = hexc(col)
        g.add_color_stop_rgba(0, cr, cg, cb, 0.85 * tw)
        g.add_color_stop_rgba(0.35, cr, cg, cb, 0.55 * tw)
        g.add_color_stop_rgba(1, cr, cg, cb, 0)
        ctx.set_source(g); ctx.arc(x, y, r * 2.2, 0, 7); ctx.fill()
    ctx.restore()

# ---------------------------------------------------------------- chef
def chef_state(t):
    st = dict(lidL=0.0, lidR=0.0, lowL=0.08, lowR=0.08, pup=(0.0, 0.0), dil=1.0,
              browL=(0.0, 0.18), browR=(0.0, 0.18), mouth_open=0.0, mouth_w=1.0,
              smile=-0.25, purse=0.0, puff=0.0, red=0.0, tilt=0.0, wet=0.0)
    # micro-saccades: each eye pupil slightly independent
    jx = 0.04 * noise1(t * 1.3, 2.0); jy = 0.03 * noise1(t * 1.1, 5.0)
    st["pup"] = (jx, jy)
    st["tilt"] = 0.012 * noise1(t * 0.4, 9.0)
    # strict narrow look at start
    st["lowL"] = st["lowR"] = kf(t, [(0, 0.16), (2.0, 0.1), (8, 0.12)])
    # scene 2: one brow goes up
    up = kf(t, [(0, 0.0), (4.3, 0.0), (5.0, 1.0), (7.6, 1.0), (8.2, 0.2)])
    st["browR"] = (-62 * up, 0.18 - 0.42 * up)
    st["browL"] = (8 * up, 0.30 * up + 0.18)
    st["lowL"] += 0.12 * up
    # redness / dryness grows
    st["red"] = kf(t, [(0, 0.0), (6, 0.15), (11, 0.55), (17, 0.8), (21, 0.35)])
    st["wet"] = kf(t, [(0, 0.0), (9, 0.0), (11, 0.7), (17, 1.0), (21, 0.4)])
    # scene 3: inhale, blow
    inh = kf(t, [(BLOW - 0.35, 0.0), (BLOW, 1.0), (BLOW + 0.15, 1.0), (BLOW + 1.0, 0.0)])
    blow = kf(t, [(BLOW, 0.0), (BLOW + 0.12, 1.0), (BLOW + 0.85, 1.0), (BLOW + 1.15, 0.0)])
    st["puff"] = max(inh * 0.7, blow * (0.6 + 0.4 * (1 - ramp(t, BLOW + 0.12, BLOW + 0.85))))
    st["purse"] = blow
    # mocking smirk for "Trockene Augen, hm?"
    smirk = kf(t, [(10.4, 0.0), (10.8, 1.0), (12.6, 1.0), (13.2, 0.0)])
    st["smile"] = -0.25 + 0.75 * smirk
    st["browL"] = (st["browL"][0] - 20 * smirk, st["browL"][1] - 0.1 * smirk)
    # scene 5: pupils travel to Kevin, then yell
    look = kf(t, [(17.0, 0.0), (18.2, 1.0), (20.8, 1.0), (21.0, 0.0)])
    st["pup"] = (st["pup"][0] * (1 - look) - 0.88 * look, st["pup"][1] * (1 - look) - 0.62 * look)
    yell = kf(t, [(YELL - 0.08, 0.0), (YELL + 0.05, 1.0), (YELL + 0.75, 1.0), (YELL + 1.2, 0.35), (20.9, 0.35), (21.0, 0.0)])
    st["browL"] = (st["browL"][0] + 25 * yell, st["browL"][1] + 0.55 * yell)
    st["browR"] = (st["browR"][0] + 25 * yell, st["browR"][1] + 0.55 * yell)
    st["lowL"] += 0.15 * yell; st["lowR"] += 0.15 * yell
    st["dil"] = 1.0 - 0.35 * yell
    st["mouth_w"] = 1.0 + 0.45 * yell
    st["smile"] -= 0.4 * yell
    # scene 6: whisper, lean, wink
    if t >= 21.0:
        st["browL"] = (10, 0.32); st["browR"] = (-25, 0.05)
        st["lowL"] = st["lowR"] = 0.22
        st["smile"] = kf(t, [(21.0, -0.1), (23.6, 0.1), (24.0, 0.6)])
        wk = kf(t, [(WINK, 0.0), (WINK + 0.12, 1.05), (WINK + 0.45, 1.05), (WINK + 0.6, 0.0)])
        st["lidL"] = wk
        st["browL"] = (10 + 30 * wk, 0.32 + 0.25 * wk)
        st["lowL"] = 0.22 + 0.2 * wk
        st["pup"] = (0.03 * noise1(t * 1.3, 2.0), 0.05)
    st["mouth_open"] = talk(t, "chef")
    if YELL <= t <= YELL + 0.65:
        st["mouth_open"] = max(st["mouth_open"], 1.15)
    if t >= 21.0 or 5.3 < t < 6.6:
        st["mouth_open"] *= 0.55
    return st


def draw_eye(ctx, cx, cy, side, st, t):
    rx, ry = 142, 120
    lid = st["lidL"] if side < 0 else st["lidR"]
    low = st["lowL"] if side < 0 else st["lowR"]
    # socket shadow
    src(ctx, SKIN_SH, 0.55); ellipse(ctx, cx, cy + 6, rx + 22, ry + 18); ctx.fill()
    ctx.save()
    ellipse(ctx, cx, cy, rx, ry); ctx.clip()
    src(ctx, "#fbfaf3"); ctx.paint()
    # veins
    if st["red"] > 0.01:
        src(ctx, "#d83a3a", 0.75 * st["red"]); ctx.set_line_width(3)
        for k in range(9):
            a = k / 9 * 2 * math.pi + side
            x0, y0 = cx + math.cos(a) * rx * 1.05, cy + math.sin(a) * ry * 1.05
            ctx.move_to(x0, y0)
            x1, y1 = cx + math.cos(a + 0.15) * rx * 0.55, cy + math.sin(a + 0.15) * ry * 0.55
            ctx.curve_to(x0 * 0.6 + x1 * 0.4 + 10, y0 * 0.6 + y1 * 0.4, x1 - 8, y1 + 6, x1, y1)
            ctx.stroke()
        src(ctx, "#ff8080", 0.18 * st["red"]); ctx.paint()
    # iris
    px, py = st["pup"]
    px += 0.015 * noise1(t * 2.0, side * 3)        # each pupil jitters on its own
    ix, iy = cx + px * 66, cy + py * 50
    g = cairo.RadialGradient(ix, iy, 8, ix, iy, 64)
    g.add_color_stop_rgb(0, *hexc("#8cc0e0")[:3]); g.add_color_stop_rgb(1, *hexc("#2f6690")[:3])
    ctx.set_source(g); ctx.arc(ix, iy, 64, 0, 7); ctx.fill_preserve()
    src(ctx, "#1d3d58"); ctx.set_line_width(6); ctx.stroke()
    src(ctx, "#0e0e12"); ctx.arc(ix, iy, 30 * st["dil"], 0, 7); ctx.fill()
    src(ctx, "#ffffff", 0.95); ctx.arc(ix - 20, iy - 22, 13, 0, 7); ctx.fill()
    src(ctx, "#ffffff", 0.8); ctx.arc(ix + 18, iy + 16, 6, 0, 7); ctx.fill()
    # tear film
    if st["wet"] > 0.01:
        src(ctx, "#bfe6ff", 0.55 * st["wet"]); ellipse(ctx, cx, cy + ry - 10, rx * 0.8, 18 * st["wet"] + 2); ctx.fill()
    # lid shadow
    g = cairo.LinearGradient(0, cy - ry, 0, cy - ry + 60)
    g.add_color_stop_rgba(0, 0.5, 0.3, 0.2, 0.35); g.add_color_stop_rgba(1, 0.5, 0.3, 0.2, 0.0)
    ctx.set_source(g); ctx.rectangle(cx - rx, cy - ry, 2 * rx, 70); ctx.fill()
    # upper lid
    ye = cy - ry + lid * 2 * ry - 4
    ctx.move_to(cx - rx - 20, cy - ry - 40)
    ctx.line_to(cx - rx - 20, ye - 28)
    ctx.curve_to(cx - rx * 0.5, ye + 22, cx + rx * 0.5, ye + 22, cx + rx + 20, ye - 28)
    ctx.line_to(cx + rx + 20, cy - ry - 40); ctx.close_path()
    src(ctx, LID); ctx.fill()
    ctx.move_to(cx - rx - 20, ye - 28)
    ctx.curve_to(cx - rx * 0.5, ye + 22, cx + rx * 0.5, ye + 22, cx + rx + 20, ye - 28)
    src(ctx, INK); ctx.set_line_width(12 if lid > 0.05 else 0); ctx.stroke()
    # lower lid
    yl = cy + ry - low * ry
    ctx.move_to(cx - rx - 20, cy + ry + 20); ctx.line_to(cx - rx - 20, yl + 20)
    ctx.curve_to(cx - rx * 0.4, yl - 14, cx + rx * 0.4, yl - 14, cx + rx + 20, yl + 20)
    ctx.line_to(cx + rx + 20, cy + ry + 20); ctx.close_path()
    src(ctx, SKIN); ctx.fill()
    ctx.move_to(cx - rx - 20, yl + 20)
    ctx.curve_to(cx - rx * 0.4, yl - 14, cx + rx * 0.4, yl - 14, cx + rx + 20, yl + 20)
    src(ctx, INK, 0.6); ctx.set_line_width(5); ctx.stroke()
    ctx.restore()
    ellipse(ctx, cx, cy, rx, ry); src(ctx, INK); ctx.set_line_width(9); ctx.stroke()
    # eye bags
    src(ctx, INK, 0.45); ctx.set_line_width(5)
    ctx.move_to(cx - rx * 0.7, cy + ry + 22)
    ctx.curve_to(cx - rx * 0.2, cy + ry + 48, cx + rx * 0.3, cy + ry + 46, cx + rx * 0.75, cy + ry + 18)
    ctx.stroke()


def draw_brow(ctx, side, dy, ang):
    cx, cy = side * 175, -205 + dy
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(-ang * side)
    L = 160
    pts_top, pts_bot = [], []
    n = 14
    for i in range(n + 1):
        u = i / n
        x = side * (-L + 2 * L * u)            # inner (-L*side) -> outer
        thick = 46 * (1 - 0.55 * u) + 10
        arch = -26 * math.sin(math.pi * (0.2 + 0.7 * u))
        jag = (9 if i % 2 else -4) * (1 - u * 0.5)
        pts_top.append((x, arch - thick * 0.6 - jag))
        pts_bot.append((x, arch + thick * 0.45))
    ctx.move_to(*pts_bot[0])
    for p in pts_top:
        ctx.line_to(*p)
    for p in reversed(pts_bot):
        ctx.line_to(*p)
    ctx.close_path()
    fill_stroke(ctx, "#4b4241", 7)
    src(ctx, "#77706c", 0.8); ctx.set_line_width(4)
    for i in range(2, n - 1, 2):
        x, y = pts_top[i]
        ctx.move_to(x, y + 18); ctx.line_to(x + side * 22, y + 4); ctx.stroke()
    ctx.restore()


def draw_mouth(ctx, st):
    o, w, sm, pu = st["mouth_open"], st["mouth_w"], st["smile"], st["purse"]
    cy = 248
    if pu > 0.05:
        r = 30 + 6 * pu
        ellipse(ctx, 0, cy + 5, r + 16, r + 12); fill_stroke(ctx, "#d9776e", 7)
        ellipse(ctx, 0, cy + 5, r * 0.55, r * 0.6); src(ctx, "#4a1414"); ctx.fill()
        return
    hw = 88 * w
    if o < 0.04:
        ctx.move_to(-hw, cy - 10 * sm)
        ctx.curve_to(-hw * 0.4, cy + 18 * sm, hw * 0.4, cy + 18 * sm, hw, cy - 10 * sm - (12 * sm if sm > 0 else 0))
        src(ctx, INK); ctx.set_line_width(9); ctx.stroke()
        return
    h = 14 + 115 * o
    top = cy - 8
    cy_ = top + 28 * max(0.0, -sm) - 10 * max(0.0, sm)      # frown pulls the corners down
    bot = top + h * 1.05
    ctx.move_to(-hw, cy_)
    ctx.curve_to(-hw * 0.4, top - 4 * max(0.0, -sm), hw * 0.4, top - 4 * max(0.0, -sm), hw, cy_)
    ctx.curve_to(hw * 0.95, cy_ + h * 0.55, hw * 0.6, bot, 0, bot)
    ctx.curve_to(-hw * 0.6, bot, -hw * 0.95, cy_ + h * 0.55, -hw, cy_)
    ctx.close_path()
    path = ctx.copy_path()
    ctx.save(); ctx.clip()
    src(ctx, "#5a1a1e"); ctx.paint()
    src(ctx, "#f4f1e6"); ctx.rectangle(-hw, top - 30, 2 * hw, 40 + 8 * o); ctx.fill()
    src(ctx, "#c4505a"); ellipse(ctx, 0, top + h * 1.15, hw * 0.6, h * 0.35); ctx.fill()
    ctx.restore()
    ctx.new_path(); ctx.append_path(path)
    src(ctx, INK); ctx.set_line_width(8); ctx.stroke()


def draw_chef(ctx, st, t, body=True):
    ctx.save(); ctx.rotate(st["tilt"])
    pf = st["puff"]
    if body:
        # jacket + shirt + tie
        ctx.move_to(-640, 1300); ctx.line_to(-600, 640)
        ctx.curve_to(-560, 520, -380, 470, -170, 440)
        ctx.line_to(170, 440); ctx.curve_to(380, 470, 560, 520, 600, 640); ctx.line_to(640, 1300); ctx.close_path()
        fill_stroke(ctx, "#2e3a55", 9)
        ctx.move_to(-190, 430); ctx.line_to(190, 430); ctx.line_to(120, 900); ctx.line_to(-120, 900); ctx.close_path()
        fill_stroke(ctx, "#f6f6f2", 8)
        ctx.move_to(-38, 520); ctx.line_to(38, 520); ctx.line_to(62, 860); ctx.line_to(0, 930); ctx.line_to(-62, 860); ctx.close_path()
        fill_stroke(ctx, "#c0292b", 7)
        for (x, y) in ((0, 600), (-22, 690), (24, 760), (-6, 840)):
            src(ctx, "#2e8b57"); ctx.arc(x, y, 9, 0, 7); ctx.fill()
            src(ctx, "#ffffff"); ctx.arc(x + 12, y + 4, 4, 0, 7); ctx.fill()
        for s in (-1, 1):   # collar points
            ctx.move_to(s * 30, 470); ctx.line_to(s * 200, 420); ctx.line_to(s * 150, 560); ctx.close_path()
            fill_stroke(ctx, "#ffffff", 7)
            ctx.move_to(s * 120, 540); ctx.line_to(s * 330, 500); ctx.line_to(s * 250, 820); ctx.close_path()
            fill_stroke(ctx, "#25304a", 7)
    # neck
    ctx.rectangle(-170, 330, 340, 140); fill_stroke(ctx, SKIN_SH, 0)
    # ears
    for s in (-1, 1):
        ellipse(ctx, s * 382, 10, 58, 90); fill_stroke(ctx, SKIN, 8)
        ctx.arc(s * 382, 10, 30, 0, 7); src(ctx, SKIN_SH); ctx.fill()
    # head
    w = 375 + 30 * pf
    ctx.move_to(0, -440)
    ctx.curve_to(230, -440, 370, -300, 375, -80)
    ctx.curve_to(380, 120, w - 30, 330, 205, 412)
    ctx.curve_to(120, 458, -120, 458, -205, 412)
    ctx.curve_to(-(w - 30), 330, -380, 120, -375, -80)
    ctx.curve_to(-370, -300, -230, -440, 0, -440)
    ctx.close_path()
    ctx.save(); ctx.clip_preserve()
    src(ctx, SKIN); ctx.fill_preserve()
    g = cairo.RadialGradient(-80, -160, 120, 0, 0, 470)
    g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(1, *hexc(SKIN_SH)[:3], 0.9)
    ctx.set_source(g); ctx.fill()
    src(ctx, "#ffffff", 0.35); ellipse(ctx, -110, -360, 120, 45); ctx.fill()
    ctx.restore()
    src(ctx, INK); ctx.set_line_width(9); ctx.stroke()
    # side hair
    for s in (-1, 1):
        ctx.move_to(s * 330, -260)
        for i in range(7):
            y = -260 + i * 45
            ctx.line_to(s * (395 + (i % 2) * 22), y + 22); ctx.line_to(s * 360, y + 45)
        ctx.line_to(s * 345, 70); ctx.close_path()
        fill_stroke(ctx, "#9a9aa0", 6)
    # forehead wrinkles (deepen with raised brow)
    raise_ = clamp(-st["browR"][0] / 60)
    src(ctx, INK, 0.25 + 0.45 * raise_); ctx.set_line_width(6)
    for k, yy in enumerate((-300, -345, -390)):
        ctx.move_to(-140 + k * 15, yy + 10); ctx.curve_to(-50, yy - 12 - 10 * raise_, 50, yy - 12 - 10 * raise_, 150 - k * 15, yy + 8)
        ctx.stroke()
    # eyes + brows
    draw_eye(ctx, -170, -40, -1, st, t)
    draw_eye(ctx, 170, -40, 1, st, t)
    draw_brow(ctx, -1, *st["browL"])
    draw_brow(ctx, 1, *st["browR"])
    # cheeks
    for s in (-1, 1):
        src(ctx, "#ee8d7a", 0.35 + 0.25 * pf); ellipse(ctx, s * (250 + 20 * pf), 175, 80 + 40 * pf, 55 + 35 * pf); ctx.fill()
        if pf > 0.2:
            src(ctx, INK, 0.5 * pf); ctx.set_line_width(5)
            ctx.arc(s * (250 + 20 * pf), 175, 95 + 30 * pf, math.pi / 2 - 0.6 if s > 0 else math.pi / 2 + 0.1,
                    math.pi / 2 - 0.1 if s > 0 else math.pi / 2 + 0.6)
            ctx.stroke()
    # mouth (under mustache)
    draw_mouth(ctx, st)
    # nose
    ellipse(ctx, 0, 95, 80, 70); fill_stroke(ctx, "#eaa583", 8)
    src(ctx, "#ffffff", 0.45); ellipse(ctx, -25, 70, 22, 14); ctx.fill()
    for s in (-1, 1):
        src(ctx, "#7a3a2a"); ellipse(ctx, s * 30, 135, 15, 9); ctx.fill()
    # mustache
    lift = 18 * st["mouth_open"] + 10 * st["purse"]
    ctx.move_to(0, 150 - lift * 0.3)
    ctx.curve_to(70, 118, 170, 128, 215, 178 - lift * 0.5)
    ctx.curve_to(240, 205, 232, 238, 210, 246 - lift)
    ctx.curve_to(190, 222, 110, 206, 0, 210 - lift)
    ctx.curve_to(-110, 206, -190, 222, -210, 246 - lift)
    ctx.curve_to(-232, 238, -240, 205, -215, 178 - lift * 0.5)
    ctx.curve_to(-170, 128, -70, 118, 0, 150 - lift * 0.3)
    ctx.close_path(); fill_stroke(ctx, "#6e625a", 8)
    src(ctx, "#9b8f86", 0.9); ctx.set_line_width(4)
    for x in (-160, -110, -60, 60, 110, 160):
        ctx.move_to(x, 160); ctx.line_to(x * 1.08, 200 - lift * 0.5); ctx.stroke()
    # chin line
    src(ctx, INK, 0.4); ctx.set_line_width(5)
    ctx.move_to(-60, 395); ctx.curve_to(-20, 410, 20, 410, 60, 395); ctx.stroke()
    ctx.restore()

# ---------------------------------------------------------------- kevin
BOXES = [  # (x, y, w, h, color) in Kevin-local coords, bottom first
    (130, 220, 210, 125, "#c89b63"),
    (140, 100, 190, 120, "#b5854f"),
    (120, -15, 215, 115, "#d4aa72"),
    (150, -125, 180, 110, "#c08c52"),
    (135, -235, 200, 110, "#cfa36a"),
]


def kevin_state(t):
    st = dict(x=0.0, bob=0.0, blink=0.0, startle=0.0, mouth=0.0, angry=0.0, step=0.0, arms_up=0.0, visible=False)
    if t < 13.3 or t >= 21.0:
        return st
    st["visible"] = True
    walk_end = KEVIN_STOP
    if t < walk_end:
        u = (t - 13.3) / (walk_end - 13.3)
        st["x"] = -760 * (1 - u) + 0 * u - 40 * (1 - u) * u
        st["step"] = (t - 13.3) * 2.0
        st["bob"] = -abs(math.sin(st["step"] * math.pi)) * 14
    else:
        st["bob"] = 3 * math.sin((t - walk_end) * 2.5)
    st["blink"] = kf(t, [(KEVIN_BLINK - 0.06, 0.0), (KEVIN_BLINK, 1.0), (KEVIN_BLINK + 0.22, 1.0), (KEVIN_BLINK + 0.34, 0.0)])
    st["startle"] = kf(t, [(BOX_FALL - 0.05, 0.0), (BOX_FALL + 0.08, 1.0), (BOX_FALL + 0.6, 1.0), (BOX_FALL + 0.9, 0.0)])
    st["angry"] = ramp(t, 19.2, 19.45)
    st["arms_up"] = max(ramp(t, BOX_FALL, BOX_FALL + 0.15) * (1 - ramp(t, BOX_FALL + 0.6, BOX_FALL + 0.9)), st["angry"])
    st["mouth"] = talk(t, "kevin")
    return st


def box_pose(i, t):
    """Box offset (dx, dy, rot) after the fall begins."""
    if t < BOX_FALL:
        sway = 0.0
        return (0.0, 0.0, sway)
    u = t - BOX_FALL
    vx = [-60, 140, -220, 260, -40][i]
    vy = [-150, -380, -560, -700, -900][i]
    w_ = [1.2, -2.0, 2.6, -3.1, 3.8][i]
    g = 2600
    dy = vy * u + 0.5 * g * u * u
    return (vx * u, min(dy, 1600), w_ * u)


K_SKIN, K_SH, K_HAIR, K_HAIR_HI, K_HAIR_DK = "#efc4a2", "#d9a07c", "#6b4428", "#8f6240", "#4a2d18"
K_SHIRT, K_SHIRT_SH, K_JEANS, K_SHOE = "#8db4de", "#6f97c4", "#34425e", "#3a2a20"


def k_limb(ctx, pts, w, col, lw=6):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for width, c in ((w + 2 * lw, INK), (w, col)):
        ctx.move_to(*pts[0])
        if len(pts) == 3:
            ctx.curve_to(pts[1][0], pts[1][1], pts[1][0], pts[1][1], pts[2][0], pts[2][1])
        else:
            for p in pts[1:]:
                ctx.line_to(*p)
        src(ctx, c); ctx.set_line_width(width); ctx.stroke()


def k_hand(ctx, x, y, ang, open_=False):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    if open_:
        for k in range(4):                       # fingers spread
            a = -0.55 + k * 0.36
            ctx.save(); ctx.rotate(a); ellipse(ctx, 34, 0, 20, 8.5); fill_stroke(ctx, K_SKIN, 5); ctx.restore()
    ellipse(ctx, 6, 0, 27, 23); fill_stroke(ctx, K_SKIN, 5)
    ctx.save(); ctx.rotate(-1.0); ellipse(ctx, 22, -4, 15, 8); fill_stroke(ctx, K_SKIN, 4.5); ctx.restore()   # thumb
    if not open_:
        src(ctx, INK, 0.45); ctx.set_line_width(3)
        for k in (-8, 2, 12):
            ctx.move_to(14, k - 5); ctx.line_to(24, k - 3); ctx.stroke()
    ctx.restore()


def k_arm(ctx, sx, sy, hx, hy, side, open_=False):
    """Upper arm + forearm with an elbow that bends outwards; rolled sleeve at the elbow."""
    dx, dy = hx - sx, hy - sy
    d = max(1.0, math.hypot(dx, dy))
    L = 175.0
    bend = math.sqrt(max(0.0, L * L - (d / 2) ** 2)) if d < 2 * L else 0.0
    nx, ny = -dy / d, dx / d
    if nx * side < 0:
        nx, ny = -nx, -ny
    ex, ey = sx + dx / 2 + nx * bend * 0.8, sy + dy / 2 + ny * bend * 0.8
    k_limb(ctx, [(sx, sy), (ex, ey)], 52, K_SHIRT)
    k_limb(ctx, [(ex, ey), (hx, hy)], 40, K_SKIN)
    ctx.save(); ctx.translate(ex, ey); ctx.rotate(math.atan2(hy - ey, hx - ex))
    ctx.rectangle(-6, -31, 30, 62); fill_stroke(ctx, K_SHIRT_SH, 5); ctx.restore()     # rolled cuff
    k_hand(ctx, hx, hy, math.atan2(hy - ey, hx - ex), open_)


def kevin_head(ctx, st, s):
    lw = 6
    big = 1 + 0.3 * s
    # ears
    for sx in (-1, 1):
        ellipse(ctx, sx * 96, 8, 18, 28); fill_stroke(ctx, K_SKIN, lw)
        src(ctx, K_SH); ellipse(ctx, sx * 98, 8, 8, 15); ctx.fill()
    # neck shadow is drawn by the body; head shape: natural oval with a defined jaw
    ctx.move_to(0, -128)
    ctx.curve_to(66, -128, 98, -82, 98, -18)
    ctx.curve_to(98, 46, 80, 96, 44, 118)
    ctx.curve_to(26, 128, -26, 128, -44, 118)
    ctx.curve_to(-80, 96, -98, 46, -98, -18)
    ctx.curve_to(-98, -82, -66, -128, 0, -128)
    ctx.close_path()
    ctx.save(); ctx.clip_preserve(); src(ctx, K_SKIN); ctx.fill_preserve()
    src(ctx, K_SH, 0.45); ellipse(ctx, 120, 10, 60, 160); ctx.fill()
    src(ctx, K_SH, 0.3); ellipse(ctx, 0, 150, 90, 40); ctx.fill()
    src(ctx, "#e98d7c", 0.35)
    for sx in (-1, 1):
        ellipse(ctx, sx * 55, 48, 20, 11); ctx.fill()
    ctx.restore(); src(ctx, INK); ctx.set_line_width(lw); ctx.stroke()
    # hair: side part on the left, volume on top, fringe swept to the right, short sides
    lift = 10 * s
    ctx.move_to(-100, -6)
    ctx.curve_to(-108, -70, -92, -132, -40, -150 - lift)
    ctx.curve_to(0, -166 - lift, 70, -160 - lift, 98, -112)
    ctx.curve_to(110, -88, 106, -40, 100, -8)
    ctx.line_to(90, -14)
    ctx.curve_to(90, -50, 82, -78, 60, -92)
    ctx.curve_to(30, -74, -10, -76, -36, -88)          # fringe edge across forehead
    ctx.curve_to(-58, -92, -76, -84, -82, -60)
    ctx.curve_to(-86, -40, -88, -22, -90, -10)
    ctx.close_path()
    fill_stroke(ctx, K_HAIR, lw)
    src(ctx, K_HAIR_HI, 0.9); ctx.set_line_width(4.5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(5):                                   # strands swept right
        x0 = -60 + k * 26
        ctx.move_to(x0, -136 - lift + k * 2); ctx.curve_to(x0 + 30, -150 - lift, x0 + 60, -128, x0 + 76, -96 + k * 3); ctx.stroke()
    src(ctx, K_HAIR_DK, 0.9); ctx.set_line_width(4)
    ctx.move_to(-52, -146 - lift); ctx.curve_to(-58, -128, -60, -112, -58, -96); ctx.stroke()      # parting
    for sx in (-1, 1):                                   # sideburns
        ctx.move_to(sx * 92, -18); ctx.line_to(sx * 94, 10); src(ctx, K_HAIR); ctx.set_line_width(9); ctx.stroke()
    # eyes
    for sx in (-38, 38):
        rx, ry = 21 * big, 14 * big
        ctx.save(); ellipse(ctx, sx, -4, rx, ry); ctx.clip()
        src(ctx, "#fdfcf8"); ctx.paint()
        if st["blink"] < 0.98:
            src(ctx, "#5b3a22"); ctx.arc(sx + 3, -3, 10.5 / big ** 0.5, 0, 7); ctx.fill()
            src(ctx, "#140c08"); ctx.arc(sx + 3, -3, 5 / big ** 0.5, 0, 7); ctx.fill()
            src(ctx, "#ffffff"); ctx.arc(sx, -7, 3, 0, 7); ctx.fill()
        b = st["blink"]
        if b > 0.01:
            src(ctx, K_SH); ctx.rectangle(sx - rx - 2, -4 - ry - 2, 2 * rx + 4, (2 * ry + 4) * b); ctx.fill()
        ctx.restore()
        ellipse(ctx, sx, -4, rx, ry); src(ctx, INK); ctx.set_line_width(3); ctx.stroke()
        yb = -4 - ry + 2 * ry * st["blink"]                # upper lash line follows the lid
        ctx.move_to(sx - rx - 2, yb + (3 if st["blink"] < 0.5 else 0)); ctx.curve_to(sx - 8, yb - 5 + 8 * st["blink"], sx + 8, yb - 5 + 8 * st["blink"], sx + rx + 2, yb + 1)
        ctx.set_line_width(5); ctx.stroke()
    # brows (natural, thick at the inner end)
    an = st["angry"]
    for sgn in (-1, 1):
        ly = -40 - 16 * s
        ctx.move_to(sgn * 16, ly + 2 + 9 * an); ctx.curve_to(sgn * 34, ly - 8 - 2 * an, sgn * 52, ly - 9 - 4 * an, sgn * 64, ly - 1 - 8 * an)
        src(ctx, K_HAIR_DK); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    # nose
    src(ctx, K_SH, 0.9); ctx.set_line_width(4)
    ctx.move_to(4, 4); ctx.curve_to(8, 22, 14, 34, 10, 42); ctx.stroke()
    src(ctx, INK, 0.6)
    for sx in (-1, 1):
        ellipse(ctx, sx * 8, 44, 4, 2.5); ctx.fill()
    # mouth
    m = max(st["mouth"], 0.8 * s)
    if m < 0.05:
        ctx.move_to(-24, 76); ctx.curve_to(-10, 80 - 4 * an, 10, 80 - 4 * an, 24, 76 + 3 * an)
        src(ctx, "#9c4f45"); ctx.set_line_width(5); ctx.stroke()
    else:
        h = 8 + 30 * m
        ctx.move_to(-24, 72); ctx.curve_to(-10, 68, 10, 68, 24, 72)
        ctx.curve_to(22, 72 + h, 10, 74 + h, 0, 74 + h); ctx.curve_to(-10, 74 + h, -22, 72 + h, -24, 72); ctx.close_path()
        p = ctx.copy_path(); ctx.save(); ctx.clip(); src(ctx, "#5a1a1e"); ctx.paint()
        src(ctx, "#f8f6f0"); ctx.rectangle(-26, 64, 52, 12); ctx.fill()
        src(ctx, "#c8605a"); ellipse(ctx, 0, 76 + h, 14, h * 0.35); ctx.fill(); ctx.restore()
        ctx.new_path(); ctx.append_path(p); src(ctx, "#9c4f45"); ctx.set_line_width(4.5); ctx.stroke()


def draw_kevin(ctx, st, t):
    s = st["startle"]
    ctx.save(); ctx.translate(0, st["bob"] - 45 * s)
    hold = st["arms_up"] < 0.5
    # legs + sneakers
    for k, sx in enumerate((-42, 42)):
        ph = math.sin(st["step"] * math.pi + k * math.pi)
        ctx.save(); ctx.translate(sx, 470); ctx.rotate(0.26 * ph)
        k_limb(ctx, [(0, 0), (0, 300)], 66, K_JEANS)
        ctx.move_to(-30, 300); ctx.curve_to(-30, 280, 40, 278, 58, 300); ctx.curve_to(66, 326, 50, 336, 20, 336); ctx.line_to(-30, 336); ctx.close_path()
        fill_stroke(ctx, K_SHOE, 6)
        src(ctx, "#f2f2f2"); ctx.rectangle(-30, 326, 88, 9); ctx.fill()
        ctx.restore()
    # neck
    ctx.rectangle(-30, 100, 60, 60); fill_stroke(ctx, K_SH, 6)
    # torso: light-blue shirt with natural shoulder slope
    ctx.move_to(-40, 138); ctx.curve_to(-95, 142, -128, 160, -134, 205)
    ctx.curve_to(-140, 300, -128, 420, -118, 492); ctx.line_to(118, 492)
    ctx.curve_to(128, 420, 140, 300, 134, 205); ctx.curve_to(128, 160, 95, 142, 40, 138); ctx.close_path()
    fill_stroke(ctx, K_SHIRT, 6)
    ctx.save(); ctx.clip_preserve() if False else None
    src(ctx, K_SHIRT_SH, 0.8); ctx.move_to(70, 150); ctx.curve_to(120, 165, 136, 220, 134, 300); ctx.line_to(122, 490); ctx.line_to(84, 490); ctx.close_path(); ctx.fill()
    ctx.restore()
    for sgn in (-1, 1):                                   # collar
        ctx.move_to(sgn * 6, 140); ctx.line_to(sgn * 46, 132); ctx.line_to(sgn * 40, 186); ctx.close_path(); fill_stroke(ctx, K_SHIRT, 5)
    src(ctx, K_SKIN); ctx.move_to(-22, 140); ctx.line_to(22, 140); ctx.line_to(0, 178); ctx.close_path(); ctx.fill()
    src(ctx, INK, 0.45); ctx.set_line_width(3); ctx.move_to(0, 180); ctx.line_to(0, 490); ctx.stroke()
    src(ctx, "#e9eff7")
    for k in range(4):
        ctx.arc(0, 220 + k * 70, 5, 0, 7); ctx.fill()
    ctx.rectangle(36, 230, 52, 56); src(ctx, INK, 0.4); ctx.set_line_width(3); ctx.stroke()      # chest pocket
    # boxes (behind the hands)
    for i, (bx, by, bw, bh, col) in enumerate(BOXES):
        dx, dy, rot = box_pose(i, t)
        ctx.save(); ctx.translate(bx + bw / 2 + dx, by + bh / 2 + dy + 45 * s); ctx.rotate(rot)
        ctx.rectangle(-bw / 2, -bh / 2, bw, bh); fill_stroke(ctx, col, 6)
        src(ctx, "#ead9ab", 0.85); ctx.rectangle(-bw * 0.08, -bh / 2, bw * 0.16, bh); ctx.fill()
        src(ctx, "#000000", 0.08); ctx.rectangle(bw * 0.2, -bh / 2, bw * 0.3, bh); ctx.fill()
        src(ctx, INK, 0.5); ctx.set_line_width(4); ctx.move_to(-bw * 0.35, bh * 0.15); ctx.line_to(-bw * 0.15, bh * 0.15); ctx.stroke()
        ctx.restore()
    if hold:
        k_arm(ctx, -112, 170, 112, 335, -1)
        k_arm(ctx, 112, 170, 350, 238, 1)
    else:
        a = st["arms_up"]
        if st["angry"] > 0.5:   # indignant: palms up, arms out
            wv = 8 * math.sin(t * 7)
            k_arm(ctx, -112, 170, -270, 250 + wv, -1, True)
            k_arm(ctx, 112, 170, 270, 250 - wv, 1, True)
        else:
            k_arm(ctx, -112, 170, -230, -40 - 60 * a, -1, True)
            k_arm(ctx, 112, 170, 230, -40 - 60 * a, 1, True)
    kevin_head(ctx, st, s)
    ctx.restore()

# ---------------------------------------------------------------- effects
def draw_snowflake(ctx, x, y, r, rot, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    for pass_ in (0, 1):
        if pass_ == 0:
            src(ctx, "#5f9fd6", 0.9 * alpha); ctx.set_line_width(max(2.0, r * 0.16))
        else:
            src(ctx, "#ffffff", alpha); ctx.set_line_width(max(1.2, r * 0.09))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(6):
            a = k * math.pi / 3
            ca, sa = math.cos(a), math.sin(a)
            ctx.move_to(0, 0); ctx.line_to(ca * r, sa * r)
            for d, l in ((0.45, 0.32), (0.72, 0.22)):
                bx, by = ca * r * d, sa * r * d
                for sgn in (-1, 1):
                    b = a + sgn * 0.75
                    ctx.move_to(bx, by); ctx.line_to(bx + math.cos(b) * r * l, by + math.sin(b) * r * l)
        ctx.stroke()
    ctx.restore()


def snow_flake_pos(t, mouth_screen):
    u = clamp((t - (BLOW + 0.2)) / 1.45)
    if u <= 0 or u >= 1:
        return None
    e = u ** 2.2
    x = mouth_screen[0] + (520 - mouth_screen[0]) * ss(u) + 40 * math.sin(u * 6)
    y = mouth_screen[1] + (900 - mouth_screen[1]) * ss(u)
    r = 22 + 1400 * e
    return x, y, r, u * 5.0, 1.0 if u < 0.9 else (1 - u) / 0.1


def draw_wind(ctx, t, mouth_screen):
    b = kf(t, [(BLOW + 0.05, 0.0), (BLOW + 0.2, 1.0), (BLOW + 0.8, 1.0), (BLOW + 1.05, 0.0)])
    if b <= 0:
        return
    mx, my = mouth_screen
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(14):
        a = k / 14 * 2 * math.pi + 0.3
        ph = ((t - BLOW) * 2.4 + k * 0.37) % 1.0
        r0, r1 = 60 + 900 * ph, 60 + 900 * ph + 160 + 200 * ph
        src(ctx, "#ffffff", 0.55 * b * (1 - ph)); ctx.set_line_width(5 + 14 * ph)
        ctx.move_to(mx + math.cos(a) * r0, my + math.sin(a) * r0 * 0.8)
        ctx.line_to(mx + math.cos(a + 0.05) * r1, my + math.sin(a + 0.05) * r1 * 0.8)
        ctx.stroke()


def draw_vignette(ctx, t):
    # heartbeat pulse
    if 2.0 <= t < KEVIN_BLINK:
        bpm_t = t - 2.0
        if t < 9.4:
            ph = bpm_t % 1.0
        else:
            ph = ((t - 9.4) * 1.65) % 1.0
        pulse = math.exp(-ph * 9) + 0.6 * math.exp(-max(0, ph - 0.22) * 11) * (ph > 0.22)
        strength = 0.18 + 0.22 * ramp(t, 9.0, 13.0) + 0.15 * ramp(t, 13.0, 16.4)
    else:
        pulse, strength = 0.0, 0.12
    g = cairo.RadialGradient(W / 2, H * 0.45, H * 0.32, W / 2, H * 0.45, H * 0.72)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.25 * pulse, 0, 0, strength + 0.25 * pulse)
    ctx.set_source(g); ctx.paint()


def draw_frost(ctx, t):
    f = kf(t, [(10.0, 0.0), (10.25, 1.0), (10.9, 0.6), (12.6, 0.0)])
    if f <= 0:
        return
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.7)
    g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(1, 0.85, 0.93, 1, 0.75 * f)
    ctx.set_source(g); ctx.paint()

# ---------------------------------------------------------------- text overlays
_fonts = {}
def font(path, size):
    k = (path, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, size)
    return _fonts[k]

YELLOW = (255, 212, 0)


def text_center(draw, cx, y, s, f, fill=(255, 255, 255), stroke=10, scol=(20, 14, 10)):
    w = draw.textlength(s, font=f)
    draw.text((cx - w / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=scol)


def draw_overlays(img, t):
    d = ImageDraw.Draw(img)
    # Scene 1 title
    if t < 2.35:
        a = ramp(t, 0.0, 0.12) * (1 - ramp(t, 2.0, 2.35))
        pop = 1 + 0.25 * (1 - ramp(t, 0.0, 0.18))
        size = int(118 * pop)
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        text_center(ld, 520, 190, "SCHAFFST", font(FONT_BLACK, size), stroke=12)
        text_center(ld, 520, 190 + size * 1.1, "DU ES?", font(FONT_BLACK, size), fill=YELLOW, stroke=12)
        if t > 0.35:
            text_center(ld, 520, 190 + size * 2.35, "15 SEKUNDEN NICHT BLINZELN", font(FONT_BOLD, 40), stroke=6)
        if a < 1:
            layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
        img.alpha_composite(layer)
    # countdown badge
    cv = countdown_value(t)
    if cv is not None and t < 18.6:
        app = ramp(t, 2.0, 2.25)
        fade = 1 - ramp(t, 18.3, 18.6)
        base_d = d
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        tick = (t - 2.0) % 1.0
        pulse = 1 + (0.22 if cv <= 3 else 0.1) * math.exp(-tick * 8)
        if t >= 17.0:
            pulse = 1 + 0.25 * math.exp(-(t - 17.0) * 6)
        bw, bh = 360 * app, 300 * app
        cx, cy = 520, 300
        if cv <= 3 and t < 17.0:   # nervous jitter on the last seconds
            cx += 5 * noise1(t * 40, 1.0); cy += 4 * noise1(t * 40, 2.0)
        col = (200, 30, 35, 235) if cv <= 3 else (24, 22, 26, 215)
        d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), radius=40, fill=col,
                            outline=(255, 255, 255, 255), width=6)
        if app > 0.6:
            f = font(FONT_BLACK, int(180 * pulse))
            s = str(cv)
            w = d.textlength(s, font=f)
            bb = f.getbbox(s)
            ncol = YELLOW if 4 <= cv <= 8 else (255, 255, 255)
            d.text((cx - w / 2, cy - 40 - (bb[1] + bb[3]) / 2), s, font=f, fill=ncol, stroke_width=8, stroke_fill=(10, 8, 8))
            lab = "NICHT BLINZELN" if cv > 0 else "GEBLINZELT!"
            text_center(d, cx, cy + 86, lab, font(FONT_BOLD, 28), fill=YELLOW if cv > 0 else (255, 255, 255), stroke=5)
        if fade < 1:
            layer.putalpha(layer.getchannel("A").point(lambda v: int(v * fade)))
        img.alpha_composite(layer)
        d = base_d
    # scene 6 question
    if t >= 23.6:
        a = ramp(t, 23.6, 23.8)
        pop = 1 + 0.2 * (1 - ramp(t, 23.6, 23.85))
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.rounded_rectangle((90, 150, 950, 470), radius=44, fill=(20, 18, 22, 210), outline=(255, 212, 0, 255), width=6)
        text_center(ld, 520, 185, "EHRLICH:", font(FONT_BLACK, int(84 * pop)), fill=YELLOW, stroke=8)
        text_center(ld, 520, 290, "Bei welcher", font(FONT_BLACK, int(70 * pop)), stroke=8)
        text_center(ld, 520, 375, "Sekunde?", font(FONT_BLACK, int(70 * pop)), stroke=8)
        if t >= 24.2:   # comment bait
            k = ramp(t, 24.2, 24.4)
            ld.rounded_rectangle((110, 505 + 20 * (1 - k), 930, 595 + 20 * (1 - k)), radius=45, fill=(200, 30, 35, int(240 * k)))
            text_center(ld, 520, 525 + 20 * (1 - k), "SCHREIB'S IN DIE KOMMENTARE", font(FONT_BOLD, 33), fill=(255, 255, 255, int(255 * k)), stroke=0)
        if a < 1:
            layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
        img.alpha_composite(layer)
    draw_subtitles(img, t)


def draw_subtitles(img, t):
    for L in LINE_DATA:
        if not (L["t0"] - 0.02 <= t <= L["t1"] + 0.35):
            continue
        shown = [i for i, wt in enumerate(L["times"]) if t >= wt]
        if not shown:
            continue
        f = font(FONT_BLACK, 78)
        d = ImageDraw.Draw(img)
        space = d.textlength(" ", font=f) * 1.8
        words = L["words"]
        # layout all words (stable positions), max width 820, centred at x=500
        lines, cur, curw = [], [], 0
        for i, w in enumerate(words):
            ww = d.textlength(w.upper(), font=f)
            if cur and curw + space + ww > 820:
                lines.append(cur); cur, curw = [], 0
            cur.append((i, ww)); curw += (space if len(cur) > 1 else 0) + ww
        lines.append(cur)
        y0 = 1470
        last = max(shown)
        for li, ln in enumerate(lines):
            if last not in [i for i, _ in ln]:
                continue                      # rolling: only the line being spoken
            tw = sum(w for _, w in ln) + space * (len(ln) - 1)
            x = 500 - tw / 2
            y = y0
            for i, ww in ln:
                if i in shown:
                    age = t - L["times"][i]
                    pop = 1 + 0.12 * math.exp(-age * 14)
                    fs = font(FONT_BLACK, int(78 * pop))
                    col = YELLOW if i == L["key"] else (255, 255, 255)
                    wws = d.textlength(words[i].upper(), font=fs)
                    d.text((x + ww / 2 - wws / 2, y - (fs.size - 78) / 2), words[i].upper(), font=fs, fill=col,
                           stroke_width=9, stroke_fill=(15, 10, 8))
                x += ww + space
        if L["who"] == "kevin":
            text_center(d, 500, y0 - 62, "KEVIN", font(FONT_BOLD, 38), fill=(240, 138, 36), stroke=6)
        break

# ---------------------------------------------------------------- frame
BG_SURF, _BG_ARR = build_background()


def render_frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    cam = camera(t)
    draw_background(ctx, cam, t)
    # Kevin (behind chef)
    ks = kevin_state(t)
    if ks["visible"]:
        ctx.save(); apply_cam(ctx, cam)
        ctx.translate(KEVIN_WORLD_STOP[0] + ks["x"] * 1.0, KEVIN_WORLD_STOP[1])
        ctx.scale(KEVIN_SCALE, KEVIN_SCALE)
        draw_kevin(ctx, ks, t)
        ctx.restore()
    st = chef_state(t)
    ctx.save(); apply_cam(ctx, cam)
    # breathing / lean
    lean = 1 + 0.012 * math.sin(t * 1.6)
    if t >= 21.0:
        lean *= 1 + 0.04 * ramp(t, 21.0, 23.5)
    ctx.scale(lean, lean)
    draw_chef(ctx, st, t)
    ctx.restore()
    mouth_screen = world_to_screen((0, 255), cam)
    draw_wind(ctx, t, mouth_screen)
    fl = snow_flake_pos(t, mouth_screen)
    if fl:
        draw_snowflake(ctx, fl[0], fl[1], fl[2], fl[3], fl[4])
    draw_frost(ctx, t)
    draw_vignette(ctx, t)
    if t < 0.16:   # hook flash
        src(ctx, "#ffffff", 0.85 * (1 - t / 0.16)); ctx.paint()
    # "KLACK" comic text at Kevin's blink
    img = Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).copy()
    if KEVIN_BLINK <= t < KEVIN_BLINK + 0.6:
        d = ImageDraw.Draw(img)
        a = 1 - ramp(t, KEVIN_BLINK + 0.35, KEVIN_BLINK + 0.6)
        ksx, ksy = world_to_screen((KEVIN_WORLD_STOP[0], KEVIN_WORLD_STOP[1] + 200), cam)
        f = font(FONT_BLACK, int(70 * (1 + 0.3 * math.exp(-(t - KEVIN_BLINK) * 10))))
        d.text((ksx - d.textlength("KLACK!", font=f) / 2, ksy), "KLACK!", font=f, fill=(255, 255, 255, int(255 * a)), stroke_width=8, stroke_fill=(20, 14, 10, int(255 * a)))
    draw_overlays(img, t)
    return img.convert("RGB")

# ---------------------------------------------------------------- main
def preview(times):
    out = BUILD / "stills"; out.mkdir(parents=True, exist_ok=True)
    paths = []
    for t in times:
        p = out / f"still_{t:05.2f}.png"
        render_frame(t).save(p)
        paths.append(p); print(p)
    return paths


def render_video():
    audio = BUILD / "audio.wav"
    target = ROOT / os.environ.get("VIDEO_OUT", "blinzeln-video.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-"]
    if audio.exists():
        cmd += ["-i", str(audio), "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            "-t", str(DUR), str(target)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        p.stdin.write(render_frame(i / FPS).tobytes())
        if i % 60 == 0:
            print(f"frame {i}/{n}", flush=True)
    p.stdin.close(); p.wait()
    print(target)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        preview([float(x) for x in sys.argv[2:]])
    else:
        render_video()
