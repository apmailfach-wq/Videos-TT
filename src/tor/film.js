// Famous goals without names: pitch, stadium, players, camera. window.frame(t) draws film second t
import * as T from 'three';
import {MARADONA as G} from './gol.js';
const V = (...a) => new T.Vector3(...a), c01 = x => Math.max(0, Math.min(1, x)), mix = (a, b, k) => a + (b - a) * k, sm = x => { x = c01(x); return x * x * (3 - 2 * x); }, rnd = s => { const x = Math.sin(s * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };
const R = new T.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}); R.setPixelRatio(1); R.setSize(1080, 1920, false); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap; document.body.append(R.domElement);
const S = new T.Scene(), cam = new T.PerspectiveCamera(42, 1080 / 1920, .1, 400); S.background = new T.Color(0x9fd0f2); S.fog = new T.Fog(0xb9dcf0, 70, 260);
const sun = new T.DirectionalLight(0xfff0d6, 2.6), hemi = new T.HemisphereLight(0xe8f3ff, 0x6f9a54, 1.5); S.add(sun, sun.target, hemi); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, {left: -13, right: 13, top: 13, bottom: -13, near: 5, far: 80}); sun.shadow.bias = -.0006; sun.shadow.normalBias = .03;
const grad = new T.DataTexture(new Uint8Array([120, 190, 255]), 3, 1, T.RedFormat); grad.minFilter = grad.magFilter = T.NearestFilter; grad.needsUpdate = true;
const toon = c => new T.MeshToonMaterial({color: c, gradientMap: grad}), ink = new T.MeshBasicMaterial({color: 0x14131c, side: T.BackSide}), flat = (c, o) => new T.MeshBasicMaterial({color: c, ...o});
const put = (g, geo, mat, x = 0, y = 0, z = 0, sh = true) => { const m = new T.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = sh; g.add(m); return m; };
const cap = (r, l) => new T.CapsuleGeometry(r, l, 6, 14), LINE = .014;
const limb = (g, r, l, mat, y = 0, x = 0, z = 0) => { put(g, cap(r + LINE, l), ink, x, y, z, false); return put(g, cap(r, l), mat, x, y, z); };
const canvas = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };

