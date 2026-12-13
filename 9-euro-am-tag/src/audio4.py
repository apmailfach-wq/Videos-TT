import numpy as np, wave, json, sys
SR = 44100; T = 58.0; N = int(SR * T)
rng = np.random.default_rng(7)
SFX = '/tmp/claude-0/s/764300373999/scratchpad/sfx4/'
SFX2 = '/tmp/claude-0/s/764300373999/scratchpad/sfx2/'

def load(fn):
    w = wave.open(fn); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return a

def add(buf, sig, t0, gain=1.0, pan=0.0):
    """circular add (stereo buf [2,N])"""
    i0 = int(round(t0 * SR))
    if i0 >= N: return
    sig = sig[:N - i0]; L = len(sig)
    gl = gain * np.sqrt(0.5 * (1 - pan)); gr = gain * np.sqrt(0.5 * (1 + pan))
    buf[0, i0:i0 + L] += sig * gl; buf[1, i0:i0 + L] += sig * gr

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


def bell(f, dur=2.2, g=1.0):
    L = int(SR * dur); t = np.arange(L) / SR
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (d)) for r, a, d in [(1, 1, 0.9), (2.0, 0.35, 0.5), (2.76, 0.25, 0.35), (5.4, 0.12, 0.15)])
    return (s * np.minimum(1, t / 0.002) * g).astype(np.float32)
def glock(f, g=1.0):
    L = int(SR * 1.6); t = np.arange(L) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.7) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.18) + 0.1 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / 0.08)
    return (s * np.minimum(1, t / 0.001) * g).astype(np.float32)

def strings(n, dur, g):
    f = freq(n); L = int(SR * (dur + 1.2)); t = np.arange(L) / SR
    s = np.zeros(L, np.float32)
    for det in (-0.004, 0.0, 0.0045):
        vib = 1 + 0.003 * np.sin(2 * np.pi * 5.2 * t + rng.random() * 6)
        ph = 2 * np.pi * f * (1 + det) * np.cumsum(vib) / SR
        for k in range(1, 9): s += np.sin(k * ph) / k * (0.75 ** (k - 1))
    env = np.minimum(1, t / 0.7) * np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.45))
    return s * env * g * 0.03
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

def sm(k): return k * k * (3 - 2 * k)
# ---------------- music: 120 bpm, 1 bar = 2 s = 1 year ----------------
bar = 2.4; q = 0.6
PROG = [['A2', 'A3', 'C4', 'E4'], ['F2', 'F3', 'A3', 'C4'], ['C3', 'G3', 'C4', 'E4'], ['G2', 'G3', 'B3', 'D4']]
def up(n, k=1): return n[:-1] + str(int(n[-1]) + k)
def kick():
    L = int(0.4 * SR); t = np.arange(L) / SR; f = 50 + 90 * np.exp(-t / 0.03)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.18)).astype(np.float32)
def hat():
    L = int(0.08 * SR); t = np.arange(L) / SR
    return (fft_filter(rng.standard_normal(L).astype(np.float32), lo=7000, hi=14000) * np.exp(-t / 0.018)).astype(np.float32)
music = np.zeros((2, N), np.float32)
for b in range(16):           # 0.6..39 s real
    t0 = 0.6 + b * bar; ch = PROG[b % 4]; e = b / 15
    # bass
    if b >= 1: add(music, piano(ch[0], bar * 0.95, 0.5 + 0.2 * e), t0, 0.9, -0.2)
    # arp
    pat = [1, 2, 3, 2] if b < 6 else [1, 2, 3, 2, 3, 2, 1, 2]
    st = q if b < 6 else q / 2
    for i, k in enumerate(pat):
        n = ch[k] if b < 1 else up(ch[k]) if b >= 11 and i % 2 else ch[k]
        if b < 1: add(music, glock(freq(up(n)), 0.10), t0 + i * st, 1.0, -0.3 + 0.2 * i)
        else: add(music, piano(n, st * 1.6, 0.30 + 0.18 * e), t0 + i * st, 0.85, -0.25 + 0.08 * i)
    # simple motif every 2 bars
    if b >= 3:
        mot = [(0, up(ch[3], 1)), (1.5, up(ch[2], 1)), (2, up(ch[3], 1)), (3, up(ch[1], 2))]
        for bt, n in mot: add(music, piano(n, 0.45, 0.42 + 0.25 * e), t0 + bt * q, 0.75, 0.25)
    # strings
    if b >= 5: 
        for n in ch[1:]: add(music, strings(up(n), bar, 0.25 + 0.55 * e), t0, 1.0, rng.uniform(-0.5, 0.5))
    # drums
    if b >= 7:
        for i in range(4): add(music, kick(), t0 + i * q, 0.30 + 0.15 * e, 0)
    if b >= 9:
        for i in range(8): add(music, hat(), t0 + i * q / 2 + (q / 2 if i % 2 == 0 else 0) * 0, 0.05 + 0.04 * (i % 2), 0.3)
