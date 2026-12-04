"""Timing, lip-sync envelopes and the audio mix for pilot #1.

Voices: ElevenLabs eleven_v4
  Kevin  – "Synchro Sam – Exaggerated Emotional Dub" (JTpoNHy6INFLV7b5DDwt)
  Opa    – "Reinhardt Ego – Old & Raucous" (xTKpeAf5MDgnOmAFEywI)
"""
import math
import os
import subprocess
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.abspath(os.path.join(HERE, '..', '..', 'assets', 'zeit'))
FPS = 30
SR = 48000

# ------------------------------------------------------------------ the beats
K1 = 0.10            # "ICH KANN DIE ZEIT ANHALTEN!"
FREEZE = 2.25        # world freezes
S2A = 2.85           # walk through the frozen street
FRIES_REACH = 4.45
FRIES_TAKEN = 4.60
S2B = 5.05           # coffee
COFFEE_TAKEN = 5.35
SIP_A, SIP_B = 5.50, 5.95
K2 = 6.10            # "[laughs] Ab heute gelten MEINE Regeln!"
MEINE = K2 + 2.16
WHIP = 9.50
MARKET = 9.80
GRABS = [9.95, 10.22, 10.50, 10.78, 11.05, 11.30, 11.52]
LOTTO_POSE = 11.80
K3 = 11.90           # "Das ist ja besser als Lotto!"
H1 = 14.05           # "[clears throat] Entschuldigung. Sie haben noch zehn Sekunden."
TICK_SHOT = 16.20
SAND_START = 16.90
GULP = 17.40
TURN_A, TURN_B = 17.70, 18.25
K4 = 18.20           # "Ä-ähm… WER sind Sie?!"
REVEAL = 18.20
TILT_A, TILT_B = 18.50, 19.30
WER = 19.50
H2 = 20.75           # "Ihre Zeit ist abgelaufen. … Ab jetzt stehen SIE still."
INSERT_A = 21.60
SAND_END = 22.40
STILL_SHOT = 22.65
SIE = H2 + 3.36
KEVIN_FREEZE = H2 + 4.30
H3 = 25.25           # "[chuckles] [sighs] Immer diese Anfänger."
PAT = H3 + 0.50
PUSH = H3 + 1.55
LOOKBACK = 29.25
END = 30.15

VOICES = [  # (id, speaker, file, start)
    ('k1', 'kevin', 'k1_a.mp3', K1),
    ('k2', 'kevin', 'k2_a.mp3', K2),
    ('k3', 'kevin', 'k3_b.mp3', K3),
    ('h1', 'opa', 'h1r_b.mp3', H1),
    ('k4', 'kevin', 'k4_b.mp3', K4),
    ('h2', 'opa', 'h2r_b.mp3', H2),
    ('h3', 'opa', 'h3r_a.mp3', H3),
]

SUBS = [  # for the separate .srt (not burned in)
    (K1 + 0.05, K1 + 2.1, 'ICH KANN DIE ZEIT ANHALTEN!'),
    (K2 + 0.9, K2 + 3.4, 'Ab heute gelten MEINE Regeln!'),
    (K3 + 0.05, K3 + 2.1, 'Das ist ja besser als Lotto!'),
    (H1 + 0.9, H1 + 1.75, 'Entschuldigung.'),
    (H1 + 2.05, H1 + 4.05, 'Sie haben noch zehn Sekunden.'),
    (K4 + 0.3, K4 + 2.45, 'Ä-ähm … WER sind Sie?!'),
    (H2 + 0.05, H2 + 1.75, 'Ihre Zeit ist abgelaufen.'),
    (H2 + 2.35, H2 + 4.25, 'Ab jetzt stehen SIE still.'),
    (H3 + 2.6, H3 + 4.48, 'Immer diese Anfänger.'),
]


def decode(path, sr=SR, ch=1):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', str(ch), '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    return x if ch == 1 else x.reshape(-1, ch)


# ------------------------------------------------------------------ lip sync
def load_envelopes():
    env = []
    for vid, who, fn, start in VOICES:
        x = decode(os.path.join(ASSETS, 'voice', fn), sr=24000)
        hop = 24000 // FPS
        n = len(x) // hop
        rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
        ref = np.percentile(rms, 92) + 1e-6
        e = np.clip(rms / ref, 0, 1.2)
        e = np.where(e < 0.12, 0, e)
        # light smoothing, keep syllable flutter
        e = np.convolve(e, [0.25, 0.5, 0.25], mode='same')
        env.append((who, start, e))
    return env


