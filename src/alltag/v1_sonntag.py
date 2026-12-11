"""Video 1 – "Sonntag am Fenster" (~38 s, 1080x1920, 30 fps, no voice).

    python3 v1_sonntag.py                 # -> ../../alltag-01-sonntag-am-fenster.mp4
    python3 v1_sonntag.py preview 0 4 10  # stills -> ../../build/stills/

All names and details are invented (privacy): the daughter is "Monika H.",
the certificate is a generic sheet without any authority's design.
"""
import math
import sys
from functools import lru_cache

from PIL import Image, ImageDraw

from engine import (add, idle, move, CREAM, F_BOLD, F_HAND, F_MED, H, HAIR_BROWN, JACKET, OUT, SKIN, SKIN_M, SS, W, WHITE, WOOD,
                    WOOD_D, WOOD_L, YELLOW, Pen, ROOT, Video, begleiter, bezier, cake, camera, clamp01, cup,
                    curtain, draw_brooch, ease_back, ease_io, ease_out, font, keys, lerp, lerp_col, new_world,
                    oma, oma_back, photo_frame, prog, sparkle, steam, teapot, wallpaper, window)

OUTFILE = ROOT / "alltag-01-sonntag-am-fenster.mp4"
DUR = 38.0
DRESS = (88, 70, 136)

CAPTIONS = [
    (0.0, 3.0, "Jeden Sonntag deckt sie den Tisch für ihre Tochter."),
    (3.0, 5.6, "Sie ist 92. Die Tochter hat nie abgesagt."),
    (5.6, 8.0, "Sie ist nur nie *gekommen.*"),
    (8.0, 13.0, "Drei Jahre lang. Jeden Sonntag."),
    (13.0, 16.0, "Ich war *wütend* auf diese Tochter."),
    (16.0, 19.0, "Ich wollte sie anrufen."),
    (19.0, 22.2, "Im Schrank fand ich ihre Nummer."),
    (22.2, 25.0, "Und eine *Sterbeurkunde.*"),
    (25.0, 28.0, "Ihre Tochter ist seit 12 Jahren *tot.*"),
    (28.0, 31.0, "Gestorben an einem *Sonntag.*"),
    (31.0, 35.0, "Sie weiß es. Sie deckt *trotzdem.*"),
    (35.0, 38.0, "Und du hast auch zuerst über die Tochter geurteilt, oder?"),
]


# --------------------------------------------------------------- scene 1
MIR = (560, 830, 300, 400)     # mirror centre x, y, rx, ry


@lru_cache(maxsize=1)
def bedroom_bg():
    im = new_world()
    p = Pen(im)
    wallpaper(p, (234, 216, 198), (227, 205, 184))
    cx, cy, rx, ry = MIR
    # dresser
    p.rect(-10, 1470, W + 10, 1530, WOOD_L)
    p.rect(-10, 1530, W + 10, H + 10, WOOD)
    for y in (1640, 1800):
        p.line([(20, y), (W - 20, y)], WOOD_D, 5)
        for x in (300, 780):
            p.ell(x, y - 60, 14, 14, (226, 182, 86), w=4)
    # mirror frame
    p.ell(cx, cy, rx + 40, ry + 40, (206, 164, 86))
    p.ell(cx, cy, rx + 16, ry + 16, (172, 130, 60))
    for i in range(16):
        a = i / 16 * math.pi * 2
        p.ell(cx + math.cos(a) * (rx + 28), cy + math.sin(a) * (ry + 28), 7, 7, (232, 196, 120), w=0)
    # jewellery box + perfume + photo of the daughter (foreshadowing)
    p.rect(70, 1390, 250, 1480, (150, 40, 60), r=8)
    p.rect(60, 1370, 260, 1400, (176, 56, 76), r=8)
    p.ell(330, 1440, 30, 40, (190, 220, 230))
    p.rect(318, 1380, 342, 1402, (226, 182, 86))
    photo_frame(p, 900, 1370, 170, 210, people=1)
    return im


@lru_cache(maxsize=1)
def mirror_assets():
    cx, cy, rx, ry = MIR
    w, h = int(rx * 2 * SS), int(ry * 2 * SS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, w - 1, h - 1], fill=255)
    glare = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    g = ImageDraw.Draw(glare)
    g.polygon([(w * 0.12, h * 0.35), (w * 0.32, h * 0.12), (w * 0.42, h * 0.16), (w * 0.2, h * 0.42)],
              fill=(255, 255, 255, 70))
    g.polygon([(w * 0.7, h * 0.86), (w * 0.88, h * 0.62), (w * 0.92, h * 0.68), (w * 0.76, h * 0.9)],
              fill=(255, 255, 255, 50))
    return mask, glare


