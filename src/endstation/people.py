"""Natural-looking flat 2D characters with ink outlines (all invented people).

draw_person(cv, who, x, y, s, T, **pose)  - (x, y) = base of the neck in world units, s = scale (head radius 100*s).
Automatic life: breathing, sway, blinking, eye saccades, lip sync (via CTX['mouth']), speech head-nods.
"""
import math
import random
from functools import lru_cache

from flat import INK, capsule_pts, clamp01, ell_pts, glow, lerp, mixc, rot_pts, shade, smooth_closed, smooth_open

CTX = {"mouth": lambda spk, T: 0.0}

LIPS = (186, 92, 96)
MOUTH_IN = (92, 30, 38)
TONGUE = (222, 112, 118)
WHITE = (255, 255, 255)

PEOPLE = {
    "fahrer": dict(skin=(232, 182, 150), hair=(86, 58, 38), hair_style="messy", iris=(96, 66, 40), outfit="hoodie",
                   cloth=(104, 112, 126), cloth2=(70, 76, 90), stubble=True, bags=True, age=0.25, spk="fahrer",
                   nose_red=0.35),
    "oma": dict(skin=(240, 202, 178), hair=(218, 218, 226), hair_style="bun", iris=(80, 120, 170), outfit="coat",
                cloth=(124, 52, 104), cloth2=(206, 44, 54), glasses="round", age=1.0, lipstick=(206, 96, 128),
                spk="oma", earrings=True),
    "kontr": dict(skin=(222, 170, 134), hair=(70, 58, 50), hair_style="receding", iris=(80, 60, 40), outfit="vest",
                  cloth=(46, 56, 86), cloth2=(214, 52, 52), moustache=True, age=0.55, spk="kontr"),
    "cop": dict(skin=(200, 150, 116), hair=(36, 30, 28), hair_style="short", iris=(60, 44, 30), outfit="police",
                cloth=(34, 54, 104), cloth2=(230, 236, 246), hat="police", age=0.3, spk="pol"),
    "p1": dict(skin=(150, 100, 72), hair=(36, 26, 22), hair_style="curly", iris=(50, 34, 24), outfit="jacket",
               cloth=(40, 150, 110), cloth2=(26, 110, 80), age=0.2, earrings=True, female=True, spk="-"),
    "p2": dict(skin=(238, 192, 162), hair=(196, 90, 46), hair_style="curly", iris=(70, 110, 60), outfit="jacket",
               cloth=(236, 140, 40), cloth2=(196, 104, 20), freckles=True, age=0.1, spk="-"),
    "p3": dict(skin=(246, 210, 186), hair=(226, 190, 110), hair_style="long", iris=(70, 120, 170), outfit="jacket",
               cloth=(70, 110, 200), cloth2=(50, 80, 160), hat="beanie", age=0.15, female=True, spk="-"),
    "p4": dict(skin=(206, 156, 118), hair=(60, 42, 30), hair_style="buzz", iris=(60, 44, 30), outfit="jacket",
               cloth=(150, 60, 60), cloth2=(110, 40, 40), beard=True, glasses="rect", age=0.4, spk="-"),
}


def _hash01(*a):
    return random.Random(hash(a) & 0xFFFFFFFF).random()


# ------------------------------------------------------------------ automatic life
def auto_blink(T, seed):
    period = 3.1 + (seed % 5) * 0.37
    ph = (T + seed * 1.7) % period
    if ph < 0.07:
        return ph / 0.07
    if ph < 0.16:
        return 1 - (ph - 0.07) / 0.09
    return 0.0


def auto_gaze(T, seed):
    """Small saccades: hold a target ~1.2-2 s, jump quickly."""
    step = 1.4 + (seed % 3) * 0.3
    k = int((T + seed) / step)
    p = clamp01(((T + seed) - k * step) / 0.08)
    a = (_hash01(seed, k) - 0.5, _hash01(seed, k, 7) - 0.5)
    b = (_hash01(seed, k - 1) - 0.5, _hash01(seed, k - 1, 7) - 0.5)
    return (lerp(b[0], a[0], p) * 0.9, lerp(b[1], a[1], p) * 0.5)


def viseme(T):
    """Mouth width factor that wobbles like phonemes."""
    k = int(T * 13)
    return 0.72 + 0.4 * _hash01("v", k)


# ------------------------------------------------------------------ main
def draw_person(cv, who, x, y, s, T, seed=0, arms=(8, 4, 8, 4), hands=("relax", "relax"), tilt=0.0, turn=0.0,
                gaze=None, worry=0.0, raise_=0.0, smile=0.25, mouth=None, blink=None, red=0.0, sweat=0.0,
                legs=False, hold=None, sway=True, breathe=True, look_down=0.0, angry=0.0, eyes_closed=False,
                squash=1.0):
    c = PEOPLE[who]
    R = 100 * s
    spk_m = CTX["mouth"](c["spk"], T) if mouth is None else mouth
    if sway:
        x += math.sin(T * 0.9 + seed) * 2.2 * s
    br = math.sin(T * 1.6 + seed) if breathe else 0.0
    nod = spk_m * 2.2
    tilt = tilt + math.sin(T * 0.7 + seed * 2) * 1.2 + nod * (1 if int(T * 4) % 2 else -0.6)
    if gaze is None:
        gaze = auto_gaze(T, seed)
    if blink is None:
        blink = 1.0 if eyes_closed else auto_blink(T, seed)
    # --- legs
    if legs:
        _legs(cv, c, x, y, R)
    # --- back hair / hood / bun (behind body+head)
    head_c = (x, y - 1.02 * R + br * 0.6 * s)
    hx, hy = rot_pts([head_c], x, y, tilt)[0]
    _hair_back(cv, c, hx, hy, R, tilt)
    # --- torso
    _torso(cv, c, x, y, R, br * s, squash)
    # --- neck & head
    neck = [(x - 0.22 * R, y - 0.45 * R), (x + 0.22 * R, y - 0.45 * R), (x + 0.24 * R, y + 0.12 * R),
            (x - 0.24 * R, y + 0.12 * R)]
    cv.poly(neck, c["skin"], INK, 4.5 * s)
    cv.poly([(x - 0.22 * R, y - 0.3 * R), (x + 0.22 * R, y - 0.3 * R), (x + 0.2 * R, y - 0.18 * R),
             (x - 0.2 * R, y - 0.2 * R)], shade(c["skin"], -0.12), None)
    _collar(cv, c, x, y, R)
    _head(cv, c, hx, hy, R, tilt, turn, gaze, worry, raise_, smile, spk_m, blink, red, sweat, T, look_down, angry)
    # --- arms (in front)
    for side, ua, fa, hand in ((-1, arms[0], arms[1], hands[0]), (1, arms[2], arms[3], hands[1])):
        _arm(cv, c, x, y + br * 0.8 * s, R, side, ua, fa, hand, hold if (hold and hold[0] == side) else None, T)


