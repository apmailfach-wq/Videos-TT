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
    "n2": ("oma3", [("Er", .12, .19), ("kann", .2, .4), ("doch", .52, .64), ("SELBER", .76, 1.04), ("die", 1.08, 1.12), ("Spur", 1.28, 1.6), ("wechseln!", 1.68, 2.6)]),
    "n3": ("oma2", [("Der", 1.2, 1.28), ("kann", 1.36, 1.52), ("ja", 1.6, 1.68), ("BREMSEN!", 1.76, 2.45)]),
    "o7": ("oma2", [("Gabi …", 4.05, 4.5), ("FAHR!", 5.0, 5.64)]),
    "o8": ("oma2", [("BITTE!", 6.94, 7.76), ("Lasst", 8., 8.24), ("uns", 8.32, 8.56), ("REIN!", 8.64, 9.34)]),
    "n1": ("finn2", [("Oma,", .08, .56), ("der", .72, .8), ("hat", .88, 1.04), ("BLAULICHT!", 1.08, 1.84)]),
    "f3": ("finn2", [("Oma …", 3.36, 3.8), ("da", 4.4, 4.48), ("ist", 4.56, 4.64), ("ein", 4.72, 4.8), ("HERZ", 4.88, 5.2), ("drin.", 5.28, 5.7)]),
    "f4": ("finn2", [("Wir", 7.02, 7.14), ("haben", 7.2, 7.52), ("kein", 7.56, 7.76), ("BLAULICHT!", 7.84, 8.6)]),
    "k4": ("krause2", [("Das", .24, .48), ("muss", .56, .72), ("nach", .8, .96), ("HANNOVER!", 1.01, 1.7), ("Da", 1.92, 2.08), ("STIRBT", 2.16, 2.48), ("sonst", 2.56, 2.8), ("jemand!", 2.84, 3.4)]),
    "d1": ("dennis", [("Nix", .16, .4), ("da!", .52, .8), ("ICH", .96, 1.04), ("hab", 1.12, 1.28), ("Vorfahrt!", 1.36, 2.1)]),
    "g1": ("gabi", [("Der", .12, .24), ("macht", .32, .48), ("aber", .56, .72), ("keinen", .8, 1.12), ("PLATZ!", 1.2, 1.78)]),
    "g2": ("gabi", [("Die", 2.78, 2.88), ("Spur", 2.96, 3.12), ("ist", 3.2, 3.28), ("gleich", 3.36, 3.52), ("zu", 3.6, 3.68), ("ENDE!", 3.76, 4.32)]),
    "g3": ("gabi", [("Du", 5.46, 5.6), ("hast", 5.64, 5.84), ("gesagt,", 5.92, 6.36), ("er", 6.4, 6.64), ("MUSS", 6.72, 6.96), ("uns", 7.04, 7.2), ("reinlassen!", 7.28, 8.08)]),
    "f1": ("finn", [("Oma,", .224, .64), ("du", .8, .88), ("hast", .933, 1.04), ("nicht", 1.12, 1.28), ("mal", 1.36, 1.44), ("mehr", 1.493, 1.6), ("einen", 1.68, 1.84), ("FÜHRERSCHEIN!", 1.92, 2.8)]),
    "k1": ("krause", [("Ich", .224, .3), ("hab", .36, .48), ("VORFAHRT!", .56, 1.21), ("Und", 1.48, 1.6), ("links", 1.68, 1.92), ("ist", 2.04, 2.16), ("alles", 2.24, 2.48), ("DICHT!", 2.56, 2.95)]),
}
CUTS = {"o7": (4.52, 4.86)}  # a shorter breath before the command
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
