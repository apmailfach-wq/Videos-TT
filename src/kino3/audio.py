"""Ton für „Kino 1927 vs. 2027“: kein Sprecher (Platz für einen TikTok-Trend-Sound), nur Effekte –
Jubel/Raunen/Lachen aus assets/kino plus synthetische Sounds (Klavier, Scanner, Drohne, Holz, Hydraulik)."""
import os
import subprocess
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', '..', 'assets', 'kino')
SR = 44100


def load(name):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(ASSETS, name), '-ac', '1', '-ar', str(SR),
                          '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def tt(dur):
    return np.arange(int(SR * dur)) / SR


def sm(*xs):
    """Signale unterschiedlicher Länge addieren."""
    n = max(len(x) for x in xs)
    out = np.zeros(n)
    for x in xs:
        out[:len(x)] += x
    return out


def tone(f, dur, vol, decay=20):
    t = tt(dur)
    return vol * np.sin(2 * np.pi * f * t) * np.exp(-decay * t) * np.minimum(1, t * 300)


def piano(f, dur=0.6, vol=0.3):
    t = tt(dur)
    w = sum(np.sin(2 * np.pi * f * k * t) / k ** 1.5 for k in (1, 2, 3, 4))
    return vol * w * np.exp(-5 * t) * np.minimum(1, t * 400)


def noise(dur, rng, smooth=1):
    n = rng.standard_normal(int(SR * dur))
    if smooth > 1:
        n = np.convolve(n, np.ones(smooth) / smooth, 'same') * np.sqrt(smooth)
    return n


def env(x, a=0.01, r=0.1):
    n = len(x)
    e = np.ones(n)
    na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr)
    return x * e


def sweep(f0, f1, dur, vol):
    t = tt(dur)
    f = np.linspace(f0, f1, len(t))
    return vol * np.sin(2 * np.pi * np.cumsum(f) / SR)


