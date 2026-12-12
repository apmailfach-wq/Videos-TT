import numpy as np, wave, json, sys
SR = 44100; T = 24.0; N = int(SR * T)
rng = np.random.default_rng(7)
SFX = '/tmp/claude-0/s/764300373999/scratchpad/sfx2/'

def load(fn):
    w = wave.open(fn); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return a

def add(buf, sig, t0, gain=1.0, pan=0.0):
    """circular add (stereo buf [2,N])"""
    i0 = int(round(t0 * SR)) % N
    L = len(sig); idx = (np.arange(L) + i0) % N
    gl = gain * np.sqrt(0.5 * (1 - pan)); gr = gain * np.sqrt(0.5 * (1 + pan))
    np.add.at(buf[0], idx, sig * gl); np.add.at(buf[1], idx, sig * gr)

def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    # vectorised via lfilter-like loop in chunks (numpy only)
    from itertools import accumulate
    y = np.array(list(accumulate(x * (1 - a), lambda p, v: p * a + v)), dtype=np.float32)
    return y

def fft_filter(x, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); m = np.ones_like(f)
    if lo: m *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: m *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, len(x)).astype(np.float32)

# ---------------- piano ----------------
NOTE = {'C': -9, 'C#': -8, 'D': -7, 'D#': -6, 'E': -5, 'F': -4, 'F#': -3, 'G': -2, 'G#': -1, 'A': 0, 'A#': 1, 'B': 2}
def freq(n):
    name, octv = n[:-1], int(n[-1]); return 440 * 2 ** ((NOTE[name] + 12 * (octv - 4)) / 12)

def piano(n, dur, vel):
    f = freq(n); L = int(SR * (dur + 2.6)); t = np.arange(L) / SR
    sig = np.zeros(L, np.float32); B = 0.00035
    bright = 0.6 + 0.6 * vel
    for k in range(1, 10):
        fk = k * f * np.sqrt(1 + B * k * k)
        if fk > 16000: break
        amp = (1 / k ** 1.15) * (bright ** (k - 1) if k > 1 else 1) * (0.9 if k % 2 == 0 else 1)
        tau = 3.2 * (f / 220) ** -0.55 / k ** 0.6
        det = 1 + (rng.random() - 0.5) * 0.0006
        sig += amp * np.sin(2 * np.pi * fk * det * t + rng.random() * 6.28) * np.exp(-t / tau)
    att = np.minimum(1, t / 0.004)
    rel = np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.35))
    ham = fft_filter(rng.standard_normal(L).astype(np.float32) * np.exp(-t / 0.012), lo=800, hi=5000) * 0.05
    return ((sig * att * rel) + ham * vel) * vel * 0.22


beat = 0.75; bar = 3.0
chords = [['C3', 'G3', 'C4', 'E4', 'G4'], ['G2', 'D3', 'G3', 'B3', 'D4'], ['A2', 'E3', 'A3', 'C4', 'E4'], ['F2', 'C3', 'F3', 'A3', 'C4']] * 2
melody = [
    [(0, 'E5', 1.5), (1.5, 'D5', .5), (2, 'C5', 1), (3, 'G4', 1)],
    [(0, 'D5', 1.5), (1.5, 'E5', .5), (2, 'D5', 1), (3, 'B4', 1)],
    [(0, 'C5', 1), (1, 'E5', 1), (2, 'A5', 1.5), (3.5, 'G5', .5)],
    [(0, 'F5', 1.5), (1.5, 'E5', .5), (2, 'C5', 1), (3, 'A4', 1)],
    [(0, 'G5', 1.5), (1.5, 'E5', .5), (2, 'G5', 1), (3, 'C6', 1)],
    [(0, 'B5', 1.5), (1.5, 'A5', .5), (2, 'G5', 1), (3, 'D5', 1)],
    [(0, 'C6', 1), (1, 'B5', .5), (1.5, 'A5', .5), (2, 'E5', 1), (3, 'A5', 1)],
    [(0, 'A5', 1), (1, 'C6', 1), (2, 'G5', 1), (3, 'E5', .5), (3.5, 'D5', .5)],
]
SCALE = ['C', 'D', 'E', 'F', 'G', 'A', 'B']
def third_below(n):
    nm, o = n[:-1], int(n[-1]); i = SCALE.index(nm) - 2
    if i < 0: i += 7; o -= 1
    return SCALE[i] + str(o)
