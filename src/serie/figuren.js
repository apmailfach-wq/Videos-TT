// The fixed cast of the series. Every episode takes its people from here, so that they always look the same; see FIGUREN.md.
import * as W from './world.js';
import {pose as strong} from './mimik.js';
const {T, ball, box} = W;
const BASE = {oma: 'oma', opa: 'opa', finn: 'finn', polizist: 'cop', sanitaeter: 'medic', fahrer: 'driver', dennis: 'medic', gaffer: 'medic', betrueger: 'medic', erna: 'oma', mutter: 'medic', mia: 'medic', kind: 'medic', abschlepper: 'medic', biker: 'medic', pruefer: 'medic', gabi: 'medic', krause: 'opa', aerztin: 'medic'};
const PROFI = new Set(['sanitaeter', 'fahrer', 'polizist', 'abschlepper', 'pruefer', 'aerztin']);      // on duty: never in tears
export function make(name) {
  if (!BASE[name]) throw new Error('unknown figure ' + name); const p = W.person(BASE[name]); p.userData.name = name; nape(p); if (name === 'dennis') dress(p); if (name === 'finn') crown(p); if (name === 'gaffer') streamer(p); if (name === 'betrueger') crook(p); if (name === 'oma') { aged(p); jewels(p); } if (name === 'erna') friend(p); if (name === 'mutter') mother(p); if (name === 'mia') girl(p); if (name === 'kind') girl(p, {top: 0x3fae6a, collar: 0xfff2c8, legs: 0x5a4a8a, hair: [0xd9a950, 0xe4b964, 0xc99840, 0xeec878], brow: 0xa07a3c, boots: 0x2f73c4, band: 0xe0252c}); if (name === 'abschlepper') tower(p); if (name === 'biker') biker(p); if (name === 'pruefer') examiner(p); if (name === 'gabi') aunt(p); if (name === 'krause') neighbour(p); if (name === 'aerztin') surgeon(p); return p;
}
export function pose(p, o) { const u = p.userData; if (u.crown) u.crown.visible = !u.cap.visible; if (u.fringe) u.fringe.forEach(m => { m.visible = !u.cap.visible; }); strong(p, PROFI.has(p.userData.name) ? {...o, cry: 0, tear: 0} : o); }
// Oma: a few more fine wrinkles on the same face, nothing else changes
const FALTEN = [
  [3.2, .42, [.034, -.035], [.051, -.052], [.062, -.075], [.063, -.095]],      // nose to mouth, a little deeper
  [2.6, .34, [.034, -.036], [.06, -.047], [.09, -.037]],      // under the eyes
  [2.5, .32, [.082, -.062], [.096, -.082], [.098, -.104]],      // cheek
  [2.8, .34, [0, .0995], [.032, .1025], [.07, .0965]],      // forehead
];
function aged(p) {
  const t = p.userData.head.children.find(q => q.isMesh && q.material.map)?.material.map, cv = t?.image; if (!cv) return; const g = cv.getContext('2d'), w = cv.width, H = cv.height;
  const dot = (x, y, r, col) => { const z = -Math.sqrt(Math.max(1e-5, .0289 - x * x - y * y)), l = Math.hypot(x, y, z); g.fillStyle = col; g.beginPath(); g.arc(((Math.atan2(z, -x) / 2 / Math.PI + 1) % 1) * w, Math.acos(y / l) / Math.PI * H, r, 0, 7); g.fill(); };
  for (const s of [-1, 1]) for (const [r, al, ...P] of FALTEN) { const L = new T.CatmullRomCurve3(P.map(([x, y]) => new T.Vector3(x, y, 0))); for (const [dy, col, f] of [[.0032, `rgba(255,236,214,${al * .5})`, 1.1], [0, `rgba(170,100,76,${al})`, 1]]) for (let i = 0; i <= 44; i++) { const q = L.getPoint(i / 44); dot(s * q.x, q.y - dy, Math.max(.4, r * f * Math.sin((.06 + .9 * i / 44) * Math.PI) ** .7), col); } }
  t.needsUpdate = true;
}
// Oma's set of jewels, all gold and amethyst: chain with pearls and a drop, flower brooch, earrings, hairpin, belt with a gold buckle
const GOLD = () => W.M(0xe9b23a, {soft: 1, glow: .18}), LILA = () => W.M(0x9a3fd6, {soft: 1, glow: .3}), PERLE = () => W.M(0xfbf5ea, {soft: 1, glow: .12});
function jewels(p) {
  const u = p.userData, h = u.head, G = GOLD(), A = LILA(), P = PERLE(), F = {ink: false}, hex = m => m.isMesh && m.material.color?.getHex();
  p.traverse(m => { if (hex(m) === 0xfaf6ea) m.visible = false; }); u.bun.forEach(m => { if (hex(m) === 0xe23a55) m.material = A; if (hex(m) === 0xb4622a) m.material = G; }); ball(h, G, .129, .2545, .0585, .0135, .0135, .0135, F);
  const PR = [[.2, .34], [.165, .44], [.08, .49]], rad = y => { const k = y < .44 ? 0 : 1, q = Math.max(0, (y - PR[k][1]) / (PR[k + 1][1] - PR[k][1])); return PR[k][0] + (PR[k + 1][0] - PR[k][0]) * q; };
  const at = (a, o = .005) => { const f = (1 + Math.cos(a)) / 2, y = .474 - .092 * f ** 2.1, r = rad(y), c = .08 + Math.sqrt(Math.max(0, .031 ** 2 - (y - .475) ** 2)); return new T.Vector3(Math.sin(a) * (Math.max(r * 1.08, c) + o), y + .003, -Math.cos(a) * (Math.max(r * .8, c) + o)); };
  W.mesh(p, new T.TubeGeometry(new T.CatmullRomCurve3(Array.from({length: 48}, (_, i) => at(i / 48 * Math.PI * 2)), true), 160, .0048, 8, true), G, 0, 0, 0, F);
  for (let i = -5; i <= 5; i++) if (i) { const q = at(i * .2, .009), k = 1 - Math.abs(i) * .06; ball(p, i % 2 ? P : A, q.x, q.y, q.z, .0125 * k, .0125 * k, .0125 * k); }
  { const q = at(0, .008), g = new T.Group(); g.position.copy(q); g.rotation.x = .2; p.add(g); ball(g, G, 0, -.004, -.002, .008, .008, .008, F); ball(g, G, 0, -.034, 0, .0235, .029, .009); ball(g, A, 0, -.035, -.006, .0175, .0225, .009, F); ball(g, 0xffffff, -.006, -.027, -.0142, .004, .006, .002, F); }
  const b = new T.Group(); b.position.set(-.118, .322, -.141); b.rotation.set(.06, .44, 0); p.add(b);      // brooch: a golden blossom with a stone on the side of her heart
  for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2; ball(b, G, Math.sin(a) * .0225, Math.cos(a) * .0225, 0, .0105, .0165, .0065, {r: [0, 0, -a]}); ball(b, P, Math.sin(a + .45) * .0155, Math.cos(a + .45) * .0155, -.007, .0046, .0046, .0046, F); } ball(b, A, 0, 0, -.007, .0125, .0125, .009, F); ball(b, 0xffffff, -.004, .004, -.0152, .003, .003, .002, F);
  for (const s of [-1, 1]) { ball(h, G, s * .181, -.052, -.004, .0085, .0085, .0085, F); ball(h, G, s * .183, -.079, -.004, .0135, .0195, .0135); ball(h, A, s * .185, -.08, -.0105, .0098, .0148, .0112, F); }
  W.mesh(p, new T.CylinderGeometry(.196, .2, .036, 40), 0x35264a, 0, .012, 0, {s: [1.1, 1, .86]}); W.box(p, G, 0, .012, -.177, .056, .046, .012, .008); W.box(p, 0x35264a, 0, .012, -.1835, .032, .024, .004, .002, F);
}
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
    const h = u.head, n0 = h.children.length; W.mesh(h, new T.TorusGeometry(.232, .02, 10, 40, Math.PI), 0xf4f6fa, 0, .0, .02, {s: [1, 1.03, 1], ink: false, shadow: false}); for (const s of [-1, 1]) { ball(h, 0xf4f6fa, s * .222, -.02, .02, .042, .078, .07); ball(h, 0xe0283a, s * .252, -.02, .02, .02, .052, .046, {ink: false}); } u.phones = h.children.slice(n0);
    W.mesh(dennis, new T.TorusGeometry(.085, .03, 10, 24), 0xbd7a1c, 0, .475, 0, {r: [Math.PI / 2, 0, 0]}); }
}
// new clothes and hair colour for people built on the medic body: {top, legs, hair: [4 tones], brow, shoes}
function recolour(p, k) {
  const C = {0xc2242c: k.top, 0xa81e26: k.legs, 0x3a261c: k.brow, 0x5a3324: k.shoes ?? 0x2a2c36}, c = {}; [0x4a3226, 0x563c2e, 0x432c21, 0x5f4433].forEach((h, i) => C[h] = k.hair[i]); p.userData.vest.visible = false;
  p.traverse(m => { const h = m.isMesh && m.material.color?.getHex(); if (h !== false && C[h] !== undefined) { c[h] ??= m.material.clone(); c[h].color.setHex(C[h]); m.material = c[h]; } });
  W.mesh(p, new T.TorusGeometry(.085, .03, 10, 24), k.collar ?? k.top, 0, .475, 0, {r: [Math.PI / 2, 0, 0]});
}
function beanie(p, col, cuff, bobble) {
  const h = p.userData.head; h.children.forEach(m => { if (!m.isMesh || m.geometry.type !== 'TubeGeometry') return; m.geometry.computeBoundingBox(); if (m.geometry.boundingBox.max.y > .19) m.visible = false; });
  const g = new T.Group(); g.position.set(0, .06, .016); g.rotation.x = .3; h.add(g); W.mesh(g, new T.SphereGeometry(.196, 44, 22, 0, Math.PI * 2, 0, 1.45), col, 0, 0, 0, {s: [1, 1.02, 1]}); W.mesh(g, new T.TorusGeometry(.19, .024, 12, 60), cuff, 0, .036, 0, {r: [Math.PI / 2, 0, 0], s: [1, 1, 1.35]}); if (bobble) ball(g, cuff, 0, .225, 0, .05);
}
// the gawker who streams everything: turquoise jumper, yellow woolly hat, light brown hair
function streamer(p) { recolour(p, {top: 0x18a8a4, collar: 0x128884, legs: 0x3b3f4e, hair: [0x8a5a32, 0x9a683c, 0x7c4f2a, 0xa87646], brow: 0x6a4424, shoes: 0xf2f4f8}); beanie(p, 0xffc928, 0xf2a71a, true); }
// the fake grandson: grey hoodie, slicked dark blond hair, thin moustache and goatee, gold chain. userData.hood = hood up, userData.cowl = hood down
function crook(p) {
  recolour(p, {top: 0x6a7082, collar: 0x5b6072, legs: 0x23252f, hair: [0x6b5434, 0x7a6140, 0x5e492d, 0x86693f], brow: 0x4a3820, shoes: 0xe9ecf2});
  const u = p.userData, h = u.head, B = W.M(0x4f3d25, {soft: 1}), F = {ink: false, shadow: false}, C = new T.MeshToonMaterial({color: 0x6a7082, side: T.DoubleSide, gradientMap: W.M(0x6a7082).gradientMap});
  const on = (x, y, d = 0) => { const q = y / 1.09; return new T.Vector3(x, y, -Math.sqrt(Math.max(1e-4, .0289 - q * q - x * x)) * .97 - d); }, line = (P, r) => W.mesh(h, new T.TubeGeometry(new T.CatmullRomCurve3(P), 20, r, 8), B, 0, 0, 0, F);
  for (const s of [-1, 1]) line([on(s * .008, -.053, .001), on(s * .03, -.056, .001), on(s * .052, -.068, .001)], .0042); ball(h, B, 0, -.153, -.075, .024, .02, .018, F); for (const s of [-1, 1]) line([on(s * .165, -.01, -.004), on(s * .155, -.06, -.002), on(s * .13, -.1, -.002)], .006);
  const gold = W.M(0xffc93a, {glow: .35}); for (let i = 0; i < 25; i++) { const x = -.108 + i * .009, y = .355 + .105 * (x / .108) ** 2, r = y < .44 ? .2 - (y - .34) * .35 : .165 - (y - .44) * 1.7; ball(p, gold, x, y, -Math.sqrt(Math.max(.001, r * r - (x / 1.08) ** 2)) * .8 - .008, .0095, .0095, .0095, F); } ball(p, gold, 0, .335, -.182, .024, .026, .009);
  u.cowl = new T.Group(); p.add(u.cowl); for (const s of [-1, 1]) ball(u.cowl, 0x6a7082, s * .085, .475, .055, .06, .05, .09, {r: [0, s * .5, s * -.3]}); ball(u.cowl, 0x6a7082, 0, .455, .13, .13, .085, .06);
  u.hood = new T.Group(); h.add(u.hood); W.mesh(u.hood, new T.SphereGeometry(.222, 40, 24, 0, Math.PI * 2, 0, 1.86), C, 0, .005, .022, {r: [1.32, 0, 0], s: [.98, 1, 1.06]}); W.mesh(u.hood, new T.TorusGeometry(.213, .017, 10, 44), 0x5b6072, 0, .02, -.04, {r: [-.25, 0, 0], s: [.98, 1.06, 1]}); ball(u.hood, 0x6a7082, 0, -.19, .06, .15, .07, .13); u.hood.visible = false;
}
// Erna, Oma's best friend: turquoise jumper, grey skirt, short honey blond curls, no glasses, green brooch instead of pearls
function friend(p) {
  const u = p.userData, C = {0x8a3f8f: 0x2f9a98, 0xa65bab: 0x57b9b2, 0x4c3d63: 0x5a6478, 0xe6e7ee: 0xe2c493, 0xd3d5e0: 0xd2b07c, 0x5a3324: 0x3c4356}, c = {}; p.traverse(m => { const h = m.isMesh && m.material.color?.getHex(); if (h === 0xfaf6ea) m.visible = false; if (C[h] !== undefined) { c[h] ??= m.material.clone(); c[h].color.setHex(C[h]); m.material = c[h]; } });
  [...u.bun, ...u.glasses].forEach(m => m.visible = false); for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2; ball(u.head, i % 2 ? c[0xe6e7ee] : c[0xd3d5e0], Math.sin(a) * .1, .162 + .012 * Math.cos(a * 2), .03 + Math.cos(a) * .09, .055, .045, .055); } ball(u.head, c[0xe6e7ee], 0, .186, .03, .075, .035, .075); u.brows.forEach(b => b.traverse(q => { if (q.isMesh) q.material = W.M(0xa07c4c, {soft: 1}); })); u.friend = true;
  ball(p, 0x2f7a45, .075, .375, -.16, .026, .026, .012); ball(p, W.M(0xffd34a, {glow: .4}), .075, .375, -.171, .01, .01, .006, {ink: false});
}
// people in the crowd, no fixed roles
const CROWD = [
  {top: 0xb8433f, legs: 0x2c3140, hair: [0x4a2c1e, 0x583626, 0x40261a, 0x64402e], brow: 0x3a241a, long: 1},
  {top: 0x34507c, legs: 0x4a4038, hair: [0xc9a25a, 0xd6b270, 0xb8914a, 0xe0c084], brow: 0x9a7a44},
  {top: 0x5f9f8a, legs: 0x35405c, hair: [0xe0bd74, 0xeacb8c, 0xd0ab60, 0xf0d69c], brow: 0xa88a54, long: 1},
  {top: 0x6d7a3c, legs: 0x2a2e3a, hair: [0x25201f, 0x302a28, 0x1c1818, 0x383130], brow: 0x1c1818},
  {top: 0x7a3552, legs: 0x39424e, hair: [0x6a4a36, 0x785640, 0x5c3f2e, 0x84604a], brow: 0x4c3426},
  {top: 0x7b4bb8, legs: 0x2c3140, hair: [0x3a2a24, 0x46332b, 0x30221d, 0x523d33], brow: 0x30221d, hat: 0x3c3f52},
];
export function zuschauer(i) {
  const k = CROWD[i % CROWD.length], p = W.person('medic'); p.userData.name = 'zuschauer' + i; nape(p); recolour(p, k); if (k.hat) beanie(p, k.hat, 0x565a72, false);
  if (k.long) { const h = p.userData.head, m = W.M(k.hair[0], {soft: 1}), n = W.M(k.hair[2], {soft: 1}); ball(h, n, 0, -.06, .085, .172, .215, .1); for (const s of [-1, 1]) { ball(h, m, s * .172, -.05, .012, .036, .16, .055); ball(h, n, s * .15, -.14, .05, .05, .12, .06); } }
  return p;
}
// Mutter and Mia (episode 7): both dark brown hair; she wears a red coat, the little girl a pink jacket and two bunches
const BRAUN = [0x5a3524, 0x68402c, 0x4c2c1e, 0x764a34];
function mother(p) {
  recolour(p, {top: 0x158a86, collar: 0xf2efe6, legs: 0x39486a, hair: BRAUN, brow: 0x3f261a, shoes: 0x2a2c36});
  const h = p.userData.head, m = W.M(BRAUN[0], {soft: 1}), n = W.M(BRAUN[2], {soft: 1}); ball(h, n, 0, -.06, .085, .172, .215, .1); for (const s of [-1, 1]) { ball(h, m, s * .172, -.05, .012, .036, .16, .055); ball(h, n, s * .15, -.14, .05, .05, .12, .06); }
}
export const KIND = .64;      // Mia's size
// k: other colours for a girl who is not Mia ('kind', episode 9)
function girl(p, k = {top: 0xff6fae, collar: 0xffd6e6, legs: 0x4a5fae, hair: BRAUN, brow: 0x4a2c1e, boots: 0xe0252c, band: 0xffe14a}) {
  recolour(p, {...k, shoes: k.boots});
  const h = p.userData.head, m = W.M(k.hair[1], {soft: 1}), n = W.M(k.hair[2], {soft: 1}); for (const s of [-1, 1]) { ball(h, k.band, s * .178, .06, .07, .03, .03, .03); ball(h, m, s * .222, .03, .08, .052, .062, .05); ball(h, n, s * .24, -.045, .085, .04, .07, .04); ball(h, m, s * .245, -.11, .085, .022, .04, .022); }
  p.userData.legs.forEach(q => { q.shaft = W.cyl(q.b, k.boots, 0, .26, 0, 1.5, .5, {ink: false}); });      // red wellies
  h.scale.setScalar(1.3); p.scale.setScalar(KIND); p.userData.eyes.forEach(e => e.e.position.y -= .004);
}
// tow truck driver (episode 7): orange jacket, dark woolly hat, dark beard
function tower(p) {
  recolour(p, {top: 0xf07a1c, collar: 0x2a2e3a, legs: 0x2c3448, hair: [0x2a2422, 0x352d2a, 0x201b1a, 0x3c3330], brow: 0x201b1a, shoes: 0x1c1d24}); beanie(p, 0x2b3a5e, 0x384a74, false); beard(p, 0x2e2624);
  for (const y of [.12, .24]) W.mesh(p, new T.CylinderGeometry(.203, .203, .035, 32, 1, true), 0xe9edf4, 0, y, 0, {s: [1.08, 1, .8], ink: false});
}
// silent motorcyclist (episode 10): black leather, long red-brown beard; the helmet belongs to the film
function biker(p) {
  recolour(p, {top: 0x23252e, collar: 0x3a3e4a, legs: 0x30384c, hair: [0x6e3a22, 0x7c452a, 0x5f301b, 0x8a5032], brow: 0x5f301b, shoes: 0x16171c}); beard(p, 0x74402a); const h = p.userData.head, B = W.M(0x74402a, {soft: 1}), b = W.M(0x84502f, {soft: 1});
  for (const [x, y, r] of [[0, -.2, .062], [-.05, -.18, .05], [.05, -.18, .05], [0, -.265, .046], [-.028, -.235, .045], [.03, -.235, .045], [0, -.315, .03]]) ball(h, x > 0 ? b : B, x, y, -.105, r, r * 1.15, r * .75, {ink: false});
  box(p, 0xc9ced8, 0, .2, -.165, .012, .34, .008);
}
// examiner (episode 11): navy jacket, white shirt, red tie, grey hair, black glasses
function examiner(p) {
  recolour(p, {top: 0x2c4470, collar: 0xf4f6fa, legs: 0x3a4152, hair: [0x8d9099, 0x9b9ea7, 0x7e818b, 0xa9acb5], brow: 0x5d606a, shoes: 0x16171c}); const h = p.userData.head, F = {ink: false};
  p.userData.eyes.forEach(q => { const e = q.e.position; W.mesh(h, new T.TorusGeometry(.058, .0058, 10, 36), 0x1b1d26, e.x, e.y, -.176, {...F, s: [1.05, .92, 1]}); W.rod(h, 0x1b1d26, [e.x + Math.sign(e.x) * .06, e.y + .01, -.172], [Math.sign(e.x) * .172, e.y + .015, -.02], .0055, F); }); W.rod(h, 0x1b1d26, [-.014, .01, -.18], [.014, .01, -.18], .0055, F);
  ball(p, 0xf4f6fa, 0, .33, -.125, .06, .13, .04, F); box(p, 0xc0282f, 0, .425, -.142, .034, .035, .02, .006); box(p, 0xc0282f, 0, .32, -.17, .036, .17, .012, .005, {r: [.2, 0, 0]});
}
// Tante Gabi (episode 12): saffron jumper, turquoise scarf, wine red curls, big turquoise earrings
function aunt(p) {
  recolour(p, {top: 0xf2a324, collar: 0x19a7a0, legs: 0x3c4a7a, hair: [0x7c2440, 0x8e2e4b, 0x6a1c35, 0x9e3a58], brow: 0x5a1a2e, shoes: 0x19a7a0});
  const h = p.userData.head, m = W.M(0x7c2440, {soft: 1}), n = W.M(0x6a1c35, {soft: 1}), F = {ink: false}; ball(h, n, 0, -.03, .085, .178, .19, .1);
  for (const s of [-1, 1]) { [[.182, .055, .03, .05], [.198, -.012, .035, .052], [.19, -.08, .04, .055], [.165, -.14, .05, .052], [.12, -.165, .085, .055]].forEach(([x, y, z, r], i) => ball(h, i % 2 ? n : m, s * x, y, z, r, r * 1.05, r)); W.mesh(h, new T.TorusGeometry(.027, .0068, 8, 26), W.M(0x2fd0c4, {soft: 1, glow: .3}), s * .188, -.088, -.018, {r: [0, .5, 0], ink: false}); }
  for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI * 2; ball(h, i % 2 ? n : m, Math.sin(a) * .1, .165, .035 + Math.cos(a) * .09, .06, .05, .06); }
  ball(p, 0x19a7a0, .05, .43, -.135, .038, .03, .024); box(p, 0x19a7a0, .062, .35, -.165, .05, .14, .014, .006, {r: [.1, 0, .14]}); ball(p, W.M(0xffd23f, {soft: 1}), 0, .452, -.13, .02, .02, .014, F);
}
// Herr Krause, Oma's neighbour (episode 12): green work jacket, checked yellow collar, dark grey hair and moustache, rust red peaked cap (userData.cap)
function neighbour(p) {
  const u = p.userData, C = {0x2f73c4: 0x567a48, 0xcfc6bc: 0x77716e, 0xb9afa4: 0x686260, 0xa9988a: 0x4f4a48, 0xeef2fa: 0xf0c04a, 0x3a4246: 0x4a4238}, c = {}; p.traverse(m => { const h = m.isMesh && m.material.color?.getHex(); if (C[h] !== undefined) { c[h] ??= m.material.clone(); c[h].color.setHex(C[h]); m.material = c[h]; } });
  u.fringe = u.head.children.filter(m => m.isMesh && m.position.y > .14 && Math.abs(m.position.z + .075) < .002);
  const g = u.cap = new T.Group(), K = W.M(0xb4472f, {soft: 1}); g.position.set(0, .06, .012); g.rotation.x = .1; u.head.add(g); W.mesh(g, new T.SphereGeometry(.197, 44, 22, 0, Math.PI * 2, 0, 1.4), K, 0, 0, 0, {s: [1, .92, 1]}); W.mesh(g, new T.TorusGeometry(.193, .008, 8, 60), 0x8c3422, 0, .034, 0, {r: [Math.PI / 2, 0, 0], ink: false}); ball(g, 0x8c3422, 0, .03, -.225, .125, .013, .095, {r: [-.16, 0, 0]}); ball(g, 0x8c3422, 0, .183, 0, .016, .01, .016, {ink: false});
}
// surgeon (episode 13): green scrubs and cap, light brown hair at the back, face mask pulled down to her chin (userData.mask)
function surgeon(p) {
  recolour(p, {top: 0x2f9f86, collar: 0x23806c, legs: 0x2f9f86, hair: [0x8a5e38, 0x9a6c42, 0x7a522f, 0xa87a4e], brow: 0x6a4626, shoes: 0xf2f4f8}); beanie(p, 0x37ad92, 0x23806c, false);
  const h = p.userData.head, m = W.M(0x8a5e38, {soft: 1}), n = W.M(0x7a522f, {soft: 1}); ball(h, n, 0, -.06, .085, .172, .215, .1); for (const s of [-1, 1]) { ball(h, m, s * .172, -.05, .012, .036, .15, .055); ball(h, n, s * .15, -.14, .05, .05, .12, .06); ball(h, 0xf4f0e4, s * .187, -.1, -.03, .012, .012, .012); } const g = p.userData.mask = new T.Group(); h.add(g); ball(g, 0xdff1f7, 0, -.158, -.088, .085, .042, .062); for (const s of [-1, 1]) W.rod(g, 0xdff1f7, [s * .07, -.15, -.1], [s * .165, -.05, .0], .004, {ink: false});
}
function beard(p, col) {
  const h = p.userData.head, B = W.M(col, {soft: 1}), F = {ink: false, shadow: false}, on = (x, y, d = 0) => { const q = y / 1.09; return new T.Vector3(x, y, -Math.sqrt(Math.max(1e-4, .0289 - q * q - x * x)) * .97 - d); }, line = (P, r) => W.mesh(h, new T.TubeGeometry(new T.CatmullRomCurve3(P), 24, r, 8), B, 0, 0, 0, F);
  line([on(-.062, -.062, .001), on(-.03, -.052, .003), on(0, -.05, .003), on(.03, -.052, .003), on(.062, -.062, .001)], .0085); line([on(-.158, -.02, -.004), on(-.142, -.075, 0), on(-.1, -.125, .002), on(-.05, -.147, .004), on(0, -.152, .004), on(.05, -.147, .004), on(.1, -.125, .002), on(.142, -.075, 0), on(.158, -.02, -.004)], .017);
}
