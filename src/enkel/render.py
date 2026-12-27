"""Put title, captions, labels and sound on the 3D frames of build/enkel/frames -> enkel-video.mp4

python3 voices.py && python3 data.py, then four times: node shoot.mjs <0..3> 4 30 ../../build/enkel/frames, then python3 render.py
THREE_DIR must point to the npm package "three".
"""
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
os.environ["VOICE_DIR"] = "enkel"
os.environ["MUSIC"] = "1.0"
os.environ["SCRIPT_DIR"] = str(HERE)
sys.path[:0] = [str(HERE.parent / "calvin")]
from stage import BLK, R, TOTAL, YEL, H, W, eb, at as w, s0  # noqa: E402
import film  # noqa: E402

FPS = 30
_D = json.load(open(R.BUILD / "data.json"))


def s1(k):
    """end of the spoken line, without the pause"""
    return _D["off"][k] + _D["dur"][k]


FR = Path(os.environ.get("FRAMES", R.BUILD / "frames"))
SPEAK = {"oma": (255, 176, 240), "opa": (255, 206, 120), "betrueger": (255, 222, 40), "cop": (120, 205, 255)}
RED, GREEN, BLUEC, INK, WHITE = (214, 32, 44), (30, 150, 76), (30, 100, 215), (16, 14, 24), (255, 255, 255)
CAPS = R.build_caps()
_p = [x for c in CAPS if s0("p2") - .1 <= c["start"] < s1("p2") for x in c["words"]]      # "Ihre Oma." pause "Soll ICH's ihr sagen?"
_i = next(i for i, x in enumerate(_p) if x["text"] == "Soll")
CAPS = [c for c in CAPS if not s0("p2") - .1 <= c["start"] < s1("p2")]
for _w, _e in ((_p[:_i], _p[_i]["start"] - .1), (_p[_i:], s1("p2") + .12)):
    _w = [{**x, "text": x["text"].replace("…", "").strip()} for x in _w if x["text"].strip(" …")]
    CAPS.append(dict(start=_w[0]["start"], end=_e, words=_w))
NF = int(TOTAL * FPS)
MK = json.load(open(R.BUILD / "marks.json"))
CUT, LAUGH, TIN, WHO, HOUR, BELL, OPEN, EMPTY, HOODT, HUSH, NOTE, SLOW, BLUE, COP, CAUGHT, FLASH, WINK, STEP, CUFF, RING, PICK, END, LISTEND, PLATE, SQUINT, RUN, BITE, FALL, FACE, GLOAT, SEEN, BACK = (MK[k] for k in "CUT LAUGH TIN WHO HOUR BELL OPEN EMPTY HOODT HUSH NOTE SLOW BLUE COP CAUGHT FLASH WINK STEP CUFF RING PICK END LISTEND PLATE SQUINT RUN BITE FALL FACE GLOAT SEEN BACK".split())


