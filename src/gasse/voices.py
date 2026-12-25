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
import json  # noqa: E402
P, ALL = V.B / "timings.json", V.SCENES
KEYS = [s["key"] for s in ALL]
V.SCENES = [dict(s, text="Jetzt drängelt der auch noch! Der kann warten.") if s["key"] == "g3" else s for s in ALL]      # wording of the first take
V.main()
T = json.load(open(P))
V.TAKES, V.SCENES = {"oma2": "g3"}, [s for s in ALL if s["key"] == "g3"]                                                # the line was spoken anew
V.main()
T[KEYS.index("g3")] = json.load(open(P))[0]

# the recogniser hears the quiet "Herbert?" too late: the word fills the whole line
i = KEYS.index("g4")
T[i]["words"][0].update(start=0., end=T[i]["duration"] - ALL[i]["gap"])
json.dump(T, open(P, "w"), ensure_ascii=False, indent=1)
