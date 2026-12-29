"""Put captions, chips, flash and sound on the 3D frames of build/haken/frames -> haken-video.mp4

python3 voices.py && python3 data.py, then four times: node shoot.mjs <0..3> 4 30 ../../build/haken/frames, then python3 render.py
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
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

HERE = Path(__file__).resolve().parent
os.environ["VOICE_DIR"] = "haken"
os.environ["VOICE_GAIN"] = '{"mia": 1.6}'                             # the child speaks softly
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
SPEAK = {"oma": (255, 176, 240), "opa": (255, 206, 120), "haken": (255, 160, 80), "mutter": (120, 240, 215), "mia": (255, 170, 205)}
RED, INK, WHITE = (214, 32, 44), (16, 14, 24), (255, 255, 255)
CAPS = R.build_caps()
NF = int(TOTAL * FPS)
MK = json.load(open(R.BUILD / "marks.json"))
MOVE, NEAR, WAKE, DRIVE, WAVE, FREEZE, SEES, ASK, OUT, DROP, STILL, RACE, CALM, DOOR, ROAD, KICK, BOOT, REACT, SIDE, DEAF, SLIP, SEE, BRAKE, RUN, EMPTY, GONE, LOOK, MUM, FOOT, HUG, TURN, SHOW, CARD, ASKS = (MK[k] for k in "MOVE NEAR WAKE DRIVE WAVE FREEZE SEES ASK OUT DROP STILL RACE CALM DOOR ROAD KICK BOOT REACT SIDE DEAF SLIP SEE BRAKE RUN EMPTY GONE LOOK MUM FOOT HUG TURN SHOW CARD ASKS".split())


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
    end = MOVE + .3
    k = 1 + .06 * math.exp(-((t - w("o1", "KEINER")) / .1) ** 2)
    if t > end - .14:
        k *= max(.05, (end - t) / .14)
    g = Image.new("RGBA", (1900, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.text((950, 210), "AUTO ABGESCHLEPPT", font=R.font(BLK, int(170 * 1720 / R.font(BLK, 170).getlength("AUTO ABGESCHLEPPT"))), fill=WHITE, anchor="mm", stroke_width=28, stroke_fill=INK)
    d.rounded_rectangle([90, 330, 1810, 670], 44, fill=RED, outline=INK, width=20)
    d.text((950, 502), "WER IST SCHULD?", font=R.font(BLK, int(200 * 1560 / R.font(BLK, 200).getlength("WER IST SCHULD?"))), fill=WHITE, anchor="mm", stroke_width=9, stroke_fill=INK)
    g = g.rotate(2, Image.BICUBIC).resize((int(950 * k), int(380 * k)), Image.LANCZOS)
    im.paste(g, (int(510 - g.width / 2), int(300 - g.height / 2)), g)


def grade(im, t):
    """colder and paler while they fear that she fell out, warm again when she is found"""
    k = float(np.interp(t, [FREEZE + .28, FREEZE + .34, OUT - .05, OUT, EMPTY, EMPTY + .05, MUM, MUM + .5], [0, .5, .5, 0, 0, .6, .6, .08]) if t < TURN else np.interp(t, [CARD, CARD + .4], [.08, .4]))
    if k < .01:
        return im
    im = Image.blend(im, im.convert("L").convert("RGB"), .5 * k)
    x = np.arange(256) / 255
    f = [np.clip(x * (1 - k * a * (1 - x ** 2.)), 0, 1) for a in (.36, .28, .14)]
    return im.point([int(v * 255) for c in f for v in c])


PUNCH = [("o8", "FALSCHPARKER"), ("o1", "KEINER"), ("o4", "DECKE"), ("m1", "AUTO"), ("m2", "MIA"), ("o3", "ANHALTEN"), ("o7", "KIND"), ("m5", "WELCHE"), ("p2", "GESEHEN")]
FLASH = [(w("c3", "gewunken") - .03, .6), (w("c3", "gewunken") + .62, .35), (FREEZE + .28, .55), (DOOR, .7), (BRAKE, .5)]


def lens(im, t):
    """the picture jumps closer on the shouted words and sinks back; short white flash on the three blows"""
    k = 1 + .055 * sum(min(1, (t - a) / .06) * math.exp(-max(0, t - a - .06) / .28) for a in (w(*q) for q in PUNCH) if 0 < t - a < 1.6)
    if k > 1.002:
        x, y = W / k, H / k
        im = im.resize((W, H), Image.BICUBIC, box=((W - x) / 2, (H - y) * .42, (W + x) / 2, (H - y) * .42 + y))
    f = sum(v * math.exp(-(t - a) / .045) for a, v in FLASH if 0 <= t - a < .25)
    return Image.blend(im, Image.new("RGB", im.size, (255, 246, 226)), min(.8, f)) if f > .02 else im


def look(im):
    """as calm as episode 6: soft contrast, bright parts roll off instead of burning out, glaring yellow and red held back, crisp edges"""
    im = im.resize((W, H), Image.LANCZOS) if im.size != (W, H) else im
    a = np.asarray(im, np.float32) / 255
    m, n = a.max(2, keepdims=True), a.min(2, keepdims=True)
    q = (m - n) / np.maximum(m, 1e-3)
    y = a @ np.array([.3, .59, .11], np.float32)[:, None]
    a = y + (a - y) * (1 - .26 * np.clip((q - .5) / .5, 0, 1) * np.clip((m - .45) / .4, 0, 1))
    a = a + .035 * np.sin((a - .5) * 2 * np.pi)
    a = np.where(a > .8, .8 + .17 * np.tanh((a - .8) / .17), a)
    return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.6, 55, 2))


def finish(i):
    t = i / FPS
    im = look(Image.open(FR / f"{i:05d}.jpg").convert("RGB"))
    b = im.resize((W // 8, H // 8), Image.BOX).point(lambda v: max(0, v - 205) * 3).filter(ImageFilter.GaussianBlur(6))
    im = ImageChops.screen(im, b.point(lambda v: int(v * .32)).resize((W, H), Image.BILINEAR))
    im = ImageChops.multiply(grade(lens(im, t), t), vig())
    if t < MOVE + .3:
        title(im, t)
    a = t - CARD - .65                                                  # one question, three answers
    if a > 0:
        chip(im, 520, 190, "AUTO ABGESCHLEPPT", YEL, INK, 78, .6 + .4 * eb(a / .2, 1.8), tilt=-1.5)
        if a > .12:
            chip(im, 520, 330, "WER IST SCHULD?", YEL, INK, 104, .6 + .4 * eb((a - .12) / .2, 1.8), tilt=-1.5)
        for j, (q, c) in enumerate((("OMA", (176, 58, 170)), ("MUTTER", (14, 128, 116)), ("FAHRER", (222, 104, 14)))):
            e = a - .55 - .22 * j
            if e > 0:
                p = 1 + .05 * max(0, math.sin((t - CARD) * 6 - j * 3.1))
                chip(im, (170, 465, 805)[j], 1575, q, c, WHITE, 64, (.6 + .4 * eb(e / .2, 1.8)) * p)
    cy = 1550 if w("o8", "FALSCHPARKER") - .06 <= t < ASKS or s0("o1") - .06 <= t < MOVE or TURN <= t < SHOW else 1400      # keep faces and the pointing hand free
    k = next((j for j in range(len(R.OFF) - 1, -1, -1) if t >= R.OFF[j] - .02), 0)
    col = SPEAK[R.SCENES[k]["who"]]
    for c in CAPS:
        if R.OFF[k] - .1 <= c["start"] <= t < min(c["end"], s1(R.SCENES[k]["key"]) + .12):
            act = max([j for j, x in enumerate(c["words"]) if t >= x["start"]] or [0])
            ws = [x["text"].upper() for x in c["words"]]
            tw = R.font(BLK, 86).getlength(" ".join(ws))
            f = R.font(BLK, int(92 * min(1, 830 / (tw * 92 / 86)) * (.88 + .12 * eb((t - c["start"]) / .12, 2))))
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


def rainfall(o, a, b, g):
    n = int((b - a) * film.SR)
    x = np.arange(n) / film.SR
    r = np.random.default_rng(12)
    F, q = np.fft.rfft(r.normal(size=n)), np.fft.rfftfreq(n, 1 / film.SR)
    y = np.fft.irfft(F / (1 + (700 / np.maximum(q, 1)) ** 2) / (1 + (q / 6500) ** 2), n)
    y = y / y.std() * .02 * (1 + .15 * np.sin(x * .9))
    for t in r.uniform(a, b - .03, int((b - a) * 26)):                 # single drops on the car roof
        k = np.arange(int(.018 * film.SR)) / film.SR
        i = int((t - a) * film.SR)
        d = np.sin(2 * np.pi * r.uniform(900, 2600) * k) * np.exp(-k / .003) * r.uniform(.01, .045)
        y[i:i + len(d)] += d[:n - i]
    add(o, a, y * g * np.minimum(1, np.minimum(x / .1, (b - a - x) / .1)))


def motor(o, a, b, g, f0, f1):
    """diesel: low saw with a wobble, rising from f0 to f1"""
    n = int((b - a) * film.SR)
    x = np.arange(n) / film.SR
    ph = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * np.minimum(1, x / max(.4, (b - a) * .8)) + 1.2 * np.sin(x * 9)) / film.SR
    y = sum(np.sin(ph * h) / h for h in range(1, 12)) * (1 + .35 * np.sin(ph * .5))
    add(o, a, np.tanh(y * .8) * g * np.minimum(1, np.minimum(x / .08, (b - a - x) / .08)))


def knock(o, t, g):
    """a small flat hand on glass"""
    x = np.arange(int(.12 * film.SR)) / film.SR
    r = np.random.default_rng(3).normal(size=len(x))
    add(o, t, (np.sin(2 * np.pi * 210 * x) * np.exp(-x / .025) + np.sin(2 * np.pi * 640 * x) * np.exp(-x / .012) * .5 + r * np.exp(-x / .004) * .25) * g)


def sound(s):
    o, sr = s.out, film.SR
    s.put("boom", .02, 1.)
    rainfall(o, 0, TOTAL, 1.)
    motor(o, 0, DRIVE, .03, 31, 31)
    for q in (.06, .2, .34, .5):                                       # he rattles at the locked door
        knock(o, ASKS + q, .5)
    s.put("whoosh", w("o8", "FALSCHPARKER") - .12, .7)
    s.put("boom", w("o8", "FALSCHPARKER") - .03, .9)
    s.put("boom", s0("o1") - .04, .5)
    s.put("boom", w("o1", "KEINER") + .04, 1.)                          # we see the child, nobody else does
    for q in (.12, .32):
        thump(o, w("o1", "KEINER") + q, .6)
    s.put("whoosh", w("c3", "gewunken") - .1, .6)
    s.put("boom", w("c3", "gewunken") - .03, .8)
    pulse(o, 0, MOVE)
    s.put("boom", MOVE, .9)
    ring(o, NEAR, WAKE - NEAR)
    s.put("whoosh", NEAR + .2, .25)                                    # she comes out from under the blanket
    s.rise(WAKE, .5, .5)
    s.put("boom", WAKE, .9)
    for q in (.05, .3, .55, .8):
        knock(o, WAKE + q, .55)
    motor(o, DRIVE, FREEZE, .085, 34, 58)
    sad(o, WAKE, FREEZE + .3)
    for i, f in enumerate((523.3, 659.3, 784.)):                       # she waves, very pleased with herself
        x = np.arange(int(.8 * sr)) / sr
        add(o, WAVE + .05 + .13 * i, sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (4 + h)) / h ** 1.6 for h in range(1, 6)) * np.minimum(1, x / .005) * .09)
    s.put("boom", FREEZE + .32, 1.)
    ring(o, FREEZE + .28, OUT - FREEZE - .28)
    motor(o, FREEZE, ASK, .02, 60, 66)
    s.put("whoosh", SEES - .05, .5)
    s.put("boom", SEES, .7)
    t = FREEZE + .38
    while t < OUT - .2:
        thump(o, t, .5)
        thump(o, t + .19, .32)
        t += .72
    for i, f in enumerate((1318.5, 1046.5)):                           # door bell of the pharmacy
        x = np.arange(int(1.1 * sr)) / sr
        add(o, OUT + .02 + .2 * i, (np.sin(2 * np.pi * f * x) + .4 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * 7) * .05)
    s.put("whoosh", w("m1", "AUTO") - .1, .7)
    s.put("boom", w("m1", "AUTO"), .7)
    s.put("whoosh", DROP, .4)
    thump(o, DROP + .22, .6)
    s.put("pop", DROP + .24, .5)
    s.put("boom", w("m2", "MIA") - .03, 1.)
    o[int(STILL * sr):int(RACE * sr)] *= .25
    ring(o, STILL, RACE - STILL)                                       # only her heart
    for q in (.12, .3, .72, .9):
        thump(o, STILL + q, .55)
    s.put("accel", RACE - .02, .8)
    s.put("screech", RACE, .5)
    s.put("boom", RACE, .8)
    motor(o, RACE, s0("s1") - .06, .06, 55, 90)
    pulse(o, RACE, CALM)
    for q in (.1, .28, .75, .93):
        thump(o, CALM + q, .4)
    beat(o, s0("s1") - .06, w("s1", "LAAAA") + .12, .13)               # loud in the cab, tinny on the platform
    beat(o, w("s1", "LAAAA") + .12, DEAF, .05, True)
    beat(o, s0("o7") - .04, SEE, .05, True)
    beat(o, DEAF, s0('o7') - .04, .16)
    beat(o, SEE, BRAKE, .13)
    motor(o, s0("s1") - .06, BRAKE, .05, 70, 80)
    for q in (.02, .14, .3, .42, .56, .68):
        knock(o, w("s1", "LAAAA") + .2 + q, .4)
    s.put("door", DOOR - .02, 1.)
    s.put("boom", DOOR, 1.)
    wind(o, DOOR, BRAKE)
    wind(o, DOOR, BRAKE)
    pulse(o, DOOR, BRAKE)
    for i in range(7):                                                 # the door bangs in the wind
        thump(o, DOOR + .3 + i * .27, .3)
    s.put("whoosh", ROAD, .8)
    s.put("boom", ROAD, .7)
    s.put("whoosh", KICK + .3, .7)
    s.put("boom", BOOT - .02, .6)
    for q, v in ((.0, .6), (.17, .4), (.34, .25)):                     # the welly bounces
        thump(o, BOOT + q, v)
        knock(o, BOOT + q, v * .7)
    s.put("boom", REACT, .8)
    s.put("whoosh", REACT - .04, .5)
    horn(o, SIDE + .1, .5, 392., .1)
    horn(o, SEE + .05, .45, 392., .06)
    s.put("boom", s0("o3") - .03, .7)
    horn(o, s0("o7") - .3, .4, 392., .07)
    s.put("boom", s0("o7") - .03, .8)
    s.put("whoosh", SLIP + .1, .7)
    s.put("boom", SLIP, .8)
    s.put("screech", BRAKE, 1.)
    s.put("boom", BRAKE, .9)
    thump(o, BRAKE + .42, .9)
    for i in range(8):
        thump(o, RUN + i * .21 / 1.05, .25)
    s.put("door", s0("m4") - .12, .6)
    s.put("boom", EMPTY, 1.)
    ring(o, EMPTY + .05, s0("c1") - EMPTY)
    t = EMPTY + .25
    while t < s0("c1") - .1:
        thump(o, t, .55)
        thump(o, t + .2, .35)
        t += .82
    s.put("whoosh", LOOK + .1, .16)                                    # the blanket rustles
    warm(o, MUM, s0("d2") - .05)
    s.put("boom", w("d2", "KEINER") - .03, .6)
    s.put("boom", w("m5", "WELCHE") - .03, .9)
    ring(o, TURN, CARD - TURN)
    s.put("boom", SHOW, 1.)
    for q in (.15, .35, .9, 1.1, 2.55, 2.75, 3.2):
        if TURN + q < CARD - .1:
            thump(o, TURN + q, .5)
    s.put("whoosh", w("p2", "GESEHEN") - .12, .6)
    s.put("boom", w("p2", "GESEHEN") - .03, 1.)
    s.put("boom", CARD, 1.)
    s.put("ping", CARD + .65, .4)
    for i in range(3):
        s.put("pop", CARD + 1.2 + .22 * i, .5)
    sad(o, CARD + .1, TOTAL + .5)                                      # her conscience
    for q in (.45, .64, 1.2, 1.39, 1.95, 2.14):
        thump(o, CARD + q, .5)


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
    out = R.ROOT / "haken-video.mp4"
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
