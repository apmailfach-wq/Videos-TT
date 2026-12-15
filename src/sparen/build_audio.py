"""Legt die Dialogzeilen auf die Timeline, kürzt zu lange Sprechpausen,
mischt Büro-Atmo + Soundeffekte und schreibt Lippen-Synchron-Hüllkurven (pro Frame) -> timeline.json"""
import json, subprocess, wave
from voicematch import match, ltas
from pathlib import Path
import numpy as np
from script import LINES, TAIL, INTRO, FREEZE_LEN, LAUGH, ENDCARD

ROOT = Path(__file__).resolve().parents[2]
B = ROOT / "build" / "sparen"
SR, FPS = 48000, 30
TOTAL = 150.0
N = int(SR * TOTAL)
rng = np.random.default_rng(7)

SPK = ["chef", "mit", "ava", "felix"]
MAX_INNER_PAUSE = {"chef": 0.18, "mit": 0.18, "ava": 0.16, "felix": 0.16}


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
voice = {k: np.zeros(N, np.float32) for k in SPK}
lines, t = [], 0.0
for lid, spk, text, rate, pitch, gain, gap in LINES:
    raw = load(meta[lid]["wav"])
    y, keep = trim(match(raw, SR, spk) if spk in ("chef", "mit") else raw, spk)   # Klang = Serie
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


def cricket():
    out = np.zeros(int(0.5 * SR), np.float32)
    for k in range(3):
        d = 0.045; t_ = tt(d)
        ch = np.sin(2 * np.pi * 4300 * t_) * np.sin(np.pi * t_ / d) * (0.6 + 0.4 * np.sin(2 * np.pi * 180 * t_))
        i = int(k * 0.075 * SR); out[i:i + len(ch)] += ch.astype(np.float32)
    return out


def step():
    d = 0.12; t_ = tt(d)
    return (noise(d) * np.exp(-t_ * 60) * 0.5 + np.sin(2 * np.pi * 90 * t_) * np.exp(-t_ * 40)).astype(np.float32)


L = {l["id"]: l for l in lines}
FREEZE = round((L["k1"]["end"] + 0.12) * FPS) / FPS          # Standbild nach Kevins Hook-Satz
FREEZE_END = round((L["c2"]["start"] - 0.3) * FPS) / FPS
LAUGH_AT = round((L["k9"]["end"] + 0.15) * FPS) / FPS
END_AT = round((TOTAL - ENDCARD) * FPS) / FPS


def W(lid, i): return L[lid]["words"][min(i, len(L[lid]["words"]) - 1)]["start"]


def mp3(name):
    p = B / "el" / name
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768


def fadeout(x, d=0.3):
    n = min(int(d * SR), len(x)); x = x.copy(); x[-n:] *= np.linspace(1, 0, n); return x


def popper():
    d = 0.18; t_ = tt(d)
    return (noise(d) * np.exp(-t_ * 70) * 0.9 + np.sin(2 * np.pi * 160 * t_) * np.exp(-t_ * 30) * 0.6).astype(np.float32)


def power_down(d=0.7):
    t_ = tt(d); f = 520 * np.exp(-t_ * 2.5) + 60
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t_ * 2.2) * 0.35).astype(np.float32)


def squeak(d=0.22):
    t_ = tt(d); f = 1900 + 500 * np.sin(2 * np.pi * 9 * t_)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t_ / d) * 0.18).astype(np.float32)


def slide_whistle(d=0.75, f0=1500, f1=300):
    t_ = tt(d); f = f0 * (f1 / f0) ** (t_ / d)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.15 * np.sin(2 * np.pi * 6 * t_))
    return (x * np.minimum(t_ / 0.02, 1) * np.minimum((d - t_) / 0.05, 1) * 0.3).astype(np.float32)


def clap():
    d = 0.08; t_ = tt(d)
    return (lowpass(noise(d), 0.6) * np.exp(-t_ * 55) * 1.4).astype(np.float32)


def heartbeat():
    return np.concatenate([thud(55, 0.18), np.zeros(int(0.08 * SR), np.float32), thud(50, 0.2)])


def murmur(d):
    """Leises Stimmengewirr der Belegschaft (gefiltertes Rauschen mit Silbenmodulation)."""
    t_ = tt(d)
    m = sum(np.abs(np.sin(2 * np.pi * (3 + k * 0.7) * t_ + k)) for k in range(5)) / 5
    return (lowpass(noise(d), 0.08) * m * 2.2).astype(np.float32)


