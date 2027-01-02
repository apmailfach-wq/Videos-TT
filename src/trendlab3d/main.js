// POV Trend Lab 3D: window.frame(t) renders one deterministic 1080x1920 frame. 120 BPM, seamless loop.
import * as T from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { cl, pr, mix, out, io, inn, back, pulse, V, mixV, rng, mat, chrome, glow, SKIN, mesh, ball, rbox, rrShape, tube, puff, type, popType, starGeo, HANDS, poseMix, makeHand, GP, makeGuy } from './kit.js';

const W = 1080, H = 1920, PI = Math.PI, BEAT = .5, SNAPS = [7, 7.5, 8, 8.5], ROOM = ['#ff2e93', '#12b8ff', '#7a2bff', '#ff5a1f'];
const LIME = '#c8ff2e', PINK = '#ff2e93', CYAN = '#19e3ff', VIO = '#6a1fff', DARK = '#0c0518';
const R = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(W, H); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; R.toneMapping = T.NoToneMapping;
// ---------- softbox environments
function env(lights, amb) { const s = new T.Scene(); s.background = new T.Color(amb); for (const [c, k, x, y, z, w, h] of lights) { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(k), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); } return new T.PMREMGenerator(R).fromScene(s, .02).texture; }
const E_DARK = env([['#ffffff', 9, 0, 9, 4, 9, 3], [PINK, 9, -9, 1, 1, 4, 11], [CYAN, 9, 9, 1, 1, 4, 11], ['#ffffff', 5, 3, 3, 10, 2, 7], [VIO, 5, 0, -3, -9, 14, 5]], '#120a26');
const E_LIGHT = env([['#ffffff', 7, 0, 9, 5, 12, 5], ['#ffe3f2', 6, -9, 2, 4, 5, 9], ['#d8f6ff', 6, 9, 2, 4, 5, 9], ['#ffffff', 3, 0, 2, -10, 12, 6]], '#8a84a8');
const E_HUD = env([['#ffffff', 10, 0, 7, 5, 12, 2], ['#ff5fb0', 6, -8, 0, 4, 4, 9], ['#5fe0ff', 6, 8, 0, 4, 4, 9], ['#ffffff', 7, 0, -6, 6, 10, 1.5], ['#cfc4ff', 1.15, 0, 0, 10, 14, 9]], '#4b3a86');

function stage(envMap, bg, { key = '#ffffff', ki = 2.6, kp = [5, 9, 10], rims = [], hemi = .35, sh = 12, ei = .8 } = {}) {
  const s = new T.Scene(); s.environment = envMap; s.environmentIntensity = ei; if (bg) s.background = new T.Color(bg);
  const k = new T.DirectionalLight(key, ki); k.position.set(...kp); k.castShadow = true; k.shadow.mapSize.set(2048, 2048); Object.assign(k.shadow.camera, { left: -sh, right: sh, top: sh, bottom: -sh, near: .5, far: 60 }); k.shadow.radius = 5; k.shadow.bias = -.0006; k.shadow.normalBias = .03; s.add(k, k.target); s.key = k;
  s.add(new T.HemisphereLight('#ffffff', '#5a3aa0', hemi)); for (const [c, i, x, y, z] of rims) { const l = new T.PointLight(c, i, 0, 0); l.position.set(x, y, z); s.add(l); } return s;
}
const gradTex = (stops, w = 8, h = 512, paint) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); if (stops) { const q = g.createLinearGradient(0, 0, 0, h); stops.forEach((s, i) => q.addColorStop(i / (stops.length - 1), s)); g.fillStyle = q; g.fillRect(0, 0, w, h); } if (paint) paint(g, w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };

// ---------- portrait studio: lives inside the phone screen, and is the full-screen world of part 5
const PS = stage(E_LIGHT, LIME, { ei: .5, ki: 1.9, kp: [4, 6, 9], rims: [['#ffffff', .8, -6, 3, -4], ['#fff6b0', .9, 6, 2, -4]], sh: 7 });
const me = makeGuy(0, { legs: false }); PS.add(me);
const pbg = mesh(new T.PlaneGeometry(60, 60), new T.MeshBasicMaterial({ map: gradTex(['#eaff6a', LIME, '#86e81c', '#58c81a']) }), 0, 0, -9, false); pbg.scale.set(.5, .4, 1); PS.add(pbg);
const halo = mesh(new T.TorusGeometry(2.45, .2, 32, 120), chrome('#ffffff', { roughness: .22 }), 0, .1, -2.6); PS.add(halo);
const floaters = []; { const ms = [mat(PINK), chrome('#fff', { roughness: .25 }), mat('#2f6bff'), mat('#ffffff'), mat('#ff5a1f')], r = rng(11); const play = (() => { const s = new T.Shape(); s.moveTo(-.3, -.4); s.lineTo(.45, 0); s.lineTo(-.3, .4); s.closePath(); return new T.ExtrudeGeometry(s, { depth: .15, bevelEnabled: true, bevelSize: .12, bevelThickness: .12, bevelSegments: 6 }); })(), heart = (() => { const s = new T.Shape(); s.moveTo(0, -.45); s.bezierCurveTo(-.9, .1, -.5, .65, 0, .25); s.bezierCurveTo(.5, .65, .9, .1, 0, -.45); return new T.ExtrudeGeometry(s, { depth: .15, bevelEnabled: true, bevelSize: .1, bevelThickness: .12, bevelSegments: 6 }); })();
  const gs = [heart, starGeo(.45, .2, .2, 4), play, new T.TorusGeometry(.32, .14, 20, 40), new T.SphereGeometry(.32, 32, 24), starGeo(.45, .22, .2, 5)];
  [[-2.1, 2.5, -2], [2.2, 2.0, -3], [-2.6, .2, -3.5], [2.5, -.4, -2.5], [-2.0, -1.6, -2], [2.0, 3.2, -4], [-1.2, 3.5, -4], [1.9, -2.2, -1.5]].forEach((p, i) => { const o = mesh(gs[i % 6], ms[i % 5], ...p); o.userData = { p, r: r() * 6 }; floaters.push(o); PS.add(o); }); }
const myHand = makeHand('#2f6bff'); myHand.scale.setScalar(.34); PS.add(myHand);
const PD = 10.5, pcam = new T.PerspectiveCamera(35, 4.2 / 9, .1, 100), fcam = new T.PerspectiveCamera(35, W / H, .1, 100);
pcam.fov = 2 * Math.atan(Math.tan(17.5 * PI / 180) * (W / H) / (4.2 / 9)) * 180 / PI;
const rt = new T.WebGLRenderTarget(700, 1500, { type: T.HalfFloatType, samples: 4, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, anisotropy: 8 });
const rtOut = new T.WebGLRenderTarget(700, 1500, { type: T.HalfFloatType });

