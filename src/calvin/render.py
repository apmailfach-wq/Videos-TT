"""Render calvin-video.mp4 (1080x1920, 60 fps): "Dennis' 3 Chancen", dark night story with an own cast.

python3 voices.py && python3 render.py         full video (voices and sounds: ElevenLabs, see README)
python3 render.py preview 3 20 60              stills -> build/calvin/stills/
"""
import math
import os
import random
import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from stage import (BLK, BLUE, BODY, DARK, FPS, GY, INK, NF, R, RED, SS, TOTAL, WHITE, YEL, H, W, at, bg_night, bg_stage, bubble,
                   chip, clamp01, cone, coupe, cv, eb, eio, eo, finn_photo, glow, lerp, light, person, pov, s0, s1,
                   side_road, spline, truck, van, P, near_rail, front, top_view)
import ward as ward_kit
from cabins import cab, in_car

BLACKTXT = (16, 16, 18)
GREEN = (38, 170, 84)
SR = 48000
SC = []


def w(key, word, n=0):
    return at(key, word, n)


def talk(t, *keys):
    """mouth shape while one of the lines is spoken, driven by the word timings"""
    for k in keys:
        i = R.KEYS.index(k)
        for x in R.TIM[i]["words"]:
            if R.OFF[i] + x["start"] <= t < R.OFF[i] + x["end"]:
                return "talk" if int(t * 9) % 2 else "talk2"
    return False


def scene(start, end):
    def deco(f):
        SC.append((start, end, f))
        return f
    return deco


def ring(c, x, y, r, t, t0, col=RED):
    if t > t0:
        n = max(2, int(72 * eo((t - t0) / .35)))
        c.line([(x + r * math.cos(math.radians(i * 5 - 80)), y + r * .92 * math.sin(math.radians(i * 5 - 80))) for i in range(n + 1)], col, 11)


# ---------------------------------------------------------------- hook: a search picture
HIDDEN = dict(dist=330, lane=3.75, dim=0.)


@scene(-1, w("h2", "Nicht"))
def find(t):
    im, c, sh = pov(t, 290, rec=False, shake=1.5, **HIDDEN)
    k = 1 + .05 * math.exp(-((t * 2) % 1) * 6)
    chip(c.at(540, 440, k), t, -1, 0, 0, "FINDE DEN LKW!", YEL, BLACKTXT, 104)
    t1 = s1("h1") - R.TIM[0]["duration"] * .45
    if t > t1:
        left = max(0., 2 * (1 - (t - t1) / (s1("h1") - t1)))
        c.arc(540, 610, 66, 66, -90, -90 + 180 * left, RED, 16)
        c.text(540, 610, str(math.ceil(left)) if left > 0 else "0", BLK, 80, WHITE, stroke=6)
    return im, sh


@scene(w("h2", "Nicht"), w("h2", "Und"))
def found(t):
    t0 = w("h2", "Nicht")
    im, c, sh = pov(t, 290, rec=False, shake=1.5, dist=330, lane=3.75, dim=clamp01((t - t0 - .1) / .25), sign=False)
    x, y = P(330 / 3.2, 3.75, 2)
    z = 1 + 5.5 * eio((t - t0) / .32)                                  # crash zoom on the lorry
    if z > 1.01:
        k = 1 / z
        u = clamp01((z - 1) / 5.5)
        tx, ty = lerp(x, 540, u), lerp(y, 900, u)
        im = im.transform(im.size, Image.AFFINE, (k, 0, (x - tx * k) * SS, 0, k, (y - ty * k) * SS), Image.BICUBIC)
        c = cv(im)
    ring(c, 540, 900, 175, t, t0 + .32)
    chip(c, t, t0 + .3, 540, 660, "DA IST ER!", RED, WHITE, 100)
    chip(c, t, w("h2", "Dennis"), 540, 440, "DENNIS SIEHT IHN NICHT", DARK, WHITE, 58)
    return im, sh


@scene(w("h2", "Und"), s0("h3"))
def hook_face(t):
    im, c = in_car(t, eye="happy", mth="grin", look=(.6, .4))
    chip(c, t, w("h2", "290"), 540, 500, "290 KM/H", RED, WHITE, 120)
    return im, (math.sin(t * 60) * 3, math.sin(t * 47) * 2)


def heart3(c, x, y, s, lost, k=1.0):
    ward_kit.heart(c, x, y, s * k * (.84 if lost else 1), lost)


@scene(s0("h3"), w("h3", "Und"))
def hook_chances(t):
    im = bg_stage("red").copy()
    c = cv(im)
    t0 = s0("h3")
    chip(c, t, t0, 540, 480, "3 CHANCEN", YEL, BLACKTXT, 110)
    for i in range(3):
        k = eb((t - t0 - .15 - i * .2) / .3, 2.4)
        if k > .05:
            heart3(c, 230 + i * 310, 850, 2.6, t > w("h3", "verhindern") + i * .12, k)
    chip(c, t, w("h3", "verhindern"), 540, 1180, "ALLE VERPASST", RED, WHITE, 76)
    return im, (0, 0)


@scene(w("h3", "Und"), s0("a1"))
def hook_who(t):
    im = bg_night(980).copy()
    c = cv(im)
    glow(im, 540, 900, 520, 480, (120, 40, 40), 150)
    c.poly([(150, 560), (930, 560), (1010, 1260), (70, 1260)], (22, 25, 40), INK, 12)
    q = c.at(540, 1080, 1.35)
    q.ell(0, -90, 110, 118, (4, 5, 10), None)
    q.poly(spline([(-210, 140), (-170, 30), (-60, 0), (60, 0), (170, 30), (210, 140)], 8), (4, 5, 10), None)
    k = 1 + .06 * math.sin(t * 7)
    c.at(540, 950, k).text(0, 0, "?", BLK, 250, YEL, stroke=10)
    c.rr(-10, 1250, W + 10, H, 0, (9, 10, 17), None)
    chip(c, t, w("h3", "Und"), 540, 440, "WER SITZT IM LKW?", DARK, WHITE, 76)
    chip(c, t, w("h3", "glaubst"), 540, 1340, "AUFLÖSUNG AM ENDE", RED, WHITE, 60)
    return im, (0, 0)


