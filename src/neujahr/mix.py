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
# Pop-Beat 120 bpm: C–Am–F–G mit eigener Glockenmelodie (8 Achtel je Takt)
CH = [(36, 64, 67, 72), (33, 64, 69, 72), (29, 65, 69, 72), (31, 62, 67, 71)]
MEL = [(76, 0, 79, 84, 0, 83, 79, 0), (81, 0, 84, 88, 0, 84, 81, 0), (77, 0, 81, 84, 0, 86, 84, 0),
       (83, 0, 86, 91, 0, 86, 83, 79)]
E8 = .25


def noise(dur, decay, hp=True):
    n = rng.standard_normal(int(dur * SR))
    return (np.diff(n, prepend=0) if hp else n) * np.exp(-np.arange(int(dur * SR)) / SR * decay)


_t = np.arange(int(.35 * SR)) / SR
KICK = np.sin(2 * np.pi * (48 * _t + 5 * (1 - np.exp(-_t * 32)))) * np.exp(-_t * 11)


def pop(t0, t1, gain, drums_from=0):
    i = 0
    while t0 + i * E8 < t1 - .05:
        t, bar, s = t0 + i * E8, i // 8, i % 8
        c = CH[bar % 4]
        if MEL[bar % 4][s]:
            add(music, t, tone(hz(MEL[bar % 4][s]), 1.4, BOX, 3.5), .26 * gain, .25)
        if s in (0, 3, 6):
            for n in c[1:]:
                add(music, t, tone(hz(n), .6, [(1, 1), (2, .4), (3, .2)], 6), .12 * gain, -.3)
        if t >= drums_from:
            add(music, t, tone(hz(c[0] + 12 * (s % 2)), .24, [(1, 1), (2, .5), (3, .25)], 5), .34 * gain)
            if s % 2 == 0:
                add(music, t, KICK, .75 * gain)
            if s in (2, 6):
                add(music, t, noise(.18, 26, False), .17 * gain)
            add(music, t, noise(.07, 70 if s % 2 == 0 else 38), .06 * gain, .15)
        i += 1


mid = L["final"]["start"]
NM = L["names"]["start"] - .3        # Szenenbeginn der Namen (wie in scene.html)
pop(0, NM, .9, 99)
pop(NM, L["c3"]["start"] - .3, 1)
for i in range(len(TL["names"])):    # Einschlag je Name
    add(fx, NM + .25 + i * .5, KICK, 1.3)
    add(fx, NM + .25 + i * .5, noise(.6, 9, False), .22, (i % 2 - .5) * .6)
ris = noise(.8, 0) * np.linspace(0, 1, int(.8 * SR)) ** 2
add(fx, NM - .6, ris, .16)
pop(mid, TL["total"], 1.2)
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
