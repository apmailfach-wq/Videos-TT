"""Flat 2D cartoon toolkit: supersampled vector canvas with a camera, ink outlines, curves, text."""
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
SS = 2  # supersampling factor
INK = (34, 24, 22)
F_DJ = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_DJR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


@lru_cache(maxsize=None)
def font(path, size):
    return ImageFont.truetype(path, max(4, int(size)))


def clamp01(x):
    return min(max(x, 0.0), 1.0)


def lerp(a, b, t):
    return a + (b - a) * t


def ease_out(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def ease_in(x):
    x = clamp01(x)
    return x ** 3


def ease_io(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def ease_back(x, s=1.7):
    x = clamp01(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def mixc(a, b, t):
    out = tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
    return out + ((a[3],) if len(a) == 4 else ())


def shade(c, k):
    """k<0 darker, k>0 lighter."""
    return mixc(c, (0, 0, 0) if k < 0 else (255, 255, 255), abs(k))


def bez(p0, p1, p2, p3, n=14):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def quad(p0, p1, p2, n=12):
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]))
    return out


def smooth_closed(pts, n=8, k=0.5):
    """Catmull-Rom through pts (closed)."""
    out = []
    m = len(pts)
    for i in range(m):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2
                                  + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in range(2)))
    return out


def smooth_open(pts, n=8, k=0.5):
    out = []
    m = len(pts)
    ext = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, m):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2
                                  + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in range(2)))
    out.append(pts[-1])
    return out


def ell_pts(cx, cy, rx, ry, rot=0.0, n=48, a0=0.0, a1=360.0):
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    out = []
    for i in range(n + 1 if a1 - a0 < 360 else n):
        a = math.radians(a0 + (a1 - a0) * i / n)
        x, y = rx * math.cos(a), ry * math.sin(a)
        out.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return out


def rot_pts(pts, cx, cy, ang):
    if not ang:
        return pts
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]


