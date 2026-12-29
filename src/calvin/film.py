"""Shared machinery of the short films: frame finish, captions, rain, sound mixer, contact sheet, output.

A film sets VOICE_DIR and SCRIPT_DIR, imports this module, registers scenes with @scene and calls main(name, soundtrack).
"""
import json
import math
import os
import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from stage import BLK, FPS, NF, R, SS, TOTAL, YEL, H, W, clamp01, eb, eo

SR = 48000
SC = []
RAIN = {}                                                        # scene -> clock of the rain
FIXED = set()                                                    # scenes without the slow push-in
CUT = set()                                                      # scenes that start without the dark blink
NAMES = {}
SPEAK = {"oma": (216, 160, 255), "herbert": (130, 190, 255), "finn": (110, 230, 150)}


def scene(a, b, rain=None, fixed=False, cut=False):
    def deco(f):
        SC.append((a, b, f))
        if rain:
            RAIN[f] = rain
        if fixed:
            FIXED.add(f)
        if cut:
            CUT.add(f)
        return f
    return deco


def talk(t, k):
    i = R.KEYS.index(k)
    return any(R.OFF[i] + x["start"] <= t < R.OFF[i] + x["end"] for x in R.TIM[i]["words"]) and ("talk" if int(t * 9) % 2 else "talk2")


def zoom(im, z, x, y):
    """enlarge the supersampled picture around the point x, y"""
    return im.transform(im.size, Image.AFFINE, (1 / z, 0, x * SS * (1 - 1 / z), 0, 1 / z, y * SS * (1 - 1 / z)), Image.BILINEAR)


@lru_cache(maxsize=None)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - 540) / 900) ** 2 + ((yy - 900) / 1300) ** 2)
    return Image.fromarray(np.maximum(np.clip((r - .6) * 190, 0, 140), np.clip(1 - yy / 380, 0, 1) * 130).astype(np.uint8))


@lru_cache(maxsize=None)
def rain_tile(n):
    """streaks on a canvas that repeats vertically"""
    rnd = np.random.default_rng(n)
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for _ in range((150, 70)[n]):
        x, y, q = rnd.uniform(-20, W + 60), rnd.uniform(0, H), rnd.uniform(.6, 1) * (46, 96)[n]
        for o in (-H, 0, H):
            d.line([(x, y + o), (x - q * .16, y + o + q)], fill=int(rnd.uniform(30, 62)), width=(2, 3)[n])
    return im.filter(ImageFilter.GaussianBlur(.8))


def rain(im, t):
    m = Image.new("L", (W, H), 0)
    for n, v in ((0, 1900), (1, 2800)):
        y = int(t * v) % H
        g = rain_tile(n)
        q = Image.new("L", (W, H))
        q.paste(g, (0, y))
        q.paste(g, (0, y - H))
        m = ImageChops.lighter(m, q)
    im.paste((190, 206, 236), (0, 0), m)
    return im