// ---------- phone
const uiTex = gradTex(null, 840, 1800, (g, w, h) => { g.strokeStyle = '#fff'; g.lineWidth = 9; g.lineCap = 'round'; for (const [x, y, a, b] of [[80, 260, 1, 1], [w - 80, 260, -1, 1], [80, h - 330, 1, -1], [w - 80, h - 330, -1, -1]]) { g.beginPath(); g.moveTo(x + a * 90, y); g.lineTo(x, y); g.lineTo(x, y + b * 90); g.stroke(); } g.fillStyle = '#ff1f4b'; g.beginPath(); g.roundRect(w / 2 - 120, 150, 240, 74, 37); g.fill(); g.fillStyle = '#fff'; g.font = '900 42px Inter'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('● REC', w / 2, 189); g.lineWidth = 12; g.beginPath(); g.arc(w / 2, h - 170, 84, 0, 7); g.stroke(); g.fillStyle = '#ff1f4b'; g.beginPath(); g.arc(w / 2, h - 170, 62, 0, 7); g.fill(); });
function makePhone(split) {
  const g = new T.Group(), body = rbox(4.64, 9.44, .5, .24, mat('#15101f'), 0, 0, 0); body.geometry = new T.ExtrudeGeometry(rrShape(4.46, 9.26, .72), { depth: .3, bevelEnabled: true, bevelSize: .1, bevelThickness: .1, bevelSegments: 8, curveSegments: 24 }); body.geometry.translate(0, 0, -.15); body.material = chrome('#b9b4d6', { roughness: .18 }); g.add(body);
  const face = new T.ShapeGeometry(rrShape(4.42, 9.22, .7), 24); g.add(mesh(face, mat('#050308', { roughness: .05 }), 0, 0, .256));
  const sg = new T.ShapeGeometry(rrShape(4.2, 9.0, .6), 24), p = sg.attributes.position, uv = sg.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / 4.2 + .5, p.getY(i) / 9 + .5);
  g.scr = mesh(sg, new T.MeshBasicMaterial({ map: rt.texture }), 0, 0, .262, false); g.ui = mesh(sg, new T.MeshBasicMaterial({ map: uiTex, transparent: true }), 0, 0, .27, false); g.add(g.scr, g.ui);
  g.add(mesh(new T.ShapeGeometry(rrShape(1.15, .3, .15)), mat('#050308', { roughness: .1 }), 0, 4.15, .275, false));
  return g;
}

// ---------- world 1: dark neon lab
const S1 = stage(E_DARK, '#0a0416', { ki: 1.9, kp: [3, 8, 14], rims: [[PINK, 1.6, -9, 3, -2], [CYAN, 1.6, 9, 4, -2]], hemi: .3 }); S1.fog = new T.Fog('#14062e', 26, 50);
const ph1 = makePhone(); S1.add(ph1);
const wall = mesh(new T.PlaneGeometry(60, 50), mat('#3a1580', { roughness: .55 }), 0, 4, -13); S1.add(wall);
for (let i = -7; i < 8; i++) S1.add(rbox(.5, 50, .6, .2, mat('#2a0f63', { roughness: .4 }), i * 2.2, 4, -12.7));
const desk = mesh(new T.BoxGeometry(60, 1, 26), mat('#1d0b45', { roughness: .18 }), 0, -7.2, -4); S1.add(desk);
const ringL = mesh(new T.TorusGeometry(2.5, .3, 24, 90), glow('#ffe9d6', 2.1), -4.6, 2.4, -8.5, false); S1.add(ringL, mesh(new T.TorusGeometry(2.5, .46, 24, 90), mat('#12081f'), -4.6, 2.4, -8.8), mesh(tube([[-4.6, -.1, -8.8], [-4.6, -7, -8.8]], .16), chrome('#cfc8ff')));
const neon = [mesh(tube([[-12, 6.5, -12], [-3, 7.4, -12], [3, 5.7, -12], [12, 7.2, -12]], .11, { seg: 80 }), glow(PINK, 3.2), 0, 0, 0, false), mesh(tube([[-12, 5.6, -12], [-3, 6.5, -12], [3, 4.8, -12], [12, 6.3, -12]], .11, { seg: 80 }), glow(CYAN, 2.6), 0, 0, 0, false)]; S1.add(...neon);
{ const g = new T.Group(), c = chrome('#d9d4ff'); for (const [x, z] of [[-1.1, .7], [1.1, .7], [0, -1]]) g.add(mesh(tube([[0, 0, 0], [x * .5, -1.9, z * .5], [x, -3.6, z]], u => .15 - .03 * u), c), ball(.22, mat(PINK), x, -3.6, z)); g.add(ball(.34, mat(PINK), 0, .05, 0), mesh(tube([[0, 0, 0], [0, 1, 0]], .15), c), rbox(2.0, .3, .4, .12, mat('#221640'), 0, 1.1, 0), rbox(.26, 1.3, .5, .1, mat('#221640'), -.95, 1.6, 0), rbox(.26, 1.3, .5, .1, mat('#221640'), .95, 1.6, 0)); g.position.set(3.9, -2.2, -5); g.scale.setScalar(1.25); S1.add(g); }
const bits = []; { const r = rng(4); for (let i = 0; i < 26; i++) { const o = mesh(i % 3 ? new T.SphereGeometry(.1 + r() * .16, 20, 14) : starGeo(.3, .12, .1, 4), i % 2 ? chrome('#fff') : mat([PINK, CYAN, LIME][i % 3]), (r() - .5) * 14, (r() - .3) * 14, -2 - r() * 9); o.userData = { y: o.position.y, r: r() * 6 }; bits.push(o); S1.add(o); } }
const grip = new T.Group(); ph1.add(grip); { const sk = SKIN(), nail = mat(PINK, { roughness: .12 }), jm = mat('#2f6bff', { roughness: .28, sheen: 1, sheenColor: new T.Color('#9fd0ff') }); grip.thumbs = [];
  for (const d of [-1, 1]) {
    for (let i = 0; i < 4; i++) { const y = -2.9 + i * .78; grip.add(mesh(tube([[d * 1.6, y - .25, -.75], [d * 2.62, y - .1, -.62], [d * 2.78, y + .05, .12], [d * 2.42, y + .1, .5]], u => .4 - .07 * u, { seg: 26 }), sk)); }
    grip.add(mesh(tube([[d * 2.5, -1.6, -.9], [d * 3.0, -3.1, -.7], [d * 3.5, -5.2, -.3], [d * 4.0, -7.5, .2]], u => mix(1.05, .74, io(u * 1.6)), { seg: 40, rs: 30 }), sk), ball(.72, sk, d * 2.95, -3.45, -.05, [.9, 1.35, .85]));
    const th = new T.Group(); th.position.set(d * 2.95, -3.7, .2); th.add(mesh(tube([[0, 0, -.1], [-d * .15, 1.15, .42], [-d * .95, 2.2, .5]], u => .5 - .1 * u, { seg: 30 }), sk)); const n = ball(1, nail, -d * .84, 2.1, .86, [.25, .36, .12]); n.rotation.z = d * .65; th.add(n); grip.add(th); grip.thumbs.push(th);
    grip.add(mesh(tube([[d * 3.66, -5.6, -.2], [d * 4.5, -9.5, .6], [d * 5.4, -15, 1.5]], puff(1.3, 8, .1), { seg: 130, rs: 34 }), jm));
  } }

