"""Tighten the ElevenLabs voiceover and derive phrase/word timings.

voice_raw.mp3 (one ElevenLabs take, voice "Fiete Waterkant") is split at its
pauses; each pause is shortened to GAP, the whole track is sped up by TEMPO,
and every speech segment is mapped to one phrase of PHRASES. Word timings
inside a phrase are spread by character length. Small synthetic SFX (stamp
thud, cash-register "ka-ching") are mixed in at the reveal moments.

Output: build/fullprice/voice.wav, build/fullprice/timeline.json
"""
import json
import re
import subprocess
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "build" / "fullprice"
OUT.mkdir(parents=True, exist_ok=True)
SR = 44100
GAP = 0.18
TEMPO = 1.12

# One entry per speech segment of voice_raw.mp3 (in order), with a tag that
# render.py uses for scene logic.
PHRASES = [
    ("hook", "Drei Leute dachten, Silvester wird billig."),
    ("spoiler", "Spoiler:"),
    ("spoiler2", "Sie haben den vollen Preis bezahlt."),
    ("c0_intro", "Kevin zündet schon am achtundzwanzigsten Dezember Böller."),
    ("c0_thought", "Er dachte: kostet doch nix."),
    ("c0_real", "Realität:"),
    ("c0_label", "Bußgeld."),
    ("c0_amount", "Bis zu zehntausend Euro."),
    ("c1_intro", "Dennis holt sich Böller aus Polen –"),
    ("c1_intro2", "ohne deutsche Zulassung."),
    ("c1_thought", "Er dachte: Schnäppchen."),
    ("c1_real", "Realität:"),
    ("c1_label", "Straftat."),
    ("c1_amount", "Bis zu drei Jahre Haft."),
    ("c2_intro", "Marco schießt aus Spaß eine Rakete auf seinen Kumpel."),
    ("c2_thought", "Er dachte:"),
    ("c2_thought2", "war doch nur Spaß."),
    ("c2_real", "Realität:"),
    ("c2_label", "gefährliche Körperverletzung."),
    ("c2_amount", "Sechs Monate bis zehn Jahre."),
    ("cta", "Kennst du einen Kevin, Dennis oder Marco?"),
    ("cta2", "Markier ihn –"),
    ("cta3", "bevor er den vollen Preis zahlt."),
]


def load_raw():
    pcm = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(HERE / "voice_raw.mp3"),
         "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"])
    return np.frombuffer(pcm, np.int16).astype(np.float32) / 32768


def segments(x, thr_db=-35, min_sil=0.25):
    win = int(SR * 0.01)
    n = len(x) // win
    rms = np.sqrt(np.mean(x[: n * win].reshape(n, win) ** 2, axis=1) + 1e-12)
    loud = 20 * np.log10(rms) > thr_db
    segs, start, quiet = [], None, 0
    for i, l in enumerate(loud):
        if l:
            if start is None:
                start = i
            quiet = 0
        elif start is not None:
            quiet += 1
            if quiet * win / SR >= min_sil:
                segs.append((start, i - quiet + 1))
                start, quiet = None, 0
    if start is not None:
        segs.append((start, n))
    return [(max(0, a * win - int(0.03 * SR)), min(len(x), b * win + int(0.05 * SR))) for a, b in segs]


def tone(freq, dur, decay, amp):
    t = np.arange(int(SR * dur)) / SR
    return amp * np.sin(2 * np.pi * freq * t) * np.exp(-t * decay)


def sfx_stamp():
    t = np.arange(int(SR * 0.35)) / SR
    body = np.sin(2 * np.pi * (90 - 40 * t) * t) * np.exp(-t * 14)
    noise = np.random.default_rng(1).normal(0, 1, len(t)) * np.exp(-t * 60)
    return 0.55 * body + 0.18 * noise


def sfx_ching():
    a = tone(2093, 0.6, 7, 0.22) + tone(3136, 0.6, 9, 0.12)
    c = tone(2637, 0.7, 6, 0.2) + tone(3951, 0.7, 8, 0.1)
    return np.concatenate([a[: int(SR * 0.09)], c])


def main():
    x = load_raw()
    segs = segments(x)
    if len(segs) != len(PHRASES):
        raise SystemExit(f"{len(segs)} segments vs {len(PHRASES)} phrases: {[(round(a/SR,2), round(b/SR,2)) for a,b in segs]}")
    parts, timeline, t = [np.zeros(int(SR * 0.12))], [], 0.12
    for (a, b), (tag, text) in zip(segs, PHRASES):
        chunk = x[a:b]
        dur = len(chunk) / SR
        words = text.split()
        weights = [len(re.sub(r"\W", "", w)) + 2 for w in words]
        tot, acc, wl = sum(weights), 0, []
        for w, wt in zip(words, weights):
            ws = t + 0.03 + (dur - 0.08) * acc / tot
            acc += wt
            wl.append({"text": w, "start": round(ws, 3), "end": round(t + 0.03 + (dur - 0.08) * acc / tot, 3)})
        timeline.append({"tag": tag, "text": text, "start": round(t, 3), "end": round(t + dur, 3), "words": wl})
        parts += [chunk, np.zeros(int(SR * GAP))]
        t += dur + GAP
    parts.append(np.zeros(int(SR * 1.2)))
    voice = np.concatenate(parts)

    # SFX: stamp on each reveal label, ka-ching on each amount.
    def mix(sound, at):
        i = int(at * SR)
        voice[i:i + len(sound)] += sound[: len(voice) - i]
    ph = {p["tag"]: p for p in timeline}
    for tag in ("spoiler2", "c0_label", "c1_label", "c2_label"):
        mix(sfx_stamp(), ph[tag]["start"])
    for tag in ("c0_amount", "c1_amount", "c2_amount"):
        mix(sfx_ching(), ph[tag]["start"])

    voice = np.clip(voice / max(1e-6, np.abs(voice).max()) * 0.95, -1, 1)
    slow = OUT / "voice_1x.wav"
    with wave.open(str(slow), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((voice * 32767).astype(np.int16).tobytes())
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", str(slow),
                           "-af", f"atempo={TEMPO}", str(OUT / "voice.wav")])
    total = len(voice) / SR / TEMPO
    for p in timeline:
        for k in ("start", "end"):
            p[k] = round(p[k] / TEMPO, 3)
        for w in p["words"]:
            for k in ("start", "end"):
                w[k] = round(w[k] / TEMPO, 3)
    (OUT / "timeline.json").write_text(json.dumps({"duration": total, "phrases": timeline}, ensure_ascii=False, indent=1))
    for p in timeline:
        print(f'{p["start"]:6.2f} {p["end"]:6.2f} {p["tag"]:12} {p["text"]}')
    print("total", round(total, 2))


if __name__ == "__main__":
    main()