# ------------------------------------------------------------------ parts
def _legs(cv, c, x, y, R):
    trou = (54, 58, 78) if c["outfit"] != "police" else (28, 40, 80)
    for sd in (-1, 1):
        hip = (x + sd * 0.48 * R, y + 2.9 * R)
        knee = (x + sd * 0.52 * R, y + 4.4 * R)
        ank = (x + sd * 0.5 * R, y + 5.9 * R)
        cv.poly(capsule_pts(hip, knee, 0.36 * R, 0.3 * R), trou, INK, 4.5 * R / 100)
        cv.poly(capsule_pts(knee, ank, 0.3 * R, 0.24 * R), trou, INK, 4.5 * R / 100)
        cv.line([(knee[0] - 0.12 * R, knee[1]), (knee[0] + 0.1 * R, knee[1] + 0.05 * R)], shade(trou, -0.3),
                2.5 * R / 100)
        shoe = (36, 30, 30) if c["outfit"] != "coat" else (110, 60, 40)
        cv.poly(smooth_closed([(ank[0] - 0.28 * R, ank[1] - 0.05 * R), (ank[0] + sd * 0.05 * R + 0.25 * R,
                                                                         ank[1] - 0.08 * R),
                               (ank[0] + sd * 0.42 * R, ank[1] + 0.12 * R), (ank[0] - 0.32 * R, ank[1] + 0.16 * R)],
                              6), shoe, INK, 4.5 * R / 100)


def torso_pts(x, y, R, br=0.0, squash=1.0):
    up = br * 0.6
    pts = [(-0.3, 0.02), (-0.92, 0.16), (-1.18, 0.5), (-1.26, 1.25), (-1.2, 3.05), (1.2, 3.05), (1.26, 1.25),
           (1.18, 0.5), (0.92, 0.16), (0.3, 0.02)]
    out = [(x + px * R * squash, y + py * R - (up if py < 0.6 else 0)) for px, py in pts]
    return smooth_open(out, 6)


def _torso(cv, c, x, y, R, br, squash):
    cl, cl2 = c["cloth"], c["cloth2"]
    pts = torso_pts(x, y, R, br, squash)
    cv.poly(pts, cl, INK, 5 * R / 100)
    o = c["outfit"]
    w = R / 100
    dark = shade(cl, -0.25)
    if o == "hoodie":
        # hood around the neck
        cv.poly(smooth_closed([(x - 0.62 * R, y + 0.05 * R), (x, y - 0.1 * R), (x + 0.62 * R, y + 0.05 * R),
                               (x + 0.35 * R, y + 0.42 * R), (x, y + 0.5 * R), (x - 0.35 * R, y + 0.42 * R)], 6),
                shade(cl, -0.12), INK, 4 * w)
        for sd in (-1, 1):  # strings
            cv.line([(x + sd * 0.16 * R, y + 0.42 * R), (x + sd * 0.19 * R, y + 1.15 * R)], (236, 236, 240), 4.5 * w)
            cv.dot(x + sd * 0.19 * R, y + 1.17 * R, 5 * w, (200, 200, 210))
        cv.poly(smooth_closed([(x - 0.7 * R, y + 2.0 * R), (x + 0.7 * R, y + 2.0 * R), (x + 0.82 * R, y + 2.75 * R),
                               (x - 0.82 * R, y + 2.75 * R)], 4, 0.3), shade(cl, -0.06), INK, 3.5 * w)
        cv.line(smooth_open([(x - 0.95 * R, y + 1.4 * R), (x - 0.6 * R, y + 1.55 * R), (x - 0.3 * R, y + 1.5 * R)]),
                dark, 2.5 * w)
        cv.line(smooth_open([(x + 0.95 * R, y + 1.35 * R), (x + 0.55 * R, y + 1.5 * R)]), dark, 2.5 * w)
    elif o == "coat":
        cv.line(smooth_open([(x - 0.3 * R, y + 0.05 * R), (x - 0.05 * R, y + 1.4 * R), (x, y + 3.0 * R)]), INK, 4 * w)
        for k in range(3):
            cv.ellipse(x + 0.12 * R, y + (1.5 + 0.5 * k) * R, 0.07 * R, 0.07 * R, (236, 200, 120), INK, 2.5 * w)
        cv.line(smooth_open([(x - 0.92 * R, y + 0.25 * R), (x - 0.55 * R, y + 0.95 * R), (x - 0.12 * R, y + 1.3 * R)]),
                dark, 3 * w)
        cv.line(smooth_open([(x + 0.92 * R, y + 0.25 * R), (x + 0.55 * R, y + 0.95 * R), (x + 0.1 * R, y + 1.2 * R)]),
                dark, 3 * w)
    elif o == "vest":
        cv.poly([(x - 0.3 * R, y + 0.05 * R), (x + 0.3 * R, y + 0.05 * R), (x + 0.1 * R, y + 1.0 * R),
                 (x - 0.1 * R, y + 1.0 * R)], (240, 240, 244), INK, 3.5 * w)  # shirt
        cv.poly([(x - 0.06 * R, y + 0.2 * R), (x + 0.06 * R, y + 0.2 * R), (x + 0.08 * R, y + 0.95 * R),
                 (x, y + 1.05 * R), (x - 0.08 * R, y + 0.95 * R)], (40, 50, 80), INK, 2.5 * w)  # tie
        for sd in (-1, 1):
            vest = [(x + sd * 0.3 * R, y + 0.08 * R), (x + sd * 0.95 * R, y + 0.3 * R), (x + sd * 1.15 * R, y + 3.0 * R),
                    (x + sd * 0.08 * R, y + 3.0 * R), (x + sd * 0.12 * R, y + 1.05 * R)]
            cv.poly(vest, cl2, INK, 4 * w)
        cv.rect(x - 0.95 * R, y + 1.55 * R, x - 0.15 * R, y + 1.72 * R, (250, 250, 250), None)
        cv.rect(x + 0.15 * R, y + 1.55 * R, x + 0.95 * R, y + 1.72 * R, (250, 250, 250), None)
        cv.text(x - 0.55 * R, y + 1.95 * R, "KONTROLLE", 0.15 * R, (255, 255, 255))
        cv.line([(x + 0.12 * R, y + 0.3 * R), (x + 0.5 * R, y + 1.1 * R)], (30, 90, 200), 3 * w)  # lanyard
        cv.rect(x + 0.4 * R, y + 1.05 * R, x + 0.66 * R, y + 1.4 * R, (250, 250, 250), INK, 2.5 * w, r=0.03 * R)
    elif o == "police":
        cv.poly([(x - 0.3 * R, y + 0.05 * R), (x, y + 0.5 * R), (x + 0.3 * R, y + 0.05 * R)], cl2, INK, 3.5 * w)
        cv.line([(x, y + 0.5 * R), (x, y + 3.0 * R)], shade(cl, -0.35), 4 * w)
        cv.rect(x - 0.95 * R, y + 1.05 * R, x - 0.15 * R, y + 1.3 * R, (20, 30, 60), None)
        cv.text(x - 0.55 * R, y + 1.18 * R, "POLIZEI", 0.17 * R, (255, 255, 255))
        cv.ellipse(x + 0.55 * R, y + 1.15 * R, 0.15 * R, 0.17 * R, (230, 200, 90), INK, 2.5 * w)
        for sd in (-1, 1):
            cv.poly([(x + sd * 0.7 * R, y + 0.18 * R), (x + sd * 1.1 * R, y + 0.38 * R), (x + sd * 1.08 * R,
                                                                                         y + 0.5 * R),
                     (x + sd * 0.68 * R, y + 0.3 * R)], shade(cl, -0.3), INK, 2.5 * w)
    else:  # winter jacket with zip & quilting
        cv.line([(x, y + 0.1 * R), (x, y + 3.0 * R)], shade(cl, -0.35), 3.5 * w)
        for k in range(4):
            yy = y + (0.9 + 0.55 * k) * R
            cv.line(smooth_open([(x - 1.18 * R, yy), (x - 0.6 * R, yy + 0.06 * R), (x - 0.05 * R, yy)]), dark, 2.5 * w)
            cv.line(smooth_open([(x + 0.05 * R, yy), (x + 0.6 * R, yy + 0.06 * R), (x + 1.18 * R, yy)]), dark, 2.5 * w)
        cv.poly(smooth_closed([(x - 0.55 * R, y), (x, y - 0.12 * R), (x + 0.55 * R, y), (x + 0.4 * R, y + 0.3 * R),
                               (x - 0.4 * R, y + 0.3 * R)], 5), cl2, INK, 3.5 * w)


