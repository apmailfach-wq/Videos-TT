"""Render winkel-video.mp4 (1080x1920, 60 fps): "Der leere Spiegel", a short lesson about the blind spots of a lorry.

python3 voices.py && python3 render.py      figures, vehicles and sounds come from ../calvin
"""
import math
import os
import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
os.environ["VOICE_DIR"] = "winkel"
os.environ["SCRIPT_DIR"] = str(HERE)
sys.path[:0] = [str(HERE.parent / "calvin")]
from stage import (BLK, DARK, FPS, GY, INK, NF, R, RED, SS, TOTAL, WHITE, YEL, H, W, at as w, bg_stage, bubble, chip, clamp01,  # noqa: E402
                   cone, cv, eb, eio, eo, front, glow, lerp, light, near_rail, person, s0, s1, side_road, top_view, truck)
import cars  # noqa: E402
from cabins import cab, in_car  # noqa: E402

cars.dark_grey("OMA 1")                                 # the plate already gives the ending away

BLACKTXT = (16, 16, 18)
GREEN = (38, 170, 84)
SR = 48000
SC = []
CX, CY = 815, 1265                                      # the hidden car: left of the buttons, above the description
STOP = s0("h3")
END = s1("q1")


def scene(a, b):
    def deco(f):
        SC.append((a, b, f))
        return f
    return deco


def talk(t, k):
    i = R.KEYS.index(k)
    return any(R.OFF[i] + x["start"] <= t < R.OFF[i] + x["end"] for x in R.TIM[i]["words"]) and ("talk" if int(t * 9) % 2 else "talk2")


# ---------------------------------------------------------------- the searched picture: BMW beside the cab, mirror empty
@lru_cache(maxsize=None)
def bmw(lit):
    im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    front(cv(im).at(CX, 1440, .84), lit)
    if not lit:
        a = im.getchannel("A")
        im = Image.composite(Image.blend(im.convert("RGB"), Image.new("RGB", im.size, (15, 17, 26)), .945), Image.new("RGB", im.size), a.point(lambda v: 255 if v else 0))
        im.putalpha(a)
    return im


_MASK = []


def shadow_mask(im):
    """the dark car never stands out against the red cab: only the part over the road is drawn"""
    if not _MASK:
        r, g, _ = im.split()
        red = ImageChops.subtract(r, g).point(lambda v: 255 if v > 14 else 0).filter(ImageFilter.MaxFilter(9))
        _MASK.append(ImageChops.multiply(bmw(False).getchannel("A"), ImageChops.invert(red)))
    return _MASK[0]


def lorry(t, lit=0.0, eye="open", mth="flat", look=(1, 0), road=None):
    im, c = cab(t, photo=False, dx=-430, eye=eye, mth=mth, look=look)
    im.paste(bmw(False), (0, 0), shadow_mask(im))
    if lit:
        g = bmw(True)
        im.paste(g, (0, 0), g.getchannel("A").point(lambda v: int(v * lit)))
        for x in (CX - 134, CX + 134):
            glow(im, x, 1306, 100, 60, (220, 232, 255), 200 * lit)
    q = c.at(794, 850, .98)                                                # the mirror: road, nobody there
    q.rr(-150, -230, 150, 230, 34, (8, 9, 18), (34, 36, 48), 18)
    q.poly([(-126, 206), (126, 206), (20, -20), (-6, -20)], (30, 32, 44), None)
    for i in range(4):
        u = ((i / 4 - t * .5) % 1) ** 2
        q.poly([(6 - 1 - 3 * u, -18 + 215 * u), (6 + 1 + 3 * u, -18 + 215 * u), (6 + 2 + 4 * u, -18 + 215 * min(1, u + .12)), (6 - 2 - 4 * u, -18 + 215 * min(1, u + .12))],
               (170, 174, 190), None)
    q.line([(-116, -190), (-60, -206)], (70, 76, 100), 6)
    return im, c