def build(path, chapters, bot_in, hook, end_t, end):
    a = np.zeros(int(SR * (end + 0.5)))
    rng = np.random.default_rng(5)

    def add(x, t0, g=1.0, fade=None):
        x = x * g
        if fade:
            n = int(fade * SR)
            if len(x) > n:
                x = x[:n].copy()
                k = min(len(x), int(0.25 * SR))
                x[-k:] *= np.linspace(1, 0, k)
        i = int(t0 * SR)
        e = min(len(a), i + len(x))
        if e > i:
            a[i:e] += x[:e - i]

    cheer, gasp, laugh = load('cheer.mp3'), load('gasp.mp3'), load('laugh.mp3')
    whoosh = env(noise(0.35, rng, 30) * np.sin(np.linspace(0, np.pi, int(0.35 * SR))) ** 2, 0.01, 0.05)
    pop = sm(tone(700, 0.12, 0.4, 30), tone(1400, 0.08, 0.2, 40))

    def clink():
        return sm(tone(2400, 0.4, 0.3, 14), tone(3700, 0.3, 0.18, 18), tone(5100, 0.2, 0.1, 25))

    def rustle(dur):
        n = noise(dur, rng) * (rng.random(int(SR * dur)) < 0.25)
        return env(np.convolve(n, np.ones(6) / 6, 'same') * 0.5, 0.02, 0.1)

    # Raumklang
    a += 0.004 * np.convolve(rng.standard_normal(len(a)), np.ones(400) / 400, 'same') * 20
    # Hook
    add(gasp, 0.05, 0.9, fade=hook - 0.1)
    add(tone(330, 0.5, 0.35, 6) + tone(247, 0.5, 0.25, 6), 0.0)
    add(pop, 0.7, 0.8)

    for c in chapters:
        t0, b0 = c['t'], c['t'] + bot_in
        add(whoosh, t0 - 0.15, 0.5)
        add(tone(880, 0.3, 0.3, 9) + tone(1320, 0.3, 0.18, 9), t0 + 0.02)
        add(whoosh, b0 - 0.15, 0.35)
        k = c['key']
        if k == 'ticket':
            add(clink(), t0 + 0.92, 0.9)
            add(rustle(0.55), t0 + 0.95, 0.8)
            add(sweep(900, 1600, 1.3, 0.12) * (np.sin(2 * np.pi * 8 * tt(1.3)) > 0), b0 + 0.05)
            add(sm(tone(1046, 0.5, 0.35, 6), tone(1568, 0.6, 0.3, 5), tone(2093, 0.7, 0.2, 5)), b0 + 1.45)
            add(cheer, b0 + 1.5, 0.45, fade=1.6)
        elif k == 'film':
            # 1927: Stummfilm – nur das Rattern des Projektors
            n = int(bot_in * SR)
            clack = (np.sin(2 * np.pi * 18 * tt(bot_in)) > 0.92) * noise(bot_in, rng) * 0.15
            add(env(clack, 0.05, 0.2), t0)
            add(sweep(200, 1400, 0.8, 0.12) * np.linspace(0, 1, int(0.8 * SR)), b0 - 0.1)
            for i in range(10):
                add(tone(1800 + 300 * (i % 4), 0.25, 0.12, 12), b0 + 0.4 + i * 0.25)
            add(gasp, b0 + 0.3, 0.6, fade=1.2)
        elif k == 'ton':
            mel = [523, 659, 784, 659, 698, 880, 784, 659, 587, 523, 659, 784, 1046, 784, 659, 523]
            for i in range(int((c['dur'] - 0.2) / 0.19)):
                g = 1.0 if i * 0.19 < bot_in else 0.35
                add(piano(mel[i % len(mel)], 0.5, 0.22 * g), t0 + i * 0.19)
                if i % 4 == 0:
                    add(piano(mel[i % len(mel)] / 2, 0.7, 0.14 * g), t0 + i * 0.19)
            for i in range(int((c['dur'] - bot_in) / 0.42)):
                add(sm(tone(80, 0.35, 0.5, 7), tone(160, 0.25, 0.15, 10)), b0 + i * 0.42)
            add(laugh, b0 + 1.1, 0.6, fade=1.8)
        elif k == 'snacks':
            add(rustle(0.4), t0, 0.7)
            for i in range(5):
                add(pop, t0 + 0.7 + i * 0.42, 0.6)
            add(tone(1500, 0.08, 0.25, 30), b0 + 0.1)
            add(tone(1800, 0.08, 0.25, 30), b0 + 0.45)
            dur = 1.6
            tb = tt(dur)
            buzz = (np.sin(2 * np.pi * 190 * tb) + 0.5 * np.sin(2 * np.pi * 380 * tb + 1)) * \
                (0.6 + 0.4 * np.sin(2 * np.pi * 23 * tb))
            add(env(buzz * 0.09, 0.4, 0.4), b0 + 0.85)
            add(gasp, b0 + 1.0, 0.45, fade=0.8)
            add(tone(300, 0.2, 0.5, 15), b0 + 2.05)
            add(cheer, b0 + 2.05, 0.6, fade=0.9)
            # Riesenzug -> Rauchmelder piept -> Robo kommt
            add(env(noise(1.0, rng, 40) * 0.25, 0.3, 0.5), b0 + 2.45)
            for i in range(8):
                add(sm(tone(3200, 0.09, 0.3, 2), tone(3200 * 1.5, 0.09, 0.1, 2)), b0 + 2.75 + i * 0.18)
            add(env(sweep(300, 700, 0.45, 0.12), 0.05, 0.1), b0 + 2.95)
            add(gasp, b0 + 3.3, 0.5, fade=0.6)
            add(laugh, b0 + 3.55, 0.9, fade=1.5)
        elif k == 'sitz':
            for i in range(4):
                t1 = t0 + 0.3 + i * 0.35
                add(env(sweep(320 + 40 * i, 220, 0.3, 0.12) * (1 + 0.5 * np.sin(2 * np.pi * 45 * tt(0.3))), 0.02, 0.1), t1)
            add(laugh, t0 + 0.8, 0.7, fade=1.5)
            dur = c['dur'] - bot_in
            tb = tt(dur)
            rumble = np.convolve(rng.standard_normal(len(tb)), np.ones(200) / 200, 'same') * 14 * \
                (0.6 + 0.4 * np.sin(2 * np.pi * 1.0 * tb))
            add(env(rumble * 0.12, 0.2, 0.4), b0)
            add(env(noise(0.5, rng, 8) * 0.25, 0.05, 0.3), b0)
            add(cheer, b0 + 0.35, 0.8, fade=dur - 0.3)
    # Ende
    add(env(np.sign(noise(0.25, rng)) * (rng.random(int(0.25 * SR)) < 0.3) * 0.25, 0.001, 0.08), end_t)
    add(tone(196, 0.9, 0.35, 3) + tone(294, 0.9, 0.25, 3), end_t)
    add(tone(1046, 0.8, 0.3, 4) + tone(1568, 0.8, 0.18, 4), end_t + 1.45)
    add(pop, end_t + 3.0, 0.9)
    add(tone(1318, 0.6, 0.25, 5), end_t + 3.05)
    a = np.tanh(a * 1.1) * 0.85
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((a * 32767).astype(np.int16).tobytes())
