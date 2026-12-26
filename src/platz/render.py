"""Put captions, clock, heart monitor and sound on the 3D frames of build/platz/frames7 -> platz-video.mp4

python3 voices.py && python3 data.py, then four times: node shoot.mjs <0..3> 4 30 ../../build/platz/frames7, then python3 render.py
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
os.environ["VOICE_DIR"] = "platz"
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


FR = Path(os.environ.get("FRAMES", R.BUILD / "frames7"))
SPEAK = {"oma": (255, 176, 240), "dennis": (150, 240, 160), "medic": (255, 160, 150), "opa": (255, 206, 120), "fahrer": (120, 205, 255)}
RED, INK, WHITE = (214, 32, 44), (16, 14, 24), (255, 255, 255)
CAPS = R.build_caps()
NF = int(TOTAL * FPS)
MK = json.load(open(R.BUILD / "marks.json"))
FL, HOSP, HUSH, MOVE, ZIP, RACE, ZAP1, ZAP2 = (MK[k] for k in ("FL", "HOSP", "HUSH", "MOVE", "ZIP", "RACE", "ZAP1", "ZAP2"))
FLAT, DARK = FL, FL + 1.0                                             # no heartbeat, black ...
BACK = [HOSP - .6, HOSP + .1] + [HOSP + .8 + .7 * i for i in range(14)]      # ... and it comes back
END = s1("h2") + .22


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
    end = s0("g1")
    k = 1 + .08 * math.exp(-((t - 1.3) / .1) ** 2)
    if t > end - .16:
        k *= max(.05, (end - t) / .16)
    g = Image.new("RGBA", (1900, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.text((950, 200), "OMA BRAUCHT", font=R.font(BLK, int(230 * 1500 / R.font(BLK, 230).getlength("OMA BRAUCHT") * .95)), fill=WHITE, anchor="mm", stroke_width=28, stroke_fill=INK)
    d.rounded_rectangle([70, 385, 1830, 655], 44, fill=RED, outline=INK, width=20)
    d.text((950, 520), "DIE RETTUNGSGASSE!", font=R.font(BLK, int(200 * 1620 / R.font(BLK, 200).getlength("DIE RETTUNGSGASSE!"))), fill=(255, 222, 40), anchor="mm", stroke_width=9, stroke_fill=INK)
    g = g.rotate(2, Image.BICUBIC).resize((int(950 * k), int(380 * k)), Image.LANCZOS)
    im.paste(g, (int(525 - g.width / 2), int(290 - g.height / 2)), g)


def clock(im, t):
    """how long Opa's heart has been standing still"""
    v = np.interp(t, [s0("g1"), HUSH, s0("g6"), FL], [41, 115, 120, 155])
    late = t > HUSH
    b = 1 + .05 * max(0, math.sin(t * 9))
    chip(im, 540, 205, "OPA OHNE PULS", RED, WHITE, 46, 1)
    d = ImageDraw.Draw(im)
    q = f"{int(v) // 60}:{int(v) % 60:02d}"
    d.text((540, 328), q, font=R.font(BLK, int(150 * b)), fill=(255, 70, 60) if late else YEL, anchor="mm", stroke_width=14, stroke_fill=INK)


def ecg_y(t):
    y = 0.
    for b in BACK[:2]:
        x = t - b
        y += (1. * math.exp(-(x / .022) ** 2) - .35 * math.exp(-((x - .055) / .02) ** 2) + .16 * math.exp(-((x - .22) / .05) ** 2) + .1 * math.exp(-((x + .12) / .03) ** 2))
    return y