def countdown(c, t):
    left = 10 * (1 - t / STOP)
    n = max(1, math.ceil(left))
    k = 1 + .22 * math.exp(-((10 - left) % 1) * 7)
    if n <= 3:                                                          # red alarm on every second
        glow(c.im, 540, 900, 900, 1300, (255, 20, 10), 105 * math.exp(-((10 - left) % 1) * 4))
    c.ell(540, 480, 128, 128, (8, 9, 16), INK, 8)
    c.arc(540, 480, 110, 110, -90, -90 + 360 * clamp01(left / 10), RED if n <= 3 else YEL, 20)
    c.at(540, 480, k).text(0, 0, str(n), BLK, 124 if n < 10 else 104, RED if n <= 3 else WHITE, stroke=6)


@scene(-1, w("h2", "Er"))
def empty(t):
    im, c = lorry(t, look=(1, 0) if t > w("h1", "Und") else (0, 0))
    if t < w("h1", "Und"):
        chip(c, t, -1, 540, 285, "GLEICH KRACHT ES!", RED, WHITE, 84)
    else:
        chip(c, t, w("h1", "Und"), 540, 285, "DER SPIEGEL IST LEER", YEL, BLACKTXT, 74)
    countdown(c, t)
    return im, (0, 0)


@scene(w("h2", "Er"), s0("g2"))
def blink(t):
    im, c = side_road(t, 900)
    x = 190 + 20 * math.sin(t)
    cone(im, x + 716, GY - 72, 420, 100)
    truck(c.at(x, GY + math.sin(t * 22), 1))
    if int(t * 3.4) % 2 == 0:
        for q in (x + 704, x + 6):
            glow(im, q, GY - 100, 90, 70, (255, 170, 20), 250)
            c.ell(q, GY - 100, 11, 11, (255, 206, 90), None)
    near_rail(c, t, 900)
    countdown(c, t)
    return im, (0, 0)


@scene(s0("g2"), STOP)
def fits(t):
    im, c = lorry(t, eye="half", mth=talk(t, "g2") or "flat")
    countdown(c, t)
    bubble(c, t, w("g2", "Das"), 300, 690, ["Das passt."], (215, 800), size=66)
    return im, (0, 0)


@scene(STOP, w("a1", "Direkt"))
def freeze(t):
    im, c = lorry(STOP, eye="half")
    im = Image.blend(im, im.convert("L").convert("RGB"), .8)
    c = cv(im)
    if t - STOP < .1:
        im.paste((255, 255, 255), (0, 0, W * SS, H * SS))
        return im, (0, 0)
    chip(c, t, STOP + .1, 540, 340, "STOPP!", RED, WHITE, 170)
    chip(c, t, w("h3", "Siehst"), 540, 560, "SIEHST DU DAS AUTO?", YEL, BLACKTXT, 78)
    sh = 16 * math.exp(-(t - STOP) * 7)
    return im, (sh * math.sin(t * 90), sh * math.cos(t * 77), 1 + .04 * clamp01((t - STOP) / 3), 900, 700)


def ring(c, x, y, rx, ry, t, t0):
    if t > t0:
        n = max(2, int(72 * eo((t - t0) / .35)))
        c.line([(x + rx * math.cos(math.radians(i * 5 - 80)), y + ry * math.sin(math.radians(i * 5 - 80))) for i in range(n + 1)], RED, 13)


@scene(w("a1", "Direkt"), w("a1", "Für"))
def found(t):
    t0 = w("a1", "Direkt")
    im, c = lorry(STOP, lit=clamp01((t - t0 - .15) / .3), eye="half")
    chip(c, t, t0, 590, 560, "DA IST ER!", RED, WHITE, 112)
    ring(c, CX, CY, 232, 215, t, t0 + .1)
    return im, (0, 0, 1 + .15 * eo((t - t0) / .5), 1080, 1380)


