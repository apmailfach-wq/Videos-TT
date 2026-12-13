import numpy as np, wave, json, sys
SR = 44100; T = 48.0; N = int(SR * T)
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
def kick(g=1.0):
    L = int(0.4 * SR); t = np.arange(L) / SR; f = 50 + 90 * np.exp(-t / 0.03)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.18) * g).astype(np.float32)
def hat():
    L = int(0.08 * SR); t = np.arange(L) / SR
    return (fft_filter(rng.standard_normal(L).astype(np.float32), lo=7000, hi=14000) * np.exp(-t / 0.018)).astype(np.float32)
def noise(d, lo=None, hi=None):
    return fft_filter(rng.standard_normal(int(d * SR)).astype(np.float32), lo=lo, hi=hi)
def env_t(d): return np.arange(int(d * SR)) / SR
def thud(f=80, d=0.09, dur=0.6):
    t = env_t(dur); return ((np.sin(2 * np.pi * f * t) * 0.8 + fft_filter(rng.standard_normal(len(t)).astype(np.float32), lo=60, hi=1500) * 0.5) * np.exp(-t / d)).astype(np.float32)
def whoosh(d=0.6, lo=500, hi=6000):
    t = env_t(d); return (noise(d, lo, hi) * np.sin(np.pi * t / d) ** 2).astype(np.float32)
def click(f_lo=3000, f_hi=10000, d=0.006):
    t = env_t(0.05); return (noise(0.05, f_lo, f_hi) * np.exp(-t / d)).astype(np.float32)
def tone(f, d, att=0.005, rel=0.03):
    t = env_t(d); return (np.sin(2 * np.pi * f * t) * np.minimum(1, t / att) * np.minimum(1, (d - t) / rel)).astype(np.float32)
def pluck(f, d=1.4):
    t = env_t(d); return (sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2.5 + k * 1.5)) / k for k in range(1, 6)) * np.minimum(1, t / 0.002)).astype(np.float32)
def chuckle(base=110, n=5, sp=0.14):
    out = np.zeros(int((n * sp + 0.4) * SR), np.float32)
    for i in range(n):
        d = 0.11; t = env_t(d); f = base * (1.15 - 0.05 * i)
        ph = 2 * np.pi * f * t; saw = sum(np.sin(k * ph) / k for k in range(1, 30))
        v = fft_filter((saw * np.sin(np.pi * t / d) ** 1.5).astype(np.float32), lo=300, hi=2200) + 0.25 * fft_filter(rng.standard_normal(len(t)).astype(np.float32), lo=1500, hi=5000) * np.sin(np.pi * t / d)
        i0 = int(i * sp * SR); out[i0:i0 + len(t)] += v * (1 - 0.1 * i)
    return out
def siren(d):
    t = env_t(d); fs = np.where((t % 1.3) < 0.65, 466.0, 622.0)
    ph = 2 * np.pi * np.cumsum(fs) / SR; s = sum(np.sin(k * ph) / k for k in (1, 2, 3, 4, 5))
    return fft_filter(s.astype(np.float32), hi=2500)
def metal(f, d=0.8):
    t = env_t(d); return (sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / dd) for r, a, dd in [(1, 1, 0.35), (1.47, 0.6, 0.25), (2.09, 0.5, 0.2), (2.56, 0.4, 0.15), (3.9, 0.3, 0.08)]) * np.minimum(1, t / 0.001)).astype(np.float32)

