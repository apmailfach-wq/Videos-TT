"""Shots for 'Endstation Führerschein'. Every shot is fn(lt, dur, T) -> RGBA frame (1080x1920).

Look: cinematic 3D comic, dark tunnel, warm headlight, soft shaded sprites (toolkit from ../fuehrerschein/core.py).
All characters are invented; the car has no badge and no readable plate.
"""
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fuehrerschein"))
import core  # noqa: E402
from core import (BLUE, F_BLACK, F_BOLD, F_HAND, F_INTER, F_INTER_B, H, RED, TEAL, W, WHITE, YELLOW, capsule,
                  clamp01, draw_char, ease_back, ease_in, ease_io, ease_out, emoji, extrude_text, font, glitch,
                  glow_dot, gradient, lerp, mixc, paste_c, radial, sphere, text_img, zoom_frame)  # noqa: E402

CTX = {"mouth": lambda who, T: 0.0}
WARM = (255, 196, 110)
AMBER = (255, 150, 40)
SIGN_Y = 300


def M(who, T):
    return CTX["mouth"](who, T)


def blink(T, seed):
    return (T + seed * 0.37) % 3.3 < 0.11


# ------------------------------------------------------------------ characters (all invented)
core.CHAR.update({
    "fahrer": dict(shirt=(88, 94, 112), rim=WARM, hair=(74, 46, 28), skin=(236, 182, 150), beard=True, bald=False,
                   accent=WARM),
    "oma": dict(shirt=(128, 58, 150), rim=WARM, hair=(222, 222, 232), skin=(242, 198, 172), beard=False, bald=False,
                accent=(200, 120, 255)),
    "kontr": dict(shirt=(190, 36, 48), rim=WARM, hair=(36, 32, 30), skin=(226, 170, 136), beard=False, bald=False,
                  accent=RED),
    "p1": dict(shirt=(30, 140, 90), rim=WARM, hair=(30, 22, 18), skin=(200, 140, 105), beard=False, bald=False,
               accent=TEAL),
    "p2": dict(shirt=(220, 120, 30), rim=WARM, hair=(230, 190, 90), skin=(244, 200, 170), beard=False, bald=False,
               accent=YELLOW),
    "p3": dict(shirt=(40, 90, 190), rim=WARM, hair=(120, 60, 30), skin=(236, 186, 150), beard=True, bald=False,
               accent=BLUE),
    "p4": dict(shirt=(200, 60, 130), rim=WARM, hair=(20, 20, 24), skin=(150, 100, 72), beard=False, bald=False,
               accent=(255, 80, 180)),
})
core.CHAR["cop"]["rim"] = (110, 170, 255)
_orig_head = core.head_sprite.__wrapped__ if hasattr(core.head_sprite, "__wrapped__") else core.head_sprite
_orig_torso = core.torso_sprite.__wrapped__ if hasattr(core.torso_sprite, "__wrapped__") else core.torso_sprite


