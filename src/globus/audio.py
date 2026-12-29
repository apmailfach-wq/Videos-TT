"""Tonspur: immer dasselbe Drehgeräusch und dasselbe "Tack!", dazu der Ton der Szene.  python3 audio.py <folge>"""
import json, re, sys, wave
from pathlib import Path
import numpy as np

HIER = Path(__file__).parent
SR = 48000
ANFANG, ENDE, TACK, STURZ, SCHUBS = 3.0, 5.0, 1.3, 2.0, 3.2   # wie in js/main.js
rng = np.random.default_rng(7)


def zeit(d): return np.arange(int(d * SR)) / SR

def band(x, lo, hi):
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))

def rausch(d, lo, hi):
    x = band(rng.standard_normal(int(d * SR)), lo, hi)
    return x / np.abs(x).max()

def rampe(t, *p): return np.interp(t, [a for a, _ in p], [b for _, b in p])

def tack():
    t = zeit(0.45)
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in
            [(210, .9, 22), (640, .8, 45), (1130, .7, 60), (2350, .45, 95), (3900, .25, 150)])
    return x / np.abs(x).max() + 0.5 * rausch(.45, 1500, 9000) * np.exp(-t * 260)

def wusch(d, runter=False):
    t = zeit(d); u = t / d
    a, b, c = rausch(d, 150, 600), rausch(d, 500, 2200), rausch(d, 1800, 7000)
    k = 1 - u if runter else u
    x = a * (1 - k) + b * np.sin(np.pi * np.clip(k, 0, 1)) + c * k ** 2 * .8
    return x * (k ** 1.6) * np.minimum(1, np.minimum(t, d - t) / .03)

def plopp(f):
    t = zeit(.22)
    return np.sin(2 * np.pi * np.cumsum(f * (1 + .6 * np.exp(-t * 60))) / SR) * np.exp(-t * 22)

def drehen(n, von, bis, tempo):
    """Rollen + Klicken der Achse; tempo(t) = Umdrehungen/s."""
    t = np.arange(n) / SR
    v = np.where((t >= von) & (t < bis), tempo(t), 0)
    x = (rausch(n / SR, 90, 420) * .9 + rausch(n / SR, 900, 2600) * .22) * np.clip(v / .5, 0, 1.5) * .5
    phase = np.cumsum(v) / SR * 26
    kt = zeit(.03); klick = np.sin(2 * np.pi * 1900 * kt) * np.exp(-kt * 260) + .6 * np.sin(2 * np.pi * 820 * kt) * np.exp(-kt * 170)
    for i in np.flatnonzero(np.diff(np.floor(phase)) > 0):
        m = min(len(klick), n - i); x[i:i + m] += klick[:m] * .3
    return x


