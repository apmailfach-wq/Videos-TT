// Stronger faces on top of world.js pose(): shouting and crying mouths, brows that read at phone size, running tears, wet eyes.
// Extra keys: mw/mh mouth size, curve (-1 laugh .. 1 cry), cry 0..1, pupil size, quiver 0..1
import * as W from './world.js';
const {T, M, ball} = W, V = (...a) => new T.Vector3(...a), H = 1.09;
const skin = (s, k, d = 0) => { const x = s * (.074 + .02 * k - .012 * k * k), y = -.03 - .1 * k, q = y / H; return V(x, y, -Math.sqrt(Math.max(1e-4, .0289 - q * q - x * x)) * .97 - d); };
const water = o => new T.MeshBasicMaterial({color: 0xd9f2ff, transparent: true, opacity: o, depthWrite: false});
function setup(p) {
  const u = p.userData, h = u.head, m = u.mimik = {};
  m.run = [-1, 1].map(s => { const g = new T.TubeGeometry(new T.CatmullRomCurve3([0, .2, .4, .6, .8, 1].map(k => skin(s, k, .0005))), 40, .0052, 8), q = new T.Mesh(g, water(.62)); h.add(q); return q; });
  m.drop = [-1, 1].flatMap(s => [0, 1, 2].map(i => { const q = ball(h, water(.95), 0, 0, 0, .0088, .0125, .006, {ink: false}); q.userData = {s, i}; return q; }));
  m.wet = u.eyes.map(({e}) => ball(e, water(.7), 0, -.036, -.021, .028, .0125, .02, {ink: false}));
  for (const k of ['open', 'lips']) { u[k].geometry = u[k].geometry.clone(); m[k] = u[k].geometry.attributes.position.array.slice(); }
  // brows belong on bare skin: lift the fringe a little so that the forehead shows
  if (u.who === 'oma') h.children.forEach(q => { const c = q.position; if (q.isMesh && c.y > .1 && c.z < -.035 && c.z > -.09 && Math.abs(c.x) < .149) { const k = Math.min(1, (c.y - .1) / .045); c.y += .032 * k; c.z += .012 * k; } });
  else h.children.forEach(q => { if (!q.isMesh || q.geometry.type !== 'TubeGeometry') return; q.geometry.computeBoundingBox(); const b = q.geometry.boundingBox; if (b.max.y > .15 && b.min.y > .085 && b.max.z < -.02 && Math.abs(b.min.x + b.max.x) / 2 < .14) { q.position.y += .016; q.position.z += .004; } });
  if (u.who === 'oma') u.brows.forEach(b => b.traverse(q => { if (q.isMesh) q.material = M(0x85838f, {soft: 1}); }));
}
export function pose(p, o) {
  W.pose(p, o); const u = p.userData; if (!u.mimik) setup(p);
  const m = u.mimik, t = W.clock.t, c = o.curve ?? (o.smile > .4 ? -.7 : o.brow > .6 ? .7 : 0), cry = o.cry || 0, qv = (o.quiver ?? cry) * (Math.sin(t * 47) + .6 * Math.sin(t * 71)) * .5;
  // mouth: bigger, corners up when laughing and down when crying
  const lim = (v, a) => v < a * .7 ? v : a * .7 + a * .3 * Math.tanh((v - a * .7) / (a * .3)), X = u.open.scale.x, Y = u.open.scale.y, sx = lim(X * 1.2 * (o.mw || 1), .06) / X, sy = lim(Y * 1.3 * (o.mh || 1), .05) / Y; for (const k of ['open', 'lips']) { u[k].scale.x *= sx * (k === 'open' ? .93 : 1); u[k].scale.y *= sy * (k === 'open' ? .9 : 1); const a = u[k].geometry.attributes.position, b = m[k]; for (let i = 0; i < a.count; i++) a.array[i * 3 + 1] = b[i * 3 + 1] - (c > 0 ? c * .3 : c * .6) * (b[i * 3] ** 2 - .35); a.needsUpdate = true; }
  u.mouth.position.set(qv * .0022, -.088 + .006 * Math.min(1, o.mouth || 0) + qv * .0012, -.136); u.mouth.rotation.z = qv * .05;
  const w = 1.25 + .2 * cry; u.frown.scale.set(w, w, 1); u.frown.position.y = -.031 * w + .004; const g = o.grin || 1.25; u.smile.scale.set(g, 1.25, 1); u.smile.position.y = .034 * 1.25;
  // brows
  const br = Math.max(-2, Math.min(2, o.brow || 0)), oma = u.who === 'oma', U = Math.max(0, Math.min(1.3, o.browUp || 0)); u.brows.forEach((b, i) => { const s = i ? 1 : -1; b.rotation.z = s * br * (oma ? -.13 : -.19); b.position.y = (oma ? .1035 : u.who === 'opa' ? .078 : .084) + .005 * U; b.position.z = oma ? .0095 + .003 * U : -.0015; b.scale.set(oma ? 1.02 : 1.08, oma ? .95 : 1.1, 1); });
  // eyes
  u.eyes.forEach((e, i) => { e.iris.scale.set(o.pupil || 1, o.pupil || 1, 1); m.wet[i].visible = cry > .15 && (o.lid || 0) < .5; m.wet[i].scale.y = .0125 * (.7 + .5 * cry + .12 * Math.sin(t * 9 + i)); });
  u.tear.forEach(b => b.visible = false);
  m.run.forEach(q => { q.visible = cry > .3; q.geometry.setDrawRange(0, Math.floor(40 * Math.min(1, (cry - .3) / .6)) * 48); });
  m.drop.forEach(q => { const {s, i} = q.userData, k = (t * .75 + i / 3 + (s > 0 ? .17 : 0)) % 1; q.visible = cry > .25 && k < Math.max(.25, Math.min(1, (cry - .1) / .6)); q.position.copy(skin(s, k * k * .5 + k * .5, .002)); });
}
