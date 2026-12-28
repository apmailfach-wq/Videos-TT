"""Cut the takes in audio/ into lines (exact word times from ElevenLabs) and write build/haken/timings.json"""
import json
import subprocess
from pathlib import Path

import numpy as np

from script import SCENES

H = Path(__file__).resolve().parent
B = H.parents[1] / "build" / "haken"
SR, TEMPO = 48000, 1.2
T = {  # line: take, words with start and end in the take
    "d1": ("haken", [("Ist", .084, .244), ("da", .284, .324), ("noch", .404, .484), ("jemand", .524, .804), ("drin?", .844, 1.164)]),
    "o1": ("oma", [("Da", .085, .165), ("ist", .245, .485), ("KEINER", .565, 1.045), ("drin!", 1.125, 1.565)]),
    "o4": ("oma2", [("Das", .081, .241), ("ist", .321, .481), ("nur", .561, .641), ("'ne", .721, .961), ("DECKE!", 1.041, 1.721)]),
    "o5": ("oma", [("Weg", 1.685, 1.845), ("damit!", 1.925, 2.365)]),
    "o8": ("oma3", [("Diese", .1, .46), ("unverschämten", .56, 1.44), ("FALSCHPARKER!", 1.6, 2.56)]),
    "o7": ("oma3", [("Da", 3.36, 3.48), ("ist", 3.52, 3.68), ("ein", 3.76, 3.92), ("KIND", 4., 4.32), ("drin!", 4.4, 5.05)]),
    "p2": ("opa3", [("Du", .16, .4), ("hast", .48, .8), ("sie", .88, 1.04), ("GESEHEN?!", 1.12, 2.1)]),
    "p1": ("opa2", [("Was", .4, .56), ("ist?", .64, 1.2)]),
    "o6": ("oma2", [("Nichts.", 4.481, 5.281)]),
    "m1": ("mutter", [("Wo", .16, .24), ("ist", .32, .48), ("mein", .52, .72), ("AUTO?", .8, 1.32)]),
    "m2": ("mutter", [("Da", 2.64, 2.72), ("ist", 2.8, 3.04), ("MIA", 3.12, 3.44), ("drin!", 3.52, 3.96)]),
    "m3": ("mutter", [("WER", 5.0, 5.12), ("macht", 5.2, 5.44), ("denn", 5.48, 5.68), ("so", 5.76, 5.92), ("was?!", 6., 6.36)]),
    "s1": ("singt", [("La", .96, 1.28), ("LAAAA!", 1.36, 2.6)]),
    "c1": ("mia", [("Mama?", .4, 1.12)]),
    "o3": ("oma", [("ANHALTEN!", 6.645, 7.845)]),
    "m4": ("mutter", [("MIA!", 7.2, 7.88)]),
    "c2": ("mia2", [("Du", .8, .9), ("hast", .96, 1.2), ("gesagt,", 1.28, 1.74), ("du", 1.76, 1.86), ("bist", 1.88, 2.16), ("GLEICH", 2.24, 2.58), ("wieder", 2.62, 2.96), ("da.", 3.0, 3.5)]),
    "d2": ("haken", [("Die", 3.151, 3.204), ("Frau", 3.284, 3.444), ("hat", 3.524, 3.604), ("gesagt,", 3.724, 3.964), ("da", 4.004, 4.084), ("ist", 4.204, 4.324), ("KEINER", 4.404, 4.804), ("drin!", 4.844, 5.284)]),
    "m5": ("mutter", [("WELCHE", 8.8, 9.28), ("Frau?!", 9.36, 10.)]),
    "c3": ("mia2", [("Die", 5.7, 5.88), ("hat", 5.94, 6.08), ("mir", 6.12, 6.28), ("gewunken.", 6.34, 7.05)]),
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
    if k == "d2":                                                     # he starts almost without voice: lift "Die Frau"
        n = np.arange(len(y)) / SR + a
        y = y * np.interp(n, [3.1, 3.55, 3.63], [2.6, 2.4, 1])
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
