"""Glossy hearts and the hospital bed with all its devices."""
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import cars
from cars import gfill
from cast import INK, curve, person, spline

N = 440                                   # heart master, 200 x 200 local units


def _heart_pts(k=1.0):
    a = np.linspace(0, math.tau, 140)
    x = 2.95 * k * 16 * np.sin(a) ** 3
    y = -2.95 * k * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a) + 2.4)
    return [((u + 100) * N / 200, (v + 100) * N / 200) for u, v in zip(x, y)]


def _mask(pts, blur=0):
    m = Image.new("L", (N, N), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur)) if blur else m


def _body(stops):
    """domed glass look: light from the upper left, dark rim, soft bounce light below"""
    yy, xx = np.mgrid[0:N, 0:N] / N
    d = np.clip(np.hypot(xx - .38, yy - .36) / .46, 0, 1)
    g = np.stack([np.interp(d, [s[0] for s in stops], [s[1][k] for s in stops]) for k in range(3)], -1)
    edge = np.asarray(_mask(_heart_pts(.86), 16), np.float32)[..., None] / 255
    im = Image.fromarray((g * (.55 + .45 * edge)).clip(0, 255).astype(np.uint8))
    lo = ImageChops.subtract(_mask(_heart_pts(.9), 5), _mask([(x - 9, y - 13) for x, y in _heart_pts(.9)], 7))
    im.paste(tuple(min(255, int(v * 1.15) + 20) for v in stops[0][1]), (0, 0, N, N), lo.point(lambda v: int(v * .55)))
    return im


@lru_cache(maxsize=2)
def _master(lost):
    out = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    if not lost:
        out.paste((255, 40, 70, 255), (0, 0, N, N), _mask(_heart_pts(1.02), 26).point(lambda v: int(v * .5)))          # aura
        body = _body([(0, (255, 128, 140)), (.4, (250, 42, 72)), (1, (150, 0, 40))])
        rim = Image.new("RGBA", (N, N), (74, 0, 20, 255))
        out = Image.alpha_composite(out, Image.composite(rim, Image.new("RGBA", (N, N)), _mask(_heart_pts(1.07), 1)))
        body.putalpha(_mask(_heart_pts(1.0), 1))
        out = Image.alpha_composite(out, body)
        s = Image.new("L", (N, N), 0)                                                                                  # window reflection
        d = ImageDraw.Draw(s)
        d.ellipse([128, 134, 200, 176], fill=235)
        s = s.rotate(32, center=(164, 155)).filter(ImageFilter.GaussianBlur(4))
        ImageDraw.Draw(s).ellipse([118, 196, 134, 214], fill=190)
        hi = Image.new("RGBA", (N, N), (255, 255, 255, 0))
        hi.putalpha(s.filter(ImageFilter.GaussianBlur(2)))
        return Image.alpha_composite(out, hi)
    zig = [(222, 0), (222, 128), (250, 178), (196, 226), (244, 276), (206, 326), (222, N)]
    body = _body([(0, (132, 142, 172)), (.45, (72, 80, 106)), (1, (30, 34, 50))])
    for s in (-1, 1):                                                                                                  # two halves drifting apart
        half = Image.new("L", (N, N), 0)
        ImageDraw.Draw(half).polygon(zig + ([(0, N), (0, 0)] if s < 0 else [(N, N), (N, 0)]), fill=255)
        p = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        p.paste((12, 13, 22, 255), (0, 0, N, N), ImageChops.multiply(_mask(_heart_pts(1.07), 1), half))
        b = body.copy()
        ImageDraw.Draw(b).line(zig, fill=(176, 188, 220), width=9)
        p.paste(b, (0, 0), ImageChops.multiply(_mask(_heart_pts(1.0), 1), half))
        out = Image.alpha_composite(out, p.rotate(-s * 6, Image.BICUBIC, center=(220, 380), translate=(s * 9, 0)))
    return out


@lru_cache(maxsize=64)
def _heart_at(px, lost):
    return _master(lost).resize((px, px), Image.LANCZOS)


