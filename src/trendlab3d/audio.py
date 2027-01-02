"""Phonk-house at 120 BPM: sidechained 808, cowbell hook, risers and impacts on every scene change.
Everything is synthesised. Voice comes from ../trendlab/tts.py -> build/trendlab3d/audio.wav"""
import json, subprocess, wave
from pathlib import Path
import numpy as np
B = Path(__file__).resolve().parents[2] / "build"
OUT = B / "trendlab3d"; OUT.mkdir(parents=True, exist_ok=True)
SR, N = 48000, 48000 * 15
rng = np.random.default_rng(3)
drums, bass, lead, fx = (np.zeros((N, 2)) for _ in range(4)); voice = np.zeros(N)

def tt(d): return np.arange(int(d * SR)) / SR
def add(buf, t, s, v=1.0, pan=0.0):
    i = int(round(t * SR)); s = np.asarray(s)
    if i < 0: s, i = s[-i:], 0
    s = s[:max(0, N - i)]
    buf[i:i + len(s)] += (s * v)[:, None] * [np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414]
def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(f / (1 + (lo / np.maximum(q, 1)) ** 6) / (1 + (q / hi) ** 6), len(x))
nz = lambda d: rng.normal(size=int(d * SR))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def kick(): t = tt(.34); return np.tanh(2.2 * np.sin(2 * np.pi * (50 * t + 7.5 * (1 - np.exp(-t * 34)))) * np.exp(-t * 9)) + band(nz(.34), 2000, 9000) * np.exp(-t * 300) * .5
def clap(): t = tt(.26); return band(nz(.26), 900, 9000) * (np.exp(-t * 20) * .7 + sum(np.exp(-np.abs(t - d) * 420) for d in (.0, .011, .023)) * .7)
def hat(d=.05, k=75): t = tt(d); return band(nz(d), 7500, 17000) * np.exp(-t * k)
def b808(m, d): t = tt(d); return np.tanh(2.6 * np.sin(2 * np.pi * (hz(m) * t + .5 * (1 - np.exp(-t * 40)))) * np.exp(-t * 2.2)) * np.minimum(1, (d - t) * 60)
def bell(m, d=.22):  # cowbell: two detuned squares through a band-pass
    t = tt(d); f = hz(m); return band(np.sign(np.sin(2 * np.pi * f * t)) + np.sign(np.sin(2 * np.pi * f * 1.483 * t)) * .7, 500, 5200) * np.exp(-t * 13)
def snap():
    t = tt(.3); s = band(nz(.3), 1400, 6500) * np.exp(-t * 80) * 1.6 + np.sin(2 * np.pi * 2250 * t) * np.exp(-t * 90); o = s.copy()
    for d, v in ((.017, .4), (.036, .28), (.061, .18), (.1, .1)): i = int(d * SR); o[i:] += s[:-i] * v
    return o
def riser(d): t = tt(d); u = t / d; n = nz(d); return (band(n, 300, 2500) * (1 - u) + band(n, 2500, 14000) * u) * u ** 2.5 + .25 * np.sin(2 * np.pi * (200 * t + 900 * t ** 3 / (3 * d * d))) * u ** 3
def boom(): t = tt(1.1); return np.tanh(3 * np.sin(2 * np.pi * (38 * t + 11 * (1 - np.exp(-t * 9)))) * np.exp(-t * 3.6)) + band(nz(1.1), 200, 6000) * np.exp(-t * 9) * .45
def whoosh(d): t = tt(d); return band(nz(d), 500, 7000) * np.sin(np.pi * t / d) ** 2
def plink(m, d=.3): t = tt(d); return (np.sin(2 * np.pi * hz(m) * t) + .3 * np.sin(4 * np.pi * hz(m) * t)) * np.exp(-t * 12)

