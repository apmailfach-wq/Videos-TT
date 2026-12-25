// Toon 3D world of "Falschfahrer": materials, vehicles, people, cabin, winter motorway. Units: metres, driving direction -z.
import * as T from 'three';
import {mergeVertices, mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export {T};
export const rnd = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const ramp = new T.DataTexture(new Uint8Array([95, 170, 235, 255]), 4, 1, T.RedFormat);
ramp.minFilter = ramp.magFilter = T.NearestFilter; ramp.needsUpdate = true;
const soft = new T.DataTexture(new Uint8Array([118, 150, 196, 226, 244, 255, 255, 255]), 8, 1, T.RedFormat); soft.minFilter = soft.magFilter = T.LinearFilter; soft.needsUpdate = true;      // gentle light on skin and hair
const cache = {};
export const M = (color, o = {}) => cache[color + JSON.stringify(o)] ??= o.flat ? new T.MeshBasicMaterial({color}) : new T.MeshToonMaterial({color, gradientMap: o.soft ? soft : ramp, ...(o.glow ? {emissive: color, emissiveIntensity: o.glow} : {})});
export const INK = new T.ShaderMaterial({side: T.BackSide, uniforms: {w: {value: 1.9}, col: {value: new T.Color(0x1d1418)}},
  vertexShader: `uniform float w; void main(){ vec4 p=vec4(position,1.); vec3 n=normal;
  #ifdef USE_INSTANCING
  p=instanceMatrix*p; n=mat3(instanceMatrix)*n;
  #endif
  vec4 c=projectionMatrix*modelViewMatrix*p; vec3 q=normalize(normalMatrix*n); vec2 d=normalize(vec2(projectionMatrix[0][0]*q.x,projectionMatrix[1][1]*q.y)+1e-6);
  float f=clamp(26./c.w,.25,1.6); c.xy+=d*length(q.xy)*w*f*vec2(1./1080.,1./1920.)*2.*c.w; gl_Position=c; }`,
  fragmentShader: `uniform vec3 col; void main(){ gl_FragColor=vec4(col,1.); }`});
function hull(g) { return g.userData.hull ??= (() => { const c = g.clone(); for (const k of Object.keys(c.attributes)) if (k !== 'position') c.deleteAttribute(k); const m = mergeVertices(c, 1e-4); m.computeVertexNormals(); return m; })(); }
export function mesh(p, geo, mat, x = 0, y = 0, z = 0, o = {}) {
  const m = new T.Mesh(geo, typeof mat === 'number' ? M(mat) : mat); m.position.set(x, y, z);
  if (o.s) m.scale.set(...o.s); if (o.r) m.rotation.set(...o.r);
  if (o.ink !== false) m.add(new T.Mesh(hull(geo), INK));
  if (o.shadow !== false) m.castShadow = m.receiveShadow = true;
  p.add(m); return m;
}
const sph = new T.SphereGeometry(1, 32, 22);
export const ball = (p, c, x, y, z, a, b = a, d = a, o = {}) => mesh(p, sph, c, x, y, z, {s: [a, b, d], ...o});
export const box = (p, c, x, y, z, w, h, d, r = .02, o = {}) => mesh(p, new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2.01, h / 2.01, d / 2.01)), c, x, y, z, o);
const cyl1 = new T.CylinderGeometry(1, 1, 1, 20);
export const cyl = (p, c, x, y, z, r, h, o = {}) => mesh(p, cyl1, c, x, y, z, {s: [r, h, r], ...o});
const V = (...a) => new T.Vector3(...a), UP = V(0, 1, 0);
export function rod(p, c, a, b, r, o = {}) { const m = cyl(p, c, 0, 0, 0, r, 1, o); aim(m, V(...a), V(...b), r); return m; }
export function aim(m, a, b, r) { const d = b.clone().sub(a), l = d.length(); m.position.copy(a).addScaledVector(d, .5); m.quaternion.setFromUnitVectors(UP, d.divideScalar(l)); m.scale.set(r, l, r); }
export function label(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; }
const glowTex = label(128, 128, (g) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.18, 'rgba(255,255,255,.75)'); r.addColorStop(.45, 'rgba(255,255,255,.18)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
export function glow(p, color, x, y, z, s, op = 1) { const g = new T.Sprite(new T.SpriteMaterial({map: glowTex, color, transparent: true, opacity: op, blending: T.AdditiveBlending, depthWrite: false, fog: false})); g.position.set(x, y, z); g.scale.setScalar(s); p.add(g); return g; }

// ------------------------------------------------------------ vehicles (front = -z)
export function side(pts, width, taper = 0, bevel = .07) {
  const s = new T.Shape(); s.moveTo(...pts[0]); const c = [...pts.slice(1), pts[0]];
  for (const p of c) p.length > 2 ? s.quadraticCurveTo(...p) : s.lineTo(...p);
  const g = new T.ExtrudeGeometry(s, {depth: width - 2 * bevel, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 3, curveSegments: 8});
  g.translate(0, 0, -(width - 2 * bevel) / 2); g.rotateY(Math.PI / 2);
  if (taper) { g.computeBoundingBox(); const {min, max} = g.boundingBox, a = g.attributes.position; for (let i = 0; i < a.count; i++) a.setX(i, a.getX(i) * (1 - taper * (a.getY(i) - min.y) / (max.y - min.y))); g.computeVertexNormals(); }
  return g;
}
export function wheel(p, x, y, z, r, w, rim = 0xaeb6c4) {
  const g = new T.Group(); g.position.set(x, y, z); p.add(g);
  cyl(g, 0x17171c, 0, 0, 0, r, w, {r: [0, 0, Math.PI / 2]}); cyl(g, rim, Math.sign(x) * .015, 0, 0, r * .66, w, {r: [0, 0, Math.PI / 2]});
  for (let i = 0; i < 5; i++) box(g, 0x2a2c34, Math.sign(x) * (w / 2 + .018), 0, 0, .02, r * 1.2, .035, .005, {r: [i * Math.PI / 5, 0, 0], ink: false});
  (p.userData.wheels ??= []).push(g); return g;
}
const plateTex = s => label(256, 60, (g, w, h) => { g.fillStyle = '#f4f4ee'; g.fillRect(0, 0, w, h); g.fillStyle = '#1b46a8'; g.fillRect(0, 0, 28, h); g.fillStyle = '#111'; g.font = '900 46px Inter'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 142, 33); });
export function plate(p, s, y, z, back) { const m = new T.Mesh(new T.PlaneGeometry(.52, .12), new T.MeshBasicMaterial({map: plateTex(s)})); m.position.set(0, y, z); if (!back) m.rotation.y = Math.PI; p.add(m); }
export function bmw(s = 'OMA 1') {
  const g = new T.Group(), P = M(0x50545f), D = 0x15161c, GL = M(0x24324c);
  mesh(g, side([[-2.3, .42], [-2.36, .8, -2.2, .95], [-1.5, 1.0], [.75, .98], [2.0, .86, 2.32, .66], [2.36, .3], [-2.3, .28]], 1.9), P);
  mesh(g, side([[-1.95, .95], [-.95, 1.38, -.55, 1.41], [.0, 1.42, .3, 1.38], [1.15, .95]], 1.62, .24, .05), GL);
  mesh(g, side([[-1.2, 1.36], [-.6, 1.45, -.3, 1.46], [.1, 1.45, .32, 1.38], [-.3, 1.41]], 1.3, .05, .03), P);
  for (const s of [-1, 1]) {
    box(g, D, s * .2, .63, -2.4, .27, .42, .06, .07);                                          // tall kidneys
    for (let i = 0; i < 5; i++) box(g, 0x5b606e, s * .2, .49 + i * .07, -2.435, .22, .012, .02, .005, {ink: false});
    box(g, D, s * .68, .74, -2.26, .46, .13, .2, .04, {r: [0, s * -.2, 0]});
    box(g, M(0xfff6d8, {flat: 1}), s * .62, .755, -2.37, .3, .035, .04, .01, {r: [0, s * -.2, 0], ink: false});
    box(g, D, s * .7, .42, -2.34, .4, .2, .1, .04);
    box(g, M(0xff2a20, {glow: .8}), s * .68, .82, 2.3, .46, .07, .1, .03);
    box(g, P, s * 1.02, 1.0, -.72, .2, .14, .12, .05);
    rod(g, D, [s * .82, .98, -1.12], [s * .63, 1.38, -.32], .03, {ink: false});
    box(g, D, s * .955, .34, 0, .05, .12, 2.6, .02);
    wheel(g, s * .86, .36, -1.45, .36, .26); wheel(g, s * .86, .36, 1.4, .36, .26);
    for (const q of [.32, .5]) cyl(g, 0x9aa0ae, s * q, .32, 2.4, .05, .1, {r: [Math.PI / 2, 0, 0]});
  }
  box(g, 0x3c3f49, 0, 1.0, -1.4, .5, .03, 1.1, .015, {ink: false, r: [-.07, 0, 0]});
  cyl(g, 0xf4f6fa, 0, .885, -2.24, .055, .03, {r: [Math.PI / 2 - .5, 0, 0]}); cyl(g, 0x2a78d4, 0, .888, -2.25, .036, .035, {r: [Math.PI / 2 - .5, 0, 0], ink: false});
  [0x49a4e6, 0x20308c, 0xe02b31].forEach((c, i) => box(g, M(c, {flat: 1}), .27 + i * .025, .52, -2.45, .02, .06, .01, .002, {ink: false}));
  plate(g, s, .345, -2.47); plate(g, s, .58, 2.42, true);
  g.userData.lamps = [-1, 1].map(s => glow(g, 0xfff0c8, s * .64, .75, -2.5, 1.0, .8));
  g.userData.hazard = [[-.86, .72, -2.45], [.86, .72, -2.45], [-.86, .8, 2.45], [.86, .8, 2.45]].map(a => glow(g, 0xff9a18, ...a, 1.7, 1));
  g.userData.tail = [-1, 1].map(s => glow(g, 0xff2010, s * .68, .82, 2.42, .8, .7));
  return g;
}
export function car(color, kind = 0, sign) {
  const g = new T.Group(), P = M(color), GL = M(0x2b3d5c), D = 0x16171d, roof = [1.5, 1.62, 1.95][kind], back = [-1.75, -2.0, -2.1][kind];
  mesh(g, side([[-2.12, .4], [-2.15, .95, -2.0, .98], [.95, .98], [1.95, .88, 2.1, .72], [2.12, .3], [-2.12, .3]], 1.78), P);
  mesh(g, side([[back, .95], [back + .15, roof - .06, back + .4, roof], [.1, roof, .3, roof - .05], [1.1, .95]], 1.6, .18, .05), GL);
  mesh(g, side([[back + .1, roof - .06], [back + .3, roof + .04], [.1, roof + .04, .32, roof - .04]], 1.36, .04, .03), P);
  for (const s of [-1, 1]) {
    for (const z of [.0, 1.05]) rod(g, P, [s * .83, .98, z], [s * .69, roof - .02, z + (z ? -.05 : .1)], .045, {ink: false});
    box(g, M(0xfff6d8, {flat: 1}), s * .62, .7, -2.13, .36, .16, .08, .05); box(g, M(0xff2a20, {glow: .8}), s * .68, .8, 2.13, .26, .16, .08, .04);
    box(g, D, s * .98, 1.02, -.75, .16, .13, .1, .04);
    wheel(g, s * .8, .34, -1.3, .34, .22); wheel(g, s * .8, .34, 1.3, .34, .22);
  }
  box(g, D, 0, .5, -2.13, 1.1, .16, .08, .04); box(g, D, 0, .32, 0, 1.6, .1, 3.9, .03, {ink: false}); plate(g, sign ?? ['HH AK 7', 'KS LM 42', 'M TT 88'][kind], .36, -2.19); if (sign) plate(g, sign, .56, 2.215, true);
  g.userData.lamps = [-1, 1].map(s => glow(g, 0xfff2cc, s * .62, .7, -2.3, 2.4, .95));
  return g;
}
export function police() {
  const g = car(0xdfe5ee, 1), B = 0x1f55c0; for (const s of [-1, 1]) { box(g, B, s * .925, .78, 0, .02, .2, 3.5, .005, {ink: false}); box(g, 0xd8ff2a, s * .925, .62, 0, .02, .1, 3.5, .005, {ink: false}); }
  box(g, B, 0, .985, -1.55, 1.2, .02, .7, .01, {ink: false}); const tx = label(512, 128, (c, w, h) => { c.fillStyle = '#fff'; c.font = '900 104px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('POLIZEI', w / 2, h / 2); }), m = new T.Mesh(new T.PlaneGeometry(1.1, .3), new T.MeshBasicMaterial({map: tx, transparent: true})); m.position.set(0, 1.02, -1.6); m.rotation.set(-Math.PI / 2 + .1, 0, Math.PI, 'YXZ'); m.rotation.set(-Math.PI / 2, 0, Math.PI); g.add(m);
  box(g, 0x20242e, 0, 1.72, -.2, 1.25, .06, .3, .03); g.userData.blue = [-1, 1].map(s => { box(g, M(0x2f7dff, {glow: 1}), s * .4, 1.8, -.2, .42, .13, .24, .05); return glow(g, 0x3f8cff, s * .4, 1.82, -.35, 4, 1); }); return g;
}
export function lorry(cabC, boxC = 0xe9ebf0, text = 'NACHTFRACHT') {
  const g = new T.Group(), P = M(cabC), D = 0x17181e;
  mesh(g, side([[-1.0, .6], [-1.0, 3.35, -.8, 3.5], [.6, 3.45, .75, 3.2], [1.15, 1.9], [1.2, .5], [-1.0, .5]], 2.46, 0, .06), P, 0, 0, -6.6);
  box(g, M(0x2b3d5c), 0, 2.45, -7.66, 2.15, .95, .1, .06, {r: [-.31, 0, 0]});
  box(g, P, 0, 3.55, -6.2, 2.1, .5, 1.1, .16);
  box(g, D, 0, 1.45, -7.8, 1.9, .55, .1, .05); for (let i = 0; i < 4; i++) box(g, 0x8a90a0, 0, 1.26 + i * .13, -7.86, 1.8, .035, .03, .01, {ink: false});
  box(g, 0x2a2c35, 0, .72, -7.75, 2.46, .5, .3, .08);
  for (const s of [-1, 1]) {
    box(g, M(0xfff6d8, {flat: 1}), s * .92, .82, -7.92, .42, .2, .06, .05); box(g, D, s * 1.42, 2.4, -7.45, .2, .75, .16, .05);
    box(g, M(0xffb030, {flat: 1}), s * .7, 3.78, -6.77, .16, .07, .04, .02, {ink: false});
    for (const z of [-6.9, -4.6, 3.2, 4.4, 5.6]) wheel(g, s * 1.08, .52, z, .52, .34);
    box(g, M(0xff2a20, {glow: .8}), s * .95, .9, 7.02, .4, .16, .06, .03);
  }
  box(g, 0x2a2c35, 0, .95, .3, 1.0, .22, 12.6, .05); box(g, boxC, 0, 2.6, .95, 2.55, 2.85, 12.1, .06);
  const tx = label(1024, 230, (c, w, h) => { c.fillStyle = '#' + cabC.toString(16).padStart(6, '0'); c.font = '900 150px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, w / 2, h / 2, w - 40); });
  for (const s of [-1, 1]) { const m = new T.Mesh(new T.PlaneGeometry(9, 2), new T.MeshToonMaterial({map: tx, transparent: true, gradientMap: ramp})); m.position.set(s * 1.285, 2.6, .95); m.rotation.y = s * Math.PI / 2; g.add(m); }
  g.userData.lamps = [-1, 1].map(s => glow(g, 0xfff2cc, s * .92, .82, -8.05, 3.4, 1)); return g;
}

// ------------------------------------------------------------ people (face = -z, origin = hip)
const SKC = 0xf6cfab, SK = M(SKC, {soft: 1}), SKD = M(0xeeb48f, {soft: 1});
// Oma's wrinkles, one side: radius, strength, points (x, y) on the face
const WRINKLES = [
  [3.6, .5, [.034, -.036], [.05, -.052], [.06, -.074], [.061, -.092]],             // nose to mouth
  [2.8, .42, [.052, -.104], [.056, -.116], [.054, -.128]],                          // corner of the mouth
  [2.6, .36, [.036, -.044], [.06, -.05], [.088, -.043]],                            // under the glasses
  [2.4, .32, [.078, -.066], [.09, -.082], [.093, -.1]],                             // cheek
  [2.6, .42, [.134, .03], [.146, .038], [.156, .041]], [2.6, .42, [.135, .016], [.148, .016], [.158, .013]], [2.4, .38, [.132, .002], [.144, -.006], [.153, -.014]],      // crow's feet
  [2.8, .4, [0, .108], [.03, .111], [.066, .105]], [2.6, .36, [0, .123], [.03, .126], [.058, .121]],       // forehead
  [2.4, .34, [0, -.134], [.014, -.133], [.026, -.137]],                             // chin
];
const WRINKLES_OPA = [
  [3.8, .52, [.05, -.04], [.068, -.056], [.079, -.08], [.078, -.1]],                // beside the moustache
  [3, .46, [.032, -.03], [.058, -.04], [.09, -.031]], [2.4, .32, [.05, -.05], [.07, -.053], [.092, -.044]],      // bags under the eyes
  [2.8, .44, [.118, .046], [.134, .056], [.146, .06]], [2.8, .44, [.12, .028], [.136, .029], [.15, .027]], [2.6, .4, [.117, .01], [.132, .002], [.144, -.006]],      // crow's feet
  [2.6, .36, [.1, -.062], [.11, -.08], [.109, -.1]],                                // cheek
  [2.8, .4, [0, .073], [.004, .061], [.006, .05]],                                  // between the brows
  [2.4, .36, [0, -.137], [.014, -.136], [.026, -.14]],                              // chin
];
// skin with soft blush and flat freckles painted on, nothing sticks out
const face = who => new T.MeshToonMaterial({gradientMap: soft, map: label(2048, 1024, (c, w, h) => {
  c.fillStyle = '#' + SKC.toString(16); c.fillRect(0, 0, w, h);
  const at = (x, y, z) => { const l = Math.hypot(x, y, z); return [((Math.atan2(z, -x) / 2 / Math.PI + 1) % 1) * w, Math.acos(y / l) / Math.PI * h]; };
  for (const s of [-1, 1]) {
    const [x, y] = at(s * .104, -.05, -.118), g = c.createRadialGradient(0, 0, 0, 0, 0, 92); g.addColorStop(0, 'rgba(236,120,104,.46)'); g.addColorStop(.45, 'rgba(236,120,104,.27)'); g.addColorStop(1, 'rgba(236,120,104,0)');
    c.save(); c.translate(x, y); c.scale(1.15, .85); c.fillStyle = g; c.fillRect(-92, -92, 184, 184); c.restore();
    if (who === 'finn') for (const [a, b, r] of [[.066, -.028, 4.6], [.08, -.04, 3.8], [.09, -.024, 4.4], [.104, -.038, 3.6], [.074, -.052, 3.4]]) { const [p, q] = at(s * a, b, -Math.sqrt(.0289 - a * a - b * b)); c.fillStyle = 'rgba(178,104,62,.6)'; c.beginPath(); c.arc(p, q, r, 0, 7); c.fill(); }
    for (const [r, al, ...P] of who === 'oma' ? WRINKLES : who === 'opa' || who === 'sick' ? WRINKLES_OPA : []) {                       // tapered crease with a light edge below it
      const C = new T.CatmullRomCurve3(P.map(([x, y]) => V(x, y, 0))), N = 40;
      for (const [dy, col, f] of [[.0032, `rgba(255,236,214,${al * .55})`, 1.1], [0, `rgba(176,104,78,${al})`, 1]]) for (let i = 0; i <= N; i++) { const q = C.getPoint(i / N), y = q.y - dy, [X, Y] = at(s * q.x, y, -Math.sqrt(Math.max(1e-5, .0289 - q.x * q.x - y * y))); c.fillStyle = col; c.beginPath(); c.arc(X, Y, Math.max(.4, r * f * Math.pow(Math.sin((.06 + .9 * i / N) * Math.PI), .7)), 0, 7); c.fill(); }
    }
  }
})});
export const clock = {t: 0};
// inside of the mouth: dark throat, upper teeth, tongue lying flat and low at the back
const MOUTH = () => new T.ShaderMaterial({uniforms: {m: {value: 0}}, vertexShader: 'varying vec2 p; void main() { p = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: `varying vec2 p; uniform float m; void main() { vec3 c = mix(vec3(.035, .004, .008), vec3(.13, .018, .026), smoothstep(.2, 1., length(p)));
    float k = smoothstep(.3, .75, m), e = -.98 + .44 * k - .38 * p.x * p.x, a = smoothstep(.16, -.1, p.y - e) * k; vec3 g = mix(vec3(.2, .04, .05), vec3(.42, .115, .125), smoothstep(.05, -.45, p.y - e)); g *= 1. - .22 * smoothstep(.09, .0, abs(p.x)); c = mix(c, g, a);
    float t = smoothstep(.18, .34, m), y = .6 + .1 * p.x * p.x; c = mix(c, vec3(.86, .82, .76) * mix(.62, 1., smoothstep(y, y + .3, p.y)), smoothstep(y - .03, y + .03, p.y) * t * smoothstep(.8, .7, abs(p.x)));
    gl_FragColor = vec4(c, 1.); #include <colorspace_fragment>
  }`.replace('; #include', ';\n #include')});
const stroke = (g, P, r, m, f) => { const c = new T.CatmullRomCurve3(P), t = new T.TubeGeometry(c, 20, r, 10), a = t.attributes.position; for (let i = 0; i <= 20; i++) { const p = c.getPointAt(i / 20), k = f(i / 20); for (let e = 0; e <= 10; e++) { const n = i * 11 + e; a.setXYZ(n, p.x + (a.getX(n) - p.x) * k, p.y + (a.getY(n) - p.y) * k, p.z + (a.getZ(n) - p.z) * k); } } t.computeVertexNormals(); return mesh(g, t, m, 0, 0, 0, {ink: false}); };
const skull = () => { const g = new T.SphereGeometry(.17, 56, 40), a = g.attributes.position; for (let i = 0; i < a.count; i++) { const y = a.getY(i) / .17, d = Math.max(0, -y), k = Math.max(0, 1 - Math.abs(y + .15) * 2.2); a.setX(i, a.getX(i) * (1 - .2 * d * d + .015 * k)); if (a.getZ(i) > 0) a.setZ(i, a.getZ(i) * (1 - .1 * d)); } g.computeVertexNormals(); return g; };
export function person(who) {
  const g = new T.Group(), h = new T.Group(), u = g.userData, blond = who === 'driver'; u.head = h; h.position.set(0, .7, 0); g.add(h); u.who = who; if (blond) who = 'medic';
  const top = {oma: 0x8a3f8f, finn: 0x323a4e, opa: 0x2f73c4, cop: 0x1d3563, medic: 0xc2242c, sick: 0xbfd9ea}[who];
  const body = new T.LatheGeometry([[0, -.06], [.17, -.05], [.2, .04], [.195, .2], [.2, .34], [.165, .44], [.08, .49], [0, .5]].map(a => new T.Vector2(...a)), 28);
  u.body = mesh(g, body, top, 0, 0, 0, {s: [1.08, 1, .8]});
  cyl(g, SK, 0, .51, 0, .058, .12);
  if (who === 'finn') { const L = (dr, c, p0, len) => { const m = mesh(g, new T.LatheGeometry([[.175, -.05], [.2, .04], [.195, .2], [.2, .34], [.165, .44], [.1, .485]].map(([r, y]) => new T.Vector2(r + dr, y)), 12, Math.PI + p0, len), new T.MeshToonMaterial({color: c, gradientMap: ramp, side: T.DoubleSide}), 0, 0, 0, {s: [1.08, 1, .8], ink: false}); (u.front ??= []).push(m); }; L(.004, 0xf4f6fa, -.36, .72); L(.008, 0x1d2230, -.44, .1); L(.008, 0x1d2230, .34, .1); mesh(g, new T.TorusGeometry(.085, .028, 10, 24), 0x262c3c, 0, .475, 0, {r: [Math.PI / 2, 0, 0]}); }
  if (who === 'oma') { mesh(g, new T.TorusGeometry(.08, .03, 10, 24), 0xa65bab, 0, .475, 0, {r: [Math.PI / 2, 0, 0]}); // string of pearls all the way round the neck, resting on collar and jumper
    const N = 38, rad = y => { const P = [[.2, .34], [.165, .44], [.08, .49]], k = y < .44 ? 0 : 1, q = (y - P[k][1]) / (P[k + 1][1] - P[k][1]); return P[k][0] + (P[k + 1][0] - P[k][0]) * q; };
    for (let i = 0; i < N; i++) { const a = i / N * Math.PI * 2, f = (1 + Math.cos(a)) / 2, y = .474 - .074 * Math.pow(f, 1.5), r = rad(y), d = Math.max(0, .031 ** 2 - (y - .475) ** 2), c = .08 + Math.sqrt(d); ball(g, 0xfaf6ea, Math.sin(a) * (Math.max(r * 1.08, c) + .006), y + .004, -Math.cos(a) * (Math.max(r * .8, c) + .006), .0118, .0118, .0118, {ink: false}); } }
  if (who === 'cop') { for (const s of [-1, 1]) box(g, 0x9fc4ea, s * .05, .465, -.105, .09, .05, .05, .015, {r: [.5, 0, s * .55]}); box(g, 0x10182c, 0, .43, -.14, .04, .09, .02, .01, {r: [-.45, 0, 0], ink: false}); }
  if (who === 'opa') for (const s of [-1, 1]) box(g, 0xeef2fa, s * .055, .47, -.1, .1, .05, .06, .015, {r: [.5, 0, s * .55]});
  // head
  mesh(h, skull(), face(who), 0, 0, 0, {s: [1, 1.09, .97]});
  for (const s of [-1, 1]) { ball(h, SK, s * .172, -.01, .005, .026, .042, .03); ball(h, SKD, s * .182, -.01, -.008, .012, .024, .02, {ink: false}); }
  ball(h, SKD, 0, -.026, -.174, .0205, .0165, .02, {ink: false}); for (const s of [-1, 1]) ball(h, SKD, s * .0155, -.031, -.166, .0105, .0095, .012, {ink: false}); ball(h, SK, 0, .002, -.1665, .0115, .03, .012, {ink: false, r: [-.16, 0, 0]});
  u.eyes = [-1, 1].map(s => {
    const e = new T.Group(); e.position.set(s * .06, .03, -.1395); e.rotation.y = -s * .3; e.scale.set(1, 1.12, .62); h.add(e);
    ball(e, M(0xffffff, {glow: .35}), 0, 0, 0, .05);
    const iris = new T.Group(); e.add(iris); ball(iris, {oma: 0x3f86cf, cop: 0x8a5a30, medic: 0x5f7f9a}[who] ?? 0x3f9a55, 0, 0, -.038, .025, .025, .013, {ink: false}); ball(iris, 0x0c0c12, 0, 0, -.0435, .0135, .0135, .009, {ink: false}); ball(iris, M(0xffffff, {flat: 1}), -.008, .01, -.0495, .0055, .0055, .004, {ink: false});
    const lid = mesh(e, new T.SphereGeometry(.0558, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), SK, 0, 0, 0, {ink: false}); const edge = mesh(lid, new T.TorusGeometry(.0558, .0022, 6, 30), 0x4a2c24, 0, 0, 0, {r: [Math.PI / 2, 0, 0], ink: false});
    return {e, iris, lid, edge};
  });
  const hair = {oma: 0xe6e7ee, finn: 0xd9541e, opa: 0xcfc6bc, sick: 0xcfc6bc, medic: 0x4a3226, cop: 0x5b3a26}[who], browC = {oma: 0xb9bcc8, finn: 0xa8401a, opa: 0xa9988a, sick: 0xa9988a, medic: 0x3a261c, cop: 0x4c3020}[blond ? 'opa' : who];
  u.brows = [-1, 1].map(s => (() => { // one soft hair stroke that follows the forehead
    const b = new T.Group(), Y = .086, P = [0, .25, .5, .75, 1].map(k => { const x = .03 + k * .066, y = Y + .011 * Math.sin((k * .85 + .1) * Math.PI) - .003 * k, q = y / 1.09; return V(s * (x - .062), y - Y, -Math.sqrt(.0289 - q * q - x * x) * .97 - .003); });
    b.position.set(s * .062, Y, 0); h.add(b); const g2 = new T.TubeGeometry(new T.CatmullRomCurve3(P), 20, .0088, 8), a = g2.attributes.position, c = new T.CatmullRomCurve3(P);
    for (let r = 0; r <= 20; r++) { const k = r / 20, m = c.getPointAt(k), f = Math.min(1, .3 + k * 2.6) * (1 - .8 * k * k) * .86; for (let e = 0; e <= 8; e++) { const n = r * 9 + e; a.setXYZ(n, m.x + (a.getX(n) - m.x) * f, m.y + (a.getY(n) - m.y) * f, m.z + (a.getZ(n) - m.z) * f); } } g2.computeVertexNormals(); mesh(b, g2, M(browC, {soft: 1}), 0, 0, 0, {ink: false}); return b; })());
  u.mouth = new T.Group(); u.mouth.position.set(0, -.088, -.136); u.mouth.rotation.x = .45; h.add(u.mouth);
  u.open = ball(u.mouth, MOUTH(), 0, 0, 0, .035, .02, .014, .014, {ink: false}); u.lips = mesh(u.mouth, new T.TorusGeometry(1, .1, 10, 40), M({oma: 0xc0656a}[who] ?? 0xcf8371, {soft: 1}), 0, 0, -.004, {ink: false});
  u.tear = [-1, 1].map(s => { const b = ball(h, new T.MeshBasicMaterial({color: 0xe4f6ff, transparent: true, opacity: .9}), 0, 0, 0, .0085, .013, .006, {ink: false}); b.userData.s = s; b.visible = false; return b; });
  const line = () => stroke(u.mouth, Array.from({length: 9}, (_, i) => { const a = -.92 + i * .23; return V(.043 * Math.sin(a), -.04 * Math.cos(a), 0); }), .0036, M(0x6b2a28, {soft: 1}), k => .25 + .75 * Math.pow(Math.sin(k * Math.PI), .6));
  u.smile = line(); u.smile.position.set(0, .034, -.018); u.frown = line(); u.frown.position.set(0, -.031, -.029); u.frown.rotation.z = Math.PI;
  const R = rnd(7);
  if (who === 'oma') {
    mesh(h, new T.SphereGeometry(.185, 32, 20, 0, Math.PI * 2, 0, 1.75), hair, 0, .012, .03, {r: [.42, 0, 0]});
    for (let i = 0; i < 13; i++) { const a = -1.35 + i * .225; ball(h, i % 2 ? hair : 0xd3d5e0, Math.sin(a) * .15, .1 + Math.cos(a) * .055, -.085 + Math.abs(a) * .035, .036, .062, .03, {r: [.7, 0, -a * .9]}); }
    for (const s of [-1, 1]) for (let i = 0; i < 4; i++) ball(h, i % 2 ? hair : 0xd3d5e0, s * (.17 + .006 * i), .065 - i * .042, .0 + i * .008, .034, .034, .034);
    const n0 = h.children.length; ball(h, hair, 0, .2, .075, .085, .07, .085); mesh(h, new T.TorusGeometry(.05, .02, 10, 24), 0xd3d5e0, 0, .235, .07, {r: [1.75, 0, 0]}); rod(h, 0xb4622a, [-.13, .19, .02], [.13, .255, .06], .008); ball(h, 0xe23a55, .135, .257, .06, .018); u.bun = h.children.slice(n0);
    for (const s of [-1, 1]) { mesh(h, new T.TorusGeometry(.063, .0085, 10, 36), 0x2c1d22, s * .066, .026, -.183, {r: [0, -s * .22, 0]}); rod(h, 0x2c1d22, [s * .126, .035, -.165], [s * .176, .03, -.02], .006); ball(h, 0xfaf6ea, s * .178, -.062, 0, .016); }
    rod(h, 0x2c1d22, [-.012, .034, -.196], [.012, .034, -.196], .007); u.glasses = h.children.slice(n0 + u.bun.length).filter((_, i) => i !== 2 && i !== 5);      // without the earrings
  } else if (who === 'finn' || who === 'medic') {
    const tone = blond ? [0xd9a94e, 0xe6bb66, 0xc4933c, 0xefca7c] : who === 'medic' ? [0x4a3226, 0x563c2e, 0x432c21, 0x5f4433] : [0xc9501f, 0xd9602a, 0xb94619, 0xe06c33];
    mesh(h, new T.SphereGeometry(.176, 40, 24, 0, Math.PI * 2, 0, 1.75), M(tone[2], {soft: 1}), 0, .0, .016, {r: [.42, 0, 0]});
    // locks lie on the skull: a = angle around the head (0 = nose), y = height
    const on = (a, y, d) => { const q = y / 1.09, r = Math.sqrt(Math.max(.0001, .0289 - q * q)) + d; return V(Math.sin(a) * r, y, -Math.cos(a) * r * .97); };
    const lock = (a, y0, a1, y1, r, c, d = .004) => stroke(h, [0, .3, .6, .85, 1].map(k => on(a + (a1 - a) * k * k, y0 + (y1 - y0) * k, d + Math.sin(k * Math.PI) * .006 - k * .003)), r, M(tone[c % 4], {soft: 1}), k => Math.pow(1 - k, .55) * .95 + .05);
    [[-.72, -.62, .112], [-.5, -.34, .117], [-.3, -.1, .112], [-.1, .12, .118], [.1, .34, .113], [.3, .54, .116], [.52, .76, .11], [.72, .92, .104]].forEach(([a, b, y], i) => lock(a, .162, b, y, .0225, i));      // fringe, swept to one side
    for (const s of [-1, 1]) [[.95, 1.0, .068], [1.1, 1.13, .03], [1.24, 1.24, -.012], [1.38, 1.36, -.03], [1.75, 1.78, .0], [1.95, 1.98, -.04], [2.15, 2.18, -.055]].forEach(([a, b, y], i) => lock(s * a, .135, s * b, y, .021, i + (s > 0), .003));      // temples, in front of and behind the ear
    if (who === 'medic') { for (let j = 0; j < 3; j++) for (let i = 0; i < 9; i++) { const a = -1.5 + i * .375; stroke(h, [0, .5, 1].map(k => { const e = .93 + j * .36 - k * .4, R = .178 + .01 * Math.sin(k * 3); return V(Math.sin(a + k * .15) * Math.cos(e) * R, Math.sin(e) * R * 1.07 + .004, -Math.cos(a + k * .15) * Math.cos(e) * R + .012); }), .03, M(tone[(i + j) % 4], {soft: 1}), k => 1 - .8 * k * k); } }
    else { const cap = new T.Group(); u.cap = cap; cap.position.set(0, .048, .014); cap.rotation.x = .36; h.add(cap); mesh(cap, new T.SphereGeometry(.194, 44, 22, 0, Math.PI * 2, 0, 1.36), 0x1b1d26, 0, 0, 0); mesh(cap, new T.TorusGeometry(.1905, .0055, 8, 60), 0x2b2f3d, 0, .041, 0, {r: [Math.PI / 2, 0, 0], ink: false});
    ball(cap, M(0xc9501f, {soft: 1}), 0, .066, -.176, .05, .034, .017, {r: [.36, 0, 0], ink: false}); mesh(cap, new T.TorusGeometry(.05, .0075, 8, 28, Math.PI), 0x2b2f3d, 0, .05, -.185, {r: [.36, 0, 0]});
    ball(cap, 0x1b1d26, 0, .03, .25, .11, .012, .1, {r: [.1, 0, 0]}); ball(cap, 0xd9541e, 0, .194, 0, .014, .009, .014); }
  } else if (who === 'cop') {
    mesh(h, new T.SphereGeometry(.178, 32, 20, 0, Math.PI * 2, 0, 1.6), hair, 0, .0, .022, {r: [.4, 0, 0]}); for (const s of [-1, 1]) ball(h, hair, s * .164, .03, -.03, .016, .06, .035);
    mesh(h, new T.CylinderGeometry(.187, .18, .062, 40), 0x14264c, 0, .128, .0, {r: [.1, 0, 0]}); mesh(h, new T.CylinderGeometry(.1885, .1885, .012, 40), 0xd9dee8, 0, .152, .002, {r: [.1, 0, 0], ink: false}); mesh(h, new T.SphereGeometry(.232, 40, 18, 0, Math.PI * 2, 0, 1.6), 0xfafcff, 0, .165, .01, {s: [1, .33, 1], r: [.1, 0, 0]});
    ball(h, 0x14151c, 0, .1, -.165, .135, .013, .085, {r: [-.3, 0, 0]}); { const st = new T.Shape(); for (let i = 0; i < 16; i++) { const a = i * Math.PI / 8, r = i % 2 ? .021 : .036; st[i ? 'lineTo' : 'moveTo'](Math.sin(a) * r, Math.cos(a) * r); } const sg = new T.ExtrudeGeometry(st, {depth: .008, bevelEnabled: false}); mesh(h, sg, M(0xdfe5ee, {glow: .25}), 0, .158, -.206, {r: [-.1, 0, 0]}); ball(h, 0x1f55c0, 0, .158, -.207, .013, .013, .006, {ink: false}); }
  } else {
    mesh(h, new T.SphereGeometry(.18, 32, 20, 0, Math.PI * 2, 0, 1.55), hair, 0, .015, .03, {r: [.45, 0, 0]});
    for (let i = 0; i < 9; i++) ball(h, i % 2 ? hair : 0xb9afa4, -.115 + i * .029, .147 + Math.sin(i / 8 * Math.PI) * .03, -.075, .025, .05, .07, {r: [.5, 0, -.5 + i * .1]});
    for (const s of [-1, 1]) { ball(h, hair, s * .166, .02, -.02, .018, .06, .04); ball(h, hair, s * .032, -.056, -.172, .042, .014, .016, {r: [0, 0, -s * .28]}); }
  }
  // arms, hands
  u.arms = [-1, 1].map(s => { const a = {s, up: cyl(g, top, 0, 0, 0, .06, 1), lo: cyl(g, top, 0, 0, 0, .052, 1), sh: ball(g, top, 0, 0, 0, .068), el: ball(g, top, 0, 0, 0, .056, .056, .056), hand: new T.Group()};
    g.add(a.hand); cyl(a.hand, top, 0, .035, 0, .06, .05); ball(a.hand, SK, 0, -.025, 0, .042, .05, .03);
    a.fing = [-1.5, -.5, .5, 1.5].map(i => { const f = new T.Group(); f.position.set(i * .019, -.06, 0); a.hand.add(f); mesh(f, new T.CapsuleGeometry(.0115, .045, 4, 10), SK, 0, -.025, 0); return f; }); a.th = mesh(a.hand, new T.CapsuleGeometry(.013, .035, 4, 10), SK, s * -.045, -.03, -.01, {r: [0, 0, s * -.7]}); return a; });
  // legs
  const legC = {oma: SK, finn: 0x26304a, opa: 0x3a4246, sick: 0xbfd9ea, medic: 0xa81e26, cop: 0x18233f}[who]; u.legs = [-1, 1].map(s => ({s, a: cyl(g, legC, 0, 0, 0, .075, 1), b: cyl(g, legC, 0, 0, 0, .062, 1), k: ball(g, legC, 0, 0, 0, .072), f: box(g, who === 'finn' ? 0xf2f4f8 : 0x5a3324, 0, 0, 0, .13, .1, .27, .05)}));
  if (who === 'oma') u.skirt = mesh(g, new T.CylinderGeometry(.19, .27, .42, 28), 0x4c3d63, 0, -.2, 0);
  u.vest = new T.Group(); g.add(u.vest); u.vest.visible = false;
  mesh(u.vest, new T.LatheGeometry([[.215, .02], [.215, .2], [.212, .33], [.17, .445]].map(a => new T.Vector2(...a)), 28), new T.MeshToonMaterial({color: 0xd8ff2a, gradientMap: ramp, side: T.DoubleSide, emissive: 0xa8cc10, emissiveIntensity: .35}), 0, 0, 0, {s: [1.09, 1, .84], ink: false});
  for (const y of [.1, .22]) mesh(u.vest, new T.CylinderGeometry(.2185, .2185, .035, 28, 1, true), M(0xf4f6fa, {glow: .4}), 0, y, 0, {s: [1.09, 1, .84], ink: false});
  if (who === 'cop' || who === 'medic') {
    u.vest.visible = true; const tx = label(1024, 300, (c, w, h) => { c.fillStyle = '#eef2f8'; c.fillRect(0, 0, w, h); c.fillStyle = who === 'medic' ? '#c2141c' : '#12306e'; c.font = `900 ${who === 'medic' ? 215 : 235}px Inter`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(who === 'medic' ? 'RETTUNG' : 'POLIZEI', w / 2, h / 2 + 10); });
    for (const [a, W] of [[Math.PI, 1.55], [0, 1.7]]) { const g2 = new T.CylinderGeometry(.2215, .2215, .105, 32, 1, true, a - W / 2, W); mesh(u.vest, g2, new T.MeshBasicMaterial({map: tx, side: T.DoubleSide}), 0, .285, 0, {s: [1.09, 1, .84], ink: false, shadow: false}); }
    box(u.vest, 0x15161c, .135, .4, -.135, .05, .09, .035, .01); rod(u.vest, 0x15161c, [.15, .43, -.135], [.15, .5, -.12], .005, {ink: false});
    mesh(g, new T.CylinderGeometry(.205, .205, .045, 32), 0x14151c, 0, -.03, 0, {s: [1.05, 1, .84]}); box(g, 0xc9ced8, 0, -.03, -.175, .05, .035, .01, .004);
  }
  u.phone = box(a0(u).hand, 0x111318, 0, -.05, -.04, .07, .15, .015, .01); u.phone.visible = false;
  return g;
}
const a0 = u => u.arms[1];
const mix = (a, b, k) => a + (b - a) * k;
export function pose(p, o) {
  const u = p.userData, h = u.head; o = {yaw: 0, pitch: 0, roll: 0, lid: 0, look: [0, 0], mouth: 0, smile: 0, brow: 0, browUp: 0, ...o};
  const t = clock.t, q = {oma: 1, finn: 4.2, cop: 7.7, medic: 9.1, opa: 12.3, sick: 12.3}[u.who] ?? 0, n = (f, a) => Math.sin(t * f + q * 3) * .6 * a + Math.sin(t * f * 1.73 + q * 5) * .4 * a;      // nobody holds still: breath, sway, nods, darting eyes
  o.yaw += n(1.1, .045); o.roll += n(.8, .03); o.pitch += n(1.4, .02) - o.mouth * .05; o.browUp += o.mouth * .22 + n(.7, .08); o.lid = Math.max(o.lid, .13 - (o.wide || 0) * .1);
  const sc = Math.floor(t * 1.7 + q), hs = k => (Math.sin(sc * 91.7 + k * 13.1 + q) * 43758.5 % 1) * .09; o.look = [o.look[0] + hs(1), o.look[1] + hs(2) * .6];
  const br = Math.sin(t * 1.9 + q); u.body.scale.set(1.08 * (1 + br * .006), 1, .8 * (1 + br * .016)); u.up = br * .003; h.position.y = .7 + u.up; if (o.stand) p.rotation.z = n(.6, .012);
  h.rotation.set(o.pitch, o.yaw, o.roll, 'YXZ');
  u.eyes.forEach((e, i) => { e.iris.visible = o.lid < .62; o.look[0] = Math.max(-.72, Math.min(.72, o.look[0])); e.iris.position.set(o.look[0] * .021, o.look[1] * .02, Math.max(0, o.lid - .35) * .03); e.iris.rotation.set(o.look[1] * .3, -o.look[0] * .35, 0); e.edge.visible = o.lid > .2; e.lid.rotation.x = mix(.95, -1.35, o.lid); const k = 1 + (o.wide || 0) * .14; e.e.scale.set(.83 * k, .86 * k, .6); });
  u.brows.forEach((b, i) => { const s = i ? 1 : -1; b.position.y = .085 + Math.min(1.2, o.browUp) * .008; b.position.z = -.002 * Math.max(0, o.browUp); b.rotation.z = s * o.brow * -.2; });
  const m = o.mouth, on = m > .1; u.open.visible = u.lips.visible = on; u.open.material.uniforms.m.value = m; u.tear.forEach(b => { const k = o.tear || 0, s = b.userData.s, y = -.028 - .075 * k, x = s * (.078 + .012 * k), q = y / 1.09; b.visible = k > .01; b.position.set(x, y, -Math.sqrt(.0289 - q * q - x * x) * .97 - .002); });
  u.open.scale.set(.034 + .008 * m + .008 * Math.max(0, o.smile), .007 + .033 * m, .015); u.lips.scale.set(u.open.scale.x * .98, u.open.scale.y * .98, .03); 
  u.smile.visible = !on && o.smile >= 0; u.frown.visible = !on && o.smile < 0;
  u.arms.forEach((a, i) => {
    const S = V(a.s * .205, .39 + u.up * 1.5, 0), H = V(...(o.hands?.[i] ?? [a.s * .25, -.08, -.05])), d = H.clone().sub(S), L = .27, l = Math.min(d.length(), L * 1.985); H.copy(S).addScaledVector(d.normalize(), l);
    const n = V(a.s * .55, -1, .25); n.addScaledVector(d, -n.dot(d)).normalize(); const E = S.clone().add(H).multiplyScalar(.5).addScaledVector(n, Math.sqrt(Math.max(0, L * L - l * l / 4)));
    aim(a.up, S, E, .06); aim(a.lo, E, H, .05); a.sh.position.copy(S); a.el.position.copy(E); a.hand.position.copy(H); a.hand.quaternion.setFromUnitVectors(V(0, -1, 0), H.clone().sub(E).normalize());
    const g = o.grip?.[i] ?? .3; a.fing.forEach((f, j) => f.rotation.x = g === 'point' ? (j === (a.s > 0 ? 0 : 3) ? 0 : 2.3) : g * 1.7);
    if (o.twist?.[i]) a.hand.rotateY(o.twist[i]);
  });
  u.legs.forEach(q => { const A = V(q.s * .09, -.02, 0), K = o.stand ? V(q.s * .095, -.4, -.02) : V(q.s * .12, .02, -.42), F = o.stand ? V(q.s * .1, -.74, 0) : V(q.s * .12, -.36, -.6); aim(q.a, A, K, .078); aim(q.b, K, F, .06); q.k.position.copy(K); q.f.position.set(F.x, F.y - .03, F.z - .05); });
  if (u.skirt) { u.skirt.position.set(0, o.stand ? -.2 : 0, o.stand ? 0 : -.2); u.skirt.rotation.x = o.stand ? 0 : 1.45; u.skirt.scale.set(1, 1, o.stand ? 1 : .6); }
}

// ------------------------------------------------------------ cabin, same origin as bmw()
export function cabin(paint = 0x50545f, trim = 0xb02a30, truck = false) {
  const g = new T.Group(), u = g.userData, D = 0x1d1f28, D2 = 0x2b2e3b, N = {shadow: false}, S = o => ({...N, ...o});
  if (!truck) { mesh(g, side([[.95, .5], [.95, .93], [1.9, .89, 2.35, .66], [2.35, .5]], 1.8), M(paint), 0, 0, 0, N); for (const s of [-1, 1]) box(g, paint, s * .34, .955, -1.55, .05, .03, 1.1, .015, S({r: [-.09, 0, 0], ink: false})); }
  box(g, D, 0, .84, -.86, 1.66, .16, .5, .07, N); box(g, D2, 0, .7, -.72, 1.66, .24, .3, .08, N); box(g, trim, 0, .785, -.595, 1.6, .02, .03, .01, S({ink: false}));
  u.strip = box(g, M(0x35c4ff, {flat: 1}), 0, .752, -.572, 1.6, .012, .012, .005, S({ink: false}));
  u.cv = document.createElement('canvas'); u.cv.width = 1024; u.cv.height = 256; u.tex = new T.CanvasTexture(u.cv); u.tex.colorSpace = T.SRGBColorSpace;
  box(g, 0x08090d, -.17, .955, -.63, .84, .2, .03, .02, S({r: [-.16, 0, 0]})); const sc = new T.Mesh(new T.PlaneGeometry(.8, .17), new T.MeshBasicMaterial({map: u.tex})); sc.position.set(-.17, .957, -.611); sc.rotation.x = -.16; g.add(sc); u.panel = [g.children.at(-2), sc];
  for (const x of [-.72, .02, .5, .72]) { box(g, 0x0c0d12, x, .69, -.565, .17, .075, .03, .015, N); for (let i = 0; i < 3; i++) box(g, 0x595e6e, x, .668 + i * .022, -.548, .145, .006, .01, .003, S({ink: false})); }
  box(g, D2, 0, .5, -.2, .24, .16, .95, .05, N); box(g, D, 0, .585, -.3, .16, .03, .4, .015, N); box(g, 0x9aa0ae, 0, .63, -.28, .05, .09, .06, .02, N);
  u.haz = box(g, M(0xd02020, {glow: .3}), .1, .645, -.555, .07, .05, .03, .01, N);
  // frame, roof, doors
  const F = 0x23252f, sx = truck ? .92 : .8;
  for (const s of [-1, 1]) {
    rod(g, F, [s * .83, .9, -1.05], [s * .64, 1.5, -.3], .04, N); rod(g, F, [s * .64, 1.5, -.3], [s * .64, 1.52, 1.2], .035, N); rod(g, F, [s * .84, .9, .52], [s * .65, 1.5, .42], .05, N);
    box(g, D2, s * .87, .62, .15, .1, .56, 2.4, .04, N); box(g, trim, s * .815, .72, .0, .02, .16, 1.2, .01, N); box(g, D, s * .85, .905, .15, .12, .05, 2.4, .02, N); box(g, 0x9aa0ae, s * .8, .8, -.2, .03, .03, .16, .01, N);
    box(g, paint, s * 1.05, 1.0, -.72, .2, .15, .1, .05, N);
    // seats
    const x = s * .38; box(g, D, x, .44, .02, .5, .17, .56, .07, N); box(g, D, x, .76, .3, .48, .66, .16, .08, S({r: [.16, 0, 0]})); box(g, trim, x, .8, .235, .24, .5, .08, .04, S({r: [.16, 0, 0]})); box(g, D, x, 1.2, .39, .27, .2, .1, .05, N); for (const q of [-.2, .2]) box(g, trim, x + q, .8, .215, .02, .5, .02, .01, S({r: [.16, 0, 0], ink: false}));
    box(g, 0x3a3e4e, s * .37, 1.462, -.12, .42, .02, .2, .01, S({r: [.12, 0, 0]}));
  }
  box(g, truck ? 0x6a7288 : 0x6e7488, 0, 1.53, .5, 1.34, .04, 1.7, .02, N); rod(g, F, [-.64, 1.5, -.3], [.64, 1.5, -.3], .038, N);
  if (truck) box(g, 0x59617a, 0, 1.0, .85, 1.8, 1.2, .06, .02, N);
  else { box(g, D, 0, .75, 1.0, 1.5, .6, .18, .08, N); for (const x of [-.4, .4]) box(g, D, x, 1.1, 1.05, .3, .16, .1, .05, N); rod(g, F, [-.64, 1.5, 1.3], [-.78, .95, 1.9], .04, N); rod(g, F, [.64, 1.5, 1.3], [.78, .95, 1.9], .04, N); }
  // mirror with a charm
  rod(g, F, [0, 1.5, -.32], [0, 1.41, -.36], .012, N); box(g, 0x14151b, 0, 1.38, -.37, .3, .085, .035, .03, N);
  const mt = label(256, 64, (c, w, h) => { const q = c.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#33407c'); q.addColorStop(.5, '#e7a18c'); q.addColorStop(.5, '#cdd8ee'); q.addColorStop(1, '#eef3ff'); c.fillStyle = q; c.fillRect(0, 0, w, h); c.fillStyle = '#4a4e5e'; c.beginPath(); c.moveTo(118, 32); c.lineTo(138, 32); c.lineTo(210, 64); c.lineTo(46, 64); c.fill(); }); const mm = new T.Mesh(new T.PlaneGeometry(.27, .06), new T.MeshBasicMaterial({map: mt})); mm.position.set(0, 1.38, -.351); g.add(mm);
  u.charm = new T.Group(); u.charm.position.set(0, 1.34, -.37); g.add(u.charm); rod(u.charm, 0xf0e6d0, [0, 0, 0], [0, -.09, 0], .003, S({ink: false})); ball(u.charm, 0xffd23a, 0, -.12, 0, .03, .03, .012, N); mesh(u.charm, new T.ConeGeometry(.022, .035, 12), 0xffd23a, 0, -.155, 0, N);
  // steering wheel
  const w = u.wheel = new T.Group(); w.position.set(-.38, .93, -.44); w.rotation.x = -.42; g.add(w); const r = u.rim = new T.Group(); w.add(r);
  mesh(r, new T.TorusGeometry(.165, .019, 14, 44), 0x15161c, 0, 0, 0, N); box(r, 0x20222c, 0, 0, -.01, .13, .1, .05, .03, N); for (const q of [-1, 1]) box(r, 0x3a3e4a, q * .1, 0, 0, .1, .03, .02, .01, N); box(r, 0x3a3e4a, 0, -.1, 0, .035, .1, .02, .01, N); cyl(r, 0xf4f6fa, 0, 0, .02, .024, .01, S({r: [Math.PI / 2, 0, 0]})); cyl(r, 0x2a78d4, 0, 0, .022, .016, .012, S({r: [Math.PI / 2, 0, 0], ink: false})); box(r, 0xe02b31, 0, .165, 0, .022, .042, .042, .01, S({ink: false}));
  return g;
}
export function screen(u, v, haz, navi) {
  const c = u.cv.getContext('2d'); c.fillStyle = '#070a12'; c.fillRect(0, 0, 1024, 256); const g = c.createLinearGradient(0, 0, 500, 0); g.addColorStop(0, '#12306a'); g.addColorStop(1, '#0a0f1e'); c.fillStyle = g; c.fillRect(12, 12, 480, 232);
  c.lineWidth = 16; c.strokeStyle = '#1d2a48'; c.beginPath(); c.arc(250, 150, 116, Math.PI * .85, Math.PI * 2.15); c.stroke(); c.strokeStyle = '#ff4a3c'; c.beginPath(); c.arc(250, 150, 116, Math.PI * .85, Math.PI * (.85 + 1.3 * Math.min(1, v / 200))); c.stroke();
  c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '900 92px Inter'; c.fillText(Math.round(v), 250, 138); c.font = '700 26px Inter'; c.fillText('km/h', 250, 200);
  if (haz) { c.fillStyle = '#ffb020'; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(250 + s * 220, 50); c.lineTo(250 + s * 170, 20); c.lineTo(250 + s * 170, 80); c.fill(); } }
  c.fillStyle = '#10182c'; c.fillRect(510, 12, 500, 232); c.fillStyle = '#e03030'; c.fillRect(530, 32, 460, 74); c.fillStyle = '#fff'; c.font = '900 40px Inter'; c.fillText('FALSCHFAHRER', 760, 70); c.font = '800 46px Inter'; c.fillText('RADIO  A7', 760, 170); if (navi) { c.fillStyle = '#1b62d8'; c.fillRect(510, 12, 500, 232); c.strokeStyle = '#fff'; c.lineWidth = 20; c.beginPath(); c.moveTo(705, 160); c.lineTo(705, 82); c.arc(760, 82, 55, Math.PI, 0); c.lineTo(815, 118); c.stroke(); c.fillStyle = '#fff'; c.beginPath(); c.moveTo(780, 112); c.lineTo(850, 112); c.lineTo(815, 160); c.fill(); c.font = '900 50px Inter'; c.fillText('BITTE WENDEN', 760, 206); } u.tex.needsUpdate = true;
}

// ------------------------------------------------------------ motorway
export const LANE = {fast: -4, slow: -7.75, shoulder: -11, rail: -12.9}, TILE = 240;
function instanced(p, geo, c, list, ink = true) { for (const m of [M(c), ...(ink ? [INK] : [])]) { const q = new T.InstancedMesh(m === INK ? hull(geo) : geo, m, list.length); list.forEach((a, i) => q.setMatrixAt(i, a)); q.frustumCulled = false; if (m !== INK) q.castShadow = q.receiveShadow = true; p.add(q); } }
const mat4 = (x, y, z, sx = 1, sy = sx, sz = sx, ry = 0) => new T.Matrix4().compose(V(x, y, z), new T.Quaternion().setFromAxisAngle(UP, ry), V(sx, sy, sz));
export const ground = (x, z) => { const a = Math.max(0, Math.abs(x) - 14.5); return Math.min(a * .22, 2 + a * .05) + (Math.sin(z * 2 * Math.PI / TILE * 3 + x * .11) * .7 + Math.sin(z * 2 * Math.PI / TILE * 7 + x * .3) * .3) * Math.min(1, a / 14); };
const MED = 5, ox = s => s > 0 ? MED : 0;                                  // snowy central reserve between x = 0 and 5
export function motorway() {
  const w = new T.Group(), tiles = [];
  const snow = M(0xe4ecfb), geoS = s => { const g = new T.PlaneGeometry(120, TILE, 40, 60); g.rotateX(-Math.PI / 2); g.translate(s * 72.6, 0, 0); const a = g.attributes.position; for (let i = 0; i < a.count; i++) { a.setY(i, ground(a.getX(i), a.getZ(i)) + .02); a.setX(i, a.getX(i) + ox(s)); } g.computeVertexNormals(); return g; };
  const gl = geoS(-1), gr = geoS(1);
  for (let k = 0; k < 4; k++) {
    const t = new T.Group(), R = rnd(11); w.add(t); tiles.push(t);
    for (const g of [gl, gr]) mesh(t, g, snow, 0, 0, 0, {ink: false});
    const plane = (c, x, W, y, L = TILE, z = 0) => { const m = new T.Mesh(new T.PlaneGeometry(W, L), M(c)); m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.receiveShadow = true; t.add(m); return m; };
    { const e = plane; for (const s of [-1, 1]) e(0x555a6c, s * 6.4 + ox(s), 12.8, .0); mesh(t, new RoundedBoxGeometry(MED, .16, TILE, 2, .05), snow, MED / 2, 0, 0, {ink: false}); } for (const s of [-1, 1]) { const o = ox(s), plane0 = plane, plane1 = (c, x, W, y) => plane0(c, x + o, W, y); plane1(0x494d5e, s * 11.1, 3, .005); plane1(0xf4f7ff, s * 9.6, .28, .012); plane1(0xf4f7ff, s * 2, .2, .012); plane1(0x737a90, s * 7.0, .5, .006); plane1(0x737a90, s * 8.6, .5, .006); }
    const dash = []; for (let i = 0; i < 20; i++) for (const s of [-1, 1]) dash.push(mat4(s * 5.87 + ox(s), .014, -TILE / 2 + 6 + i * 12)); const dg = new T.PlaneGeometry(.18, 6); dg.rotateX(-Math.PI / 2); instanced(t, dg, 0xf4f7ff, dash, false);
    const post = [], del = []; for (const [x, f] of [[-12.9, 1], [.06, -1], [MED - .06, 1], [12.9 + MED, -1]]) { box(t, 0xc3cbdc, x, .66, 0, .07, .3, TILE, .03); box(t, 0x8f98ae, x + f * .04, .66, 0, .05, .06, TILE, .02, {ink: false}); box(t, 0xf2f6ff, x, .83, 0, .13, .06, TILE, .03); for (let i = 0; i < 60; i++) post.push(mat4(x - f * .08, .33, -TILE / 2 + 2 + i * 4)); }
    for (const x of [-13.5, 13.5 + MED]) for (let i = 0; i < 5; i++) del.push(mat4(x, .5, -TILE / 2 + 24 + i * 48));
    instanced(t, new RoundedBoxGeometry(.1, .7, .14, 1, .02), 0x8f98ae, post); instanced(t, new RoundedBoxGeometry(.13, 1.05, .13, 2, .04), 0xf4f7ff, del); instanced(t, new T.BoxGeometry(.14, .22, .14), 0x1a1b22, del.map(m => m.clone().multiply(new T.Matrix4().makeTranslation(0, .3, 0))), false);
    const L = [[], [], []]; for (let i = 0; i < 95; i++) { const s = i % 2 ? 1 : -1, x = s * (17 + Math.pow(R(), 1.5) * 62), z = (R() - .5) * TILE, h = (1 + R() * 1.1) * 1.25, y = ground(x, z) - .1, r = R() * 6, X = x + ox(s); L[0].push(mat4(X, y + .5 * h, z, h)); for (let q = 0; q < 3; q++) { L[1].push(mat4(X, y + (1.45 + q * 1.15) * h, z, h * (1 - q * .24), h, h * (1 - q * .24), r + q)); L[2].push(mat4(X, y + (1.78 + q * 1.15) * h, z, h * (.74 - q * .19), h * .72, h * (.74 - q * .19), r + q)); } }
    instanced(t, new T.CylinderGeometry(.16, .22, 1.1, 8), 0x5a3a2c, L[0]); instanced(t, new T.ConeGeometry(1.35, 1.6, 9), 0x1d5a4e, L[1]); instanced(t, new T.ConeGeometry(1.28, 1.5, 9), 0xf0f5ff, L[2], false);
    if (k % 2) for (let i = 0; i < 6; i++) { const x = -34 - (i % 3) * 13, z = -30 + (i / 3 | 0) * 26 + i * 4, y = ground(x, z), g = new T.Group(); g.position.set(x, y, z); g.rotation.y = .4 + i; t.add(g); box(g, [0xe8b98a, 0xd98a72, 0xcfd6e6][i % 3], 0, 1.7, 0, 5, 3.8, 6.5, .06); mesh(g, new T.CylinderGeometry(.01, 4.4, 2.3, 4), 0xf2f6ff, 0, 4.7, 0, {r: [0, Math.PI / 4, 0], s: [1, 1, 1.15]}); for (const [a, b] of [[-1.3, 2.4], [1.3, 2.4], [1.3, 1]]) for (const q of [-1, 1]) { box(g, M(0xffc85a, {flat: 1}), a, b, q * 3.27, .9, .9, .05, .03); box(g, M(0xffc85a, {flat: 1}), q * 2.52, b, a, .05, .9, .9, .03); } }
    // gantry: a blue sign for the right side, a grey back over our lanes
    const G = new T.Group(); G.position.z = k % 2 ? -60 : 70; t.add(G); for (const x of [-13.8, 2.5, 18.8]) box(G, 0x98a0b4, x, 3.4, 0, .3, 6.8, .3, .05); for (const y of [6.3, 7.3]) box(G, 0x98a0b4, 2.5, y, 0, 32.9, .18, .2, .04);
    const sg = label(1024, 460, (c, W, H) => { c.fillStyle = '#1553b8'; c.fillRect(0, 0, W, H); c.strokeStyle = '#fff'; c.lineWidth = 12; c.strokeRect(16, 16, W - 32, H - 32); c.fillStyle = '#fff'; c.font = '800 118px Inter'; c.textBaseline = 'middle'; c.fillText('Hamburg', 70, 130); c.fillText('Hannover', 70, 290); c.font = '900 100px Inter'; c.fillText('A7', 800, 130); }); const sm = new T.Mesh(new T.PlaneGeometry(8.4, 3.5), new T.MeshToonMaterial({map: sg, gradientMap: ramp})); sm.position.set(12, 6.9, .22); G.add(sm); box(G, 0x747c92, 12, 6.9, .1, 8.5, 3.6, .12, .04);
    box(G, 0x868ea4, -7, 6.9, 0, 8.5, 3.6, .12, .04); for (const x of [-10, -7, -4]) box(G, 0x6b7389, x, 6.9, .12, .16, 3.4, .1, .02); for (const x of [-7, 12]) box(G, 0xf2f6ff, x, 8.75, .05, 8.6, .14, .3, .06);
  }
  return {group: w, place(z) { const b = Math.round(-z / TILE); tiles.forEach((t, i) => { const k = b - 1 + ((i - (b - 1)) % 4 + 4) % 4; t.position.z = -k * TILE; }); }};
}
export function sky() {
  const g = new T.Group(), m = new T.ShaderMaterial({side: T.BackSide, depthWrite: false, fog: false, vertexShader: 'varying vec3 p; void main(){ p=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: `varying vec3 p; float h(vec3 q){return fract(sin(dot(q,vec3(12.9,78.2,45.1)))*43758.5);} void main(){ float y=p.y; vec3 a=vec3(1.,.66,.45), b=vec3(.86,.42,.56), c=vec3(.33,.27,.6), d=vec3(.09,.12,.33); vec3 k=mix(a,b,smoothstep(.0,.13,y)); k=mix(k,c,smoothstep(.1,.34,y)); k=mix(k,d,smoothstep(.3,.75,y)); vec3 q=floor(p*150.); if(y>.3&&h(q)>.9975) k+=.7*smoothstep(.3,.6,y); gl_FragColor=vec4(pow(k,vec3(1.9)),1.); #include <colorspace_fragment>
  }`.replace('#include <colorspace_fragment>', '\n#include <colorspace_fragment>\n')});
  g.add(new T.Mesh(new T.SphereGeometry(900, 32, 24), m)); const R = rnd(5);
  for (let ring = 0; ring < 2; ring++) for (let i = 0; i < 26; i++) { const a = i / 26 * Math.PI * 2 + ring * .1, d = 620 + ring * 120, h = (70 + R() * 80) * (ring ? 1.6 : 1) * (Math.abs(Math.sin(a)) * .6 + .5), geo = new T.ConeGeometry(h * 1.35, h, 6, 1), e = M(ring ? 0x7f76ae : 0x665f98, {flat: 1}); const mm = new T.Mesh(geo, e); mm.position.set(Math.sin(a) * d, h / 2 - 14, -Math.cos(a) * d); mm.rotation.y = R() * 6; g.add(mm); const c = new T.Mesh(new T.ConeGeometry(h * .5, h * .37, 6, 1), M(ring ? 0xf0bfc4 : 0xd9b3cc, {flat: 1})); c.position.copy(mm.position); c.position.y = h - 14 - h * .185 + .8; c.rotation.y = mm.rotation.y; g.add(c); }
  g.traverse(o => { if (o.material) o.material.fog = false; }); return g;
}