def scene_mirror(tl, tg):
    im = bedroom_bg().copy()
    cx, cy, rx, ry = MIR
    mask, glare = mirror_assets()
    layer = Image.new("RGB", mask.size, (196, 214, 214))
    q = Pen(layer, ox=cx - rx, oy=cy - ry)
    # reflected room
    q.rect(cx - rx, cy - ry, cx + rx, cy + ry, (206, 200, 190), w=0)
    for x in range(int(cx - rx), int(cx + rx), 72):
        q.rect(x, cy - ry, x + 26, cy + ry, (198, 190, 178), w=0)
    q.rect(cx - rx, cy - ry + 120, cx - rx + 120, cy + 200, (176, 196, 210), ol=(240, 240, 236), w=12)
    sc = 1.3
    nx, ny = cx, 900
    L = lambda dx, dy: (nx + dx * sc, ny + dy * sc)
    brooch_pt = L(-46, 62)
    u = ease_io(prog(tl, 0.0, 1.5))
    hand_l = move(tl, [(0.0, L(-120, 250)), (1.5, (brooch_pt[0] - 8, brooch_pt[1] + 14)), (2.3, (brooch_pt[0] - 8, brooch_pt[1] + 14)),
                       (3.2, L(-110, 240))])
    hand_r = move(tl, [(0.0, L(126, 290)), (0.25, L(118, 282)), (1.7, L(30, 150)), (2.3, L(36, 156)), (3.2, L(110, 260))])
    hand_l = add(hand_l, idle(tg, 0.3, 3))
    hand_r = add(hand_r, idle(tg, 1.7, 4))
    attached = tl >= 1.55
    glow = math.sin(prog(tl, 1.65, 2.6) * math.pi)
    oma(q, nx, ny, sc, look=-0.15 + 0.15 * u, smile=0.35 + 0.4 * prog(tl, 1.6, 2.2), hands=(hand_l, hand_r),
        dress=DRESS, brooch=(brooch_pt[0], brooch_pt[1], glow) if attached else None, tilt=-0.4 * u)
    if not attached:
        draw_brooch(q, hand_l[0] + 4, hand_l[1] - 18, 17 * sc, 0)
    rl = layer.convert("RGBA")
    rl.alpha_composite(glare)
    im.paste(rl.convert("RGB"), (int((cx - rx) * SS), int((cy - ry) * SS)), mask)
    p = Pen(im)
    p.ell(cx, cy, rx, ry, None, OUT, 6)
    # her back in the foreground, shoulders rise slightly with the arm
    oma_back(p, 540, 1560 - 8 * u, 1.35, DRESS)
    z = lerp(1.0, 1.14, ease_out(tl / 3.2))
    return camera(im, z, lerp(540, 556, ease_io(tl / 3.2)), lerp(960, 900, ease_io(tl / 3.2)))


# --------------------------------------------------------------- living room (scenes 2 + 7)
WIN = (600, 330, 1000, 1080)


@lru_cache(maxsize=2)
def room_bg(night):
    im = new_world()
    p = Pen(im)
    wall = (240, 226, 206) if not night else (190, 160, 140)
    stripe = (234, 216, 194) if not night else (180, 150, 132)
    wallpaper(p, wall, stripe, step=90, sw=18)
    sky = ((150, 196, 232), (242, 224, 196)) if not night else ((28, 34, 68), (74, 70, 112))
    window(p, *WIN, sky[0], sky[1], 0.0, 1.0 if night else 0.0)
    # picture on the wall
    p.rect(110, 420, 420, 660, WOOD_D, r=6)
    p.rect(126, 436, 404, 644, (180, 210, 196) if not night else (120, 130, 130), w=3)
    p.poly([(126, 644), (230, 520), (300, 600), (340, 560), (404, 644)], (110, 150, 110) if not night else (80, 96, 90), w=0)
    # floor strip (visible under the table)
    p.rect(0, 1700, W, H, (150, 112, 92) if not night else (110, 82, 70), w=0)
    return im


def chair_back(p, x, y=1000):
    for dx in (-90, 90):
        p.rect(x + dx - 14, y, x + dx + 14, 1320, WOOD_D)
    p.rect(x - 110, y - 20, x + 110, y + 40, WOOD, r=16)
    p.rect(x - 90, y + 80, x + 90, y + 104, WOOD)


