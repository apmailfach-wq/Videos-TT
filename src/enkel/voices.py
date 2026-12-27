"""Cut the takes in audio/ into lines (exact word times from ElevenLabs) and write build/enkel/timings.json"""
import json
import subprocess
from pathlib import Path

import numpy as np

from script import SCENES

H = Path(__file__).resolve().parent
B = H.parents[1] / "build" / "enkel"
SR, TEMPO = 48000, 1.2
T = {  # line: take, words with start and end in the take
    "b1": ("betrueger", [("Oma …", 1.12, 1.52), ("ich", 2., 2.16), ("bin's!", 2.24, 2.88), ("Ich", 3.12, 3.2), ("hatte", 3.24, 3.44), ("einen", 3.52, 3.68), ("UNFALL!", 3.76, 4.44)]),
    "b2": ("betrueger", [("Ja,", 7.12, 7.24), ("Oma!", 7.28, 7.88), ("Ich", 8.08, 8.16), ("bin", 8.24, 8.32), ("Finn!", 8.48, 8.96)]),
    "b3": ("betrueger", [("Ich", 10.267, 10.32), ("brauch", 10.36, 10.56), ("20.000", 10.64, 11.44), ("Euro.", 11.52, 12.12)]),
    "b6": ("betrueger", [("Sonst", 12.32, 12.48), ("muss", 12.56, 12.64), ("ich", 12.72, 12.8), ("ins", 12.88, 12.96), ("GEFÄNGNIS!", 13.04, 13.8)]),
    "b4": ("betrueger", [("Mein", 15.013, 15.12), ("Freund", 15.2, 15.44), ("holt", 15.493, 15.6), ("es", 15.68, 15.76), ("ab.", 15.84, 16.2), ("Und", 16.4, 16.56), ("sag", 16.64, 16.8), ("es", 16.88, 17.12), ("KEINEM!", 17.2, 17.92)]),
    "b5": ("betrueger", [("Ja,", 18.88, 19.16), ("ja.", 19.2, 19.64), ("Her", 19.76, 19.84), ("damit!", 19.92, 20.5)]),
    "g1": ("oma", [("Finn?!", .315, .98)]),
    "g7": ("oma", [("Bist", 1.2, 1.44), ("DU", 1.52, 1.68), ("das?", 1.76, 2.2)]),
    "g2": ("oma", [("Mein", 3.36, 3.68), ("armer", 3.84, 4.24), ("Junge!", 4.4, 5.)]),
    "g3": ("oma", [("Niemand.", 6.788, 7.4)]),
    "g4": ("oma", [("Geht", 9.093, 9.28), ("es", 9.36, 9.44), ("meinem", 9.52, 9.76), ("Finn", 9.92, 10.16), ("gut?", 10.24, 10.68)]),
    "g5": ("oma", [("Mein", 12.56, 12.8), ("Finn", 12.96, 13.2), ("saß", 13.28, 13.6), ("NEBEN", 13.68, 14.), ("mir,", 14.08, 14.28), ("junger", 14.32, 14.56), ("Mann.", 14.64, 15.)]),
    "g6": ("oma", [("Enkel?", 16.587, 17.36), ("Ich", 17.44, 17.6), ("bin's.", 17.68, 18.44), ("Ich", 18.48, 18.64), ("brauch", 18.68, 18.96), ("20.000", 19.12, 20.08), ("Euro!", 20.24, 20.8)]),
    "e1": ("erna", [("Das", .19, .48), ("war", .56, .8), ("für", .88, 1.12), ("ERNA.", 1.2, 2.06)]),
    "h1": ("opa", [("Hilde,", .224, .92), ("wer", 1.2, 1.36), ("war", 1.44, 1.68), ("das?", 1.76, 2.3)]),
    "p1": ("cop", [("Guten", .16, .4), ("Abend.", .48, 1.2)]),
}
CUTS = {"b1": (1.66, 1.86), "b4": (16.15, 16.35), "h1": (.88, 1.15)}      # silence taken out of the take
PHONE = {"b4": (0, 99), "g6": (0, .72)}                                # heard through the receiver (s after the start of the line)


def pcm(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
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
