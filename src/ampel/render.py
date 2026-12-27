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
SPEAK = {"oma": (255, 176, 240), "dennis": (150, 240, 160), "medic": (255, 160, 150), "opa": (255, 206, 120), "fahrer": (120, 205, 255)}
RED, INK, WHITE = (214, 32, 44), (16, 14, 24), (255, 255, 255)
CAPS = R.build_caps()
NF = int(TOTAL * FPS)
MK = json.load(open(R.BUILD / "marks.json"))
MEM, LAG, PAST, DECIDE, CREEP, HALT, BIKE, GO, BLITZ, PASS, CALM, HOME, END = (MK[k] for k in ("MEM", "LAG", "PAST", "DECIDE", "CREEP", "HALT", "BIKE", "GO", "BLITZ", "PASS", "CALM", "HOME", "END"))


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
    """the memory: cold and pale"""
    k = float(np.interp(t, [MEM + .6, MEM + 1.05, LAG, LAG + .01, PAST - .01, PAST, DECIDE - .01, DECIDE, DECIDE + .8], [0, .9, .9, .45, .45, 1, 1, .5, 0]))
    if k < .01:
        return im
    im = Image.blend(im, im.convert("L").convert("RGB"), .5 * k)
    x = np.arange(256) / 255
    f = [np.clip(x * (1 - k * a * (1 - x ** 2.)), 0, 1) for a in (.38, .3, .14)]
    return im.point([int(v * 255) for c in f for v in c])


