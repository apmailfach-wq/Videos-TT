"""Song cut, level bars and singing envelopes for the track video. Run from src/news: python3 track-video/build.py"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, '.')
import music as M
OUT = Path('../../build/track-video'); OUT.mkdir(parents=True, exist_ok=True)
BAR = 16 * M.S; DUR = 18 * BAR + 2.0
y = M.render([('build', 2), ('drop', 16), ('end', 1)])[:, :int(DUR * M.SR)]
f = int(.7 * M.SR); y[:, -f:] *= np.linspace(1, 0, f)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(M.SR), "-ac", "2", "-i", "-", "-af", "volume=-3.5dB,alimiter=limit=0.84:level=false", "-ar", "44100", str(OUT / "mix.wav")], input=y.T.astype(np.float32).tobytes(), check=True)
m = y.mean(0); nf = int(DUR * 30) + 2; W = 4096; edges = np.geomspace(45, 9000, 13); fr = np.fft.rfftfreq(W, 1 / M.SR); g = np.zeros((nf, 12)); win = np.hanning(W); pad = np.pad(m, W)
for k in range(nf):
    s = np.abs(np.fft.rfft(pad[W // 2 + int(k / 30 * M.SR):][:W] * win)) if W // 2 + int(k / 30 * M.SR) + W <= len(pad) else np.zeros(len(fr))
    g[k] = [np.sqrt((s[(fr >= a) & (fr < b)] ** 2).mean()) for a, b in zip(edges, edges[1:])]
g = g / (np.percentile(g, 97, axis=0) + 1e-9)
for k in range(1, nf): g[k] = np.maximum(g[k] * .55 + g[k - 1] * .45, g[k - 1] * .87)      # soft attack, slow release
env = {w: np.zeros(nf + 2) for w in ('klaus', 'rafael')}; sing = []
for i in range(16):
    who = 'both' if i >= 12 else 'klaus' if i % 4 < 2 else 'rafael'; t = (2 + i) * BAR
    if sing and sing[-1][0] == who: sing[-1][2] = round(t + BAR, 3)
    else: sing.append([who, round(t, 3), round(t + BAR, 3)])
    for s, _, v, l in M.HOOK[i % 8]:
        a, b = t + s * M.S, t + (s + l) * M.S
        for k in range(int(a * 30), int(b * 30) + 1):
            u = (k / 30 - a) / (b - a); val = max(0, np.sin(np.pi * min(1, max(0, u)) ** .6)) * {'a': .85, 'o': .6, 'e': .5}[v]
            for w in env:
                if who in (w, 'both'): env[w][k] = max(env[w][k], val)
R = lambda a: [round(float(x), 2) for x in a]
(OUT / 'data.js').write_text('window.DATA=' + json.dumps({'dur': round(DUR, 3), 'lines': [], 'env': {k: R(v) for k, v in env.items()}, 'groove': [R(x) for x in g.clip(0, 1)], 'sing': sing, 'geo': [], 'cfg': {'formal': True, 'refined': True}}))
print(DUR, sing)