def render_frame(fi):
    t = fi / FPS
    a, b, f = next(((a, b, f) for a, b, f in reversed(SC) if t >= a - 1e-6), SC[0])
    im, (dx, dy) = f(t)
    a, b = max(0, a), min(b, TOTAL)
    push = 0 if f in FIXED else .035 * clamp01((t - a) / max(1, b - a)) + (.06 * (1 - eo((t - a) / .22)) if a > 0 else 0)
    k = SS / (1 + push + .012)
    im = im.transform((W, H), Image.AFFINE, (k, 0, W / 2 * SS - k * (W / 2 + dx), 0, k, 900 * SS - k * (900 + dy)), Image.BILINEAR)
    if f in RAIN:
        im = rain(im, RAIN[f](t))
    if a > 0 and t - a < .08 and f not in CUT:
        im = Image.blend(im, Image.new("RGB", im.size, (0, 0, 0)), .5 * (1 - (t - a) / .08))
    b8 = im.resize((W // 8, H // 8), Image.BOX).point(lambda v: max(0, v - 150) * 2)
    im = ImageChops.screen(im, b8.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * .24)).resize((W, H), Image.BILINEAR))
    im.paste((0, 0, 0), (0, 0, W, H), vignette())
    for ci, c in enumerate(R.CAPS):
        if c["start"] <= t < c["end"]:
            act = max([i for i, x in enumerate(c["words"]) if t >= x["start"]] or [0])
            g = R.cap_img(ci, act)
            s = min(.9, 800 / g.width) * (.9 + .1 * eb((t - c["start"]) / .12, 2))
            g = g.resize((int(g.width * s), int(g.height * s)), Image.BICUBIC)
            sp = next((x["who"] for x, o in zip(reversed(sys.modules["script"].SCENES), reversed(R.OFF)) if t >= o - .01), "erz")
            if sp in SPEAK:
                ImageDraw.Draw(im).text((540, 1458), NAMES.get(sp, sp.upper()), font=R.font(BLK, 34), fill=SPEAK[sp], anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
            im.paste(g, (540 - g.width // 2, 1530 - g.height // 2), g)
            break
    ImageDraw.Draw(im).rectangle([0, 0, W * t / TOTAL, 9], fill=YEL)
    return im.tobytes()


# ---------------------------------------------------------------- sound
def pcm(p):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


@lru_cache(maxsize=None)
def snd(n):
    x = pcm(R.BUILD / "sfx" / f"{n}.mp3")
    return x / max(1e-4, np.abs(x).max())


class Track:
    def __init__(self):
        self.out = np.zeros((int((TOTAL + 1) * SR), 2), np.float32)

    def put(self, name, t, g, dur=None, fade=.08):
        x = snd(name)
        if dur:
            x = np.tile(x, (int(dur * SR / len(x)) + 1, 1))[:int(dur * SR)]
        x = x * g
        n = min(len(x) // 2, int(fade * SR))
        if dur and n:
            x[:n] *= np.linspace(0, 1, n)[:, None]
            x[-n:] *= np.linspace(1, 0, n)[:, None]
        i = int(max(0, t) * SR)
        x = x[:max(0, len(self.out) - i)]
        self.out[i:i + len(x)] += x

    def bed(self, name, a, b, g, fade=.25):
        self.put(name, a, g, b - a, fade)

    def rise(self, t, g, dur=4.):
        """riser that ends exactly at t"""
        x = snd("riser")
        x = x[-int(min(len(x) / SR, dur, t) * SR):] * g
        i = int(t * SR) - len(x)
        self.out[i:i + len(x)] += x


def mix(sfx):
    B = R.BUILD
    v = np.zeros((int(TOTAL * SR), 2), np.float32)
    for o, s in zip(R.OFF, R.TIM):
        x = pcm(s["audio"]) * json.loads(os.environ.get("VOICE_GAIN", "{}")).get(R.SCENES[R.TIM.index(s)]["who"], 1.)
        i = int(o * SR)
        x = x[:len(v) - i]
        v[i:i + len(x)] += x
    for n, x in (("voice", v), ("sfx", sfx)):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-c:a", "pcm_f32le", str(B / f"{n}.wav")],
                       input=x.astype(np.float32).tobytes(), check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(B / "voice.wav"), "-i", str(B / "sfx.wav"), "-filter_complex",
                    "[0:a]asplit[v][k];[1:a]volume=" + os.environ.get("MUSIC", "0.75") + "[s];[s][k]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=260[d];"
                    "[v][d]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.79:level=0:attack=2:release=60", "-ar", str(SR), str(B / "mix.wav")], check=True)


def main(name, soundtrack):
    SC.sort(key=lambda x: x[0])
    R.CAPS[:] = R.build_caps()
    B = R.BUILD
    if sys.argv[1:2] == ["sheet"]:                                           # contact sheet: two pictures per scene
        ts = [q for a, b, _ in SC for a, b in [(max(a, 0), min(b, TOTAL))] for q in (a + .35 * (b - a), a + .92 * (b - a))]
        with Pool(4) as p:
            I = p.map(render_frame, [int(q * FPS) for q in ts], chunksize=1)
        o = Image.new("RGB", (8 * 270, math.ceil(len(I) / 8) * 480))
        for i, x in enumerate(I):
            g = Image.frombytes("RGB", (W, H), x)
            for q in ((0, 0, W, 130), (950, 850, W, 1600), (0, 1600, W, H)):          # covered by the TikTok interface
                g.paste(Image.blend(g.crop(q), Image.new("RGB", (q[2] - q[0], q[3] - q[1]), (0, 200, 200)), .3), q[:2])
            o.paste(g.resize((270, 480), Image.LANCZOS), (i % 8 * 270, i // 8 * 480))
        o.save(B / "sheet.png")
        return
    tr = Track()
    soundtrack(tr)
    mix(tr.out[:int(TOTAL * SR)])
    out = R.ROOT / name
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", str(B / "mix.wav"), "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries",
                          "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", f"{NF / FPS:.3f}", str(out)], stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for buf in pool.imap(render_frame, range(NF), chunksize=8):
            p.stdin.write(buf)
    p.stdin.close()
    if p.wait():
        raise SystemExit("Error: ffmpeg failed")
    print("done", out, f"{NF / FPS:.1f}s")

