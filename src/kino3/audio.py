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


def load_wav(path):
    with wave.open(path) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        if w.getframerate() != SR:
            raise ValueError('voice.wav muss 44,1 kHz haben')
    return x


def build(path, voice_path, chapters, unwarp, hook, end_t, end, ev, whisper=None):
    """Stimme (Jan) + Effekte. Effekte werden unter der Stimme leiser (Ducking)."""
    n = int(SR * (end + 0.5))
    a = np.zeros(n)
    rng = np.random.default_rng(5)

    def add(x, t0, g=1.0, fade=None):
        x = x * g
        if fade:
            m = int(max(0.05, fade) * SR)
            if len(x) > m:
                x = x[:m].copy()
                k = min(len(x), int(0.25 * SR))
                x[-k:] *= np.linspace(1, 0, k)
        i = int(max(0, t0) * SR)
        e = min(len(a), i + len(x))
        if e > i:
            a[i:e] += x[:e - i]

    cheer, gasp, laugh = load('cheer.mp3'), load('gasp.mp3'), load('laugh.mp3')
    whoosh = env(noise(0.35, rng, 30) * np.sin(np.linspace(0, np.pi, int(0.35 * SR))) ** 2, 0.01, 0.05)
    pop = sm(tone(700, 0.12, 0.4, 30), tone(1400, 0.08, 0.2, 40))

    def clink():
        return sm(tone(2400, 0.4, 0.3, 14), tone(3700, 0.3, 0.18, 18), tone(5100, 0.2, 0.1, 25))

    def rustle(dur):
        x = noise(dur, rng) * (rng.random(int(SR * dur)) < 0.25)
        return env(np.convolve(x, np.ones(6) / 6, 'same') * 0.5, 0.02, 0.1)

    def glitch(dur=0.25):
        m = int(dur * SR)
        return env(np.sign(noise(dur, rng)) * (rng.random(m) < 0.3) * 0.25, 0.001, 0.08)

    a += 0.004 * np.convolve(rng.standard_normal(len(a)), np.ones(400) / 400, 'same') * 20
    # Hook
    add(gasp, 0.05, 0.6, fade=1.6)
    add(sm(tone(330, 0.5, 0.35, 6), tone(247, 0.5, 0.25, 6)), 0.0)
    add(pop, ev['hook_opa'], 0.8)

    for c in chapters:
        t0 = c['t']
        b0 = t0 + c['bi']
        B = lambda canon, c=c, b0=b0: b0 + unwarp(c['warp'], canon)  # noqa: E731
        add(whoosh, t0 - 0.15, 0.5)
        add(sm(tone(880, 0.3, 0.3, 9), tone(1320, 0.3, 0.18, 9)), t0 + 0.02)
        add(whoosh, b0 - 0.15, 0.35)
        k = c['key']
        top_len = c['bi']
        bot_len = c['dur'] - c['bi']
        if k == 'ticket':
            add(clink(), t0 + 0.92, 0.9)
            add(rustle(0.55), t0 + 0.95, 0.8)
            ok = B(1.45)
            d = max(0.3, ok - b0)
            add(sweep(900, 1600, d, 0.1) * (np.sin(2 * np.pi * 8 * tt(d)) > 0), b0 + 0.05)
            add(sm(tone(1046, 0.5, 0.35, 6), tone(1568, 0.6, 0.3, 5), tone(2093, 0.7, 0.2, 5)), ok)
            add(cheer, ok + 0.05, 0.35, fade=1.4)
        elif k == 'film':
            clack = (np.sin(2 * np.pi * 18 * tt(top_len)) > 0.92) * noise(top_len, rng) * 0.12
            add(env(clack, 0.05, 0.2), t0)
            add(sweep(200, 1400, 0.8, 0.12) * np.linspace(0, 1, int(0.8 * SR)), b0 - 0.1)
            for i in range(int(bot_len / 0.3)):
                add(tone(1800 + 300 * (i % 4), 0.25, 0.1, 12), b0 + 0.4 + i * 0.3)
            add(gasp, b0 + 0.3, 0.5, fade=1.2)
        elif k == 'ton':
            mel = [523, 659, 784, 659, 698, 880, 784, 659, 587, 523, 659, 784, 1046, 784, 659, 523]
            for i in range(int((c['dur'] - 0.2) / 0.19)):
                g = 1.0 if i * 0.19 < top_len else 0.3
                add(piano(mel[i % len(mel)], 0.5, 0.22 * g), t0 + i * 0.19)
                if i % 4 == 0:
                    add(piano(mel[i % len(mel)] / 2, 0.7, 0.14 * g), t0 + i * 0.19)
            for i in range(int(bot_len / 0.42)):
                add(sm(tone(80, 0.35, 0.5, 7), tone(160, 0.25, 0.15, 10)), b0 + i * 0.42)
            add(laugh, b0 + 1.1, 0.5, fade=1.8)
        elif k == 'snacks':
            add(rustle(0.4), t0, 0.7)
            for i in range(5):
                add(pop, t0 + 0.7 + i * 0.42, 0.6)
            add(tone(1500, 0.08, 0.25, 30), B(0.1))
            add(tone(1800, 0.08, 0.25, 30), B(0.45))
            d0, d1 = B(0.9), B(2.4) + 0.6
            tb = tt(d1 - d0)
            buzz = (np.sin(2 * np.pi * 190 * tb) + 0.5 * np.sin(2 * np.pi * 380 * tb + 1)) * \
                (0.6 + 0.4 * np.sin(2 * np.pi * 23 * tb))
            add(env(buzz * 0.09, 0.4, 0.5), d0)
            add(tone(300, 0.2, 0.5, 15), B(2.05))
            add(cheer, B(2.05), 0.45, fade=0.8)
            add(env(noise(1.2, rng, 40) * 0.25, 0.3, 0.6), B(2.4))
            al = B(2.75)
            for i in range(int(max(0.6, B(3.35) - al + 0.8) / 0.18)):
                add(sm(tone(3200, 0.09, 0.25, 2), tone(4800, 0.09, 0.08, 2)), al + i * 0.18)
            add(env(sweep(300, 700, 0.45, 0.12), 0.05, 0.1), B(2.95))
            add(gasp, B(3.35), 0.4, fade=0.6)
            add(laugh, B(3.35) + 0.25, 0.8, fade=1.6)
        elif k == 'sitz':
            for i in range(4):
                add(env(sweep(320 + 40 * i, 220, 0.3, 0.12) * (1 + 0.5 * np.sin(2 * np.pi * 45 * tt(0.3))),
                        0.02, 0.1), t0 + 0.3 + i * 0.35)
            add(laugh, t0 + 0.8, 0.5, fade=1.5)
            tb = tt(bot_len)
            rumble = np.convolve(rng.standard_normal(len(tb)), np.ones(200) / 200, 'same') * 14 * \
                (0.6 + 0.4 * np.sin(2 * np.pi * 1.0 * tb))
            add(env(rumble * 0.12, 0.2, 0.4), b0)
            add(env(noise(0.5, rng, 8) * 0.25, 0.05, 0.3), b0)
            add(cheer, b0 + 0.35, 0.6, fade=bot_len - 0.3)
    # Ende: Frage, Kommentare, Teil-2-Teaser, Folgen
    add(sm(tone(196, 0.9, 0.35, 3), tone(294, 0.9, 0.25, 3)), end_t)
    add(glitch(), ev['q'] - 0.05)
    add(sm(tone(1046, 0.8, 0.3, 4), tone(1568, 0.8, 0.18, 4)), ev['comments'])
    add(whoosh, ev['teil2'] - 0.1, 0.6)
    add(glitch(0.4), ev['teil2'] + 0.1, 1.2)
    tb = tt(2.5)
    add(np.sin(2 * np.pi * (45 + 10 * tb) * tb) * np.exp(-tb * 1.2) * 0.5, ev['teil2'] + 0.1)
    zap = noise(0.6, rng) * np.exp(-np.linspace(0, 4, int(0.6 * SR))) * \
        np.sign(np.sin(2 * np.pi * 60 * tt(0.6)))
    add(0.25 * zap, ev['opa'])
    add(gasp, ev['opa'] + 0.1, 0.4, fade=0.8)
    add(pop, ev['follow'], 0.9)
    add(tone(1318, 0.6, 0.25, 5), ev['follow'] + 0.05)
    # Mischung: Effekte unter der Stimme leiser
    voice = load_wav(voice_path)
    v = np.zeros(n)
    v[:min(n, len(voice))] = voice[:n]
    k = int(0.12 * SR)
    venv = np.convolve(np.abs(v), np.ones(k) / k, 'same')
    duck = 1 - np.clip(venv * 9, 0, 0.62)
    if whisper:
        # Geflüsterte Stelle: Stimme +8 dB, Effekte stark zurück (weiche Übergänge)
        w0, w1 = whisper
        x = np.arange(n) / SR
        m = np.clip(np.minimum((x - w0) / 0.08 + 1, (w1 - x) / 0.08 + 1), 0, 1)
        v = v * (1 + m * (10 ** (8 / 20) - 1))
        duck = duck * (1 - m * 0.88)
    mix = v * 1.0 + a * 0.75 * duck
    mix = np.tanh(mix * 1.05) * 0.9
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
