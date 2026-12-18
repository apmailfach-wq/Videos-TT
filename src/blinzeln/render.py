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

INK = "#2b2420"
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
CLOSE = (1.95, (0.0, -77.0))
MEDIUM = (0.80, cam_focus((0, 0), (560, 1270), 0.80))
KEVSHOT = (1.0, cam_focus((KEVIN_WORLD_STOP[0] + 150, KEVIN_WORLD_STOP[1] + 120), (500, 820), 1.0))
YELLSHOT = (0.98, cam_focus((0, 60), (610, 1170), 0.98))
XCLOSE = (2.12, (0.0, -70.0))


def camera(t):
    if t < 2.0:
        z, f = CLOSE[0] + 0.03 * t, CLOSE[1]
    elif t < 12.75:
        z = kf(t, [(2.0, 2.0), (8.0, 2.3), (12.75, 2.4)])
        f = (0.0, kf(t, [(2.0, -77.0), (8.0, -80.0), (8.4, -45.0), (9.6, -45.0), (10.6, -80.0)]))
    elif t < 18.3:
        u = ramp(t, 12.75, 13.55)
        z = 2.4 + (MEDIUM[0] - 2.4) * u
        # interpolate in screen-consistent manner
        f = (MEDIUM[1][0] * u, -34 + (MEDIUM[1][1] + 34) * u)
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
    if t < 12.75 or t >= 21.0:
        f = (f[0], f[1] + 110.0 / z)      # eyes a bit higher, mouth stays above the subtitles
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
LWS = 1.0          # line-width scale, set per frame from the camera zoom


def build_background():
    import random
    bw, bh = int(W * BG_SCALE), int(H * BG_SCALE)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, bw, bh)
    c = cairo.Context(s)
    c.scale(BG_SCALE, BG_SCALE)
    rnd = random.Random(4)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, *hexc("#e2d8ca")[:3]); g.add_color_stop_rgb(1, *hexc("#cdbfae")[:3])
    c.set_source(g); c.rectangle(0, 0, W, H); c.fill()
    src(c, "#b9a993"); c.rectangle(0, 1250, W, 24); c.fill()
    g = cairo.LinearGradient(0, 1270, 0, H)
    g.add_color_stop_rgb(0, *hexc("#8c7a66")[:3]); g.add_color_stop_rgb(1, *hexc("#5e4c3c")[:3])
    c.set_source(g); c.rectangle(0, 1270, W, H); c.fill()
    # window with blinds + city
    src(c, "#f1eee9"); c.rectangle(40, 180, 620, 1000); c.fill()
    g = cairo.LinearGradient(0, 200, 0, 1160)
    g.add_color_stop_rgb(0, *hexc("#c4d3e4")[:3]); g.add_color_stop_rgb(1, *hexc("#a9bdd3")[:3])
    c.set_source(g); c.rectangle(60, 200, 580, 960); c.fill()
    for (x, w, top, col) in ((70, 110, 640, "#8e9fb6"), (180, 90, 520, "#7f91aa"), (270, 130, 700, "#93a4ba"),
                             (400, 80, 460, "#7a8ca6"), (480, 150, 600, "#889ab2")):
        src(c, col); c.rectangle(x, top, w, 1160 - top); c.fill()
        src(c, "#c9d6e4", 0.6)
        for yy in range(top + 30, 1150, 60):
            for xx in range(x + 14, x + w - 14, 30):
                c.rectangle(xx, yy, 12, 22); c.fill()
    src(c, "#ffffff", 0.35)
    for yy in range(210, 760, 26):
        c.rectangle(60, yy, 580, 9); c.fill()
    src(c, "#f1eee9"); c.rectangle(340, 200, 18, 960); c.fill(); c.rectangle(60, 760, 580, 18); c.fill()
    # garland across the window top
    src(c, "#3a4a3a", 0.8); c.set_line_width(4)
    c.move_to(50, 150); c.curve_to(200, 200, 450, 200, 650, 150); c.stroke()
    # clock
    src(c, "#f7f5f0"); c.arc(880, 250, 92, 0, 7); c.fill()
    src(c, "#555555"); c.set_line_width(10); c.arc(880, 250, 92, 0, 7); c.stroke()
    c.set_line_width(7); c.move_to(880, 250); c.line_to(880, 185); c.stroke(); c.move_to(880, 250); c.line_to(925, 270); c.stroke()
    # bookshelf with binders (light string on the shelf)
    for sy in (600, 920):
        x = 715
        for col in ("#3a5a8c", "#c0443c", "#e0b040", "#4a8a5a", "#7a5a9a", "#3a5a8c", "#c0443c"):
            h = rnd.randint(150, 185)
            src(c, col); c.rectangle(x, sy - h, 48, h); c.fill()
            src(c, "#ffffff", 0.55); c.rectangle(x + 10, sy - h + 25, 28, 14); c.fill()
            x += 54
        src(c, "#8a6a4a"); c.rectangle(700, sy, 380, 20); c.fill()
        src(c, "#3a4a3a", 0.8); c.set_line_width(4)
        c.move_to(700, sy - 185); c.curve_to(800, sy - 140, 950, sy - 140, 1080, sy - 190); c.stroke()
    # warehouse corner: carton stack + pallet
    for (x, y, w, h, col) in ((40, 1090, 230, 170, "#c99a62"), (60, 930, 200, 160, "#b98a52"), (90, 790, 170, 140, "#d3a86f"),
                              (280, 1120, 170, 140, "#c08f57")):
        src(c, col); c.rectangle(x, y, w, h); c.fill()
        src(c, "#ead6a8", 0.8); c.rectangle(x + w * 0.42, y, w * 0.16, h); c.fill()
    src(c, "#9c7a52"); c.rectangle(30, 1255, 440, 30); c.fill()
    # christmas tree
    src(c, "#2f7d4d")
    for k in range(3):
        y0 = 900 + k * 110
        c.move_to(970, y0 - 60); c.line_to(1070, y0 + 120); c.line_to(870, y0 + 120); c.close_path(); c.fill()
    src(c, "#8a5a3a"); c.rectangle(950, 1230, 40, 40); c.fill()
    src(c, "#c0443c"); c.rectangle(925, 1255, 90, 40); c.fill()
    img = Image.frombuffer("RGBA", (bw, bh), bytes(s.get_data()), "raw", "BGRA", 0, 1).convert("RGB")
    img = img.filter(ImageFilter.GaussianBlur(16))
    arr = np.asarray(img.convert("RGBA"))[:, :, [2, 1, 0, 3]].copy()
    return cairo.ImageSurface.create_for_data(arr, cairo.FORMAT_ARGB32, bw, bh), arr


