"""Legt die Dialogzeilen auf eine exakt 20 s lange Timeline, kürzt zu lange Sprechpausen,
mischt Büro-Atmo + Soundeffekte und schreibt Lippen-Synchron-Hüllkurven (pro Frame) -> timeline.json"""
import json, subprocess, wave
from voicematch import match, ltas
from pathlib import Path
import numpy as np
from script import LINES, TAIL

ROOT = Path(__file__).resolve().parents[2]
B = ROOT / "build" / "team"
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
    y, keep = trim(match(load(meta[lid]["wav"]), SR, spk), spk)   # Klang = Familie-Video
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
FREEZE = TOTAL + 5.0          # kein Freeze mehr: Video endet als Loop
LOOP = round((TOTAL - 0.6) * FPS) / FPS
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


def W(lid, i): return L[lid]["words"][min(i, len(L[lid]["words"]) - 1)]["start"]


def popper():
    d = 0.5; t_ = tt(d)
    x = noise(d) * np.exp(-t_ * 30) * 0.9 + noise(d) * np.exp(-t_ * 6) * 0.08 * np.sin(2 * np.pi * 7 * t_) ** 2
    return x.astype(np.float32)


def paper(d=0.45):
    t_ = tt(d)
    return (noise(d) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 13 * t_))) * np.exp(-t_ * 7) * 0.5).astype(np.float32)


place(sfx, whoosh(0.28), 0.0, -14)
for k in range(2):                                                      # awkward silence
    place(sfx, cricket(), L["k1"]["end"] + 0.08 + k * 0.3, -20)
place(sfx, whoosh(0.22), L["c2"]["start"] - 0.12, -16)
place(sfx, whoosh(0.18), L["kx"]["start"] - 0.1, -18)                   # cut to Kevin mimicking
place(sfx, thud(85, 0.4), L["c4"]["start"] + 0.02, -5)                  # fist on desk
place(sfx, whoosh(0.3, False), W("c5", 7) - 0.3, -14)                  # file stack falls
place(sfx, thud(70, 0.5), W("c5", 7) - 0.02, -4)
place(sfx, paper(), W("c5", 7), -10)
place(sfx, whoosh(0.25), L["c6"]["start"] - 0.1, -16)
place(sfx, whoosh(0.3, False), W("k2", 3) + 0.05, -17)                 # big bundle flies into pot
place(sfx, thud(95, 0.3), W("k2", 3) + 0.42, -10)
place(sfx, whoosh(0.15, False), W("k2", 4) + 0.2, -21)                  # tiny bundle
sting([2093.0], 0.25, W("k2", 4) + 0.5, -24)                            # tiny "pling"
place(sfx, whoosh(0.12), W("k2", 11) - 0.12, -15)                       # karate chop
place(sfx, thud(130, 0.2), W("k2", 11), -9)
place(sfx, paper(0.3), W("k2", 11) + 0.03, -13)
place(sfx, whoosh(0.22), W("k3", 12) - 0.2, -17)                      # ticket flips up
sting([1318.5, 1760.0], 0.35, W("k3", 12) + 0.05, -20)                  # "ding"
for j, f in enumerate([392.0, 370.0, 311.1]):                          # sad little "krank" wobble
    sting([f], 0.45 if j == 2 else 0.22, W("k5", 7) + 0.15 + j * 0.2, -21)
place(sfx, paper(0.3), W("k6", 1) - 0.15, -12)                         # roster flips up
sting([523.3, 659.3, 784.0], 0.7, W("k6", 13) + 0.05, -19)              # sweet "Team!" chord
place(sfx, whoosh(0.22), L["k6"]["end"] + 0.1, -17)                    # cut to stunned chef
for k in range(2):                                                      # crickets callback
    place(sfx, cricket(), L["k6"]["end"] + 0.55 + k * 0.3, -20)
for k in range(3):                                                      # eye twitch ticks
    place(sfx, step(), L["k6"]["end"] + 0.5 + k * 0.45, -22)
place(sfx, whoosh(0.2), L["k6"]["end"] + 1.25, -18)                    # CTA pops in
place(sfx, whoosh(0.3), LOOP - 0.12, -15)                               # snap back -> loop


def muzak(T_, bpm=104):
    """Kleine synthetische Büro-Muzak: Akkorde + Bass + leises Hi-Hat, nahtlos loopbar."""
    t_ = np.arange(int(T_ * SR)) / SR
    beat_ = 60 / bpm
    prog = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]
    out = np.zeros_like(t_)
    bar = beat_ * 4
    for i in range(int(T_ / bar) + 1):
        ch = prog[i % 4]; a = i * bar
        m = (t_ >= a) & (t_ < a + bar); tl = t_[m] - a
        env_ = np.minimum(tl / 0.03, 1) * (0.55 + 0.45 * np.exp(-tl * 2.5))
        pad = sum(np.sin(2 * np.pi * f * tl) + 0.25 * np.sin(4 * np.pi * f * tl) for f in ch) / 3
        for k in range(4):   # pluck on every beat
            tb = tl - k * beat_; pm = tb >= 0
            pad[pm] += 0.6 * np.sin(2 * np.pi * ch[k % 3] * 2 * tb[pm]) * np.exp(-tb[pm] * 9)
        bass = np.sin(2 * np.pi * ch[0] / 2 * tl) * (0.7 + 0.3 * np.cos(2 * np.pi * tl / beat_))
        out[m] = (pad * 0.5 + bass * 0.5) * env_
    hh = noise(T_)[:len(t_)] * np.exp(-((t_ + beat_ / 2) % beat_) * 60) * 0.12
    return (out * 0.3 + hh).astype(np.float32)


mus = muzak(TOTAL)[:N]
vo = np.abs(voice["chef"] + voice["mit"])
duck = np.convolve(vo, np.ones(4800) / 4800, "same")
duck = 1 - 0.55 * np.clip(duck / 0.05, 0, 1)
fade = np.minimum(np.arange(N) / (0.25 * SR), 1)
place(sfx, (mus * duck * fade).astype(np.float32), 0.0, -17)

# duck ambience/sfx a bit under dialogue? keep simple: voices on top
mix = voice["chef"] + voice["mit"] + sfx
# gentle bus compression / limiter
mix = np.tanh(mix * 1.15) / np.tanh(1.15)
mix /= max(1.0, np.abs(mix).max() / 0.97)
pcm = (mix * 32767).astype(np.int16)
with wave.open(str(B / "mix.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

(B / "timeline.json").write_text(json.dumps(dict(fps=FPS, total=TOTAL, lines=lines, env=env, freeze=FREEZE, ring=RING, loop=LOOP),
                                            ensure_ascii=False))
print("TOTAL", TOTAL, "freeze", FREEZE, "ring", round(RING, 2))
