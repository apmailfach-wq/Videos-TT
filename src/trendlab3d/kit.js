// Building blocks: easing, materials, organic tubes, inflated 3D type, hands and the vinyl character.
import * as T from 'three';
import { TTFLoader } from 'three/examples/jsm/loaders/TTFLoader.js';
import { Font } from 'three/examples/jsm/loaders/FontLoader.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import ttf from './Unbounded_900Black-clean.ttf'   // fonts/Unbounded_900Black.ttf with overlapping contours merged (fontTools removeOverlaps);

const PI2 = Math.PI / 2;
export const cl = x => Math.max(0, Math.min(1, x)), pr = (t, a, d) => cl((t - a) / d), mix = (a, b, k) => a + (b - a) * k;
export const out = x => 1 - Math.pow(1 - cl(x), 4), io = x => (x = cl(x), x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2), inn = x => Math.pow(cl(x), 3);
export const back = (x, s = 2) => (x = cl(x) - 1, 1 + (s + 1) * x * x * x + s * x * x);
export const pulse = (t, r = 7) => Math.exp(-((((t % .5) + .5) % .5)) * r);
export const V = (x, y, z = 0) => new T.Vector3(x, y, z);
export const mixV = (a, b, k) => a.map((p, i) => p.map((v, j) => mix(v, b[i][j], k)));
export function rng(s) { return () => (s = Math.imul(s ^ s >>> 15, 2246822519) + 0x9e3779b9 | 0, ((s ^ s >>> 13) >>> 0) / 4294967296); }

export const mat = (color, o = {}) => new T.MeshPhysicalMaterial({ color, roughness: .32, clearcoat: 1, clearcoatRoughness: .12, ...o });
export const chrome = (color = '#ffffff', o = {}) => new T.MeshPhysicalMaterial({ color, metalness: 1, roughness: .1, iridescence: .9, iridescenceIOR: 1.6, iridescenceThicknessRange: [150, 480], ...o });
export const glow = (color, k = 2) => new T.MeshBasicMaterial({ color: new T.Color(color).multiplyScalar(k) });
export const SKIN = () => mat('#d98a5b', { roughness: .45, clearcoat: .5, clearcoatRoughness: .35, sheen: .6, sheenColor: new T.Color('#ff8a6a'), sheenRoughness: .5 });
export function mesh(geo, m, x = 0, y = 0, z = 0, shadow = true) { const o = new T.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = shadow; return o; }
export const ball = (r, m, x, y, z, s = [1, 1, 1]) => { const o = mesh(new T.SphereGeometry(r, 48, 32), m, x, y, z); o.scale.set(...s); return o; };
export const rbox = (w, h, d, r, m, x, y, z) => mesh(new RoundedBoxGeometry(w, h, d, 6, r), m, x, y, z);
export function rrShape(w, h, r) { const s = new T.Shape(), x = -w / 2, y = -h / 2; s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0); s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2); s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI); s.lineTo(x, y + r); s.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5); return s; }

// smooth tube with round ends and a radius profile; the base of every limb, finger, sleeve and neon line
export function tube(pts, rad, { seg = 40, rs = 22 } = {}) {
  const c = new T.CatmullRomCurve3(pts.map(p => Array.isArray(p) ? V(...p) : p), false, 'centripetal'); c.arcLengthDivisions = 60;
  const L = c.getLength(), R = typeof rad === 'function' ? rad : () => rad, r0 = R(0), r1 = R(1), ss = [], CAP = 7;
  for (let i = 0; i < CAP; i++) ss.push(r0 * (1 - Math.cos(i / CAP * Math.PI / 2)) * .999);
  for (let i = 0; i <= seg; i++) ss.push(mix(r0, Math.max(r0, L - r1), i / seg));
  for (let i = CAP - 1; i >= 0; i--) ss.push(L - r1 * (1 - Math.cos(i / CAP * Math.PI / 2)) * .999);
  const pos = [], idx = []; let N = null, prev = null;
  ss.forEach((s, i) => {
    const u = cl(s / L), p = c.getPointAt(u), t = c.getTangentAt(u);
    if (!N) { N = Math.abs(t.z) < .9 ? V(0, 0, 1) : V(1, 0, 0); N.addScaledVector(t, -N.dot(t)).normalize(); } else { N.addScaledVector(t, -N.dot(t)).normalize(); }
    const B = new T.Vector3().crossVectors(t, N); let r = R(u);
    if (s < r0) r = r0 * Math.sqrt(Math.max(0, 1 - Math.pow((r0 - s) / r0, 2))); else if (L - s < r1) r = r1 * Math.sqrt(Math.max(0, 1 - Math.pow((r1 - (L - s)) / r1, 2)));
    for (let j = 0; j < rs; j++) { const a = j / rs * Math.PI * 2, x = Math.cos(a) * r, y = Math.sin(a) * r; pos.push(p.x + N.x * x + B.x * y, p.y + N.y * x + B.y * y, p.z + N.z * x + B.z * y); }
    if (i) for (let j = 0; j < rs; j++) { const a = (i - 1) * rs + j, b = (i - 1) * rs + (j + 1) % rs, d = a + rs, e = b + rs; idx.push(a, b, d, b, e, d); }
  });
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}
export const puff = (r, n, amp = .09) => u => r * (1 - amp + amp * 1.9 * Math.pow(Math.abs(Math.sin(u * n * Math.PI)), .55));  // quilted jacket rings