def _bulbs():
    cols = ["#ffd36b", "#ff5a4f", "#6bd88f", "#7fb8ff", "#ff9ad5", "#ffb347"]
    pts = []
    def bez(p0, p1, p2, p3, u):
        return tuple((1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * b + 3 * (1 - u) * u * u * cc + u ** 3 * d
                     for a, b, cc, d in zip(p0, p1, p2, p3))
    k = 0
    for (p0, p1, p2, p3, n) in (((50, 150), (200, 200), (450, 200), (650, 150), 12),
                                ((700, 415), (800, 460), (950, 460), (1080, 410), 7),
                                ((700, 735), (800, 780), (950, 780), (1080, 730), 7)):
        for i in range(n):
            x, y = bez(p0, p1, p2, p3, (i + 0.5) / n)
            pts.append((x, y + 12, cols[k % len(cols)], k * 1.3)); k += 1
    for i in range(8):
        pts.append((900 + (i * 53) % 150, 920 + i * 38, cols[i % len(cols)], i * 2.1))
    return pts
BULBS = _bulbs()


def draw_background(ctx, cam, t):
    z, f, (dx, dy) = cam
    par = 0.22
    s = 1.0 + 0.12 * (z - 0.8)
    ox = -(f[0] - MEDIUM[1][0]) * z * par
    oy = -(f[1] - MEDIUM[1][1]) * z * par * 0.6
    ctx.save()
    ctx.translate(W / 2 + ox + dx * 0.5, H / 2 + oy + dy * 0.5)
    ctx.scale(s, s)
    ctx.translate(-W / 2, -H / 2)
    ctx.save(); ctx.scale(1 / BG_SCALE, 1 / BG_SCALE)
    ctx.set_source_surface(BG_SURF, 0, 0); ctx.paint(); ctx.restore()
    for (x, y, col, ph) in BULBS:
        tw = 0.7 + 0.3 * math.sin(t * 2.2 + ph)
        r = 22
        g = cairo.RadialGradient(x, y, 0, x, y, r * 2)
        cr, cg, cb, _ = hexc(col)
        g.add_color_stop_rgba(0, cr, cg, cb, 0.9 * tw)
        g.add_color_stop_rgba(0.4, cr, cg, cb, 0.55 * tw)
        g.add_color_stop_rgba(1, cr, cg, cb, 0)
        ctx.set_source(g); ctx.arc(x, y, r * 2, 0, 7); ctx.fill()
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


# ---------------------------------------------------------------- shared face (reference style)
CHEF_LOOK = dict(skin="#e2a67e", sh="#c98c66", hair="#383432", side="#8f8b87", brow="#2b2726", iris="#5b3a22",
                 lips="#8a3a32", wrinkles=True, blush=False, style="chef")
KEVIN_LOOK = dict(skin="#dfa27a", sh="#c78a62", hair="#6e4a2e", side="#6e4a2e", brow="#5a3a20", iris="#4a2c18",
                  lips="#8a3a32", wrinkles=False, blush=True, style="kevin")
EYE_Y = -35


def head_path(ctx, puff=0.0):
    w = 168 + 16 * puff
    ctx.move_to(0, -208)
    ctx.curve_to(150, -208, 172, -120, 170, -20)
    ctx.curve_to(w, 80, 145, 168, 62, 196)
    ctx.curve_to(22, 208, -22, 208, -62, 196)
    ctx.curve_to(-145, 168, -w, 80, -170, -20)
    ctx.curve_to(-172, -120, -150, -208, 0, -208)
    ctx.close_path()


def almond(ctx, cx, cy, hw, top, bot):
    ctx.move_to(cx - hw, cy + 3)
    ctx.curve_to(cx - hw * 0.55, cy - top * 1.25, cx + hw * 0.55, cy - top * 1.25, cx + hw, cy - 2)
    ctx.curve_to(cx + hw * 0.55, cy + bot * 1.3, cx - hw * 0.55, cy + bot * 1.3, cx - hw, cy + 3)
    ctx.close_path()


def face_eye(ctx, cx, side, st, look, t):
    cy = EYE_Y
    op = st.get("open", 1.0)
    hw, top, bot = 49, 29 * op, 21 * op
    lid = st["lidL"] if side < 0 else st["lidR"]
    low = st["lowL"] if side < 0 else st["lowR"]
    # crease above the eye
    src(ctx, INK, 0.45); ctx.set_line_width(2.6 * LWS)
    ctx.move_to(cx - hw * 0.8, cy - top - 8); ctx.curve_to(cx - 15, cy - top - 22, cx + 20, cy - top - 22, cx + hw * 0.85, cy - top - 6)
    ctx.stroke()
    ctx.save(); almond(ctx, cx, cy, hw, top, bot); ctx.clip()
    src(ctx, "#fdfcf8"); ctx.paint()
    if st["red"] > 0.01:
        src(ctx, "#d8443c", 0.8 * st["red"]); ctx.set_line_width(1.3)
        for k in range(8):
            a = k / 8 * 2 * math.pi + side
            x0, y0 = cx + math.cos(a) * hw, cy + math.sin(a) * top
            x1, y1 = cx + math.cos(a + 0.2) * hw * 0.5, cy + math.sin(a + 0.2) * top * 0.5
            ctx.move_to(x0, y0); ctx.curve_to(x0 * 0.5 + x1 * 0.5 + 4, y0 * 0.5 + y1 * 0.5, x1, y1 + 3, x1, y1); ctx.stroke()
        src(ctx, "#ff8a80", 0.15 * st["red"]); ctx.paint()
    px, py = st["pup"]
    px += 0.02 * noise1(t * 2.0, side * 3)
    ix, iy = cx + px * 22, cy + 2 + py * 9
    src(ctx, look["iris"]); ctx.arc(ix, iy, 19.5, 0, 7); ctx.fill()
    src(ctx, "#1a120c"); ctx.arc(ix, iy, 9.5 * st["dil"], 0, 7); ctx.fill()
    src(ctx, "#ffffff", 0.95); ctx.arc(ix - 6, iy - 7, 4.5, 0, 7); ctx.fill()
    src(ctx, "#ffffff", 0.7); ctx.arc(ix + 6, iy + 6, 2.2, 0, 7); ctx.fill()
    if st["wet"] > 0.01:
        src(ctx, "#bfe6ff", 0.6 * st["wet"]); ellipse(ctx, cx, cy + bot, hw * 0.75, 5 * st["wet"] + 1); ctx.fill()
    # upper lid
    ye = cy - top * 1.1 + lid * (top + bot) * 1.15
    ctx.move_to(cx - hw - 4, cy - top - 30); ctx.line_to(cx - hw - 4, ye + 6)
    ctx.curve_to(cx - hw * 0.5, ye - 10, cx + hw * 0.5, ye - 10, cx + hw + 4, ye + 4)
    ctx.line_to(cx + hw + 4, cy - top - 30); ctx.close_path()
    src(ctx, look["sh"]); ctx.fill()
    yl = cy + bot * 1.1 - low * bot * 1.6
    ctx.move_to(cx - hw - 4, cy + bot + 30); ctx.line_to(cx - hw - 4, yl - 4)
    ctx.curve_to(cx - hw * 0.4, yl + 6, cx + hw * 0.4, yl + 6, cx + hw + 4, yl - 4)
    ctx.line_to(cx + hw + 4, cy + bot + 30); ctx.close_path()
    src(ctx, look["skin"]); ctx.fill()
    ctx.restore()
    # lash line (follows the upper lid) + thin outline
    almond(ctx, cx, cy, hw, top, bot); src(ctx, INK); ctx.set_line_width(2.2 * LWS); ctx.stroke()
    ctx.save(); almond(ctx, cx, cy, hw + 3, top + 3, bot + 3); ctx.clip()
    if lid < 0.04:
        ctx.move_to(cx - hw, cy + 3)
        ctx.curve_to(cx - hw * 0.55, cy - top * 1.25, cx + hw * 0.55, cy - top * 1.25, cx + hw, cy - 2)
    else:
        ctx.move_to(cx - hw - 4, ye + 6); ctx.curve_to(cx - hw * 0.5, ye - 10, cx + hw * 0.5, ye - 10, cx + hw + 4, ye + 4)
    src(ctx, INK); ctx.set_line_width(5.5 * LWS); ctx.stroke()
    ctx.restore()


def face_brow(ctx, side, dy, ang, look):
    ctx.save(); ctx.translate(side * 72, -84 + dy); ctx.rotate(-ang * side * 0.8)
    xi, xo = side * -46, side * 48
    ctx.move_to(xi, 9)
    ctx.curve_to(xi + side * 30, -16, xo - side * 30, -18, xo, -4)
    ctx.curve_to(xo + side * 5, 2, xo + side * 2, 6, xo - side * 2, 6)
    ctx.curve_to(xo - side * 30, -4, xi + side * 30, 0, xi, 13 + 9)
    ctx.curve_to(xi - side * 6, 18, xi - side * 6, 10, xi, 9)
    ctx.close_path()
    src(ctx, look["brow"]); ctx.fill()
    ctx.restore()


def face_mouth(ctx, st, look):
    o, w, sm, pu = st["mouth_open"], st["mouth_w"], st["smile"], st["purse"]
    cy = 98
    lw = 2.4 * LWS
    if pu > 0.05:
        r = 10 + 3 * pu
        ellipse(ctx, 0, cy, r + 6, r + 5); src(ctx, "#c86a5e"); ctx.fill_preserve(); src(ctx, INK); ctx.set_line_width(lw); ctx.stroke()
        ellipse(ctx, 0, cy, r * 0.5, r * 0.55); src(ctx, "#4a1414"); ctx.fill()
        return
    hw = 33 * w
    if o < 0.05:
        ctx.move_to(-hw, cy - 6 * sm)
        ctx.curve_to(-hw * 0.4, cy + 8 * sm, hw * 0.4, cy + 8 * sm, hw, cy - 6 * sm)
        src(ctx, INK); ctx.set_line_width(3 * LWS); ctx.stroke()
        return
    h = 6 + 44 * o
    top = cy - 6
    cyc = top + 9 * max(0.0, -sm) - 5 * max(0.0, sm)
    bot = top + h
    ctx.move_to(-hw, cyc)
    ctx.curve_to(-hw * 0.4, top - 2, hw * 0.4, top - 2, hw, cyc)
    ctx.curve_to(hw * 0.95, cyc + h * 0.6, hw * 0.55, bot, 0, bot)
    ctx.curve_to(-hw * 0.55, bot, -hw * 0.95, cyc + h * 0.6, -hw, cyc)
    ctx.close_path()
    path = ctx.copy_path()
    ctx.save(); ctx.clip()
    src(ctx, "#6b1e1e"); ctx.paint()
    src(ctx, "#fbfaf5"); ctx.rectangle(-hw, top - 10, 2 * hw, 14 + 2 * o); ctx.fill()
    src(ctx, "#e07a7a"); ellipse(ctx, 0, bot + 2, hw * 0.55, h * 0.32); ctx.fill()
    ctx.restore()
    ctx.new_path(); ctx.append_path(path); src(ctx, INK); ctx.set_line_width(lw); ctx.stroke()


def draw_face(ctx, st, look, t):
    pf = st.get("puff", 0.0)
    lw = 2.6 * LWS
    # ears
    for s in (-1, 1):
        ellipse(ctx, s * 168, -5, 19, 32); src(ctx, look["skin"]); ctx.fill_preserve()
        src(ctx, INK); ctx.set_line_width(lw); ctx.stroke()
        src(ctx, look["sh"]); ellipse(ctx, s * 170, -5, 8, 18); ctx.fill()
    head_path(ctx, pf)
    ctx.save(); ctx.clip_preserve()
    src(ctx, look["skin"]); ctx.fill_preserve()
    src(ctx, look["sh"], 0.55); ellipse(ctx, 215, 30, 110, 260); ctx.fill()      # side shading like the reference
    src(ctx, look["sh"], 0.35); ellipse(ctx, 0, 230, 160, 50); ctx.fill()       # jaw shadow
    if look["blush"]:
        for s in (-1, 1):
            src(ctx, "#e88a7a", 0.45); ellipse(ctx, s * 102, 42, 30, 16); ctx.fill()
    for s in (-1, 1):   # puffed cheeks
        if pf > 0.05:
            src(ctx, "#e98c78", 0.4 * pf); ellipse(ctx, s * 112, 70, 50 * pf + 10, 40 * pf + 8); ctx.fill()
    ctx.restore()
    src(ctx, INK); ctx.set_line_width(lw); ctx.stroke()
    # hair
    if look["style"] == "chef":
        ctx.move_to(-170, -40); ctx.curve_to(-178, -150, -120, -222, 0, -224)
        ctx.curve_to(120, -222, 178, -150, 170, -40)
        ctx.line_to(152, -50); ctx.curve_to(150, -110, 130, -140, 95, -150)
        ctx.curve_to(40, -162, -40, -162, -95, -150)
        ctx.curve_to(-130, -140, -150, -110, -152, -50); ctx.close_path()
        src(ctx, look["hair"]); ctx.fill_preserve(); src(ctx, INK); ctx.set_line_width(lw); ctx.stroke()
        for s in (-1, 1):
            ctx.move_to(s * 170, -38); ctx.curve_to(s * 175, -90, s * 168, -130, s * 150, -150)
            ctx.line_to(s * 140, -135); ctx.curve_to(s * 150, -110, s * 152, -80, s * 152, -48); ctx.close_path()
            src(ctx, look["side"]); ctx.fill()
        src(ctx, "#6a6563"); ctx.set_line_width(2.2 * LWS)
        for k in range(4):
            ctx.move_to(-60 + k * 30, -205); ctx.curve_to(-20 + k * 30, -222, 20 + k * 32, -224, 50 + k * 32, -212); ctx.stroke()
        src(ctx, look["hair"]); ctx.set_line_width(3 * LWS)
        ctx.move_to(10, -222); ctx.curve_to(50, -238, 90, -236, 110, -222); ctx.stroke()
    else:
        ctx.move_to(-172, -30); ctx.curve_to(-185, -160, -110, -232, 0, -234)
        ctx.curve_to(115, -232, 185, -160, 172, -30)
        ctx.line_to(156, -40); ctx.curve_to(152, -100, 130, -130, 70, -128)
        ctx.curve_to(20, -150, -20, -150, -40, -132)
        ctx.curve_to(-110, -140, -150, -100, -156, -40); ctx.close_path()
        src(ctx, look["hair"]); ctx.fill_preserve(); src(ctx, INK); ctx.set_line_width(lw); ctx.stroke()
        src(ctx, "#8e6a48"); ctx.set_line_width(3 * LWS)
        for k in range(4):
            ctx.move_to(-40 + k * 25, -140); ctx.curve_to(-10 + k * 28, -200, 30 + k * 28, -220, 70 + k * 25, -215); ctx.stroke()
        src(ctx, look["hair"]); ctx.set_line_width(5 * LWS)          # forelock strand sticking up
        ctx.move_to(20, -228); ctx.curve_to(60, -270, 110, -268, 140, -248); ctx.stroke()
        ctx.move_to(40, -230); ctx.curve_to(70, -258, 100, -258, 120, -246); ctx.stroke()
    # forehead lines (chef)
    if look["wrinkles"]:
        raise_ = clamp(-st["browR"][0] / 25)
        src(ctx, INK, 0.12 + 0.35 * raise_); ctx.set_line_width(2.4 * LWS)
        for k, yy in enumerate((-118, -134)):
            ctx.move_to(-60 + k * 10, yy + 4); ctx.curve_to(-20, yy - 5 - 4 * raise_, 20, yy - 5 - 4 * raise_, 60 - k * 10, yy + 3); ctx.stroke()
    face_eye(ctx, -70, -1, st, look, t)
    face_eye(ctx, 70, 1, st, look, t)
    face_brow(ctx, -1, *st["browL"], look)
    face_brow(ctx, 1, *st["browR"], look)
    # nose
    src(ctx, look["sh"], 0.8); ellipse(ctx, 2, 50, 19, 13); ctx.fill()
    src(ctx, "#ffffff", 0.25); ellipse(ctx, -3, 45, 7, 4); ctx.fill()
    src(ctx, INK, 0.55); ctx.set_line_width(2.2 * LWS)
    ctx.move_to(10, -5); ctx.curve_to(16, 15, 22, 35, 16, 50); ctx.stroke()
    for s in (-1, 1):
        src(ctx, "#7a3a28", 0.75); ellipse(ctx, s * 9, 58, 4.5, 2.6); ctx.fill()
    if look["wrinkles"]:
        src(ctx, INK, 0.35); ctx.set_line_width(2.4 * LWS)
        for s in (-1, 1):
            ctx.move_to(s * 30, 52); ctx.curve_to(s * 48, 70, s * 52, 92, s * 46, 116); ctx.stroke()
            ctx.move_to(s * 58, EYE_Y + 32); ctx.curve_to(s * 70, EYE_Y + 38, s * 85, EYE_Y + 38, s * 98, EYE_Y + 30); ctx.stroke()
            ctx.move_to(s * 30, 140); ctx.curve_to(s * 34, 150, s * 32, 158, s * 26, 164); ctx.stroke()
    face_mouth(ctx, st, look)


def fill_stroke(ctx, fill, lw=2.6, line=None):
    src(ctx, fill); ctx.fill_preserve()
    if lw > 0:
        src(ctx, line or INK); ctx.set_line_width(lw * LWS); ctx.stroke()
    else:
        ctx.new_path()


CHEF_S = 2.2


def draw_chef(ctx, st, t, body=True):
    ctx.save(); ctx.rotate(st["tilt"]); ctx.scale(CHEF_S, CHEF_S)
    L = CHEF_LOOK
    fst = dict(st)
    fst["browL"] = (st["browL"][0] / CHEF_S, st["browL"][1])
    fst["browR"] = (st["browR"][0] / CHEF_S, st["browR"][1])
    if body:
        ctx.rectangle(-52, 140, 104, 140); fill_stroke(ctx, L["sh"], 2.6)
        ctx.move_to(-270, 760); ctx.line_to(-258, 350)
        ctx.curve_to(-248, 292, -185, 268, -66, 252); ctx.line_to(66, 252)
        ctx.curve_to(185, 268, 248, 292, 258, 350); ctx.line_to(270, 760); ctx.close_path()
        fill_stroke(ctx, "#f4f4f1", 2.6)
        src(ctx, "#d9dde3", 0.9); ctx.move_to(150, 280); ctx.curve_to(230, 300, 255, 330, 262, 400); ctx.line_to(266, 760); ctx.line_to(170, 760); ctx.close_path(); ctx.fill()
        src(ctx, INK, 0.5); ctx.set_line_width(2.4 * LWS)
        for s in (-1, 1):
            ctx.move_to(s * 190, 320); ctx.curve_to(s * 185, 450, s * 188, 600, s * 195, 760); ctx.stroke()
        # tie
        ctx.move_to(-17, 262); ctx.line_to(17, 262); ctx.line_to(13, 292); ctx.line_to(-13, 292); ctx.close_path()
        fill_stroke(ctx, "#1e2a4a", 2.2)
        ctx.move_to(-13, 292); ctx.line_to(13, 292); ctx.line_to(24, 640); ctx.line_to(0, 672); ctx.line_to(-24, 640); ctx.close_path()
        fill_stroke(ctx, "#1e2a4a", 2.2)
        for s in (-1, 1):   # collar
            ctx.move_to(s * 10, 262); ctx.line_to(s * 66, 244); ctx.line_to(s * 80, 300); ctx.line_to(s * 22, 300); ctx.close_path()
            fill_stroke(ctx, "#ffffff", 2.4)
    draw_face(ctx, fst, L, t)
    ctx.restore()

# ---------------------------------------------------------------- kevin
BOXES = [  # (x, y, w, h, color) in Kevin-local coords, bottom first
    (130, 220, 210, 125, "#c99a62"),
    (140, 100, 190, 120, "#b98a52"),
    (120, -15, 215, 115, "#d3a86f"),
    (150, -125, 180, 110, "#c08f57"),
    (135, -235, 200, 110, "#cfa36a"),
]


def kevin_state(t):
    st = dict(x=0.0, bob=0.0, blink=0.0, startle=0.0, mouth=0.0, angry=0.0, step=0.0, arms_up=0.0, visible=False)
    if t < 13.3 or t >= 21.0:
        return st
    st["visible"] = True
    if t < KEVIN_STOP:
        u = (t - 13.3) / (KEVIN_STOP - 13.3)
        st["x"] = -760 * (1 - u) - 40 * (1 - u) * u
        st["step"] = (t - 13.3) * 2.0
        st["bob"] = -abs(math.sin(st["step"] * math.pi)) * 14
    else:
        st["bob"] = 3 * math.sin((t - KEVIN_STOP) * 2.5)
    st["blink"] = kf(t, [(KEVIN_BLINK - 0.06, 0.0), (KEVIN_BLINK, 1.0), (KEVIN_BLINK + 0.22, 1.0), (KEVIN_BLINK + 0.34, 0.0)])
    st["startle"] = kf(t, [(BOX_FALL - 0.05, 0.0), (BOX_FALL + 0.08, 1.0), (BOX_FALL + 0.6, 1.0), (BOX_FALL + 0.9, 0.0)])
    st["angry"] = ramp(t, 19.2, 19.45)
    st["arms_up"] = max(ramp(t, BOX_FALL, BOX_FALL + 0.15) * (1 - ramp(t, BOX_FALL + 0.6, BOX_FALL + 0.9)), st["angry"])
    st["mouth"] = talk(t, "kevin")
    return st


def box_pose(i, t):
    if t < BOX_FALL:
        return (0.0, 0.0, 0.0)
    u = t - BOX_FALL
    vx = [-60, 140, -220, 260, -40][i]
    vy = [-150, -380, -560, -700, -900][i]
    w_ = [1.2, -2.0, 2.6, -3.1, 3.8][i]
    dy = vy * u + 0.5 * 2600 * u * u
    return (vx * u, min(dy, 1600), w_ * u)


SHIRT, SHIRT_SH = "#93b8e4", "#7a9fcf"


def draw_kevin(ctx, st, t):
    global LWS
    s = st["startle"]
    L = KEVIN_LOOK
    ctx.save(); ctx.translate(0, st["bob"] - 45 * s)
    hold = st["arms_up"] < 0.5
    for k, sx in enumerate((-50, 50)):        # legs
        ph = math.sin(st["step"] * math.pi + k * math.pi)
        ctx.save(); ctx.translate(sx, 470); ctx.rotate(0.28 * ph)
        ctx.rectangle(-38, 0, 76, 320); fill_stroke(ctx, "#2f3f5f", 3)
        ellipse(ctx, 16, 330, 52, 24); fill_stroke(ctx, "#2b2522", 3)
        ctx.restore()
    ctx.rectangle(-34, 95, 68, 60); fill_stroke(ctx, L["sh"], 3)
    ctx.move_to(-128, 175); ctx.curve_to(-140, 300, -136, 420, -122, 495)
    ctx.line_to(122, 495); ctx.curve_to(136, 420, 140, 300, 128, 175)
    ctx.curve_to(100, 150, 60, 140, 0, 140); ctx.curve_to(-60, 140, -100, 150, -128, 175); ctx.close_path()
    fill_stroke(ctx, SHIRT, 3)
    src(ctx, SHIRT_SH, 0.9); ctx.move_to(60, 150); ctx.curve_to(110, 160, 132, 220, 134, 300); ctx.line_to(124, 492); ctx.line_to(70, 492); ctx.close_path(); ctx.fill()
    for sgn in (-1, 1):
        ctx.move_to(sgn * 4, 145); ctx.line_to(sgn * 52, 138); ctx.line_to(sgn * 40, 190); ctx.close_path(); fill_stroke(ctx, SHIRT, 2.6)
    src(ctx, INK, 0.5); ctx.set_line_width(2.4 * LWS); ctx.move_to(0, 160); ctx.line_to(0, 490); ctx.stroke()
    for i, (bx, by, bw, bh, col) in enumerate(BOXES):
        dx, dy, rot = box_pose(i, t)
        ctx.save(); ctx.translate(bx + bw / 2 + dx, by + bh / 2 + dy + 45 * s); ctx.rotate(rot)
        ctx.rectangle(-bw / 2, -bh / 2, bw, bh); fill_stroke(ctx, col, 3)
        src(ctx, "#ecdcae", 0.9); ctx.rectangle(-bw * 0.08, -bh / 2, bw * 0.16, bh); ctx.fill()
        src(ctx, "#000000", 0.08); ctx.rectangle(bw * 0.2, -bh / 2, bw * 0.3, bh); ctx.fill()
        ctx.restore()
    def arm(x0, y0, x1, y1, x2, y2):
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x0, y0); ctx.curve_to(x1, y1, x1, y1, x2, y2)
        src(ctx, INK); ctx.set_line_width(50 + 6 * LWS); ctx.stroke_preserve()
        src(ctx, SHIRT); ctx.set_line_width(50); ctx.stroke()
        ctx.arc(x2, y2, 26, 0, 7); fill_stroke(ctx, L["skin"], 3)
    if hold:
        arm(-110, 180, -60, 330, 128, 300)
        arm(110, 180, 360, 230, 335, 120)
    else:
        a = st["arms_up"]
        arm(-110, 180, -230, 110 - 60 * a, -250, -40 - 60 * a)
        arm(110, 180, 230, 110 - 60 * a, 250, -40 - 60 * a)
    an = st["angry"]
    fst = dict(lidL=st["blink"] * 1.05, lidR=st["blink"] * 1.05, lowL=0.05, lowR=0.05,
               pup=(0.15 - 0.15 * s, 0.0), dil=1.0 - 0.3 * s, open=1.0 + 0.35 * s,
               browL=(-14 * s - 4 * an, 0.45 * an - 0.25 * s), browR=(-14 * s - 4 * an, 0.45 * an - 0.25 * s),
               mouth_open=max(st["mouth"], 0.8 * s), mouth_w=0.85, smile=0.15 - 0.6 * an, purse=0.0,
               puff=0.0, red=0.0, wet=0.0)
    keep = LWS; LWS = keep * 1.7
    ctx.save(); ctx.translate(0, -30); ctx.scale(0.8, 0.8)
    draw_face(ctx, fst, L, t)
    ctx.restore()
    LWS = keep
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
        strength = 0.18 + 0.22 * ramp(t, 9.0, 13.0)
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