# ---------------------------------------------------------------- from above
def road(t, v=900.):
    im = bg_stage().copy()
    im.paste((8, 13, 14), (0, 0, W * SS, H * SS))
    c = cv(im)
    c.rr(60, -20, 900, H + 20, 0, (31, 33, 43), None)
    for x in (116, 836):
        c.rr(x, -20, x + 10, H + 20, 0, WHITE, None)
    for k in range(-1, 9):
        y = k * 270 + t * v % 270
        c.rr(471, y, 481, y + 110, 0, (226, 228, 236), None)
    for x in (32, 890):
        for k in range(-1, 18):
            y = k * 120 + t * v % 120
            c.rr(x - 14, y, x + 34, y + 14, 2, (62, 66, 78), None)
        for o, col in ((0, (206, 212, 224)), (6, (108, 114, 130)), (12, (176, 184, 198)), (18, (74, 79, 94))):
            c.rr(x + o, -20, x + o + 6, H + 20, 0, col, None)
    return im, c


def lorry_top(im, c, x, y, t, on=False):
    light(im, [(x - 50, y - 240), (x + 50, y - 240), (x + 130, y - 520), (x - 130, y - 520)], (255, 240, 178), 50, 24)
    q = c.at(x, y, 1.5)
    q.rr(-58, -76, 58, 210, 5, (190, 197, 212), INK, 6)
    for k in range(-52, 200, 32):
        q.line([(-50, k), (50, k)], (158, 166, 184), 3)
    q.rr(-56, -160, 56, -88, 12, (206, 40, 28), INK, 6)
    q.rr(-46, -156, 46, -140, 5, (24, 32, 56), None)
    for s in (-1, 1):
        q.rr(s * 66 - 8, -150, s * 66 + 8, -134, 4, (20, 22, 28), INK, 3)
    if on and int(t * 3.4) % 2 == 0:
        for k in (-158, 208):
            glow(im, x - 90, y + k * 1.5, 76, 76, (255, 170, 20), 240)
            c.ell(x - 86, y + k * 1.5, 13, 13, (255, 206, 90), None)


LX, LY, CARX = 655, 860, 340
ZONES = {"links": ([(570, 610), (570, 1130), (230, 1130), (230, 760), (460, 640)], (400, 900)),
         "rechts": ([(740, 610), (740, 1130), (880, 1130), (880, 700)], (815, 960)),
         "vorne": ([(570, 600), (740, 600), (770, 455), (540, 455)], (LX, 528)),
         "hinten": ([(570, 1190), (740, 1190), (790, 1400), (520, 1400)], (LX, 1300))}


def zones(im, c, t, times):
    for k, t0 in times.items():
        if t > t0:
            p, (x, y) = ZONES[k]
            u = eo((t - t0) / .3)
            light(im, [(x + (a - x) * u, y + (b - y) * u) for a, b in p], (255, 40, 30), int(150 + 40 * math.sin(t * 9)), 10)


@scene(w("a1", "Für"), w("a2", "Und"))
def invisible(t):
    im, c = road(t)
    zones(im, c, t, {"links": w("a1", "Für") + .15})
    lorry_top(im, c, LX, LY, t, True)
    top_view(c.at(CARX, 850 + 5 * math.sin(t * 3), 1.4))
    if t < w("a2", "Das"):
        chip(c, t, w("a1", "komplett"), 540, 330, "KOMPLETT UNSICHTBAR", RED, WHITE, 70)
    chip(c, t, w("a2", "tote"), 540, 330, "TOTER WINKEL", YEL, BLACKTXT, 116)
    return im, (0, 0)


@scene(w("a2", "Und"), s0("b1"))
def four(t):
    im, c = road(t)
    names = list(ZONES)
    tm = {k: w("a2", k) for k in names}
    zones(im, c, t, tm)
    lorry_top(im, c, LX, LY, t)
    for k in names:
        x, y = ZONES[k][1]
        chip(c, t, tm[k], x, y, k.upper(), DARK, WHITE, 40 if k == "rechts" else 50)
    n = sum(t > v for v in tm.values())
    chip(c, t, w("a2", "VIER"), 540, 320, f"{n} VON 4 TOTEN WINKELN" if n else "4 TOTE WINKEL", YEL, BLACKTXT, 66)
    return im, (0, 0)


