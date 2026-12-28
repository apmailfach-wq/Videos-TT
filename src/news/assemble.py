"""Voice takes -> trimmed dialogue, word timings, mouth envelopes, music + SFX mix.
usage: python3 assemble.py ep-2026-12-27
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
EP = HERE / sys.argv[1]
OUT = HERE.parents[1] / "build" / EP.name
OUT.mkdir(parents=True, exist_ok=True)
SR = 44100
cfg = json.loads((EP / "episode.json").read_text())
TEMPO = cfg["tempo"]

def load(p, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", str(p)] + (["-af", af] if af else []) + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.check_output(cmd), np.float32).copy()

def words(name):
    out = []
    for w, a, b in json.loads((EP / f"{name}.json").read_text()):
        if out and re.match(r"^[,.\-]\w", w):      # "8" + ",50" -> "8,50"
            out[-1][0] += w; out[-1][2] = b
        else:
            out.append([w, a, b])
    return out

takes, W = {}, {}
for n in sorted({l.get("take", l["who"]) for l in cfg["lines"]}):
    takes[n] = load(EP / f"{n}.mp3", f"highpass=f=75,atempo={TEMPO},acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2")
    takes[n] *= 0.12 / np.sqrt(np.mean(takes[n][np.abs(takes[n]) > .01] ** 2))
    W[n] = words(n)

t, lines, chunks = 0.12, [], []
for ln in cfg["lines"]:
    a, b = ln["cut"]
    tk = ln.get("take", ln["who"]); seg = takes[tk][int(a / TEMPO * SR):int(b / TEMPO * SR)].copy()
    f = int(.012 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    ws = [w for w in W[tk] if w[2] > a + .05 and w[1] < b - .05]
    shown = ln["text"].split()
    assert len(shown) == len(ws), (ln["id"], shown, [w[0] for w in ws])
    lines.append({"id": ln["id"], "who": ln["who"], "start": round(t, 3), "end": round(t + len(seg) / SR, 3),
                  "words": [[s, round(t + (max(w[1], a) - a) / TEMPO, 3), round(t + (w[2] - a) / TEMPO, 3)] for s, w in zip(shown, ws)]})
    chunks.append((t, seg)); t += len(seg) / SR + ln.get("gap", .1)
DUR = t + cfg.get("tail", .8)
N = int(DUR * SR)
voice = np.zeros(N, np.float32)
env = {"klaus": np.zeros(int(DUR * 30) + 2), "rafael": np.zeros(int(DUR * 30) + 2)}
for (s, seg), ln in zip(chunks, lines):
    i = int(s * SR); voice[i:i + len(seg)] += seg[:N - i]
    for k in range(int(len(seg) / SR * 30)):
        r = np.sqrt(np.mean(seg[int(k / 30 * SR):int((k + 1) / 30 * SR)] ** 2))
        env[ln["who"]][int(s * 30) + k] = min(1, r / .17)

def cue(ref):
    lid, pat, *off = ref
    l = next(x for x in lines if x["id"] == lid)
    base = l["start"] if pat == "^" else l["end"] if pat == "$" else next(w[1] for w in sorted(l["words"], key=lambda w: w[0] != pat) if w[0].startswith(pat))
    return base + (off[0] if off else 0)

# ---------- music: 104 bpm minor groove, everything synthesised ----------
rng = np.random.default_rng(4)
def tone(f, d, dec=6., harm=(1, .4, .2)):
    x = np.arange(int(d * SR)) / SR
    return sum(h * np.sin(2 * np.pi * f * (i + 1) * x) for i, h in enumerate(harm)) * np.exp(-dec * x)
def noise(d, dec, lo=0):
    n = rng.standard_normal(int(d * SR)); n = np.diff(n, prepend=0) if lo else n
    return n * np.exp(-dec * np.arange(len(n)) / SR)
def add(buf, s, x, g):
    i = int(s * SR)
    if i < 0 or i >= len(buf): return
    x = x[:len(buf) - i]; buf[i:i + len(x)] += g * x
def smooth(x, k): return np.convolve(x, np.ones(k) / k, "same")
def kick():
    x = np.arange(int(.28 * SR)) / SR
    return np.sin(2 * np.pi * (48 * x + 95 / 28 * (1 - np.exp(-28 * x)))) * np.exp(-11 * x)
beat = 60 / 104
mus = np.zeros(N)
chords = [(57, 60, 64), (53, 57, 60), (60, 64, 67), (55, 59, 62)]
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
K, C = kick(), smooth(noise(.18, 22), 3)
b, i = 0., 0
while b < DUR:
    ch = chords[(i // 8) % 4]
    if i % 2 == 0: add(mus, b, K, .5)
    if i % 4 == 2: add(mus, b, C, .10)
    for h in range(2): add(mus, b + h * beat / 2, noise(.05, 80, 1), .025 if h else .015)
    if i % 8 in (0, 3, 6): add(mus, b, tone(hz(ch[0] - 24), .5, 5, (1, .5, .25, .1)), .28)
    for h in range(2): add(mus, b + h * beat / 2, tone(hz(ch[(i * 2 + h) % 3] + 12), .35, 11), .055)
    if i % 8 == 0:
        L = int(8 * beat * SR); x = np.arange(L) / SR; e = np.minimum(1, np.minimum(x / .5, (x[-1] - x) / .5))
        for m in ch: add(mus, b, np.sin(2 * np.pi * hz(m) * x + .6 * np.sin(2 * np.pi * .3 * x)) * e, .035)
    b += beat; i += 1
for a_, b_ in [(cue(x), cue(y)) for x, y in cfg.get("music_low", [])]:
    mus[int(a_ * SR):int(b_ * SR)] *= .45

# ---------- sound effects ----------
def lay(*parts):                                  # parts: (offset seconds, samples)
    n = max(int(o * SR) + len(x) for o, x in parts); y = np.zeros(n)
    for o, x in parts: y[int(o * SR):int(o * SR) + len(x)] += x
    return y
def whoosh(d=.45):
    n = smooth(rng.standard_normal(int(d * SR)), 9); return n * np.sin(np.linspace(0, np.pi, len(n))) ** 2 * 2
def boom(): return lay((0, kick()), (0, smooth(noise(.7, 6), 40) * 2.5))
def ding(): return lay((0, tone(1318, .7, 6)), (.08, tone(1760, .62, 6)))
def pop(): x = np.arange(int(.09 * SR)) / SR; return np.sin(2 * np.pi * (420 * x + 3800 * x * x)) * np.exp(-35 * x)
def cash(): return lay((0, ding() * .6), (0, noise(.12, 30, 1) * .5))
def siren():
    x = np.arange(int(1.9 * SR)) / SR; f = np.where((x % .95) < .48, 440, 585)
    return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.minimum(1, (1.9 - x) / .8) * np.minimum(1, x / .1)
def fw(): return lay((0, smooth(noise(.9, 5), 25) * 3), (.35, noise(.55, 5, 1) * (rng.random(int(.55 * SR)) > .985) * 3))
def vac(): x = np.arange(int(2.6 * SR)) / SR; return (np.sin(2 * np.pi * 185 * x) + .5 * np.sin(2 * np.pi * 372 * x) + smooth(rng.standard_normal(len(x)), 6)) * np.minimum(1, np.minimum(x / .3, (2.6 - x) / .6))
def alarm(): return np.concatenate([tone(880, .13, 6), np.zeros(int(.05 * SR))] * 3)
def heart(): return lay((0, kick()), (.17, kick() * .7))
def riser():
    d = 1.25; x = np.arange(int(d * SR)) / SR
    return (smooth(rng.standard_normal(len(x)), 5) + .5 * np.sin(2 * np.pi * (180 * x + 260 * x ** 3))) * (x / d) ** 2
FX = dict(heart=(heart, .6), riser=(riser, .28), whoosh=(whoosh, .5), boom=(boom, .55), ding=(ding, .13), pop=(pop, .28), cash=(cash, .2), siren=(siren, .07), fw=(fw, .22), vac=(vac, .05), alarm=(alarm, .1))
sfx = np.zeros(N)
for name, *ref in cfg["sfx"]:
    f, g = FX[name]; add(sfx, cue(ref), f(), g)

duck = smooth(np.abs(voice), 6000); duck = 1 - .55 * np.clip(duck / .05, 0, 1)
fade = np.minimum(1, (DUR - np.arange(N) / SR) / .7)
bed = (mus * cfg.get('music', .5) * duck + sfx) * fade
st = np.stack([voice + bed + .12 * np.roll(bed, 400), voice + bed - .12 * np.roll(bed, 400)], 1).astype(np.float32)
if cfg.get("track"):                              # finished stereo track (music.py) instead of the simple loop
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(OUT / "track.wav"), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"])
    tr = np.frombuffer(raw, np.float32).reshape(-1, 2)[:N]; tr = np.vstack([tr, np.zeros((N - len(tr), 2), np.float32)])
    fr = np.fft.rfftfreq(N, 1 / SR); g = 1 / (1 + (500 / np.maximum(fr, 1)) ** 4) / (1 + (fr / 5000) ** 4)
    mid = np.fft.irfft(np.fft.rfft(tr, axis=0) * g[:, None], N, axis=0)      # speech range, ducked more than bass and air
    d = 1 - np.clip(smooth(np.abs(voice), 9000) / .04, 0, 1)
    lv = cfg["track"]; bed2 = ((tr - mid) * (lv * (.55 + .45 * d))[:, None] + mid * (lv * (.34 + .66 * d))[:, None]) * np.minimum(1, (DUR - np.arange(N) / SR) / .5)[:, None]
    sp = d < .3; rms = lambda y: 20 * np.log10(np.sqrt((y[sp] ** 2).mean()))
    print(f"music under speech {rms(bed2) - rms(voice):.1f} dB (simple loop would be {rms(bed) - rms(voice):.1f} dB)")
    st = (voice[:, None] + sfx[:, None] + bed2).astype(np.float32)
p = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "44100", str(OUT / "mix.wav")], input=st.tobytes(), check=True)
geo = json.loads((HERE / "bundeslaender.json").read_text())
(OUT / "data.js").write_text("window.DATA=" + json.dumps({"dur": DUR, "lines": lines, "env": {k: [round(float(x), 2) for x in v] for k, v in env.items()}, "geo": geo, "cfg": cfg["show"]}, ensure_ascii=False))
print("\n".join([f"duration {DUR:.2f}"] + [f"{l['id']} {l['start']} {l['end']}" for l in lines]))
