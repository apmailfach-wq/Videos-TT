"""Detailed perspective backgrounds for EIN ZWEITES MAL.

A tiny one-point-perspective "3D" painter: world metres (X right, Y up, Z into the screen),
supersampled polygons, perspective-warped textures, wet/glossy floor reflections (the scene is
drawn a second time mirrored at Y=0), ambient-occlusion seams, light glows and bloom.
"""
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
SS = 2
F_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"


@lru_cache(64)
def font(p, s):
    try:
        return ImageFont.truetype(p, max(6, int(s)))
    except OSError:
        return ImageFont.truetype(F_BOLD, max(6, int(s)))


def sh(c, f):
    return tuple(int(max(0, min(255, v * f))) for v in c[:3])


def mx(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def noise(w, h, cell, seed):
    rng = np.random.default_rng(seed)
    g = rng.random((h // cell + 3, w // cell + 3)).astype(np.float32)
    im = Image.fromarray((g * 255).astype(np.uint8)).resize(((w // cell + 3) * cell, (h // cell + 3) * cell),
                                                             Image.BICUBIC)
    return np.asarray(im, np.float32)[:h, :w] / 255


def persp_coeffs(dst, src):
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float))


class Scene:
    def __init__(s, f=900, cx=540, cy=880, eye=1.6, camx=0.0, ss=SS, clear=(0, 0, 0, 255)):
        s.ss = ss
        s.f, s.cx, s.cy, s.eye, s.camx = f * ss, cx * ss, cy * ss, eye, camx
        s.w, s.h = W * ss, H * ss
        s.im = Image.new("RGBA", (s.w, s.h), clear)
        s.d = ImageDraw.Draw(s.im)
        s.mirror = False

    def twin(s):
        m = Scene.__new__(Scene)
        m.__dict__.update(s.__dict__)
        m.im = Image.new("RGBA", (s.w, s.h), (0, 0, 0, 0))
        m.d = ImageDraw.Draw(m.im)
        m.mirror = True
        return m

    # ---- projection
    def p(s, X, Y, Z):
        if s.mirror:
            Y = -Y
        Z = max(Z, 0.03)
        return (s.cx + s.f * (X - s.camx) / Z, s.cy - s.f * (Y - s.eye) / Z)

    def k(s, Z):
        return s.f / max(Z, 0.03)

    # ---- primitives
    def poly(s, pts, fill, outline=None, width=1):
        s.d.polygon([s.p(*q) for q in pts], fill=fill, outline=outline, width=width)

    def rect(s, x0, y0, x1, y1, z, fill, outline=None, ow=0.0):
        p0, p1 = s.p(x0, y1, z), s.p(x1, y0, z)
        a = (min(p0[0], p1[0]), min(p0[1], p1[1]))
        b = (max(p0[0], p1[0]), max(p0[1], p1[1]))
        s.d.rectangle([a, b], fill=fill, outline=outline, width=max(1, int(ow * s.k(z))) if outline else 0)

    def line(s, a, b, col, w):
        za = (a[2] + b[2]) / 2
        s.d.line([s.p(*a), s.p(*b)], fill=col, width=max(1, int(w * s.k(za))))

    def ell(s, x, y, z, rx, ry, fill, outline=None, ow=0.0):
        cx, cy = s.p(x, y, z)
        kk = s.k(z)
        s.d.ellipse([cx - rx * kk, cy - ry * kk, cx + rx * kk, cy + ry * kk], fill=fill, outline=outline,
                    width=max(1, int(ow * kk)) if outline else 0)

    def gpoly(s, pts, c0, c1, power=1.0, horiz=False):
        q = [s.p(*a) for a in pts]
        xs, ys = [a[0] for a in q], [a[1] for a in q]
        x0, y0 = int(max(0, min(xs))), int(max(0, min(ys)))
        x1, y1 = int(min(s.w, max(xs) + 1)), int(min(s.h, max(ys) + 1))
        if x1 <= x0 or y1 <= y0:
            return
        bw, bh = x1 - x0, y1 - y0
        if horiz:
            gx0, gx1 = min(xs), max(xs)
            t = np.clip((np.arange(x0, x1) - gx0) / max(1, gx1 - gx0), 0, 1) ** power
            arr = np.array(c0, np.float32)[None, None] * (1 - t)[None, :, None] + \
                np.array(c1, np.float32)[None, None] * t[None, :, None]
            arr = np.repeat(arr, bh, axis=0)
        else:
            gy0, gy1 = min(ys), max(ys)
            t = np.clip((np.arange(y0, y1) - gy0) / max(1, gy1 - gy0), 0, 1) ** power
            arr = np.array(c0, np.float32)[None, None] * (1 - t)[:, None, None] + \
                np.array(c1, np.float32)[None, None] * t[:, None, None]
            arr = np.repeat(arr, bw, axis=1)
        src = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
        m = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in q], fill=255)
        s.im.paste(src, (x0, y0), m)

    def box(s, x0, x1, y0, y1, z0, z1, col, top=None, side=None, bottom=None, front=True):
        top = top or sh(col, 1.14)
        side = side or sh(col, 0.76)
        bottom = bottom or sh(col, 0.72)
        e = s.eye
        if y1 < e:
            s.poly([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], top)
        if y0 > e:
            s.poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], bottom)
        if x1 < s.camx:
            s.poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], side)
        if x0 > s.camx:
            s.poly([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], side)
        if front:
            s.poly([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], col)

    def tex(s, img, pts):
        """Warp img onto the 3D quad pts = TL, TR, BR, BL."""
        q = [s.p(*a) for a in pts]
        xs, ys = [a[0] for a in q], [a[1] for a in q]
        x0, y0 = int(max(0, min(xs))), int(max(0, min(ys)))
        x1, y1 = int(min(s.w, max(xs) + 1)), int(min(s.h, max(ys) + 1))
        if x1 <= x0 or y1 <= y0:
            return
        iw, ih = img.size
        c = persp_coeffs([(a - x0, b - y0) for a, b in q], [(0, 0), (iw, 0), (iw, ih), (0, ih)])
        warped = img.convert("RGBA").transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, tuple(c), Image.BICUBIC)
        s.im.alpha_composite(warped, (x0, y0))

    def text(s, x, y, z, txt, size, col, fnt=F_BLACK, anchor="mm", spacing=0):
        px = s.p(x, y, z)
        f = font(fnt, size * s.k(z))
        if spacing:
            txt = (" " * spacing).join(txt)
        s.d.text(px, txt, font=f, fill=col, anchor=anchor)

    # ---- lighting layers
    def glow(s, x, y, z, r, col, a=1.0, power=2.0):
        cx, cy = s.p(x, y, z)
        glow2d(s.im, cx, cy, r * s.k(z), col, a, power)

    def glow2(s, cx, cy, r, col, a=1.0, power=2.0):
        glow2d(s.im, cx * s.ss, cy * s.ss, r * s.ss, col, a, power)

    def soft(s, draw_fn, blur, alpha=1.0):
        lay = Image.new("RGBA", (s.w, s.h), (0, 0, 0, 0))
        draw_fn(ImageDraw.Draw(lay))
        lay = lay.filter(ImageFilter.GaussianBlur(blur * s.ss))
        if alpha < 1:
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
        s.im.alpha_composite(lay)

    def seam(s, a, b, w=0.25, alpha=120, col=(0, 0, 0)):
        """Ambient-occlusion shadow along an edge (corner / floor junction)."""
        pa, pb = s.p(*a), s.p(*b)
        za = (a[2] + b[2]) / 2
        ww = max(2, w * s.k(za))
        s.soft(lambda d: d.line([pa, pb], fill=col + (alpha,), width=int(ww)), ww * 0.35 / s.ss)

    def lightpoly(s, pts, col, alpha, blur):
        q = [s.p(*a) for a in pts]
        s.soft(lambda d: d.polygon(q, fill=col + (alpha,)), blur)

    def reflect(s, build, alpha=0.3, blur=5, mask_fn=None):
        m = s.twin()
        build(m)
        lay = m.im.filter(ImageFilter.GaussianBlur(blur * s.ss))
        a = np.asarray(lay.getchannel("A"), np.float32) * alpha
        if mask_fn is not None:
            a = a * mask_fn(s)
        lay.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
        s.im.alpha_composite(lay)

    def finish(s, bloom=0.35, grime=0.06, seed=0, blur=0):
        im = s.im.resize((W, H), Image.LANCZOS)
        a = np.asarray(im.convert("RGB"), np.float32)
        if grime:
            n = noise(W, H, 60, seed) * 0.25 + noise(W, H, 6, seed + 1) * 0.45 + noise(W, H, 2, seed + 2) * 0.3
            a = a * (1 + grime * (n[..., None] - 0.5) * 2)
        if bloom:
            lum = a.mean(axis=2)
            hi = np.clip((lum - 205) / 50, 0, 1)[..., None] * a
            hi = np.asarray(Image.fromarray(np.clip(hi, 0, 255).astype(np.uint8)).filter(
                ImageFilter.GaussianBlur(26)), np.float32)
            a = a + hi * bloom
        out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
        if blur:
            out = out.filter(ImageFilter.GaussianBlur(blur))
        return out


def glow2d(im, x, y, r, col, a=1.0, power=2.0):
    x0, y0 = int(max(0, x - r)), int(max(0, y - r))
    x1, y1 = int(min(im.width, x + r)), int(min(im.height, y + r))
    if x1 <= x0 or y1 <= y0 or r < 1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    d = np.sqrt((xx - x) ** 2 + (yy - y) ** 2) / r
    al = (np.clip(1 - d, 0, 1) ** power * a * 255).astype(np.uint8)
    lay = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    lay[..., :3] = col
    lay[..., 3] = al
    im.alpha_composite(Image.fromarray(lay, "RGBA"), (x0, y0))