def title(im, t):
    """hook: on the line between the two pictures, afterwards at the top"""
    k = 1 + .07 * math.exp(-((t - .8) / .1) ** 2)
    e = s0("g1") - .08
    if t > e - .15:
        k *= max(.05, (e - t) / .15)
    g = Image.new("RGBA", (1900, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    q = "DIESER ANRUF KOSTET"
    d.text((950, 210), q, font=R.font(BLK, int(230 * 1640 / R.font(BLK, 230).getlength(q))), fill=WHITE, anchor="mm", stroke_width=28, stroke_fill=INK)
    d.rounded_rectangle([90, 345, 1810, 625], 44, fill=RED, outline=INK, width=20)
    q = "OMA 20.000 €"
    d.text((950, 487), q, font=R.font(BLK, int(200 * 1500 / R.font(BLK, 200).getlength(q))), fill=(255, 222, 40), anchor="mm", stroke_width=9, stroke_fill=INK)
    g = g.rotate(2, Image.BICUBIC).resize((int(950 * k), int(380 * k)), Image.LANCZOS)
    y = 925 if t < CUT else 290
    im.paste(g, (int(520 - g.width / 2), int(y - g.height / 2)), g)


def grade(im, t):
    """cold from the torn bag until the blue light"""
    k = float(np.interp(t, [HUSH - .02, HUSH + .15, BLUE, BLUE + .15], [0, 1, 1, 0]))
    if k > .01:
        x = np.arange(256) / 255
        im = Image.blend(im, im.convert("L").convert("RGB"), .3 * k)
        f = [np.clip(x * (1 - k * a * (1 - x ** 2.)), 0, 1) for a in (.32, .25, .1)]
        im = im.point([int(v * 255) for c in f for v in c])
    k = float(np.interp(t, [LISTEND + .5, LISTEND + .75, s0("b6") - .07, s0("b6") - .05], [0, .6, .6, 0]))              # Erna: colder
    k = max(k, float(np.interp(t, [FACE + .5, FACE + .9, FLASH - .1, FLASH], [0, .7, .7, 0])))                          # Oma above him: quiet and dark
    if k > .01:
        im = Image.blend(im, im.convert("L").convert("RGB"), .28 * k).point([int(v * (1 - k * a)) for a in (.2, .13, .04) for v in range(256)])
    a = t - FLASH
    if -.1 < a < .3:
        im = Image.blend(im, Image.new("RGB", im.size, (255, 250, 238)), .85 * (1 - a / .3 if a >= 0 else 1 + a / .1))
    return im


def pop(im, t, a, b, x, y, q, col, ink, size, tilt=0.):
    if a <= t < b:
        chip(im, x, y, q, col, ink, size, (.6 + .4 * eb((t - a) / .18, 1.8)) * min(1, max(.05, (b - t) / .1)), tilt=tilt)


def finish(i):
    t = i / FPS
    im = Image.open(FR / f"{i:05d}.jpg").convert("RGB")
    b = im.resize((W // 8, H // 8), Image.BOX).point(lambda v: max(0, v - 195) * 3).filter(ImageFilter.GaussianBlur(6))
    im = ImageChops.screen(im, b.point(lambda v: int(v * .24)).resize((W, H), Image.BILINEAR))
    im = ImageChops.multiply(grade(im, t), vig())
    if t < CUT:
        d = ImageDraw.Draw(im)
        d.rectangle([0, 952, W, 968], fill=INK)
        d.rectangle([0, 956, W, 964], fill=WHITE)
    if t < s0("g1") - .08:
        title(im, t)
    pop(im, t, GLOAT + .3, s0("g7") - .05, 500, 240, "JETZT HAT ER DEN NAMEN!", YEL, INK, 57, -1.5)
    pop(im, t, LISTEND + .62, s0("b6") - .06, 500, 215, "ERNA: 8.000 € WEG!", RED, WHITE, 88, 1.5)
    pop(im, t, BACK + .12, CUFF, 500, 290, "ERNA HAT IHR GELD WIEDER", GREEN, WHITE, 62, -1.5)
    pop(im, t, PLATE + .08, SQUINT + .02, 500, 330, "ZWEI TELLER?!", YEL, INK, 100, -2)
    pop(im, t, HOUR + .05, OPEN + .02, 500, 290, "EINE STUNDE SPÄTER", YEL, INK, 78, 1.5)
    pop(im, t, FLASH + .12, STEP, 500, 290, "BEIM ANRUF …", YEL, INK, 92, -1.5)
    if t >= END:                                                       # readable at a glance, answered with one word
        a = t - END
        k = .6 + .4 * eb(a / .2, 1.8)
        chip(im, 500, 235, "WÜRDE DEINE OMA", YEL, INK, 86, k, tilt=-1.5)
        chip(im, 500, 390, "DARAUF REINFALLEN?", YEL, INK, 76, k, tilt=-1.5)
        for x, q, c, d0 in ((330, "NEIN", RED, .35), (715, "JA", GREEN, .5)):
            if a >= d0:
                chip(im, x, 1580, q, c, WHITE, 92, .6 + .4 * eb((a - d0) / .2, 1.8))
    k = next((j for j in range(len(R.OFF) - 1, -1, -1) if t >= R.OFF[j] - .02), 0)
    col = SPEAK[R.SCENES[k]["who"]]
    cut = {"b3": LISTEND, "b4": WHO, "g4": PLATE}.get(R.SCENES[k]["key"], 1e9)      # no words left over in the next picture
    for c in CAPS:
        if R.OFF[k] - .1 <= c["start"] <= t < min(c["end"], s1(R.SCENES[k]["key"]) + .12, cut):
            act = max([j for j, x in enumerate(c["words"]) if t >= x["start"]] or [0])
            ws = [x["text"].upper() for x in c["words"]]
            tw = R.font(BLK, 86).getlength(" ".join(ws))
            f = R.font(BLK, int(86 * min(1, 830 / tw) * (.88 + .12 * eb((t - c["start"]) / .12, 2))))
            x = 520 - f.getlength(" ".join(ws)) / 2
            cy = 1560 if t < CUT else 1400
            d = ImageDraw.Draw(im)
            for j, q in enumerate(ws):
                d.text((x, cy + 6), q, font=f, fill=INK, anchor="lm", stroke_width=13, stroke_fill=INK)
                d.text((x, cy), q, font=f, fill=col if j == act else WHITE, anchor="lm", stroke_width=9, stroke_fill=INK)
                x += f.getlength(q + " ")
            break
    return im.tobytes()


_v = []


def rip(o, t, d, g):
    """paper tears: crackling noise that rises"""
    r = np.random.default_rng(11)
    n = int(d * film.SR)
    x = np.arange(n) / film.SR
    y = np.diff(r.normal(size=n + 1)) * .5
    e = np.zeros(n)
    for c in np.sort(r.uniform(0, d * .9, 46)):
        i = int(c * film.SR)
        e[i:] += np.exp(-(x[:n - i]) / .006) * r.uniform(.3, 1)
    add(o, t, y * (e + .18) * (.5 + .7 * x / d) * np.minimum(1, (d - x) / .04) * g)


def clack(o, t, g):
    x = np.arange(int(.12 * film.SR)) / film.SR
    add(o, t, sum(np.sin(2 * np.pi * f * x) for f in (1850., 2730., 4120.)) * np.exp(-x / .016) * g * .4)


def phone(o, a, b, g):
    """ringtone of a mobile"""
    t, k = a, 0
    mel = (988., 1319., 1175., 1568., 988., 1319., 1175., 1760.)
    while t < b - .08:
        x = np.arange(int(.22 * film.SR)) / film.SR
        x = x[:int((b - t) * film.SR)]
        f = mel[k % 8]
        add(o, t, (np.sin(2 * np.pi * f * x) + .4 * np.sin(4 * np.pi * f * x)) * np.exp(-x / .07) * np.minimum(1, x / .003) * g)
        t += .125
        k += 1


def scratch(o, t, d, g):
    """felt pen on paper"""
    x = np.arange(int(d * film.SR)) / film.SR
    y = np.diff(np.random.default_rng(6).normal(size=len(x) + 1))
    add(o, t, y * (.45 + .55 * np.abs(np.sin(9 * x))) * np.minimum(1, np.minimum(x / .02, (d - x) / .04)) * g)


def siren(o, t, d, g):
    """short 'whoop' of the police car"""
    x = np.arange(int(d * film.SR)) / film.SR
    f = 620 + 820 * np.sin(np.pi * np.minimum(1, x / d)) ** 1.2
    ph = 2 * np.pi * np.cumsum(f) / film.SR
    add(o, t, (np.sin(ph) + .35 * np.sin(2 * ph) + .2 * np.sin(3 * ph)) * np.minimum(1, np.minimum(x / .02, (d - x) / .08)) * g)


def beat(o, a, b, g=.3, d=.5):
    """heartbeat bass"""
    t = a
    while t < b - .1:
        thump(o, t, g)
        thump(o, t + .17, g * .6)
        t += d


def drone(o, a, b, g):
    """low uneasy strings"""
    x = np.arange(int((b - a) * film.SR)) / film.SR
    e = np.minimum(1, np.minimum(x / .5, (b - a - x) / .12)) * g
    for j, f in enumerate((73.4, 110., 116.5)):
        y = saw(f, x, 6) * e * (.8 + .2 * np.sin(2 * np.pi * (.7 + .2 * j) * x))
        add(o, a, np.stack([y * (1 + .3 * (j % 2)), y * (1.3 - .3 * (j % 2))], 1))


def sound(s):
    o = s.out
    s.put("boom", .03, .75)
    drone(o, 0, TIN, .06)
    beat(o, .5, s0("b2"), .26, .62)
    s.put("whoosh", CUT - .08, .4)
    s.put("boom", w("b1", "UNFALL") - .02, .6)
    s.put("whoosh", GLOAT - .06, .3)
    s.put("boom", GLOAT + .3, .6)
    clack(o, GLOAT + .32, .3)                                          # the till rings in his head
    for i, f in enumerate((1568., 2093., 2637.)):
        pluck(o, GLOAT + .38 + .06 * i, f, .1)
    for i in range(4):                                                 # dirty little laugh, plucked
        pluck(o, GLOAT + .55 + .13 * i, 110. * 2 ** (-i / 12), .16)
    s.put("whoosh", s0("b2") - .1, .25)
    s.put("pop", LAUGH, .4)
    beat(o, s0("b3"), LISTEND - .1, .3, .5)
    s.put("boom", w("b3", "20") - .02, .8)
    scratch(o, s0("b3") + .36, .55, .11)
    s.put("ping", LISTEND + .04, .25)
    s.put("whoosh", LISTEND + .46, .6)                                 # the money flies away
    for i in range(7):
        noise(o, LISTEND + .5 + i * .045, .05, .12)
    s.put("boom", LISTEND + .84, .7)
    sad(o, LISTEND + .84, s0("b6") + .05)
    clack(o, LISTEND + .95, .18)
    s.put("boom", w("b6", "GEF") - .02, .8)
    sad(o, s0("g2") - .1, WHO)
    thump(o, TIN + .26, .4)                                            # tin on the table, then the lid
    clack(o, TIN + .28, .3)
    clack(o, TIN + .45, .35)
    clack(o, TIN + .84, .22)
    s.put("whoosh", w("b4", "KEINEM") - .15, .2)
    s.put("door", WHO, .6)
    wind(o, WHO, w("h1", "war"))
    s.put("whoosh", w("h1", "war") + .1, .35)
    sneak(o, w("h1", "war"), HOUR - .05)
    s.put("boom", HOUR, .7)
    wind(o, HOUR, OPEN + .1)
    beat(o, HOUR + .3, w("b5", "Her") - .1, .24, .7)
    bell(o, BELL, .3)
    s.put("door", OPEN, .6)
    drone(o, OPEN, w("b5", "Her"), .06)
    s.put("boom", PLATE, .55)
    s.put("ping", PLATE + .08, .4)
    beat(o, PLATE + .3, w("b5", "Ja"), .42, .42)
    s.put("whoosh", w("b5", "Her") - .1, .6)
    s.put("boom", w("b5", "damit") - .03, .9)
    noise(o, w("b5", "damit") - .02, .2, .3)
    sad(o, EMPTY - .1, HOODT + .1)
    wind(o, HOODT, SLOW)
    play(o, HOODT, HUSH - .22)                                         # he is already celebrating
    thump(o, HOODT + .23, .35)
    s.rise(HUSH, .4, .9)
    rip(o, HUSH - .4, .42, .2)
    s.put("boom", HUSH, .9)
    ring(o, HUSH + .1, BLUE - HUSH - .1)
    s.put("boom", NOTE + .3, .9)
    beat(o, NOTE + .75, BLUE - .1, .42, .62)
    siren(o, BLUE, .42, .16)
    siren(o, BLUE + .48, .42, .11)
    s.put("boom", COP, 1.)
    bark(o, s1("p1") + .06, .27)
    bark(o, s1("p1") + .3, .24)
    s.put("boom", CAUGHT, .5)
    s.put("whoosh", RUN - .08, .6)
    for i in range(9):                                                 # he runs, drums underneath
        thump(o, RUN + i * .125, .36 if i % 2 == 0 else .24)
        noise(o, RUN + .05 + i * .185, .08, .2)
    siren(o, RUN + .1, .5, .08)
    bark(o, RUN + .3, .3)
    bark(o, RUN + .56, .23)
    bark(o, BITE - .02, .29)
    rip(o, BITE + .06, .32, .1)
    drone(o, RUN, FALL + .2, .07)
    s.put("whoosh", FALL, .6)
    s.put("boom", FALL + .24, .75)
    noise(o, FALL + .26, .45, .3)
    wind(o, FACE, FLASH)
    ring(o, FACE + .1, s0("e1") - FACE)
    thump(o, FACE + .5, .5)                                            # the shoes
    s.put("boom", s1("e1") + .02, .7)
    s.rise(FLASH, .35, .6)
    s.put("whoosh", FLASH + .4, .5)
    play(o, FLASH + .5, BACK)
    s.put("ping", BACK + .1, .4)
    warm(o, BACK, CUFF)
    s.put("ping", FLASH + .95, .5)
    s.put("pop", WINK + .12, .5)
    s.put("ping", WINK + .5, .35)
    s.put("boom", CUFF, .8)
    clack(o, CUFF + .02, .4)
    clack(o, CUFF + .14, .35)
    phone(o, RING, SEEN + .1, .12)
    s.put("boom", PICK, .7)
    s.put("boom", SEEN + .1, .5)
    sad(o, SEEN + .1, END + .1)
    s.put("pop", END, .5)
    s.put("ping", END + .4, .4)
    s.put("boom", END, .6)
    phone(o, END, TOTAL, .12)                                          # still ringing: runs into the first call again
    s.rise(TOTAL, .25, .8)                                             # pulls back into the first picture


def chip(im, x, y, text, fill, col, size, k=1., tilt=0., tip=False):
    f = R.font(BLK, size * 2)
    tw = int(f.getlength(text))
    g = Image.new("RGBA", (tw + 100, size * 2 + 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    if tip:
        d.polygon([(g.width / 2 - 30, g.height - 34), (g.width / 2 + 30, g.height - 34), (g.width / 2, g.height)], fill=fill)
    d.rounded_rectangle([10, 10, g.width - 10, g.height - 30], 22, fill=fill, outline=INK, width=10)
    d.text((g.width / 2, (g.height - 20) / 2), text, font=f, fill=col, anchor="mm")
    g = g.rotate(tilt, Image.BICUBIC, expand=True).resize((max(1, int(g.width * k / 2)), max(1, int(g.height * k / 2))), Image.LANCZOS)
    im.paste(g, (int(x - g.width / 2), int(y - g.height / 2)), g)


def vig():
    if not _v:
        y, x = np.mgrid[0:H, 0:W]
        r = np.hypot((x - W / 2) / W, (y - H / 2) / H)
        a = (255 * (1 - .42 * np.clip(r - .38, 0, 1) ** 1.3 / .34 ** 1.3 * .6)).clip(0, 255).astype(np.uint8)
        _v.append(Image.fromarray(np.repeat(a[..., None], 3, 2)))
    return _v[0]


def bark(o, t, g):
    """one small dog"""
    d = .19
    x = np.arange(int(d * film.SR)) / film.SR
    f = 330 + 260 * np.sin(np.pi * np.minimum(1, x / .11)) - 120 * x / d
    ph = 2 * np.pi * np.cumsum(f) / film.SR
    y = sum(np.sin(ph * h) * math.exp(-((h * 480 - 1150) / 900) ** 2) for h in range(1, 9))
    y += .5 * np.random.default_rng(2).normal(size=len(x)) * np.sin(ph / 2) ** 2
    add(o, t, np.tanh(y * 1.4) * np.minimum(1, x / .008) * np.exp(-(x / .11) ** 3) * g)


def bell(o, t, g):
    for u, f in ((0, 659.3), (.38, 523.3)):
        x = np.arange(int(1.1 * film.SR)) / film.SR
        add(o, t + u, sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (3 + 2.2 * h)) / h for h in (1, 2, 3, 4.2)) * np.minimum(1, x / .002) * g)


def pluck(o, t, f, g):
    x = np.arange(int(.5 * film.SR)) / film.SR
    add(o, t, sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (7 + 4 * h)) / h for h in range(1, 7)) * np.minimum(1, x / .003) * g)


def sneak(o, a, b):
    """tiptoe: low plucked strings in minor, stops when the bell rings"""
    mel = (0, 3, 7, 3, 6, 3, 7, 11, 0, 3, 8, 3, 7, 3, 6, -1)
    t, k = a, 0
    while t < b:
        pluck(o, t, 110 * 2 ** (mel[k % 16] / 12), .15 if k % 2 == 0 else .1)
        if k % 4 == 2:
            pluck(o, t, 440 * 2 ** (mel[(k + 4) % 16] / 12), .05)
        t += .235
        k += 1


def sad(o, a, b):
    """slow minor strings and single piano notes, breaks off with the heart"""
    ch = [(146.8, 174.6, 220., 73.4), (116.5, 174.6, 233.1, 58.3), (98., 146.8, 233.1, 98.), (110., 146.8, 220., 55.)]
    n = (b - a) / 4
    for i, c in enumerate(ch):
        d = n + (.7 if i < 3 else 0)
        x = np.arange(int(d * film.SR)) / film.SR
        e = np.minimum(1, np.minimum(x / .6, (d - x) / (.7 if i < 3 else .15)))
        for j, f in enumerate(c):
            y = saw(f, x, 7, .003) * e * .03 * (.8 + .2 * i)
            add(o, a + i * n, np.stack([y * (1 + .3 * (j % 2)), y * (1.3 - .3 * (j % 2))], 1))
    for i, f in enumerate((587.3, 698.5, 659.3, 587.3, 466.2, 587.3, 440.)):
        x = np.arange(int(2.2 * film.SR)) / film.SR
        t = a + .3 + i * (b - a) / 7.3
        x = x[:int(max(0, b - t) * film.SR)]
        add(o, t, sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (1.6 + h)) / h ** 1.6 for h in range(1, 6)) * np.minimum(1, x / .006) * .07)


