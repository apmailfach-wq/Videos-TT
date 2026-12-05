"""Lädt die ElevenLabs-Aufnahmen (elevenlabs.json) nach build/team/el/ und schreibt build/team/lines.json
im gleichen Format wie tts.py. Danach: python3 build_audio.py && node render.js"""
import json, os, ssl, subprocess, urllib.request
from pathlib import Path
from script import LINES
HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "build" / "team"
EL = OUT / "el"; EL.mkdir(parents=True, exist_ok=True)
man = json.loads((HERE / "elevenlabs.json").read_text())["lines"]
from voicematch import tempo_factors
TEMPO = tempo_factors(man, LINES)   # Sprechtempo der Serie (voicematch.TARGET_RATE), Tonhöhe bleibt
print("Tempo-Faktoren:", {k: round(v, 3) for k, v in TEMPO.items()})
res = []
for lid, spk, text, *_ in LINES:
    mp3, wav = EL / f"{lid}.mp3", EL / f"{lid}.wav"
    if not mp3.exists():
        ca = "/root/.ccr/ca-bundle.crt"
        ctx = ssl.create_default_context(cafile=ca) if os.path.exists(ca) else ssl.create_default_context()
        with urllib.request.urlopen(man[lid]["url"], context=ctx) as r:
            mp3.write_bytes(r.read())
    f = TEMPO[spk]   # Sprechtempo wie im Familie-Video (Tonhöhe bleibt)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-af", f"atempo={f:.4f}", "-ar", "48000", "-ac", "1", str(wav)], check=True)
    words = [dict(w, start=w["start"] / f, end=w["end"] / f) for w in man[lid]["words"]]
    res.append(dict(id=lid, speaker=spk, text=text, wav=str(wav), words=words, gain=0.0))
    print("ok", lid)
(OUT / "lines.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
print("fertig -> jetzt: python3 build_audio.py && node render.js")
