import numpy as np, wave, json, sys
SR = 44100; T = 24.0; N = int(SR * T)
rng = np.random.default_rng(7)
SFX = '/tmp/claude-0/s/764300373999/scratchpad/sfx/'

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
chords = [('A', ['A2', 'E3', 'A3', 'C4', 'E4']), ('F', ['F2', 'C3', 'F3', 'A3', 'C4']), ('C', ['C3', 'G3', 'C4', 'E4', 'G4']), ('G', ['G2', 'D3', 'G3', 'B3', 'D4']),
          ('A', ['A2', 'E3', 'A3', 'C4', 'E4']), ('F', ['F2', 'C3', 'F3', 'A3', 'C4']), ('C', ['C3', 'G3', 'C4', 'E4', 'G4']), ('G', ['G2', 'D3', 'G3', 'B3', 'D4'])]
melody = [
    [(0, 'E5', 1.5), (1.5, 'D5', .5), (2, 'C5', 1), (3, 'B4', 1)],
    [(0, 'A4', 1.5), (1.5, 'C5', .5), (2, 'F5', 1.5), (3.5, 'E5', .5)],
    [(0, 'E5', 1), (1, 'G5', 1), (2, 'E5', 1), (3, 'D5', 1)],
    [(0, 'D5', 1.5), (1.5, 'B4', .5), (2, 'D5', 1), (3, 'G5', 1)],
    [(0, 'A5', 1.5), (1.5, 'G5', .5), (2, 'E5', 1), (3, 'C6', 1)],
    [(0, 'A5', 1), (1, 'C6', 1), (2, 'F5', 1), (3, 'A5', 1)],
    [(0, 'G5', 1.5), (1.5, 'E5', .5), (2, 'G5', 1), (3, 'C6', 1)],
    [(0, 'B5', 1), (1, 'D6', 1), (2, 'B5', .5), (2.5, 'A5', .5), (3, 'G5', .5), (3.5, 'B5', .5)],
]
SCALE = ['C', 'D', 'E', 'F', 'G', 'A', 'B']
def third_below(n):
    nm, o = n[:-1], int(n[-1]); i = SCALE.index(nm) - 2
    if i < 0: i += 7; o -= 1
    return SCALE[i] + str(o)

music = np.zeros((2, N), np.float32)
for b in range(8):
    t0 = b * bar; dyn = 0.42 + 0.58 * (b / 7) ** 1.3
    root, notes = chords[b]
    # bass
    add(music, piano(notes[0], bar, 0.55 * dyn + 0.15), t0, 1.0, -0.3)
    if b >= 4: add(music, piano(notes[0][:-1] + str(int(notes[0][-1]) - 1), bar, 0.5 * dyn), t0, 0.8, -0.35)
    # arpeggio (8ths), pedal to end of bar
    arp = [notes[1], notes[2], notes[3], notes[4], notes[3], notes[2], notes[3], notes[4]]
    for i, n in enumerate(arp):
        if b < 2 and i % 2: continue
        st = i * beat / 2; v = (0.32 + 0.1 * (i % 2 == 0)) * dyn
        add(music, piano(n, bar - st, v), t0 + st, 0.9, -0.1 + 0.05 * i / 8)
    # melody
    for (bt, n, d) in melody[b]:
        v = (0.55 + 0.35 * dyn)
        add(music, piano(n, d * beat * 1.05, v), t0 + bt * beat, 1.0, 0.2)
        if b >= 4: add(music, piano(third_below(n), d * beat, v * 0.6), t0 + bt * beat, 0.8, 0.25)
        if b >= 6: add(music, piano(n[:-1] + str(int(n[-1]) + 1), d * beat, v * 0.35), t0 + bt * beat, 0.7, 0.3)
    # chord stabs on beats 1 & 3 in the climax
    if b >= 6:
        for bt in (0, 2):
            for n in notes[2:]: add(music, piano(n, beat * 1.8, 0.33 * dyn), t0 + bt * beat, 0.8, 0)

# warm string pad (bars 3-8, swelling)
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
    root, notes = chords[b]
    for n in notes[2:5]:
        up = n[:-1] + str(int(n[-1]) + 1)
        add(music, strings(up, bar, g), t0, 1.0, rng.uniform(-0.5, 0.5))
    add(music, strings(notes[1], bar, g * 0.8), t0, 1.0, -0.2)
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
music = reverb(music, 0.55)

# ---------------- rain (ElevenLabs grains, circular) ----------------
rain = np.zeros((2, N), np.float32)
srcs = [load(SFX + 'rain1.wav'), load(SFX + 'rain3.wav')]
srcs = [s / np.sqrt((s ** 2).mean()) for s in srcs]
G = int(1.2 * SR); win = np.hanning(G).astype(np.float32)
for ch in range(2):
    pos = 0
    while pos < N:
        s = srcs[rng.integers(2)]; st = rng.integers(0, len(s) - G)
        g = s[st:st + G] * win
        idx = (np.arange(G) + pos) % N
        np.add.at(rain[ch], idx, g)
        pos += G // 3
bed = fft_filter(rng.standard_normal((2, N)).astype(np.float32).reshape(-1), hi=900).reshape(2, N)  # low rumble of rain
rain = rain / np.sqrt((rain ** 2).mean()) * 0.06 + bed / np.sqrt((bed ** 2).mean()) * 0.018

