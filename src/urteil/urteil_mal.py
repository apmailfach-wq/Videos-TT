"""„URTEIL MAL.“ – Wer wird bestraft? Guessing-game series (≈ 64 s per episode, 4 cases).

Two white stick figures (A top, B bottom) do almost the same thing with one small
difference. Freeze + countdown („Wer muss zahlen? A · B · BEIDE“), gavel slam,
the losing side turns red and gets a big fine receipt („Strafzettel“), the other
turns gold. End card: solutions + ranking → viewers comment their score.

    EP=1 python3 urteil_mal.py        # Teil 1 Weihnachten -> ../../urteil-mal-teil1.mp4
    EP=2 python3 urteil_mal.py        # Teil 2 Winter      -> ../../urteil-mal-teil2.mp4
    EP=1 python3 urteil_mal.py preview 4 10 14
"""
import math
import os
import subprocess
import sys
import wave
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "mentality"))
import mentality as m  # noqa: E402
from mentality import (pose_drink, mug, phone, Pen, font, clamp01, ease_out, ease_io, ease_back, mix, stick, pose_stand,  # noqa: E402
                       pose_cheer, pose_point, pose_sad, blend_pose, car, police, burst, bubble, lerp, ease_in,
                       draw_dust, box, firework, rocket_rise, sign, rocket, fig_walk, ease_in as _ei)

ROOT = HERE.parents[1]
EPN = int(os.environ.get("EP", "2"))
OUT = ROOT / f"urteil-mal-teil{EPN}.mp4"
BUILD = ROOT / "build" / f"urteil{EPN}"
W, H, FPS, S = 1080, 1920, 30, 2

F_HEAD, F_HEAD_B, F_HAND = m.F_HEAD, m.F_HEAD_B, m.F_HAND
F_BODY, F_BODY_M, F_BLACK, F_MONO = m.F_BODY, m.F_BODY_M, m.F_BLACK, m.F_MONO
# Same dark-violet look as „Die 1 %.“ (m.bg_image / m.BLACK).
BLACK, WHITE, ENV, GREY_D = m.BLACK, m.WHITE, m.ENV, m.GREY_D
GOLD, GOLD_L, RED = m.GOLD, m.GOLD_L, m.RED
FIG = (236, 236, 242)
GUILTY = (210, 92, 98)
INK = (24, 24, 28)
PAPER = (250, 248, 242)
ICE = (170, 215, 245)
SNOW = (225, 232, 248)

HOOK, CASE, END = 3.2, 13.5, 7.0
ACT_END, Q_END = 5.0, 8.4
GA, GB = 830, 1470
PZ = 1.12


# ====================================================================== props
def snow_ground(p, y, t):
    p.rect(50, y - 12, 1030, y + 4, fill=SNOW, r=6)
    for k in range(9):
        p.ell(90 + k * 115, y - 10, 46, 14, fill=SNOW)
    for k in range(26):
        x = (k * 97 + 40 * math.sin(k)) % 980 + 50
        yy = y - 420 + ((k * 53 + t * 70) % 400)
        p.ell(x + 8 * math.sin(t * 2 + k), yy, 3.5, fill=(200, 208, 228))


def tire_icon(p, x, y, label, col, flake):
    p.ell(x, y, 46, fill=BLACK, outline=col, width=10)
    p.ell(x, y, 18, outline=col, width=5)
    for k in range(8):
        a = k * math.pi / 4
        p.line([(x + 30 * math.cos(a), y + 30 * math.sin(a)), (x + 46 * math.cos(a), y + 46 * math.sin(a))], col, 4)
    p.text(x + 66, y - 22, label, F_MONO, 30, col, anchor="lt")
    if flake:
        fx, fy = x + 66 + p.tw(label, F_MONO, 30) + 34, y - 4
        for k in range(3):
            a = k * math.pi / 3
            p.line([(fx - 18 * math.cos(a), fy - 18 * math.sin(a)), (fx + 18 * math.cos(a), fy + 18 * math.sin(a))], col, 4)


def ice_car(p, g, x, y, col, clear, hole=False, head=False, smoke_t=None):
    car(p, g, x, y, col, head=head)
    # windshield ice overlay (front window of the car, facing right)
    win = [(x + 2, y - 108), (x + 44, y - 108), (x + 68, y - 76), (x + 2, y - 76)]
    if clear < 1:
        p.poly(win, fill=mix(BLACK, ICE, 0.85 * (1 - clear)))
        p.poly([(x - 34, y - 108), (x - 6, y - 108), (x - 6, y - 76), (x - 58, y - 76)], fill=mix(BLACK, ICE, 0.85))
        p.rect(x - 118, y - 124, x + 52, y - 116, fill=SNOW, r=4)
    if hole:
        p.ell(x + 30, y - 92, 9, fill=BLACK)
    if smoke_t is not None:
        for k in range(5):
            a = (smoke_t * 0.8 + k / 5) % 1.0
            p.ell(x - 140 - 90 * a, y - 40 - 50 * a, 14 + 30 * a, fill=mix(BLACK, (150, 150, 160), 0.7 * (1 - a)))


def scraper(p, x, y, col):
    p.line([(x, y), (x + 34, y - 26)], col, 7)
    p.line([(x + 26, y - 40), (x + 46, y - 12)], col, 9)


def ring(p, g, x, y, col):
    p.ell(x, y, 16, outline=col, width=5)
    p.poly([(x - 9, y - 16), (x, y - 30), (x + 9, y - 16)], fill=(200, 235, 255))
    if g is not None:
        g.ell(x, y - 22, 26, fill=(80, 100, 120))


def broken_heart(p, x, y, t, col=(200, 60, 80)):
    s = 1 + 0.06 * math.sin(t * 5)
    pts_l = [(x, y + 40 * s), (x - 46 * s, y - 2 * s), (x - 40 * s, y - 30 * s), (x - 18 * s, y - 36 * s),
             (x, y - 20 * s), (x - 8 * s, y + 2 * s), (x + 4 * s, y + 14 * s)]
    pts_r = [(x + 8, y + 40 * s), (x + 8 + 46 * s, y - 2 * s), (x + 8 + 40 * s, y - 30 * s),
             (x + 8 + 18 * s, y - 36 * s), (x + 8, y - 20 * s), (x + 16 * s, y + 2 * s), (x + 4 * s, y + 14 * s)]
    p.poly(pts_l, fill=col)
    p.poly(pts_r, fill=col)


