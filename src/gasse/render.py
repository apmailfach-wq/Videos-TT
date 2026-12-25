"""Put captions, clock, heart monitor and sound on the 3D frames of build/gasse/frames -> rettungsgasse-video.mp4

python3 voices.py && python3 data.py, then four times: node shoot.mjs <0..3> 4 30 ../../build/gasse/frames4, then python3 render.py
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
os.environ["VOICE_DIR"] = "gasse"
os.environ["SCRIPT_DIR"] = str(HERE)
sys.path[:0] = [str(HERE.parent / "calvin")]
from stage import BLK, R, TOTAL, YEL, H, W, eb, at as w, s0  # noqa: E402
import film  # noqa: E402

FPS = 30
_D = json.load(open(R.BUILD / "data.json"))


def s1(k):
    """end of the spoken line, without the pause"""
    return _D["off"][k] + _D["dur"][k]


FR = Path(os.environ.get("FRAMES", R.BUILD / "frames4"))
SPEAK = {"oma": (255, 176, 240), "finn": (150, 240, 160), "medic": (255, 160, 150), "opa": (255, 206, 120), "fahrer": (120, 205, 255)}
RED, INK, WHITE = (214, 32, 44), (16, 14, 24), (255, 255, 255)
CAPS = R.build_caps()
NF = int(TOTAL * FPS)
MK = json.load(open(R.BUILD / "marks.json"))
FL, HOSP, HUSH = MK["FL"], MK["HOSP"], w("f3", "das")
BEATS = [FL + .2, FL + .68, FL + 1.22]                               # the heart gets slower ...
FLAT, DARK = FL + 1.45, FL + 2.0                                      # ... stops, black ...
BACK = [HOSP - .5, HOSP + .2] + [HOSP + .9 + .7 * i for i in range(12)]      # ... and comes back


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
    end = s0("f1")
    k = 1 + .08 * math.exp(-((t - 1.3) / .1) ** 2)
    if t > end - .16:
        k *= max(.05, (end - t) / .16)
    g = Image.new("RGBA", (1900, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.text((950, 200), "OMA BLOCKIERT", font=R.font(BLK, int(230 * 1640 / R.font(BLK, 230).getlength("OMA BLOCKIERT") * .95)), fill=WHITE, anchor="mm", stroke_width=28, stroke_fill=INK)
    d.rounded_rectangle([70, 385, 1830, 655], 44, fill=RED, outline=INK, width=20)
    d.text((950, 520), "DIE RETTUNGSGASSE!", font=R.font(BLK, int(200 * 1620 / R.font(BLK, 200).getlength("DIE RETTUNGSGASSE!"))), fill=(255, 222, 40), anchor="mm", stroke_width=9, stroke_fill=INK)
    g = g.rotate(2, Image.BICUBIC).resize((int(950 * k), int(380 * k)), Image.LANCZOS)
    im.paste(g, (int(525 - g.width / 2), int(290 - g.height / 2)), g)


def clock(im, t):
    """how long the ambulance has been stuck behind Oma"""
    a, st = s0("f1"), MK["STOP"]
    v = np.interp(t, [a, st], [23, 120])
    b = 1 + .05 * max(0, math.sin(t * 9)) if t < st else 1
    chip(im, 540, 205, "RETTUNGSWAGEN BLOCKIERT", RED, WHITE, 46, 1)
    d = ImageDraw.Draw(im)
    q = f"{int(v) // 60}:{int(v) % 60:02d}"
    d.text((540, 328), q, font=R.font(BLK, int(150 * b)), fill=YEL if t < st else (255, 70, 60), anchor="mm", stroke_width=14, stroke_fill=INK)


def ecg_y(t):
    y = 0.
    for b in BEATS + BACK[:2]:
        x = t - b
        g = {BEATS[2]: .6}.get(b, 1)
        y += g * (1. * math.exp(-(x / .022) ** 2) - .35 * math.exp(-((x - .055) / .02) ** 2) + .16 * math.exp(-((x - .22) / .05) ** 2) + .1 * math.exp(-((x + .12) / .03) ** 2))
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
    t0 = max(t - 2.2, BACK[0] - .5 if back else FL - 3)
    n = np.linspace(t0, t, 700)
    P = [(860 - (t - q) * 390, 1010 - 330 * ecg_y(q)) for q in n]
    g = Image.new("RGB", (W // 2, H // 2))
    ImageDraw.Draw(g).line([(x / 2, y / 2) for x, y in P], fill=col, width=9, joint="curve")
    im = ImageChops.add(im, g.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR))
    d = ImageDraw.Draw(im)
    d.line(P, fill=col, width=11, joint="curve")
    d.ellipse([P[-1][0] - 15, P[-1][1] - 15, P[-1][0] + 15, P[-1][1] + 15], fill=WHITE)
    if not back:
        hr = 0 if red else 38 if t > BEATS[2] - .2 else 52 if t > BEATS[1] - .2 else 61
        if not red or int(t * 7) % 2 == 0:
            d.text((540, 470), str(hr), font=R.font(BLK, 300), fill=col, anchor="mm")
        d.text((540, 280), "HERZSCHLAG", font=R.font(BLK, 62), fill=col, anchor="mm")
    return im


def grade(im, t):
    """after the shock: cold and pale; hospital: warm"""
    k = np.interp(t, [HUSH - .2, HUSH + .4, FL], [0, 1, 1]) if t < FL else 0
    if t >= HOSP:
        x = np.arange(256) / 255
        f = [np.clip(x * b, 0, 1) for b in (1.0, .95, .86)]
        im = im.point([int(v * 255) for c in f for v in c])
        a = min(1, (t - HOSP) / .45)
        return ImageChops.multiply(im, Image.new("RGB", (W, H), (int(255 * a),) * 3)) if a < 1 else im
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
    if t < s0("f1"):
        title(im, t)
    elif t < HUSH and not MK["BR"] + .1 <= t < s0("f3") - .1:       # there the mirror shows the ambulance
        clock(im, t)
    if t >= s1("h1") + .5:
        a = s1("h1") + .5
        k = .5 + .5 * eb((t - a) / .22, 1.8)
        chip(im, 540, 235, "WÜRDEST DU", YEL, INK, 84, k, tilt=-1.5)
        chip(im, 540, 395, "ES IHM SAGEN?", YEL, INK, 84, k, tilt=-1.5)
    cy = 1530 if w("a1", "Da") <= t < s0("g3") or w("a2", "Er") - .08 <= t < s1("a2") + .1 else 1400
    k = next((j for j in range(len(R.OFF) - 1, -1, -1) if t >= R.OFF[j] - .02), 0)
    col = SPEAK[R.SCENES[k]["who"]]
    for c in CAPS:
        if c["start"] <= t < min(c["end"], s1(R.SCENES[k]["key"]) + .3):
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
    o, sr, st = s.out, film.SR, MK["STOP"]
    n = np.arange(len(o)) / sr
    s.bed("engine_loop", 0, st, .14, .2)
    martin(o, 0, st + .5)
    s.put("whoosh", 1.12, .7)
    s.put("boom", .02, .6)
    for t in (3.2, 4.7, 6.1):                                   # angry people in the queue
        horn(o, t, .5, 370, .05)
    for t in (s1("g2") + .35, s1("g2") + .85, s1("a1") + .02, s0("a2") - .1):
        horn(o, t, .42, 233, .16)
    play(o, 1.3, w("g2", "eben"))
    s.rise(st, .5)
    pulse(o, s0("a1") - .1, HUSH)
    s.put("screech", MK["BR"] + .3, .14)
    for t in (s0("a1") - .05, s0("a2") - .04, st - .1):
        s.put("boom", t, .5)
    o *= np.interp(n, [HUSH - .12, HUSH + .05], [1, 0])[:, None].astype(np.float32)      # the laughter is over
    s.put("boom", HUSH, 1.)
    wind(o, HUSH, FL)
    t, k = HUSH + .5, 0
    while t < FL - .2:
        thump(o, t, .3)
        thump(o, t + .2, .19)
        t += .86 if t < s0("m1") else 1.05
    for i, f in enumerate((587.3, 698.5, 880., 784., 698.5)):         # a little music box for the present
        pluck(o, s1("f3") + .25 + .2 * i, 2 * f, .11)
    ring(o, s0("g4") + .3, 2.)
    s.put("whoosh", s1("g4") + .15, .5)
    s.put("whoosh", s1("g4") + .5, .4)
    for d, g in ((1.58, .3), (1.88, .16), (1.97, .08)):             # the key hits the road
        clink(o, s1("g4") + d, g)
    s.put("boom", s0("g5"), .5)
    sad(o, s0("g5") + .6, FL)
    for b in BEATS:
        beep(o, b, .11, .2)
    beep(o, FLAT, DARK - FLAT, .17)
    for i, b in enumerate(BACK):
        if b < TOTAL - .2:
            beep(o, b, .1, .2 if i < 3 else .045)
    warm(o, HOSP - .1, s0("h1") + 2.2)
    s.put("boom", w("h1", "stand"), .25)
    s.put("ping", s1("h1") + .5, .5)
    pluck(o, s1("h1") + .2, 233.1, .16)
    pluck(o, s1("h1") + .55, 220., .16)
    pluck(o, s1("h1") + 1.8, 155.6, .22)


def beep(o, t, d, g):
    x = np.arange(int(d * film.SR)) / film.SR
    add(o, t, np.sin(2 * np.pi * 988 * x) * np.minimum(1, np.minimum(x / .004, (d - x) / .01)) * g)


def clink(o, t, g):
    x = np.arange(int(.5 * film.SR)) / film.SR
    add(o, t, sum(np.sin(2 * np.pi * f * x + i) * np.exp(-x * d) * a for i, (f, a, d) in enumerate(((2310, .5, 14), (3470, .8, 18), (5120, .6, 24), (7350, .4, 34)))) * np.minimum(1, x / .001) * g * .5)


def martin(o, a, b):
    """German ambulance horn a' - d'', gets closer and stays behind us"""
    x = np.arange(int((b - a) * film.SR)) / film.SR
    f = np.where((x / .62).astype(int) % 2, 585., 440.)
    ph = 2 * np.pi * np.cumsum(f) / film.SR
    y = sum(np.sin(ph * h) / h ** 1.2 for h in range(1, 7))
    g = np.interp(x + a, [0, 1.2, 1.6, w("g2", "eben") - .1, w("g2", "eben"), s0("a1") - .15, s0("a1"), s0("f2"), s0("f2") + .1, b - .4, b], [.13, .13, .03, .04, .1, .15, .06, .06, .065, .065, 0])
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
    out = R.ROOT / "rettungsgasse-video.mp4"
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
