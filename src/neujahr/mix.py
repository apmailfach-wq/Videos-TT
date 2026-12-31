"""Eigene Spieluhr-Musik, Glocken und Feuerwerk synthetisieren und mit der Stimme mischen."""
import json, wave
from pathlib import Path
import numpy as np

B = Path(__file__).resolve().parents[2] / "build" / "neujahr"
TL = json.loads((B / "timeline.json").read_text())
SR, N = 44100, int(TL["total"] * 44100)
rng = np.random.default_rng(7)
L = {l["key"]: l for l in TL["lines"]}
music, fx, voice = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros(N)


def add(buf, t, sig, gain=1.0, pan=0.0):
    i = int(t * SR)
    sig = sig[:max(0, N - i)]
    buf[i:i + len(sig), 0] += sig * gain * (1 - max(0, pan))
    buf[i:i + len(sig), 1] += sig * gain * (1 + min(0, pan))


def tone(f, dur, parts, decay):
    t = np.arange(int(dur * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * decay * (1 + .5 * i)) for i, (m, a) in enumerate(parts))
    return s * np.minimum(1, t / .004) * np.minimum(1, (dur - t) / .05)


hz = lambda m: 440 * 2 ** ((m - 69) / 12)
BOX = [(1, 1), (3, .25), (5.4, .12)]
BELL = [(1, 1), (2.0, .6), (2.4, .4), (3, .25), (4.5, .2)]
# Walzer: Akkord je Takt + eigene Melodie (3 Schläge)
CH = [(48, 64, 67), (45, 60, 64), (41, 60, 65), (43, 62, 65)] * 2
MEL = [(76, 79, 84), (83, 79, 76), (77, 81, 84), (83, 81, 79), (84, 88, 86), (84, 79, 76), (77, 81, 79), (74, 79, 83)]
beat = 0.42


def waltz(t0, t1, gain, up=0):
    t, i = t0, 0
    while t < t1 - .1:
        c, m = CH[i % 8], MEL[i % 8]
        add(music, t, tone(hz(c[0]), 1.6, [(1, 1), (2, .3)], 2), .35 * gain)
        for b in range(3):
            tb = t + b * beat
            if tb >= t1:
                break
            add(music, tb, tone(hz(m[b] + up), 1.8, BOX, 3), .30 * gain, .25)
            if b:
                for n in c[1:]:
                    add(music, tb, tone(hz(n), .9, BOX[:2], 5), .13 * gain, -.3)
            n = rng.standard_normal(int(.09 * SR))      # Schellen
            n = np.diff(n, prepend=0) * np.exp(-np.arange(len(n)) / SR * 45)
            add(music, tb, n, .035 * gain, .1)
        t += 3 * beat
        i += 1


mid = L["final"]["start"]
waltz(0, L["c3"]["start"] - .3, 1)
waltz(mid, TL["total"], 1.35)
for k in ("c3", "c2", "c1"):
    add(fx, L[k]["start"], tone(hz(52), 2.2, BELL, 2), .3)
for i in range(3):
    add(fx, mid + i * .0, tone(hz(60 + (0, 4, 7)[i]), 3.5, BELL, 1.3), .2)
for w in ("w1", "w2", "w3", "w4"):
    for j, n in enumerate((84, 88, 91, 96)):
        add(fx, L[w]["start"] - .1 + j * .05, tone(hz(n), 1, BOX, 5), .12)
for i in range(4):
    add(fx, L["chat"]["start"] + .3 + i * 1.5, tone(hz(86), .3, BOX, 14), .2)
# Feuerwerk – gleiche Startzeiten wie in scene.html (BURSTS)
for i in range(16):
    t = mid + .05 + i * .46
    if t > TL["total"] - .5:
        break
    n = rng.standard_normal(int(1.3 * SR))
    k = np.exp(-np.arange(400) / 90); k /= k.sum()
    boom = np.convolve(n, k, "same") * np.exp(-np.arange(len(n)) / SR * 5) * 5
    crack = n * (rng.random(len(n)) < .004) * np.exp(-np.arange(len(n)) / SR * 3)
    add(fx, t, boom * .12 + crack * .12, 1, (i % 3 - 1) * .5)

for l in TL["lines"]:
    with wave.open(str(B / f"{l['key']}.wav")) as w:
        v = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
    i = int(l["start"] * SR)
    v = v[:N - i]
    voice[i:i + len(v)] += v

env = np.convolve(np.abs(voice[::100]), np.ones(130) / 130, "same")   # Musik unter der Stimme absenken
duck = 1 - .5 * np.clip(np.interp(np.arange(N), np.arange(len(env)) * 100, env) / .04, 0, 1)
mix = voice[:, None] * 1.0 + (music * .42 + fx * .6) * duck[:, None]
mix[-SR:] *= np.linspace(1, 0, SR)[:, None]
mix = np.tanh(mix / np.abs(mix).max() * 1.1)
with wave.open(str(B / "mix.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 30000).astype(np.int16).tobytes())