// ---------- world 2: macro desk, phone lying flat (camera looks down -z)
const S2 = stage(E_DARK, '#4b12c4', { ki: 1.9, kp: [-6, 6, 14], rims: [[PINK, .9, -9, -6, 4], [CYAN, .9, 9, 6, 4]], hemi: .3, sh: 11, ei: .55 });
S2.add(mesh(new T.PlaneGeometry(80, 80), mat('#6a1fff', { roughness: .22 }), 0, 0, -.3)); const ph2 = makePhone(); ph2.ui.visible = false; S2.add(ph2);
{ const r = rng(8); for (let i = 0; i < 34; i++) { const a = r() * 6.28, d = 4.6 + r() * 8, o = mesh([new T.SphereGeometry(.35, 32, 20), new T.TorusGeometry(.4, .17, 20, 40), starGeo(.55, .24, .24, 4)][i % 3], [mat(PINK), chrome('#fff'), mat(LIME), mat(CYAN)][i % 4], Math.cos(a) * d * .8, Math.sin(a) * d * 1.25, .1); o.rotation.z = r() * 6; S2.add(o); } }
const marker = c => { const g = new T.Group(); g.add(mesh(tube([[0, -5.6, 0], [0, 5.6, 0]], .3), mat(c, { roughness: .12 })), mesh(tube([[0, 3.5, 0], [0, 5.9, 0]], .36), chrome('#fff')), mesh(new T.TorusGeometry(.33, .05, 12, 32), glow(c, 2.5), 0, 3.3, 0, false)); g.children[2].rotation.x = PI / 2; return g; };
const mkV = marker(PINK), mkH = marker(CYAN); mkH.scale.y = .62; S2.add(mkV, mkH);
const note = new T.Group(); { const g = new T.PlaneGeometry(2.1, 2.1, 30, 30), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const k = cl((p.getX(i) - p.getY(i) - .9) / 1.2); p.setZ(i, k * k * .75); } g.computeVertexNormals(); const m = mesh(g, new T.MeshPhysicalMaterial({ map: gradTex(['#fff04a', '#ffd400'], 512, 512, (q, w) => { q.fillStyle = '#1a0b2e'; q.textAlign = 'center'; q.font = '700 250px Cav'; q.fillText('x4', w / 2, 255); q.font = '700 120px Cav'; q.fillText('looks!', w / 2, 400); }), side: 2, roughness: .75 })); note.add(m); } S2.add(note);
const hand2 = makeHand('#2f6bff'); hand2.scale.setScalar(.95); S2.add(hand2);
const quads = [[LIME, 0], ...[PINK, CYAN, '#ff5a1f'].map(c => [c, 0])];
const rt4 = new T.WebGLRenderTarget(700, 1500, { type: T.HalfFloatType, samples: 4, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, anisotropy: 8 });

// ---------- world 3: four rooms
const S3 = stage(E_LIGHT, '#0d0620', { ki: 1.8, kp: [3, 7, 16], rims: [], hemi: .3, sh: 11, ei: .45 });
const BW = 4.5, BH = 7.4, rooms = ROOM.map((c, i) => {
  const g = new T.Group(); g.position.set((i % 2 ? 1 : -1) * (BW / 2 + .12), (i < 2 ? 1 : -1) * (BH / 2 + .12), 0); S3.add(g);
  const m = mat(c, { roughness: .85, clearcoat: 0, side: 2 }), D = 5; g.m = m; g.col = new T.Color(c);
  const add = (w, h, x, y, z, rx, ry) => { const o = mesh(new T.PlaneGeometry(w, h), m, x, y, z); o.rotation.set(rx, ry, 0); g.add(o); };
  add(BW, BH, 0, 0, -D, 0, 0); add(D, BH, -BW / 2, 0, -D / 2, 0, PI / 2); add(D, BH, BW / 2, 0, -D / 2, 0, -PI / 2); add(BW, D, 0, -BH / 2, -D / 2, -PI / 2, 0); add(BW, D, 0, BH / 2, -D / 2, PI / 2, 0);
  const fr = new T.Shape(); fr.moveTo(-BW / 2 - .12, -BH / 2 - .12); fr.lineTo(BW / 2 + .12, -BH / 2 - .12); fr.lineTo(BW / 2 + .12, BH / 2 + .12); fr.lineTo(-BW / 2 - .12, BH / 2 + .12); fr.closePath(); const ho = new T.Path(); ho.moveTo(-BW / 2 + .05, -BH / 2 + .05); ho.lineTo(-BW / 2 + .05, BH / 2 - .05); ho.lineTo(BW / 2 - .05, BH / 2 - .05); ho.lineTo(BW / 2 - .05, -BH / 2 + .05); ho.closePath(); fr.holes.push(ho);
  g.add(mesh(new T.ExtrudeGeometry(fr, { depth: .15, bevelEnabled: true, bevelSize: .03, bevelThickness: .05, bevelSegments: 3 }), chrome('#fff', { roughness: .12 })));
  g.ring = mesh(new T.TorusGeometry(1.95, .09, 16, 90), glow('#ffffff', 2.2), 0, .55, -4.6, false); g.add(g.ring);
  g.a = makeGuy(0, { legs: false }); g.b = makeGuy(i + 1, { legs: false }); for (const q of [g.a, g.b]) { q.position.set(0, .35, -2.1); q.scale.setScalar(1.18); g.add(q); }
  g.num = type(String(i + 1), 2, mat(LIME), mat('#12061f'), 2.3); g.num.position.set(0, .3, -.4); g.add(g.num);
  const r = rng(i + 20); g.conf = []; for (let k = 0; k < 46; k++) { const o = mesh(k % 3 ? new T.BoxGeometry(.2, .3, .03) : new T.SphereGeometry(.09, 12, 8), k % 4 ? mat([LIME, '#ffffff', PINK, CYAN][(k + i) % 4]) : mat('#ffd21f'), 0, 0, 0); const a = r() * 6.28, e = 4 + r() * 6; o.userData = { v: [Math.cos(a) * e * .55, Math.sin(a) * e * .8 + 2.5, (r() - .2) * 5], s: r() * 20 }; g.conf.push(o); g.add(o); }
  return g;
});
const hand3 = makeHand('#2f6bff'), sparks = new T.Group(); for (let i = 0; i < 12; i++) { const o = mesh(tube([[0, .5, 0], [0, 1.25, 0]], .085, { seg: 6, rs: 10 }), glow(i % 2 ? '#fff' : LIME, 2.4), 0, 0, 0, false), g = new T.Group(); g.rotation.z = i / 12 * 2 * PI; g.add(o); sparks.add(g); }

