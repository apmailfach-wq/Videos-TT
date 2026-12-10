"""Dialogspuren für "Der Bäcker im Jahr 2099" -> build/baecker2099/voice/<id>.wav (48 kHz mono).

Quelle je Zeile:
  1. build/baecker2099/voice/eleven_<id>.mp3, falls vorhanden (z. B. die ElevenLabs-Takes
     aus dem Flow "Bäcker 2099 – Stimmen" herunterladen und so benennen), sonst
  2. edge-tts (kostenlos).
Cyborg-Zeilen bekommen danach per ffmpeg den Roboter-Effekt (tiefer + Vocoder + Metall-Hall).
"""
import asyncio
import os
import ssl
import subprocess
from pathlib import Path

import edge_tts
import edge_tts.communicate as _ec

PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
_ca = os.environ.get("SSL_CERT_FILE") or "/root/.ccr/ca-bundle.crt"
if os.path.exists(_ca):
    _ec._SSL_CTX = ssl.create_default_context(cafile=_ca)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build" / "baecker2099" / "voice"

# id, Figur, Text (edge-tts), Stimme, Tempo, Tonhöhe
LINES = [
    ("cyborg1", "cyborg", "Ein Croissant. Ich zahle mit meinem implantierten Quanten-Krypto-Chip.",
     "de-DE-ConradNeural", "-12%", "-12Hz"),
    ("oma1", "oma", "Nehmen wir nicht. ... Nur Bares ist Wahres, junger Mann.",
     "de-DE-KatjaNeural", "-12%", "-10Hz"),
    ("cyborg2", "cyborg", "Sys... System-Fehler. Bar... Bargeld... existiert nicht mehr.",
     "de-DE-ConradNeural", "-8%", "-12Hz"),
    ("oma2", "oma", "Fehlen noch zwei Euro achtundvierzig.", "de-DE-KatjaNeural", "+0%", "-10Hz"),
]

ROBOT = ("aresample=48000,asetrate=48000*0.86,aresample=48000,atempo=1.1628,"
         "asplit=2[a][b];"
         "[a]afftfilt=real='hypot(re,im)*sin(0)':imag='hypot(re,im)*cos(0)':win_size=512:overlap=0.75[r];"
         "[r][b]amix=inputs=2:weights='0.55 0.75',"
         "aecho=0.8:0.5:22|37:0.35|0.25,highpass=f=70,loudnorm=I=-16:TP=-1.5")
HUMAN = "highpass=f=80,loudnorm=I=-16:TP=-1.5"


async def tts(text, voice, rate, pitch, mp3):
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, proxy=PROXY)
    await comm.save(str(mp3))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for lid, who, text, voice, rate, pitch in LINES:
        src = OUT / f"eleven_{lid}.mp3"
        if not src.exists():
            src = OUT / f"edge_{lid}.mp3"
            if not src.exists():
                asyncio.run(tts(text, voice, rate, pitch, src))
        fx = ROBOT if who == "cyborg" else HUMAN
        # Stille am Anfang/Ende abschneiden, damit die Zeile genau auf dem Cue startet
        trim = "silenceremove=start_periods=1:start_threshold=-45dB,areverse," \
               "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ac", "1", "-ar", "48000",
                        "-filter_complex", "[0:a]" + trim + fx, str(OUT / f"{lid}.wav")], check=True)
        dur = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "csv=p=0", str(OUT / f"{lid}.wav")]).decode().strip()
        print(f"{lid:8s} {float(dur):5.2f}s  <- {src.name}")


if __name__ == "__main__":
    main()
