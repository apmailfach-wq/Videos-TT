"""Put captions, chips, flash and sound on the 3D frames of build/abfahrt/frames -> abfahrt-video.mp4

python3 voices.py && python3 data.py, then four times: node shoot.mjs <0..3> 4 30 ../../build/abfahrt/frames, then python3 render.py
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
os.environ["VOICE_DIR"] = "abfahrt"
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
SPEAK = {"oma": (255, 176, 240), "gabi": (255, 214, 92), "finn": (150, 240, 160), "trucker": (255, 160, 80), "polizist": (120, 205, 255), "aerztin": (120, 240, 215)}
RED, INK, WHITE = (214, 32, 44), (16, 14, 24), (255, 255, 255)
CAPS = R.build_caps()
NF = int(TOTAL * FPS)
MK = json.load(open(R.BUILD / "marks.json"))
for _k, _q in MK.items():
    if _k != "shots":
        globals()[_k] = _q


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
    end = F2
    if t > end:
        return
    A, B = "AUSFAHRT", "VERPASST!"
    k = 1 if t < end - .1 else max(.05, (end - t) / .1)
    g = Image.new("RGBA", (1900, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    fit = lambda q, w0: R.font(BLK, int(170 * w0 / R.font(BLK, 170).getlength(q)))
    d.text((950, 200), A, font=fit(A, 1180), fill=WHITE, anchor="mm", stroke_width=28, stroke_fill=INK)
    d.rounded_rectangle([190, 330, 1710, 670], 44, fill=RED, outline=INK, width=20)
    d.text((950, 502), B, font=fit(B, 1330), fill=WHITE, anchor="mm", stroke_width=9, stroke_fill=INK)
    g = g.rotate(2, Image.BICUBIC).resize((int(950 * k), int(380 * k)), Image.LANCZOS)
    im.paste(g, (int(510 - g.width / 2), int(300 - g.height / 2)), g)


def grade(im, t):
    """from the lorry to the driver's word the colours are held back; the pictures of the accident are a memory"""
    k = .75 if MEM <= t < REV else float(np.interp(t, [LKW, HEB, STOP, K1], [0, .25, .5, .0])) if t < FLAT else 0
    if k < .01:
        return im
    im = Image.blend(im, im.convert("L").convert("RGB"), .5 * k)
    x = np.arange(256) / 255
    f = [np.clip(x * (1 - k * a * (1 - x ** 2.)), 0, 1) for a in (.34, .27, .15)]
    return im.point([int(v * 255) for c in f for v in c])


PUNCH = [("f1", "Gabi"), ("f1", "AUSFAHRT"), ("f2", "14"), ("o1", "ZURÜCK"), ("g1", "AUTOBAHN"), ("o2", "STIRBT"), ("g2", "NICHTS"), ("o3", "LINKS"), ("o3", "ANDERE"), ("f3", "AUTO"), ("g3", "AUS"), ("k1", "DICHT"), ("k1", "FAHRT"), ("o4", "LAUFE"), ("a1", "SCHLÄGT"), ("p1", "WER"), ("o5", "ICH"), ("p2", "KEINEN"), ("o6", "Eben"), ("o6", "KEINER")]
FLASH = [(GRAB + .14, .4), (MEM, .7), (REV, .6), (TEAR, .6), (STOP, .55), (BEAT, .25), (PH, .9)]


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


CLOCK = [(6, F2), (5, REV), (4, AUTO), (3, LKW), (2, GO2), (1, KLI)]


