"""Insert the 'Träume' line into the Jones voice after '…Führerschein.'

    python3 splice.py  -> assets/anruf2050-folge1-jones-v2.mp3
"""
import subprocess

import numpy as np

from common import ROOT

SR = 48000
CUT = 16.70           # end of '…Führerschein.' in the original take
PRE, CLIP0, CLIP1, POST = 0.15, 0.10, 5.60, 0.25
D = PRE + (CLIP1 - CLIP0) + POST   # 5.9 s inserted


def load(p):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


def main():
    a = load(ROOT / "assets" / "anruf2050-folge1-jones.mp3")
    b = load(ROOT / "assets" / "insert-traeume.mp3")
    clip = b[int(CLIP0 * SR):int(CLIP1 * SR)].copy()
    f = int(0.02 * SR)
    clip[:f] *= np.linspace(0, 1, f)
    clip[-f:] *= np.linspace(1, 0, f)
    # match loudness of the insert to the main take
    clip *= np.sqrt(np.mean(a ** 2) / max(np.mean(clip ** 2), 1e-9))
    c = int(CUT * SR)
    out = np.concatenate([a[:c], np.zeros(int(PRE * SR)), clip, np.zeros(int(POST * SR)), a[c:]]).astype(np.float32)
    dst = ROOT / "assets" / "anruf2050-folge1-jones-v2.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-b:a", "192k", str(dst)], input=out.tobytes(), check=True)
    print("wrote", dst, f"{len(out) / SR:.2f}s (inserted {D:.2f}s)")


if __name__ == "__main__":
    main()
