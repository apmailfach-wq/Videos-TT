"""Render fakepolizei-video.mp4 (1080x1920, 30 fps): night/neon "true story" look.

Based on a real case (Villingen-Schwenningen, Dec 2026): two young men posed as police
with an illegal blue light, stopped cars and livestreamed it on TikTok, then got arrested.
Usage: python3 tts.py && python3 render.py   |   python3 render.py preview 1 8 20
"""
import json, math, os, subprocess, sys, wave
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build" / "fakepolizei"
OUT = ROOT / os.environ.get("VIDEO_OUT", "fakepolizei-video.mp4")
W, H, FPS, SR = 1080, 1920, 30, 48000
GAP, TAIL = 0.16, 0.5

F_HEAD = str(ROOT / "fonts" / "Unbounded_900Black.ttf")
F_BOLD = str(ROOT / "fonts" / "Unbounded_700Bold.ttf")
F_HAND = str(ROOT / "fonts" / "Caveat_700Bold.ttf")
F_BODY = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"

BLUE, RED, WHITE = (40, 120, 255), (255, 45, 70), (255, 255, 255)
YEL, INK, NIGHT = (255, 214, 0), (8, 10, 18), (6, 8, 20)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from script import SCENES  # noqa: E402

KEYS = [s["key"] for s in SCENES]
TIM = json.loads((BUILD / "timings.json").read_text())
DUR = [min(s["duration"], s["words"][-1]["end"] + GAP) for s in TIM]
OFF = [sum(DUR[:i]) for i in range(len(DUR))]
TOTAL = sum(DUR) + TAIL
NF = int(math.ceil(TOTAL * FPS))
WORDS = [(OFF[i] + w["start"], OFF[i] + w["end"], w["text"], KEYS[i]) for i, s in enumerate(TIM) for w in s["words"]]


def at(key, word, occ=0):
    n = 0
    for st, _, tx, k in WORDS:
        if k == key and tx.strip(".,!?").startswith(word):
            if n == occ:
                return st - 0.05
            n += 1
    raise KeyError((key, word))


def s0(key):
    return OFF[KEYS.index(key)]


def s1(key):
    i = KEYS.index(key)
    return OFF[i] + DUR[i] + (TAIL if i == len(KEYS) - 1 else 0)


@lru_cache(None)
def font(p, s):
    return ImageFont.truetype(p, s)


def cl(x):
    return max(0.0, min(1.0, x))


def eout(x):
    return 1 - (1 - cl(x)) ** 3


def eback(x, s=1.7):
    x = cl(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


# ------------------------------------------------------------------ cached sprites
@lru_cache(None)
def text_img(text, path, size, fill=WHITE, stroke=0, sfill=INK, glow=None):
    f = font(path, size)
    l, t, r, b = f.getbbox(text, stroke_width=stroke)
    pad = 60 if glow else 10
    im = Image.new("RGBA", (r - l + pad * 2, b - t + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if glow:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).text((pad - l, pad - t), text, font=f, fill=glow + (255,), stroke_width=stroke + 6)
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(22)))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(8)))
    d.text((pad - l, pad - t), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
    return im


SAFE_L, SAFE_R = 90, W - 90          # keep clear of frame edges and TikTok's right-hand buttons
VIOL = []


def solid_bbox(im):
    return im.getchannel("A").point(lambda v: 255 if v > 140 else 0).getbbox() or (0, 0, im.width, im.height)


def paste_c(frame, im, cx, cy, scale=1.0, alpha=1.0, rot=0):
    if alpha <= 0.01 or scale <= 0.02:
        return
    l, _, r, _ = solid_bbox(im)
    room = 2 * min(cx - SAFE_L, SAFE_R - cx) * (0.94 if rot else 1.0)
    scale = min(scale, room / max(1, r - l))
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if rot:
        im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    x0 = int(cx - im.width / 2)
    if os.environ.get("CHECK"):
        bl, _, br, _ = solid_bbox(im)
        if x0 + bl < SAFE_L - 2 or x0 + br > SAFE_R + 2:
            VIOL.append((x0 + bl, x0 + br))
    frame.alpha_composite(im, (x0, int(cy - im.height / 2)))


def pop(frame, im, cx, cy, t, t0, dur=0.35, rot=0, out=None):
    if t < t0:
        return
    a = 1.0
    if out is not None and t > out - 0.2:
        a = cl((out - t) / 0.2)
    paste_c(frame, im, cx, cy, max(0.02, eback((t - t0) / dur)), a, rot)


@lru_cache(None)
def background():
    y = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([10, 14, 40]), np.array([2, 3, 10])
    g = (top * (1 - y) + bot * y)[:, None, :].repeat(W, 1).reshape(H, W, 3)
    rng = np.random.default_rng(4)
    im = Image.fromarray(g.astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    for _ in range(140):  # stars
        x, yy, r = rng.integers(0, W), rng.integers(0, 900), rng.random() * 2.2
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 255, 255, int(80 + 120 * rng.random())))
    # skyline
    x = 0
    while x < W:
        bw, bh = int(rng.integers(70, 160)), int(rng.integers(160, 420))
        d.rectangle((x, 1500 - bh, x + bw, 1500), fill=(12, 14, 26))
        for wy in range(1500 - bh + 25, 1490, 46):
            for wx in range(x + 14, x + bw - 20, 34):
                if rng.random() < 0.28:
                    d.rectangle((wx, wy, wx + 14, wy + 20), fill=(255, 200, 110, 150))
        x += bw + int(rng.integers(4, 20))
    d.rectangle((0, 1500, W, H), fill=(14, 15, 22))  # road
    for i in range(0, W, 160):
        d.rectangle((i + 30, 1690, i + 110, 1704), fill=(220, 220, 220, 120))
    return im


