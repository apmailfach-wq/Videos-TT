"""Shared helpers for 'Anruf aus 2050': palette, fonts, text, camera, dissolve, glow."""
import math
import random
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
W, H, FPS = 1080, 1920, 30
DUR = 34.9  # 29 s + 5.9 s dream insert

# TikTok safe zone
SAFE_X0, SAFE_X1, SAFE_Y0, SAFE_Y1 = 60, 920, 200, 1440
CX = (SAFE_X0 + SAFE_X1) // 2  # visual centre of the safe zone (490)

F_UNB = str(ROOT / "fonts" / "Unbounded_900Black.ttf")
F_UNB_B = str(ROOT / "fonts" / "Unbounded_700Bold.ttf")
F_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_XBOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
F_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F_EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

BLACK = (4, 4, 8)
GOLD = (245, 190, 80)
GOLD_HI = (255, 228, 150)
GOLD_LO = (150, 98, 28)
TEAL = (0, 235, 220)
TEAL_D = (0, 120, 130)
RED = (255, 45, 60)
WHITE = (255, 255, 255)


@lru_cache(maxsize=None)
def font(path, size):
    return ImageFont.truetype(path, size)


def clamp01(x):
    return min(max(x, 0.0), 1.0)


def lerp(a, b, t):
    return a + (b - a) * t


def ease_io(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def ease_in(x):
    x = clamp01(x)
    return x ** 3


def ease_back(x, s=1.6):
    x = clamp01(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def seg(t, a, b):
    """0..1 progress of t inside [a, b]."""
    return clamp01((t - a) / (b - a)) if b > a else float(t >= a)


def fade(t, a, b, fi=0.25, fo=0.25):
    if t < a or t > b:
        return 0.0
    return min(clamp01((t - a) / fi) if fi else 1, clamp01((b - t) / fo) if fo else 1)


def mixc(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


# ------------------------------------------------------------------ canvas
def new(color=(0, 0, 0, 0), size=(W, H)):
    return Image.new("RGBA", size, color)


def vgradient(w, h, stops):
    """stops: list of (pos, rgb)."""
    y = np.linspace(0, 1, h)
    cols = np.zeros((h, 3), np.float32)
    for c in range(3):
        cols[:, c] = np.interp(y, [s[0] for s in stops], [s[1][c] for s in stops])
    arr = np.repeat(cols[:, None, :], w, axis=1)
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


def radial_arr(w, h, cx, cy, r, power=2.0):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    return np.clip(1 - d, 0, 1) ** power


@lru_cache(maxsize=256)
def glow_sprite(size, color, power=2.2, core=0.0):
    s = max(2, int(size))
    a = radial_arr(s, s, s / 2, s / 2, s / 2, power)
    if core:
        a = np.clip(a + core * radial_arr(s, s, s / 2, s / 2, s / 7, 1.0), 0, 1)
    arr = np.zeros((s, s, 4), np.uint8)
    arr[..., :3] = color
    arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def with_alpha(img, alpha):
    if alpha >= 0.999:
        return img
    img = img.copy()
    a = np.asarray(img.getchannel("A")).astype(np.float32) * max(alpha, 0)
    img.putalpha(Image.fromarray(a.astype(np.uint8)))
    return img


def paste_c(dst, img, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    if img is None or alpha <= 0.01 or scale <= 0.01:
        return
    if abs(scale - 1) > 0.003:
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.BICUBIC)
    if rot:
        img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        img = with_alpha(img, alpha)
    x0, y0 = int(round(cx - img.width / 2)), int(round(cy - img.height / 2))
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    w = min(img.width - sx0, dst.width - dx0)
    h = min(img.height - sy0, dst.height - dy0)
    if w <= 0 or h <= 0:
        return
    dst.alpha_composite(img.crop((sx0, sy0, sx0 + w, sy0 + h)), (dx0, dy0))


def cam(img, z=1.0, rot=0.0, dx=0.0, dy=0.0, cx=W / 2, cy=H / 2):
    """Camera: zoom z around (cx, cy), rotate rot degrees, then shift (dx, dy)."""
    if abs(z - 1) < 1e-3 and abs(rot) < 1e-3 and abs(dx) < 0.05 and abs(dy) < 0.05:
        return img
    a = math.radians(rot)
    c, s = math.cos(a) / z, math.sin(a) / z
    ox, oy = cx + dx, cy + dy
    coeffs = (c, s, cx - c * ox - s * oy, -s, c, cy + s * ox - c * oy)
    return img.transform((W, H), Image.AFFINE, coeffs, resample=Image.BILINEAR)


def rounded_mask(w, h, r, ss=2):
    m = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), r * ss, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def fill_mask(mask, color):
    img = Image.new("RGBA", mask.size, tuple(color) + (255,))
    img.putalpha(mask)
    return img


def gradient_fill(mask, stops, horizontal=False):
    w, h = mask.size
    g = vgradient(h, w, stops).rotate(90, expand=True) if horizontal else vgradient(w, h, stops)
    g = g.resize((w, h))
    g.putalpha(mask)
    return g


def blur(img, r):
    return img.filter(ImageFilter.GaussianBlur(r))


def glowed(img, radius=18, strength=1.0, color=None):
    """Return img with a soft glow underneath (img must be RGBA with margin)."""
    g = img.copy()
    if color is not None:
        g = fill_mask(img.getchannel("A"), color)
    g = blur(g, radius)
    if strength != 1:
        g = with_alpha(g, strength)
    out = new(size=img.size)
    out.alpha_composite(g)
    out.alpha_composite(g if strength > 1.2 else new(size=img.size))
    out.alpha_composite(img)
    return out


# ------------------------------------------------------------------ text
def text_mask(text, fnt, pad=0, stroke=0):
    bb = fnt.getbbox(text, stroke_width=stroke)
    w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    m = Image.new("L", (max(1, w), max(1, h)), 0)
    ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), text, font=fnt, fill=255, stroke_width=stroke, stroke_fill=255)
    return m


