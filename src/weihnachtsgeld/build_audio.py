"""Legt die Dialogzeilen auf eine exakt 20 s lange Timeline, kürzt zu lange Sprechpausen,
mischt Büro-Atmo + Soundeffekte und schreibt Lippen-Synchron-Hüllkurven (pro Frame) -> timeline.json"""
import json, subprocess, wave
from voicematch import match
from pathlib import Path
import numpy as np
from script import LINES, TAIL

ROOT = Path(__file__).resolve().parents[2]
B = ROOT / "build" / "weihnachtsgeld"
SR, FPS = 48000, 30
TOTAL = 60.0
N = int(SR * TOTAL)
rng = np.random.default_rng(7)

GAP = {"m1": 0.12, "c2": 0.10, "m2": 0.15, "c4": 0.15, "m3": 0.20, "m4": 0.20}
MAX_INNER_PAUSE = {"chef": 0.30, "mit": 0.32}


def load(p):
    with wave.open(str(p)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def trim(x, spk):
    """remove lead/trail silence, shorten internal pauses. returns audio + mapping of kept segments"""
    win = int(0.01 * SR)
    e = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, "same"))
    on = e > 10 ** (-40 / 20)
    idx = np.flatnonzero(on)
    a, b = max(idx[0] - int(0.02 * SR), 0), min(idx[-1] + int(0.06 * SR), len(x))
    # find internal silent runs
    segs, cur, s = [], a, None
    maxp = int(MAX_INNER_PAUSE[spk] * SR)
    i = a
    silent_runs = []
    while i < b:
        if not on[i]:
            j = i
            while j < b and not on[j]:
                j += 1
            if j - i > maxp:
                silent_runs.append((i, j))
            i = j
        else:
            i += 1
    out, keep, pos = [], [], a
    for (i, j) in silent_runs:
        cut_a, cut_b = i + maxp // 2, j - maxp // 2
        out.append(x[pos:cut_a]); keep.append((pos, cut_a)); pos = cut_b
    out.append(x[pos:b]); keep.append((pos, b))
    y = np.concatenate(out)
    fade = int(0.01 * SR)
    y[:fade] *= np.linspace(0, 1, fade); y[-fade:] *= np.linspace(1, 0, fade)
    return y, keep


def remap(t, keep):
    """original time (s) -> trimmed time (s)"""
    s = t * SR; acc = 0
    for a, b in keep:
        if s < a:
            return acc / SR
        if s <= b:
            return (acc + s - a) / SR
        acc += b - a
    return acc / SR


meta = {l["id"]: l for l in json.loads((B / "lines.json").read_text())}
voice = {"chef": np.zeros(N, np.float32), "mit": np.zeros(N, np.float32)}
lines, t = [], 0.0
for lid, spk, text, rate, pitch, gain, gap in LINES:
    y, keep = trim(match(load(meta[lid]["wav"]), SR, spk), spk)   # Serien-Klang
    act = y[np.abs(y) > 0.02]
    y *= 0.11 / (np.sqrt(np.mean(act ** 2)) + 1e-9)        # loudness-normalise every take
    y *= 10 ** (meta[lid]["gain"] / 20)
    t += gap
    i0 = int(t * SR)
    voice[spk][i0:i0 + len(y)] += y[:N - i0]
    words = [dict(text=w["text"], start=round(t + remap(w["start"], keep), 3),
                  end=round(t + remap(w["end"], keep), 3)) for w in meta[lid]["words"]]
    d = len(y) / SR
    lines.append(dict(id=lid, speaker=spk, text=text, start=round(t, 3), end=round(t + d, 3), words=words))
    print(f"{lid:3s} {t:6.2f} - {t + d:6.2f}  {text}")
    t += d