# ---------------------------------------------------------------- the sentence to remember
@scene(s0("b1"), s0("c1"))
def face(t):
    im = bg_stage("blue").copy()
    c = cv(im)
    t1 = w("b1", "nicht", 1) + .75
    seen = t > t1
    col = GREEN if seen else RED if t > w("b1", "sieht") else (34, 36, 48)
    c.rr(250, 640, 830, 1330, 80, (8, 9, 18), INK, 60)
    ins = Image.new("RGB", im.size, (20, 23, 38))
    q = cv(ins)
    q.poly([(260, 1330), (820, 1330), (610, 900), (560, 900)], (34, 36, 50), None)
    if seen:
        u = eo((t - t1) / .3)
        q.poly([(250, 640), (830, 640), (830, 1330), (250, 1330)], (58, 40, 48), None)
        glow(ins, 540, 960, 340, 340, (226, 160, 96), 90)
        person(q.at(lerp(860, 540, u), 1790, 1.65), "herbert", t=t, legs=False, eye="open", mth="smile", look=(0, .1))
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([250 * SS, 640 * SS, 830 * SS, 1330 * SS], 80 * SS, fill=255)
    im.paste(ins, (0, 0), m)
    k = [(x + 80 * math.cos(math.radians(g)), y + 80 * math.sin(math.radians(g))) for x, y, g0 in ((330, 720, 180), (750, 720, 270), (750, 1250, 0), (330, 1250, 90))
         for g in range(g0, g0 + 91, 6)]
    c.line(k + k[:2], INK, 48)
    c.line(k + k[:2], col, 32)
    if not seen:
        c.text(540, 940, "?", BLK, 260, (70, 76, 104))
        chip(c, t, s0("b1") + .1, 540, 330, "MERK DIR DAS:", DARK, WHITE, 70)
        chip(c, t, w("b1", "Siehst"), 540, 470, "KEIN GESICHT IM SPIEGEL?", YEL, BLACKTXT, 66)
        chip(c, t, w("b1", "sieht"), 540, 1180, "ER SIEHT DICH NICHT!", RED, WHITE, 72)
    else:
        chip(c, t, t1, 540, 440, "GESICHT DA? BESSER!", GREEN, WHITE, 74)
    return im, (0, 0)


# ---------------------------------------------------------------- pay-off
@scene(s0("c1"), w("c1", "Denn"))
def brakes(t):
    a, b = s0("c1"), w("c1", "Bremst")
    im, c = road(t)
    u = eio(clamp01((t - a - .15) / 1.9))
    v = eo(clamp01((t - b) / .9))
    yj = 850 + 455 * v
    if t > b:
        for s in (-1, 1):
            c.rr(CARX + s * 38 - 8, yj - 330 * v, CARX + s * 38 + 8, yj, 3, (14, 15, 20), None)
            glow(im, CARX + s * 40, yj + 135, 70, 60, (255, 40, 24), 240)
    top_view(c.at(CARX, yj, 1.4), brake=t > b)
    lorry_top(im, c, lerp(LX, CARX, u), LY - 40 * u, t, True)
    for s in (-1, 1):                                                   # low beam of the car, sparks of rain on the hot tyres
        if t > b:
            for i in range(9):
                q = (i / 9 + t * 2.3) % 1
                c.ell(CARX + s * (46 + 60 * q), yj + 90 + 90 * q + 8 * math.sin(i * 7), 7 * (1 - q) + 1, 7 * (1 - q) + 1, (200, 206, 220), None)
    chip(c, t, b, 520, 320, "BREMST!", RED, WHITE, 130)
    chip(c, t, w("c1", "letzter"), 520, 490, "NUR NOCH 1 METER", YEL, BLACKTXT, 68)
    sh = 9 * math.exp(-max(0, t - b) * 2) if t > b else 0
    return im, (sh * math.sin(t * 80), sh * math.cos(t * 67))


