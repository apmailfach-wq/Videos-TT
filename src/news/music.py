"""Original "News für dich" track, fully synthesised: melodic slap house, A minor, 121 bpm.
usage: python3 music.py <out.wav> <section:bars> ...   sections: calm build drop gap break end
"""
import os, sys, subprocess
from functools import lru_cache
import numpy as np
SR, BPM = 44100, float(os.environ.get('NEWS_BPM', 121))        # small changes fit the bars to an episode
S = 60 / BPM / 4                                   # one sixteenth
rng = np.random.default_rng(7)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
ax = lambda d: np.arange(int(d * SR)) / SR
def filt(x, lo=0, hi=20000):                       # zero-phase band filter with soft edges
    n = x.shape[-1]; f = np.fft.rfftfreq(n, 1 / SR); g = 1 / (1 + (f / hi) ** 6)
    if lo: g = g * (1 - 1 / (1 + (f / lo) ** 4))
    return np.fft.irfft(np.fft.rfft(x) * g, n)
def pan(x, p=0): return np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)]) * 1.2

@lru_cache(None)
def pluck(m):                                      # glassy bell pluck
    x = ax(.9); f = hz(m)
    y = sum(a * np.sin(2 * np.pi * f * k * x + p) * np.exp(-d * x) for k, a, d, p in [(1, 1, 5, 0), (2, .45, 8, .4), (3, .28, 12, 1), (4.01, .22, 18, 0), (7.02, .10, 30, 0)])
    return pan(y * np.minimum(1, x / .002), 0)
FORM = {'a': (800, 1200, 2700), 'o': (480, 880, 2500), 'e': (480, 1850, 2600)}
@lru_cache(None)
def vox(m, v, d):                                  # sung vowel chop: harmonics shaped by formants
    x = ax(d); out = np.zeros((2, len(x)))
    for det, p in ((-.09, -.7), (0, 0), (.09, .7)):
        f = hz(m + det) * 2 ** (-(1.6 * np.exp(-38 * x) + .12 * np.sin(2 * np.pi * 5.6 * x) * np.minimum(1, x / .25)) / 12)
        ph = 2 * np.pi * np.cumsum(f) / SR; y = 0
        for k in range(1, int(5200 / hz(m)) + 1):
            fr = k * hz(m); g = sum(a / (1 + ((fr - c) / w) ** 2) for c, a, w in zip(FORM[v], (1, .6, .22), (130, 170, 260))) + .12 / k
            y = y + g * np.sin(k * ph + k * k * .3)
        out += pan(y, p)
    e = np.minimum(1, x / .012) * np.minimum(1, (d - x) / .06).clip(0) * np.exp(-1.2 * x)
    return out * e * .5
@lru_cache(None)
def bass(m, d):                                    # bouncy slap bass
    x = ax(d); f = hz(m); y = np.sin(2 * np.pi * f * x) * 1.0
    cut = 180 + 2300 * np.exp(-22 * x)
    for k in range(2, 26): y = y + np.sin(2 * np.pi * f * k * x) / k ** .8 * np.exp(-(k * f / cut) ** 2)
    return pan(np.tanh(1.5 * y * np.minimum(1, x / .003) * np.minimum(1, (d - x) / .02).clip(0)), 0)
@lru_cache(None)
def saw(m, d, cut, stab):                          # wide supersaw
    x = ax(d); out = np.zeros((2, len(x))); f = hz(m)
    for i, det in enumerate((-.14, -.07, 0, .07, .14)):
        fd = hz(m + det); y = sum(np.sin(2 * np.pi * fd * k * x + (i * 1.7 + k * i)) / k * np.exp(-(k * f / cut) ** 2) for k in range(1, max(2, int(2 * cut / f))))
        out += pan(y, (i - 2) * .45)
    e = np.minimum(1, x / .006) * np.exp(-9 * x) if stab else np.minimum(1, np.minimum(x / .35, (d - x) / .35)).clip(0)
    return out * e * .3
def noise(d, dec, lo, hi, p=0): x = ax(d); return pan(filt(rng.standard_normal(len(x)), lo, hi) * np.exp(-dec * x), p)
x = ax(.36); KICK = pan(np.tanh(1.7 * np.sin(2 * np.pi * (47 * x + 150 / 34 * (1 - np.exp(-34 * x)))) * np.exp(-7.5 * x)) + .25 * np.exp(-400 * x) * rng.standard_normal(len(x)), 0)
x = ax(.3); CLAP = pan(filt(rng.standard_normal(len(x)), 900, 7500) * (sum(np.where(x >= o, np.exp(-160 * (x - o).clip(0)), 0) for o in (0, .011, .022)) * .6 + np.where(x > .028, np.exp(-20 * (x - .028).clip(0)), 0)), 0)
HAT, OPEN = noise(.06, 75, 7000, 15000, .3), noise(.22, 17, 6500, 14000, -.1)
SHK = [noise(.07, 45, 5000, 11000, -.4), noise(.07, 60, 5000, 11000, .4)]
x = ax(.12); RIM = pan(np.sin(2 * np.pi * 1700 * x) * np.exp(-60 * x) + .6 * np.sin(2 * np.pi * 820 * x) * np.exp(-45 * x), .5)
CRASH = noise(2.6, 1.7, 3500, 13000)