def clock(im, t):
    """how long the heart lasts"""
    if not (F2 <= t < MEM or REV <= t < STOP or K1 <= t < FLAT):
        return
    n, a = [(q, x) for q, x in CLOCK if t >= x][-1]                    # whole minutes: nobody counts a heart in seconds
    b, hot = t - a, n < 4
    g = Image.new("RGBA", (1200, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.rounded_rectangle([20, 20, 1180, 500], 56, fill=(16, 14, 24), outline=RED, width=16)
    d.rounded_rectangle([20, 20, 1180, 150], 56, fill=RED)
    d.rectangle([20, 100, 1180, 150], fill=RED)
    d.text((600, 90), "DAS HERZ HÄLT NOCH", font=R.font(BLK, 84), fill=WHITE, anchor="mm")
    d.text((600, 325), f"{n} MINUTE" + "N" * (n > 1), font=R.font(BLK, 168), fill=(255, 92, 70) if hot and b % .6 < .3 else WHITE, anchor="mm")
    k = (.6 + .4 * eb(min(1, b / .2), 1.8)) * .42 * (1.12 if t >= KLI else 1)
    g = g.resize((int(1200 * k), int(520 * k)), Image.LANCZOS)
    im.paste(g, (int(505 - g.width / 2), int(235 - g.height / 2)), g)


def way(im, t, i):
    """how far it is back to the exit"""
    if not (BACK <= t < G1 or REV <= t < G3 or LKW <= t < HEB):
        return
    z = json.load(open(FR / f"{i:05d}.json")).get("z")
    if z is not None:
        chip(im, 505, 400, f"AUSFAHRT: {max(10, round((-z - 20) / 10) * 10)} m", (21, 83, 184), WHITE, 66, .6 + .4 * eb(min(1, max(.01, t - (BACK if t < G1 else REV if t < G3 else LKW)) / .15), 1.8))


def memory(t):
    """the accident in the words "Da STIRBT sonst jemand!": pictures of episode 12 (build/reinlassen/prev, made by kurz.sh)"""
    if not MEM <= t < REV:
        return None
    a = (t - MEM) / (REV - MEM)
    return R.BUILD.parent / "reinlassen" / "prev" / f"{min(48, int(a / .28 * 18) if a < .28 else 18 + int((a - .28) / .34 * 16) if a < .62 else 34 + int((a - .62) / .38 * 15)):05d}.jpg"


def photo(im, t):
    """the policeman's proof: a picture of a dashcam, they drive backwards"""
    if not PH <= t < PALE:
        return im
    a = t - PH
    q = look(Image.open(FR / f"{round((REV + .7) * FPS):05d}.jpg").convert("RGB")).crop((0, 330, 1080, 1410))
    q = Image.blend(q, q.convert("L").convert("RGB"), .45).resize((860, 860), Image.LANCZOS)
    g = Image.new("RGBA", (940, 1080), (250, 250, 246, 255))
    g.paste(q, (40, 40))
    d = ImageDraw.Draw(g)
    d.text((60, 860), "REC  14:07:31", font=R.font(BLK, 46), fill=(255, 70, 60), anchor="ls", stroke_width=5, stroke_fill=INK)
    d.text((470, 990), "GA 81 – RÜCKWÄRTS!", font=R.font(BLK, 70), fill=RED, anchor="mm")
    k = .9 + .1 * eb(min(1, a / .16), 2)
    g = g.rotate(4 - 1.5 * a, Image.BICUBIC, expand=True)
    g = g.resize((int(g.width * k), int(g.height * k)), Image.LANCZOS)
    im = im.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .6))
    im.paste(g, (int(520 - g.width / 2), int(800 - g.height / 2)), g)
    return im


