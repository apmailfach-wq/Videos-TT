"""Kugel-Physik (PBD, numba) -> build/sim.npz. Erst rechnen, wo jede Kugel landet, dann faerben."""
import numpy as np, numba as nb, timeline as T, os
H = os.path.dirname(os.path.abspath(__file__)); D = T.D; SUB = 14; IT = 5


@nb.njit(cache=True, fastmath=True)
def solve(p, act, n, D, x0, x1, y0, y1, it):
    nx = int((x1 - x0) / D) + 4; ny = int(9.0 / D) + 4
    head = np.full(nx * ny, -1, np.int32); nxt = np.empty(n, np.int32); cell = np.empty(n, np.int32)
    for i in range(n):
        if not act[i]: continue
        cx = min(max(int((p[i, 0] - x0) / D) + 1, 1), nx - 2); cy = min(max(int((p[i, 1] - y0) / D) + 1, 1), ny - 2)
        c = cy * nx + cx; cell[i] = c; nxt[i] = head[c]; head[c] = i
    for k in range(it):
        for q in range(n):
            i = q if k % 2 == 0 else n - 1 - q
            if not act[i]: continue
            c = cell[i]
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    j = head[c + dy * nx + dx]
                    while j >= 0:
                        if j != i:
                            ax = p[i, 0] - p[j, 0]; ay = p[i, 1] - p[j, 1]; r2 = ax * ax + ay * ay
                            if r2 < D * D and r2 > 1e-12:
                                r = np.sqrt(r2); s = .5 * (D - r) / r; ax *= s; ay *= s
                                p[i, 0] += ax; p[i, 1] += ay; p[j, 0] -= ax; p[j, 1] -= ay
                        j = nxt[j]
            r = D / 2
            if p[i, 0] < x0 + r: p[i, 0] = x0 + r
            if p[i, 0] > x1 - r: p[i, 0] = x1 - r
            if p[i, 1] < y0 + r: p[i, 1] = y0 + r
            if p[i, 1] > y1 - r: p[i, 1] = y1 - r


def run():
    rng = np.random.default_rng(5); n = T.N; p = np.zeros((n, 2)); p[:, 1] = 50; v = np.zeros((n, 2)); act = np.zeros(n, bool)
    birth = np.sort(T.POUR + (T.POUR_END - T.POUR) * rng.random(n)); birth[:140] = np.sort(rng.uniform(T.POP, T.POP + .02, 140))
    F0, F1 = int(T.POP * T.FPS), int(T.FLY * T.FPS) + 1
    out = np.full((F1, n, 2), np.nan, 'f4'); h0 = 1 / T.FPS / SUB; blasts = list(T.BLASTS)
    wk = -1; bx = [-.9, .95, -.1, .3]
    for f in range(F0, F1):
        for s in range(SUB):
            t = f / T.FPS + s * h0; sl = .22 if T.POP + .1 < t < T.POUR else 1.; h = h0 * sl       # Zeitlupe nach dem Knall
            m, dr = T.mouth(t); new = (~act) & (birth <= t); k = new.sum()
            if k:
                per = np.array([-dr[1], dr[0]]); act |= new
                p[new] = m + per * rng.uniform(-.17, .17, k)[:, None] + dr * rng.uniform(0, .25, k)[:, None]
                v[new] = dr * rng.uniform(5.5, 8.5, k)[:, None] + rng.normal(0, .75, (k, 2))
            if blasts and t >= blasts[0]:
                i = len(T.BLASTS) - len(blasts); blasts.pop(0); c = np.array([bx[i], T.FLOOR - .15]); d = p - c; r = np.linalg.norm(d, axis=1)
                q = (15.5 * np.exp(-(r / 2.3) ** 2))[:, None]; v += act[:, None] * (d / r[:, None] * q + rng.normal(0, 1.9, (n, 2)) * q / 9)
            if T.BLASTS[0] <= t < T.BLASTS[-1] + .75:                      # Turbulenz: Boeller wirbeln alles durcheinander
                key = int((t - T.BLASTS[0]) / (T.BEAT / 2))
                if key != wk: wk = key; r2 = np.random.default_rng(100 + key); KX = r2.integers(1, 3, 3); KY = r2.integers(1, 3, 3); PH = r2.uniform(-.5, .5, 3); AM = r2.choice([-1, 1], 3) * r2.uniform(.6, 1, 3)
                X = (p[:, 0] / T.W + .5) * np.pi; Y = (p[:, 1] - T.FLOOR) / (T.TOP - T.FLOOR) * np.pi; ux = 0; uy = 0
                for a_, b_, c_, g_ in zip(KX, KY, PH, AM):
                    ux = ux + g_ * b_ * np.sin(a_ * X) * np.cos(b_ * Y + c_); uy = uy - g_ * a_ * np.cos(a_ * X) * np.sin(b_ * Y + c_)
                v += act[:, None] * (np.c_[ux, uy] * 6.5 - v) * min(1, 16 * h) + rng.normal(0, .5, (n, 2)) * act[:, None]
            v[:, 1] -= 9.8 * h
            if T.BLASTS[-1] + 1.1 < t < T.REVEAL - .25: v[act] += rng.normal(0, .035, (act.sum(), 2))       # Ruetteln glaettet den Haufen
            old = p.copy(); p[act] += v[act] * h
            top = 9. if t < T.POUR_END + .3 else T.TOP
            solve(p, act, n, D, -T.W / 2, T.W / 2, T.FLOOR, top, IT)
            v = (p - old) / h; v *= .9985; sp = np.linalg.norm(v, axis=1); v[sp > 13] *= (13 / sp[sp > 13])[:, None]
        out[f][act] = p[act]
    np.savez(f'{H}/build/sim.npz', p=out)
    return out


if __name__ == '__main__':
    o = run(); e = o[-1]; print('oben', np.percentile(e[:, 1], [50, 95, 99, 100]), 'nan', np.isnan(e).sum(), 'Bewegung', np.abs(o[-1] - o[int(T.REVEAL * 30)]).max())
