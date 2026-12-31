"""Gemeinsames Timing. 100 BPM, nahtloser Loop."""
import numpy as np
FPS = 30; BEAT = .6
POP = 3 * BEAT; POUR = 5 * BEAT; POUR_END = 17 * BEAT
BLASTS = [18 * BEAT, 19 * BEAT, 20 * BEAT, 21 * BEAT]
REVEAL = 24 * BEAT; FLY = 29 * BEAT; FORM = 32 * BEAT; SUCK = 36.5 * BEAT; PLUG = 39 * BEAT; END = 40 * BEAT
FRAMES = round(END * FPS)
W, FLOOR, TOP, D = 4.0, -2.5, 2.3, 4 / 70          # Kasten innen, Kugeldurchmesser
N = 5500


VOICE = [(0.0, 4.143, 0.05), (4.343, 6.758, 14.0), (6.958, 8.424, 16.6), (8.624, 11.757, 18.5), (11.957, 13.713, 21.65)]


def mouth(t):
    """Flaschenhals-Oeffnung und Blickrichtung (Ebene x/y)."""
    a = np.radians(-58); x = -.45
    if POUR <= t < POUR_END + .3:
        x += .85 * np.sin((t - POUR) * 2 * np.pi / 2.4) * min(1, (t - POUR) / .6) * min(1, max(0, (POUR_END + .3 - t) / .6))
    return np.array([x, 2.55]), np.array([np.cos(a), np.sin(a)])