// ---------- world 4: LED stage
const S4 = stage(E_DARK, '#05020c', { ki: 2.1, kp: [3, 9, 12], rims: [[PINK, 1.8, -9, 3, -5], [CYAN, 1.8, 9, 3, -5]], hemi: .3, sh: 9 });
const ledM = (floor) => new T.ShaderMaterial({ uniforms: { t: { value: 0 }, a: { value: new T.Color(PINK) }, b: { value: new T.Color(VIO) }, p: { value: 0 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 u;uniform float t,p;uniform vec3 a,b;float h(vec2 q){return fract(sin(dot(q,vec2(12.9,78.2)))*43758.5);}
void main(){ ${floor ? `vec2 q=u*24.;vec2 c=floor(q),f=abs(fract(q)-.5);float d=length(c-11.5);float w=pow(max(0.,sin(d*.8-t*12.566)),3.);float on=w*.9+step(.84,h(c+floor(t*4.)))*.7;float e=smoothstep(.49,.44,max(f.x,f.y));float fade=smoothstep(12.,4.,d);gl_FragColor=vec4(mix(b,a,h(c))*(on*1.3+.07)*e*fade,1.);` : `vec2 q=vec2(u.x*40.,u.y*36.);vec2 c=floor(q);float f=length(fract(q)-.5);float x=abs(c.x-19.5);float hh=(8.+17.*pow(abs(sin(x*.55+floor(t*8.)*1.7)),1.5)*(.45+.55*p))*(1.-x*.018);float bar=step(c.y,hh);float e=smoothstep(.46,.34,f);gl_FragColor=vec4((mix(b,a,clamp(c.y/24.,0.,1.))*(bar*1.0+.05))*e,1.);`} }` });
const ledF = ledM(true), ledW = ledM(false); { const f = mesh(new T.PlaneGeometry(36, 36), ledF, 0, -5.95, 0, false); f.rotation.x = -PI / 2; const gl = mesh(new T.PlaneGeometry(36, 36), mat('#000000', { transparent: true, opacity: .35, roughness: .08 }), 0, -5.93, 0); gl.rotation.x = -PI / 2; gl.castShadow = false; S4.add(f, gl, mesh(new T.PlaneGeometry(30, 27), ledW, 0, 4, -9, false)); }
const cast = [0, 1, 2, 3, 4].map(i => { const g = makeGuy(i); S4.add(g); return g; }), beams = []; for (let i = 0; i < 6; i++) { const m = new T.MeshBasicMaterial({ color: i % 2 ? PINK : CYAN, transparent: true, opacity: .1, blending: T.AdditiveBlending, depthWrite: false, side: 2 }), g = new T.ConeGeometry(2.1, 22, 40, 1, true); g.translate(0, -11, 0); const o = mesh(g, m, (i - 2.5) * 3, 13, -6, false); beams.push(o); S4.add(o); }
const TL = [[-7.5, -3.4, -4.5], [-5, -1.8, -4.5], [-3.6, -2.7, -4.5], [-1.4, .2, -4.5], [0, -.8, -4.5], [1.9, 2.1, -4.5], [3.0, 1.2, -4.5], [5.2, 4.6, -4.5]], trend = new T.Group(); S4.add(trend);
const tl = mesh(new T.BufferGeometry(), glow(LIME, 2.3), 0, 0, 0, false), tip = mesh((() => { const g = new T.ConeGeometry(.75, 1.3, 40); g.translate(0, .4, 0); return g; })(), glow(LIME, 2.3), 0, 0, 0, false); trend.add(tl, tip);

// ---------- HUD: inflated type in front of everything
const HS = new T.Scene(); HS.environment = E_HUD; HS.environmentIntensity = .8; { const l = new T.DirectionalLight('#fff', 1.3); l.position.set(2, 5, 6); HS.add(l); }
const hcam = new T.PerspectiveCamera(35, W / H, .1, 50); hcam.position.z = 12;
const HEAD = [['POV', 'TREND LAB', mat('#ffffff'), PINK], ['STEP 1', 'SPLIT IT', mat(LIME), PINK], ['STEP 2', 'SNAP IT', mat('#ffffff'), '#1b1033'], ['STEP 3', 'REMIX IT', mat('#ffe11f'), PINK], ['YOUR TURN', 'TRY IT', mat('#5a1fff'), PINK]].map(([a, b, m, c]) => {
  const g = new T.Group(), big = type(b, 3.62, m), sm = type(a, 1.5, mat('#ffffff'), null, .2), pill = new T.Group(); pill.add(rbox(sm.letters.length * .215 + .42, .42, .16, .08, mat(c), 0, 0, -.1), sm); pill.position.set(0, 3.12, 0); big.position.y = 2.52; g.add(big, pill); HS.add(g); return { g, big, sm, pill };
});
const bar = new T.Group(); { bar.add(rbox(3.55, .62, .24, .3, mat('#ffffff', { roughness: .1 }), 0, 0, 0)); bar.children[0].geometry = (() => { const g = new T.ExtrudeGeometry(rrShape(3.5, .56, .28), { depth: .1, bevelEnabled: true, bevelSize: .04, bevelThickness: .05, bevelSegments: 6, curveSegments: 24 }); return g; })(); const l = mesh(new T.TorusGeometry(.105, .028, 14, 40), mat('#14082a'), -1.45, .02, .2); bar.add(l, mesh(tube([[-1.375, -.06, .2], [-1.29, -.145, .2]], .03), mat('#14082a')));
  bar.word = type('Viral Trends', 2.25, mat('#14082a'), null, .27); bar.word.position.set(-.05, 0, .17); bar.add(bar.word); bar.btn = new T.Group(); bar.btn.add(mesh(new T.CylinderGeometry(.22, .22, .1, 48).rotateX(PI / 2), mat(PINK), 0, 0, 0), mesh(tube([[-.08, 0, .09], [.08, 0, .09]], .025), mat('#fff')), mesh(tube([[.01, .075, .09], [.088, 0, .09], [.01, -.075, .09]], .025), mat('#fff'))); bar.btn.position.set(1.46, 0, .2); bar.add(bar.btn); HS.add(bar); }

// ---------- pipeline
const comp = new EffectComposer(R, new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType, samples: 4 })), rp = new RenderPass(PS, fcam);
const bloom = new UnrealBloomPass(new T.Vector2(W / 2, H / 2), .2, .5, 1.5), fin = new ShaderPass({ uniforms: { tDiffuse: { value: null }, z: { value: 0 }, ca: { value: 0 }, tilt: { value: 0 }, sd: { value: 0 }, fl: { value: 0 }, vg: { value: .25 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 u;uniform sampler2D tDiffuse;uniform float z,ca,tilt,sd,fl,vg;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+sd)*43758.5453);}
vec3 S(vec2 p){vec2 e=p-.5;float q=ca*(.3+dot(e,e)*3.);return vec3(texture2D(tDiffuse,p+e*q).r,texture2D(tDiffuse,p).g,texture2D(tDiffuse,p-e*q).b);}
void main(){vec2 d=u-.5;vec3 c=vec3(0.);float j=h(gl_FragCoord.xy);float b=tilt*smoothstep(.22,.55,abs(u.y-.47));
if(z>.002){for(int i=0;i<16;i++){float k=(float(i)+j)/16.,a=float(i)*2.4,r=sqrt(k)*b;c+=S(.5+d*(1.-z*k)+vec2(cos(a),sin(a)*.5625)*r);}c/=16.;}
else if(b>.0002){for(int i=0;i<20;i++){float a=float(i)*2.4+j*.6,r=sqrt((float(i)+.5)/20.)*b;c+=S(u+vec2(cos(a)*r,sin(a)*r*.5625));}c/=20.;}else c=S(u);
c*=1.-vg*smoothstep(.12,.55,dot(d*vec2(1.,.8),d*vec2(1.,.8))*1.6);c=mix(c,vec3(1.),fl);c+=(h(gl_FragCoord.xy+7.)-.5)*.022;gl_FragColor=vec4(c,1.);}` });
R.toneMapping = T.NeutralToneMapping; R.toneMappingExposure = 1.0; [rp, bloom, new OutputPass(), fin].forEach(p => comp.addPass(p));

// ---------- timing helpers
let TT = []; const mouthAt = t => { for (const s of TT) for (const [, a, b] of s.words) if (t >= a && t < b) return .3 + .7 * Math.abs(Math.sin((t - a) * 16)); return .05; };
const sway = (t, k) => { const w = PI * 2 / 15; return [(Math.sin(t * w * 5) * .1 + Math.sin(t * w * 12) * .04) * k, (Math.cos(t * w * 4) * .1 + Math.sin(t * w * 11) * .04) * k, (Math.sin(t * w * 4) * .02 + Math.sin(t * w * 9) * .009) * k]; }; // periodic over the loop
const D0 = 2.1 / (Math.tan(17.5 * PI / 180) * W / H);

function portrait(t, five) {
  const u = five ? t - 12 : 0, wk = five && ((t > 12.42 && t < 12.8)) ? 1 : 0, bl = (t % 2.7) > 2.58 && !wk ? 1 : 0, talk = mouthAt(t);
  me.set({ mouth: talk, wink: wk, blink: bl, brow: .5 + .5 * talk, hr: [-.03 + Math.sin(t * PI * 2) * .035, Math.sin(t * PI * 2 / 3) * .16, Math.sin(t * PI * 2 / 1.5) * .05], look: [Math.sin(t * PI * 2 / 3) * -.3, 0] });
  me.position.y = -.25 + .09 * pulse(t, 6); me.scale.setScalar(1.12); halo.rotation.set(Math.sin(t * PI * 2 / 3) * .15, Math.cos(t * PI * 2 / 3) * .15, 0);
  floaters.forEach((o, i) => { const { p, r } = o.userData; o.position.set(p[0], p[1] + Math.sin(t * PI * 2 / 3 + r) * .22, p[2]); o.rotation.set(Math.sin(t * PI * 2 / 3 + r) * .5, Math.cos(t * PI * 2 / 3 + r) * .7, Math.sin(t * PI * 2 / 5 + r) * .3); o.scale.setScalar(1.1 + .2 * pulse(t, 6)); });
  const k = five ? back(pr(t, 12.1, .3), 1.4) * (1 - io(pr(t, 13.3, .3))) : 0; myHand.visible = k > .01; if (myHand.visible) { myHand.pose(HANDS.point); myHand.position.set(mix(3.4, 1.25, k), mix(-5, -1.75, k) + .08 * pulse(t, 6), 2.9); myHand.rotation.set(1.02, -.25, .28); }
  pcam.position.set(0, 0, PD); fcam.position.set(0, 0, PD); fcam.rotation.set(0, 0, 0); pcam.rotation.set(0, 0, 0);
}
const C = new T.Color(), cv = document.getElementById('c'), g2 = cv.getContext('2d');
function renderRT(target, cam) { const tm = R.toneMapping; R.toneMapping = T.NoToneMapping; R.setRenderTarget(target); R.clear(); R.render(PS, cam); R.setRenderTarget(null); R.toneMapping = tm; }
function renderSplit(t) {
  const m = pbg.material.map, tm = R.toneMapping; R.toneMapping = T.NoToneMapping; pcam.fov += 0; rt4.scissorTest = true;
  const keep = [pcam.aspect, pcam.position.z]; pcam.position.z = 12.5; pcam.updateProjectionMatrix();
  quads.forEach(([c], i) => { const k = back(pr(t, 4.46 + i * .06, .25), 1.5); pbg.material.map = i ? null : m; pbg.material.color.set(i ? c : '#fff'); pbg.material.needsUpdate = true; me.rotation.y = [0, .25, -.25, 0][i]; me.scale.setScalar(Math.max(.01, 1.12 * k)); const x = (i % 2) * 350, y = i < 2 ? 750 : 0; rt4.viewport.set(x, y, 350, 750); rt4.scissor.set(x, y, 350, 750); R.setRenderTarget(rt4); R.clear(); R.render(PS, pcam); });
  pbg.material.map = m; pbg.material.color.set('#fff'); pbg.material.needsUpdate = true; me.rotation.y = 0; me.scale.setScalar(1.12); pcam.position.z = keep[1]; R.setRenderTarget(null); R.toneMapping = tm;
}
const cam = new T.PerspectiveCamera(35, W / H, .1, 120);

function render(t) {
  const U = fin.uniforms; U.z.value = 0; U.ca.value = .0008 + .003 * pulse(t, 12); U.tilt.value = 0; U.fl.value = 0; U.vg.value = .28; U.sd.value = (t * 30 % 97) * .13; bloom.strength = .24;
  let sc = S1; const part = Math.min(4, Math.floor(t / 3)), pull = t >= 14.5, tail = pull ? t - 15 : t, near = Math.min(...[3, 6, 9, 12].map(c => Math.abs(t - c)));
  rp.camera = cam; cam.fov = 35; cam.up.set(0, 1, 0);
  if (part === 0 || pull) {                                  // the lab: also the last half second, which runs into frame 0
    portrait(t, pull); renderRT(rt, pcam);
    const o = out((tail + .5) / .75), dive = inn(pr(t, 2.45, .55)) * (pull ? 0 : 1), k = Math.max(1 - o, dive), [x, y, r] = sway(t, 1 - k);
    ph1.position.set(x * 1.6, y * 1.6 + .1 * pulse(t, 6) * (1 - k), 0); ph1.rotation.set(r * 3 * (1 - k) - .04 * (1 - k), (x * .9 + .1) * (1 - k), (-.05 + r) * (1 - k));
    ph1.ui.material.opacity = 1 - cl(k * 3); cam.position.set(x * 1.4, mix(1.15, 0, k) + y, mix(24.5, D0 * .985, k)); cam.lookAt(x * .2, mix(1.15, 0, k), 0);
    grip.thumbs.forEach((g, i) => { g.rotation.z = i ? .16 * Math.sin(pr(t, 1.15, .35) * PI) : .05 * pulse(t); });
    bits.forEach(o => { o.position.y = o.userData.y + Math.sin(t * PI * 2 / 3 + o.userData.r) * .4; o.rotation.set(Math.sin(t * PI * 2 / 3 + o.userData.r), Math.cos(t * PI * 2 / 3 + o.userData.r) * 2, 0); });
    neon.forEach((n, i) => n.material.color.set(i ? CYAN : PINK).multiplyScalar(2 + 1.6 * pulse(t, 5))); U.z.value = .5 * inn(pr(t, 2.6, .4)) * (pull ? 0 : 1) + (pull ? .35 * (1 - out((t - 14.5) / .3)) : 0);
  } else if (part === 1) {
    sc = S2; portrait(t, false); const lit = t >= 4.46; if (lit) renderSplit(t); else renderRT(rt, pcam); ph2.scr.material.map = lit ? rt4.texture : rt.texture;
    const o = out((t - 3) / .7), dv = inn(pr(t, 5.5, .5)), hit = [3.55, 4, 4.46].reduce((a, h) => a + (t >= h ? Math.exp(-(t - h) * 16) * Math.sin((t - h) * 70) : 0), 0), or = io((t - 3.3) / 2.6);
    const P = V(mix(-3.2, 2.6, or), mix(-11.5, -9.5, or), 16.2).multiplyScalar(1.08), p = V(0, 0, D0 * .985).lerp(P, o).lerp(V(-1.05, 2.25, 5.2), dv); cam.position.copy(p); cam.position.x += hit * .12; cam.position.y += hit * .16; const la = V(0, mix(0, .75, o), 0).lerp(V(-1.05, 2.25, 0), dv); cam.lookAt(la); cam.rotation.z += (1 - dv) * o * .05 + hit * .012;
    const drop = (g, T0, rot, z) => { const k = pr(t, T0 - .24, .24); g.visible = k > 0; g.position.set(0, 0, mix(9, z, k * k)); g.rotation.set((1 - k) * .5, 0, rot + (1 - k) * .5); const s = Math.exp(-Math.max(0, t - T0) * 14) * (t >= T0 ? 1 : 0); g.scale.x = 1 + .5 * s; g.scale.z = 1 - .4 * s; };
    drop(mkV, 3.55, 0, .55); drop(mkH, 4, PI / 2, 1.12); drop(note, 4.46, -.1, 1.5); note.scale.set(1, 1, 1);
    const ev = [[3.55, [1.6, -4.6]], [4, [2.6, -2.9]], [4.46, [1.9, -3.1]]].find(e => t < e[0] + .22); hand2.visible = !!ev && t > 3.2; if (ev) { const k = pr(t, ev[0] - .22, .22), a = inn(pr(t, ev[0] + .03, .2)); hand2.pose(poseMix(HANDS.pinch, HANDS.snap, a * .6)); hand2.position.set(ev[1][0] + a * 4, ev[1][1] - a * 4, mix(9, 1.5, k * k) + a * 4); hand2.rotation.set(.35, PI, -.35); hand2.rotation.set(-.25, .2, .32); }
    U.tilt.value = .02 * o * (1 - dv); U.z.value = .35 * (1 - out((t - 3) / .25)) + .6 * dv; U.ca.value += .01 * Math.abs(hit); if (lit) U.fl.value = .22 * (1 - pr(t, 4.46, .12)); U.vg.value = .22;
  } else if (part === 2) {
    sc = S3; const n = SNAPS.filter(s => t >= s).length, c = i => [rooms[i].position.x, rooms[i].position.y + .15], last = n ? SNAPS[n - 1] : 0;
    const wide = V(0, 1.9, 33), pos = i => V(c(i)[0], c(i)[1] - .15, 10.2); let p;
    if (!n) p = V(-2.37, 4.4, 9).lerp(wide, out((t - 6) / .55)).lerp(pos(0), inn(pr(t, 6.82, .2))); else { p = pos(n - 1); const nx = SNAPS[n] || 8.95; const w = io(pr(t, nx - .17, .19)); if (n < 4) p.lerp(pos(n), w); else p.lerp(wide, out(pr(t, 8.74, .22))); p.z -= .8 * out((t - last) / .3) - Math.sin(w * PI) * (n < 4 ? 4 : 0); U.ca.value += .012 * Math.sin(w * PI); U.z.value = .12 * Math.sin(w * PI); }
    const [x, y, r] = sway(t, .8); cam.position.copy(p).add(V(x, y, 0)); cam.lookAt(p.x, p.y, -3); cam.rotation.z = r + (n ? .05 * (n % 2 ? 1 : -1) * Math.exp(-(t - last) * 5) : 0);
    rooms.forEach((g, i) => { const u = t - SNAPS[i], on = u >= 0; g.a.visible = !on; g.b.visible = on; g.num.visible = u < 0; g.ring.visible = on; C.copy(g.col); if (!on) C.lerp(new T.Color('#1b0e38'), .9); g.m.color.copy(C); g.num.scale.setScalar(Math.max(.01, back(pr(t, 6.05 + i * .09, .3)) * (1 + .1 * pulse(t)))); g.num.rotation.y = Math.sin(t * 3 + i) * .35;
      const q = on ? g.b : g.a; q.set({ mouth: on ? .55 + .3 * Math.sin(u * 9) : .0, brow: on ? 1 : .2, blink: on ? 0 : .5, hr: [on ? -.05 : .22, on ? Math.sin(u * PI * 2) * .22 : 0, on ? Math.sin(u * PI * 2 + 1) * .09 : 0], pose: on ? { ...GP.fists, l: mixV(GP.fists.l, GP.cheer.l, back(u / .25)), r: mixV(GP.fists.r, GP.cheer.r, back(u / .25)) } : GP.fists }); if (on) { const e = Math.exp(-u * 7) * Math.sin(u * 28); q.scale.set(1.18 * (1 + .16 * e), 1.18 * (1 - .2 * e), 1.18); q.rotation.y = (1 - out(u / .3)) * (i % 2 ? .8 : -.8); }
      g.ring.scale.setScalar(Math.max(.01, back(u / .25)) * (1 + .06 * pulse(t))); g.conf.forEach(o => { const v = o.userData.v; o.visible = on && u < 1.6; if (o.visible) { const d = (1 - Math.exp(-u * 3.5)) / 3.5; o.position.set(v[0] * d * 2, .3 + v[1] * d * 2 - 3 * u * u, -3.4 + v[2] * d * .7); o.rotation.set(u * o.userData.s, u * o.userData.s * .7, 0); o.scale.setScalar(Math.max(.01, 1 - u / 1.6)); } }); });
    const nx = SNAPS[n], rw = nx ? io(pr(t, nx - .18, .14)) : 0, k = n ? out((t - last) / .07) * (1 - rw) : 0; cam.updateMatrixWorld(); S3.add(hand3, sparks); hand3.pose(poseMix(HANDS.ready, HANDS.snap, k)); const hz = -6.4, hl = V(n ? .95 : 1.15, mix(-4.2, n ? -1.62 : -1.95, n ? 1 : back(pr(t, 6.1, .4), 1.2)) + .07 * pulse(t) - (n === 4 ? inn(pr(t, 8.8, .2)) * 3 : 0), hz); hand3.position.copy(cam.localToWorld(hl.clone())); hand3.quaternion.copy(cam.quaternion).multiply(new T.Quaternion().setFromEuler(new T.Euler(-.15, -.25, .12 - .1 * k))); hand3.scale.setScalar(.34);
    const su = n ? (t - last) / .2 : 1; sparks.visible = su < 1; if (sparks.visible) { sparks.position.copy(cam.localToWorld(V(.6, -1.25, hz + .5))); sparks.quaternion.copy(cam.quaternion); sparks.scale.setScalar(.25 + .5 * out(su)); sparks.children.forEach(s => s.children[0].scale.set(1 - su, 1, 1)); }
    U.z.value = Math.max(U.z.value, .6 * (1 - out((t - 6) / .3)), .6 * inn(pr(t, 8.85, .15))); U.vg.value = .18; bloom.strength = .12;
  } else if (part === 3) {
    sc = S4; const cuts = [9, 9.5, 10, 10.5, 11, 11.25, 11.5, 11.75], c = cuts.filter(x => t >= x).length - 1, u = t - cuts[c], mv = [0, 0, 1, 1, 2, 0, 1, 2][c];
    const A = [[GP.point2, GP.point], [GP.cross2, GP.cross], [GP.spin, GP.spin2]][mv], flip = [0, 1, 0, 1, 0, 1, 0, 1][c], k = out(u / .17), pose = Object.fromEntries(['l', 'r', 'a', 'b'].map(f => [f, mixV(A[flip ? 1 : 0][f], A[flip ? 0 : 1][f], back(u / .2, 1.5))]));
    const crew = [[0], [0], [2], [2], [0, 3], [1, 2], [3, 4], [1, 0, 4]][c]; cast.forEach((g, i) => { const j = crew.indexOf(i); g.visible = j >= 0; if (j < 0) return; const n = crew.length; g.position.set(n === 1 ? 0 : n === 2 ? (j ? 1.95 : -1.95) : (j - 1) * 2.7, .22 * pulse(t, 6), n === 3 && j !== 1 ? -1.8 : 0); const m = n > 1 && j === n - 1 ? -1 : 1, ps = m > 0 ? pose : Object.fromEntries([['l', 'r'], ['r', 'l'], ['a', 'b'], ['b', 'a']].map(([a, b]) => [a, pose[b].map(p => [-p[0], p[1], p[2]])])); g.set({ pose: ps, mouth: .7, brow: 1, hr: [-.06, Math.sin(t * PI * 2) * .15 * m, Math.sin(t * PI * 2) * .13 * m] }); g.rotation.y = (mv === 2 ? (1 - k) * PI * 2 : (1 - k) * .7) * m; });
    const q = pr(t, 10.72, .75), N = 7; trend.visible = q > 0; if (trend.visible) { const e = q * N, i = Math.min(N - 1, Math.floor(e)), f = e - i, pts = TL.slice(0, i + 1).map(p => [...p]); pts.push(TL[i].map((v, a) => mix(v, TL[i + 1][a], Math.max(.05, f)))); const d = []; for (let a = 0; a < pts.length - 1; a++) for (let s = 0; s < 4; s++) d.push(pts[a].map((v, b) => mix(v, pts[a + 1][b], s / 4))); d.push(pts[pts.length - 1]); tl.geometry.dispose(); tl.geometry = tube(d, .2, { seg: 120, rs: 14 }); const e1 = V(...d[d.length - 1]), e0 = V(...d[d.length - 2]); tip.position.copy(e1); tip.quaternion.setFromUnitVectors(V(0, 1, 0), e1.sub(e0).normalize()); }
    const CAM = [[-4.5, -3.4, 15.5, 0, -1.3, 0], [2.2, -.6, 8.6, .1, -.75, 0], [4.8, -4.2, 15.5, 0, -1.4, 0], [-2, .5, 8.6, 0, -.95, 0], [0, -3.8, 19.5, 0, -.9, 0], [5, .5, 17.5, 0, -1.2, 0], [-4.5, -4, 17.5, 0, -1, 0], [0, -2.5, 20, 0, -.7, 0]][c]; const e = 1 + .16 * (1 - k) - u * .1; cam.position.set(CAM[0] * (1 - u * .6), CAM[1], CAM[2] * e); cam.lookAt(CAM[3], CAM[4], CAM[5]); cam.rotation.z += (c % 2 ? -1 : 1) * (.07 - u * .05);
    const pal = [[PINK, VIO], [CYAN, '#1b3bff'], ['#ff5a1f', PINK], [LIME, '#00a86b'], [PINK, VIO], [CYAN, PINK], ['#ffb01f', '#ff2e4b'], [LIME, VIO]][c]; for (const l of [ledF, ledW]) { l.uniforms.t.value = t; l.uniforms.p.value = pulse(t, 4); l.uniforms.a.value.set(pal[0]); l.uniforms.b.value.set(pal[1]); } beams.forEach((b, i) => { b.rotation.z = Math.sin(t * PI + i * 1.1) * .4; b.material.color.set(pal[i % 2]); });
    U.z.value = Math.max(.14 * (1 - k) * (c ? 1 : 0), .5 * (1 - out((t - 9) / .25)), .5 * inn(pr(t, 11.85, .15))); U.ca.value += .007 * (1 - k); bloom.strength = .2;
  } else {
    sc = PS; portrait(t, true); rp.camera = fcam; const u = t - 12, [x, y, r] = sway(t, .7 * (1 - pr(t, 14.1, .4))), z = (1 - out(u / .45)) * -4 - .55 * Math.sin(pr(t, 12, 2.5) * PI);
    fcam.position.set(x, y - .5 * io(pr(t, 13.3, .35)) * (1 - io(pr(t, 14.05, .4))), PD + z); fcam.rotation.z = r * (1 - pr(t, 14.1, .4)); U.z.value = Math.max(.5 * (1 - out(u / .28)), .3 * inn(pr(t, 14.38, .12))); U.vg.value = .1; bloom.strength = .08;
  }
  rp.scene = sc; sc.updateMatrixWorld();
  // HUD
  const hi = pull ? 0 : part; HEAD.forEach((h, i) => { h.g.visible = i === hi; if (i !== hi) return; const u0 = pull ? t - 14.62 : i ? t - i * 3 - .04 : t + .38, ex = i < 4 && !pull ? inn(pr(t, i * 3 + 2.78, .22)) : pr(t, 14.35, .14) * (pull ? 0 : 1); popType(h.big, u0, { t }); popType(h.sm, u0 - .05, { stag: .012, dur: .2, t }); h.sm.position.z = .06; h.pill.scale.setScalar(Math.max(.001, back(u0 / .25))); h.pill.rotation.z = -.04; h.g.position.set(0, ex * 1.6, 0); h.g.rotation.x = Math.sin(t * PI * 2 / 3) * .05; h.g.rotation.y = Math.sin(t * PI * 2 / 3) * .09; });
  const bk = back(pr(t, 13.45, .35), 1.6) * (1 - inn(pr(t, 14.55, .2))); bar.visible = bk > .01; if (bar.visible) { bar.position.set(0, -1.5, .4); bar.scale.setScalar(bk * 1.04); bar.rotation.set(Math.sin(t * 2.5) * .07, Math.sin(t * 2) * .12, 0); const n = pr(t, 13.72, .55) * 11; bar.word.letters.forEach((o, i) => { o.scale.setScalar(Math.max(.001, back((n - i) / 1.2))); o.position.y = 0; }); bar.btn.scale.setScalar(1 + .22 * pulse(t, 6) - .25 * Math.sin(pr(t, 14.3, .16) * PI)); }
  comp.render();
  R.setRenderTarget(null); R.autoClear = false; R.clearDepth(); R.render(HS, hcam); R.autoClear = true;   // type stays crisp: no blur, no fringe
}

// ---------- captions (2D, on top)
let G; function groups() { const o = []; for (const s of TT) { let c = []; s.words.forEach((w, i) => { const x = [...c, w].map(q => q[0]).join(' '); if (c.length && (c.length === 3 || x.length > 15 || c[c.length - 1][3])) { o.push(c); c = []; } c.push(w); }); o.push(c); } o.forEach((c, i) => { c.a = c[0][1]; c.b = Math.min(c[c.length - 1][2] + .3, o[i + 1] ? o[i + 1][0][1] : 99); }); return o; }
function caption(t) {
  G = G || groups(); const c = G.find(c => t >= c.a - .04 && t < c.b - .04); if (!c) return; const S = 88; g2.font = `900 ${S}px Inter`; g2.textBaseline = 'middle'; g2.textAlign = 'center'; g2.lineJoin = 'round';
  const up = c.map(w => w[0].toUpperCase()), ws = up.map(w => g2.measureText(w).width), sp = 30, tot = ws.reduce((a, b) => a + b, 0) + sp * (c.length - 1), k = Math.min(1, 900 / tot); let x = -tot / 2; g2.save(); g2.translate(540, 1508); g2.scale(k, k);
  c.map((w, i) => { const on = t >= w[1] - .03 && (i === c.length - 1 || t < c[i + 1][1] - .03), cx = x + ws[i] / 2; x += ws[i] + sp; return { i, on, cx, w }; }).sort((a, b) => a.on - b.on).forEach(({ i, on, cx, w }) => { const q = back(pr(t, w[1] - .04, .13), 2.4), seen = t >= w[1] - .05; if (!seen && i) return; g2.save(); g2.translate(cx, (1 - q) * 26); g2.scale(mix(.6, 1, q), mix(.6, 1, q)); if (on) { g2.rotate((i % 2 ? 1 : -1) * .025); g2.shadowColor = 'rgba(0,0,0,.35)'; g2.shadowBlur = 24; g2.shadowOffsetY = 10; g2.fillStyle = LIME; g2.beginPath(); g2.roundRect(-ws[i] / 2 - 20, -58, ws[i] + 40, 112, 26); g2.fill(); g2.shadowColor = 'transparent'; g2.fillStyle = '#12061f'; g2.fillText(up[i], 0, 2); } else { g2.lineWidth = 20; g2.strokeStyle = '#12061f'; g2.strokeText(up[i], 0, 2); g2.fillStyle = '#fff'; g2.fillText(up[i], 0, 2); } g2.restore(); });
  g2.restore();
}
window.init = async T_ => { TT = T_; await Promise.all(['900 50px Inter', '700 50px Cav'].map(f => document.fonts.load(f))); };
window.frame = (t, n = 1) => { for (let i = 0; i < n; i++) { render(Math.max(0, t + (n > 1 ? (i / n - .5) * .55 / 30 : 0))); g2.globalAlpha = 1 / (i + 1); g2.drawImage(R.domElement, 0, 0); } g2.globalAlpha = 1; caption(t); return cv.toDataURL('image/jpeg', .96); };
