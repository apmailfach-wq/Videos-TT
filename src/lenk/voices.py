"""Cut the takes in audio/ into lines (exact word times from ElevenLabs) and write build/lenk/timings.json"""
import json
import subprocess
from pathlib import Path

import numpy as np

from script import SCENES

H = Path(__file__).resolve().parent
B = H.parents[1] / "build" / "lenk"
SR, TEMPO = 48000, 1.2
T = {  # line: take, words with start and end in the take
    "p1": ("opa", [("Mir", 2.64, 2.8), ("ist", 2.92, 3.04), ("SCHWINDLIG.", 3.067, 3.92)]),
    "p2": ("opa2", [("Mir", .16, .32), ("war", .4, .48), ("heute", .52, .8), ("FRÜH", .88, 1.12), ("schon", 1.16, 1.36), ("schwindlig.", 1.44, 2.3)]),
    "o1": ("oma3", [("Dann", .16, .32), ("halt", .4, .64), ("AN!", .72, 1.28), ("Da", 1.52, 1.6), ("vorne", 1.68, 1.92), ("ist", 2., 2.08), ("eine", 2.16, 2.32), ("PARKBUCHT!", 2.4, 3.16)]),
    "o2": ("oma", [("Herbert?", 3.64, 4.36), ("HERBERT!", 4.72, 5.64)]),
    "o3": ("oma2", [("Ich", .085, .245), ("komm", .325, .565), ("nicht", .605, .805), ("an", .885, .965), ("die", 1.045, 1.125), ("BREMSE!", 1.205, 1.93)]),
    "o4": ("oma", [("Er", 10.48, 10.64), ("steht", 10.72, 10.88), ("auf", 10.96, 11.12), ("dem", 11.2, 11.28), ("GAS!", 11.36, 12.2)]),
    "o5": ("oma", [("Nicht", 13.36, 13.68), ("WINKEN!", 13.72, 14.52), ("WEG", 14.56, 14.8), ("DA!", 14.88, 15.32)]),
    "o6": ("oma", [("Halt", 16.88, 17.04), ("ihn", 17.12, 17.28), ("FEST,", 17.36, 17.72), ("Finn!", 17.76, 18.2)]),
    "o7": ("oma", [("Herbert …", 19.815, 20.242), ("bitte.", 20.962, 21.5)]),
    "f1": ("finn", [("Oma,", .222, .64), ("LENK!", .8, 1.44)]),
    "f2": ("finn", [("Da", 2.944, 2.96), ("vorne", 3.0, 3.28), ("ist", 3.4, 3.52), ("STAU!", 3.6, 4.2)]),
    "f3": ("finn", [("Der", 5.902, 5.92), ("KNOPF!", 6.0, 6.6), ("Die", 6.64, 6.72), ("PARKBREMSE!", 6.8, 7.76)]),
    "f4": ("finn2", [("Da", .08, .24), ("steht", .32, .64), ("EINER!", .72, 1.24)]),
    "f5": ("finn2", [("Mein", 3.824, 3.92), ("Opa", 4.08, 4.32), ("ist", 4.4, 4.48), ("BEWUSSTLOS!", 4.56, 5.6)]),
    "o8": ("oma3", [("Und", 4.88, 5.04), ("du", 5.12, 5.28), ("sagst", 5.36, 5.92), ("NICHTS?", 6.08, 6.9)]),
    "k1": ("mia", [("Mama,", .24, .8), ("die", .96, 1.04), ("Oma", 1.12, 1.44), ("WINKT", 1.52, 1.76), ("uns!", 1.92, 2.5)]),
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
