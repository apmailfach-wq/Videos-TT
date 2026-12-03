"""Kostenlose Stimm-Nachbearbeitung: gleiche Lautstärke pro Abschnitt, lange Pausen kürzen,
Tempo +8 % (tonhöhenneutral), Präsenz-EQ + Kompressor. Schreibt build/hund/fx/*.wav + timings_fx.json."""
import json
import subprocess
from pathlib import Path

import numpy as np

B = Path(__file__).resolve().parent.parent.parent / "build" / "hund"
SR = 48000
TEMPO = 1.08
MAXGAP, KEEP = 0.28, 0.16
TARGET_DB = -18.0

T = json.loads((B / "timings.json").read_text())
out = []
for i, s in enumerate(T):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", s["audio"], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    hop = int(0.01 * SR)
    rms = np.array([np.sqrt((x[k:k + hop] ** 2).mean() + 1e-12) for k in range(0, len(x), hop)])
    quiet = 20 * np.log10(rms) < -42
    # silent runs -> list of (start, end) in seconds
    runs, k = [], 0
    while k < len(quiet):
        if quiet[k]:
            j = k
            while j < len(quiet) and quiet[j]:
                j += 1
            runs.append((k * hop / SR, j * hop / SR))
            k = j
        else:
            k += 1
    cuts = []   # explicit ranges to remove (seconds)
    lead_keep = 0.12 if i == 0 else 0.05
    end_t = len(x) / SR
    for a, b in runs:
        if a == 0:
            if b > lead_keep:
                cuts.append((0.0, b - lead_keep))
        elif b - a > MAXGAP and b < end_t - 0.05:
            m = (a + b) / 2
            h = (b - a - KEEP) / 2
            cuts.append((m - h, m + h))
    keep_mask = np.ones(len(x), bool)
    for a, b in cuts:
        keep_mask[max(0, int(a * SR)):max(0, int(b * SR))] = False
    removed_before = np.cumsum(~keep_mask) / SR

    def mp(t):
        idx = min(len(x) - 1, max(0, int(t * SR)))
        return (t - removed_before[idx]) / TEMPO
    y = x[keep_mask]
    act = np.array([np.sqrt((y[k:k + hop] ** 2).mean()) for k in range(0, len(y), hop)])
    lvl = 20 * np.log10(np.sqrt((act[act > 10 ** (-35 / 20)] ** 2).mean()))
    y = y * 10 ** ((TARGET_DB - lvl) / 20)
    tmp = B / "fx" / f"raw{i}.f32"
    y.astype(np.float32).tofile(tmp)
    wav = B / "fx" / f"s{i}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(tmp), "-af",
                    ("apad=pad_dur=0.14," if i < len(T) - 1 else "") + f"atempo={TEMPO},highpass=f=75,equalizer=f=200:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=2.5,"
                    "acompressor=threshold=-22dB:ratio=3:attack=4:release=90:makeup=2", str(wav)], check=True)
    tmp.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(wav)], capture_output=True, text=True).stdout)
    words = [dict(text=w["text"], start=mp(w["start"]), end=mp(w["end"])) for w in s["words"]]
    out.append(dict(audio=str(wav), duration=dur, words=words))
    print(f"s{i}: {s['duration']:.2f}s -> {dur:.2f}s, level {lvl:.1f} dB -> {TARGET_DB} dB, cuts {len(cuts)}")
(B / "timings_fx.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print("total", sum(o["duration"] for o in out))
