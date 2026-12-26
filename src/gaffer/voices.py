"""Cut the takes in audio/ into lines and write build/gaffer/timings.json."""
import importlib.util
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
spec = importlib.util.spec_from_file_location("cut", HERE.parent / "calvin" / "voices.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
V.B = V.B.parent / "gaffer"
(V.B / "takes").mkdir(parents=True, exist_ok=True)
for f in (HERE / "audio").glob("*.mp3"):                       # policeman and Dennis share a voice: the policeman gets the deeper one
    deep = ["-af", "aresample=44100,asetrate=40100,aresample=44100,atempo=1.0998"] if f.stem == "polizist" else []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f, *deep, V.B / "takes" / f.name], check=True)
V.TAKES = {"oma": "g1 g2 g3", "gaffer": "k1 k2 k3", "dennis": "d1", "polizist": "p1"}
V.TEMPO = 1.2
V.main()

# exact word times from ElevenLabs where the recogniser writes digits
import json  # noqa: E402
P = V.B / "timings.json"
T = json.load(open(P))
q = T[[s["key"] for s in V.SCENES].index("k1")]["words"]
q[4].update(start=1.36, end=1.98)
q[5].update(start=1.99, end=2.6)
json.dump(T, open(P, "w"), ensure_ascii=False, indent=1)