// ---------- inflated type
const font = new Font(new TTFLoader().parse(ttf.buffer.slice(ttf.byteOffset, ttf.byteOffset + ttf.byteLength)));
// clean outlines: drop duplicate / collinear points, which break the bevel and close the counters
const tidy = (p, e) => { const q = p.filter((v, i) => v.distanceTo(p[(i + p.length - 1) % p.length]) > e); return q.filter((v, i) => { const a = q[(i + q.length - 1) % q.length], b = q[(i + 1) % q.length]; return Math.abs((v.x - a.x) * (b.y - v.y) - (v.y - a.y) * (b.x - v.x)) > e * e * .05; }); };
const glyph = (ch, s) => font.generateShapes(ch, s).map(sh => { const { shape, holes } = sh.extractPoints(8), o = new T.Shape(tidy(shape, s * .004)); o.holes = holes.map(h => new T.Path(tidy(h, s * .004))); return o; });
export function type(str, width, m, back_ = mat('#12061f'), maxSize = .62) {
  const g = new T.Group(), D = font.data, adv = ch => D.glyphs[ch].ha / D.resolution, W = [...str].reduce((a, c) => a + adv(c) + .035, 0), s = Math.min(maxSize, width / W);
  let x = -W * s / 2; g.letters = [];
  for (const ch of str) {
    const w = adv(ch) * s;
    if (ch !== ' ') {
      const o = new T.Group(), mk = (bt, bs, dep) => { const q = new T.ExtrudeGeometry(glyph(ch, s), { depth: dep, bevelEnabled: true, bevelThickness: bt * s, bevelSize: bs * s, bevelSegments: 6 }); q.translate(-w / 2, -s * .36, 0); return q; };
      o.add(mesh(mk(.08, .008, .1 * s), m, 0, 0, .06 * s, false)); if (back_) o.add(mesh(mk(.05, .075, .05 * s), back_, 0, -.02 * s, -.14 * s, false));
      o.position.x = o.userData.x = x + w / 2; g.add(o); g.letters.push(o);
    }
    x += w + .035 * s;
  }
  g.size = s; return g;
}
export function popType(g, u, { stag = .025, dur = .3, t = 0 } = {}) {
  g.letters.forEach((o, i) => { const k = u - i * stag; o.scale.setScalar(Math.max(.001, back(k / dur, 2.6))); o.rotation.y = (1 - out(k / (dur * 1.5))) * -2.4; o.rotation.x = Math.sin(t * 3 + i * .5) * .1; o.position.y = Math.sin(t * Math.PI * 2 + i * .45) * .018 + .05 * pulse(t - i * .012, 9); });
}

