"""Voice timings of ../trendlab + mouth envelope -> lines.json; soundtrack = the 120 BPM mix of ../trendlab3d/audio.py"""
import json, shutil, wave
from pathlib import Path
import numpy as np
B = Path(__file__).resolve().parents[2] / "build"; O = B / "trendlab-oma"; O.mkdir(parents=True, exist_ok=True)
SR = 48000; v = np.zeros(SR * 15); lines = []
for i, r in enumerate(json.loads((B / "trendlab/timings.json").read_text())):
    w = wave.open(str(B / f"trendlab/v{i}.wav")); assert w.getframerate() == SR and w.getnchannels() == 1
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; k = int(r["start"] * SR); a = a[:len(v) - k]; v[k:k + len(a)] += a / np.sqrt(np.mean(a ** 2)) * .12
    lines.append(dict(who="boy", start=r["start"], end=min(14.9, r["start"] + r["dur"]), words=r["words"]))
for s, w, c in [(0, 1, "!"), (0, 5, "?"), (1, 1, ":"), (1, 6, "!"), (2, 1, ":"), (2, 2, ","), (2, 5, "!"), (3, 1, ":"), (3, 7, "!"), (4, 2, "!"), (4, 5, ","), (4, 9, ""), (4, 11, "!")]: lines[s]["words"][w][0] += c
e = np.sqrt(np.mean(v.reshape(-1, SR // 60) ** 2, 1)); e = np.convolve(e, [.25, .5, .25], "same")
(O / "lines.json").write_text(json.dumps(dict(dur=15, lines=lines, env=[round(float(x), 3) for x in np.clip(e / .2, 0, 1)])))
shutil.copy(B / "trendlab3d/audio.wav", O / "audio.wav")