# ---------------------------------------------------------------- chance 1
@scene(w("a1", "BMW"), s0("c1"))
def hero_front(t):
    """the car from the front: big kidneys, lights come on"""
    im = bg_stage("blue").copy()
    c = cv(im)
    t0 = w("a1", "BMW")
    on = t > t0 + .3
    for y in range(560, 1060, 62):
        c.rr(-10, y, W + 10, y + 54, 0, (20, 25, 46), None)
    c.rr(-10, 1210, W + 10, H, 0, (13, 15, 26), None)
    for x in (200, 540, 880):
        light(im, [(x - 30, 380), (x + 30, 380), (x + 210, 1330), (x - 210, 1330)], (190, 205, 255), 40, 26)
    glow(im, 540, 1345, 560, 60, (90, 88, 40), 120)
    c.ell(540, 1330, 500, 30, (4, 5, 10), None)
    q = c.at(540, 1335, 1.95)
    front(q, on)
    if on:
        a = 235 * (.75 + .25 * math.exp(-(t - t0 - .3) * 5))
        for s in (-1, 1):
            glow(im, 540 + s * 300, 1045, 250, 150, (236, 242, 255), a * .72)
            glow(im, 540 + s * 300, 1045, 90, 60, (255, 255, 255), a)
            light(im, [(540 + s * 250, 1345), (540 + s * 370, 1345), (540 + s * 640, 1640), (540 + s * 120, 1640)], (226, 234, 255), 44, 40)
    chip(c, t, t0, 540, 420, "BMW M4 COMPETITION", DARK, WHITE, 70)
    chip(c, t, w("a1", "510"), 540, 580, "510 PS", RED, WHITE, 140)
    z = math.exp(-(t - w("a1", "510")) * 7) * 12 if t > w("a1", "510") else 0
    return im, (math.sin(t * 80) * z, 0)


@scene(s0("a1"), w("a1", "BMW"))
def garage(t):
    im = bg_stage("blue").copy()
    c = cv(im)
    for y in range(560, 1060, 62):                                   # roller shutter behind the car
        c.rr(70, y, 1010, y + 54, 4, (22, 27, 50), None)
    u = eio((t - s0("a1")) / 1.6)
    for x in (270, 540, 810):
        light(im, [(x - 30, 380), (x + 30, 380), (x + 230, 1290), (x - 230, 1290)], (190, 205, 255), int(44 * u), 26)
        c.rr(x - 80, 368, x + 80, 384, 6, (235, 240, 255) if u > .2 else (60, 64, 80), None)
    c.rr(-10, 1210, W + 10, H, 0, (14, 16, 28), None)
    c.ell(650, 1262, 420, 26, (6, 7, 14), None)
    coupe(c.at(lerp(1150, 330, eo((t - s0("a1") - .3) / .9)), 1262, 1.24), spin=-t * 5 * (1 - u))
    j = t > w("a1", "Traumauto")
    person(c.at(180, 1330, .9), "jonas", t=t, eye="happy" if j else "open", mth="grin" if j else "smile", look=(.8, 0),
           ra=(110, 130) if j else (12, 6), la=(150, 172) if t > w("a1", "510") else (12, 6),
           hop=abs(math.sin(t * 8)) * 26 if j else 0)
    chip(c, t, s0("a1"), 540, 450, "3 WOCHEN VORHER", DARK, WHITE, 58, w("a1", "BMW"))
    return im, (0, 0)


@scene(s0("c1"), s0("o1"))
def rev(t):
    im = bg_stage("red").copy()
    c = cv(im)
    t1 = s1("c1") - 2.3
    p = clamp01((t - t1) * 5) * (abs(math.sin((t - t1) * 3.0)) if t > t1 else 0)
    for i in range(14):
        u = (i / 14 + t * .8) % 1
        r = 26 + 110 * u
        if t > t1:
            glow(im, 200 - 260 * u, 1190 - 60 * u + 20 * math.sin(i), r, r * .7, (150, 154, 170), 100 * (1 - u) * p)
    coupe(c.at(230, 1262 + 3 * p * math.sin(t * 90), 1.3), tail=True, driver=True)
    for s in (0, 1):
        glow(im, 236, 1222, 90 * p, 54 * p, (255, 150, 30), 230 * p)
    c.ell(540, 800, 190, 190, (6, 7, 13), (118, 126, 146), 9)
    for i in range(9):
        a = math.radians(145 + i * 250 / 8)
        c.line([(540 + 150 * math.cos(a), 800 + 150 * math.sin(a)), (540 + 172 * math.cos(a), 800 + 172 * math.sin(a))],
               RED if i > 5 else WHITE, 8)
    a = math.radians(145 + 250 * (.12 + .82 * p))
    c.line([(540, 800), (540 + 140 * math.cos(a), 800 + 140 * math.sin(a))], RED, 12)
    c.ell(540, 800, 18, 18, WHITE, None)
    bubble(c, t, s0("c1"), 540, 470, ["Alter, hör dir DAS an!"], (580, 580), t1 + .2, size=60)
    if t > t1 + .15:
        chip(c, t, t1 + .15, 540, 480, "WROOOOM", None, YEL, 130)
    return im, (math.sin(t * 90) * 9 * p, math.cos(t * 77) * 7 * p)


@scene(s0("o1"), s0("a2"))
def yard(t):
    """Oma comes out of the front door to look at the car"""
    im = bg_night(860).copy()
    c = cv(im)
    c.rr(-20, 520, 560, 1220, 0, (30, 30, 46), INK, 8)
    c.poly([(-40, 530), (590, 530), (470, 400), (-40, 400)], (52, 34, 40), INK, 8)
    c.rr(330, 740, 500, 1220, 6, (255, 206, 120), INK, 9)
    glow(im, 415, 980, 300, 380, (255, 190, 100), 95)
    c.rr(60, 700, 240, 900, 6, (255, 206, 120), INK, 9)
    c.line([(150, 700), (150, 900)], INK, 7)
    c.rr(-10, 1210, W + 10, H, 0, (20, 22, 32), None)
    coupe(c.at(560, 1240, .92))
    om, jo = talk(t, "o1"), talk(t, "c2")
    c2 = t > s0("c2")
    person(c.at(270, 1360, 1), "oma", t=t, eye="open" if not c2 else "half", mth=om or ("sad" if c2 else "flat"), look=(.8, -.1),
           ra=(50, 130) if om else (12, 6), brow="worry")
    person(c.at(790, 1370, 1.04), "jonas", t=t, eye="happy" if c2 else "open", mth=jo or ("grin" if c2 else "smile"),
           look=(-.8, 0), ra=(40, 140) if jo else (12, 6))
    bubble(c, t, s0("o1"), 470, 490, ["Wer so schnell fährt,", "kann nicht mehr GUCKEN!"], (300, 720), s0("c2"))
    bubble(c, t, s0("c2"), 610, 490, ["Oma, kein Tempolimit.", "Alles legal!"], (770, 700))
    return im, (0, 0)


def lost(key, n, title, sub):
    """a chance is gone: the heart cracks"""
    @scene(w(key, "Chance" if key == "a2" else "Chance"), s1(key))
    def f(t):
        im = bg_stage("red").copy()
        c = cv(im)
        t0, t1 = w(key, "Chance"), w(key, "weg")
        hit = t > t1
        k = 1 + (.25 * math.exp(-(t - t1) * 7) if hit else .05 * math.sin(t * 9))
        for i in range(3):
            heart3(c, 230 + i * 310, 800, 2.5 if i == n else 1.6, i < n or (i == n and hit), k if i == n else 1)
        if hit:
            rnd = random.Random(n)
            for i in range(18):
                a, v = rnd.uniform(0, 6.28), rnd.uniform(260, 820)
                d = t - t1
                x, y = 230 + n * 310 + math.cos(a) * v * d, 800 + math.sin(a) * v * d + 700 * d * d
                c.poly([(x, y - 16), (x + 14, y + 8), (x - 12, y + 12)], (255, 60, 74), INK, 4)
        chip(c, t, t0, 540, 480, title, DARK, WHITE, 92)
        chip(c, t, t1, 540, 1080, sub, RED, WHITE, 60)
        return im, ((math.sin(t * 90) * 16 * math.exp(-(t - t1) * 7), 0) if hit else (0, 0))


