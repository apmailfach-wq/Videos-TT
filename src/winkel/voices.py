"""Cut the takes in audio/ into lines; "Das passt." comes from the first Dennis film (run calvin/voices.py before)."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("cut", HERE.parent / "calvin" / "voices.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
ALL = V.SCENES
OLD = V.B
V.B = OLD.parent / "winkel"
(V.B / "takes").mkdir(parents=True, exist_ok=True)
for f in (HERE / "audio").glob("*.mp3"):
    shutil.copy(f, V.B / "takes")
# the car is dark grey now: the word "knallgelber" is cut out of the take (13.93 - 14.78 s)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(HERE / "audio" / "erz.mp3"), "-filter_complex",
                "[0]atrim=0:13.95,asetpts=PTS-STARTPTS[a];[0]atrim=14.77,asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d=0.02:c1=tri:c2=tri",
                "-b:a", "256k", str(V.B / "takes" / "erz.mp3")], check=True)
V.SCENES = [s for s in ALL if s["key"] != "g2"]
V.TAKES = {"erz": "h1 h2 h3 a1 a2 b1 c1 q1", "oma": "o1"}
V.main()
tim = dict(zip([s["key"] for s in V.SCENES], json.loads((V.B / "timings.json").read_text())))
tim["g2"] = next(x for x in json.loads((OLD / "timings.json").read_text()) if x["audio"].endswith("/g2.wav"))
rest = 10 - sum(tim[k]["duration"] for k in ("h1", "h2", "g2"))          # the countdown is honest: STOPP comes after ten seconds
print("spare time before STOPP", round(rest, 2))
for k in ("h1", "h2", "g2"):
    tim[k]["duration"] += rest / 3
(V.B / "timings.json").write_text(json.dumps([tim[s["key"]] for s in ALL], ensure_ascii=False, indent=1))