def _collar(cv, c, x, y, R):
    w = R / 100
    if c["outfit"] == "coat":  # scarf
        sc = c["cloth2"]
        cv.poly(smooth_closed([(x - 0.5 * R, y - 0.05 * R), (x, y - 0.16 * R), (x + 0.5 * R, y - 0.05 * R),
                               (x + 0.45 * R, y + 0.22 * R), (x, y + 0.28 * R), (x - 0.45 * R, y + 0.22 * R)], 6),
                sc, INK, 4 * w)
        end = [(x + 0.12 * R, y + 0.15 * R), (x + 0.42 * R, y + 0.2 * R), (x + 0.36 * R, y + 1.05 * R),
               (x + 0.1 * R, y + 1.0 * R)]
        cv.poly(end, sc, INK, 4 * w)
        for k in range(4):
            fx = x + (0.13 + 0.07 * k) * R
            cv.line([(fx, y + 1.0 * R + k * 0.01 * R), (fx - 0.01 * R, y + 1.12 * R)], shade(sc, -0.3), 3 * w)
        for k in range(3):
            cv.line([(x - 0.4 * R + k * 0.3 * R, y + 0.0 * R), (x - 0.35 * R + k * 0.3 * R, y + 0.2 * R)],
                    shade(sc, -0.25), 2.5 * w)


def _hair_back(cv, c, hx, hy, R, tilt):
    st = c["hair_style"]
    hair = c["hair"]
    w = R / 100
    if st == "bun":
        bx, by = rot_pts([(hx + 0.05 * R, hy - 0.92 * R)], hx, hy, tilt)[0]
        cv.ellipse(bx, by, 0.34 * R, 0.3 * R, hair, INK, 4.5 * w)
        for k in range(3):
            cv.line(smooth_open(rot_pts([(bx - 0.25 * R, by - 0.05 * R + k * 0.08 * R),
                                         (bx, by - 0.15 * R + k * 0.08 * R),
                                         (bx + 0.25 * R, by - 0.02 * R + k * 0.08 * R)], bx, by, 0)),
                    shade(hair, -0.22), 2.5 * w)
    elif st == "long":
        pts = [(hx - 0.95 * R, hy - 0.2 * R), (hx - 1.05 * R, hy + 0.9 * R), (hx - 0.8 * R, hy + 1.55 * R),
               (hx + 0.8 * R, hy + 1.55 * R), (hx + 1.05 * R, hy + 0.9 * R), (hx + 0.95 * R, hy - 0.2 * R)]
        cv.poly(smooth_closed(rot_pts(pts, hx, hy, tilt), 6), hair, INK, 4.5 * w)
        for k in range(5):
            xx = hx + (-0.8 + 0.4 * k) * R
            cv.line(smooth_open(rot_pts([(xx, hy + 0.3 * R), (xx + 0.05 * R, hy + 0.9 * R),
                                         (xx - 0.02 * R, hy + 1.45 * R)], hx, hy, tilt)), shade(hair, -0.22), 2.5 * w)
    elif st == "curly":
        rnd = random.Random(int(hair[0]) * 7)
        for k in range(16):
            a = math.radians(160 + k * 14.5)
            rr = 0.95 * R
            px, py = hx + math.cos(a) * rr * 1.02, hy - 0.05 * R + math.sin(a) * rr
            px, py = rot_pts([(px, py)], hx, hy, tilt)[0]
            r = (0.2 + 0.05 * rnd.random()) * R
            cv.ellipse(px, py, r, r, hair, INK, 4 * w)
            cv.line(smooth_open([(px - r * 0.4, py), (px, py - r * 0.35), (px + r * 0.4, py + 0.05 * r)]),
                    shade(hair, -0.25), 2 * w)