@scene(s0("a2"), w("a2", "Chance"))
def legal(t):
    im = bg_stage().copy()
    c = cv(im)
    q = c.at(540, 830, max(.05, eb((t - s0("a2")) / .4, 1.6)))
    q.ell(0, 0, 230, 230, (238, 240, 244), INK, 12)
    for i in range(-2, 3):
        L, o = math.sqrt(204 ** 2 - (i * 42) ** 2) * .69, i * 42 * .7071
        q.line([(-L + o, L + o), (L + o, -L + o)], (30, 32, 40), 17, caps=False)
    chip(c, t, w("a2", "Ja"), 540, 480, "LEGAL? JA.", GREEN, WHITE, 96)
    chip(c, t, w("a2", "Aber"), 540, 1190, "ABER ...", None, WHITE, 90)
    return im, (0, 0)


lost("a2", 0, "CHANCE 1", "OMA NICHT ZUGEHÖRT")


# ---------------------------------------------------------------- chance 2
@scene(s0("b1"), w("b1", "Und"))
def viral(t):
    im = bg_stage().copy()
    c = cv(im)
    y = lerp(1500, 0, eo((t - s0("b1")) / .4))
    q = c.at(540, 920 + y)
    q.rr(-300, -440, 300, 440, 60, (8, 9, 16), (54, 60, 84), 14)
    q.rr(-272, -410, 272, 410, 40, (14, 20, 46), None)
    q.poly([(-14, -60), (14, -60), (270, 400), (-270, 400)], (34, 36, 50), None)
    for k in range(4):
        u = (k / 4 + t * 2.2) % 1
        a, b = -58 + 440 * u ** 2, 2 + 12 * u
        q.poly([(-b, a), (b, a), (b * 1.3, min(400, a + 80 * u)), (-b * 1.3, min(400, a + 80 * u))], WHITE, None)
    q.text(0, -240, str(int(lerp(170, 250, eio((t - s0("b1")) / 2.2)))), BLK, 170, WHITE, stroke=8)
    q.text(0, -122, "KM/H", BLK, 54, WHITE)
    n = int(1240000 * eio((t - w("b1", "viral")) / 1.6))
    for i in range(12):
        u = (t * .6 + i / 12) % 1
        if t > w("b1", "viral"):
            ward_kit.heart(c, 860 + 60 * math.sin(i * 2.3 + t * 2), 1330 - u * 900, round(.7 + .6 * (1 - u), 2))
    chip(c, t, w("b1", "viral"), 540, 470, f"{n:,} AUFRUFE".replace(",", "."), RED, WHITE, 64)
    return im, (0, 0)


@scene(w("b1", "Und"), s0("b2"))
def voice_msg(t):
    im = bg_stage("warm").copy()
    c = cv(im)
    f1 = t >= s0("f1")
    tk = talk(t, "f1")
    person(c.at(300, 1400, 1.2), "finn", t=t, eye="happy" if f1 else "open", mth=tk or "grin", look=(.5, .2), ra=(100, 170),
           la=(60, 150) if f1 else (12, 6), hop=abs(math.sin(t * 8)) * 16 if f1 else 0)
    chip(c, t, w("b1", "Finn"), 760, 920, "FINN", YEL, BLACKTXT, 52)
    if t > w("b1", "schickt"):
        q = c.at(760, 760, max(.05, eb((t - w("b1", "schickt")) / .3, 2)))
        q.rr(-270, -90, 270, 90, 40, (30, 120, 84), INK, 8)
        q.ell(-205, 0, 42, 42, WHITE, None)
        q.poly([(-218, -22), (-218, 22), (-182, 0)], (30, 120, 84), None)
        rnd = random.Random(5)
        pr = clamp01((t - s0("f1")) / max(.1, s1("f1") - s0("f1")))
        for i in range(22):
            a = rnd.uniform(10, 46) * (1 + (.3 * math.sin(t * 20 + i) if tk else 0))
            q.line([(-140 + i * 18, -a), (-140 + i * 18, a)], WHITE if i / 22 < pr else (120, 190, 160), 8)
    chip(c, t, w("f1", "Bruder"), 540, 470, "„BRUDER!“", None, WHITE, 96, w("f1", "250"))
    chip(c, t, w("f1", "250"), 540, 470, "„250 IST KINDERGARTEN“", None, WHITE, 62, w("f1", "Mach"))
    chip(c, t, w("f1", "Mach"), 540, 480, "„MACH DIE 290!“", RED, WHITE, 100)
    return im, (0, 0)


@scene(s0("b2"), w("b2", "Chance"))
def one_sentence(t):
    im = bg_stage().copy()
    c = cv(im)
    person(c.at(540, 1400, 1.2), "jonas", t=t, eye="half", mth="smirk", look=(0, .7), ra=(60, 160), la=(60, 160), front=(True, True))
    t0 = w("b2", "Lass")
    chip(c, t, s0("b2"), 540, 440, "1 SATZ HÄTTE GEREICHT", DARK, WHITE, 60)
    if t > t0:
        q = c.at(540, 600, max(.05, eb((t - t0) / .3, 2)))
        q.rr(-240, -70, 240, 70, 40, (36, 46, 78), INK, 8)
        q.text(0, 0, "Lass es.", BODY, 76, WHITE)
    return im, (0, 0)


lost("b2", 1, "CHANCE 2", "KEINER SAGT „LASS ES“")


# ---------------------------------------------------------------- chance 3: the sum
KX, KM = 90, 900 / 430          # chart origin and px per metre


