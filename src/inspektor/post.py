"""Look of a cheap surveillance camera: lens distortion, soft picture, noise, compression, time stamp."""
import io, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H = 1080, 1920
F = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
U, Q = (xx - W / 2) / (H / 2), (yy - H / 2) / (H / 2)
R2 = U * U + Q * Q
K = (1 + .10 * R2) / 1.10                                  # barrel distortion


def look(im, t, mono=False, cam="CAM 04", clock=(3, 12, 41), seed=0):
    a = np.asarray(im.convert("RGB").resize((W, H), 3), np.float32)
    sx, sy = np.clip(U * K * H / 2 + W / 2, 0, W - 1.01), np.clip(Q * K * H / 2 + H / 2, 0, H - 1.01)
    a = a[sy.astype(int), sx.astype(int)]
    b = np.asarray(Image.fromarray(a.astype("u1")).filter(ImageFilter.GaussianBlur(22)), np.float32)
    a = a + .18 * np.maximum(b - 60, 0)                     # glow
    g = a @ np.array([.3, .59, .11], np.float32)
    a = g[..., None].repeat(3, 2) * (1 if mono else 0) + (0 if mono else 1) * (g[..., None] + .72 * (a - g[..., None]))
    if mono:
        a *= np.array([.97, 1.01, 1.0], np.float32)
    a = a * (1.08 - .42 * R2[..., None] ** 1.3) + 7
    rg = np.random.default_rng(seed)
    n = np.asarray(Image.fromarray(np.clip(rg.normal(128, 40, (H // 2, W // 2)), 0, 255).astype("u1")).resize((W, H), 2), np.float32) - 128
    a = a + n[..., None] * .17
    im = Image.fromarray(np.clip(a, 0, 255).astype("u1")).resize((720, 1280), 3)
    f = io.BytesIO()
    im.save(f, "JPEG", quality=42)
    im = Image.open(f).convert("RGB").resize((W, H), 3)
    d = ImageDraw.Draw(im)
    s = clock[0] * 3600 + clock[1] * 60 + clock[2] + int(t)
    o = dict(font=ImageFont.truetype(F, 34), fill=(236, 240, 236), stroke_width=3, stroke_fill=(20, 20, 20))
    d.text((48, 250), cam, **o)
    d.text((48, 294), f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}", **o)
    if t % 1 < .6:
        d.ellipse((W - 190, 262, W - 168, 284), fill=(225, 40, 34))
    d.text((W - 156, 250), "REC", **o)
    return im


if __name__ == "__main__":
    for m in (0, 1):
        look(Image.open(sys.argv[1]), .3, bool(m)).save(sys.argv[2] + f"{m}.jpg", quality=88)
