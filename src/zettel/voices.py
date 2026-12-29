"""Cut the takes in audio/ into lines (exact word times from ElevenLabs) and write build/zettel/timings.json"""
import json
import subprocess
from pathlib import Path

import numpy as np

from script import SCENES

H = Path(__file__).resolve().parent
B = H.parents[1] / "build" / "zettel"
SR, TEMPO = 48000, 1.2
T = {  # line: take, words with start and end in the take
    "o1": ("oma", [("Da", 1.042, 1.122), ("ist", 1.202, 1.362), ("noch", 1.442, 1.522), ("PLATZ!", 1.602, 2.242)]),
    "o2": ("oma", [("Bei", 3.332, 3.362), ("DEM", 3.442, 3.762), ("Regen?", 3.842, 4.562), ("Ich", 4.802, 4.882), ("schreib", 4.962, 5.202), ("einen", 5.282, 5.522), ("ZETTEL!", 5.602, 6.082)]),
    "o3": ("oma", [("Wir", 7.282, 7.522), ("sind", 7.602, 7.762), ("schließlich", 7.842, 8.402), ("EHRLICH!", 8.562, 9.282)]),
    "o4": ("oma", [("Der", 11.922, 12.002), ("REGEN!", 12.082, 12.742)]),
    "o5": ("oma", [("Dreh", 13.994, 14.322), ("UM!", 14.562, 15.482)]),
    "o6": ("oma", [("Da", 16.546, 16.562), ("stand", 16.642, 16.962), ("meine", 17.002, 17.282), ("NUMMER", 17.362, 17.682), ("drauf!", 17.762, 18.442)]),
    "o7": ("oma", [("Aber", 19.737, 20.244), ("ICH", 20.404, 20.564), ("hab", 20.684, 20.804), ("gesagt:", 20.924, 21.604), ("Fahr.", 21.844, 22.4)]),
    "f1": ("finn", [("Warum", 1.28, 1.6), ("sind", 1.653, 1.76), ("deine", 1.8, 2.08), ("Finger", 2.16, 2.48), ("BLAU?", 2.56, 3.1)]),
    "q1": ("oma2", [("SCHNELLER,", .291, .8), ("Herbert!", .88, 1.68)]),
    "q2": ("oma2", [("Nein!", 2.08, 2.68), ("Nein!", 2.88, 3.48), ("NEIN!", 3.52, 4.3)]),
    "r1": ("opa2", [("Es", .08, .24), ("ist", .36, .48), ("ROT,", .64, 1.12), ("Hilde!", 1.2, 1.9)]),
    "n1": ("mutter2", [("Was", .08, .32), ("machen", .48, .72), ("SIE", .8, .96), ("da?!", 1.12, 1.56)]),
    "p1": ("opa", [("Wir", .16, .24), ("müssen", .32, .64), ("WARTEN,", .72, 1.16), ("Hilde.", 1.2, 1.76)]),
    "p2": ("opa", [("ICH", 3.627, 3.68), ("bin", 3.76, 3.84), ("gefahren.", 3.92, 4.88)]),
    "m1": ("mutter", [("Ein", .08, .32), ("HERZ?!", .48, 1.08)]),
    "m3": ("mutter", [("Ich", 4.747, 4.8), ("ruf", 4.84, 4.96), ("die", 5.04, 5.12), ("POLIZEI!", 5.2, 5.8)]),
    "m4": ("mutter", [("SIE", 7.02, 7.28), ("schon", 7.36, 7.6), ("WIEDER?!", 7.76, 8.56)]),
    "k2": ("mia", [("Das", 1.52, 1.68), ("ist", 1.76, 1.84), ("die", 1.96, 2.08), ("Oma,", 2.16, 2.56), ("die", 2.64, 2.72), ("immer", 2.88, 3.04), ("WINKT!", 3.08, 3.84)]),
    "c1": ("cop", [("Ein", .16, .32), ("Zettel", .4, .64), ("reicht", .72, 1.12), ("NICHT.", 1.2, 1.56)]),
    "c2": ("cop", [("Das", 3.547, 3.6), ("ist", 3.72, 3.84), ("FAHRERFLUCHT.", 3.92, 5.04)]),
}
CUTS, PHONE = {}, {}


def pcm(p):
    deep = ["-af", "aresample=44100,asetrate=50500,aresample=44100,atempo=.8733"] if p.stem.startswith("mia") else []      # the little girl: 14 % higher
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), *deep, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def receiver(y):
    F = np.fft.rfft(y)
    q = np.fft.rfftfreq(len(y), 1 / SR)
    z = np.fft.irfft(F / (1 + (260 / np.maximum(q, 1)) ** 4) / (1 + (q / 4200) ** 6), len(y))
    return np.tanh(z * 1.8) / 1.8 * 1.1 + y * .35


def save(k, y):
    p = B / "lines" / f"{k}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-i", "-", "-af", f"atempo={TEMPO}", str(p)], input=y.astype(np.float32).tobytes(), check=True)
    return str(p), len(y) / SR / TEMPO


(B / "lines").mkdir(parents=True, exist_ok=True)
out = []
for s in SCENES:
    k = s["key"]
    take, ws = T[k]
    x = pcm(H / "audio" / f"{take}.mp3")
    if k in CUTS:
        c0, c1 = CUTS[k]
        i, j, n = int(c0 * SR), int(c1 * SR), 480
        f = np.linspace(0, 1, n)
        x = np.concatenate([x[:i], x[i:i + n] * (1 - f) + x[j:j + n] * f, x[j + n:]])
        ws = [(q, u - (c1 - c0) * (u >= c1), v - (c1 - c0) * (u >= c1)) for q, u, v in ws]
    a, b = max(0, ws[0][1] - .07), min(len(x) / SR, ws[-1][2] + .16)
    y = x[int(a * SR):int(b * SR)]
    e = np.sqrt(np.convolve(y ** 2, np.ones(960) / 960, "same"))
    i = np.flatnonzero(e > e.max() * .03)
    y = y[max(0, i[0] - 1500):i[-1] + 5000]
    a += max(0, i[0] - 1500) / SR
    y[:480] *= np.linspace(0, 1, 480)
    y[-480:] *= np.linspace(1, 0, 480)
    y = np.tanh(y * .105 / np.sqrt(np.mean(y[np.abs(y) > .01] ** 2)))
    if k in PHONE:
        n = np.arange(len(y)) / SR / TEMPO
        m = np.clip(np.minimum(n - PHONE[k][0], PHONE[k][1] - n) / .02, 0, 1)
        y = receiver(y) * m + y * (1 - m)
    p, d = save(k, y)
    out.append(dict(audio=p, duration=d + s["gap"], words=[dict(text=w, start=max(0, q - a) / TEMPO, end=(r - a) / TEMPO) for w, q, r in ws]))
    print(k, round(d, 2))
json.dump(out, open(B / "timings.json", "w"), ensure_ascii=False, indent=1)