def heart(c, x, y, s, lost=False):
    """glossy heart, about 94 x 88 local units at s = 1"""
    q = c.at(x, y, s)
    g = _heart_at(max(4, round(200 * q.s)), lost)
    p = (round(q.ox - g.width / 2), round(q.oy - g.height / 2))
    if c.im.mode == "RGBA":
        lay = Image.new("RGBA", c.im.size, (0, 0, 0, 0))
        lay.paste(g, p)
        c.im.paste(Image.alpha_composite(c.im, lay), (0, 0))
    else:
        c.im.paste(g, p, g)


# ---------------------------------------------------------------- hospital
PLASTER, PLASTER_D = (240, 241, 236), (198, 203, 208)
TUBE = (150, 214, 236)


def cast_tube(c, pts, w):
    """plaster cast with wrapped layers"""
    c.line(pts, INK, w + 12)
    c.line(pts, PLASTER, w)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) // 20))
        L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        for i in range(n):
            u = (i + .5) / n
            x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            h = w * .42
            c.line([(x - uy * h - ux * 5, y + ux * h - uy * 5), (x + uy * h + ux * 5, y - ux * h + uy * 5)], PLASTER_D, 3)


def arm_cast(c):
    """viewer's left arm in plaster, held by a sling"""
    c.line([(-66, -262), (52, -394)], INK, 24)
    c.line([(-66, -262), (52, -394)], (52, 96, 156), 15)
    cast_tube(c, [(-94, -346), (-104, -246), (8, -226)], 48)
    c.ell(42, -222, 19, 18, (238, 196, 154), INK, 5)
    c.line([(34, -230), (54, -228)], (196, 146, 106), 3)
    c.line([(-58, -248), (-50, -232)], (226, 60, 70), 4)                    # friends wrote on it
    doodle = spline([(-28, -228), (-37, -238), (-34, -245), (-28, -241), (-22, -245), (-19, -238)], 5)
    c.poly(doodle, (226, 60, 70), None)


def neck_brace(c):
    gfill(c, spline([(-60, -414), (0, -398), (60, -414), (66, -388), (52, -364), (0, -356), (-52, -364), (-66, -388)], 6),
          [(-414, (236, 226, 206)), (-356, (184, 170, 146))], INK, 6)
    c.line([(-54, -386), (0, -376), (54, -386)], (160, 146, 124), 4)


def monitor(c, x0, y0, x1, y1, t):
    """vital signs: ECG, oxygen curve and numbers"""
    c.rr(x0 - 8, y0 - 8, x1 + 8, y1 + 8, 16, (44, 50, 70), INK, 6)
    c.rr(x0, y0, x1, y1, 9, (3, 9, 13), None)
    xs = x1 - (x1 - x0) * .33
    beat = t * 1.6
    for yb, amp, col, kind in ((y0 + (y1 - y0) * .4, .3, (76, 240, 140), 0), (y0 + (y1 - y0) * .78, .13, (84, 204, 255), 1)):
        pts, a = [], amp * (y1 - y0)
        sweep = (t * .42) % 1
        for i in range(61):
            u = i / 60
            if abs((u - sweep + .5) % 1 - .5) < .04:
                if len(pts) > 1:
                    c.line(pts, col, 4)
                pts = []
                continue
            q = (u * 2.4) % 1
            v = (math.exp(-((q - .5) / .035) ** 2) - .32 * math.exp(-((q - .57) / .03) ** 2) + .16 * math.exp(-((q - .78) / .07) ** 2)) if kind == 0 \
                else math.sin(q * math.pi) ** 2 + .3 * math.sin(q * math.pi * 2)
            pts.append((x0 + 10 + (xs - x0 - 14) * u, yb - a * v))
        if len(pts) > 1:
            c.line(pts, col, 4)
    on = beat % 1 < .25
    c.text((xs + x1) / 2, y0 + (y1 - y0) * .29, "96", cars.FONT, (y1 - y0) * .34, (150, 255, 190) if on else (76, 240, 140))
    c.text((xs + x1) / 2, y0 + (y1 - y0) * .72, "91", cars.FONT, (y1 - y0) * .27, (84, 204, 255))