def bell(f, dur=2.2, g=1.0):
    L = int(SR * dur); t = np.arange(L) / SR
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (d)) for r, a, d in [(1, 1, 0.9), (2.0, 0.35, 0.5), (2.76, 0.25, 0.35), (5.4, 0.12, 0.15)])
    return (s * np.minimum(1, t / 0.002) * g).astype(np.float32)
def glock(f, g=1.0):
    L = int(SR * 1.6); t = np.arange(L) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.7) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.18) + 0.1 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / 0.08)
    return (s * np.minimum(1, t / 0.001) * g).astype(np.float32)
music = np.zeros((2, N), np.float32)
for b in range(8):
    t0 = b * bar; dyn = 0.42 + 0.58 * (b / 7) ** 1.3
    notes = chords[b]
    add(music, piano(notes[0], bar, 0.55 * dyn + 0.15), t0, 1.0, -0.3)
    if b >= 4: add(music, piano(notes[0][:-1] + str(int(notes[0][-1]) - 1), bar, 0.5 * dyn), t0, 0.8, -0.35)
    arp = [notes[1], notes[2], notes[3], notes[4], notes[3], notes[2], notes[3], notes[4]]
    for i, n in enumerate(arp):
        if b < 2 and i % 2: continue
        st = i * beat / 2; v = (0.32 + 0.1 * (i % 2 == 0)) * dyn
        add(music, piano(n, bar - st, v), t0 + st, 0.9, -0.1 + 0.05 * i / 8)
    for (bt, n, d) in melody[b]:
        v = (0.55 + 0.35 * dyn)
        add(music, piano(n, d * beat * 1.05, v), t0 + bt * beat, 1.0, 0.2)
        if b >= 2: add(music, glock(freq(n) * 2, 0.05 + 0.05 * dyn), t0 + bt * beat, 1.0, 0.35)
        if b >= 4: add(music, piano(third_below(n), d * beat, v * 0.6), t0 + bt * beat, 0.8, 0.25)
        if b >= 6: add(music, piano(n[:-1] + str(int(n[-1]) + 1), d * beat, v * 0.35), t0 + bt * beat, 0.7, 0.3)
    if b >= 6:
        for bt in (0, 2):
            for n in notes[2:]: add(music, piano(n, beat * 1.8, 0.33 * dyn), t0 + bt * beat, 0.8, 0)
    # sleigh bells on the beat from bar 5
    if b >= 4:
        for q in range(8):
            L = int(0.18 * SR); tt = np.arange(L) / SR
            jn = fft_filter(rng.standard_normal(L).astype(np.float32), lo=5000, hi=11000) * np.exp(-tt / 0.05) * (1 + 0.6 * np.sin(2 * np.pi * 38 * tt))
            add(music, jn, t0 + q * beat / 2, (0.05 if q % 2 == 0 else 0.03) * dyn, 0.4 * (1 if q % 2 else -1))
def strings(n, dur, g):
    f = freq(n); L = int(SR * (dur + 1.2)); t = np.arange(L) / SR
    s = np.zeros(L, np.float32)
    for det in (-0.004, 0.0, 0.0045):
        vib = 1 + 0.003 * np.sin(2 * np.pi * 5.2 * t + rng.random() * 6)
        ph = 2 * np.pi * f * (1 + det) * np.cumsum(vib) / SR
        for k in range(1, 9): s += np.sin(k * ph) / k * (0.75 ** (k - 1))
    env = np.minimum(1, t / 0.7) * np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.45))
    return s * env * g * 0.03
for b in range(2, 8):
    t0 = b * bar; g = (0.35 + 0.65 * (b - 2) / 5) ** 1.2
    notes = chords[b]
    for n in notes[2:5]:
        add(music, strings(n[:-1] + str(int(n[-1]) + 1), bar, g), t0, 1.0, rng.uniform(-0.5, 0.5))
    add(music, strings(notes[1], bar, g * 0.8), t0, 1.0, -0.2)
# guitar (Karplus-Strong strums) for the street musician
def ks(f, dur, bright=0.5):
    L = int(SR * dur); P = int(SR / f); buf = (rng.random(P) * 2 - 1).astype(np.float32)
    buf = np.convolve(buf, [0.5, 0.5], 'same') if bright < 0.6 else buf
    out = np.zeros(L, np.float32); i = 0
    while i < L:
        n = min(P, L - i); out[i:i + n] = buf[:n]
        buf = 0.996 * 0.5 * (buf + np.roll(buf, -1)); i += n
    return out