fx = np.zeros((2, N), np.float32); music = np.zeros((2, N), np.float32)
# ===== A hook =====
add(fx, thud(45, 0.35, 1.2), 0.0, 0.9); add(fx, metal(140, 1.0), 0.0, 0.15)
s = siren(3.2); s *= np.minimum(1, (3.2 - env_t(3.2)) / 0.3); add(fx, s, 0.0, 0.10, 0.4)
for tb in (0.2, 0.95, 1.7, 2.45): add(fx, kick(0.9), tb, 0.5); add(fx, kick(0.6), tb + 0.22, 0.35)
add(fx, whoosh(0.35, 800, 4000), 1.0, 0.12, 0.2)
add(fx, chuckle(105), 1.4, 0.32, 0.2)
add(fx, glock(freq('E7'), 0.4), 1.7, 0.10, 0.3)   # wink
# ===== B rewind =====
t = env_t(1.0); f = 2400 * np.exp(-t * 2.2) + 200 + 80 * np.sin(2 * np.pi * 14 * t)
rw = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + noise(1.0, 1500, 7000) * 0.6 * (0.6 + 0.4 * np.sin(2 * np.pi * 22 * t))
add(fx, (rw * np.minimum(1, t / 0.05) * np.minimum(1, (1.0 - t) / 0.1)).astype(np.float32), 3.0, 0.18)
add(fx, whoosh(0.4, 2000, 9000), 3.85, 0.12)
# ===== C pick up =====
for k, tb in enumerate(np.arange(4.15, 6.0, 0.37)):
    tt = env_t(0.12); add(fx, (np.sin(2 * np.pi * 120 * tt) * np.exp(-tt / 0.025) + noise(0.12, 800, 3000) * 0.3 * np.exp(-tt / 0.01)).astype(np.float32), tb, 0.22, -0.2 + 0.05 * k)
add(fx, glock(freq('A6'), 0.5), 6.0, 0.16)
add(fx, noise(0.3, 1500, 6000) * np.exp(-env_t(0.3) / 0.08), 7.0, 0.08)
add(fx, whoosh(0.4), 7.5, 0.12)
add(fx, pluck(freq("E6")) * 0.6, 7.75, 0.2); add(fx, glock(freq('B6'), 0.6), 7.75, 0.12)
add(fx, click(1500, 6000, 0.01), 8.3, 0.4)
add(fx, click(2000, 9000, 0.004), 8.9, 0.6); add(fx, click(2000, 9000, 0.004), 8.98, 0.5)
for i, n in enumerate(['A4', 'C5', 'E5', 'A5', 'G5', 'E5', 'C5', 'E5'] * 2):
    tb = 4.0 + i * 0.34
    if tb < 9.4: add(music, piano(n, 0.5, 0.35), tb, 0.8, -0.2 + 0.05 * (i % 8))