def head_outline(hx, hy, R, tilt):
    pts = []
    for i in range(40):
        t = 2 * math.pi * i / 40
        st, ct = math.sin(t), math.cos(t)
        xs = 0.84 * ct
        if st > 0:
            xs *= 1 - 0.2 * st ** 2
            ys = 1.04 * st
        else:
            ys = 0.98 * st
        pts.append((hx + xs * R, hy + ys * R))
    return rot_pts(pts, hx, hy, tilt)


def _head(cv, c, hx, hy, R, tilt, turn, gaze, worry, raise_, smile, m, blink, red, sweat, T, look_down, angry):
    skin = c["skin"]
    w = R / 100
    sk_d = shade(skin, -0.14)
    tx = turn * 0.16 * R

    def RP(pts):
        return rot_pts(pts, hx, hy, tilt)

    # ears
    for sd in (-1, 1):
        ex = hx + sd * (0.82 * R) - tx * 0.4
        ey = hy + 0.06 * R
        cv.poly(RP(ell_pts(ex, ey, 0.13 * R, 0.19 * R)), skin, INK, 4.5 * w)
        cv.line(RP(smooth_open([(ex + sd * 0.04 * R, ey - 0.1 * R), (ex - sd * 0.03 * R, ey),
                                (ex + sd * 0.03 * R, ey + 0.1 * R)])), sk_d, 3 * w)
        if c.get("earrings"):
            cv.poly(RP(ell_pts(ex, ey + 0.22 * R, 0.04 * R, 0.04 * R)), (250, 246, 236), INK, 2 * w)
    cv.poly(head_outline(hx, hy, R, tilt), skin, INK, 5 * w)
    # jaw shadow & stubble
    if c.get("stubble") or c.get("beard"):
        rnd = random.Random(7)
        for _ in range(260 if c.get("stubble") else 0):
            a = rnd.uniform(0.12, 0.88) * math.pi
            rr = rnd.uniform(0.55, 0.96)
            px = hx + tx * 0.5 + math.cos(a) * 0.78 * R * rr
            py = hy + 0.25 * R + math.sin(a) * 0.72 * R * rr
            if abs(px - hx - tx) < 0.24 * R and py < hy + 0.62 * R:
                continue
            p = RP([(px, py)])[0]
            cv.dot(p[0], p[1], 1.3 * w, mixc(skin, c["hair"], 0.55))
    if c.get("beard"):
        bp = [(hx - 0.8 * R, hy + 0.1 * R), (hx - 0.6 * R, hy + 0.75 * R), (hx, hy + 1.08 * R),
              (hx + 0.6 * R, hy + 0.75 * R), (hx + 0.8 * R, hy + 0.1 * R), (hx + 0.55 * R, hy + 0.45 * R),
              (hx + 0.3 * R, hy + 0.42 * R), (hx, hy + 0.36 * R), (hx - 0.3 * R, hy + 0.42 * R),
              (hx - 0.55 * R, hy + 0.45 * R)]
        cv.poly(RP(smooth_closed(bp, 5, 0.4)), c["hair"], INK, 4 * w)
    # cheeks / red face
    for sd in (-1, 1):
        p = RP([(hx + tx + sd * 0.45 * R, hy + 0.32 * R)])[0]
        cv.paste(glow(int(0.26 * R), (240, 120, 120), 1.6, 0.35 + 0.25 * c.get("nose_red", 0)), p[0], p[1])
    if red > 0:
        p = RP([(hx, hy + 0.05 * R)])[0]
        cv.paste(glow(int(0.95 * R), (235, 50, 40), 1.2, 0.85), p[0], p[1], alpha=red)
    if c.get("freckles"):
        rnd = random.Random(3)
        for _ in range(22):
            sd = rnd.choice((-1, 1))
            p = RP([(hx + tx + sd * rnd.uniform(0.25, 0.55) * R, hy + rnd.uniform(0.15, 0.38) * R)])[0]
            cv.dot(p[0], p[1], 1.8 * w, shade(skin, -0.3))
    # --- eyes
    ey = hy - 0.02 * R + look_down * 0.04 * R
    erx, ery = 0.155 * R, 0.13 * R
    gx, gy = gaze[0], gaze[1] + look_down * 0.8
    for sd in (-1, 1):
        ex = hx + tx + sd * 0.34 * R
        eye = RP(ell_pts(ex, ey, erx, ery, n=28))
        cv.poly(eye, WHITE, None)
        ix = ex + clamp01(abs(gx)) * (1 if gx > 0 else -1) * 0.07 * R + turn * 0.03 * R
        iy = ey + max(-1, min(1, gy)) * 0.045 * R
        ic = RP([(ix, iy)])[0]
        cv.ellipse(ic[0], ic[1], 0.09 * R, 0.09 * R, c["iris"], None)
        cv.ellipse(ic[0], ic[1], 0.045 * R, 0.045 * R, (20, 16, 16), None)
        hl = RP([(ix + 0.03 * R, iy - 0.035 * R)])[0]
        cv.dot(hl[0], hl[1], 0.022 * R, WHITE)
        # lids
        lid = clamp01(blink + look_down * 0.35 + (0.12 if c["age"] > 0.6 else 0) + (0.1 if c.get("bags") else 0))
        if lid > 0.02:
            top = ey - ery
            ly = top + 2 * ery * lid
            lidpoly = [(ex - erx * 1.25, top - 0.06 * R), (ex + erx * 1.25, top - 0.06 * R),
                       (ex + erx * 1.25, ly), (ex - erx * 1.25, ly)]
            # clip lid to the eye: approximate with eye-shaped skin cover
            cover = [p for p in ell_pts(ex, ey, erx * 1.02, ery * 1.04, n=28) if p[1] <= ly + 0.5]
            if len(cover) > 2:
                cv.poly(RP(cover + [(ex - erx * 1.02, ly)]), skin, None)
            cv.line(RP([(ex - erx, ly), (ex + erx, ly)]) if lid < 0.98 else
                    RP(smooth_open([(ex - erx, ey), (ex, ey + 0.03 * R), (ex + erx, ey)])), INK, 3.5 * w)
            del lidpoly
        # outline (upper heavier)
        cv.line(RP(ell_pts(ex, ey, erx, ery, n=20, a0=190, a1=350)), INK, 4.2 * w)
        cv.line(RP(ell_pts(ex, ey, erx * 0.95, ery, n=14, a0=25, a1=155)), sk_d, 2.2 * w)
        if c.get("bags"):
            cv.line(RP(ell_pts(ex, ey + 0.05 * R, erx * 0.85, ery * 1.2, n=12, a0=35, a1=145)),
                    mixc(sk_d, (150, 100, 120), 0.4), 2.4 * w)
        if c["age"] > 0.5:  # crow's feet + under-eye lines
            k = c["age"]
            for j in range(3):
                a = math.radians(-20 + j * 20)
                p0 = (ex + sd * (erx + 0.04 * R), ey + math.sin(a) * 0.04 * R)
                p1 = (ex + sd * (erx + 0.04 * R + 0.1 * R * k), ey + math.sin(a) * 0.1 * R)
                cv.line(RP([p0, p1]), sk_d, 2 * w)
            cv.line(RP(ell_pts(ex, ey + 0.07 * R, erx * 0.9, ery * 1.3, n=12, a0=40, a1=140)), sk_d, 2 * w)
    # glasses
    if c.get("glasses"):
        frame = (150, 116, 60) if c["glasses"] == "round" else (40, 34, 34)
        for sd in (-1, 1):
            ex = hx + tx + sd * 0.34 * R
            if c["glasses"] == "round":
                pts = ell_pts(ex, ey, 0.24 * R, 0.22 * R, n=32)
            else:
                pts = smooth_closed([(ex - 0.25 * R, ey - 0.15 * R), (ex + 0.25 * R, ey - 0.15 * R),
                                     (ex + 0.23 * R, ey + 0.15 * R), (ex - 0.23 * R, ey + 0.15 * R)], 4, 0.25)
            cv.poly(RP(pts), (210, 230, 240, 40), frame, 3.5 * w)
            cv.line(RP([(ex - 0.12 * R, ey - 0.1 * R), (ex - 0.02 * R, ey - 0.16 * R)]), (255, 255, 255, 170), 2.5 * w)
        cv.line(RP(smooth_open([(hx + tx - 0.1 * R, ey - 0.02 * R), (hx + tx, ey - 0.06 * R),
                                (hx + tx + 0.1 * R, ey - 0.02 * R)])), frame, 3.5 * w)
        for sd in (-1, 1):
            cv.line(RP([(hx + tx + sd * 0.58 * R, ey - 0.03 * R), (hx + sd * 0.82 * R, ey - 0.06 * R)]), frame, 3 * w)
    # brows
    hair_d = shade(c["hair"], -0.35) if c["hair_style"] not in ("bun",) else (160, 160, 170)
    for sd in (-1, 1):
        ex = hx + tx + sd * 0.34 * R
        by = ey - 0.24 * R - raise_ * 0.07 * R
        inner = (ex - sd * 0.15 * R, by - worry * 0.07 * R + angry * 0.06 * R)
        mid = (ex, by - 0.035 * R + worry * 0.0 * R)
        outer = (ex + sd * 0.17 * R, by + 0.02 * R + worry * 0.03 * R - angry * 0.02 * R)
        bw = 0.05 * R * (1.25 if c.get("moustache") or c.get("beard") else 1.0)
        cv.line(RP(smooth_open([inner, mid, outer], 5)), hair_d, bw)
    # forehead / smile wrinkles
    if c["age"] > 0.5 or worry > 0.5:
        k = max(c["age"], worry * 0.6)
        for j in range(2 if k > 0.5 else 1):
            yy = hy - (0.52 + 0.08 * j) * R
            cv.line(RP(smooth_open([(hx + tx - 0.28 * R, yy + 0.02 * R), (hx + tx, yy - 0.015 * R),
                                    (hx + tx + 0.28 * R, yy + 0.02 * R)])), sk_d, 2 * w)
    # nose
    nx = hx + tx * 1.2
    nose_c = mixc(skin, (220, 90, 90), c.get("nose_red", 0.0) * 0.6)
    if c.get("nose_red"):
        p = RP([(nx, hy + 0.2 * R)])[0]
        cv.paste(glow(int(0.13 * R), (230, 100, 100), 1.5, 0.6 * c["nose_red"]), p[0], p[1])
    cv.line(RP(smooth_open([(nx - 0.03 * R + turn * 0.04 * R, ey + 0.06 * R), (nx + 0.035 * R, ey + 0.2 * R),
                            (nx + 0.07 * R, ey + 0.27 * R), (nx + 0.0 * R, ey + 0.31 * R)], 6)),
            mixc(INK, nose_c, 0.35), 3.4 * w)
    cv.line(RP(smooth_open([(nx - 0.1 * R, ey + 0.27 * R), (nx - 0.07 * R, ey + 0.31 * R),
                            (nx - 0.03 * R, ey + 0.31 * R)], 4)), sk_d, 2.6 * w)
    if c["age"] > 0.5:  # nasolabial folds
        for sd in (-1, 1):
            cv.line(RP(smooth_open([(nx + sd * 0.14 * R, ey + 0.27 * R), (nx + sd * 0.24 * R, ey + 0.4 * R),
                                    (nx + sd * 0.26 * R, ey + 0.52 * R)])), sk_d, 2.2 * w)
    # moustache
    my = hy + 0.5 * R
    if c.get("moustache"):
        cv.poly(RP(smooth_closed([(hx + tx - 0.26 * R, my - 0.02 * R), (hx + tx, my - 0.12 * R),
                                  (hx + tx + 0.26 * R, my - 0.02 * R), (hx + tx, my - 0.05 * R)], 5)),
                shade(c["hair"], 0.1), INK, 3 * w)
    # mouth
    _mouth(cv, c, hx + tx, my, R, m, smile, worry, T, RP, w)
    # sweat drops
    if sweat > 0:
        for j in range(3):
            ph = (T * 0.9 + j * 0.37) % 1
            sx = hx + (0.62 + 0.08 * j) * R * (1 if j % 2 == 0 else -1)
            sy = hy - 0.45 * R + ph * 0.5 * R
            a = sweat * (1 - ph)
            if a > 0.05:
                pts = [(sx, sy - 0.1 * R), (sx + 0.05 * R, sy), (sx, sy + 0.05 * R), (sx - 0.05 * R, sy)]
                cv.poly(smooth_closed(pts, 4, 0.4), (150, 210, 250, int(255 * a)), (60, 120, 180, int(255 * a)),
                        2.5 * w)
    _hair_front(cv, c, hx, hy, R, tilt, tx)


