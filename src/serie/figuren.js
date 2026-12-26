// The fixed cast of the series. Every episode takes its people from here, so that they always look the same; see FIGUREN.md.
import * as W from './world.js';
import {pose as strong} from './mimik.js';
const {T, ball} = W;
const BASE = {oma: 'oma', opa: 'opa', finn: 'finn', polizist: 'cop', sanitaeter: 'medic', fahrer: 'driver', dennis: 'medic'};
const PROFI = new Set(['sanitaeter', 'fahrer', 'polizist']);      // on duty: never in tears
export function make(name) {
  if (!BASE[name]) throw new Error('unknown figure ' + name); const p = W.person(BASE[name]); p.userData.name = name; nape(p); if (name === 'dennis') dress(p); if (name === 'finn') crown(p); return p;
}
export function pose(p, o) { const u = p.userData; if (u.crown) u.crown.visible = !u.cap.visible; strong(p, PROFI.has(p.userData.name) ? {...o, cry: 0, tear: 0} : o); }
// close the open hair shell at the back of the head, from the side it looked like a black hole behind the ear
function nape(p) {
  const h = p.userData.head, m = h.children.find(q => q.isMesh && q.geometry.type === 'SphereGeometry' && q.geometry.parameters.thetaLength < 2 && q.geometry.parameters.radius > .17); if (!m) return;
  const {radius: a, thetaLength: k} = m.geometry.parameters, g = new T.Group(); g.position.copy(m.position); g.rotation.copy(m.rotation); h.add(g); ball(g, m.material, 0, a * Math.cos(k) + .004, .066, a * .95, .014, a * .97 - .066, {ink: false, shadow: false});
}
// Finn's hair on top, only there when he does not wear his cap
function crown(p) {
  const u = p.userData, g = u.crown = new T.Group(), tone = [0xc9501f, 0xd9602a, 0xb94619, 0xe06c33].map(c => W.M(c, {soft: 1})); u.head.add(g);
  W.mesh(g, new T.SphereGeometry(.179, 40, 20, 0, Math.PI * 2, 0, 1.18), tone[2], 0, .008, .012, {s: [1, 1.06, 1], r: [.42, 0, 0]});
  for (let j = 0; j < 4; j++) for (let i = 0; i < 9; i++) { const a = -1.5 + i * .375 + (j % 2) * .12, P = [0, .5, 1].map(k => { const e = 1.12 + j * .22 - k * .42, R = .18 + .01 * Math.sin(k * 3); return new T.Vector3(Math.sin(a + k * .15) * Math.cos(e) * R, Math.sin(e) * R * 1.07 + .01, -Math.cos(a + k * .15) * Math.cos(e) * R + .012); });
    const c = new T.CatmullRomCurve3(P), t = new T.TubeGeometry(c, 16, .03, 10), q = t.attributes.position; for (let n = 0; n <= 16; n++) { const m = c.getPointAt(n / 16), k = 1 - .8 * (n / 16) ** 2; for (let e = 0; e <= 10; e++) { const x = n * 11 + e; q.setXYZ(x, m.x + (q.getX(x) - m.x) * k, m.y + (q.getY(x) - m.y) * k, m.z + (q.getZ(x) - m.z) * k); } } t.computeVertexNormals(); W.mesh(g, t, tone[(i + j) % 4], 0, 0, 0, {ink: false}); }
}
// Dennis: orange jumper, dark blue trousers, black hair, white headphones
function dress(dennis) {
  { const u = dennis.userData, C = {0xc2242c: 0xe09a2e, 0xa81e26: 0x2c3a5c, 0x4a3226: 0x1d1a20, 0x563c2e: 0x2a262e, 0x432c21: 0x151318, 0x5f4433: 0x332e38, 0x3a261c: 0x1d1a20}, c = {}; u.vest.visible = false; dennis.traverse(m => { const h = m.isMesh && m.material.color?.getHex(); if (C[h] !== undefined) { c[h] ??= m.material.clone(); c[h].color.setHex(C[h]); m.material = c[h]; } });
    const h = u.head; W.mesh(h, new T.TorusGeometry(.232, .02, 10, 40, Math.PI), 0xf4f6fa, 0, .0, .02, {s: [1, 1.03, 1], ink: false, shadow: false}); for (const s of [-1, 1]) { ball(h, 0xf4f6fa, s * .222, -.02, .02, .042, .078, .07); ball(h, 0xe0283a, s * .252, -.02, .02, .02, .052, .046, {ink: false}); }
    W.mesh(dennis, new T.TorusGeometry(.085, .03, 10, 24), 0xbd7a1c, 0, .475, 0, {r: [Math.PI / 2, 0, 0]}); }
}
