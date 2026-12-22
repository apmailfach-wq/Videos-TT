"""Jan-Voiceover (eine Datei) -> Wortzeiten je Abschnitt für render.py.
Wortzeiten per Vosk (vosk-model-small-de-0.15, alphacephei.com), Skript-Abgleich mit difflib (wie src/silvester*/el_align.py).
Aufruf: python3 voice.py <voice.mp3> <vosk-model-dir> [tempo, z. B. 1.18]   -> build/kino3/voice.wav + build/kino3/voice.json
"""
import difflib, json, re, subprocess, sys, wave
from pathlib import Path
from script import SEGMENTS

OUT = Path(__file__).resolve().parents[2] / "build" / "kino3"
OUT.mkdir(parents=True, exist_ok=True)
SPOKEN = {"1927": "neunzehnhundert siebenundzwanzig", "2027": "zweitausend siebenundzwanzig",
          "2127": "zweitausend einhundert siebenundzwanzig", "100": "einhundert", "2": "zwei", "schreib's": "schreibs",
          "schwarz-weiß": "schwarz weiß"}


def norm(w):
    w = w.lower().strip(".,:!?–…")
    return SPOKEN.get(w, w)


def clean(text):
    return re.sub(r"\[[^\]]*\]", " ", text)


def main(src, model_dir, tempo=1.0):
    import vosk
    vosk.SetLogLevel(-1)
    wav16 = OUT / "voice16k.wav"
    raw, src = src, str(OUT / "voice_tempo.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f"atempo={tempo}", src], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", "16000", str(wav16)], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", "44100",
                    str(OUT / "voice.wav")], check=True)
    rec = vosk.KaldiRecognizer(vosk.Model(model_dir), 16000)
    rec.SetWords(True)
    hyp = []
    with wave.open(str(wav16)) as wf:
        while True:
            d = wf.readframes(4000)
            if not d:
                break
            if rec.AcceptWaveform(d):
                hyp += json.loads(rec.Result()).get("result", [])
        hyp += json.loads(rec.FinalResult()).get("result", [])
    toks = []
    for si, (sid, text) in enumerate(SEGMENTS):
        for raw in clean(text).split():
            if raw in ("–", "-", "…"):
                continue
            toks.append(dict(text=raw.strip(".,:!?…"), seg=sid, parts=norm(raw).split()))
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
    print("erkannt", sum(s is not None for s in st), "/", len(toks))
    total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                           "csv=p=0", str(wav16)]).decode())

    def L(t):
        return max(1, len(re.findall(r"[aeiouäöüy]+", " ".join(t["parts"]))))
    i = 0
    while i < len(toks):
        if st[i] is not None:
            i += 1
            continue
        j = i
        while j < len(toks) and st[j] is None:
            j += 1
        t0 = en[i - 1] if i else 0.05
        t1 = st[j] if j < len(toks) else total - 0.2
        tot = sum(L(toks[k]) for k in range(i, j))
        t = t0
        for k in range(i, j):
            d = (t1 - t0) * L(toks[k]) / tot
            st[k], en[k] = t, t + d
            t += d
        i = j
    words = [dict(text=t["text"], seg=t["seg"], start=round(st[k], 3), end=round(en[k], 3)) for k, t in enumerate(toks)]
    segs = {}
    for w in words:
        s = segs.setdefault(w["seg"], dict(start=w["start"], end=w["end"]))
        s["end"] = max(s["end"], w["end"])
    (OUT / "voice.json").write_text(json.dumps(dict(total=total, segs=segs, words=words), ensure_ascii=False, indent=1))
    for sid, s in segs.items():
        print(f"{sid:5s} {s['start']:6.2f} – {s['end']:6.2f}")
    print("Länge", round(total, 2))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
