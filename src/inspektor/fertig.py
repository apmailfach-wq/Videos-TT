"""Frames -> camera look, text, sound -> inspektor-video.mp4"""
import os, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).resolve().parent
R0 = H.parents[1]
sys.path[:0] = [str(H), str(R0 / "src" / "tor")]
import post
import render as R
SR, FPS, END = 48000, 15, 18.6
OLD, D = 67, 93 - 67                                       # film2 has 93 frames, then film.py from frame 67 on
CUT = [0, 3.2, 7.733, 10.133, 12.233, 13.933]
CAM = ["CAM 04", "CAM 02", "CAM 04", "CAM 02", "CAM 04", "CAM 04"]
SLAP = 16.5
B = R0 / "build" / "insp"
rg = np.random.default_rng(4)


def clip(n):
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(H / "ton" / f"{n}.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(float)
    return a / np.abs(a).max()


def speed(a, k):
    return np.interp(np.arange(0, len(a) - 1, k), np.arange(len(a)), a)


def band(n, lo, hi):
    f = np.fft.rfft(rg.standard_normal(n))
    q = np.fft.rfftfreq(n, 1 / SR)
    f[(q < lo) | (q > hi)] = 0
    y = np.fft.irfft(f, n)
    return y / (np.abs(y).max() + 1e-9)


def sound():
    n = int(END * SR)
    y, wet = np.zeros(n), np.zeros(n)

    def add(t, a, g=1., w=.15):
        i = int(t * SR)
        a = a[:max(0, n - i)] * g
        y[i:i + len(a)] += a
        wet[i:i + len(a)] += a * w
    X = lambda d: np.arange(int(d * SR)) / SR
    roar, win, pen, step = (clip(k) for k in ("bruellen", "winseln", "stift", "schritte"))
    cut = lambda a, s, e, fo=.06: a[int(s * SR):int(e * SR)] * np.minimum(1, (np.arange(int(e * SR) - int(s * SR))[::-1]) / (fo * SR))
    x = np.arange(n) / SR
    y += .012 * np.sin(2 * np.pi * 100 * x) + .006 * np.sin(2 * np.pi * 200 * x) + .02 * band(n, 60, 500) * (1 + .4 * np.sin(x * .9))
    sub = X(1.5)
    boom = lambda t, f, g: add(t, np.sin(2 * np.pi * (f - 8 * sub) * sub) * np.exp(-sub * 2.2), g, .4)
    d = X(3.2)
    add(0, (np.sin(2 * np.pi * 55 * d) + np.sin(2 * np.pi * 58.3 * d) + .5 * np.sin(2 * np.pi * 110 * (1 + .03 * d) * d)) * (.25 + .75 * d / 3.2) * np.minimum(1, (3.2 - d) / .03), .12)
    add(0, cut(pen, .2, 1.9), .35, .05)                   # he writes, nothing else matters
    add(1.9, cut(pen, .3, 1.5), .35, .05)
    for t, g in ((0., .8), (.95, .9), (1.72, .7), (1.92, 1.)):                   # the lamp comes on, and it is closer
        boom(t, 52, g)
        d = X(.07)
        add(t, band(len(d), 1500, 9000) * np.exp(-d * 60), .35)
    for s0, e0 in ((.7, .95), (1.5, 1.72), (1.79, 1.92)):
        d = X(e0 - s0)
        add(s0, np.sign(np.sin(2 * np.pi * 100 * d)) * (rg.random(len(d)) > .3) * (np.sin(2 * np.pi * 17 * d) > 0), .07)
        add(s0, cut(step, 0, .5, .3), .5, .3)
    atem = clip("atem")
    add(1.5, cut(atem, .2, 1.9, .05), .95, .25)
    add(3.2, cut(roar, .36, 2.02, .03), 1.15, .22)        # roar, cut off by one raised hand
    boom(3.2, 44, .9)
    d = X(1.45)
    add(3.25, band(len(d), 300, 2200) * np.sin(np.pi * d / 1.45) ** .6 * (.7 + .3 * np.sin(d * 90)), .13)
    d = X(.07)
    add(4.8, band(len(d), 200, 3000) * np.exp(-d * 60), .5, .3)                  # jaws shut
    add(5.0, cut(pen, .5, 1.0), .45, .05)
    add(5.1, speed(cut(win, .9, 1.5, .2), 1.5), .3, .2)
    for t in (5.5, 5.8):
        d = X(.09)
        add(t, band(len(d), 200, 2600) * np.exp(-d * 60), .22)
    for t in (6.68, 7.13):                                 # pen taps: here. see?
        d = X(.05)
        add(t, band(len(d), 1500, 7000) * np.exp(-d * 120), .3)
    add(7.78, cut(win, .35, 2.6, .4), .8, .3)
    add(8.2, cut(pen, .2, 1.9), .55, .05)
    add(10.23, cut(pen, 2.9, 3.45), .8, .05)
    d = X(.16)
    slap = band(len(d), 250, 6000) * np.exp(-d * 45) + .55 * np.sin(2 * np.pi * 120 * d) * np.exp(-d * 35)
    add(11.09, slap, .95, .3)
    add(11.35, speed(cut(win, .45, 1.6, .3), 1.12), .6, .3)
    add(12.233, cut(step, 0, 3.4, 1.), .6, .25)
    for t in (14.28, 14.58):
        d = X(.09)
        add(t, band(len(d), 200, 2600) * np.exp(-d * 60), .3)
    d = X(.8)
    add(14.48, np.sin(2 * np.pi * np.cumsum(420 + 60 * d) / SR) * .5 * np.sin(np.pi * d / .8) ** .3 + .3 * band(len(d), 900, 1500), .035)
    for t in (15.28, 15.33):
        d = X(.02)
        add(t, band(len(d), 2500, 9000) * np.exp(-d * 250), .6)
    add(15.41, cut(pen, .2, 1.25), .7, .05)
    boom(15.41, 54, .8)
    add(SLAP, slap, 1.3, .35)
    boom(SLAP, 50, .8)
    m = int(1.1 * SR)
    ir = rg.standard_normal(m) * np.exp(-np.arange(m) / SR * 4.5)
    N = n + m
    v = np.fft.irfft(np.fft.rfft(wet, N) * np.fft.rfft(ir, N), N)[:n]
    y += v / (np.abs(v).max() + 1e-9) * .28
    return np.tanh(y * 1.25).astype(np.float32)


def ticket():
    """The fine for the viewer."""
    from PIL import ImageDraw, ImageFilter
    im = Image.new("RGBA", (980, 1340), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((20, 20, 960, 1320), fill=(244, 238, 205, 255))
    d.rectangle((20, 20, 960, 230), fill=(190, 24, 20, 255))
    T = lambda x, y, s, z, c, a="lm": d.text((x, y), s, font=R.font(z), fill=c, anchor=a)
    ink, grey = (28, 26, 30), (120, 112, 96)
    T(490, 125, "VIOLATION", 120, (255, 250, 235), "mm")
    for y, a, b in ((300, "OFFENDER", "YOU"), (560, "OFFENCE", "STILL SCROLLING"), (820, "FINE", "1 FOLLOW")):
        T(80, y, a, 42, grey)
        z = 130
        while R.font(z).getlength(b) > 800:
            z -= 4
        T(80, y + 110, b, z, (190, 24, 20) if a == "FINE" else ink)
        d.line((80, y + 210, 900, y + 210), fill=(170, 160, 135), width=4)
    T(80, 1110, "NO EXCUSES.", 62, ink)
    for i in range(46):
        d.rectangle((80 + i * 18, 1190, 80 + i * 18 + 4 + i * 7 % 9, 1275), fill=ink)
    n = np.asarray(Image.fromarray((np.random.default_rng(2).random((27, 20)) * 255).astype("u1")).resize(im.size, 3), float) / 255
    a = np.asarray(im).astype(float)
    a[..., :3] *= (.86 + .2 * n)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype("u1"))


def draw(k):
    from PIL import ImageFilter
    t = k / FPS
    i = max(j for j, c in enumerate(CUT) if t >= c - 1e-6)
    m = min(k, int(SLAP * FPS))
    im = post.look(Image.open(B / "frames2" / f"{k:05d}.png" if k < 93 else B / "frames" / f"{m - D:05d}.png"), t, cam=CAM[i], seed=k)
    if t - CUT[i] < .06 and i:                            # picture jumps when the camera switches
        b = np.asarray(im).copy()
        r = np.random.default_rng(k)
        for _ in range(12):
            y0, h = r.integers(0, 1850), r.integers(8, 70)
            b[y0:y0 + h] = np.roll(b[y0:y0 + h], r.integers(-260, 260), 1) // 2 + r.integers(0, 90)
        im = Image.fromarray(b)
    if t < 3.13:
        R.text(im, 540, 180, "DON'T TURN AROUND.", 66, R.WHITE, 1, 14)
    if 15.4 <= t < SLAP:
        R.text(im, 540, 1500, "YOU'RE NEXT.", 130, R.YEL, R.pop(t - 15.4 + .07), 18, -2)
    u = t - SLAP
    if u >= -1e-6:
        g = ticket().rotate(3.5, resample=3, expand=True)
        s = [1.35, .97, 1.02][int(round(u * FPS))] if u * FPS < 2.5 else 1.
        g = g.resize((int(g.width * s), int(g.height * s)), 3)
        x, y = 540 - g.width // 2, 930 - g.height // 2
        sh = Image.new("L", im.size, 0)
        sh.paste(g.getchannel("A").point(lambda v: v * .75), (x + 22, y + 34))
        im = Image.composite(Image.new("RGB", im.size, (0, 0, 0)), im, sh.filter(ImageFilter.GaussianBlur(24)))
        im.paste(g, (x, y), g)
    return im


if __name__ == "__main__":
    s = sound()
    wav = R0 / "build" / "insp" / "ton.f32"
    s.tofile(wav)
    if os.environ.get("NUR_TON"):
        print([int(20 * np.log10(s[j * SR:(j + 1) * SR].std() + 1e-6)) for j in range(18)])
        sys.exit()
    from multiprocessing import Pool
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", str(wav), "-af", f"volume={os.environ.get('VOL', '0')}dB,aresample=192000,alimiter=limit=0.8:level=false,aresample=48000", "-ac", "2", "-r", "30", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(R0 / "inspektor-video.mp4")], stdin=subprocess.PIPE)
    with Pool(4) as q:
        for im in q.imap(draw, range(round(END * FPS)), 4):
            p.stdin.write(im.tobytes())
    p.stdin.close()
    print("fertig", p.wait())