root = [33, 33, 29, 31, 33, 33, 36, 31, 29, 31]                                  # one per 1.5 s
hook = [(0, 69), (.25, 69), (.5, 72), (.75, 69), (1.0, 76), (1.25, 74), (1.375, 72)]
gap = lambda t: 2.5 <= t < 3 or 6.5 <= t < 7 or 11.875 <= t < 12 or 14.5 <= t < 14.75   # breath before a drop
for i in range(30):
    t = i * .5
    if not gap(t): add(drums, t, kick(), .95)
    if i % 2 and not gap(t): add(drums, t, clap(), .42)
    for q in range(4):
        if not gap(t + q * .125): add(drums, t + q * .125, hat(.12, 30) if q == 2 else hat(), .26 if q == 2 else .12, pan=.25 * (-1) ** q)
    if t >= 9 and i % 2: [add(drums, t + .25 + k / 24, hat(.03), .16, pan=-.4 + k * .15) for k in range(6)]
for b, m in enumerate(root):
    for q, d in ((0, .42), (.5, .2), (.75, .4), (1.25, .24)):
        if not gap(b * 1.5 + q): add(bass, b * 1.5 + q, b808(m, d), .5)
    for q, n in hook:
        if not gap(b * 1.5 + q): add(lead, b * 1.5 + q, bell(n + (m - 33 if m != 36 else 3) % 12 - (12 if (m - 33) % 12 > 6 else 0)), .15 if b < 6 else .19, pan=.3 * np.sin(q * 9 + b))
sc = np.ones(N)                                                               # sidechain pump
for i in range(30):
    if not gap(i * .5): a = int(i * .5 * SR); e = 1 - .85 * np.exp(-tt(.5) * 11); sc[a:a + len(e)] = e
for c, d in ((3, .55), (6, .5), (7, .5), (9, .35), (12, .4), (15, .5)): add(fx, c - d, riser(d), .42)
for c in (0, 3, 7, 9, 12): add(fx, c, boom(), .42)
add(fx, 6, boom(), .25); add(fx, 14.5, whoosh(.45), .5)
for s in (7, 7.5, 8, 8.5): add(fx, s, snap(), 1.1, pan=.15); add(fx, s + .01, plink(81 + int((s - 7) * 6), .35), .2)
for s in (7.42, 7.92, 8.42, 8.84): add(fx, s - .1, whoosh(.2), .35)
for s in (3.55, 4.0, 4.46): t = tt(.16); add(fx, s, np.sin(2 * np.pi * (95 * t + 2 * (1 - np.exp(-t * 60)))) * np.exp(-t * 24) + band(nz(.16), 400, 5000) * np.exp(-t * 60) * .8, .8)
for i in range(4): add(fx, 4.46 + i * .06, plink([81, 84, 88, 93][i]), .2, pan=-.5 + i * .33)
for s in (9.5, 10, 10.5, 11, 11.25, 11.5, 11.75): add(fx, s - .08, whoosh(.16), .4)
for i in range(11): add(fx, 13.72 + i * .05, band(nz(.02), 2000, 9000) * np.exp(-tt(.02) * 220), .5)
add(fx, 14.36, plink(93, .25), .25)

for i, r in enumerate(json.loads((B / "trendlab/timings.json").read_text())):
    w = wave.open(str(B / f"trendlab/v{i}.wav")); a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
    a = band(a, 110, 15000); a = a / np.sqrt(np.mean(a ** 2)) * .15; a = np.tanh(a * 1.6) / 1.25          # light compression
    k = int(r["start"] * SR); voice[k:k + len(a)] += a[:N - k]
env = np.convolve(np.abs(voice), np.ones(5760) / 5760, "same"); duck = (1 - .5 * np.clip(env / .05, 0, 1))[:, None]
mix = (drums * .30 + (bass * .34 + lead * 1.0) * sc[:, None]) * duck + fx * .26 * (1 - .25 * np.clip(env / .05, 0, 1))[:, None] + voice[:, None] * 1.15
mix = np.tanh(mix * 1.25); mix[-480:] *= np.linspace(1, 0, 480)[:, None]
with wave.open(str(OUT / "raw.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 31000).clip(-32767, 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(OUT / "raw.wav"), "-af", "loudnorm=I=-13:TP=-1.2:LRA=9", "-ar", "48000", str(OUT / "audio.wav")], check=True)
v = np.sqrt(np.mean(voice[voice != 0] ** 2)) * 1.15; m = mix - np.tanh(voice[:, None] * 1.4); on = env > .02
print("voice/music dB while speaking: %.1f" % (20 * np.log10(v / np.sqrt(np.mean(m[on] ** 2)))))
