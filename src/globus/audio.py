"""Tonspur: immer dasselbe Drehgeräusch und dasselbe "Tack!", dazu der Ton der Szene.  python3 audio.py <folge>"""
import json, re, subprocess, sys, wave
from pathlib import Path
import numpy as np

HIER = Path(__file__).parent
SR = 48000
TACK = 1.3   # Zeiten kommen aus build/<folge>.plan.json (js/zeitplan.js)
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


def szene_ton(s, dazu):
    art, t0, D, mk = s['mitte'].get('szene'), s['start'], s['dauer'], s['marken']
    if art == 'niederlande':
        js = (HIER / 'js/feuerwerk.js').read_text('utf8')
        plan = json.loads(re.search(r'FEUERWERK = (\[.*\]);', js, re.S).group(1))
        for f in plan:
            t0 = s['start'] + f['t']; pan = f['x'] / 10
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
        dazu(glocke * aus, s['start'] + 3.15, .17); dazu(glocke * rampe(g, (0, 1), (1.0, 1), (1.6, 0), (3.2, 0)), s['start'] + 4.6, .15)
        w = zeit(2.85); fn = rausch(2.85, 3000, 11000) * (.35 + .65 * (np.convolve((rng.random(len(w)) > .998).astype(float), np.exp(-np.arange(600) / 120), 'same').clip(0, 1)))
        dazu(fn * rampe(w, (0, 0), (.3, 1), (2.5, 1), (2.85, 0)), s['start'] + 3.35, .22)
    elif art == 'kuba':
        un = mk[4]; t = zeit(un); wellen = rausch(un, 120, 900) * (.55 + .45 * np.sin(2 * np.pi * t / 3.4)) * rampe(t, (0, 0), (.4, 1), (un - .3, 1), (un, 0))
        dazu(wellen, t0, .16)
        p = zeit(2.2)
        for a, pan in ((mk[1] + .4, -.4), (mk[1] + 1.5, .4)): dazu((np.sin(2 * np.pi * 42 * p) + rausch(2.2, 40, 220)) * np.exp(-p * 2.4) * np.minimum(1, p * 20), t0 + a, .22, pan)
        d = D - un + .2; t = zeit(d); dazu(rausch(d, 250, 1100) * (.7 + .3 * np.convolve(rng.standard_normal(len(t)), np.ones(4000) / 63, 'same').clip(-1, 1)) * rampe(t, (0, 0), (.3, 1), (d - .5, 1), (d, 0)), t0 + un - .1, .1)
    elif art == 'finnland':
        kn = mk[1] + 2.85; d = mk[2]; t = zeit(d); dazu(rausch(d, 250, 800) * (.6 + .4 * np.sin(t * 1.6)) * rampe(t, (0, 0), (.4, 1), (d - .3, 1), (d, 0)), t0, .12)
        f = min(2.4, kn); t = zeit(f); dazu(rausch(f, 90, 1300) * (t / f) ** 2.2, t0 + kn - f, .3)
        p = zeit(1.6); dazu((np.sin(2 * np.pi * np.cumsum(40 + 60 * np.exp(-p * 12)) / SR) + rausch(1.6, 50, 700)) * np.exp(-p * 4), t0 + kn, .4)
        r = zeit(.85); dazu((np.sin(2 * np.pi * 1180 * r) + .7 * np.sin(2 * np.pi * 1490 * r) + .3 * np.sin(2 * np.pi * 2960 * r)) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 22 * r))) * rampe(r, (0, 1), (.7, .8), (.85, 0)), t0 + mk[2], .12)
        dazu(tack()[::1], t0 + mk[2] + .95, .3)
        for i in range(int((D - mk[3]) / .16)): dazu(tack()[:4000], t0 + mk[3] + i * .16, .07 + .05 * (i % 2))
    elif art == 'deutschland':
        for i in range(13):
            p = zeit(.35); dazu((np.sin(2 * np.pi * (2300 + i * 70) * p) + .6 * np.sin(2 * np.pi * (3650 + i * 90) * p)) * np.exp(-p * 16), t0 + mk[1] + .5 + i * .12, .1, .2)
        dazu(plopp(740), t0 + mk[1] + 1.8, .3)
        p = zeit(.7); dazu(rausch(.7, 500, 3000) * np.sin(p / .7 * np.pi) ** 2, t0 + mk[2] + .8, .16); dazu(tack(), t0 + mk[2] + 1.25, .35)
        p = zeit(1.3); dazu(sum(a * np.sin(2 * np.pi * f * p) * np.exp(-p * k) for f, a, k in [(520, 1, 5), (1240, .7, 6), (2210, .5, 8), (3380, .3, 11)]) * np.minimum(1, p * 900), t0 + mk[3] + .9, .22)
    else:
        for i in range(1, len(s['mitte'].get('fotos', []))):
            dazu(tack(), s['start'] + (mk[f['satz']] + f.get('nach', 0) if isinstance(f := s['mitte']['fotos'][i], dict) and 'satz' in f else i * D / len(s['mitte']['fotos'])), .22)


