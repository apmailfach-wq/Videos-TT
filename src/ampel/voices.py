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
    "g2": ("oma", [("Diesmal", 3.094, 3.361), ("steh", 3.441, 3.761), ("ICH", 3.841, 4.081), ("nicht", 4.121, 4.321), ("im", 4.401, 4.481), ("Weg!", 4.561, 5.041)]),
    "g3": ("oma", [("Langsam …", 6.321, 7.281)]),
    "g4": ("oma", [("STOPP!", 8.481, 9.161)]),
    "g5": ("oma", [("Jetzt!", 10.481, 10.921)]),
    "g6": ("oma", [("Jetzt", 12.161, 12.401), ("hat", 12.481, 12.721), ("DER", 12.841, 12.961), ("da", 13.041, 13.121), ("drin", 13.201, 13.521), ("auch", 13.601, 13.761), ("eine", 13.841, 14.001), ("Chance.", 14.161, 14.681)]),
    "g7": ("oma", [("Ich", 15.841, 16.001), ("brauch", 16.081, 16.321), ("doch", 16.401, 16.481), ("ein", 16.561, 16.641), ("neues", 16.721, 17.041), ("PASSFOTO!", 17.201, 18.05)]),
    "h1": ("opa", [("Es", .08, .24), ("ist", .36, .48), ("ROT!", .56, 1.)]),
    "h2": ("opa", [("Nein.", 2.08, 2.76), ("Diesmal", 3.04, 3.52), ("ICH.", 3.6, 3.96)]),
    "h3": ("opa", [("Fünfzig", 4.88, 5.44), ("Jahre", 5.52, 5.92), ("ohne", 6., 6.24), ("einen", 6.28, 6.56), ("Punkt,", 6.6, 6.907), ("Hilde!", 6.933, 7.32)]),
    "h4": ("opa", [("Da", 8.16, 8.32), ("drin …", 8.4, 9.28), ("lag", 9.44, 9.68), ("ich.", 9.84, 10.307)]),
    "h5": ("opa", [("Du", 11.12, 11.28), ("hast", 11.32, 11.6), ("GEWINKT?!", 11.68, 12.72)]),
    "a1": ("fahrer", [("Da", .08, .24), ("vorne!", .28, .88), ("Mach", 1.04, 1.28), ("PLATZ!", 1.36, 2.08)]),
}
CUTS, PHONE = {}, {}


def pcm(p):
    deep = ["-af", "aresample=44100,asetrate=40100,aresample=44100,atempo=1.0998"] if p.stem == "fahrer" else []      # the driver: 9 % deeper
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
