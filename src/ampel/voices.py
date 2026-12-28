"""Cut the takes in audio/ into lines (exact word times from ElevenLabs) and write build/ampel/timings.json"""
import json
import subprocess
from pathlib import Path

import numpy as np

from script import SCENES

H = Path(__file__).resolve().parent
B = H.parents[1] / "build" / "ampel"
SR, TEMPO = 48000, 1.2
T = {  # line: take, words with start and end in the take
    "g1": ("oma", [("Herbert,", .081, .801), ("FAHR!", .961, 1.561)]),
    "h1": ("opa", [("Es", .08, .24), ("ist", .36, .48), ("ROT!", .56, 1.)]),
    "h2": ("opa3", [("Der", .16, .32), ("darf", .4, .64), ("doch", .72, .8), ("auf", .88, 1.04), ("der", 1.16, 1.28), ("GEGENSEITE", 1.32, 2.), ("fahren!", 2.08, 2.64)]),
    "g2": ("oma3", [("Da", .08, .24), ("kommt", .32, .56), ("doch", .68, .8), ("alles", .88, 1.2), ("ENTGEGEN!", 1.36, 2.28)]),
    "f1": ("fahrer3", [("Jetzt", .222, .4), ("fahr", .48, .72), ("doch,", .84, 1.), ("Mann!", 1.04, 1.56)]),
    "h3": ("opa3", [("Da", 4.48, 4.64), ("steht", 4.72, 4.96), ("doch", 5.04, 5.12), ("ein", 5.2, 5.36), ("BLITZER!", 5.44, 6.16)]),
    "g5": ("oma4", [("Vor", .082, .322), ("drei", .402, .722), ("Monaten", .802, 1.282), ("lagst", 1.362, 1.842), ("DU", 1.962, 2.082), ("da", 2.202, 2.322), ("drin!", 2.402, 3.03)]),
    "g3": ("oma3", [("Jetzt", 3.36, 3.76), ("FAHR", 3.92, 4.32), ("endlich!", 4.4, 5.24)]),
    "g4": ("oma3", [("HERBERT!", 6.4, 7.5)]),
    "h4": ("opa3", [("Ich", 7.84, 8.), ("wollte", 8.08, 8.4), ("doch", 8.48, 8.72), ("nur", 8.76, 8.96), ("Platz", 9.04, 9.44), ("machen …", 9.52, 9.98)]),
    "m1": ("medic", [("Wir", .08, .24), ("haben", .32, .48), ("einen", .56, .72), ("Notfall!", .84, 1.55)]),
    "f2": ("fahrer3", [("Jetzt", 3.867, 4.), ("haben", 4.08, 4.32), ("wir", 4.4, 4.56), ("ZWEI.", 4.64, 5.28)]),
    "r1": ("rad", [("Ich", 1.6, 1.78), ("hatte …", 1.8, 2.2), ("GRÜN.", 2.82, 3.52)]),
}
CUTS, PHONE = {}, {}


def pcm(p):
    deep = ["-af", "aresample=44100,asetrate=40100,aresample=44100,atempo=1.0998"] if p.stem.startswith("fahrer") else []      # the driver: 9 % deeper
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
