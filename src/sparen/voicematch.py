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


# ---------------------------------------------------------------- Sprechtempo
# Ziel-Sprechtempo der Serie (Silben pro Sekunde, Pausen > 0.25 s nicht mitgezählt).
# Familie-Folge lag bei Chef 3.21 / Kevin 3.14 – Nutzer wollte es noch etwas flotter (+8 %).
TARGET_RATE = {"chef": 3.45, "mit": 3.40, "ava": 3.6, "felix": 3.6}


def syllables(word):
    import re
    return max(1, len(re.findall(r"[aeiouäöüy]+", word.lower())))


def speech_rate(lines_words):
    """lines_words: Liste von Wortlisten [{text,start,end}] -> Silben/s"""
    s = t = 0.0
    for ws in lines_words:
        if not ws: continue
        s += sum(syllables(w["text"]) for w in ws)
        t += sum(w["end"] - w["start"] for w in ws) + sum(min(b["start"] - a["end"], 0.25) for a, b in zip(ws, ws[1:]))
    return s / max(t, 1e-6)


def tempo_factors(man, lines):
    """man: elevenlabs.json['lines'], lines: script.LINES -> {speaker: atempo-Faktor}"""
    out = {}
    for spk in {l[1] for l in lines}:
        raw = speech_rate([man[l[0]]["words"] for l in lines if l[1] == spk])
        out[spk] = min(1.35, max(0.75, TARGET_RATE[spk] / raw))
    return out
