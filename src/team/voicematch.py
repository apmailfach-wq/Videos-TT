"""Gleicht den Klang (Langzeit-Spektrum) jeder Zeile an das Familie-Video an, damit Chef und Kevin
in allen Folgen identisch klingen. Referenzkurven: voice_ref.json (aus build/fam/el/*.mp3 gemessen)."""
import json, numpy as np
from pathlib import Path
EDGES = [80, 160, 320, 640, 1280, 2560, 5120, 10000]
REF = Path(__file__).resolve().parent / "voice_ref.json"


def ltas(y, sr):
    n = 2048 if sr > 30000 else 1024
    fr = y[:len(y) // n * n].reshape(-1, n); e = np.sqrt((fr ** 2).mean(1)); fr = fr[e > 0.02]
    S = (np.abs(np.fft.rfft(fr * np.hanning(n), axis=1)) ** 2).mean(0); f = np.fft.rfftfreq(n, 1 / sr)
    b = np.array([10 * np.log10(S[(f >= a) & (f < c)].mean() + 1e-12) for a, c in zip(EDGES, EDGES[1:])])
    return b - b.max()


def match(y, sr, speaker, limit=8.0):
    ref = np.array(json.loads(REF.read_text())[speaker])
    d = np.clip(ref - ltas(y, sr), -limit, limit)
    d -= d[1]                                         # keep fundamental band as anchor (no level jump)
    ctr = np.sqrt(np.array(EDGES[:-1]) * np.array(EDGES[1:]))
    f = np.fft.rfftfreq(len(y), 1 / sr)
    g = np.interp(np.log(np.maximum(f, 1)), np.log(ctr), d)
    out = np.fft.irfft(np.fft.rfft(y) * 10 ** (g / 20), len(y))
    rms = lambda x: np.sqrt((x ** 2).mean()) + 1e-9
    return (out * rms(y) / rms(out)).astype(np.float32)
