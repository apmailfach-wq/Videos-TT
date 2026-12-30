"""Cut the takes in audio/ into lines (exact word times from ElevenLabs) and write build/verrat/timings.json"""
import json
import subprocess
from pathlib import Path

import numpy as np

from script import SCENES

H = Path(__file__).resolve().parent
B = H.parents[1] / "build" / "verrat"
SR, TEMPO = 48000, 1.2
T = {  # line: take, words with start and end in the take
    "o1": ("oma", [("Jemand", .24, .64), ("hat", .76, .88), ("mich", .96, 1.12), ("GEMELDET!", 1.16, 2.04)]),
    "o2": ("oma", [("WER", 3.2, 3.52), ("war", 3.6, 3.84), ("das?!", 4.04, 4.28)]),
    "o3": ("oma", [("Den", 5.724, 5.76), ("find", 5.84, 6.08), ("ich.", 6.16, 6.68), ("Und", 6.88, 7.04), ("dann", 7.12, 7.36), ("GNADE", 7.52, 8.0), ("ihm", 8.08, 8.24), ("Gott!", 8.28, 8.6)]),
    "o4": ("oma", [("Ich", 9.92, 10.08), ("fahre", 10.16, 10.48), ("seit", 10.52, 10.8), ("52", 10.88, 11.76), ("JAHREN,", 11.84, 12.2), ("junger", 12.24, 12.48), ("Mann!", 12.52, 12.76)]),
    "o5": ("oma", [("Ich", 14.453, 14.48), ("hab", 14.6, 14.72), ("doch", 14.84, 14.96), ("GEBREMST …", 15.0, 16.0)]),
    "o6": ("oma", [("Wer", 19.4, 19.52), ("TUT", 19.6, 19.76), ("mir", 19.84, 20.0), ("so", 20.08, 20.16), ("was", 20.32, 20.48), ("an?", 20.56, 20.907)]),
    "o7": ("oma", [("DU?", 22.596, 22.96)]),
    "f2": ("finn", [("Ich,", 3.2, 3.48), ("Oma.", 3.52, 4.24), ("ICH", 4.56, 4.72), ("war", 4.8, 5.04), ("das.", 5.24, 5.48)]),
    "f3": ("finn", [("Ich", 6.32, 6.4), ("wollte", 6.48, 6.72), ("dich", 6.8, 6.96), ("nicht", 7.013, 7.12), ("im", 7.2, 7.28), ("RETTUNGSWAGEN", 7.32, 8.0), ("sehen!", 8.08, 8.6)]),
    "z1": ("pruefer", [("BREMSEN!", 3.686, 4.366)]),
    "c0": ("pruefer2", [("Moment …", .1, .74), ("SIE", 1.25, 1.4), ("sind", 1.447, 1.607), ("doch", 1.687, 1.767), ("die", 1.847, 1.927), ("aus", 2.007, 2.087), ("der", 2.167, 2.247), ("RETTUNGSGASSE!", 2.287, 3.09)]),
    "n1": ("oma2", [("Das", .19, .42), ("verzeih", .48, .96), ("ich", 1.04, 1.2), ("dir", 1.28, 1.52), ("NIE.", 1.68, 2.07)]),
    "c2": ("pruefer", [("Da,", 2.539, 2.766), ("das", 2.886, 3.046), ("KIND!", 3.126, 3.566), ("BREMSEN!", 3.686, 4.366)]),
    "c3": ("pruefer", [("Nein.", 5.207, 5.927), ("Das", 6.247, 6.407), ("war", 6.447, 6.487), ("das", 6.567, 6.727), ("GAS.", 6.807, 7.5)]),
    "p1": ("opa", [("Guck", .08, .32), ("MICH", .36, .48), ("nicht", .52, .64), ("so", .72, .88), ("an!", .96, 1.5)]),
}
CUTS = {"c0": (.82, 1.08)}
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