def house(p, g, x, y, t, col):
    p.rect(x - 170, y - 270, x + 170, y, fill=BLACK, outline=col, width=6)
    p.poly([(x - 195, y - 265), (x, y - 370), (x + 195, y - 265)], fill=BLACK)
    p.line([(x - 195, y - 265), (x, y - 370), (x + 195, y - 265)], col, 6)
    lights = [(255, 60, 140), (60, 160, 255), (255, 200, 40), (120, 255, 140)]
    for i, (wx, wy) in enumerate([(-90, -200), (40, -200), (-90, -110), (40, -110)]):
        c = lights[(i + int(t * 5)) % 4]
        p.rect(x + wx, y + wy, x + wx + 60, y + wy + 55, fill=mix(BLACK, c, 0.65), outline=col, width=4)
        if g is not None:
            g.ell(x + wx + 30, y + wy + 28, 60, fill=tuple(v // 3 for v in c))
    # music notes
    for k in range(4):
        a = (t * 0.5 + k / 4) % 1.0
        nx, ny = x + 120 + 40 * math.sin(a * 6 + k), y - 260 - 180 * a
        c = mix(BLACK, WHITE, 1 - a)
        p.ell(nx, ny, 10, 8, fill=c)
        p.line([(nx + 9, ny), (nx + 9, ny - 34)], c, 4)
        p.line([(nx + 9, ny - 34), (nx + 24, ny - 26)], c, 4)


def clock_tag(p, x, y, txt, col, size=34):
    w = p.tw(txt, F_MONO, size) + 36
    p.rect(x - w / 2, y - 40, x + w / 2, y + 22, fill=BLACK, outline=col, width=5, r=10)
    p.text(x, y - 32, txt, F_MONO, size, col)


# ---- props from Teil 1
def church(p, g, x, y, col, t):
    p.rect(x - 120, y - 230, x + 120, y, fill=BLACK, outline=col, width=6)
    p.poly([(x - 140, y - 225), (x, y - 320), (x + 140, y - 225)], fill=BLACK)
    p.line([(x - 140, y - 225), (x, y - 320), (x + 140, y - 225)], col, 6)
    p.rect(x + 40, y - 420, x + 110, y - 230, fill=BLACK, outline=col, width=6)
    p.poly([(x + 30, y - 415), (x + 75, y - 500), (x + 120, y - 415)], fill=BLACK)
    p.line([(x + 30, y - 415), (x + 75, y - 500), (x + 120, y - 415)], col, 6)
    p.line([(x + 75, y - 500), (x + 75, y - 545)], col, 6)
    p.line([(x + 58, y - 528), (x + 92, y - 528)], col, 6)
    for wx in (-70, 0):
        p.rect(x + wx - 18, y - 180, x + wx + 18, y - 110, fill=(70, 55, 25), outline=col, width=4, r=18)
        if g is not None:
            g.ell(x + wx, y - 145, 40, fill=(70, 50, 10))
    p.rect(x - 30, y - 80, x + 30, y, outline=col, width=5, r=24)


def field(p, y, col):
    for k in range(18):
        gx = 120 + k * 50 + 15 * math.sin(k * 2.3)
        p.line([(gx, y), (gx - 6, y - 18)], col, 3)
        p.line([(gx, y), (gx + 6, y - 22)], col, 3)
    for k in range(10):
        p.ell(700 + k * 30, y - 240 + 6 * math.sin(k), 3, fill=(90, 90, 110))


def bicycle(p, x, y, col):
    r = 42
    p.ell(x - 70, y - r, r, outline=col, width=6)
    p.ell(x + 70, y - r, r, outline=col, width=6)
    p.line([(x - 70, y - r), (x - 10, y - r), (x - 30, y - 110), (x - 70, y - r)], col, 6)
    p.line([(x - 10, y - r), (x + 50, y - 110), (x + 70, y - r)], col, 6)
    p.line([(x - 30, y - 110), (x + 50, y - 110)], col, 6)
    p.line([(x - 45, y - 125), (x - 15, y - 125)], col, 7)
    p.line([(x + 50, y - 110), (x + 44, y - 140), (x + 70, y - 145)], col, 6)


def fir(p, g, x, y, col, ang=0.0, s=1.0):
    ca, sa = math.cos(ang), math.sin(ang)

    def R(dx, dy):
        return (x + dx * ca - dy * sa, y + dx * sa + dy * ca)
    p.line([R(0, 0), R(0, -30 * s)], col, 8)
    for i, (w, h0) in enumerate([(90, 30), (72, 95), (54, 155), (34, 210)]):
        pts = [R(-w * s, -h0 * s), R(0, -(h0 + 95) * s), R(w * s, -h0 * s)]
        p.poly(pts, fill=BLACK)
        p.line(pts + [pts[0]], col, 6)


def saw(p, x, y, col, t):
    off = 12 * math.sin(t * 22)
    p.line([(x - 60 + off, y), (x + 40 + off, y)], col, 6)
    for k in range(6):
        sx = x - 55 + off + k * 16
        p.line([(sx, y), (sx + 8, y + 10), (sx + 16, y)], col, 3)
    p.rect(x + 40 + off, y - 12, x + 70 + off, y + 12, outline=col, width=5, r=6)


def branches(p, x, y, col):
    for k in range(3):
        a = -0.5 + k * 0.5
        p.line([(x, y), (x + 70 * math.sin(a), y - 70 * math.cos(a))], col, 5)
        for j in range(4):
            bx = x + (20 + j * 14) * math.sin(a)
            by = y - (20 + j * 14) * math.cos(a)
            p.line([(bx, by), (bx - 12, by - 6)], col, 3)
            p.line([(bx, by), (bx + 12, by - 6)], col, 3)


def gavel(p, g, cx, cy, ang):
    ca, sa = math.cos(ang), math.sin(ang)

    def R(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)
    # handle
    hp = [R(-12, 0), R(12, 0), R(12, 260), R(-12, 260)]
    p.poly(hp, fill=(150, 100, 60))
    head = [R(-90, -45), R(90, -45), R(90, 45), R(-90, 45)]
    p.poly(head, fill=(120, 76, 44))
    for bx in (-90, 90):
        band = [R(bx - 10 if bx > 0 else bx, -48), R(bx + 10 if bx < 0 else bx, -48), R(bx + 10 if bx < 0 else bx, 48),
                R(bx - 10 if bx > 0 else bx, 48)]
        p.poly(band, fill=GOLD)


def star(p, cx, cy, q, rot, r_out, r_in, col):
    n = 14
    pts = [(cx + (r_out if k % 2 == 0 else r_in) * q * math.cos(rot + k * math.pi / n),
            cy + (r_out if k % 2 == 0 else r_in) * q * math.sin(rot + k * math.pi / n)) for k in range(2 * n)]
    p.poly(pts, fill=col)


# ====================================================================== cases
# fn(p, g, y, u, col, who, state)  state: None | "red" | "gold"
def c_reifen(p, g, y, u, col, who, state):
    snow_ground(p, y, u)
    k = ease_io(u / ACT_END)
    x = 180 + 600 * k
    slide = who == "A" and 1.5 < u < ACT_END
    wob = 0.06 * math.sin(u * 9) if slide else 0
    if slide:
        for j in range(4):
            sx = x - 160 - j * 60
            p.line([(sx, y - 4 + 6 * math.sin(j + u * 9)), (sx - 40, y - 4)], (140, 140, 150), 4)
    car(p, g, x, y + 0, col, head=True, lights=True, f=1, s=1.0) if not wob else car(p, g, x + 14 * math.sin(u * 9), y,
                                                                                       col, head=True, lights=True)
    tire_icon(p, 300, y - 330, "SOMMERREIFEN" if who == "A" else "ALLWETTER", col, flake=who == "B")


def c_eis(p, g, y, u, col, who, state):
    snow_ground(p, y, u)
    cx = 560
    if who == "A":
        if u < 2.4:
            ice_car(p, g, cx, y, col, 0.0, hole=u > 1.2)
            pose = pose_point(1.7 + 0.25 * math.sin(u * 16))
            j = stick(p, g, cx + 170, y, pose, col, state == "gold", f=-1)
            scraper(p, j["hand_r"][0] - 10, j["hand_r"][1], col)
        else:
            dx = 230 * ease_io((u - 2.8) / 2.0)
            ice_car(p, g, cx + dx, y, col, 0.0, hole=True, head=True)
            p.text(cx + dx + 30, y - 210, "Guckloch", F_HAND, 40, col)
    else:
        clear = clamp01((u - 0.6) / 3.6)
        ice_car(p, g, cx, y, col, clear, smoke_t=u)
        p.text(cx - 230, y - 200, "Motor läuft", F_HAND, 40, col)
        pose = pose_point(1.7 + 0.35 * math.sin(u * 12))
        j = stick(p, g, cx + 170, y, pose, col, state == "gold", f=-1)
        scraper(p, j["hand_r"][0] - 10, j["hand_r"][1], col)


def c_trennung(p, g, y, u, col, who, state):
    me_x, ex_x = 400, 780
    broken_heart(p, 600, y - 220, u)
    ex_pose = pose_stand()
    if who == "A":
        ex_pose = pose_point(1.0)
        ej = stick(p, g, ex_x, y, ex_pose, ENV, f=-1)
        box(p, ej["hand_r"][0] - 30, ej["hand_r"][1] + 30, "PS5", ENV, w=90, h=70)
        mp = pose_point(1.4) if state != "red" else pose_sad()
        stick(p, g, me_x, y, mp, col, state == "gold")
        if state is None:
            bubble(p, me_x + 20, y - 300, "„Gib die PS5 zurück!“", col, u - 0.6, 36)
        if u > 2.4 and state is None:
            bubble(p, ex_x, y - 270, "Nö.", ENV, u - 2.4, 36)
    else:
        k = clamp01((u - 2.6) / 1.2) if state != "red" else 0
        ej = stick(p, g, ex_x, y, pose_point(1.2) if u > 2.4 else pose_stand(), ENV, f=-1)
        mj = stick(p, g, me_x, y, pose_point(1.3) if state != "gold" else pose_cheer(u), col, state == "gold")
        rx = lerp(ej["hand_r"][0], mj["hand_r"][0] + 20, ease_io(k))
        ry = lerp(ej["hand_r"][1], mj["hand_r"][1], ease_io(k)) - 10
        ring(p, g, rx, ry, GOLD_L)
        if state is None:
            bubble(p, me_x + 60, y - 300, "„Verlobung geplatzt. Ring zurück?“", col, u - 0.6, 34)


def c_party(p, g, y, u, col, who, state):
    house(p, g, 520, y, u, col)
    np_ = pose_stand()
    np_.update(sl=0.6, el=1.9, sr=-0.6, er=-1.9)
    stick(p, g, 250, y, np_ if u < 2.0 else pose_point(1.4), ENV)
    p.text(250, y - 300, "Nachbar", F_HAND, 36, ENV)
    if u > 2.0:
        bubble(p, 320, y - 380, "„Ruhe!!“", ENV, u - 2.0, 38)
    if who == "B" and u > 3.4:
        m.police_arrive(p, g, y, u, 3.4, x_end=860)


# ---------------------------------------------------------------- Teil 1 cases (Weihnachten / Silvester)
def c1_rakete(p, g, y, u, col, who, state):
    if who == "A":
        church(p, g, 800, y, ENV, u)
    else:
        field(p, y, ENV)
    p.rect(530, y - 70, 570, y, outline=ENV, width=5, r=8)
    pose = pose_point(1.1) if u < 2.4 else (pose_sad() if state == "red" else pose_cheer(u))
    stick(p, g, 360, y, pose, col, state == "gold")
    if u < 2.4:
        rocket(p, g, 550, y - 110, 0.0, col, flame=u > 1.8)
    rocket_rise(p, g, 550, y - 110, y - 420, u - 2.4, 0.9)
    firework(p, g, 550, y - 420, u - 3.3, (255, 200, 90), r=170, n=56, seed=31, col2=(255, 120, 160))
    rocket_rise(p, g, 560, y - 110, y - 340, u - 3.0, 0.8)
    firework(p, g, 650, y - 340, u - 3.8, (130, 200, 255), r=130, n=44, seed=33, col2=WHITE)
    if state == "gold":
        v = u - Q_END
        firework(p, g, 720, y - 400, v - 0.9, GOLD, r=170, n=56, seed=41, col2=WHITE)
        firework(p, g, 420, y - 360, v - 1.4, (255, 140, 200), r=140, n=48, seed=42, col2=GOLD_L)
        firework(p, g, 600, y - 300, v - 2.0, (140, 255, 180), r=120, n=44, seed=43, col2=WHITE)


def c1_heimweg(p, g, y, u, col, who, state):
    k = ease_io(u / ACT_END)
    x = 200 + 520 * k
    if who == "A":
        car(p, g, x, y, col, head=True, lights=True)
        p.text(x, y - 210, "0,4 ‰", F_MONO, 44, col)
    else:
        bicycle(p, x, y, col)
        pose = pose_stand()
        pose.update(lean=0.35, hl=1.0 + 0.5 * math.sin(u * 8), kl=-1.4, hr=1.0 - 0.5 * math.sin(u * 8), kr=-1.4,
                    sl=1.35, el=0.1, sr=1.35, er=0.1)
        stick(p, g, x - 20, y - 62, pose, col, state == "gold", s=0.9)
        p.text(x + 6 * math.sin(u * 5), y - 290, "1,7 ‰", F_MONO, 44, col)


def c1_baum(p, g, y, u, col, who, state):
    for k, tx in enumerate((120, 260, 900, 1000)):
        fir(p, None, tx, y, (60, 62, 74), s=0.9 + 0.15 * (k % 2))
    sign(p, 420, y, "STADTWALD", ENV, h=200, size=22)
    if who == "A":
        if u < 1.6:
            fig_walk(p, g, y, u, 0.2, 1.6, 300, 600, col, state == "gold")
        else:
            j = stick(p, g, 600, y, pose_cheer(u) if state == "gold" else pose_point(0.9 if u < 3.0 else 0.4), col,
                      state == "gold")
            if u > 2.4:
                branches(p, j["hand_r"][0] + 10, j["hand_r"][1], col)
        fir(p, g, 720, y, ENV, s=1.3)
        if state is None:
            p.text(330, y - 340, "„Nur ein paar Zweige.“", F_HAND, 40, col)
    else:
        fall = _ei((u - 3.0) / 0.9) * 1.45 if u > 3.0 else 0.0
        fir(p, g, 720, y, ENV if u < 3.0 else col, ang=fall, s=1.3)
        if u < 1.2:
            fig_walk(p, g, y, u, 0.2, 1.2, 300, 560, col, state == "gold")
        else:
            pose = pose_stand()
            pose.update(lean=0.5, hl=0.5, kl=-1.0, hr=-0.1, kr=-0.5, sr=1.5, er=0.0, sl=1.4, el=0.1)
            stick(p, g, 560, y, pose_sad() if state == "red" else pose, col, False)
            if u < 3.0:
                saw(p, 670, y - 40, col, u)
        if state is None:
            p.text(330, y - 340, "„Die nehm ich ganz.“", F_HAND, 40, col)


def c1_neffe(p, g, y, u, col, who, state):
    kid_x = 720
    j = stick(p, g, 400, y, pose_point(1.2) if 1.2 < u < 3.0 else (pose_cheer(u) if state == "gold" else
                                                                   pose_sad() if state == "red" else pose_stand()),
              col, state == "gold")
    kj = stick(p, g, kid_x, y, pose_point(-1.0) if u > 2.4 else pose_stand(), (205, 205, 215), s=0.62, f=-1)
    p.text(kid_x, y - 200, "Neffe, 14", F_HAND, 34, ENV)
    k = clamp01((u - 1.6) / 0.8)
    hx = lerp(j["hand_r"][0], kj["hand_r"][0], ease_io(k))
    hy = lerp(j["hand_r"][1], kj["hand_r"][1], ease_io(k))
    if who == "A":
        box(p, hx, hy + 20, "F2", RED, w=74, h=56)
        if u > 2.6 and int(u * 10) % 2:
            p.ell(hx, hy - 44, 8, fill=GOLD)
            if g is not None:
                g.ell(hx, hy - 44, 24, fill=(150, 100, 20))
        if state is None:
            bubble(p, 420, y - 320, "„Hier, Böller für dich!“", col, u - 0.5, 36)
    else:
        p.line([(hx, hy), (hx, hy - 80)], GOLD_L, 5)
        if u > 2.4:
            for q in range(14):
                a = u * 7 + q * 0.45
                rr = 16 + 14 * abs(math.sin(u * 23 + q))
                p.ell(hx + math.cos(a) * rr, hy - 80 + math.sin(a) * rr, 2.8, fill=GOLD_L)
            if g is not None:
                g.ell(hx, hy - 80, 60, fill=(160, 120, 40))
        if state is None:
            bubble(p, 420, y - 320, "„Hier, Wunderkerzen!“", col, u - 0.5, 36)


CASES_1 = [
    {"title": "DIE RAKETE", "sub": "31.12. · 23:59 Uhr", "fn": c1_rakete, "q": "Wer wird bestraft?",
     "red": ["A"], "answer": "A",
     "cap": ("A: neben der Kirche", "B: auf dem freien Feld"),
     "receipt": {"A": ["BUSSGELD", "Feuerwerk", "neben Kirche", "1. SprengV § 23"]},
     "rside": {"A": "right"}, "gold": {"B": "Freies Feld: erlaubt"},
     "why": "Auch an Silvester verboten: direkt bei Kirchen, Kliniken, Kinder- & Altersheimen, Fachwerkhäusern."},
    {"title": "DER HEIMWEG", "sub": "nach dem Weihnachtsmarkt", "fn": c1_heimweg, "q": "Wer wird bestraft?",
     "red": ["B"], "answer": "B",
     "cap": ("A: Auto mit 0,4 ‰", "B: Fahrrad mit 1,7 ‰"),
     "receipt": {"B": ["STRAFTAT", "ab 1,6 ‰ auch", "auf dem Fahrrad", "§ 316 StGB + MPU"]},
     "rside": {"B": "left"}, "gold": {"A": "Kein Bußgeld*"},
     "why": "*unter 0,5 ‰, ohne Ausfallerscheinungen, nicht in Probezeit / ab 21. Trotzdem: lass es."},
    {"title": "DER WEIHNACHTSBAUM", "sub": "im Stadtwald", "fn": c1_baum, "q": "Wer wird bestraft?",
     "red": ["B"], "answer": "B",
     "cap": ("A: ein paar Zweige", "B: die ganze Tanne"),
     "receipt": {"B": ["DIEBSTAHL", "Tanne aus", "fremdem Wald", "§ 242 StGB"]},
     "rside": {"B": "right"}, "gold": {"A": "Zweige: erlaubt"},
     "why": "Ein paar Zweige für den Eigenbedarf sind ok (§ 39 BNatSchG) – nicht in Schutzgebieten."},
    {"title": "DAS GESCHENK", "sub": "Silvester mit der Familie", "fn": c1_neffe, "q": "Wer bekommt Ärger?",
     "red": ["A"], "answer": "A",
     "cap": ("A: Böller für den Neffen (14)", "B: Wunderkerzen für den Neffen (14)"),
     "receipt": {"A": ["BUSSGELD", "F2-Böller", "erst ab 18", "1. SprengV"]},
     "rside": {"A": "right"}, "gold": {"B": "Wunderkerze (F1): ab 12"},
     "why": "Böller (Kategorie F2) nur ab 18. Wunderkerzen sind Kategorie F1 und ab 12 erlaubt."},
]


CASES_2 = [
    {"title": "DIE REIFEN", "sub": "Schnee auf der Straße", "fn": c_reifen, "q": "Wer muss zahlen?",
     "red": ["A"], "answer": "A",
     "cap": ("A: Sommerreifen", "B: Allwetterreifen ❄".replace("❄", "(mit Schneeflocke)")),
     "receipt": {"A": ["60 €", "+ 1 Punkt", "Sommerreifen", "bei Schnee"]},
     "rside": {"A": "left"}, "gold": {"B": "Allwetter: erlaubt"},
     "why": "Bei Glätte & Schnee: Winter- oder Allwetterreifen mit Schneeflocken-Symbol (§ 2 Abs. 3a StVO)."},
    {"title": "DAS EISAUTO", "sub": "7:15 Uhr, minus 5 Grad", "fn": c_eis, "q": "Wer muss zahlen?",
     "red": ["A", "B"], "answer": "BEIDE",
     "cap": ("A: nur ein Guckloch", "B: Motor läuft beim Kratzen"),
     "receipt": {"A": ["10 €", "Sicht", "behindert", "§ 23 StVO"], "B": ["80 €", "Motor", "warmlaufen", "§ 30 StVO"]},
     "rside": {"A": "left", "B": "left"}, "gold": {},
     "why": "Überraschung: Der Fleißige zahlt mehr. Motor unnötig laufen lassen kostet 80 €."},
    {"title": "DIE TRENNUNG", "sub": "zwei Tage nach Weihnachten", "fn": c_trennung, "q": "Wer kriegt's zurück?",
     "red": ["A"], "answer": "B",
     "cap": ("A: will die PS5 zurück", "B: will den Verlobungsring zurück"),
     "receipt": {"A": ["0 €", "Geschenk ist", "Geschenk", "§ 516 BGB"]},
     "rside": {"A": "right"}, "gold": {"B": "Ring zurück (§ 1301 BGB)"},
     "why": "Geschenke bleiben geschenkt (Ausnahme: grober Undank). Verlobungsgeschenke gehen zurück."},
    {"title": "DIE PARTY", "sub": "laute Musik um 0:30 Uhr", "fn": c_party, "q": "Wer wird bestraft?",
     "red": ["B"], "answer": "B",
     "cap": ("A: an Silvester", "B: am 2. Januar"),
     "receipt": {"B": ["bis 5.000 €", "Ruhestörung", "§ 117 OWiG", ""]},
     "rside": {"B": "left"}, "gold": {"A": "Silvester: meist toleriert"},
     "why": "Silvesternacht wird meist toleriert. Sonst gilt ab 22 Uhr Nachtruhe."},
]

# ---------------------------------------------------------------- Teil 3 cases (Winter-Alltag)
SNOWY = (205, 205, 215)


def home(p, g, x, y, col, lit=True):
    p.rect(x - 150, y - 250, x + 150, y, fill=BLACK, outline=col, width=6)
    roof = [(x - 175, y - 245), (x, y - 340), (x + 175, y - 245)]
    p.poly(roof, fill=BLACK)
    p.line(roof, col, 6)
    p.line([(x - 160, y - 252), (x, y - 330), (x + 160, y - 252)], SNOW, 7)
    p.rect(x - 38, y - 112, x + 38, y, outline=col, width=5, r=6)
    for wx in (-115, 62):
        c = (255, 205, 120) if lit else (30, 30, 52)
        p.rect(x + wx, y - 205, x + wx + 54, y - 150, fill=mix(BLACK, c, 0.8), outline=col, width=4)
        if lit and g is not None:
            g.ell(x + wx + 27, y - 178, 50, fill=(110, 80, 30))


def fallen(p, g, x, y, col, t, glow=False):
    if glow and g is not None:
        g.ell(x, y - 20, 120, fill=(120, 85, 15))
    p.ell(x - 95, y - 22, 19, fill=col)
    p.line([(x - 75, y - 20), (x + 20, y - 16)], col, 11)
    p.line([(x + 20, y - 16), (x + 70, y - 44)], col, 11)
    p.line([(x + 20, y - 16), (x + 92, y - 10)], col, 11)
    p.line([(x - 50, y - 20), (x - 34, y - 62)], col, 9)
    p.line([(x - 40, y - 18), (x - 10, y + 0)], col, 9)
    for k in range(3):
        a = t * 4 + k * 2.09
        p.ell(x - 95 + 34 * math.cos(a), y - 60 + 10 * math.sin(a), 5, fill=GOLD_L)


def pose_slip():
    q = pose_stand()
    q.update(lean=-0.7, hl=1.0, kl=0.0, hr=0.5, kr=-0.3, sl=2.5, el=0.2, sr=-2.2, er=-0.2, tilt=-0.3)
    return q


def walker_fall(p, g, y, u, x0, x1, t0, t_slip, col, glow=False):
    if u < t_slip:
        fig_walk(p, g, y, u, t0, t_slip, x0, x1, col, glow)
    elif u < t_slip + 0.35:
        stick(p, g, x1, y, pose_slip(), col, glow, f=1 if x1 >= x0 else -1)
    else:
        fallen(p, g, x1, y, col, u, glow)
    if t_slip - 0.1 < u < t_slip + 0.6:
        p.text(x1, y - 300, "RUTSCH!", F_HEAD, 40, mix(BLACK, WHITE, 1 - abs(u - t_slip - 0.2) / 0.5))


def c3_gehweg(p, g, y, u, col, who, state):
    snow_ground(p, y, u)
    home(p, g, 360, y, ENV, lit=(who == "A"))
    p.ell(650, y - 4, 90, 7, fill=(185, 220, 255))
    if state is None:
        clock_tag(p, 800, y - 380, "09:00 Uhr" if who == "A" else "05:30 Uhr", col)
    if who == "A":
        j = stick(p, g, 360, y, pose_drink(((u * 0.6) % 1.0)) if state != "red" else pose_sad(), col, state == "gold")
        if state != "red":
            mug(p, g, j["hand_r"][0] - 6, j["hand_r"][1] - 10, col, steam_t=u)
        if state is None:
            bubble(p, 330, y - 330, "„Räum ich später.“", col, u - 0.6, 34)
    else:
        p.ell(422, y - 176, 16, fill=col)
        if g is not None and state == "gold":
            g.ell(422, y - 176, 40, fill=(120, 85, 15))
        for k in range(3):
            a = (u * 0.6 + k / 3) % 1.0
            p.text(450 + 40 * a, y - 230 - 90 * a, "z", F_HAND, 30 + 16 * a, mix(BLACK, col, 1 - a))
    walker_fall(p, g, y, u, 980, 650, 0.4, 2.9, SNOWY)


def c3_ampel(p, g, y, u, col, who, state):
    # traffic light
    p.line([(930, y), (930, y - 330)], ENV, 8)
    p.rect(900, y - 480, 960, y - 330, fill=(14, 12, 20), outline=ENV, width=5, r=10)
    for k, c in enumerate([(240, 50, 60), (90, 70, 20), (20, 70, 40)]):
        p.ell(930, y - 450 + k * 46, 17, fill=c)
    if g is not None:
        g.ell(930, y - 450, 70, fill=(150, 20, 25))
    p.line([(840, y - 2), (840, y - 2)], ENV, 1)
    car(p, g, 680, y, col, head=True, lights=True, s=1.3)
    # phone in the driver's hand, inside the windscreen
    px, py = 744, y - 122
    p.rect(px - 8, py - 15, px + 8, py + 15, fill=(225, 235, 250), r=3)
    if g is not None:
        g.ell(px, py, 16, fill=(70, 75, 90))
    if who == "A":
        for k in range(4):
            a = (u * 0.9 + k / 4) % 1.0
            p.ell(515 - 70 * a, y - 40 - 40 * a, 10 + 22 * a, fill=mix(BLACK, (150, 150, 165), 0.7 * (1 - a)))
        p.text(330, y - 230, "Motor läuft", F_HAND, 46, col)
    else:
        p.text(360, y - 230, "Start-Stopp: Motor aus", F_HAND, 44, col)
    if state is None:
        bubble(p, 470, y - 340, "„Nur kurz WhatsApp.“", col, u - 0.8, 34)


def c3_arbeitsweg(p, g, y, u, col, who, state):
    snow_ground(p, y, u)
    p.rect(830, y - 330, 990, y, fill=BLACK, outline=ENV, width=6)
    for r_ in range(4):
        for c_ in range(2):
            p.rect(850 + c_ * 70, y - 300 + r_ * 70, 900 + c_ * 70, y - 255 + r_ * 70, fill=mix(BLACK, (255, 205, 120), 0.5))
    p.text(910, y - 380, "BÜRO", F_MONO, 32, ENV)
    if who == "A":
        walker_fall(p, g, y, u, 160, 620, 0.3, 2.9, col, state == "gold")
    else:
        p.rect(560, y - 200, 720, y, fill=BLACK, outline=ENV, width=6)
        for k in range(5):
            p.poly([(555 + k * 34, y - 200), (589 + k * 34, y - 200), (572 + k * 34, y - 176)],
                   fill=(200, 60, 70) if k % 2 == 0 else WHITE)
        p.text(640, y - 252, "BÄCKER", F_MONO, 30, ENV)
        if u < 1.6:
            fig_walk(p, g, y, u, 0.3, 1.6, 160, 640, col, False)
        elif u < 2.1:
            pass
        else:
            walker_fall(p, g, y, u, 640, 730, 2.1, 2.9, col, False)
            if u < 2.9:
                box(p, lerp(660, 750, (u - 2.1) / 0.8), y - 60, "", col, w=36, h=40)


def c3_krank(p, g, y, u, col, who, state):
    # sick note
    p.rect(250, y - 440, 360, y - 330, fill=PAPER, r=8)
    p.rect(296, y - 420, 314, y - 360, fill=RED)
    p.rect(275, y - 399, 335, y - 381, fill=RED)
    p.text(305, y - 350, "KRANK", F_MONO, 18, INK)
    if who == "A":
        for k, tx in enumerate((900, 990)):
            fir(p, None, tx, y, (60, 62, 74), s=0.9 + 0.1 * k)
        p.rect(560, y - 200, 720, y, fill=BLACK, outline=ENV, width=6)
        p.rect(628, y - 180, 652, y - 120, fill=(60, 200, 110))
        p.rect(610, y - 162, 670, y - 138, fill=(60, 200, 110))
        p.text(640, y - 252, "APOTHEKE", F_MONO, 28, ENV)
        if u < 2.4:
            fig_walk(p, g, y, u, 0.3, 2.4, 200, 480, col, state == "gold")
        else:
            j = stick(p, g, 480, y, pose_cheer(u) if state == "gold" else pose_stand(), col, state == "gold")
            box(p, j["hand_r"][0] + 10, j["hand_r"][1] + 40, "", col, w=40, h=46)
    else:
        for k in range(6):
            a = u * 1.5 + k
            if g is not None:
                g.ell(600 + 330 * math.cos(a), y - 220 + 110 * math.sin(a * 1.3), 46,
                      fill=[(90, 20, 90), (20, 60, 110), (110, 80, 20)][k % 3])
        clock_tag(p, 820, y - 400, "03:00 Uhr", ENV) if state is None else None
        j = stick(p, g, 640, y, pose_cheer(u) if state is None else pose_sad(), col, False)
        if state is None:
            phone(p, g, j["hand_r"][0], j["hand_r"][1] - 30, col, rec=True, t=u)
        if 2.6 < u:
            k = ease_out((u - 2.6) / 0.6)
            p.text(640, y - 360 - 30 * k, "STORY GEPOSTET ↑", F_MONO, 30, mix(BLACK, RED, k)) if state is None else None


CASES_3 = [
    {"title": "DER GEHWEG", "sub": "Glatteis vor dem Haus", "fn": c3_gehweg, "q": "Wer muss zahlen?",
     "red": ["A"], "answer": "A",
     "cap": ("A: 9 Uhr – nicht geräumt", "B: 5:30 Uhr – noch nicht geräumt"),
     "receipt": {"A": ["HAFTUNG", "Schmerzensgeld", "Räumpflicht verletzt", "§ 823 BGB"]},
     "rside": {"A": "left"}, "gold": {"B": "Vor 7 Uhr: meist keine Pflicht"},
     "why": "Räumpflicht gilt meist werktags ab 7 Uhr (Gemeinde-Satzung). Wer sie verletzt, haftet bei Stürzen."},
    {"title": "DIE AMPEL", "sub": "Rot – kurz aufs Handy", "fn": c3_ampel, "q": "Wer muss zahlen?",
     "red": ["A", "B"], "answer": "BEIDE",
     "cap": ("A: Motor läuft", "B: Start-Stopp – Motor aus"),
     "receipt": {"A": ["100 €", "+ 1 Punkt", "Handy am Steuer", "§ 23 StVO"],
                 "B": ["100 €", "+ 1 Punkt", "Start-Stopp", "zählt nicht"]},
     "rside": {"A": "left", "B": "left"}, "gold": {},
     "why": "Handy nur bei komplett ausgeschaltetem Motor erlaubt. Start-Stopp zählt nicht (§ 23 StVO)."},
    {"title": "DER ARBEITSWEG", "sub": "Glatteis am Morgen", "fn": c3_arbeitsweg, "q": "Wer ist versichert?",
     "red": ["B"], "answer": "A",
     "cap": ("A: direkter Weg zur Arbeit", "B: kurzer Umweg zum Bäcker"),
     "receipt": {"B": ["PECH", "Kein Versicherungs-", "schutz beim Umweg", "§ 8 SGB VII"]},
     "rside": {"B": "left"}, "gold": {"A": "Versichert (§ 8 SGB VII)"},
     "why": "Der direkte Arbeitsweg ist gesetzlich unfallversichert. Private Umwege wie zum Bäcker nicht."},
    {"title": "DIE KRANKMELDUNG", "sub": "krankgeschrieben mit Grippe", "fn": c3_krank, "q": "Wer bekommt Ärger?",
     "red": ["B"], "answer": "B",
     "cap": ("A: Spaziergang + Apotheke", "B: Party um 3 Uhr + Story"),
     "receipt": {"B": ["ABMAHNUNG", "Party trotz", "Krankschein", "Kündigung droht"]},
     "rside": {"B": "left"}, "gold": {"A": "Spazieren & Apotheke: ok"},
     "why": "Krank heißt nicht Hausarrest. Aber was die Genesung gefährdet, kann eine Abmahnung bringen."},
]


# ---------------------------------------------------------------- Polizei-Kontrolle (Teil 1)
COP = (130, 150, 210)


def roadside(p, g, y, u):
    m.ground(p, y)
    car(p, g, 230, y, ENV, lights=False)
    m.police(p, g, 900, y, u, s=1.0)


def officer(p, g, x, y, pose=None):
    return stick(p, g, x, y, pose or pose_stand(), COP, False, f=-1, hat="cap")


def c4_name(p, g, y, u, col, who, state):
    roadside(p, g, y, u)
    oj = officer(p, g, 720, y, pose_point(0.9))
    p.rect(oj["hand_r"][0] - 20, oj["hand_r"][1] - 34, oj["hand_r"][0] + 4, oj["hand_r"][1] + 4, fill=PAPER, r=3)
    if who == "A":
        stick(p, g, 470, y, pose_cheer(u) if state == "gold" else pose_stand(), col, state == "gold")
        if state is None:
            if u < 2.6:
                bubble(p, 430, y - 330, "„Max Muster, Hauptstr. 5.“", col, u - 0.6, 32)
            else:
                bubble(p, 430, y - 330, "„Sonst sag ich nichts.“", col, u - 2.6, 32)
    else:
        q = pose_stand()
        q.update(sl=0.6, el=1.9, sr=-0.6, er=-1.9)
        stick(p, g, 470, y, pose_sad() if state == "red" else q, col, False)
        if state is None:
            bubble(p, 430, y - 330, "„Sag ich nicht!“", col, u - 0.6, 34)
            bubble(p, 760, y - 290, "Name?!", COP, u - 2.4, 34)


def c4_pusten(p, g, y, u, col, who, state):
    roadside(p, g, y, u)
    reach = 1.15 if (who == "A" and 1.0 < u < 3.6) else 0.9
    oj = officer(p, g, 720, y, pose_point(reach))
    hx, hy = oj["hand_r"]
    if who == "A" and 1.0 < u < 3.6:
        hx, hy = lerp(hx, 560, clamp01((u - 1.0) / 0.5)), lerp(hy, y - 190, clamp01((u - 1.0) / 0.5))
    p.rect(hx - 16, hy - 40, hx + 16, hy + 10, fill=(40, 40, 52), outline=COP, width=3, r=6)
    p.line([(hx - 14, hy - 18), (hx - 44, hy - 22)], WHITE, 6)
    if who == "A" and u > 2.8:
        p.text(hx, hy - 90, "0,0 ‰", F_MONO, 38, (90, 230, 140))
    if who == "A":
        stick(p, g, 470, y, pose_cheer(u) if state == "gold" else pose_stand(), col, state == "gold")
        if state is None and u < 1.0:
            bubble(p, 430, y - 330, "„Klar, mach ich.“", col, u - 0.3, 34)
    else:
        stick(p, g, 470, y, pose_cheer(u) if state == "gold" else pose_point(1.3), col, state == "gold")
        if state is None:
            bubble(p, 430, y - 330, "„Nein danke – ist freiwillig.“", col, u - 0.8, 32)


def c4_handy(p, g, y, u, col, who, state):
    roadside(p, g, y, u)
    oj = officer(p, g, 720, y, pose_point(1.0))
    if state is None:
        bubble(p, 760, y - 300, "„Handy entsperren!“", COP, u - 0.5, 32)
    if who == "A":
        dj = stick(p, g, 470, y, pose_point(1.2) if state != "gold" else pose_cheer(u), col, state == "gold")
        k = clamp01((u - 2.0) / 0.6)
        phone(p, g, lerp(dj["hand_r"][0] + 10, oj["hand_r"][0] - 10, ease_io(k)), dj["hand_r"][1] - 30, col)
        if state is None and u > 1.4:
            bubble(p, 400, y - 330, "„PIN ist 1234.“", col, u - 1.4, 34)
    else:
        q = pose_stand()
        q.update(sr=0.4, er=2.2)
        dj = stick(p, g, 470, y, pose_cheer(u) if state == "gold" else q, col, state == "gold")
        phone(p, g, dj["hand_r"][0] + 6, dj["hand_r"][1] - 24, col)
        if state is None and u > 1.4:
            bubble(p, 400, y - 330, "„Die PIN sag ich nicht.“", col, u - 1.4, 32)


OPTS4 = ["A", "B", "BEIDE", "KEINER"]
CASES_P1 = [
    {"title": "DER NAME", "sub": "Verkehrskontrolle, 23 Uhr", "fn": c4_name, "q": "Wer bekommt Ärger?",
     "opts": OPTS4, "red": ["B"], "answer": "B",
     "cap": ("A: nur Name & Adresse", "B: verweigert alles"),
     "receipt": {"B": ["BUSSGELD", "bis 1.000 €", "Name verweigert", "§ 111 OWiG"]},
     "rside": {"B": "left"}, "gold": {"A": "Personalien reichen"},
     "why": "Name, Adresse & Geburtsdatum musst du angeben. Zu allem anderen darfst du schweigen."},
    {"title": "DAS PUSTEN", "sub": "„Einmal pusten, bitte.“", "fn": c4_pusten, "q": "Wer bekommt Ärger?",
     "opts": OPTS4, "red": [], "answer": "KEINER",
     "cap": ("A: pustet ins Röhrchen", "B: lehnt freundlich ab"),
     "receipt": {}, "rside": {}, "gold": {"A": "Pusten: freiwillig", "B": "Ablehnen: erlaubt"},
     "why": "Der Vortest ist freiwillig. Bei konkretem Verdacht kann aber eine Blutprobe angeordnet werden."},
    {"title": "DAS HANDY", "sub": "„Zeigen Sie mal Ihr Handy.“", "fn": c4_handy, "q": "Wer bekommt Ärger?",
     "opts": OPTS4, "red": [], "answer": "KEINER",
     "cap": ("A: verrät die PIN", "B: verweigert die PIN"),
     "receipt": {}, "rside": {}, "gold": {"A": "Freiwillig: ok", "B": "PIN verweigern: erlaubt"},
     "why": "Deine PIN musst du nicht verraten. Aber: Per Fingerabdruck darf die Polizei unter Umständen entsperren."},
]

EPISODES = {
    1: {"part": "TEIL 1", "cases": CASES_1, "hook": ("4 Weihnachts-Fälle.", "Wer wird bestraft?", "Schaffst du 4/4?"),
        "next": "Teil 2 folgt → Folgen", "footer": "Frohe Weihnachten!"},
    2: {"part": "TEIL 2", "cases": CASES_2, "hook": ("4 Winter-Fälle.", "Wer muss zahlen?", "Schaffst du 4/4?"),
        "next": "Teil 3 → auf meinem Profil", "footer": "Frohes neues Jahr!"},
    3: {"part": "TEIL 3", "cases": CASES_3, "hook": ("4 Winter-Alltags-Fälle.", "Wer muss zahlen?", "Schaffst du 4/4?"),
        "next": "Teil 4 kommt → Folgen", "footer": "Gute Besserung!"},
    4: {"part": "POLIZEI-KONTROLLE", "cases": CASES_P1, "out": "urteil-mal-polizei-teil1.mp4",
        "hook": ("3 Polizei-Fälle.", "Wer bekommt Ärger?", "Nr. 3 weiß fast keiner."),
        "next": "Teil 2 folgt → Folgen", "footer": "Gute Fahrt!"},
}
# Teil 1 Polizei with ElevenLabs voice-over (voice „Fiete“): timing stretched to the voice lines
EPISODES[5] = dict(EPISODES[4], out="urteil-mal-polizei-teil1-stimme.mp4",
                   timing={"HOOK": 5.9, "CASE": 18.6, "ACT_END": 7.0, "Q_END": 11.6, "END": 7.0},
                   voice_dir="voice_polizei1",
                   voice=[  # (file, anchor, offset) – anchor: "hook" | ("intro"|"q"|"verdict", case) | "end"
                       ("00_hook.mp3", "hook", 0.15),
                       ("01_intro1.mp3", ("intro", 0), 0.3), ("02_frage.mp3", ("q", 0), 0.15, 1.25),
                       ("03_urteil1.mp3", ("verdict", 0), 0.3),
                       ("04_intro2.mp3", ("intro", 1), 0.3), ("02_frage.mp3", ("q", 1), 0.15, 1.25),
                       ("05_urteil2.mp3", ("verdict", 1), 0.3),
                       ("06_intro3.mp3", ("intro", 2), 0.3), ("02_frage.mp3", ("q", 2), 0.15, 1.25),
                       ("07_urteil3.mp3", ("verdict", 2), 0.3),
                       ("08_ende.mp3", "end", 0.5),
                   ])
EP = EPISODES[EPN]
CASES = EP["cases"]
if "out" in EP:
    OUT = ROOT / EP["out"]
if "timing" in EP:
    HOOK, CASE, ACT_END, Q_END, END = (EP["timing"][k] for k in ("HOOK", "CASE", "ACT_END", "Q_END", "END"))
DUR = HOOK + CASE * len(CASES) + END


def build_voice_mix(sfx_path, out_path):
    """Place the voice clips on the timeline (leading/trailing silence trimmed) and mix with the SFX."""
    sr = 44100
    with wave.open(str(sfx_path)) as w:
        sfx = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    mix_ = np.zeros(max(len(sfx), int((DUR + 1) * sr)), np.float32)
    mix_[:len(sfx)] += 0.6 * sfx
    for item in EP["voice"]:
        fname, anchor, off = item[:3]
        tempo = item[3] if len(item) > 3 else 1.0
        pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(HERE / EP["voice_dir"] / fname),
                                       "-af", "silenceremove=start_periods=1:start_threshold=-45dB,"
                                              "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                                              f"atempo={tempo}",
                                       "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"])
        v = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
        if anchor == "hook":
            t = 0.0
        elif anchor == "end":
            t = DUR - END
        else:
            kind, ci = anchor
            t = HOOK + ci * CASE + {"intro": 0.0, "q": ACT_END, "verdict": Q_END}[kind]
        i = int((t + off) * sr)
        mix_[i:i + len(v)] += 1.0 * v[: len(mix_) - i]
    mix_ = np.clip(mix_ / max(1e-6, np.abs(mix_).max()) * 0.9, -1, 1)
    with wave.open(str(out_path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((mix_ * 32767).astype(np.int16).tobytes())


# ====================================================================== overlays
@lru_cache(maxsize=None)
def receipt_img(lines):
    rw, rh = 520, 420
    im = Image.new("RGBA", (rw * S, (rh + 24) * S), (0, 0, 0, 0))
    rp = Pen(im)
    pts = [(0, 0), (rw, 0), (rw, rh)]
    for x in range(rw, -1, -26):
        pts.append((x, rh + (14 if (x // 26) % 2 else 0)))
    pts.append((0, rh))
    rp.poly(pts, fill=PAPER)
    rp.text(rw / 2, 18, "*** STRAFZETTEL ***", F_MONO, 26, (130, 130, 136))
    big = lines[0]
    size = 92 if len(big) <= 6 else 64
    while rp.tw(big, F_HEAD, size) > rw - 50:
        size -= 2
    rp.text(rw / 2, 60, big, F_HEAD, size, RED)
    for i, l in enumerate(lines[1:]):
        rp.text(rw / 2, 60 + size * 1.25 + 8 + i * 50, l, F_BODY, 42, INK)
    for x in range(30, rw - 30, 22):
        rp.line([(x, rh - 64), (x + 12, rh - 64)], (180, 180, 186), 3)
    rp.text(rw / 2, rh - 50, EP["footer"], F_MONO, 22, (130, 130, 136))
    return im


def draw_question(c, p, g, u, q, opts=("A", "B", "BEIDE")):
    a = u - ACT_END
    c.alpha_composite(Image.new("RGBA", c.size, (0, 0, 0, int(165 * clamp01(a / 0.3)))))
    k = ease_back(a / 0.35)
    p.rect(70, 720 - 30 * k, 1010, 1080 + 30 * k, fill=(14, 14, 18), outline=WHITE, width=5, r=40)
    p.text(W / 2, 750, q, F_BLACK, 74, WHITE)
    fs = 62 if len(opts) <= 3 else 48
    ws = [max(150, p.tw(s_, F_HEAD, fs) + 56) for s_ in opts]
    gap = 26 if len(opts) <= 3 else 18
    x = W / 2 - (sum(ws) + gap * (len(opts) - 1)) / 2
    for s_, w_ in zip(opts, ws):
        col = FIG if len(s_) == 1 else GOLD
        p.rect(x, 860, x + w_, 970, outline=col, width=5, r=24)
        p.text(x + w_ / 2, 876 + (62 - fs) * 0.5, s_, F_HEAD, fs, col)
        x += w_ + gap
    p.text(W / 2, 1005, "Dein Tipp in die Kommentare ↓", F_BODY, 36, (190, 190, 200))
    rem = Q_END - ACT_END - 0.4
    frac = clamp01((a - 0.3) / rem)
    left = max(1, 3 - int(frac * 3 - 1e-6))
    cx, cy = 540, 1260
    p.ell(cx, cy, 92, fill=(14, 14, 18), outline=GREY_D, width=10)
    sub = ((a - 0.3) / (rem / 3)) % 1.0 if a > 0.3 else 0
    p.arc([cx - 92, cy - 92, cx + 92, cy + 92], -90, -90 + 360 * (1 - sub), GOLD, 12)
    if a > 0.3:
        p.text(cx, cy - 56, str(left), F_HEAD, 96, WHITE)


def draw_case(c, p, g, t, i):
    cs = CASES[i]
    u = t - (HOOK + i * CASE)
    m._T[0] = t
    vt = u - Q_END
    p.text(W / 2, 170, cs["title"], F_HEAD, 62, mix(BLACK, WHITE, ease_out(u / 0.4)))
    p.text(W / 2, 256, f"Fall {i + 1} · " + cs["sub"], F_BODY, 38, mix(BLACK, (205, 195, 225), ease_out((u - 0.2) / 0.4)))
    for y, who in ((GA, "A"), (GB, "B")):
        state = None if vt < 0 else ("red" if who in cs["red"] else "gold")
        col = FIG if state is None else (GUILTY if state == "red" else GOLD)
        if state == "red" and g is not None:
            g.rect(0, y - 480, W, y, fill=(40, 4, 6))
        pz = p.zoomed(PZ, 540 * (1 - PZ), y * (1 - PZ))
        gz = g.zoomed(PZ, 540 * (1 - PZ), y * (1 - PZ))
        uu = ACT_END if ACT_END <= u < Q_END else u
        cs["fn"](pz, gz, y, uu, col, who, state)
        bc = col if state else WHITE
        p.ell(80, y - 425, 44, fill=BLACK, outline=bc, width=6)
        p.text(80, y - 454, who, F_HEAD, 48, bc)
        p.text(W / 2, y + 22, cs["cap"][0 if who == "A" else 1], F_BODY, 42, mix(BLACK, col, ease_out((u - 0.3) / 0.4)))
    if ACT_END <= u < Q_END:
        draw_question(c, p, g, u, cs["q"], cs.get("opts", ("A", "B", "BEIDE")))
    if vt < 0:
        if u < ACT_END:
            p.text(W / 2, 925, "Achte auf den Unterschied …", F_BODY, 38, (170, 170, 180))
        return
    # receipts (big) and gold pills
    for y, who in ((GA, "A"), (GB, "B")):
        if who in cs["red"]:
            k = ease_out((vt - 0.3) / 0.45)
            if k > 0:
                im = receipt_img(tuple(cs["receipt"][who]))
                sc = 1 + 0.5 * (1 - k)
                im2 = im.rotate(-4 if cs["rside"][who] == "right" else 4, resample=Image.BICUBIC, expand=True)
                im2 = im2.resize((int(im2.width * sc), int(im2.height * sc)), Image.BICUBIC)
                if k < 1:
                    im2.putalpha(im2.getchannel("A").point(lambda v, k=k: int(v * k)))
                wpx = im2.width / S
                cx = 380 if cs["rside"][who] == "left" else W - 40 - 260
                c.alpha_composite(im2, (int((cx - wpx / 2) * S), int((y - 440 - (im2.height / S - 444) / 2) * S)))
        elif who in cs["gold"]:
            a = vt - 0.6
            if a > 0:
                q = ease_back(a / 0.35)
                s = cs["gold"][who]
                tw = p.tw(s, F_HEAD_B, 42)
                x1 = W - 50
                x0 = x1 - tw - 70
                yy = y - 410
                p.rect(x0, yy, x1, yy + 86, fill=(22, 16, 4), outline=GOLD, width=6, r=43)
                p.text((x0 + x1) / 2, yy + 18 + (1 - q) * 14, s, F_HEAD_B, 42, GOLD)
                if g is not None:
                    g.rect(x0, yy, x1, yy + 86, fill=(110, 80, 15))
                burst(p, g, (x0 + x1) / 2, yy + 43, a * 1.3, GOLD, r=230, n=26)
    # explanation
    e = ease_out((vt - 1.4) / 0.5)
    if e > 0:
        parts, line = [], ""
        for w_ in cs["why"].split():
            if p.tw((line + " " + w_).strip(), F_BODY, 32) > 930:
                parts.append(line.strip())
                line = w_
            else:
                line += " " + w_
        parts.append(line.strip())
        h = 28 + 44 * len(parts[:2])
        p.rect(50, 898, 1030, 898 + h, fill=(16, 16, 22), outline=(60, 60, 72), width=3, r=24)
        for k_, l_ in enumerate(parts[:2]):
            p.text(W / 2, 912 + k_ * 44, l_, F_BODY, 32, mix(BLACK, WHITE, e))
    else:
        p.text(W / 2, 925, "URTEIL: " + cs["answer"], F_HEAD, 46, WHITE)
    if vt < 0.9:
        q = ease_back(vt / 0.16, 2.2)
        lay = Image.new("RGBA", c.size, (0, 0, 0, 0))
        lp = Pen(lay)
        star(lp, 540, 950, q, vt * 0.6, 360, 240, RED + (255,))
        star(lp, 540, 950, q, vt * 0.6, 312, 208, GOLD + (255,))
        if q > 0.3:
            lp.text(540, 950 - 78 * q, cs["answer"] + "!", F_HEAD, 120 * q if len(cs["answer"]) < 3 else 96 * q,
                    RED + (255,), stroke=8 * q, sfill=WHITE + (255,))
        gavel(lp, None, 800, 690, -0.9 + 0.9 * ease_out(vt / 0.12))
        fade = 1 - clamp01((vt - 0.7) / 0.2)
        if fade < 1:
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * fade)))
        c.alpha_composite(lay)


def draw_hook(c, p, g, t):
    p.text(W / 2, 250, "URTEIL MAL.", F_HEAD, 58, WHITE)
    p.text(W / 2, 335, EP["part"], F_HEAD_B, 38, (205, 195, 225))
    p.text(W / 2, 470, EP["hook"][0], F_BLACK, 84 if len(EP["hook"][0]) > 17 else 90, WHITE)
    k = ease_out((t - 0.5) / 0.4)
    p.text(W / 2, 590, EP["hook"][1], F_BLACK, 90, mix(BLACK, WHITE, k))
    k2 = ease_out((t - 1.2) / 0.4)
    s3 = 80
    while p.tw(EP["hook"][2], F_BLACK, s3) > 960:
        s3 -= 2
    p.text(W / 2, 730, EP["hook"][2], F_BLACK, s3, mix(BLACK, GOLD, k2))
    if g is not None and k2 > 0:
        g.rect(200, 740, 880, 830, fill=tuple(int(v * 0.35 * k2) for v in GOLD))
    a = t - 1.9
    gavel(p, g, 600, 1060, -0.9 + 0.9 * ease_out(a / 0.14) if a > 0 else -0.9)
    p.rect(380, 1290, 720, 1340, fill=(120, 76, 44), r=10)
    if a > 0:
        burst(p, g, 540, 1300, a * 1.5, GOLD, r=170, n=26)
    p.text(W / 2, 1490, "Zähl deine Punkte mit!", F_BODY, 42, (175, 175, 185))


def draw_end(c, p, g, t):
    a = t - (DUR - END)
    p.text(W / 2, 200, "Auflösung", F_BLACK, 80, WHITE)
    for k, cs in enumerate(CASES):
        q = ease_back((a - 0.2 - k * 0.2) / 0.3)
        if q <= 0:
            continue
        y = 330 + k * 108
        p.rect(110, y, 970, y + 90, fill=(16, 16, 20), outline=(70, 70, 82), width=3, r=22)
        p.text(150, y + 22, f"{k + 1}  {cs['title'].title()}", F_BODY, 40, WHITE, anchor="lt")
        p.text(930, y + 18, cs["answer"], F_HEAD, 44, GOLD, anchor="rt")
    n = len(CASES)
    if n == 3:
        ranks = [("3/3", "Richter", GOLD), ("2/3", "Anwalt", WHITE), ("1/3", "Schöffe", (190, 190, 200)),
                 ("0/3", "Angeklagter", GUILTY)]
    else:
        ranks = [("4/4", "Richter", GOLD), ("3/4", "Anwalt", WHITE), ("2/4", "Schöffe", (190, 190, 200)),
                 ("0–1", "Angeklagter", GUILTY)]
    for k, (l, r_, col) in enumerate(ranks):
        q = ease_back((a - 1.4 - k * 0.15) / 0.3)
        if q <= 0:
            continue
        x = 90 + (k % 2) * 460
        y = 820 + (k // 2) * 110
        p.rect(x, y, x + 440, y + 92, fill=(16, 16, 20), outline=col, width=4, r=24)
        p.text(x + 26, y + 26, l, F_HEAD, 36, col, anchor="lt")
        p.text(x + 414, y + 28, r_, F_HEAD_B, 30, col, anchor="rt")
    if a > 2.4:
        k = ease_out((a - 2.4) / 0.4)
        p.text(W / 2, 1090, "Wie viele hattest du?", F_BLACK, 62, mix(BLACK, WHITE, k))
        p.text(W / 2, 1170, "Schreib's in die Kommentare.", F_BODY, 44, mix(BLACK, (200, 200, 210), k))
    q = ease_back((a - 3.2) / 0.4)
    if q > 0:
        s = EP["next"]
        tw = p.tw(s, F_HEAD_B, 42)
        yy = 1270 + (1 - q) * 60
        p.rect(W / 2 - tw / 2 - 36, yy, W / 2 + tw / 2 + 36, yy + 86, fill=GOLD, r=43)
        p.text(W / 2, yy + 20, s, F_HEAD_B, 42, BLACK)
    p.text(W / 2, 1400, "Keine Rechtsberatung · Regelsätze Stand 12/2026", F_BODY_M, 24, GREY_D)


def frame(n):
    t = n / FPS
    canvas = m.bg_image().copy()
    glow = Image.new("RGB", (W // 2, H // 2), (0, 0, 0))
    p, g = Pen(canvas), Pen(glow, 0.5)
    draw_dust(p, t)
    if t < HOOK:
        draw_hook(canvas, p, g, t)
    elif t < DUR - END:
        draw_case(canvas, p, g, t, int((t - HOOK) // CASE))
    else:
        draw_end(canvas, p, g, t)
    img = canvas.reduce(S).convert("RGB")
    glow = glow.filter(ImageFilter.GaussianBlur(12)).resize((W, H), Image.BILINEAR)
    img = ImageChops.screen(img, glow)
    for b in [HOOK + k * CASE for k in range(len(CASES) + 1)]:
        d = abs(t - b)
        if d < 0.18:
            img = Image.blend(img, Image.new("RGB", (W, H), (0, 0, 0)), 1 - d / 0.18)
    for h in [1.9] + [HOOK + k * CASE + Q_END for k in range(len(CASES))]:
        a = t - h
        if 0 <= a < 0.1:
            img = Image.blend(img, Image.new("RGB", (W, H), WHITE), 0.8 * (1 - a / 0.1))
        if 0 <= a < 0.4:
            amp = 22 * (1 - a / 0.4)
            moved = Image.new("RGB", (W, H), BLACK)
            moved.paste(img, (int(amp * math.sin(a * 90)), int(amp * math.cos(a * 75))))
            img = moved
    return img.tobytes()


SR = 44100


def build_sfx(path):
    n = int(DUR * SR) + SR
    out = np.zeros(n, np.float32)
    rng = np.random.default_rng(4)

    def add(sig, at, gain=1.0):
        i = int(at * SR)
        out[i:i + len(sig)] += gain * sig[: n - i]

    def tt(d):
        return np.arange(int(SR * d)) / SR

    def gavel_hit():
        x = tt(0.6)
        return 0.9 * (np.sin(2 * np.pi * 180 * x) * np.exp(-x * 25) + 0.6 * np.sin(2 * np.pi * 95 * x) * np.exp(-x * 9)) \
            + 0.25 * rng.normal(0, 1, len(x)) * np.exp(-x * 60)

    def tick(f=1800):
        x = tt(0.08)
        return 0.35 * np.sin(2 * np.pi * f * x) * np.exp(-x * 60)

    def ching():
        x = tt(0.8)
        return 0.25 * (np.sin(2 * np.pi * 2093 * x) + 0.6 * np.sin(2 * np.pi * 3136 * x)) * np.exp(-x * 6)

    def paper():
        x = tt(0.35)
        nz = rng.normal(0, 1, len(x))
        return 0.3 * np.convolve(nz, np.ones(6) / 6, mode="same") * np.sin(np.pi * x / 0.35)

    def chime():
        x = tt(1.3)
        return sum(a * np.sin(2 * np.pi * f * x) for f, a in ((1318.5, 0.22), (1975.5, 0.12))) * np.exp(-x * 3)

    def whoosh():
        x = tt(0.5)
        nz = np.convolve(rng.normal(0, 1, len(x)), np.ones(30) / 30, mode="same")
        return 0.4 * nz * np.sin(np.pi * x / 0.5) ** 2

    add(gavel_hit(), 1.9)
    for k, cs in enumerate(CASES):
        st = HOOK + k * CASE
        add(whoosh(), st - 0.25)
        rem = Q_END - ACT_END - 0.4
        for j in range(3):
            add(tick(1800 if j < 2 else 2400), st + ACT_END + 0.3 + j * rem / 3)
        add(gavel_hit(), st + Q_END)
        add(paper(), st + Q_END + 0.3)
        if cs["red"]:
            add(ching(), st + Q_END + 0.55)
        if cs["gold"]:
            add(chime(), st + Q_END + 0.7, 0.8)
    add(whoosh(), DUR - END - 0.3)
    for k in range(4):
        add(tick(), DUR - END + 0.2 + k * 0.2, 0.8)
    add(chime(), DUR - END + 3.2)
    out = np.clip(out / max(1e-6, np.abs(out).max()) * 0.8, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        out = BUILD / "stills"
        out.mkdir(exist_ok=True)
        for s in sys.argv[2:]:
            Image.frombytes("RGB", (W, H), frame(int(float(s) * FPS))).save(out / f"t{float(s):05.1f}.png")
        print("stills ->", out)
        return
    sfx = BUILD / "sfx.wav"
    build_sfx(sfx)
    if "voice" in EP:
        mixed = BUILD / "voice_mix.wav"
        build_voice_mix(sfx, mixed)
        sfx = mixed
    total = int(DUR * FPS)
    ff = subprocess.Popen([
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", "-i", str(sfx),
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(OUT)], stdin=subprocess.PIPE)
    with Pool() as pool:
        for buf in pool.imap(frame, range(total), chunksize=4):
            ff.stdin.write(buf)
    ff.stdin.close()
    ff.wait()
    print("wrote", OUT, round(DUR, 1), "s")


if __name__ == "__main__":
    main()
