"""Stimmen je Zeile (edge-tts, mit Wortgrenzen) -> build/chef/*.wav + lines.json"""
import asyncio, json, os, ssl, subprocess
from pathlib import Path
import edge_tts
import edge_tts.communicate as _ec
from script import LINES, VOICES

OUT = Path(__file__).resolve().parents[2] / "build" / "chef"
OUT.mkdir(parents=True, exist_ok=True)
PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
_ca = "/root/.ccr/ca-bundle.crt"
if os.path.exists(_ca):
    _ec._SSL_CTX = ssl.create_default_context(cafile=_ca)


async def synth(lid, spk, text, rate, pitch):
    mp3 = OUT / f"{lid}.mp3"
    words = []
    comm = edge_tts.Communicate(text, VOICES[spk], rate=rate, pitch=pitch,
                                boundary="WordBoundary", proxy=PROXY)
    with open(mp3, "wb") as f:
        async for c in comm.stream():
            if c["type"] == "audio":
                f.write(c["data"])
            elif c["type"] == "WordBoundary":
                words.append({"text": c["text"], "start": c["offset"] / 1e7,
                              "end": (c["offset"] + c["duration"]) / 1e7})
    wav = OUT / f"{lid}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-ar", "48000", "-ac", "1", str(wav)], check=True)
    return dict(id=lid, speaker=spk, text=text, wav=str(wav), words=words)


async def main():
    res = []
    for lid, spk, text, rate, pitch, gain, _start in LINES:
        r = await synth(lid, spk, text, rate, pitch)
        r["gain"] = gain
        res.append(r)
        print(lid, round(r["words"][0]["start"], 2), round(r["words"][-1]["end"], 2), text)
    (OUT / "lines.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))

asyncio.run(main())
