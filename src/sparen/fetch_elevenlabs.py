"""Lädt die ElevenLabs-Aufnahmen (elevenlabs.json) nach build/sparen/el/ und schreibt build/sparen/lines.json
im gleichen Format wie tts.py. Danach: python3 build_audio.py && node render.js"""
import json, os, ssl, subprocess, urllib.request
from pathlib import Path
from script import LINES
HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "build" / "sparen"
EL = OUT / "el"; EL.mkdir(parents=True, exist_ok=True)
man = json.loads((HERE / "elevenlabs.json").read_text())["lines"]
from voicematch import tempo_factors
TEMPO = {k: min(max(v, 1.0), 1.1) for k, v in tempo_factors(man, LINES).items()}   # Folge soll knapp sein: nie langsamer als Original
print("Tempo-Faktoren:", {k: round(v, 3) for k, v in TEMPO.items()})
res = []
for lid, spk, text, *_ in LINES:
    mp3, wav = EL / f"{lid}.mp3", EL / f"{lid}.wav"
    local = HERE / "el" / f"{lid}.mp3"          # gesicherte Aufnahmen (ElevenLabs-Links laufen ab)
    if not mp3.exists() and local.exists():
        mp3.write_bytes(local.read_bytes())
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
for sfx in ("sfx_laugh.mp3", "sfx_porsche.mp3", "belt.mp3"):   # Lachen, Porsche, Gürtel (ElevenLabs SFX)
    if not (EL / sfx).exists(): (EL / sfx).write_bytes((HERE / "el" / sfx).read_bytes())
(OUT / "lines.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
print("fertig -> jetzt: python3 build_audio.py && node render.js")