def iv_stand(c, x, t, hand):
    """drip with two bags, pump and the line to the hand"""
    c.line([(x, -770), (x, -70)], INK, 17)
    c.line([(x, -770), (x, -70)], (158, 166, 184), 9)
    c.line([(x - 44, -748), (x - 44, -764), (x + 44, -764), (x + 44, -748)], INK, 13)
    c.line([(x - 44, -748), (x - 44, -764), (x + 44, -764), (x + 44, -748)], (158, 166, 184), 7)
    for s, liquid, h in ((-1, (150, 208, 240), .72), (1, (196, 30, 44), .55)):
        bx = x + s * 44
        c.rr(bx - 34, -746, bx + 34, -636, 14, (222, 234, 244), INK, 5)
        c.rr(bx - 29, -636 - 104 * h, bx + 29, -641, 10, liquid, None)
        c.line([(bx - 21, -732), (bx - 21, -660)], (255, 255, 255), 5)
        c.rr(bx - 9, -636, bx + 9, -598, 6, (226, 238, 246), INK, 4)
        d = (t * 1.3 + (.5 if s > 0 else 0)) % 1
        c.ell(bx, -630 + 26 * d, 4, 5, liquid, None)
    c.line(curve([(x - 44, -598), (x - 48, -540), (x - 18, -500), (x - 12, -470)], 8), TUBE, 6)
    c.line(curve([(x + 44, -598), (x + 48, -540), (x + 18, -500), (x + 12, -470)], 8), (214, 70, 80), 6)
    c.rr(x - 50, -474, x + 50, -372, 12, (206, 214, 228), INK, 6)                              # pump
    c.rr(x - 38, -462, x + 38, -424, 6, (6, 22, 26), None)
    c.text(x, -443, "12,5", cars.FONT, 27, (110, 240, 190))
    for i, col in enumerate(((70, 220, 120), (250, 190, 50), (236, 70, 60))):
        c.ell(x - 26 + i * 26, -398, 8, 8, col if i or int(t * 2) % 2 else (30, 90, 56), INK, 3)
    hx, hy = hand
    c.line(curve([(x - 14, -372), (x - 24, -300), (hx + 40, hy - 40), (hx, hy)], 10), TUBE, 6)


def toes(c, pts, r):
    for x, y, k in pts:
        c.ell(x, y, r * k, r * k, (238, 196, 154), INK, 5)
        c.arc(x + r * .1, y - r * .2, r * k * .5, r * k * .45, 200, 340, (250, 226, 200), 3.5)


def foot_front(c, x, y):
    """plaster foot seen from the front (sole towards us), held by a sling"""
    for s in (-1, 1):
        for w, col in ((7, INK), (3.5, (214, 206, 186))):
            c.line([(x + s * 45, y + 34), (164, -596)], col, w)
    c.line(curve([(x - 47, y + 22), (x, y + 78), (x + 47, y + 22)]), INK, 25)
    c.line(curve([(x - 47, y + 22), (x, y + 78), (x + 47, y + 22)]), (52, 96, 156), 16)
    toes(c, [(x - 27, y - 57, 1.25), (x - 4, y - 63, .95), (x + 15, y - 59, .85), (x + 31, y - 51, .75)], 14)
    sole = spline([(x - 44, y - 34), (x - 20, y - 54), (x + 16, y - 52), (x + 42, y - 32), (x + 38, y + 14), (x + 30, y + 58), (x, y + 72), (x - 28, y + 58),
                   (x - 36, y + 14)], 8)
    gfill(c, sole, [(y - 54, (250, 250, 246)), (y + 72, (190, 196, 206))], INK, 7)
    for i in range(5):
        c.line([(x - 34, y - 26 + i * 19), (x + 34, y - 34 + i * 19)], PLASTER_D, 3)
    c.ell(164, -600, 13, 13, (158, 166, 184), INK, 5)


HIP, TILT, SIZE = (470, 1170), math.radians(38), 1.15


def on_body(x, y):
    """point of the upright figure -> scene position of the reclining one"""
    u, v = x * SIZE, (y + 190) * SIZE
    return HIP[0] + u * math.cos(TILT) + v * math.sin(TILT), HIP[1] - u * math.sin(TILT) + v * math.cos(TILT)


