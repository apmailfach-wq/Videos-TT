"""Cuts the two voice takes into lines, adds music + cartoon foley -> build/oma/audio.wav + lines.json (words, mouth envelope)."""
import json, subprocess, wave
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; B = H.parents[1] / "build" / "oma-action"; B.mkdir(parents=True, exist_ok=True)
SR, DUR = 48000, 27.4
N = int(SR * DUR); rng = np.random.default_rng(3)
# who, final start, source in/out, tempo, words with source times
L = [("boy", .05, .1, 1.06, 1.1, [("Oma,", .144, .4), ("guck", .48, .64), ("mal!", .76, 1)]),
 ("boy", .95, 1.87, 4.22, 1.12, [("Du", 1.92, 1.96), ("schnipst", 2, 2.32), ("einmal,", 2.4, 2.76), ("und", 2.8, 3.04), ("zack:", 3.12, 3.4), ("neuer", 3.52, 3.76), ("Look!", 3.88, 4.16)]),
 ("oma", 3.2, .2, 1.12, 1.05, [("Schnipsen?", .24, 1.05)]),
 ("oma", 4.75, 1.36, 4.62, 1.08, [("Junge,", 1.44, 2.16), ("das", 2.24, 2.32), ("konnte", 2.4, 2.56), ("ich", 2.64, 2.72), ("schon", 2.76, 2.88), ("1962.", 2.92, 4.5)]),
 ("boy", 8.0, 5.08, 6.88, 1.08, [("Hä?!", 5.2, 5.6), ("Wo", 5.92, 6), ("ist", 6.04, 6.08), ("mein", 6.16, 6.32), ("Hoodie?", 6.36, 6.85)]),
 ("oma", 9.72, 5.6, 8.14, 1.06, [("In", 5.73, 5.76), ("der", 5.84, 5.92), ("Wäsche.", 6, 6.5), ("Der", 6.88, 6.96), ("hat", 7.04, 7.12), ("gestunken.", 7.2, 8.05)]),
 ("boy", 13.0, 8.22, 10.15, 1.1, [("Oma,", 8.32, 8.88), ("ich", 8.96, 9.04), ("bin", 9.12, 9.28), ("satt!", 9.44, 10.05)]),
 ("oma", 14.75, 8.86, 10.74, 1.04, [("Satt", 9.02, 9.28), ("ist", 9.36, 9.6), ("kein", 9.68, 9.92), ("Argument!", 10, 10.68)]),
 ("boy", 16.6, 11.1, 12.64, 1.08, [("Boah,", 11.25, 11.56), ("das", 11.6, 11.76), ("muss", 11.84, 11.92), ("ich", 12, 12.08), ("filmen!", 12.16, 12.6)]),
 ("boy", 18.75, 13.66, 15.56, 1.07, [("Ist", 13.75, 13.84), ("das ...", 13.92, 14.25), ("eine", 14.56, 14.72), ("Kartoffel?", 14.76, 15.5)]),
 ("oma", 20.5, 11.44, 13.27, 1.05, [("Am", 11.52, 11.6), ("Tisch", 11.68, 12), ("ist", 12.08, 12.24), ("Handyverbot.", 12.32, 13.2)]),
 ("oma", 22.5, 14.02, 17.86, 1.06, [("Und", 14.08, 14.24), ("du", 14.28, 14.32), ("da", 14.4, 14.48), ("draußen?", 14.56, 15.1), ("Hast", 15.44, 15.68), ("du", 15.76, 15.84), ("heute", 15.92, 16.16), ("schon", 16.2, 16.32), ("was", 16.44, 16.56), ("Richtiges", 16.6, 17.04), ("gegessen?", 17.12, 17.84)])]
SN = [4.2, 12.25, 18.05, 22.2, 26.2]
voice, music, fx = np.zeros(N), np.zeros(N), np.zeros(N)
def add(b, t, s, v=1.0):
    i = int(t * SR); s = s[:max(0, N - i)]; b[i:i + len(s)] += s * v
out = []
for who, st, a, b, tempo, ws in L:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-to", str(b), "-i", str(H.parent / "oma" / "voice" / f"{who}.mp3"), "-af", f"atempo={tempo},highpass=f=90", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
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
def kick(): t = tt(.3); return np.sin(2 * np.pi * (46 * t + 8 * (1 - np.exp(-t * 30)))) * np.exp(-t * 11)
def clap(): t = tt(.2); return band(ns(.2), 900, 7500) * np.exp(-t * 24)
def hat(k=80): return band(ns(.06), 6500, 15000) * np.exp(-tt(.06) * k)
def stab(ms, d=.2):
    t = tt(d); x = sum(2 * ((mid(m) * q * t) % 1) - 1 for m in ms for q in (1, 1.006)); return band(x, 150, 4200) * np.exp(-t * 11) * np.minimum(1, t * 300) * .16
