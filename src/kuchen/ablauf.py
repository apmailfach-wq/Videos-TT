FPS = 30; END = 17.0; FRAMES = 510; BEAT = .5; R = 3.0; CUT = 1.5          # 5 Runden je 3 s, Messer trifft bei 1,5 s
ITEMS = ('wuerfel', 'gold', 'flasche', 'ball', 'messer'); REAL = (False, True, False, False, False)
def runde(t): i = min(4, int(t / R)); return i, t - i * R
