"""Cuts the two voice takes into lines, adds music + cartoon foley -> build/oma/audio.wav + lines.json (words, mouth envelope)."""
import json, subprocess, wave
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; B = H.parents[1] / "build" / "oma"; B.mkdir(parents=True, exist_ok=True)
SR, DUR = 48000, 31.0
N = int(SR * DUR); rng = np.random.default_rng(3)
# who, final start, source in/out, tempo, words with source times
L = [("boy", .10, .10, 4.22, 1.07, [("Oma,", .144, .4), ("guck", .48, .64), ("mal!", .76, 1), ("Mega-Trend!", 1.12, 1.84), ("Du", 1.92, 1.96), ("schnipst", 2, 2.32), ("einmal,", 2.4, 2.76), ("und", 2.8, 3.04), ("zack:", 3.12, 3.4), ("neuer", 3.52, 3.76), ("Look!", 3.88, 4.16)]),
 ("oma", 4.25, .2, 4.62, 1, [("Schnipsen?", .24, 1.1), ("Junge,", 1.44, 2.16), ("das", 2.24, 2.32), ("konnte", 2.4, 2.56), ("ich", 2.64, 2.72), ("schon", 2.76, 2.88), ("1962.", 2.92, 4.5)]),
 ("boy", 9.35, 5.08, 6.88, 1.07, [("Hä?!", 5.2, 5.6), ("Wo", 5.92, 6), ("ist", 6.04, 6.08), ("mein", 6.16, 6.32), ("Hoodie?", 6.36, 6.85)]),
 ("oma", 11.1, 5.6, 8.14, 1, [("In", 5.73, 5.76), ("der", 5.84, 5.92), ("Wäsche.", 6, 6.5), ("Der", 6.88, 6.96), ("hat", 7.04, 7.12), ("gestunken.", 7.2, 8.05)]),
 ("boy", 14.5, 8.22, 10.15, 1.07, [("Oma,", 8.32, 8.88), ("ich", 8.96, 9.04), ("bin", 9.12, 9.28), ("satt!", 9.44, 10.05)]),
 ("oma", 16.35, 8.86, 10.74, 1, [("Satt", 9.02, 9.28), ("ist", 9.36, 9.6), ("kein", 9.68, 9.92), ("Argument!", 10, 10.68)]),
 ("boy", 19.2, 11.1, 12.64, 1.07, [("Boah,", 11.25, 11.56), ("das", 11.6, 11.76), ("muss", 11.84, 11.92), ("ich", 12, 12.08), ("filmen!", 12.16, 12.6)]),
 ("boy", 21.7, 13.66, 15.56, 1.07, [("Ist", 13.75, 13.84), ("das ...", 13.92, 14.25), ("eine", 14.56, 14.72), ("Kartoffel?", 14.76, 15.5)]),
 ("oma", 23.6, 11.44, 13.27, 1, [("Am", 11.52, 11.6), ("Tisch", 11.68, 12), ("ist", 12.08, 12.24), ("Handyverbot.", 12.32, 13.2)]),
 ("oma", 25.75, 14.02, 17.86, 1, [("Und", 14.08, 14.24), ("du", 14.28, 14.32), ("da", 14.4, 14.48), ("draußen?", 14.56, 15.1), ("Hast", 15.44, 15.68), ("du", 15.76, 15.84), ("heute", 15.92, 16.16), ("schon", 16.2, 16.32), ("was", 16.44, 16.56), ("Richtiges", 16.6, 17.04), ("gegessen?", 17.12, 17.84)])]
SN = [8.85, 13.85, 18.4, 20.75, 29.75]                 # Oma's snaps
voice, music, fx = np.zeros(N), np.zeros(N), np.zeros(N)
def add(b, t, s, v=1.0):
    i = int(t * SR); s = s[:max(0, N - i)]; b[i:i + len(s)] += s * v
out = []
for who, st, a, b, tempo, ws in L:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-to", str(b), "-i", str(H / "voice" / f"{who}.mp3"), "-af", f"atempo={tempo},highpass=f=90", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float); f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    loud = np.abs(x) > .02; x = x / np.sqrt(np.mean(x[loud] ** 2)) * .15; add(voice, st, x)
    out.append(dict(who=who, start=st, end=st + len(x) / SR, words=[[w, round(st + (p - a) / tempo, 3), round(st + (q - a) / tempo, 3)] for w, p, q in ws]))
hop = SR // 60; e = np.sqrt(np.mean(voice[:N // hop * hop].reshape(-1, hop) ** 2, 1)); e = np.convolve(e, [.25, .5, .25], "same")
(B / "lines.json").write_text(json.dumps(dict(dur=DUR, snaps=SN, lines=out, env=[round(float(v), 3) for v in np.clip(e / .2, 0, 1)])))

