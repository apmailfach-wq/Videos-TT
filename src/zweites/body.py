"""Full-body figures for 'Ein zweites Mal': legs, arms, shoes, floor shadow, walk / sit animation.

The head + torso come from chars.portrait (cropped at the hips); limbs are drawn here in head units
(head centre = 0, hips ≈ 4.2, soles ≈ 7.85). Everything is supersampled 2x.
"""
import math

from PIL import Image, ImageDraw, ImageFilter

from chars import CAST, OUTFITS, mix, portrait, shade

PANTS = {"hoodie": (50, 60, 84), "jacket": (38, 42, 54), "scrubs": (46, 94, 102), "coat": (58, 62, 72),
         "wool": (48, 50, 58), "cardigan": (92, 80, 70), "teenhood": (58, 74, 108), "police": (32, 44, 70),
         "shirt": (58, 58, 68), "dress": (176, 132, 142), "knit": (62, 60, 66)}
SHOES = {"scrubs": (226, 230, 234), "coat": (34, 30, 30)}
HIP, SOLE = 4.2, 7.85
SS = 2


def _cap(d, a, b, wa, wb, col):
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    nx, ny = -math.sin(ang), math.cos(ang)
    d.polygon([(a[0] + nx * wa / 2, a[1] + ny * wa / 2), (b[0] + nx * wb / 2, b[1] + ny * wb / 2),
               (b[0] - nx * wb / 2, b[1] - ny * wb / 2), (a[0] - nx * wa / 2, a[1] - ny * wa / 2)], fill=col)
    d.ellipse([a[0] - wa / 2, a[1] - wa / 2, a[0] + wa / 2, a[1] + wa / 2], fill=col)
    d.ellipse([b[0] - wb / 2, b[1] - wb / 2, b[0] + wb / 2, b[1] + wb / 2], fill=col)


def head_y(feet_y, r, sit=0.0, walk=0.0, phase=0.0):
    bob = -0.09 * walk * abs(math.sin(phase))
    return feet_y - (SOLE - 1.7 * sit + bob) * r


