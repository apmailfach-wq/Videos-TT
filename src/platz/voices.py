"""Cut the takes in audio/ into lines and write build/platz/timings.json."""
import importlib.util
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
spec = importlib.util.spec_from_file_location("cut", HERE.parent / "calvin" / "voices.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
V.B = V.B.parent / "platz"
(V.B / "takes").mkdir(parents=True, exist_ok=True)
for f in (HERE / "audio").glob("*.mp3"):                       # driver and Dennis share a voice: the driver gets a deeper one
    deep = ["-af", "aresample=44100,asetrate=40100,aresample=44100,atempo=1.0998"] if f.stem == "fahrer" else []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f, *deep, V.B / "takes" / f.name], check=True)
V.TAKES = {"oma": "g1 g2 g3 g4 g5 g6 g7 g8", "medic": "m1 m2", "schock": "m3 m4", "fahrer": "a1", "dennis": "d1 d2 d3", "opa": "h1 h2"}
V.TEMPO = 1.2                                                 # same as Rettungsgasse
V.main()

# the recogniser does not hear the laugh as a word
import json  # noqa: E402
P = V.B / "timings.json"
T = json.load(open(P))
q = T[[s["key"] for s in V.SCENES].index("d1")]["words"]
q[0].update(start=.3, end=1.5)
q[1].update(start=1.6)
json.dump(T, open(P, "w"), ensure_ascii=False, indent=1)