def b808(m, d=.42): t = tt(d); return np.tanh(2.2 * np.sin(2 * np.pi * (mid(m) * t + 1.2 * (1 - np.exp(-t * 35))))) * np.exp(-t * 4) * np.minimum(1, (d - t) * 30)
# section: start, end, bpm, style
SEC = [(0, 2.05, 126, "oom"), (4.3, 7.7, 140, "trap"), (8.0, 12.05, 126, "oom"), (12.9, 18.0, 168, "chase"), (20.4, 22.0, 126, "oom"), (22.2, 26.1, 126, "disco")]
ch = [(45, (57, 60, 64)), (41, (57, 60, 65)), (48, (55, 60, 64)), (40, (56, 59, 64))]
mel = [69, 0, 72, 71, 69, 0, 64, 0, 68, 0, 71, 69, 68, 0, 64, 0, 69, 0, 72, 76, 74, 72, 71, 69, 65, 0, 69, 72, 71, 0, 69, 0]
for a, z, bpm, st in SEC:
    bt = 60 / bpm
    for b in range(int((z - a) / bt + .01)):
        t = a + b * bt; r, c = ch[(b // 4) % 4]
        if st in ("oom", "chase"):
            add(music, t, tuba(r - (5 if b % 4 == 2 else 0), bt * .6), .55); [add(music, t + bt / 2, pizz(n, .2), .3) for n in c]; add(music, t + bt / 2, hat(), .2)
        if st == "chase": add(music, t, kick(), .75); add(music, t + bt / 2, clap(), .28); add(music, t + bt / 2, stab([n + 12 for n in c], .12), .5)
        if st == "trap":
            if b % 2 == 0: add(music, t, b808(r - 12), .8)
            if b % 4 == 2: add(music, t, clap(), .6)
            for q in range(4): add(music, t + q * bt / 4, hat(), .2)
        if st == "disco":
            add(music, t, kick(), 1); add(music, t + bt / 2, hat(35), .35); add(music, t + bt / 2, b808(r, bt * .45), .5); add(music, t + bt * .5, stab([n + 12 for n in c]), 1); b % 2 and add(music, t, clap(), .6)
        for h in (0, .5):
            m = mel[(b * 2 + int(h * 2)) % 32]
            if m: add(music, t + h * bt, pizz(m + 12, .35) if st != "disco" else stab([m + 12], .16) * 2, .26)
for s in SN: add(fx, s, snap(), 1.1); add(fx, s + .05, poof(), .5); add(fx, s - .3, whoosh(.3), .35)
add(fx, 2.07, snap(0), .6); t = tt(.45); add(fx, 2.3, np.sign(np.sin(2 * np.pi * (190 * t - 90 * t * t))) * np.exp(-t * 7), .1)
t = tt(3.3); w = band(ns(3.3), 250, 2400) * (.6 + .4 * np.sin(2 * np.pi * 2.6 * t)) * np.minimum(1, t * 6) * np.minimum(1, (3.3 - t) * 4); add(fx, 4.35, w, .32)
add(fx, 7.7, thud(), 1.2); add(fx, 7.72, clank(500), .3)
add(fx, 9.5, whoosh(.4), .5); t = tt(2.2); add(fx, 9.9, np.sign(np.sin(2 * np.pi * (175 * t + 3 * np.sin(2 * np.pi * 2.1 * t)))) * (.5 + .5 * np.sin(2 * np.pi * 1.3 * t)), .035)
t = tt(.4); add(fx, 12.3, np.sin(2 * np.pi * (700 * t - 600 * t * t)) * np.minimum(1, t * 20), .14); add(fx, 12.62, kick(), 1.8); add(fx, 12.62, band(ns(.5), 60, 900) * np.exp(-tt(.5) * 9), .9)
t = tt(5.1); add(fx, 12.95, band(ns(5.1), 40, 260) * (.7 + .3 * np.sin(2 * np.pi * 5 * t)) * np.minimum(1, t * 4) * np.minimum(1, (5.1 - t) * 10), .9)
for k in range(22): add(fx, 13.1 + k * .22, clank(600 + 140 * (k * 5 % 8)), .09); add(fx, 13 + k * .22, thud(), .25)
t = tt(.35); add(fx, 18.05, band(ns(.35), 1800, 3800) * np.exp(-t * 6), .3); t = tt(.22); add(fx, 18.3, np.sin(2 * np.pi * (300 * t + 900 * t * t)) * np.exp(-t * 9), .5)
for k in range(8): add(fx, 18.28 + k * .05, clank(700 + 170 * (k * 5 % 7)), .2)
add(fx, 26.56, thud(), 1.5); add(fx, 26.57, clank(820), .5); add(fx, 26.56, kick(), 1.2); add(fx, 26.3, whoosh(.25), .5)
env = np.convolve(np.abs(voice), np.ones(4800) / 4800, "same"); duck = 1 - .5 * np.clip(env / .05, 0, 1)
mix = np.tanh((voice + music * .24 * duck + fx * .34) * 1.1); n = int(.05 * SR); mix[-n:] *= np.linspace(1, 0, n)
with wave.open(str(B / "raw.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32000).clip(-32767, 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(B / "raw.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", str(B / "audio.wav")], check=True)
for o in out: print(o["who"], o["start"], round(o["end"], 2), " ".join(w[0] for w in o["words"]))
