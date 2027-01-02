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
SR, FPS, END = 48000, 15, 15.0
CUT = [0, 2.6, 6.0, 8.4, 10.5, 12.2]
CAM = ["CAM 04", "CAM 02", "CAM 04", "CAM 02", "CAM 04", "CAM 04"]
F = Path(sys.argv[1]) if len(sys.argv) > 1 else R0 / "build" / "insp" / "frames"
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
    add(0, cut(roar, .36, 3.4, .5), .85, .35)
    sub = X(1.5)
    add(0, np.sin(2 * np.pi * (46 - 8 * sub) * sub) * np.exp(-sub * 2), .45)
    for k in range(5):                                    # his calm steps
        d = X(.09)
        add(.25 + k * .5, band(len(d), 200, 2600) * np.exp(-d * 60), .22 if k > 1 else .1)
    add(2.62, speed(cut(roar, .36, 3.0, .5), .92), 1., .3)
    add(2.62, np.sin(2 * np.pi * 41 * sub) * np.exp(-sub * 1.6), .5)
    d = X(1.3)
    add(2.8, band(len(d), 300, 2200) * np.sin(np.pi * d / 1.3) ** .6 * (.7 + .3 * np.sin(d * 90)), .13)          # wind on the paper
    for t in (4.95, 5.4):                                  # pen taps: here. see?
        d = X(.05)
        add(t, band(len(d), 1500, 7000) * np.exp(-d * 120), .3)
    add(6.05, cut(win, .35, 2.6, .4), .8, .3)
    add(6.5, cut(pen, .2, 1.9), .55, .05)
    add(8.5, cut(pen, 2.9, 3.45), .8, .05)
    d = X(.16)
    add(9.36, band(len(d), 250, 6000) * np.exp(-d * 45), .9, .3)                                                  # slap
    add(9.36, np.sin(2 * np.pi * 120 * d) * np.exp(-d * 35), .5)
    add(9.62, speed(cut(win, .45, 1.6, .3), 1.12), .6, .3)
    add(10.5, cut(step, 0, 3.4, 1.), .6, .25)
    for t in (12.55, 12.85):
        d = X(.09)
        add(t, band(len(d), 200, 2600) * np.exp(-d * 60), .3)
    d = X(.8)
    add(12.75, np.sin(2 * np.pi * np.cumsum(420 + 60 * d) / SR) * .5 * np.sin(np.pi * d / .8) ** .3 + .3 * band(len(d), 900, 1500), .035)   # zoom motor
    for t in (13.55, 13.6):
        d = X(.02)
        add(t, band(len(d), 2500, 9000) * np.exp(-d * 250), .6)
    add(13.68, cut(pen, .2, 1.0), .7, .05)
    add(13.68, np.sin(2 * np.pi * 52 * sub) * np.exp(-sub * 2.2) + .4 * np.sin(2 * np.pi * 55 * 1.06 * sub) * np.exp(-sub * 2), .7, .4)
    add(14.86, band(int(.14 * SR), 500, 9000), .3)
    m = int(1.1 * SR)
    ir = rg.standard_normal(m) * np.exp(-np.arange(m) / SR * 4.5)
    N = n + m
    v = np.fft.irfft(np.fft.rfft(wet, N) * np.fft.rfft(ir, N), N)[:n]
    y += v / (np.abs(v).max() + 1e-9) * .28
    return np.tanh(y * 1.25).astype(np.float32)


def draw(k):
    t = k / FPS
    i = max(j for j, c in enumerate(CUT) if t >= c - 1e-6)
    im = post.look(Image.open(F / f"{k:05d}.png"), t, cam=CAM[i], seed=k)
    a = t - CUT[i]
    g = a < .06 and i or t > 14.85
    if g:                                                 # picture jumps when the camera switches
        b = np.asarray(im).copy()
        r = np.random.default_rng(k)
        for _ in range(26 if t > 14.85 else 12):
            y0, h = r.integers(0, 1850), r.integers(8, 70)
            b[y0:y0 + h] = np.roll(b[y0:y0 + h], r.integers(-260, 260), 1) // 2 + r.integers(0, 90)
        im = Image.fromarray(b)
    if t < 2.5:
        R.text(im, 540, 180, "NOBODY PARKS HERE.", 66, R.WHITE, 1, 14)
    if 13.7 <= t < 14.85:
        R.text(im, 540, 1500, "YOU'RE NEXT.", 140, R.YEL, R.pop(t - 13.7 + .07), 18, -2)
    return im


if __name__ == "__main__":
    s = sound()
    wav = R0 / "build" / "insp" / "ton.f32"
    s.tofile(wav)
    if os.environ.get("NUR_TON"):
        print([int(20 * np.log10(s[j * SR:(j + 1) * SR].std() + 1e-6)) for j in range(15)])
        sys.exit()
    from multiprocessing import Pool
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", str(wav), "-af", f"volume={os.environ.get('VOL', '0')}dB,aresample=192000,alimiter=limit=0.8:level=false,aresample=48000", "-ac", "2", "-r", "30", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(R0 / "inspektor-video.mp4")], stdin=subprocess.PIPE)
    with Pool(4) as q:
        for im in q.imap(draw, range(int(END * FPS)), 4):
            p.stdin.write(im.tobytes())
    p.stdin.close()
    print("fertig", p.wait())