def _mouth(cv, c, mx, my, R, m, smile, worry, T, RP, w):
    sm = smile - worry * 0.5
    if m < 0.08:
        hw = 0.17 * R
        pts = smooth_open([(mx - hw, my - sm * 0.05 * R), (mx, my + sm * 0.035 * R), (mx + hw, my - sm * 0.05 * R)], 6)
        if c.get("lipstick"):
            cv.line(RP(pts), c["lipstick"], 7 * w)
        cv.line(RP(pts), mixc(INK, LIPS, 0.25), 3.4 * w)
        if c["age"] < 0.6:
            cv.line(RP([(mx - 0.05 * R, my + 0.09 * R), (mx + 0.05 * R, my + 0.09 * R)]), shade(c["skin"], -0.14),
                    2.2 * w)
        return
    v = viseme(T)
    hw = 0.13 * R * (0.8 + 0.45 * v) * (1 + 0.15 * m)
    dep = (0.05 + 0.2 * m * (1.25 - 0.4 * v)) * R
    top = [(mx - hw, my - sm * 0.03 * R), (mx - hw * 0.5, my - 0.03 * R), (mx, my - 0.025 * R),
           (mx + hw * 0.5, my - 0.03 * R), (mx + hw, my - sm * 0.03 * R)]
    bot = [(mx + hw * 0.6, my + dep * 0.75), (mx, my + dep), (mx - hw * 0.6, my + dep * 0.75)]
    pts = smooth_closed(top + bot, 5, 0.45)
    lip = c.get("lipstick")
    if lip:
        cv.poly(RP(smooth_closed([(px, py + (0.02 * R if py > my else -0.02 * R)) for px, py in top + bot], 5, 0.45)),
                lip, None)
    cv.poly(RP(pts), MOUTH_IN, None)
    if m > 0.25:  # upper teeth
        cv.poly(RP([(mx - hw * 0.7, my - 0.02 * R), (mx + hw * 0.7, my - 0.02 * R), (mx + hw * 0.6, my + dep * 0.22),
                    (mx - hw * 0.6, my + dep * 0.22)]), (250, 248, 240), None)
    cv.poly(RP(ell_pts(mx, my + dep * 0.82, hw * 0.55, dep * 0.25)), TONGUE, None)
    cv.poly(RP(pts), None, INK, 3.4 * w)


