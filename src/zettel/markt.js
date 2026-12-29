// Props of episode 8: supermarket car park, the note with running ink, fountain pen, lipstick, a dent that really bends the bodywork
import * as W from './world.js';
import * as X from './props.js';
import {TessellateModifier} from 'three/addons/modifiers/TessellateModifier.js';
const {T, M, ball, box, cyl, rod, glow, label, mesh} = W, V = (...a) => new T.Vector3(...a), N = {ink: false}, DK = 0x1b1d26;
const c01 = x => Math.max(0, Math.min(1, x)), sm = x => { x = c01(x); return x * x * (3 - 2 * x); };
const pic = (p, w, h, W0, H0, draw, x, y, z, r = [0, 0, 0]) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({map: label(W0, H0, draw), transparent: true})); m.position.set(x, y, z); m.rotation.set(...r); p.add(m); return m; };
export const SHOP = 13;      // z of the shop front, it looks to -z
export function lot() {      // bays along x, cars stand with their nose to -z, the lane runs along x at z -7
  const g = new T.Group(), flat = (c, x, z, w, d, y) => { const m = new T.Mesh(new T.PlaneGeometry(w, d), M(c)); m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.receiveShadow = true; g.add(m); return m; }, WH = 0xf4f7ff;
  flat(0x868ca0, 0, 0, 260, 260, -.02); flat(0x3c4154, 0, -8, 90, 36, 0); for (let i = -9; i <= 9; i++) { flat(WH, 1.55 + i * 3.1, -.1, .13, 5.4, .012); flat(WH, 1.55 + i * 3.1, -14.6, .13, 5.0, .012); } flat(WH, 0, 2.6, 58, .13, .012);
  for (const x of [-16, 13]) { const s = new T.Shape(); [[-.09, -1.4], [.09, -1.4], [.09, .5], [.34, .5], [0, 1.4], [-.34, .5], [-.09, .5]].forEach((q, i) => s[i ? 'lineTo' : 'moveTo'](...q)); const m = new T.Mesh(new T.ShapeGeometry(s), M(WH)); m.rotation.set(-Math.PI / 2, 0, -Math.PI / 2); m.position.set(x, .012, -7); g.add(m); }
  // supermarket
  const s = new T.Group(); s.position.set(0, 0, SHOP); g.add(s); const R = 0xd3202c; box(s, 0xf1ece0, 0, 3.1, 3, 34, 6.2, 6, .05).castShadow = false; box(s, 0x979db0, 0, .06, -1.6, 34, .14, 3.4, .03, N);
  const goods = (x, w) => pic(s, w, 2.9, 1024, 520, (c, a, b) => { const q = c.createLinearGradient(0, 0, 0, b); q.addColorStop(0, '#fff6d8'); q.addColorStop(1, '#ffdf9c'); c.fillStyle = q; c.fillRect(0, 0, a, b); const r = W.rnd(30 + x * 7 | 0), K = ['#e85a4a', '#3a8ad8', '#4ab07a', '#f4f4f4', '#f2b83a', '#8a6ad0', '#f28a2a']; for (let j = 0; j < 4; j++) { c.fillStyle = '#c99a62'; c.fillRect(0, 122 + j * 122, a, 10); let u = 10; while (u < a - 40) { const w = 18 + r() * 30, h = 40 + r() * 52; c.fillStyle = K[r() * 7 | 0]; c.fillRect(u, 122 + j * 122 - h, w, h); c.fillStyle = 'rgba(255,255,255,.6)'; c.fillRect(u + 4, 122 + j * 122 - h * .6, w - 8, 8); u += w + 5 + r() * 14; } } }, x, 1.75, -.02, [0, Math.PI, 0]);
  for (const x of [-12, -6.4, 6.4, 12]) { goods(x, 5.3); for (const q of [-2.65, -.88, .88, 2.65]) box(s, R, x + q, 1.75, -.05, .1, 3.0, .1, .02, N); box(s, R, x, .22, -.05, 5.4, .3, .12, .02, N); }
  goods(0, 5.4); box(s, 0xbfe4f5, 0, 1.6, -.03, 3.2, 3.2, .02, .01, N).material = new T.MeshBasicMaterial({color: 0xfff0c8, transparent: true, opacity: .55}); for (const q of [-1.6, 0, 1.6]) box(s, DK, q, 1.6, -.08, .08, 3.2, .08, .02, N); box(s, R, 0, 4.5, -.15, 34, 1.7, .3, .05);
  pic(s, 11, 1.5, 1540, 210, (c, a, b) => { c.fillStyle = '#fff'; c.font = '900 190px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('SUPERMARKT', a / 2, b / 2 + 10, a - 20); }, 0, 4.5, -.32, [0, Math.PI, 0]); for (const x of [-12, -6.4, 0, 6.4, 12]) glow(s, 0xffd890, x, 1.9, -.7, 7, .32);
  // trolleys, lamps, trees, houses on the far side
  for (let i = 0; i < 7; i++) { const c = new T.Group(); c.position.set(4.0 + i * .28, .1, SHOP - 1.2); g.add(c); const P = 0xb9c0cd; rod(c, P, [0, .15, -.25], [0, .95, -.25], .016, N); rod(c, P, [0, .15, .25], [0, .95, .25], .016, N); rod(c, 0xd3202c, [0, .98, -.28], [0, .98, .28], .024, N); for (const y of [.5, .65, .8]) for (const z of [-.25, .25]) rod(c, P, [0, y, z], [-.75, y, z], .01, N); }
  for (const [x, z] of [[-9.3, 3.2], [9.3, 3.2], [-9.3, -17.6], [9.3, -17.6], [0, -17.6]]) { rod(g, 0x2a2e3a, [x, 0, z], [x, 5.2, z], .07); box(g, 0x2a2e3a, x, 5.25, z, 1.3, .1, .26, .03); for (const q of [-.5, .5]) glow(g, 0xffd9a0, x + q, 5.12, z, 2.6, .8); }
  box(g, 0x2c5f48, 0, .5, -19.4, 70, 1.0, 1.0, .3); for (let i = 0; i < 9; i++) { const x = -30 + i * 7.6, k = 1.7 + .5 * Math.sin(i * 5); cyl(g, 0x5b3a24, x, .4 * k, -22.5, .12 * k, .8 * k); for (let j = 0; j < 3; j++) mesh(g, new T.ConeGeometry((1 - j * .24) * k, 1.1 * k, 12), 0x2c5f48, x, (1.15 + j * .62) * k, -22.5); }
  const cars = [[-6.2, 0x35a66a], [6.2, 0xe8edf5], [-9.3, 0xb0323c], [9.3, 0x8a5cc8]].map(([x, c]) => { const q = X.traffic(c); q.position.set(x, 0, .1); q.userData.lamps.forEach(l => l.visible = false); g.add(q); return q; }); for (const [x, c] of [[-6.2, 0xe8682c], [-9.3, 0xe8edf5], [9.3, 0x35a66a]]) { const q = X.traffic(c); q.position.set(x, 0, -14.6); q.rotation.y = Math.PI; q.userData.lamps.forEach(l => l.visible = false); g.add(q); } g.userData.cars = cars; return g;
}
// ---- the note: 'write' 0..1 the pen, 'heart' 0..1 the lipstick, 'melt' 0..1 the rain
const NW = 880, NH = 640, INKB = '#1b3fae', LINES = [['Entschuldigung! Delle von uns.', 76, 118, 60], ['Bitte anrufen:', 76, 214, 60], ['030 23125 018', 76, 372, 116], ['Ihre Hilde', 76, 520, 78]];
const cv = (w = NW, h = NH) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
export const NOTE = [.44, .32];
function hand(c, k) {      // blue handwriting up to k of all letters; returns where the pen is
  const n = LINES.reduce((a, l) => a + l[0].length, 0); let left = Math.round(n * k), pen = [LINES[0][1], LINES[0][2]]; c.fillStyle = INKB; c.textBaseline = 'alphabetic'; for (const [s, x, y, z] of LINES) { const q = s.slice(0, Math.max(0, left)); left -= s.length; if (!q) continue; c.font = `700 ${z}px Caveat, cursive`; c.fillText(q, x, y); pen = [x + c.measureText(q).width + 6, y - 4]; if (left < 0) break; } return pen;
}
function heart(c, k, x = 735, y = 482, s = 5) {      // drawn with lipstick: outline first, then filled
  if (k <= 0) return [x, y]; const P = Array.from({length: 61}, (_, i) => { const a = Math.PI + i / 60 * Math.PI * 2; return [x - 16 * Math.sin(a) ** 3 * s, y - (13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)) * s]; }), n = Math.max(2, Math.round(61 * Math.min(1, k * 1.5)));
  c.strokeStyle = c.fillStyle = '#d0123a'; c.lineWidth = 19; c.lineCap = c.lineJoin = 'round'; c.beginPath(); P.slice(0, n).forEach((p, i) => c[i ? 'lineTo' : 'moveTo'](...p)); c.stroke(); if (k > .66) { c.save(); c.globalAlpha = c01((k - .66) / .3); c.beginPath(); P.forEach((p, i) => c[i ? 'lineTo' : 'moveTo'](...p)); c.fill(); c.restore(); } return P[Math.min(60, n - 1)];
}
export function note() {
  const g = new T.Group(), u = g.userData, c = cv(), ctx = c.getContext('2d'), txt = cv(), full = txt.getContext('2d'), tex = new T.CanvasTexture(c), R = W.rnd(17); tex.colorSpace = T.SRGBColorSpace; tex.anisotropy = 8; const c2 = cv(), x2 = c2.getContext('2d'), tb = new T.CanvasTexture(c2); tb.colorSpace = T.SRGBColorSpace;      // the wet paper lets the heart shine through
  const geo = new T.PlaneGeometry(...NOTE, 10, 8), m = new T.Mesh(geo, new T.MeshBasicMaterial({map: tex, color: 0xe9e6ee})), b = new T.Mesh(geo, new T.MeshBasicMaterial({map: tb, color: 0xe2e0ea, side: T.BackSide})); g.add(m, b); m.castShadow = true;
  const blob = Array.from({length: 26}, () => [R() * NW, R() * NH, 5 + R() * 15, R()]), col = Array.from({length: Math.ceil(NW / 5)}, () => 0), waves = [[.021, 1], [.057, 2.1], [.13, .4], [.31, 5]]; col.forEach((_, i) => col[i] = waves.reduce((a, [f, p], j) => a + Math.sin(i * 5 * f + p) / (j + 1.6), 0) * .5 + .5); let key = '';
  u.draw = (write = 1, h = 1, melt = 0) => {
    const k = [write, h, melt].map(v => v.toFixed(3)).join(); if (k === key) return u.pen; key = k; full.clearRect(0, 0, NW, NH); const pen = hand(full, write); ctx.globalAlpha = 1; ctx.fillStyle = '#fffdf6'; ctx.fillRect(0, 0, NW, NH); ctx.fillStyle = 'rgba(90,130,200,.22)'; for (let y = 138; y < NH; y += 78) ctx.fillRect(0, y, NW, 3);
    if (melt <= 0) ctx.drawImage(txt, 0, 0); else {
      const w = sm(melt); { const q = ctx.createLinearGradient(0, 0, 0, NH); q.addColorStop(0, `rgba(70,110,220,${.05 * w})`); q.addColorStop(1, `rgba(50,90,210,${.34 * w})`); ctx.fillStyle = q; ctx.fillRect(0, 0, NW, NH); }
      for (let i = 0; i < col.length; i++) { const l = c01(melt * 1.75 - .75 * (1 - col[i]) - .1), L = sm(l) * (120 + 260 * col[i]); ctx.globalAlpha = Math.max(.0, 1 - 1.02 * sm(l * 1.15)); ctx.drawImage(txt, i * 5, 0, 5, NH, i * 5, L * .12, 5, NH); if (L > 2) { const n = 16; for (let j = 1; j <= n; j++) { ctx.globalAlpha = .17 * (1 - .75 * j / n) * (1 - .55 * sm((melt - .55) / .45)); ctx.drawImage(txt, i * 5, 0, 5, NH, i * 5 + 3 * Math.sin(j * .7 + i * .2), L * j / n, 5, NH); } } }
      ctx.globalAlpha = 1; for (const [x, y, r, d] of blob) { const q = c01((melt - d * .7) * 6); if (q <= 0) continue; ctx.fillStyle = `rgba(60,100,215,${.13 * q})`; ctx.beginPath(); ctx.arc(x, y, r * 1.7 * q, 0, 7); ctx.fill(); ctx.fillStyle = 'rgba(255,255,255,.5)'; ctx.beginPath(); ctx.arc(x - r * .25, y - r * .3, r * .34 * q, 0, 7); ctx.fill(); }
    }
    const e = heart(ctx, h); tex.needsUpdate = true; x2.globalAlpha = 1; x2.fillStyle = '#efedf4'; x2.fillRect(0, 0, NW, NH); x2.globalAlpha = .3; x2.drawImage(c, 0, 0); tb.needsUpdate = true; return u.pen = h > 0 ? e : pen;
  };
  u.at = ([x, y], z = 0) => V((x / NW - .5) * NOTE[0], (.5 - y / NH) * NOTE[1], z); u.draw(); return g;
}
export function pen() { const g = new T.Group(); rod(g, 0x1d2f7a, [0, .035, 0], [0, .17, 0], .0095); rod(g, 0xe9b23a, [0, .1, 0], [0, .108, 0], .0108, N); mesh(g, new T.ConeGeometry(.0075, .036, 12), 0xe9b23a, 0, .018, 0, {r: [Math.PI, 0, 0]}); return g; }      // tip in the origin
export function stick() { const g = new T.Group(); rod(g, 0xd0123a, [0, .003, 0], [0, .035, 0], .0105); rod(g, 0xe9b23a, [0, .035, 0], [0, .06, 0], .0125); rod(g, 0x1b1d26, [0, .06, 0], [0, .12, 0], .0145); return g; }
// ---- bends the bodywork: vertices near P move along D, both states are kept
export function dent(out, P, D, r, depth) {      // coarse triangles are split first, otherwise the inner parts poke through
  const L = []; out.updateMatrixWorld(true); const inv = out.matrixWorld.clone().invert(), v = V(), q = V(), todo = []; out.traverse(m => { if (m.isMesh && !/Cylinder|Torus|Sphere/.test(m.geometry.type) && !m.material.transparent) todo.push(m); });
  for (const m of todo) {
    const K = inv.clone().multiply(m.matrixWorld), back = K.clone().invert(); m.geometry.computeBoundingBox(); const bb = m.geometry.boundingBox.clone().applyMatrix4(K); if (bb.distanceToPoint(P) > r) continue;
    const g = new TessellateModifier(.07, 7).modify(m.geometry), a = g.attributes.position, A = a.array.slice(), B = a.array.slice(), w = new Float32Array(a.count); let hit = false;
    for (let i = 0; i < a.count; i++) { v.set(A[i * 3], A[i * 3 + 1], A[i * 3 + 2]).applyMatrix4(K); q.copy(v).sub(P); q.y *= 1.15; const d = q.length() / r; if (d > 1) continue; hit = true; w[i] = 1 - d; const f = (1 - d * d) ** 1.3 * depth * (1 + .2 * Math.sin(v.y * 26 + v.x * 17) * Math.sin(v.z * 19)); v.addScaledVector(D, f).applyMatrix4(back); B.set([v.x, v.y, v.z], i * 3); }
    if (!hit) continue; m.geometry = g; const n0 = g.attributes.normal.array.slice(), n1 = n0.slice(), H = new Map(), key = i => [0, 1, 2].map(j => Math.round(B[i * 3 + j] * 2000)).join(), e = V(), f = V();
    for (let i = 0; i < a.count; i += 3) { if (!w[i] && !w[i + 1] && !w[i + 2]) continue; v.fromArray(B, i * 3); e.fromArray(B, i * 3 + 3).sub(v); f.fromArray(B, i * 3 + 6).sub(v); e.cross(f); for (let j = 0; j < 3; j++) { const k = key(i + j); (H.get(k) || H.set(k, V()).get(k)).add(e); } }
    for (let i = 0; i < a.count; i++) if (w[i]) { v.copy(H.get(key(i))).normalize(); e.fromArray(n0, i * 3).lerp(v, Math.min(1, w[i] * 4)).normalize().toArray(n1, i * 3); }
    L.push({g, A, B, n0, n1});
  }
  let on = null; return s => { if (s === on) return; on = s; L.forEach(({g, A, B, n0, n1}) => { g.attributes.position.array.set(s ? B : A); g.attributes.normal.array.set(s ? n1 : n0); g.attributes.position.needsUpdate = g.attributes.normal.needsUpdate = true; }); };
}
export function phone() { const g = new T.Group(); box(g, 0x14151b, 0, 0, 0, .075, .155, .014, .01); pic(g, .066, .142, 100, 215, (c, a, b) => { c.fillStyle = '#c8202c'; c.fillRect(0, 0, a, b); c.fillStyle = '#fff'; c.font = '900 50px Inter'; c.textAlign = 'center'; c.fillText('110', a / 2, 110); }, 0, 0, .0078); return g; }
