"""Cut the takes in audio/ into lines and write build/geist/timings.json."""
import importlib.util
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
spec = importlib.util.spec_from_file_location("cut", HERE.parent / "calvin" / "voices.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
V.B = V.B.parent / "geist"
(V.B / "takes").mkdir(parents=True, exist_ok=True)
CUT = {"finn": ["-t", "17.2"], "radio": ["-t", "6.3"]}                        # the rest of these takes is not used
for f in (HERE / "audio").glob("*.mp3"):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f, *CUT.get(f.stem, []), V.B / "takes" / f.name], check=True)
V.TAKES = {"finn": "f1 f2 f3 f4 f5", "oma": "o1 o2 o3 o4", "radio": "r1", "cop": "p1 p2", "oma2": "o5 o6", "finn2": "f6"}
V.main()