def main(name):
    folge = json.loads((HIER / f'folgen/{name}.json').read_text('utf8'))
    P = json.loads((HIER / f'build/{name}.plan.json').read_text('utf8'))
    D, e0, SCHUBS, ST = P['D'], P['e0'], P['schubs'], P['stationen']; n = int(round(D * SR))
    mix = np.zeros((n, 2))

    def dazu(x, t, g=1., pan=0.):
        i = int(t * SR); j = max(0, -i); i = max(0, i); m = min(len(x) - j, n - i)
        if m > 0:
            mix[i:i + m, 0] += x[j:j + m] * g * min(1, 1 - pan); mix[i:i + m, 1] += x[j:j + m] * g * min(1, 1 + pan)

    # Anfang und Ende: in jeder Folge identisch
    om = 110 / 360 / TACK
    dazu(drehen(n, 0, TACK, lambda t: np.full_like(t, om)), 0, .55)
    dazu(drehen(n, e0 + SCHUBS, D, lambda t: om + .75 * np.clip(1 - (t - e0 - SCHUBS) / 1.8, 0, 1) ** 3), 0, .55)
    for i, s in enumerate(ST):
        dazu(tack(), s['tack'], 1.0); dazu(wusch(1.02), s['tack'] + .68, .6)
        dazu(wusch(.55), s['ende'] - .55, .5); dazu(wusch(1.0, True), s['ende'], .5)
        if i:
            z = s['tack']; dazu(drehen(n, z - 1, z, lambda t: .3 + .9 * np.clip(t - z + 1, 0, 1)), 0, .6)
    dazu(plopp(620), e0 + P['ja'], .42, -.4); dazu(plopp(415), e0 + P['nein'], .5, .4)
    dazu(rausch(.25, 300, 2500) * np.sin(np.pi * zeit(.25) / .25) ** 2, e0 + SCHUBS - .04, .5, .3)
    t = np.arange(n) / SR   # leise Zimmeruhr
    for k in np.concatenate([np.arange(.5, 2, .5), np.arange(e0 + 1.5, D, .5)]):
        kt = zeit(.04); dazu(np.sin(2 * np.pi * (2600 if k % 1 else 2200) * kt) * np.exp(-kt * 220), k, .05, .5)

    for s in ST:
        szene_ton(s, dazu)

    if P['clips']:   # Sprecher; Geräusche werden darunter leiser
        datei = HIER / folge['sprecher']['datei']
        roh = subprocess.run(['ffmpeg', '-v', 'error', '-i', datei, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], check=True, capture_output=True).stdout
        roh = np.frombuffer(roh, '<f4'); st = np.zeros(n); hoch = np.zeros(n)
        for c in P['clips']:
            x = roh[int(c['von'] * SR):int(c['bis'] * SR)].copy(); r = SR // 100; x[:r] *= np.linspace(0, 1, r); x[-r:] *= np.linspace(1, 0, r)
            i = int(c['bei'] * SR); x = x[:n - i]; st[i:i + len(x)] += x; hoch[i:i + len(x)] = 1
        k = SR // 8; hoch = np.convolve(hoch, np.ones(k) / k, 'same')
        mix = mix / np.abs(mix).max() * .8 * (1 - .45 * hoch)[:, None] + (st / np.abs(st).max() * .95)[:, None]

    mix = np.tanh(mix / np.abs(mix).max() * 1.5) * .84
    with wave.open(str(HIER / f'build/{name}.wav'), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())


main(sys.argv[1])
