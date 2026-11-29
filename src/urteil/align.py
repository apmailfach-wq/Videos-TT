"""Wort-Timings je Zeile (faster-whisper) + Lautstärke-Hüllkurve für Lippensync.
Prüft zugleich, ob die gesprochenen Wörter dem Drehbuch entsprechen (QC)."""
import json, re, difflib, subprocess, os
from pathlib import Path
import numpy as np
from script import LINES

ROOT = Path(__file__).resolve().parents[2]
VD = ROOT / "build" / "urteil3" / "voice"
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
from faster_whisper import WhisperModel

def norm(w):
    return re.sub(r"[^a-zäöüß0-9]", "", w.lower())

def env(mp3, fps=30):
    raw = subprocess.check_output(["ffmpeg", "-v", "quiet", "-i", str(mp3), "-ac", "1", "-ar", "16000",
                                   "-f", "s16le", "-"])
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 16000 // fps
    n = len(a) // hop
    rms = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1))
    rms = rms / (np.percentile(rms, 95) + 1e-6)
    return np.clip(rms, 0, 1.2).round(3).tolist(), len(a) / 16000

m = WhisperModel("small", device="cpu", compute_type="int8")
out, bad = [], 0
for lid, spk, sc, text in LINES:
    mp3 = VD / f"v{lid}.wav"
    raw = subprocess.check_output(["ffmpeg", "-v", "quiet", "-i", str(mp3), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"])
    pcm = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(pcm, language="de", word_timestamps=True, beam_size=5)
    ww = [w for s in segs for w in s.words]
    heard = " ".join(w.word.strip() for w in ww)
    sw = text.split()
    a, b = [norm(x) for x in sw], [norm(w.word) for w in ww]
    times = [None] * len(sw)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            w = ww[blk.b + k]; times[blk.a + k] = (w.start, w.end)
    e, dur = env(mp3)
    # Lücken interpolieren
    known = [i for i, t in enumerate(times) if t]
    for i in range(len(sw)):
        if times[i] is None:
            prev = max([k for k in known if k < i], default=None)
            nxt = min([k for k in known if k > i], default=None)
            t0 = times[prev][1] if prev is not None else 0.05
            t1 = times[nxt][0] if nxt is not None else dur - 0.05
            times[i] = (t0, max(t0 + 0.1, t1))
    ratio = sm.ratio()
    flag = "" if ratio > 0.85 else "   <-- PRÜFEN"
    if flag: bad += 1
    print(f"{lid} {spk} {ratio:.2f}{flag}\n   SOLL: {text}\n   IST : {heard}")
    out.append({"id": lid, "spk": spk, "scene": sc, "text": text, "dur": dur, "env": e,
                "words": [{"w": w, "s": round(t[0], 3), "e": round(t[1], 3)} for w, t in zip(sw, times)]})
(VD / "timings.json").write_text(json.dumps(out, ensure_ascii=False))
print("abweichungen:", bad)