def _hair_front(cv, c, hx, hy, R, tilt, tx):
    st = c["hair_style"]
    hair = c["hair"]
    hd = shade(hair, -0.25)
    w = R / 100

    def RP(pts):
        return rot_pts(pts, hx, hy, tilt)

    if st == "bun":
        pts = [(hx - 0.86 * R, hy + 0.05 * R), (hx - 0.9 * R, hy - 0.45 * R), (hx - 0.5 * R, hy - 0.95 * R),
               (hx + 0.05 * R, hy - 1.04 * R), (hx + 0.55 * R, hy - 0.95 * R), (hx + 0.9 * R, hy - 0.45 * R),
               (hx + 0.86 * R, hy + 0.05 * R), (hx + 0.74 * R, hy - 0.2 * R), (hx + 0.5 * R, hy - 0.52 * R),
               (hx + 0.2 * R, hy - 0.6 * R), (hx - 0.1 * R, hy - 0.52 * R), (hx - 0.4 * R, hy - 0.6 * R),
               (hx - 0.72 * R, hy - 0.3 * R)]
        cv.poly(RP(smooth_closed(pts, 6, 0.45)), hair, INK, 4.5 * w)
        for k in range(6):
            xx = hx + (-0.62 + 0.25 * k) * R
            cv.line(RP(smooth_open([(xx, hy - 0.6 * R), (xx + 0.08 * R, hy - 0.85 * R),
                                    (xx + 0.2 * R, hy - 0.95 * R)])), hd, 2.4 * w)
    elif st == "messy":
        pts = [(hx - 0.86 * R, hy + 0.0 * R), (hx - 0.92 * R, hy - 0.5 * R), (hx - 0.75 * R, hy - 0.85 * R),
               (hx - 0.6 * R, hy - 1.12 * R), (hx - 0.42 * R, hy - 0.98 * R), (hx - 0.25 * R, hy - 1.22 * R),
               (hx - 0.05 * R, hy - 1.05 * R), (hx + 0.15 * R, hy - 1.25 * R), (hx + 0.3 * R, hy - 1.04 * R),
               (hx + 0.55 * R, hy - 1.15 * R), (hx + 0.62 * R, hy - 0.92 * R), (hx + 0.92 * R, hy - 0.6 * R),
               (hx + 0.86 * R, hy - 0.05 * R), (hx + 0.72 * R, hy - 0.35 * R), (hx + 0.45 * R, hy - 0.5 * R),
               (hx + 0.32 * R, hy - 0.62 * R), (hx + 0.1 * R, hy - 0.5 * R), (hx - 0.15 * R, hy - 0.6 * R),
               (hx - 0.42 * R, hy - 0.5 * R), (hx - 0.7 * R, hy - 0.35 * R)]
        cv.poly(RP(smooth_closed(pts, 4, 0.35)), hair, INK, 4.5 * w)
        for k in range(7):
            xx = hx + (-0.65 + 0.21 * k) * R
            cv.line(RP(smooth_open([(xx, hy - 0.55 * R), (xx + 0.05 * R, hy - 0.8 * R),
                                    (xx + 0.12 * R, hy - 1.0 * R)])), hd, 2.4 * w)
        cv.line(RP([(hx - 0.82 * R, hy - 0.1 * R), (hx - 0.8 * R, hy + 0.12 * R)]), hair, 6 * w)  # sideburns
        cv.line(RP([(hx + 0.82 * R, hy - 0.1 * R), (hx + 0.8 * R, hy + 0.12 * R)]), hair, 6 * w)
    elif st in ("short", "receding", "buzz"):
        hl = {"short": 0.55, "receding": 0.62, "buzz": 0.6}[st]
        pts = [(hx - 0.86 * R, hy - 0.05 * R), (hx - 0.88 * R, hy - 0.55 * R), (hx - 0.5 * R, hy - 0.96 * R),
               (hx, hy - 1.02 * R), (hx + 0.5 * R, hy - 0.96 * R), (hx + 0.88 * R, hy - 0.55 * R),
               (hx + 0.86 * R, hy - 0.05 * R), (hx + 0.7 * R, hy - 0.42 * R),
               (hx + 0.4 * R, hy - (hl + (0.15 if st == "receding" else 0)) * R), (hx, hy - hl * R),
               (hx - 0.4 * R, hy - (hl + (0.15 if st == "receding" else 0)) * R), (hx - 0.7 * R, hy - 0.42 * R)]
        if st == "receding":
            pts = [(hx - 0.86 * R, hy - 0.05 * R), (hx - 0.88 * R, hy - 0.5 * R), (hx - 0.6 * R, hy - 0.62 * R),
                   (hx - 0.72 * R, hy - 0.3 * R)]
            cv.poly(RP(smooth_closed(pts, 4)), hair, INK, 4 * w)
            pts = [(hx + 0.86 * R, hy - 0.05 * R), (hx + 0.88 * R, hy - 0.5 * R), (hx + 0.6 * R, hy - 0.62 * R),
                   (hx + 0.72 * R, hy - 0.3 * R)]
            cv.poly(RP(smooth_closed(pts, 4)), hair, INK, 4 * w)
            cv.line(RP(smooth_open([(hx - 0.3 * R, hy - 0.95 * R), (hx, hy - 0.99 * R), (hx + 0.3 * R,
                                                                                      hy - 0.95 * R)])),
                    hair, 5 * w)
        else:
            cv.poly(RP(smooth_closed(pts, 4, 0.4)), hair if st == "short" else mixc(hair, c["skin"], 0.35), INK,
                    4.5 * w)
    elif st == "curly":
        for k in range(7):
            a = math.radians(200 + k * 23)
            px, py = hx + math.cos(a) * 0.78 * R, hy - 0.25 * R + math.sin(a) * 0.72 * R
            r = 0.21 * R
            p = RP([(px, py)])[0]
            cv.ellipse(p[0], p[1], r, r, hair, INK, 4 * w)
            cv.line(smooth_open([(p[0] - r * 0.4, p[1]), (p[0], p[1] - r * 0.35), (p[0] + r * 0.4, p[1])]),
                    shade(hair, -0.25), 2 * w)
    elif st == "long":
        pts = [(hx - 0.88 * R, hy + 0.2 * R), (hx - 0.9 * R, hy - 0.5 * R), (hx - 0.4 * R, hy - 0.98 * R),
               (hx + 0.4 * R, hy - 0.98 * R), (hx + 0.9 * R, hy - 0.5 * R), (hx + 0.88 * R, hy + 0.2 * R),
               (hx + 0.7 * R, hy - 0.3 * R), (hx + 0.2 * R, hy - 0.45 * R), (hx - 0.3 * R, hy - 0.38 * R),
               (hx - 0.7 * R, hy - 0.2 * R)]
        cv.poly(RP(smooth_closed(pts, 5, 0.45)), hair, INK, 4.5 * w)
    # hats
    hat = c.get("hat")
    if hat == "police":
        crown = [(hx - 0.95 * R, hy - 0.5 * R), (hx - 1.05 * R, hy - 0.95 * R), (hx - 0.6 * R, hy - 1.28 * R),
                 (hx + 0.6 * R, hy - 1.28 * R), (hx + 1.05 * R, hy - 0.95 * R), (hx + 0.95 * R, hy - 0.5 * R)]
        cv.poly(RP(smooth_closed(crown, 5, 0.35)), (30, 46, 92), INK, 4.5 * w)
        cv.poly(RP([(hx - 0.92 * R, hy - 0.68 * R), (hx + 0.92 * R, hy - 0.68 * R), (hx + 0.9 * R, hy - 0.5 * R),
                    (hx - 0.9 * R, hy - 0.5 * R)]), (22, 22, 28), INK, 3.5 * w)
        cv.poly(RP(smooth_closed([(hx - 0.78 * R, hy - 0.52 * R), (hx + 0.78 * R, hy - 0.52 * R),
                                  (hx + 0.55 * R, hy - 0.36 * R), (hx - 0.55 * R, hy - 0.36 * R)], 4, 0.3)),
                (14, 14, 18), INK, 3.5 * w)
        p = RP([(hx, hy - 0.92 * R)])[0]
        cv.ellipse(p[0], p[1], 0.14 * R, 0.16 * R, (226, 198, 90), INK, 3 * w)
    elif hat == "beanie":
        cap = [(hx - 0.95 * R, hy - 0.35 * R), (hx - 0.9 * R, hy - 0.9 * R), (hx, hy - 1.25 * R),
               (hx + 0.9 * R, hy - 0.9 * R), (hx + 0.95 * R, hy - 0.35 * R)]
        cv.poly(RP(smooth_closed(cap, 6, 0.4)), (206, 46, 56), INK, 4.5 * w)
        cv.poly(RP([(hx - 0.98 * R, hy - 0.52 * R), (hx + 0.98 * R, hy - 0.52 * R), (hx + 0.95 * R, hy - 0.3 * R),
                    (hx - 0.95 * R, hy - 0.3 * R)]), (236, 236, 240), INK, 3.5 * w)
        p = RP([(hx, hy - 1.3 * R)])[0]
        cv.ellipse(p[0], p[1], 0.2 * R, 0.2 * R, (240, 240, 244), INK, 3.5 * w)
        for k in range(6):
            xx = hx + (-0.7 + 0.28 * k) * R
            cv.line(RP([(xx, hy - 0.58 * R), (xx + 0.04 * R, hy - 0.95 * R)]), (170, 30, 40), 2.5 * w)