def sky(s, top, bot, y1=None):
    y1 = s.h if y1 is None else y1 * s.ss
    t = np.linspace(0, 1, int(y1))[:, None, None]
    arr = np.array(top, np.float32) * (1 - t) + np.array(bot, np.float32) * t
    s.im.paste(Image.fromarray(np.repeat(arr, s.w, axis=1).astype(np.uint8), "RGB").convert("RGBA"), (0, 0))


# ====================================================================== shared props
def chair(s, x, z, col=(36, 96, 176), w=0.56, facing=1):
    """Plastic waiting-room chair facing the camera (back at z + 0.48)."""
    leg = (60, 64, 72)
    for lx in (x + 0.06, x + w - 0.06):
        s.line((lx, 0, z + 0.05), (lx, 0.44, z + 0.05), leg, 0.03)
        s.line((lx, 0, z + 0.44), (lx, 0.44, z + 0.44), leg, 0.03)
    s.box(x + 0.03, x + w - 0.03, 0.5, 0.96, z + 0.42, z + 0.5, sh(col, 0.92))
    s.box(x, x + w, 0.4, 0.48, z, z + 0.48, col)
    s.line((x + 0.05, 0.47, z + 0.02), (x + w - 0.05, 0.47, z + 0.02), sh(col, 1.35), 0.012)


def plant(s, x, z, h=1.3, pot=(196, 196, 190), seed=0):
    rng = np.random.default_rng(seed)
    s.box(x - 0.22, x + 0.22, 0, 0.46, z - 0.22, z + 0.22, pot)
    s.ell(x, 0.46, z, 0.2, 0.03, sh(pot, 0.5))
    base = s.p(x, 0.46, z)
    kk = s.k(z)
    for i in range(26):
        ang = rng.uniform(-2.6, -0.5)
        ln = rng.uniform(0.45, 1.0) * h * kk * 0.75
        tip = (base[0] + math.cos(ang) * ln * 0.75, base[1] + math.sin(ang) * ln)
        mid = ((base[0] + tip[0]) / 2, (base[1] + tip[1]) / 2)
        nx, ny = -(tip[1] - base[1]), tip[0] - base[0]
        nl = math.hypot(nx, ny) + 1e-6
        wd = rng.uniform(0.05, 0.09) * kk
        a = (mid[0] + nx / nl * wd, mid[1] + ny / nl * wd)
        b = (mid[0] - nx / nl * wd, mid[1] - ny / nl * wd)
        g = rng.uniform(0.75, 1.25)
        s.d.polygon([base, a, tip, b], fill=sh((52, 128, 66), g))
        s.d.line([base, tip], fill=sh((40, 100, 52), g * 0.8), width=max(1, int(kk * 0.008)))


def wall_clock(s, x, y, z, r, hh=11, mm=40):
    cx, cy = s.p(x, y, z)
    R = r * s.k(z)
    if s.mirror:
        s.d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(230, 232, 232))
        return
    s.soft(lambda d: d.ellipse([cx - R + R * 0.08, cy - R + R * 0.12, cx + R + R * 0.08, cy + R + R * 0.12],
                               fill=(0, 0, 0, 90)), R * 0.06 / s.ss)
    s.d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(34, 36, 40))
    s.d.ellipse([cx - R * 0.88, cy - R * 0.88, cx + R * 0.88, cy + R * 0.88], fill=(246, 246, 242))
    for i in range(60):
        a = i / 60 * 2 * math.pi
        l0 = 0.72 if i % 5 == 0 else 0.79
        s.d.line([(cx + math.sin(a) * R * l0, cy - math.cos(a) * R * l0),
                  (cx + math.sin(a) * R * 0.84, cy - math.cos(a) * R * 0.84)], fill=(30, 30, 34),
                 width=max(1, int(R * (0.05 if i % 5 == 0 else 0.015))))
    for ang, ln, wd in (((hh % 12 + mm / 60) / 12, 0.45, 0.07), (mm / 60, 0.68, 0.045)):
        a = ang * 2 * math.pi
        s.d.line([(cx, cy), (cx + math.sin(a) * R * ln, cy - math.cos(a) * R * ln)], fill=(24, 24, 28),
                 width=max(1, int(R * wd)))
    a = 0.3 * 2 * math.pi
    s.d.line([(cx - math.sin(a) * R * 0.15, cy + math.cos(a) * R * 0.15),
              (cx + math.sin(a) * R * 0.74, cy - math.cos(a) * R * 0.74)], fill=(210, 40, 40),
             width=max(1, int(R * 0.02)))
    s.d.ellipse([cx - R * 0.05, cy - R * 0.05, cx + R * 0.05, cy + R * 0.05], fill=(210, 40, 40))
    s.d.arc([cx - R * 0.8, cy - R * 0.8, cx + R * 0.8, cy + R * 0.8], 200, 260, fill=(255, 255, 255),
            width=max(1, int(R * 0.05)))


def ceiling_panel(s, x0, x1, z0, z1, y, col=(250, 252, 255), glow_a=0.35):
    s.poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], sh(col, 0.75))
    m = 0.06
    s.poly([(x0 + m, y, z0 + m), (x1 - m, y, z0 + m), (x1 - m, y, z1 - m), (x0 + m, y, z1 - m)], col)
    if glow_a and not s.mirror:
        s.glow((x0 + x1) / 2, y - 0.05, (z0 + z1) / 2, (x1 - x0) * 1.3, col, glow_a, 1.8)


