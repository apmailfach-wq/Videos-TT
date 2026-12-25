"""Line times, word times and mouth opening per speaker (30 values a second) for film.js -> build/opa/data.json"""
import json
import wave
from pathlib import Path

import numpy as np

from script import CHORUS, SCENES

B = Path(__file__).resolve().parents[2] / "build" / "opa"
TIM = json.load(open(B / "timings.json"))
off, t = [], 0.
for s, x in zip(SCENES, TIM):
    off.append(t)
    t += x["duration"]                                        # includes the pause
env = {k: np.zeros(int(t * 30) + 40) for k in ("finn", "oma", "cop", "opa")}
CH = json.load(open(B / "chorus.json"))
for s, x, o in zip(SCENES + CHORUS, TIM + CH, off + [off[-1]] * len(CH)):
    with wave.open(x["audio"]) as f:
        a, sr = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(float), f.getframerate()
    n = sr // 30
    e = np.array([np.sqrt((a[max(0, i * n - n // 2):i * n + n] ** 2).mean()) for i in range(len(a) // n)])
    e = np.clip(e / np.percentile(e, 92), 0, 1.1) ** .8
    e = np.convolve(e, [.2, .6, .2], "same")
    i = round(o * 30)
    env[s["who"]][i:i + len(e)] = e
K = [s["key"] for s in SCENES]
json.dump(dict(total=t, off=dict(zip(K, off)), dur={s["key"]: x["duration"] - s["gap"] for s, x in zip(SCENES, TIM)}, words={k: x["words"] for k, x in zip(K, TIM)},
               env={k: [round(float(v), 3) for v in e] for k, e in env.items()}), open(B / "data.json", "w"))
print("total", t)
