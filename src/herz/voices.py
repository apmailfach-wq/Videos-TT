"""Cut the takes in audio/ into lines (exact word times from ElevenLabs) and write build/herz/timings.json"""
import json
import subprocess
from pathlib import Path

import numpy as np

from script import SCENES

H = Path(__file__).resolve().parent
B = H.parents[1] / "build" / "herz"
SR, TEMPO = 48000, 1.2
T = {  # line: take, words with start and end in the take
    "o1": ("oma", [("Fahr", .232, .4), ("in", .48, .56), ("die", .64, .72), ("RETTUNGSGASSE,", .8, 1.64), ("Gabi!", 1.68, 2.24)]),
    "o2": ("oma", [("Da", 3.28, 3.44), ("STIRBT", 3.52, 4.), ("sonst", 4.08, 4.4), ("jemand!", 4.48, 5.08)]),
    "o3": ("oma", [("Wir", 6.22, 6.32), ("haben", 6.4, 6.72), ("ein", 6.8, 6.96), ("HERZ", 7.04, 7.44), ("dabei!", 7.48, 8.06)]),
    "o4": ("oma", [("Dann", 9.06, 9.2), ("halt", 9.28, 9.6), ("ICH", 9.68, 9.76), ("es", 9.84, 10.), ("fest!", 10.08, 10.5)]),
    "o5": ("oma", [("PLATZ", 11.52, 11.96), ("DA!", 12., 12.36), ("Habt", 12.61, 12.76), ("ihr", 12.8, 12.88), ("das", 13., 13.12), ("nie", 13.2, 13.36), ("GELERNT?", 13.44, 14.1)]),
    "g1": ("gabi", [("Das", .08, .24), ("ist", .32, .4), ("VERBOTEN!", .48, 1.62)]),
    "f2": ("finn", [("Das", 3.83, 3.92), ("sagt", 3.96, 4.16), ("die", 4.24, 4.4), ("RICHTIGE!", 4.48, 5.3)]),
    "d1": ("dennis", [("Wenn", .16, .4), ("DIE", .48, .64), ("das", .72, .96), ("darf,", 1.12, 1.44), ("darf", 1.52, 1.72), ("ich", 1.76, 1.92), ("das", 2.04, 2.16), ("AUCH!", 2.32, 2.9)]),
    "p1": ("polizist", [("Motor", .22, .4), ("AUS!", .48, .96)]),
    "p2": ("polizist", [("Ja,", 3.92, 4.2), ("ja.", 4.24, 4.7), ("Das", 4.96, 5.04), ("haben", 5.12, 5.28), ("wir", 5.36, 5.6), ("ALLE.", 5.68, 6.06)]),
    "p3": ("polizist", [("Geben", 7.193, 7.36), ("Sie", 7.44, 7.52), ("HER!", 7.64, 7.92), ("Passt", 8.08, 8.32), ("nicht", 8.373, 8.48), ("in", 8.52, 8.56), ("den", 8.64, 8.72), ("KOFFER!", 8.76, 9.15)]),
    "p4": ("polizist", [("FESTHALTEN!", 10.14, 10.96)]),
    "p0": ("polizist", [("FESTHALTEN!", 10.14, 10.96)]),
    "a2": ("aerztin2", [("Ihre", .24, .48), ("MAMA", .56, .88), ("lebt.", .96, 1.5)]),
    "d2": ("dennis2", [("Das", .09, .322), ("Herz", .402, .9), ("war", 1.4, 1.602), ("für", 1.682, 1.762), ("MEINE", 1.802, 2.002), ("Mama?", 2.162, 2.6)]),
    "f3": ("finn2", [("Und", .1, .325), ("DU", .405, .485), ("hast", .565, .725), ("es", .805, .885), ("von", .965, 1.045), ("der", 1.125, 1.205), ("Straße", 1.365, 1.685), ("GEDRÄNGT,", 1.805, 2.205), ("Oma.", 2.245, 2.62)]),
    "o8": ("oma2", [("Und", .19, .405), ("du", .485, .565), ("wolltest", .645, 1.125), ("uns", 1.245, 1.365), ("nicht", 1.445, 1.685), ("REINLASSEN.", 1.765, 2.42)]),
    "a1": ("aerztin", [("Es", .09, .321), ("SCHLÄGT!", .401, 1.45)]),
}
CUTS = {}
PHONE = {}


def pcm(p):
    deep = ["-af", "aresample=44100,asetrate=40100,aresample=44100,atempo=1.0998"] if p.stem == "polizist" else []      # he shares a voice with Dennis: 9 % deeper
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
