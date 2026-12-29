// Weiche "Knetfiguren": Formen als Distanzfunktion, daraus ein glattes Netz (Surface Nets).
import * as THREE from 'three';

const mix = (a, b, t) => a + (b - a) * t;
export const ell = (cx, cy, cz, rx, ry, rz) => (x, y, z) => {
  const a = (x - cx) / rx, b = (y - cy) / ry, c = (z - cz) / rz;
  const k0 = Math.hypot(a, b, c), k1 = Math.hypot(a / rx, b / ry, c / rz);
  return k1 < 1e-6 ? -Math.min(rx, ry, rz) : (k0 * (k0 - 1)) / k1;
};
export const cap = (a, b, ra, rb = ra) => {
  const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
  const dd = d[0] ** 2 + d[1] ** 2 + d[2] ** 2 || 1;
  return (x, y, z) => {
    const px = x - a[0], py = y - a[1], pz = z - a[2];
    const t = Math.min(1, Math.max(0, (px * d[0] + py * d[1] + pz * d[2]) / dd));
    return Math.hypot(px - d[0] * t, py - d[1] * t, pz - d[2] * t) - mix(ra, rb, t);
  };
};
export const uni = (k, ...fs) => (x, y, z) => {
  let d = fs[0](x, y, z);
  for (let i = 1; i < fs.length; i++) {
    const e = fs[i](x, y, z);
    const h = Math.max(k - Math.abs(d - e), 0) / k;
    d = Math.min(d, e) - h * h * k * 0.25;
  }
  return d;
};
export const sub = (k, f, g) => (x, y, z) => {
  const d = f(x, y, z), e = -g(x, y, z);
  const h = Math.max(k - Math.abs(d - e), 0) / k;
  return Math.max(d, e) + h * h * k * 0.25;
};

export function netz(f, lo, hi, step) {
  const n = [0, 1, 2].map((i) => Math.ceil((hi[i] - lo[i]) / step) + 1);
  const [nx, ny, nz] = n;
  const val = new Float32Array(nx * ny * nz);
  const id = (i, j, k) => i + nx * (j + ny * k);
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++)
    val[id(i, j, k)] = f(lo[0] + i * step, lo[1] + j * step, lo[2] + k * step);
  const vid = new Int32Array(nx * ny * nz).fill(-1);
  const pos = [], nor = [], idx = [];
  for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
    let c = 0, sx = 0, sy = 0, sz = 0;
    const v = (a, b, d) => val[id(i + a, j + b, k + d)];
    const edge = (a, b) => {
      const p = v(...a), q = v(...b);
      if (p < 0 === q < 0) return;
      const t = p / (p - q);
      sx += mix(a[0], b[0], t); sy += mix(a[1], b[1], t); sz += mix(a[2], b[2], t); c++;
    };
    for (const u of [0, 1]) for (const w of [0, 1]) {
      edge([0, u, w], [1, u, w]); edge([u, 0, w], [u, 1, w]); edge([u, w, 0], [u, w, 1]);
    }
    if (!c) continue;
    const x = lo[0] + (i + sx / c) * step, y = lo[1] + (j + sy / c) * step, z = lo[2] + (k + sz / c) * step;
    const e = step * 0.5;
    const g = [f(x + e, y, z) - f(x - e, y, z), f(x, y + e, z) - f(x, y - e, z), f(x, y, z + e) - f(x, y, z - e)];
    const l = Math.hypot(...g) || 1;
    vid[id(i, j, k)] = pos.length / 3;
    pos.push(x, y, z); nor.push(g[0] / l, g[1] / l, g[2] / l);
  }
  const quad = (a, b, c, d, flip) => {
    if (a < 0 || b < 0 || c < 0 || d < 0) return;
    if (flip) idx.push(a, c, b, a, d, c); else idx.push(a, b, c, a, c, d);
  };
  for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
    const s = val[id(i, j, k)] < 0;
    if (s !== val[id(i + 1, j, k)] < 0)
      quad(vid[id(i, j - 1, k - 1)], vid[id(i, j, k - 1)], vid[id(i, j, k)], vid[id(i, j - 1, k)], !s);
    if (s !== val[id(i, j + 1, k)] < 0)
      quad(vid[id(i - 1, j, k - 1)], vid[id(i - 1, j, k)], vid[id(i, j, k)], vid[id(i, j, k - 1)], !s);
    if (s !== val[id(i, j, k + 1)] < 0)
      quad(vid[id(i - 1, j - 1, k)], vid[id(i, j - 1, k)], vid[id(i, j, k)], vid[id(i - 1, j, k)], !s);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setIndex(idx);
  return g;
}