def text_width(text, fnt):
    return fnt.getlength(text)


def gold_text(text, size, path=F_UNB, pad=40, glow=22):
    fnt = font(path, size)
    m = text_mask(text, fnt, pad)
    body = gradient_fill(m, [(0, GOLD_HI), (0.45, GOLD), (0.55, (225, 160, 55)), (1, GOLD_LO)])
    return glowed(body, glow, 0.9, (255, 170, 60))


@lru_cache(maxsize=8)
def noise_field(w, h, seed, scale=24, octaves=3):
    """Smooth value noise 0..1 (used for dissolves)."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        sw, sh = max(2, w // (scale >> o or 1)), max(2, h // (scale >> o or 1))
        small = Image.fromarray((rng.random((sh, sw)) * 255).astype(np.uint8))
        acc += np.asarray(small.resize((w, h), Image.BICUBIC)).astype(np.float32) / 255 * amp
        tot += amp
        amp *= 0.5
    acc /= tot
    acc = (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)
    return acc


def dissolve(img, p, seed=1, edge_col=(255, 200, 90), edge_w=0.06, from_point=None):
    """Burn away an RGBA image as p goes 0..1, with a glowing gold edge."""
    w, h = img.size
    n = noise_field(w, h, seed, 20)
    if from_point is not None:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.sqrt((xx - from_point[0]) ** 2 + (yy - from_point[1]) ** 2)
        d /= d.max()
        n = n * 0.45 + d * 0.55
    thr = p * (1 + edge_w * 2) - edge_w
    arr = np.asarray(img).astype(np.float32)
    a = arr[..., 3] / 255
    keep = np.clip((n - thr) / 0.015, 0, 1)
    edge = np.clip(1 - np.abs(n - thr) / edge_w, 0, 1) * (n > thr - 0.01)
    rgb = arr[..., :3] * (1 - edge[..., None]) + np.array(edge_col, np.float32) * edge[..., None]
    out = np.dstack([np.clip(rgb + edge[..., None] * 60, 0, 255), a * keep * 255])
    return Image.fromarray(out.astype(np.uint8), "RGBA"), n


def rng_for(seed):
    return random.Random(seed)