def warm(o, a, b):
    """relief: soft strings and a few piano notes"""
    d = b - a
    ch = [(174.6, 220., 261.6, 87.3), (196., 246.9, 293.7, 98.), (220., 261.6, 329.6, 110.), (174.6, 261.6, 349.2, 87.3)]
    n = d / 4
    for i, c in enumerate(ch):
        x = np.arange(int((n + .9) * film.SR)) / film.SR
        e = np.minimum(1, np.minimum(x / .8, (n + .9 - x) / .9)) * (.75, .75, 1., 1.6)[i]
        for j, f in enumerate(c):
            y = saw(f, x, 7, .003) * np.exp(0 * x) * e * .034
            add(o, a + i * n, np.stack([y * (1 + .3 * (j % 2)), y * (1.3 - .3 * (j % 2))], 1))
    for i, f in enumerate((523.3, 659.3, 587.3, 784., 659.3, 880., 784., 1046.5)):
        x = np.arange(int(2.2 * film.SR)) / film.SR
        add(o, a + .35 + i * d / 8.4, sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (1.6 + h)) / h ** 1.6 for h in range(1, 6)) * np.minimum(1, x / .006) * np.minimum(1, (2.2 - x) / .2) * (.075 if i < 5 else .11))


def add(o, t, y):
    i = int(max(0, t) * film.SR)
    y = np.asarray(y)[:max(0, len(o) - i)]
    o[i:i + len(y)] += (y[:, None] if y.ndim == 1 else y).astype(np.float32)


