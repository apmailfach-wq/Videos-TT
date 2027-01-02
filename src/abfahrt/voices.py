"""Cut the takes in audio/ into lines (exact word times from ElevenLabs) and write build/abfahrt/timings.json"""
import json
import subprocess
from pathlib import Path

import numpy as np

from script import SCENES

H = Path(__file__).resolve().parent
B = H.parents[1] / "build" / "abfahrt"
SR, TEMPO = 48000, 1.2
T = {  # line: take, words with start and end in the take
    "f1": ("finnB", [("Gabi!", .05, .6), ("Das", .88, 1.04), ("war", 1.12, 1.2), ("unsere", 1.28, 1.6), ("AUSFAHRT!", 1.68, 2.36)]),
    "f2": ("finnA", [("Die", 2.88, 3.04), ("nächste", 3.093, 3.36), ("kommt", 3.4, 3.52), ("in", 3.6, 3.68), ("14", 3.76, 4.08), ("KILOMETERN!", 4.16, 4.84)]),
    "f3": ("finnB", [("Da", 3.512, 3.56), ("steht", 3.6, 3.76), ("ein", 3.84, 4.), ("AUTO,", 4.08, 4.44), ("Gabi!", 4.48, 5.)]),
    "f4": ("finnB", [("Gabi …", 6.08, 6.48), ("ein", 7.04, 7.28), ("LKW!", 7.52, 8.6)]),
    "o1": ("omaA", [("Dann", .08, .24), ("fahr", .32, .56), ("ZURÜCK!", .64, 1.32)]),
    "o2": ("oma", [("Da", 3.28, 3.44), ("STIRBT", 3.52, 4.), ("sonst", 4.08, 4.4), ("jemand!", 4.48, 5.08)]),
    "o3": ("omaA", [("LINKS,", 2.16, 2.613), ("Gabi!", 2.667, 3.28), ("Das", 3.4, 3.52), ("ANDERE", 3.6, 4.), ("Links!", 4.08, 4.587)]),
    "o4": ("omaA", [("Ich", 5.281, 5.521), ("LAUFE!", 5.601, 6.201)]),
    "o5": ("omaA", [("ICH!", 7.921, 8.361)]),
    "o6": ("omaA", [("Eben!", 9.041, 9.561), ("Den", 9.761, 9.921), ("kann", 10.001, 10.161), ("mir", 10.321, 10.481), ("KEINER", 10.561, 10.881), ("wegnehmen!", 11.001, 11.62)]),
    "g1": ("gabiA", [("Auf", .08, .24), ("der", .32, .4), ("AUTOBAHN?!", .48, 1.32)]),
    "g2": ("gabiA", [("Ich", 1.52, 1.68), ("seh", 1.76, 1.92), ("NICHTS!", 2., 2.52)]),
    "g3": ("gabiA", [("Der", 2.64, 2.72), ("Motor", 2.8, 3.04), ("ist", 3.12, 3.28), ("AUS!", 3.36, 3.95)]),
    "k1": ("trucker", [("Ich", .07, .16), ("mach", .28, .4), ("DICHT!", .48, .96), ("FAHRT!", 1.28, 2.0)]),
    "p1": ("polizistA", [("WER", .16, .32), ("ist", .4, .56), ("rückwärts", .64, 1.12), ("gefahren?", 1.2, 1.84)]),
    "p2": ("polizistA", [("Sie", 2., 2.08), ("haben", 2.16, 2.32), ("doch", 2.4, 2.48), ("gar", 2.56, 2.64), ("KEINEN", 2.68, 2.88), ("Führerschein!", 2.96, 4.0)]),
    "a1": ("aerztin", [("Es", .09, .321), ("SCHLÄGT!", .401, 1.45)]),
}
CUTS = {}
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
    a, b = max(0, ws[0][1] - .05), min(len(x) / SR, ws[-1][2] + .1)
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