def patient_side(c, t, eye, mth, look):
    """Dennis from the side: raised backrest, leg in traction, everything wired up. Scene coordinates 1080 x 1920."""
    steel, rope = (158, 166, 184), (214, 206, 186)
    def bar(p, wd, col=steel):  # noqa: E306
        c.line(p, INK, wd + 8)
        c.line(p, col, wd)
    monitor(c, 62, 470, 372, 654, t)
    c.rr(196, 662, 238, 700, 4, (44, 50, 70), INK, 5)
    iv_stand(c.at(590, 1336), 0, t, (-120, -330))
    bar([(1024, 1340), (1024, 560), (770, 560)], 16)                                           # traction frame
    for x in (64, 1024):                                                                       # bed legs with castors
        bar([(x, 1300), (x, 1410)], 16)
        c.ell(x, 1424, 19, 19, (40, 44, 58), INK, 6)
    c.rr(38, 900, 82, 1330, 18, (112, 122, 150), INK, 8)
    c.rr(1002, 1090, 1046, 1330, 18, (112, 122, 150), INK, 8)
    gfill(c, [(404, 1240), (104, 856), (62, 888), (110, 1000), (300, 1240)], [(856, (206, 214, 230)), (1240, (150, 160, 184))], INK, 7)
    c.rr(84, 1222, 1004, 1294, 26, (222, 228, 240), INK, 8)                                    # mattress
    c.rr(60, 1286, 1026, 1330, 12, (92, 102, 136), INK, 8)
    gfill(c, spline([(86, 862), (150, 772), (260, 760), (330, 830), (322, 940), (236, 1024), (150, 1010), (92, 950)], 8),
          [(760, (252, 253, 255)), (1024, (186, 196, 216))], INK, 7)                           # pillow
    # healthy leg under the blanket
    gfill(c, spline([(398, 1262), (412, 1176), (500, 1128), (600, 1118), (700, 1136), (820, 1172), (930, 1164), (984, 1122), (1010, 1180), (1012, 1268), (700, 1280)], 8),
          [(1118, (86, 124, 190)), (1280, (42, 68, 120))], INK, 8)
    for p in ([(640, 1180), (690, 1212), (700, 1256)], [(850, 1196), (836, 1226), (846, 1262)], [(944, 1190), (930, 1220), (934, 1256)]):
        c.line(curve(p), (44, 70, 122), 5)
    # traction: sling, rope over two pulleys, weight
    sw = math.sin(t * 1.5) * 4
    for x in (766, 848):
        for wd, col in ((8, INK), (4, rope)):
            c.line([(x, 996), (806, 760)], col, wd)
    for wd, col in ((9, INK), (5, rope)):
        c.line([(806, 760), (806, 582), (966, 582), (966 + sw, 726)], col, wd)
    for x in (806, 966):
        c.ell(x, 580, 21, 21, (196, 204, 220), INK, 6)
        c.ell(x, 580, 6, 6, INK, None)
    c.rr(928 + sw, 726, 1004 + sw, 806, 10, (74, 82, 104), INK, 6)
    c.text(966 + sw, 767, "5 kg", cars.FONT, 27, (236, 240, 248))
    # broken leg: thigh, bent knee, shin, foot
    toes(c, [(944, 846, 1.6), (921, 842, 1.2), (901, 846, 1.05), (884, 853, .95)], 14)
    cast_tube(c, [(886, 994), (912, 884)], 78)
    cast_tube(c, [(500, 1172), (668, 1040)], 108)
    cast_tube(c, [(668, 1040), (886, 992)], 88)
    c.arc(668, 1042, 34, 34, 190, 300, PLASTER_D, 4)
    c.line([(640, 1022), (700, 1052)], PLASTER_D, 3)
    for x in (766, 848):
        c.line([(x - 3, 964), (x + 5, 1056)], INK, 27)
        c.line([(x - 3, 964), (x + 5, 1056)], (52, 96, 156), 18)
    k = c.s
    n = int(1040 * k)
    lay = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    q = cars.Cv(lay, n / 2, n / 2 + 190 * SIZE * k, SIZE * k)
    br = math.sin(t * 2.6 + 5) * 3
    person(q, "jonas", t=t, legs=False, eye=eye, mth=mth, bandage=True, brow="worry", look=look, shadow=False, hurt=True, bed=True, la=None, ra=(16, 4))
    for x, y in ((-34, -338), (36, -338), (0, -300)):
        q.ell(x, y, 13, 13, (244, 246, 250), INK, 4)
        q.ell(x, y, 5, 5, (120, 126, 140), None)
    arm_cast(q.at(0, br * .5))
    q.rr(50, -226, 76, -210, 5, (230, 236, 244), INK, 4)
    q.ell(68, -218, 4, 4, (255, 40, 40) if int(t * 3.2) % 2 else (120, 20, 20), None)
    lay = lay.rotate(math.degrees(TILT), Image.BICUBIC)
    c.im.paste(lay, (round(c.ox + HIP[0] * k - n / 2), round(c.oy + HIP[1] * k - n / 2)), lay)
    for i, (x, y, col) in enumerate(((-34, -338, (76, 240, 140)), (36, -338, (250, 200, 60)), (0, -300, (236, 80, 70)))):
        x0, y0 = on_body(x, y)                                                                 # leads run past the head on the right
        p = curve([(x0, y0), (x0 + 46, y0 - 50), (436 + i * 12, 880), (424 + i * 12, 760), (396 + i * 5, 690), (384, 636 - i * 24)], 10)
        c.line(p, INK, 7)
        c.line(p, col, 4)
    ax, ay = on_body(92, -262)                                                                 # drip in the arm
    c.line(curve([(574, 966), (556, 1030), (ax + 40, ay - 26), (ax, ay)]), INK, 9)
    c.line(curve([(574, 966), (556, 1030), (ax + 40, ay - 26), (ax, ay)]), TUBE, 5)
    c.rr(ax - 17, ay - 14, ax + 17, ay + 14, 4, (244, 246, 250), INK, 4)


