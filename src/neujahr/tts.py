"""Russische Sprecherstimme je Satz (edge-tts) mit Wort-Timings -> build/neujahr/."""
import asyncio, json, os, ssl, subprocess
from pathlib import Path
import edge_tts
import edge_tts.communicate as _ec

PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
_ca = os.environ.get("SSL_CERT_FILE") or "/root/.ccr/ca-bundle.crt"
if os.path.exists(_ca):
    _ec._SSL_CTX = ssl.create_default_context(cafile=_ca)

VOICE = "ru-RU-SvetlanaNeural"
# (Schlüssel, Text, Tempo, Pause danach in s)
LINES = [
    ("intro", "Дорогая наша семья!", "+0%", 0.7),
    ("names", "Это поздравление для вас, самых родных и самых крутых!", "+0%", 0.9),
    ("chat", "Спасибо каждому из вас! За звонки, за шутки, за наш семейный чат, где всегда тепло.", "-2%", 0.8),
    ("w1", "Пусть новый год принесёт крепкое здоровье,", "-2%", 0.25),
    ("w2", "мир и уют в каждом доме,", "-2%", 0.25),
    ("w3", "море радости и смеха,", "-2%", 0.25),
    ("w4", "и пусть сбудутся все мечты!", "-2%", 0.9),
    ("c3", "Три!", "+0%", 0), ("c2", "Два!", "+0%", 0), ("c1", "Один!", "+0%", 0),
    ("final", "С Новым годом, родные!", "+0%", 0.5),
    ("final2", "Вы у нас самые лучшие! Мы вас очень любим!", "-2%", 3.6),
]
# Namen nur lokal (names.json, nicht im Repo) und nur im Bild – sie gehen nicht an den Sprachdienst.
_n = Path(__file__).with_name("names.json")
NAMES = json.loads(_n.read_text()) if _n.exists() else ["Наша", "большая", "семья"]
OUT = Path(__file__).resolve().parents[2] / "build" / "neujahr"
OUT.mkdir(parents=True, exist_ok=True)


async def synth(sem, key, text, rate):
    """Eine Zeile vertonen; der Dienst bricht gelegentlich ab, daher Wiederholungen."""
    mp3, wav = OUT / f"{key}.mp3", OUT / f"{key}.wav"
    async with sem:
        for attempt in range(4):
            words = []
            try:
                with open(mp3, "wb") as f:
                    async for c in edge_tts.Communicate(text, VOICE, rate=rate, boundary="WordBoundary",
                                                        proxy=PROXY).stream():
                        if c["type"] == "audio":
                            f.write(c["data"])
                        elif c["type"] == "WordBoundary":
                            words.append([c["offset"] / 1e7, (c["offset"] + c["duration"]) / 1e7])
                break
            except edge_tts.exceptions.EdgeTTSException as e:
                print("retry", key, type(e).__name__)
                if attempt == 3:
                    raise
                await asyncio.sleep(2 ** attempt)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-ar", "44100", "-ac", "1", wav], check=True)
    assert len(text.split()) == len(words), (text, words)
    return words


async def main():
    sem = asyncio.Semaphore(3)
    allw = await asyncio.gather(*(synth(sem, k, x, r) for k, x, r, _ in LINES))
    t, res = 0.9, []
    for (key, text, _, pause), words in zip(LINES, allw):
        end = words[-1][1]
        res.append({"key": key, "start": round(t, 3), "end": round(t + end, 3),
                    "words": [[w, round(t + a, 3), round(t + b, 3)] for w, (a, b) in zip(text.split(), words)]})
        t += 1.0 if key in ("c3", "c2", "c1") else end + pause
    (OUT / "timeline.json").write_text(json.dumps({"total": round(t, 2), "names": NAMES, "lines": res}, ensure_ascii=False, indent=1))
    for r in res:
        print(r["key"], r["start"], r["end"])
    print("total", t)

asyncio.run(main())
