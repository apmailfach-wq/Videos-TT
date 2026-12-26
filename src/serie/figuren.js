// The fixed cast of the series. Every episode takes its people from here, so that they always look the same; see FIGUREN.md.
import * as W from './world.js';
import {pose as strong} from './mimik.js';
const {T, ball} = W;
const BASE = {oma: 'oma', opa: 'opa', finn: 'finn', polizist: 'cop', sanitaeter: 'medic', fahrer: 'driver', dennis: 'medic'};
const PROFI = new Set(['sanitaeter', 'fahrer', 'polizist']);      // on duty: never in tears
export function make(name) {
  if (!BASE[name]) throw new Error('unknown figure ' + name); const p = W.person(BASE[name]); p.userData.name = name; if (name === 'dennis') dress(p); return p;
}
export function pose(p, o) { strong(p, PROFI.has(p.userData.name) ? {...o, cry: 0, tear: 0} : o); }
// Dennis: orange jumper, dark blue trousers, black hair, white headphones
function dress(dennis) {
  { const u = dennis.userData, C = {0xc2242c: 0xe09a2e, 0xa81e26: 0x2c3a5c, 0x4a3226: 0x1d1a20, 0x563c2e: 0x2a262e, 0x432c21: 0x151318, 0x5f4433: 0x332e38, 0x3a261c: 0x1d1a20}, c = {}; u.vest.visible = false; dennis.traverse(m => { const h = m.isMesh && m.material.color?.getHex(); if (C[h] !== undefined) { c[h] ??= m.material.clone(); c[h].color.setHex(C[h]); m.material = c[h]; } });
    const h = u.head; W.mesh(h, new T.TorusGeometry(.232, .02, 10, 40, Math.PI), 0xf4f6fa, 0, .0, .02, {s: [1, 1.03, 1], ink: false, shadow: false}); for (const s of [-1, 1]) { ball(h, 0xf4f6fa, s * .222, -.02, .02, .042, .078, .07); ball(h, 0xe0283a, s * .252, -.02, .02, .02, .052, .046, {ink: false}); }
    W.mesh(dennis, new T.TorusGeometry(.085, .03, 10, 24), 0xbd7a1c, 0, .475, 0, {r: [Math.PI / 2, 0, 0]}); }
}
