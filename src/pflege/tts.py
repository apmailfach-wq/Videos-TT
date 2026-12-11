"""Voiceover je Szene (edge-tts) + Wort-Timings -> build/pflege/."""
import asyncio, json, os, ssl, subprocess
from pathlib import Path
import edge_tts
import edge_tts.communicate as _ec

PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
_ca = os.environ.get("SSL_CERT_FILE") or "/root/.ccr/ca-bundle.crt"
if os.path.exists(_ca):
    _ec._SSL_CTX = ssl.create_default_context(cafile=_ca)

from script import SCENES, VOICE, RATE, PITCH

OUT = Path(__file__).resolve().parents[2] / "build" / "pflege"
OUT.mkdir(parents=True, exist_ok=True)


async def synth(idx, text):
    comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH,
                                boundary="WordBoundary", proxy=PROXY)
    mp3 = OUT / f"scene{idx}.mp3"
    words = []
    with open(mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append({"text": chunk["text"],
                              "start": chunk["offset"] / 1e7,
                              "end": (chunk["offset"] + chunk["duration"]) / 1e7})
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(mp3)]).decode().strip())
    return {"audio": str(mp3), "duration": dur, "words": words}


async def main():
    res = [await synth(i, s["text"]) for i, s in enumerate(SCENES)]
    (OUT / "timings.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    t = 0
    for i, (s, r) in enumerate(zip(SCENES, res)):
        t += s["pause"]
        print(i, s["key"], "start", round(t, 2), "dur", round(r["duration"], 2), len(r["words"]))
        t += r["duration"]
    print("total", round(t, 2))

asyncio.run(main())
