"""Put captions, chips, flash and sound on the 3D frames of build/herz/frames -> herz-video.mp4

python3 voices.py && python3 data.py, then four times: node shoot.mjs <0..3> 4 30 ../../build/herz/frames, then python3 render.py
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
os.environ["VOICE_DIR"] = "herz"
os.environ["VOICE_GAIN"] = '{}'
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
SPEAK = {"oma": (255, 176, 240), "gabi": (255, 214, 92), "finn": (150, 240, 160), "dennis": (255, 160, 80), "polizist": (120, 205, 255), "aerztin": (120, 240, 215)}
RED, INK, WHITE = (214, 32, 44), (16, 14, 24), (255, 255, 255)
CAPS = R.build_caps()
NF = int(TOTAL * FPS)
MK = json.load(open(R.BUILD / "marks.json"))
for _k in "COLD WIDE GA ST FACE GO DE HANDY TAIL POL P1 O3 P2 BOX FIT RIDE O5 SIDE F2 DOOR BRK GRAB MHH REIN HALL TAKE SHUT LATE HE A1 A2 TURN D2 O8 F3 KIPP SHAME END ASK NAH RUECK ZURUECK".split():
    globals()[_k] = MK[_k]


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
    """hook: the question of the whole film, complete from the very first frame (cover picture)"""
    if COLD <= t < WIDE:
        chip(im, 505, 300, "8 MINUTEN VORHER", INK, WHITE, 96, .6 + .4 * eb(min(1, (t - COLD) / .15), 1.8))
        return
    end = COLD if t < COLD else GA + .1
    if t > end:
        return
    A, B = ("DA IST EIN ECHTES", "HERZ DRIN!") if t < COLD else ("DARF SIE IN DIE", "RETTUNGSGASSE?")
    k = 1 if t < end - .1 else max(.05, (end - t) / .1)
    g = Image.new("RGBA", (1900, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    fit = lambda q, w0: R.font(BLK, int(170 * w0 / R.font(BLK, 170).getlength(q)))
    d.text((950, 200), A, font=fit(A, 1300), fill=WHITE, anchor="mm", stroke_width=28, stroke_fill=INK)
    d.rounded_rectangle([190, 330, 1710, 670], 44, fill=RED, outline=INK, width=20)
    d.text((950, 502), B, font=fit(B, 1330), fill=WHITE, anchor="mm", stroke_width=9, stroke_fill=INK)
    g = g.rotate(2, Image.BICUBIC).resize((int(950 * k), int(380 * k)), Image.LANCZOS)
    im.paste(g, (int(510 - g.width / 2), int(300 - g.height / 2)), g)


def grade(im, t):
    """while they wait in the hospital the colours are gone, with the good news they come back"""
    k = float(np.interp(t, [TAKE, SHUT, A1, A1 + .4], [0, .6, .6, 0]))
    if RUECK <= t < ZURUECK or KIPP <= t < SHAME:
        k = .6                                                          # the memory
    if k < .01:
        return im
    im = Image.blend(im, im.convert("L").convert("RGB"), .5 * k)
    x = np.arange(256) / 255
    f = [np.clip(x * (1 - k * a * (1 - x ** 2.)), 0, 1) for a in (.34, .27, .15)]
    return im.point([int(v * 255) for c in f for v in c])


def blue(im, t):
    """the blue light of the police pulses over the picture"""
    if not (t < COLD or POL - .7 < t < BOX or RIDE < t < F2 or DOOR < t < HALL):
        return im
    y, x = np.mgrid[0:H // 8, 0:W // 8] / (W / 8)
    p = t * 2.1 % 1
    g = (np.exp(-((x - 2.4 * p + .7) / .3) ** 2) + .35 * (p < .12)) * .2 * min(1, (t - POL + .7) / .3)
    g = Image.fromarray((np.stack([g * .12, g * .4, g], 2).clip(0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    return ImageChops.screen(im, g)


PUNCH = [("o1", "RETTUNGS"), ("g1", "VERBOTEN"), ("o2", "STIRBT"), ("d1", "DIE"), ("d1", "AUCH"), ("p1", "AUS"), ("o3", "HERZ"), ("p2", "ALLE"), ("p3", "HINTERHER"), ("o5", "PLATZ"), ("o5", "GELERNT"), ("f2", "RICHTIGE"), ("p0", "HERZ"), ("p4", "HERZ"), ("a1", "SCHLÄGT"), ("d2", "MEINE"), ("f3", "RÜBER"), ("r1", "RÜBER")]
FLASH = [(COLD, .8), (RUECK, .7), (ZURUECK, .5), (KIPP, .7), (SHAME, .5), (BRK, .35), (GRAB, .5)]


def lens(im, t):
    """the picture jumps closer on the shouted words and sinks back; short white flash on the blows"""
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


CLOCK = [(11, GA + .1), (10, POL), (9, BOX), (8, RIDE), (6, F2), (3, DOOR), (1, MHH)]


def clock(im, t):
    """how long the heart lasts"""
    if not GA + .1 <= t < SHUT + .05:
        return
    n, a = [(q, x) for q, x in CLOCK if t >= x][-1]                    # whole minutes: nobody counts a heart in seconds
    b, hot = t - a, n < 5
    g = Image.new("RGBA", (1200, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.rounded_rectangle([20, 20, 1180, 500], 56, fill=(16, 14, 24), outline=RED, width=16)
    d.rounded_rectangle([20, 20, 1180, 150], 56, fill=RED)
    d.rectangle([20, 100, 1180, 150], fill=RED)
    d.text((600, 90), "DAS HERZ HÄLT NOCH", font=R.font(BLK, 84), fill=WHITE, anchor="mm")
    d.text((600, 325), f"{n} MINUTE" + "N" * (n > 1), font=R.font(BLK, 168), fill=(255, 92, 70) if hot and b % .6 < .3 else WHITE, anchor="mm")
    k = (.6 + .4 * eb(min(1, b / .2), 1.8)) * .42 * (1.12 if t >= MHH else 1)
    g = g.resize((int(1200 * k), int(520 * k)), Image.LANCZOS)
    im.paste(g, (int(505 - g.width / 2), int(235 - g.height / 2)), g)


def memory(t):
    """second look back: Gabi pushes in, the van tips over (frames of episode 12, build/reinlassen/frames)"""
    if not KIPP <= t < SHAME:
        return None
    m, a = json.load(open(R.BUILD.parent / "reinlassen" / "marks.json")), t - KIPP
    q = m["GO"] - .1 + a if a < .55 else m["TIP"] + .5 + (a - .55) * 1.5
    return R.BUILD.parent / "reinlassen" / "frames" / f"{round(q * 30):05d}.jpg"


def finish(i):
    t = i / FPS
    im = blue(look(Image.open(memory(t) or FR / f"{i:05d}.jpg").convert("RGB")), t)
    b = im.resize((W // 8, H // 8), Image.BOX).point(lambda v: max(0, v - 205) * 3).filter(ImageFilter.GaussianBlur(6))
    im = ImageChops.screen(im, b.point(lambda v: int(v * .32)).resize((W, H), Image.BILINEAR))
    im = ImageChops.multiply(grade(lens(im, t), t), vig())
    title(im, t)
    clock(im, t)
    a = t - ASK
    if a > 0:
        chip(im, 505, 1430, "WER IST SCHULD?", RED, WHITE, 92, .6 + .4 * eb(min(1, a / .2), 1.8))
        chip(im, 285, 1590, "OMA", (150, 60, 170), WHITE, 108, .6 + .4 * eb(min(1, max(0, a - .35) / .2), 1.8))
        chip(im, 675, 1590, "DENNIS", (222, 132, 20), WHITE, 108, .6 + .4 * eb(min(1, max(0, a - .5) / .2), 1.8))
    if TAIL + .05 <= t < P1:
        chip(im, 505, 500, "ER WEISS ES NOCH NICHT", INK, WHITE, 62, .6 + .4 * eb(min(1, (t - TAIL - .05) / .2), 1.8))
    if LATE <= t < HE:
        chip(im, 505, 420, "5 STUNDEN SPÄTER", INK, WHITE, 92, .6 + .4 * eb(min(1, max(0, t - LATE + .05) / .2), 1.8))
    cy = 1400
    k = next((j for j in range(len(R.OFF) - 1, -1, -1) if t >= R.OFF[j] - .02), 0)
    cy = 1570 if R.SCENES[k]["key"] in ("p0", "p4") else cy          # the word on the box stays readable
    col = SPEAK[R.SCENES[k]["who"]]
    for c in CAPS:
        if R.OFF[k] - .1 <= c["start"] <= t < min(c["end"], s1(R.SCENES[k]["key"]) + .12) and not (R.SCENES[k]["key"] == "p4" and t >= MHH):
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


def crash(o, t):
    """bumper on bumper: dull blow, tearing plastic, a few splinters"""
    r = np.random.default_rng(21)
    x = np.arange(int(.9 * film.SR)) / film.SR
    n = r.normal(size=len(x))
    low = np.convolve(n, np.ones(60) / 60, "same") * 7
    y = np.sin(2 * np.pi * (62 * x + 5 * (1 - np.exp(-x / .03)))) * np.exp(-x / .12) * 1.1 + low * np.exp(-x / .07) * .8 + n * np.exp(-x / .09) * .6
    for f in (317, 523, 811, 1240):
        y += np.sin(2 * np.pi * f * x) * np.exp(-x / .14) * .3
    add(o, t, np.tanh(y * 1.4) * .75)
    for i in range(16):
        k = np.arange(int(.09 * film.SR)) / film.SR
        add(o, t + .12 + r.uniform(0, .6), np.sin(2 * np.pi * r.uniform(2600, 6400) * k) * np.exp(-k / .016) * r.uniform(.05, .14))


def drop(o, t, g, f=900):
    """a heavy drop on wet paper"""
    x = np.arange(int(.12 * film.SR)) / film.SR
    add(o, t, np.sin(2 * np.pi * (f * x + 2600 * x * x)) * np.exp(-x / .02) * np.minimum(1, x / .002) * g)


def scratch(o, a, b, g):
    """the nib on the paper"""
    n = int((b - a) * film.SR)
    x = np.arange(n) / film.SR
    F, q = np.fft.rfft(np.random.default_rng(2).normal(size=n)), np.fft.rfftfreq(n, 1 / film.SR)
    y = np.fft.irfft(F * np.exp(-((q - 3600) / 1500) ** 2), n)
    add(o, a, y / y.std() * g * np.clip(np.sin(x * 47) + .5 * np.sin(x * 31), 0, 1) * np.minimum(1, np.minimum(x / .02, (b - a - x) / .04)))


def light(o, a, b):
    """small plucked tune: she is sure that she does the right thing"""
    for i in range(int((b - a) / .21)):
        f = (392., 493.9, 587.3, 493.9, 440., 523.3, 659.3, 523.3)[i % 8]
        x = np.arange(int(.5 * film.SR)) / film.SR
        add(o, a + i * .21, sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (7 + 3 * h)) / h for h in range(1, 5)) * np.minimum(1, x / .003) * .07)
        if i % 4 == 0:
            add(o, a + i * .21, np.sin(2 * np.pi * f / 4 * x) * np.exp(-x / .15) * .12)


def bang(s, t, g=.9):
    s.put("whoosh", t - .1, .5 * g)
    s.put("boom", t, g)


def race(o, a, b):
    """the clock of the race: ticking and a low string pulse, both faster and higher until b"""
    t, k = a, 0
    while t < b:
        p = (t - a) / (b - a)
        tick(o, t, .22 + .2 * p)
        x = np.arange(int(.22 * film.SR)) / film.SR
        root = 73.42 * 2 ** (int(p * 6) / 12)
        add(o, t, saw(root, x, 7 + int(6 * p)) * np.exp(-x / .07) * np.minimum(1, x / .004) * (1. if k % 4 == 0 else .55) * (.13 + .13 * p))
        if k % 4 == 0:
            thump(o, t, .3 + .25 * p)
        t += .26 - .13 * p
        k += 1


def beep(o, t, f=1900, d=.14, g=.12):
    x = np.arange(int(d * film.SR)) / film.SR
    add(o, t, np.sin(2 * np.pi * f * x) * np.minimum(1, np.minimum(x, d - x) / .005) * g)


def quiet(o, t):
    """nothing that started before t may run on"""
    i = int(t * film.SR)
    n = int(.12 * film.SR)
    o[i:i + n] *= np.linspace(1, 0, n)[:, None]
    o[i + n:] = 0


def tyres(o, a, b, g):
    """blocked wheels: two sliding squeals with a rough edge, sinking while the car gets slower"""
    n = int((b - a) * film.SR)
    x = np.arange(n) / film.SR
    r = np.random.default_rng(2).normal(size=n)
    f = np.interp(x / (b - a), [0, .7, 1], [1180, 860, 520]) * (1 + .012 * np.sin(x * 47) + .01 * np.cumsum(r) / np.sqrt(n))
    ph = 2 * np.pi * np.cumsum(f) / film.SR
    y = np.sin(ph) + .7 * np.sin(ph * 1.34 + 1) + .3 * np.sin(ph * 2.02)
    add(o, a, y * (.75 + .25 * np.convolve(r, np.ones(400) / 400, "same") * 14) * g * np.minimum(1, np.minimum(x / .05, (b - a - x) / .06)))


def scrape(o, a, b, g):
    """sheet metal along the guard rail"""
    n = int((b - a) * film.SR)
    x = np.arange(n) / film.SR
    r = np.random.default_rng(9)
    F, q = np.fft.rfft(r.normal(size=n)), np.fft.rfftfreq(n, 1 / film.SR)
    y = np.fft.irfft(F * sum(np.exp(-((q - c) / d) ** 2) for c, d in ((900, 220), (2300, 260), (3900, 500))), n)
    k = np.abs(np.sin(2 * np.pi * 8 * x)) ** .4                       # the posts go by
    add(o, a, y / y.std() * g * (.5 + .5 * k) * np.minimum(1, np.minimum(x / .02, (b - a - x) / .1)))


def heart(o, t, g):
    thump(o, t, g)
    thump(o, t + .19, g * .7)


def scratch_off(o, t):
    """the needle slides off the record"""
    n = int(.42 * film.SR)
    x = np.arange(n) / film.SR
    r = np.random.default_rng(7).normal(size=n)
    F, q = np.fft.rfft(r), np.fft.rfftfreq(n, 1 / film.SR)
    y = np.fft.irfft(F * np.exp(-((q - 2400) / 1500) ** 2), n)
    f = 500 + 1500 * np.abs(np.sin(x * 15))
    add(o, t, (y / y.std() * .09 + np.sin(2 * np.pi * np.cumsum(f) / film.SR) * .07) * np.minimum(1, np.minimum(x / .01, (.42 - x) / .12)))


def hush(o, a, b, g=1.):
    """crickets while the coat does not answer"""
    t = a
    while t < b - .1:
        for j in range(3):
            beep(o, t + j * .045, 4300, .03, .035 * g)
        t += .33


def ringtone(o, t):
    for j in range(2):
        for i, f in enumerate((880, 1108.7, 1318.5)):
            beep(o, t + j * .42 + i * .09, f, .12, .08)


def low(o, a, b, g=1.):
    """a dark held string under the suspicion"""
    x = np.arange(int((b - a) * film.SR)) / film.SR
    y = sum(saw(f, x, 6, .003) for f in (73.4, 110., 116.5)) * (.75 + .25 * np.sin(x * 2.2))
    add(o, a, y * .045 * g * np.minimum(1, np.minimum(x / .3, (b - a - x) / .12)))


def lane(o, a, b, g):
    """tyres and air at steady speed"""
    n = int((b - a) * film.SR)
    x = np.arange(n) / film.SR
    F, q = np.fft.rfft(np.random.default_rng(6).normal(size=n)), np.fft.rfftfreq(n, 1 / film.SR)
    y = np.fft.irfft(F / (1 + (90 / np.maximum(q, 1)) ** 2) / (1 + (q / 520) ** 2), n)
    add(o, a, y / y.std() * g * np.minimum(1, np.minimum(x / .05, (b - a - x) / .05)))


def bike(o, a, b, g, f0, f1):
    """four-stroke twin, higher than the car"""
    motor(o, a, b, g, f0, f1)
    motor(o, a, b, g * .5, f0 * 2.02, f1 * 2.02)


def sound(s):
    o, sr = s.out, film.SR
    s.put("screech", .0, .7)                                           # cold open: the box falls, then everything stops
    s.put("boom", .0, .9)
    siren(o, 0, COLD - .3, .05)
    for q in (.35, .75):
        heart(o, q, .7)
    s.rise(COLD - .02, .8, 1.)
    knock(o, COLD - .24, .5)
    scratch_off(o, COLD - .2)
    s.put("whoosh", COLD - .03, .6)
    s.put("boom", COLD + .02, .5)
    motor(o, COLD, GO, .03, 58, 62)
    race(o, COLD + .1, POL)
    for k, p in (("o1", "RETTUNGS"), ("g1", "VERBOTEN"), ("o2", "STIRBT"), ("d1", "AUCH")):
        bang(s, w(k, p) - .02, .34)
    for q in (WIDE, ST, FACE, DE, HANDY, TAIL, O3, P2, FIT, SIDE):
        s.put("whoosh", q - .06, .2)
    s.put("boom", GO, .8)
    s.put("screech", GO + .02, .6)
    STOP_ = POL + .6
    motor(o, GO, STOP_, .08, 66, 120)
    lane(o, GO, STOP_, .03)
    for q, d, f, g in ((GO + .25, .35, 415, .07), (GO + .7, .5, 330, .07), (DE - .15, .3, 415, .05), (POL - .75, .45, 370, .05)):
        horn(o, q, d, f, g)
    siren(o, POL - .9, POL + .85, .06)
    bike(o, POL - .6, POL + .6, .06, 90, 60)
    s.put("screech", POL + .35, .7)
    tyres(o, POL + .3, POL + .95, .05)
    s.put("boom", POL + .85, .8)
    bang(s, w("p1", "AUS") - .02, .5)
    low(o, P1, BOX, 1.5)
    for q in np.arange(P1, BOX, .5):
        tick(o, q, .28)
    bang(s, w("o3", "HERZ") - .02, .4)
    s.put("whoosh", BOX, .5)
    s.put("boom", BOX + .3, .9)
    heart(o, BOX + .32, .6)
    race(o, FIT, RIDE)
    bang(s, w("p3", "HINTER") - .02, .5)
    s.rise(RIDE + .02, .5, 1.)
    s.put("boom", RIDE, .9)
    s.put("screech", RIDE + .02, .5)
    siren(o, RIDE, F2, .05)
    bike(o, RIDE, F2, .05, 70, 165)
    motor(o, RIDE, F2, .07, 66, 125)
    lane(o, RIDE, F2, .045)
    race(o, RIDE, F2)
    bang(s, w("o5", "PLATZ") - .02, .5)
    bang(s, w("o5", "GELERNT") - .02, .3)
    hush(o, F2 + .1, DOOR - .1, .6)
    s.put("pop", w("f2", "RICHTIGE"), .4)
    siren(o, DOOR, BRK + .2, .05)
    bike(o, DOOR, BRK, .08, 160, 172)
    for q, x in CLOCK[1:]:
        s.put("pop", x + .03, .3)
    s.put("whoosh", DOOR - .05, .7)
    s.put("boom", DOOR + .25, .9)
    bang(s, w("p4", "HERZ") - .02, .6)
    s.put("screech", BRK, .9)
    tyres(o, BRK, GRAB + .1, .08)
    knock(o, GRAB, .9)
    s.put("boom", GRAB, 1.)
    heart(o, GRAB + .3, .8)
    s.rise(MHH, .5, 1.)
    s.put("boom", MHH, .8)
    siren(o, MHH, REIN + .5, .05)
    bike(o, MHH, MHH + 1.0, .06, 150, 70)
    motor(o, MHH, MHH + 1.2, .07, 110, 60)
    tyres(o, MHH + .4, MHH + 1.05, .05)
    s.put("screech", MHH + .45, .5)
    s.put("whoosh", REIN - .05, .5)
    for q in np.arange(REIN, HALL, .21):
        thump(o, q, .22)
    s.put("whoosh", HALL - .06, .7)
    race(o, HALL, TAKE + .5)
    for q in np.arange(HALL, TAKE + .2, .21):
        thump(o, q, .22)                                               # running feet
    for i in range(5):
        beep(o, HALL + i * .5, 1500, .09, .09)
    s.put("whoosh", TAKE + .1, .6)
    s.put("whoosh", SHUT - .45, .5)
    quiet(o, SHUT - .02)
    s.put("boom", SHUT, .55)
    ring(o, SHUT, .8)
    s.put("boom", HE, .5)
    for q in np.arange(LATE, A1, .5):
        tick(o, q, .3)
    low(o, LATE, A1, 1.2)
    for q in (LATE + .1, LATE + .6, LATE + 1.1):                       # the monitor behind the door, then it stays on one tone
        beep(o, q, 1050, .1, .09)
    beep(o, HE + .55, 1050, A1 + .1 - HE - .55, .07)
    quiet(o, A1 + .12)
    heart(o, A1 + .3, .5)
    for i in range(3):
        beep(o, w("a1", "SCHLÄGT") + i * .62, 1050, .1, .08)
    warm(o, w("a1", "SCHLÄGT"), TURN + .3)
    s.put("boom", w("a2", "MAMA"), .4)
    quiet(o, TURN)
    s.put("whoosh", TURN + .02, .25)
    for q in [*np.arange(TURN + .1, O8, .82), *np.arange(SHAME, TOTAL - .3, .62)]:
        heart(o, q, .6)
    s.put("boom", w("d2", "MEINE"), .7)
    low(o, D2, O8, .9)
    s.put("boom", O8, .35)
    sad(o, O8 - .1, SHAME + .1)
    s.put("whoosh", RUECK - .05, .4)
    s.put("boom", RUECK, .5)
    s.put("whoosh", ZURUECK - .05, .3)
    s.put("whoosh", KIPP - .05, .4)
    s.put("screech", KIPP, .45)
    crash(o, KIPP + .95)
    quiet(o, SHAME + .15)
    s.put("boom", SHAME + .16, .45)
    sad(o, SHAME + .16, TOTAL)
    s.put("boom", ASK, .7)
    s.put("pop", ASK + .35, .5)
    s.put("pop", ASK + .5, .5)


def slide(o, a, b):
    """the box slides over the asphalt and gets slower"""
    n = int((b - a) * film.SR)
    x = np.arange(n) / film.SR
    p = x / (b - a)
    F, q = np.fft.rfft(np.random.default_rng(8).normal(size=n)), np.fft.rfftfreq(n, 1 / film.SR)
    y = np.fft.irfft(F * np.exp(-((q - 420) / 260) ** 2), n)
    add(o, a, y / y.std() * .06 * (1 - p) ** .8 * np.minimum(1, x / .03))


def siren(o, a, b, g):
    """German two-tone horn"""
    t, k = a, 0
    while t < b - .05:
        d = min(.42, b - t)
        x = np.arange(int(d * film.SR)) / film.SR
        f = (440, 587.3)[k % 2]
        add(o, t, sum(np.sin(2 * np.pi * f * h * x) / h for h in range(1, 7)) * np.minimum(1, np.minimum(x, d - x) / .012) * g * .6)
        t += d
        k += 1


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


def remix():
    """like film.mix, but with one fixed gain: the automatic levelling there pumps up the quiet moment with the rain"""
    b = R.BUILD
    f = ("[0:a]asplit[v][k];[1:a]volume=" + os.environ["MUSIC"] + "[s];[s][k]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=260[d];"
         "[v][d]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.9:level=0:attack=2:release=60")
    q = ["ffmpeg", "-y", "-hide_banner", "-i", str(b / "voice.wav"), "-i", str(b / "sfx.wav"), "-filter_complex"]
    g = 0.
    for _ in range(4):                                                  # the limiter eats a little, so approach -14 step by step
        p = subprocess.run(q + [f"{f},volume={g:.2f}dB,alimiter=limit=0.79:level=0:attack=2:release=60,ebur128", "-f", "null", "-"], capture_output=True, text=True, check=True)
        g += -14 - float(p.stderr.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0])
    print("gain", round(g, 1))
    subprocess.run(q + [f"{f},volume={g:.2f}dB,alimiter=limit=0.79:level=0:attack=2:release=60", "-ar", str(film.SR), str(b / "mix.wav")], capture_output=True, check=True)


def main():
    tr = film.Track()
    sound(tr)
    film.mix(tr.out[:int(TOTAL * film.SR)])
    remix()
    out = R.ROOT / "herz-video.mp4"
    if sys.argv[1:] == ["ton"]:                                         # only new sound, the picture stays as it is
        tmp = R.BUILD / "ton.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out), "-i", str(R.BUILD / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "volume=0.8dB,aresample=192000,alimiter=limit=0.6:level=false,aresample=48000",
                        "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", str(tmp)], check=True)
        out.write_bytes(tmp.read_bytes())
        print("Ton neu", out)
        return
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