def _arm(cv, c, x, y, R, side, ua, fa, hand, hold, T):
    w = R / 100
    cl = c["cloth"]
    if c["outfit"] == "vest":
        cl = (240, 240, 244)  # shirt sleeves
    sh = (x + side * 1.0 * R, y + 0.5 * R)
    a1 = math.radians(ua)
    el = (sh[0] + side * math.sin(a1) * 1.28 * R, sh[1] + math.cos(a1) * 1.28 * R)
    a2 = math.radians(fa)
    wr = (el[0] + side * math.sin(a2) * 1.15 * R, el[1] + math.cos(a2) * 1.15 * R)
    cv.poly(capsule_pts(sh, el, 0.3 * R, 0.25 * R), cl, INK, 4.5 * w)
    cv.poly(capsule_pts(el, wr, 0.25 * R, 0.21 * R), cl, INK, 4.5 * w)
    # elbow crease
    cv.line([(el[0] - 0.08 * R, el[1] - 0.02 * R), (el[0] + 0.06 * R, el[1] + 0.06 * R)], shade(cl, -0.3), 2.4 * w)
    if c["outfit"] == "police":
        cv.line(capsule_pts(sh, el, 0.3 * R, 0.25 * R)[:2], cl, 1)
    # cuff
    d = math.atan2(wr[1] - el[1], wr[0] - el[0])
    nx, ny = -math.sin(d), math.cos(d)
    cuff_c = shade(cl, -0.15)
    cv.line([(wr[0] + nx * 0.2 * R, wr[1] + ny * 0.2 * R), (wr[0] - nx * 0.2 * R, wr[1] - ny * 0.2 * R)], cuff_c,
            7 * w)
    if hold and hold[1] == "watch":
        pass
    _hand(cv, c, wr, d, R, side, hand)
    if c is PEOPLE["oma"] and side == -1:  # wristwatch on the left wrist
        cx, cy = wr[0] - math.cos(d) * 0.06 * R, wr[1] - math.sin(d) * 0.06 * R
        cv.ellipse(cx, cy, 0.11 * R, 0.11 * R, (250, 244, 226), (180, 140, 60), 3.5 * w)
    if hold:
        hx, hy = wr[0] + math.cos(d) * 0.3 * R, wr[1] + math.sin(d) * 0.3 * R
        if hold[1] == "card":
            cv.rect(hx - 0.32 * R, hy - 0.2 * R, hx + 0.32 * R, hy + 0.2 * R, (246, 160, 190), INK, 3 * w, r=0.05 * R)
            cv.rect(hx - 0.26 * R, hy - 0.12 * R, hx - 0.06 * R, hy + 0.12 * R, (210, 120, 150), None)
            cv.line([(hx + 0.0 * R, hy - 0.06 * R), (hx + 0.24 * R, hy - 0.06 * R)], (190, 100, 130), 3 * w)
            cv.line([(hx + 0.0 * R, hy + 0.06 * R), (hx + 0.18 * R, hy + 0.06 * R)], (190, 100, 130), 3 * w)
        elif hold[1] == "scanner":
            cv.rect(hx - 0.14 * R, hy - 0.3 * R, hx + 0.14 * R, hy + 0.3 * R, (50, 54, 64), INK, 3 * w, r=0.06 * R)
            cv.rect(hx - 0.1 * R, hy - 0.24 * R, hx + 0.1 * R, hy - 0.02 * R, (120, 220, 160), None)