TOTAL = round((t + TAIL) * FPS) / FPS
N = int(SR * TOTAL)
voice = {k: v[:N] for k, v in voice.items()}
# ---------------------------------------------------------------- lip sync envelopes per frame
nf = int(TOTAL * FPS)
env = {}
for spk, v in voice.items():
    hop = SR // FPS
    fr = np.array([np.sqrt(np.mean(v[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(nf)])
    db = 20 * np.log10(fr)
    m = np.clip((db + 42) / 26, 0, 1)
    m = np.convolve(m, [0.25, 0.5, 0.25], "same")
    env[spk] = [round(float(v), 3) for v in m]


# ---------------------------------------------------------------- sound design
def tt(d):
    return np.arange(int(d * SR)) / SR


def place(buf, x, at, gain_db=0):
    i = int(at * SR)
    if i >= len(buf):
        return
    x = x[:len(buf) - i] * 10 ** (gain_db / 20)
    buf[i:i + len(x)] += x


def lowpass(x, a):
    y = np.empty_like(x); acc = 0.0
    # vectorised one-pole via lfilter-like cumulative approach
    from itertools import accumulate
    y = np.array(list(accumulate(x, lambda p, v: p + a * (v - p))), np.float32)
    return y


def noise(d):
    return rng.standard_normal(int(d * SR)).astype(np.float32)


sfx = np.zeros(N, np.float32)
# room tone: brown-ish noise + faint 50 Hz HVAC hum
rt = np.cumsum(noise(TOTAL))[:N] ; rt -= np.convolve(rt, np.ones(4800) / 4800, "same"); rt /= np.abs(rt).max()
amb = rt[:N] * 0.018 + 0.004 * np.sin(2 * np.pi * 50 * tt(TOTAL))[:N]
sfx += amb[:N].astype(np.float32)


def click():
    d = 0.018 + rng.random() * 0.01
    x = noise(d) * np.exp(-tt(d) * 260)
    x = np.diff(np.concatenate([[0], x])) * 0.6 + x * 0.4      # brighter
    body = np.sin(2 * np.pi * (1800 + rng.random() * 900) * tt(d)) * np.exp(-tt(d) * 400) * 0.3
    return (x + body).astype(np.float32)


# distant keyboard typing (bursts), only until the freeze
tk = 0.3
while tk < TOTAL - 1.5:
    burst = rng.random() * 1.4 + 0.5
    e = tk + burst
    while tk < e:
        place(sfx, click(), tk, -31 + rng.random() * 5)
        tk += 0.07 + rng.random() * 0.12
    tk += 0.5 + rng.random() * 1.6


def whoosh(d=0.35, up=True):
    x = noise(d)
    x = lowpass(x, 0.25)
    env_ = np.sin(np.linspace(0, np.pi, len(x))) ** 2
    return (x * env_ * 1.2).astype(np.float32)


def thud(f=70, d=0.35):
    t_ = tt(d)
    x = np.sin(2 * np.pi * (f + 60 * np.exp(-t_ * 25)) * t_) * np.exp(-t_ * 11)
    x += noise(d) * np.exp(-t_ * 60) * 0.4
    return x.astype(np.float32)


def sting(freqs, dur, at, gain):
    for k, f in enumerate(freqs):
        d = dur
        t_ = tt(d)
        tone = sum(np.sin(2 * np.pi * f * h * t_) / h ** 1.3 for h in range(1, 7))
        a = np.minimum(t_ / 0.015, 1) * np.exp(-t_ * 2.8)
        place(sfx, (tone * a * 0.3).astype(np.float32), at + k * 0.0, gain)


def record_scratch(d=0.42):
    t_ = tt(d)
    f = 900 + 1600 * np.sin(np.pi * t_ / d * 2) ** 2
    ph = 2 * np.cumsum(np.pi * f / SR)
    x = (np.sign(np.sin(ph)) * 0.25 + noise(d) * 0.35) * np.sin(np.linspace(0, np.pi, len(t_)))
    return lowpass(x.astype(np.float32), 0.35)


def boom(d=0.9):
    t_ = tt(d)
    x = np.sin(2 * np.pi * (48 + 90 * np.exp(-t_ * 18)) * t_) * np.exp(-t_ * 4.5)
    return np.tanh(2.2 * x).astype(np.float32) * 0.8


def chair_scrape(d=0.32):
    t_ = tt(d)
    x = noise(d) * (0.5 + 0.5 * np.sin(2 * np.pi * 38 * t_)) * np.sin(np.linspace(0, np.pi, len(t_)))
    return lowpass(x.astype(np.float32), 0.12) * 3


def door_close():
    t_ = tt(0.6)
    x = np.sin(2 * np.pi * (95 + 40 * np.exp(-t_ * 30)) * t_) * np.exp(-t_ * 9)
    x += noise(0.6) * np.exp(-t_ * 45) * 0.5
    latch = noise(0.05) * np.exp(-tt(0.05) * 120) * 0.5
    x[int(0.09 * SR):int(0.09 * SR) + len(latch)] += latch
    return x.astype(np.float32)


L = {l["id"]: l for l in lines}
def wordT(i, k):
    w = L[i]["words"]; return w[min(k, len(w) - 1)]["start"]


FREEZE = round((L["c8"]["end"] + 1.45) * FPS) / FPS
RING = 0.0


def cricket():
    out = np.zeros(int(0.5 * SR), np.float32)
    for k in range(3):
        d = 0.045; t_ = tt(d)
        ch = np.sin(2 * np.pi * 4300 * t_) * np.sin(np.pi * t_ / d) * (0.6 + 0.4 * np.sin(2 * np.pi * 180 * t_))
        i = int(k * 0.075 * SR); out[i:i + len(ch)] += ch.astype(np.float32)
    return out


def ring(d=0.9):
    t_ = tt(d)
    x = (np.sin(2 * np.pi * 440 * t_) + np.sin(2 * np.pi * 480 * t_)) * (np.sign(np.sin(2 * np.pi * 22 * t_)) * 0.5 + 0.5)
    x *= np.minimum(t_ / 0.01, 1) * np.minimum((d - t_) / 0.03, 1)
    return (x * 0.35).astype(np.float32)


def step():
    d = 0.12; t_ = tt(d)
    return (noise(d) * np.exp(-t_ * 60) * 0.5 + np.sin(2 * np.pi * 90 * t_) * np.exp(-t_ * 40)).astype(np.float32)


def chime(at, gain=-12):                                                # Glitzer/Engel-Glöckchen
    for k, f in enumerate([1568, 2093, 2637, 3136, 2637, 3520]):
        d = 0.5; t_ = tt(d)
        place(sfx, (np.sin(2 * np.pi * f * t_) * np.exp(-t_ * 7) * 0.25).astype(np.float32), at + k * 0.07, gain)
def rip(d=0.35):                                                        # Geschenkpapier reißen
    t_ = tt(d); x = noise(d) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 45 * t_))) * np.exp(-t_ * 4)
    return lowpass(x.astype(np.float32), 0.6) * 0.8
