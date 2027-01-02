"""Sound of the egg film, all made here: plucked music, squeaky voice, steps, knife, fall, purring cat"""
import numpy as np

SR = 48000
rg = np.random.default_rng(7)


def band(n, a, b, seed=1):
    F, q = np.fft.rfft(np.random.default_rng(seed).normal(size=n)), np.fft.rfftfreq(n, 1 / SR)
    y = np.fft.irfft(F * np.exp(-np.log(np.maximum(q, 1) / np.sqrt(a * b)) ** 2 / (2 * (np.log(b / a) / 2) ** 2)), n)
    return y / (y.std() + 1e-9)


def X(d):
    return np.arange(int(d * SR)) / SR


def pluck(f, d=.5, g=1., br=.5):
    x = X(d)
    return g * sum(np.sin(2 * np.pi * f * h * x * (1 + .0002 * h * h)) * np.exp(-x * (5 + 4.5 * h)) * br ** (h - 1) for h in range(1, 9)) * np.minimum(1, x / .002)


def bass(f, d=.4, g=1.):
    x = X(d)
    return g * (np.sin(2 * np.pi * f * x) + .35 * np.sin(4 * np.pi * f * x)) * np.exp(-x * 7) * np.minimum(1, x / .004)


def voice(f, d, g=1., vow=(900, 1800), vib=7, dep=.03, rough=0.):
    """squeaky little voice: f = list of pitches over the time, vow = formants (pairs may glide)"""
    x = X(d)
    p = np.interp(x / d, np.linspace(0, 1, len(f)), f) * (1 + dep * np.sin(2 * np.pi * vib * x) + rough * band(len(x), 20, 60, 3) * .02)
    ph = 2 * np.pi * np.cumsum(p) / SR
    v1 = np.interp(x / d, np.linspace(0, 1, len(vow[0])), vow[0]) if np.ndim(vow[0]) else vow[0]
    v2 = np.interp(x / d, np.linspace(0, 1, len(vow[1])), vow[1]) if np.ndim(vow[1]) else vow[1]
    y = 0
    for h in range(1, 14):
        q = h * p
        a = np.exp(-((q - v1) / 260) ** 2) + .75 * np.exp(-((q - v2) / 380) ** 2) + .25 * np.exp(-((q - 3600) / 700) ** 2) + .06 / h
        y = y + a * np.sin(h * ph)
    y = y + .05 * band(len(x), 2500, 6000, 5)
    return g * y * np.minimum(1, x / .018) * np.minimum(1, (d - x) / .05)


def thud(f, d, g, click=.3, lo=2000, hi=6000):
    x = X(min(1.2, d * 7))
    return g * (np.sin(2 * np.pi * (f * x + f * .05 * (1 - np.exp(-x / .025)))) * np.exp(-x / d) + click * band(len(x), lo, hi, 2) * np.exp(-x / .006))


def whoosh(d, g, a=400, b=2600, seed=3):
    x = X(d)
    return g * band(len(x), a, b, seed) * np.sin(np.pi * x / d) ** 2


def crunch(d, g, seed=4, n=14):
    x = X(d)
    y = np.zeros(len(x))
    r = np.random.default_rng(seed)
    for _ in range(n):
        i = int(r.uniform(0, .8) ** 1.6 * len(x))
        m = min(len(x) - i, 1400)
        y[i:i + m] += r.uniform(.3, 1) * band(1400, 1800, 7500, int(r.integers(1, 999)))[:m] * np.exp(-np.arange(m) / 190)
    return y * g