def _hand(cv, c, wr, d, R, side, kind):
    w = R / 100
    skin = c["skin"]
    ca, sa = math.cos(d), math.sin(d)

    def L(u, v):  # local: u along forearm, v across (positive = toward thumb side)
        vs = v * (-side)
        return (wr[0] + ca * u - sa * vs, wr[1] + sa * u + ca * vs)

    palm = [L(0.0, -0.15 * R), L(0.26 * R, -0.17 * R), L(0.36 * R, -0.05 * R), L(0.34 * R, 0.12 * R),
            L(0.12 * R, 0.16 * R), L(0.0, 0.14 * R)]
    if kind == "point":
        cv.poly(capsule_pts(L(0.3 * R, 0.05 * R), L(0.66 * R, 0.06 * R), 0.055 * R, 0.05 * R), skin, INK, 3.5 * w)
    if kind == "thumb":
        cv.poly(capsule_pts(L(0.12 * R, 0.12 * R), L(0.1 * R, 0.5 * R), 0.07 * R, 0.06 * R), skin, INK, 3.5 * w)
    if kind == "open":
        for j, v in enumerate((-0.13, -0.045, 0.04, 0.12)):
            cv.poly(capsule_pts(L(0.3 * R, v * R), L(0.52 * R - abs(v) * 0.4 * R, v * 1.25 * R), 0.045 * R,
                                0.04 * R), skin, INK, 3 * w)
    cv.poly(smooth_closed(palm, 5, 0.45), skin, INK, 4 * w)
    if kind in ("relax", "fist", "point", "thumb"):
        for v in (-0.1, -0.02, 0.06):
            if kind == "point" and v > 0.04:
                continue
            cv.line([L(0.28 * R, v * R), L(0.35 * R, v * R)], shade(skin, -0.3), 2.4 * w)
    if kind != "thumb":
        cv.poly(capsule_pts(L(0.08 * R, 0.13 * R), L(0.24 * R, 0.2 * R), 0.06 * R, 0.05 * R), skin, INK, 3.2 * w)
