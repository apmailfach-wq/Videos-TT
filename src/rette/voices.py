"""Cut the takes in audio/ into lines and write build/rette/timings.json."""
import importlib.util
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
spec = importlib.util.spec_from_file_location("cut", HERE.parent / "calvin" / "voices.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
V.B = V.B.parent / "rette"
(V.B / "takes").mkdir(parents=True, exist_ok=True)
for f in (HERE / "audio").glob("*.mp3"):
    shutil.copy(f, V.B / "takes")
V.TAKES = {"erz": "h1 e1 e2 e3 e4 e5", "finn": "f1 f2", "herbert": "g1"}
V.main()