# ---------------------------------------------------------------- text overlays (reference style)
MONT = str(ROOT / "fonts" / "Montserrat-VF.ttf")
NUNI = str(ROOT / "fonts" / "Nunito-VF.ttf")
_fonts = {}
def font(path, size, weight=b"Black"):
    k = (path, size, weight)
    if k not in _fonts:
        f = ImageFont.truetype(path, size)
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
        _fonts[k] = f
    return _fonts[k]

YELLOW = (255, 217, 59)
RED = (226, 54, 43)


def text_center(draw, cx, y, s, f, fill=(255, 255, 255), stroke=0, scol=(20, 14, 10)):
    w = draw.textlength(s, font=f)
    draw.text((cx - w / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=scol)


def red_box(img, rows, cy_top, alpha=1.0, pop=1.0, pad=34):
    """rows: [(text, color, size)] -> red rounded box like the reference title card."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    fonts = [font(MONT, int(sz * pop)) for _, _, sz in rows]
    widths = [d.textlength(tx, font=f) for (tx, _, _), f in zip(rows, fonts)]
    heights = [f.size * 1.08 for f in fonts]
    bw = max(widths) + 2 * pad; bh = sum(heights) + pad * 1.2
    cx = 520
    x0, y0 = cx - bw / 2, cy_top
    d.rounded_rectangle((x0 + 6, y0 + 8, x0 + bw + 6, y0 + bh + 8), radius=26, fill=(0, 0, 0, 70))
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=26, fill=RED + (255,))
    y = y0 + pad * 0.5
    for (tx, col, _), f, w, h in zip(rows, fonts, widths, heights):
        d.text((cx - w / 2, y), tx, font=f, fill=col)
        y += h
    if alpha < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(layer)


def draw_overlays(img, t):
    if t < 2.35:
        a = ramp(t, 0.0, 0.1) * (1 - ramp(t, 2.0, 2.35))
        pop = 1 + 0.18 * (1 - ramp(t, 0.0, 0.2))
        red_box(img, [("SCHAFFST", (255, 255, 255), 104), ("DU ES?", YELLOW, 104)], 170, a, pop)
    cv = countdown_value(t)
    if cv is not None and t < 18.6:
        app = ramp(t, 2.0, 2.25)
        fade = 1 - ramp(t, 18.3, 18.6)
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        tick = (t - 2.0) % 1.0
        pulse = 1 + (0.2 if cv <= 3 else 0.08) * math.exp(-tick * 8)
        if t >= 17.0:
            pulse = 1 + 0.22 * math.exp(-(t - 17.0) * 6)
        bw, bh = 330 * app, 290 * app
        cx, cy = 520, 300
        col = RED + (250,) if cv <= 3 else (28, 25, 24, 235)
        d.rounded_rectangle((cx - bw / 2 + 6, cy - bh / 2 + 8, cx + bw / 2 + 6, cy + bh / 2 + 8), radius=30, fill=(0, 0, 0, 70))
        d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), radius=30, fill=col)
        if app > 0.6:
            f = font(MONT, int(190 * pulse))
            s = str(cv)
            w = d.textlength(s, font=f); bb = f.getbbox(s)
            d.text((cx - w / 2, cy - 38 - (bb[1] + bb[3]) / 2), s, font=f, fill=(255, 255, 255))
            lab = "NICHT BLINZELN" if cv > 0 else "GEBLINZELT!"
            text_center(d, cx, cy + 82, lab, font(MONT, 30, b"ExtraBold"), fill=YELLOW if cv > 3 else (255, 255, 255))
        if fade < 1:
            layer.putalpha(layer.getchannel("A").point(lambda v: int(v * fade)))
        img.alpha_composite(layer)
    if t >= 23.6:
        a = ramp(t, 23.6, 23.8)
        pop = 1 + 0.15 * (1 - ramp(t, 23.6, 23.85))
        red_box(img, [("EHRLICH:", YELLOW, 84), ("BEI WELCHER", (255, 255, 255), 74), ("SEKUNDE?", (255, 255, 255), 74)], 150, a, pop)
    draw_subtitles(img, t)


def draw_subtitles(img, t):
    for L in LINE_DATA:
        if not (L["t0"] - 0.02 <= t <= L["t1"] + 0.35):
            continue
        shown = [i for i, wt in enumerate(L["times"]) if t >= wt]
        if not shown:
            continue
        f = font(NUNI, 70)
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        space = d.textlength(" ", font=f)
        words = [w.upper() for w in L["words"]]
        lines, cur, curw = [], [], 0
        for i, w in enumerate(words):        # chunks of max 2-3 words, like the reference
            ww = d.textlength(w, font=f)
            if cur and (curw + space + ww > 640 or len(cur) >= 3):
                lines.append(cur); cur, curw = [], 0
            cur.append((i, ww)); curw += (space if len(cur) > 1 else 0) + ww
        lines.append(cur)
        last = max(shown)
        ln = next(l for l in lines if last in [i for i, _ in l])
        vis = [(i, ww) for i, ww in ln if i in shown]
        tw = sum(w for _, w in vis) + space * (len(vis) - 1)
        y = 1440
        x = 500 - tw / 2
        d.rounded_rectangle((x - 30, y - 14, x + tw + 30, y + 92), radius=22, fill=(30, 26, 24, 225))
        for i, ww in vis:
            col = YELLOW if i == L["key"] else (255, 255, 255)
            age = t - L["times"][i]
            dy = -10 * math.exp(-age * 16)
            d.text((x, y + dy), words[i], font=f, fill=col)
            x += ww + space
        who = L["who"]
        lab = "KEVIN" if who == "kevin" else "CHEF"
        lf = font(MONT, 30, b"ExtraBold")
        lw_ = d.textlength(lab, font=lf)
        bgc = (127, 224, 192, 255) if who == "kevin" else (240, 128, 58, 255)
        fg = (30, 40, 36) if who == "kevin" else (255, 255, 255)
        d.rounded_rectangle((500 - lw_ / 2 - 18, y - 58, 500 + lw_ / 2 + 18, y - 14), radius=22, fill=bgc)
        d.text((500 - lw_ / 2, y - 54), lab, font=lf, fill=fg)
        img.alpha_composite(layer)
        break

# ---------------------------------------------------------------- frame
BG_SURF, _BG_ARR = build_background()


def render_frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    global LWS
    cam = camera(t)
    LWS = (1.0 / cam[0]) ** 0.6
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
    mouth_screen = world_to_screen((0, 216), cam)
    draw_wind(ctx, t, mouth_screen)
    fl = snow_flake_pos(t, mouth_screen)
    if fl:
        draw_snowflake(ctx, fl[0], fl[1], fl[2], fl[3], fl[4])
    draw_frost(ctx, t)
    draw_vignette(ctx, t)
    # "KLACK" comic text at Kevin's blink
    img = Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).copy()
    if KEVIN_BLINK <= t < KEVIN_BLINK + 0.6:
        d = ImageDraw.Draw(img)
        a = 1 - ramp(t, KEVIN_BLINK + 0.35, KEVIN_BLINK + 0.6)
        ksx, ksy = world_to_screen((KEVIN_WORLD_STOP[0], KEVIN_WORLD_STOP[1] + 200), cam)
        f = font(MONT, int(72 * (1 + 0.3 * math.exp(-(t - KEVIN_BLINK) * 10))))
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
