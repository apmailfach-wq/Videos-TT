"""Musik, Schnitt-Sounds und Stimme -> build/mix.wav (alles synthetisch ausser stimme.mp3)"""
import os, subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
import timeline as T
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; N = round(T.END * SR)
rng = np.random.default_rng(1)
fx, mu, vo = (np.zeros((N, 2)) for _ in range(3))
tt = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
filt = lambda x, f, k: sosfilt(butter(2, f, k, fs=SR, output='sos'), x)


def put(bus, x, t, g=1., pan=0.):
    i = np.arange(len(x)) + int(t * SR)                   # Ausklang laeuft ueber die Loop-Naht
    i %= N; np.add.at(bus, i, np.c_[x * (1 - max(pan, 0)), x * (1 + min(pan, 0))] * g)


def kick():
    t = tt(.32); return np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 32)))) * np.exp(-t * 11)
def clap():
    t = tt(.2); return filt(rng.normal(0, 1, len(t)), (900, 4500), 'bandpass') * np.exp(-t * 24)
def hat(d=.05):
    t = tt(d); return filt(rng.normal(0, 1, len(t)), 7500, 'highpass') * np.exp(-t * 70)
def pluck(m, d=.5):
    t = tt(d); f = hz(m); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 9)) * np.exp(-t * 7) * np.minimum(1, t * 400)
def bell(m, d=1.2):
    t = tt(d); f = hz(m); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 4), (2.76, .5, 7), (5.4, .25, 12)))
def pop(m):
    t = tt(.11); f = hz(m); return np.sin(2 * np.pi * f * (t + .010 * (1 - np.exp(-t * 60)))) * np.exp(-t * 38)
def slice_():
    t = tt(.16); return filt(rng.normal(0, 1, len(t)), (1800, 9000), 'bandpass') * np.sin(np.pi * t / .16) ** 2 * np.exp(-t * 9)
def thunk():
    t = tt(.09); return np.sin(2 * np.pi * 170 * t) * np.exp(-t * 55) + .3 * filt(rng.normal(0, 1, len(t)), 1200, 'lowpass') * np.exp(-t * 80)
def bang(d=1.):
    t = tt(d); return filt(rng.normal(0, 1, len(t)), 700, 'lowpass') * np.exp(-t * 6) * 2.2 + np.sin(2 * np.pi * (45 * t + 5 * (1 - np.exp(-t * 20)))) * np.exp(-t * 6)
def clink(m):
    t = tt(1.1); return sum(np.sin(2 * np.pi * hz(m) * r * t) * a * np.exp(-t * k) for r, a, k in ((1, 1, 5), (1.51, .7, 7), (2.32, .5, 9), (3.9, .3, 14)))


# ---- Schnitte: Tonhoehe steigt mit jedem Schnitt ----
SCALE = [0, 2, 4, 7, 9]
note = lambda k: 60 + 12 * (k // 5) + SCALE[k % 5]
for c in range(T.CUTS):
    _, ts = T.cut_times(c); n = len(ts); m = min(n, 16)
    for j, q in enumerate(np.linspace(0, n - 1, m).round().astype(int)):
        g = 1 / m ** .42; pan = (q / max(n - 1, 1) - .5) * .6 if n > 1 else 0
        put(fx, slice_(), ts[q] - .07, .55 * g, pan); put(fx, thunk(), ts[q], .9 * g, pan)
        put(fx, pop(note(c // 2) + 12 + (j * 12 // m)), ts[q] + .02, .55 * g, pan)
    put(fx, bell(note(c // 2 + 2) + 12, .8), T.CUT0 + c * T.CUT_LEN + .12 + T.SWEEP, .10 + .004 * c)

# ---- Musik ----
CH = [(45, (57, 60, 64)), (41, (57, 60, 65)), (48, (55, 60, 64)), (43, (55, 59, 62))]
beats = round(T.END / T.BEAT)
for b in range(beats):
    t = b * T.BEAT; root, ch = CH[b // 4 % 4]
    brk = b in (28, 29) or b >= 46
    lvl = .6 if b < 14 else .8 if b < 28 else 1.
    if not brk:
        put(mu, kick(), t, .75 * lvl)
        if b % 2: put(mu, clap(), t, .30 * lvl)
        for k in (0, .5): put(mu, hat(), t + k * T.BEAT, .16 * lvl * (1 if k else .5))
        for k in (0, .75): put(mu, filt(pluck(root - 0, .35), 500, 'lowpass'), t + k * T.BEAT, .55 * lvl)
    for k in range(4):
        if b >= 6 or k % 2 == 0: put(mu, pluck(ch[(b * 4 + k) % 3] + 12, .35), t + k * T.BEAT / 4, .085 * lvl, .5 if k % 2 else -.5)
for k in range(5):                                       # Schellen vor/bei der Enthuellung
    put(mu, bell(84 + (0, 4, 7, 12, 16)[k], 1.4), T.REVEAL + k * .07, .16)
t = tt(1.15); r = filt(rng.normal(0, 1, len(t)), (500, 6000), 'bandpass') * (t / 1.15) ** 3; put(fx, r, T.REVEAL - 1.15, .35)
put(fx, bang(), T.REVEAL, .55)
for m, d in ((93, 0), (96.3, .025)): put(fx, clink(m), T.PROST + .12 + d, .17)
t = tt(.95); put(fx, filt(rng.normal(0, 1, len(t)), (300, 3500), 'bandpass') * np.sin(np.pi * t / .95) ** 2, T.FLIP + .15, .35)
for i in range(70): put(fx, pop(72 + rng.integers(0, 24)), T.FLIP + .1 + 1.3 * i / 70, .06, rng.uniform(-.7, .7))
for q in (T.PROST, T.FLIP + .5, T.NEIN + .1): put(fx, filt(bang(.3), 200, 'highpass'), q, .3)
put(fx, bell(88, .7), T.JA, .16); put(fx, bang(1.3), T.NEIN + .1, .75)
for i in range(26): put(fx, filt(rng.normal(0, 1, 900), 3000, 'highpass') * np.exp(-np.arange(900) / 150), T.NEIN + .3 + rng.random() * .7, .22, rng.uniform(-.6, .6))
for i in range(14): put(fx, pop(note(13 - i) + 0), T.MERGE + .8 * i / 14, .28)
put(fx, thunk(), T.MERGE + .8, 1.)

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{H}/stimme.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
v = np.frombuffer(raw, 'f4').astype(float); v /= abs(v).max()
for a, b, t0 in T.VOICE:
    x = v[int(a * SR):int(b * SR)].copy(); k = 700; x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); put(vo, x, t0, 1.05)
env = np.convolve(abs(vo[:, 0]), np.ones(7200) / 7200, 'same'); duck = 1 - .68 * np.clip(env / .06, 0, 1)
mix = vo + (mu * .55 + fx * .8) * duck[:, None]
mix = np.tanh(mix * 1.1); mix *= .92 / abs(mix).max()
wavfile.write(f'{H}/build/mix.wav', SR, (mix * 32767).astype('int16'))
