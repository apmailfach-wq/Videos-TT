// Soft shapes from distance functions: hand, cat. nets(f, lo, hi, h, colour) -> smooth mesh
import * as T from 'three';
export const V = (...a) => new T.Vector3(...a), c01 = x => Math.max(0, Math.min(1, x)), mix = (a, b, k) => a + (b - a) * k, sm = x => { x = c01(x); return x * x * (3 - 2 * x); }, out = x => 1 - (1 - c01(x)) ** 3, mixv = (a, b, k) => a.map((x, i) => mix(x, b[i], k)), rnd = s => { const x = Math.sin(s * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };
export const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; };
// capsule whose radius changes from r to s
export const cap = (x, y, z, a, b, r, s) => { const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], px = x - a[0], py = y - a[1], pz = z - a[2], k = c01((px * ux + py * uy + pz * uz) / (ux * ux + uy * uy + uz * uz + 1e-9)); return Math.hypot(px - ux * k, py - uy * k, pz - uz * k) - (r + (s - r) * k); };
export const ell = (x, y, z, c, r) => { const a = (x - c[0]) / r[0], b = (y - c[1]) / r[1], d = (z - c[2]) / r[2], k = Math.hypot(a, b, d); return (k - 1) * Math.min(r[0], r[1], r[2]); };
export function nets(f, lo, hi, h, colour, extra) {
  const n = [0, 1, 2].map(i => Math.ceil((hi[i] - lo[i]) / h) + 1), [X, Y, Z] = n, g = new Float32Array(X * Y * Z), id = new Int32Array(X * Y * Z).fill(-1), I = (i, j, k) => i + X * (j + Y * k), p = [], ix = [];
  for (let k = 0; k < Z; k++) for (let j = 0; j < Y; j++) for (let i = 0; i < X; i++) g[I(i, j, k)] = f(lo[0] + i * h, lo[1] + j * h, lo[2] + k * h);
  const E = []; for (let a = 0; a < 8; a++) for (const b of [1, 2, 4]) if (!(a & b)) E.push([a, a | b]);
  for (let k = 0; k < Z - 1; k++) for (let j = 0; j < Y - 1; j++) for (let i = 0; i < X - 1; i++) {
    const q = []; let neg = 0; for (let a = 0; a < 8; a++) { q[a] = g[I(i + (a & 1), j + (a >> 1 & 1), k + (a >> 2))]; neg += q[a] < 0; } if (!neg || neg === 8) continue;
    let sx = 0, sy = 0, sz = 0, c = 0; for (const [a, b] of E) if (q[a] < 0 !== q[b] < 0) { const t = q[a] / (q[a] - q[b]); sx += (a & 1) + ((b & 1) - (a & 1)) * t; sy += (a >> 1 & 1) + ((b >> 1 & 1) - (a >> 1 & 1)) * t; sz += (a >> 2) + ((b >> 2) - (a >> 2)) * t; c++; }
    id[I(i, j, k)] = p.length / 3; p.push(lo[0] + (i + sx / c) * h, lo[1] + (j + sy / c) * h, lo[2] + (k + sz / c) * h); }
  const quad = (a, b, c, d, r) => r ? ix.push(a, b, c, a, c, d) : ix.push(a, c, b, a, d, c);
  for (let k = 1; k < Z - 1; k++) for (let j = 1; j < Y - 1; j++) for (let i = 1; i < X - 1; i++) { const s = g[I(i, j, k)] < 0;
    if (s !== g[I(i + 1, j, k)] < 0) quad(id[I(i, j - 1, k - 1)], id[I(i, j, k - 1)], id[I(i, j, k)], id[I(i, j - 1, k)], s);
    if (s !== g[I(i, j + 1, k)] < 0) quad(id[I(i - 1, j, k - 1)], id[I(i - 1, j, k)], id[I(i, j, k)], id[I(i, j, k - 1)], s);
    if (s !== g[I(i, j, k + 1)] < 0) quad(id[I(i - 1, j - 1, k)], id[I(i, j - 1, k)], id[I(i, j, k)], id[I(i - 1, j, k)], s); }
  const m = p.length / 3, N = new Float32Array(m * 3), C = colour && new Float32Array(m * 3), e = h * .6, x = extra && new Float32Array(m);
  for (let i = 0; i < m; i++) { let a = p[3 * i], b = p[3 * i + 1], c = p[3 * i + 2], d = f(a, b, c), u = f(a + e, b, c) - f(a - e, b, c), v = f(a, b + e, c) - f(a, b - e, c), w = f(a, b, c + e) - f(a, b, c - e), l = Math.hypot(u, v, w) || 1; u /= l; v /= l; w /= l; p[3 * i] = a - u * d * .8; p[3 * i + 1] = b - v * d * .8; p[3 * i + 2] = c - w * d * .8; N.set([u, v, w], 3 * i); if (C) C.set(colour(a, b, c, u, v, w), 3 * i); if (x) x[i] = extra(a, b, c); }
  const G = new T.BufferGeometry(); G.setAttribute('position', new T.Float32BufferAttribute(p, 3)); G.setAttribute('normal', new T.BufferAttribute(N, 3)); if (C) G.setAttribute('color', new T.BufferAttribute(C, 3)); if (x) G.setAttribute('len', new T.BufferAttribute(x, 1)); G.setIndex(ix); return G;
}