def chart(c, t):
    """one road to scale; every number lands on it when it is spoken"""
    lt, sec, br, tot, see, blind = (w("m1", x, n) for x, n in (("200", 0), ("80", 1), ("330", 0), ("410", 0), ("200", 1), ("Den", 0)))
    X = lambda m: KX + m * KM  # noqa: E731
    c.rr(KX - 30, 1000, KX + 930, 1100, 8, (30, 33, 46), None)
    for i in range(16):
        c.rr(KX + i * 58, 1047, KX + i * 58 + 30, 1053, 0, (200, 204, 214), None)
    if t > lt:
        u = eio((t - lt) / .6)
        c.poly([(X(0) + 70, 1040), (X(200 * u), 1002), (X(200 * u), 1098), (X(0) + 70, 1060)], (120, 108, 50), None)
        c.rr(X(0), 720, X(200 * u), 800, 10, YEL, None)
        c.text(X(100), 760, "LICHT  200 m", BLK, 44, BLACKTXT)
    if t > sec:
        u = eo((t - sec) / .5)
        c.rr(X(0), 850, X(80 * u), 930, 10, (255, 140, 30), None)
        c.text(X(40), 890, "80", BLK, 46, WHITE)
    if t > br:
        u = eio((t - br) / 1.0)
        c.rr(X(82), 850, X(82 + 328 * u), 930, 10, RED, None)
        c.text(X(245), 890, "BREMSEN  330 m", BLK, 44, WHITE)
    if t > see:
        for y in range(690, 1130, 36):
            c.rr(X(200) - 4, y, X(200) + 4, y + 22, 2, WHITE, None)
    if t > blind:
        k = .5 + .5 * math.sin(t * 9)
        c.rr(X(204), 960, X(410), 1140, 10, None, (255, int(60 + 90 * k), 50), 9)
        c.text(X(307), 1050, "BLIND", BLK, 84, WHITE, stroke=8)
    adv = 330 * eio((t - br) / 1.0) + 80 * eo((t - sec) / .5) if t > sec else 0
    q = c.at(X(min(410, adv)) - 20, 1050)
    q.poly(spline([(-48, -24), (-10, -28), (30, -27), (48, -14), (50, 0), (48, 14), (30, 27), (-10, 28), (-48, 24)], 5), (232, 208, 0), INK, 5)
    q.rr(-22, -20, 18, 20, 7, (26, 32, 52), INK, 4)


@scene(s0("m1"), w("m1", "Dein"))
def second(t):
    t0 = w("m1", "80")
    im, c = side_road(t, 2300)
    glow(im, 860, GY - 90, 110, 80, (255, 246, 210), 200)
    cone(im, 850, GY - 90, 400)
    for i in range(12):
        y = 1010 + (i * 97) % 280
        x = 1500 - (t * (2600 + i * 90) + i * 331) % 2000
        c.line([(x, y), (x + 260, y)], (74, 80, 104), 4)
    coupe(c.at(170 + 10 * math.sin(t * 2), GY + math.sin(t * 60) * 2, 1.24), spin=t * 30, tail=True, driver=True, fast=True)
    near_rail(c, t, 2300)
    chip(c, t, s0("m1"), 540, 450, "CHANCE 3: RECHNE MIT!", YEL, BLACKTXT, 72, w("m1", "290"))
    chip(c, t, w("m1", "290"), 540, 450, "290 KM/H", DARK, WHITE, 92)
    if t > t0:
        chip(c, t, t0, 540, 640, f"{int(80 * eo((t - t0) / .9))} METER", RED, WHITE, 120)
    chip(c, t, w("m1", "Sekunde"), 540, 800, "IN 1 SEKUNDE", None, WHITE, 70)
    return im, (0, math.sin(t * 60) * 2)


@scene(w("m1", "Dein"), w("m1", "Genau"))
def the_sum(t):
    im = bg_stage().copy()
    c = cv(im)
    chart(c, t)
    a, b, s, d, k = (w("m1", x, n) for x, n in (("Fernlicht", 0), ("Eine", 0), ("410", 0), ("Den", 0), ("Dann", 0)))
    chip(c, t, w("m1", "Dein"), 540, 480, "WIE WEIT SIEHST DU?", DARK, WHITE, 70, b)
    chip(c, t, b, 540, 480, "1 SEKUNDE REAKTION", (214, 104, 10), WHITE, 72, k)
    chip(c, t, k, 540, 480, "+ BREMSWEG", RED, WHITE, 90, s)
    chip(c, t, s, 540, 470, "410 M BRAUCHST DU", RED, WHITE, 82, d)
    chip(c, t, w("m1", "200", 1), 540, 610, "200 M SIEHST DU", YEL, BLACKTXT, 72, d)
    chip(c, t, d, 540, 500, "210 METER BLIND", RED, WHITE, 100)
    return im, (0, 0)


@scene(w("m1", "Genau"), s0("n1"))
def oma_right(t):
    im = bg_stage("warm").copy()
    c = cv(im)
    person(c.at(540, 1420, 1.35), "oma", t=t, eye="open", mth="sad", brow="worry", look=(0, .1))
    bubble(c, t, w("m1", "Genau"), 540, 480, ["... kann nicht mehr", "GUCKEN!"], (540, 640), size=64)
    return im, (0, 0)


# ---------------------------------------------------------------- the night
@scene(s0("n1"), s0("c3"))
def night(t):
    im, c = side_road(t, 1500)
    x = lerp(-760, 160, eo((t - s0("n1")) / 1.2)) + 10 * math.sin(t * 1.7)
    cone(im, x + 640, GY - 90, 560)
    glow(im, x + 650, GY - 96, 100, 76, (255, 246, 210), 220)
    coupe(c.at(x, GY + math.sin(t * 30), 1.2), spin=t * 20, tail=True, driver=True, fast=True)
    near_rail(c, t, 1500)
    chip(c, t, s0("n1"), 540, 450, "MITTWOCH", DARK, WHITE, 70)
    chip(c, t, w("n1", "23"), 540, 610, "23:58", None, YEL, 170)
    return im, (0, 0)


@scene(s0("c3"), w("c3", "Los"))
def record(t):
    im, c = in_car(t, eye="open", mth=talk(t, "c3") or "smirk", look=(-.9, .4))
    c.line([(300, 1190), (300, 1270)], INK, 26)
    c.rr(214, 960, 386, 1200, 24, (6, 12, 34), (62, 70, 94), 8)                 # phone on the dashboard films along
    if int(t * 3) % 2 == 0:
        c.ell(246, 998, 9, 9, RED, None)
    c.text(264, 999, "REC", BLK, 24, RED, "lm")
    c.text(300, 1086, "164", BLK, 62, WHITE)
    c.text(300, 1146, "km/h", BODY, 26, (150, 160, 186))
    chip(c, t, w("c3", "290"), 540, 480, "„290.“", None, WHITE, 150)
    return im, (0, 0)


@scene(w("c3", "Los"), s0("n2"))
def full_throttle(t):
    t0 = w("c3", "Los")
    u = clamp01((t - t0) / (s0("n2") - t0 - .25))
    v = lerp(164, 290, 1 - (1 - u) ** 1.6)
    im, c, sh = pov(t, v, shake=1 + 6 * u, phase=u * 90)
    chip(c, t, t0, 540, 540, f"{int(v)}", None, RED if v > 249 else WHITE, 190)
    return im, sh


@scene(s0("n2"), w("n2", "Der"))
def lorry(t):
    im, c = side_road(t, 420)
    x = lerp(1100, 190, eo((t - s0("n2")) / 1.0))
    cone(im, x + 716, GY - 72, 420, 100)
    glow(im, x - 4, GY - 66, 90, 60, (255, 40, 24), 190)
    truck(c.at(x, GY + math.sin(t * 22), 1))
    near_rail(c, t, 420)
    chip(c, t, s0("n2"), 540, 460, "WEIT VOR IHM ...", DARK, WHITE, 64)
    chip(c, t, w("n2", "80"), 540, 640, "80 KM/H", BLUE, WHITE, 100)
    return im, (0, 0)


