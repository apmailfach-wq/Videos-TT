"""Cut the takes in audio/ into lines (exact word times from ElevenLabs) and write build/fort/timings.json"""
import json
import subprocess
from pathlib import Path

import numpy as np

from script import SCENES

H = Path(__file__).resolve().parent
B = H.parents[1] / "build" / "fort"
SR, TEMPO = 48000, 1.2
T = {  # line: take, words with start and end in the take
    "o1": ("oma", [("Herbert?", .24, 1.24), ("HERBERT!", 1.815, 2.52)]),
    "o2": ("oma", [("Dem", 4.213, 4.24), ("blauen", 4.32, 4.72), ("Auto", 4.8, 5.12), ("NACH!", 5.36, 6.0), ("Da", 6.16, 6.24), ("sitzt", 6.32, 6.56), ("ein", 6.64, 6.72), ("IDIOT", 6.8, 7.36), ("drin!", 7.44, 7.92)]),
    "o3": ("oma", [("RECHTS", 9.36, 9.84), ("RAN!", 9.92, 10.44)]),
    "o4": ("oma", [("Fahren", 11.84, 12.16), ("Sie.", 12.24, 12.72), ("Er", 12.96, 13.04), ("merkt's", 13.12, 13.44), ("ja", 13.52, 13.6), ("EH", 13.68, 13.76), ("nicht.", 13.84, 14.3)]),
    "p1": ("opa2", [("Schlaf", 0.16, 0.48), ("ruhig", 0.56, 0.8), ("WEITER,", 0.88, 1.307), ("Hilde.", 1.333, 1.8)]),
    "p2": ("opa2", [("Ich", 3.28, 3.44), ("fahr", 3.48, 3.68), ("auch", 3.76, 4.0), ("extra", 4.08, 4.48), ("LANGSAM.", 4.64, 5.32)]),
    "p3": ("opa2", [("PSST!", 6.464, 6.72), ("Meine", 6.88, 7.12), ("Frau", 7.2, 7.52), ("SCHLÄFT!", 7.6, 8.28)]),
    "p4": ("opa2", [("Heute", 9.345, 9.6), ("schnarchst", 9.68, 10.08), ("du", 10.12, 10.16), ("ja", 10.24, 10.4), ("GAR", 10.48, 10.72), ("nicht.", 10.8, 11.22)]),
    "p5": ("opa2", [("Leise!", 12.08, 12.76), ("Die", 12.88, 12.96), ("schläft", 13.04, 13.36), ("HINTEN.", 13.44, 13.96)]),
    "p8": ("opa2", [("Ich", 15.573, 15.6), ("wollte", 15.64, 15.92), ("dich", 15.96, 16.08), ("nicht", 16.16, 16.32), ("WECKEN.", 16.4, 17.04)]),
    "p6": ("opa", [("Hilde?", 18.081, 18.581)]),
    "p7": ("opa", [("Hilde?", 19.921, 20.641), ("HILDE!", 20.961, 21.68)]),
    "f1": ("finn", [("Opa,", .213, .76), ("wo", .96, 1.12), ("ist", 1.24, 1.36), ("OMA?", 1.44, 1.96)]),
    "f2": ("finn", [("Die", 2.88, 3.04), ("hat", 3.12, 3.28), ("grad", 3.4, 3.52), ("von", 3.6, 3.68), ("der", 3.76, 3.84), ("TANKSTELLE", 3.92, 4.56), ("angerufen!", 4.64, 5.5)]),
}
CUTS = {}
PHONE = {"f2": (.86, 9)}      # from here on we hear him in the car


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