@lru_cache(None)
def car():
    w, h = 620, 300
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 120, w - 20, 250), 40, fill=(28, 32, 44))
    d.polygon([(130, 125), (200, 40), (430, 40), (510, 125)], fill=(28, 32, 44))
    d.polygon([(165, 120), (215, 58), (305, 58), (305, 120)], fill=(70, 110, 160))
    d.polygon([(325, 120), (325, 58), (420, 58), (475, 120)], fill=(70, 110, 160))
    for cx in (150, 470):
        d.ellipse((cx - 55, 200, cx + 55, 300), fill=(10, 10, 14))
        d.ellipse((cx - 25, 230, cx + 25, 270), fill=(90, 90, 100))
    d.rounded_rectangle((w - 60, 150, w - 22, 180), 8, fill=(255, 240, 180))
    return im


@lru_cache(None)
def beacon(on_blue):
    im = Image.new("RGBA", (260, 260), (0, 0, 0, 0))
    col = BLUE if on_blue else RED
    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((40, 40, 220, 220), fill=col + (255,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
    ImageDraw.Draw(im).rounded_rectangle((95, 110, 165, 150), 12, fill=(200, 230, 255) if on_blue else (255, 200, 210))
    return im


@lru_cache(None)
def phone():
    w, h = 620, 1000
    im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((40, 50, w + 40, h + 50), 70, fill=(0, 0, 0, 200))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 40, w + 40, h + 40), 70, fill=(20, 20, 24), outline=(90, 90, 100), width=6)
    d.rounded_rectangle((62, 62, w + 18, h + 18), 54, fill=(14, 18, 36))
    d.rounded_rectangle((w / 2 - 30, 78, w / 2 + 110, 112), 17, fill=(0, 0, 0))
    return im


def live_badge():
    return text_img(" LIVE ", F_HEAD, 40, WHITE)


@lru_cache(None)
def stamp(text, col, size=96):
    t = text_img(text, F_HEAD, size, col)
    im = Image.new("RGBA", (t.width + 60, t.height + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, im.width - 8, im.height - 8), 22, outline=col, width=12)
    im.alpha_composite(t, (30, 20))
    return im