for n in ['A2', 'F2', 'C3', 'G2']: pass
add(music, piano('A2', 2.6, 0.5), 4.0, 0.8); add(music, piano('F2', 2.6, 0.5), 6.7, 0.8)
# ===== D freeze =====
tt = env_t(0.4); add(fx, (np.sin(2 * np.pi * np.cumsum(900 * np.exp(-tt * 8) + 80) / SR) * np.exp(-tt / 0.12)).astype(np.float32), 9.5, 0.25)  # record stop
add(fx, chuckle(120, 4), 9.6, 0.28, -0.4)
for i, n in enumerate(['C6', 'E6', 'G6', 'C7', 'E7']): add(fx, pluck(freq(n)), 9.9 + i * 0.06, 0.12, 0.4)
for tb in np.arange(9.8, 16.4, 0.5): add(fx, tone(1700 if int(tb * 2) % 2 else 1300, 0.03, 0.001, 0.02), tb, 0.06, 0)
for i, n in enumerate(['G5', 'C6', 'E6', 'G6']): add(fx, pluck(freq(n)), 11.8 + i * 0.08, 0.10, 0.4)
add(fx, chuckle(115, 3), 13.8, 0.26, -0.4)
dr = env_t(7.0); drone = (np.sin(2 * np.pi * 55 * dr) + 0.5 * np.sin(2 * np.pi * 82.4 * dr)) * np.minimum(1, dr / 1.0) * np.minimum(1, (7.0 - dr) / 0.3)
add(music, drone.astype(np.float32), 9.5, 0.18)
rt = env_t(1.5); riser = noise(1.5, 500, 8000) * (rt / 1.5) ** 2 + np.sin(2 * np.pi * np.cumsum(200 + 600 * (rt / 1.5) ** 2) / SR) * 0.3 * (rt / 1.5)
add(fx, riser.astype(np.float32), 15.0, 0.12)
# ===== E split =====
add(fx, thud(55, 0.2, 0.8), 16.5, 0.6); add(fx, whoosh(0.4), 16.4, 0.12)
add(fx, tone(425, 0.35), 16.55, 0.06, 0.3)
for tb in (16.85, 17.45, 18.05): add(fx, noise(0.25, 1500, 6000) * np.exp(-env_t(0.25) / 0.06), tb, 0.08, -0.3)
add(fx, whoosh(0.5, 400, 3000), 19.25, 0.18, -0.2)
add(fx, metal(330, 0.9), 20.05, 0.35, -0.1); add(fx, thud(110, 0.05, 0.3), 20.05, 0.3)
for tb in (20.25, 20.45): add(fx, tone(2200, 0.08), tb, 0.08, 0.2)
for tb in np.arange(19.7, 21.4, 0.36): add(fx, (np.sin(2 * np.pi * 110 * env_t(0.12)) * np.exp(-env_t(0.12) / 0.025)).astype(np.float32), tb, 0.15, 0.4)
add(fx, noise(0.25, 1500, 6000) * np.exp(-env_t(0.25) / 0.06), 21.9, 0.08, 0.2)
add(fx, glock(freq('E7'), 0.5), 25.4, 0.12, 0.3)
add(fx, whoosh(0.3, 3000, 9000), 22.0, 0.15)
PROG = [['A2', 'A3', 'C4', 'E4'], ['F2', 'F3', 'A3', 'C4'], ['C3', 'G3', 'C4', 'E4'], ['G2', 'G3', 'B3', 'D4']]
for b in range(6):   # 16.5..28.5, bar 2 s
    t0 = 16.5 + b * 2.0; ch = PROG[b % 4]
    if t0 >= 27: break
    add(music, piano(ch[0], 1.9, 0.55), t0, 0.9)
    for i, k in enumerate([1, 2, 3, 2, 1, 2, 3, 2]): add(music, piano(ch[k], 0.4, 0.32), t0 + i * 0.25, 0.7, -0.2 + 0.05 * i)
    for i in range(4):
        if t0 + i * 0.5 >= 17.0: add(music, kick(), t0 + i * 0.5, 0.35)
for tb in np.arange(22.0, 27.0, 0.25):   # party layer
    if int(round(tb * 4)) % 2 == 0: add(music, kick(1.1), tb, 0.35)
    add(music, hat(), tb + 0.125, 0.07, 0.3)
# ===== office =====
add(fx, thud(60, 0.15, 0.7), 27.0, 0.45); add(fx, whoosh(0.4), 26.9, 0.12)
add(fx, glock(freq('A6'), 0.5), 27.8, 0.15)
add(fx, whoosh(0.35, 1500, 7000), 28.6, 0.12); add(fx, tone(1800, 0.06), 29.05, 0.08)
add(music, piano('A3', 1.4, 0.4), 27.0, 0.7); add(music, piano('C4', 1.4, 0.35), 27.6, 0.6); add(music, piano('E4', 1.4, 0.35), 28.2, 0.6)
add(fx, thud(40, 0.6, 2.0), 30.0, 0.7); add(fx, metal(70, 2.0), 30.0, 0.18)
for n in ['A2', 'E3', 'A3', 'C4']: add(music, strings(n, 3.2, 0.7), 30.0, 1.0)
for tb in np.arange(30.4, 33.5, 0.8): add(fx, kick(0.7), tb, 0.35); add(fx, kick(0.5), tb + 0.2, 0.25)
add(fx, thud(65, 0.14, 0.8), 34.2, 0.9); add(fx, metal(90, 0.6), 34.2, 0.12)
add(fx, chuckle(100, 6, 0.12), 34.4, 0.2, -0.3)
sr = siren(4.1); sr *= np.minimum(1, env_t(4.1) / 0.6); add(fx, sr, 35.9, 0.10, -0.3)
for tb in np.arange(36.2, 37.3, 0.33): add(fx, (np.sin(2 * np.pi * 100 * env_t(0.12)) * np.exp(-env_t(0.12) / 0.025)).astype(np.float32), tb, 0.16, -0.4)
for k, tb in enumerate([37.9, 37.95, 38.0, 38.05, 38.12]): add(fx, click(3000, 10000, 0.003), tb, 0.35 if k == 4 else 0.18, -0.2)
add(fx, noise(0.3, 300, 3000) * np.exp(-env_t(0.3) / 0.05), 37.0, 0.25, 0.3)
for i, n in enumerate(['C6', 'E6', 'G6', 'C7', 'E7', 'G7']): add(fx, glock(freq(n), 0.35), 37.0 + i * 0.07, 0.10, 0.4 - 0.1 * i)
for b, ch in enumerate([['A2', 'C4', 'E4'], ['F2', 'A3', 'C4'], ['D3', 'F3', 'A3']]):
    t0 = 33.5 + b * 2.2
    for n in ch: add(music, strings(n, 2.1, 0.8), t0, 1.0)
    add(music, piano(ch[0], 2.0, 0.55), t0, 0.9)
    for i in range(4): add(music, kick(), t0 + i * 0.55, 0.33)
