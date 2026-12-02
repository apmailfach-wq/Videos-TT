"""Synthetische Tonspur (kostenlos, ohne Samples): Beat + Bass + Arpeggio, Treffer-SFX,
Münz-Sound, Trommelwirbel/Herzschlag für die Spannung, Fanfare + Konfetti bei der Landung."""
import math
import wave

import numpy as np

SR = 44100
BPM = 128
BEAT = 60 / BPM


def env(n, a=0.005, d=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    return e


def add(buf, sig, t, gain=1.0):
    i = int(t * SR)
    if i >= len(buf) or i + len(sig) <= 0:
        return
    if i < 0:
        sig, i = sig[-i:], 0
    n = min(len(sig), len(buf) - i)
    buf[i:i + n] += sig[:n] * gain


def tone(freq, dur, wave_="sine", a=0.005, d=0.3, glide=None):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = freq if glide is None else freq * (glide / freq) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(np.full(n, 1.0) * f) / SR
    if wave_ == "sine":
        s = np.sin(ph)
    elif wave_ == "saw":
        s = sum(np.sin(ph * k) / k for k in range(1, 9)) * 0.6
    elif wave_ == "square":
        s = sum(np.sin(ph * k) / k for k in range(1, 12, 2)) * 0.8
    else:
        s = np.sin(ph) + 0.3 * np.sin(2 * ph)
    return s * env(n, a, d)


def noise(dur, d=0.05, hp=True, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    s = rng.uniform(-1, 1, n)
    if hp:
        s = np.diff(np.concatenate([[0], s]))
    return s * env(n, 0.001, d)


def mix(*sigs):
    n = max(len(x) for x in sigs)
    out = np.zeros(n)
    for x in sigs:
        out[:len(x)] += x
    return out


def kick():
    return tone(130, 0.35, "sine", 0.001, 0.16, glide=42) * 1.2


def snare(seed=1):
    return mix(noise(0.2, 0.07, True, seed) * 0.6, tone(190, 0.15, "sine", 0.001, 0.05) * 0.4)


def hat(seed=2):
    return noise(0.06, 0.018, True, seed) * 0.35


NOTE = lambda m: 440.0 * 2 ** ((m - 69) / 12)

MINOR = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]   # Am F C G
MAJOR = [(48, [60, 64, 67]), (55, [55, 59, 62]), (57, [57, 60, 64]), (53, [53, 57, 60])]   # C G Am F


def music(buf, t0, t1, prog, intensity=1.0, arp=True, drums=True, bass=True):
    bar_len = 4 * BEAT
    t = t0
    i = 0
    while t < t1 - 0.01:
        root, chord = prog[(i // 4) % len(prog)]
        b = i % 4
        if drums:
            add(buf, kick(), t, 0.9 * intensity)
            if b in (1, 3):
                add(buf, snare(i), t, 0.45 * intensity)
            add(buf, hat(i), t + BEAT / 2, 0.8 * intensity)
            add(buf, hat(i + 7), t + BEAT * 0.75, 0.35 * intensity)
        if bass:
            for k in range(2):
                add(buf, tone(NOTE(root - 12), BEAT / 2, "saw", 0.01, 0.12), t + k * BEAT / 2, 0.22 * intensity)
        if arp:
            for k in range(4):
                m = chord[(k + b) % 3] + 12
                add(buf, tone(NOTE(m), 0.18, "square", 0.003, 0.07), t + k * BEAT / 4, 0.055 * intensity)
        t += BEAT
        i += 1


def sfx_hit(cost, size_hint):
    if cost >= 300:   # großer Brocken: tiefer Boom + Abwärts-"Wah"
        s = tone(90, 0.6, "sine", 0.001, 0.25, glide=35) * 1.0
        s[:int(0.5 * SR)] += tone(520, 0.5, "saw", 0.005, 0.18, glide=180)[:int(0.5 * SR)] * 0.35
        s[:int(0.3 * SR)] += noise(0.3, 0.08, True, 5)[:int(0.3 * SR)] * 0.5
        return s
    if cost >= 50:
        return mix(tone(660, 0.32, "square", 0.002, 0.09, glide=330) * 0.35,
                   tone(180, 0.3, "sine", 0.001, 0.08, glide=90) * 0.7)
    if cost > 0:
        return tone(900 + size_hint, 0.12, "sine", 0.001, 0.05, glide=600) * 0.35
    if cost < 0:  # Münze/Bonus: steigendes Ding-Ding
        s = np.zeros(int(0.7 * SR))
        for k, m in enumerate((83, 88, 95)):
            seg = tone(NOTE(m), 0.5, "sine", 0.002, 0.18) * 0.5
            i = int(k * 0.08 * SR)
            s[i:i + len(seg)] += seg[:len(s) - i]
        return s
    return tone(520, 0.1, "sine", 0.001, 0.04) * 0.2   # Abpraller ohne Kosten


def build(path, dur, info):
    n = int((dur + 0.5) * SR)
    mus = np.zeros(n)
    fx = np.zeros(n)
    fps = info["fps"]
    land = info["land_t"]
    komm = info["komm_t"]
    first = info["first_hit_t"]

    # Intro-Riser bis zum ersten Treffer (Hook), dann setzt der Beat genau auf "MIETE" ein
    r = noise(first + 0.05, 10, True, 9) * np.linspace(0, 1, int((first + 0.05) * SR)) ** 2 * 0.25
    add(fx, r, 0)
    add(fx, tone(200, first, "saw", first * 0.9, 10, glide=800) * 0.08, 0)
    music(mus, first, komm, MINOR, 1.0)
    # Spannung: nur Herzschlag + Trommelwirbel + Riser bis zur Landung
    t = komm
    k = 0
    while t < land - 0.05:
        add(mus, kick(), t, 0.9)
        add(mus, kick(), t + 0.18, 0.55)
        t += 0.62 - min(0.3, k * 0.04)
        k += 1
    roll_len = land - komm
    t = komm
    gap = 0.12
    j = 0
    while t < land - 0.02:
        prog = (t - komm) / roll_len
        add(fx, snare(j), t, 0.12 + 0.35 * prog)
        gap = 0.12 - 0.08 * prog
        t += gap
        j += 1
    add(fx, tone(150, roll_len, "saw", roll_len * 0.9, 10, glide=900) * 0.07, komm)

    # Treffer-SFX
    for e in info["events"]:
        tt = e["f"] / fps
        if e["type"] == "hit":
            add(fx, sfx_hit(e["cost"], (e["obj"] * 37) % 300), tt, 0.9)
        elif e["type"] == "wall":
            add(fx, tone(320, 0.06, "sine", 0.001, 0.02), tt, 0.12)
    # Sticker-Pops
    for tc in info["captions"]:
        add(fx, tone(700, 0.12, "sine", 0.001, 0.05, glide=1400), tc, 0.25)

    # Landung: Crash + Fanfare + fröhlicher Beat in Dur
    add(fx, noise(1.6, 0.6, True, 3), land, 0.5)
    add(fx, kick(), land, 1.2)
    for k, m in enumerate((60, 64, 67, 72)):
        add(fx, tone(NOTE(m + 12), 0.25, "saw", 0.004, 0.12), land + 0.08 * k, 0.16)
    for m in (60, 64, 67, 72):
        add(fx, tone(NOTE(m + 12), 1.8, "saw", 0.02, 0.7), land + 0.36, 0.09)
    for k in range(24):   # Konfetti-Plings
        add(fx, tone(NOTE(84 + (k * 5) % 14), 0.15, "sine", 0.001, 0.05), land + 0.05 + k * 0.045, 0.08)
    music(mus, land + 0.6, dur + 0.5, MAJOR, 0.9)
    # Text-Pops am Ende
    for d_ in (0.6, 1.25, 2.05, 2.8):
        add(fx, tone(500, 0.18, "sine", 0.001, 0.07, glide=1200), land + d_, 0.3)

    # sanftes Sidechain-Gefühl: Musik etwas leiser unter großen Treffern
    out = mus * 0.55 + fx
    # Ausblenden am Ende
    fade = int(0.6 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    out = np.tanh(out * 1.1)
    out /= max(1e-6, np.abs(out).max()) / 0.92
    st = np.stack([out, out], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