EV = {}
place(sfx, whoosh(0.28), 0.0, -14)                                       # Titelkarte
place(sfx, murmur(L["k1"]["end"] - INTRO), INTRO, -24)                   # Halle
place(sfx, record_scratch(), FREEZE - 0.05, -9)                          # Standbild
place(sfx, whoosh(0.3), FREEZE_END - 0.1, -15)                           # "Eine Woche vorher" -> Versammlung
place(sfx, murmur(0.9), FREEZE_END, -26)
EV["nod"] = round(W("k2", 1) - 0.1, 2)
# Kaffeemaschine
EV["coffee"] = round(L["k2"]["end"] + 0.05, 2)
EV["plug"] = round(L["l1"]["start"] - 0.55, 2)
place(sfx, whoosh(0.15), EV["coffee"], -18)
place(sfx, popper(), EV["plug"], -7)
place(sfx, power_down(), EV["plug"] + 0.05, -14)
# Toilettentür
EV["toilet"] = round(L["k3"]["end"] + 0.05, 2)
place(sfx, whoosh(0.15), EV["toilet"], -18)
place(sfx, thud(140, 0.18), EV["toilet"] + 0.15, -12)                    # Schild klatscht an die Tür
# Lampen
EV["lamps"] = round(L["k4"]["end"] + 0.05, 2)
place(sfx, whoosh(0.15), EV["lamps"], -18)
for k in range(3):
    place(sfx, squeak(), EV["lamps"] + 0.1 + k * 0.25, -16)
    place(sfx, popper(), EV["lamps"] + 0.28 + k * 0.25, -16)
# Parkplatz + Porsche
EV["park"] = round(L["k5"]["end"] + 0.05, 2)
car = fadeout(mp3("sfx_porsche.mp3")[: int(2.6 * SR)], 0.6)
place(sfx, car, EV["park"], -9)
EV["door"] = round(L["c3"]["start"] - 0.55, 2)
place(sfx, door_close(), EV["door"], -10)
place(sfx, step(), EV["door"] + 0.3, -14)
sting([1318.5, 1760.0], 0.45, W("c3", 2) - 0.05, -22)                   # "Bling" Firmenwagen
EV["react"] = round(L["k6"]["end"] + 0.05, 2)
for k in range(2):
    place(sfx, cricket(), EV["react"] + 0.15 + k * 0.3, -20)
# Finale in der Halle
EV["hall"] = round(L["c4"]["start"] - 0.3, 2)
place(sfx, whoosh(0.25), EV["hall"] - 0.05, -15)
place(sfx, murmur(L["c1b"]["start"] - EV["hall"]), EV["hall"], -26)
EV["grab"] = round(L["k7"]["end"] + 0.15, 2)                             # Kevin tritt hinter den Chef
place(sfx, step(), EV["grab"], -14); place(sfx, step(), EV["grab"] + 0.25, -14)
place(sfx, heartbeat(), EV["grab"] + 0.45, -12)
EV["belt"] = round(L["c1b"]["end"] + 0.35, 2)                            # Spannungspause, dann Gürtel raus
place(sfx, heartbeat(), L["c1b"]["end"] + 0.0, -12)
belt = mp3("belt.mp3")
place(sfx, belt, EV["belt"], -4)
EV["drop"] = round(EV["belt"] + 0.45, 2)
place(sfx, slide_whistle(), EV["drop"], -14)
place(sfx, thud(70, 0.3), EV["drop"] + 0.7, -10)
# Szene 6: Lachen, Klatschen, High-Five
laugh = fadeout(mp3("sfx_laugh.mp3")[: int((END_AT - LAUGH_AT + 0.4) * SR)], 0.5)
place(sfx, laugh, LAUGH_AT, -6)
for k in range(6):
    place(sfx, clap(), LAUGH_AT + 0.35 + k * 0.24, -8)
EV["hifive"] = round(LAUGH_AT + 0.9, 2)
place(sfx, clap(), EV["hifive"], -3)
place(sfx, whoosh(0.25), END_AT - 0.1, -14)                               # Endkarte
sting([523.3, 659.3, 784.0], 0.8, END_AT + 0.05, -22)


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
vo = np.abs(sum(voice.values()))
duck = np.convolve(vo, np.ones(4800) / 4800, "same")
duck = 1 - 0.55 * np.clip(duck / 0.05, 0, 1)
fade = np.minimum(np.arange(N) / (0.25 * SR), 1)
place(sfx, (mus * duck * fade).astype(np.float32), 0.0, -17)

# duck ambience/sfx a bit under dialogue? keep simple: voices on top
mix = sum(voice.values()) + sfx
# gentle bus compression / limiter
mix = np.tanh(mix * 1.15) / np.tanh(1.15)
mix /= max(1.0, np.abs(mix).max() / 0.97)
pcm = (mix * 32767).astype(np.int16)
with wave.open(str(B / "mix.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

(B / "timeline.json").write_text(json.dumps(dict(fps=FPS, total=TOTAL, lines=lines, env=env, freeze=FREEZE, freeze_end=FREEZE_END, laugh=LAUGH_AT, endcard=END_AT, intro=INTRO, ev=EV),
                                            ensure_ascii=False))
print("TOTAL", TOTAL, "freeze", FREEZE, "endcard", END_AT); print(json.dumps(EV))