@lru_cache(None)
def handcuffs():
    im = Image.new("RGBA", (520, 300), (0, 0, 0, 0))
    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for cx in (130, 390):
        d.ellipse((cx - 100, 50, cx + 100, 250), outline=(230, 235, 245), width=34)
    d.line((230, 150, 290, 150), fill=(230, 235, 245), width=22)
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(16)).point(lambda v: v // 2))
    im.alpha_composite(g)
    return im


@lru_cache(None)
def pin():
    im = Image.new("RGBA", (180, 240), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 170, 170), fill=RED)
    d.polygon([(30, 130), (150, 130), (90, 235)], fill=RED)
    d.ellipse((55, 55, 125, 125), fill=WHITE)
    return im


@lru_cache(None)
def bubble(text):
    f = font(F_BODY, 50)
    lines = ["Führerschein und", "Fahrzeugpapiere, bitte!"]
    w = int(max(f.getlength(l) for l in lines)) + 80
    h = 70 * len(lines) + 60
    im = Image.new("RGBA", (w, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w, h), 36, fill=WHITE)
    d.polygon([(70, h - 2), (130, h - 2), (60, h + 38)], fill=WHITE)
    for i, l in enumerate(lines):
        d.text((40, 30 + 70 * i), l, font=f, fill=INK)
    return im