def bite():
    d = 0.12; t_ = tt(d)
    return (noise(d) * np.exp(-t_ * 45) * 0.7 + np.sin(2 * np.pi * 220 * t_) * np.exp(-t_ * 50) * 0.4).astype(np.float32)
def kaching():
    d = 0.6; t_ = tt(d)
    x = noise(d) * np.exp(-t_ * 60) * 0.4
    for f, a in [(2100, 1.0), (2650, 0.7), (3150, 0.5)]: x = x + np.sin(2 * np.pi * f * t_) * np.exp(-t_ * 7) * a * (t_ > 0.07)
    return (x * 0.3).astype(np.float32)

place(sfx, whoosh(0.28), 0.0, -14)
chime(wordT("c1", 5) - 0.1, -10)                                        # Taler glitzert
place(sfx, thud(400, 0.08), wordT("c1", 5) - 0.05, -16)                 # Taler auf den Tisch
for k in range(3):                                                      # Grillen: Kevin starrt
    place(sfx, cricket(), L["c1"]["end"] + 0.2 + k * 0.38, -18)
chime(wordT("c2", 3) - 0.05, -14)
place(sfx, bite(), L["k1"]["start"] + 0.35, -8)                         # Biss in den Taler
place(sfx, thud(70, 0.3), wordT("k2", 2) - 0.1, -9)                     # Box auf den Tisch
for k in range(3):
    place(sfx, rip(), L["c3"]["end"] + 0.05 + k * 0.25, -11)            # Papier reißt
place(sfx, whoosh(0.3), L["c4"]["start"] - 0.25, -16)                   # Motte fliegt raus
for k in range(2):
    place(sfx, cricket(), L["c4"]["end"] + 0.05 + k * 0.3, -20)
place(sfx, thud(85, 0.4), L["c5"]["start"] + 0.02, -5)                  # Faust auf den Tisch
for k in range(6):                                                      # Türchen aufreißen
    place(sfx, thud(900, 0.05), L["k4"]["end"] + 0.25 + k * 0.22, -14)
sting([98, 92.5], 1.0, L["k5"]["end"] - 0.05, -9)                       # dun!
for k in range(3):
    place(sfx, cricket(), L["k5"]["end"] + 0.3 + k * 0.3, -19)
place(sfx, thud(85, 0.3), L["c7"]["end"] - 0.3, -8)                     # Chef haut auf den Kalender
place(sfx, whoosh(0.3), L["c8"]["start"] - 0.95, -14)                   # Türchen 24 auf
place(sfx, thud(900, 0.05), L["c8"]["start"] - 0.9, -10)
sting([65.4, 61.7], 1.5, L["c8"]["start"] - 0.85, -5)                   # KÜNDIGUNG – dun dun!
place(sfx, boom(), L["c8"]["start"] - 0.85, -10)
place(sfx, thud(500, 0.07), L["c8"]["end"] + 0.55, -12)                  # Taler fällt auf den Tisch
place(sfx, thud(650, 0.05), L["c8"]["end"] + 0.68, -16)
for k in range(2):
    place(sfx, cricket(), L["c8"]["end"] + 0.8 + k * 0.3, -19)
place(sfx, record_scratch(), FREEZE - 0.02, -10)
place(sfx, boom(), FREEZE + 0.1, -6)

# duck ambience/sfx a bit under dialogue? keep simple: voices on top
mix = voice["chef"] + voice["mit"] + sfx
# gentle bus compression / limiter
mix = np.tanh(mix * 1.15) / np.tanh(1.15)
mix /= max(1.0, np.abs(mix).max() / 0.97)
pcm = (mix * 32767).astype(np.int16)
with wave.open(str(B / "mix.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

(B / "timeline.json").write_text(json.dumps(dict(fps=FPS, total=TOTAL, lines=lines, env=env, freeze=FREEZE, ring=RING),
                                            ensure_ascii=False))
print("TOTAL", TOTAL, "freeze", FREEZE, "ring", round(RING, 2))
