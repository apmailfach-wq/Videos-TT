"""python3 ton.py -> build/mix.wav (Musik + Maschine, selbst erzeugt)"""
import os, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
import layout as L
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; N = int(L.END * SR); g = np.random.default_rng(1); mu = np.zeros((N, 2)); fx = mu.copy()
tt = lambda d: np.arange(int(d * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12); filt = lambda x, f, k: sosfilt(butter(2, f, k, fs=SR, output='sos'), x); S = np.sin; TP = 2 * np.pi
def put(b, x, t, v=1., p=0.): i = (np.arange(len(x)) + int(t * SR)) % N; np.add.at(b, i, np.c_[x * (1 - max(p, 0)), x * (1 + min(p, 0))] * v)
def nz(d): return g.normal(0, 1, int(d * SR))
def bell(m, d=.9): t = tt(d); return sum(a * S(TP * hz(m) * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 5), (2.76, .4, 9), (5.4, .2, 15)))
def clunk(): t = tt(.25); return 1.2 * S(TP * (70 * t + 6 * (1 - np.exp(-t * 40)))) * np.exp(-t * 20) + filt(nz(.25), (900, 3500), 'bandpass') * np.exp(-t * 45)
def kick(): t = tt(.32); return S(TP * (48 * t + 9 * (1 - np.exp(-t * 32)))) * np.exp(-t * 10)
def clap(): t = tt(.2); return filt(nz(.2), (900, 4500), 'bandpass') * np.exp(-t * 24)
def hat(): t = tt(.05); return filt(nz(.05), 7500, 'highpass') * np.exp(-t * 70)
def pl(m, d=.3): t = tt(d); return (S(TP * hz(m) * t) + .4 * S(2 * TP * hz(m) * t) * np.exp(-t * 9) + .2 * S(3 * TP * hz(m) * t)) * np.exp(-t * 9) * np.minimum(1, t * 400)
def saw(m, d): t = tt(d); return sum(2 * ((hz(m) * k * t) % 1) - 1 for k in (.995, 1, 1.006)) / 3 * np.minimum(1, t * 80) * np.minimum(1, (d - t) * 20)
J = L.STOPS[2]
for k in range(7): t = tt(.03); put(fx, filt(nz(.03), (1500, 5000), 'bandpass') * np.exp(-t * 160), L.PULL + k * .05, .5, .5)
put(fx, clunk(), L.PULL + .36, .9, .3); put(fx, clunk(), L.GO, .9)
for f in range(0, L.FRAMES, 2):
    if L.STOPS[0] <= f / 30 < L.GO: continue
    t = tt(.04); put(fx, S(TP * (1500 + 500 * (f // 2 % 3)) * t) * np.exp(-t * 140), f / 30, .11, (-.4, 0, .4)[f // 2 % 3])
for k, s in enumerate(L.STOPS): put(fx, clunk(), s, 1.1); put(fx, bell((76, 75, 74)[k]), s, .28)
for k, (m, d) in enumerate(((58, .24), (57, .24), (56, .24), (55, .8))):                     # trauriges "woh-woh"
    t = tt(d); ph = np.cumsum(hz(m) * (1 + .018 * S(TP * 6.5 * t) * (k == 3)) * (1 - .05 * (t / d) ** 2 * (k == 3))) / SR; put(fx, filt(2 * (ph % 1) - 1, 1300, 'lowpass') * np.minimum(1, t * 50) * np.minimum(1, (d - t) * 18), J + .1 + k * .25, .34)
for k in range(5): put(fx, bell((84, 88, 91, 96, 100)[k], 1.2), L.GOLD / 30 + k * .04, .15)
import subprocess
vo = np.zeros((N, 2)); v = lambda a, b, s: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-to', str(b), '-i', f'{H}/stimme.mp3', '-af', f'atempo={s},highpass=f=90', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4').astype(float)
for a, b, t0, s in L.VOICE: x = v(a, b, s); x /= np.sqrt((x[abs(x) > .02] ** 2).mean()); x = np.tanh(x * .24) * 1.1; r = 400; x[:r] *= np.linspace(0, 1, r); x[-r:] *= np.linspace(1, 0, r); put(vo, x, t0, 1.)
CH = [(45, (69, 72, 76)), (41, (65, 69, 72)), (48, (67, 72, 76)), (43, (67, 71, 74))]
for b in range(28):
    t0 = b * .5; root, c = CH[b // 2 % 4]; full = not 12 <= b < 18
    if not full: continue
    put(mu, kick(), t0, .9)
    if b % 2: put(mu, clap(), t0, .4)
    for k in range(4): put(mu, hat(), t0 + k * .125, .16 if k % 2 == 0 else .08); put(mu, pl((c[0], c[1], c[2], c[1] + 12)[(k + b) % 4] + 12), t0 + k * .125, .17, .5 if k % 2 else -.5)
    for m in c: put(mu, filt(saw(m, .2), 3000, 'lowpass'), t0 + .25, .15)
    for k in (.25, .375): put(mu, filt(saw(root, .11), 500, 'lowpass'), t0 + k, .6)
e = np.convolve(abs(vo[:, 0]), np.ones(6000) / 6000, 'same'); duck = (1 - .6 * np.clip(e / .06, 0, 1))[:, None]
x = np.tanh((vo * .95 + (mu * .42 + fx * .52) * duck) * .8); x *= .74 / abs(x).max(); wavfile.write(f'{H}/build/mix.wav', SR, (x * 32767).astype('int16'))
m_ = abs(vo[:, 0]) > .03; r_ = lambda z: 20 * np.log10(np.sqrt((z[m_] ** 2).mean())); print('Stimme ueber Musik: %.1f dB' % (r_(vo * .95) - r_((mu * .42 + fx * .52) * duck)))
