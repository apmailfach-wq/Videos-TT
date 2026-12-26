"""Cut the takes in audio/ into lines and write build/opa/timings.json (chorus.json: the other two who shout NEIN)."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
spec = importlib.util.spec_from_file_location("cut", HERE.parent / "calvin" / "voices.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
from script import CHORUS, SCENES  # noqa: E402

V.B = V.B.parent / "opa"
(V.B / "takes").mkdir(parents=True, exist_ok=True)
for f in (HERE / "audio").glob("*.mp3"):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f, V.B / "takes" / f.name], check=True)
V.TAKES = {"opa": "h1 h2 h3 h4 n1", "oma": "g1 g2 g3 g4", "finn": "f1 nf", "cop": "p1 nc"}
V.TEMPO = 1.2                                                 # same for all episodes, see FIGUREN.md
V.SCENES = SCENES + CHORUS
V.main()
T = json.load(open(V.B / "timings.json"))
n = len(SCENES)
json.dump(T[n:], open(V.B / "chorus.json", "w"), ensure_ascii=False, indent=1)
json.dump(T[:n], open(V.B / "timings.json", "w"), ensure_ascii=False, indent=1)