WARP = [(0, 0), (3, 4), (39, 64), (42.0, 67.5), (44.2, 71), (47.4, 73.6), (49.2, 75.6), (52.6, 79.5), (55.6, 83.6), (58, 86)]
def inv(st):
    for i in range(1, len(WARP)):
        a0, b0 = WARP[i - 1]; a1, b1 = WARP[i]
        if st <= b1 or i == len(WARP) - 1: return a0 + (st - b0) * (a1 - a0) / (b1 - b0)
_add_real = add
def add(buf, sig, t0, gain=1.0, pan=0.0): _add_real(buf, sig, inv(t0), gain, pan)
# reveal section
def chord(notes, t0, dur, g, sg):
    for n in notes: add(music, piano(n, dur, g), t0, 0.8, rng.uniform(-0.3, 0.3))
    for n in notes[1:]: add(music, strings(up(n), dur, sg), t0, 1.0, rng.uniform(-0.5, 0.5))
chord(['A1', 'A2', 'E3', 'A3', 'C4'], 64.0, 3.4, 0.8, 0.9)       # Max: dark
chord(['C2', 'C3', 'G3', 'C4', 'E4', 'G4'], 67.5, 3.4, 0.85, 1.0)  # Tom: bright
for i, n in enumerate(['C5', 'E5', 'G5', 'C6']): add(music, glock(freq(n), 0.2), 67.5 + i * 0.08, 1.0, -0.3 + 0.2 * i)
chord(['F1', 'F2', 'C3', 'F3', 'A3', 'C4'], 71.0, 2.5, 0.8, 1.0)
chord(['D2', 'D3', 'F3', 'A3', 'D4'], 73.6, 1.9, 0.6, 0.8)
# tension drone during rescue
for n in ['A1', 'E2', 'A2']: add(music, strings(n, 3.8, 0.7), 75.6, 1.0, rng.uniform(-0.3, 0.3))
# hospital: slow sad piano
for t0, ch in [(79.5, ['A2', 'E3', 'A3', 'C4']), (81.5, ['F2', 'C3', 'F3', 'A3'])]:
    for i, n in enumerate(ch): add(music, piano(n, 2.0, 0.45), t0 + i * 0.12, 0.8, -0.2 + 0.15 * i)
    add(music, piano(up(ch[3]), 1.5, 0.5), t0 + 0.9, 0.7, 0.2)
chord(['F1', 'F2', 'C3', 'F3', 'A3', 'C4'], 83.6, 2.4, 0.75, 0.9)
for t in (64.0, 67.5, 71.0): add(music, kick(), t, 0.9, 0)
music = reverb(music, 0.35)

# ---------------- SFX ----------------
def ld(f):
    a = load(SFX + f); return a / (np.abs(a).max() + 1e-9)
def seg(a, s, d):
    x = a[int(s * SR):int((s + d) * SR)].copy(); n = min(len(x), int(0.03 * SR)); x[-n:] *= np.linspace(1, 0, n); return x
fx = np.zeros((2, N), np.float32)
add(fx, seg(ld('light2.wav'), 0, 0.5), 0.85, 0.35, -0.3)
add(fx, seg(ld('light1.wav'), 0, 0.6), 0.95, 0.25, -0.3)
coins = [seg(ld(f), 0, 0.9) for f in ('coin1.wav', 'coin2.wav', 'coin4.wav')]
CO = [2.6] + [4 + 2 * y + 0.3 for y in range(30)]
for i, tc in enumerate(CO): add(fx, coins[i % 3], tc + 0.75, 0.22, 0.35)
def breath(d=0.9):
    L = int(d * SR); t = np.arange(L) / SR
    return (fft_filter(rng.standard_normal(L).astype(np.float32), lo=300, hi=2500) * np.sin(np.pi * t / d) ** 2).astype(np.float32)
for t in [1.7] + [4 + 2 * y + 0.84 for y in range(30)] + [69.2]: add(fx, breath(), t, 0.06, -0.35)
C3, C4, C1 = ld('cough3.wav'), ld('cough4.wav'), ld('cough1.wav'); C2 = ld('cough2.wav')
COUGH = [12, 14, 16, 18, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29]
for i, y in enumerate(COUGH):
    t = 4 + 2 * y + 1.18
    if y >= 22: add(fx, seg(C2, 0.2 + (i % 3) * 1.6, 0.85), t, 0.38, -0.35)
    else: add(fx, [C3, C4, C1][i % 3], t, 0.3, -0.35)
