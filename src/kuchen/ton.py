"""python3 ton.py -> build/mix.wav (Musik und Geraeusche, selbst erzeugt)"""
import os, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
import ablauf as A
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; N = int(A.END * SR); g = np.random.default_rng(1); mu = np.zeros((N, 2)); fx = mu.copy(); TP = 2 * np.pi; S = np.sin; E = np.exp
tt = lambda d: np.arange(int(d * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12); filt = lambda x, f, k: sosfilt(butter(2, f, k, fs=SR, output='sos'), x); nz = lambda d: g.normal(0, 1, int(d * SR))
def put(b, x, t, v=1., p=0.): i = (np.arange(len(x)) + int(t * SR)) % N; np.add.at(b, i, np.c_[x * (1 - max(p, 0)), x * (1 + min(p, 0))] * v)
def piz(m, d=.3): t = tt(d); return (S(TP * hz(m) * t) + .5 * S(2 * TP * hz(m) * t) * E(-t * 12) + .25 * S(3 * TP * hz(m) * t) * E(-t * 20)) * E(-t * 12) * np.minimum(1, t * 500)
def bell(m, d=1.): t = tt(d); return sum(a * S(TP * hz(m) * r * t) * E(-t * k) for r, a, k in ((1, 1, 5), (2.76, .4, 9), (5.4, .2, 15)))
def kick(): t = tt(.3); return S(TP * (48 * t + 8 * (1 - E(-t * 34)))) * E(-t * 11)
def clap(): t = tt(.18); return filt(nz(.18), (1000, 4500), 'bandpass') * E(-t * 26)
def hat(): t = tt(.05); return filt(nz(.05), 7500, 'highpass') * E(-t * 75)
def thud(): t = tt(.25); return S(TP * (75 * t + 5 * (1 - E(-t * 40)))) * E(-t * 18) * 1.2 + filt(nz(.25), 700, 'lowpass') * E(-t * 40)
def squish(d=.24): t = tt(d); k = np.abs(filt(nz(d), 45, 'lowpass')); k /= k.max(); return filt(nz(d), (250, 2600), 'bandpass') * (.35 + k) * S(np.pi * t / d) ** .6
def shing(): t = tt(.7); return sum(S(TP * f * t + g.random() * 6) for f in (2900, 4170, 5330, 6810)) / 4 * E(-t * 6) * np.minimum(1, t * 30) + .25 * filt(nz(.7), 5000, 'highpass') * E(-t * 16)
def clang(): t = tt(1.6); return sum(a * S(TP * f * t) * E(-t * k) for f, a, k in ((523, .6, 4), (1187, 1, 3.2), (1893, .8, 4), (2741, .7, 5), (4120, .5, 7), (5930, .35, 9))) + filt(nz(1.6), 2500, 'highpass') * E(-t * 60)
def sweep(d, lo, hi): t = tt(d); return filt(nz(d), (lo, hi), 'bandpass') * (t / d) ** 2.5
for i, re in enumerate(A.REAL):
    t0 = i * A.R; c = t0 + A.CUT
    if i: put(fx, sweep(.18, 400, 4000), t0 - .16, .35, -.5); put(fx, thud(), t0 + .2, .7)
    for k, q in enumerate((.25, .65, 1.05)): put(fx, bell(76 + 3 * k, .25), t0 + q, .16)
    put(fx, shing(), t0 + .95, .20, .3); put(fx, sweep(.14, 600, 7000), c - .15, .55)
    if re:
        put(fx, clang(), c, .75); put(fx, thud(), c, .8)
        for k in range(24): z = tt(.03); put(fx, filt(nz(.03), 4000, 'highpass') * E(-z * 150), c + .03 + .4 * g.random(), .16, g.uniform(-.6, .6))
        for k, m in enumerate((67, 66, 65)): put(fx, piz(m, .4), c + .45 + k * .18, .5)
    else:
        put(fx, squish(), c, .9); put(fx, thud(), c + .2, 1.)
        if i < 4: put(fx, thud(), c + .24 + .42, .7)
        for k, m in enumerate((72, 76, 79, 84) if i < 4 else (72, 76, 79, 84, 88, 91)): put(fx, bell(m), c + .3 + k * .07, .2)
        for k in range(8): z = tt(.03); put(fx, filt(nz(.03), (900, 3000), 'bandpass') * E(-z * 130), c + .25 + .5 * g.random(), .07, -.3)
CH = [(48, (60, 64, 67)), (45, (60, 64, 69)), (41, (60, 65, 69)), (43, (59, 62, 67))]
for b in range(34):
    t0 = b * .5; root, c = CH[b // 2 % 4]; pre = b < 30 and b % 6 in (1, 2)                        # kurz vor dem Schnitt duenner
    for k, n in enumerate((0, 2, 1, 2)): put(mu, piz(c[n] + 12), t0 + k * .125, .26, .4 if k % 2 else -.4)
    put(mu, filt(piz(root - 12 if root > 44 else root, .35), 500, 'lowpass'), t0, 1.); put(mu, filt(piz(root, .2), 600, 'lowpass'), t0 + .25, .6)
    for k in range(2): put(mu, hat(), t0 + k * .25, .12)
    if not pre: put(mu, kick(), t0, .75); put(mu, clap(), t0 + .25, .22)
    else:
        for k in range(4): put(mu, clap(), t0 + k * .125, .05 + .03 * (k + 4 * (b % 6 == 2)))
x = np.tanh((mu * .55 + fx * .7) * 1.4); x *= .58 / abs(x).max(); wavfile.write(f'{H}/build/mix.wav', SR, (x * 32767).astype('int16'))
