"""Cut the takes in audio/ into lines (exact word times from ElevenLabs) and write build/reinlassen/timings.json"""
import json
import subprocess
from pathlib import Path

import numpy as np

from script import SCENES

H = Path(__file__).resolve().parent
B = H.parents[1] / "build" / "reinlassen"
SR, TEMPO = 48000, 1.2
T = {  # line: take, words with start and end in the take
    "o1": ("oma", [("Zieh", .083, .243), ("RÜBER,", .323, .683), ("Gabi!", .723, 1.18), ("Der", 1.386, 1.523), ("MUSS", 1.683, 1.923), ("uns", 2.003, 2.243), ("reinlassen!", 2.283, 2.94)]),
    "o2": ("oma", [("Ich", 4.083, 4.243), ("FAHR", 4.403, 4.563), ("ja", 4.643, 4.883), ("auch", 4.963, 5.123), ("nicht.", 5.203, 5.52), ("Ich", 5.72, 6.003), ("HELFE", 6.083, 6.563), ("nur!", 6.643, 6.95)]),
    "o3": ("oma", [("JETZT,", 8.003, 8.443), ("Gabi!", 8.483, 8.93), ("RÜBER!", 9.1, 9.72)]),
    "o4": ("oma", [("Herr", 10.834, 11.043), ("Krause?", 11.123, 11.82)]),
    "o5": ("oma", [("HERR", 12.883, 13.123), ("KRAUSE!", 13.203, 14.14)]),
    "o6": ("oma", [("Ich", 15.2, 15.363), ("dachte …", 15.443, 15.9), ("das", 16.41, 16.643), ("ist", 16.723, 16.963), ("SO.", 17.043, 17.28)]),
    "g1": ("gabi", [("Der", .12, .24), ("macht", .32, .48), ("aber", .56, .72), ("keinen", .8, 1.12), ("PLATZ!", 1.2, 1.78)]),
    "g2": ("gabi", [("Die", 2.78, 2.88), ("Spur", 2.96, 3.12), ("ist", 3.2, 3.28), ("gleich", 3.36, 3.52), ("zu", 3.6, 3.68), ("ENDE!", 3.76, 4.32)]),
    "g3": ("gabi", [("Du", 5.46, 5.6), ("hast", 5.64, 5.84), ("gesagt,", 5.92, 6.36), ("er", 6.4, 6.64), ("MUSS", 6.72, 6.96), ("uns", 7.04, 7.2), ("reinlassen!", 7.28, 8.08)]),
    "f1": ("finn", [("Oma,", .224, .64), ("du", .8, .88), ("hast", .933, 1.04), ("nicht", 1.12, 1.28), ("mal", 1.36, 1.44), ("mehr", 1.493, 1.6), ("einen", 1.68, 1.84), ("FÜHRERSCHEIN!", 1.92, 2.8)]),
    "f2": ("finn", [("Oma …", 4.33, 4.7), ("da", 5.34, 5.44), ("steht", 5.52, 5.84), ("DEIN", 5.92, 6.16), ("Name", 6.32, 6.48), ("drauf.", 6.56, 7.1)]),
    "k1": ("krause", [("Ich", .224, .3), ("hab", .36, .48), ("VORFAHRT!", .56, 1.21), ("Und", 1.48, 1.6), ("links", 1.68, 1.92), ("ist", 2.04, 2.16), ("alles", 2.24, 2.48), ("DICHT!", 2.56, 2.95)]),
    "k2": ("krause", [("Ihre", 4.4, 4.64), ("Einkäufe …", 4.72, 5.52), ("alle", 6.04, 6.32), ("KAPUTT.", 6.4, 6.95)]),
    "k3": ("krause", [("Welcher", 7.69, 8.08), ("IDIOT", 8.16, 8.64), ("zieht", 8.72, 8.88), ("denn", 8.933, 9.04), ("da", 9.12, 9.2), ("einfach", 9.28, 9.6), ("rüber?", 9.64, 10.1)]),
    "s1": ("sani", [("Er", .085, .165), ("ist", .245, .405), ("EINGEKLEMMT!", .445, 1.2)]),
}
CUTS = {}
PHONE = {}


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