@scene(w("n2", "Der"), s0("n3"))
def tired(t):
    im, c = cab(t, eye="half", mth=talk(t, "g1") or "flat", sweat=True, look=(.8, .4) if t > s0("g1") else (0, 0))
    bubble(c, t, s0("g1"), 560, 490, ["Noch zwanzig Minuten ...", "dann bin ich zu Hause."], (630, 740))
    if t < s0("g1"):                                 # the photo on the dashboard is the quiet clue
        chip(c, t, w("n2", "Stunden"), 540, 480, "SEIT STUNDEN AM STEUER", DARK, WHITE, 58)
    return im, (0, 0)


@scene(s0("n3"), w("n3", "Blick"))
def slow_van(t):
    im, c = side_road(t, 260)
    x = lerp(-430, -210, clamp01((t - s0("n3")) / 2.4))
    cone(im, x + 716, GY - 72, 260, 100)
    truck(c.at(x, GY + math.sin(t * 22), 1))
    van(c.at(720, GY, 1))
    near_rail(c, t, 260)
    chip(c, t, w("n3", "schleicht"), 540, 500, "TRANSPORTER: 60", DARK, WHITE, 74)
    return im, (0, 0)


@scene(w("n3", "Blick"), s0("n4"))
def mirror(t):
    g2 = t > s0("g2")
    im, c = cab(t, photo=False, dx=-270, eye="half" if g2 else "open", mth=talk(t, "g2") or "flat", look=(1, 0))
    q = c.at(850, 850, 1.15 * max(.05, eb((t - w("n3", "Blick")) / .4, 1.3)))
    q.rr(-150, -230, 150, 230, 34, (8, 9, 18), (34, 36, 48), 18)
    q.poly([(-126, 206), (126, 206), (20, -20), (-6, -20)], (22, 24, 36), None)
    if t > w("n3", "Zwei"):
        g = 1 + 2.6 * clamp01((t - w("n3", "Zwei")) / 5) ** 2
        for s in (-1, 1):
            glow(im, 858 + s * 10 * g, 836, 28 * g, 24 * g, (255, 246, 216), 250)
            c.ell(858 + s * 10 * g, 836, 4 * g, 4 * g, WHITE, None)
    chip(c, t, w("n3", "Zwei"), 540, 500, "2 KLEINE LICHTER", DARK, WHITE, 70, w("n3", "Ganz"))
    chip(c, t, w("n3", "Ganz"), 540, 500, "SIEHT WEIT WEG AUS", DARK, WHITE, 64, s0("g2"))
    bubble(c, t, w("g2", "Das"), 420, 500, ["Das passt."], (380, 745), size=72)
    return im, (0, 0)


@scene(s0("n4"), s0("c4"))
def pullout(t):
    im = bg_stage().copy()
    c = cv(im)
    im.paste((8, 13, 14), (0, 0, W * SS, H * SS))
    c.rr(-10, -20, 110, H + 20, 0, (18, 20, 29), None)
    c.rr(190, -20, 960, H + 20, 0, (31, 33, 43), None)
    for x in (226, 738):
        c.rr(x, -20, x + 9, H + 20, 0, WHITE, None)
    sh = t * 900
    for k in range(-1, 9):
        y = k * 270 + sh % 270
        c.rr(480, y, 488, y + 110, 0, (226, 228, 236), None)
    for x in (166, 940):                                               # barriers on both sides
        for k in range(-1, 18):
            y = k * 120 + sh % 120
            c.rr(x - 14, y, x + 34, y + 14, 2, (62, 66, 78), None)
        for o, col in ((0, (206, 212, 224)), (6, (108, 114, 130)), (12, (176, 184, 198)), (18, (74, 79, 94))):
            c.rr(x + o, -20, x + o + 6, H + 20, 0, col, None)
    u = eio((t - s0("n4") - .1) / 1.1)
    x = lerp(612, 356, u)
    yj = lerp(1480, 1210, clamp01((t - s0("n4")) / 1.8))
    light(im, [(326, yj - 90), (386, yj - 90), (500, yj - 340), (212, yj - 340)], (255, 240, 178), 84, 24)
    light(im, [(x - 40, 640), (x + 40, 640), (x + 100, 420), (x - 100, 420)], (255, 240, 178), 60, 24)
    q = c.at(612, 530)
    q.rr(-48, -80, 48, 80, 14, (176, 182, 194), INK, 6)
    q.rr(-36, -56, 36, -26, 6, (24, 32, 56), None)
    q = c.at(x, 820, 1.12)
    q.rr(-58, -76, 58, 210, 5, (190, 197, 212), INK, 7)
    for y in range(-52, 200, 32):
        q.line([(-50, y), (50, y)], (158, 166, 184), 3)
    q.rr(-56, -160, 56, -88, 12, (206, 40, 28), INK, 7)
    q.rr(-46, -156, 46, -140, 5, (24, 32, 56), None)
    if int(t * 3.4) % 2 == 0:
        for y in (225, -165):
            glow(im, x - 66, 820 + y, 70, 70, (255, 170, 20), 240)
            c.ell(x - 64, 820 + y, 12, 12, (255, 206, 90), None)
    top_view(c.at(356, yj, 1.05))
    chip(c, t, s0("n4"), 540, 350, "ER ZIEHT RÜBER", RED, WHITE, 92)
    return im, (0, 0)


BLACK = s1("c4") - 1.5            # nothing graphic: hard cut to black and silence


@scene(s0("c4"), s1("c4") - 3.3)
def shock(t):
    im, c = in_car(t, eye="wide", mth=talk(t, "c4") or "o", brow="worry", look=(0, .1), sweat=True)
    glow(im, 540, 760, 700, 700, (255, 30, 20), 90 + 60 * math.sin(t * 14))
    return im, (math.sin(t * 70) * 7, math.sin(t * 57) * 7)


@scene(s1("c4") - 3.3, BLACK)
def braking(t):
    a = s1("c4") - 3.3
    u = clamp01((t - a) / (BLACK - a))
    im, c, sh = pov(t, lerp(290, 210, u), dist=lerp(190, 20, eio(u) * .5 + u * .5), lane=lerp(1.6, 0, eio(u * 1.6)), sign=False, blink=True, rec=False, shake=10)
    light(im, [(0, 0), (W, 0), (W, H), (0, H)], (255, 20, 10), int(100 * u ** 2), 2)
    m = int(lerp(200, 0, u))
    chip(c, t, a, 540, 520, f"NOCH {m} M", RED, WHITE, 110)
    return im, sh


@scene(BLACK, s1("c4"))
def black(t):
    im = Image.new("RGB", (W * SS, H * SS), (0, 0, 0))
    u = clamp01((t - BLACK) / (s1("c4") - BLACK))
    pts = []                                                            # flat line ... then one heartbeat
    for i in range(201):
        q = i / 200
        if q <= u * 1.05:
            v = math.exp(-((q - .74) / .012) ** 2) - .35 * math.exp(-((q - .768) / .012) ** 2)
            pts.append((60 + 960 * q, 960 - 230 * v))
    if len(pts) > 1:
        glow(im, *pts[-1], 90, 90, (80, 255, 150) if u > .7 else (255, 50, 50), 150)
        cv(im).line(pts, (80, 240, 140) if u > .7 else (220, 40, 44), 7)
    return im, (0, 0)