def mouth(env, who, t):
    for w, start, e in env:
        if w != who:
            continue
        i = int((t - start) * FPS)
        if 0 <= i < len(e):
            v = float(e[i])
            return min(1.0, v ** 0.75 * 0.95)
    return 0.0


# ------------------------------------------------------------------ synth helpers
def env_ad(n, a=0.005, d=0.2, sr=SR):
    t = np.arange(n) / sr
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def pluck(freq, dur, sr=SR, bright=0.5, seed=0):
    """Karplus-Strong plucked string."""
    n = int(dur * sr)
    p = max(2, int(sr / freq))
    rng = np.random.RandomState(seed)
    buf = rng.uniform(-1, 1, p).astype(np.float64)
    out = np.zeros(n)
    i = 0
    while i < n:
        k = min(p, n - i)
        out[i:i + k] = buf[:k]
        nb = 0.5 * (buf + np.roll(buf, -1)) * (0.994 - 0.02 * (1 - bright))
        buf = nb
        i += k
    return out * env_ad(n, 0.002, dur * 0.6)


def noise(n, seed=1):
    return np.random.RandomState(seed).uniform(-1, 1, n)


def lowpass(x, a):
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc)
        y[i] = acc
    return y


def onepole(x, cutoff, sr=SR):
    a = 1 - math.exp(-2 * math.pi * cutoff / sr)
    # vectorised-ish IIR via scipy-free loop on small buffers only
    return lowpass(x, a)


def whoosh(dur=0.4):
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    x = noise(n, 7)
    x = onepole(x, 1800) * 2.2
    return x * np.sin(np.pi * t) ** 2


def pop(freq=520):
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    f = freq * (1 + 1.5 * np.exp(-t * 40))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(n, 0.001, 0.035)


def slurp(dur=0.45):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = noise(n, 3) * (0.5 + 0.5 * np.sin(2 * np.pi * 18 * t))
    x = onepole(x, 1200) * 2.5
    return x * np.sin(np.pi * t / dur) * 0.6


def gulp():
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    f = 220 - 120 * t / 0.28
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(n, 0.01, 0.09) * 0.9


def scratch():
    n = int(0.42 * SR)
    t = np.arange(n) / SR
    x = noise(n, 11)
    mod = np.sin(2 * np.pi * (6 + 14 * t) * t)
    x = onepole(x, 900 + 2500 * np.abs(mod).mean()) * 3
    f = 300 + 900 * np.abs(mod)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35
    return (x * 0.7 + tone) * np.exp(-t * 4) * (0.6 + 0.4 * np.abs(mod))


def ding(freq=1568):
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * freq * m * t) * a for m, a in ((1, 1), (2.76, 0.4), (5.4, 0.15)))
    return x * np.exp(-t * 3.2) * 0.5


def drone(dur, base=55.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * base * t) + 0.6 * np.sin(2 * np.pi * base * 1.5 * t)
         + 0.25 * np.sin(2 * np.pi * base * 4.01 * t) + 0.12 * np.sin(2 * np.pi * base * 8.03 * t))
    x *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.35 * t)
    fade = np.minimum(1, np.minimum(t / 0.4, (dur - t) / 0.3))
    return x * fade * 0.18


def groove(dur, bpm=118, seed=0, sparse=False):
    """Sneaky 'heist' pizzicato groove in E minor."""
    n = int(dur * SR)
    out = np.zeros(n + SR)
    step = 60 / bpm / 2
    E2, G2, A2, B2, D3 = 82.41, 98.0, 110.0, 123.47, 146.83
    bass = [E2, 0, E2, G2, 0, A2, B2, 0, E2, 0, E2, D3, 0, B2, A2, G2]
    hi = [0, 659.3, 0, 0, 784.0, 0, 0, 740.0, 0, 659.3, 0, 0, 587.3, 0, 493.9, 0]
    i = 0
    tpos = 0.0
    while tpos < dur:
        f = bass[i % 16]
        if f:
            s = pluck(f, 0.35, seed=i) * 0.9
            k = int(tpos * SR)
            out[k:k + len(s)] += s
        h = hi[i % 16]
        if h and (not sparse or i % 4 == 1):
            s = pluck(h, 0.25, seed=100 + i, bright=0.9) * 0.28
            k = int(tpos * SR)
            out[k:k + len(s)] += s
        # soft hat
        hat = noise(int(0.03 * SR), i) * env_ad(int(0.03 * SR), 0.001, 0.008) * 0.12
        k = int(tpos * SR)
        out[k:k + len(hat)] += hat
        tpos += step
        i += 1
    out = out[:n]
    t = np.arange(n) / SR
    out *= np.minimum(1, np.minimum(t / 0.05, (dur - t) / 0.03))
    return out


