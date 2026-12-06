"""Lädt die ElevenLabs-Aufnahmen (elevenlabs.json) nach build/weihnachtsgeld/el/ und schreibt build/weihnachtsgeld/lines.json
im gleichen Format wie tts.py. Danach: python3 build_audio.py && node render.js"""
import json, os, ssl, subprocess, urllib.request
from pathlib import Path
from script import LINES
HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "build" / "weihnachtsgeld"
EL = OUT / "el"; EL.mkdir(parents=True, exist_ok=True)
man = json.loads((HERE / "elevenlabs.json").read_text())["lines"]
from voicematch import tempo_factors
TEMPO = {"chef": 1.0, "mit": 1.0}   # Fortsetzung der Familie-Folge: Originaltempo wie im Familie-Video (Nutzerwunsch)
print("Tempo-Faktoren:", {k: round(v, 3) for k, v in TEMPO.items()})
res = []
for lid, spk, text, *_ in LINES:
    mp3, wav = EL / f"{lid}.mp3", EL / f"{lid}.wav"
    if not mp3.exists():
        ca = "/root/.ccr/ca-bundle.crt"
        ctx = ssl.create_default_context(cafile=ca) if os.path.exists(ca) else ssl.create_default_context()
        with urllib.request.urlopen(man[lid]["url"], context=ctx) as r:
            mp3.write_bytes(r.read())
    f = TEMPO[spk]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + (["-ss", str(man[lid]["skip"])] if "skip" in man[lid] else []) + ["-i", str(mp3)] + (["-t", str(man[lid]["cut"])] if "cut" in man[lid] else []) + ["-af", f"atempo={f:.4f}", "-ar", "48000", "-ac", "1", str(wav)], check=True)
    sk = man[lid].get("skip", 0)   # optional: Vorlauf (Atmer/Tag-Geräusch) abschneiden
    words = [dict(w, start=max(0, w["start"] - sk) / f, end=max(0, w["end"] - sk) / f) for w in man[lid]["words"]]
    res.append(dict(id=lid, speaker=spk, text=text, wav=str(wav), words=words, gain=0.0))
    print("ok", lid)
(OUT / "lines.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
print("fertig -> jetzt: python3 build_audio.py && node render.js")