# ===== F finale =====
add(fx, whoosh(0.5), 39.85, 0.15); add(fx, thud(60, 0.15, 0.8), 40.0, 0.4)
ct = env_t(0.9); creak = fft_filter((np.sign(np.sin(2 * np.pi * np.cumsum(60 + 30 * np.sin(2 * np.pi * 3 * ct)) / SR)) * 0.3).astype(np.float32), lo=300, hi=2500) * np.sin(np.pi * ct / 0.9)
add(fx, creak.astype(np.float32), 40.2, 0.06, -0.3)
for n in ['E3', 'G#3', 'B3']: add(music, strings(n, 1.6, 0.6), 40.0, 1.0)
add(fx, riser[:int(0.7 * SR)], 41.1, 0.1)
add(fx, thud(42, 0.4, 1.5), 41.8, 1.0); add(fx, bell(freq('C5'), 2.5, 0.5), 41.8, 0.4, 0.3); add(fx, noise(0.8, 100, 2000) * np.exp(-env_t(0.8) / 0.2), 41.8, 0.2, 0.3)
for n in ['C3', 'G3', 'C4', 'E4', 'G4']: add(music, strings(n, 1.6, 0.9), 41.85, 1.0)
add(music, piano('C3', 1.6, 0.7), 41.85, 0.9)
add(fx, whoosh(0.3, 200, 2000), 43.45, 0.2); add(fx, thud(38, 0.5, 2.2), 43.5, 0.5)
add(music, (np.sin(2 * np.pi * 49 * env_t(2.3)) * np.minimum(1, env_t(2.3) / 0.3) * np.minimum(1, (2.3 - env_t(2.3)) / 0.2)).astype(np.float32), 43.5, 0.25)
add(fx, chuckle(85, 7, 0.13), 43.8, 0.45)
add(fx, whoosh(0.55, 300, 5000), 45.8, 0.22)
add(fx, thud(70, 0.1, 0.6), 46.35, 0.8); add(fx, noise(0.3, 800, 5000) * np.exp(-env_t(0.3) / 0.04), 46.35, 0.25)
add(fx, thud(90, 0.05, 0.3), 46.62, 0.3)
for i, n in enumerate(['A5', 'C#6', 'E6', 'A6']): add(fx, glock(freq(n), 0.4), 46.55 + i * 0.09, 0.14, -0.3 + 0.2 * i)
add(fx, bell(freq('A5'), 1.8, 0.4), 46.9, 0.3)
for n in ['A3', 'C#4', 'E4']: add(music, strings(n, 1.0, 0.6), 46.6, 1.0)
add(fx, chuckle(130, 2, 0.12), 47.1, 0.15, -0.4)

music = reverb(music, 0.35); fx = reverb(fx, 0.12)
music *= 0.9 / np.abs(music).max()
mix = music * 0.5 + fx
fade = np.ones(N); fl = int(0.4 * SR); fade[-fl:] = np.linspace(1, 0, fl); mix *= fade
mix = np.tanh(mix * 1.2) / np.tanh(1.2)
mix *= 0.89 / np.abs(mix).max()
out = (mix.T * 32767).astype(np.int16)
w = wave.open(sys.argv[1], 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print('ok')