def table(p, night):
    top = (247, 242, 230) if not night else (226, 206, 186)
    p.rect(-10, 1300, W + 10, 1580, top)
    p.line([(-10, 1300), (W + 10, 1300)], (220, 210, 196), 3)
    for i in range(23):
        p.ell(i * 49, 1584, 28, 22, top)
    p.rect(-10, 1560, W + 10, 1584, top, w=0)
    for i in range(23):
        p.ell(i * 49, 1572, 8, 8, (220, 210, 196) if not night else (200, 180, 160), w=0)


def warm_glow(img, strength):
    """Lamp light at night: warm radial wash over the 1x frame."""
    ov = _glow_overlay()
    if strength < 1:
        a = ov.split()[3].point(lambda v: int(v * strength))
        ov = ov.copy()
        ov.putalpha(a)
    img = img.convert("RGBA")
    img.alpha_composite(ov)
    return img.convert("RGB")


@lru_cache(maxsize=1)
def _glow_overlay():
    from PIL import ImageFilter
    m = Image.new("L", (W // 4, H // 4), 0)
    ImageDraw.Draw(m).ellipse([-60, 120, 200, 420], fill=110)
    m = m.filter(ImageFilter.GaussianBlur(50)).resize((W, H), Image.BILINEAR)
    ov = Image.new("RGBA", (W, H), (255, 190, 110, 0))
    ov.putalpha(m)
    return ov


def scene_table(tl, tg):
    im = room_bg(False).copy()
    p = Pen(im)
    curtain(p, WIN[0] - 10, 300, 1120, 120, (214, 128, 128), tg, side=-1)
    curtain(p, WIN[2] + 10, 300, 1120, 120, (214, 128, 128), tg, side=1)
    chair_back(p, 800)
    look = keys(tl, [(0, 0.2), (0.8, 1.0)])
    oma(p, 300, 980, 1.15, look=look, smile=0.55, eyes="open", hands=(add((250, 1380), idle(tg, 0.5, 5)), add((420, 1392), idle(tg, 2.1, 5))), dress=DRESS,
        brooch=(300 - 46 * 1.15, 980 + 62 * 1.15, 0), blink=(1.9 < tl < 2.05) or (3.9 < tl < 4.05))
    table(p, False)
    # her own hands back on top of the table edge
    teapot(p, 120, 1400, 0.8)
    cup(p, 330, 1470, 1.0)
    steam(p, 330, 1380, tg, 1.0)
    cake(p, 560, 1480, 0.95)
    cup(p, 800, 1470, 1.0)           # the daughter's cup - empty
    # flowers
    p.rect(960, 1330, 1030, 1460, (180, 210, 230), r=14)
    for (fx, fy, c) in ((970, 1250, (230, 90, 110)), (1010, 1230, (250, 200, 80)), (990, 1200, (230, 120, 160))):
        p.line([(995, 1330), (fx, fy)], (90, 140, 80), 6)
        p.ell(fx, fy, 24, 24, c)
    z = 1.22
    cx = lerp(400, 700, ease_io(tl / 5.0))
    return camera(im, z, cx, 1050)


def scene_pour(tl, tg):
    im = room_bg(True).copy()
    p = Pen(im)
    curtain(p, WIN[0] - 10, 300, 1120, 120, (170, 96, 104), tg, side=-1)
    curtain(p, WIN[2] + 10, 300, 1120, 120, (170, 96, 104), tg, side=1)
    chair_back(p, 820)
    sc = 1.15
    nx, ny = 380, 980
    ang = keys(tl, [(0, 0), (0.7, 34), (3.0, 38), (3.6, 10)])
    hand_r = add(move(tl, [(0, (590, 1262)), (0.8, (636, 1232)), (3.0, (640, 1236)), (3.7, (612, 1256))]), idle(tg, 0.9, 3))
    oma(p, nx, ny, sc, look=0.5, smile=1.0, eyes="happy" if tl > 0.6 else "open", hands=(add((330, 1400), idle(tg, 2.4, 4)), hand_r),
        dress=DRESS, brooch=(nx - 46 * sc, ny + 62 * sc, 0))
    table(p, True)
    cup(p, 380, 1470, 1.0)
    steam(p, 380, 1380, tg, 1.0, (250, 230, 210))
    cake(p, 600, 1490, 0.85)
    fill = ease_io(prog(tl, 1.0, 3.2))
    cup(p, 800, 1470, 1.0, fill=fill)
    if fill > 0.4:
        steam(p, 800, 1380, tg, 1.0, (250, 230, 210))
    photo_frame(p, 960, 1410, 130, 160, people=1, bg=(220, 210, 236))
    tip = teapot(p, hand_r[0] + 26, hand_r[1] + 28, 0.95, ang)
    pour = prog(tl, 0.75, 1.0) * (1 - prog(tl, 3.0, 3.25))
    if pour > 0:
        end = (800 - 10, 1394)
        mid = (tip[0] + 20, tip[1] + 30)
        pts = bezier(tip, mid, end, 16)
        n = max(2, int(len(pts) * pour))
        p.line(pts[:n], (150, 90, 50), 9)
    z = lerp(1.26, 1.34, ease_io(tl / 4))
    img = camera(im, z, 620, 1120)
    return warm_glow(img, 1.0)


# --------------------------------------------------------------- scene 3: clock
def scene_clock(tl, tg):
    hours = keys(tl, [(0, 14.0), (0.4, 14.0), (2.0, 16.0), (2.6, 16.0), (4.2, 18.0), (5.2, 18.0)])
    dusk = clamp01((hours - 14) / 4)
    wall = lerp_col((240, 226, 206), (170, 160, 186), dusk)
    stripe = lerp_col((234, 216, 194), (160, 150, 178), dusk)
    im = new_world()
    p = Pen(im)
    wallpaper(p, wall, stripe, step=90, sw=18)
    # sunbeam on the wall travelling and fading
    bx = lerp(-200, 520, dusk)
    beam = lerp_col(lerp_col(wall, (255, 236, 190), 0.55), wall, dusk ** 1.5)
    p.poly([(bx, 300), (bx + 360, 300), (bx + 560, 1800), (bx + 200, 1800)], beam, w=0)
    # pendulum clock
    cx, cy, r = 420, 1060, 220
    p.rect(cx - 150, cy + 150, cx + 150, cy + 720, WOOD, r=20)
    p.rect(cx - 110, cy + 200, cx + 110, cy + 660, (86, 56, 38), r=12)
    swing = math.sin(tg * math.pi * 1.6) * 0.32
    bob = (cx + math.sin(swing) * 300, cy + 200 + math.cos(swing) * 300)
    p.line([(cx, cy + 200), bob], (206, 164, 86), 8)
    p.ell(bob[0], bob[1], 46, 46, (226, 182, 86))
    p.ell(cx, cy, r + 30, r + 30, WOOD)
    p.ell(cx, cy, r, r, CREAM)
    for i in range(60):
        a = i / 60 * math.pi * 2
        r0 = r - (30 if i % 5 == 0 else 14)
        p.line([(cx + math.sin(a) * r0, cy - math.cos(a) * r0), (cx + math.sin(a) * (r - 6), cy - math.cos(a) * (r - 6))],
               OUT, 6 if i % 5 == 0 else 3, caps=False)
    for n_, a in (("12", 0), ("3", 90), ("6", 180), ("9", 270)):
        rr = r - 64
        p.text(cx + math.sin(math.radians(a)) * rr, cy - math.cos(math.radians(a)) * rr, n_, F_BOLD, 50, OUT)
    ha = math.radians((hours % 12) / 12 * 360)
    ma = math.radians((hours % 1) * 360)
    p.stroke([(cx, cy), (cx + math.sin(ha) * 110, cy - math.cos(ha) * 110)], OUT, 14, 0)
    p.stroke([(cx, cy), (cx + math.sin(ma) * 170, cy - math.cos(ma) * 170)], OUT, 8, 0)
    p.ell(cx, cy, 16, 16, (206, 164, 86))
    # tear-off calendar: always "Sonntag", the years run by
    kx, ky = 850, 1060
    flips = [0.5 + i * 0.32 for i in range(14)]
    k = sum(1 for f in flips if tl >= f)
    years = ["2023"] * 3 + ["2024"] * 4 + ["2025"] * 4 + ["2026"] * 4
    days = [5, 19, 3, 14, 28, 9, 22, 6, 20, 4, 18, 1, 15, 29, 13]

    def page(y_scale, idx):
        top, w_, h_ = ky - 160, 230, 300
        hh = h_ * y_scale
        p.rect(kx - w_ / 2, top, kx + w_ / 2, top + hh, WHITE, r=10)
        if y_scale > 0.5:
            p.rect(kx - w_ / 2, top, kx + w_ / 2, top + 70 * y_scale, (204, 58, 64), r=10, w=0)
            p.text(kx, top + 36 * y_scale, "SONNTAG", F_BOLD, 34, WHITE)
            p.text(kx, top + 165 * y_scale, str(days[idx]), F_BOLD, 120, OUT)
            p.text(kx, top + 260 * y_scale, years[min(idx, len(years) - 1)], F_MED, 34, (110, 100, 100))
    p.rect(kx - 125, ky - 186, kx + 125, ky - 150, WOOD_D, r=8)
    page(1.0, min(k, len(days) - 1))
    if 0 < k <= len(flips):
        u = (tl - flips[k - 1]) / 0.14
        if u < 1:
            page(1 - u, k - 1)
    # time label
    label = f"{int(hours):02d}:{int(round((hours % 1) * 60)) % 60:02d}"
    p.rect(kx - 150, 1330, kx + 150, 1450, OUT, r=60, w=0)
    p.text(kx, 1392, label, F_BOLD, 76, WHITE)
    z = lerp(1.0, 1.08, tl / 5)
    return camera(im, z, 600, 1060)


# --------------------------------------------------------------- scene 4: anger
@lru_cache(maxsize=1)
def hallway_bg():
    im = new_world()
    p = Pen(im)
    wallpaper(p, (214, 224, 212), (206, 218, 204), step=100, sw=14)
    p.rect(40, 300, 360, 1900, (196, 170, 140))
    p.rect(70, 330, 330, 1900, (232, 220, 204))
    p.ell(300, 1150, 14, 14, (206, 164, 86))
    p.rect(760, 560, 1040, 600, WOOD)
    for x in (800, 900, 1000):
        p.stroke([(x, 600), (x, 640), (x + 16, 650)], (150, 150, 160), 8, 3)
    p.rect(0, 1760, W, H, (150, 120, 96), w=0)
    return im


def phone(p, x, y, sc, glow):
    p.rect(x - 52 * sc, y - 96 * sc, x + 52 * sc, y + 96 * sc, (34, 34, 40), r=16 * sc)
    scr = lerp_col((60, 70, 90), (210, 232, 246), glow)
    p.rect(x - 44 * sc, y - 84 * sc, x + 44 * sc, y + 84 * sc, scr, r=10 * sc, w=0)
    if glow > 0.3:
        p.ell(x, y - 40 * sc, 20 * sc, 20 * sc, (170, 180, 200), w=0)
        p.text(x, y + 2 * sc, "Tochter", F_BOLD, 17 * sc, OUT)
        p.ell(x, y + 52 * sc, 18 * sc, 18 * sc, (60, 190, 90), w=0)
        p.arc(x, y + 52 * sc, 8 * sc, 8 * sc, 100, 250, WHITE, 4 * sc)


def scene_anger(tl, tg):
    im = hallway_bg().copy()
    p = Pen(im)
    sc = 1.45
    nx, ny = 540, 1000
    L = lambda dx, dy: (nx + dx * sc, ny + dy * sc)
    brow = keys(tl, [(0, 0.2), (0.9, 1.0)])
    trem = math.sin(tg * 60) * 4 * prog(tl, 0.9, 1.1) * (1 - prog(tl, 2.8, 3.1))
    fist = move(tl, [(0, L(146, 300)), (0.35, L(150, 296)), (1.0, L(118, 150)), (2.8, L(122, 156)), (3.5, L(142, 300))])
    fist = add(fist, idle(tg, 0.4, 3))
    fist = (fist[0] + trem, fist[1] + trem * 0.5)
    ph = add(move(tl, [(0, L(-146, 312)), (2.9, L(-150, 316)), (3.9, L(-78, 176))]), idle(tg, 1.1, 4))
    begleiter(p, nx, ny, sc, brow=brow, mouth="frown" if tl > 0.5 else "tight", eyes="open",
              hands=(ph, fist), hand_kinds=("open", "fist" if tl > 0.7 else "open"), look=-0.2 if tl > 3.4 else 0)
    if tl > 2.9:
        phone(p, ph[0] + 10, ph[1] - 70, 1.25, ease_out(prog(tl, 3.3, 3.8)))
        p.ell(ph[0] - 6, ph[1] + 6, 26 * sc * 0.95, 26 * sc, SKIN_M)
        if tl > 4.6:
            pulse = 0.5 + 0.5 * math.sin(tg * 9)
            p.ell(ph[0] + 10, ph[1] - 70 + 52 * 1.25, (22 + 10 * pulse) * 1.25, (22 + 10 * pulse) * 1.25, None, (60, 190, 90), 4)
    shake = (math.sin(tg * 47) * 5 * prog(tl, 0.9, 1.0) * (1 - prog(tl, 1.6, 2.0)), 0)
    img = camera(im, lerp(1.0, 1.1, ease_io(tl / 6)), 540, lerp(1000, 960, tl / 6), shake)
    # red anger tint pulsing from the edges
    red = 0.35 + 0.15 * math.sin(tg * 4)
    red *= prog(tl, 0.4, 1.2) * (1 - 0.6 * prog(tl, 3.2, 4.0))
    return _edge_tint(img, (200, 30, 40), red)


@lru_cache(maxsize=1)
def _edge_mask():
    from PIL import ImageFilter
    m = Image.new("L", (W // 4, H // 4), 255)
    ImageDraw.Draw(m).ellipse([-20, 30, W // 4 + 20, H // 4 - 30], fill=0)
    return m.filter(ImageFilter.GaussianBlur(36)).resize((W, H), Image.BILINEAR)


def _edge_tint(img, col, a):
    if a <= 0.01:
        return img
    ov = Image.new("RGB", (W, H), col)
    m = _edge_mask().point(lambda v: int(v * a))
    img.paste(ov, (0, 0), m)
    return img


# --------------------------------------------------------------- scene 5: cupboard
@lru_cache(maxsize=1)
def cupboard_bg():
    im = new_world()
    p = Pen(im)
    p.rect(-10, -10, W + 10, H + 10, WOOD_D, w=0)
    p.rect(60, 120, 1020, 1860, (98, 66, 46))
    for y in (760, 1320):
        p.rect(60, y, 1020, y + 40, WOOD_L)
    # albums
    cols = [(160, 60, 60), (60, 100, 150), (200, 160, 80), (90, 130, 90), (140, 80, 130), (190, 110, 70)]
    x = 110
    for i, c in enumerate(cols):
        w_ = 70 + (i % 3) * 14
        h_ = 420 + (i % 2) * 60
        p.rect(x, 760 - h_, x + w_, 760, c, r=6)
        p.rect(x + 12, 760 - h_ + 60, x + w_ - 12, 760 - h_ + 90, lerp_col(c, WHITE, 0.6), w=0)
        x += w_ + 8
    photo_frame(p, 820, 560, 240, 300, col=(206, 164, 86), people=2)
    # letters
    for i in range(5):
        p.rect(700 - i * 6, 1300 - i * 26, 980 - i * 6, 1320 - i * 26 + 4, (236, 228, 210), r=4)
    # shoebox
    p.rect(120, 1100, 620, 1320, (210, 190, 160))
    p.rect(110, 1080, 630, 1120, (226, 206, 176))
    return im


PHOTOS = [(-1, 200, 1060, -8, (180, 210, 196)), (1, 330, 1040, 6, (220, 200, 180)), (-1, 450, 1066, -3, (200, 190, 220)),
          (1, 260, 1030, 10, (190, 220, 200)), (-1, 520, 1050, -12, (230, 210, 170))]


def snapshot(p, x, y, ang, bg, w=150, h=180):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    R = lambda dx, dy: (x + dx * ca - dy * sa, y + dx * sa + dy * ca)
    p.poly([R(-w / 2, -h / 2), R(w / 2, -h / 2), R(w / 2, h / 2), R(-w / 2, h / 2)], WHITE)
    p.poly([R(-w / 2 + 12, -h / 2 + 12), R(w / 2 - 12, -h / 2 + 12), R(w / 2 - 12, h / 2 - 40), R(-w / 2 + 12, h / 2 - 40)], bg, w=3)
    hx, hy = R(0, -10)
    p.ell(hx, hy, 18, 20, SKIN, w=3)


def big_hand(p, wrist, tip, sleeve=JACKET):
    """Forearm entering from the bottom of the frame; hand at tip."""
    p.stroke([(wrist[0], H + 120), wrist], sleeve, 120)
    p.stroke([wrist, tip], SKIN_M, 76)
    p.ell(tip[0], tip[1], 52, 46, SKIN_M)
    for i in range(4):
        fx = tip[0] - 36 + i * 24
        p.stroke([(fx, tip[1] - 20), (fx + 2, tip[1] - 70 + abs(i - 1.5) * 10)], SKIN_M, 20, 4)


def certificate_mini(p, x, y, sc=1.0, ang=0):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    R = lambda dx, dy: (x + (dx * ca - dy * sa) * sc, y + (dx * sa + dy * ca) * sc)
    p.poly([R(-200, -140), R(200, -140), R(200, 140), R(-200, 140)], CREAM)
    p.text(*R(0, -90), "STERBEURKUNDE", F_BOLD, 36 * sc, OUT)
    for i in range(4):
        p.line([R(-150, -30 + i * 44), R(150 - (i % 2) * 60, -30 + i * 44)], (180, 170, 160), 5 * sc, caps=False)


def scene_cupboard(tl, tg):
    if tl >= 4.2:
        return scene_shock(tl - 4.2, tg)
    im = cupboard_bg().copy()
    p = Pen(im)
    # document waiting in the box
    rise = ease_out(prog(tl, 2.4, 3.6))
    shuffle = tl * 1.4
    for i, (d, x, y, ang, bg) in enumerate(PHOTOS):
        dx = math.sin(shuffle + i * 1.7) * 40 * (1 - prog(tl, 2.2, 2.6))
        snapshot(p, x + dx, y - rise * 10 * (i % 2), ang + dx * 0.1, bg)
    if rise > 0:
        certificate_mini(p, 400, lerp(1090, 820, rise), lerp(0.7, 1.15, rise), lerp(-6, 0, rise))
    # card with the phone number appears in the right hand
    card = ease_out(prog(tl, 0.9, 1.6)) * (1 - ease_io(prog(tl, 2.2, 2.6)))
    rh = add(move(tl, [(0, (760, 1500)), (0.9, (700, 1260)), (1.6, (760, 1180)), (2.4, (860, 1440)), (4.2, (880, 1460))], bow=0.12), idle(tg, 0.2, 7))
    lh = add(move(tl, [(0, (320, 1400)), (1.2, (420, 1250)), (2.4, (380, 1250)), (3.6, (400, 1080)), (4.2, (400, 1070))], bow=0.12), idle(tg, 1.9, 7))
    if card > 0:
        cx, cy = rh[0] - 10, rh[1] - 150
        p.rect(cx - 160, cy - 90, cx + 160, cy + 90, WHITE, r=8)
        p.text(cx, cy - 34, "Monika", F_HAND, 58, (40, 60, 130))
        p.text(cx, cy + 34, "Tel. 0171 / ••• ••", F_HAND, 44, (40, 60, 130))
    big_hand(p, (lh[0] - 60, lh[1] + 260), lh)
    big_hand(p, (rh[0] + 60, rh[1] + 260), rh)
    z = lerp(1.0, 1.12, ease_io(prog(tl, 2.6, 4.2)))
    return camera(im, z, 540, lerp(1000, 900, prog(tl, 2.6, 4.2)))


def scene_shock(tl, tg):
    im = new_world((64, 74, 100))
    p = Pen(im)
    for i in range(28):
        a = i / 28 * math.pi * 2
        p.poly([(540, 1000), (540 + math.cos(a) * 1600, 1000 + math.sin(a) * 1600),
                (540 + math.cos(a + 0.08) * 1600, 1000 + math.sin(a + 0.08) * 1600)], (74, 86, 116), w=0)
    begleiter(p, 540, 1290, 2.4, brow=-1.0, mouth="o", eyes="wide", sweat=prog(tl, 0.3, 1.8))
    z = lerp(1.0, 1.12, ease_out(tl / 1.8))
    return camera(im, z, 540, 1000)


# --------------------------------------------------------------- scene 6: certificate
@lru_cache(maxsize=1)
def certificate_layer():
    w, h = 880, 1240
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    p = Pen(im)
    p.rect(4, 4, w - 4, h - 4, (251, 246, 232), r=6)
    p.rect(30, 30, w - 30, h - 30, None, ol=(196, 184, 160), w=3)
    p.text(w / 2, 130, "Sterbeurkunde", F_BOLD, 66, OUT)
    p.line([(120, 200), (w - 120, 200)], (196, 184, 160), 4)
    rows = [("Vorname, Name", "Monika H."), ("geboren am", "02.05.1961"), ("gestorben am", "16.03.2014")]
    for i, (lab, val) in enumerate(rows):
        y = 300 + i * 170
        p.text(110, y, lab, F_MED, 30, (130, 120, 110), anchor="lm")
        p.text(110, y + 60, val, F_BOLD, 56, OUT, anchor="lm")
        p.line([(110, y + 100), (w - 110, y + 100)], (220, 210, 190), 3, caps=False)
    for i in range(3):
        p.line([(110, 900 + i * 40), (w - 110 - i * 90, 900 + i * 40)], (226, 216, 198), 8)
    p.ell(w - 190, h - 170, 90, 90, None, (170, 160, 170), 5)
    p.ell(w - 190, h - 170, 70, 70, None, (170, 160, 170), 3)
    sparkle(p, w - 190, h - 170, 36, (180, 170, 180))
    p.line(bezier((110, h - 150), (200, h - 230), (300, h - 150)) + bezier((300, h - 150), (360, h - 110), (420, h - 170)),
           (60, 70, 120), 4)
    return im.rotate(1.8, Image.BICUBIC, expand=True)


@lru_cache(maxsize=1)
def desk_bg():
    im = new_world()
    p = Pen(im)
    p.rect(-10, -10, W + 10, H + 10, (110, 74, 52), w=0)
    for i in range(18):
        y = i * 120 + 30
        p.line(bezier((0, y), (540, y + 40 * math.sin(i)), (W, y + 10)), (98, 64, 44), 6)
    return im


CERT_POS = (540, 1110)          # centre of the paper in world coords


def scene_certificate(tl, tg):
    im = desk_bg().copy()
    layer = certificate_layer()
    im.paste(layer, (int(CERT_POS[0] * SS - layer.width / 2), int(CERT_POS[1] * SS - layer.height / 2)), layer)
    p = Pen(im)
    x0, y0 = CERT_POS[0] - 440, CERT_POS[1] - 620
    date_y = y0 + 300 + 2 * 170 + 60
    # red circle around the date
    c = prog(tl, 1.4, 2.3)
    if c > 0:
        pts = [(x0 + 270 + math.cos(a) * 200, date_y + 4 + math.sin(a) * 58)
               for a in (math.radians(-160 + 380 * c * i / 40) for i in range(41))]
        p.line(pts, (210, 40, 50), 7)
    # handwritten "Sonntag" underneath, written by the mother
    wr = prog(tl, 3.0, 4.1)
    if wr > 0:
        hand = Image.new("RGBA", (600 * SS, 160 * SS), (0, 0, 0, 0))
        hp = Pen(hand)
        hp.text(20, 80, "Sonntag.", F_HAND, 110, (40, 60, 140), anchor="lm")
        hp.line(bezier((24, 140), (200, 128), (400, 142)), (40, 60, 140), 5)
        cut = int(hand.width * wr)
        mask = Image.new("L", hand.size, 0)
        ImageDraw.Draw(mask).rectangle([0, 0, cut, hand.height], fill=255)
        hand.putalpha(Image.composite(hand.split()[3], mask.point(lambda v: 0), mask))
        im.paste(hand, (int((x0 + 120) * SS), int((date_y + 70) * SS)), hand)
    zoom = keys(tl, [(0, 1.0), (2.2, 1.5), (6, 1.56)])
    cx = keys(tl, [(0, 540), (2.2, 470), (6, 470)])
    cy = keys(tl, [(0, 990), (2.2, 1210), (6, 1225)])
    return camera(im, zoom, cx, cy)


# --------------------------------------------------------------- scene 8
def scene_black(tl, tg):
    return Image.new("RGB", (W, H), (0, 0, 0))


SCENES = [
    (0.0, 3.0, scene_mirror),
    (3.0, 8.0, scene_table),
    (8.0, 13.0, scene_clock),
    (13.0, 19.0, scene_anger),
    (19.0, 25.0, scene_cupboard),
    (25.0, 31.0, scene_certificate),
    (31.0, 35.0, scene_pour),
    (35.0, 38.0, scene_black),
]


# ElevenLabs voiceover (voice "Chris Beck - Warm Stories", eleven_v4). Each caption start in the
# story timeline is pinned to the moment its sentence begins in the recording (word timestamps
# returned by ElevenLabs), slightly ahead so the text appears just before it is spoken.
VOICE = ROOT / "assets" / "voice" / "v1_sonntag.mp3"
LINE_STARTS = [0.16, 3.28, 7.41, 9.80, 14.06, 16.29, 18.40, 20.84, 23.68, 26.46, 29.51, 32.88]
VOICE_END = 36.24
DUR_VOICE = 38.4


def build():
    warp = [(0.0, 0.0)] + [(max(0.0, s - 0.15), CAPTIONS[i][0]) for i, s in enumerate(LINE_STARTS) if i > 0]
    warp += [(DUR_VOICE, DUR)]
    return Video(SCENES, CAPTIONS, DUR_VOICE, caption_y=430, fade=0.3, hard_cuts=(13.0, 25.0, 35.0),
                 caption_ys={11: 960}, audio=VOICE, timewarp=warp)


if __name__ == "__main__":
    v = build()
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        v.render(OUTFILE, preview=sys.argv[2:] or ["0", "2", "5", "10", "15", "21", "24", "29", "33", "36"])
    else:
        v.render(OUTFILE)
