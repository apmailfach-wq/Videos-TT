"""python3 audio.py env -> build/env.npy (vor dem Rendern) | python3 audio.py -> build/mix.wav"""
import os, sys, subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
import timeline as T
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; N = round(T.END * SR); rng = np.random.default_rng(1)
fx, mu, vo = (np.zeros((N, 2)) for _ in range(3))
tt = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
filt = lambda x, f, k: sosfilt(butter(2, f, k, fs=SR, output='sos'), x)
nz = lambda n: rng.normal(0, 1, n)


def put(bus, x, t, g=1., pan=0.):
    i = (np.arange(len(x)) + int(t * SR)) % N; np.add.at(bus, i, np.c_[x * (1 - max(pan, 0)), x * (1 + min(pan, 0))] * g)


raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{H}/stimme.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
v = np.frombuffer(raw, 'f4').astype(float)
for a, b, t0 in T.VOICE:
    x = v[int(a * SR):int(b * SR)].copy(); x /= abs(x).max(); k = 700; x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); put(vo, x, t0, 1.05)
if 'env' in sys.argv:
    s = SR // T.FPS; e = np.sqrt((vo[:T.FRAMES * s, 0].reshape(T.FRAMES, s) ** 2).mean(1)); np.save(f'{H}/build/env.npy', np.clip(e / np.percentile(e[e > .01], 92), 0, 1)); sys.exit()


def kick(): t = tt(.34); return np.sin(2 * np.pi * (47 * t + 9 * (1 - np.exp(-t * 32)))) * np.exp(-t * 10)
def clap(): t = tt(.2); return filt(nz(len(t)), (900, 4500), 'bandpass') * np.exp(-t * 24)
def hat(): t = tt(.05); return filt(nz(len(t)), 7500, 'highpass') * np.exp(-t * 70)
def pluck(m, d=.4): t = tt(d); f = hz(m); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 9)) * np.exp(-t * 7) * np.minimum(1, t * 400)
def saw(m, d): t = tt(d); return sum(2 * ((hz(m) * k * t) % 1) - 1 for k in (.995, 1, 1.006)) / 3 * np.minimum(1, t * 60) * np.minimum(1, (d - t) * 20)
def bell(m, d=1.3): t = tt(d); f = hz(m); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 4), (2.76, .5, 7), (5.4, .25, 12)))
def boom(d=1.5): t = tt(d); return filt(nz(len(t)), 800, 'lowpass') * np.exp(-t * 5) * 2.4 + 1.3 * np.sin(2 * np.pi * (42 * t + 6 * (1 - np.exp(-t * 18)))) * np.exp(-t * 4) + .5 * filt(nz(len(t)), 2000, 'highpass') * np.exp(-t * 40)
def crackle(t0, dur, n, g):
    for _ in range(n): put(fx, filt(nz(800), 3500, 'highpass') * np.exp(-np.arange(800) / 130), t0 + dur * rng.random() ** 1.3, g * rng.uniform(.4, 1), rng.uniform(-.7, .7))
def sweep(d, lo, hi, p=2.): t = tt(d); return filt(nz(len(t)), (lo, hi), 'bandpass') * (t / d) ** p
def ball(): t = tt(.035); f = rng.uniform(1800, 4600); return np.sin(2 * np.pi * f * t) * np.exp(-t * 170)


# Klapperndes Glas/Flasche -> Knall
for i in range(16): put(fx, bell(74 + rng.integers(0, 5), .18), T.POP * (i / 16) ** .7, .05 + .012 * i, rng.uniform(-.4, .4))
put(fx, sweep(T.POP, 400, 5000, 3), 0, .30)
t = tt(.18); put(fx, np.sin(2 * np.pi * (210 * t + 16 * (1 - np.exp(-t * 60)))) * np.exp(-t * 26), T.POP, 1.7); put(fx, boom(.9), T.POP, .6)
t = tt(1.3); put(fx, filt(nz(len(t)), 2500, 'highpass') * np.exp(-t * 2.6), T.POP + .03, .20)                         # Zischen
t = tt(1.1); put(fx, np.sin(2 * np.pi * (70 * t - 18 * t * t)) * np.exp(-t * 1.6), T.POP + .1, .5)                     # Zeitlupe
# Kugelregen
o = np.load(f'{H}/build/sim.npz')['p']
for f in range(int(T.POUR * 30), int((T.POUR_END + .5) * 30)):
    for _ in range(9): put(fx, ball(), f / 30 + rng.random() / 30, rng.uniform(.02, .075), rng.uniform(-.8, .8))