def thump(o, t, g):
    x = np.arange(int(.32 * film.SR)) / film.SR
    f = 46 + 60 * np.exp(-x / .03)
    add(o, t, np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / film.SR)) * np.exp(-x / .085) * np.minimum(1, x / .004) * g)


def ring(o, t, d):
    """ears ringing in the silence"""
    x = np.arange(int(d * film.SR)) / film.SR
    e = np.minimum(1, np.minimum(x / .25, (d - x) / .2))
    add(o, t, (np.sin(2 * np.pi * 3150 * x) * .012 + np.sin(2 * np.pi * 55 * x) * .07 * (1 + .3 * np.sin(9 * x))) * e)


def saw(f, x, n, det=.004):
    return sum(np.sin(2 * np.pi * f * (1 + q * det) * h * x + q * h) / h for q in (-1, 0, 1) for h in range(1, n) if f * h < 9000) / 3


def play(o, a, b):
    """cheeky plucked strings while Oma feels like a queen"""
    mel = (0, 4, 7, 4, 9, 7, 4, 2, 0, 4, 7, 12, 11, 7, 4, 7)
    t, k = a, 0
    while t < b:
        if k % 2 == 0:
            pluck(o, t, 98 * (1 if k % 4 == 0 else 1.5), .16)
        pluck(o, t, 392 * 2 ** (mel[k % 16] / 12), .075)
        t += .21
        k += 1


def wind(o, a, b):
    n = int((b - a) * film.SR)
    x = np.arange(n) / film.SR
    r = np.random.default_rng(4).normal(size=n)
    F = np.fft.rfft(r)
    q = np.fft.rfftfreq(n, 1 / film.SR)
    y = np.fft.irfft(F * np.exp(-((q - 330) / 210) ** 2), n)
    add(o, a, y / np.abs(y).max() * .09 * (.7 + .3 * np.sin(x * 1.1)) * np.minimum(1, np.minimum(x / .5, (b - a - x) / .05)))


def noise(o, t, d, g):
    x = np.arange(int(d * film.SR)) / film.SR
    add(o, t, np.random.default_rng(int(t * 100)).normal(size=len(x)) * np.exp(-x / (d / 3)) * g * .4)


def main():
    tr = film.Track()
    sound(tr)
    film.mix(tr.out[:int(TOTAL * film.SR)])
    out = R.ROOT / "enkel-video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(R.BUILD / "mix.wav"),
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", str(out)], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(finish, range(NF), chunksize=6):
            p.stdin.write(b)
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")
    print("done", out, NF / FPS)


if __name__ == "__main__":
    main()
