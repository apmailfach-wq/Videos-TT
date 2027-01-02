"""Voiceover per part with edge-tts, trimmed and checked against the 3 s slot -> build/trendlab/."""
import asyncio, json, os, ssl, subprocess
from pathlib import Path
import edge_tts
import edge_tts.communicate as _ec
from script import SCENES, VOICE, SLOT, LEAD

PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
_ca = os.environ.get("SSL_CERT_FILE") or "/root/.ccr/ca-bundle.crt"
if os.path.exists(_ca):
    _ec._SSL_CTX = ssl.create_default_context(cafile=_ca)

OUT = Path(__file__).resolve().parents[2] / "build" / "trendlab"
OUT.mkdir(parents=True, exist_ok=True)


async def synth(i, sc):
    mp3, wav, meta = OUT / f"v{i}.mp3", OUT / f"v{i}.wav", OUT / f"v{i}.json"
    key = [sc["text"], sc["rate"], VOICE]
    if meta.exists() and json.loads(meta.read_text())["key"] == key:   # unchanged line: no new request
        words = json.loads(meta.read_text())["words"]
    else:
        comm = edge_tts.Communicate(sc["text"], VOICE, rate=sc["rate"], boundary="WordBoundary", proxy=PROXY)
        audio, words = b"", []
        async for c in comm.stream():
            if c["type"] == "audio":
                audio += c["data"]
            elif c["type"] == "WordBoundary":
                words.append([c["text"], c["offset"] / 1e7, (c["offset"] + c["duration"]) / 1e7])
        mp3.write_bytes(audio)
        meta.write_text(json.dumps({"key": key, "words": words}))
    # cut the leading/trailing silence by word timing
    t0, t1 = max(0, words[0][1] - 0.04), words[-1][2] + 0.10
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t0), "-to", str(t1), "-i", str(mp3),
                    "-af", f"afade=t=out:st={t1 - t0 - 0.05}:d=0.05", "-ar", "48000", "-ac", "1", str(wav)], check=True)
    lead = sc.get("lead", LEAD)
    base = i * SLOT + lead - t0
    dur = t1 - t0
    print(i, f"{dur:.2f}s", "" if lead + dur <= SLOT else "!! too long for the slot")
    return {"start": i * SLOT + lead, "dur": dur, "words": [[w, a + base, b + base] for w, a, b in words]}


async def retry(i, sc, tries=5):
    for n in range(tries):   # the service sometimes drops the connection
        try:
            return await synth(i, sc)
        except edge_tts.exceptions.EdgeTTSException:
            if n == tries - 1:
                raise
            await asyncio.sleep(5 * (n + 1))


async def main():
    res = [await retry(i, s) for i, s in enumerate(SCENES)]
    (OUT / "timings.json").write_text(json.dumps(res, indent=1))
    for r in res:
        print(" ".join(f"{w}@{a:.2f}" for w, a, _ in r["words"]))

asyncio.run(main())
