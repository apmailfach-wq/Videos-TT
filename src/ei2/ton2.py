"""Sound of the second egg film: gags, surf guitar, the cat. Instruments come from src/ei/ton.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ei"))
from ton import SR, X, band, bass, crunch, pluck, rg, thud, voice, whoosh  # noqa: E402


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
    say = lambda t, *a, **k: add(t, voice(*a, **k), 0, .16)
    sweep = lambda t, f0, f1, d, g, e=6: add(t, g * np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, int(d * SR))) / SR) * np.exp(-X(d) * e) * np.minimum(1, X(d) / .004))
    # ---- the friend and the pan (as in the first version)
    add(.02, voice([900, 1250, 1150], .3, .15, ([500, 900], [1500, 1700])))
    add(.36, voice([1150, 1500, 1600, 1500], .42, .24, ([700, 1000], [1500, 1900]), 11, .05))
    add(M["CRK"], crunch(.3, .5, 4, 22), 0, .2)
    add(M["CRK"], thud(210, .05, .8, .8), 0, .2)
    add(M["CRK"], thud(1900, .05, .18, 0), 0, .5)
    add(M["CRK"] + .42, thud(120, .05, .5, .2))
    x = X(3.0)
    add(M["CRK"] + .45, band(len(x), 3000, 11000, 9) * (.55 + .45 * np.clip(band(len(x), 18, 60, 8), -1, 2)) * np.minimum(1, x / .06) * np.interp(x, [0, .6, 1.3, 3.], [1, .8, .35, 0]) * .085)
    for k in range(7):
        add(1.75 + k * .085, pluck(440 * 2 ** (k % 2 / 12), .25, .08 + .012 * k))
    say(1.77, [780, 700], .22, .13, (500, 1300))
    say(2.1, [900, 1500, 1600], .28, .26, ([600, 1000], [1500, 2000]), 12, .05)
    # ---- empty cup: fingers tap, a question mark in the bass
    for k in range(5):
        add(M["S2"] + .16 + k * .11, thud(330 + 40 * (k % 2), .018, .25, .6, 1500, 5000))
    for j, f in enumerate((110., 138.6, 196.)):
        add(M["S2"] + .2 + j * .16, bass(f, .3, .4), 0, .2)
    # ---- tiptoe music: he is a tomato
    def sneak(a, b, g=1.):
        t, k, n = a, 0, [146.8, 0, 220., 0, 174.6, 0, 220., 207.7]
        while t < b - .02:
            if n[k % 8]:
                add(t, pluck(n[k % 8] * 2, .3, .2 * g, .5), .2 * (-1) ** k)
            if k % 4 == 0:
                add(t, bass(n[0] / 2, .3, .42 * g))
            if k % 2:
                add(t, band(int(.04 * SR), 6000, 12000, k) * np.exp(-X(.04) / .01) * .03 * g)
            t += .135
            k += 1
    sneak(M["HIDE"], M["P2"])
    x = X(1.12)                                              # he whistles
    f = np.interp(x, [0, .17, .2, .37, .4, .6, .64, .8, .84, 1.12], [1480, 1480, 1865, 1865, 2217, 2100, 1865, 1865, 1480, 1400])
    wh = np.sin(2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * 6 * x))) / SR) + .1 * band(len(x), 1500, 3000, 21)
    add(M["HIDE"] + .04, wh * .11 * (.25 + .75 * np.abs(np.sin(np.pi * x / .2)) ** .4) * np.minimum(1, (1.12 - x) / .05), 0, .3)
    for p, f in ((M["P1"], 300), (M["P2"], 330)):            # squeeze, squeeze
        sweep(p, f, f * 1.9, .16, .22, 9)
        add(p, thud(110, .05, .6, .15, 400, 1500))
    t, k = M["P2"] + .2, 0                                   # everything stops but his heart
    while t < M["LIFT"]:
        add(t, thud(58, .07, .8, 0))
        add(t + .11, thud(50, .06, .5, 0))
        t += .29
    for k in range(3):
        sweep(M["P3"] + .1 + k * .21, 900 + 120 * k, 1500 + 120 * k, .1, .13, 9)
    say(M["P3"] + .02, [1500, 1550], .07, .14, (500, 1900))
    add(M["LIFT"], whoosh(.35, .16, 300, 1500))
    say(M["PHEW"] + .02, [1150, 900, 760], .34, .17, ([900, 600], [1700, 1200]))
    for j, f in enumerate([587.3, 740., 880.]):
        add(M["PHEW"] + .08 + j * .08, pluck(f, .6, .13, .45), 0, .3)
    add(M["TIP"], thud(420, .05, .7, .6, 2000, 7000), .3, .25)
    add(M["TIP"] + .05, whoosh(.35, .09, 3000, 9000))
    say(M["TIP"] + .27, [900, 1150], .15, .17, (700, 1500))
    say(M["TIP"] + .45, [1100, 1500], .2, .22, (800, 1700))
    add(M["TIP"] + .5, whoosh(.3, .12, 1500, 5000))
    add(M["ACHOO"] - .02, band(int(.28 * SR), 1800, 9000, 23) * np.exp(-X(.28) * 14) * .6, 0, .3)
    say(M["ACHOO"] - .02, [1900, 1300, 800], .3, .42, ([1000, 500], [2100, 1100]))
    sweep(M["ACHOO"] + .02, 500, 2200, .35, .15, 5)
    # ---- run
    say(M["CATCH"], [1400, 1900, 1700], .32, .26, (950, 2000), 13, .05)
    for j, s in enumerate(M["steps"]):
        add(s, thud(520 + 60 * (j % 2), .016, .22, .5, 2500, 7000), .1 * (-1) ** j)
    add(M["GRAB"] - .18, whoosh(.24, .25, 250, 1500))
    add(M["GRAB"], thud(82, .1, 1.1, .3, 600, 2500))
    A, t, k = [220., 261.6, 329.6, 261.6, 246.9, 311.1, 370., 311.1], M["RUN"] + .03, 0
    while t < M["SLIP"] - .03:
        add(t, pluck(A[k % 8] * 2, .3, .19, .55), .25 * (-1) ** k)
        if k % 2 == 0:
            add(t, bass(A[k // 8 * 4 % 8] / 2, .28, .36))
        t += .137
        k += 1
    say(M["CHASE"] + .1, [1100, 1450, 1200], .3, .2, ([800, 1000], [1600, 1900]), 14, .05)
    # ---- surf: slide, then twang guitar
    sweep(M["SLIP"], 1700, 500, .3, .2, 3)
    say(M["SLIP"], [1300, 2000, 1500], .36, .26, (950, 1900), 15, .08)
    x = X(M["BUMP"] - M["SLIP"])
    add(M["SLIP"], band(len(x), 500, 2600, 24) * .05 * np.minimum(1, x / .1))
    t, k, gt = M["SLIP"] + .3, 0, [329.6, 329.6, 392., 440., 440., 392., 493.9, 440., 329.6, 392.]
    while t < M["HIT"] - .05:
        for d in (0, .065):
            add(t + d, pluck(gt[k % 10], .35, .2, .72), .15, .4)
        if k % 2 == 0:
            add(t, bass(82.4, .25, .45))
        add(t, band(int(.05 * SR), 4000, 11000, k) * np.exp(-X(.05) / .014) * .06)
        t += .13
        k += 1
    say(M["SLIP"] + .4, [1000, 1500, 1700, 1500], .4, .26, ([600, 1000], [1900, 2100]), 7, .03)
    for j, c in enumerate(M["CH"]):
        add(c - .14, whoosh(.15, .25, 900, 5000, 6))
        add(c, thud(150, .05, .95, .9, 1500, 6000))
        add(c, sum(thud(f, .09, .07, 0)[:int(.4 * SR)] for f in (2950, 4710, 6130)), .1, .4)
    say(M["KNIFE"] + .12, [1500, 1950, 1800], .5, .27, (950, 2000), 13, .06)
    add(M["HIT"] + .02, crunch(.35, .55, 31, 16), 0, .3)
    say(M["CRASH"] - .05, [1700, 2000], .36, .24, (1000, 2000), 14, .05)
    add(M["BUMP"], thud(64, .14, 1.25, .1, 300, 900))
    add(M["BUMP"], whoosh(.3, .25, 200, 1200))
    sweep(M["BUMP"] + .03, 210, 340, .35, .2, 6)
    say(M["BUMP"] + .42, [800, 1050], .16, .13, (450, 1300))
    # ---- safe: music box, purring
    for j, f in enumerate([523.3, 659.3, 784., 1046.5, 784., 659.3, 784., 1046.5]):
        add(M["HUG"] + .03 + j * .135, pluck(f * 2, .8, .12, .35), .2 * (-1) ** j, .4)
    for f in (130.8, 196., 261.6):
        add(M["HUG"] + .03, pluck(f, 1.2, .1, .5), 0, .3)
    say(M["HUG"] + .15, [900, 1000, 860], .6, .13, (480, 1250), 6, .03)
    for a, d, g, f in ((M["BUMP"] + .5, M["LOOK"] + .1 - M["BUMP"] - .5, .3, 25), (M["STOP"] + .2, M["BACK"] - M["STOP"] - .2, .17, 24)):
        x = X(d)
        add(a, band(len(x), 90, 420, 15) * np.maximum(0, np.sin(2 * np.pi * f * x)) ** 2 * g * np.minimum(1, x / .25) * np.minimum(1, (d - x) / .12))
    # ---- the look
    add(M["LOOK"] + .08, pluck(1568, .25, .1))
    say(M["LOOK"] + .28, [1100, 820], .17, .14, (500, 1300))
    add(M["STARE"], thud(48, .25, 1.2, 0), 0, .4)
    add(M["STARE"] + .38, thud(41, .3, 1.4, 0), 0, .4)
    x = X(.85)
    for f in (233.1, 246.9, 466.2):
        add(M["STARE"] + .02, sum(np.sin(2 * np.pi * f * h * x) / h for h in (1, 2, 3)) * .035 * (x / .85) ** 1.5 * np.minimum(1, (.85 - x) / .02), 0, .2)
    # ---- shove by shove
    for j, q in enumerate(M["N"]):
        x = X(.32)
        fr = 620 + 130 * j
        add(q - .02, (np.sin(2 * np.pi * np.cumsum(fr + 160 * np.sin(x * 60) + 300 * x) / SR) + .5 * band(len(x), 900, 2600, 30 + j)) * .1 * np.sin(np.pi * np.minimum(1, x / .32)) ** .6)
        add(q - .05, thud(95, .05, .5, .15, 400, 1500))
        say(q, [1350 + 130 * j, 1000 + 130 * j], .13, .24, (700, 1300))
        say(q + .17, [1350 + 130 * j, 950 + 130 * j], .15, .24, (700, 1300))
        add(q - .3, bass(73.4 * 2 ** (j / 12), .35, .5))
        add(q - .05, bass(103.8 * 2 ** (j / 12), .35, .45))
    say(M["STOP"] + .08, [1500, 1480], .1, .12, (500, 1900))
    for j, f in enumerate([1046.5, 784., 659.3, 523.3]):     # all is well
        add(M["AWAY"] + .1 + j * .16, pluck(f, .7, .13, .4), 0, .35)
    say(M["SIGH"] + .05, [1200, 900, 760], .4, .18, ([900, 600], [1700, 1200]))
    add(M["BACK"] - .22, pluck(1864.7, .2, .1))
    add(M["BACK"], bass(69.3, .6, .7), 0, .3)
    say(M["BACK"] + .3, [900, 1000], .14, .13, (480, 1400), 16, .05)
    sweep(M["BOOP"] + .02, 420, 1150, .22, .3, 9)
    add(M["BOOP"] + .02, thud(130, .05, .8, .2))
    x = X(1.1)
    say(M["BOOP"] + .08, [1500, 2100, 1900, 1400, 950], 1.1, .34, ([1000, 900], [2000, 1500]), 8, .05)
    add(M["BOOP"] + .15, .05 * np.sin(2 * np.pi * np.cumsum(1700 - 1100 * x / 1.1) / SR) * np.minimum(1, (1.1 - x) / .1))
    m = X(.55)                                               # and she says: meow
    mf = np.interp(m, [0, .12, .3, .55], [520, 690, 640, 430])
    v = np.interp(m, [0, .15, .35, .55], [500, 1150, 1000, 500])
    ph = 2 * np.pi * np.cumsum(mf) / SR
    add(19.62, sum((np.exp(-((h * mf - v) / 330) ** 2) + .5 * np.exp(-((h * mf - 2500) / 500) ** 2) + .05) * np.sin(h * ph) for h in range(1, 10)) * .3 * np.minimum(1, m / .05) * np.minimum(1, (.55 - m) / .15), 0, .3)
    for j, f in enumerate((110., 155.6, 220.)):
        add(19.12, pluck(f, 1.2, .25, .6), 0, .3)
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