@scene(w("c1", "Denn"), s0("o1"))
def who(t):
    im = bg_stage("red").copy()
    c = cv(im)
    glow(im, 540, 1380, 560, 90, (0, 0, 0), 220)
    front(c.at(540, 1360, 1.75), True)
    for s in (-1, 1):
        glow(im, 540 + s * 280, 1085, 230, 120, (214, 228, 255), 170)
    c.text(540, 850, "?", BLK, 170, YEL, stroke=8)
    chip(c, t, w("c1", "Denn"), 540, 330, "WER FÄHRT DA?", DARK, WHITE, 84)
    chip(c, t, w("c1", "nicht"), 540, 480, "NICHT DENNIS!", YEL, BLACKTXT, 92)
    return im, (0, 0)


@scene(s0("o1"), s0("q1"))
def oma(t):
    t1 = s1("o1") - 1.5
    im, c = in_car(t, "oma", eye="happy" if t > t1 else "open", mth=talk(t, "o1") or "grin", look=(0, .1))
    bubble(c, t, s0("o1"), 540, 440, ["Dennis hat Fahrverbot."], (640, 660), w("o1", "Jetzt"), size=62)
    chip(c, t, w("o1", "Jetzt"), 540, 460, "JETZT FÄHRT OMA!", YEL, BLACKTXT, 86)
    return im, (0, 0)


@scene(s0("q1"), w("q1", "Schau"))
def proof(t):
    t0 = w("q1", "BMW")
    im, c = lorry(t, lit=.8 * clamp01((t - t0) / .4))
    ring(c, CX, CY, 232, 215, t, t0)
    chip(c, t, w("q1", "Der"), 540, 330, "ER WAR IMMER DA", RED, WHITE, 86)
    return im, (0, 0)


@scene(w("q1", "Schau"), 1e9)
def loop(t):
    """same picture as the very first frame: the film closes into a circle"""
    im, c = lorry(t - END, look=(0, 0))
    chip(c, t, w("q1", "Schau"), 540, 330, "SCHAU NOCHMAL HIN ...", YEL, BLACKTXT, 70)
    return im, (0, 0)


# ---------------------------------------------------------------- frame
@lru_cache(maxsize=None)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - 540) / 900) ** 2 + ((yy - 900) / 1300) ** 2)
    return Image.fromarray(np.maximum(np.clip((r - .6) * 190, 0, 140), np.clip(1 - yy / 380, 0, 1) * 130).astype(np.uint8))


@lru_cache(maxsize=None)
def rain_tile(n):
    """streaks on a canvas that repeats vertically"""
    rnd = np.random.default_rng(n)
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for _ in range((150, 70)[n]):
        x, y, q = rnd.uniform(-20, W + 60), rnd.uniform(0, H), rnd.uniform(.6, 1) * (46, 96)[n]
        for o in (-H, 0, H):
            d.line([(x, y + o), (x - q * .16, y + o + q)], fill=int(rnd.uniform(30, 62)), width=(2, 3)[n])
    return im.filter(ImageFilter.GaussianBlur(.8))


def rain(im, t):
    m = Image.new("L", (W, H), 0)
    for n, v in ((0, 1900), (1, 2800)):
        y = int(t * v) % H
        g = rain_tile(n)
        q = Image.new("L", (W, H))
        q.paste(g, (0, y))
        q.paste(g, (0, y - H))
        m = ImageChops.lighter(m, q)
    im.paste((190, 206, 236), (0, 0), m)
    return im


NAMES = {"herbert": "LKW-FAHRER"}
SPEAK = {"oma": (216, 160, 255), "herbert": (130, 190, 255)}


