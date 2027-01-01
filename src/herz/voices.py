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
    "o5": ("oma", [("PLATZ", 11.52, 11.96), ("DA!", 12., 12.36), ("Habt", 12.61, 12.76), ("ihr", 12.8, 12.88), ("das", 13., 13.12), ("nie", 13.2, 13.36), ("GELERNT?", 13.44, 14.1)]),
    "g1": ("gabi", [("Das", .08, .24), ("ist", .32, .4), ("VERBOTEN!", .48, 1.62)]),
    "f2": ("finn", [("Das", 3.83, 3.92), ("sagt", 3.96, 4.16), ("die", 4.24, 4.4), ("RICHTIGE!", 4.48, 5.3)]),
    "d1": ("dennis", [("Wenn", .16, .4), ("DIE", .48, .64), ("das", .72, .96), ("darf,", 1.12, 1.44), ("darf", 1.52, 1.72), ("ich", 1.76, 1.92), ("das", 2.04, 2.16), ("AUCH!", 2.32, 2.9)]),
    "p1": ("polizist", [("Motor", .22, .4), ("AUS!", .48, .96)]),
    "p2": ("polizist", [("Das", 4.96, 5.04), ("haben", 5.12, 5.28), ("wir", 5.36, 5.6), ("ALLE.", 5.68, 6.06)]),
    "p3": ("polizist2", [("Fahren", .24, .4), ("Sie", .48, .56), ("mir", .64, .72), ("HINTERHER!", .827, 1.45)]),
    "p4": ("finn3", [("Oma,", .222, .72), ("das", .8, .96), ("HERZ!", 1.04, 1.7)]),
    "p0": ("finn3", [("Oma,", .222, .72), ("das", .8, .96), ("HERZ!", 1.04, 1.7)]),
    "u1": ("polizist3", [("Und", .082, .162), ("jetzt", .242, .562), ("zum", .602, .802), ("UNFALL.", .922, 1.322), ("Wer", 2.242, 2.322), ("ist", 2.402, 2.482), ("GEFAHREN?", 2.562, 3.25)]),
    "g4": ("gabi2", [("SIE", .24, .4), ("hat", .48, .72), ("RÜBER", .8, 1.2), ("gerufen!", 1.32, 2.)]),
    "r1": ("omaT1", [("RÜBER!", 9.1, 9.72)]),
    "a1": ("aerztin", [("Es", .09, .321), ("SCHLÄGT!", .401, 1.45)]),
}
CUTS = {"u1": (1.5, 1.85)}                                           # a shorter breath before the question
PHONE = {}


def pcm(p):
    deep = ["-af", "aresample=44100,asetrate=40100,aresample=44100,atempo=1.0998"] if p.stem.startswith("polizist") else []      # he shares a voice with Dennis: 9 % deeper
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
