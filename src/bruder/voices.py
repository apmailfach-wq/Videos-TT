"""Cut the takes in audio/ into lines (exact word times from ElevenLabs) and write build/bruder/timings.json. Lines from the first version are already cut."""
import json
import subprocess
from pathlib import Path

import numpy as np

from script import SCENES

H = Path(__file__).resolve().parent
B = H.parents[1] / "build" / "bruder"
SR, TEMPO = 48000, 1.2
NEW = {  # line: take, words with start and end in the take
    "o2": ("oma", [("Da", .08, .24), ("ist", .36, .48), ("JEMAND", .56, .88), ("DRIN", .96, 1.56)]),
    "g4": ("oma", [("ZIEH", 2.96, 3.32), ("Junge", 3.36, 3.92), ("ZIEH", 4.08, 4.76)]),
    "g6": ("oma2", [("Und", .16, .32), ("IHR?", .48, 1.24), ("Ihr", 2., 2.08), ("habt", 2.16, 2.48), ("alle", 2.56, 2.8), ("nur", 2.88, 3.12), ("ZUGESCHAUT", 3.16, 4.05)]),
    "k4": ("gaffer", [("Dennis", .08, .66)]),
    "k5": ("gaffer", [("Ich", 3.04, 3.2), ("lass", 3.28, 3.44), ("dich", 3.52, 3.76), ("NICHT", 3.84, 4.16), ("los", 4.24, 4.9)]),
    "k6": ("gaffer2", [("Nie", 1.2, 1.28), ("wieder", 1.36, 2.1)]),
    "d3": ("dennis3", [("Du", .12, .28), ("hast", .3, .54), ("mich …", .56, .95), ("nicht", 1.38, 1.66), ("losgelassen", 1.7, 2.52)]),
}
NEW["h1"] = NEW["g4"]
OLD = json.load(open(H / "audio" / "words.json"))


def pcm(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def save(k, y, tempo=1.):
    p = B / "lines" / f"{k}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-i", "-", "-af", f"atempo={tempo}", str(p)], input=y.astype(np.float32).tobytes(), check=True)
    return str(p), len(y) / SR / tempo


out = []
for s in SCENES:
    k = s["key"]
    if k in OLD:
        p, d = save(k, pcm(H / "audio" / f"{k}.mp3"))
        words = OLD[k]
    else:
        take, ws = NEW[k]
        x = pcm(H / "audio" / f"{take}.mp3")
        if k == "g6":                                                  # shorter pause after 'Und IHR?'
            c0, c1 = int(1.42 * SR), int(1.87 * SR)
            f = np.linspace(0, 1, 960)
            x = np.concatenate([x[:c0], x[c0:c0 + 960] * (1 - f) + x[c1:c1 + 960] * f, x[c1 + 960:]])
            ws = [(q, u - .45 * (u > 1.5), v - .45 * (u > 1.5)) for q, u, v in ws]
        a, b = max(0, .35 if k == "k6" else ws[0][1] - .07), min(len(x) / SR, ws[-1][2] + .16)
        y = x[int(a * SR):int(b * SR)]
        e = np.sqrt(np.convolve(y ** 2, np.ones(960) / 960, "same"))
        i = np.flatnonzero(e > e.max() * .03)
        y = y[max(0, i[0] - 1500):i[-1] + 5000]
        a += max(0, i[0] - 1500) / SR
        n = 480
        y[:n] *= np.linspace(0, 1, n)
        y[-n:] *= np.linspace(1, 0, n)
        y = np.tanh(y * .105 / np.sqrt(np.mean(y[np.abs(y) > .01] ** 2)))
        p, d = save(k, y, TEMPO)
        words = [dict(text=w, start=max(0, q - a) / TEMPO, end=(r - a) / TEMPO) for w, q, r in ws]
    out.append(dict(audio=p, duration=d + s["gap"], words=words))
    print(k, round(d, 2))
json.dump(out, open(B / "timings.json", "w"), ensure_ascii=False, indent=1)