@lru_cache(maxsize=64)
def head_sprite(who, d=260, glasses=False, worried=False):
    if who not in ("fahrer", "oma", "kontr", "p1", "p2", "p3", "p4"):
        return _orig_head(who, d, glasses, worried)
    c = core.CHAR[who]
    pad = 40
    im = Image.new("RGBA", (d + pad * 2, d + pad * 2), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    cx, cy = pad + d / 2, pad + d / 2
    if who == "oma":  # bun behind the head
        bun = sphere(int(d * 0.42), c["hair"], c["rim"], 0.3)
        im.alpha_composite(bun, (int(cx - d * 0.21), pad - int(d * 0.22)))
    if who == "p2":  # long hair behind
        dr.rounded_rectangle([pad - 10, pad + d * 0.2, pad + d + 10, pad + d * 1.05], radius=int(d * 0.3),
                             fill=c["hair"])
    ear = sphere(int(d * 0.2), mixc(c["skin"], (200, 120, 100), 0.25), c["rim"], 0.1)
    im.alpha_composite(ear, (pad - int(d * 0.06), pad + int(d * 0.42)))
    im.alpha_composite(ear, (pad + d - int(d * 0.14), pad + int(d * 0.42)))
    im.alpha_composite(sphere(d, c["skin"], c["rim"], 0.25), (pad, pad))
    dr = ImageDraw.Draw(im)
    hair = c["hair"]
    if who == "fahrer":  # messy hair, tufts
        dr.chord([pad - 4, pad - 14, pad + d + 4, pad + d * 0.5], 180, 360, fill=hair)
        for k in range(6):
            x = pad + d * (0.12 + 0.15 * k)
            dr.polygon([(x - d * 0.08, pad + d * 0.08), (x + d * 0.02, pad - d * 0.14 - (k % 2) * d * 0.05),
                        (x + d * 0.1, pad + d * 0.08)], fill=hair)
    elif who == "oma":
        dr.chord([pad - 6, pad - 6, pad + d + 6, pad + d * 0.55], 180, 360, fill=hair)
        for k in range(5):
            x = pad + d * (0.1 + 0.2 * k)
            dr.ellipse([x - d * 0.09, pad + d * 0.08, x + d * 0.09, pad + d * 0.26], fill=mixc(hair, WHITE, 0.3))
    elif who == "kontr":
        dr.chord([pad - 2, pad - 4, pad + d + 2, pad + d * 0.5], 180, 360, fill=hair)
    elif who == "p1":
        dr.chord([pad - 8, pad - 30, pad + d + 8, pad + d * 0.5], 180, 360, fill=hair)
    elif who == "p2":
        dr.chord([pad - 6, pad - 10, pad + d + 6, pad + d * 0.6], 180, 360, fill=hair)
    elif who == "p3":
        dr.chord([pad, pad - 6, pad + d, pad + d * 0.45], 180, 360, fill=hair)
    elif who == "p4":
        for k in range(9):
            a = math.radians(180 + k * 22.5)
            x, y = cx + math.cos(a) * d * 0.46, cy - d * 0.1 + math.sin(a) * d * 0.46
            dr.ellipse([x - d * 0.13, y - d * 0.13, x + d * 0.13, y + d * 0.13], fill=hair)
    if c["beard"]:  # stubble
        rnd = random.Random(hash(who) & 0xFFFF)
        for _ in range(240):
            a = rnd.uniform(0.15, 0.85) * math.pi
            r = rnd.uniform(0.3, 0.48) * d
            x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
            if y > cy + d * 0.08:
                dr.point((x, y), fill=mixc(hair, (40, 30, 30), 0.4))
                dr.point((x + 1, y), fill=mixc(hair, (40, 30, 30), 0.4))
    ex, ey = d * 0.18, cy - d * 0.02
    for sx in (-1, 1):
        x = cx + sx * ex
        dr.ellipse([x - d * 0.075, ey - d * 0.09, x + d * 0.075, ey + d * 0.09], fill=WHITE)
        dr.ellipse([x - d * 0.03, ey - d * 0.045, x + d * 0.05, ey + d * 0.045], fill=(25, 25, 35))
        dr.ellipse([x + d * 0.013, ey - d * 0.04, x + d * 0.037, ey - d * 0.015], fill=WHITE)
        tilt = d * 0.05 * sx if worried else 0
        dr.line([(x - d * 0.08, ey - d * 0.14 - tilt), (x + d * 0.08, ey - d * 0.14 + tilt)],
                fill=mixc(hair, (30, 30, 30), 0.5), width=max(3, int(d * 0.03)))
    nose_c = mixc(c["skin"], (240, 90, 90), 0.55 if who == "fahrer" else 0.3)
    im.alpha_composite(sphere(int(d * (0.15 if who == "fahrer" else 0.12)), nose_c, None, 0.35),
                       (int(cx - d * 0.07), int(cy + d * 0.02)))
    if who == "fahrer":  # flushed cheeks
        for sx in (-1, 1):
            paste_c(im, glow_dot(int(d * 0.3), (255, 90, 90)), cx + sx * d * 0.27, cy + d * 0.15, alpha=0.45)
    if glasses or who == "oma":
        for sx in (-1, 1):
            x = cx + sx * ex
            dr.ellipse([x - d * 0.12, ey - d * 0.11, x + d * 0.12, ey + d * 0.11], outline=(150, 90, 200),
                       width=max(3, int(d * 0.025)))
        dr.line([(cx - d * 0.06, ey - d * 0.02), (cx + d * 0.06, ey - d * 0.02)], fill=(150, 90, 200),
                width=max(3, int(d * 0.025)))
    if who == "kontr":  # cap
        dr.chord([pad - 6, pad - 36, pad + d + 6, pad + d * 0.46], 180, 360, fill=(30, 34, 50))
        dr.rectangle([pad - 6, pad + d * 0.14, pad + d + 6, pad + d * 0.22], fill=(200, 40, 50))
        dr.chord([pad + d * 0.08, pad + d * 0.16, pad + d * 0.92, pad + d * 0.34], 0, 180, fill=(16, 18, 28))
    return im


@lru_cache(maxsize=32)
def torso_sprite(who, w=300, h=330):
    if who not in ("fahrer", "oma", "kontr", "p1", "p2", "p3", "p4"):
        return _orig_torso(who, w, h)
    c = core.CHAR[who]
    im = capsule(w, h, c["shirt"], c["rim"], radius=int(w * 0.38)).copy()
    d = ImageDraw.Draw(im)
    if who == "fahrer":
        d.line([(w * 0.42, h * 0.05), (w * 0.4, h * 0.32)], fill=(200, 200, 210), width=5)
        d.line([(w * 0.58, h * 0.05), (w * 0.6, h * 0.32)], fill=(200, 200, 210), width=5)
        d.rounded_rectangle([w * 0.3, h * 0.55, w * 0.7, h * 0.75], radius=12, outline=(70, 74, 90), width=5)
    elif who == "oma":
        d.polygon([(w * 0.25, 0), (w * 0.5, h * 0.42), (w * 0.75, 0)], fill=(230, 60, 70))  # scarf
        for k in range(3):
            d.ellipse([w * 0.47, h * (0.5 + 0.13 * k), w * 0.53, h * (0.56 + 0.13 * k)], fill=(255, 220, 120))
    elif who == "kontr":
        d.rectangle([w * 0.1, h * 0.2, w * 0.9, h * 0.3], fill=(255, 220, 60))
        d.text((w * 0.5, h * 0.25), "KONTROLLE", font=font(F_BOLD, 22), fill=(30, 20, 20), anchor="mm")
    return im


core.head_sprite = head_sprite
core.torso_sprite = torso_sprite


def person(frame, who, cx, cy, s, T, seed=0, **kw):
    spk = {"cop": "pol"}.get(who, who)
    draw_char(frame, who, cx, cy, s, mouth=M(spk, T), blink=blink(T, seed), **kw)


# ------------------------------------------------------------------ car (generic hatchback, side view, faces right)
CAR_W, CAR_H = 1000, 470
CABIN = [(140, 220), (190, 96), (600, 88), (765, 220)]
WIN_R = [(198, 212), (214, 110), (385, 106), (385, 212)]
WIN_F = [(405, 212), (405, 105), (592, 101), (722, 212)]
WHEELS = (285, 760)
WHEEL_Y, WHEEL_R = 380, 74
BODY_C = (52, 92, 160)


@lru_cache(maxsize=4)
def car_body(color=BODY_C):
    im = Image.new("RGBA", (CAR_W, CAR_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon(CABIN, fill=mixc(color, (0, 0, 0), 0.12))
    d.line([CABIN[1], CABIN[2]], fill=mixc(color, WHITE, 0.45), width=6)
    im.alpha_composite(capsule(930, 175, color, WARM, radius=62, spec=0.45), (35, 205))
    d = ImageDraw.Draw(im)
    for wx in WHEELS:  # wheel arches
        d.ellipse([wx - 96, WHEEL_Y - 96, wx + 96, WHEEL_Y + 96], fill=(12, 12, 18))
    d.rectangle([0, WHEEL_Y + 2, CAR_W, CAR_H], fill=(0, 0, 0, 0))
    d.line([(395, 220), (395, 360)], fill=mixc(color, (0, 0, 0), 0.4), width=4)
    d.line([(735, 222), (735, 330)], fill=mixc(color, (0, 0, 0), 0.4), width=4)
    for hx in (330, 660):
        d.rounded_rectangle([hx, 250, hx + 50, 262], radius=6, fill=mixc(color, WHITE, 0.5))
    d.rounded_rectangle([700, 150, 750, 190], radius=10, fill=mixc(color, (0, 0, 0), 0.2))  # mirror
    d.ellipse([925, 236, 975, 276], fill=(255, 245, 200))  # headlight
    d.rounded_rectangle([30, 236, 62, 282], radius=8, fill=(230, 30, 40))  # taillight
    d.rectangle([40, 330, 960, 344], fill=(24, 26, 34))  # sill/bumpers
    # cut windows out
    m = Image.new("L", im.size, 0)
    md = ImageDraw.Draw(m)
    md.polygon(WIN_R, fill=255)
    md.polygon(WIN_F, fill=255)
    a = ImageChops.subtract(im.getchannel("A"), m)
    im.putalpha(a)
    return im


@lru_cache(maxsize=2)
def win_mask():
    m = Image.new("L", (CAR_W, CAR_H), 0)
    md = ImageDraw.Draw(m)
    md.polygon(WIN_R, fill=255)
    md.polygon(WIN_F, fill=255)
    return m


@lru_cache(maxsize=16)
def wheel(flat=False, ang_q=0):
    r = WHEEL_R
    im = Image.new("RGBA", (r * 2 + 20, r * 2 + 20), (0, 0, 0, 0))
    tire = sphere(r * 2, (26, 26, 30), WARM, 0.15)
    hub = sphere(int(r * 1.05), (190, 195, 205), WARM, 0.6).copy()
    hd = ImageDraw.Draw(hub)
    hc = hub.width / 2
    for k in range(5):
        a = math.radians(ang_q + k * 72)
        hd.line([(hc, hc), (hc + math.cos(a) * hc * 0.85, hc + math.sin(a) * hc * 0.85)], fill=(90, 95, 110),
                width=6)
    im.alpha_composite(tire, (10, 10))
    paste_c(im, hub, im.width / 2, im.height / 2)
    if flat:
        im = im.resize((int(im.width * 1.22), int(im.height * 0.72)), Image.BICUBIC)
    return im


def draw_car(frame, x, y, s=1.0, T=0.0, occ=(), spin=0.0, flat=0.0, sag=0.0, bounce=0.0, tilt=0.0, beam=1.0,
             door=0.0, tree=0.0, interior_dim=1.0, tail_open=0.0):
    """x = car centre, y = ground line. occ: list of (who, rel_x, rel_y, scale, seed) drawn behind the glass."""
    lay = Image.new("RGBA", (CAR_W + 400, CAR_H + 260), (0, 0, 0, 0))
    ox, oy = 0, 200  # offset of car coords in layer (room for tree on the roof / beam in front)
    ld = ImageDraw.Draw(lay)
    body_dy = sag * 40 + flat * 26
    # glass + people
    inner = Image.new("RGBA", (CAR_W, CAR_H), (0, 0, 0, 0))
    idr = ImageDraw.Draw(inner)
    idr.polygon(WIN_R, fill=(28, 26, 34, 255))
    idr.polygon(WIN_F, fill=(28, 26, 34, 255))
    for who, rx, ry, sc, seed in occ:
        person(inner, who, rx, ry, sc, T, seed=seed)
    gl = Image.new("RGBA", (CAR_W, CAR_H), (120, 160, 220, 50))
    inner.alpha_composite(gl)
    inner.putalpha(ImageChops.multiply(inner.getchannel("A"), win_mask()))
    # window reflection streak
    rd = ImageDraw.Draw(inner)
    rd.polygon([(430, 200), (470, 112), (500, 112), (460, 200)], fill=(255, 255, 255, 26))
    body = car_body()
    if door > 0:  # open front door: dark interior visible in front window, panel swung toward camera
        car = Image.new("RGBA", body.size, (0, 0, 0, 0))
        car.alpha_composite(inner)
        car.alpha_composite(body)
        cd = ImageDraw.Draw(car)
        cd.polygon([(395, 215), (735, 215), (735, 345), (395, 345)], fill=(22, 20, 26, 255))
        pw = 330 * door
        car2 = car
    else:
        car2 = Image.new("RGBA", body.size, (0, 0, 0, 0))
        car2.alpha_composite(inner)
        car2.alpha_composite(body)
    if tail_open > 0:
        cd = ImageDraw.Draw(car2)
        cd.polygon([(30, 222), (140, 222), (180, 110), (60 - 120 * tail_open, 110 - 60 * tail_open)],
                   fill=mixc(BODY_C, (0, 0, 0), 0.25))
    if tree > 0:  # christmas tree sticking out of the rear window and over the roof
        t = Image.new("RGBA", (360, 260), (0, 0, 0, 0))
        td = ImageDraw.Draw(t)
        for k in range(4):
            x0 = 20 + k * 70
            td.polygon([(x0, 230), (x0 + 120, 130 - k * 6), (x0 + 120, 250)], fill=mixc((20, 110, 50), (0, 0, 0),
                                                                                        k * 0.08))
        td.polygon([(300, 140), (350, 120), (330, 160)], fill=(255, 220, 60))
        for k in range(7):
            bx, by = 60 + k * 40, 200 - (k % 3) * 20
            td.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=[(255, 60, 60), YELLOW, (90, 160, 255)][k % 3])
        t = t.rotate(18, resample=Image.BICUBIC, expand=True)
        car3 = Image.new("RGBA", (CAR_W, CAR_H + 200), (0, 0, 0, 0))
        car3.alpha_composite(car2, (0, 200))
        paste_c(car3, t, 250, 200 + 70 - 30 * (1 - tree), alpha=clamp01(tree * 3))
        lay.alpha_composite(car3, (ox, oy - 200 + int(body_dy)))
    else:
        lay.alpha_composite(car2, (ox, oy + int(body_dy)))
    if door > 0:
        pw = 300 * door
        hx, top, bot = 735, oy + 215 + body_dy, oy + 345 + body_dy
        poly = [(hx, top), (hx + pw, top - 40 * door), (hx + pw, bot + 50 * door), (hx, bot)]
        ld.polygon(poly, fill=mixc(BODY_C, (0, 0, 0), 0.05), outline=mixc(BODY_C, WHITE, 0.4))
        ld.polygon([(hx + 6, top - 108), (hx + pw * 0.9, top - 150 * door), (hx + pw * 0.9, top - 40 * door),
                    (hx + 6, top)], outline=mixc(BODY_C, WHITE, 0.4), fill=(120, 160, 220, 60))
    for wx in WHEELS:
        wi = wheel(flat > 0.5, int(spin * 57.3 / 15) * 15 % 72)
        paste_c(lay, wi, ox + wx, oy + WHEEL_Y + (wi.height * 0.14 if flat > 0.5 else 0) + 4)
    if beam > 0:
        bm = beam_img()
        paste_c(lay, bm, ox + 950 + bm.width / 2 - 20, oy + 256 + body_dy, alpha=beam)
    if interior_dim < 1:
        pass
    if tilt:
        lay = lay.rotate(tilt, resample=Image.BICUBIC, center=(ox + CAR_W / 2, oy + WHEEL_Y))
    paste_c(frame, lay, x + (lay.width / 2 - (ox + CAR_W / 2)) * s,
            y - bounce + (lay.height / 2 - (oy + WHEEL_Y + WHEEL_R)) * s, s)


@lru_cache(maxsize=2)
def beam_img():
    w, h = 900, 520
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = xx / w
    spread = 0.05 + 0.9 * u
    v = np.abs(yy - h / 2) / (h / 2)
    a = np.clip(1 - v / spread, 0, 1) ** 1.5 * (1 - u) ** 1.2 * 0.55
    arr = np.zeros((h, w, 4), np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = 255, 214, 140
    arr[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


# ------------------------------------------------------------------ environments
@lru_cache(maxsize=None)
def tunnel_tile(tw=1080):
    im = gradient(tw, H, (26, 28, 38), (8, 8, 14))
    d = ImageDraw.Draw(im)
    for x in range(0, tw, 270):
        d.line([(x, 300), (x, 1380)], fill=(16, 16, 24), width=8)
    for y in (640, 662, 684):
        d.line([(0, y), (tw, y)], fill=(40, 38, 46), width=5)
    for x in range(135, tw, 540):
        paste_c(im, glow_dot(260, WARM), x, 520, alpha=0.8)
        d.rounded_rectangle([x - 40, 510, x + 40, 530], radius=8, fill=(255, 230, 170))
    d.rectangle([0, 0, tw, 300], fill=(12, 12, 18))
    d.chord([-200, -200, tw + 200, 420], 0, 180, fill=(18, 18, 26))
    # track bed
    d.rectangle([0, 1380, tw, H], fill=(14, 13, 16))
    for x in range(0, tw, 60):
        d.polygon([(x, 1468), (x + 36, 1468), (x + 50, 1540), (x + 4, 1540)], fill=(46, 38, 32))
    d.rectangle([0, 1452, tw, 1466], fill=(150, 150, 160))
    d.rectangle([0, 1520, tw, 1536], fill=(170, 170, 180))
    return im


def tunnel_bg(offset):
    tile = tunnel_tile()
    off = int(offset) % tile.width
    im = Image.new("RGBA", (W, H))
    im.paste(tile, (-off, 0))
    im.paste(tile, (tile.width - off, 0))
    return im


def speed_lines(frame, T, amt=1.0, seed=1):
    rnd = random.Random(int(T * 30) + seed * 1000)
    d = ImageDraw.Draw(frame)
    for _ in range(int(16 * amt)):
        y = rnd.uniform(320, 1400)
        x = rnd.uniform(-200, W)
        L = rnd.uniform(200, 600)
        d.line([(x, y), (x + L, y)], fill=(255, 230, 190, rnd.randint(30, 90)), width=rnd.randint(2, 5))


@lru_cache(maxsize=None)
def street_bg():
    im = gradient(W, H, (10, 12, 34), (34, 20, 40))
    d = ImageDraw.Draw(im)
    rnd = random.Random(4)
    for _ in range(90):
        x, y = rnd.uniform(0, W), rnd.uniform(0, 600)
        d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=(255, 255, 255, rnd.randint(60, 200)))
    x = -40
    while x < W:  # old-town houses with warm windows
        bw, bh = rnd.randint(160, 260), rnd.randint(450, 760)
        top = 1240 - bh
        col = rnd.choice([(40, 32, 52), (52, 36, 46), (34, 34, 56)])
        d.rectangle([x, top, x + bw, 1240], fill=col)
        d.polygon([(x - 10, top), (x + bw / 2, top - 120), (x + bw + 10, top)], fill=mixc(col, (0, 0, 0), 0.3))
        for wy in range(top + 50, 1200, 90):
            for wx in range(x + 26, x + bw - 40, 62):
                if rnd.random() < 0.45:
                    d.rectangle([wx, wy, wx + 30, wy + 44], fill=(255, 200, 110))
                else:
                    d.rectangle([wx, wy, wx + 30, wy + 44], fill=(26, 24, 36))
        x += bw + rnd.randint(0, 12)
    for lx in (120, 520):  # street lamps
        d.rectangle([lx - 6, 800, lx + 6, 1250], fill=(30, 30, 36))
        paste_c(im, glow_dot(420, WARM), lx + 40, 800, alpha=0.9)
        d.ellipse([lx + 20, 785, lx + 60, 815], fill=(255, 240, 200))
    # road with embedded tram tracks
    d.rectangle([0, 1240, W, H], fill=(28, 28, 34))
    d.rectangle([0, 1240, W, 1260], fill=(60, 58, 64))
    for yy in (1452, 1528):
        d.rectangle([0, yy, W, yy + 12], fill=(150, 150, 160))
    for x0 in range(0, W, 140):
        d.rectangle([x0, 1640, x0 + 80, 1652], fill=(200, 200, 200))
    # tunnel portal on the right
    d.rectangle([700, 880, W, 1546], fill=(90, 88, 96))
    d.rounded_rectangle([740, 960, W + 60, 1546], radius=60, fill=(4, 4, 8))
    d.rectangle([700, 880, W, 940], fill=(120, 118, 128))
    d.rounded_rectangle([820, 770, 900, 850], radius=14, fill=(255, 212, 0))
    d.text((860, 812), "U", font=font(F_BLACK, 62), fill=(20, 20, 30), anchor="mm")
    return im


@lru_cache(maxsize=None)
def platform_bg():
    im = gradient(W, H, (34, 40, 50), (16, 18, 24))
    d = ImageDraw.Draw(im)
    for y in range(340, 1180, 60):
        d.line([(0, y), (W, y)], fill=(44, 50, 60), width=2)
    for x in range(0, W, 90):
        d.line([(x, 340), (x, 1180)], fill=(44, 50, 60), width=2)
    d.rectangle([0, 230, W, 280], fill=(230, 232, 220))  # lamp strip
    paste_c(im, radial(1500, (255, 230, 180), 0.22), 540, 300)
    # station sign + departure display
    d.rounded_rectangle([90, 430, 990, 560], radius=18, fill=(245, 245, 240))
    d.rounded_rectangle([110, 450, 200, 540], radius=12, fill=(255, 212, 0))
    d.text((155, 497), "U", font=font(F_BLACK, 64), fill=(20, 20, 30), anchor="mm")
    d.text((240, 497), "Haltestelle", font=font(F_INTER, 66), fill=(20, 20, 30), anchor="lm")
    d.rounded_rectangle([150, 640, 930, 860], radius=14, fill=(10, 10, 16), outline=(70, 70, 80), width=6)
    d.text((190, 700), "Hauptbahnhof", font=font(F_INTER_B, 54), fill=(255, 180, 40), anchor="lm")
    d.text((190, 790), "Nächste Bahn: ???", font=font(F_INTER_B, 46), fill=(255, 180, 40), anchor="lm")
    # platform floor and edge
    d.rectangle([0, 1180, W, 1430], fill=(70, 70, 78))
    d.rectangle([0, 1395, W, 1418], fill=(240, 200, 40))
    d.rectangle([0, 1430, W, H], fill=(10, 10, 14))
    for yy in (1478, 1530):
        d.rectangle([0, yy, W, yy + 12], fill=(140, 140, 150))
    return im


@lru_cache(maxsize=None)
def interior_bg():
    im = gradient(W, H, (36, 24, 20), (10, 8, 10))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([-60, 200, 540, 1000], radius=80, fill=(12, 12, 18), outline=(60, 50, 50), width=26)
    d.rounded_rectangle([560, 200, 1160, 1000], radius=80, fill=(12, 12, 18), outline=(60, 50, 50), width=26)
    return im


def window_lamps(frame, T, speed=900, boxes=((-34, 226, 514, 974), (586, 226, 1134, 974))):
    """Tunnel lamps streaking past the side windows."""
    d = ImageDraw.Draw(frame)
    for (x0, y0, x1, y1) in boxes:
        for k in range(3):
            x = x1 - ((T * speed + k * 420) % 1200)
            if x0 - 300 < x < x1 + 50:
                xa, xb = max(x0, x), min(x1, x + 260)
                if xb > xa:
                    d.rectangle([xa, 520, xb, 540], fill=(255, 220, 160, 200))


def seat(frame, cx, cy, s=1.0):
    paste_c(frame, capsule(int(380 * s), int(640 * s), (44, 40, 46), WARM, radius=int(150 * s), spec=0.1), cx, cy)


def stamp(frame, text, cx, cy, p, col=RED, size=96, rot=-8, fill_bg=None):
    if p <= 0:
        return
    im = text_img(text, size, col, F_BLACK, max_w=900)
    bw, bh = im.width + 30, im.height + 10
    card = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle([6, 6, bw - 6, bh - 6], radius=20, fill=fill_bg or (0, 0, 0, 0), outline=col, width=10)
    card.alpha_composite(im, (15, 5))
    sc = lerp(2.2, 1.0, ease_out(clamp01(p / 0.22)))
    paste_c(frame, card, cx, cy, sc, alpha=clamp01(p / 0.12), rot=rot)


def badge(frame, text, cx, cy, p, bg=YELLOW, fg=(15, 15, 20), size=46):
    if p <= 0:
        return
    f = font(F_INTER, size)
    tw = f.getlength(text)
    im = Image.new("RGBA", (int(tw + 70), int(size * 1.9)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=im.height // 2, fill=bg)
    d.text((im.width / 2, im.height / 2), text, font=f, fill=fg, anchor="mm")
    paste_c(frame, im, cx, cy, lerp(0.6, 1.0, ease_back(clamp01(p / 0.25))), alpha=clamp01(p / 0.1))


def corner_tag(frame, text, col):
    f = font(F_INTER, 30)
    tw = f.getlength(text)
    im = Image.new("RGBA", (int(tw + 64), 54), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, 53], radius=27, fill=(0, 0, 0, 150), outline=col, width=3)
    d.ellipse([16, 19, 32, 35], fill=col)
    d.text((42, 27), text, font=f, fill=WHITE, anchor="lm")
    frame.alpha_composite(im, (W - im.width - 40, 150))


# ------------------------------------------------------------------ navi
def uturn_icon(size, col=TEAL):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = int(size * 0.12)
    d.arc([size * 0.2, size * 0.12, size * 0.8, size * 0.62], 180, 360, fill=col, width=lw)
    d.line([(size * 0.2 + lw / 2, size * 0.37), (size * 0.2 + lw / 2, size * 0.9)], fill=col, width=lw)
    d.line([(size * 0.8 - lw / 2, size * 0.37), (size * 0.8 - lw / 2, size * 0.62)], fill=col, width=lw)
    d.polygon([(size * 0.6, size * 0.6), (size * 0.98, size * 0.6), (size * 0.8 - lw / 2, size * 0.88)], fill=col)
    return im


def navi_panel(text, w=560, typed=1.0, alert=0.0):
    h = int(w * 0.42)
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    g = Image.new("RGBA", im.size, TEAL + (0,))
    gm = Image.new("L", im.size, 0)
    ImageDraw.Draw(gm).rounded_rectangle([20, 20, w + 20, h + 20], radius=34, fill=180)
    g.putalpha(gm.filter(ImageFilter.GaussianBlur(14)))
    im.alpha_composite(g)
    d = ImageDraw.Draw(im)
    col = mixc(TEAL, RED, alert)
    d.rounded_rectangle([20, 20, w + 20, h + 20], radius=34, fill=(8, 14, 22, 240), outline=col, width=5)
    ic = uturn_icon(int(h * 0.7), col)
    im.alpha_composite(ic, (40, 20 + (h - ic.height) // 2))
    n = int(len(text) * typed)
    if n > 0 and text[:n].strip():
        tx = text_img(text[:n], int(h * 0.22), WHITE, F_INTER, max_w=w - ic.width - 60, align_center=False)
        im.alpha_composite(tx, (40 + ic.width, 20 + (h - tx.height) // 2))
    return im


# ------------------------------------------------------------------ S1: tunnel rush (front view)
def shot_tunnel_rush(lt, dur, T, title=True, navi=True):
    f = gradient(W, H, (6, 6, 10), (14, 10, 10))
    d = ImageDraw.Draw(f)
    vx, vy = 540, 820
    # rails converge to vanishing point
    for side in (-1, 1):
        d.polygon([(vx + side * 8, vy), (vx + side * 14, vy), (vx + side * 420, H), (vx + side * 360, H)],
                  fill=(120, 120, 130))
    for k in range(14):  # rings rushing toward camera
        z = ((k - lt * 3.2) % 14) / 14
        z = 0.02 + z
        sc = 0.06 / z
        if sc > 3.2:
            continue
        rw, rh = 760 * sc, 900 * sc
        a = int(clamp01(1.6 - sc * 0.4) * 255 * clamp01(sc * 2))
        d.rounded_rectangle([vx - rw / 2, vy - rh * 0.55, vx + rw / 2, vy + rh * 0.45], radius=int(rw * 0.45),
                            outline=(70, 64, 70, a), width=max(2, int(18 * sc)))
        for sx in (-1, 1):  # wall lamps
            lx, ly = vx + sx * rw * 0.46, vy - rh * 0.15
            r = 14 * sc
            d.ellipse([lx - r, ly - r * 0.6, lx + r, ly + r * 0.6], fill=(255, 220, 150, a))
        sl = int(60 * sc)  # sleepers
        d.rectangle([vx - rw * 0.42, vy + rh * 0.42, vx + rw * 0.42, vy + rh * 0.42 + max(2, sl * 0.2)],
                    fill=(60, 48, 40, a))
    paste_c(f, glow_dot(700, WARM), vx, vy, alpha=0.35)
    # headlight cones from the bottom
    bm = beam_img().rotate(90 + 180, expand=True)
    for sx in (-1, 1):
        paste_c(f, bm.resize((int(bm.width * 1.4), int(bm.height * 1.6))), vx + sx * 190, H - 600, alpha=0.9)
    shake = math.sin(lt * 60) * 6
    f = zoom_frame(f, 1.04, 540 + shake, 960 + shake * 0.5)
    if navi:
        p = clamp01((lt - 0.4) / 0.25)
        if p > 0:
            pn = navi_panel("Bitte wenden.", typed=clamp01((lt - 0.5) / 0.6), alert=0.5 + 0.5 * math.sin(lt * 9))
            paste_c(f, pn, 540, 1180, lerp(0.7, 1.0, ease_back(p)), alpha=p)
    if title:
        p = clamp01(lt / 0.2)
        t1 = text_img("DAS IST", 92, WHITE, F_BLACK, stroke=8)
        t2 = text_img("WIRKLICH PASSIERT", 92, YELLOW, F_BLACK, stroke=8)
        g = 1.0 if lt < 0.25 or (lt * 7) % 1 < 0.12 else 0.0
        t1, t2 = glitch(t1, lt, g, 1), glitch(t2, lt, g, 2)
        paste_c(f, t1, 540, 380, lerp(1.4, 1, ease_out(p)), alpha=p)
        paste_c(f, t2, 540, 490, lerp(1.4, 1, ease_out(p)), alpha=p)
    return f


# ------------------------------------------------------------------ S2: onto the tracks (street, side view)
def shot_street(lt, dur, T, t_direkt=4.8):
    f = street_bg().copy()
    # car: drives in, bumps onto the tracks, rolls toward the portal
    x = lerp(-420, 470, ease_io(clamp01(lt / (t_direkt + 0.2))))
    x += max(0, lt - t_direkt - 0.2) * 520
    bump = max(0, math.sin(clamp01((lt - 1.6) / 0.4) * math.pi)) * 26 if 1.6 < lt < 2.0 else 0
    tilt = math.sin(clamp01((lt - 1.6) / 0.5) * math.pi) * -3 if 1.6 < lt < 2.1 else 0
    occ = (("fahrer", 520, 250, 0.36, 1),)
    draw_car(f, x, 1546, 0.62, T, occ, spin=lt * 8, bounce=bump, tilt=tilt)
    # darkness swallows the car inside the portal
    m = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(m)
    for k in range(40):
        xx = 760 + k * 8
        md.rectangle([xx, 962, xx + 8, 1546], fill=(4, 4, 8, int(clamp01(k / 18) * 255)))
    f.alpha_composite(m)
    # camera pushes into the portal on "Direkt"
    z = 1 + 0.9 * ease_in(clamp01((lt - t_direkt) / max(0.3, dur - t_direkt)))
    f = zoom_frame(f, z, 900, 1250)
    badge(f, "Stuttgart, Olgaeck · kurz vor 2 Uhr", 540, 1760, lt - 0.1, size=40)
    p = clamp01((lt - 0.15) / 0.3)
    if p > 0:
        dt = extrude_text("19.12.2026", 104, WHITE, (140, 90, 30), depth=10)
        paste_c(f, dt, 540, SIGN_Y + 30, lerp(0.6, 1, ease_back(p)), alpha=p)
        paste_c(f, text_img("STUTTGART", 60, YELLOW, F_BLACK, stroke=6), 540, SIGN_Y - 80, alpha=p)
    corner_tag(f, "ECHTER FALL", RED)
    return f


# ------------------------------------------------------------------ S3: past the stops, tyres burst
STOPS = ["Haltestelle", "Haltestelle", "Haltestelle", "Hauptbahnhof"]


@lru_cache(maxsize=8)
def stop_sign(name, blur):
    im = Image.new("RGBA", (620, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 619, 149], radius=18, fill=(245, 245, 240))
    d.rounded_rectangle([18, 18, 132, 132], radius=14, fill=(255, 212, 0))
    d.text((75, 77), "U", font=font(F_BLACK, 76), fill=(20, 20, 30), anchor="mm")
    d.text((160, 77), name, font=font(F_INTER, 62), fill=(20, 20, 30), anchor="lm")
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    return im


def shot_stops(lt, dur, T, t_bis=3.0, t_platt=4.6, t_pol=5.3):
    slow = clamp01((lt - t_platt) / 0.8)
    speed = 2600 * (1 - ease_out(slow))
    off = lt * 2600 if lt < t_platt else t_platt * 2600 + (lt - t_platt) * 2600 * (1 - ease_out(slow) * 0.5)
    f = tunnel_bg(off)
    # passing stop signs (blurred until the last)
    n_signs = len(STOPS)
    for k, name in enumerate(STOPS):
        ts = 0.3 + k * (t_platt - 0.9) / (n_signs - 1)
        x = W + 400 - (lt - ts) * 2600 if k < n_signs - 1 else lerp(W + 400, 640, ease_out(clamp01((lt - ts) / 0.6)))
        if k == n_signs - 1 and lt > ts + 0.6:
            x = 640 - (off - (ts + 0.6) * 2600) * 0.0
        if -400 < x < W + 400:
            paste_c(f, stop_sign(name, 7 if k < n_signs - 1 else 0), x, 420)
    if speed > 300:
        speed_lines(f, T, speed / 2600)
    flat = 1.0 if lt > t_platt else 0.0
    shake = (math.sin(lt * 50) * 6 if flat else math.sin(lt * 31) * 2)
    occ = (("fahrer", 520, 250, 0.36, 1),)
    draw_car(f, 470 + shake, 1546, 0.95, T, occ, spin=off / 80, flat=flat, bounce=abs(shake) * 0.5,
             tilt=-1.5 if flat else 0)
    if t_platt <= lt < t_platt + 0.5:  # comic burst
        p = (lt - t_platt) / 0.5
        burst = Image.new("RGBA", (520, 520), (0, 0, 0, 0))
        bd = ImageDraw.Draw(burst)
        pts = []
        for k in range(24):
            r = 250 if k % 2 == 0 else 150
            a = k * math.pi / 12
            pts.append((260 + math.cos(a) * r, 260 + math.sin(a) * r))
        bd.polygon(pts, fill=YELLOW, outline=(20, 20, 20), width=8)
        bd.text((260, 260), "PENG!", font=font(F_BLACK, 96), fill=RED, anchor="mm", stroke_width=6,
                stroke_fill=(20, 20, 20))
        paste_c(f, burst, 760, 1240, lerp(0.4, 1.0, ease_back(clamp01(p * 3))), alpha=1 - ease_in(p))
    if lt > t_pol:  # police suspicion
        p = lt - t_pol
        paste_c(f, glow_dot(1600, BLUE), 0 if (lt * 3) % 1 < 0.5 else W, 900, alpha=0.5)
        stamp(f, "POLIZEI VERMUTET: ALKOHOL", 540, 860, p, col=YELLOW, size=64, rot=-4, fill_bg=(0, 0, 0, 170))
        badge(f, "Keine Verletzten · keine Bahn unterwegs", 540, 1000, p - 0.9, bg=WHITE, size=36)
    corner_tag(f, "ECHTER FALL", RED)
    return f


# ------------------------------------------------------------------ S4: freeze + "frei erfunden"
_FREEZE = {}


def shot_freeze(lt, dur, T, src=None):
    key = "f"
    if key not in _FREEZE:
        _FREEZE[key] = src() if src else Image.new("RGBA", (W, H), (20, 20, 20, 255))
    base = _FREEZE[key]
    g = ImageOps.grayscale(base.convert("RGB"))
    sep = ImageOps.colorize(g, (20, 14, 10), (240, 220, 180)).convert("RGBA")
    p = clamp01(lt / 0.15)
    f = Image.blend(base, sep, p)
    f = zoom_frame(f, 1 + 0.03 * lt)
    d = ImageDraw.Draw(f)
    rnd = random.Random(int(T * 30))
    for _ in range(5):  # film scratches
        x = rnd.uniform(0, W)
        d.line([(x, 0), (x + rnd.uniform(-20, 20), H)], fill=(255, 255, 255, rnd.randint(40, 120)), width=2)
    for _ in range(300):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        d.point((x, y), fill=(255, 255, 255, 90))
    stamp(f, "AB HIER", 540, 760, lt - 0.12, col=WHITE, size=110, rot=-7, fill_bg=(200, 30, 40, 235))
    stamp(f, "FREI ERFUNDEN", 540, 930, lt - 0.3, col=WHITE, size=110, rot=-7, fill_bg=(200, 30, 40, 235))
    return f


# ------------------------------------------------------------------ platform scenes
WAITERS = [("p1", 150, 0.62, 2), ("p3", 300, 0.66, 3), ("p2", 830, 0.62, 4), ("p4", 980, 0.6, 5)]


def platform_people(f, T, show_tree=True, skip=()):
    for who, x, s, seed in WAITERS:
        if who in skip:
            continue
        person(f, who, x, 1010, s, T, seed=seed, legs=True)
    if show_tree:
        tr = Image.new("RGBA", (280, 420), (0, 0, 0, 0))
        td = ImageDraw.Draw(tr)
        for k in range(4):
            y0 = 60 + k * 80
            td.polygon([(140, y0 - 60), (30 - k * 10, y0 + 90), (250 + k * 10, y0 + 90)], fill=(24, 120, 56))
        td.rectangle([125, 380, 155, 420], fill=(90, 60, 30))
        td.polygon([(140, 0), (155, 30), (125, 30)], fill=YELLOW)
        paste_c(f, tr, 980, 1180)


def shot_platform_wait(lt, dur, T):
    f = platform_bg().copy()
    platform_people(f, T)
    # Oma, impatient, checks her watch
    look = (lt % 1.6) < 0.6
    person(f, "oma", 560, 960, 0.85, T, seed=0, legs=True, arm_l=15, arm_r=-95 if look else -15, worried=True)
    if look:
        paste_c(f, emoji("⌚", 70), 560 + 150, 1020)
    # headlights approaching at the end
    a = clamp01((lt - (dur - 0.9)) / 0.9)
    if a > 0:
        paste_c(f, glow_dot(1400, WARM), -100 + a * 300, 1500, alpha=a)
    f = zoom_frame(f, 1.06 - 0.04 * lt / max(dur, 0.1))
    corner_tag(f, "FIKTION", YELLOW)
    return f


def occ_front(T, who="fahrer"):
    return ((who, 560, 252, 0.36, 1),)


def shot_car_arrive(lt, dur, T, t_door=0.3):
    f = platform_bg().copy()
    platform_people(f, T, skip=("p2",))
    stop = ease_out(clamp01(lt / 0.5))
    x = lerp(-500, 470, stop)
    draw_car(f, x, 1540, 0.88, T, occ_front(T), spin=stop * 10, door=ease_back(clamp01((lt - t_door) / 0.3)),
             tilt=math.sin(clamp01((lt - 0.45) / 0.4) * math.pi) * 1.5)
    if lt > t_door - 0.1:
        person(f, "oma", 930, 1080, 0.85, T, seed=0, legs=True, arm_l=-60, arm_r=-15)
    corner_tag(f, "FIKTION", YELLOW)
    return f


def shot_close(who, bg="platform", s=1.55, x=540, y=1050, arm_l=15, arm_r=-15, worried=False, extra=None,
               zoom=0.05, sweat=False):
    def fn(lt, dur, T):
        if bg == "platform":
            f = zoom_frame(platform_bg(), 1.6, 540, 900).copy()
            f = f.filter(ImageFilter.GaussianBlur(5)).convert("RGBA")
        else:
            f = interior_bg().copy()
            window_lamps(f, T, 300)
            seat(f, x, y + 260, s * 0.9)
        person(f, who, x, y, s, T, seed=3, arm_l=arm_l, arm_r=arm_r, worried=worried)
        if sweat:
            for k in range(3):
                ph = (lt * 0.8 + k * 0.33) % 1
                paste_c(f, emoji("💧", 60), x + 150 + k * 20, y - 260 + ph * 220, alpha=1 - ph)
        if extra:
            extra(f, lt, dur, T)
        f = zoom_frame(f, 1 + zoom * lt, x, y - 150)
        corner_tag(f, "FIKTION", YELLOW)
        return f
    return fn


def shot_slide_over(lt, dur, T):
    f = platform_bg().copy()
    platform_people(f, T, skip=("p2",))
    p = ease_io(clamp01(lt / 0.6))
    occ = (("fahrer", lerp(560, 300, p), 252, 0.36, 1), ("oma", lerp(780, 560, p), 252, 0.36, 0))
    draw_car(f, 470, 1540, 0.88, T, occ, door=1 - ease_io(clamp01((lt - 0.5) / 0.3)))
    corner_tag(f, "FIKTION", YELLOW)
    return f


CROWD = [("p1", 230, 250, 0.32, 2), ("p3", 330, 245, 0.33, 3), ("p4", 440, 250, 0.32, 5), ("p2", 260, 270, 0.3, 4),
         ("p1", 650, 260, 0.3, 6), ("p3", 370, 280, 0.3, 7), ("p4", 690, 280, 0.3, 8), ("p2", 470, 285, 0.3, 9)]


def shot_squeeze(lt, dur, T, t_slam=3.0, hop_dt=0.32):
    f = platform_bg().copy()
    n = min(len(CROWD), int(lt / hop_dt))
    left = [w for w in WAITERS if w[0] not in ("p2",)]
    for i, (who, x, s, seed) in enumerate(left):  # waiters vanish as they hop in
        if i * 3 >= n:
            person(f, who, x, 1010, s, T, seed=seed, legs=True)
    occ = [("fahrer", 300, 252, 0.36, 1), ("oma", 560, 252, 0.36, 0)] + list(CROWD[:n])
    # someone hopping in right now
    hop = (lt % hop_dt) / hop_dt
    sag = clamp01(n / len(CROWD)) * 0.8
    slam = clamp01((lt - t_slam) / 0.15) if lt > t_slam else 0
    bounce = math.sin(hop * math.pi) * 10 if n < len(CROWD) else (math.sin((lt - t_slam) * 30) * 18 *
                                                                     math.exp(-(lt - t_slam) * 4) if slam else 0)
    tail = 0.0 if lt > t_slam else clamp01(lt / 0.4)
    draw_car(f, 500, 1540, 0.98, T, occ, sag=sag, bounce=bounce, tree=clamp01((lt - t_slam * 0.45) / 0.4),
             tail_open=tail)
    if n < len(CROWD):
        who = CROWD[n][0]
        hx = lerp(900, 520, hop)
        hy = 1100 - math.sin(hop * math.pi) * 260
        person(f, who, hx, hy, 0.5, T, seed=n, arm_l=150, arm_r=-150)
    badge(f, f"Sitzplätze: 5 · Fahrgäste: {min(10, 2 + n)}", 540, 940, 1.0, bg=WHITE, size=38)
    if slam:
        stamp(f, "KOFFERRAUM ZU!", 540, 820, lt - t_slam, col=YELLOW, size=70, rot=6, fill_bg=(0, 0, 0, 180))
    # PA speaker icon
    paste_c(f, emoji("📢", 90), 120, 330, alpha=0.95)
    corner_tag(f, "FIKTION", YELLOW)
    return f


# ------------------------------------------------------------------ S7: interior, ticket inspector
def shot_interior(lt, dur, T, t_kon1=0.2, t_fah2=1.4, t_kon2=2.6, t_quiet=3.8):
    f = interior_bg().copy()
    window_lamps(f, T, 800)
    # back row crammed + tree branches
    for i, (who, x) in enumerate([("p1", 170), ("p3", 340), ("p2", 740), ("p4", 910), ("p1", 260), ("p4", 820)]):
        person(f, who, x, 820 + (i // 4) * 40, 0.55, T, seed=i + 2)
    tr = Image.new("RGBA", (900, 300), (0, 0, 0, 0))
    td = ImageDraw.Draw(tr)
    for k in range(6):
        td.polygon([(k * 150, 300), (k * 150 + 80, 40 + (k % 2) * 40), (k * 150 + 170, 300)], fill=(24, 116, 52))
    for k in range(9):
        td.ellipse([50 + k * 95, 230 - (k % 3) * 40, 74 + k * 95, 254 - (k % 3) * 40],
                   fill=[(255, 60, 60), YELLOW, (90, 160, 255)][k % 3])
    paste_c(f, tr, 540, 380, rot=-6)
    # inspector rises between the seats
    rise = ease_back(clamp01((lt + 0.1) / 0.45))
    person(f, "kontr", 540, lerp(1500, 900, rise), 0.95, T, seed=9, arm_r=-110 if lt > t_kon1 else -15)
    if lt > t_kon1:
        paste_c(f, emoji("🎫", 90), 540 + 230, 820 - 20)
    # front seats: driver (left, now passenger seat) and Oma at the wheel
    seat(f, 260, 1450, 1.1)
    seat(f, 820, 1450, 1.1)
    quiet = lt > t_quiet
    turn = -12 if quiet else 0
    person(f, "fahrer", 260, 1260, 1.05, T, seed=1, worried=lt > t_fah2, tilt=turn * -0.5)
    person(f, "oma", 820, 1260, 1.05, T, seed=0, arm_l=40, arm_r=-40, tilt=8 if quiet else 0)
    wheel_img = Image.new("RGBA", (420, 420), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wheel_img)
    wd.ellipse([10, 10, 410, 410], outline=(30, 30, 36), width=44)
    wd.rectangle([190, 200, 230, 410], fill=(30, 30, 36))
    wd.ellipse([150, 150, 270, 270], fill=(40, 40, 48))
    paste_c(f, wheel_img, 820, 1600)
    if lt > t_kon2 - 0.05:  # "Führerschein?" -> card icon
        paste_c(f, emoji("🪪", 110), 540 + 230, 700, alpha=clamp01((lt - t_kon2) / 0.15))
    if quiet:  # long silence: push in on the driver, sweat
        q = lt - t_quiet
        for k in range(3):
            ph = (q * 0.9 + k * 0.33) % 1
            paste_c(f, emoji("💧", 64), 400 + k * 22, 1000 + ph * 200, alpha=1 - ph)
        paste_c(f, text_img("…", 160, WHITE, F_BLACK, stroke=8), 540, 560, alpha=clamp01(q / 0.3))
        f = zoom_frame(f, 1 + 0.55 * ease_io(clamp01(q / 1.6)), 300, 1120)
    corner_tag(f, "FIKTION", YELLOW)
    return f


# ------------------------------------------------------------------ S8: blue light, cop takes the licence
def shot_cop(lt, dur, T):
    f = tunnel_bg(300)
    on = (lt * 4) % 1 < 0.5
    paste_c(f, glow_dot(1500, BLUE), 980 if on else 100, 700, alpha=0.75)
    occ = [("fahrer", 300, 252, 0.36, 1), ("oma", 560, 252, 0.36, 0)] + list(CROWD)
    draw_car(f, 400, 1546, 0.9, T, occ, sag=0.8, flat=1.0, tree=1.0, beam=0.6)
    person(f, "cop", 920, 1100, 0.95, T, seed=4, legs=True, arm_l=-80 if lt > 0.35 else 15)
    # licence flies from the car into the cop's hand
    p = ease_io(clamp01((lt - 0.25) / 0.5))
    if p > 0:
        card = Image.new("RGBA", (180, 116), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle([0, 0, 179, 115], radius=14, fill=(250, 160, 190))
        cd.rectangle([14, 20, 64, 86], fill=(200, 120, 150))
        cd.rectangle([80, 30, 160, 42], fill=(180, 100, 130))
        cd.rectangle([80, 56, 150, 66], fill=(180, 100, 130))
        x = lerp(330, 760, p)
        y = lerp(1300, 1080, p) - math.sin(p * math.pi) * 200
        paste_c(f, card, x, y, 0.9, rot=p * 360 if p < 1 else 0)
    corner_tag(f, "FIKTION", YELLOW)
    return f


def _watch(f, lt, dur, T):
    p = ease_back(clamp01((lt - 0.2) / 0.3))
    if p <= 0:
        return
    wch = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(wch)
    d.ellipse([10, 10, 290, 290], fill=(250, 246, 236), outline=(200, 160, 60), width=16)
    for k in range(12):
        a = math.radians(k * 30)
        d.line([(150 + math.cos(a) * 110, 150 + math.sin(a) * 110), (150 + math.cos(a) * 125,
                                                                      150 + math.sin(a) * 125)], fill=(40, 40, 40),
               width=5)
    a_h = math.radians(-90 + 2 * 30 - 1)  # ~1:58
    a_m = math.radians(-90 + 58 * 6)
    d.line([(150, 150), (150 + math.cos(a_h) * 70, 150 + math.sin(a_h) * 70)], fill=(30, 30, 30), width=10)
    d.line([(150, 150), (150 + math.cos(a_m) * 105, 150 + math.sin(a_m) * 105)], fill=(30, 30, 30), width=6)
    paste_c(f, wch, 820, 1180, p * 0.9)


# ------------------------------------------------------------------ S9: tow truck
def shot_tow(lt, dur, T):
    f = tunnel_bg(0)
    on = (lt * 2.5) % 1 < 0.5
    paste_c(f, glow_dot(900, AMBER), 880, 760, alpha=0.8 if on else 0.3)
    # tow truck (right, facing left)
    d = ImageDraw.Draw(f)
    f.alpha_composite(capsule(520, 300, (240, 180, 20), WARM, radius=40, spec=0.4), (640, 1180))
    f.alpha_composite(capsule(300, 260, (230, 170, 20), WARM, radius=50, spec=0.4), (800, 960))
    d = ImageDraw.Draw(f)
    d.rounded_rectangle([830, 990, 1040, 1100], radius=24, fill=(30, 40, 60))
    d.rectangle([880, 930, 990, 960], fill=AMBER if on else (120, 70, 20))
    for wx in (740, 1000):
        paste_c(f, wheel(), wx, 1490, 1.05)
    lift = ease_io(clamp01((lt - 0.3) / 1.6))
    bx, by = 640, 1230 - 230 * lift
    d.line([(760, 1200), (bx - 40, by - 140)], fill=(60, 60, 70), width=26)  # boom
    d.line([(bx - 40, by - 140), (bx - 40, by)], fill=(30, 30, 30), width=6)  # cable
    d.arc([bx - 70, by - 20, bx - 10, by + 40], 0, 220, fill=(120, 120, 130), width=10)  # hook
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_car(lay, 230, 1546 - 200 * lift, 0.82, T, (), flat=1.0, tilt=-14 * lift, beam=0.0)
    f.alpha_composite(lay)
    # ENDSTATION station sign
    p = clamp01((lt - 0.15) / 0.3)
    if p > 0:
        sign = stop_sign("Endstation", 0)
        sign = sign.resize((int(sign.width * 1.35), int(sign.height * 1.35)), Image.LANCZOS)
        swing = math.sin(lt * 4) * 3 * math.exp(-lt)
        paste_c(f, sign, 540, SIGN_Y + 40, lerp(0.5, 1, ease_back(p)), alpha=p, rot=swing)
    badge(f, "Echt: Führerschein weg · Bergung bis ca. 8:15 Uhr", 540, 1800, lt - 1.2, bg=WHITE, size=34)
    return f


# ------------------------------------------------------------------ S10: black + navi
def shot_black_navi(lt, dur, T):
    f = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    p = clamp01((lt - 0.15) / 0.3)
    if p > 0:
        pn = navi_panel("Ich hab doch gesagt: Bitte wenden.", w=900, typed=clamp01((lt - 0.2) / 1.6),
                        alert=0.6 + 0.4 * math.sin(lt * 8) if lt > 1.8 else 0.0)
        paste_c(f, pn, 540, 900, lerp(0.8, 1.0, ease_back(p)), alpha=p)
    return f