def mix(total, M):
    n = int(total * SR)
    o, wet = np.zeros((n, 2)), np.zeros(n)

    def add(t, y, pan=0., rev=.12):
        i = int(t * SR)
        if i < 0:
            y, i = y[-i:], 0
        y = y[:max(0, n - i)]
        o[i:i + len(y), 0] += y * (1 - max(0, pan))
        o[i:i + len(y), 1] += y * (1 + min(0, pan))
        wet[i:i + len(y)] += y * rev
    # ---- music: tiptoe plucks that turn into a gallop
    A = [220., 261.6, 329.6, 261.6, 246.9, 311.1, 370., 311.1]
    t, k = M["S2"], 0
    while t < M["LEAP"]:                                   # trembling
        add(t, pluck(440 * 2 ** (k % 2 / 12), .25, .10 + .1 * (t - M["S2"])))
        t += .09
        k += 1
    st, t, k = .146, M["LEAP"] + .1, 0
    while t < M["S6"] - .05:                               # the chase
        up = 2 ** ((k // 16) * 1 / 12)
        add(t, pluck(A[k % 8] * 2 * up, .3, .17, .55), .25 * (-1) ** k)
        if k % 2 == 0:
            add(t, bass(A[(k // 8 * 4) % 8] / 2 * up, .28, .34))
        else:
            add(t, band(int(.05 * SR), 5000, 11000, k) * np.exp(-X(.05) / .012) * .035)
        if k % 4 == 2:
            add(t, thud(170, .03, .2, .8, 1200, 5000))
        t += st
        k += 1
    for j, f in enumerate([311.1, 293.7, 277.2, 261.6]):   # sad little line for the crack
        add(M["S6"] + .35 + j * .22, pluck(f * 2, .6, .17, .4), 0, .3)
    t, k = M["S7"], 0
    while t < M["JUMP"] - .1:                              # the edge: pulse that gets faster
        add(t, bass(55 * 2 ** ((k // 4) / 12), .35, .5))
        add(t, pluck(880 * 2 ** ((k % 3) / 12), .25, .07))
        t += max(.13, .3 - .012 * k)
        k += 1
    for j, f in enumerate([523.3, 659.3, 784., 1046.5]):   # he lives
        add(M["SMILE"] + .05 + j * .085, pluck(f, .9, .2, .45), .2 * (-1) ** j, .35)
    for j, f in enumerate([130.8, 164.8, 196.]):
        add(M["SMILE"] + .3, pluck(f, .9, .14, .5), 0, .3)
    x = X(total - 17.55)                                   # and then the strings of doom
    for f in (73.4, 77.8, 110., 155.6, 233.1):
        add(17.55, sum(np.sin(2 * np.pi * f * h * x * (1 + .003 * np.sin(2 * np.pi * 5.5 * x + f))) / h for h in (1, 2, 3, 4)) * (x / x[-1]) ** 1.3 * .05 * np.minimum(1, (x[-1] - x) / .03), 0, .2)
    # ---- the friend
    add(.02, voice([900, 1250, 1150], .3, .15, ([500, 900], [1500, 1700])))
    add(.36, voice([1150, 1500, 1600, 1500], .42, .24, ([700, 1000], [1500, 1900]), 11, .05))
    add(M["CRK"], crunch(.3, .5, 4, 22), 0, .2)
    add(M["CRK"], thud(210, .05, .8, .8), 0, .2)
    add(M["CRK"], thud(1900, .05, .18, 0), 0, .5)
    add(M["CRK"] + .42, thud(120, .05, .5, .2))
    x = X(3.6)
    fry = band(len(x), 3000, 11000, 9) * (.55 + .45 * np.clip(band(len(x), 18, 60, 8), -1, 2)) * np.minimum(1, x / .06) * np.interp(x, [0, .6, 1.3, 3.6], [1, .8, .35, 0]) * .085
    add(M["CRK"] + .45, fry)
    # ---- our egg
    say = lambda t, *a, **k: add(t, voice(*a, **k), 0, .16)
    say(M["S2"] + .02, [780, 700], .22, .13, (500, 1300))
    say(M["S2"] + .42, [900, 1500, 1750, 1700], .62, .3, ([600, 1000], [1500, 2000]), 12, .05)
    say(M["LEAP"], [1000, 1600, 1250], .5, .25, ([600, 1000], [1500, 1900]))
    for j, q in enumerate(np.arange(M["S4"] + .1, M["S5"], .44)):
        say(q, [1050 + 60 * j, 1380 + 60 * j, 1150 + 60 * j], .3, .17, ([800, 1000], [1600, 1900]), 14, .05)
    say(M["S5"] + .02, [1500, 1000], .25, .18, (900, 1700))
    for c in M["CH"][:3]:
        say(c + .03, [1700, 1900, 1400], .2, .2, (900, 1900), 18, .06)
    say(8.05, [1100, 1700, 1900], .36, .26, ([700, 1000], [1600, 2100]), 12, .05)
    say(M["S6"] + .1, [1000, 1250], .2, .16, (480, 1100))
    for j in range(3):
        say(M["S6"] + .78 + j * .17, [980 - 60 * j, 820 - 60 * j], .15, .15, (500, 1300), 9, .05)
    say(M["S7"] + .35, [1200, 1800, 1500, 1800, 1500], .8, .25, (950, 1900), 9, .07)
    say(M["DOWN"] + .2, [1000, 1250, 1100], .45, .18, ([500, 900], [1400, 1800]), 10, .06)
    say(M["S8"] + .1, [1300, 1700], .28, .22, (900, 1800), 14, .05)
    say(M["S8"] + .6, [800, 720], .16, .1, (400, 1200))
    say(M["JUMP"], [1300, 2000, 1900, 1500, 1150], 1.75, .3, ([1000, 900], [2000, 1500]), 8, .05)
    say(M["CALM"] - .1, [800, 1000], .18, .1, (450, 1200))
    say(M["SMILE"] + .02, [1050, 1400], .16, .2, (800, 1900))
    say(M["SMILE"] + .2, [1200, 1650, 1500], .34, .24, ([700, 1000], [1800, 2000]), 8, .03)
    say(18.1, [900, 860], .2, .1, (450, 1300), 16, .06)
    say(M["TURN"] + .2, [1100, 1900, 2050, 2000], .85, .3, ([700, 1050], [1600, 2100]), 13, .06)
    # ---- steps, hand, knife
    for j, s in enumerate(M["steps"]):
        add(s, thud(520 + 60 * (j % 2), .016, .22, .5, 2500, 7000), .1 * (-1) ** j)
    add(M["LEAP"] - .1, whoosh(.3, .22, 300, 1800))
    add(M["LEAP"], pluck(500, .2, .1))
    x = X(.25)
    add(M["LEAP"], .2 * np.sin(2 * np.pi * np.cumsum(300 + 2200 * x) / SR) * np.exp(-x * 9))
    add(M["LEAP"] + .55, thud(240, .03, .4, .5))
    for s in M["SL"]:
        add(s - .18, whoosh(.22, .2, 250, 1500))
        add(s, thud(85, .09, 1., .25, 600, 2500), -.2)
    for j, c in enumerate(M["CH"]):
        add(c - .14, whoosh(.15, .2, 900, 5000, 6))
        add(c, thud(150, .05, .95, .9, 1500, 6000))
        add(c, sum(thud(f, .09, .06, 0) [:int(.4 * SR)] for f in (2950, 4710, 6130)), .1, .4)
        add(c, crunch(.08, .25, 20 + j, 5))
    add(M["HIT"] + .02, crunch(.35, .5, 31, 16), 0, .3)
    add(M["S6"] + .1, crunch(.75, .32, 33, 18), 0, .35)
    x = X(.5)
    add(M["S7"] + .08, band(len(x), 1500, 3600, 12) * np.exp(-x * 6) * np.sin(np.pi * np.minimum(1, x / .1) / 2) * .16)
    add(M["S8"], whoosh(.8, .22, 120, 700))
    add(M["JUMP"] + .05, whoosh(.35, .3, 300, 2200))
    add(M["JUMP"] + .17, thud(90, .06, .6, .2))
    x = X(M["LAND"] - M["S9"])
    add(M["S9"], band(len(x), 300, 1500, 14) * (x / x[-1]) ** 1.5 * .17)
    add(M["S9"], np.sin(2 * np.pi * np.cumsum(1500 - 1150 * x / x[-1]) / SR) * .045 * np.minimum(1, x / .1))
    add(M["LAND"], thud(62, .13, 1.3, .1, 300, 900), 0, .1)
    add(M["LAND"], whoosh(.35, .3, 200, 1200))
    x = X(.5)
    add(M["LAND"] + .06, .2 * np.sin(2 * np.pi * np.cumsum(190 + 130 * np.sin(x * 34) * np.exp(-x * 5)) / SR) * np.exp(-x * 7))
    # ---- purring that turns into a growl
    x = X(total - M["LAND"] - .5)
    f = np.interp(x, [0, 1.6, 3, x[-1]], [24, 24, 30, 44])
    puls = np.maximum(0, np.sin(2 * np.pi * np.cumsum(f) / SR)) ** 2
    add(M["LAND"] + .5, band(len(x), 90, 420, 15) * puls * np.interp(x, [0, .4, 1.5, 2.2, x[-1]], [0, .22, .24, .38, .7]) * np.interp(x, [0, 1.1, 1.7, x[-1]], [1, 1, 1.1, 1.1]))
    add(M["EYE"], thud(48, .25, 1.3, 0), 0, .4)
    add(M["BOTH"], thud(41, .3, 1.5, 0), 0, .4)
    # room
    d = .9
    ir = rg.normal(size=(int(d * SR), 2)) * np.exp(-X(d) * 7)[:, None]
    L = n + len(ir)
    W = np.fft.rfft(wet, L)
    for c in (0, 1):
        o[:, c] += np.fft.irfft(W * np.fft.rfft(ir[:, c], L), L)[:n] * .05
    o[-int(.02 * SR):] *= np.linspace(1, 0, int(.02 * SR))[:, None]
    o = np.tanh(o * 1.1)
    return (o / np.abs(o).max() * .85).astype(np.float32)