def night_city(w, h, seed=3, warm=True):
    """Image of a night skyline seen through a window."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    t = np.linspace(0, 1, h)[:, None, None]
    arr = np.array((8, 14, 34), np.float32) * (1 - t) + np.array((40, 52, 86), np.float32) * t
    im.paste(Image.fromarray(np.repeat(arr, w, axis=1).astype(np.uint8), "RGB"), (0, 0))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    for _ in range(40):
        d.point((rng.uniform(0, w), rng.uniform(0, h * 0.4)), fill=(200, 210, 240))
    x = -10
    while x < w:
        bw = rng.uniform(w * 0.08, w * 0.2)
        top = rng.uniform(h * 0.35, h * 0.75)
        c = int(rng.uniform(14, 26))
        d.rectangle([x, top, x + bw, h], fill=(c, c + 2, c + 10))
        for wy in np.arange(top + 8, h - 6, h * 0.045):
            for wx in np.arange(x + 5, x + bw - 6, w * 0.035):
                if rng.random() < 0.33:
                    col = (255, 214, 140) if (warm and rng.random() < 0.8) else (190, 220, 255)
                    d.rectangle([wx, wy, wx + w * 0.018, wy + h * 0.022], fill=col)
        x += bw + rng.uniform(0, w * 0.03)
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    for _ in range(6):
        glow2d(im, rng.uniform(0, w), rng.uniform(h * 0.7, h), rng.uniform(w * 0.05, w * 0.1), (255, 190, 110), 0.5)
    return im



VIEWS = {
    "cell": {"wide": dict(f=780, cx=540, cy=840, eye=1.45), "wide_l": dict(f=780, cx=540, cy=840, eye=1.45, camx=-0.75), "tele": dict(f=1500, cx=540, cy=820, eye=1.45, camx=-0.5)},
    "street": {"wide": dict(f=900, cx=540, cy=860, eye=1.4), "tele": dict(f=1600, cx=540, cy=820, eye=1.4, camx=0.6)},
    "lobby": {"wide": dict(f=860, cx=540, cy=820, eye=1.65), "tele": dict(f=1500, cx=540, cy=900, eye=1.65, camx=-1.0)},
    "stair": {"wide": dict(f=760, cx=540, cy=820, eye=1.6), "tele": dict(f=1450, cx=540, cy=880, eye=1.6, camx=-0.35)},
    "apt": {"wide": dict(f=760, cx=540, cy=820, eye=1.6), "tele": dict(f=1400, cx=540, cy=900, eye=1.6, camx=0.45)},
    "icu": {"wide": dict(f=820, cx=540, cy=830, eye=1.5), "tele": dict(f=1450, cx=540, cy=900, eye=1.5, camx=-0.2),
            "tele_l": dict(f=1450, cx=540, cy=900, eye=1.5, camx=-2.4),
            "tele_r": dict(f=1300, cx=540, cy=880, eye=1.5, camx=1.6)},
}

# ====================================================================== 1  PRISON GATE (night, rain)
PRISON_CAMS = {"wide": dict(f=620, cx=540, cy=1000, eye=1.5), "tele": dict(f=1250, cx=540, cy=980, eye=1.5)}
WALL_Z, WALL_H, GATE_W, GATE_H = 9.0, 6.2, 3.6, 4.8


def _tower(s, x, z, h=14.0):
    leg = (40, 42, 48)
    for dx in (-1.1, 1.1):
        s.line((x + dx, 0, z), (x + dx * 0.8, h - 3, z), leg, 0.22)
    for yy in np.arange(2, h - 3, 2.2):
        s.line((x - 1.1, yy, z), (x + 1.1, yy + 2.0, z), leg, 0.08)
        s.line((x + 1.1, yy, z), (x - 1.1, yy + 2.0, z), leg, 0.08)
    s.box(x - 1.7, x + 1.7, h - 3.2, h - 0.9, z - 1.7, z + 1.7, (58, 60, 66))
    s.rect(x - 1.55, h - 2.5, x + 1.55, h - 1.25, z - 1.72, (150, 168, 150))
    for wx in np.arange(x - 1.55, x + 1.6, 0.78):
        s.line((wx, h - 2.5, z - 1.73), (wx, h - 1.25, z - 1.73), (40, 42, 46), 0.1)
    s.box(x - 2.0, x + 2.0, h - 3.4, h - 3.2, z - 2.0, z + 2.0, (70, 72, 78))
    s.poly([(x - 2.1, h - 0.9, z - 2.1), (x + 2.1, h - 0.9, z - 2.1), (x, h + 0.4, z)], (44, 46, 52))
    s.box(x - 2.0, x + 2.0, h - 1.0, h - 0.85, z - 2.0, z + 2.0, (70, 72, 80))
    s.line((x, h + 0.4, z), (x, h + 1.8, z), (60, 60, 66), 0.06)
    if not s.mirror:
        s.glow(x + 1.6, h - 1.0, z - 1.8, 0.9, (240, 248, 255), 0.95, 2.4)
        s.glow(x, h + 1.8, z, 0.5, (255, 40, 40), 0.9, 2.0)


def _razor(s, x0, x1, y, z, r=0.32):
    col = (120, 126, 134)
    for x in np.arange(x0, x1, r * 1.55):
        s.ell(x, y + r, z, r, r * 0.95, None, col, 0.025)
    s.line((x0, y + 0.02, z), (x1, y + 0.02, z), (90, 94, 100), 0.04)


def _fence(s, x, z0, z1, h=3.6):
    """Chain-link fence along a side line X = x from z0 to z1, posts + mesh + razor wire."""
    mesh = Image.new("RGBA", (600, 260), (0, 0, 0, 0))
    md = ImageDraw.Draw(mesh)
    for i in range(-60, 120):
        md.line([(i * 10, 0), (i * 10 + 260, 260)], fill=(150, 160, 170, 120), width=2)
        md.line([(i * 10, 260), (i * 10 + 260, 0)], fill=(150, 160, 170, 120), width=2)
    md.line([(0, 2), (600, 2)], fill=(120, 126, 134, 255), width=4)
    s.tex(mesh, [(x, h, z1), (x, h, z0), (x, 0, z0), (x, 0, z1)])
    for zz in np.arange(z0, z1 + 0.01, (z1 - z0) / 5):
        s.line((x, 0, zz), (x, h + 0.5, zz), (70, 74, 82), 0.1)
        s.line((x, h + 0.5, zz), (x + (0.5 if x < 0 else -0.5), h + 0.9, zz), (70, 74, 82), 0.06)
    for zz in np.arange(z0, z1, 0.5):
        s.ell(x, h + 0.65, zz, 0.28, 0.3, None, (130, 136, 146), 0.022)


def _prison_build(s):
    # towers behind the wall
    _tower(s, -7.5, 18.0, 15.0)
    _tower(s, 14.0, 26.0, 16.0)
    z = WALL_Z
    # wall with precast panels
    s.gpoly([(-30, WALL_H, z), (30, WALL_H, z), (30, 0, z), (-30, 0, z)], (92, 94, 98), (62, 64, 68))
    if not s.mirror:
        rng = np.random.default_rng(11)
        for xx in np.arange(-30, 30, 0.9):   # rain streaks / stains
            if rng.random() < 0.6:
                y1 = WALL_H - rng.uniform(0, 0.4)
                y0 = y1 - rng.uniform(0.8, 3.5)
                s.lightpoly([(xx, y1, z - 0.01), (xx + rng.uniform(0.1, 0.35), y1, z - 0.01),
                             (xx + 0.08, y0, z - 0.01)], (30, 32, 36), int(rng.uniform(40, 90)), 3)
    for xx in np.arange(-30, 30.1, 2.4):
        s.line((xx, 0, z - 0.01), (xx, WALL_H, z - 0.01), (52, 54, 58), 0.05)
        s.line((xx + 0.05, 0, z - 0.01), (xx + 0.05, WALL_H, z - 0.01), (112, 114, 118), 0.02)
    s.line((-30, 2.4, z - 0.01), (30, 2.4, z - 0.01), (70, 72, 76), 0.03)
    s.box(-30, 30, WALL_H, WALL_H + 0.3, z - 0.25, z, (104, 106, 112))
    _razor(s, -30, 30, WALL_H + 0.3, z - 0.1, 0.34)
    if s.mirror:
        _leaves(s, 0.0)
    # gate opening (lit interior yard behind)
    gw = GATE_W
    s.gpoly([(-gw, GATE_H, z + 0.3), (gw, GATE_H, z + 0.3), (gw, 0, z + 0.3), (-gw, 0, z + 0.3)],
            (90, 104, 120), (150, 164, 178))
    # frame + lintel
    s.box(-gw - 0.55, -gw, 0, GATE_H + 0.5, z - 0.35, z, (74, 76, 82))
    s.box(gw, gw + 0.55, 0, GATE_H + 0.5, z - 0.35, z, (74, 76, 82))
    s.box(-gw - 0.55, gw + 0.55, GATE_H, GATE_H + 0.5, z - 0.35, z, (80, 82, 88))
    for xx in np.arange(-gw - 0.55, gw + 0.6, 0.55):   # yellow-black hazard stripes on lintel
        s.poly([(xx, GATE_H, z - 0.36), (xx + 0.27, GATE_H, z - 0.36), (xx + 0.47, GATE_H + 0.18, z - 0.36),
                (xx + 0.2, GATE_H + 0.18, z - 0.36)], (220, 180, 40))
    # sign above gate
    s.box(-3.3, 3.3, GATE_H + 0.65, GATE_H + 1.35, z - 0.45, z - 0.35, (26, 52, 92))
    if not s.mirror:
        s.text(0, GATE_H + 1.0, z - 0.46, "JUSTIZVOLLZUGSANSTALT", 0.36, (236, 242, 250), F_BLACK)
    # lamps on the wall
    for lx in (-gw - 1.4, gw + 1.4):
        s.box(lx - 0.35, lx + 0.35, GATE_H + 0.9, GATE_H + 1.1, z - 0.7, z, (50, 52, 58))
        s.rect(lx - 0.3, GATE_H + 0.86, lx + 0.3, GATE_H + 0.9, z - 0.68, (255, 255, 240))
        if not s.mirror:
            s.glow(lx, GATE_H + 0.85, z - 0.6, 1.9, (230, 240, 255), 0.85, 2.2)
            s.lightpoly([(lx - 0.3, GATE_H + 0.85, z - 0.6), (lx + 0.3, GATE_H + 0.85, z - 0.6),
                         (lx + 2.0, 0, z - 1.6), (lx - 2.0, 0, z - 1.6)], (220, 232, 255), 26, 12)
    # CCTV camera on bracket
    for cx_, dirx in ((-gw - 2.6, 1), (gw + 2.6, -1)):
        s.line((cx_, WALL_H - 0.6, z), (cx_, WALL_H - 0.6, z - 0.6), (60, 62, 68), 0.06)
        s.box(cx_ - 0.3, cx_ + 0.3, WALL_H - 0.8, WALL_H - 0.55, z - 0.9, z - 0.5, (210, 214, 220))
        if not s.mirror:
            s.glow(cx_ + dirx * 0.2, WALL_H - 0.68, z - 0.92, 0.12, (255, 40, 40), 1.0, 1.5)
    # warning plates
    for px_ in (-7.0, 7.0):
        s.rect(px_ - 0.6, 1.6, px_ + 0.6, 2.2, z - 0.02, (236, 236, 230))
        s.rect(px_ - 0.6, 2.05, px_ + 0.6, 2.2, z - 0.03, (200, 30, 30))
        if not s.mirror:
            s.text(px_, 1.8, z - 0.03, "BETRETEN", 0.13, (30, 30, 34), F_BLACK)
            s.text(px_, 1.66, z - 0.03, "VERBOTEN", 0.1, (30, 30, 34), F_BOLD)
    # side fences + guard booth + barrier
    _fence(s, -5.4, 2.5, z - 0.3)
    _fence(s, 5.4, 2.5, z - 0.3)
    s.box(3.0, 4.6, 0, 2.6, 6.2, 7.6, (150, 152, 150))
    s.rect(3.15, 1.1, 4.45, 2.1, 6.19, (220, 200, 140))
    s.line((3.8, 1.1, 6.18), (3.8, 2.1, 6.18), (90, 90, 90), 0.05)
    s.box(2.9, 4.7, 2.6, 2.8, 6.1, 7.7, (80, 82, 88))
    if not s.mirror:
        s.glow(3.8, 1.6, 6.1, 1.6, (255, 210, 140), 0.45, 2.0)
    s.box(2.7, 3.0, 0, 1.1, 6.6, 6.9, (230, 230, 230))
    for i in range(6):
        x0 = 2.7 - i * 0.5
        s.box(x0 - 0.5, x0, 0.95, 1.08, 6.7, 6.78, (230, 40, 40) if i % 2 == 0 else (240, 240, 240))
    # street lamp poles in front of wall (left)
    for lx, lz in ((-4.6, 4.5),):
        s.line((lx, 0, lz), (lx, 5.2, lz), (52, 54, 60), 0.12)
        s.line((lx, 5.2, lz), (lx + 0.9, 5.4, lz), (52, 54, 60), 0.1)
        s.box(lx + 0.7, lx + 1.3, 5.25, 5.45, lz - 0.15, lz + 0.15, (60, 62, 68))
        if not s.mirror:
            s.glow(lx + 1.0, 5.2, lz, 2.4, (255, 196, 120), 0.75, 2.2)


def _prison_floor(s):
    z = WALL_Z
    s.gpoly([(-40, 0, z), (40, 0, z), (40, 0, 0.35), (-40, 0, 0.35)], (44, 48, 56), (18, 20, 24), 0.8)
    for x in (-3.2, 3.2):   # lane lines
        s.poly([(x - 0.07, 0, 0.6), (x + 0.07, 0, 0.6), (x + 0.07, 0, z - 0.4), (x - 0.07, 0, z - 0.4)],
               (150, 150, 140))
    s.poly([(-3.2, 0, 6.9), (0, 0, 6.9), (0, 0, 7.3), (-3.2, 0, 7.3)], (170, 170, 160))   # stop line
    halt = Image.new("RGBA", (500, 160), (0, 0, 0, 0))
    ImageDraw.Draw(halt).text((250, 80), "HALT", font=font(F_BLACK, 150), fill=(180, 180, 170, 230), anchor="mm")
    s.tex(halt, [(-2.9, 0, 6.5), (-0.3, 0, 6.5), (-0.3, 0, 4.6), (-2.9, 0, 4.6)])
    # kerbs
    for x in (-5.4, 5.4):
        s.poly([(x - 0.2, 0.02, 1), (x + 0.2, 0.02, 1), (x + 0.2, 0.02, z), (x - 0.2, 0.02, z)], (70, 72, 76))


def _prison_puddles(s):
    m = Image.new("L", (s.w, s.h), 70)
    d = ImageDraw.Draw(m)
    rng = np.random.default_rng(21)
    for _ in range(16):
        x, zz = rng.uniform(-4, 4), rng.uniform(1.2, 8.5)
        rx, rz = rng.uniform(0.5, 1.6), rng.uniform(0.2, 0.6)
        pts = []
        for k in range(18):
            a = k / 18 * 2 * math.pi
            pts.append(s.p(x + math.cos(a) * rx * rng.uniform(0.8, 1.1), 0, zz + math.sin(a) * rz))
        d.polygon(pts, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(6 * s.ss))
    return np.asarray(m, np.float32) / 255


@lru_cache(2)
def prison(view="wide"):
    s = Scene(**PRISON_CAMS[view])
    sky(s, (4, 8, 18), (34, 44, 62), s.cy / s.ss + 60)
    rng = np.random.default_rng(2)
    for _ in range(90):
        x, y = rng.uniform(0, W), rng.uniform(0, 420)
        s.glow2(x, y, rng.uniform(1.5, 3.5), (220, 230, 255), rng.uniform(0.4, 0.9), 1.2)
    mxx, myy = (830, 260) if view == "wide" else (900, 120)
    s.glow2(mxx, myy, 260, (150, 170, 210), 0.35, 2.0)
    s.d.ellipse([(mxx - 40) * SS, (myy - 40) * SS, (mxx + 40) * SS, (myy + 40) * SS], fill=(232, 234, 226))
    for cx_, cy_, r_ in ((-12, 8, 8), (14, -10, 6), (6, 16, 5)):
        s.d.ellipse([(mxx + cx_ - r_) * SS, (myy + cy_ - r_) * SS, (mxx + cx_ + r_) * SS, (myy + cy_ + r_) * SS],
                    fill=(206, 210, 206))
    s.soft(lambda d: [d.ellipse([x * SS, y * SS, (x + w_) * SS, (y + 70) * SS], fill=(14, 18, 30, 200))
                      for x, y, w_ in ((-100, 200, 600), (500, 250, 700), (200, 330, 500), (-50, 380, 900))], 18)
    _prison_floor(s)
    s.reflect(_prison_build, alpha=0.62, blur=4, mask_fn=_prison_puddles)
    s.glow(0, 2.0, WALL_Z + 2, 6, (150, 170, 200), 0.25)   # yard glow behind the gate
    _prison_build(s)
    s.seam((-30, 0, WALL_Z - 0.4), (30, 0, WALL_Z - 0.4), 0.6, 110)
    # searchlight beam from the left tower
    a = s.p(-7.5 + 1.6, 14.0, 18.0 - 1.8)
    b1, b2 = s.p(-1.0, 0, 6.0), s.p(2.6, 0, 6.5)
    s.soft(lambda d: d.polygon([a, b1, b2], fill=(220, 232, 255, 38)), 14)
    # ground fog
    fy = s.p(0, 0, WALL_Z)[1] / s.ss
    s.soft(lambda d: d.rectangle([0, (fy - 90) * s.ss, s.w, (fy + 60) * s.ss], fill=(120, 140, 170, 40)), 30)
    return s.finish(0.4, 0.05, 3)


def prison_gate(im, gap, view="wide"):
    """Animated sliding gate leaves (drawn onto a 1x copy of prison())."""
    s = Scene(ss=1, **PRISON_CAMS[view])
    s.im, s.d = im, ImageDraw.Draw(im)
    _leaves(s, gap)


def _leaves(s, gap):
    z = WALL_Z + 0.1
    lw = GATE_W - gap / 2
    if gap > 0.02 and not s.mirror:
        s.glow(0, 1.8, z + 0.5, 3.0 + gap, (190, 210, 240), min(0.6, gap * 0.4), 1.6)
    for side in (-1, 1):
        x_in = side * gap / 2
        x_out = side * GATE_W
        x0, x1 = min(x_in, x_out), max(x_in, x_out)
        if x1 - x0 < 0.01:
            continue
        s.gpoly([(x0, GATE_H, z), (x1, GATE_H, z), (x1, 0, z), (x0, 0, z)], (88, 92, 98), (60, 64, 70))
        for xx in np.arange(x0 + 0.18, x1, 0.3):
            s.line((xx, 0.05, z - 0.01), (xx, GATE_H - 0.05, z - 0.01), (48, 52, 58), 0.07)
            s.line((xx + 0.05, 0.05, z - 0.01), (xx + 0.05, GATE_H - 0.05, z - 0.01), (120, 126, 132), 0.02)
        for yy in (0.4, 2.3, 4.3):
            s.box(x0, x1, yy, yy + 0.22, z - 0.12, z, (98, 102, 108))
        s.line((x_in, 0, z - 0.13), (x_in, GATE_H, z - 0.13), (40, 42, 46), 0.08)
        for xx in np.arange(x0, x1 - 0.05, 0.4):
            s.poly([(xx, 0.0, z - 0.13), (xx + 0.2, 0.0, z - 0.13), (min(x1, xx + 0.35), 0.3, z - 0.13),
                    (min(x1, xx + 0.15), 0.3, z - 0.13)], (210, 170, 40))
    if gap < 0.02 and not s.mirror:
        s.rect(-0.5, 2.75, 0.5, 3.15, z - 0.14, (226, 226, 216))
        s.text(0, 2.95, z - 0.15, "JVA", 0.28, (36, 36, 40), F_BLACK)


# ====================================================================== 2  PRISON CELL
def _cell_build(s):
    zb, hw, ch = 3.4, 1.7, 2.9
    # walls: lower glossy paint, upper dirty white
    for x0, x1, z0, z1, horiz in ((-hw, hw, zb, zb, False),):
        pass
    s.gpoly([(-hw, ch, zb), (hw, ch, zb), (hw, 1.3, zb), (-hw, 1.3, zb)], (156, 154, 142), (134, 132, 120))
    s.gpoly([(-hw, 1.3, zb), (hw, 1.3, zb), (hw, 0, zb), (-hw, 0, zb)], (92, 108, 100), (70, 84, 78))
    for x, c in ((-hw, 0.8), (hw, 0.7)):
        s.gpoly([(x, ch, 0.3), (x, ch, zb), (x, 1.3, zb), (x, 1.3, 0.3)], sh((150, 148, 136), c),
                sh((130, 128, 118), c), horiz=True)
        s.gpoly([(x, 1.3, 0.3), (x, 1.3, zb), (x, 0, zb), (x, 0, 0.3)], sh((88, 104, 96), c),
                sh((70, 84, 78), c), horiz=True)
        s.line((x, 1.3, 0.3), (x, 1.3, zb), (50, 60, 56), 0.03)
    s.line((-hw, 1.3, zb), (hw, 1.3, zb), (50, 60, 56), 0.03)
    s.gpoly([(-hw, ch, 0.3), (hw, ch, 0.3), (hw, ch, zb), (-hw, ch, zb)], (70, 70, 66), (118, 116, 108))
    # cracks & stains
    if not s.mirror:
        rng = np.random.default_rng(5)
        for _ in range(10):
            x, y = rng.uniform(-1.5, 1.5), rng.uniform(0.2, 2.7)
            pts = [(x, y, zb - 0.01)]
            for _ in range(5):
                x += rng.uniform(-0.12, 0.12); y -= rng.uniform(0.03, 0.15)
                pts.append((x, y, zb - 0.01))
            for a, b in zip(pts, pts[1:]):
                s.line(a, b, (70, 70, 64), 0.008)
        # tally marks – years counted
        for g in range(7):
            gx = -1.45 + g * 0.2
            for i in range(4):
                s.line((gx + i * 0.03, 1.95, zb - 0.01), (gx + i * 0.03, 1.75, zb - 0.01), (60, 58, 54), 0.01)
            s.line((gx - 0.02, 1.8, zb - 0.01), (gx + 0.12, 1.92, zb - 0.01), (60, 58, 54), 0.01)
    # barred window + moonlight
    s.rect(-0.5, 2.0, 0.5, 2.55, zb - 0.01, (40, 52, 78))
    s.rect(-0.46, 2.04, 0.46, 2.51, zb - 0.01, (70, 92, 130))
    if not s.mirror:
        s.glow(0.1, 2.35, zb - 0.02, 0.18, (230, 236, 250), 1.0, 1.5)
    for xx in np.arange(-0.4, 0.45, 0.13):
        s.line((xx, 2.04, zb - 0.02), (xx, 2.51, zb - 0.02), (46, 48, 54), 0.025)
    s.box(-0.56, 0.56, 1.94, 2.0, zb - 0.12, zb, (120, 118, 110))
    # bunk bed on the left
    for zz in (1.2, 3.25):
        s.line((-1.0, 0, zz), (-1.0, 1.85, zz), (70, 74, 80), 0.05)
    s.box(-hw, -1.0, 0.36, 0.48, 1.1, 3.35, (78, 82, 90))
    s.box(-hw, -1.02, 0.48, 0.62, 1.12, 3.33, (96, 100, 108))
    s.box(-hw, -1.06, 0.62, 0.7, 1.4, 3.3, (64, 74, 98))
    s.box(-hw, -1.1, 0.62, 0.72, 2.85, 3.28, (210, 208, 198))
    s.box(-hw, -1.0, 1.55, 1.67, 1.1, 3.35, (78, 82, 90))
    s.box(-hw, -1.04, 1.67, 1.8, 1.12, 3.33, (90, 96, 104))
    # steel toilet + sink, right back corner
    s.box(1.05, hw, 0, 0.45, 2.7, 3.35, (176, 182, 188))
    s.ell(1.38, 0.46, 2.95, 0.22, 0.06, (110, 116, 120))
    s.box(1.1, hw, 0.85, 1.0, 2.9, 3.35, (186, 192, 198))
    s.rect(1.25, 1.25, 1.55, 1.6, hw - 0.01 if False else zb - 0.01, (150, 170, 190))
    # little shelf with a photo + book
    s.box(0.55, 1.05, 1.55, 1.58, 3.15, zb, (110, 84, 60))
    s.rect(0.62, 1.58, 0.82, 1.82, 3.3, (236, 230, 214))
    s.rect(0.64, 1.62, 0.8, 1.79, 3.29, (120, 150, 170))
    s.box(0.86, 1.0, 1.58, 1.85, 3.2, 3.35, (140, 40, 40))
    # ceiling cage lamp
    s.box(-0.25, 0.25, ch - 0.12, ch, 1.8, 2.3, (60, 62, 66))
    s.rect(-0.2, ch - 0.16, 0.2, ch - 0.12, 1.79, (255, 244, 210))
    if not s.mirror:
        s.glow(0, ch - 0.15, 1.8, 1.4, (255, 240, 200), 0.35, 2.0)


@lru_cache(2)
def cell(view="wide"):
    s = Scene(**VIEWS["cell"][view])
    s.gpoly([(-1.7, 0, 3.4), (1.7, 0, 3.4), (1.7, 0, 0.3), (-1.7, 0, 0.3)], (84, 84, 84), (50, 50, 52))
    s.reflect(_cell_build, 0.14, 6)
    _cell_build(s)
    for a, b in (((-1.7, 0, 3.4), (1.7, 0, 3.4)), ((-1.7, 0, 0.3), (-1.7, 0, 3.4)), ((1.7, 0, 0.3), (1.7, 0, 3.4)),
                 ((-1.7, 0, 3.4), (-1.7, 2.9, 3.4)), ((1.7, 0, 3.4), (1.7, 2.9, 3.4))):
        s.seam(a, b, 0.3, 120)
    # moon beam through the window onto the floor
    s.lightpoly([(-0.46, 2.5, 3.38), (0.46, 2.5, 3.38), (0.9, 0, 1.4), (-0.3, 0, 1.2)], (190, 206, 240), 34, 10)
    s.lightpoly([(-0.3, 0, 1.2), (0.9, 0, 1.4), (0.75, 0, 2.2), (-0.15, 0, 2.1)], (210, 222, 250), 50, 8)
    return s.finish(0.3, 0.1, 7)


# ====================================================================== 3  NIGHT STREET (accident)
def _street_build(s):
    rng = np.random.default_rng(31)
    for side in (-1, 1):
        z = 5.0
        while z < 80:
            depth = rng.uniform(8, 13)
            hgt = rng.uniform(7, 13)
            x = side * 7.0
            base = [(150, 120, 96), (120, 110, 104), (170, 160, 140), (96, 100, 110), (140, 100, 84)]
            col = sh(base[int(rng.integers(len(base)))], 0.42)
            s.poly([(x, 0, z), (x, hgt, z), (x, hgt, z + depth), (x, 0, z + depth)], col)
            s.poly([(x, hgt, z), (x + side * 1.5, hgt + 1.8, z), (x + side * 1.5, hgt + 1.8, z + depth),
                    (x, hgt, z + depth)], sh(col, 0.6))
            for fl in np.arange(1.0, hgt - 1.2, 2.8):
                for wz in np.arange(z + 0.9, z + depth - 1.0, 2.0):
                    lit = rng.random() < 0.38
                    c = (255, 200, 120) if lit else (26, 30, 40)
                    if lit and rng.random() < 0.25:
                        c = (150, 190, 255)
                    s.poly([(x - side * 0.01, fl, wz), (x - side * 0.01, fl + 1.3, wz),
                            (x - side * 0.01, fl + 1.3, wz + 1.0), (x - side * 0.01, fl, wz + 1.0)], c)
                    if lit and not s.mirror:
                        s.glow(x, fl + 0.65, wz + 0.5, 1.2, c, 0.25, 2.0)
            s.poly([(x - side * 0.02, 0, z + depth * 0.45), (x - side * 0.02, 2.3, z + depth * 0.45),
                    (x - side * 0.02, 2.3, z + depth * 0.45 + 1.2), (x - side * 0.02, 0, z + depth * 0.45 + 1.2)],
                   (40, 32, 26))
            z += depth + rng.uniform(0, 1.5)
    # trees & street lamps
    for z in np.arange(6, 70, 11):
        for side in (-1, 1):
            x = side * 4.6
            s.line((x, 0, z), (x, 5.6, z), (40, 42, 48), 0.14)
            s.line((x, 5.6, z), (x - side * 1.1, 5.8, z), (40, 42, 48), 0.1)
            s.box(x - side * 1.3 - 0.25, x - side * 1.3 + 0.25, 5.55, 5.75, z - 0.12, z + 0.12, (50, 52, 58))
            if not s.mirror:
                s.glow(x - side * 1.3, 5.5, z, 3.2, (255, 180, 100), 0.7, 2.2)
                s.glow(x - side * 1.3, 5.5, z, 0.5, (255, 240, 200), 1.0, 1.5)
        tz = z + 5.5
        for side in (-1, 1):
            x = side * 5.4
            s.line((x, 0, tz), (x, 2.6, tz), (30, 24, 20), 0.2)
            for k in range(7):
                s.ell(x + rng.uniform(-1.1, 1.1), rng.uniform(3.0, 4.6), tz, rng.uniform(0.8, 1.3),
                      rng.uniform(0.7, 1.1), sh((26, 40, 30), rng.uniform(0.7, 1.2)))
    # parked cars
    for z, side, col in ((14, 1, (120, 124, 130)), (27, -1, (40, 60, 100)), (40, 1, (150, 150, 150))):
        x0 = side * 3.6
        xa, xb = min(x0, x0 + side * 1.8), max(x0, x0 + side * 1.8)
        s.box(xa, xb, 0.3, 0.95, z, z + 4.2, sh(col, 0.6))
        s.box(xa + 0.15, xb - 0.15, 0.95, 1.45, z + 1.1, z + 3.0, sh(col, 0.45))
        s.rect(xa + 0.15, 0.55, xa + 0.45, 0.7, z - 0.01, (255, 40, 40))
        s.rect(xb - 0.45, 0.55, xb - 0.15, 0.7, z - 0.01, (255, 40, 40))


def _street_floor(s):
    s.gpoly([(-3.8, 0, 90), (3.8, 0, 90), (3.8, 0, 0.4), (-3.8, 0, 0.4)], (40, 42, 50), (18, 18, 22), 0.7)
    for side in (-1, 1):
        x0, x1 = side * 3.8, side * 7.0
        s.poly([(x0, 0.15, 0.4), (x1, 0.15, 0.4), (x1, 0.15, 90), (x0, 0.15, 90)], (54, 54, 58))
        s.poly([(x0, 0, 0.4), (x0, 0.15, 0.4), (x0, 0.15, 90), (x0, 0, 90)], (80, 80, 84))
    for z in np.arange(1, 90, 4.0):
        s.poly([(-0.07, 0, z), (0.07, 0, z), (0.07, 0, z + 2.0), (-0.07, 0, z + 2.0)], (170, 170, 160))


@lru_cache(2)
def street(view="wide"):
    s = Scene(**VIEWS["street"][view])
    sky(s, (6, 8, 18), (40, 36, 52), s.cy / s.ss + 40)
    s.glow2(540, 860, 700, (120, 80, 60), 0.35)
    _street_floor(s)
    s.reflect(_street_build, alpha=0.5, blur=5)
    _street_build(s)
    s.soft(lambda d: d.rectangle([0, (s.cy / s.ss - 80) * s.ss, s.w, (s.cy / s.ss + 120) * s.ss],
                                 fill=(90, 80, 90, 50)), 40)
    return s.finish(0.5, 0.06, 9)


# ====================================================================== 4  WOOD TABLE
@lru_cache(1)
def table():
    im = Image.new("RGB", (W, H))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    plank = (xx // 270).astype(int)
    rng = np.random.default_rng(4)
    off = rng.uniform(0, 100, 8)[plank]
    n = np.asarray(Image.fromarray((noise(W // 8, H // 8, 3, 3) * 255).astype(np.uint8)).resize(
        (W, H), Image.BICUBIC), np.float32) / 255
    streak = np.asarray(Image.fromarray((np.random.default_rng(5).random((24, W // 3)) * 255).astype(np.uint8))
                        .resize((W, H), Image.BICUBIC), np.float32) / 255
    grain_ = np.sin(xx * 0.09 + off + n * 9 + np.sin(yy * 0.004 + off) * 3) * 0.5 + 0.5
    grain_ = grain_ * 0.6 + streak * 0.4
    fine = streak
    base = np.array((118, 74, 44), np.float32)
    tone = rng.uniform(0.85, 1.1, 8)[plank][..., None]
    a = base * tone * (0.78 + 0.22 * grain_[..., None]) * (0.92 + 0.12 * fine[..., None])
    gaps = (xx % 270) < 5
    a[gaps] *= 0.35
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    glow2d(im, 560, 780, 1000, (255, 200, 130), 0.45, 1.6)
    d = ImageDraw.Draw(im)
    # coffee ring + mug
    d.ellipse([760, 260, 1000, 420], outline=(80, 46, 26), width=6)
    sh_ = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh_).ellipse([120, 1500, 520, 1760], fill=(0, 0, 0, 120))
    im.alpha_composite(sh_.filter(ImageFilter.GaussianBlur(20)))
    from chars import bez
    d.line(bez((80, 1400), (300, 1720), (640, 1560), 30), fill=(30, 30, 36), width=24, joint="curve")
    d.line(bez((84, 1394), (300, 1708), (636, 1552), 30), fill=(70, 70, 80), width=6, joint="curve")
    d.ellipse([600, 1500, 720, 1620], fill=(150, 156, 166))
    d.ellipse([618, 1518, 702, 1602], fill=(196, 202, 210))
    d.ellipse([640, 1530, 670, 1556], fill=(250, 250, 255))
    # pen + notebook corner
    d.polygon([(860, 1300), (1080, 1240), (1080, 1700), (900, 1760)], fill=(222, 214, 196))
    for i in range(8):
        d.line([(880 + i * 3, 1360 + i * 48), (1080, 1300 + i * 48)], fill=(160, 170, 200), width=2)
    d.line([(820, 1180), (1040, 1100)], fill=(30, 50, 110), width=14)
    return im


# ====================================================================== 5  HOSPITAL LOBBY
def _lobby_build(s, dark):
    zb, xl, xr, ch = 13.0, -7.0, 6.0, 4.6
    wall = (214, 222, 228) if not dark else (70, 80, 90)
    # back wall + left glass facade + right wall
    s.gpoly([(xl, ch, zb), (xr, ch, zb), (xr, 0, zb), (xl, 0, zb)], wall, sh(wall, 0.9))
    s.gpoly([(xr, ch, 0.4), (xr, ch, zb), (xr, 0, zb), (xr, 0, 0.4)], sh(wall, 0.8), sh(wall, 0.92), horiz=True)
    city = night_city(900, 500, 4) if dark else None
    glass_top, glass_bot = ((190, 222, 246), (236, 244, 246)) if not dark else ((16, 22, 40), (40, 50, 74))
    s.gpoly([(xl, ch, 0.4), (xl, ch, zb), (xl, 0, zb), (xl, 0, 0.4)], glass_top, glass_bot)
    if dark:
        s.tex(city, [(xl, 3.6, 0.4), (xl, 3.6, zb), (xl, 0.3, zb), (xl, 0.3, 0.4)])
    else:
        rng = np.random.default_rng(7)
        for z in np.arange(1.0, zb, 2.6):   # trees outside
            s.ell(xl - 3, rng.uniform(2.2, 3.0), z + 1, 1.3, 1.6, (150, 190, 150))
    for z in np.arange(0.4, zb + 0.1, 2.15):
        s.line((xl + 0.02, 0, z), (xl + 0.02, ch, z), (150, 160, 170) if not dark else (60, 66, 76), 0.12)
    s.line((xl + 0.02, 3.7, 0.4), (xl + 0.02, 3.7, zb), (150, 160, 170) if not dark else (60, 66, 76), 0.08)
    # ceiling with light grid
    ceil = (196, 202, 208) if not dark else (52, 58, 64)
    s.poly([(xl, ch, 0.4), (xr, ch, 0.4), (xr, ch, zb), (xl, ch, zb)], ceil)
    for z in np.arange(1.5, zb - 0.5, 2.2):
        for x in np.arange(-5.5, 5.0, 2.6):
            lit = not dark or (int(x + z) % 3 == 0)
            ceiling_panel(s, x, x + 1.2, z, z + 0.6, ch - 0.01, (252, 254, 255) if lit else (110, 116, 122),
                          0.18 if lit else 0)
    # big letters + department sign on back wall
    s.box(-6.2, -0.6, 3.2, 3.95, zb - 0.1, zb, (32, 78, 140) if not dark else (24, 50, 90))
    if not s.mirror:
        s.text(-3.4, 3.58, zb - 0.11, "KLINIKUM", 0.48, (240, 246, 252), F_BLACK, spacing=0)
    # reception desk
    s.box(-2.6, 2.6, 0, 1.15, 9.6, 10.6, (244, 246, 248) if not dark else (110, 118, 126))
    s.box(-2.7, 2.7, 1.15, 1.22, 9.5, 10.65, (150, 110, 74))
    s.rect(-2.6, 0.3, 2.6, 0.42, 9.59, (32, 78, 140))
    if not s.mirror:
        s.text(0, 0.8, 9.58, "EMPFANG", 0.26, (90, 100, 110), F_BOLD)
        for mx_ in (-1.4, 0.9):
            s.box(mx_, mx_ + 0.5, 1.25, 1.6, 10.2, 10.25, (30, 30, 34))
            s.rect(mx_ + 0.03, 1.28, mx_ + 0.47, 1.57, 10.19, (120, 170, 220))
        s.glow(0, 1.3, 10.0, 2.0, (255, 255, 255), 0.25)
    # hanging direction sign
    s.line((1.0, ch, 7.0), (1.0, 3.3, 7.0), (120, 124, 130), 0.02)
    s.line((4.0, ch, 7.0), (4.0, 3.3, 7.0), (120, 124, 130), 0.02)
    s.box(0.8, 4.2, 2.75, 3.3, 7.0, 7.08, (32, 78, 140))
    if not s.mirror:
        s.text(2.5, 3.02, 6.99, "NEUROCHIRURGIE  →", 0.24, (255, 255, 255), F_BLACK)
    # pillars
    for x in (-3.8, 3.4):
        s.box(x, x + 0.6, 0, ch, 6.0, 6.6, (236, 238, 240) if not dark else (90, 98, 106))
    # elevators on the right wall
    for z in (8.5, 10.6):
        s.poly([(xr - 0.01, 0, z), (xr - 0.01, 2.3, z), (xr - 0.01, 2.3, z + 1.3), (xr - 0.01, 0, z + 1.3)],
               (176, 182, 190) if not dark else (80, 86, 94))
        s.line((xr - 0.02, 0, z + 0.65), (xr - 0.02, 2.3, z + 0.65), (120, 124, 130), 0.02)
        if not s.mirror:
            s.glow(xr - 0.05, 1.3, z - 0.2, 0.08, (255, 200, 80), 1, 1)
    # seating row (left) + plants
    for i in range(5):
        chair(s, -6.4 + i * 0.6, 7.4, (30, 92, 170))
    for i in range(5):
        chair(s, -6.4 + i * 0.6, 4.6, (30, 92, 170))
    plant(s, -6.3, 9.5, 1.8, seed=3)
    plant(s, 5.2, 6.8, 1.5, seed=4)
    plant(s, 2.9, 11.6, 1.4, seed=5)
    # distant people (soft silhouettes)
    if not s.mirror and not dark:
        for x, z, c in ((-1.2, 11.0, (200, 210, 220)), (1.6, 11.3, (90, 110, 150)), (4.6, 9.5, (230, 236, 240))):
            s.ell(x, 1.2, z, 0.26, 0.55, c)
            s.ell(x, 1.85, z, 0.13, 0.15, (200, 160, 130))


def _lobby_floor(s, dark):
    zb, xl, xr = 13.0, -7.0, 6.0
    f0, f1 = ((168, 176, 182), (204, 208, 210)) if not dark else ((40, 46, 52), (64, 70, 76))
    s.gpoly([(xl, 0, zb), (xr, 0, zb), (xr, 0, 0.4), (xl, 0, 0.4)], f0, f1)
    for x in np.arange(xl, xr + 0.1, 1.2):
        s.line((x, 0, 0.4), (x, 0, zb), sh(f0, 0.9), 0.015)
    for z in np.arange(0.6, zb, 1.2):
        s.line((xl, 0, z), (xr, 0, z), sh(f0, 0.9), 0.015)
    if not dark:   # sunlight patches from the facade
        for z in np.arange(0.5, zb, 2.15):
            s.lightpoly([(xl, 0, z + 0.1), (xl, 0, z + 2.0), (xl + 3.4, 0, z + 2.6), (xl + 3.4, 0, z + 0.7)],
                        (255, 250, 230), 50, 6)


@lru_cache(4)
def lobby(dark=False, view="wide"):
    s = Scene(**VIEWS["lobby"][view])
    _lobby_floor(s, dark)
    s.reflect(lambda m: _lobby_build(m, dark), alpha=0.32 if not dark else 0.4, blur=4)
    _lobby_build(s, dark)
    for a, b in (((-7, 0, 13), (6, 0, 13)), ((6, 0, 0.4), (6, 0, 13)), ((6, 0, 13), (6, 4.6, 13)),
                 ((-7, 4.6, 13), (6, 4.6, 13))):
        s.seam(a, b, 0.35, 70)
    return s.finish(0.4 if not dark else 0.55, 0.035, 12)


# ====================================================================== 6  STAIRWELL (cold, outside DU's door)
def _stair_build(s):
    zb, xl, xr, ch = 3.2, -2.2, 2.8, 2.75
    lower, upper = (96, 122, 112), (198, 202, 190)
    s.gpoly([(xl, ch, zb), (xr, ch, zb), (xr, 1.4, zb), (xl, 1.4, zb)], upper, sh(upper, 0.92))
    s.gpoly([(xl, 1.4, zb), (xr, 1.4, zb), (xr, 0, zb), (xl, 0, zb)], lower, sh(lower, 0.85))
    s.rect(xl, 1.38, xr, 1.43, zb - 0.01, (40, 60, 54))
    s.gpoly([(xl, ch, 0.3), (xl, ch, zb), (xl, 1.4, zb), (xl, 1.4, 0.3)], sh(upper, 0.7), sh(upper, 0.85),
            horiz=True)
    s.gpoly([(xl, 1.4, 0.3), (xl, 1.4, zb), (xl, 0, zb), (xl, 0, 0.3)], sh(lower, 0.7), sh(lower, 0.85),
            horiz=True)
    s.line((xl, 1.4, 0.3), (xl, 1.4, zb), (40, 60, 54), 0.04)
    s.gpoly([(xl, ch, 0.3), (xr, ch, 0.3), (xr, ch, zb), (xl, ch, zb)], (120, 124, 118), (170, 172, 164))
    # neighbour door
    s.rect(-1.9, 0, -0.8, 2.15, zb - 0.01, (120, 86, 60))
    s.rect(-1.85, 0, -0.85, 2.1, zb - 0.02, (146, 104, 72))
    for yy in (0.25, 1.15):
        s.rect(-1.75, yy, -0.95, yy + 0.8, zb - 0.025, (136, 96, 66), outline=(110, 76, 52), ow=0.02)
    s.ell(-1.0, 1.05, zb - 0.03, 0.035, 0.035, (210, 190, 120))
    s.rect(-1.42, 1.5, -1.24, 1.56, zb - 0.03, (230, 220, 180))
    s.poly([(-1.95, 0.005, zb - 0.6), (-0.75, 0.005, zb - 0.6), (-0.75, 0.005, zb - 0.05),
            (-1.95, 0.005, zb - 0.05)], (90, 62, 40))
    # bell plate + light switch with orange dot
    s.rect(-0.62, 1.2, -0.5, 1.38, zb - 0.01, (220, 220, 210))
    s.rect(-0.62, 1.05, -0.5, 1.15, zb - 0.01, (236, 236, 228))
    if not s.mirror:
        s.glow(-0.56, 1.1, zb - 0.02, 0.05, (255, 140, 30), 1.0, 1.2)
    # stairs going up on the right with banister
    steps = 9
    for i in range(steps):
        y0 = i * 0.18
        z0 = 0.9 + i * 0.27
        s.box(0.9, xr, y0, y0 + 0.18, z0, z0 + 0.27, (150, 146, 138), top=(176, 172, 162))
        s.poly([(0.9, y0 + 0.18, z0), (xr, y0 + 0.18, z0), (xr, y0 + 0.18, z0 + 0.03), (0.9, y0 + 0.18, z0 + 0.03)],
               (110, 106, 98))
    for i in range(0, steps, 1):
        y0 = i * 0.18
        z0 = 0.9 + i * 0.27 + 0.13
        s.line((0.95, y0 + 0.18, z0), (0.95, y0 + 1.1, z0), (40, 44, 50), 0.025)
    s.line((0.95, 1.1, 0.9), (0.95, 1.1 + steps * 0.18, 0.9 + steps * 0.27), (90, 60, 40), 0.07)
    # wall lamp (cold)
    s.box(-0.25, 0.35, 2.25, 2.4, zb - 0.12, zb, (230, 238, 236))
    if not s.mirror:
        s.glow(0.05, 2.3, zb - 0.15, 2.2, (210, 255, 235), 0.5, 1.8)
    # fuse box door
    s.rect(1.3, 1.7, 2.1, 2.3, zb - 0.01, (170, 172, 166), outline=(120, 120, 116), ow=0.015)
    # small window up the stairs
    s.rect(1.6, 1.95, 2.4, 2.6, zb - 0.01, (24, 34, 60))
    s.rect(1.63, 1.98, 2.37, 2.57, zb - 0.015, (36, 52, 90))
    s.line((2.0, 1.98, zb - 0.02), (2.0, 2.57, zb - 0.02), (200, 200, 190), 0.03)


@lru_cache(2)
def stairwell(view="wide"):
    s = Scene(**VIEWS["stair"][view])
    # terrazzo floor
    s.gpoly([(-2.2, 0, 3.2), (2.8, 0, 3.2), (2.8, 0, 0.3), (-2.2, 0, 0.3)], (150, 146, 138), (110, 106, 100))
    if True:
        rng = np.random.default_rng(13)
        pts = [s.p(rng.uniform(-2.2, 0.9), 0, rng.uniform(0.4, 3.2)) for _ in range(900)]
        s.soft(lambda d: [d.ellipse([x - 3, y - 2, x + 3, y + 2], fill=(70, 64, 58, 160)) for x, y in pts], 0.3)
    s.reflect(_stair_build, 0.16, 5)
    _stair_build(s)
    for a, b in (((-2.2, 0, 3.2), (0.9, 0, 3.2)), ((-2.2, 0, 0.3), (-2.2, 0, 3.2)), ((-2.2, 0, 3.2), (-2.2, 2.75, 3.2))):
        s.seam(a, b, 0.25, 110)
    return s.finish(0.35, 0.08, 15)


# ====================================================================== 7  APARTMENT HALLWAY (warm)
def _apt_build(s):
    zb, xl, xr, ch = 3.4, -1.8, 2.6, 2.6
    wp = (196, 170, 136)
    s.gpoly([(xl, ch, zb), (xr, ch, zb), (xr, 0, zb), (xl, 0, zb)], wp, sh(wp, 0.86))
    if not s.mirror:   # wallpaper stripes
        for x in np.arange(xl, xr, 0.16):
            s.rect(x, 0.95, x + 0.05, ch, zb - 0.005, sh(wp, 0.95))
    s.rect(xl, 0, xr, 0.95, zb - 0.006, (120, 84, 54))
    s.rect(xl, 0.92, xr, 0.97, zb - 0.008, (150, 108, 72))
    s.gpoly([(xr, ch, 0.3), (xr, ch, zb), (xr, 0, zb), (xr, 0, 0.3)], sh(wp, 0.62), sh(wp, 0.8), horiz=True)
    s.gpoly([(xl, ch, 0.3), (xr, ch, 0.3), (xr, ch, zb), (xl, ch, zb)], (110, 92, 72), (168, 146, 120))
    # doorway to dark living room (left of back wall)
    s.rect(-1.6, 0, -0.6, 2.1, zb - 0.01, (24, 22, 30))
    s.rect(-1.66, 0, -1.6, 2.16, zb - 0.012, (226, 220, 206))
    s.rect(-0.6, 0, -0.54, 2.16, zb - 0.012, (226, 220, 206))
    s.rect(-1.66, 2.1, -0.54, 2.16, zb - 0.012, (226, 220, 206))
    city = night_city(300, 260, 8)
    s.tex(city, [(-1.4, 1.9, zb + 2.5), (-0.6, 1.9, zb + 2.5), (-0.6, 0.9, zb + 2.5), (-1.4, 0.9, zb + 2.5)])
    if not s.mirror:
        s.glow(-1.1, 1.0, zb + 1.0, 1.0, (90, 130, 255), 0.25, 1.6)   # TV glow
    # framed photos
    for x, y, w_, h_, c in ((0.0, 1.45, 0.5, 0.4, (150, 170, 190)), (0.65, 1.55, 0.35, 0.45, (190, 160, 120)),
                            (0.2, 1.95, 0.3, 0.25, (140, 170, 130))):
        s.rect(x, y, x + w_, y + h_, zb - 0.01, (40, 30, 24))
        s.rect(x + 0.03, y + 0.03, x + w_ - 0.03, y + h_ - 0.03, zb - 0.015, (236, 230, 214))
        s.rect(x + 0.06, y + 0.06, x + w_ - 0.06, y + h_ - 0.06, zb - 0.02, c)
    # coat hooks with jackets
    s.rect(1.3, 1.65, 2.4, 1.72, zb - 0.01, (110, 76, 50))
    for x, c in ((1.45, (60, 72, 90)), (1.85, (130, 40, 40)), (2.2, (70, 70, 70))):
        s.poly([(x - 0.12, 1.68, zb - 0.05), (x + 0.12, 1.68, zb - 0.05), (x + 0.2, 0.8, zb - 0.05),
                (x - 0.2, 0.8, zb - 0.05)], c)
        s.line((x, 1.68, zb - 0.06), (x, 1.2, zb - 0.06), sh(c, 0.6), 0.02)
    # shoe rack
    s.box(1.3, 2.4, 0, 0.35, 3.0, zb - 0.02, (130, 92, 60))
    # wall sconce (warm)
    s.box(0.95, 1.15, 1.95, 2.15, zb - 0.1, zb, (230, 200, 150))
    if not s.mirror:
        s.glow(1.05, 2.05, zb - 0.12, 1.8, (255, 190, 110), 0.65, 1.8)
        s.glow(1.05, 2.05, zb - 0.12, 0.35, (255, 236, 190), 1.0, 1.4)
    # radiator on right wall
    for zz in np.arange(1.2, 2.2, 0.07):
        s.line((xr - 0.05, 0.2, zz), (xr - 0.05, 0.75, zz), (226, 224, 218), 0.035)


@lru_cache(2)
def apartment(view="wide"):
    s = Scene(**VIEWS["apt"][view])
    s.gpoly([(-1.8, 0, 3.4), (2.6, 0, 3.4), (2.6, 0, 0.3), (-1.8, 0, 0.3)], (126, 84, 52), (90, 58, 36))
    for x in np.arange(-1.8, 2.6, 0.18):
        s.line((x, 0, 0.3), (x, 0, 3.4), (80, 52, 32), 0.008)
    s.reflect(_apt_build, 0.2, 5)
    _apt_build(s)
    s.poly([(-1.0, 0.005, 1.2), (1.4, 0.005, 1.2), (1.4, 0.005, 2.8), (-1.0, 0.005, 2.8)], (120, 40, 36))
    s.poly([(-0.9, 0.006, 1.3), (1.3, 0.006, 1.3), (1.3, 0.006, 2.7), (-0.9, 0.006, 2.7)], (150, 60, 48))
    for a, b in (((-1.8, 0, 3.4), (2.6, 0, 3.4)), ((2.6, 0, 0.3), (2.6, 0, 3.4)), ((2.6, 0, 3.4), (2.6, 2.6, 3.4))):
        s.seam(a, b, 0.25, 110)
    return s.finish(0.4, 0.06, 17)


# ====================================================================== 8  ICU WAITING AREA
def _icu_build(s, dim=1.0):
    zb, xl, xo, xr, ch, zc = 7.0, -4.2, 2.8, 4.8, 2.9, 30.0
    wall, band = (224, 230, 230), (120, 180, 170)
    # far corridor (right opening)
    s.gpoly([(xo, ch, zc), (xr, ch, zc), (xr, 0, zc), (xo, 0, zc)], (210, 216, 216), (190, 196, 196))
    s.rect(3.4, 0, 4.2, 2.1, zc - 0.01, (120, 160, 170))
    s.gpoly([(xr, ch, 0.3), (xr, ch, zc), (xr, 0, zc), (xr, 0, 0.3)], sh(wall, 0.7), sh(wall, 0.95), horiz=True)
    s.gpoly([(xr, 0.95, 0.3), (xr, 0.95, zc), (xr, 0, zc), (xr, 0, 0.3)], sh(band, 0.7), sh(band, 0.95),
            horiz=True)
    for z in np.arange(zb + 2.5, zc - 1, 5.0):
        s.poly([(xr - 0.01, 0, z), (xr - 0.01, 2.1, z), (xr - 0.01, 2.1, z + 1.2), (xr - 0.01, 0, z + 1.2)],
               (176, 150, 116))
        s.poly([(xr - 0.02, 2.25, z + 0.2), (xr - 0.02, 2.45, z + 0.2), (xr - 0.02, 2.45, z + 1.0),
                (xr - 0.02, 2.25, z + 1.0)], (30, 80, 150))
    s.line((xr - 0.03, 0.95, 0.3), (xr - 0.03, 0.95, zc), (200, 206, 206), 0.06)
    s.poly([(xo, ch, zb), (xr, ch, zb), (xr, ch, zc), (xo, ch, zc)], (206, 210, 212))
    s.gpoly([(xo, ch, 0.3), (xr, ch, 0.3), (xr, ch, zb), (xo, ch, zb)], (150, 156, 160), (206, 210, 212))
    for z in np.arange(zb + 1, zc, 3.0):
        ceiling_panel(s, 3.3, 4.3, z, z + 0.6, ch - 0.01, glow_a=0.2 * dim)
    s.box(3.2, 4.4, 2.4, 2.65, 12.0, 12.05, (30, 120, 70))
    if not s.mirror:
        s.text(3.8, 2.52, 11.99, "AUSGANG", 0.14, (255, 255, 255), F_BLACK)
    # back wall
    s.gpoly([(xl, ch, zb), (xo, ch, zb), (xo, 0, zb), (xl, 0, zb)], wall, sh(wall, 0.9))
    s.rect(xl, 0, xo, 0.95, zb - 0.005, band)
    s.box(xl, xo, 0.92, 0.98, zb - 0.06, zb, (206, 212, 212))
    s.box(xo, xo + 0.12, 0, ch, zb - 0.06, zb + 0.1, sh(wall, 0.8))
    # left wall with night windows
    s.gpoly([(xl, ch, 0.3), (xl, ch, zb), (xl, 0, zb), (xl, 0, 0.3)], sh(wall, 0.72), sh(wall, 0.9), horiz=True)
    s.gpoly([(xl, 0.95, 0.3), (xl, 0.95, zb), (xl, 0, zb), (xl, 0, 0.3)], sh(band, 0.72), sh(band, 0.9),
            horiz=True)
    city = night_city(700, 400, 5)
    for z0 in (0.8, 3.8):
        s.tex(city, [(xl + 0.01, 2.5, z0), (xl + 0.01, 2.5, z0 + 2.4), (xl + 0.01, 1.15, z0 + 2.4),
                     (xl + 0.01, 1.15, z0)])
        for zz in (z0, z0 + 1.2, z0 + 2.4):
            s.line((xl + 0.02, 1.15, zz), (xl + 0.02, 2.5, zz), (210, 214, 214), 0.06)
        s.line((xl + 0.02, 1.15, z0), (xl + 0.02, 1.15, z0 + 2.4), (210, 214, 214), 0.08)
        s.line((xl + 0.02, 2.5, z0), (xl + 0.02, 2.5, z0 + 2.4), (210, 214, 214), 0.08)
    # ceiling
    s.gpoly([(xl, ch, 0.3), (xo, ch, 0.3), (xo, ch, zb), (xl, ch, zb)], (150, 156, 160), (206, 210, 212))
    for z in (2.0, 4.6):
        for x in (-2.6, 0.6):
            ceiling_panel(s, x, x + 1.4, z, z + 0.7, ch - 0.01, glow_a=0.2 * dim)
    # ICU double door with portholes + sign
    dx0, dx1 = -1.3, 0.9
    s.rect(dx0 - 0.08, 0, dx1 + 0.08, 2.3, zb - 0.01, (170, 176, 180))
    for a, b in ((dx0, (dx0 + dx1) / 2), ((dx0 + dx1) / 2, dx1)):
        s.rect(a + 0.02, 0, b - 0.02, 2.22, zb - 0.02, (206, 214, 218))
        s.rect(a + 0.02, 0, b - 0.02, 0.3, zb - 0.025, (176, 184, 188))
        cxw = (a + b) / 2
        s.ell(cxw, 1.5, zb - 0.03, 0.2, 0.2, (90, 100, 110))
        s.ell(cxw, 1.5, zb - 0.035, 0.17, 0.17, (150, 196, 210))
        if not s.mirror:
            s.ell(cxw - 0.05, 1.56, zb - 0.04, 0.05, 0.05, (220, 240, 246))
    s.rect((dx0 + dx1) / 2 - 0.02, 0, (dx0 + dx1) / 2 + 0.02, 2.22, zb - 0.03, (130, 136, 140))
    for hx in ((dx0 + dx1) / 2 - 0.15, (dx0 + dx1) / 2 + 0.11):
        s.rect(hx, 0.95, hx + 0.04, 1.2, zb - 0.04, (120, 126, 130))
    s.box(dx0 - 0.1, dx1 + 0.1, 2.4, 2.75, zb - 0.08, zb - 0.02, (26, 72, 150))
    if not s.mirror:
        s.text((dx0 + dx1) / 2, 2.575, zb - 0.09, "INTENSIVSTATION", 0.17, (255, 255, 255), F_BLACK)
    s.rect(dx1 + 0.25, 1.0, dx1 + 0.45, 1.3, zb - 0.01, (200, 204, 206))
    if not s.mirror:
        s.glow(dx1 + 0.35, 1.22, zb - 0.02, 0.04, (40, 220, 80), 1.0, 1.0)
    wall_clock(s, 1.95, 2.2, zb - 0.02, 0.26, 23, 41)
    # water dispenser
    s.box(1.65, 2.05, 0, 1.05, zb - 0.45, zb - 0.05, (230, 234, 236))
    s.ell(1.85, 1.3, zb - 0.25, 0.17, 0.25, (150, 200, 236))
    # chairs along back wall + left wall
    for i in range(4):
        chair(s, -3.9 + i * 0.6, zb - 0.6, (30, 92, 176))
    for i in range(3):
        chair(s, 1.0 + i * 0.6 if False else -3.9 + i * 0.6, 4.2, (30, 92, 176))
    plant(s, -3.75, 2.8, 1.4, seed=9)
    plant(s, 2.45, zb - 0.4, 1.2, seed=10)
    # info board
    s.rect(-1.0 - 2.3, 1.45, -1.0 - 1.3, 2.25, zb - 0.01, (196, 160, 110))
    for i, c in enumerate(((250, 250, 240), (250, 230, 120), (180, 220, 250))):
        s.rect(-3.25 + i * 0.3, 1.6 + (i % 2) * 0.25, -3.05 + i * 0.3, 1.9 + (i % 2) * 0.25, zb - 0.015, c)


def _icu_floor(s):
    zb, xl, xo, xr, zc = 7.0, -4.2, 2.8, 4.8, 30.0
    f0, f1 = (160, 170, 176), (200, 206, 208)
    s.gpoly([(xl, 0, zb), (xo, 0, zb), (xo, 0, 0.3), (xl, 0, 0.3)], f0, f1)
    s.gpoly([(xo, 0, zc), (xr, 0, zc), (xr, 0, 0.3), (xo, 0, 0.3)], f0, f1)
    for x in np.arange(xl, xr, 0.6):
        s.line((x, 0, 0.3), (x, 0, zb if x < xo else zc), sh(f0, 0.93), 0.008)
    for z in np.arange(0.5, zc, 0.6):
        s.line((xl if z < zb else xo, 0, z), (xr, 0, z), sh(f0, 0.93), 0.008)


@lru_cache(6)
def icu(view="wide", night=False):
    s = Scene(**VIEWS["icu"][view])
    dim = 0.6 if night else 1.0
    _icu_floor(s)
    s.reflect(lambda m: _icu_build(m, dim), alpha=0.3, blur=3)
    _icu_build(s, dim)
    for a, b in (((-4.2, 0, 7.0), (2.8, 0, 7.0)), ((-4.2, 0, 0.3), (-4.2, 0, 7.0)), ((-4.2, 0, 7), (-4.2, 2.9, 7)),
                 ((4.8, 0, 7.0), (4.8, 0, 30))):
        s.seam(a, b, 0.3, 80)
    out = s.finish(0.35, 0.03, 19)
    if night:
        a = np.asarray(out.convert("RGB"), np.float32) * np.array((0.42, 0.5, 0.6), np.float32)
        out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    return out


# ====================================================================== quick preview
if __name__ == "__main__":
    import sys
    from pathlib import Path
    out = Path(__file__).resolve().parents[2] / "build" / "zweites" / "bgs"
    out.mkdir(parents=True, exist_ok=True)
    names = sys.argv[1:] or ["prison", "cell", "street", "table", "lobby", "lobby_dark", "stairwell", "apartment",
                             "icu", "icu_night", "cell_tele", "street_tele", "lobby_tele", "stairwell_tele",
                             "apartment_tele", "icu_tele", "icu_tele_l", "icu_tele_r"]
    for n in names:
        if n == "lobby_dark":
            im = lobby(True)
        elif n == "icu_night":
            im = icu("tele", True)
        elif n.endswith("_tele"):
            base = n[:-5]
            im = lobby(True, "tele") if base == "lobby" else globals()[base]("tele")
        elif n.startswith("icu_tele"):
            im = icu(n[4:])
        elif n == "prison":
            im = prison().copy()
            prison_gate(im, 0.0)
            im.convert("RGB").save(out / "prison_wide.png")
            im = prison("tele").copy()
            prison_gate(im, 0.0, "tele")
        else:
            im = globals()[n]()
        im.convert("RGB").save(out / f"{n}.png")
        print("saved", n)
