"""Overlay, sound and export for src/tor: python3 render.py -> tor-video.mp4"""
import json
import os
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

H = Path(__file__).resolve().parent
ROOT = H.parents[1]
B = ROOT / "build" / "tor"
FR = Path(os.environ.get("FRAMES", B / "frames"))
MK = json.load(open(B / "marks.json"))
FPS, SR, TOTAL = 30, 48000, json.load(open(B / "data.json"))["total"]
INK, WHITE, RED, YEL, BLUE = (16, 16, 26), (255, 255, 255), (222, 40, 52), (255, 214, 60), (36, 74, 170)
LEVEL, HINT = "LEVEL 1", "NO NAME. NO NUMBER."
font = lambda s: ImageFont.truetype(str(ROOT / "fonts" / "Unbounded_900Black.ttf"), s)
eb = lambda x, s=1.7: 1 + (s + 1) * (min(1, max(0, x)) - 1) ** 3 + s * (min(1, max(0, x)) - 1) ** 2
pop = lambda a, d=.18: .5 + .5 * eb(a / d)


def text(im, x, y, t, size, col, k=1., st=14, tilt=0.):
    f = font(size)
    w = int(f.getlength(t)) + 80
    g = Image.new("RGBA", (w, size * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.text((w / 2, size + 7), t, font=f, fill=INK, anchor="mm", stroke_width=st, stroke_fill=INK)
    d.text((w / 2, size), t, font=f, fill=col, anchor="mm", stroke_width=max(1, st - 5), stroke_fill=INK)
    paste(im, g, x, y, k, tilt)


def chip(im, x, y, t, size, fill, col, k=1., tilt=0.):
    f = font(size)
    w = int(f.getlength(t)) + 76
    g = Image.new("RGBA", (w, int(size * 1.75)), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.rounded_rectangle([3, 3, g.width - 4, g.height - 4], 22, fill=fill, outline=INK, width=7)
    d.text((w / 2, g.height / 2), t, font=f, fill=col, anchor="mm")
    paste(im, g, x, y, k, tilt)


def paste(im, g, x, y, k, tilt):
    if tilt:
        g = g.rotate(tilt, Image.BICUBIC, expand=True)
    if abs(k - 1) > .01:
        g = g.resize((max(1, int(g.width * k)), max(1, int(g.height * k))), Image.LANCZOS)
    im.paste(g, (int(x - g.width / 2), int(y - g.height / 2)), g)


WORD = {1: "1 DOWN", 2: "2 DOWN", 3: "3 DOWN", 4: "4 DOWN", 5: "KEEPER DOWN!"}


def finish(i):
    t = i / FPS
    im = Image.open(FR / f"{i:05d}.jpg").convert("RGB")
    for a, v in ((MK["shot"], .35), (MK["net"], .7)):
        if 0 <= t - a < .2:
            im = Image.blend(im, Image.new("RGB", im.size, WHITE), v * np.exp(-(t - a) / .05))
    if t < MK["net"] + .25:
        text(im, 540, 250, "GUESS", 104, WHITE)
        text(im, 540, 372, "THE PLAYER", 104, YEL)
        chip(im, 540, 490, LEVEL, 50, BLUE, WHITE)
        if t > 3.1:
            chip(im, 540, 590, HINT, 42, WHITE, INK, pop(t - 3.1))
    else:
        a = t - MK["net"] - .25
        text(im, 540, 300, "WHO IS IT?", 124, YEL, pop(a))
        if a > .3:
            chip(im, 540, 450, "WRITE HIS NAME", 56, RED, WHITE, pop(a - .3))
    for q, n in MK["beat"]:
        a, d = t - q, .75 if n == 1 else 1.0 if n < 5 else 1.25
        if 0 <= a < d:
            k = pop(a) if a < d - .12 else max(.05, (d - a) / .12)
            text(im, 540, 1490, WORD[n], 130 if n < 5 else 96, WHITE if n < 5 else YEL, k, 18, 3 if n % 2 else -3)
    return im.tobytes()


def noise(n, seed, f0, f1):
    F, q = np.fft.rfft(np.random.default_rng(seed).normal(size=n)), np.fft.rfftfreq(n, 1 / SR)
    y = np.fft.irfft(F * np.exp(-np.log(np.maximum(q, 1) / np.sqrt(f0 * f1)) ** 2 / (2 * (np.log(f1 / f0) / 2) ** 2)), n)
    return y / y.std()


def sound():
    n = int(TOTAL * SR)
    x = np.arange(n) / SR
    o = np.zeros((n, 2))
    L = [0, .9, 1.15, 1.6, 2.6, 4.5, 5.5, 6.1, 7.2, 7.8, MK["dive"], MK["slow"][0] + .6, MK["shot"] - .25, MK["shot"], MK["net"], MK["net"] + .18, TOTAL]
    E = np.interp(x, L, [.3, .34, .5, .44, .46, .5, .66, .58, .8, .74, .95, .55, .34, .4, .7, 2.5, 2.2])
    for c in (0, 1):                                                   # the crowd: three vowel bands, every ear its own people
        y = sum(g * noise(n, 10 * c + i, a, b) * (1 + .22 * noise(n, 50 + 10 * c + i, .6, 3)) for i, (a, b, g) in enumerate(((350, 800, 1.), (800, 1500, .55), (2200, 3600, .16))))
        o[:, c] += y * E * .05
    r = np.random.default_rng(4)
    for k in range(260):                                               # single voices and whistles
        t = r.uniform(0, TOTAL - .5)
        d, f = r.uniform(.15, .45), r.uniform(260, 620) * (1 + (t > MK["net"]) * .4)
        m = np.arange(int(d * SR)) / SR
        v = sum(np.sin(2 * np.pi * h * (f * m + 18 * np.sin(m * 9))) / h ** 1.2 for h in range(1, 6)) * np.sin(np.pi * m / d) ** 1.5
        g = .007 * np.interp(t, x[::4800], E[::4800])
        i, p = int(t * SR), r.uniform(.2, .8)
        o[i:i + len(m), 0] += (v * g * p)[:n - i]
        o[i:i + len(m), 1] += (v * g * (1 - p))[:n - i]

    def add(t, y):
        i = int(t * SR)
        if 0 <= i < n:
            o[i:i + len(y)] += y[:n - i, None]

    def thump(f, d, g, click=.3):
        m = np.arange(int(.35 * SR)) / SR
        return (np.sin(2 * np.pi * (f * m + f * .03 * (1 - np.exp(-m / .02)))) * np.exp(-m / d) + click * np.random.default_rng(1).normal(size=len(m)) * np.exp(-m / .004)) * g
    for q in MK["touch"][:-1]:
        add(q, thump(140, .035, .42))
    for q in MK["steps"]:
        add(q, thump(85, .02, .13, .5))
    for q, k in MK["beat"]:                                            # woosh and hit for every beaten man
        m = np.arange(int(.3 * SR)) / SR
        add(q - .16, noise(len(m), 90 + k, 500, 2600) * np.exp(-((m - .16) / .05) ** 2) * .16)
        add(q, thump(66 + 7 * k, .11, .6))
    a, b = MK["slow"]
    t = a + .25
    while t < MK["shot"] - .15:                                        # slow motion: heart
        add(t, thump(52, .07, .9, 0))
        add(t + .17, thump(46, .06, .6, 0))
        t += .62
    m = np.arange(int((MK["shot"] - a) * SR)) / SR                     # rising tone into the shot
    p = m / m[-1]
    add(a, np.sin(2 * np.pi * np.cumsum(110 + 210 * p ** 2) / SR) * p ** 2 * .1 + noise(len(m), 77, 300, 3000) * p ** 3 * .05)
    add(MK["shot"], thump(95, .09, 1.15, .8))
    m = np.arange(int(.5 * SR)) / SR
    add(MK["net"], noise(len(m), 33, 2500, 8000) * np.exp(-m / .12) * .2)
    add(MK["net"], thump(50, .2, 1.))
    o = np.tanh(o * 1.25)
    f = int(.03 * SR)
    o[:f] *= np.linspace(0, 1, f)[:, None]
    o[-f:] *= np.linspace(1, 0, f)[:, None]
    return (o / np.abs(o).max() * .8).astype(np.float32)


if __name__ == "__main__":
    wav = B / "sound.f32"
    sound().tofile(wav)
    out = ROOT / "tor-video.mp4"
    aud = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(wav)]
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", *aud, "-af", "volume=2.5dB,aresample=192000,alimiter=limit=0.7:level=false,aresample=48000", "-ar", "48000", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(out)], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        p.stdin.write(finish(i))
    p.stdin.close()
    p.wait()
    print("done", out)