def main(name):
    folge = json.loads((HIER / f'folgen/{name}.json').read_text('utf8'))
    M = folge['mitte']['dauer']; D = ANFANG + M + ENDE; n = int(round(D * SR)); e0 = ANFANG + M
    mix = np.zeros((n, 2))

    def dazu(x, t, g=1., pan=0.):
        i = int(t * SR); j = max(0, -i); i = max(0, i); m = min(len(x) - j, n - i)
        if m > 0:
            mix[i:i + m, 0] += x[j:j + m] * g * min(1, 1 - pan); mix[i:i + m, 1] += x[j:j + m] * g * min(1, 1 + pan)

    # Anfang und Ende: in jeder Folge identisch
    om = 110 / 360 / TACK
    dazu(drehen(n, 0, TACK, lambda t: np.full_like(t, om)), 0, .55)
    dazu(drehen(n, e0 + SCHUBS, D, lambda t: om + .75 * np.clip(1 - (t - e0 - SCHUBS) / 1.8, 0, 1) ** 3), 0, .55)
    dazu(tack(), TACK, 1.0)
    dazu(wusch(1.02), STURZ - .02, .6)
    dazu(wusch(.55), e0 - .55, .5); dazu(wusch(1.1, True), e0, .55)
    dazu(plopp(620), e0 + 1.45, .42, -.4); dazu(plopp(415), e0 + 1.7, .5, .4)
    dazu(rausch(.25, 300, 2500) * np.sin(np.pi * zeit(.25) / .25) ** 2, e0 + SCHUBS - .04, .5, .3)
    t = np.arange(n) / SR   # leise Zimmeruhr
    for k in np.concatenate([np.arange(.5, STURZ, .5), np.arange(e0 + 1.5, D, .5)]):
        kt = zeit(.04); dazu(np.sin(2 * np.pi * (2600 if k % 1 else 2200) * kt) * np.exp(-kt * 220), k, .05, .5)

    if folge['mitte'].get('szene') == 'niederlande':
        js = (HIER / 'js/feuerwerk.js').read_text('utf8')
        plan = json.loads(re.search(r'FEUERWERK = (\[.*\]);', js, re.S).group(1))
        for f in plan:
            t0 = ANFANG + f['t']; pan = f['x'] / 10
            if f.get('pfft'):
                p = zeit(.7); dazu(np.sin(2 * np.pi * np.cumsum(rampe(p, (0, 900), (.7, 2300))) / SR) * np.minimum(1, p * 8) * .5 + rausch(.7, 2000, 7000) * .3, t0 - .7, .22)
                p = zeit(.5); dazu(rausch(.5, 700, 3500) * np.exp(-p * 9), t0, .3)
                dazu(np.sin(2 * np.pi * np.cumsum(rampe(p, (0, 700), (.5, 140))) / SR) * np.exp(-p * 7), t0, .22)
                continue
            p = zeit(.45); dazu(rausch(.45, 1500, 6000) * rampe(p, (0, 0), (.35, 1), (.45, 0)), t0 - .45, .12, pan)
            p = zeit(1.3); bumm = np.sin(2 * np.pi * np.cumsum(45 + 70 * np.exp(-p * 14)) / SR) * np.exp(-p * 5) + rausch(1.3, 60, 900) * np.exp(-p * 7) * .9
            knis = rausch(1.3, 2500, 9000) * (rng.random(len(p)) > .9985).astype(float)
            knis = np.convolve(knis, np.exp(-np.arange(240) / 40), 'same') * np.exp(-((p - .75) / .3) ** 2)
            dazu(bumm, t0, .55, pan); dazu(knis, t0, .5, pan)
        # Stille mit ferner Kirchenglocke, dann Wunderkerzen
        g = zeit(3.2); glocke = sum(a * np.sin(2 * np.pi * 392 * r * g) * np.exp(-g * k) for r, a, k in [(.5, .5, 1), (1, .8, 1.5), (1.19, .4, 2), (1.5, .25, 2.4), (2, .5, 2.6), (2.67, .2, 4)]) * np.minimum(1, g * 300)
        aus = rampe(g, (0, 1), (2.2, 1), (3.0, 0), (3.2, 0))
        dazu(glocke * aus, ANFANG + 3.15, .17); dazu(glocke * rampe(g, (0, 1), (1.0, 1), (1.6, 0), (3.2, 0)), ANFANG + 4.6, .15)
        w = zeit(2.85); fn = rausch(2.85, 3000, 11000) * (.35 + .65 * (np.convolve((rng.random(len(w)) > .998).astype(float), np.exp(-np.arange(600) / 120), 'same').clip(0, 1)))
        dazu(fn * rampe(w, (0, 0), (.3, 1), (2.5, 1), (2.85, 0)), ANFANG + 3.35, .22)
    else:
        for i in range(1, len(folge['mitte'].get('fotos', []))):
            dazu(tack(), ANFANG + i * M / len(folge['mitte']['fotos']), .35)

    mix = np.tanh(mix / np.abs(mix).max() * 1.5) * .84
    with wave.open(str(HIER / f'build/{name}.wav'), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())


main(sys.argv[1])