# ---------------------------------------------------------------- hospital and the twist
def ward(t, eye, mth, look, doc=False, finn=None):
    """two beds: Dennis left, Herbert right"""
    im = bg_stage("blue").copy()
    c = cv(im)
    c.rr(410, 560, 670, 820, 6, (12, 18, 50), (44, 52, 86), 12)
    c.line([(540, 560), (540, 820)], (44, 52, 86), 10)
    c.rr(-10, 1330, W + 10, H, 0, (12, 14, 26), None)
    ward_kit.patient(c.at(250, 1400, .95), t, eye, mth, look)
    x = 830
    c.rr(x - 200, 850, x + 200, 1180, 50, (214, 220, 232), INK, 8)
    person(c.at(x, 1400, .95), "herbert", t=t + 1, legs=False, eye="open", mth="flat", brow="worry", look=(-.3, .1), shadow=False)
    c.poly(spline([(x - 215, 1190), (x - 90, 1150), (x + 90, 1150), (x + 215, 1190), (x + 222, 1330), (x - 222, 1330)], 8), (54, 84, 138), INK, 8)
    c.rr(x - 232, 1310, x + 232, 1350, 10, (92, 102, 136), INK, 8)
    return im, c


@scene(s0("k1"), w("k1", "Auto"))
def injuries(t):
    """close on Dennis, every injury is named and lit up"""
    im = bg_stage("blue").copy()
    c = cv(im)
    light(im, [(330, 0), (750, 0), (980, 1500), (60, 1500)], (190, 215, 255), 34, 60)
    a = w("k1", "Arm")
    glow(im, 260, 500, 330, 260, (60, 220, 140), 70 + 40 * math.sin(t * 10))
    c.rr(-10, 1400, W + 10, H, 0, (12, 14, 26), None)
    c.ell(540, 1436, 520, 22, (5, 6, 12), None)
    ward_kit.patient_side(c, t, "closed" if t < w("k1", "wacht") else "half" if t < a else "open", "flat" if t < a else "sad",
                          (.2, .3) if t < a else (0, .8) if t < w("k1", "Bein") else (.9, .5) if t < w("k1", "Drei") else (.2, .9))
    for t0, t1, x, y, r in ((a, w("k1", "Bein"), 395, 1160, 130), (w("k1", "Bein"), w("k1", "Drei"), 770, 990, 205), (w("k1", "Drei"), s1("k1"), 412, 1090, 130)):
        if t0 < t < t1:
            ring(c, x, y, r, t, t0)
    chip(c, t, s0("k1"), 540, 310, "DENNIS LEBT.", DARK, WHITE, 96, a)
    chip(c, t, a, 540, 310, "ARM GEBROCHEN", RED, WHITE, 90, w("k1", "Bein"))
    chip(c, t, w("k1", "Bein"), 540, 310, "BEIN GEBROCHEN", RED, WHITE, 90, w("k1", "Drei"))
    chip(c, t, w("k1", "Drei"), 540, 310, "3 RIPPEN DURCH", RED, WHITE, 90)
    k = max([math.exp(-(t - q) * 8) for q in (a, w("k1", "Bein"), w("k1", "Drei")) if t >= q] or [0])
    return im, (math.sin(t * 85) * 12 * k, 0)


@scene(w("k1", "Auto"), w("k1", "Dann"))
def hospital(t):
    b = t > w("k1", "Im")
    im, c = ward(t, "half" if t < w("k1", "Auto") else "open", "flat" if t < w("k1", "Auto") else "sad", (.9, 0) if b else (.3, -.3))
    chip(c, t, w("k1", "Auto"), 540, 375, "AUTO: SCHROTT", RED, WHITE, 76, w("k1", "Im"))
    chip(c, t, w("k1", "Führer"), 540, 503, "FÜHRERSCHEIN: WEG", RED, WHITE, 66, w("k1", "Im"))
    chip(c, t, w("k1", "Im"), 540, 450, "UND IM BETT DANEBEN?", DARK, WHITE, 66, w("k1", "der"))
    chip(c, t, w("k1", "der"), 540, 450, "DER LKW-FAHRER", YEL, BLACKTXT, 84)
    chip(c, t, w("k1", "Kein"), 790, 600, "KEIN KRATZER", GREEN, WHITE, 46)
    return im, (0, 0)


@scene(w("k1", "Dann"), w("k1", "Aber"))
def door(t):
    im = bg_stage("blue").copy()
    c = cv(im)
    t0 = w("k1", "Dann")
    u = eo((t - w("k1", "Tür")) / .25)
    c.rr(270, 520, 810, 1330, 6, (255, 232, 180), (52, 60, 90), 20)
    glow(im, 540, 930, 600, 620, (255, 220, 150), 90 * u)
    c.poly([(280, 530), (lerp(800, 330, u), lerp(530, 590, u)), (lerp(800, 330, u), lerp(1330, 1390, u)), (280, 1330)], (58, 74, 120), INK, 8)
    c.rr(-10, 1330, 270, H, 0, (12, 14, 26), None)
    c.rr(-10, 1332, W + 10, H, 0, (12, 14, 26), None)
    if t > t0 + .5:
        q = eo((t - w("k1", "Finn")) / .5)
        person(c.at(600, 1360 + 60 * q, .9 + .4 * q), "finn", t=t, eye="wide", mth="o", brow="worry", sweat=True, la=(60, 150), ra=(60, 150),
               hop=abs(math.sin(t * 12)) * 26)
    chip(c, t, w("k1", "Finn"), 540, 440, "FINN?!", RED, WHITE, 110)
    return im, (math.sin(t * 80) * 10 * math.exp(-max(0, t - w("k1", "Tür")) * 6) if t > w("k1", "Tür") else 0, 0)


@scene(w("k1", "Aber"), s0("k2"))
def runs_past(t):
    im, c = ward(t, "open", "o" if t > s0("f2") else "sad", (.9, 0))
    u = eio((t - w("k1", "Aber")) / 1.1)
    person(c.at(lerp(-160, 590, u), 1450, 1.05), "finn", t=t, eye="wide" if t < s0("f2") else "closed", mth=talk(t, "f2") or "sad", brow="worry",
           look=(1, 0), ra=(100, 100), hop=abs(math.sin(t * 13)) * 24 * (1 - u))
    chip(c, t, w("k1", "Aber"), 540, 450, "NICHT ZU DENNIS ...", DARK, WHITE, 72, s0("f2"))
    if t > s0("f2"):
        bubble(c, t, s0("f2"), 540, 480, ["OPA?!"], (590, 860), size=120)
    return im, (0, 0)


