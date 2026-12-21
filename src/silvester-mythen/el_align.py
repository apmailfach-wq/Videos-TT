"""Turn one ElevenLabs voiceover (voice-elevenlabs-jan.mp3) into per-scene audio + word timings for render.py.

Word times come from offline Vosk recognition (German small model); the script's words are matched to
the recognised words with difflib, unmatched words are interpolated. Output: build/silvester-el/.
Usage: python3 el_align.py <vosk-model-dir>
"""
import difflib, json, re, subprocess, sys, wave
from pathlib import Path
from vosk import Model, KaldiRecognizer
from script import SCENES

OUT = Path(__file__).resolve().parents[2] / "build" / "silvester-mythen"
OUT.mkdir(parents=True, exist_ok=True)
SRC = Path(__file__).resolve().parent / "voice-elevenlabs-jan.mp3"
SPOKEN = {"50.000": "fünfzigtausend", "50.000.": "fünfzigtausend", "29": "neunundzwanzigsten", "31": "einunddreißigsten", "18": "achtzehn",
          "12": "zwölf", "f1": "f eins", "f2": "f zwei", "ce-zeichen": "c e zeichen", "schreibt's": "schreibts",
          "gibt's": "gibts", "306d": "drei null sechs d", "31.": "einunddreißigste", "16": "sechzehn", "2.": "zweiten", "fachwerk-": "fachwerk"}


def norm(w):
    wl = w.lower().strip(",:!?–")
    if wl in SPOKEN: return SPOKEN[wl]
    w = wl.strip(".")
    return SPOKEN.get(w, w)


wav = OUT / "full16k.wav"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(SRC), "-ac", "1", "-ar", "16000",
                str(wav)], check=True)
rec = KaldiRecognizer(Model(sys.argv[1]), 16000)
rec.SetWords(True)
hyp = []
with wave.open(str(wav)) as wf:
    while True:
        data = wf.readframes(4000)
        if not data:
            break
        if rec.AcceptWaveform(data):
            hyp += json.loads(rec.Result()).get("result", [])
    hyp += json.loads(rec.FinalResult()).get("result", [])

# script tokens (sub-tokens so compounds like "c e zeichen" can match several recognised words)
toks = []
for si, sc in enumerate(SCENES):
    for raw in sc["text"].split():
        if raw in ("–", "-"):
            continue
        toks.append(dict(text=raw.strip(".,:!?"), scene=si, parts=norm(raw).split()))
flat, owner = [], []
for i, t in enumerate(toks):
    for p in t["parts"]:
        flat.append(p)
        owner.append(i)
hw = [h["word"] for h in hyp]
sm = difflib.SequenceMatcher(None, flat, hw, autojunk=False)
st, en = [None] * len(toks), [None] * len(toks)
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        i, h = owner[a + k], hyp[b + k]
        st[i] = h["start"] if st[i] is None else min(st[i], h["start"])
        en[i] = h["end"] if en[i] is None else max(en[i], h["end"])
# fuzzy pass for near-misses in unmatched gaps (same position order)
print("matched", sum(s is not None for s in st), "/", len(toks))
# interpolate missing by syllable-ish length
def L(t): return max(1, len(re.findall(r"[aeiouäöüy]+", " ".join(t["parts"]))))
i = 0
total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                       "csv=p=0", str(wav)]).decode())
while i < len(toks):
    if st[i] is not None:
        i += 1
        continue
    j = i
    while j < len(toks) and st[j] is None:
        j += 1
    t0 = en[i - 1] if i else 0.1
    t1 = st[j] if j < len(toks) else total - 0.2
    tot = sum(L(toks[k]) for k in range(i, j))
    t = t0
    for k in range(i, j):
        d = (t1 - t0) * L(toks[k]) / tot
        st[k], en[k] = t, t + d
        t += d
    i = j

# scene cuts in the middle of the pause between scenes
cuts = [0.0]
for si in range(1, len(SCENES)):
    last = max(en[k] for k, t in enumerate(toks) if t["scene"] == si - 1)
    first = min(st[k] for k, t in enumerate(toks) if t["scene"] == si)
    cuts.append((last + first) / 2)
cuts.append(total)
res = []
for si in range(len(SCENES)):
    a, b = cuts[si], cuts[si + 1]
    out = OUT / f"scene{si}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(SRC), "-ss", f"{a:.3f}", "-to",
                    f"{b:.3f}", "-ar", "48000", "-ac", "1", str(out)], check=True)
    words = [dict(text=t["text"], start=st[k] - a, end=en[k] - a) for k, t in enumerate(toks) if t["scene"] == si]
    res.append(dict(audio=str(out), duration=b - a, words=words))
    print(si, round(b - a, 2), " ".join(f"{w['text']}@{w['start']:.1f}" for w in words[:6]))
(OUT / "timings.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
