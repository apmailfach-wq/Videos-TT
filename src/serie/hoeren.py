"""Was versteht ein Zuhoerer?  python3 src/serie/hoeren.py <video.mp4>  -> Sprache mit Whisper mitgeschrieben, zum Vergleich mit script.py"""
import subprocess
import sys

import numpy as np

try:
    from faster_whisper import WhisperModel
except ImportError:
    sys.exit("hoeren.py: faster-whisper fehlt (pip install faster-whisper), Sprache nicht geprueft")
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=1)
for s in m.transcribe(a, language="de")[0]:
    print(f"{s.start:.1f}-{s.end:.1f} {s.text}")
