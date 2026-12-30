"""Gemeinsames Timing (Bild, Ton, Overlay). 100 BPM, alles auf dem Beat, nahtloser Loop."""
FPS = 30
BEAT = 0.6
CUTS = 14
CUT0 = 2 * BEAT            # erster Schnitt
CUT_LEN = 2 * BEAT         # ein Schnitt = 2 Beats
SWEEP = 0.80               # davon schneidet das Messer
REVEAL = 30 * BEAT         # Bild wird scharf
FLIP = 34 * BEAT           # Wuerfel-Welle
POSTER = 37 * BEAT
MERGE = 46 * BEAT          # zurueck zum Block
END = 48 * BEAT
FRAMES = round(END * FPS)

# Sprachaufnahme stimme.mp3: (Quelle von, bis, Start im Video)
VOICE = [(0.10, 2.80, 0.10), (3.90, 5.55, 18.35), (6.10, 11.52, 20.30)]
PROST = 18.40
JA, NEIN = 20.30 + 8.00 - 6.10, 20.30 + 9.12 - 6.10      # 'feiern' / 'boellern'


def grid(level):
    return 2 ** ((level + 1) // 2), 2 ** (level // 2)


def cut_times(c):
    """Achse (0=x, 1=y) und Zeitpunkt je Schnittlinie von Schnitt c (0-basiert)."""
    axis = c % 2
    n = grid(c)[axis]
    s = CUT0 + c * CUT_LEN + 0.12
    return axis, [s + SWEEP * (i + .5) / n for i in range(n)]


def cubes(t):
    if t >= MERGE:
        p = min(1, (t - MERGE) / 0.8)
        return 2 ** round(CUTS * (1 - p))
    total = 1
    for c in range(CUTS):
        ax, ts = cut_times(c)
        done = sum(x <= t for x in ts)
        if not done:
            break
        nx, ny = grid(c)
        total = nx * ny + done * (ny if ax == 0 else nx)
    return total


def cuts(t):
    if t >= MERGE:
        return round(CUTS * (1 - min(1, (t - MERGE) / 0.8)))
    return sum(cut_times(c)[1][0] <= t for c in range(CUTS))