def finish(i):
    t = i / FPS
    im = Image.open(FR / f"{i:05d}.jpg").convert("RGB")
    b = im.resize((W // 8, H // 8), Image.BOX).point(lambda v: max(0, v - 195) * 3).filter(ImageFilter.GaussianBlur(6))
    im = ImageChops.screen(im, b.point(lambda v: int(v * .28)).resize((W, H), Image.BILINEAR))
    im = ImageChops.multiply(grade(im, t), vig())
    a = t - BLITZ                                                      # the speed camera
    if 0 <= a < .3:
        im = Image.blend(im, Image.new("RGB", (W, H), (255, 246, 240)), .92 * (1 - a / .3) ** 1.6)
    if t < w("h1", "ROT") - .06:
        title(im, t)
    for a, b, q in ((PAST, DECIDE, "DAMALS"), (HOME, s0("h5") - .1, "2 WOCHEN SPÄTER")):
        if a <= t < b:
            chip(im, 500, 250, q, YEL, INK, 84, .7 + .3 * eb((t - a) / .18, 1.7), tilt=-1.5)
    if s0("g2") - .4 <= t < CALM and not PAST <= t < DECIDE:          # how long he has been in the way; stops when the ambulance is through
        v = int(min(t, PASS + .9))
        done = t >= PASS + .9
        chip(im, 500, 195, f"OPA BLOCKIERT: {v // 60}:{v % 60:02d}", (30, 170, 84) if done else RED, WHITE, 70, 1 + (.05 * math.exp(-(t % 1) / .12) if not done else 0))
    if t >= END:                                                       # one glance is enough to read it, one word to answer it
        a = t - END
        k = .6 + .4 * eb(a / .2, 1.8)
        chip(im, 500, 200, "WAR OPA", YEL, INK, 112, k, tilt=-1.5)
        chip(im, 500, 355, "ZU LANGSAM?", YEL, INK, 112, k, tilt=-1.5)
        for x, q, c, d0 in ((320, "JA", RED, .35), (670, "NEIN", (30, 170, 84), .55)):
            if a >= d0:
                p = 1 + .06 * max(0, math.sin((a - d0) * 7 - (0 if q == "JA" else math.pi)))
                chip(im, x, 1490, q, c, WHITE, 104, (.6 + .4 * eb((a - d0) / .2, 1.8)) * p)
    cy = 1400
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
    KIND = w("a2", "KIND")
    martin(o, 0, KIND)
    pulse(o, 0, KIND - .05)
    for t in (w("h1", "ROT") - .05, s0("g2") - .06, s0("h3") - .06):
        s.put("boom", t, .45)
    s.put("ping", w("h3", "Punkt") - .1, .3)
    s.put("pop", s0("a2") - .14, .4)
    o *= np.interp(n, [KIND - .06, KIND + .1], [1, 0])[:, None].astype(np.float32)          # shock: everything stops
    s.put("boom", KIND, 1.)
    s.put("boom", MEM + .75, .8)
    wind(o, KIND, DECIDE)
    t = KIND + .45
    while t < DECIDE:
        thump(o, t, .3)
        thump(o, t + .2, .19)
        t += .92
    ring(o, KIND + .1, 1.5)
    sad(o, MEM + .75, DECIDE + .1)
    s.put("boom", DECIDE, .8)
    martin(o, DECIDE, CALM + .3, True)
    pulse(o, DECIDE + .1, HALT)                                        # he does it
    s.put("screech", HALT - .05, .12)
    s.put("boom", HALT, .9)
    o *= np.interp(n, [HALT + .1, HALT + .2, BIKE - .3, BIKE], [1, .5, .5, 1])[:, None].astype(np.float32)
    for t in (BIKE - .12, BIKE + .08):
        bell(o, t, .16)
    s.put("whoosh", BIKE - .25, .5)
    pulse(o, GO - .3, BLITZ)
    s.put("accel", GO, .35)
    s.rise(BLITZ, .4, 1.)
    snap(o, BLITZ, 1.)
    s.put("boom", BLITZ, .8)
    s.put("whoosh", PASS + .75, 1.)
    s.put("boom", PASS + .8, .5)
    warm(o, CALM - .1, HOME - .1)
    s.put("ping", HOME, .4)
    play(o, HOME + .1, s0("h5") - .1)
    s.put("boom", s0("h5") - .08, .8)
    play(o, s0("g7") - .05, END - .05)
    s.put("ping", END, .5)
    pluck(o, END + .02, 233.1, .2)
    for q in (.35, .55):
        s.put("pop", END + q, .55)
    play(o, END + .7, TOTAL)                                           # still cheeky when the film cuts back to the start


def bell(o, t, g):
    """bicycle bell"""
    x = np.arange(int(.6 * film.SR)) / film.SR
    add(o, t, (np.sin(2 * np.pi * 2210 * x) + .6 * np.sin(2 * np.pi * 3370 * x) + .3 * np.sin(2 * np.pi * 5120 * x)) * np.exp(-x / .13) * np.minimum(1, x / .001) * g)


def snap(o, t, g):
    """the speed camera: crack of the flash, then the whine of its capacitor"""
    r = np.random.default_rng(5)
    x = np.arange(int(.5 * film.SR)) / film.SR
    add(o, t, (r.uniform(-1, 1, len(x)) * np.exp(-x / .025) * .7 + np.sin(2 * np.pi * (2600 + 2400 * x) * x) * np.exp(-x / .16) * .06) * np.minimum(1, x / .001) * g)


def martin(o, a, b, near=False):
    """German ambulance horn a' - d''; it steps back whenever somebody speaks"""
    x = np.arange(int((b - a) * film.SR)) / film.SR
    f = np.where((x / .62).astype(int) % 2, 585., 440.)
    if near:                                                           # it passes: the pitch falls
        f = f * np.interp(x + a, [PASS + .7, PASS + 1.0], [1.02, .95])
    ph = 2 * np.pi * np.cumsum(f) / film.SR
    y = sum(np.sin(ph * h) / h ** 1.2 for h in range(1, 7))
    T, G = zip((0, .07), (s1("h1"), .07), (s1("h1") + .08, .14), (s0("g2") - .1, .14), (s0("g2"), .045), (s1("h3"), .045), (s1("h3") + .08, .1), (s0("a2") - .02, .1), (s0("a2") + .04, .035), (b, .035)) if not near else zip((a, .02), (CREEP, .05), (HALT, .05), (GO, .07), (PASS, .1), (PASS + .85, .2), (PASS + 1.2, .11), (b, 0))
    add(o, a, y * np.interp(x + a, T, G))


def pluck(o, t, f, g):
    x = np.arange(int(.5 * film.SR)) / film.SR
    add(o, t, sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (7 + 4 * h)) / h for h in range(1, 7)) * np.minimum(1, x / .003) * g)


def play(o, a, b):
    """cheeky plucked strings for the joke"""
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
                          "-crf", "18", "-pix_fmt", "yuv420p", "-af", "volume=0.4dB,alimiter=limit=0.76:level=false", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", str(out)], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(finish, range(NF), chunksize=6):
            p.stdin.write(b)
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")
    print("done", out, NF / FPS)


if __name__ == "__main__":
    main()
