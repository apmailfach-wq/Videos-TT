"""Wo springt der Zuschauer ab?  python3 src/serie/sekunden.py <video.mp4> <build/folge>

Geht das fertige Video sekundenweise durch: was gesagt wird, wie lange dasselbe Bild steht, wie viel sich bewegt, wie laut es ist.
Meldet jede Stelle, an der zu lange nichts Neues passiert. build/folge braucht data.json und marks.json (shots). Bilder dazu: build/sekunden.jpg
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

V, B = sys.argv[1], Path(sys.argv[2])
D, M = json.load(open(B / "data.json")), json.load(open(B / "marks.json"))
run = lambda c: subprocess.run(["ffmpeg", "-v", "error", "-i", V, *c, "-"], check=True, capture_output=True).stdout
P = np.frombuffer(run(["-vf", "fps=10,scale=36:64,format=gray", "-f", "rawvideo"]), np.uint8).reshape(-1, 64, 36).astype(float)
A = np.frombuffer(run(["-ac", "1", "-ar", "8000", "-f", "f32le"]), np.float32)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", V, "-vf", "fps=2,scale=200:-1,tile=12x8", "-frames:v", "1", str(B.parent / "sekunden.jpg")], check=True)
T = len(P) / 10
move = np.r_[0, np.abs(np.diff(P, axis=0)).mean((1, 2))]
cuts = sorted({round(a, 2) for a, _ in M["shots"] if 0 < a < T})
talk = [(k, a, a + D["dur"][k], " ".join(w["text"] for w in D["words"][k])) for k, a in D["off"].items()]
loud = lambda a, b: 20 * np.log10(np.sqrt(np.mean(A[int(a * 8000):int(b * 8000)] ** 2)) + 1e-6)
bad = []
print("Sek  Schnitte  Bewegung  Laut   Gesagt")
for s in range(int(np.ceil(T))):
    e = min(T, s + 1)
    print(f"{s:>3}  {sum(s <= c < e for c in cuts):^8}  {move[int(s * 10):int(e * 10)].mean():8.1f}  {loud(s, e):5.0f}   {' / '.join(x for _, a, b, x in talk if a < e and b > s)}")
E = [0, *cuts, T]
for a, b in zip(E, E[1:]):                                             # one picture for too long (the closing question may stay)
    if b - a > 2.3 and b < T - .1:
        bad.append((a, f"dasselbe Bild steht {b - a:.1f} s"))
S = sorted((a, b) for _, a, b, _ in talk)
for (a, b), (c, d) in zip(S, S[1:]):                                   # nobody speaks: then the picture must tell something new every 1.2 s
    if c - b > 1.6:
        q = [b, *[x for x in cuts if b < x < c], c]
        g = max(y - x for x, y in zip(q, q[1:]))
        if g > 1.35:
            bad.append((b, f"{c - b:.1f} s ohne Satz und davon {g:.1f} s ohne Schnitt"))
for s in np.arange(0, T - 2, .5):
    if move[int(s * 10):int(s * 10) + 15].mean() < .6 and not any(a < s + 1.5 and b > s for a, b in S):
        bad.append((s, "Bild fast still und keiner spricht"))
if S and S[0][0] > .4:
    bad.append((0, "der erste Satz kommt zu spaet"))
if T > 45.05:
    bad.append((T, f"zu lang: {T:.1f} s"))
print("\nHier koennte einer wegwischen:" if bad else "\nKeine Durchhaenger gefunden.")
for a, x in sorted(bad):
    print(f"  {a:5.1f} s  {x}")
print("Jetzt build/sekunden.jpg ansehen und bei jeder Szene fragen: Verstehe ich das ohne Ton? Was will ich jetzt wissen? Ist das neu?")
