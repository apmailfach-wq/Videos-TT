"""Put captions, HUD and sound on the 3D frames of build/geist/frames -> geist-video.mp4

python3 voices.py && python3 data.py, then four times: node shoot.mjs <0..3> 4 30 ../../build/geist/frames, then python3 render.py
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
os.environ["VOICE_DIR"] = "geist"
os.environ["SCRIPT_DIR"] = str(HERE)
sys.path[:0] = [str(HERE.parent / "calvin")]
from stage import BLK, R, TOTAL, YEL, H, W, eb, at as w, s0, s1  # noqa: E402
import film  # noqa: E402

FPS = 30
FR = R.BUILD / "frames8"
SPEAK = {"oma": (255, 176, 240), "finn": (150, 240, 160), "cop": (140, 200, 255), "radio": (255, 214, 90)}
RED, INK, WHITE = (214, 32, 44), (16, 14, 24), (255, 255, 255)
CAPS = R.build_caps()
NF = int(TOTAL * FPS)
MK = json.load(open(R.BUILD / "marks.json"))
# (from, to, text, fill, colour): short facts, all in the zone TikTok leaves free
CHIPS = [(w("r1", "Ein"), s0("o2"), "GRAUER BMW", (240, 240, 246), INK),
         (w("f3", "Bloß"), s0("f4"), "NIEMALS WENDEN!", RED, WHITE),
         (w("f4", "Warn"), w("f4", "Ganz"), "1. WARNBLINKER AN", YEL, INK),
         (w("f4", "Ganz"), MK["SLOW"] + .1, "2. DICHT AN DIE LEITPLANKE", YEL, INK),
         (s0("f5") - .1, s0("f5") + 1.15, "3. HINTER DIE LEITPLANKE", YEL, INK),
         (s0("f5") + 1.15, s0("o4") - .25, "4. 110 ANRUFEN", YEL, INK),
         (MK["HUG"] + .05, w("p1", "Wie"), "10 MINUTEN SPÄTER", (240, 240, 246), INK),
         (w("p1", "Wie"), s0("o5"), "AUTOBAHNPOLIZEI", (24, 70, 170), WHITE),
         (s0("f6") + .5, 1e9, "WELCHE STRAFE FÜR OMA?", YEL, INK)]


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
    k = 1 + .10 * math.exp(-((t - .74) / .1) ** 2) + .05 * math.exp(-((t - w("f1", "Warum")) / .09) ** 2)
    if t > s0("o1") - .16:
        k *= max(.05, (s0("o1") - t) / .16)
    f = R.font(BLK, 300)
    g = Image.new("RGBA", (1900, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    d.text((950, 200), "OMA ALS", font=f, fill=WHITE, anchor="mm", stroke_width=30, stroke_fill=INK)
    f = R.font(BLK, int(200 * 1560 / R.font(BLK, 200).getlength("GEISTERFAHRER!")))
    d.rounded_rectangle([90, 385, 1810, 385 + 270], 44, fill=RED, outline=INK, width=20)
    d.text((950, 520), "GEISTERFAHRER!", font=f, fill=(255, 222, 40), anchor="mm", stroke_width=10, stroke_fill=INK)
    g = g.rotate(2, Image.BICUBIC).resize((int(950 * k), int(380 * k)), Image.LANCZOS)
    im.paste(g, (int(525 - g.width / 2), int(290 - g.height / 2)), g)


def grade(im, t):
    """dread: colder and darker towards the lorry, lamps stay bright; warm gold after the rescue"""
    ps, sl = MK["PASS"], MK["SLOW"]
    k = np.interp(t, [s0("f2"), s0("o3"), s0("f4"), sl, ps, ps + 1.2], [0, .35, .6, 1, 1, 0])
    g = np.interp(t, [s0("o4") - .6, s0("o4") + .8, MK["HUG"] - .01, MK["HUG"]], [0, 1, 1, 0])
    if k < .01 and g < .01:
        return im
    x = np.arange(256) / 255
    f = [np.clip(x * (1 - k * a * (1 - x ** 2.2)) * (1 + g * b), 0, 1) for a, b in ((.56, .07), (.52, .015), (.36, -.09))]
    im = im.point([int(v * 255) for c in f for v in c])
    if sl < t < ps:                                                 # tunnel vision in the beat of the heart
        b = max(math.exp(-((t - q) / .1) ** 2) for q in beats())
        im = ImageChops.multiply(im, tunnel(int(b * 4)))
    return im


def beats():
    return [MK["SLOW"] + .28 + .62 * i for i in range(4)]


_t = {}


def tunnel(n):
    if n not in _t:
        y, x = np.mgrid[0:H, 0:W]
        q = np.hypot((x - W / 2) / W, (y - H / 2) / H)
        a = 1 - np.clip((q - .28) / .42, 0, 1) * (.55 + .09 * n)
        _t[n] = Image.fromarray((np.stack([a ** .75, a, a], 2) * 255).clip(0, 255).astype(np.uint8))
    return _t[n]


def finish(i):
    t = i / FPS
    im = Image.open(FR / f"{i:05d}.jpg").convert("RGB")
    h = json.load(open(FR / f"{i:05d}.json"))
    b = im.resize((W // 8, H // 8), Image.BOX).point(lambda v: max(0, v - 185) * 3).filter(ImageFilter.GaussianBlur(6))
    im = ImageChops.screen(im, b.point(lambda v: int(v * .35)).resize((W, H), Image.BILINEAR))
    im = grade(im, t)
    im = ImageChops.multiply(im, vig())
    if h.get("tag"):
        q, x, y = h["tag"]
        chip(im, min(860, max(130, x)), max(420, y - 50), q, RED, WHITE, 54, 1 + .06 * math.sin(t * 9), tip=True)
    if h.get("near") is not None and s0("o1") <= t < MK["SLOW"]:
        lk = t >= MK["lorry"]
        chip(im, 540, 190, f"{'LASTER' if lk else 'GEGENVERKEHR'}  {h['near']:.0f} m", RED if h["near"] < 60 or lk else INK, YEL, 50, tilt=1)
    if t < s0("o1"):
        title(im, t)
    for a, z, q, fill, col in CHIPS:
        if a <= t < z:
            chip(im, 540, 310, q, fill, col, 62, .5 + .5 * eb((t - a) / .22, 1.8), tilt=-1.5)
    k = next((j for j in range(len(R.OFF) - 1, -1, -1) if t >= R.OFF[j] - .02), 0)
    col = SPEAK[R.SCENES[k]["who"]] if True else YEL
    cy = 1545 if h.get("tag") else 1400                             # aerial views: keep the car free
    for c in CAPS:
        if c["start"] <= t < c["end"] and t >= w("f1", "Warum") - .05 and not s1("o4") + .3 < t < s0("p1"):       # time jump without old words
            act = max([j for j, x in enumerate(c["words"]) if t >= x["start"]] or [0])
            f = R.font(BLK, 86)
            ws = [x["text"].upper() for x in c["words"]]
            tw = f.getlength(" ".join(ws))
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
    br, ps, st, sl, se = MK["BR"], MK["PASS"], MK["STOP"], MK["SLOW"], MK["SLOWEND"]
    s.bed("engine_loop", 0, st, .2, .3)
    for i in range(400):                                            # every oncoming car in our lane rushes past
        t = (i * 90 + 20 - 60) / 52.8
        if .1 < t < s0("f4") - 1:
            s.put("whoosh", t - .25, .4)
            if i % 2 == 0:
                horn(s.out, t - .9, .75, 415, .05)
    horn(s.out, 0, .85, 415, .2)
    s.put("screech", .12, .5)
    s.put("whoosh", .5, 1.)
    s.put("boom", .02, .8)
    s.put("boom", w("f2", "BMW"), 1.)
    s.put("pop", s0("r1"), .6)
    s.put("screech", w("o3", "schnell"), .35)
    s.put("boom", s0("f3"), .8)
    s.rise(sl, .75)
    horn(s.out, s0("f4") - .1, 1.0, 196, .14)
    horn(s.out, br - .15, .8, 185, .22)
    s.put("screech", br + .05, .5)
    s.bed("blinker", w("f4", "Warn"), sl, .4)
    score(s.out, sl)
    n = np.arange(len(s.out)) / film.SR                              # the world holds its breath ...
    s.out *= np.interp(n, [sl, sl + .12, se - .1, se - .05], [1, .0, .0, 1])[:, None].astype(np.float32)
    s.put("boom", sl, .3, .6, .02)
    for q in beats():
        thump(s.out, q, .42)
        thump(s.out, q + .2, .26)
    ring(s.out, sl + .05, se - sl - .25)
    s.put("truck", se - .06, 1.15, 2.3, .04)                                   # ... and roars back
    horn(s.out, se - .06, 1.1, 165, .3)
    s.put("whoosh", ps - .25, 1.)
    s.put("boom", ps - .05, 1.1)
    s.put("screech", ps + .15, .5)
    s.out *= np.interp(n, [ps + .7, ps + 1.6, s0("f5") - .1, s0("f5")], [1, .35, .25, 1])[:, None].astype(np.float32)
    s.bed("blinker", ps + .5, s0("f5"), .4)
    s.put("door", s0("f5") - .45, .8)
    for t in np.arange(s0("f5") + .8, MK["HUG"], 1.75):
        s.put("whoosh", t, .08)
    warm(s.out, s0("o4") - .5, MK["HUG"] + .5)
    siren(s.out, MK["HUG"] - .1, 1.5, .1)
    s.put("ping", w("o5", "Bitte") - .05, .8)
    s.bed("drone", s0("p2"), s0("f6"), .1)
    s.put("boom", w("o6", "abgenommen"), .7)
    s.put("boom", s0("f6"), 1.)
    for a, _ in MK["shots"][1:]:
        if not sl < a < s0("p1") - 1:
            s.put("whoosh", a - .15, .1)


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


def score(o, end):
    """own thriller music: a low pulse that gets faster and climbs, high strings creep in, hard cut at the lorry"""
    a, t, k = s0("o1"), s0("o1"), 0
    f2, f4 = s0("f2"), s0("f4")
    while t < end:
        p = (t - a) / (end - a)
        st = np.interp(t, [a, f2, f4, end], [.27, .22, .165, .12])
        root = 73.42 * 2 ** ((0 if t < f2 else 1 if t < f4 else 3 if t < MK["BR"] else 4) / 12)
        x = np.arange(int(.2 * film.SR)) / film.SR
        ac = 1. if k % 4 == 0 else .55
        add(o, t, saw(root * (1 if k % 8 < 6 else 2 ** (1 / 12)), x, 5 + int(8 * p)) * np.exp(-x / .07) * np.minimum(1, x / .004) * ac * (.10 + .2 * p ** 1.3))
        if k % 4 == 0:
            thump(o, t, .16 + .4 * p)
        t += st
        k += 1
    x = np.arange(int((end - s0("r1")) * film.SR)) / film.SR         # strings: two notes rubbing against each other, sliding up
    p = x / x[-1]
    for iv, pan in ((0, .8), (1, 1.2), (6, 1.)):
        f = 293.7 * 2 ** ((iv + 7 * p ** 3) / 12) * (1 + .004 * np.sin(2 * np.pi * 5.6 * x))
        ph = 2 * np.pi * np.cumsum(f) / film.SR
        y = sum(np.sin(ph * h) / h ** 1.3 for h in range(1, 6)) * (.006 + .05 * p ** 2.2) * (.75 + .25 * np.sin(2 * np.pi * (5 + 9 * p) * x))
        add(o, s0("r1"), np.stack([y * pan, y * (2 - pan)], 1))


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


def siren(o, t, dur, g):
    """German police horn, two tones, fading out as the car stops"""
    n = int(dur * film.SR)
    x = np.arange(n) / film.SR
    f = np.where((x // .37).astype(int) % 2, 585, 440)
    y = sum(np.sin(np.cumsum(f) / film.SR * 2 * np.pi * h) / h for h in range(1, 6))
    y *= np.minimum(1, np.minimum(x / .05, (dur - x) / .7)) * g
    i = int(t * film.SR)
    o[i:i + n] += y[:, None].astype(np.float32)


def main():
    tr = film.Track()
    sound(tr)
    film.mix(tr.out[:int(TOTAL * film.SR)])
    out = R.ROOT / "geist-video.mp4"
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