// ---------- POV hand (palm side faces +z, fingers point to +y)
const F = { i: .31, m: .32, r: .3, p: .26, t: .36 };
export const HANDS = {
  ready: { i: [[-.62, .5, 0], [-.72, 1.7, .1], [-.58, 2.75, .3]], m: [[-.06, .7, 0], [-.3, 1.95, .5], [-1.2, 1.85, 1.0]], r: [[.48, .6, 0], [.68, 1.5, .55], [.35, .8, 1.05]], p: [[.95, .3, 0], [1.12, 1.05, .5], [.82, .4, .9]], t: [[-.6, -.8, .1], [-1.55, .4, .6], [-1.42, 1.6, 1.1]] },
  snap: { i: [[-.62, .5, 0], [-.84, 1.75, .05], [-.95, 2.85, .1]], m: [[-.06, .7, 0], [-.12, 1.55, .8], [-.35, .35, 1.0]], r: [[.48, .6, 0], [.68, 1.5, .55], [.35, .7, 1.05]], p: [[.95, .3, 0], [1.12, 1.05, .5], [.82, .3, .9]], t: [[-.6, -.8, .1], [-1.75, .1, .5], [-2.45, 1.05, .55]] },
  pinch: { i: [[-.62, .5, 0], [-1.0, 1.7, .4], [-1.35, 2.45, 1.0]], m: [[-.06, .7, 0], [-.4, 2.0, .45], [-.95, 2.75, 1.0]], r: [[.48, .6, 0], [.5, 1.85, .4], [.1, 2.65, .9]], p: [[.95, .3, 0], [1.1, 1.3, .3], [.8, 2.0, .7]], t: [[-.6, -.8, .1], [-1.6, .4, .8], [-1.75, 1.75, 1.35]] },
  point: { i: [[-.62, .5, 0], [-.66, 1.8, .05], [-.68, 3.0, .1]], m: [[-.06, .7, 0], [0, 1.55, .6], [-.05, .7, 1.0]], r: [[.48, .6, 0], [.6, 1.45, .55], [.42, .6, 1.0]], p: [[.95, .3, 0], [1.1, 1.0, .5], [.85, .3, .9]], t: [[-.6, -.8, .1], [-1.2, .2, .7], [-.45, .95, 1.15]] },
};
export const poseMix = (a, b, k) => Object.fromEntries(Object.keys(F).map(f => [f, mixV(a[f], b[f], k)]));
export function makeHand(jacket = '#2f6bff', skin = SKIN()) {
  const g = new T.Group(), nail = mat('#ff2e93', { roughness: .12 }), fm = {}, nm = {};
  const palm = mesh(tube([[.05, -3.2, 0], [.05, -1.9, 0], [.1, -.7, 0], [.14, .35, 0]], u => u < .35 ? .66 : mix(.66, 1.02, io((u - .35) / .4))), skin); palm.scale.z = .62; g.add(palm);
  g.add(ball(.62, skin, -.5, -.45, .22, [.95, 1.25, .8]), ball(.45, skin, .7, -.3, .2, [.9, 1.5, .8]));
  const sl = mesh(tube([[.05, -2.5, 0], [.1, -6, -.2], [.2, -14, -.6]], puff(1.28, 9, .1), { seg: 150, rs: 32 }), mat(jacket, { roughness: .28, sheen: 1, sheenColor: new T.Color('#9fd0ff') })); g.add(sl);
  const ring = mesh(new T.TorusGeometry(.35, .07, 16, 40), chrome('#ffd34d', { iridescence: 0 })); ring.rotation.x = Math.PI / 2; g.add(ring);
  for (const f in F) { fm[f] = mesh(new T.BufferGeometry(), skin); nm[f] = mesh(new T.SphereGeometry(1, 24, 16), nail); g.add(fm[f], nm[f]); }
  g.pose = P => {
    for (const f in F) {
      fm[f].geometry.dispose(); fm[f].geometry = tube(P[f], u => F[f] * mix(1.06, .9, u), { seg: 22, rs: 18 });
      const [a, b] = [P[f][2], P[f][1]], d = V(...a).sub(V(...b)).normalize(), curled = a[1] < b[1]; nm[f].visible = !curled;
      const n = V(0, 0, -1).addScaledVector(d, d.z).normalize(); nm[f].position.copy(V(...a)).addScaledVector(d, -.1).addScaledVector(n, F[f] * .72);
      nm[f].quaternion.setFromUnitVectors(V(0, 1, 0), d); nm[f].scale.set(F[f] * .62, F[f] * .9, F[f] * .34);
    }
    const a = V(...P.i[0]), b = V(...P.i[1]); ring.position.copy(a).lerp(b, .62); ring.quaternion.setFromUnitVectors(V(0, 0, 1), b.clone().sub(a).normalize());
  };
  g.pose(HANDS.ready); return g;
}