def finish(i):
    t = i / FPS
    im = look(Image.open(memory(t) or FR / f"{i:05d}.jpg").convert("RGB"))
    b = im.resize((W // 8, H // 8), Image.BOX).point(lambda v: max(0, v - 205) * 3).filter(ImageFilter.GaussianBlur(6))
    im = ImageChops.screen(im, b.point(lambda v: int(v * .32)).resize((W, H), Image.BILINEAR))
    im = ImageChops.multiply(photo(grade(lens(im, t), t), t), vig())
    title(im, t)
    clock(im, t)
    way(im, t, i)
    if MEM <= t < REV:
        chip(im, 505, 300, "KURZ VORHER", INK, WHITE, 84, .6 + .4 * eb(min(1, max(.01, t - MEM) / .15), 1.8))
    a = t - ASK - .15
    if a > 0:                                                            # above the heads: the feet stay free
        chip(im, 505, 300, "STRAFE FÜR OMA?", RED, WHITE, 100, .6 + .4 * eb(min(1, a / .2), 1.8))
        chip(im, 330, 470, "JA", (200, 52, 40), WHITE, 112, .6 + .4 * eb(min(1, max(.01, a - .3) / .2), 1.8))
        chip(im, 680, 470, "NEIN", (34, 140, 84), WHITE, 112, .6 + .4 * eb(min(1, max(.01, a - .45) / .2), 1.8))
    if FLAT <= t < DOC:
        chip(im, 505, 330, "5 STUNDEN SPÄTER", INK, WHITE, 92, .6 + .4 * eb(min(1, max(0, t - FLAT + .05) / .2), 1.8))
    k = next((j for j in range(len(R.OFF) - 1, -1, -1) if t >= R.OFF[j] - .02), 0)
    cy = 1500 if t >= ASK or STEP <= t < P2 else 1400                     # below the knees in the wide shots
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
    o = s.out
    zoom = lambda t, g=.5: (s.put("whoosh", t - .12, g), horn(o, t - .05, .22, 392, .05 * g * 2))      # a car shoots past
    motor(o, 0, BRK, .1, 118, 128)
    lane(o, 0, BRK, .05)
    race(o, 0, GRAB)
    s.put("boom", .0, .8)
    s.put("whoosh", .55, .9)                                            # the sign
    s.put("whoosh", IN - .05, .3)
    bang(s, w("f1", "AUSFAHRT") - .02, .6)
    s.put("screech", BRK, 1.)
    tyres(o, BRK - .02, GRAB + .15, .1)
    horn(o, BRK + .1, .5, 415, .07)
    knock(o, GRAB + .14, .9)
    s.put("boom", GRAB + .14, 1.)
    heart(o, GRAB + .42, .8)
    low(o, F2, MEM, 1.1)
    for q in np.arange(F2, MEM, .5):
        tick(o, q, .3)
    for q in (F2 + .5, KM + .55, O1 + .25, G1 + .35, G1 + 1.0):
        s.put("whoosh", q, .28)
    bang(s, w("f2", "KILOMETER") - .02, .45)
    bang(s, w("o1", "ZURÜCK") - .02, .7)
    bang(s, w("g1", "AUTOBAHN") - .02, .4)
    bang(s, w("o2", "STIRBT") - .02, .6)
    s.put("whoosh", MEM - .05, .6)
    s.put("screech", MEM, .5)
    crash(o, MEM + .5)
    slide(o, MEM + .62, REV)
    s.rise(REV, .4, 1.)
    s.put("boom", REV, 1.)
    s.put("screech", REV + .02, .5)
    motor(o, REV, PASS + .7, .11, 74, 150)                               # first gear backwards: it howls
    lane(o, REV, PASS + .7, .03)
    race(o, REV, PASS + .7)
    for q in (REV + .35, REV + .8, REV + 1.25, G2 + .4, G2 + .85, O3 + .35, O3 + .8, AND + .3, AND + .75, F3 + .2, AUTO + .3, OUT + .35):
        zoom(q)
    for q, d, f, g in ((REV + .5, .5, 330, .07), (G2 + .6, .5, 415, .05), (AND + .5, .6, 370, .08), (OUT + .5, .6, 349, .06)):
        horn(o, q, d, f, g)
    bang(s, w("o3", "LINKS") - .02, .5)
    bang(s, w("o3", "ANDERE") - .02, .6)
    knock(o, TEAR, 1.)
    s.put("boom", TEAR, .9)
    scratch(o, TEAR, TEAR + .2, .12)
    s.put("tick", TEAR + .45, .6)
    bang(s, w("f3", "AUTO") - .02, .6)
    tyres(o, OUT, PASS + .7, .08)
    s.put("screech", OUT + .1, .6)
    s.put("whoosh", OUT + .45, .7)
    s.put("fail", PASS + .72, .35)
    knock(o, PASS + .72, .5)
    quiet(o, PASS + .77)
    for i in range(3):                                                  # the starter turns, nothing
        motor(o, G3 + .15 + i * .42, G3 + .43 + i * .42, .05, 30, 27)
    bang(s, w("g3", "AUS") - .02, .5)
    low(o, G3, LKW, 1.2)
    for q in np.arange(F4, HEB, .48):
        heart(o, q, .75)
    bang(s, w("f4", "LKW") - .02, .8)
    horn(o, LKW + .85, 1.0, 175, .16)
    s.put("truck", LKW, .5)
    s.rise(HEB + .95, 1.3, 1.)
    s.put("truck", HEB, .8)
    for q in np.arange(HEB, DR, .36):
        heart(o, q, .9)
    s.put("boom", DR + .12, .8)
    horn(o, DR + .2, 1.1, 165, .17)
    s.put("screech", FULL - .05, 1.)
    tyres(o, FULL - .05, STOP, .15)
    s.put("boom", STOP, 1.)
    knock(o, STOP, .6)
    quiet(o, STOP + .05)
    ring(o, STOP + .05, 1.1)
    for q in (STOP + .35, STOP + .9):
        heart(o, q, .55)
    race(o, K1, FLAT - .1)
    bang(s, w("k1", "FAHRT") - .02, .8)
    motor(o, GAS, KLI, .12, 60, 160)
    s.put("screech", NOSE, .9)
    tyres(o, NOSE - .1, KLI - .2, .08)
    s.put("rev", NOSE + .15, .6)
    s.put("whoosh", GO2 + .3, .6)
    s.put("whoosh", KLI - .06, .6)
    for q in (KLI + .05, KLI + .4):
        horn(o, q, .25, 392, .05)
    s.put("door", KLI + .02, .7)
    bang(s, w("o4", "LAUFE") - .02, .7)
    for q in np.arange(RUN, TAK, .21):
        thump(o, q, .3)
    for q in (RUN, HAL, TAK):
        s.put("whoosh", q - .05, .5)
    for i in range(4):
        beep(o, RUN + i * .5, 1500, .09, .08)
    for q, x in CLOCK[1:]:
        s.put("pop", x + .03, .3)
    quiet(o, FLAT - .02)
    s.put("boom", FLAT, .7)
    beep(o, FLAT + .05, 1050, BEAT - FLAT - .05, .08)                   # one long tone
    heart(o, BEAT, 1.)
    for i in range(6):
        beep(o, BEAT + i * .72, 1320, .1, .09 if i < 2 else .05)
    warm(o, BEAT + .05, P1)
    s.put("pop", JOY, .4)
    quiet(o, P1)                                                        # his first word stops the joy
    s.put("boom", P1 + .02, .7)
    low(o, P1, O6, 1.4)
    s.put("pop", PH, .7)
    s.put("whoosh", PH - .03, .6)
    for q in (PALE + .1, PALE + .5):
        heart(o, q, .7)
    s.put("whoosh", STEP, .5)
    bang(s, w("o5", "ICH") - .02, .9)
    for q in np.arange(P2, O6, .5):
        tick(o, q, .3)
    bang(s, w("o6", "KEINER") - .02, .6)
    race(o, ASK, TOTAL)
    s.put("boom", ASK + .15, .8)
    s.put("pop", ASK + .45, .5)
    s.put("pop", ASK + .6, .5)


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
    out = R.ROOT / "abfahrt-video.mp4"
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