def monitor(t):
    im = Image.new("RGB", (W, H), (3, 9, 9))
    d = ImageDraw.Draw(im)
    dark = DARK <= t < BACK[0] - .06
    if dark:
        return Image.new("RGB", (W, H), (0, 0, 0))
    back = t >= DARK
    if not back:
        for x in range(0, W, 90):
            d.line([(x, 0), (x, H)], fill=(8, 26, 24), width=2)
        for y in range(15, H, 90):
            d.line([(0, y), (W, y)], fill=(8, 26, 24), width=2)
    red = FLAT <= t < DARK
    col = (255, 60, 60) if red else (70, 255, 160)
    t0 = max(t - 2.2, BACK[0] - .5 if back else t - 2.2)
    n = np.linspace(t0, t, 700)
    P = [(860 - (t - q) * 390, 1010 - 330 * ecg_y(q)) for q in n]
    g = Image.new("RGB", (W // 2, H // 2))
    ImageDraw.Draw(g).line([(x / 2, y / 2) for x, y in P], fill=col, width=9, joint="curve")
    im = ImageChops.add(im, g.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR))
    d = ImageDraw.Draw(im)
    d.line(P, fill=col, width=11, joint="curve")
    d.ellipse([P[-1][0] - 15, P[-1][1] - 15, P[-1][0] + 15, P[-1][1] + 15], fill=WHITE)
    if not back:
        hr = 0
        if not red or int(t * 7) % 2 == 0:
            d.text((540, 470), str(hr), font=R.font(BLK, 300), fill=col, anchor="mm")
        d.text((540, 280), "HERZSCHLAG", font=R.font(BLK, 62), fill=col, anchor="mm")
    return im


def grade(im, t):
    """from the moment he understands: cold and pale; the rescue in full colour; after the first heartbeat: warm"""
    if t >= HOSP:
        x = np.arange(256) / 255
        im = im.point([int(v * 255) for c in (np.clip(x * b, 0, 1) for b in (1., .95, .86)) for v in c])
        a = min(1, (t - HOSP) / .35)
        return ImageChops.multiply(im, Image.new("RGB", (W, H), (int(255 * a),) * 3)) if a < 1 else im
    k = float(np.interp(t, [HUSH - .2, HUSH + .4, MOVE, s0("g6"), s0("m3") - .1, s0("m3") + .3], [0, 1, 1, 0, 0, .8]))
    if k < .01:
        return im
    im = Image.blend(im, im.convert("L").convert("RGB"), .42 * k)
    x = np.arange(256) / 255
    f = [np.clip(x * (1 - k * a * (1 - x ** 2.)), 0, 1) for a in (.4, .33, .18)]
    return im.point([int(v * 255) for c in f for v in c])


def finish(i):
    t = i / FPS
    if FL <= t < HOSP:
        return monitor(t).tobytes()
    im = Image.open(FR / f"{i:05d}.jpg").convert("RGB")
    b = im.resize((W // 8, H // 8), Image.BOX).point(lambda v: max(0, v - 195) * 3).filter(ImageFilter.GaussianBlur(6))
    im = ImageChops.screen(im, b.point(lambda v: int(v * .28)).resize((W, H), Image.BILINEAR))
    im = ImageChops.multiply(grade(im, t), vig())
    for z in (ZAP1, ZAP2):                                             # one white flash per shock
        a = t - z
        if -.01 <= a < .2:
            im = Image.blend(im, Image.new("RGB", (W, H), (226, 242, 255)), .82 * (1 - max(0, a) / .2) ** 1.5)
    phone = w("d1", "Guckt") - .08 <= t < s0("g3") - .04                # there the phone fills the picture
    if t < s0("g1"):
        title(im, t)
    elif (t < s1("d2") + .1 and not phone) or s0("g6") - .1 <= t < s0("g7") - .1 or s0("m4") - .1 <= t < FL:
        clock(im, t)
    if t >= END:                                                       # one glance is enough to read it, one word to answer it
        a = t - END
        k = .6 + .4 * eb(a / .2, 1.8)
        chip(im, 500, 205, "VERZEIHST DU", YEL, INK, 92, k, tilt=-1.5)
        chip(im, 500, 350, "OMA?", YEL, INK, 122, k, tilt=-1.5)
        for x, q, c, d0 in ((330, "JA", (30, 170, 84), .4), (670, "NEIN", RED, .62)):
            if a >= d0:
                p = 1 + .06 * max(0, math.sin((a - d0) * 7 - (0 if q == "JA" else math.pi)))
                chip(im, x, 1490, q, c, WHITE, 104, (.6 + .4 * eb((a - d0) / .2, 1.8)) * p)
    cy = 1530 if phone else 1400
    k = next((j for j in range(len(R.OFF) - 1, -1, -1) if t >= R.OFF[j] - .02), 0)
    col = SPEAK[R.SCENES[k]["who"]]
    for c in CAPS:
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
    martin(o, 0, HUSH)
    alarm(o, 0, s0("a1"), .1)
    pulse(o, 0, s0("d1") - .15)
    for t in (s1("m1"), s0("g1") - .05, s0("g2") - .06):
        s.put("boom", t, .45)
    for t in (s1("a1") - .35, s1("a1") + .05):
        horn(o, t, .42, 233, .14)
    s.put("door", s1("g2") + .05, .5)
    s.rise(s0("d1") - .1, .35, 1.2)
    play(o, s0("d1") - .1, s0("g3") - .05)                             # he is having fun
    s.put("pop", w("d1", "Guckt") - .05, .5)
    for t in (0, .2, .4):                                              # she knocks at the window
        clack(o, s0("g3") - .02 + t, .35)
    pulse(o, s0("g3"), HUSH)
    s.rise(HUSH, .45, 2.2)
    o *= np.interp(n, [HUSH - .12, HUSH + .05], [1, 0])[:, None].astype(np.float32)      # the laughter is over
    s.put("boom", HUSH, 1.)
    wind(o, HUSH, MOVE)
    t = HUSH + .5
    while t < MOVE - .1:
        thump(o, t, .3)
        thump(o, t + .2, .19)
        t += .92
    ring(o, HUSH + .1, 1.3)
    sad(o, s0("g4") - .1, MOVE + .1)
    s.put("accel", MOVE, .4)
    s.put("screech", MOVE + .05, .1)
    s.rise(s0("g6"), .4, 1.)
    s.put("boom", s0("g6"), 1.)
    epic(o, s0("g6"), s0("m3") - .05)                                   # goose bumps
    pulse(o, s0("g6"), s0("m3") - .05)
    martin(o, ZIP, s0("m3") + .1, True)
    for i in range(4):
        s.put("whoosh", ZIP + .05 + .17 * i, .35)
    s.put("whoosh", RACE + .75, .9)
    s.put("boom", RACE + .1, .7)
    o *= np.interp(n, [s0("g6") - .02, s0("g6") + .03, s1("g6") - .1, s1("g6") + .15], [1, .4, .4, 1])[:, None].astype(np.float32)   # her shout must cut through
    alarm(o, s0("m3") - .05, ZAP2 - .1, .035)
    s.put("boom", s0("m3") - .06, .5)
    for z, a, g in ((ZAP1, s0("m3"), 1.), (ZAP2, s0("m4"), 1.25)):
        charge(o, a - .25, z - .03)
        zap(o, z, g)
        s.put("boom", z, g)
    sad(o, s0("m2") - .1, s0("m4") - .1)
    t = s0("m4") - .1
    while t < ZAP2 - .3:                                               # his last chance: the pulse races
        thump(o, t, .42)
        t += .3
    beep(o, FLAT, DARK - FLAT, .17)
    for i, b in enumerate(BACK):
        if b < TOTAL - .2:
            beep(o, b, .1, .2 if i < 3 else .045)
    warm(o, HOSP - .1, s0("g8") + 1.0)
    s.put("boom", s0("h2") - .02, .9)
    s.put("ping", END, .5)
    pluck(o, END + .02, 233.1, .2)
    for q in (.4, .62):
        s.put("pop", END + q, .55)
    play(o, END + .7, TOTAL)                                           # still cheeky when the film cuts back to the start


def charge(o, a, b):
    """defibrillator loads: a whine that climbs, then two beeps"""
    n = b - a
    x = np.arange(int(n * film.SR)) / film.SR
    f = 320 * (7.5 ** (x / n))
    ph = 2 * np.pi * np.cumsum(f) / film.SR
    add(o, a, (np.sin(ph) + .35 * np.sin(2 * ph)) * np.minimum(1, np.minimum(x / .1, (n - x) / .02)) * (.02 + .045 * x / n))
    for q in (.42, .28):
        beep(o, b - q, .08, .08)


def zap(o, t, g):
    """electric crack, mains hum, body falls back on the stretcher"""
    r = np.random.default_rng(5)
    x = np.arange(int(.42 * film.SR)) / film.SR
    c = r.uniform(-1, 1, len(x)) * (np.exp(-x / .03) + .4 * (r.uniform(0, 1, len(x) // 240 + 1).repeat(240)[:len(x)] > .55) * np.exp(-x / .13))
    h = np.sign(np.sin(2 * np.pi * 100 * x)) * np.exp(-x / .12) * .5
    add(o, t, (c + h) * .5 * g)
    thump(o, t + .3, .9 * g)
    thump(o, t + .36, .5 * g)


def alarm(o, a, b, g):
    """heart monitor: no pulse"""
    t = a
    while t < b - .1:
        beep(o, t, .12, g)
        beep(o, t + .17, .12, g)
        t += .52


def clack(o, t, g):
    x = np.arange(int(.12 * film.SR)) / film.SR
    add(o, t, (np.sin(2 * np.pi * 1450 * x) + .7 * np.sin(2 * np.pi * 2310 * x) + .8 * np.sin(2 * np.pi * 310 * x)) * np.exp(-x / .018) * np.minimum(1, x / .001) * g)


def epic(o, a, b):
    """the lane opens: broad rising strings"""
    ch = [(146.8, 220., 293.7, 73.4), (174.6, 261.6, 349.2, 87.3), (196., 293.7, 392., 98.), (220., 329.6, 440., 110.)]
    n = (b - a) / 4
    for i, c in enumerate(ch):
        d = n + (.35 if i < 3 else 0)
        x = np.arange(int(d * film.SR)) / film.SR
        e = np.minimum(1, np.minimum(x / .12, (d - x) / (.35 if i < 3 else .08)))
        for j, f in enumerate(c):
            y = saw(f, x, 10, .004) * e * .05 * (.8 + .15 * i)
            add(o, a + i * n, np.stack([y * (1 + .3 * (j % 2)), y * (1.3 - .3 * (j % 2))], 1))
        for q in range(2):
            thump(o, a + i * n + q * n / 2, .4)


def beep(o, t, d, g):
    x = np.arange(int(d * film.SR)) / film.SR
    add(o, t, np.sin(2 * np.pi * 988 * x) * np.minimum(1, np.minimum(x / .004, (d - x) / .01)) * g)


def martin(o, a, b, near=False):
    """German ambulance horn a' - d'', gets closer and stays behind us"""
    x = np.arange(int((b - a) * film.SR)) / film.SR
    f = np.where((x / .62).astype(int) % 2, 585., 440.)
    ph = 2 * np.pi * np.cumsum(f) / film.SR
    y = sum(np.sin(ph * h) / h ** 1.2 for h in range(1, 7))
    T, G = zip((0, .07), (s1("m1"), .07), (s1("m1") + .05, .12), (s0("g1") - .1, .12), (s0("g1"), .035), (s1("g2") + .1, .035), (s1("g2") + .15, .14), (s0("d1") - .15, .14), (s0("d1"), .03), (b, .045)) if not near else zip((a, .06), (RACE, .08), (RACE + .8, .19), (RACE + 1.1, .1), (b - .15, .05), (b, 0))
    g = np.interp(x + a, T, G)
    add(o, a, y * g)


def pluck(o, t, f, g):
    x = np.arange(int(.5 * film.SR)) / film.SR
    add(o, t, sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (7 + 4 * h)) / h for h in range(1, 7)) * np.minimum(1, x / .003) * g)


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
    out = R.ROOT / "platz-video.mp4"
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