// ---------- the creator as a designer vinyl toy. Head radius 1, centred on 0,0,0
export const LOOKS = [
  { hair: 'curl', hc: '#2a1510', jc: '#2f6bff' },
  { hair: 'curl', hc: '#ff3f9e', jc: 'chrome', acc: 'visor' },
  { hair: 'cap', hc: '#2a1510', jc: '#ff3b1f', acc: 'phones' },
  { hair: 'spike', hc: '#b6ff1a', jc: '#16121f', acc: 'star' },
  { hair: 'bob', hc: '#8fdcff', jc: '#ffc21a', acc: 'crown' },
];
const headDeform = g => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i), k = y < 0 ? 1 - .13 * y * y : 1; p.setXYZ(i, p.getX(i) * k, y * (y < 0 ? 1.1 : 1.04), p.getZ(i) * .96 * (y < 0 ? 1 - .04 * y * y : 1)); } g.computeVertexNormals(); return g; };
function starShape(R, r, n = 5) { const s = new T.Shape(); for (let i = 0; i < n * 2; i++) { const a = i * Math.PI / n + Math.PI / 2, q = i % 2 ? r : R; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * q, Math.sin(a) * q); } s.closePath(); return s; }
export const starGeo = (R, r, d = .1, n = 5) => { const g = new T.ExtrudeGeometry(starShape(R, r, n), { depth: d, bevelEnabled: true, bevelThickness: d * .7, bevelSize: R * .1, bevelSegments: 5 }); g.translate(0, 0, -d / 2); return g; };

