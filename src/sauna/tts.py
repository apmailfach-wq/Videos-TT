"""Voiceover je Zeile mit edge-tts (+ Wortzeiten) -> build/sauna/."""
import asyncio, json, os, ssl, subprocess
from pathlib import Path
import edge_tts
import edge_tts.communicate as _ec
from script import LINES, VOICES

PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
_ca = os.environ.get("SSL_CERT_FILE") or "/root/.ccr/ca-bundle.crt"
if os.path.exists(_ca):
    _ec._SSL_CTX = ssl.create_default_context(cafile=_ca)

OUT = Path(__file__).resolve().parents[2] / "build" / "sauna"
OUT.mkdir(parents=True, exist_ok=True)


async def synth(i, who, text):
    voice, rate, pitch = VOICES[who]
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch,
                                boundary="WordBoundary", proxy=PROXY)
    mp3 = OUT / f"line{i:02d}.mp3"
    words = []
    with open(mp3, "wb") as f:
        async for c in comm.stream():
            if c["type"] == "audio":
                f.write(c["data"])
            elif c["type"] == "WordBoundary":
                words.append({"text": c["text"], "start": c["offset"] / 1e7,
                              "end": (c["offset"] + c["duration"]) / 1e7})
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(mp3)]).decode())
    return {"audio": str(mp3), "duration": dur, "words": words}


async def main():
    res = []
    for i, (scene, who, text) in enumerate(LINES):
        r = await synth(i, who, text)
        r.update(scene=scene, who=who, text=text)
        res.append(r)
        print(i, who, round(r["duration"], 2), len(r["words"]))
    (OUT / "timings.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print("total", round(sum(r["duration"] for r in res), 2))

asyncio.run(main())