add(fx, seg(C2, 0.0, 1.9), 64.6, 0.45, -0.3)
add(fx, coins[0], 67.8, 0.3, 0.4); add(fx, coins[1], 68.1, 0.25, 0.2)
# SOUND LOGO: receipt printer + ka-ching + jingle
def printer(d):
    L = int(d * SR); t3 = np.arange(L) / SR
    clicks = (np.sin(2 * np.pi * 21 * t3) > 0.2).astype(np.float32) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.3 * t3))
    n = fft_filter(rng.standard_normal(L).astype(np.float32), lo=1500, hi=7000)
    motor = np.sin(2 * np.pi * 180 * t3) * 0.15
    env = np.minimum(1, t3 / 0.03) * np.minimum(1, (d - t3) / 0.05)
    return ((n * clicks * 0.8 + motor) * env).astype(np.float32)
add(fx, printer(1.75), 71.05, 0.16, 0)
add(fx, ld('ching3.wav'), 72.95, 0.5, 0.1)
for i, n in enumerate(['C6', 'E6', 'G6', 'C7']): add(fx, glock(freq(n), 0.3), 73.0 + i * 0.07, 0.12, -0.3 + 0.2 * i)
# body falls
def thud(f=80, d=0.09):
    L = int(0.5 * SR); t2 = np.arange(L) / SR
    return ((np.sin(2 * np.pi * f * t2) * 0.7 + fft_filter(rng.standard_normal(L).astype(np.float32), lo=100, hi=1800) * 0.5) * np.exp(-t2 / d)).astype(np.float32)
add(fx, thud(), 66.75, 0.55, -0.2)
# siren (Martinshorn), approaches and leaves
L = int(4.0 * SR); t2 = np.arange(L) / SR
fsir = np.where((t2 % 1.3) < 0.65, 466.0, 622.0)
dop = 1 + 0.02 * np.tanh((t2 - 2.0) * -1.5)
ph = 2 * np.pi * np.cumsum(fsir * dop) / SR
sir = sum(np.sin(k * ph) / k for k in (1, 2, 3, 4, 5))
sir = fft_filter(sir.astype(np.float32), hi=2500)
env = np.minimum(1, t2 / 1.2) * np.minimum(1, (4.0 - t2) / 0.8)
add(fx, sir * env * (0.6 + 0.4 * np.minimum(1, t2 / 1.5)), 75.6, 0.10, 0.25)
# footsteps of medics
for tt0 in np.arange(76.0, 77.2, 0.33).tolist() + np.arange(78.0, 79.3, 0.33).tolist():
    L = int(0.15 * SR); t3 = np.arange(L) / SR
    add(fx, (np.sin(2 * np.pi * 110 * t3) * np.exp(-t3 / 0.03)).astype(np.float32), tt0, 0.12, 0.1)
# flash whoosh
L = int(0.8 * SR); t3 = np.arange(L) / SR
add(fx, fft_filter(rng.standard_normal(L).astype(np.float32), lo=2000, hi=9000) * np.sin(np.pi * t3 / 0.8) ** 2, 79.0, 0.07, 0)
# EKG beeps
for tb in np.arange(79.62, 85.8, 0.75):
    L = int(0.12 * SR); t3 = np.arange(L) / SR
    add(fx, (np.sin(2 * np.pi * 1000 * t3) * np.minimum(1, (0.12 - t3) / 0.02) * np.minimum(1, t3 / 0.005)).astype(np.float32), tb, 0.09, 0.2)
# year tick
def tick():
    L = int(0.05 * SR); t = np.arange(L) / SR
    return (np.sin(2 * np.pi * 2400 * t) * np.exp(-t / 0.008)).astype(np.float32)
for y in range(1, 31): add(fx, tick(), 4 + 2 * y, 0.05, 0)
# room tone
tt = np.arange(N) / SR
bed = fft_filter(rng.standard_normal((2, N)).astype(np.float32).reshape(-1), lo=120, hi=900).reshape(2, N); bed /= np.sqrt((bed ** 2).mean())

music *= 0.9 / np.abs(music).max()
mix = music * 0.55 + fx + bed * 0.004
fade = np.ones(N); fl = int(0.6 * SR); fade[-fl:] = np.linspace(1, 0, fl); mix *= fade
mix = np.tanh(mix * 1.15) / np.tanh(1.15)
mix *= 0.89 / np.abs(mix).max()
out = (mix.T * 32767).astype(np.int16)
w = wave.open(sys.argv[1], 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok', float(np.abs(mix).max()))
