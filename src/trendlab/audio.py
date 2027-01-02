"""120 BPM beat + finger snaps + whooshes, ducked under the voice -> build/trendlab/audio.wav"""
import json, subprocess, wave
from pathlib import Path
import numpy as np
B = Path(__file__).resolve().parents[2] / "build" / "trendlab"
SR, DUR = 48000, 15.0
N = int(SR * DUR); rng = np.random.default_rng(7)
music, fx, voice = np.zeros(N), np.zeros(N), np.zeros(N)

def add(buf, t, s, v=1.0):
    i = int(t * SR); s = s[:max(0, N - i)]; buf[i:i + len(s)] += s * v
def tt(d): return np.arange(int(d * SR)) / SR
def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); f[(q < lo) | (q > hi)] = 0; return np.fft.irfft(f, len(x))
def kick(): t = tt(.28); return np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 28)))) * np.exp(-t * 13)
def clap(): t = tt(.2); return band(rng.normal(size=len(t)), 900, 7000) * (np.exp(-t * 26) + .6 * np.exp(-np.abs(t - .012) * 300)) * .7
def hat(d=.05): t = tt(d); return band(rng.normal(size=len(t)), 7000, 16000) * np.exp(-t * 70)
def snap():
    t = tt(.16); s = band(rng.normal(size=len(t)), 1500, 5200) * np.exp(-t * 75) * 1.5
    s += np.sin(2 * np.pi * 2150 * t) * np.exp(-t * 95) * .9
    r = np.zeros(int(.3 * SR)); r[:len(s)] += s
    for d, v in ((.021, .35), (.043, .22), (.071, .12)): i = int(d * SR); r[i:i + len(s)] += s * v
    return r
def whoosh(d=.34): t = tt(d); return band(rng.normal(size=len(t)), 500, 5000) * np.sin(np.pi * t / d) ** 3
def tone(f, d, k=6, h=(1, .5, .25)): t = tt(d); return sum(a * np.sin(2 * np.pi * f * (i + 1) * t) for i, a in enumerate(h)) * np.exp(-t * k) * np.minimum(1, t * 300)
def thud(): t = tt(.12); return np.sin(2 * np.pi * 120 * t) * np.exp(-t * 40) + band(rng.normal(size=len(t)), 300, 2500) * np.exp(-t * 60) * .5

mid = lambda m: 440 * 2 ** ((m - 69) / 12)
roots = [45, 41, 48, 43]                       # Am F C G, 1.5 s each so that a part = 2 chords
for b in range(30):
    t = b * .5; drop = 6 <= t < 7              # thin out before the first snap
    if not drop: add(music, t, kick(), .8)
    if b % 2 and not 7 <= t < 9: add(music, t, clap(), .35)
    for q in range(4): add(music, t + q * .125, hat(), .22 if q == 2 else .1)
    r = roots[int(t / 1.5) % 4]
    if not drop:
        for q in (.25, .375): add(music, t + q, tone(mid(r - 12), .16, 9), .32)
    ch = [r + 12, r + 15 if r == 45 else r + 16, r + 19, r + 24]
    for q, n in ((0, 0), (.125, 2), (.25, 3), (.375, 1)): add(music, t + q, tone(mid(ch[n] + 12), .22, 14, (1, .25, .1)), .10)
for s in (7, 7.5, 8, 8.5): add(fx, s, snap(), .95)
for c in (3, 6, 9, 12): add(fx, c - .24, whoosh(), .5)
for c in (3.55, 4.0, 4.46): add(fx, c, thud(), .7)
for i, c in enumerate((4.46, 4.53, 4.6, 4.67)): add(fx, c, tone(mid(76 + [0, 3, 7, 12][i]), .3, 12), .16)
for c in (9.5, 10, 10.5, 11, 11.25, 11.5, 11.75): add(fx, c - .07, whoosh(.14), .3)
for i in range(12): add(fx, 13.8 + i * .55 / 12, hat(.03), .28)
add(fx, 13.55, tone(mid(84), .3, 10), .16)

for i, r in enumerate(json.loads((B / "timings.json").read_text())):
    w = wave.open(str(B / f"v{i}.wav")); a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
    add(voice, r["start"], a / np.sqrt(np.mean(a ** 2)) * .13)
env = np.convolve(np.abs(voice), np.ones(4800) / 4800, "same"); duck = 1 - .55 * np.clip(env / .05, 0, 1)
mix = voice + music * .30 * duck + fx * .34
mix[-int(.04 * SR):] *= np.linspace(1, 0, int(.04 * SR))
mix = np.tanh(mix * 1.1)
raw = B / "raw.wav"
with wave.open(str(raw), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).clip(-32767, 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", str(B / "audio.wav")], check=True)
