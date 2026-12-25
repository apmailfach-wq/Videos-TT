"""Cut the takes in audio/ into lines and write build/gasse/timings.json."""
import importlib.util
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
spec = importlib.util.spec_from_file_location("cut", HERE.parent / "calvin" / "voices.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
V.B = V.B.parent / "gasse"
(V.B / "takes").mkdir(parents=True, exist_ok=True)
for f in (HERE / "audio").glob("*.mp3"):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f, V.B / "takes" / f.name], check=True)
V.TAKES = {"oma": "g1 g2 g3 g4 g5 g6", "finn": "f1 f2 f3", "medic": "m1 m2", "medic2": "a2", "fahrer": "a1", "opa": "h1"}
V.TEMPO = 1.2                                                 # brisk, same pitch
V.main()

# the recogniser hears the quiet "Herbert?" too late: the word fills the whole line
import json  # noqa: E402
P = V.B / "timings.json"
T = json.load(open(P))
i = [s["key"] for s in V.SCENES].index("g4")
T[i]["words"][0].update(start=0., end=T[i]["duration"] - V.SCENES[i]["gap"])
json.dump(T, open(P, "w"), ensure_ascii=False, indent=1)
