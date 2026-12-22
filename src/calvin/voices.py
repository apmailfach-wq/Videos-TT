"""Cut the ElevenLabs takes into single lines and write build/calvin/timings.json (word times by faster-whisper).

Expects build/calvin/takes/<take>.mp3; a take holds the lines listed in TAKES, separated by a pause.
"""
import json
import re
import subprocess
import sys
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np

from script import SCENES

B = Path(__file__).resolve().parents[2] / "build" / "calvin"
TAKES = {"hook": "h1", "erz1": "h2 h3", "erz2a": "a1", "legal": "a2", "erz2b": "b1 b2", "erz3": "m1", "erz4": "n1 n2 n3 n4", "erz5": "k1 k2", "erz6": "r1 q1",
         "calvin1": "c1 c2 c3", "calvin2": "c4", "oma": "o1", "finn1": "f1", "finn2": "f2", "herbert": "g1 g2"}
SR = 48000
TEMPO = 1.07                                                  # a little faster, same pitch


def norm(s):
    s = s.lower().replace("ß", "ss")
    for a, b in (("zwanzig", "20"), ("zwei", "2"), ("drei", "3"), ("eins", "1"), ("einer", "1"), ("eine", "1")):
        s = re.sub(rf"\b{a}\b", b, s)
    return re.sub(r"[^\wäöü]", "", s)


def pcm(path, sr):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def main():
    from faster_whisper import WhisperModel
    model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
    lines = {s["key"]: s for s in SCENES}
    out = {}
    (B / "lines").mkdir(exist_ok=True)
    for take, keys in TAKES.items():
        keys = keys.split()
        x = pcm(B / "takes" / f"{take}.mp3", SR)
        seg, _ = model.transcribe(pcm(B / "takes" / f"{take}.mp3", 16000), language="de", word_timestamps=True, beam_size=5,
                                  initial_prompt="Dennis, BMW M4 Competition, 510 PS, Lkw, Finn, Oma, Opa, Sichtfahrgebot.")
        heard = [(norm(q), v.start, v.end) for s in seg for v in s.words for q in [v.word] if norm(q)]
        toks = [(k, t.strip(".,!?:„“"), norm(t)) for k in keys for t in lines[k]["text"].split() if norm(t)]
        tm = [None] * len(toks)
        for a, b, n in SequenceMatcher(None, [t[2] for t in toks], [w[0] for w in heard], autojunk=False).get_matching_blocks():
            for i in range(n):
                tm[a + i] = heard[b + i][1:]
        hit = sum(t is not None for t in tm) / len(tm)
        i = 0
        while i < len(tm):                                    # words heard differently: spread between their neighbours
            if tm[i] is None:
                j = i
                while j < len(tm) and tm[j] is None:
                    j += 1
                a = tm[i - 1][1] if i else (heard[0][1] if heard else 0)
                b = tm[j][0] if j < len(tm) else (heard[-1][2] if heard else len(x) / SR)
                L = [len(t[1]) for t in toks[i:j]]
                for q in range(i, j):
                    p0, p1 = sum(L[:q - i]) / sum(L), sum(L[:q - i + 1]) / sum(L)
                    tm[q] = (a + (b - a) * p0, a + (b - a) * p1)
                i = j
            else:
                i += 1
        print(f"{take}: {hit:.0%} | {' '.join(w[0] for w in heard)}")
        f = SR // 100                                          # 10 ms loudness frames
        e = np.sqrt(np.mean(x[:len(x) // f * f].reshape(-1, f) ** 2, axis=1))
        loud = e > max(e) * .03
        spans = [(min(tm[i][0] for i, t in enumerate(toks) if t[0] == k), max(tm[i][1] for i, t in enumerate(toks) if t[0] == k)) for k in keys]
        cuts = [0.0]
        for (_, a), (b, _) in zip(spans, spans[1:]):           # cut in the middle of the longest quiet stretch
            i0, i1 = int(max(0, a - .4) * 100), int((b + .4) * 100)
            best, run = (0, (i0 + i1) // 2), 0
            for i in range(i0, min(i1, len(loud))):
                run = 0 if loud[i] else run + 1
                best = max(best, (run, i - run // 2))
            cuts.append(best[1] / 100)
        cuts.append(len(x) / SR)
        for k, a, b in zip(keys, cuts, cuts[1:]):
            idx = np.flatnonzero(loud[int(a * 100):int(b * 100)])
            a, b = a + max(0, idx[0] / 100 - .05), min(b, a + idx[-1] / 100 + .13)
            y = x[int(a * SR):int(b * SR)]
            n = min(480, len(y) // 4)
            y[:n] *= np.linspace(0, 1, n)
            y[-n:] *= np.linspace(1, 0, n)
            y *= .1 / max(1e-4, np.sqrt(np.mean(y[np.abs(y) > .01] ** 2)))      # same loudness for every speaker
            y = np.tanh(y * 1.05)
            p = B / "lines" / f"{k}.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-i", "-", "-af", f"atempo={TEMPO}", str(p)],
                           input=y.astype(np.float32).tobytes(), check=True)
            out[k] = dict(audio=str(p), duration=len(y) / SR / TEMPO + lines[k]["gap"],
                          words=[dict(text=t[1], start=max(0, tm[i][0] - a) / TEMPO, end=max(.05, tm[i][1] - a) / TEMPO) for i, t in enumerate(toks) if t[0] == k])
    (B / "timings.json").write_text(json.dumps([out[s["key"]] for s in SCENES], ensure_ascii=False, indent=1))
    print("total", round(sum(o["duration"] for o in out.values()), 1), "s")


if __name__ == "__main__":
    sys.exit(main())