def strum(names, g, down=True, dur=1.4):
    sig = np.zeros(int(SR * (dur + 0.2)), np.float32)
    seq = names if down else names[::-1]
    for i, n in enumerate(seq):
        s = ks(freq(n), dur); o = int(i * 0.012 * SR); sig[o:o + len(s)] += s[:len(sig) - o]
    return sig * g
GCH = {'C': ['C3', 'G3', 'C4', 'E4', 'G4'], 'G': ['G2', 'D3', 'G3', 'B3', 'D4'], 'Am': ['A2', 'E3', 'A3', 'C4', 'E4'], 'F': ['F2', 'C3', 'F3', 'A3', 'C4']}
gtr = np.zeros((2, N), np.float32)
for t in np.arange(-0.1, 0.62, 2 / 3):   # slow, sad strums before the scarf (wraps into the end)
    add(gtr, strum(GCH['Am'], 0.10), t, 1.0, 0.25)
for i, t in enumerate(np.arange(1.45, 2.2, 0.25)):  # happy fast strums after lighting up
    add(gtr, strum(GCH['C' if i < 2 else 'G'], 0.12, i % 2 == 0, 0.6), t, 1.0, 0.25)
music += gtr
# reverb (circular convolution)
def make_ir(sec=2.4):
    L = int(SR * sec); t = np.arange(L) / SR
    irs = []
    for ch in range(2):
        n = rng.standard_normal(L).astype(np.float32) * np.exp(-t / 0.55)
        n = fft_filter(n, lo=150, hi=6000); n[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
        irs.append(n / np.sqrt((n ** 2).sum()))
    return irs
IR = make_ir()
def reverb(x, wet):
    out = np.zeros_like(x)
    for c in range(2):
        h = np.zeros(N, np.float32); h[:len(IR[c])] = IR[c]
        out[c] = np.fft.irfft(np.fft.rfft(x[c]) * np.fft.rfft(h), N)
    return x * (1 - wet * 0.4) + out * wet * 3.0
music = reverb(music, 0.5)

# ---------------- winter ambience (ElevenLabs wind + market, granular, circular) ----------------
def gran(files, grain=0.7, hop=3, seed=1):
    out = np.zeros((2, N), np.float32); srcs = [load(SFX + f) for f in files]
    srcs = [s / np.sqrt((s ** 2).mean() + 1e-9) for s in srcs]
    G = int(grain * SR); win = np.hanning(G).astype(np.float32)
    for ch in range(2):
        pos = 0
        while pos < N:
            s = srcs[rng.integers(len(srcs))]
            if len(s) <= G: g = np.resize(s, G) * win
            else: st = rng.integers(0, len(s) - G); g = s[st:st + G] * win
            np.add.at(out[ch], (np.arange(G) + pos) % N, g); pos += G // hop
    return out / np.sqrt((out ** 2).mean())
wind = gran(['wind1.wav', 'wind3.wav'], 0.8)
wind = np.stack([fft_filter(wind[c], hi=2500) for c in range(2)])
lfo = 0.75 + 0.25 * np.sin(2 * np.pi * np.arange(N) / N * 3)
wind *= lfo
mkt = gran(['mkt1.wav', 'mkt2.wav'], 0.9)
bed = fft_filter(rng.standard_normal((2, N)).astype(np.float32).reshape(-1), lo=150, hi=1200).reshape(2, N)
amb = wind / np.sqrt((wind ** 2).mean()) * 0.035 + mkt * 0.02 + bed / np.sqrt((bed ** 2).mean()) * 0.008

# ---------------- SFX ----------------
fx = np.zeros((2, N), np.float32)
def grains_from(fn, n=6, L=0.28):
    s = load(SFX + fn); env = np.convolve(np.abs(s), np.ones(800) / 800, 'same'); out = []
    for _ in range(n):
        p = int(np.argmax(env)); a = max(0, p - int(0.06 * SR)); g = s[a:a + int(L * SR)].copy()
        if len(g) < int(L * SR) * 0.8: break
        g *= np.minimum(1, (len(g) - np.arange(len(g))) / (0.05 * SR)); out.append(g / (np.abs(g).max() + 1e-9))
        env[max(0, p - int(0.3 * SR)):p + int(0.3 * SR)] = 0
    return out
SNOW = grains_from('step1.wav') + grains_from('step4.wav') + grains_from('step3.wav')
print('snow grains', len(SNOW))
steps = json.load(open(sys.argv[1])); last = {}
for (t, name, run) in steps:
    if name in last and t - last[name] < 0.12: continue
    last[name] = t
    g = SNOW[rng.integers(len(SNOW))]
    add(fx, g, t, 0.07 if name in ('boy', 'kid') else 0.09, rng.uniform(-0.3, 0.3))
# baby crying (ElevenLabs), fades when the mother lights up
baby = load(SFX + 'baby1.wav')[:int(2.7 * SR)]
baby = baby / np.abs(baby).max()
e = np.ones(len(baby), np.float32); e[:int(0.3 * SR)] = np.linspace(0, 1, int(0.3 * SR)); e[-int(0.5 * SR):] = np.linspace(1, 0, int(0.5 * SR))
add(fx, baby * e, 2.45, 0.16, 0.3)
# light-up bells
for t, ns in [(1.1, ['C6', 'G6']), (5.05, ['E6', 'A6']), (8.6, ['D6', 'G6']), (10.75, ['C6', 'E6']), (13.7, ['G6', 'C7']), (15.8, ['A6', 'E7']), (20.2, ['C7', 'G7'])]:
    for i, n in enumerate(ns): add(fx, bell(freq(n)), t + i * 0.06, 0.09, 0.3 - 0.6 * i)
    L = int(0.8 * SR); tt = np.arange(L) / SR
    add(fx, fft_filter(rng.standard_normal(L).astype(np.float32), lo=6000, hi=12000) * np.exp(-tt / 0.25) * np.minimum(1, tt / 0.05), t, 0.035, 0)
# "!" blips
for t in (7.05, 9.95, 13.25, 19.0):
    L = int(0.14 * SR); tt = np.arange(L) / SR; fr = 700 + 900 * tt / 0.14
    add(fx, np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt / 0.05), t, 0.05, 0)
