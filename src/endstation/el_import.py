"""Build the timeline from ElevenLabs takes in build/endstation/el/<line_id>.mp3.

Trims leading/trailing silence, lays the lines out with the pauses from script.py and estimates word
timings for the captions (letters-weighted, inside the detected speech span). Writes timeline.json in the
same format tts.py does, so render.py works unchanged.
"""
import json
import subprocess
import wave
from pathlib import Path

import numpy as np
from script import EL_TEMPO, LINES

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build" / "endstation"
EL = Path(__file__).resolve().parent / "el_takes"
SR = 48000
LEAD = 0.25


def load(mp3, wav, tempo=1.0):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-af", f"atempo={tempo}", "-ar", str(SR),
                    "-ac", "1", str(wav)], check=True)
    with wave.open(str(wav)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def save(a, wav):
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def speech_frames(a, hop=480, thr_db=-38):
    n = len(a) // hop
    rms = np.sqrt(np.mean(a[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms / (rms.max() + 1e-9))
    return db > thr_db, hop


def words_for(text, a):
    on, hop = speech_frames(a)
    idx = np.nonzero(on)[0]
    if not len(idx):
        return []
    t0, t1 = idx[0] * hop / SR, (idx[-1] + 1) * hop / SR
    ws = text.replace("—", " ").split()
    weights = np.array([max(2, sum(c.isalpha() for c in w)) for w in ws], float)
    edges = t0 + np.concatenate([[0], np.cumsum(weights)]) / weights.sum() * (t1 - t0)
    return [dict(text=w, start=float(edges[i]), end=float(edges[i + 1])) for i, w in enumerate(ws)]


def main():
    res, t = [], LEAD
    for lid, spk, text, pause in LINES:
        a = load(EL / f"{lid}.mp3", OUT / f"{lid}_raw.wav", EL_TEMPO.get(spk, 1.0))
        on, hop = speech_frames(a)
        idx = np.nonzero(on)[0]
        s0 = max(0, idx[0] * hop - int(0.03 * SR))
        s1 = min(len(a), (idx[-1] + 1) * hop + int(0.08 * SR))
        a = a[s0:s1]
        wav = OUT / f"{lid}.wav"
        save(a, wav)
        dur = len(a) / SR
        res.append(dict(id=lid, speaker=spk, text=text, wav=str(wav), dur=dur, speech=dur,
                        words=words_for(text, a), start=t))
        t += dur + pause
    (OUT / "timeline.json").write_text(json.dumps(dict(lines=res, total=t), ensure_ascii=False, indent=1))
    for r in res:
        print(f'{r["start"]:6.2f} {r["speech"]:5.2f} {r["speaker"]:7s} {r["text"][:60]}')
    print("TOTAL", round(t, 2))


if __name__ == "__main__":
    main()
