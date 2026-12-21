"""Scene backgrounds for 'Anruf aus 2050'. Each scene(t) returns a full 1080x1920 RGBA frame."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from common import *  # noqa: F401,F403

A = {}  # prebuilt assets


# ================================================================== shared pieces
def phone_img(w=520, h=1060, screen_on=1.0, accept_glow=0.0, pressed=0.0, caller=True):
    """Modern phone seen from the front, incoming call screen."""
    ss = 2
    W2, H2 = w * ss, h * ss
    im = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = 90 * ss
    d.rounded_rectangle((0, 0, W2 - 1, H2 - 1), r, fill=(18, 18, 22, 255))
    d.rounded_rectangle((3 * ss, 3 * ss, W2 - 3 * ss, H2 - 3 * ss), r - 3 * ss, outline=(200, 160, 90, 255), width=3 * ss)
    b = 18 * ss
    sx0, sy0, sx1, sy1 = b, b, W2 - b, H2 - b
    scr = vgradient(sx1 - sx0, sy1 - sy0, [(0, (10, 30, 40)), (0.55, (6, 14, 22)), (1, (20, 12, 4))])
    on = np.asarray(scr).astype(np.float32)
    on[..., :3] *= 0.15 + 0.85 * screen_on
    scr = Image.fromarray(on.astype(np.uint8), "RGBA")
    sm = rounded_mask(sx1 - sx0, sy1 - sy0, r - b)
    scr.putalpha(sm)
    im.alpha_composite(scr, (sx0, sy0))
    d = ImageDraw.Draw(im)
    # dynamic island
    d.rounded_rectangle((W2 / 2 - 60 * ss, sy0 + 22 * ss, W2 / 2 + 60 * ss, sy0 + 56 * ss), 17 * ss, fill=(0, 0, 0, 255))
    if screen_on > 0.05 and caller:
        a = int(255 * screen_on)
        # avatar
        acx, acy, ar = W2 / 2, sy0 + 300 * ss, 90 * ss
        for k in range(3):
            rr = ar + (14 + k * 16) * ss
            d.ellipse((acx - rr, acy - rr, acx + rr, acy + rr), outline=(0, 235, 220, int(a * (0.5 - k * 0.14))), width=3 * ss)
        d.ellipse((acx - ar, acy - ar, acx + ar, acy + ar), fill=(20, 40, 50, a))
        f = font(F_BLACK, 110 * ss)
        d.text((acx, acy + 6 * ss), "?", font=f, fill=(0, 235, 220, a), anchor="mm")
        d.text((W2 / 2, sy0 + 470 * ss), "Unbekannt", font=font(F_BOLD, 54 * ss), fill=(255, 255, 255, a), anchor="mm")
        d.text((W2 / 2, sy0 + 540 * ss), "· 2050 ·", font=font(F_UNB_B, 44 * ss), fill=GOLD + (a,), anchor="mm")
        d.text((W2 / 2, sy0 + 600 * ss), "eingehender Anruf …", font=font(F_SEMI, 28 * ss), fill=(160, 200, 205, a), anchor="mm")
        # buttons
        by = sy1 - 170 * ss
        br = 62 * ss
        d.ellipse((W2 * 0.27 - br, by - br, W2 * 0.27 + br, by + br), fill=(220, 50, 60, a))
        d.text((W2 * 0.27, by + br + 34 * ss), "Ablehnen", font=font(F_SEMI, 26 * ss), fill=(220, 220, 220, a), anchor="mm")
        gcol = mixc((40, 200, 110), (255, 215, 120), accept_glow)
        rr = br * (1 - 0.12 * pressed)
        d.ellipse((W2 * 0.73 - rr, by - rr, W2 * 0.73 + rr, by + rr), fill=gcol + (a,))
        d.text((W2 * 0.73, by + br + 34 * ss), "Annehmen", font=font(F_SEMI, 26 * ss), fill=(220, 220, 220, a), anchor="mm")
        # handset glyphs
        for bx, rot in ((W2 * 0.27, 135), (W2 * 0.73, 0)):
            g = Image.new("RGBA", (80 * ss, 80 * ss), (0, 0, 0, 0))
            gd = ImageDraw.Draw(g)
            gd.arc((10 * ss, 10 * ss, 70 * ss, 70 * ss), 200, 340, fill=(255, 255, 255, a), width=12 * ss)
            g = g.rotate(rot, resample=Image.BICUBIC)
            im.alpha_composite(g, (int(bx - 40 * ss), int(by - 34 * ss)))
    im = im.resize((w, h), Image.LANCZOS)
    return im


def table_bg():
    """Dark stone/wood table under a soft lamp."""
    base = vgradient(W, H, [(0, (6, 6, 9)), (0.5, (16, 13, 12)), (1, (6, 5, 6))])
    n = noise_field(W // 2, H // 2, 7, 6, 4)
    streak = noise_field(W // 8, H // 2, 9, 3, 3)
    streak = np.asarray(Image.fromarray((streak * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    nn = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    arr = np.asarray(base).astype(np.float32)
    tex = (nn * 0.5 + streak * 0.5)
    arr[..., :3] *= (0.75 + 0.5 * tex[..., None])
    lamp = radial_arr(W, H, W * 0.5, H * 0.42, 900, 1.6)
    arr[..., 0] += lamp * 46
    arr[..., 1] += lamp * 34
    arr[..., 2] += lamp * 20
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


# ================================================================== scene 1: phone on table
def s_phone(t):
    img = A["table"].copy()
    ring = t < 1.55
    shake = (math.sin(t * 95) * 7 + math.sin(t * 61) * 4) * (1 if ring and (t % 0.6) < 0.42 else 0)
    zoom_p = ease_io(seg(t, 0.25, 1.25))
    pressed = seg(t, 1.45, 1.6)
    acc = seg(t, 1.5, 1.75)
    ph = phone_img(520, 1060, screen_on=ease_out(seg(t, 0.0, 0.25)), accept_glow=acc, pressed=pressed)
    # glow of screen on the table
    gl = glow_sprite(1300, (0, 160, 170), 1.8)
    paste_c(img, gl, CX, 900, 1.0, 0.45 * ease_out(seg(t, 0, 0.3)))
    # shadow
    sh = blur(fill_mask(rounded_mask(540, 1080, 95), (0, 0, 0)), 30)
    paste_c(img, sh, CX + 30, 930, 1.0, 0.85)
    paste_c(img, ph, CX + shake, 900, 0.62, 1.0, rot=-6 + shake * 0.15)
    # vibration rings
    if ring:
        for k in range(2):
            ph_ = ((t * 1.6) + k * 0.5) % 1
            g = Image.new("RGBA", (900, 900))
            ImageDraw.Draw(g).rounded_rectangle((450 - 190 - ph_ * 160, 450 - 360 - ph_ * 160, 450 + 190 + ph_ * 160, 450 + 360 + ph_ * 160),
                                                 110, outline=(255, 200, 90, int(140 * (1 - ph_))), width=4)
            paste_c(img, g.rotate(-6, resample=Image.BICUBIC), CX, 900)
    # finger tapping 'Annehmen'
    fp = seg(t, 1.05, 1.5)
    if fp > 0:
        tx, ty = CX + 0.62 * (0.23 * 520) * math.cos(math.radians(6)) + 30, 900 + 0.62 * 340
        fx = lerp(tx + 260, tx, ease_out(fp))
        fy = lerp(ty + 520, ty + 40, ease_out(fp)) - 18 * pressed
        f = A["finger"]
        paste_c(img, f, fx + 60, fy + f.height / 2 - 40, 1.0, ease_out(fp * 2), rot=28)
    # zoom onto display
    z = lerp(1.04, 1.9, zoom_p) + 0.02 * t
    return cam(img, z, rot=lerp(0, 4, zoom_p), cx=CX + 20, cy=880)


def finger_img():
    w, h = 170, 620
    ss = 2
    im = Image.new("RGBA", (w * ss, h * ss))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20 * ss, 0, (w - 20) * ss, h * ss), 70 * ss, fill=(214, 160, 128, 255))
    d.rounded_rectangle((45 * ss, 18 * ss, (w - 45) * ss, 120 * ss), 40 * ss, fill=(236, 196, 172, 255))
    im = im.resize((w, h), Image.LANCZOS)
    arr = np.asarray(im).astype(np.float32)
    xx = np.linspace(-1, 1, w)[None, :]
    shade = 0.55 + 0.45 * np.cos(xx * 1.3)
    arr[..., :3] *= shade[..., None]
    arr[..., :3] += np.array([40, 20, 0]) * (np.clip(-xx, 0, 1)[..., None] ** 3)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    return im


# ================================================================== scene 2: 2050 from particles
def build_2050():
    fnt = font(F_UNB, 300)
    m = text_mask("2050", fnt, 10)
    mw, mh = m.size
    # LED dot matrix look
    dots = Image.new("L", m.size, 0)
    dd = ImageDraw.Draw(dots)
    step = 14
    for y in range(0, mh, step):
        for x in range(0, mw, step):
            dd.ellipse((x + 1, y + 1, x + step - 2, y + step - 2), fill=255)
    led = Image.fromarray((np.asarray(m).astype(np.float32) * np.asarray(dots) / 255 * 0.55
                           + np.asarray(m).astype(np.float32) * 0.45).astype(np.uint8))
    body = gradient_fill(led, [(0, GOLD_HI), (0.5, GOLD), (1, GOLD_LO)])
    pad = 80
    big = new(size=(mw + 2 * pad, mh + 2 * pad))
    big.alpha_composite(body, (pad, pad))
    A["2050"] = glowed(big, 26, 1.0, (255, 160, 50))
    # particle targets
    arr = np.asarray(m)
    ys, xs = np.nonzero(arr > 128)
    rng = np.random.default_rng(3)
    idx = rng.choice(len(xs), 1400, replace=False)
    A["2050_pts"] = np.stack([xs[idx] - mw / 2, ys[idx] - mh / 2], 1).astype(np.float32)
    ang = rng.random(1400) * math.tau
    rad = 500 + rng.random(1400) * 900
    A["2050_src"] = np.stack([np.cos(ang) * rad, np.sin(ang) * rad], 1).astype(np.float32)
    A["2050_del"] = rng.random(1400).astype(np.float32) * 0.35
    A["2050_size"] = (6 + rng.random(1400) * 14).astype(np.int32)


def s_2050(t):
    lt = t - 2.0
    img = vgradient(W, H, [(0, (4, 6, 10)), (0.5, (14, 10, 6)), (1, (3, 3, 6))])
    # board frame
    cy = 820
    bw, bh = 720, 380
    frame = Image.new("RGBA", (bw + 120, bh + 120))
    fd = ImageDraw.Draw(frame)
    fa = int(255 * ease_out(seg(lt, 0.3, 1.0)))
    fd.rounded_rectangle((60, 60, 60 + bw, 60 + bh), 40, fill=(10, 9, 8, int(fa * 0.85)), outline=GOLD + (fa,), width=4)
    fd.rounded_rectangle((76, 76, 44 + bw, 44 + bh), 30, outline=(255, 210, 120, int(fa * 0.35)), width=2)
    paste_c(img, glowed(frame, 20, 0.7, (255, 170, 60)), CX, cy)
    p = seg(lt, 0.0, 0.95)
    pts, src, dl, sz = A["2050_pts"], A["2050_src"], A["2050_del"], A["2050_size"]
    sc = 0.64
    if p < 1:
        k = np.clip((p - dl) / (1 - 0.35), 0, 1)
        k = 1 - (1 - k) ** 3
        sw = np.sin(lt * 3 + np.arange(len(pts)) * 0.37)[:, None] * (1 - k)[:, None] * 40
        pos = src * (1 - k)[:, None] + pts * sc * k[:, None] + sw
        for i in range(0, len(pts), 2):
            s = int(sz[i] * (1.6 - 0.6 * k[i]))
            col = GOLD if i % 7 else TEAL
            paste_c(img, glow_sprite(s, col, 1.6, 0.6), CX + pos[i, 0], cy + pos[i, 1], 1.0, 0.5 + 0.5 * k[i])
    solid = ease_out(seg(lt, 0.75, 1.15))
    pulse = 1 + 0.015 * math.sin(lt * 5)
    paste_c(img, A["2050"], CX, cy, sc * pulse * lerp(1.05, 1.0, solid), solid)
    # little label
    if solid > 0:
        lab = text_mask("JAHR", font(F_UNB_B, 34), 6)
        paste_c(img, fill_mask(lab, (0, 235, 220)), CX, cy - 150, 1, solid)
    z = 1.02 + 0.05 * seg(lt, 0, 2.2)
    return cam(img, z, rot=-1.5 + 1.5 * seg(lt, 0, 2.2), cx=CX, cy=cy)


# ================================================================== scene 3: German city 2050 at night
def build_city():
    rng = np.random.default_rng(11)
    layers = []
    specs = [  # (height range, building width range, window colour mix, darkness)
        ((300, 700), (60, 150), 0.25, 0.45),
        ((380, 850), (90, 200), 0.5, 0.7),
        ((450, 1000), (140, 300), 0.8, 1.0),
    ]
    for li, (hr, wr, glowmix, br) in enumerate(specs):
        LW, LH = 4200, 1700
        im = Image.new("RGBA", (LW, LH))
        d = ImageDraw.Draw(im)
        x = -50
        while x < LW:
            bw = int(rng.integers(*wr))
            bh = int(rng.integers(*hr))
            top = LH - bh
            body = tuple(int(c * br) for c in (22, 30, 48))
            d.rectangle((x, top, x + bw, LH), fill=body + (255,))
            d.rectangle((x, top, x + 5, LH), fill=tuple(int(c * 1.6) for c in body) + (255,))
            # windows
            wcol = [TEAL, GOLD, (255, 120, 200), (255, 240, 210)]
            for wy in range(top + 18, LH - 10, 22):
                for wx in range(x + 10, x + bw - 12, 18):
                    if rng.random() < (0.5 if ((wy // 66) + (wx // 54)) % 3 == 0 else 0.06):
                        c = wcol[int(rng.integers(0, 4))] if rng.random() < glowmix * 0.35 else (255, 210, 140)
                        a = int(rng.integers(90, 230) * (0.5 + 0.5 * br))
                        d.rectangle((wx, wy, wx + 8, wy + 11), fill=c + (a,))
            # neon roof strip / antenna
            if rng.random() < 0.5:
                c = TEAL if rng.random() < 0.6 else GOLD
                d.rectangle((x + 4, top, x + bw - 4, top + 5), fill=c + (230,))
            if rng.random() < 0.3:
                d.line((x + bw / 2, top, x + bw / 2, top - 80), fill=(60, 60, 70, 255), width=4)
                d.ellipse((x + bw / 2 - 6, top - 88, x + bw / 2 + 6, top - 76), fill=(255, 40, 50, 255))
            x += bw + int(rng.integers(4, 30))
        if li == 0:  # TV-tower silhouette in the back layer
            tx = 1900
            d.polygon([(tx - 26, LH), (tx - 12, LH - 1300), (tx + 12, LH - 1300), (tx + 26, LH)], fill=(16, 20, 32, 255))
            d.ellipse((tx - 70, LH - 1230, tx + 70, LH - 1090), fill=(22, 26, 40, 255), outline=TEAL + (200,), width=4)
            d.rectangle((tx - 5, LH - 1520, tx + 5, LH - 1290), fill=(30, 34, 46, 255))
            d.ellipse((tx - 9, LH - 1532, tx + 9, LH - 1514), fill=(255, 50, 60, 255))
        layers.append(im)
    A["city"] = layers
    sky = vgradient(W, H, [(0, (2, 6, 14)), (0.45, (6, 26, 40)), (0.62, (40, 28, 30)), (1, (4, 4, 8))])
    A["sky"] = sky
    A["drones"] = [(rng.random(), 300 + rng.random() * 700, (rng.random() - 0.5) * 0.4, rng.random()) for _ in range(26)]
    A["streaks"] = [(rng.random(), (rng.random() - 0.5) * 2.2, rng.random()) for _ in range(70)]


def s_city(t):
    lt = t - 4.1
    p = lt / 3.4
    img = A["sky"].copy()
    hz = 1080  # horizon
    # moon haze
    paste_c(img, glow_sprite(900, (0, 120, 140), 2.0), 760, 560, 1, 0.5)
    for li, layer in enumerate(A["city"]):
        sc = (0.6 + li * 0.2) * (1 + p * (0.05 + li * 0.12))
        lw = int(layer.width * sc)
        lh = int(layer.height * sc)
        L = layer.resize((lw, lh), Image.BILINEAR)
        drift = (lt * (25 + li * 55)) % 400
        x = int(-150 - drift - li * 60)
        y = int(1460 + li * 110 - lh + p * li * 140)
        haze = [0.55, 0.8, 1.0][li]
        if haze < 1:
            arr = np.asarray(L).astype(np.float32)
            arr[..., :3] = arr[..., :3] * haze + np.array([10, 30, 44]) * (1 - haze)
            L = Image.fromarray(arr.astype(np.uint8), "RGBA")
        img.alpha_composite(L, (x, y)) if 0 <= x and 0 <= y else paste_c(img, L, x + lw / 2, y + lh / 2)
    d = ImageDraw.Draw(img)
    # light streets in perspective (ground)
    vpx, vpy = CX, 1180
    gnd = Image.new("RGBA", (W, H))
    gd = ImageDraw.Draw(gnd)
    gd.rectangle((0, 1450, W, H), fill=(4, 6, 10, 255))
    for a, dx, ph in A["streaks"]:
        u = (ph + lt * 0.55) % 1
        e0, e1 = u ** 2.2, min(1, (u + 0.08) ** 2.2)
        x0 = vpx + dx * 1400 * e0
        y0 = 1450 + 700 * e0
        x1 = vpx + dx * 1400 * e1
        y1 = 1450 + 700 * e1
        col = GOLD if a < 0.6 else (255, 60, 70) if a < 0.75 else TEAL
        gd.line((x0, y0, x1, y1), fill=col + (int(220 * u),), width=max(2, int(9 * e1)))
    img.alpha_composite(blur(gnd, 2))
    img.alpha_composite(gnd)
    # drones with blinking lights and trails
    for x0, y0, vy, ph in A["drones"]:
        x = ((x0 + lt * (0.08 + ph * 0.12)) % 1.2 - 0.1) * W
        y = y0 + math.sin(lt * 2 + ph * 9) * 20 + vy * lt * 100
        on = (lt * 2 + ph) % 1 < 0.5
        col = TEAL if ph < 0.5 else GOLD
        for k in range(8):
            paste_c(img, glow_sprite(14, col, 2.0), x - k * 14, y, 1, 0.25 * (1 - k / 8))
        d.rectangle((x - 9, y - 2, x + 9, y + 2), fill=(30, 30, 38, 255))
        paste_c(img, glow_sprite(36 if on else 22, (255, 60, 60) if on else col, 2.0, 0.8), x, y)
    return cam(img, 1.06 + 0.1 * p, rot=lerp(-2, 1.5, p), dx=lerp(30, -30, p), dy=lerp(40, -20, p))


# ================================================================== scene 4: wallet, notes turn to gold ash
def build_wallet():
    w, h = 640, 420
    ss = 2
    body = Image.new("RGBA", (w * ss, h * ss))
    d = ImageDraw.Draw(body)
    d.rounded_rectangle((0, 0, w * ss, h * ss), 46 * ss, fill=(52, 30, 20, 255))
    d.rounded_rectangle((18 * ss, 18 * ss, (w - 18) * ss, (h - 18) * ss), 34 * ss, outline=(120, 80, 50, 255), width=3 * ss)
    for x in range(30, w - 30, 14):  # stitching
        d.line((x * ss, 24 * ss, (x + 7) * ss, 24 * ss), fill=(190, 150, 100, 255), width=2 * ss)
    body = body.resize((w, h), Image.LANCZOS)
    arr = np.asarray(body).astype(np.float32)
    n = noise_field(w, h, 21, 4, 3)
    arr[..., :3] *= (0.8 + 0.35 * n[..., None])
    arr[..., :3] *= (0.75 + 0.45 * np.linspace(1, 0, h)[:, None, None])
    A["wallet"] = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    inner = Image.new("RGBA", (w, h))
    ImageDraw.Draw(inner).rounded_rectangle((0, 0, w, h), 46, fill=(24, 14, 10, 255))
    A["wallet_in"] = inner
    notes = []
    for i, (val, col) in enumerate([("50", (210, 150, 90)), ("20", (90, 130, 200)), ("100", (110, 170, 120))]):
        nw, nh = 560, 290
        im = Image.new("RGBA", (nw * ss, nh * ss))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, nw * ss, nh * ss), 14 * ss, fill=col + (255,))
        d.rounded_rectangle((14 * ss, 14 * ss, (nw - 14) * ss, (nh - 14) * ss), 10 * ss, outline=tuple(int(c * 0.7) for c in col) + (255,), width=4 * ss)
        d.ellipse((nw * 0.55 * ss, 40 * ss, nw * 0.9 * ss, (nh - 40) * ss), fill=tuple(min(255, int(c * 1.15)) for c in col) + (255,))
        d.text((40 * ss, 30 * ss), val, font=font(F_UNB, 90 * ss), fill=(255, 255, 255, 230))
        d.text((40 * ss, (nh - 80) * ss), "EURO", font=font(F_UNB_B, 40 * ss), fill=(255, 255, 255, 200))
        for k in range(12):
            d.arc((nw * 0.5 * ss - k * 12 * ss, 60 * ss, nw * 0.95 * ss + k * 6 * ss, (nh - 30) * ss), 180, 300, fill=(255, 255, 255, 50), width=2 * ss)
        notes.append(im.resize((nw, nh), Image.LANCZOS))
    A["notes"] = notes
    rng = np.random.default_rng(5)
    A["ash"] = rng.random((900, 4)).astype(np.float32)


def ash_particles(img, t, t0, t1, cx, cy, w, h, seed_arr, n=600, col=GOLD):
    """Gold ash rising from an area that is dissolving between t0..t1."""
    if t < t0:
        return
    for i in range(n):
        u, v, s, r = seed_arr[i]
        birth = t0 + (t1 - t0) * r
        age = t - birth
        if age < 0 or age > 2.2:
            continue
        x = cx + (u - 0.5) * w + math.sin(age * 2 + i) * 30 * age + age * 40
        y = cy + (v - 0.5) * h - age * (120 + 160 * s)
        a = clamp01(1 - age / 2.2) * (0.9 if age > 0.05 else age * 18)
        c = col if i % 5 else (255, 240, 200)
        paste_c(img, glow_sprite(int(6 + 12 * s), c, 1.8, 0.7), x, y, 1, a)


def s_wallet(t):
    lt = t - 7.2
    img = vgradient(W, H, [(0, (6, 5, 4)), (0.5, (20, 14, 8)), (1, (4, 4, 5))])
    paste_c(img, glow_sprite(1300, (120, 80, 30), 1.6), CX, 860, 1, 0.6)
    wx, wy = CX, 980
    open_p = ease_io(seg(lt, 0.05, 0.6))
    paste_c(img, A["wallet_in"], wx, wy)
    # notes rising out
    rise = ease_out(seg(lt, 0.4, 1.0))
    burn = seg(lt, 0.85, 1.95)
    for i, note in enumerate(A["notes"]):
        nx = wx + (i - 1) * 70
        ny = wy - 60 - rise * (230 + i * 60)
        rot = (i - 1) * 10 * rise
        ni = note
        if burn > 0:
            ni, _ = dissolve(note, clamp01(burn * 1.15 - i * 0.08), seed=30 + i)
        paste_c(img, ni, nx, ny, 0.95, 1.0, rot=rot)
    # front pocket + flap
    front = A["wallet"].crop((0, 200, 640, 420))
    paste_c(img, front, wx, wy + 100)
    flap_h = int(lerp(1.0, -0.55, open_p) * 210)
    flap = A["wallet"].crop((0, 0, 640, 210))
    if abs(flap_h) > 2:
        fl = flap.resize((640, abs(flap_h)))
        if flap_h < 0:
            fl = fl.transpose(Image.FLIP_TOP_BOTTOM)
            arr = np.asarray(fl).astype(np.float32)
            arr[..., :3] *= 0.6
            fl = Image.fromarray(arr.astype(np.uint8), "RGBA")
            paste_c(img, fl, wx, wy - 10 + flap_h / 2)
        else:
            paste_c(img, fl, wx, wy - 10 + flap_h / 2 - 0)
    ash_particles(img, t, 7.2 + 0.85, 7.2 + 2.0, wx, wy - 380, 640, 420, A["ash"], 650)
    z = 1.04 + 0.08 * seg(lt, 0, 2.3)
    return cam(img, z, rot=lerp(1.5, -1.5, seg(lt, 0, 2.3)), cx=CX, cy=900)


# ================================================================== scene 5: key dissolves, checkout dies
def build_key():
    w, h = 300, 820
    ss = 2
    m = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(m)
    d.ellipse((20 * ss, 0, (w - 20) * ss, 260 * ss), fill=255)
    d.ellipse((95 * ss, 70 * ss, (w - 95) * ss, 180 * ss), fill=0)
    d.rounded_rectangle((120 * ss, 240 * ss, 180 * ss, (h - 10) * ss), 14 * ss, fill=255)
    for k, (yy, ww) in enumerate([(560, 70), (620, 45), (680, 85), (740, 55)]):
        d.rectangle((180 * ss, yy * ss, (180 + ww) * ss, (yy + 38) * ss), fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    key = gradient_fill(m, [(0, (255, 235, 170)), (0.3, GOLD), (0.6, (170, 115, 40)), (1, (255, 210, 120))], horizontal=True)
    arr = np.asarray(key).astype(np.float32)
    xx = np.linspace(-1, 1, w)[None, :]
    arr[..., :3] *= (0.75 + 0.35 * np.cos(xx * 2.2))[..., None]
    A["key"] = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def build_checkout():
    im = vgradient(W, H, [(0, (5, 8, 12)), (0.5, (12, 18, 24)), (1, (3, 4, 6))])
    d = ImageDraw.Draw(im)
    # counter in perspective
    d.polygon([(40, 1100), (1040, 980), (1080, 1300), (0, 1460)], fill=(30, 34, 40, 255))
    d.polygon([(0, 1460), (1080, 1300), (1080, 1920), (0, 1920)], fill=(16, 18, 22, 255))
    # register tower + screen
    d.rectangle((460, 900, 520, 1080), fill=(40, 44, 52, 255))
    d.rounded_rectangle((180, 500, 800, 910), 30, fill=(22, 24, 30, 255), outline=(70, 76, 86, 255), width=6)
    A["checkout"] = im


def s_key_checkout(t):
    lt = t - 9.3
    if lt < 1.0:
        img = vgradient(W, H, [(0, (4, 6, 8)), (0.5, (12, 16, 18)), (1, (3, 3, 5))])
        paste_c(img, glow_sprite(1100, (0, 110, 120), 1.6), CX, 860, 1, 0.55)
        p = seg(lt, 0.25, 0.95)
        k, _ = dissolve(A["key"], p, seed=44, edge_col=(120, 255, 240), from_point=(150, 0)) if p > 0 else (A["key"], None)
        rot = 18 + 20 * lt
        paste_c(img, glowed(k.crop((0, 0, 300, 820)).resize((300, 820)), 14, 0.5, (255, 190, 80)) if p < 0.02 else k, CX, 820 - lt * 40, 0.95, 1, rot=rot)
        ash_particles(img, t, 9.3 + 0.25, 9.3 + 0.95, CX, 820, 260, 760, A["ash"][300:], 450, col=TEAL)
        return cam(img, 1.05 + 0.08 * lt, rot=-lt * 2, cx=CX, cy=820)
    lt2 = lt - 1.0
    img = A["checkout"].copy()
    d = ImageDraw.Draw(img)
    off = seg(lt2, 0.45, 0.85)
    flick = 1.0
    if 0.3 < lt2 < 0.6:
        flick = 0.3 if int(lt2 * 40) % 3 == 0 else 1.0
    power = (1 - off) * flick
    # conveyor belt stripes (stop when power dies)
    belt_t = min(lt2, 0.6)
    for k in range(14):
        u = ((k / 14) + belt_t * 0.6) % 1
        x = lerp(80, 1040, u)
        y = lerp(1270, 1140, u)
        d.line((x, y, x - 40, y + 90), fill=(45, 50, 58, 255), width=6)
    # screen
    if power > 0.02:
        scr = Image.new("RGBA", (560, 360))
        sd = ImageDraw.Draw(scr)
        sd.rounded_rectangle((0, 0, 560, 360), 20, fill=(0, 40, 40, int(255 * power)))
        sd.text((280, 90), "SUMME", font=font(F_BOLD, 54), fill=(140, 255, 240, int(255 * power)), anchor="mm")
        sd.text((280, 220), "4,99 €", font=font(F_UNB, 100), fill=(0, 255, 230, int(255 * power)), anchor="mm")
        collapse = seg(lt2, 0.45, 0.75)
        sh = max(4, int(360 * (1 - collapse)))
        scr = scr.resize((int(560 * (1 - 0.6 * seg(lt2, 0.7, 0.85))) or 1, sh))
        paste_c(img, glowed(scr.crop((0, 0, scr.width, scr.height)), 18, 1.0) if False else scr, 490, 705)
        paste_c(img, glow_sprite(900, (0, 200, 190), 1.8), 490, 705, 1, 0.5 * power)
        # lamp sign
        lamp = Image.new("RGBA", (260, 110))
        ImageDraw.Draw(lamp).text((130, 55), "KASSE 3", font=font(F_UNB_B, 40), fill=(255, 210, 120, int(255 * power)), anchor="mm")
        paste_c(img, glowed(lamp, 10, 1.0, GOLD), 490, 1000 + 0 * power)
        # scanner glow
        paste_c(img, glow_sprite(260, (255, 40, 50), 1.6, 0.6), 520, 1180, 1, 0.9 * power)
    else:
        d.text((685, 475), "", font=font(F_BOLD, 10))
    # everything darkens after power off
    if off > 0:
        dark = Image.new("RGBA", (W, H), (0, 0, 0, int(150 * off)))
        img.alpha_composite(dark)
    return cam(img, 1.06 + 0.06 * lt2, rot=1 - lt2, cx=490, cy=760)


# ================================================================== scene 6: face scan
def build_face():
    w, h = 760, 1100
    ss = 2
    S = lambda *v: tuple(int(x * ss) for x in v)
    im = Image.new("RGBA", (w * ss, h * ss))
    d = ImageDraw.Draw(im)
    # shoulders / clothing
    d.ellipse(S(-40, 860, 800, 1500), fill=(16, 20, 28, 255))
    # neck
    d.rounded_rectangle(S(300, 640, 460, 920), 60 * ss, fill=(150, 104, 80, 255))
    # head
    d.ellipse(S(170, 90, 590, 760), fill=(196, 142, 110, 255))
    # ears
    d.ellipse(S(140, 380, 200, 500), fill=(180, 128, 98, 255))
    d.ellipse(S(560, 380, 620, 500), fill=(180, 128, 98, 255))
    # hair
    d.chord(S(160, 60, 600, 470), 180, 360, fill=(22, 16, 14, 255))
    d.ellipse(S(170, 60, 600, 300), fill=(22, 16, 14, 255))
    im = im.resize((w, h), Image.LANCZOS)
    arr = np.asarray(im).astype(np.float32)
    # volumetric shading: light from upper right (gold), teal fill from left
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - 380) / 230
    ny = (yy - 430) / 340
    lamb = np.clip(0.55 + 0.35 * nx - 0.25 * ny, 0.15, 1.1)
    arr[..., :3] *= lamb[..., None]
    rim_l = np.clip(-nx - 0.55, 0, 1)[..., None] * np.array([0, 140, 150]) * 0.9
    arr[..., :3] += rim_l * (arr[..., 3:4] > 0)
    face = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(face)
    # facial features
    for ex in (300, 460):
        d.ellipse((ex - 46, 420, ex + 46, 456), fill=(235, 230, 225, 255))
        d.ellipse((ex - 20, 418, ex + 20, 458), fill=(50, 34, 26, 255))
        d.ellipse((ex - 9, 428, ex + 9, 446), fill=(8, 6, 6, 255))
        d.ellipse((ex + 4, 426, ex + 12, 434), fill=(255, 255, 255, 255))
        d.arc((ex - 54, 400, ex + 54, 470), 200, 340, fill=(90, 58, 44, 255), width=4)
        d.line((ex - 50, 380, ex + 46, 372 if ex > 380 else 384), fill=(40, 26, 20, 255), width=11)
    d.line((380, 450, 368, 560), fill=(150, 100, 76, 255), width=5)
    d.arc((340, 540, 420, 590), 20, 160, fill=(140, 92, 70, 255), width=4)
    d.chord((320, 610, 440, 670), 0, 180, fill=(160, 80, 70, 255))
    d.line((322, 630, 438, 630), fill=(110, 50, 44, 255), width=4)
    A["face"] = face.filter(ImageFilter.GaussianBlur(0.8))
    m = face.getchannel("A")
    A["face_mask"] = m


def check_badge(text="4,99 € bezahlt"):
    f = font(F_BLACK, 52)
    tw = int(f.getlength(text))
    w, h = tw + 150, 110
    im = Image.new("RGBA", (w + 60, h + 60))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, 30 + w, 30 + h), 55, fill=(6, 28, 26, 235), outline=TEAL + (255,), width=4)
    cx, cy = 30 + 58, 30 + h / 2
    d.ellipse((cx - 32, cy - 32, cx + 32, cy + 32), fill=(40, 210, 110, 255))
    d.line((cx - 15, cy + 1, cx - 4, cy + 13, cx + 17, cy - 12), fill=WHITE, width=9, joint="curve")
    d.text((30 + 108, cy), text, font=f, fill=WHITE, anchor="lm")
    return glowed(im, 16, 0.8, TEAL)


def s_face(t):
    lt = t - 11.4
    img = vgradient(W, H, [(0, (2, 8, 12)), (0.5, (4, 16, 22)), (1, (2, 3, 6))])
    paste_c(img, glow_sprite(1400, (0, 90, 100), 1.5), CX, 700, 1, 0.7)
    fx, fy = CX, 740
    face = A["face"]
    paste_c(img, face, fx, fy, 0.82)
    # scan grid clipped to the face
    sp = seg(lt, 0.15, 1.15)
    if 0 < lt < 1.6:
        g = Image.new("RGBA", face.size)
        gd = ImageDraw.Draw(g)
        a = int(200 * fade(lt, 0.1, 1.5, 0.15, 0.3))
        scan_y = sp * face.height
        for y in range(80, face.height, 34):
            bend = [(x, y + 26 * math.cos((x - 380) / 300) ** 2 * (1 if y < 700 else 0)) for x in range(120, 650, 26)]
            gd.line(bend, fill=TEAL + (a if y < scan_y else a // 5,), width=2)
        for x in range(150, 640, 34):
            k = (x - 380) / 230
            gd.line([(x + k * 18 * math.sin(y / 300), y) for y in range(60, 900, 30)], fill=TEAL + (a // 2 if True else 0,), width=2)
        for px, py in [(300, 438), (460, 438), (380, 560), (380, 640), (230, 520), (530, 520), (380, 250)]:
            gd.ellipse((px - 7, py - 7, px + 7, py + 7), outline=TEAL + (a,), width=3)
        gm = Image.fromarray((np.asarray(A["face_mask"]).astype(np.float32) * 1).astype(np.uint8))
        ga = np.minimum(np.asarray(g.getchannel("A")), np.asarray(gm))
        g.putalpha(Image.fromarray(ga.astype(np.uint8)))
        g = glowed(g, 6, 1.0, TEAL)
        paste_c(img, g, fx, fy, 0.82)
        # scan bar
        by = fy - face.height * 0.41 + scan_y * 0.82
        bar = Image.new("RGBA", (760, 40))
        ImageDraw.Draw(bar).rectangle((0, 18, 760, 22), fill=TEAL + (int(255 * fade(lt, 0.1, 1.2, 0.1, 0.15)),))
        paste_c(img, glowed(bar, 10, 1.0, TEAL), fx, by)
    # corner brackets
    br = Image.new("RGBA", (760, 900))
    bd = ImageDraw.Draw(br)
    L = 90
    col = TEAL if lt < 1.2 else (60, 230, 120)
    for (x, y, sx, sy) in [(20, 20, 1, 1), (740, 20, -1, 1), (20, 880, 1, -1), (740, 880, -1, -1)]:
        bd.line((x, y, x + sx * L, y), fill=col + (255,), width=7)
        bd.line((x, y, x, y + sy * L), fill=col + (255,), width=7)
    bs = lerp(1.15, 1.0, ease_out(seg(lt, 0, 0.3)))
    paste_c(img, glowed(br, 10, 0.9, col), fx, fy - 20, 0.82 * bs, ease_out(seg(lt, 0, 0.25)))
    # paid badge
    if lt > 1.2:
        b = check_badge()
        paste_c(img, b, CX, 1080, ease_back(seg(lt, 1.2, 1.45)), 1)
    z = 1.04 + 0.1 * seg(lt, 0, 2.2)
    return cam(img, z, rot=lerp(-1.2, 0.8, seg(lt, 0, 2.2)), cx=CX, cy=760)


# ================================================================== scene 7: self-driving car
def build_car():
    rng = np.random.default_rng(17)
    A["car_streaks"] = [(rng.random() * math.tau, rng.random(), rng.random()) for _ in range(90)]
    dash = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(dash)
    # A-pillars + roof
    d.polygon([(0, 0), (W, 0), (W, 170), (0, 230)], fill=(8, 8, 10, 255))
    d.polygon([(0, 0), (150, 0), (40, 1100), (0, 1100)], fill=(10, 10, 12, 255))
    d.polygon([(W, 0), (W - 120, 0), (W - 20, 1050), (W, 1050)], fill=(10, 10, 12, 255))
    # dashboard
    d.chord((-400, 1020, W + 400, 1700), 180, 360, fill=(16, 16, 20, 255))
    d.rectangle((0, 1360, W, H), fill=(16, 16, 20, 255))
    d.line((80, 1150, W - 80, 1120), fill=TEAL + (200,), width=5)
    # empty driver seat (left, seen from the back seat)
    d.rounded_rectangle((-80, 1220, 360, 2100), 120, fill=(26, 24, 26, 255), outline=(60, 54, 50, 255), width=4)
    d.rounded_rectangle((60, 1080, 260, 1250), 60, fill=(30, 28, 30, 255), outline=(60, 54, 50, 255), width=4)
    for y in range(1320, 1900, 90):
        d.line((-40, y, 330, y), fill=(40, 36, 36, 255), width=4)
    A["dash"] = dash
    wheel = Image.new("RGBA", (1000, 1000))
    wd = ImageDraw.Draw(wheel)
    wd.ellipse((40, 40, 960, 960), outline=(36, 36, 42, 255), width=70)
    wd.ellipse((60, 60, 940, 940), outline=(70, 70, 80, 255), width=6)
    for ang in (90, 210, 330):
        a = math.radians(ang)
        wd.line((500, 500, 500 + math.cos(a) * 440, 500 + math.sin(a) * 440), fill=(32, 32, 38, 255), width=80)
    wd.ellipse((370, 370, 630, 630), fill=(28, 28, 34, 255), outline=GOLD + (255,), width=6)
    wd.text((500, 500), "A", font=font(F_UNB, 90), fill=GOLD + (255,), anchor="mm")
    wd.arc((40, 40, 960, 960), 240, 300, fill=TEAL + (255,), width=16)
    A["wheel"] = wheel.resize((500, 500), Image.LANCZOS)


def s_car(t):
    lt = t - 13.5
    img = vgradient(W, H, [(0, (2, 4, 10)), (0.4, (6, 14, 26)), (0.6, (20, 14, 18)), (1, (2, 2, 4))])
    vpx, vpy = 560, 700
    lay = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(lay)
    d.polygon([(vpx - 10, vpy), (vpx + 10, vpy), (W + 400, 1300), (-400, 1300)], fill=(10, 10, 14, 255))
    for ang, ph, c in A["car_streaks"]:
        u = (ph + lt * 0.9) % 1
        e0, e1 = u ** 2.4, min(1.2, (u + 0.1) ** 2.4)
        r0, r1 = 40 + 1200 * e0, 40 + 1200 * e1
        dx, dy = math.cos(ang), math.sin(ang) * 0.75
        col = GOLD if c < 0.5 else TEAL if c < 0.8 else (255, 70, 80)
        d.line((vpx + dx * r0, vpy + dy * r0, vpx + dx * r1, vpy + dy * r1), fill=col + (int(255 * min(1, u * 1.5)),), width=max(2, int(10 * e1)))
    img.alpha_composite(blur(lay, 3))
    img.alpha_composite(lay)
    # HUD on windshield
    hud = Image.new("RGBA", (520, 150))
    hd = ImageDraw.Draw(hud)
    hd.rounded_rectangle((4, 4, 516, 146), 30, outline=TEAL + (200,), width=3)
    hd.text((260, 52), "AUTOPILOT", font=font(F_UNB_B, 40), fill=TEAL + (255,), anchor="mm")
    hd.text((260, 108), "127 km/h · kein Fahrer", font=font(F_SEMI, 30), fill=(200, 250, 245, 230), anchor="mm")
    paste_c(img, glowed(hud, 10, 0.8, TEAL), 560, 420, 1, 0.85 * ease_out(seg(lt, 0.1, 0.5)))
    img.alpha_composite(A["dash"])
    ang = 25 * math.sin(lt * 2.4) + lt * 30
    paste_c(img, A["wheel"], 640, 1090, 1.0, 1, rot=ang)
    return cam(img, 1.06 + 0.06 * seg(lt, 0, 1.6), rot=lerp(1.5, -1.0, seg(lt, 0, 1.6)) + 0.4 * math.sin(lt * 9), cx=560, cy=900)


# ================================================================== scene 8: licence shatters
def build_licence():
    w, h = 760, 480
    ss = 2
    im = Image.new("RGBA", (w * ss, h * ss))
    d = ImageDraw.Draw(im)
    S = lambda *v: tuple(int(x * ss) for x in v)
    d.rounded_rectangle(S(0, 0, w, h), 34 * ss, fill=(240, 200, 205, 255))
    for k in range(30):
        d.arc(S(-200 + k * 30, 120, 900 + k * 30, 900), 190, 260, fill=(225, 175, 190, 255), width=2 * ss)
    d.rounded_rectangle(S(26, 26, 120, 130), 12 * ss, fill=(20, 60, 160, 255))
    for k in range(12):
        a = k / 12 * math.tau
        x, y = 73 + math.cos(a) * 30, 70 + math.sin(a) * 30
        d.ellipse(S(x - 4, y - 4, x + 4, y + 4), fill=(255, 210, 0, 255))
    d.text(S(73, 112), "D", font=font(F_BLACK, 26 * ss), fill=(255, 255, 255, 255), anchor="mm")
    d.text(S(150, 40), "FÜHRERSCHEIN", font=font(F_UNB, 46 * ss), fill=(150, 40, 70, 255))
    d.text(S(150, 102), "EU · 2050 · UNGÜLTIG", font=font(F_BOLD, 24 * ss), fill=(150, 80, 100, 255))
    d.rounded_rectangle(S(40, 170, 250, 440), 14 * ss, fill=(200, 205, 215, 255))
    d.ellipse(S(95, 210, 195, 320), fill=(120, 126, 140, 255))
    d.chord(S(60, 320, 230, 480), 180, 360, fill=(120, 126, 140, 255))
    for i, ln in enumerate(["1. MUSTER", "2. MAX", "3. 01.01.2000", "4b. 01.01.2050", "9. AM / B / BE"]):
        d.text(S(290, 180 + i * 52), ln, font=font(F_BOLD, 30 * ss), fill=(70, 40, 60, 255))
    im = im.resize((w, h), Image.LANCZOS)
    A["lic"] = im
    # shards: jittered triangulated grid
    rng = np.random.default_rng(8)
    nx, ny = 7, 5
    pts = {}
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = i / nx * w
            y = j / ny * h
            if 0 < i < nx:
                x += rng.uniform(-0.35, 0.35) * w / nx
            if 0 < j < ny:
                y += rng.uniform(-0.35, 0.35) * h / ny
            pts[(i, j)] = (x, y)
    shards = []
    for j in range(ny):
        for i in range(nx):
            a, b, c, dd = pts[(i, j)], pts[(i + 1, j)], pts[(i + 1, j + 1)], pts[(i, j + 1)]
            for tri in ((a, b, c), (a, c, dd)) if (i + j) % 2 else ((a, b, dd), (b, c, dd)):
                xs = [p[0] for p in tri]
                ys = [p[1] for p in tri]
                x0, y0, x1, y1 = int(min(xs)), int(min(ys)), int(math.ceil(max(xs))), int(math.ceil(max(ys)))
                m = Image.new("L", (w, h), 0)
                ImageDraw.Draw(m).polygon(tri, fill=255)
                piece = im.copy()
                piece.putalpha(Image.fromarray(np.minimum(np.asarray(m), np.asarray(im.getchannel("A")))))
                piece = piece.crop((x0, y0, x1 + 1, y1 + 1))
                cxs, cys = (x0 + x1) / 2, (y0 + y1) / 2
                shards.append((piece, cxs - w / 2, cys - h / 2, rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-200, 200), rng.random()))
    A["shards"] = shards
    A["crack_lines"] = [(pts[(i, j)], pts[(i2, j2)]) for (i, j) in pts for (i2, j2) in ((i + 1, j), (i, j + 1), (i + 1, j + 1)) if (i2, j2) in pts]


def s_licence(t):
    lt = t - 15.0
    img = vgradient(W, H, [(0, (8, 4, 8)), (0.5, (20, 8, 14)), (1, (3, 2, 4))])
    paste_c(img, glow_sprite(1300, (140, 40, 70), 1.6), CX, 820, 1, 0.55)
    cx, cy = CX, 820
    sc = 0.95
    crack = seg(lt, 0.2, 0.75)
    shat = seg(lt, 0.8, 1.9)
    if shat <= 0:
        card = A["lic"].copy()
        d = ImageDraw.Draw(card)
        imp = (460, 220)
        for (p, q) in A["crack_lines"]:
            dist = math.hypot((p[0] + q[0]) / 2 - imp[0], (p[1] + q[1]) / 2 - imp[1]) / 600
            if dist < crack:
                d.line((p, q), fill=(255, 255, 255, 230), width=3)
                d.line(((p[0] + 2, p[1] + 2), (q[0] + 2, q[1] + 2)), fill=(80, 20, 40, 160), width=2)
        rot = lerp(-8, -4, seg(lt, 0, 0.8)) + (math.sin(lt * 70) * 1.5 if 0.2 < lt < 0.3 else 0)
        paste_c(img, glowed(card, 20, 0.6, (255, 120, 150)), cx, cy, sc, 1, rot=rot)
    else:
        e = 1 - (1 - shat) ** 2
        for piece, ox, oy, vx, vy, vr, r in A["shards"]:
            dx = ox * (1 + e * 0.9) + vx * 260 * e
            dy = oy * (1 + e * 0.9) + vy * 260 * e + 300 * e * e
            a = 1 - seg(shat, 0.55 + r * 0.3, 1.0)
            ca, sa = math.cos(math.radians(-4)), math.sin(math.radians(-4))
            px, py = dx * ca - dy * sa, dx * sa + dy * ca
            paste_c(img, piece, cx + px * sc, cy + py * sc, sc, a, rot=-4 + vr * e)
        # flash at the moment of shattering
        paste_c(img, glow_sprite(900, (255, 230, 220), 2.0), cx, cy, 1, 0.8 * (1 - seg(shat, 0, 0.25)))
    z = 1.04 + 0.07 * seg(lt, 0, 1.8)
    return cam(img, z, rot=lerp(1, -1, seg(lt, 0, 1.8)), cx=cx, cy=cy)


# ================================================================== scene 9: darkness + heartbeat
def s_dark(t):
    lt = t - 16.8
    img = Image.new("RGBA", (W, H), (2, 2, 4, 255))
    beat = 0.0
    for b in (0.2, 0.38, 0.95, 1.13):
        beat = max(beat, math.exp(-((lt - b) / 0.06) ** 2))
    paste_c(img, glow_sprite(1500, (120, 10, 20), 1.4), CX, 900, 1 + 0.06 * beat, 0.25 + 0.5 * beat)
    return img


# ================================================================== scene 10: person from behind
def build_person():
    w, h = 1000, 1400
    ss = 2
    S = lambda *v: tuple(int(x * ss) for x in v)
    m = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(m)
    d.ellipse(S(-120, 820, 1120, 1900), fill=255)          # shoulders / hoodie
    d.rounded_rectangle(S(390, 640, 610, 940), 80 * ss, fill=255)  # neck
    d.ellipse(S(300, 220, 700, 760), fill=255)               # head
    d.ellipse(S(270, 470, 330, 590), fill=255)               # ears
    d.ellipse(S(670, 470, 730, 590), fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    body = np.zeros((h, w, 4), np.float32)
    body[..., :3] = (14, 14, 18)
    n = noise_field(w, h, 61, 2, 3)
    hair = np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    hair = ((xx - 500) ** 2 / 205 ** 2 + (yy - 470) ** 2 / 270 ** 2) < 1
    body[..., :3] += (n[..., None] * 18) * hair[..., None]
    body[..., 3] = np.asarray(m)
    # rim light from the phone in front (teal + gold edge glow)
    a = np.asarray(m).astype(np.float32) / 255
    inner = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))).astype(np.float32) / 255
    rim = np.clip(a - inner, 0, 1) * 3.0
    rim *= np.clip(1.2 - yy / h, 0, 1)
    col = np.where((xx < 500)[..., None], np.array(TEAL, np.float32), np.array(GOLD, np.float32))
    body[..., :3] += rim[..., None] * col * 0.9
    A["person"] = Image.fromarray(np.clip(body, 0, 255).astype(np.uint8), "RGBA")


def s_person(t):
    lt = t - 18.1
    img = vgradient(W, H, [(0, (2, 4, 8)), (0.5, (6, 12, 18)), (1, (2, 2, 4))])
    # phone glow in front of the person (behind the head from our view)
    paste_c(img, glow_sprite(1200, (0, 150, 160), 1.5), CX, 800, 1, 0.55 + 0.1 * math.sin(lt * 3))
    paste_c(img, glow_sprite(500, (200, 240, 255), 2.0), CX + 40, 900, 1, 0.5)
    p = seg(t, 18.1, 22.5)
    paste_c(img, A["person"], CX, 1180, 1.0)
    return cam(img, 1.02 + 0.18 * ease_io(p), rot=lerp(-1, 1, p), cx=CX, cy=760)


# ================================================================== scene 12: static + arrow
def s_static(t, seed):
    rng = np.random.default_rng(seed)
    small = rng.integers(0, 255, (H // 6, W // 6), dtype=np.uint8)
    n = np.asarray(Image.fromarray(small).resize((W, H), Image.NEAREST)).astype(np.float32)
    lt = t - 22.5
    amt = 0.32 * (1 - 0.6 * seg(lt, 0, 2.0))
    arr = np.zeros((H, W, 4), np.float32)
    arr[..., 0] = n * amt * 0.5
    arr[..., 1] = n * amt * 0.9
    arr[..., 2] = n * amt * 0.95
    arr[..., 3] = 255
    # scanline bands
    band = (np.sin(np.arange(H) / 7 + lt * 40) * 0.5 + 0.5)[:, None] * 12
    arr[..., :3] += band[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def s_end(t):
    lt = t - 24.9
    img = Image.new("RGBA", (W, H), (2, 2, 5, 255))
    paste_c(img, glow_sprite(1300, (60, 40, 10), 1.6), CX, 700, 1, 0.6)
    vib = (math.sin(t * 90) * 4) if (lt % 1.6) < 0.35 and lt > 0.4 else 0
    ph = phone_img(520, 1060, screen_on=0.6 * ease_out(seg(lt, 0.2, 0.8)))
    paste_c(img, glow_sprite(800, (0, 120, 130), 1.6), CX, 640, 1, 0.35)
    paste_c(img, ph, CX + vib, 640, 0.48 + 0.02 * seg(lt, 0, 4), ease_out(seg(lt, 0, 0.6)), rot=-4 + vib * 0.2)
    return img


def build_all():
    A["table"] = table_bg()
    A["finger"] = finger_img()
    build_2050()
    build_city()
    build_wallet()
    build_key()
    build_checkout()
    build_face()
    build_car()
    build_licence()
    build_person()
    build_dream()


# ================================================================== insert: dreams recorded at night, watched like a film
def build_dream():
    ss = 2
    # sleeper (profile, lying on the back, head left, body under a blanket to the right)
    w, h = 1000, 520
    S_ = lambda *v: tuple(int(x * ss) for x in v)
    im = Image.new("RGBA", (w * ss, h * ss))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(S_(40, 250, 520, 430), 90 * ss, fill=(52, 62, 88, 255))          # pillow
    d.rounded_rectangle(S_(400, 210, 1060, 560), 150 * ss, fill=(30, 40, 66, 255))       # blanket
    for k in range(5):
        d.arc(S_(450 + k * 110, 230, 700 + k * 110, 520), 200, 300, fill=(46, 58, 92, 255), width=5 * ss)
    d.ellipse(S_(160, 120, 440, 340), fill=(22, 22, 30, 255))                            # head
    d.polygon([S_(305, 128), S_(322, 98), S_(342, 126)], fill=(22, 22, 30, 255))         # nose
    d.ellipse(S_(336, 126, 408, 196), fill=(22, 22, 30, 255))                            # chin
    d.rounded_rectangle(S_(380, 170, 520, 280), 50 * ss, fill=(22, 22, 30, 255))         # neck -> blanket
    d.chord(S_(150, 112, 300, 336), 90, 270, fill=(18, 16, 22, 255))                     # hair
    d.arc(S_(250, 128, 296, 150), 0, 180, fill=(120, 200, 210, 255), width=3 * ss)       # closed eye
    im = im.resize((w, h), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    al = a[..., 3] / 255
    inner = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
    rim = np.clip(al - inner, 0, 1) * 2.2
    yy = np.mgrid[0:h, 0:w][0].astype(np.float32)
    rim *= np.clip(1.1 - yy / h * 1.6, 0, 1)
    a[..., :3] += rim[..., None] * np.array(TEAL, np.float32) * 0.8
    A["sleeper"] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    # whale silhouette for the dream film
    ww, wh = 420, 180
    wm = Image.new("RGBA", (ww * ss, wh * ss))
    d = ImageDraw.Draw(wm)
    d.ellipse(S_(60, 40, 330, 150), fill=(18, 40, 60, 255))
    d.polygon([S_(300, 80), S_(400, 20), S_(380, 95), S_(410, 160), S_(300, 115)], fill=(18, 40, 60, 255))
    d.polygon([S_(170, 120), S_(150, 175), S_(220, 130)], fill=(18, 40, 60, 255))
    d.ellipse(S_(100, 70, 112, 82), fill=(255, 230, 170, 255))
    for k in range(6):
        d.line(S_(80 + k * 22, 120, 120 + k * 22, 140), fill=(40, 80, 100, 255), width=3 * ss)
    A["whale"] = wm.resize((ww, wh), Image.LANCZOS)
    rng = np.random.default_rng(23)
    clouds = []
    for k in range(9):
        cw, ch = int(rng.integers(160, 320)), int(rng.integers(50, 90))
        c = Image.new("RGBA", (cw + 60, ch + 60))
        cd = ImageDraw.Draw(c)
        for j in range(5):
            ox = rng.integers(0, cw - ch)
            cd.ellipse((30 + ox, 30 + rng.integers(0, ch // 2), 30 + ox + ch, 30 + ch), fill=(255, 225, 190, 200))
        clouds.append((blur(c, 8), rng.random(), 0.15 + rng.random() * 0.7, 0.3 + rng.random() * 0.7))
    A["clouds"] = clouds


def dream_film(fw, fh, lt):
    """The dream itself: a whale gliding through golden clouds at sunset."""
    img = vgradient(fw, fh, [(0, (40, 20, 70)), (0.45, (240, 140, 70)), (0.62, (255, 210, 130)), (0.64, (20, 90, 110)), (1, (6, 30, 44))])
    paste_c(img, glow_sprite(int(fh * 0.9), (255, 230, 160), 1.6, 0.8), fw * 0.62, fh * 0.6, 1, 0.9)
    for c, x0, y0, sp in A["clouds"]:
        x = ((x0 + lt * 0.05 * sp) % 1.3 - 0.15) * fw
        paste_c(img, c, x, y0 * fh * 0.75, fw / 760, 0.9)
    wx = lerp(-0.15, 1.1, (lt + 1.0) / 7.0) * fw
    wy = fh * 0.36 + math.sin(lt * 1.6) * fh * 0.04
    paste_c(img, A["whale"], wx, wy, fw / 900, 1, rot=math.sin(lt * 1.6) * 4)
    arr = np.asarray(img).astype(np.float32)
    arr[::4, :, :3] *= 0.82                                   # hologram scanlines
    arr[..., :3] = arr[..., :3] * 0.85 + np.array([0, 40, 45]) * 0.15
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def s_dream(lt):
    img = vgradient(W, H, [(0, (2, 4, 12)), (0.5, (8, 14, 34)), (1, (2, 2, 6))])
    paste_c(img, glow_sprite(1200, (40, 60, 140), 1.6), 760, 420, 1, 0.5)     # moonlight
    up = ease_io(seg(lt, 2.0, 3.0))                                            # phase 2: watch it like a film
    # sleeper slides down out of frame in phase 2
    sy = lerp(1080, 1700, up)
    paste_c(img, A["sleeper"], CX + 40, sy, 1.0, 1 - 0.85 * up)
    # screen geometry
    fw = int(lerp(560, 730, up))
    fh = int(fw * 0.6)
    scx, scy = CX, lerp(610, 760, up)
    appear = ease_out(seg(lt, 0.15, 0.7))
    # dream stream from the forehead into the screen
    hx, hy = CX + 40 - 500 + 310, sy - 260 + 80
    if appear > 0 and up < 0.98:
        for i in range(70):
            u = (i / 70 + lt * 0.55) % 1
            p0, p1, p2 = (hx, hy), (hx - 220, (hy + scy) / 2), (scx, scy + fh / 2)
            x = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0] + math.sin(i * 1.7 + lt * 3) * 18
            y = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]
            col = GOLD if i % 3 else TEAL
            paste_c(img, glow_sprite(10 + (i % 4) * 5, col, 1.6, 0.6), x, y, 1, appear * (1 - up) * math.sin(u * math.pi))
    if appear > 0:
        film = dream_film(fw, fh, lt)
        fr = Image.new("RGBA", (fw + 120, fh + 120))
        fr.alpha_composite(film, (60, 60))
        fd = ImageDraw.Draw(fr)
        fd.rounded_rectangle((56, 56, 64 + fw, 64 + fh), 18, outline=TEAL + (255,), width=4)
        if up < 0.5:   # recording
            if (lt * 2) % 1 < 0.6:
                fd.ellipse((84, 82, 108, 106), fill=(255, 50, 60, 255))
            fd.text((118, 94), "REC  03:14", font=font(F_BOLD, 26), fill=(255, 255, 255, 230), anchor="lm")
        if up > 0:     # playback bar + play icon flash
            prog = seg(lt, 2.4, 5.9)
            fd.rectangle((80, 40 + fh, 80 + (fw - 40) * prog, 46 + fh), fill=GOLD + (255,))
            pa = fade(lt, 2.5, 3.5, 0.15, 0.4)
            if pa > 0:
                cx, cy = 60 + fw / 2, 60 + fh / 2
                fd.ellipse((cx - 60, cy - 60, cx + 60, cy + 60), fill=(0, 0, 0, int(140 * pa)), outline=(255, 255, 255, int(255 * pa)), width=4)
                fd.polygon([(cx - 18, cy - 30), (cx - 18, cy + 30), (cx + 32, cy)], fill=(255, 255, 255, int(255 * pa)))
        # film-strip perforations for 'wie einen Film'
        fs = ease_out(seg(lt, 4.3, 4.8))
        if fs > 0:
            for x in range(70, fw + 50, 34):
                for y in (24, fh + 80):
                    fd.rounded_rectangle((x, y, x + 18, y + 16), 4, fill=(255, 225, 160, int(230 * fs)))
        paste_c(img, glowed(fr, 18, 0.8, TEAL), scx, scy, 1, appear)
        # caption under the screen
        if up > 0.3:
            m = text_mask("TRAUM · 21.12.2050 · 03:14 UHR", font(F_UNB_B, 24), 10)
            paste_c(img, fill_mask(m, (150, 240, 235)), scx, scy + fh / 2 + 70, 1, seg(up, 0.3, 1.0))
    return cam(img, 1.04 + 0.05 * seg(lt, 0, 5.9), rot=lerp(-1.0, 1.0, seg(lt, 0, 5.9)), cx=CX, cy=760)