def thud(f=120, d=0.07, g=1.0):
    L = int(0.35 * SR); tt = np.arange(L) / SR
    return ((np.sin(2 * np.pi * f * tt) * 0.6 + fft_filter(rng.standard_normal(L).astype(np.float32), lo=150, hi=2200) * 0.5) * np.exp(-tt / d) * g).astype(np.float32)
add(fx, thud(70, 0.1), 7.28, 0.22, 0.1)            # old man falls in the snow
add(fx, SNOW[0], 7.28, 0.12, 0.1)
add(fx, thud(200, 0.04), 7.45, 0.06, -0.2)          # hat lands
add(fx, thud(150, 0.05), 10.05, 0.14, 0.1)          # box caught
add(fx, thud(150, 0.05), 10.72, 0.12, 0.1)          # box back on stack
for i in range(4): add(fx, thud(140, 0.05), 12.42 + i * 0.03, 0.08, 0)
# slip whoosh
L = int(0.3 * SR); tt = np.arange(L) / SR
add(fx, fft_filter(rng.standard_normal(L).astype(np.float32), lo=1500, hi=5000) * np.sin(np.pi * tt / 0.3), 7.0, 0.05, 0)
# coin clink
for i, t in enumerate((3.7, 3.76)): add(fx, bell(3200 + 400 * i, 0.4), t, 0.04, 0.1)
# knitting clicks
for t in np.arange(14.0, 15.4, 0.42): add(fx, bell(4200, 0.05), t, 0.03, 0.2)
for t in np.arange(16.2, 17.3, 0.1): add(fx, bell(4200 + 300 * rng.random(), 0.05), t, 0.03, 0.2)
# magic star twinkles
for t in (12.75, 13.62, 15.62): add(fx, glock(freq('E7'), 0.5) + glock(freq('B7'), 0.3), t, 0.06, 0)

# ---------------- mix ----------------
music *= 0.9 / np.abs(music).max()
mix = music * 0.62 + amb + fx
mix = np.tanh(mix * 1.15) / np.tanh(1.15)
mix *= 0.89 / np.abs(mix).max()
out = (mix.T * 32767).astype(np.int16)
w = wave.open(sys.argv[2], 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok', mix.shape, float(np.abs(mix).max()))