def tt(d): return np.arange(int(d * SR)) / SR
def band(x, lo, hi): f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); f[(q < lo) | (q > hi)] = 0; return np.fft.irfft(f, len(x))
def ns(d): return rng.normal(size=int(d * SR))
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
def pizz(m, d=.3): t = tt(d); return sum(np.sin(2 * np.pi * mid(m) * k * t) * np.exp(-t * (9 + 5 * k)) / k for k in (1, 2, 3, 4)) * np.minimum(1, t * 500)
def tuba(m, d=.3): t = tt(d); return np.tanh(2 * sum(np.sin(2 * np.pi * mid(m) * k * t) / k ** 1.3 for k in (1, 2, 3))) * np.minimum(1, t * 60) * np.minimum(1, (d - t) * 25) * .5
def snap(big=1):
    d = .16; t = tt(d); s = band(ns(d), 1300, 5500) * np.exp(-t * 70) * 1.6 + np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 85)
    r = np.zeros(int(.9 * SR)); r[:len(s)] += s
    if big:
        for k in range(1, 14): i = int(.045 * k * SR * (1 + .07 * (k % 3))); q = r[i:i + len(s)]; q += s[:len(q)] * .42 * .78 ** k
        t = tt(.5); r[:len(t)] += np.sin(2 * np.pi * (42 * t + 6 * (1 - np.exp(-t * 20)))) * np.exp(-t * 8) * 1.1
    return r
def poof(): d = .6; t = tt(d); return band(ns(d), 200, 2600) * np.minimum(1, t * 60) * np.exp(-t * 8) * .8
def clank(f): t = tt(.35); return sum(np.sin(2 * np.pi * f * r * t) * np.exp(-t * (14 + 4 * r)) for r in (1, 2.76, 5.4)) * .4
def thud(): t = tt(.16); return np.sin(2 * np.pi * (95 * t - 120 * t * t)) * np.exp(-t * 26)
def whoosh(d=.3): t = tt(d); return band(ns(d), 400, 4000) * np.sin(np.pi * t / d) ** 3
# oompah in A minor / E, 126 BPM; the music stops dead for the jokes
bt = 60 / 126; ch = [(45, (57, 60, 64)), (40, (56, 59, 64)), (45, (57, 60, 64)), (41, (57, 60, 65)), (45, (57, 60, 64)), (40, (56, 59, 62))]
mel = [69, 0, 72, 71, 69, 0, 64, 0, 68, 0, 71, 69, 68, 0, 64, 0, 69, 0, 72, 76, 74, 72, 71, 69, 65, 0, 69, 72, 71, 0, 69, 0]
mute = [(2.95, 4.3), (8.55, 9.2), (11.0, 11.2), (13.6, 14.05), (18.15, 18.6), (20.55, 23.6), (29.5, 32)]
ok = lambda t: not any(a <= t < b for a, b in mute)
for b in range(int(DUR / bt)):
    t = b * bt; r, c = ch[(b // 4) % 6]
    if ok(t): (add(music, t, tuba(r - (5 if b % 4 == 2 else 0)), .5) if b % 2 == 0 else [add(music, t, pizz(n), .26) for n in c]); add(music, t, band(ns(.04), 6000, 14000) * np.exp(-tt(.04) * 90), .12)
    for h in (0, .5):
        m = mel[(b * 2 + int(h * 2)) % 32]
        if m and ok(t + h * bt): add(music, t + h * bt, pizz(m + 12, .35), .2)
for s in SN: add(fx, s, snap(), 1.0); add(fx, s + .17, poof(), .55); add(fx, s - .3, whoosh(.3), .3)
add(fx, 2.92, snap(0), .6); t = tt(.5); add(fx, 3.25, np.sign(np.sin(2 * np.pi * (190 * t - 90 * t * t))) * np.exp(-t * 7), .1)
for k in range(3):                                      # crickets after his failed snap
    t = tt(.16); add(fx, 3.72 + k * .19, np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 28 * t) > 0) * np.sin(np.pi * t / .16), .1)
t = tt(1.5); add(fx, 7.0, band(ns(1.5), 2000, 9000) * (rng.random(len(t)) > .996) * 3 + band(ns(1.5), 300, 5000) * .06, .5)
t = tt(2.3); add(fx, 11.2, np.sign(np.sin(2 * np.pi * (175 * t + 3 * np.sin(2 * np.pi * 2.1 * t)))) * (.5 + .5 * np.sin(2 * np.pi * 1.3 * t)), .035)
for k in range(8): add(fx, 14.12 + k * .075, thud(), .55); add(fx, 14.13 + k * .075, clank(700 + 170 * (k * 5 % 7)), .22)
for k in range(14): add(fx, 18.62 + k * .05, thud(), .5); add(fx, 18.63 + k * .05, clank(600 + 150 * (k * 5 % 8)), .2)
t = tt(.22); add(fx, 21.15, np.sin(2 * np.pi * (300 * t + 900 * t * t)) * np.exp(-t * 9), .5)
for k in range(5): add(fx, 21.1 + k * .5, clank(2100 if k % 2 else 1700)[:2400], .12)
t = tt(4); add(fx, 25.7, (np.sin(2 * np.pi * 55 * t) + np.sin(2 * np.pi * 58.3 * t)) * np.minimum(1, t / 3) * np.minimum(1, (4 - t) * 8), .16)
add(fx, 30.28, thud(), 1.3); add(fx, 30.29, clank(820), .5); add(fx, 30.1, whoosh(.2), .5)
env = np.convolve(np.abs(voice), np.ones(4800) / 4800, "same"); duck = 1 - .5 * np.clip(env / .05, 0, 1)
mix = np.tanh((voice + music * .2 * duck + fx * .34) * 1.1); n = int(.05 * SR); mix[-n:] *= np.linspace(1, 0, n)
with wave.open(str(B / "raw.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).clip(-32767, 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(B / "raw.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", str(B / "audio.wav")], check=True)
for o in out: print(o["who"], o["start"], round(o["end"], 2), " ".join(w[0] for w in o["words"]))