export const GP = {
  fists: { l: [[-.9, -1.8, .1], [-1.34, -2.7, .0], [-1.2, -2.85, .8]], r: [[.9, -1.8, .1], [1.34, -2.7, .0], [1.2, -2.85, .8]], a: [[-.48, -3.7, 0], [-.55, -4.6, .1], [-.6, -5.5, 0]], b: [[.48, -3.7, 0], [.55, -4.6, .1], [.6, -5.5, 0]] },
  cheer: { l: [[-.9, -1.8, .1], [-1.35, -2.5, .6], [-1.28, -1.5, 1.0]], r: [[.9, -1.8, .1], [1.34, -2.7, .0], [1.2, -2.85, .8]], a: [[0, 0, 0], [0, 0, 0], [0, 0, 0]], b: [[0, 0, 0], [0, 0, 0], [0, 0, 0]] }, // arm: shoulder, elbow, hand / leg: hip, knee, foot
  idle: { l: [[-.98, -1.75, 0], [-1.45, -2.5, .1], [-1.35, -3.3, .45]], r: [[.98, -1.75, 0], [1.45, -2.5, .1], [1.35, -3.3, .45]], a: [[-.48, -3.7, 0], [-.55, -4.6, .1], [-.6, -5.5, 0]], b: [[.48, -3.7, 0], [.55, -4.6, .1], [.6, -5.5, 0]] },
  point: { l: [[-.98, -1.75, 0], [-1.9, -2.3, .2], [-1.1, -3.0, .7]], r: [[.98, -1.7, 0], [1.75, -.9, .2], [2.3, .5, .3]], a: [[-.48, -3.7, 0], [-1.0, -4.5, .3], [-1.3, -5.5, 0]], b: [[.48, -3.7, 0], [1.0, -4.55, .2], [.9, -5.5, 0]] },
  point2: { l: [[-.98, -1.75, 0], [-1.7, -2.5, .1], [-2.3, -3.2, .2]], r: [[.98, -1.7, 0], [1.5, -2.5, .6], [.2, -2.7, 1.2]], a: [[-.48, -3.7, 0], [-.8, -4.6, .2], [-.8, -5.5, 0]], b: [[.48, -3.7, 0], [1.1, -4.5, .5], [1.35, -5.5, 0]] },
  cross: { l: [[-.98, -1.75, 0], [-1.3, -2.75, .6], [.65, -2.15, 1.25]], r: [[.98, -1.75, 0], [1.3, -2.75, .6], [-.65, -2.3, 1.05]], a: [[-.48, -3.7, 0], [-1.1, -4.4, .5], [-.95, -5.5, 0]], b: [[.48, -3.7, 0], [1.1, -4.4, .5], [.95, -5.5, 0]] },
  cross2: { l: [[-.98, -1.7, 0], [-1.95, -1.6, .2], [-2.25, -.2, .4]], r: [[.98, -1.7, 0], [1.95, -1.6, .2], [2.25, -.2, .4]], a: [[-.48, -3.7, 0], [-.9, -4.6, .2], [-1.15, -5.5, 0]], b: [[.48, -3.7, 0], [.9, -4.6, .2], [1.15, -5.5, 0]] },
  spin: { l: [[-.98, -1.7, 0], [-1.9, -1.7, .1], [-2.8, -1.5, 0]], r: [[.98, -1.7, 0], [1.9, -1.7, .1], [2.8, -1.5, 0]], a: [[-.48, -3.7, 0], [-.45, -4.6, .05], [-.35, -5.5, 0]], b: [[.48, -3.7, 0], [1.25, -4.2, .6], [.6, -5.0, .2]] },
  spin2: { l: [[-.98, -1.7, 0], [-1.75, -.9, .1], [-1.5, .7, .2]], r: [[.98, -1.7, 0], [1.75, -.9, .1], [1.5, .7, .2]], a: [[-.48, -3.7, 0], [-.95, -4.6, .2], [-1.25, -5.5, 0]], b: [[.48, -3.7, 0], [.95, -4.6, .2], [1.25, -5.5, 0]] },
};
export function makeGuy(li, { legs = true } = {}) {
  const L = LOOKS[li], root = new T.Group(), head = new T.Group(), skin = SKIN(), hm = mat(L.hc, { roughness: .28 }); root.add(head);
  const jm = L.jc === 'chrome' ? chrome('#e9eaff', { roughness: .33 }) : mat(L.jc, { roughness: .28, sheen: .8, sheenColor: new T.Color(L.jc).lerp(new T.Color('#fff'), .5) });
  head.add(mesh(headDeform(new T.SphereGeometry(1, 96, 72)), skin));
  for (const s of [-1, 1]) head.add(ball(.24, skin, s * .98, -.02, -.02, [.55, 1, .8]), ball(.13, mat('#b9653f', { roughness: .6 }), s * 1.06, -.02, .06, [.4, 1, .7]));
  head.add(ball(.13, skin, 0, -.13, .99, [1, .85, .8]));
  // mouth + blush are painted on a skin-tight shell
  const cv = document.createElement('canvas'); cv.width = cv.height = 768; const x = cv.getContext('2d'), tx = new T.CanvasTexture(cv); tx.colorSpace = T.SRGBColorSpace; tx.anisotropy = 8;
  const sh = headDeform(new T.SphereGeometry(1, 96, 72)), sp = sh.attributes.position, uv = sh.attributes.uv; for (let i = 0; i < sp.count; i++) uv.setXY(i, sp.getZ(i) > .05 ? sp.getX(i) / 2.3 + .5 : 0, sp.getZ(i) > .05 ? sp.getY(i) / 2.3 + .5 : 0);
  const shell = mesh(sh, mat('#ffffff', { map: tx, transparent: true, roughness: .2 })); shell.scale.setScalar(1.008); shell.castShadow = false; head.add(shell);
  const eyes = [], lids = [], shuts = [], lm = skin, brows = [];
  for (const s of [-1, 1]) {
    const e = new T.Group(); e.position.set(s * .36, .13, .82); e.rotation.y = s * .28; e.scale.z = .62;
    e.add(ball(.255, mat('#ffffff', { roughness: .08 }), 0, 0, 0)); const ir = new T.Group(); e.add(ir);
    ir.add(ball(.195, mat('#5b2c12', { roughness: .05 }), 0, 0, .13, [1, 1, .85]), ball(.125, mat('#080308', { roughness: .03 }), 0, 0, .215, [1, 1, .7]), ball(.042, glow('#fff', 1.6), -.065, .08, .295), ball(.02, glow('#fff', 1.4), .065, -.055, .3));
    const lid = mesh(new T.SphereGeometry(.285, 40, 24, 0, Math.PI * 2, 0, Math.PI / 2), lm); const lash = mesh(new T.TorusGeometry(.284, .017, 12, 60), mat('#1a0a08', { roughness: .4 })); lash.rotation.x = PI2; lid.add(lash); e.add(lid); const shut = mesh(tube([[-.25, -.07, 0], [-.13, .05, .05], [0, .09, .07], [.13, .05, .05], [.25, -.07, 0]], u => .042 * (1.15 - .5 * Math.abs(u - .5))), mat('#1a0a08', { roughness: .35 }), s * .36, .1, .93); shut.rotation.y = s * .36; shut.visible = false; shuts.push(shut); head.add(e, shut); eyes.push(ir); lids.push(lid);
    const b = mesh(tube([[-.24, -.03, 0], [0, .05, .05], [.25, -.02, -.03]], u => .07 * (1.1 - .5 * Math.abs(u - .4))), hm); head.add(b); brows.push(b);
  }
  // hair
  if (L.hair === 'curl') {
    const gs = [], R = rng(5); for (let i = 0; i < 150; i++) { const y = 1 - 2 * (i + .5) / 150, r = Math.sqrt(1 - y * y), a = i * 2.39996, px = Math.cos(a) * r, pz = Math.sin(a) * r; if (y < -.25 || (pz > .2 && y < .62) || (pz > -.1 && y < .1)) continue; const q = .2 + R() * .075, s = new T.TorusKnotGeometry(q * .62, q * .42, 48, 12, 1, 2); s.rotateX(R() * 6); s.rotateY(R() * 6); s.translate(px * 1.1, y * 1.13 + .08, pz * 1.06); gs.push(s); }
    head.add(mesh(mergeGeometries(gs), hm), ball(1.03, hm, 0, .1, -.1, [1, 1, .97])); head.children[head.children.length - 1].geometry = new T.SphereGeometry(1.03, 48, 24, 0, 7, 0, 1.05);
  } else if (L.hair === 'spike') {
    const cap = mesh(new T.SphereGeometry(1.05, 48, 24, 0, 7, 0, 1.12), hm, 0, .05, -.06); cap.rotation.x = -.2; head.add(cap);
    for (let i = 0; i < 46; i++) { const y = 1 - (i + .5) / 46 * .85, r = Math.sqrt(1 - y * y), a = i * 2.39996, px = Math.cos(a) * r, pz = Math.sin(a) * r; if (pz > .55 && y < .62) continue; const n = V(px, y, pz - .1).normalize(), l = .62 + .3 * y, o = mesh(tube([n.clone().multiplyScalar(.85), n.clone().multiplyScalar(1.15), n.clone().multiplyScalar(1 + l)], u => mix(.25, .03, Math.pow(u, .8)), { seg: 16, rs: 14 }), hm); head.add(o); }
  } else if (L.hair === 'bob') {
    const cap = mesh(new T.SphereGeometry(1.1, 64, 32, 0, 7, 0, 1.25), hm, 0, .06, -.08); cap.rotation.x = -.24; head.add(cap);
    for (let i = 0; i < 24; i++) { const a = mix(.16, Math.PI * 2 - .16, i / 23) + Math.PI / 2, c = Math.cos(a), s = Math.sin(a); if (s > .72) continue; head.add(mesh(tube([[c * .8, .75, s * .75 - .05], [c * 1.14, .1, s * 1.05 - .05], [c * 1.18, -.75, s * 1.05], [c * 1.0, -1.25, s * .9 + .1]], u => .2 * (1 - .35 * u), { seg: 24, rs: 14 }), hm)); }
    for (let i = 0; i < 9; i++) { const a = mix(-.78, .78, i / 8); head.add(mesh(tube([[a * .5, 1.12, .35], [a * 1.0, .88, .78], [a * 1.14, .5 + Math.abs(a) * .05, .98 - a * a * .38]], .125, { seg: 14, rs: 12 }), hm)); }
  } else {
    const cm = mat('#1b1ce8', { roughness: .3 }), cap = mesh(new T.SphereGeometry(1.13, 64, 32, 0, 7, 0, 1.18), cm, 0, .08, -.04); cap.rotation.x = -.14; head.add(cap);
    const brim = mesh(tube([[-.98, .48, .5], [-.55, .5, 1.02], [0, .52, 1.2], [.55, .5, 1.02], [.98, .48, .5]], .11), cm); head.add(brim);
    const bill = mesh(new T.CylinderGeometry(.82, .82, .1, 48, 1, false, -Math.PI / 2, Math.PI), cm, 0, .5, .78); bill.scale.z = 1.05; bill.rotation.x = .16; head.add(bill); head.add(ball(.1, chrome('#ffd34d'), 0, 1.2, -.04));
    for (let i = 0; i < 16; i++) { const a = Math.PI + i / 15 * Math.PI; head.add(ball(.2, hm, Math.cos(a) * 1.0, .05 - (i % 3) * .12, Math.sin(a) * .92)); }
  }
  // accessories
  if (L.acc === 'visor') { const g = new T.CylinderGeometry(1.1, 1.06, .46, 64, 1, true, -1.15, 2.3), v = mesh(g, chrome('#6a5cff', { roughness: .03, side: 2, iridescenceThicknessRange: [300, 700] }), 0, .15, .02); head.add(v); for (const y of [.39, -.09]) head.add(mesh(tube([-1.12, -.6, 0, .6, 1.12].map(a => [Math.sin(a) * 1.1, y, Math.cos(a) * 1.1 + .02]), .035), mat('#0b0614'))); }
  if (L.acc === 'star') { for (const s of [-1, 1]) { const f = mesh(starGeo(.42, .22, .1), mat('#ff2e93', { roughness: .15 }), s * .42, .14, 1.08); f.rotation.y = s * .3; const i = mesh(starGeo(.28, .15, .1), chrome('#19e3ff', { roughness: .04 }), s * .435, .14, 1.13); i.rotation.y = s * .3; head.add(f, i); } head.add(mesh(tube([[-.16, .15, 1.13], [.16, .15, 1.13]], .05), mat('#ff2e93'))); }
  if (L.acc === 'phones') { const pm = mat('#f5f3ff', { roughness: .2 }); head.add(mesh(tube([[-1.22, 0, 0], [-1.15, .9, 0], [0, 1.45, 0], [1.15, .9, 0], [1.22, 0, 0]], .1), pm)); for (const s of [-1, 1]) { const c = mesh(new T.CylinderGeometry(.42, .42, .34, 40), pm, s * 1.2, -.02, 0); c.rotation.z = Math.PI / 2; const r = mesh(new T.TorusGeometry(.3, .045, 16, 40), glow('#19e3ff', 2.4), s * 1.38, -.02, 0, false); r.rotation.y = Math.PI / 2; head.add(c, r); } }
  if (L.acc === 'crown') { const gm = chrome('#ffbe2e', { iridescence: 0, roughness: .14 }); const c = new T.Group(); c.add(mesh(tube(Array.from({ length: 13 }, (_, i) => [Math.cos(i / 12 * 6.283) * .6, 0, Math.sin(i / 12 * 6.283) * .6]), .09), gm)); for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283 + .22, p = [Math.cos(a), Math.sin(a)]; c.add(mesh(tube([[p[0] * .6, 0, p[1] * .6], [p[0] * .7, .5, p[1] * .7]], u => mix(.17, .05, u)), gm), ball(.1, mat(i % 2 ? '#ff2e93' : '#19e3ff', { roughness: .05 }), p[0] * .71, .58, p[1] * .71)); } c.position.set(0, 1.2, 0); c.rotation.x = -.05; head.add(c); }
  // body
  root.add(mesh(tube([[0, -.85, -.05], [0, -1.6, -.05]], .36), skin));
  const prof = []; for (let i = 0; i <= 80; i++) { const u = i / 80; prof.push(new T.Vector2((u < .06 ? mix(.3, .8, u / .06) : mix(.95, 1.06, u)) * (.9 + .13 * Math.pow(Math.abs(Math.sin(u * 4.5 * Math.PI)), .5)), -1.38 - u * 2.35)); } prof.push(new T.Vector2(0, -3.7));
  const body = mesh(new T.LatheGeometry(prof.reverse(), 64), jm); body.scale.z = .74; root.add(body);
  const col = mesh(new T.TorusGeometry(.56, .23, 24, 48), jm, 0, -1.3, 0); col.rotation.x = Math.PI / 2 - .12; root.add(col);
  root.add(mesh(tube([[0, -1.5, .74], [0, -2.5, .8], [0, -3.55, .8]], .035), chrome('#fff')), (() => { const s = mesh(starGeo(.2, .1, .06), mat('#ffd21f'), .5, -2.15, .72); s.rotation.y = .4; return s; })());
  const M = { l: [jm], r: [jm] }, limbs = {}, pm = mat('#1a1630', { roughness: .5 }), shoes = {};
  for (const k of ['l', 'r']) { limbs[k] = mesh(new T.BufferGeometry(), jm); const h = new T.Group(); h.add(ball(.33, skin, 0, .12, 0, [1, 1.1, .75])); h.ix = mesh(tube([[0, .2, .05], [-.05, .7, .06], [-.03, 1.0, .1]], .105), skin); h.add(h.ix, ball(.135, skin, .06, .36, .2, [.85, 1, 1.1]), ball(.125, skin, .21, .3, .18, [.85, 1, 1.1]), mesh(tube([[-.16, 0, .1], [-.38, .22, .2], [-.3, .46, .26]], .105), skin)); limbs[k + 'h'] = h; root.add(limbs[k], h); }
  if (legs) for (const k of ['a', 'b']) { limbs[k] = mesh(new T.BufferGeometry(), pm); const s = new T.Group(); s.add(ball(.42, mat('#fff'), 0, .02, .2, [.85, .7, 1.35]), rbox(.78, .2, 1.3, .1, mat(L.jc === 'chrome' ? '#ff3f9e' : L.jc), 0, -.24, .2)); shoes[k] = s; root.add(limbs[k], s); }
  let sig = '';
  root.set = ({ pose = GP.idle, mouth = 0, wink = 0, blink = 0, lid = .25, look = [0, 0], brow = 0, hr = [0, 0, 0] } = {}) => {
    head.rotation.set(...hr);
    const s2 = `${mouth.toFixed(2)}`; if (s2 !== sig) {
      sig = s2; x.clearRect(0, 0, 768, 768); const k = 768 / 2.3, P = (a, b) => [384 + a * k, 384 - b * k], op = .17 + mouth * .24;
      for (const s of [-1, 1]) { const [a, b] = P(s * .62, -.2), q = x.createRadialGradient(a, b, 0, a, b, 62); q.addColorStop(0, 'rgba(255,60,90,.5)'); q.addColorStop(1, 'rgba(255,60,90,0)'); x.fillStyle = q; x.fillRect(a - 70, b - 70, 140, 140); }
      const pth = () => { x.beginPath(); x.moveTo(...P(-.4, -.4)); x.bezierCurveTo(...P(-.2, -.49), ...P(.22, -.49), ...P(.45, -.33)); x.bezierCurveTo(...P(.4, -.42 - op), ...P(.16, -.5 - op * 1.12), ...P(-.02, -.5 - op * 1.1)); x.bezierCurveTo(...P(-.22, -.5 - op), ...P(-.36, -.5 - op * .5), ...P(-.4, -.4)); x.closePath(); };
      pth(); x.fillStyle = '#4a0718'; x.fill(); x.save(); pth(); x.clip(); x.fillStyle = '#ff5b7d'; x.beginPath(); x.ellipse(...P(.03, -.62 - op), 78, 62, 0, 0, 7); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.moveTo(...P(-.5, -.3)); x.lineTo(...P(.5, -.2)); x.lineTo(...P(.45, -.43)); x.quadraticCurveTo(...P(.05, -.66), ...P(-.42, -.5)); x.fill(); x.restore();
      pth(); x.lineWidth = 11; x.strokeStyle = '#8a3a2c'; x.lineJoin = 'round'; x.stroke(); x.lineCap = 'round'; x.beginPath(); x.moveTo(...P(.43, -.26)); x.quadraticCurveTo(...P(.52, -.3), ...P(.49, -.38)); x.stroke(); tx.needsUpdate = true;
    }
    [0, 1].forEach(i => { const c = Math.max(blink, i ? wink : 0, lid); lids[i].rotation.x = mix(-.95, 1.5, c); lids[i].scale.setScalar(mix(1, 1.24, cl((c - .25) * 1.5))); shuts[i].visible = c > .8; eyes[i].parent.visible = c <= .8; eyes[i].rotation.set(-look[1] * .4, look[0] * .5, 0); const s = i ? 1 : -1; brows[i].position.set(s * .37, .46 + brow * .06 * (i ? 1.5 : .8) - (i ? wink * .07 : 0), .9 - brow * .02); brows[i].rotation.set(-.35, s * .35, s * (-.1 + brow * .04) * 1); brows[i].scale.x = s; });
    for (const k of ['l', 'r']) { const p = pose[k]; limbs[k].geometry.dispose(); limbs[k].geometry = tube(p, puff(.36, 5, .1), { seg: 50, rs: 20 }); const h = limbs[k + 'h'], d = V(...p[2]).sub(V(...p[1])).normalize(); h.position.set(...p[2]).addScaledVector(d, -.05); h.quaternion.setFromUnitVectors(V(0, 1, 0), d); h.scale.set(k === 'l' ? -1.1 : 1.1, 1.1, 1.1); }
    if (legs) for (const k of ['a', 'b']) { const p = pose[k]; limbs[k].geometry.dispose(); limbs[k].geometry = tube(p, u => mix(.44, .32, u), { seg: 20 }); shoes[k].position.set(...p[2]); shoes[k].position.y -= .1; shoes[k].rotation.y = k === 'a' ? -.35 : .35; }
  };
  root.head = head; root.set(); return root;
}
