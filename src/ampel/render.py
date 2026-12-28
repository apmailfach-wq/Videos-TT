"""Put captions, chips, flash and sound on the 3D frames of build/ampel/frames -> ampel-video.mp4

python3 voices.py && python3 data.py, then four times: node shoot.mjs <0..3> 4 30 ../../build/ampel/frames, then python3 render.py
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
os.environ["VOICE_DIR"] = "ampel"
os.environ["MUSIC"] = "1.0"                                          # a little louder than Rettungsgasse (.75)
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
SPEAK = {"oma": (255, 176, 240), "dennis": (150, 240, 160), "medic": (255, 160, 150), "opa": (255, 206, 120), "fahrer": (120, 205, 255), "rad": (150, 240, 160)}
RED, INK, WHITE = (214, 32, 44), (16, 14, 24), (255, 255, 255)
CAPS = R.build_caps()
NF = int(TOTAL * FPS)
MK = json.load(open(R.BUILD / "marks.json"))
FLASH, ROLL, SCOOT, MSG, GREEN, START, GO, SLOW, BLITZ, WHEEL, PHONE, WALK, KNEEL, HAND, RUN, RADIO, HEART, OPEN, PHOTO, LORRY, FAKT = (MK[k] for k in ("FLASH", "ROLL", "SCOOT", "MSG", "GREEN", "START", "GO", "SLOW", "BLITZ", "WHEEL", "PHONE", "WALK", "KNEEL", "HAND", "RUN", "RADIO", "HEART", "OPEN", "PHOTO", "LORRY", "FAKT"))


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


def title(im, t):
    """hook: two big lines, complete from the very first frame (cover picture)"""
    end = w("h1", "ROT") - .06
    k = 1 + .06 * math.exp(-((t - .95) / .1) ** 2)
    if t > end - .14:
        k *= max(.05, (end - t) / .14)
    g = Image.new("RGBA", (1900, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.text((950, 200), "ROT. UND HINTER DIR", font=R.font(BLK, int(200 * 1640 / R.font(BLK, 200).getlength("ROT. UND HINTER DIR"))), fill=WHITE, anchor="mm", stroke_width=28, stroke_fill=INK)
    d.rounded_rectangle([130, 345, 1770, 655], 44, fill=(24, 92, 232), outline=INK, width=20)
    d.text((950, 500), "BLAULICHT!", font=R.font(BLK, int(200 * 1420 / R.font(BLK, 200).getlength("BLAULICHT!"))), fill=WHITE, anchor="mm", stroke_width=9, stroke_fill=INK)
    g = g.rotate(2, Image.BICUBIC).resize((int(950 * k), int(380 * k)), Image.LANCZOS)
    im.paste(g, (int(510 - g.width / 2), int(290 - g.height / 2)), g)


def grade(im, t):
    """after the crash: colder and paler, a little warmer again once he opens his eyes"""
    k = float(np.interp(t, [BLITZ, BLITZ + .01, OPEN, OPEN + 1.2], [0, .62, .62, .25]))
    if k < .01:
        return im
    im = Image.blend(im, im.convert("L").convert("RGB"), .5 * k)
    x = np.arange(256) / 255
    f = [np.clip(x * (1 - k * a * (1 - x ** 2.)), 0, 1) for a in (.36, .28, .14)]
    return im.point([int(v * 255) for c in f for v in c])


PX, PY, PW, PH = 40, 150, 1000, 1560                                    # the photo on black


def photo(im, a):
    """print of the speed camera: grey, white border, data strip"""
    g = im.convert("L").crop((40, 90, 1040, 1650)).point(lambda v: max(0, min(255, int(((v / 255) ** .72) * 285 - 14)))).convert("RGB")
    d = ImageDraw.Draw(g)
    d.rectangle([0, 0, PW, 96], fill=(10, 10, 14))
    f = R.font(BLK, 50)
    d.text((30, 50), "ROTLICHT", font=f, fill=(255, 70, 60), anchor="lm")
    d.text((PW / 2, 50), "OPA 1", font=f, fill=WHITE, anchor="mm")
    d.text((PW - 30, 50), "18:42 UHR", font=f, fill=WHITE, anchor="rm")
    k = .55 + .45 * eb(a / .22, 1.4)
    b = Image.new("RGB", (PW + 36, PH + 36), (250, 250, 246))
    b.paste(g, (18, 18))
    b = b.resize((int(b.width * k), int(b.height * k)), Image.LANCZOS)
    o = Image.new("RGB", (W, H), (14, 13, 20))
    o.paste(b, (int(W / 2 - b.width / 2), int(PY + PH / 2 - b.height / 2)))
    return o


def finish(i):
    t = i / FPS
    im = Image.open(FR / f"{i:05d}.jpg").convert("RGB")
    b = im.resize((W // 8, H // 8), Image.BOX).point(lambda v: max(0, v - 195) * 3).filter(ImageFilter.GaussianBlur(6))
    im = ImageChops.screen(im, b.point(lambda v: int(v * .28)).resize((W, H), Image.BILINEAR))
    im = ImageChops.multiply(grade(im, t), vig()) if t < PHOTO else photo(im, t - PHOTO)
    e = t - FLASH                                                      # crossing the line: flash, then the first photo
    if .74 <= e and t < SLOW:
        im = photo(im, e - .74)
        chip(im, 520, 1500, "GEBLITZT!", RED, WHITE, 128, .6 + .4 * eb((e - .8) / .18, 1.8), tilt=-3)
    if 0 <= e < 1.05 and t < SLOW:
        im = Image.blend(im, Image.new("RGB", (W, H), (255, 250, 246)), .3 * math.exp(-(e % .16 if e < .32 else 1) / .03) if e < .44 else .75 * math.exp(-(e - .44) / .06) if e < .74 else .9 * max(0, 1 - (e - .74) / .2))
    a = t - BLITZ                                                      # the speed camera: everything white, then silence
    if 0 <= a < 1:
        im = Image.blend(im, Image.new("RGB", (W, H), (255, 250, 246)), 1. if a < .24 else (1 - (a - .24) / .76) ** 1.8)
    if t >= PHOTO and t - PHOTO < .25:
        im = Image.blend(im, Image.new("RGB", (W, H), (255, 250, 246)), .9 * (1 - (t - PHOTO) / .25))
    if t < w("h1", "ROT") - .06:
        title(im, t)
    if s0("h2") - .05 <= t < FLASH:                                     # how long he has been in the way, runs faster than real time
        v = int(np.interp(t, [s0("h2") - .05, FLASH], [3, 107]))
        chip(im, 330, 180, "OPA BLOCKIERT", RED, WHITE, 62)
        chip(im, 800, 180, f"{v // 60}:{v % 60:02d}", YEL, INK, 96, 1 + .04 * math.exp(-(t % .5) / .1))
    if GREEN + .05 <= t < s0("g3") - .06:
        chip(im, 660, 345, "ER HAT GRÜN", (22, 150, 74), WHITE, 84, .6 + .4 * eb((t - GREEN - .05) / .18, 1.8), tilt=-1.5)
    if t >= PHOTO:                                                     # one glance is enough to read it, one letter to answer it
        a = t - PHOTO - .55
        if a > 0:
            chip(im, 520, 355, "WER IST SCHULD?", YEL, INK, 92, .6 + .4 * eb(a / .2, 1.8), tilt=-1.5)
        for i, (q, c) in enumerate((("A  OPA", (32, 104, 214)), ("B  OMA", (178, 52, 160)), ("C  SCOOTER", (22, 140, 74)))):
            e = a - .35 - .25 * i
            if e > 0:
                p = 1 + .05 * max(0, math.sin((t - PHOTO) * 6 - i * 2.1))
                chip(im, (290, 760, 520)[i], (1330, 1330, 1500)[i], q, c, WHITE, 88, (.6 + .4 * eb(e / .2, 1.8)) * p)
    cy = 1400
    k = next((j for j in range(len(R.OFF) - 1, -1, -1) if t >= R.OFF[j] - .02), 0)
    col = SPEAK[R.SCENES[k]["who"]]
    for c in CAPS if not BLITZ <= t < WALK else []:
        if R.OFF[k] - .1 <= c["start"] <= t < min(c["end"], s1(R.SCENES[k]["key"]) + .12):
            act = max([j for j, x in enumerate(c["words"]) if t >= x["start"]] or [0])
            ws = [x["text"].upper() for x in c["words"]]
            tw = R.font(BLK, 86).getlength(" ".join(ws))
            f = R.font(BLK, int(86 * min(1, 830 / tw) * (.88 + .12 * eb((t - c["start"]) / .12, 2))))
            x = 540 - f.getlength(" ".join(ws)) / 2
            d = ImageDraw.Draw(im)
            for j, q in enumerate(ws):
                d.text((x, cy + 6), q, font=f, fill=INK, anchor="lm", stroke_width=13, stroke_fill=INK)
                d.text((x, cy), q, font=f, fill=col if j == act else WHITE, anchor="lm", stroke_width=9, stroke_fill=INK)
                x += f.getlength(q + " ")
            break
    return im.tobytes()


_v = []


def vig():
    if not _v:
        y, x = np.mgrid[0:H, 0:W]
        r = np.hypot((x - W / 2) / W, (y - H / 2) / H)
        a = (255 * (1 - .42 * np.clip(r - .38, 0, 1) ** 1.3 / .34 ** 1.3 * .6)).clip(0, 255).astype(np.uint8)
        _v.append(Image.fromarray(np.repeat(a[..., None], 3, 2)))
    return _v[0]


def sound(s):
    o, sr = s.out, film.SR
    n = np.arange(len(o)) / sr
    s.put("boom", .02, 1.)
    martin(o, 0, BLITZ)
    pulse(o, 0, FLASH)
    for q, f, g in ((.55, 392., .05), (1.45, 330., .05), (3.6, 349., .035), (9.05, 392., .05), (12.9, 330., .04), (16.55, 370., .05)):      # the others hoot
        horn(o, q, .42, f, g)
    for t in (w("h1", "ROT") - .05, s0("h2") - .06, s0("f1") - .1, s0("h3") - .06):
        s.put("boom", t, .45)
    for q in (4.2, 5.75, 6.1, 9.0):                                    # they rush past
        s.put("whoosh", q, .35)
    s.put("ping", w("h2", "GEG") - .08, .2)
    s.put("whoosh", LORRY - .25, 1.)
    horn(o, LORRY - .45, 1.2, 233., .17)
    for q in ("fahr", "Mann"):
        thump(o, w("f1", q) - .02, .5)
    s.put("ping", w("h3", "BLI") + .06, .5)
    beat(o, SCOOT, s0("g3") - .06, .075)                      # what he hears
    s.put("pop", GREEN, .5)
    s.put("boom", w("g5", "DU") - .04, .6)
    for q in range(3):
        s.put("pop", s0("g3") + .05 + .23 * q, .15)
    s.put("ping", MSG, .55)
    s.put("accel", GO - .02, .6)
    s.put("screech", GO + .02, .3)
    s.put("boom", GO, .8)
    o *= np.interp(n, [FLASH, FLASH + .1, SLOW - .06, SLOW, SLOW + .12], [1, .3, .3, .8, 1])[:, None].astype(np.float32)
    snap(o, FLASH, 1.1)
    snap(o, FLASH + .16, 1.1)
    s.put("boom", FLASH, .8)
    s.put("boom", FLASH + .74, .7)
    s.rise(BLITZ, .8, 1.)
    beat(o, ROLL, s0("f1") - .1, .08)
    o *= np.interp(n, [SLOW, SLOW + .12, BLITZ - .02, BLITZ], [1, .42, .5, 0])[:, None].astype(np.float32)      # slow motion: far away, then nothing
    for q in (0, .3, .55, .78):
        thump(o, SLOW + .05 + q, .4)
    snap(o, BLITZ, 1.3)
    s.put("boom", BLITZ, 1.)
    ring(o, BLITZ + .1, 2.2)
    t, k = BLITZ + .55, 0
    while t < PHONE:                                                   # the wheel ticks slower and slower
        tick(o, t, .13 * .97 ** k)
        k += 1
        t += .055 * 1.055 ** k
    beat(o, PHONE - .35, WALK + .15, .1, True)                         # still playing on the road
    beat(o, WALK + .15, KNEEL, .03, True)
    wind(o, BLITZ + .5, PHOTO)
    for i in range(4):                                                 # his steps on the wet road
        thump(o, WALK + .15 + i * .39, .22)
        s.put("pop", WALK + .15 + i * .39, .08)
    sad(o, KNEEL, RUN + .3)
    s.put("boom", RUN, .5)
    for i in range(6):
        thump(o, RUN + .05 + i * .16, .2)
    s.put("ping", RADIO + .02, .45)
    s.put("boom", RADIO, .6)
    t = HEART + .05
    while t < OPEN - .1:                                               # only his heart
        thump(o, t, .5)
        thump(o, t + .2, .32)
        t += .95
    warm(o, OPEN + .1, PHOTO - .02)
    s.put("boom", PHOTO, 1.)
    snap(o, PHOTO, 1.)
    s.put("ping", PHOTO + .55, .5)
    for i in range(3):
        s.put("pop", PHOTO + .9 + .25 * i, .6)
    pulse(o, PHOTO + .5, TOTAL + .4)


def beat(o, a, b, g, tinny=False):
    """the music in his headphones: small beat with a melody; tinny when it comes out of the shell on the road"""
    n = int((b - a) * film.SR)
    y = np.zeros(n + film.SR)
    mel, st = (0, 7, 12, 7, 3, 10, 15, 10, 5, 12, 17, 12, 3, 10, 7, 5), .1316
    r = np.random.default_rng(8)
    for i in range(int((b - a) / st)):
        x = np.arange(int(.22 * film.SR)) / film.SR
        v = np.sign(np.sin(2 * np.pi * 440 * 2 ** (mel[i % 16] / 12) * x)) * np.exp(-x / .07) * .45
        if i % 4 == 0:
            v = v + np.sin(2 * np.pi * (52 * x + 6 * (1 - np.exp(-x / .03)))) * np.exp(-x / .1) * 1.4
        if i % 2:
            v = v + r.normal(size=len(x)) * np.exp(-x / .016) * .35
        j = int(i * st * film.SR)
        y[j:j + len(x)] += v
    y = y[:n]
    F, q = np.fft.rfft(y), np.fft.rfftfreq(n, 1 / film.SR)
    lo, hi = (900, 5200) if tinny else (90, 7000)
    y = np.fft.irfft(F / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4), n)
    x = np.arange(n) / film.SR
    add(o, a, y * g * (1.9 if tinny else 1) * np.minimum(1, np.minimum(x / .08, (b - a - x) / .12)))


def tick(o, t, g):
    x = np.arange(int(.03 * film.SR)) / film.SR
    add(o, t, np.sin(2 * np.pi * 3600 * x) * np.exp(-x / .004) * g)


def snap(o, t, g):
    """the speed camera: crack of the flash, then the whine of its capacitor"""
    r = np.random.default_rng(5)
    x = np.arange(int(.5 * film.SR)) / film.SR
    add(o, t, (r.uniform(-1, 1, len(x)) * np.exp(-x / .025) * .7 + np.sin(2 * np.pi * (2600 + 2400 * x) * x) * np.exp(-x / .16) * .06) * np.minimum(1, x / .001) * g)


def martin(o, a, b):
    """German ambulance horn a' - d''; it steps back whenever somebody speaks"""
    x = np.arange(int((b - a) * film.SR)) / film.SR
    ph = 2 * np.pi * np.cumsum(np.where((x / .62).astype(int) % 2, 585., 440.)) / film.SR
    y = sum(np.sin(ph * h) / h ** 1.2 for h in range(1, 7))
    T = [(a, .07)]
    for k in ("g1", "h1", "h2", "g2", "f1", "h3", "g5", "g3"):
        T += [(s0(k) - .06, .1), (s0(k) + .02, .045), (s1(k), .045), (s1(k) + .08, .1)]
    T = [q for q in T if q[0] < s1("g5") + .3 and not ROLL - .1 < q[0] < s0("f1") - .07] + [(ROLL - .05, .1), (ROLL + .08, .025), (s0("f1") - .14, .025)] + [(SCOOT - .05, .1), (SCOOT + .1, .02), (s0("g3") - .1, .02), (s0("g3"), .05), (s1("g3"), .05), (GO, .1), (b, .1)]      # the cyclist hardly hears it
    T.sort()
    add(o, a, y * np.interp(x + a, *zip(*T)))