@scene(s0("k2"), s0("r1"))
def twist(t):
    im = bg_stage("red").copy()
    c = cv(im)
    t0 = w("k2", "Finns")
    q = c.at(540, 905, 2.4 * (.8 + .2 * eo((t - s0("k2")) / 2.4)))
    finn_photo(q)
    chip(c, t, s0("k2"), 540, 440, "IM LKW SASS ...", DARK, WHITE, 74, t0)
    chip(c, t, t0, 540, 440, "FINNS OPA", RED, WHITE, 130)
    chip(c, t, t0 + 1.0, 540, 1330, "„MACH DIE 290!“", None, WHITE, 76)
    return im, (0, 0)


# ---------------------------------------------------------------- rule, then loop back to the first picture
@scene(s0("r1"), s0("q1"))
def rule(t):
    im, c = side_road(0, 0)
    cone(im, 330, GY - 90, 600, 140)
    x = lerp(-640, 60, eio((t - s0("r1")) / 3.2))
    glow(im, x + 640, GY - 96, 90, 70, (255, 246, 210), 220)
    coupe(c.at(x, GY, 1.15), spin=x / 30, tail=t > w("r1", "anhalten"), driver=True)
    c.poly([(930, 1200), (985, 1200), (1012, 1250), (903, 1250)], (255, 120, 30), INK, 6)
    c.poly([(945, 1140), (970, 1140), (990, 1212), (925, 1212)], (255, 120, 30), INK, 6)
    c.line([(938, 1176), (978, 1176)], WHITE, 14)
    near_rail(c, 0, 0)
    chip(c, t, s0("r1"), 540, 440, "NUR SO SCHNELL, DASS DU", DARK, WHITE, 58)
    chip(c, t, w("r1", "anhalten"), 540, 565, "ANHALTEN KANNST,", YEL, BLACKTXT, 76)
    chip(c, t, w("r1", "wo"), 540, 695, "WO DU NOCH SIEHST", YEL, BLACKTXT, 76)
    chip(c, t, w("r1", "Sicht"), 540, 860, "SICHTFAHRGEBOT", RED, WHITE, 90)
    chip(c, t, w("r1", "Auch"), 540, 1000, "AUCH OHNE TEMPOLIMIT", DARK, WHITE, 60)
    return im, (0, 0)


@scene(s0("q1"), w("q1", "Schau"))
def ask(t):
    im = bg_stage("warm").copy()
    c = cv(im)
    for i, (who, x, s, k) in enumerate((("oma", 165, .84, dict(mth="smile")), ("jonas", 415, .92, dict(mth="flat", bandage=True, hurt=True, la=None)),
                                        ("finn", 665, .86, dict(mth="sad")), ("herbert", 915, .88, dict(mth="flat")))):
        person(c.at(x, 1420, s), who, t=t + i * .3, eye="open", look=(0, -.1), **k)
    if t > w("q1", "Hättest"):
        q = c.at(540, 580, max(.05, eb((t - w("q1", "Hättest")) / .35, 1.5)))
        q.rr(-480, -180, 480, 180, 34, (12, 14, 32), YEL, 9)
        q.text(0, -96, "Hättest DU den Lkw", BLK, 70, WHITE)
        q.text(0, -10, "gesehen?", BLK, 84, YEL)
        q.text(0, 104, "JA oder NEIN in die Kommentare", BODY, 46, WHITE)
    c.text(540, 1660, "Ausgedachte Geschichte · Werte gerundet · Stimmen & Sounds: KI", BODY, 27, (226, 190, 194))
    return im, (0, 0)


@scene(w("q1", "Schau"), TOTAL + 9)
def loop(t):
    """same picture as the first frame, so a replay continues seamlessly"""
    im, c, sh = pov(t - TOTAL, 290, rec=False, shake=1.5, **HIDDEN)
    chip(c, t, w("q1", "Schau"), 540, 440, "SCHAU NOCHMAL HIN ...", YEL, BLACKTXT, 70, TOTAL - .25)
    if t >= TOTAL - .25:
        chip(c, t, 0, 540, 440, "FINDE DEN LKW!", YEL, BLACKTXT, 104)
    return im, sh


SC.sort(key=lambda s: s[0])


# ---------------------------------------------------------------- frame
@lru_cache(maxsize=None)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - 540) / 900) ** 2 + ((yy - 900) / 1300) ** 2)
    return Image.fromarray(np.maximum(np.clip((r - .6) * 190, 0, 140), np.clip(1 - yy / 380, 0, 1) * 130).astype(np.uint8))


GONE = (w("a2", "weg"), w("b2", "weg"), w("m1", "Den"))
NAMES = {"herbert": "LKW-FAHRER", "calvin": "DENNIS"}
SPEAK = {"calvin": (255, 168, 70), "oma": (216, 160, 255), "finn": (110, 230, 150), "herbert": (130, 190, 255)}


@lru_cache(maxsize=None)
def hud(n):
    """remaining chances, top centre"""
    im = Image.new("RGBA", (360 * SS, 110 * SS), (0, 0, 0, 0))
    c = cv(im)
    for i in range(3):
        heart3(c, 80 + i * 100, 56, .8, i < n)
    return im.resize((360, 110), Image.LANCZOS)