def capsule_pts(a, b, ra, rb, n=10):
    """Tapered capsule from point a (radius ra) to point b (radius rb)."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    out = []
    for i in range(n + 1):
        t = ang + math.pi / 2 + math.pi * i / n
        out.append((b[0] + rb * math.cos(t - math.pi), b[1] + rb * math.sin(t - math.pi)))
    for i in range(n + 1):
        t = ang + math.pi / 2 + math.pi * i / n
        out.append((a[0] + ra * math.cos(t), a[1] + ra * math.sin(t)))
    return out


# (zoom, screen x of the camera centre, screen y of the camera centre) for scene canvases
VIEW = (0.85, W / 2 - 60, H / 2 - 150)


class Cv:
    """Vector canvas. World coords are 1080x1920 'stage' units; cam = (cx, cy, zoom)."""

    def __init__(self, fill=(0, 0, 0, 0), cam=(540, 960, 1.0), size=(W, H), off=(0, 0), blend=True, view=None):
        # scene canvases (opaque fill) are framed into the TikTok safe zone: away from the right-hand
        # buttons and the caption/user-name area at the bottom; overlay canvases stay in screen space
        if view is None:
            view = VIEW if (len(fill) == 4 and fill[3] == 255) else (1.0, W / 2, H / 2)
        self.view = view
        self.cam = cam
        self.size = size
        self.off = off
        self.blend = blend
        self.im = Image.new("RGBA", (int(size[0] * SS), int(size[1] * SS)), fill)
        self.d = ImageDraw.Draw(self.im, "RGBA") if blend else ImageDraw.Draw(self.im)

    # transforms
    def P(self, x, y):
        cx, cy, z = self.cam
        vz, vx, vy = self.view
        return (((x - cx) * z * vz + vx - self.off[0]) * SS, ((y - cy) * z * vz + vy - self.off[1]) * SS)

    def PP(self, pts):
        return [self.P(x, y) for x, y in pts]

    def L(self, v):
        return v * self.cam[2] * self.view[0] * SS

    def sub(self, x0, y0, x1, y1):
        """A child canvas covering the world rectangle (for clipping)."""
        a, b = self.P(x0, y0), self.P(x1, y1)
        sx0, sy0 = a[0] / SS + self.off[0], a[1] / SS + self.off[1]
        sx1, sy1 = b[0] / SS + self.off[0], b[1] / SS + self.off[1]
        c = Cv(cam=self.cam, size=(max(1, int(sx1 - sx0) + 2), max(1, int(sy1 - sy0) + 2)), off=(int(sx0), int(sy0)),
               view=self.view)
        return c

    def composite(self, child, mask_pts=None, alpha=1.0):
        im = child.im
        if mask_pts is not None:
            m = Image.new("L", im.size, 0)
            for poly in (mask_pts if isinstance(mask_pts[0][0], (list, tuple)) else [mask_pts]):
                ImageDraw.Draw(m).polygon(child.PP(poly), fill=255)
            a = Image.fromarray((np.asarray(im.getchannel("A"), np.uint16) * np.asarray(m, np.uint16) // 255
                                 ).astype(np.uint8))
            im = im.copy()
            im.putalpha(a)
        if alpha < 1:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
        dx = int((child.off[0] - self.off[0]) * SS)
        dy = int((child.off[1] - self.off[1]) * SS)
        self._paste_clip(im, dx, dy)

    def _paste_clip(self, img, x0, y0):
        sx0, sy0 = max(0, -x0), max(0, -y0)
        dx0, dy0 = max(0, x0), max(0, y0)
        w = min(img.width - sx0, self.im.width - dx0)
        h = min(img.height - sy0, self.im.height - dy0)
        if w > 0 and h > 0:
            self.im.alpha_composite(img.crop((sx0, sy0, sx0 + w, sy0 + h)), (dx0, dy0))

    # translucent drawing: render on a small layer and alpha-composite (PIL overwrites RGBA otherwise)
    @staticmethod
    def _translucent(col):
        return col is not None and len(col) == 4 and col[3] < 255

    def _blit(self, pp, pad, draw_fn):
        xs = [p[0] for p in pp]
        ys = [p[1] for p in pp]
        x0, y0 = int(max(0, min(xs) - pad)), int(max(0, min(ys) - pad))
        x1, y1 = int(min(self.im.width, max(xs) + pad + 1)), int(min(self.im.height, max(ys) + pad + 1))
        if x1 <= x0 or y1 <= y0:
            return
        lay = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
        draw_fn(ImageDraw.Draw(lay), [(x - x0, y - y0) for x, y in pp])
        self.im.alpha_composite(lay, (x0, y0))

    # primitives
    def poly(self, pts, fill=None, ol=INK, w=5.0):
        pp = self.PP(pts)
        if len(pp) < 3:
            return
        lw = max(1, int(round(self.L(w))))
        if fill is not None:
            if self._translucent(fill):
                self._blit(pp, 2, lambda d, q: d.polygon(q, fill=fill))
            else:
                self.d.polygon(pp, fill=fill)
        if ol is not None and w > 0:
            if self._translucent(ol):
                self._blit(pp, lw, lambda d, q: d.line(q + [q[0]], fill=ol, width=lw, joint="curve"))
            else:
                self.d.line(pp + [pp[0]], fill=ol, width=lw, joint="curve")

    def ellipse(self, cx, cy, rx, ry, fill=None, ol=INK, w=5.0, rot=0.0):
        self.poly(ell_pts(cx, cy, rx, ry, rot, n=max(24, int(self.L(max(rx, ry)) / 4))), fill, ol, w)

    def line(self, pts, col=INK, w=5.0, caps=True):
        pp = self.PP(pts)
        lw = max(1, int(round(self.L(w))))
        if self._translucent(col):
            self._blit(pp, lw, lambda d, q: d.line(q, fill=col, width=lw, joint="curve"))
            return
        self.d.line(pp, fill=col, width=lw, joint="curve")
        if caps and lw > 2:
            r = lw / 2
            for x, y in (pp[0], pp[-1]):
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    def rect(self, x0, y0, x1, y1, fill=None, ol=INK, w=5.0, r=0.0):
        if r <= 0:
            self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, ol, w)
            return
        a, b = self.P(x0, y0), self.P(x1, y1)
        lw = max(1, int(round(self.L(w)))) if ol is not None and w > 0 else 0
        if self._translucent(fill) or self._translucent(ol):
            self._blit([a, b], lw + 2, lambda d, q: d.rounded_rectangle([q[0][0], q[0][1], q[1][0], q[1][1]],
                                                                        radius=self.L(r), fill=fill, outline=ol,
                                                                        width=lw))
            return
        self.d.rounded_rectangle([a[0], a[1], b[0], b[1]], radius=self.L(r), fill=fill, outline=ol, width=lw)

    def dot(self, x, y, r, fill):
        a = self.P(x, y)
        rr = self.L(r)
        if self._translucent(fill):
            self._blit([(a[0] - rr, a[1] - rr), (a[0] + rr, a[1] + rr)], 1,
                       lambda d, q: d.ellipse([q[0][0], q[0][1], q[1][0], q[1][1]], fill=fill))
            return
        self.d.ellipse([a[0] - rr, a[1] - rr, a[0] + rr, a[1] + rr], fill=fill)

    def text(self, x, y, txt, size, fill=(255, 255, 255), anchor="mm", path=F_DJ, stroke=0, stroke_fill=INK):
        f = font(path, self.L(size))
        sw = int(self.L(stroke))
        if self._translucent(fill):
            p = self.P(x, y)
            bb = self.d.textbbox(p, txt, font=f, anchor=anchor, stroke_width=sw)
            self._blit([(bb[0], bb[1]), (bb[2], bb[3])], 2,
                       lambda d, q: d.text((p[0] - bb[0] + q[0][0], p[1] - bb[1] + q[0][1]), txt, font=f,
                                           fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke_fill))
            return
        self.d.text(self.P(x, y), txt, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke_fill)

    def paste(self, img, x, y, scale=1.0, alpha=1.0, rot=0.0):
        """img is drawn at SS resolution in world units * SS (i.e. sprite px = world px * SS)."""
        if alpha <= 0.01:
            return
        s = scale * self.cam[2] * self.view[0]
        if rot:
            img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
        if abs(s - 1) > 0.01:
            img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BILINEAR)
        if alpha < 0.999:
            img = img.copy()
            img.putalpha(img.getchannel("A").point(lambda v: int(v * alpha)))
        px, py = self.P(x, y)
        self._paste_clip(img, int(px - img.width / 2), int(py - img.height / 2))

    def finish(self):
        return self.im.resize((int(self.size[0]), int(self.size[1])), Image.LANCZOS)


@lru_cache(maxsize=64)
def glow(radius, color, power=2.0, alpha=1.0):
    """Soft radial glow sprite at SS resolution."""
    s = int(radius * 2 * SS)
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    r = np.sqrt((xx - s / 2) ** 2 + (yy - s / 2) ** 2) / (s / 2)
    a = np.clip(1 - r, 0, 1) ** power * alpha
    arr = np.zeros((s, s, 4), np.uint8)
    arr[..., :3] = color
    arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


@lru_cache(maxsize=8)
def beam(length, spread, color=(255, 226, 160), alpha=0.5):
    """Headlight cone pointing right, SS resolution."""
    w, h = int(length * SS), int(spread * SS)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = xx / w
    sp = 0.06 + 0.94 * u
    v = np.abs(yy - h / 2) / (h / 2)
    a = np.clip(1 - v / sp, 0, 1) ** 1.3 * (1 - u) ** 1.1 * alpha
    arr = np.zeros((h, w, 4), np.uint8)
    arr[..., :3] = color
    arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def text_w(txt, size, path=F_DJ):
    return font(path, size).getlength(txt)


def sepia(img, amt=1.0):
    from PIL import ImageOps
    g = ImageOps.grayscale(img.convert("RGB"))
    sp = ImageOps.colorize(g, (40, 26, 14), (250, 232, 196)).convert("RGBA")
    return Image.blend(img.convert("RGBA"), sp, amt)


def soft_blur(img, r):
    return img.filter(ImageFilter.GaussianBlur(r))