def pulse(o, a, b):
    t, k = a, 0
    while t < b:
        p = (t - a) / (b - a)
        x = np.arange(int(.2 * film.SR)) / film.SR
        root = 73.42 * 2 ** ((0 if p < .35 else 1 if p < .65 else 3) / 12)
        add(o, t, saw(root, x, 6 + int(6 * p)) * np.exp(-x / .07) * np.minimum(1, x / .004) * (1. if k % 4 == 0 else .55) * (.11 + .13 * p))
        if k % 4 == 0:
            thump(o, t, .18 + .25 * p)
        t += .2 - .07 * p
        k += 1


def wind(o, a, b):
    n = int((b - a) * film.SR)
    x = np.arange(n) / film.SR
    r = np.random.default_rng(4).normal(size=n)
    F = np.fft.rfft(r)
    q = np.fft.rfftfreq(n, 1 / film.SR)
    y = np.fft.irfft(F * np.exp(-((q - 330) / 210) ** 2), n)
    add(o, a, y / np.abs(y).max() * .09 * (.7 + .3 * np.sin(x * 1.1)) * np.minimum(1, np.minimum(x / .5, (b - a - x) / .05)))


def sad(o, a, b):
    """slow minor strings and single piano notes"""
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


def horn(o, t, dur, f, g):
    """two-tone vehicle horn, slightly falling like a passing car"""
    n = int(dur * film.SR)
    x = np.arange(n) / film.SR
    ph = np.cumsum(1 - .1 * (x / dur) ** 3) / film.SR * 2 * np.pi
    y = sum(np.sin(ph * f * r * h) / h for r in (1, 1.26) for h in range(1, 8))
    e = np.minimum(1, np.minimum(x / .03, (dur - x) / .12)) * (.35 + .65 * x / dur)
    i = int(max(0, t) * film.SR)
    y = (y * e * g)[:max(0, len(o) - i), None]
    o[i:i + len(y)] += y.astype(np.float32)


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


def main():
    tr = film.Track()
    sound(tr)
    film.mix(tr.out[:int(TOTAL * film.SR)])
    out = R.ROOT / "ampel-video.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(R.BUILD / "mix.wav"),
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "18", "-pix_fmt", "yuv420p", "-af", "volume=0.8dB,aresample=192000,alimiter=limit=0.6:level=false,aresample=48000", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", str(out)], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(finish, range(NF), chunksize=6):
            p.stdin.write(b)
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")
    print("done", out, NF / FPS)


if __name__ == "__main__":
    main()