def render_frame(fi):
    t = fi / FPS
    a, b, f = next(((a, b, f) for a, b, f in reversed(SC) if t >= a - 1e-6), SC[0])
    im, (dx, dy) = f(t)
    a, b = max(0, a), min(b, TOTAL)
    push = .045 * clamp01((t - a) / max(1, b - a)) + (.06 * (1 - eo((t - a) / .22)) if a > 0 else 0)
    if f in (find, loop):
        push = .012
    k = SS / (1 + push + .012)
    im = im.transform((W, H), Image.AFFINE, (k, 0, (W / 2 * SS) - k * (W / 2 + dx), 0, k, (900 * SS) - k * (900 + dy)), Image.BILINEAR)
    if a > 0 and t - a < .08:
        im = Image.blend(im, Image.new("RGB", im.size, (0, 0, 0)), .5 * (1 - (t - a) / .08))
    b8 = im.resize((W // 8, H // 8), Image.BOX).point(lambda v: max(0, v - 150) * 2)                  # bloom: bright areas glow
    im = ImageChops.screen(im, b8.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * .24)).resize((W, H), Image.BILINEAR))
    im.paste((0, 0, 0), (0, 0, W, H), vignette())
    if s0("a1") <= t < s0("c4"):
        n = sum(t >= g for g in GONE)
        g = hud(n)
        z = 1 + sum(.35 * math.exp(-(t - q) * 6) for q in GONE if t >= q)
        g = g.resize((int(360 * z), int(110 * z)), Image.BICUBIC)
        im.paste(g, (540 - g.width // 2, 215 - g.height // 2), g)
    for ci, c in enumerate(R.CAPS):
        if c["start"] <= t < c["end"] and f is not black:
            act = max([i for i, x in enumerate(c["words"]) if t >= x["start"]] or [0])
            g = R.cap_img(ci, act)
            s = min(.9, 940 / g.width) * (.9 + .1 * eb((t - c["start"]) / .12, 2))
            g = g.resize((int(g.width * s), int(g.height * s)), Image.BICUBIC)
            who = next((x["who"] for x, o in zip(reversed(sys.modules["script"].SCENES), reversed(R.OFF)) if t >= o - .01), "erz")
            if who in SPEAK and f is not full_throttle:                                   # coloured name above spoken dialogue
                ImageDraw.Draw(im).text((540, 1478), NAMES.get(who, who.upper()), font=R.font(BLK, 34), fill=SPEAK[who],
                                        anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
            im.paste(g, (540 - g.width // 2, 1550 - g.height // 2), g)
            break
    ImageDraw.Draw(im).rectangle([0, 0, W * t / TOTAL, 9], fill=YEL)
    return im.tobytes()


# ---------------------------------------------------------------- sound: every file comes from ElevenLabs
def load(name):
    p = R.BUILD / "sfx" / f"{name}.mp3"
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    return x / max(1e-4, np.abs(x).max())


def soundtrack():
    out = np.zeros((int((TOTAL + 1) * SR), 2), np.float32)
    S = {}

    def snd(n):
        if n not in S:
            S[n] = load(n)
        return S[n]

    def put(name, t, g, dur=None, fade=.08):
        x = snd(name)
        if dur:
            x = np.tile(x, (int(dur * SR / len(x)) + 1, 1))[:int(dur * SR)]
        x = x * g
        n = min(len(x) // 2, int(fade * SR))
        if dur and n:
            x[:n] *= np.linspace(0, 1, n)[:, None]
            x[-n:] *= np.linspace(1, 0, n)[:, None]
        i = int(max(0, t) * SR)
        x = x[:max(0, len(out) - i)]
        out[i:i + len(x)] += x

    def bed(name, a, b, g, fade=.25):
        put(name, a, g, b - a, fade)
    bed("drone", 0, BLACK, .20, .02)
    bed("drone", s0("k1"), TOTAL, .15, 1)
    bed("engine_loop", 0, s0("h3"), .30, .02)
    put("tick", s1("h1") - R.TIM[0]["duration"] * .45, .5, s1("h1") - (s1("h1") - R.TIM[0]["duration"] * .45), .03)
    put("boom", w("h2", "Nicht"), .8)
    put("boom", s0("h3"), .6)
    bed("heart", w("h3", "Und"), s0("a1"), .7)
    put("rev", s1("c1") - 2.4, 1.0, s0("o1") - s1("c1") + 2.6, .15)
    for g in GONE[:2]:
        put("fail", g, .9)
        put("boom", g, .6)
    put("ping", w("b1", "viral"), .4)
    put("ping", w("b1", "schickt"), .6)
    bed("engine_loop", s0("m1"), w("m1", "Dein"), .26)
    bed("heart", w("m1", "Den"), s0("n1"), .6)
    put("boom", w("m1", "Den"), .9)
    bed("engine_loop", s0("n1"), w("c3", "Los"), .22)
    put("accel", w("c3", "Los"), .95, s0("n2") - w("c3", "Los") + .1, .12)
    bed("truck", s0("n2"), s0("c4"), .32)
    bed("heart", w("n3", "Zwei"), s0("c4"), .6)
    put("blinker", s0("n4") - .2, .6, s0("c4") - s0("n4") + .2, .05)
    r = snd("riser")
    put("riser", s0("c4") - len(r) / SR, .5)
    bed("engine_loop", s0("c4"), s1("c4") - 3.2, .5, .05)
    put("screech", s1("c4") - 3.4, .95, BLACK - s1("c4") + 3.4, .02)
    put("boom", BLACK, 1.1)
    for q in ("Arm", "Bein", "Drei"):
        put("fail", w("k1", q), .5)
    bed("monitor", s0("k1") - .4, s0("k2"), .26)
    put("door", w("k1", "Tür") - .1, .9)
    put("boom", w("k2", "Finns"), .9)
    bed("engine_loop", w("q1", "Schau"), TOTAL, .26, .3)
    black_a, black_b = BLACK + 1.0, s0("k1") - .4
    if black_b > black_a:
        out[int(black_a * SR):int(black_b * SR)] *= np.linspace(1, 0, int(black_b * SR) - int(black_a * SR))[:, None] ** 2
    for a, b, f in SC[1:]:
        if f not in (black, braking):
            put("whoosh", a - .3, .28)
    for tt in POPS:
        put("pop", tt, .35)
    return out[:int(TOTAL * SR)]


POPS = [w("k1", "Arm"), w("k1", "Bein"), w("k1", "Drei"), w("h2", "Dennis"), w("a1", "BMW"), w("a1", "510"), w("a2", "Ja"), w("b2", "Lass"), w("m1", "290"), w("m1", "80"), w("m1", "200"),
        w("m1", "80", 1), w("m1", "330"), w("m1", "410"), w("m1", "200", 1), w("n1", "23"), w("n2", "80"), w("n3", "Zwei"), w("k1", "Auto"),
        w("k1", "Führer"), w("k1", "der"), w("k1", "Kein"), w("r1", "anhalten"), w("r1", "wo"), w("r1", "Sicht"), w("r1", "Auch"),
        w("q1", "Hättest")]


def voice_track():
    out = np.zeros((int(TOTAL * SR), 2), np.float32)
    for o, s in zip(R.OFF, R.TIM):
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", s["audio"], "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                             check=True, capture_output=True).stdout
        x = np.frombuffer(raw, np.float32).reshape(-1, 2)
        i = int(o * SR)
        x = x[:len(out) - i]
        out[i:i + len(x)] += x
    return out


def wav(path, x):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-c:a", "pcm_f32le", str(path)],
                   input=x.astype(np.float32).tobytes(), check=True)


def mix():
    B = R.BUILD
    wav(B / "voice.wav", voice_track())
    wav(B / "sfx.wav", soundtrack())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(B / "voice.wav"), "-i", str(B / "sfx.wav"), "-filter_complex",
                    "[0:a]asplit[v][k];[1:a]volume=0.75[s];[s][k]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=260[d];"
                    "[v][d]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), str(B / "mix.wav")], check=True)


def main():
    R.CAPS[:] = R.build_caps()
    B = R.BUILD
    if sys.argv[1:2] == ["preview"]:
        (B / "stills").mkdir(exist_ok=True)
        for v in sys.argv[2:]:
            Image.frombytes("RGB", (W, H), render_frame(int(float(v) * FPS))).save(B / "stills" / f"t{float(v):05.1f}.png")
        return
    mix()
    out = R.ROOT / "calvin-video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", str(B / "mix.wav"), "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries",
                          "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", str(out)], stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for i, buf in enumerate(pool.imap(render_frame, range(NF), chunksize=8)):
            p.stdin.write(buf)
            if i % 600 == 0:
                print(f"frame {i}/{NF}", flush=True)
    p.stdin.close()
    if p.wait():
        raise SystemExit("Error: ffmpeg failed")
    print("done", out, f"{NF / FPS:.1f}s")


if __name__ == "__main__":
    main()