@lru_cache(None)
def heart(col):
    im = Image.new("RGBA", (90, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((5, 10, 47, 52), fill=col)
    d.ellipse((43, 10, 85, 52), fill=col)
    d.polygon([(8, 40), (82, 40), (45, 84)], fill=col)
    return im


# ------------------------------------------------------------------ layers
def police_light(frame, t, strength):
    if strength <= 0:
        return
    ph = int(t * 6) % 2
    col = BLUE if ph == 0 else RED
    side = 0 if ph == 0 else W
    a = int(110 * strength * (0.6 + 0.4 * math.sin(t * 40) ** 2))
    g = glow_disc(col, side)
    g2 = g.copy()
    g2.putalpha(g.getchannel("A").point(lambda v: v * a // 255))
    frame.alpha_composite(g2)


@lru_cache(None)
def glow_disc(col, side):
    im = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((side // 4 - 220, -60, side // 4 + 220, H // 4 + 60), fill=col + (255,))
    return im.filter(ImageFilter.GaussianBlur(60)).resize((W, H), Image.BILINEAR)


def captions(frame, t):
    cur = [w for w in WORDS if w[0] - 0.02 <= t]
    if not cur or t > cur[-1][1] + 0.6:
        return
    i = len(cur) - 1
    k = cur[-1][3]
    grp_start = i - (i % 3)
    grp = [w for w in WORDS[grp_start:grp_start + 3] if w[3] == k]
    ims = [text_img(w[2].upper(), F_HEAD, 64, YEL if w is cur[-1] else WHITE, 8, INK) for w in grp]
    gap = 6
    total = sum(im.width for im in ims) + gap * (len(ims) - 1)
    sc = min(1.0, (SAFE_R - SAFE_L) / total)
    x = W / 2 - total * sc / 2
    for im in ims:
        paste_c(frame, im, x + im.width * sc / 2, 1450, sc)
        x += (im.width + gap) * sc


def headline(frame, t, lines, y0=330, size=104, col=WHITE, glow=BLUE):
    for j, (txt, t0) in enumerate(lines):
        if t >= t0:
            im = text_img(txt, F_HEAD, size, col if j < len(lines) - 1 or col != WHITE else col, 6, INK, glow)
            paste_c(frame, im, W / 2, y0 + j * (size + 34), max(0.02, eback((t - t0) / 0.28)))


def top_banner(frame, t):
    im = text_img("BASIEREND AUF ECHTEN EREIGNISSEN", F_BOLD, 34, WHITE)
    bg = Image.new("RGBA", (im.width + 40, im.height + 10), (229, 20, 40, 235))
    bg.alpha_composite(im, (20, 5))
    paste_c(frame, bg, W / 2, 120)


def progress(frame, t):
    d = ImageDraw.Draw(frame)
    d.rectangle((0, H - 14, W, H), fill=(255, 255, 255, 40))
    d.rectangle((0, H - 14, int(W * t / TOTAL), H), fill=YEL)


def scene_hook(f, t):
    s = s0("hook")
    police_light(f, t, 1.0)
    # phone with livestream inside
    p = phone()
    sc = 0.92 + 0.04 * eout((t - s) / 6)
    pi = p.copy()
    inner = Image.new("RGBA", (556, 936), (0, 0, 0, 0))
    inner.alpha_composite(background().crop((262, 700, 262 + 556, 700 + 936)).resize((556, 936)))
    ci = car()
    xcar = 556 / 2 + 160 - 260 * eout((t - s) / 3)
    inner.alpha_composite(ci.resize((420, 203)), (int(xcar - 210), 560))
    bi = beacon(int(t * 6) % 2 == 0)
    inner.alpha_composite(bi.resize((150, 150)), (int(xcar - 75), 470))
    if t >= at("hook", "live") - 0.3:
        lb = live_badge()
        bg = Image.new("RGBA", (lb.width, lb.height), RED + (255,))
        bg.alpha_composite(lb)
        inner.alpha_composite(bg, (36, 70))
    pi.alpha_composite(inner, (62, 62))
    mask = Image.new("L", pi.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((62, 62, 678, 998), 54, fill=255)
    base = p.copy()
    base.paste(pi, (0, 0), mask)
    paste_c(f, base, W / 2, 1030, sc * 0.72)
    headline(f, t, [("ZWEI TYPEN", s), ("SPIELEN", at("hook", "spielen")), ("POLIZEI", at("hook", "Polizei"))],
             y0=300, size=118)


def scene_real(f, t):
    s = s0("real")
    police_light(f, t, 0.35)
    pop(f, stamp("KEIN FILM", RED, 110), W / 2, 420, t, s, rot=-6)
    pop(f, pin(), W / 2, 820, t, at("real", "Villingen") - 0.2)
    pop(f, text_img("VILLINGEN-", F_HEAD, 92, WHITE, 6, INK, BLUE), W / 2, 1040, t, at("real", "Villingen"))
    pop(f, text_img("SCHWENNINGEN", F_HEAD, 92, WHITE, 6, INK, BLUE), W / 2, 1150, t, at("real", "Villingen") + 0.15)
    pop(f, text_img("DEZEMBER 2026", F_BOLD, 56, YEL), W / 2, 1290, t, at("real", "Dezember"))


def scene_stop(f, t):
    s = s0("stop")
    police_light(f, t, 0.8)
    pop(f, text_img("18 & 19", F_HEAD, 170, YEL, 8, INK, RED), W / 2, 380, t, at("stop", "18"))
    pop(f, text_img("JAHRE ALT", F_BOLD, 60, WHITE), W / 2, 520, t, at("stop", "19"))
    xc = W + 400 - (W / 2 + 400) * eout((t - at("stop", "halten")) / 1.0)
    if t >= at("stop", "halten"):
        paste_c(f, car(), xc, 1215)
    pop(f, bubble(""), W / 2 + 40, 790, t, at("stop", "Führerschein"), out=at("stop", "Polizei") + 0.6)
    if t >= at("stop", "Polizei"):
        pop(f, stamp("LAUT POLIZEI", BLUE, 64), W / 2, 990, t, at("stop", "Polizei"), rot=4)


def scene_content(f, t):
    s = s0("content")
    police_light(f, t, 0.5)
    lb = live_badge()
    bg = Image.new("RGBA", (lb.width + 20, lb.height + 10), RED + (255,))
    bg.alpha_composite(lb, (10, 5))
    pop(f, bg, W / 2, 520, t, s)
    pop(f, text_img("PERFEKTER", F_HEAD, 120, WHITE, 6, INK, RED), W / 2, 760, t, at("content", "perfekter"))
    pop(f, text_img("CONTENT?", F_HEAD, 140, YEL, 6, INK, RED), W / 2, 920, t, at("content", "Content"))
    for k in range(14):  # rising hearts
        t0 = s + k * 0.17
        if t > t0:
            u = (t - t0) / 1.6
            if u < 1:
                x = 760 + 120 * math.sin(k * 1.7 + u * 4)
                paste_c(f, heart([RED, (255, 90, 180), YEL][k % 3]), x, 1400 - 700 * u, 0.7 + 0.3 * (k % 2), 1 - u)


def scene_twist(f, t):
    s = s0("twist")
    police_light(f, t, 1.0)
    glitch = t < s + 0.35
    pop(f, text_img("DER LIVESTREAM", F_HEAD, 84, WHITE, 6, INK, BLUE), W / 2, 420, t, s)
    pop(f, text_img("WIRD ZUR FALLE", F_HEAD, 84, WHITE, 6, INK, BLUE), W / 2, 530, t, at("twist", "Livestream"))
    pop(f, handcuffs(), W / 2, 920, t, at("twist", "auffliegen"))
    pop(f, stamp("FESTNAHME", RED, 120), W / 2, 1250, t, at("twist", "Festnahme"), rot=-5)
    if glitch:
        d = ImageDraw.Draw(f)
        for i in range(10):
            y = int((i * 197 + t * 3000) % H)
            d.rectangle((0, y, W, y + 18), fill=(255, 255, 255, 90))


def scene_law(f, t):
    s = s0("law")
    police_light(f, t, 0.3)
    pop(f, text_img("§ 132 StGB", F_HEAD, 90, (180, 200, 255)), W / 2, 380, t, s)
    pop(f, text_img("AMTSANMASSUNG", F_HEAD, 80, WHITE, 6, INK, RED), W / 2, 540, t, at("law", "Amtsanma"))
    pop(f, text_img("BIS ZU", F_BOLD, 70, WHITE), W / 2, 820, t, at("law", "bis"))
    pop(f, text_img("2 JAHRE", F_HEAD, 210, YEL, 10, INK, RED), W / 2, 1010, t, at("law", "zwei"))
    pop(f, text_img("GEFÄNGNIS", F_HEAD, 100, WHITE, 6, INK, RED), W / 2, 1200, t, at("law", "Gef"))


def scene_end(f, t):
    s = s0("end")
    police_light(f, t, 0.6 + 0.4 * cl((t - at("end", "Hättest")) / 0.5))
    pop(f, text_img("LIVE GESTREAMT.", F_HEAD, 78, WHITE, 6, INK, BLUE), W / 2, 380, t, s)
    pop(f, text_img("LIVE AUFGEFLOGEN.", F_HEAD, 78, RED, 6, INK, RED), W / 2, 500, t, at("end", "aufgeflogen"))
    if t >= at("end", "Hättest"):
        pulse = 1 + 0.05 * math.sin((t - s) * 9)
        pop(f, text_img("HÄTTEST DU", F_HEAD, 112, WHITE, 8, INK, BLUE), W / 2, 870, t, at("end", "Hättest"))
        im = text_img("ANGEHALTEN?", F_HEAD, 104, YEL, 8, INK, RED)
        if t >= at("end", "angehalten"):
            paste_c(f, im, W / 2, 1020, pulse * eback((t - at("end", "angehalten")) / 0.3))
        pop(f, text_img("JA / NEIN  →  KOMMENTARE", F_BOLD, 50, WHITE), W / 2, 1220, t, at("end", "angehalten") + 0.3)


SCENE_FN = {"hook": scene_hook, "real": scene_real, "stop": scene_stop, "content": scene_content,
            "twist": scene_twist, "law": scene_law, "end": scene_end}


def render_frame(fi):
    t = fi / FPS
    f = background().copy()
    k = next(k for k in reversed(KEYS) if t >= s0(k))
    SCENE_FN[k](f, t)
    # quick flash + shake at each scene cut
    dt = t - s0(k)
    top_banner(f, t)
    captions(f, t)
    progress(f, t)
    if dt < 0.12 or (k == "end" and t > TOTAL - 0.15):
        v = 1 - dt / 0.12 if dt < 0.12 else (t - (TOTAL - 0.15)) / 0.15
        fl = Image.new("RGBA", (W, H), (255, 255, 255, int(200 * cl(v))))
        f.alpha_composite(fl)
    if dt < 0.25 and k in ("hook", "twist", "law"):
        a = int(18 * (1 - dt / 0.25))
        f = f.transform(f.size, Image.AFFINE, (1, 0, a * math.sin(fi * 2.3), 0, 1, a * math.cos(fi * 1.9)))
    return f.convert("RGB").tobytes()


# ------------------------------------------------------------------ audio
def env(n, a, d):
    tt = np.arange(n) / SR
    return np.minimum(1, tt / a) * np.exp(-tt / d)


def make_audio(path):
    n = int(TOTAL * SR) + SR
    out = np.zeros(n)
    rng = np.random.default_rng(7)

    def put(sig, t, g=1.0):
        i = int(max(0, t) * SR)
        sig = sig[: max(0, n - i)]
        out[i:i + len(sig)] += sig * g

    m = int(0.5 * SR)
    tt = np.arange(m) / SR
    boom = np.sin(2 * np.pi * (45 + 120 * np.exp(-tt * 20)) * tt) * env(m, 0.002, 0.18)
    hit = boom + rng.standard_normal(m) * env(m, 0.001, 0.03) * 0.4
    sw_n = int(0.35 * SR)
    whoosh = np.convolve(rng.standard_normal(sw_n), np.ones(40) / 40, "same") * np.sin(np.pi * np.arange(sw_n) / sw_n) ** 2 * 3
    for k in KEYS:
        put(hit, s0(k), 0.9)
        put(whoosh, s0(k) - 0.2, 0.5)
    for k, w in (("real", "Film"), ("twist", "Festnahme"), ("law", "zwei"), ("end", "angehalten")):
        put(hit, at(k, w) + 0.05, 1.0)
    # siren "wee-woo" bed under hook and twist (quiet)
    for a, b, g in ((0, s1("hook"), 0.10), (s0("twist"), s1("twist"), 0.12), (s0("end"), TOTAL, 0.06)):
        m = int((b - a) * SR)
        tt = np.arange(m) / SR
        fr = np.where((tt * 1.6) % 1 < 0.5, 760, 980)
        put(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.minimum(1, np.minimum(tt, (b - a) - tt) / 0.2), a, g)
    # dark trap beat
    beat = 60 / 140
    km = int(0.35 * SR)
    kt = np.arange(km) / SR
    kick = np.sin(2 * np.pi * (40 + 110 * np.exp(-kt * 30)) * kt) * env(km, 0.001, 0.15)
    hm = int(0.03 * SR)
    hat = np.diff(rng.standard_normal(hm + 1)) * env(hm, 0.0005, 0.008)
    i, tb = 0, 0.0
    while tb < TOTAL - 0.5:
        if i % 8 in (0, 3, 6):
            put(kick, tb, 0.55)
        put(hat, tb + beat / 2, 0.18)
        put(hat, tb, 0.12)
        tb += beat / 2 * 2 / 2
        i += 1
    mix = np.clip(out, -1, 1)
    with wave.open(str(path), "wb") as wv:
        wv.setnchannels(1)
        wv.setsampwidth(2)
        wv.setframerate(SR)
        wv.writeframes((mix * 30000).astype(np.int16).tobytes())


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        (BUILD / "stills").mkdir(exist_ok=True)
        for x in sys.argv[2:]:
            Image.frombytes("RGB", (W, H), render_frame(int(float(x) * FPS))).save(BUILD / "stills" / f"t{float(x):05.1f}.png")
        return
    parts = []
    for i, s in enumerate(TIM):
        p = BUILD / f"cut{i}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", s["audio"], "-t", f"{DUR[i]:.3f}",
                        "-ar", str(SR), "-ac", "1", str(p)], check=True)
        parts.append(p)
    (BUILD / "concat.txt").write_text("".join(f"file '{p}'\n" for p in parts))
    voice, sfx, audio = BUILD / "voice.wav", BUILD / "sfx.wav", BUILD / "mix.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(BUILD / "concat.txt"),
                    "-af", f"apad=pad_dur={TAIL}", str(voice)], check=True)
    make_audio(sfx)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(voice), "-i", str(sfx), "-filter_complex",
                    "[1:a]volume=0.5[s];[0:a][s]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5",
                    "-ar", str(SR), str(audio)], check=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(audio), "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                           "-shortest", str(OUT)], stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for i, buf in enumerate(pool.imap(render_frame, range(NF), chunksize=8)):
            ff.stdin.write(buf)
    ff.stdin.close()
    ff.wait()
    print("done", OUT, f"{TOTAL:.2f}s")


if __name__ == "__main__":
    main()
