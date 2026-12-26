"""Put title, captions, flashback, music and sound on the 3D frames of build/opa/frames4 -> opa-video.mp4

python3 voices.py && python3 data.py, then four times: node shoot.mjs <0..3> 4 30 ../../build/opa/frames4, then python3 render.py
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
os.environ["VOICE_DIR"] = "opa"
os.environ["MUSIC"] = "1.0"                                          # see FIGUREN.md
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
SPEAK = {"oma": (255, 176, 240), "finn": (150, 240, 160), "opa": (255, 206, 120), "cop": (120, 205, 255)}
RED, INK, WHITE = (214, 32, 44), (16, 14, 24), (255, 255, 255)
CAPS = R.build_caps()
NF = int(TOTAL * FPS)
MK = json.load(open(R.BUILD / "marks.json"))
HUSH, FLASH, FACE, OPEN, BELL, WOOF, CUT1, CUT2 = (MK[k] for k in ("HUSH", "FLASH", "FACE", "OPEN", "BELL", "WOOF", "CUT1", "CUT2"))
CALM = w("h3", "Das")                                                 # Opa forgives, the colours come back
END = s0("n1") + .12                                                  # question on the last shout, then a hard cut back to the slam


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
    d.text((950, 200), "OPA SUCHT DEN IDIOTEN", font=R.font(BLK, int(230 * 1700 / R.font(BLK, 230).getlength("OPA SUCHT DEN IDIOTEN"))), fill=WHITE, anchor="mm", stroke_width=28, stroke_fill=INK)
    d.rounded_rectangle([70, 385, 1830, 655], 44, fill=RED, outline=INK, width=20)
    d.text((950, 520), "SIE STEHT DANEBEN!", font=R.font(BLK, int(200 * 1620 / R.font(BLK, 200).getlength("SIE STEHT DANEBEN!"))), fill=(255, 222, 40), anchor="mm", stroke_width=9, stroke_fill=INK)
    g = g.rotate(2, Image.BICUBIC).resize((int(950 * k), int(380 * k)), Image.LANCZOS)
    im.paste(g, (int(525 - g.width / 2), int(290 - g.height / 2)), g)


def grade(im, t):
    """from the key to the confession: cold and pale; otherwise a warm living room"""
    k = float(np.interp(t, [HUSH - .1, HUSH + .3, CALM, CALM + .8], [0, 1, 1, 0]))
    x = np.arange(256) / 255
    im = im.point([int(v * 255) for c in (np.clip(x * b, 0, 1) for b in (1., .97, .91)) for v in c])
    if k < .01:
        return im
    im = Image.blend(im, im.convert("L").convert("RGB"), .45 * k)
    f = [np.clip(x * (1 - k * a * (1 - x ** 2.)), 0, 1) for a in (.42, .34, .16)]
    return im.point([int(v * 255) for c in f for v in c])


def flashback(t):
    """three stills from the last episode"""
    n, u = divmod(t - FLASH, (FACE - FLASH) / 3)
    im = Image.open(HERE / "flash" / f"{min(2, int(n))}.jpg").convert("RGB")
    z = 1.04 + .5 * u
    a, b = W / z, H / z
    im = im.crop((int((W - a) / 2), int((H - b) / 2), int((W + a) / 2), int((H + b) / 2))).resize((W, H), Image.BICUBIC)
    im = Image.blend(im, im.convert("L").convert("RGB"), .55)
    x = np.arange(256) / 255
    im = im.point([int(v * 255) for c in (x * .8, x * .88, np.clip(x * 1.08, 0, 1)) for v in c])
    q = math.exp(-u / .045) * .85
    return Image.blend(im, Image.new("RGB", (W, H), WHITE), q) if q > .02 else im


def finish(i):
    t = i / FPS
    if FLASH <= t < FACE:
        return ImageChops.multiply(flashback(t), vig()).tobytes()
    im = Image.open(FR / f"{i:05d}.jpg").convert("RGB")
    b = im.resize((W // 8, H // 8), Image.BOX).point(lambda v: max(0, v - 195) * 3).filter(ImageFilter.GaussianBlur(6))
    im = ImageChops.screen(im, b.point(lambda v: int(v * .28)).resize((W, H), Image.BILINEAR))
    im = ImageChops.multiply(grade(im, t), vig())
    if t < s0("f1"):
        title(im, t)
    if t >= END:
        for d, y, q, c, f in ((0, 215, "HÄTTEST DU IHR", YEL, INK), (.08, 365, "VERZIEHEN?", YEL, INK), (.16, 520, "JA ODER NEIN", RED, WHITE)):
            if t >= END + d:
                chip(im, 540, y, q, c, f, 80, .5 + .5 * eb((t - END - d) / .22, 1.8), tilt=-1.5)
    cy = 1560 if s0("p1") - .1 <= t < s1("p1") + .3 else 1400
    k = next((j for j in range(len(R.OFF) - 1, -1, -1) if t >= R.OFF[j] - .02), 0)
    col = SPEAK[R.SCENES[k]["who"]]
    for c in CAPS:
        if c["start"] <= t < min(c["end"], s1(R.SCENES[k]["key"]) + (.6 if R.SCENES[k]["key"] == "n1" else .12)):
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
    o = s.out
    s.put("boom", .07, 1.)
    thump(o, .08, .5)
    noise(o, .1, .12, .3)                                               # the slap on the wall
    for a, g in ((CUT1, .75), (CUT2, .9)):                              # poster, Oma, Opa: one hit per cut
        s.put("boom", a, g)
        s.put("whoosh", a - .08, .35)
    s.put("whoosh", s1("h1") + .05, .5)
    s.put("whoosh", s0("g2") - .5, .6)                                  # Oma grabs the cap
    sneak(o, 1.0, BELL - .05)
    for t in (s1("h1") + .47, s1("h1") + .82, s1("h1") + 1.07):          # Finn's head: poster, Oma, poster
        s.put("whoosh", t - .1, .22)
    s.put("pop", s0("g2") - .14, .6)
    bark(o, WOOF, .5)
    bell(o, BELL, .3)
    s.put("door", s0("p1") - .4, .6)
    wind(o, s0("p1") - .3, s1("p1") + .22)
    s.rise(HUSH, .5, 2.6)
    s.put("boom", HUSH, 1.)
    ring(o, HUSH + .15, FLASH - HUSH - .2)
    t = HUSH + .55
    while t < s0("g3") + .3:
        thump(o, t, .3)
        thump(o, t + .2, .19)
        t += .82
    for i in range(3):
        a = FLASH + i * (FACE - FLASH) / 3
        s.put("boom", a, .45)
        noise(o, a, .16, .16)
    sad(o, s0("g3") - .15, CALM + .5)
    warm(o, CALM + .3, s0("h4") + .5)
    s.put("ping", s0("h4") + .1, .4)
    for i, f in enumerate((392., 493.9, 587.3, 784.)):                  # ta-da
        pluck(o, s1("h4") + .02 + .07 * i, f, .15)
    for i, f in enumerate((587.3, 698.5, 880., 784., 698.5, 880., 1046.5, 1174.7)):      # music box: the present
        pluck(o, OPEN + .02 + .17 * i, 2 * f, .1)
    s.put("pop", OPEN + .12, .5)
    s.put("ping", OPEN + .95, .55)
    play(o, s0("g4"), s0("n1") - .05)
    s.put("boom", s0("n1"), .9)
    for k, g in (("nf", 1.5), ("nc", 1.5)):                             # Finn and the policeman shout too
        o_add = film.pcm(R.BUILD / "lines" / f"{k}.wav")
        add(o, s0("n1") + (.03 if k == "nf" else .06), o_add * g)
    s.put("ping", END + .1, .4)
    s.rise(TOTAL, .3, .8)                                               # pulls into the slam when the video starts again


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


def noise(o, t, d, g):
    x = np.arange(int(d * film.SR)) / film.SR
    add(o, t, np.random.default_rng(int(t * 100)).normal(size=len(x)) * np.exp(-x / (d / 3)) * g * .4)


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
    out = R.ROOT / "opa-video.mp4"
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