def figure(base, x, feet_y, r, walk=0.0, phase=0.0, dir=0, sit=0.0, arms="hang", photo=None, tremble=0.0,
           shadow=True, t=0.0, **spec):
    """Draw a full figure whose soles touch feet_y. r = head radius in px.

    walk 0..1 (stride), phase = walk-cycle angle, dir -1/0/+1 (left / towards camera / right),
    sit 0..1 (standing .. seated on a chair), arms: hang | photo | wring | cuffed | knees.
    """
    who = CAST[spec["who"]]
    oc = OUTFITS[spec.get("outfit", "hoodie")]
    skin = tuple(spec.get("skin", who["skin"]))
    if spec.get("pale"):
        skin = mix(skin, (214, 210, 200), 0.55)
    pants = PANTS.get(spec.get("outfit", "hoodie"), (50, 50, 60))
    shoe = SHOES.get(spec.get("outfit"), (30, 28, 30))
    k = r * SS
    hy = head_y(feet_y, r, sit, walk, phase)
    if shadow:
        sh = Image.new("RGBA", (int(4 * r), int(1.2 * r)), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([0.4 * r, 0.3 * r, 3.6 * r, 0.9 * r], fill=(0, 0, 0, 110))
        sh = sh.filter(ImageFilter.GaussianBlur(r * 0.12))
        base.alpha_composite(sh, (int(x - 2 * r), int(feet_y - 0.6 * r)))

    LW, LH = 6.0, 10.4
    ox, oy = 3.0, 1.7                      # head centre inside the layer, head units
    lay = Image.new("RGBA", (int(LW * k), int(LH * k)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)

    def P(u, v):
        return ((u + ox) * k, (v + oy) * k)

    bob = -0.09 * walk * abs(math.sin(phase))
    hip = HIP                                # torso does not change relative to the head
    foot_v = SOLE - 0.25 + bob - 1.7 * sit   # feet stay on the floor while the body sinks

    def leg(s, front_layer):
        p = phase + (0 if s < 0 else math.pi)
        hx = s * (0.38 if dir else 0.7)
        if dir:                                   # side walk: swing
            th = dir * 0.5 * math.sin(p) * walk
            kn = th - dir * 0.75 * max(0.0, math.cos(p)) * walk
            root = (hx, hip)
            knee = (root[0] + math.sin(th) * 1.75, root[1] + math.cos(th) * 1.75)
            foot = (knee[0] + math.sin(kn) * 1.65, knee[1] + math.cos(kn) * 1.65)
            foot = (foot[0], min(foot[1], foot_v))
        else:                                     # towards camera / standing / sitting
            lift = max(0.0, math.sin(p)) * 0.5 * walk
            root = (hx, hip)
            foot = (s * 0.66, foot_v - lift)
            kstand = (s * 0.68 + s * 0.1 * lift, hip + 1.75 - lift * 0.55)
            ksit = (s * 0.8, hip + 0.35)
            knee = (kstand[0] + (ksit[0] - kstand[0]) * sit, kstand[1] + (ksit[1] - kstand[1]) * sit)
        col = pants if s < 0 or dir else shade(pants, 0.82)
        if dir and s == -dir:
            col = shade(pants, 0.75)
        tw = 0.82 + 0.25 * sit
        _cap(d, P(*root), P(*knee), tw * k, (0.66 + 0.18 * sit) * k, col)
        _cap(d, P(*knee), P(foot[0], foot[1] - 0.05), 0.64 * k, 0.5 * k, col)
        fx = foot[0] + dir * 0.18
        d.ellipse([*P(fx - 0.36 - abs(dir) * 0.08, foot[1] - 0.12), *P(fx + 0.36 + abs(dir) * 0.08, foot[1] + 0.26)],
                  fill=shoe)
        d.ellipse([*P(fx - 0.3, foot[1] - 0.1), *P(fx + 0.3, foot[1] + 0.05)], fill=shade(shoe, 1.25))
        return root, knee

    legs = (-1, 1) if not dir else ((dir, -dir))
    knees = [leg(s, False) for s in legs]

    # torso
    kind = oc["kind"]
    torso(d, P, kind, oc, skin, spec.get("who"))
    if sit > 0.05:   # thighs come towards the camera: draw them over the jacket hem
        for s, (root, knee) in zip(legs, knees):
            col = pants
            _cap(d, P(root[0] * 0.9, root[1] - 0.15), P(*knee), (0.95 * sit + 0.1) * k, 0.8 * k, col)

    # arms
    sleeve_l, sleeve_r = oc["base"], oc["base"]
    hands = []
    for s in (-1, 1):
        sh_ = (s * 1.2, 1.8)
        p = phase + (math.pi if s < 0 else 0)
        jx, jy = shake_xy(t, tremble, 7 + s)
        if arms == "hang":
            if dir:
                a1 = -dir * 0.45 * math.sin(p) * walk + s * 0.08
                a2 = a1 + dir * 0.35 * walk
            else:
                a1 = s * 0.2 + 0.1 * walk * math.sin(p) * s
                a2 = s * 0.05 - 0.25 * walk * max(0.0, math.sin(p)) * s
        elif arms == "photo":
            continue
        elif arms in ("wring", "knees"):
            a1 = s * 0.06
            a2 = -s * (1.25 if arms != "knees" else 0.45)
        elif arms == "cuffed":
            a1, a2 = -s * 0.12, -s * 0.5
        else:
            a1, a2 = s * 0.14, s * 0.05
        col = sleeve_l if s < 0 else sleeve_r
        el = (sh_[0] + math.sin(a1) * 1.3, sh_[1] + math.cos(a1) * 1.3)
        hd = (el[0] + math.sin(a2) * 1.2 + jx * 0.03, el[1] + math.cos(a2) * 1.2 + jy * 0.03)
        edge = shade(col, 0.62)
        _cap(d, P(*sh_), P(*el), 0.64 * k, 0.56 * k, edge)
        _cap(d, P(*el), P(*hd), 0.56 * k, 0.5 * k, edge)
        _cap(d, P(*sh_), P(*el), 0.54 * k, 0.46 * k, col)
        _cap(d, P(*el), P(*hd), 0.46 * k, 0.4 * k, col)
        hands.append((s, hd))
    # head (portrait cropped under the neck), drawn over the collar
    pspec = {kk: v for kk, v in spec.items()}
    pspec["r"] = int(k)
    pspec["ext"] = (2.3, 1.5, 2.3, 1.42)
    if dir and "turn" not in spec:
        pspec["turn"] = dir * 0.6
        pspec["look"] = (dir * 0.8, 0.0)
    img, (ax, ay) = portrait(**pspec)
    tx, ty = shake_xy(t, tremble * 0.5, 3)
    lay.alpha_composite(img, (int(ox * k - ax + tx * k * 0.02), int(oy * k - ay + ty * k * 0.02)))
    collar(d, P, kind, oc, skin, spec.get("who"))
    if arms != "cuffed" and arms != "photo":
        for s, hd in hands:
            hc = skin
            d.ellipse([*P(hd[0] - 0.27, hd[1] - 0.22), *P(hd[0] + 0.27, hd[1] + 0.3)], fill=hc)
            d.ellipse([*P(hd[0] - 0.33 * s - 0.08, hd[1] - 0.12), *P(hd[0] - 0.33 * s + 0.08, hd[1] + 0.12)],
                      fill=hc)
    out = lay.resize((int(LW * r), int(LH * r)), Image.LANCZOS)
    base.alpha_composite(out, (int(x - ox * r), int(hy - oy * r)))
    if photo is not None and arms == "photo":
        shs = ((x - 1.2 * r, hy + 1.85 * r), (x + 1.2 * r, hy + 1.85 * r))
        photo_hold(base, x, hy + (3.55 if sit < 0.5 else 3.85) * r, photo, 2.1 * r, skin, oc["base"], shs, rot=3,
                   t=t, tremble=tremble)
    return hy


def torso(d, P, kind, oc, skin, who):
    base, dark = oc["base"], oc["dark"]
    bot = 5.55 if kind == "coat" else HIP + 0.2
    shape = [(-0.42, 1.3), (0.42, 1.3), (1.0, 1.42), (1.24, 1.66), (1.28, 2.4), (1.16, 3.4), (1.14, bot),
             (-1.14, bot), (-1.16, 3.4), (-1.28, 2.4), (-1.24, 1.66), (-1.0, 1.42)]
    d.polygon([P(*q) for q in shape], fill=base)
    if kind in ("hoodie",):
        d.polygon([P(*q) for q in [(-0.7, 3.2), (0.7, 3.2), (0.85, 4.1), (-0.85, 4.1)]], fill=shade(base, 0.85))
        d.rectangle([*P(-1.14, 4.15), *P(1.14, 4.4)], fill=shade(base, 0.75))
    elif kind in ("jacket", "wool"):
        d.line([P(0, 1.9), P(0, bot)], fill=shade(dark, 0.7), width=max(1, int(0.04 * (P(1, 0)[0] - P(0, 0)[0]))))
        d.rectangle([*P(-1.14, bot - 0.25), *P(1.14, bot)], fill=shade(base, 0.7))
    elif kind == "scrubs":
        d.polygon([P(*q) for q in [(0.35, 2.5), (0.95, 2.5), (0.95, 3.0), (0.35, 3.0)]], fill=shade(dark, 0.9))
        d.rectangle([*P(-1.14, bot - 0.1), *P(1.14, bot)], fill=shade(base, 0.8))
    elif kind == "coat":
        d.line([P(0.02, 2.3), P(0.02, bot)], fill=shade(dark, 0.85), width=max(1, int(0.03 * (P(1, 0)[0] - P(0, 0)[0]))))
        d.polygon([P(*q) for q in [(-0.95, 2.55), (-0.45, 2.55), (-0.45, 2.85), (-0.95, 2.85)]], fill=(250, 252, 255))
        d.polygon([P(*q) for q in [(-0.95, 2.55), (-0.45, 2.55), (-0.45, 2.63), (-0.95, 2.63)]], fill=(60, 110, 170))
        for y in (4.2, 4.6):
            d.rectangle([*P(-0.95, y), *P(-0.45, y + 0.05)], fill=shade(base, 0.85))
    elif kind == "knit":
        for y in (2.6, 3.3, 4.0):
            d.line([P(-1.2, y), P(1.2, y)], fill=shade(base, 0.9), width=max(1, int(0.02 * (P(1, 0)[0] - P(0, 0)[0]))))
    elif kind == "cardigan":
        d.polygon([P(*q) for q in [(-0.42, 1.36), (0.0, 2.3), (0.0, bot), (-0.12, bot)]], fill=dark)
        for y in (2.6, 3.1, 3.6):
            d.ellipse([*P(0.0, y - 0.045), *P(0.09, y + 0.045)], fill=(110, 88, 66))


def collar(d, P, kind, oc, skin, who):
    base, dark = oc["base"], oc["dark"]
    if kind == "hoodie":
        d.polygon([P(*q) for q in [(-0.7, 1.32), (-0.3, 1.24), (0.3, 1.24), (0.7, 1.32), (0.5, 1.62), (-0.5, 1.62)]],
                  fill=dark)
        for sx in (-0.18, 0.2):
            d.line([P(sx, 1.55), P(sx * 1.15, 2.35)], fill=(220, 220, 214), width=max(1, int((P(1, 0)[0] - P(0, 0)[0]) * 0.035)))
    elif kind in ("jacket", "wool"):
        d.polygon([P(*q) for q in [(-0.3, 1.32), (0.3, 1.32), (0.0, 2.0)]], fill=(44, 62, 92) if who == "bro" else (40, 40, 44))
        d.polygon([P(*q) for q in [(-0.72, 1.3), (-0.36, 1.25), (-0.18, 1.95), (-0.56, 2.15)]], fill=dark)
        d.polygon([P(*q) for q in [(0.72, 1.3), (0.36, 1.25), (0.18, 1.95), (0.56, 2.15)]], fill=dark)
    elif kind == "scrubs":
        d.polygon([P(*q) for q in [(-0.42, 1.36), (0.42, 1.36), (0.0, 2.0)]], fill=skin)
        d.line([P(-0.46, 1.34), P(0.0, 2.05), P(0.46, 1.34)], fill=dark, width=max(1, int((P(1, 0)[0] - P(0, 0)[0]) * 0.05)))
    elif kind == "coat":
        d.polygon([P(*q) for q in [(-0.45, 1.36), (0.45, 1.36), (0.0, 2.35)]], fill=(44, 62, 92))
        d.polygon([P(*q) for q in [(-0.45, 1.36), (0.0, 2.35), (-0.8, 2.2)]], fill=shade(base, 0.92))
        d.polygon([P(*q) for q in [(0.45, 1.36), (0.0, 2.35), (0.8, 2.2)]], fill=shade(dark, 0.95))
        w = max(1, int((P(1, 0)[0] - P(0, 0)[0]) * 0.04))
        d.line([P(-0.38, 1.45), P(-0.65, 2.1), P(-0.5, 2.7)], fill=(70, 74, 84), width=w)
        d.line([P(0.38, 1.45), P(0.6, 2.0)], fill=(70, 74, 84), width=w)
    elif kind == "cardigan":
        d.polygon([P(*q) for q in [(-0.4, 1.34), (0.4, 1.34), (0.0, 2.2)]], fill=(236, 230, 220))
    elif kind == "knit":
        d.ellipse([*P(-0.5, 1.12), *P(0.5, 1.62)], fill=shade(base, 0.8))
        d.ellipse([*P(-0.42, 1.16), *P(0.42, 1.56)], fill=(246, 242, 236))
        d.polygon([P(*q) for q in [(-0.32, 1.28), (0.32, 1.28), (0.0, 1.5)]], fill=skin)
    elif kind == "shirt":
        d.polygon([P(*q) for q in [(-0.4, 1.34), (0.4, 1.34), (0.2, 1.7), (-0.2, 1.7)]], fill=dark)


def _grip(d, E, s, S, skin, sleeve, elbow):
    """One hand holding a photo by its side edge E (s=-1 left edge, +1 right edge), seen from the front:
    back of the hand just outside the edge, four fingers lying side by side on the front of the photo,
    pointing inwards (thumb hidden behind the photo). S = hand size in px."""
    sk_d, sk_dd = shade(skin, 0.85), shade(skin, 0.6)
    ex, ey = E
    wr = (ex + s * 0.42 * S, ey + 0.32 * S)
    # forearm sleeve + cuff
    _cap(d, elbow, wr, 0.74 * S, 0.56 * S, shade(sleeve, 0.66))
    _cap(d, elbow, wr, 0.67 * S, 0.49 * S, sleeve)
    # wrist + back of the hand (outside the photo edge)
    hb = (ex + s * 0.16 * S, ey)
    _cap(d, wr, hb, 0.36 * S, 0.44 * S, sk_dd)
    _cap(d, wr, hb, 0.3 * S, 0.38 * S, skin)
    _cap(d, (wr[0] + s * 0.03 * S, wr[1] + 0.05 * S), (wr[0] - s * 0.01 * S, wr[1] - 0.02 * S),
         0.5 * S, 0.5 * S, shade(sleeve, 0.85))
    # four fingers, index on top, little finger at the bottom, slightly curled over the edge
    lens = (0.3, 0.33, 0.31, 0.25)
    for i, ln in enumerate(lens):
        fy = ey - 0.2 * S + i * 0.135 * S
        f0 = (ex + s * 0.12 * S, fy)
        f1 = (ex - s * (ln - 0.06) * S, fy + 0.015 * S)
        wd = (0.15 if i < 3 else 0.13) * S
        _cap(d, f0, f1, wd + 0.04 * S, wd + 0.035 * S, sk_dd)
        _cap(d, f0, f1, wd, wd - 0.005 * S, skin if i % 2 == 0 else mix(skin, sk_d, 0.35))
        nx = f1[0] + s * 0.035 * S
        d.ellipse([nx - 0.045 * S, f1[1] - 0.035 * S, nx + 0.045 * S, f1[1] + 0.035 * S],
                  fill=mix(skin, (255, 236, 230), 0.6))
        kx = ex + s * 0.02 * S                          # knuckle crease where the finger bends over the edge
        d.line([(kx, fy - 0.045 * S), (kx, fy + 0.045 * S)], fill=sk_d, width=max(1, int(0.022 * S)))


def photo_hold(base, cx, cy, photo, pw, skin, sleeve, shoulders=None, rot=0.0, t=0.0, tremble=0.0):
    """Two real hands holding a photo (centre cx, cy, width pw px). shoulders = ((lx, ly), (rx, ry)) or None."""
    ph = photo.resize((int(pw), int(pw * photo.height / photo.width)), Image.BICUBIC)
    jx, jy = shake_xy(t, tremble, 5)
    cx, cy = cx + jx, cy + jy
    S = pw * 0.31
    hw, hh = ph.width / 2, ph.height / 2
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def R(u, v):   # point in photo space -> screen
        return (cx + u * ca + v * sa, cy - u * sa + v * ca)
    edges = {s: R(s * hw, hh * 0.28) for s in (-1, 1)}
    elbows = {s: (edges[s][0] + s * 0.9 * S, edges[s][1] + 0.2 * S) for s in (-1, 1)}
    pts = [(cx - hw, cy - hh), (cx + hw, cy + hh)] + list(elbows.values()) + list(edges.values())
    if shoulders:
        pts += list(shoulders)
    m = 0.8 * S
    x0, y0 = min(p[0] for p in pts) - m, min(p[1] for p in pts) - m
    x1, y1 = max(p[0] for p in pts) + m, max(p[1] for p in pts) + m
    k = SS
    lay = Image.new("RGBA", (int((x1 - x0) * k), int((y1 - y0) * k)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)

    def L(p):
        return ((p[0] - x0) * k, (p[1] - y0) * k)
    if shoulders:
        for s, sp in zip((-1, 1), shoulders):
            col = sleeve
            _cap(d, L(sp), L(elbows[s]), 0.95 * S * k, 0.78 * S * k, shade(col, 0.66))
            _cap(d, L(sp), L(elbows[s]), 0.87 * S * k, 0.7 * S * k, col)
    # photo with soft drop shadow
    pr = ph.convert("RGBA").resize((ph.width * k, ph.height * k), Image.BICUBIC).rotate(rot, expand=True,
                                                                                          resample=Image.BICUBIC)
    shd = Image.new("RGBA", pr.size, (0, 0, 0, 0))
    shd.putalpha(pr.getchannel("A").point(lambda v: int(v * 0.35)))
    shd = shd.filter(ImageFilter.GaussianBlur(6 * k))
    px, py = int((cx - x0) * k - pr.width / 2), int((cy - y0) * k - pr.height / 2)
    lay.alpha_composite(shd, (px + 4 * k, py + 8 * k))
    lay.alpha_composite(pr, (px, py))
    for s in (-1, 1):
        _grip(d, L(edges[s]), s, S * k, skin, sleeve, L(elbows[s]))
    out = lay.resize((int(x1 - x0), int(y1 - y0)), Image.LANCZOS)
    base.alpha_composite(out, (int(x0), int(y0)))


def shake_xy(t, amp, seed=1):
    if amp <= 0:
        return 0.0, 0.0
    return (amp * math.sin(t * 47 + seed * 1.7) * math.sin(t * 13 + seed),
            amp * math.sin(t * 41 + seed * 2.3) * math.cos(t * 11 + seed))


if __name__ == "__main__":
    import sys
    c = Image.new("RGBA", (1600, 900), (200, 204, 208, 255))
    x = 120
    for i, (kw) in enumerate([dict(), dict(walk=1, phase=0.8), dict(walk=1, phase=2.4), dict(walk=1, phase=1.2, dir=1),
                               dict(walk=1, phase=3.5, dir=-1), dict(sit=1, arms="photo"), dict(sit=0.5),
                               dict(arms="wring")]):
        who = ["du", "bro", "mom", "du", "bro", "mom", "du", "bro"][i]
        outfit = ["jacket", "coat", "cardigan", "scrubs", "wool", "cardigan", "scrubs", "wool"][i]
        figure(c, x, 820, 85, who=who, outfit=outfit, expr="sad", **kw)
        x += 195
    c.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/figs.png")