def patient(c, t, eye, mth, look):
    """Dennis in bed: plaster, brace, drip, oxygen, ECG. Origin like person()."""
    br = math.sin(t * 2.6 + 5) * 3
    c.line([(164, -790), (164, -600)], INK, 15)
    c.line([(164, -790), (164, -600)], (158, 166, 184), 8)                                                # frame that holds the leg
    iv_stand(c, 272, t, (112, -316))
    c.rr(-214, -590, 214, -240, 48, (120, 128, 148), INK, 8)
    c.rr(-196, -574, 196, -240, 42, (224, 229, 240), None)
    gfill(c, spline([(-168, -556), (0, -572), (168, -556), (176, -430), (140, -380), (-140, -380), (-176, -430)], 6),
          [(-570, (250, 251, 255)), (-380, (190, 198, 216))], (150, 158, 180), 4)
    person(c, "jonas", t=t, legs=False, eye=eye, mth=mth, bandage=True, brow="worry", look=look, shadow=False, hurt=True, bed=True, la=None)
    monitor(c, -206, -830, 50, -676, t)
    for i, (x, y, col) in enumerate(((-34, -338, (76, 240, 140)), (36, -338, (250, 200, 60)), (0, -300, (236, 80, 70)))):   # ECG leads, past the head
        p = curve([(x, y), (x * .5 - 50, y + 24 + i * 4), (-128 - i * 9, -372), (-150 - i * 10, -500), (-136 - i * 14, -610), (-140 - i * 18, -670)], 10)
        c.line(p, INK, 7)
        c.line(p, col, 4)
    for x, y in ((-34, -338), (36, -338), (0, -300)):
        c.ell(x, y, 13, 13, (244, 246, 250), INK, 4)
        c.ell(x, y, 5, 5, (120, 126, 140), None)
    arm_cast(c.at(0, br * .5))
    c.poly(spline([(-226, -221), (-95, -196), (95, -196), (226, -221), (234, -74), (-234, -74)], 8), (54, 84, 138), INK, 8)
    gfill(c, spline([(-222, -217), (-95, -192), (95, -192), (222, -217), (226, -178), (95, -156), (-95, -156), (-226, -178)], 8),
          [(-217, (236, 240, 248)), (-156, (186, 196, 216))], INK, 4)                          # folded sheet
    c.line(curve([(240, -350), (180, -372), (112, -316)]), TUBE, 6)                           # needle in the arm
    c.rr(92, -330, 124, -302, 4, (244, 246, 250), INK, 4)
    c.rr(50, -226, 76, -210, 5, (230, 236, 244), INK, 4)                                       # finger clip
    c.ell(68, -218, 4, 4, (255, 40, 40) if int(t * 3.2) % 2 else (120, 20, 20), None)
    foot_front(c, 134 + math.sin(t * 1.4) * 2, -232)
    c.rr(-244, -95, 244, -53, 10, (92, 102, 136), INK, 8)