def render_frame(fi):
    t = fi / FPS
    a, b, f = next(((a, b, f) for a, b, f in reversed(SC) if t >= a - 1e-6), SC[0])
    im, (dx, dy, *z) = f(t)
    z, zx, zy = z or (1, W / 2, 900)
    a, b = max(0, a), min(b, TOTAL)
    push = .04 * clamp01((t - a) / max(1, b - a)) + (.06 * (1 - eo((t - a) / .22)) if a > 0 else 0)
    if f in (empty, fits, freeze, found, proof, loop):                       # the searched picture never zooms: nothing leaves the frame
        push = 0
    k = SS / ((1 + push + .012) * z)
    im = im.transform((W, H), Image.AFFINE, (k, 0, zx * SS - k * (zx + dx), 0, k, zy * SS - k * (zy + dy)), Image.BILINEAR)
    if f in (empty, blink, fits, freeze, found, oma, proof, loop):
        im = rain(im, STOP if f in (freeze, found) else t - END if f is loop else t)
    if a > 0 and t - a < .08 and f is not freeze:
        im = Image.blend(im, Image.new("RGB", im.size, (0, 0, 0)), .5 * (1 - (t - a) / .08))
    b8 = im.resize((W // 8, H // 8), Image.BOX).point(lambda v: max(0, v - 150) * 2)
    im = ImageChops.screen(im, b8.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * .24)).resize((W, H), Image.BILINEAR))
    im.paste((0, 0, 0), (0, 0, W, H), vignette())
    for ci, c in enumerate(R.CAPS):
        if c["start"] <= t < c["end"]:
            act = max([i for i, x in enumerate(c["words"]) if t >= x["start"]] or [0])
            g = R.cap_img(ci, act)
            s = min(.9, 800 / g.width) * (.9 + .1 * eb((t - c["start"]) / .12, 2))
            g = g.resize((int(g.width * s), int(g.height * s)), Image.BICUBIC)
            sp = next((x["who"] for x, o in zip(reversed(sys.modules["script"].SCENES), reversed(R.OFF)) if t >= o - .01), "erz")
            y = 1530
            if sp in SPEAK:
                ImageDraw.Draw(im).text((540, y - 72), NAMES.get(sp, sp.upper()), font=R.font(BLK, 34), fill=SPEAK[sp], anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
            im.paste(g, (540 - g.width // 2, y - g.height // 2), g)
            break
    ImageDraw.Draw(im).rectangle([0, 0, W * t / TOTAL, 9], fill=YEL)
    return im.tobytes()


# ---------------------------------------------------------------- sound
def pcm(p):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


@lru_cache(maxsize=None)
def snd(n):
    x = pcm(R.BUILD / "sfx" / f"{n}.mp3")
    return x / max(1e-4, np.abs(x).max())


def soundtrack():
    out = np.zeros((int((TOTAL + 1) * SR), 2), np.float32)

    def put(name, t, g, dur=None, fade=.08):
        x = snd(name)
        if dur:
            x = np.tile(x, (int(dur * SR / len(x)) + 1, 1))[:int(dur * SR)]
        x = x * g
        n = min(len(x) // 2, int(fade * SR))
        if dur and n:
            x[:n] *= np.linspace(0, 1, n)[:, None]
            x[-n:] *= np.linspace(1, 0, n)[:, None]
        i = int(max(0, t) * SR)
        x = x[:max(0, len(out) - i)]
        out[i:i + len(x)] += x

    def bed(name, a, b, g, fade=.25):
        put(name, a, g, b - a, fade)
    a1 = w("a1", "Direkt")
    bed("drone", 0, STOP, .2, .02)
    bed("truck", 0, STOP, .3, .02)
    bed("tick", 0, STOP, .4, .02)
    bed("heart", w("h2", "Nichts"), STOP, .6)
    put("blinker", w("h2", "Er"), .6, STOP - w("h2", "Er"), .03)
    r = snd("riser")
    x = r[-int(min(len(r) / SR, 4) * SR):] * .5
    i = int(STOP * SR) - len(x)
    out[i:i + len(x)] += x
    put("boom", STOP, 1.1)
    bed("heart", STOP + .6, a1, .8, .05)
    put("boom", a1, .8)
    bed("drone", a1, s0("c1"), .16)
    bed("truck", w("a1", "Für"), s0("b1"), .22)
    put("fail", w("a1", "komplett"), .5)
    for k in ZONES:
        put("ping", w("a2", k), .45)
    put("fail", w("b1", "sieht"), .5)
    put("ping", w("b1", "nicht", 1) + .75, .6)
    bed("truck", s0("c1"), w("c1", "Denn"), .3)
    put("blinker", s0("c1"), .5, 1.2, .05)
    put("screech", w("c1", "Bremst"), .7, 1.3, .1)
    bed("engine_loop", w("c1", "Denn"), s0("o1"), .3)
    put("boom", s0("o1"), .7)
    put("rev", s0("o1") - .1, .55, s0("q1") - s0("o1") + .1, .3)
    put("boom", w("q1", "BMW"), .7)
    bed("drone", s0("q1"), TOTAL, .2, .02)
    bed("truck", w("q1", "Schau"), TOTAL, .3, .02)
    for a, b, f in SC[1:]:
        if f not in (freeze, found):
            put("whoosh", a - .3, .25)
    return out[:int(TOTAL * SR)]


def mix():
    B = R.BUILD
    v = np.zeros((int(TOTAL * SR), 2), np.float32)
    for o, s in zip(R.OFF, R.TIM):
        x = pcm(s["audio"])
        i = int(o * SR)
        x = x[:len(v) - i]
        v[i:i + len(x)] += x
    for n, x in (("voice", v), ("sfx", soundtrack())):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-c:a", "pcm_f32le", str(B / f"{n}.wav")],
                       input=x.astype(np.float32).tobytes(), check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(B / "voice.wav"), "-i", str(B / "sfx.wav"), "-filter_complex",
                    "[0:a]asplit[v][k];[1:a]volume=0.75[s];[s][k]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=260[d];"
                    "[v][d]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.79:level=0:attack=2:release=60", "-ar", str(SR), str(B / "mix.wav")], check=True)


def main():
    R.CAPS[:] = R.build_caps()
    B = R.BUILD
    if sys.argv[1:2] == ["sheet"]:                                           # contact sheet: two pictures per scene
        ts = [q for a, b, _ in SC for a, b in [(max(a, 0), min(b, TOTAL))] for q in (a + .35 * (b - a), a + .92 * (b - a))]
        with Pool(4) as p:
            I = p.map(render_frame, [int(q * FPS) for q in ts], chunksize=1)
        o = Image.new("RGB", (8 * 270, math.ceil(len(I) / 8) * 480))
        for i, x in enumerate(I):
            g = Image.frombytes("RGB", (W, H), x)
            for q in ((0, 0, W, 130), (950, 850, W, 1600), (0, 1600, W, H)):          # covered by the TikTok interface
                g.paste(Image.blend(g.crop(q), Image.new("RGB", (q[2] - q[0], q[3] - q[1]), (0, 200, 200)), .3), q[:2])
            o.paste(g.resize((270, 480), Image.LANCZOS), (i % 8 * 270, i // 8 * 480))
        o.save(B / "sheet.png")
        return
    mix()
    out = R.ROOT / "winkel-video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", str(B / "mix.wav"), "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries",
                          "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", str(out)], stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for buf in pool.imap(render_frame, range(NF), chunksize=8):
            p.stdin.write(buf)
    p.stdin.close()
    if p.wait():
        raise SystemExit("Error: ffmpeg failed")
    print("done", out, f"{NF / FPS:.1f}s")


if __name__ == "__main__":
    main()
