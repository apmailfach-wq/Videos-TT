// Stronger faces on top of world.js pose(): shouting and crying mouths, brows that read at phone size, running tears, wet eyes.
// Extra keys: mw/mh mouth size, curve (-1 laugh .. 1 cry), dil = size of the black pupil (.9 near, 1.35 far, 1.9 before tears), blush 0..1 red cheeks, cry 0..1, brim 0..1 = tears stand level in the eyes and do not run, pupil size, quiver 0..1, calm 1 = serious straight mouth
import * as W from './world.js';
const {T, M, ball} = W, V = (...a) => new T.Vector3(...a), H = 1.09;
const skin = (s, k, d = 0) => { const x = s * (.074 + .02 * k - .012 * k * k), y = -.03 - .1 * k, q = y / H; return V(x, y, -Math.sqrt(Math.max(1e-4, .0289 - q * q - x * x)) * .97 - d); };
const water = o => new T.MeshBasicMaterial({color: 0xd9f2ff, transparent: true, opacity: o, depthWrite: false});
// Hands: palm looks to local +z, fingers point to -y and have two joints that close towards the palm, the thumb sits on the inner side and closes over them.
const LEN = [.9, 1.08, 1, .8];
function hands(u) {
  u.arms.forEach(a => {
    const sk = a.th.material, sg = -a.s; a.fing.forEach(f => f.visible = false); a.th.visible = false;
    a.f2 = [0, 1, 2, 3].map(j => { const k = LEN[sg < 0 ? j : 3 - j], x = (j - 1.5) * .0198, g = new T.Group(), q = new T.Group(); g.position.set(x, -.062 - .006 * k, .002); g.rotation.z = -(j - 1.5) * -.05; a.hand.add(g); g.add(q); W.mesh(g, new T.CapsuleGeometry(.0118, .024 * k, 4, 12), sk, 0, -.014 * k, 0); q.position.y = -.031 * k; W.mesh(q, new T.CapsuleGeometry(.0112, .02 * k, 4, 12), sk, 0, -.012 * k, 0); return {g, q}; });
    const t = new T.Group(), t2 = new T.Group(); t.position.set(sg * .03, -.014, .008); a.hand.add(t); W.mesh(t, new T.CapsuleGeometry(.0145, .026, 4, 12), sk, 0, -.017, 0); t.add(t2); t2.position.y = -.036; W.mesh(t2, new T.CapsuleGeometry(.0128, .018, 4, 12), sk, 0, -.011, 0); a.t2 = {t, t2, sg};
  });
}
const DN = V(0, -1, 0), norm = v => V(...v).normalize();
function setHands(u, o) {
  u.arms.forEach((a, i) => {
    const s = a.s, d = o.hdir?.[i] ? norm(o.hdir[i]) : a.hand.position.clone().sub(a.el.position).normalize(), n = o.palm?.[i] ? norm(o.palm[i]) : norm([-s * .85, -.4, -.12]);
    n.addScaledVector(d, -n.dot(d)); if (n.lengthSq() < .02) n.set(0, 0, 1).addScaledVector(d, -d.z); n.normalize(); const y = d.clone().negate(), x = y.clone().cross(n); a.hand.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, n));
    const g = o.grip?.[i] ?? .3, k = g === 'point' ? 1 : Math.min(1.1, g); a.f2.forEach((f, j) => { const c = g === 'point' && j === (s > 0 ? 0 : 3) ? .05 : k + .04 * Math.sin(j * 2.1); f.g.rotation.x = -Math.min(1.5, .1 + c * 1.35); f.q.rotation.x = -Math.min(1.65, .12 + c * 1.5); });
    const {t, t2, sg} = a.t2, q = Math.min(1, k), D = V(sg * (.62 - 1.0 * q), -.72, .25 + .55 * q).normalize(); t.quaternion.setFromUnitVectors(DN, D); t2.rotation.set(-.35 * q, 0, -sg * (.15 + .5 * q)); t.position.z = .008 + .016 * q;
  });
}
// Real lips for the women: upper lip with a cupid's bow, fuller lower lip, a dark line between them. Closed: two pads; open: a ring around the mouth.
const LIPS = {oma: [0xb8616a, 0xcf7c82, 1], mutter: [0xc4535f, 0xdc7078, 1.05], gabi: [0xc23a5e, 0xd95a7a, 1.05], mia: [0xc9727a, 0xdc8c90, .72], kind: [0xc9727a, 0xdc8c90, .72], aerztin: [0xb9585f, 0xd07a7e, .95]}, NU = 28, NV = 6, NA = 56;
const grid = (a, b, col) => { const g = new T.BufferGeometry(), n = [], w = b + 1; g.setAttribute('position', new T.BufferAttribute(new Float32Array((a + 1) * w * 3), 3)); for (let i = 0; i < a; i++) for (let j = 0; j < b; j++) { const p = i * w + j; n.push(p, p + 1, p + w, p + 1, p + w + 1, p + w); } g.setIndex(n); const q = new T.Mesh(g, new T.MeshToonMaterial({color: col, side: T.DoubleSide, gradientMap: M(0xffffff, {soft: 1}).gradientMap})); q.frustumCulled = false; return q; };
function lips(u, name) { const [a, b, k] = LIPS[name], m = u.mouth, l = {k, up: grid(NU, NV, a), lo: grid(NU, NV, b), line: grid(NU, 2, 0x5e2226), ring: grid(NA, NV, b), ringUp: grid(NA, NV, a)}; m.add(l.up, l.lo, l.line, l.ring, l.ringUp); return l; }
const bow = x => 1 - .34 * Math.exp(-((x / .13) ** 2)) + .16 * Math.exp(-(((Math.abs(x) - .27) / .17) ** 2));
function setLips(u, l, open, bend) {      // bend -1 laugh .. 1 sad
  const W0 = .037 * l.k * (1 - .1 * Math.max(0, bend)), mid = x => (bend > 0 ? -.0125 : -.011) * bend * (x * x - .3) * l.k * 1.15, z = x => -.012 + .013 * x * x, end = x => Math.max(0, 1 - x * x) ** .62;
  l.up.visible = l.lo.visible = l.line.visible = !open; l.ring.visible = l.ringUp.visible = open;
  const fill = (q, a, b, f) => { const p = q.geometry.attributes.position; for (let i = 0, n = 0; i <= a; i++) for (let j = 0; j <= b; j++, n++) p.setXYZ(n, ...f(i / a, j / b)); p.needsUpdate = true; q.geometry.computeVertexNormals(); };
  if (!open) {
    for (const [q, d, h] of [[l.up, 1, .0098], [l.lo, -1, .0135]]) fill(q, NU, NV, (i, j) => { const x = i * 2 - 1, H = h * l.k * end(x) * (d > 0 ? bow(x) : 1); return [x * W0, mid(x) + d * H * j, z(x) - .0085 * l.k * Math.sin(Math.PI * Math.min(1, .12 + j * .88)) * end(x)]; });
    fill(l.line, NU, 2, (i, j) => { const x = (i * 2 - 1) * 1.04, H = .0016 * (1 - .6 * x * x); return [x * W0, mid(x) + (j - .5) * 2 * H, z(x) - .0052 * l.k * end(x) - .0014]; });
  } else {
    const X = u.open.scale.x, Y = u.open.scale.y, c = bend; for (const [q, d] of [[l.ringUp, 1], [l.ring, -1]]) fill(q, NA, NV, (i, j) => { const t = Math.PI * i, x = Math.cos(t), y = d * Math.sin(t), by = -(c > 0 ? c * .3 : c * .6) * (x * x - .35), th = (d > 0 ? .0088 * bow(x) : .0115) * l.k * (.3 + .7 * Math.sin(t) ** .8), n = j - .16; return [x * (X + th * n * .8), (y + by) * Y + d * Math.sin(t) * th * n, -.006 + .008 * x * x - .0085 * l.k * Math.sin(Math.PI * Math.min(1, .1 + j * .9))]; });
  }
}
// shame: the cheeks turn red, a soft patch that follows the face
const blushTex = W.label(128, 128, g => { const q = g.createRadialGradient(64, 64, 4, 64, 64, 63); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(.45, 'rgba(255,255,255,.62)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); });
const cheek = s => { const g = new T.PlaneGeometry(.115, .1, 20, 20), a = g.attributes.position; for (let i = 0; i < a.count; i++) { const x = a.getX(i) + s * .088, y = a.getY(i) - .052, q = y / H; a.setXYZ(i, x, y, -Math.sqrt(Math.max(1e-4, .0289 - q * q - x * x)) * .97 - .0022); } const m = new T.Mesh(g, new T.MeshBasicMaterial({map: blushTex, color: 0xe2302c, transparent: true, opacity: 0, depthWrite: false, side: T.DoubleSide})); m.renderOrder = 2; return m; };
function setup(p) {
  const u = p.userData, h = u.head, m = u.mimik = {}; hands(u); if (LIPS[u.name]) m.lip = lips(u, u.name); m.blush = [-1, 1].map(s => { const q = cheek(s); h.add(q); return q; });
  m.run = [-1, 1].map(s => { const g = new T.TubeGeometry(new T.CatmullRomCurve3([0, .2, .4, .6, .8, 1].map(k => skin(s, k, .0005))), 40, .0052, 8), q = new T.Mesh(g, water(.62)); h.add(q); return q; });
  m.drop = [-1, 1].flatMap(s => [0, 1, 2].map(i => { const q = ball(h, water(.95), 0, 0, 0, .0088, .0125, .006, {ink: false}); q.userData = {s, i}; return q; }));
  // tears that stand level in the eye like water in a glass: eight fill heights of a clear shell over the lower eyeball, a bright line on the surface
  m.brim = u.eyes.map(({e}) => { const g = new T.Group(), R0 = .0535; e.add(g); g.userData.lv = Array.from({length: 8}, (_, n) => { const l = new T.Group(), y = -.93 + .062 * n, a = Math.acos(y), r = R0 * Math.sin(a), arc = [...Array(13)].map((_, k) => { const b = Math.PI * (.13 + .74 * k / 12); return V(Math.cos(b) * r, R0 * y, -Math.sin(b) * r); }), at = (x, h, w, d) => { const z = -Math.sqrt(Math.max(0, R0 * R0 - x * x - h * h)) - .0015; return ball(l, new T.MeshBasicMaterial({color: 0xffffff}), x, h, z, w, d, .0015, {ink: false}); };
    const w = new T.Mesh(new T.SphereGeometry(R0, 36, 16, 0, Math.PI * 2, a, Math.PI - a), new T.MeshBasicMaterial({color: 0x86d4ff, transparent: true, opacity: .8, depthWrite: false})); w.renderOrder = 4; l.add(w); const line = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(arc), 30, .0021, 6), new T.MeshBasicMaterial({color: 0xf4fcff})); l.add(line); if (n > 3) { at(-.45 * r, R0 * y - .008, .0055, .0032); at(.4 * r, R0 * y - .006, .003, .002); } g.add(l); return l; }); return g; });
  m.wet = u.eyes.map(({e}) => ball(e, water(.7), 0, -.036, -.021, .028, .0125, .02, {ink: false}));
  for (const k of ['open', 'lips']) { u[k].geometry = u[k].geometry.clone(); m[k] = u[k].geometry.attributes.position.array.slice(); }
  // brows belong on bare skin: lift the fringe a little so that the forehead shows
  if (u.who === 'oma') h.children.forEach(q => { const c = q.position; if (q.isMesh && c.y > .1 && c.z < -.035 && c.z > -.09 && Math.abs(c.x) < .149) { const k = Math.min(1, (c.y - .1) / .045); c.y += .032 * k; c.z += .012 * k; } });
  else h.children.forEach(q => { if (!q.isMesh || q.geometry.type !== 'TubeGeometry') return; q.geometry.computeBoundingBox(); const b = q.geometry.boundingBox; if (b.max.y > .15 && b.min.y > .085 && b.max.z < -.02 && Math.abs(b.min.x + b.max.x) / 2 < .14) { q.position.y += .016; q.position.z += .004; } });
  if (u.who === 'oma' && !u.friend) u.brows.forEach(b => b.traverse(q => { if (q.isMesh) q.material = M(0x85838f, {soft: 1}); }));
}
export function pose(p, o) {
  W.pose(p, o); const u = p.userData; if (!u.mimik) setup(p); setHands(u, o);
  const m = u.mimik, t = W.clock.t, c = o.curve ?? (o.smile > .4 ? -.7 : o.brow > .6 ? .7 : 0), cry = o.cry || 0, qv = (o.quiver ?? cry) * (Math.sin(t * 47) + .6 * Math.sin(t * 71)) * .5;
  // mouth: bigger, corners up when laughing and down when crying
  const lim = (v, a) => v < a * .7 ? v : a * .7 + a * .3 * Math.tanh((v - a * .7) / (a * .3)), X = u.open.scale.x, Y = u.open.scale.y, sx = lim(X * 1.2 * (o.mw || 1), .06) / X, sy = lim(Y * 1.3 * (o.mh || 1), .05) / Y; for (const k of ['open', 'lips']) { u[k].scale.x *= sx * (k === 'open' ? .93 : 1); u[k].scale.y *= sy * (k === 'open' ? .9 : 1); const a = u[k].geometry.attributes.position, b = m[k]; for (let i = 0; i < a.count; i++) a.array[i * 3 + 1] = b[i * 3 + 1] - (c > 0 ? c * .3 : c * .6) * (b[i * 3] ** 2 - .35); a.needsUpdate = true; }
  u.mouth.position.set(qv * .0022, -.088 + .006 * Math.min(1, o.mouth || 0) + qv * .0012, -.136); u.mouth.rotation.z = qv * .05;
  const w = 1.25 + .2 * cry; u.frown.scale.set(w, w, 1); u.frown.position.y = -.031 * w + .004; if (o.calm) { u.frown.scale.set(.85, .35, 1); u.frown.position.y = -.006; } const g = o.grin || 1.25; u.smile.scale.set(g, 1.25, 1); u.smile.position.y = .034 * 1.25;
  if (m.lip) { setLips(u, m.lip, u.open.visible, o.calm ? .15 : Math.max(-1, Math.min(1, u.open.visible ? c : u.smile.visible ? Math.min(c, -.5) : Math.max(c, .35)))); u.lips.visible = u.smile.visible = u.frown.visible = false; }
  m.blush.forEach(q => { q.visible = !!o.blush; q.material.opacity = .46 * (o.blush || 0); });
  // brows
  const br = Math.max(-2, Math.min(2, o.brow || 0)), oma = u.who === 'oma', U = Math.max(0, Math.min(1.3, o.browUp || 0)); u.brows.forEach((b, i) => { const s = i ? 1 : -1; b.rotation.z = s * br * (oma ? -.13 : -.19); b.position.y = (oma ? .1035 : u.who === 'opa' ? .078 : .084) + .005 * U; b.position.z = oma ? .0095 + .003 * U : -.0015; b.scale.set(oma ? 1.02 : 1.08, oma ? .95 : 1.1, 1); });
  // eyes: the iris slides on the eyeball, it never sticks out above it
  u.eyes.forEach((e, i) => { { const L = o.look || [0, 0], c = (v, m) => Math.max(-m, Math.min(m, v)); e.iris.position.set(0, 0, 0); e.iris.rotation.set(c(L[1] * .8, .4), -c(L[0] * .88, .6), 0, 'YXZ'); } e.iris.scale.set(o.pupil || 1, o.pupil || 1, 1); m.wet[i].visible = !o.brim && cry > .15 && (o.lid || 0) < .5; m.wet[i].scale.y = .0125 * (.7 + .5 * cry + .12 * Math.sin(t * 9 + i)); });
  u.tear.forEach(b => b.visible = false); m.brim.forEach((g, i) => { const k = o.brim || 0, n = Math.min(7, Math.floor(k * 8)); g.visible = k > .02 && (o.lid || 0) < .5; g.userData.lv.forEach((l, j) => { l.visible = j === n; }); g.scale.z = 1.34; const b = u.eyes[i].iris.children[1]; b.userData.s0 ??= b.scale.clone(); b.scale.copy(b.userData.s0); { const q = o.dil || 1 + .4 * k; b.scale.x *= q; b.scale.y *= q; } g.rotation.z = .035 * Math.sin(t * 17 + i * 1.3); });
  m.run.forEach(q => { q.visible = cry > .3 && !o.brim; q.geometry.setDrawRange(0, Math.floor(40 * Math.min(1, (cry - .3) / .6)) * 48); });
  m.drop.forEach(q => { const {s, i} = q.userData, k = (t * .75 + i / 3 + (s > 0 ? .17 : 0)) % 1; q.visible = !o.brim && cry > .25 && k < Math.max(.25, Math.min(1, (cry - .1) / .6)); q.position.copy(skin(s, k * k * .5 + k * .5, .002)); });
}