// ---- pitch
{
  const mow = canvas(2048, 64, (g, w, h) => { for (let i = 0; i < 24; i++) { g.fillStyle = i % 2 ? '#5fae45' : '#52a03b'; g.fillRect(i * w / 24, 0, w / 24 + 1, h); } for (let i = 0; i < 5000; i++) { g.fillStyle = `rgba(${rnd(i) > .5 ? '255,255,190' : '10,60,10'},.05)`; g.fillRect(rnd(i + .3) * w, rnd(i + .6) * h, 3, 2); } });
  mow.wrapT = T.RepeatWrapping; mow.repeat.set(1, 20); const p = new T.Mesh(new T.PlaneGeometry(132, 96), new T.MeshLambertMaterial({map: mow})); p.rotation.x = -Math.PI / 2; p.receiveShadow = true; S.add(p);
  const lm = new T.MeshLambertMaterial({color: 0xffffff, polygonOffset: true, polygonOffsetFactor: -2}), L = (x, z, w, d) => { const m = new T.Mesh(new T.PlaneGeometry(w, d), lm); m.rotation.x = -Math.PI / 2; m.position.set(x, .012, z); m.receiveShadow = true; S.add(m); }, W = .13;
  const arc = (x, z, r, a, b) => { const m = new T.Mesh(new T.RingGeometry(r - W / 2, r + W / 2, 96, 1, a, b), lm); m.rotation.x = -Math.PI / 2; m.position.set(x, .012, z); m.receiveShadow = true; S.add(m); };
  L(0, 34, 105, W); L(0, -34, 105, W); L(0, 0, W, 68); arc(0, 0, 9.15, 0, Math.PI * 2); arc(0, 0, .15, 0, 7);
  for (const s of [-1, 1]) { L(52.5 * s, 0, W, 68); L(36 * s, 0, W, 40.3); L(44.25 * s, 20.15, 16.5, W); L(44.25 * s, -20.15, 16.5, W); L(47 * s, 0, W, 18.3); L(49.75 * s, 9.16, 5.5, W); L(49.75 * s, -9.16, 5.5, W); arc(41.5 * s, 0, .15, 0, 7); const a = Math.acos(5.5 / 9.15); arc(41.5 * s, 0, 9.15, (s > 0 ? Math.PI : 0) - a, 2 * a); }
  // the shadow of the loudspeakers over the centre spot of that stadium
  const sp = new T.Mesh(new T.PlaneGeometry(15, 15), new T.MeshBasicMaterial({transparent: true, opacity: .42, depthWrite: false, map: canvas(512, 512, g => { g.translate(256, 256); g.strokeStyle = g.fillStyle = '#08240c'; g.beginPath(); g.arc(0, 0, 62, 0, 7); g.fill(); for (let i = 0; i < 12; i++) { g.save(); g.rotate(i * Math.PI / 6); g.lineWidth = 9; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 215); g.stroke(); g.fillRect(-15, 205, 30, 38); g.restore(); } })})); sp.rotation.x = -Math.PI / 2; sp.position.set(1, .02, 1.5); S.add(sp);
}
// ---- goal
const NX = 2.1, netMat = new T.LineBasicMaterial({color: 0xffffff, transparent: true, opacity: .75}), net = new T.LineSegments(new T.BufferGeometry(), netMat); S.add(net);
{ const pm = toon(0xffffff), c = (x, y, z, l, ax) => { const g = new T.CylinderGeometry(.06, .06, l, 12), m = new T.Mesh(g, pm), o = new T.Mesh(new T.CylinderGeometry(.078, .078, l, 12), ink); for (const q of [o, m]) { q.position.set(x, y, z); if (ax === 'z') q.rotation.x = Math.PI / 2; if (ax === 'x') q.rotation.z = Math.PI / 2; q.castShadow = q === m; S.add(q); } }; c(52.5, 1.22, 3.66, 2.44); c(52.5, 1.22, -3.66, 2.44); c(52.5, 2.44, 0, 7.44, 'z'); }
function netAt(hit) {                                                         // hit: how far the ball pushes the net out, at y, z
  const p = [], bul = (y, z) => hit.k * Math.exp(-((y - hit.y) ** 2 + (z - hit.z) ** 2) / 1.1), B = (y, z) => [52.5 + NX - .35 * (y / 2.44) + bul(y, z), y, z], N = 30, Mm = 10;
  for (let i = 0; i <= N; i++) for (let j = 0; j < Mm; j++) { const z = -3.66 + 7.32 * i / N; p.push(...B(2.44 * j / Mm, z), ...B(2.44 * (j + 1) / Mm, z)); }
  for (let j = 0; j <= Mm; j++) for (let i = 0; i < N; i++) { const y = 2.44 * j / Mm; p.push(...B(y, -3.66 + 7.32 * i / N), ...B(y, -3.66 + 7.32 * (i + 1) / N)); }
  for (let i = 0; i <= N; i++) { const z = -3.66 + 7.32 * i / N; p.push(52.5, 2.44, z, ...B(2.44, z)); }
  for (let j = 1; j < 8; j++) { const k = j / 8; p.push(mix(52.5, B(2.44, 0)[0], k), 2.44, -3.66, mix(52.5, B(2.44, 0)[0], k), 2.44, 3.66); }
  for (const z of [-3.66, 3.66]) { for (let j = 0; j <= Mm; j++) { const y = 2.44 * j / Mm; p.push(52.5, y, z, ...B(y, z)); } for (let j = 1; j < 9; j++) { const k = j / 9; p.push(52.5 + NX * k, 0, z, 52.5 + (NX - .35) * k, 2.44, z); } }
  net.geometry.setAttribute('position', new T.Float32BufferAttribute(p, 3));
}
// ---- stadium: boards, three stands, full of people
const crowd = [];
{
  const ad = canvas(2048, 128, (g, w, h) => { ['#1d3f9a', '#d3303a', '#f4f4f4', '#137a52'].forEach((c, i) => { g.fillStyle = c; g.fillRect(i * w / 4, 0, w / 4, h); g.fillStyle = i === 2 ? '#15161c' : '#fff'; g.font = '900 78px Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(['WHO IS IT?', 'GOAL', 'GUESS HIM', 'NUMBER 10'][i], (i + .5) * w / 4, h / 2 + 5); }); });
  const board = (x, z, l, ry) => { const t = ad.clone(); t.wrapS = T.RepeatWrapping; t.repeat.set(l / 26, 1); t.needsUpdate = true; const m = new T.Mesh(new T.BoxGeometry(l, 1, .15), [flat(0x15161c), flat(0x15161c), flat(0x15161c), flat(0x15161c), flat(0xffffff, {map: t}), flat(0x15161c)]); m.position.set(x, .5, z); m.rotation.y = ry; m.castShadow = true; S.add(m); };
  board(0, -39, 118, 0); board(59.5, 0, 78, -Math.PI / 2);
  const wall = (x, z, l, ry) => { const g = new T.Group(); put(g, new T.BoxGeometry(l, 2.2, .5), toon(0x8f979f), 0, 1.1, 0, false); for (let i = 0; i < 2; i++) { const d = new T.Mesh(new T.BoxGeometry(l, .5, 24.5), toon(i ? 0x6d757e : 0x7e868f)); d.position.set(0, 7.6 + i * 14.5, -12 - i * 22); d.rotation.x = .52; g.add(d); } put(g, new T.BoxGeometry(l, 2.4, .6), toon(0xe7e9ec), 0, 14.4, -22.4, false); put(g, new T.BoxGeometry(l, 2.6, 20), toon(0x565d66), 0, 33, -40, false); g.position.set(x, 0, z); g.rotation.y = ry; S.add(g); return g; };
  const gs = [[wall(0, -43, 240, 0), 240], [wall(64, 0, 200, -Math.PI / 2), 200]], CL = [0xffffff, 0x8fc4ee, 0xf4f4f4, 0x6fb1e6, 0xd94a4a, 0xf2c84b, 0x2f5fb4, 0xf7efe0, 0x45464f, 0xe88a3a];
  const P = []; gs.forEach(([g, l], q) => { g.updateMatrixWorld(true); for (let r = 0; r < 34; r++) { const up = r >= 17, rr = r % 17, n = Math.floor(l / .82); for (let i = 0; i < n; i++) { const s = r * 311 + i * 7 + q * 9973; if (rnd(s) < .06) continue; const v = V(-l / 2 + (i + .5 + .5 * (rnd(s + .1) - .5) + .5 * (r % 2)) * .82, 2.45 + rr * .72 + up * 14.2, -1.6 - rr * 1.26 - up * 22).applyMatrix4(g.matrixWorld), cx = v.x - 64, cz = -43 - v.z; if (q ? cz > cx || v.z > 40 : cx > cz || v.x < -60) continue; P.push([v, s]); } } });
  const body = new T.InstancedMesh(new T.CapsuleGeometry(.27, .42, 2, 6), new T.MeshLambertMaterial(), P.length), head = new T.InstancedMesh(new T.SphereGeometry(.17, 7, 5), new T.MeshLambertMaterial(), P.length), arm = new T.InstancedMesh(new T.BoxGeometry(.09, .62, .09), new T.MeshLambertMaterial(), P.length * 2), c = new T.Color();
  P.forEach(([p, s], i) => { body.setColorAt(i, c.setHex(CL[Math.floor(rnd(s + .2) * CL.length)])); const sk = [0xe9b48c, 0xc98d62, 0xf0c3a0, 0xa56c45][Math.floor(rnd(s + .3) * 4)]; head.setColorAt(i, c.setHex(rnd(s + .5) < .55 ? 0x2c2019 : sk)); arm.setColorAt(2 * i, c.setHex(sk)); arm.setColorAt(2 * i + 1, c); });
  S.add(body, head, arm); [body, head, arm].forEach(m => m.frustumCulled = false); crowd.push(P, body, head, arm);
}
const M4 = new T.Matrix4(), Q = new T.Quaternion(), E3 = new T.Euler(), ONE = V(1, 1, 1);
function people(w, joy) { const [P, b, h, a] = crowd; P.forEach(([p, s], i) => { const act = rnd(s + .7), up = Math.max(0, Math.sin(w * (5 + 4 * act) + s)) * (joy * .55 * (.4 + act) + (act > .85 ? .16 : .03)); b.setMatrixAt(i, M4.makeTranslation(p.x, p.y + up, p.z)); h.setMatrixAt(i, M4.makeTranslation(p.x, p.y + .62 + up, p.z)); const r = joy > act * .8 || act > .9; for (const q of [0, 1]) { E3.set(0, 0, (q ? 1 : -1) * (.35 + .2 * Math.sin(w * 9 + s))); M4.compose(V(p.x + (q ? -.3 : .3), p.y + (r ? .78 : .05) + up, p.z), Q.setFromEuler(E3), r ? ONE : V(1, .6, 1)); a.setMatrixAt(2 * i + q, M4); } }); [b, h, a].forEach(m => m.instanceMatrix.needsUpdate = true); }

// ---- players: pelvis > spine > arms, head; thighs > shins > feet
const SK = [0xe8b08a, 0xf0c09c, 0xd99c74];
function player(kit, o) {
  const g = new T.Group(), u = g.userData, skin = toon(o.skin ?? SK[+o.num % 3]), sh = toon(kit.shirt), tr = toon(kit.trim), so = toon(kit.shorts), sk = toon(kit.sock), bo = toon(kit.boot), ha = toon(o.hair), b = o.broad ?? 1;
  u.tilt = new T.Group(); g.add(u.tilt); const hip = u.hip = new T.Group(); u.tilt.add(hip);
  { const q = limb(hip, .145 * b, .1, so, .0); hip.children.forEach(m => m.rotation.z = Math.PI / 2); }
  const sp = u.spine = new T.Group(); sp.position.y = .06; hip.add(sp);
  const torso = [limb(sp, .155, .25, sh, .25)]; sp.children.forEach(m => m.scale.set(1.18 * b, 1, .86 * b)); put(sp, new T.TorusGeometry(.066, .02, 8, 20), tr, 0, .5, 0).rotation.x = Math.PI / 2;
  const nt = canvas(256, 256, c => { c.font = '900 190px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineWidth = 10; c.strokeStyle = 'rgba(15,18,30,.35)'; c.strokeText(o.num, 128, 140); c.fillStyle = kit.num; c.fillText(o.num, 128, 140); });
  const ng = new T.CylinderGeometry(.158, .158, .27, 20, 1, true, Math.PI - .78, 1.56), nm = new T.Mesh(ng, new T.MeshBasicMaterial({map: nt, transparent: true})); nm.scale.set(1.2 * b, 1, .88 * b); nm.position.y = .28; sp.add(nm);
  limb(sp, .05, .05, skin, .53); const hd = u.head = new T.Group(); hd.position.y = .68; sp.add(hd); { const a = put(hd, new T.SphereGeometry(.128, 20, 16), ink, 0, 0, 0, false), q = put(hd, new T.SphereGeometry(.115, 20, 16), skin); a.scale.set(.95, 1.08, 1); q.scale.set(.95, 1.1, 1); for (const s of [-1, 1]) put(hd, new T.SphereGeometry(.026, 8, 8), skin, s * .112, -.01, 0); put(hd, new T.SphereGeometry(.02, 8, 8), skin, 0, -.012, .118); }
  const hb = (r, x, y, z, line = true) => { if (line) put(hd, new T.SphereGeometry(r + .011, 12, 10), ink, x, y, z, false); put(hd, new T.SphereGeometry(r, 12, 10), ha, x, y, z); };
  if (o.curls) { for (let i = 0; i < 46; i++) { const y = 1 - i / 45 * 1.45, r = Math.sqrt(Math.max(0, 1 - y * y)), a = i * 2.4, x = Math.cos(a) * r, z = Math.sin(a) * r; if (z > .35 && y < .5) continue; hb(.045 + .012 * rnd(i), x * .12, y * .125 + .018, z * .122 - .012); } } else { const q = put(hd, new T.SphereGeometry(.13, 18, 14, 0, 7, 0, 1.75), ha, 0, .012, -.016); q.scale.set(.97, 1.08, 1); q.rotation.x = -.45; const k = put(hd, new T.SphereGeometry(.141, 18, 14, 0, 7, 0, 1.75), ink, 0, .012, -.016, false); k.scale.copy(q.scale); k.rotation.x = -.45; }
  u.arms = [-1, 1].map(s => { const a = new T.Group(); a.position.set(s * .2 * b, .43, 0); sp.add(a); limb(a, .047, .2, skin, -.13); limb(a, .066, .1, sh, -.06); put(a, new T.CylinderGeometry(.068, .07, .025, 14), tr, 0, -.145, 0); const f = new T.Group(); f.position.y = -.27; a.add(f); limb(f, .04, .17, skin, -.11); limb(f, o.glove ? .06 : .045, .04, o.glove ? toon(0xf2f2ee) : skin, -.26); return {a, f, s}; });
  u.legs = [-1, 1].map(s => { const a = new T.Group(); a.position.set(s * .095 * b, -.02, 0); hip.add(a); limb(a, .073 * b, .28, skin, -.21); { const c = new T.CylinderGeometry(.1 * b, .125 * b, .25, 16), l = new T.CylinderGeometry(.1 * b + LINE, .125 * b + LINE, .25 + LINE, 16); put(a, l, ink, 0, -.1, 0, false); put(a, c, so, 0, -.1, 0); } const f = new T.Group(); f.position.y = -.43; a.add(f); limb(f, .06 * b, .27, sk, -.19); put(f, new T.CylinderGeometry(.064 * b, .064 * b, .03, 14), tr, 0, -.05, 0); const t = new T.Group(); t.position.y = -.42; f.add(t); const y = limb(t, .047, .13, bo, -.01, 0, .055); t.children.forEach(m => m.rotation.x = Math.PI / 2); return {a, f, t, s}; });
  g.scale.setScalar(o.tall ?? 1); S.add(g); return g;
}
// spline through the path points
function at(p, t) { t = Math.max(p[0][0], Math.min(p.at(-1)[0], t)); let i = 0; while (i < p.length - 2 && t > p[i + 1][0]) i++; const a = p[Math.max(0, i - 1)], b = p[i], c = p[i + 1], d = p[Math.min(p.length - 1, i + 2)], h = c[0] - b[0], k = (t - b[0]) / h; return [1, 2].map(j => { const m0 = a === b ? (c[j] - b[j]) / h : (c[j] - a[j]) / (c[0] - a[0]), m1 = d === c ? (c[j] - b[j]) / h : (d[j] - b[j]) / (d[0] - b[0]), k2 = k * k, k3 = k2 * k; return (2 * k3 - 3 * k2 + 1) * b[j] + (k3 - 2 * k2 + k) * h * m0 + (3 * k2 - 2 * k3) * c[j] + (k3 - k2) * h * m1; }); }
const vel = (p, t) => { const a = at(p, t - .06), b = at(p, t + .06); return [(b[0] - a[0]) / .12, (b[1] - a[1]) / .12]; };
const head_ = (p, t) => { const a = vel(p, t - .05), b = vel(p, t + .05); return Math.atan2(a[0] + b[0], a[1] + b[1]); };
const L1 = .43, L2 = .42;
function run(g, p, t, o = {}) {
  const u = g.userData, [x, z] = at(p, t), [vx, vz] = vel(p, t), v = Math.hypot(vx, vz), A = c01(v / 7.2), ph = Math.PI * t / .24 + (o.ph ?? 0), wy = o.face ?? head_(p, t);
  const turn = (q => Math.atan2(Math.sin(q), Math.cos(q)))(head_(p, t + .1) - head_(p, t - .1)) / .2;
  g.position.set(x, 0, z); g.rotation.set(0, wy, 0); u.tilt.rotation.set(0, 0, o.face === undefined ? Math.max(-.33, Math.min(.33, -turn * .1 * A)) : 0);
  let low = 9; const H = [];
  u.legs.forEach(q => { const f = ph + (q.s > 0 ? 0 : Math.PI), s = Math.sin(f), c = Math.cos(f); let th = mix(.06, .16 + .78 * s, A), kn = mix(.12, .28 + 1.55 * Math.max(0, Math.cos(f + .45)) ** 1.3 + .1 * (1 - c), A), ft = mix(0, .35 * Math.max(0, -s), A), sp = .03; if (o.leg) [th, kn, ft, sp] = o.leg(q.s, th, kn, ft, sp); q.a.rotation.set(-th, 0, q.s * sp); q.f.rotation.x = kn; q.t.rotation.x = ft - (th - kn) * .35; const y = -.02 - L1 * Math.cos(th) - L2 * Math.cos(th - kn) - .055; low = Math.min(low, y); H.push(y); });
  const lean = mix(.03, .24, A) + (o.lean ?? 0), s = Math.sin(ph);
  u.hip.position.set(0, (o.y ?? -low + .05 * A * Math.abs(Math.cos(ph))), 0); u.hip.rotation.set(o.pitch ?? 0, .16 * s * A, 0); u.spine.rotation.set(lean, -.34 * s * A, 0); u.head.rotation.set(-lean * .55 + (o.nod ?? 0), .15 * s * A, 0);
  u.arms.forEach(q => { const w = q.s > 0 ? -s : s; let sh = mix(.05, .1 + .85 * w, A), el = mix(.25, 1.35 + .35 * w, A), out = mix(.12, .3, A) + .18 * Math.abs(turn) * .2; if (o.arm) [sh, el, out] = o.arm(q.s, sh, el, out); q.a.rotation.set(-sh, 0, q.s * out); q.f.rotation.set(-el, 0, 0); });
}
const hero = player(G.kit.a, {num: '10', hair: 0x15100d, curls: true, skin: 0xd99a6c, tall: .97, broad: 1.1}), men = G.men.map(m => ({...m, g: player(G.kit[m.k], {num: m.num, hair: m.hair, tall: m.tall ?? 1.03, glove: m.k === 'g'})}));
const ball = new T.Group(); { put(ball, new T.SphereGeometry(.135, 20, 16), ink, 0, 0, 0, false); put(ball, new T.SphereGeometry(.118, 24, 18), toon(0xffffff)); const k = flat(0x20222c); new T.IcosahedronGeometry(1).attributes.position.array.reduce((a, x, i, q) => (i % 3 === 0 && a.push([x, q[i + 1], q[i + 2]]), a), []).forEach(p => { const m = put(ball, new T.CircleGeometry(.034, 5), k, ...p.map(x => x * .1195), false); m.lookAt(V(...p).multiplyScalar(2)); }); S.add(ball); }

// film second -> world second
const [SA, SB, SF] = G.slow, DUR = SA + (SB - SA) / SF + (G.end - SB), ws = t => t < SA ? t : t < SA + (SB - SA) / SF ? SA + (t - SA) * SF : SB + (t - SA - (SB - SA) / SF), fs = w => w < SA ? w : w < SB ? SA + (w - SA) / SF : SA + (SB - SA) / SF + w - SB;
const foot = V();
function ballAt(w) {
  const [s0, s1, e] = G.shot; if (w >= s0) { const [x, z] = at(G.hero, s0), h = head_(G.hero, s0), a = [x + .62 * Math.sin(h), .13, z + .62 * Math.cos(h)], k = c01((w - s0) / (s1 - s0)); if (w < s1) return [mix(a[0], e[0], k), mix(a[1], e[1], Math.sin(k * 1.35) / Math.sin(1.35)), mix(a[2], e[2], k)]; const d = w - s1; return [e[0] + .35 * Math.exp(-d * 5) * Math.sin(Math.min(d * 12, 1.57)) - .25 * sm(d * 2), Math.max(.13, e[1] - 3.2 * d * d + (d > .5 ? .09 * Math.abs(Math.sin((d - .5) * 9)) * Math.exp(-(d - .5) * 3) : 0)), e[2] + .1 * d]; }
  let i = G.touch.findLastIndex(q => q <= w); const a = i < 0 ? -.6 : G.touch[i], b = G.touch[i + 1], k = (w - a) / (b - a), dist = .5 + (b - a) * 1.55 * 4 * k * (1 - k) * .62;
  if (i < 0) { const q = at(G.hero, b), h = head_(G.hero, b), k2 = c01(k); return [mix(-14, q[0] + .5 * Math.sin(h), k2), .13, mix(10, q[1] + .5 * Math.cos(h), k2)]; }
  const [x, z] = at(G.hero, w), h = head_(G.hero, Math.min(b, w + .08)), sd = .1; return [x + dist * Math.sin(h) + sd * Math.cos(h), .13, z + dist * Math.cos(h) - sd * Math.sin(h)];
}
// camera: [world s, offset x, y, z, look ahead x, look y, look z, fov]
const CAM = [[0, 1.2, 1.9, 5.2, .2, 1.2, 0, 50], [1.3, -1.1, 2.1, 6.1, .8, 1.2, 0, 50], [3, -3, 2.4, 6.4, 1.3, 1.25, -.2, 50], [4.6, -4.6, 2.7, 6.4, 1.8, 1.25, -.3, 50], [6.2, -5.6, 2.8, 5.6, 2, 1.25, -.4, 50], [7.6, -6, 2.6, 4.8, 2.2, 1.3, -.8, 50], [8.7, -5.4, 2.2, 5.4, 1.7, 1.25, -1, 50], [9.3, -4.3, 1.9, 5.6, 1.4, 1.2, -1.3, 50], [9.8, -3.9, 1.9, 5.7, 1.5, 1.25, -1.9, 52], [10.3, -3.6, 2, 5, 1, 1.3, -1, 50], [11.4, -4.4, 1.5, 2, .4, 1.45, 0, 48]];
const camAt = w => { const c = []; for (let j = 1; j < 8; j++) { const p = CAM.map(k => [k[0], k[j], 0]); c.push(at(p, w)[0]); } return c; };
const kick = w => { const s = G.shot[0]; return sm((w - s + .3) / .2) * (1 - sm((w - s - .12) / .25)); };
window.SHOTS = [[0, DUR]]; window.MARKS = {DUR, beat: G.beat.map(([w, n]) => [fs(w), n]), touch: G.touch.map(fs), shot: fs(G.shot[0]), net: fs(G.shot[1]), slow: [fs(SA), fs(SB)], dive: fs(8.72), steps: Array.from({length: 46}, (_, i) => fs(.12 + .24 * i)), slide: fs(9.38), turn: fs(.5)};
window.frame = t => {
  const w = ws(t), s0 = G.shot[0], joy = sm((w - G.shot[1]) / .25), K = kick(w), cel = sm((w - 10.15) / .35), [bx, by, bz] = ballAt(w), old = ballAt(w - .02);
  run(hero, G.hero, w, {ph: 0, lean: -.1 * cel - .12 * K, nod: .18 * (1 - cel), leg: (s, th, kn, ft, sp) => { if (K > 0) { const q = (w - s0 + .3) / .42; if (s > 0) { const a = mix(-.85, 1.15, sm((q - .35) / .5)), b = mix(1.75, .15, sm((q - .45) / .3)); return [mix(th, a, K), mix(kn, b, K), mix(ft, .55, K), sp]; } return [mix(th, -.1, K), mix(kn, .35, K), ft, sp + .1 * K]; } return [th, kn, ft, sp]; }, arm: (s, a, e, o) => [mix(mix(a, s > 0 ? -.7 : .5, K), 2.75 + .15 * Math.sin(w * 17 + s), cel), mix(mix(e, .5, K), .25, cel), mix(mix(o, 1.15, K), .35, cel)]});
  men.forEach((m, i) => { const o = {ph: i * 1.7};
    if (m.face !== undefined) o.face = Math.atan2(at(G.hero, w)[0] - at(m.p, w)[0], at(G.hero, w)[1] - at(m.p, w)[1]);
    if (m.wide) { const k = sm((w - m.wide[0]) / .25) * (1 - sm((w - m.wide[1]) / .3)); o.arm = (s, a, e, q) => [mix(a, .25, k), mix(e, .35, k), mix(q, 1.2, k)]; o.leg = (s, th, kn, ft, sp) => [th, mix(kn, kn + .35, k), ft, mix(sp, .25, k)]; }
    if (m.slide) { const k = sm((w - m.slide[0]) / (m.slide[1] - m.slide[0])); if (k > 0) { o.leg = (s, th, kn, ft, sp) => s > 0 ? [mix(th, 1.45, k), mix(kn, .1, k), 0, .1] : [mix(th, 1.0, k), mix(kn, 1.9, k), 0, .25 * k]; o.lean = -.95 * k; o.arm = (s, a, e, q) => [mix(a, -.7, k), mix(e, .3, k), mix(q, .8, k)]; o.y = mix(.84, .17, k); } }
    if (m.dive) { const k = sm((w - m.dive[0]) / (m.dive[1] - m.dive[0])), c = sm((w - m.crouch[0]) / .4); o.leg = (s, th, kn, ft, sp) => [mix(mix(th, .75, c), s > 0 ? 1.5 : 1.25, k), mix(mix(kn, 1.15, c), s > 0 ? .5 : 1.6, k), 0, mix(.18 * c, s > 0 ? .5 : .15, k)]; o.lean = mix(.42 * c, -.5, k); o.arm = (s, a, e, q) => [mix(mix(a, .5, c), s > 0 ? -.9 : .9, k), mix(mix(e, .4, c), .25, k), mix(mix(q, .75, c), s > 0 ? .7 : 1.5, k)]; if (k > 0) { const y0 = .02 + L1 * Math.cos(.75) + L2 * Math.cos(.4) + .055; o.y = mix(y0, .17, k) + .0; } }
    run(m.g, m.p, w, o); if (m.dive) m.g.userData.tilt.rotation.z = -.5 * sm((w - m.dive[0]) / .35); });
  ball.position.set(bx, by, bz); const d = V(bx - old[0], by - old[1], bz - old[2]).length() / .02; const ax = V(bz - old[2], 0, -(bx - old[0])); if (ax.length() > 1e-4) { let roll = 0; for (let q = 0; q < w; q += .1) { const a = ballAt(q), b = ballAt(Math.min(w, q + .1)); roll += Math.hypot(b[0] - a[0], b[2] - a[2]); } ball.quaternion.setFromAxisAngle(ax.normalize(), roll / .13 % (Math.PI * 2)); }
  netAt({k: w < G.shot[1] ? 0 : .75 * Math.exp(-(w - G.shot[1]) * 3) * Math.abs(Math.cos((w - G.shot[1]) * 7)), y: G.shot[2][1], z: G.shot[2][2]});
  people(w, Math.max(joy, .25 * sm((w - 7) / 1.5)));
  const [hx, hz] = at(G.hero, w), c = camAt(w), sh = .03 * joy * Math.exp(-(w - G.shot[1]) * 2);
  cam.position.set(hx + c[0] + sh * Math.sin(t * 61), c[1] + sh * Math.sin(t * 47) + .02 * Math.sin(t * 9), hz + c[2]); cam.fov = c[6]; cam.lookAt(hx + c[3], c[4], hz + c[5]); cam.updateProjectionMatrix();
  sun.target.position.set(hx + 2, 0, hz - 1); sun.position.set(hx - 7, 34, hz + 12); R.render(S, cam); return {};
};
window.READY = true;