# ------------------------------------------------------------------ mix
def build_audio(path):
    n = int((END + 0.3) * SR)
    mix = np.zeros((n, 2))

    def put(x, t, gain=1.0, pan=0.0):
        if x.ndim == 1:
            x = np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], axis=1)
        k = int(t * SR)
        if k >= n:
            return
        m = min(len(x), n - k)
        mix[k:k + m] += x[:m] * gain

    # city ambience until the freeze (hard cut = silence is the effect)
    amb = []
    for i in (1, 2, 3):
        amb.append(decode(os.path.join(ASSETS, 'sfx', f'city{i}.mp3'), ch=2))
    xf = int(0.08 * SR)
    city = amb[0]
    for a in amb[1:]:
        ramp = np.linspace(0, 1, xf)[:, None]
        city = np.concatenate([city[:-xf], city[-xf:] * (1 - ramp) + a[:xf] * ramp, a[xf:]])
    L = int((FREEZE + 0.02) * SR)
    city = np.resize(city, (L, 2))
    city[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))[:, None]
    put(city, 0, 0.55)

    put(decode(os.path.join(ASSETS, 'sfx', 'freeze1.mp3'), ch=2), FREEZE - 0.22, 0.85)
    # frozen-time drone + heist groove
    put(drone(H1 - FREEZE), FREEZE, 1.0)
    put(groove(H1 - (FREEZE + 0.6)), FREEZE + 0.6, 0.34)
    put(scratch(), H1 - 0.03, 0.55)
    put(drone(END - TICK_SHOT, base=49.0), TICK_SHOT, 0.8)
    # gags
    put(pop(700), FRIES_TAKEN, 0.35, 0.2)
    put(slurp(), SIP_A + 0.05, 0.5)
    put(whoosh(0.38), WHIP - 0.04, 0.8)
    for i, g in enumerate(GRABS):
        put(whoosh(0.18), g, 0.25, -0.3)
        put(pop(480 + 70 * i), g + 0.3, 0.45, 0.3)
    put(gulp(), GULP, 0.7)
    # ticking from "zehn Sekunden" until the last grain
    tick = decode(os.path.join(ASSETS, 'sfx', 'tick1.mp3'), ch=2)
    tl = int((SAND_END - TICK_SHOT) * SR)
    tick = tick[:tl].copy()
    tick[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))[:, None]
    tick[:int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))[:, None]
    put(tick, TICK_SHOT, 0.9)
    put(ding(), SAND_END, 0.45)
    put(whoosh(0.3), SIE - 0.05, 0.4)
    put(decode(os.path.join(ASSETS, 'sfx', 'freeze4.mp3'), ch=2), KEVIN_FREEZE - 0.45, 0.8)
    # outro groove (sparse, the old man's tempo)
    put(groove(END - (H3 + 1.9), bpm=96, sparse=True), H3 + 1.9, 0.26)

    # voices (normalised by loudness)
    for vid, who, fn, start in VOICES:
        v = decode(os.path.join(ASSETS, 'voice', fn))
        r = np.sqrt(np.mean(v[np.abs(v) > 0.02] ** 2)) + 1e-6
        g = 0.2 / r
        put(v * g, start, 1.0)

    # soft limiter + normalise
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    mix /= max(1e-6, np.abs(mix).max()) / 0.93
    pcm = (mix * 32767).astype(np.int16)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path


def write_srt(path):
    def ts(x):
        h = int(x // 3600)
        m = int(x % 3600 // 60)
        s = x % 60
        return f'{h:02d}:{m:02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}'
    with open(path, 'w', encoding='utf-8') as f:
        for i, (a, b, txt) in enumerate(SUBS, 1):
            f.write(f'{i}\n{ts(a)} --> {ts(b)}\n{txt}\n\n')
