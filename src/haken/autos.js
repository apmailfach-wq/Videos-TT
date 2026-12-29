// Modern bodies for Mutter's and Opa's car, lofted from one cross section: rounded nose and tail, black cladding, alloys, LED lights, slim dark pillars. Front = -z
import * as W from './world.js';
const {T, M, box, rod, mesh, label} = W, V = (...a) => new T.Vector3(...a), N = {ink: false}, DK = 0x1a1c24, DI = 0x1d1f28;
const curve = (p, n) => new T.CatmullRomCurve3(p.map(([x, y]) => V(x, y, 0)), false, 'centripetal').getPoints(n).map(q => [q.x, q.y]);
const SIDE = curve([[.79, .22], [.865, .31], [.893, .46], [.902, .64], [.888, .78], [.862, .9], [.822, .98]], 22), HOOD = curve([[.822, .98], [.76, 1.012], [.6, 1.02], [.3, 1.035], [0, 1.04]], 14);
const Z0 = -1.06, Z1 = 1.74, END = 2.13;
// the section at z: the bonnet falls towards the front, the body gets narrower at both ends
export function at(x, y, z) { const f = Math.max(0, Z0 - z) / 1.07, h = .98 - .1 * f ** 1.5, w = 1 - .085 * Math.max(0, (Math.abs(z) - 1.05) / 1.05) ** 2; return [x * w, .22 + (y - .22) * (h - .22) / .76, z]; }
function skin(rows, flip) {      // rows of points -> surface
  const n = rows[0].length, g = new T.BufferGeometry(), I = []; g.setAttribute('position', new T.Float32BufferAttribute(rows.flat(2), 3)); for (let i = 0; i + 1 < rows.length; i++) for (let j = 0; j + 1 < n; j++) { const a = i * n + j, b = a + n; flip ? I.push(a, b, a + 1, b, b + 1, a + 1) : I.push(a, a + 1, b, b, a + 1, b + 1); }
  g.setIndex(I); g.computeVertexNormals(); return g;
}
const span = (a, b, n) => Array.from({length: n + 1}, (_, i) => a + (b - a) * i / n);
function end(s) {      // nose (s -1) or tail (s 1), closed and rounded
  const half = [...SIDE, ...HOOD.slice(1)], ring = [...half, ...half.slice(0, -1).reverse().map(([x, y]) => [-x, y]), half[0]], R = .2, rows = span(s < 0 ? Z0 : Z1, s * (END - R), 12).map(z => ring.map(([x, y]) => at(x, y, z)));
  for (let i = 1; i <= 9; i++) { const a = i / 9 * 1.36, k = Math.cos(a) ** .17, z = s * (END - R + R * Math.sin(a)); rows.push(ring.map(([x, y]) => { const p = at(x, y, z); return [p[0] * k, .56 + (p[1] - .56) * k, p[2]]; })); }
  const L = rows.at(-1); for (const k of [.8, .5, .2, 0]) rows.push(L.map(p => [p[0] * k, .56 + (p[1] - .56) * k, s * (END + .02 * (1 - k * k))])); return skin(rows, s < 0);
}
// a strip that lies on nose or tail: x from a to b, height y0(x)..y1(x)
const sideX = y => { for (let i = 1; i < SIDE.length; i++) if (SIDE[i][1] >= y) { const [a, b] = [SIDE[i - 1], SIDE[i]], k = (y - a[1]) / (b[1] - a[1]); return a[0] + (b[0] - a[0]) * k; } return SIDE.at(-1)[0]; };
function depth(s, x, y) {      // z of the skin at (x, y)
  const R = .2; let best = END + .015; for (let i = 0; i <= 60; i++) { const a = 1.36 * (1 - i / 60), k = Math.cos(a) ** .17, z = END - R + R * Math.sin(a), h = at(0, .98, s * z)[1], yy = .56 + (y - .56) / k, y0 = .22 + (yy - .22) * .76 / (h - .22), X = at(sideX(Math.min(.98, y0)), 0, s * z)[0] * k; best = i ? z : z + .024 * (1 - Math.min(1, Math.abs(x) / X) ** 2); if (X >= Math.abs(x)) break; } return best;
}
export function strip(p, s, a, b, y0, y1, off, mat) { const n = 24, m = 4, rows = span(a, b, n).map((x, i) => span(0, 1, m).map(j => { const lo = typeof y0 === 'function' ? y0(i / n) : y0, hi = typeof y1 === 'function' ? y1(i / n) : y1, y = lo + (hi - lo) * j; return [x + Math.sign(x) * off * .5, y, s * (depth(s, x, y) + off)]; })); const q = mesh(p, skin(rows, s > 0), mat, 0, 0, 0, N); q.castShadow = false; return q; }
const wall = (s, a, b, y0 = .2, y1 = 1, off = 0, n = 14) => { const Q = SIDE.filter(p => p[1] >= y0 - .001 && p[1] <= y1 + .001); return skin(span(a, b, n).map(z => Q.map(([x, y]) => { const p = at(x + off, y, z); return [s * p[0], p[1], z]; })), s < 0); };
const DOOR = [.08, 1.0];
export function doorSkin(d, color) { const g = wall(1, DOOR[0], DOOR[1], .42, 1); g.translate(-d.position.x, 0, -d.position.z); mesh(d, g, M(color, {soft: 1})); }
function alloy(g, s) {
  g.clear(); const R = {r: [0, 0, Math.PI / 2]}; W.cyl(g, 0x15161b, 0, 0, 0, .36, .22, R); W.cyl(g, 0x3a3e4a, s * .012, 0, 0, .27, .22, {...R, ...N}); W.cyl(g, 0x23252d, s * .016, 0, 0, .245, .22, {...R, ...N});
  for (let i = 0; i < 5; i++) for (const q of [-.13, .13]) { const a = i / 5 * Math.PI * 2; rod(g, 0xd3d8e2, [s * .125, Math.sin(a + q * .6) * .05, Math.cos(a + q * .6) * .05], [s * .118, Math.sin(a + q * 1.5) * .25, Math.cos(a + q * 1.5) * .25], .0125, N); }
  mesh(g, new T.TorusGeometry(.255, .012, 8, 40), 0xd3d8e2, s * .118, 0, 0, {r: [0, Math.PI / 2, 0], ink: false}); W.cyl(g, 0xd3d8e2, s * .02, 0, 0, .05, .22, {...R, ...N});
}
const plate = (p, t, y, z, back) => { box(p, 0xf4f6fa, 0, y, z, .56, .13, .015, .01); const m = new T.Mesh(new T.PlaneGeometry(.54, .115), new T.MeshBasicMaterial({map: label(540, 115, (c, w, h) => { c.fillStyle = '#f4f6fa'; c.fillRect(0, 0, w, h); c.fillStyle = '#1c4fb4'; c.fillRect(0, 0, 44, h); c.fillStyle = '#14151b'; c.font = '800 92px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(t, w / 2 + 20, h / 2 + 5); })})); m.position.set(0, y, z + (back ? .009 : -.009)); if (!back) m.rotation.y = Math.PI; p.add(m); };
// out: the old W.car(); its lamps, wheels and place stay, everything else is new. o.hole: opening of the right rear door, o.roof, o.led 0 | 1
export function modern(out, color, o = {}) {
  const u = out.userData, B = M(color, {soft: 1}), roof = M(o.roof ?? color, {soft: 1}), wheels = u.wheels; [...out.children].forEach(c => { if (!wheels.includes(c) && !c.isSprite) out.remove(c); });
  wheels.forEach(w => { const s = Math.sign(w.position.x); w.position.set(s * .8, .36, w.position.z); alloy(w, s); });
  mesh(out, end(-1), B); mesh(out, end(1), B);
  for (const s of [-1, 1]) {
    if (o.hole && s > 0) { mesh(out, wall(s, Z0, DOOR[0]), B); mesh(out, wall(s, DOOR[1], Z1), B); mesh(out, wall(s, DOOR[0], DOOR[1], .2, .42), B); } else mesh(out, wall(s, Z0, Z1), B);
    for (const [a, b] of o.hole && s > 0 ? [[Z0, DOOR[0]], [DOOR[1], Z1]] : [[Z0, Z1]]) { box(out, DI, s * .765, .62, (a + b) / 2, .03, .72, b - a, .01, N); box(out, DK, s * .8, .985, (a + b) / 2, .07, .022, b - a, .008, N); }
    mesh(out, wall(s, -.92, .92, .2, .345, .012), M(DK, {soft: 1}), 0, 0, 0, N);
    for (const z of [-1.3, 1.3]) { mesh(out, new T.TorusGeometry(.405, .042, 10, 40, Math.PI * 1.12), M(DK, {soft: 1}), s * .868, .36, z, {r: [0, Math.PI / 2, 0], ink: false}).geometry.rotateZ(-.06 * Math.PI); W.cyl(out, 0x0c0d11, s * .845, .37, z, .4, .1, {r: [0, 0, Math.PI / 2], ink: false}); }
    const seam = z => { if (o.hole && s > 0 && z > 0) return; const m = new T.TubeGeometry(new T.CatmullRomCurve3(SIDE.filter(p => p[1] > .35).map(([x, y]) => { const p = at(x + .001, y, z); return V(s * p[0], p[1], z); })), 24, .0045, 6); mesh(out, m, DK, 0, 0, 0, N); }; [-.96, .04, 1.02].forEach(seam);
    for (const z of [-.12, .84]) if (!(o.hole && s > 0 && z > 0)) box(out, color, s * .9, .8, z, .025, .03, .17, .012);
    rod(out, DK, [s * .84, 1.0, -.82], [s * .93, 1.03, -.8], .018, N); const m = box(out, color, s * .99, 1.06, -.8, .17, .12, .09, .04); box(m, 0xaebbd0, 0, 0, .044, .13, .085, .008, .004, N);
    rod(out, DK, [s * .81, .985, -1.07], [s * .67, 1.475, -.28], .026, N); rod(out, DK, [s * .81, .98, .04], [s * .675, 1.475, .1], .03, N); rod(out, DK, [s * .8, .985, 1.76], [s * .66, 1.475, 1.4], .045, N); rod(out, 0xaab2c2, [s * .57, 1.565, -.1], [s * .57, 1.565, 1.3], .013, N); for (const z of [-.1, 1.3]) rod(out, 0xaab2c2, [s * .57, 1.52, z], [s * .57, 1.565, z], .013, N);
    // lights
const LED = M(0xfffaf0, {flat: 1}), RED = M(0xff2a20, {glow: .9}), BK = new T.MeshToonMaterial({color: 0x0f1015, gradientMap: B.gradientMap, side: T.DoubleSide}), dbl = m => { const q = m.clone(); q.side = T.DoubleSide; return q; }, S = (sg, a, b, y0, y1, off, m) => strip(out, sg, s * a, s * b, y0, y1, off, dbl(m));
    S(-1, .4, .84, u => .71 - .012 * u, u => .775 + .035 * Math.min(1, u * 3), .006, BK); S(-1, .46, .835, .778, .8, .012, LED); if (o.led) S(-1, .46, .5, .715, .78, .012, LED); else { S(-1, .5, .6, .722, .758, .012, LED); S(-1, .66, .76, .722, .758, .012, LED); }
    S(-1, 0, .42, .745, .775, .006, BK); if (o.led) S(-1, 0, .47, .778, .79, .009, LED); S(-1, .58, .78, .36, .5, .006, BK);
    S(1, 0, .845, .775, .85, .006, BK); S(1, 0, .84, .8, .828, .012, RED); S(1, .56, .84, .785, .843, .013, RED);
  }
  box(out, DK, 0, .4, -2.125, 1.06, .2, .05, .04, N); for (const q of [-.045, .0, .045]) box(out, 0x4a4f5e, 0, .4 + q, -2.151, .98, .01, .008, .003, N); box(out, 0xb9c0cd, 0, .275, -2.09, .8, .04, .08, .015, N);
  box(out, DK, 0, .34, 2.11, 1.2, .16, .07, .03, N); box(out, 0xb9c0cd, 0, .28, 2.13, .7, .035, .06, .012, N); if (o.sign) { plate(out, o.sign, .56, -2.158); plate(out, o.sign, .6, 2.162, 1); }
  (u.lamps ?? []).forEach((l, i) => l.position.set((i ? 1 : -1) * .66, .77, -2.24));
  // roof with rounded edges, runs out into a spoiler
  const ell = Array.from({length: 41}, (_, i) => { const a = i / 40 * Math.PI * 2, c = Math.cos(a), s = Math.sin(a); return [Math.sign(c) * Math.abs(c) ** .5 * .69, Math.sign(s) * Math.abs(s) ** .7 * .032 + (s > 0 ? .022 * (1 - c * c) : 0)]; });
  const R = span(-.38, 1.62, 26).map((z, i) => { const q = Math.min(1, i / 3), e = Math.min(1, (26 - i) / 3), k = Math.max(.02, Math.sin(Math.min(q, e) * Math.PI / 2)); return ell.map(([x, y]) => [x * (.93 + .07 * k) * (1 - .04 * Math.max(0, z - 1)), 1.488 + y * k + .018 * Math.sin((z + .38) / 2 * Math.PI) - .02 * Math.max(0, z - 1), z]); }); mesh(out, skin(R, false), roof);
  return out;
}
// seats, floor, headliner and panes for a car that is only seen from outside; open: the passenger's window is wound down
export function inside(out, dark = .32, open = true) {
  box(out, 0x2b2e3a, 0, .32, .2, 1.5, .1, 2.6, .02, N); box(out, DI, 0, .86, -.92, 1.5, .22, .3, .06, N); box(out, DI, 0, .5, 1.0, 1.5, .18, .66, .05, N); box(out, DI, 0, .82, 1.36, 1.5, .62, .14, .05, N); for (const s of [-1, 1]) { box(out, DI, s * .38, .84, .36, .46, .8, .13, .05, N); box(out, DI, s * .38, 1.3, .38, .24, .16, .09, .04, N); } box(out, 0x3a3f52, 0, 1.44, .5, 1.2, .02, 1.5, .01, N);
  const gm = new T.MeshBasicMaterial({color: 0x10182a, transparent: true, opacity: dark, depthWrite: false, side: T.DoubleSide}), pane = (...q) => { const e = new T.BufferGeometry(); e.setAttribute('position', new T.Float32BufferAttribute([0, 1, 2, 0, 2, 3].flatMap(i => q[i]), 3)); const m = new T.Mesh(e, gm); m.renderOrder = 2; out.add(m); };
  pane([-.8, .98, -1.08], [.8, .98, -1.08], [.66, 1.47, -.28], [-.66, 1.47, -.28]); pane([-.8, .98, 1.76], [.8, .98, 1.76], [.66, 1.47, 1.4], [-.66, 1.47, 1.4]); for (const s of [-1, 1]) if (s < 0 || !open) pane([s * .81, .98, -1.05], [s * .81, .98, 1.75], [s * .67, 1.47, 1.4], [s * .67, 1.47, -.28]); else pane([.81, .98, .04], [.81, .98, 1.75], [.67, 1.47, 1.4], [.67, 1.47, .1]); return out;
}