# ---------------- SFX ----------------
fx = np.zeros((2, N), np.float32)
def step_sound(run):
    L = int(0.25 * SR); t = np.arange(L) / SR
    thump = np.sin(2 * np.pi * (90 + 40 * rng.random()) * t) * np.exp(-t / 0.035)
    splash = fft_filter(rng.standard_normal(L).astype(np.float32), lo=1800, hi=7000) * np.exp(-t / (0.05 + 0.03 * rng.random()))
    return (thump * 0.5 + splash * 0.35) * (1.3 if run else 1.0)
steps = json.load(open(sys.argv[1]))
last = {}
for (t, name, run) in steps:
    if name in last and t - last[name] < 0.12: continue
    last[name] = t
    add(fx, step_sound(run), t, 0.10, rng.uniform(-0.3, 0.3))

def bell(f, dur=2.2, g=1.0):
    L = int(SR * dur); t = np.arange(L) / SR
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (d)) for r, a, d in [(1, 1, 0.9), (2.0, 0.35, 0.5), (2.76, 0.25, 0.35), (5.4, 0.12, 0.15)])
    return (s * np.minimum(1, t / 0.002) * g).astype(np.float32)
for t, ns in [(1.1, ['A5', 'E6']), (5.05, ['C6', 'F6']), (9.35, ['D6', 'G6']), (11.42, ['B5', 'D6']), (13.75, ['E6', 'A6']), (17.4, ['F6', 'A6']), (20.2, ['G6', 'C7'])]:
    for i, n in enumerate(ns): add(fx, bell(freq(n)), t + i * 0.06, 0.09, 0.3 - 0.6 * i)
    # shimmer
    L = int(0.8 * SR); tt = np.arange(L) / SR
    sh = fft_filter(rng.standard_normal(L).astype(np.float32), lo=6000, hi=12000) * np.exp(-tt / 0.25) * np.minimum(1, tt / 0.05)
    add(fx, sh, t, 0.035, 0)
# bakery door bell
for t in (3.33, 3.93): add(fx, bell(2093, 1.2) + bell(2637, 1.2) * 0.6, t, 0.05, 0.2)
# "!" blips
for t in (0.38, 6.9, 10.12, 16.33):
    L = int(0.14 * SR); tt = np.arange(L) / SR
    fr = 700 + 900 * tt / 0.14
    add(fx, np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt / 0.05), t, 0.05, 0)
# boxes landing
for i in range(4):
    L = int(0.3 * SR); tt = np.arange(L) / SR
    th = (np.sin(2 * np.pi * 140 * tt) * 0.6 + fft_filter(rng.standard_normal(L).astype(np.float32), lo=200, hi=2500) * 0.5) * np.exp(-tt / 0.06)
    add(fx, th, 10.42 + i * 0.05, 0.16, -0.2 + 0.15 * i)
add(fx, bell(1500, 0.4) * 0.3, 10.55, 0.05, 0)  # cup tink
# bus doors (ElevenLabs)
door = load(SFX + 'door1.wav')[:int(2.2 * SR)]
door *= np.minimum(1, (len(door) - np.arange(len(door))) / (0.3 * SR))
add(fx, door, 14.93, 0.55, 0.1); add(fx, door[:int(1.2 * SR)], 15.33, 0.3, 0.1); add(fx, door, 18.16, 0.6, -0.1)
# bus engine
def busX(t):
    def lin(t, a, b): return min(1, max(0, (t - a) / (b - a)))
    if t < 13.9 or t > 23.2: return None
    if t < 15: return 1900 + 1350 * (1 - (1 - lin(t, 13.9, 15)) ** 3)
    if t < 15.45: return 3250
    if t < 18.15: return 3250 + 1760 * (1 - np.cos(np.pi * lin(t, 15.45, 18.15))) / 2
    if t < 21.3: return 5010
    return 5010 + 1890 * lin(t, 21.3, 23.2) ** 3
env = np.zeros(N, np.float32); rpm = np.zeros(N, np.float32)
for i in range(0, N, 441):
    t = i / SR; x = busX(t)
    if x is None: continue
    x2 = busX(min(t + 0.05, 23.19)) or x
    sp = abs(x2 - x) / 0.05
    vis = 1.0 if 13.9 < t < 23.2 else 0
    fade = min(1, (t - 13.9) / 0.6) * min(1, (23.2 - t) / 0.8)
    env[i:i + 441] = fade * (0.45 + 0.55 * min(1, sp / 900)); rpm[i:i + 441] = 38 + 30 * min(1, sp / 1200)
env = np.convolve(env, np.ones(2000) / 2000, 'same'); rpm = np.convolve(rpm, np.ones(4000) / 4000, 'same')
ph = 2 * np.pi * np.cumsum(rpm) / SR
eng = (np.sin(ph) + 0.5 * np.sin(2 * ph + 1) + 0.25 * np.sin(3 * ph)) * 0.5
eng += fft_filter(rng.standard_normal(N).astype(np.float32), lo=40, hi=300) * 0.4
fx[0] += eng * env * 0.09; fx[1] += eng * env * 0.09

# ---------------- mix ----------------
music *= 0.9 / np.abs(music).max()
mix = music * 0.62 + rain * 1.0 + fx
mix = np.tanh(mix * 1.15) / np.tanh(1.15)
mix *= 0.89 / np.abs(mix).max()
out = (mix.T * 32767).astype(np.int16)
w = wave.open(sys.argv[2], 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok', mix.shape, float(np.abs(mix).max()))