CH = [(45, 57, 60, 64), (41, 53, 57, 60, 64), (48, 55, 60, 64), (43, 55, 59, 62)]     # Am Fmaj7 C G
# hook: (step, note, vowel, length in steps); two 4-bar phrases, question and answer
A = [(0, 76, 'a', 3), (3, 76, 'a', 3), (6, 74, 'o', 2), (8, 72, 'a', 3), (11, 74, 'o', 3), (14, 76, 'e', 2)]
B = [(0, 72, 'a', 3), (3, 69, 'o', 3), (6, 72, 'a', 5), (12, 69, 'o', 2), (14, 72, 'a', 2)]
C = [(0, 76, 'a', 3), (3, 76, 'a', 3), (6, 79, 'e', 2), (8, 76, 'a', 3), (11, 74, 'o', 3), (14, 72, 'a', 2)]
HOOK = [A, B, C, [(0, 74, 'o', 3), (3, 71, 'a', 3), (6, 74, 'o', 5), (12, 71, 'a', 2), (14, 74, 'e', 2)],
        A, B, C, [(0, 74, 'o', 3), (3, 76, 'e', 3), (6, 79, 'a', 4), (10, 81, 'a', 6)]]

def render(plan):
    bars = sum(n for _, n in plan); N = int((bars * 16 * S + 3) * SR)
    bus = {k: np.zeros((2, N)) for k in ('drum', 'bass', 'lead', 'chord', 'fx')}
    kicks = []
    def put(b, t, y, g):
        i = int(t * SR); y = y[:, :N - i]; bus[b][:, i:i + y.shape[1]] += g * y
    def kick(t, g=.95): put('drum', t, KICK, g); kicks.append(t)
    def riser(t0, d, g):
        x = ax(d); u = x / d; n = rng.standard_normal(len(x))
        y = filt(n, 500, 2500) * (1 - u) + filt(n, 3000, 11000) * u + .35 * np.sin(2 * np.pi * np.cumsum(220 * 4 ** u) / SR)
        put('fx', t0, pan(y * u ** 2.2, 0), g)
    bar = 0; drops = 0
    for kind, n in plan:
        for i in range(n):
            t = bar * 16 * S; at = lambda s: t + s * S + (.012 if s % 2 else 0)   # light swing
            ch = CH[(i if kind != 'calm' else bar) % 4]; hook = HOOK[i % 8]; last = i == n - 1
            if kind == 'calm':                      # dark and restrained for the serious news
                for m in ch[1:]: put('chord', t, saw(m, 16 * S + .3, 650, False), .17)
                put('bass', t, pan(np.sin(2 * np.pi * hz(ch[0] - 12 if ch[0] > 43 else ch[0]) * ax(16 * S)) * np.sin(np.pi * ax(16 * S) / (16 * S)), 0), .22)
                for s, m, *_ in (hook[0], hook[2], hook[3]) if i % 2 == 0 else (hook[0], hook[2]): put('lead', at(s), pluck(m - 12), .17)
                if i >= 4:
                    for s in (0, 8): put('drum', at(s), KICK, .32)
                    for s in range(2, 16, 4): put('drum', at(s), HAT, .10)
            if kind == 'build':
                for m in ch[1:]: put('chord', t, saw(m, 16 * S + .1, 900 + 900 * i, False), .15 + .02 * i)
                for s, m, v, l in hook: put('lead', at(s), pluck(m), .34)
                for s in range(0, 16, 2 if last else 4):
                    if not (last and s >= 12): put('drum', at(s), CLAP, .15 + .02 * s)
                if last:
                    for s in range(8, 12): put('drum', at(s), CLAP, .22)
            if kind == 'drop':
                if i == 0: put('fx', t, CRASH, .30); drops += 1
                elif i % 8 == 0: put('fx', t, CRASH, .2)
                for s in (0, 4, 8, 12):
                    if not (i % 8 == 7 and s == 12): kick(at(s))
                for s in (4, 12): put('drum', at(s), CLAP, .8)
                for s in (2, 6, 10, 14): put('drum', at(s), OPEN, .62)
                for s in range(16): put('drum', at(s), SHK[s % 2], .34 if s % 4 else .18)
                for s in (3, 6, 11) if i % 2 == 0 else (3, 6, 10, 13): put('drum', at(s), RIM, .2)
                r = ch[0] - 12 if ch[0] >= 43 else ch[0]; r = r + 12 if r < 33 else r
                for s, o, l in ((2, 0, 1.7), (3.5, 0, .5), (6, 0, 1.7), (7, 12, .9), (10, 0, 1.7), (11, 7, .9), (14, 0, 1), (15, 12, .9)): put('bass', t + s * S, bass(r + o, l * S), .42)
                for s in (0, 3, 6, 10, 13):
                    for m in ch[1:]: put('chord', at(s), saw(m + 12, .5, 4200, True), .40)
                for m in ch[1:]: put('chord', t, saw(m, 16 * S + .1, 1100, False), .22)
                for s, m, v, l in hook: put('lead', at(s), vox(m, v, l * S * .95), .46); put('lead', at(s), pluck(m + 12), .22); put('lead', at(s), pluck(m), .22)
                if i % 8 == 7 or last:
                    for s in (12, 13, 14, 15): put('drum', at(s), CLAP, .18 + .06 * (s - 12))
            if kind == 'break':                     # story moment: chords, hook on the bell, no drums
                for m in ch[1:]: put('chord', t, saw(m, 16 * S + .3, 1000, False), .18)
                for s, m, v, l in hook: put('lead', at(s), pluck(m), .40)
                for s in (4, 12): put('drum', at(s), RIM, .12)
                for s in range(2, 16, 4): put('drum', at(s), HAT, .12)
            if kind == 'gap':                       # everything stops, then the drop
                put('lead', t, pluck(76), .4); put('drum', at(14), CLAP, .3); put('drum', at(15), CLAP, .4)
            if kind == 'end':
                put('fx', t, CRASH, .25); kick(t); put('bass', t, bass(33, .9), .5)
                for m in CH[0][1:]: put('chord', t, saw(m + 12, 1.4, 2600, True), .5)
                put('lead', t, vox(81, 'a', .8), .4); put('lead', t, pluck(81), .4)
            bar += 1
        if kind in ('calm', 'build', 'break'): riser((bar - 2) * 16 * S, 32 * S - .05, .13)
    tt = np.arange(N) / SR; pump = np.ones(N)
    for k in kicks:
        a, b = int(k * SR), min(N, int((k + 4 * S) * SR)); u = ((tt[a:b] - k) / (4 * S)).clip(0); pump[a:b] = np.minimum(1, .12 + 1.15 * u ** .8)
    def reverb(y, d, lo=250):
        x = ax(d); ir = np.stack([filt(rng.standard_normal(len(x)), lo, 6500) * np.exp(-6 / d * x) for _ in 'lr']); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
        L = N + len(x); return np.fft.irfft(np.fft.rfft(y, L) * np.fft.rfft(ir, L), L)[:, :N]
    def delay(y, d, fb=.42):
        o = np.zeros_like(y); src = y
        for k in range(1, 5):
            i = int(d * k * SR); w = np.zeros_like(y); w[:, i:] = src[:, :-i]; o += (w if k % 2 else w[::-1]) * fb ** k * np.array([[1.3], [.6]] if k % 2 else [[.6], [1.3]])
        return filt(o, 400, 5000)
    lead = bus['lead']; lead = lead + .6 * delay(lead, 3 * S) ; lead = lead + .30 * reverb(lead, 1.8)
    chord = filt(bus['chord'], 160); chord = chord + .3 * reverb(chord, 2.2)
    mix = bus['drum'] + .10 * reverb(bus['drum'], .9, 500) + bus['bass'] * pump + chord * pump * .9 + lead * (.35 + .65 * pump) * .95 + bus['fx'] * (.5 + .5 * pump)
    mix = mix + 1.1 * filt(mix, 1800)                # air
    if '-v' in sys.argv:
        i0 = next(sum(n for _, n in plan[:j]) for j, (k, _) in enumerate(plan) if k == 'drop'); a, b = int(i0 * 16 * S * SR), int((i0 + 8) * 16 * S * SR)
        db = lambda y: round(20 * np.log10(np.sqrt((y[:, a:b] ** 2).mean()) + 1e-9), 1)
        print({'drum': db(bus['drum']), 'bass': db(bus['bass'] * pump), 'chord': db(chord * pump * .9), 'lead': db(lead * (.35 + .65 * pump) * .95), 'mix': db(mix), 'peak': round(float(np.abs(mix[:, a:b]).max()), 2)})
        print({f'{l}-{h}': db(filt(mix, l, h)) for l, h in ((30, 120), (120, 400), (400, 1500), (1500, 5000), (5000, 16000))})
    mix = filt(mix, 28); mix = np.tanh(mix * .6)
    return mix / np.abs(mix).max() * .89
if __name__ == "__main__":
    plan = [(a.split(':')[0], int(a.split(':')[1])) for a in sys.argv[2:] if ':' in a]
    y = render(plan).T.astype(np.float32); f = int(.8 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", sys.argv[1]], input=y.tobytes(), check=True)
