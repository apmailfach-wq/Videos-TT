"""Cut the takes in audio/ into lines and write build/geist/timings.json."""
import importlib.util
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
spec = importlib.util.spec_from_file_location("cut", HERE.parent / "calvin" / "voices.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
V.B = V.B.parent / "geist"
(V.B / "takes").mkdir(parents=True, exist_ok=True)
for f in (HERE / "audio").glob("*.mp3"):
    shutil.copy(f, V.B / "takes")
V.TAKES = {"finn": "f1 f2 f3 f4 f5 f6", "oma": "o1 o2 o3 o4", "herbert": "g1", "radio": "r1 r2"}
V.main()
