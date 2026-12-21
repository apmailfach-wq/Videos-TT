"""Ton: ElevenLabs-SFX (Jubel, Buhrufe, Raunen) + synthetische Pops, Projektor-Surren."""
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


def tone(f, dur, vol, decay=20):
    t = np.arange(int(SR * dur)) / SR
    return vol * np.sin(2 * np.pi * f * t) * np.exp(-decay * t) * np.minimum(1, t * 300)


def build(path, cards, screen_dur, end_card, end):
    a = np.zeros(int(SR * (end + 0.5)))

    def add(x, t0, g=1.0, fade=None):
        x = x * g
        if fade:
            n = int(fade * SR)
            if len(x) > n:
                x = x[:n].copy()
            x[-int(0.25 * SR):] *= np.linspace(1, 0, int(0.25 * SR))
        i = int(t0 * SR)
        e = min(len(a), i + len(x))
        a[i:e] += x[:e - i]

    cheer, boo, gasp, laugh = load('cheer.mp3'), load('boo.mp3'), load('gasp.mp3'), load('laugh.mp3')
    rng = np.random.default_rng(3)
    # kein Projektor-Brummen mehr – nur ganz leises, weiches Saal-Rauschen (Raumklang)
    a += 0.006 * np.convolve(rng.standard_normal(len(a)), np.ones(400) / 400, 'same') * 20
    if cards[0]['t'] > 0.5:
        add(gasp, 0.05, 0.9, fade=cards[0]['t'] - 0.1)
        add(tone(330, 0.5, 0.35, 6) + tone(247, 0.5, 0.25, 6), 0.0)
    base = dict(cheer=cheer, boo=boo, gasp=gasp, laugh=laugh)

    def vary(x, i, salt):
        # jede Karte klingt etwas anders: Tempo/Tonhöhe ±7 %, Lautstärke ±15 %
        r = np.random.default_rng(i * 31 + salt)
        rate = r.uniform(0.93, 1.07)
        idx = np.arange(0, len(x) - 1, rate)
        return np.interp(idx, np.arange(len(x)), x) * r.uniform(0.85, 1.0)

    for i, c in enumerate(cards):
        cheer, boo = vary(base['cheer'], i, 1), vary(base['boo'], i, 2)
        gasp, laugh = vary(base['gasp'], i, 3), vary(base['laugh'], i, 4)
        nxt = cards[i + 1]['t'] if i + 1 < len(cards) else end_card
        t0 = c['t']
        # Karte poppt auf der Leinwand
        add(tone(880 if c['good'] else 330, 0.35, 0.35, 9) + tone(1320 if c['good'] else 247, 0.35, 0.2, 9), t0 + 0.02)
        r = t0 + screen_dur
        dur = nxt - r
        if c['react'] in ('cheer', 'cheer2'):
            add(cheer, r - 0.05, 1.0, fade=dur + 0.1)
        elif c['react'] == 'boo':
            add(boo, r - 0.05, 1.0, fade=dur + 0.1)
        elif c['react'] == 'oma':
            add(gasp, r, 0.5, fade=0.9)
            add(boo, r + 0.2, 0.35, fade=dur - 0.2)
        elif c['react'] in ('ralf', 'kinderlos'):
            add(gasp, r - 0.05, 0.6, fade=0.6)
            add(laugh, r + 0.25, 1.0, fade=dur - 0.2)
        elif c['react'] == 'umtausch':
            add(gasp, r - 0.05, 1.0, fade=0.9)
            add(laugh, r + 0.5, 0.8, fade=dur - 0.5)
        elif c['react'] == 'saege':
            add(gasp, r + 0.3, 0.5, fade=0.6)
            # KLONK: metallisches Scheppern beim Aufprall
            k = r + 0.75
            add(tone(523, 0.6, 0.4, 7) + tone(1397, 0.6, 0.25, 9) + tone(2217, 0.6, 0.15, 12), k)
            n = rng.standard_normal(int(SR * 0.15)) * np.exp(-np.linspace(0, 6, int(SR * 0.15)))
            add(0.5 * n, k)
            add(laugh, k + 0.35, 1.0, fade=dur - 1.1)
        elif c['react'] == 'weint':
            add(gasp, r - 0.05, 0.7, fade=0.7)
            add(laugh, r + 0.4, 0.9, fade=dur - 0.4)
        elif c['react'] == 'gutschein':
            add(cheer, r - 0.05, 0.9, fade=dur + 0.1)
        elif c['react'] in ('arbeit', 'geld', 'kirche', 'polen'):
            add(gasp, r - 0.05, 0.8, fade=0.8)
            add(laugh, r + 0.45, 0.9, fade=dur - 0.45)
        elif c['react'] == 'split':
            add(gasp, r - 0.05, 1.0)
            add(cheer, r + 0.35, 0.55, fade=dur)
            # Blitz-Zap
            n = rng.standard_normal(int(SR * 1.2)) * np.exp(-np.linspace(0, 3, int(SR * 1.2)))
            add(0.35 * n * np.sign(np.sin(2 * np.pi * 60 * np.arange(len(n)) / SR)), r + 0.35)
    # Endkarte
    add(tone(1046, 0.8, 0.3, 4) + tone(1568, 0.8, 0.18, 4), end_card)
    a = np.tanh(a * 1.1) * 0.85
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((a * 32767).astype(np.int16).tobytes())
