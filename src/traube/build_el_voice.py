"""Split the ElevenLabs voiceover (one take, voice "Jan - Social Media Creator", eleven_v4)
into per-scene files + timings.json so render.py can use it:

    python3 build_el_voice.py /path/to/elevenlabs.mp3
    VOICE_DIR=traube_el python3 render.py
"""
import json, subprocess, sys
from pathlib import Path

from script import SCENES

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "build" / "traube_el"
OUT.mkdir(parents=True, exist_ok=True)
src = sys.argv[1]
words = json.loads((HERE / "elevenlabs_words.json").read_text())
total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                       "csv=p=0", src]).decode())
# assign words to scenes by word count of the script text
counts = [len(s["text"].split()) for s in SCENES]
groups, i = [], 0
for n in counts:
    groups.append(words[i:i + n])
    i += n
assert i == len(words), (i, len(words))
cuts = [0.0] + [max(g[0]["start"] - 0.12, prev[-1]["end"] + 0.02) for prev, g in zip(groups, groups[1:])] + [total]
res = []
for k, g in enumerate(groups):
    a, b = cuts[k], cuts[k + 1]
    mp3 = OUT / f"scene{k}.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ss", f"{a:.3f}", "-to", f"{b:.3f}",
                    "-ar", "48000", "-ac", "1", str(mp3)], check=True)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                         "csv=p=0", str(mp3)]).decode())
    ws = [dict(text=w["text"].rstrip(",.:!?") if not w["text"].endswith(("?", "!")) else w["text"].rstrip("!?"),
               start=w["start"] - a, end=w["end"] - a) for w in g]
    res.append(dict(audio=str(mp3), duration=dur, words=ws))
    print(k, round(dur, 2), ws[0]["text"], "…", ws[-1]["text"])
(OUT / "timings.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