# Boeller + Wirbel
for i, b in enumerate(T.BLASTS): put(fx, boom(), b, .95, (-.3, .3, 0, .1)[i]); crackle(b + .05, .5, 22, .2)
for f in range(int(T.BLASTS[0] * 30), int((T.REVEAL - .3) * 30)):
    for _ in range(10): put(fx, ball(), f / 30 + rng.random() / 30, rng.uniform(.01, .06) * (1 if f < 400 else .5), rng.uniform(-.8, .8))
for k, m in enumerate((72, 76, 79, 84, 88, 91)): put(fx, bell(m, 1.6), T.REVEAL - .3 + k * .06, .17)
# Flug -> 2027 -> zurueck
put(fx, sweep(.9, 300, 7000, 2), T.FLY - .9, .4); put(fx, boom(), T.FLY, .8); put(fx, sweep(1.4, 500, 6000, 1.2)[::-1], T.FLY, .25)
for k, m in enumerate((79, 84, 88, 91, 96)): put(fx, bell(m, 1.8), T.FORM - .35 + k * .07, .16)
for i in range(7):
    b = T.FORM - .6 + i * T.BEAT; put(fx, boom(.9), b, .30, (-.6, .6)[i % 2]); crackle(b + .1, .8, 16, .10)
suck = sweep(T.PLUG - T.SUCK, 300, 5000, 2.2); put(fx, suck, T.SUCK, .5); t = tt(T.PLUG - T.SUCK); put(fx, np.sin(2 * np.pi * (90 * t + 160 * t ** 2)) * (t / t[-1]) ** 2, T.SUCK, .22)
t = tt(.12); put(fx, np.sin(2 * np.pi * (330 * t - 700 * t * t)) * np.exp(-t * 30), T.PLUG, 1.5)

# Musik
CH = [(41, (65, 69, 72)), (43, (67, 71, 74)), (45, (64, 69, 72)), (48, (64, 67, 72))]
for b in range(round(T.END / T.BEAT)):
    t0 = b * T.BEAT; root, ch = CH[b // 4 % 4]
    if b < 5 or b >= 37: continue
    build = 5 <= b < 18; war = 18 <= b < 22; drop = b >= 24 and b != 28
    if build:
        put(mu, kick(), t0, .55 + .02 * (b - 5))
        for k in range(2 if b < 11 else 4): put(mu, hat(), t0 + k * T.BEAT / (2 if b < 11 else 4), .12)
        for k in range(4): put(mu, pluck(ch[(b * 4 + k) % 3] + (0 if b < 11 else 12)), t0 + k * T.BEAT / 4, .10, .4 if k % 2 else -.4)
        put(mu, filt(pluck(root, .4), 400, 'lowpass'), t0, .6)
    if 22 <= b < 24:
        for k in range(8): put(mu, clap(), t0 + k * T.BEAT / 8, .06 + .02 * ((b - 22) * 8 + k))
    if drop:
        put(mu, kick(), t0, .85)
        if b % 2: put(mu, clap(), t0, .4)
        for k in (0, .5): put(mu, hat(), t0 + k * T.BEAT, .15)
        for m in ch: put(mu, filt(saw(m, T.BEAT * .42), 2600, 'lowpass'), t0 + T.BEAT * .5, .15)
        put(mu, filt(saw(root, T.BEAT * .4), 500, 'lowpass'), t0 + T.BEAT * .5, .55)
        for k in range(4): put(mu, pluck(ch[(b + k * 2) % 3] + 12), t0 + k * T.BEAT / 4, .12, .5 if k % 2 else -.5)
env = np.convolve(abs(vo[:, 0]), np.ones(7200) / 7200, 'same'); duck = 1 - .66 * np.clip(env / .05, 0, 1)
mix = vo + (mu * .6 + fx * .75) * duck[:, None]; mix = np.tanh(mix * 1.1); mix *= .92 / abs(mix).max()
wavfile.write(f'{H}/build/mix.wav', SR, (mix * 32767).astype('int16'))
