// Shots of episode 13 (new) "Ausfahrt verpasst!": frame(t) poses the world for a time and renders it.
// Everybody drives towards -z. Lanes of our side: XF (left), XS (right), hard shoulder / exit lane XH. The exit's nose lies at z = -20 (gelaende.js), they come to a halt at z = -200.
// In Gabi's car: Gabi at x -.38 (wheel), Oma +.38, Finn in the back. A camera that looks to +z shows +x on the left.
import * as W from './world.js';
import * as X from './props.js';
import {heartBox} from './wagen.js';
import {flur, klinik} from './ding.js';
import {exit, carve, triangle, monitor, xc} from './gelaende.js';
import {pose as pose0, make, zuschauer} from './figuren.js';      // the fixed cast: src/serie/figuren.js
const {T, M, ball, box, cyl, rod, mesh, glow, label} = W, V = (...a) => new T.Vector3(...a), D = window.DATA, N = {ink: false};
const pose = (p, o) => pose0(p, {...o, dil: o.dil ?? 1, pupil: (q => 1.22 * (q < 1 ? 1 - (1 - q) * .25 : 1))(o.pupil || 1)});
const c01 = x => Math.max(0, Math.min(1, x)), mix = (a, b, k) => a + (b - a) * k, sm = x => { x = c01(x); return x * x * (3 - 2 * x); }, out = x => 1 - Math.pow(1 - c01(x), 3), mod = (a, b) => ((a % b) + b) % b;
const mixv = (a, b, k) => a.map((x, i) => mix(x, b[i], k));
const s0 = k => D.off[k], s1 = k => D.off[k] + D.dur[k], w = (k, p, n = 0) => D.off[k] + D.words[k].filter(x => x.text.startsWith(p))[n].start - .05;
const R = new T.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}); R.setPixelRatio(1.5); R.setSize(1080, 1920, false); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; document.body.append(R.domElement);
const S = new T.Scene(); S.fog = new T.Fog(0xcfe4f6, 120, 700); const cam = new T.PerspectiveCamera(50, 1080 / 1920, .05, 1500);
const hemi = new T.HemisphereLight(0xfff6e8, 0xc9c4ae, 1.6), sun = new T.DirectionalLight(0xffe9cc, 1.7), rim = new T.DirectionalLight(0xdfe9ff, .7), fill = new T.DirectionalLight(0xfff4e8, .5);
S.add(hemi, sun, sun.target, rim, rim.target, fill, fill.target); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -.0006; sun.shadow.normalBias = .03; sun.shadow.radius = 2;
const road = W.motorway(), sky = W.sky(); S.add(road.group, sky);
{ const to = {0xe4ecfb: 0x7fae58, 0xf0f5ff: 0x3a8a5e, 0xf2f6ff: 0xa8553f}, done = {}; road.group.traverse(m => { const h = m.isMesh && m.material.color?.getHex(); if (h in to && !(h === 0xf2f6ff && m.geometry.parameters?.depth > 200)) m.material = done[h] ??= M(to[h]); }); }
{ const m = sky.children[0].material, q = {'a=vec3(1.,.66,.45)': 'a=vec3(.93,.97,1.)', 'b=vec3(.86,.42,.56)': 'b=vec3(.74,.89,1.)', 'c=vec3(.33,.27,.6)': 'c=vec3(.5,.76,.99)', 'd=vec3(.09,.12,.33)': 'd=vec3(.3,.58,.93)', 'h(q)>.9975': 'h(q)>2.'}; for (const k in q) { if (!m.fragmentShader.includes(k)) throw new Error('sky ' + k); m.fragmentShader = m.fragmentShader.replace(k, q[k]); } }
sky.traverse(m => { const h = m.isMesh && m.material.color?.getHex?.(); if (h === 0xf0bfc4 || h === 0xd9b3cc) m.material = new T.MeshToonMaterial({color: 0xf1f6fd, fog: false}); if (h === 0x7f76ae || h === 0x665f98) m.material = new T.MeshToonMaterial({color: h === 0x7f76ae ? 0x9db8dc : 0x7fa0c8, fog: false}); });
// ---- cars and cast
const PAINT = 0x35b5a6, us = new T.Group(), ext = X.hollow(W.car(PAINT, 0, 'GA 81'), PAINT, 'GA 81'), cab = W.cabin(PAINT, 0x7d8aa6), cu = cab.userData; us.add(ext, cab); S.add(us); { const q = cu.wheel.clone(true); q.position.y -= .05; ext.add(q); }
cu.charm.visible = false; cu.panel.forEach(p => p.visible = false); cab.children.filter(m => m.isMesh && Math.abs(m.position.x) < .01 && m.position.z < -.33 && m.position.z > -.39 && m.position.y > 1.34 && m.position.y < 1.48).forEach(m => cab.remove(m)); box(cab, 0x15161d, 0, .42, .66, 1.62, .9, .05, .01, N);
const brake = [-1, 1].map(s => glow(ext, 0xff2010, s * .68, .8, 2.3, 1.3, .95));
const QC = [0x2f6fd0, 0xd8483a, 0xe8edf5, 0xf2b632, 0x8a5cc8, 0xb9c0cd, 0x3fa06a];
const flow = Array.from({length: 14}, (_, i) => { const g = X.traffic(QC[(i * 3) % 7]); g.userData.lamps?.forEach(q => q.visible = false); g.userData.beam = [-1, 1].map(q => glow(g, 0xfff2cc, q * .7, .72, -2.3, 1.6, 1)); g.userData.haz = [-1, 1].map(q => glow(g, 0xff9a18, q * .7, .78, 2.3, 1.2, 1)); S.add(g); return g; }), other = QC.map(c => { const g = X.traffic(c); g.rotation.y = Math.PI; g.userData.lamps?.forEach(q => q.visible = false); S.add(g); return g; });
const [oma, gabi, finn, drv, cop, doc] = ['oma', 'gabi', 'finn', 'abschlepper', 'polizist', 'aerztin'].map(make), who = zuschauer(0), all = [oma, gabi, finn, drv, cop, doc, who]; S.add(...all); 
// ---- scenery
carve(road); const ex = exit(), lor = W.lorry(0x2f6fb8, 0xf1f3f8, 'FRISCHE FRACHT'), tri = triangle(), mon = monitor(), sick = X.traffic(0xf2b632), lcab = new T.Group(), lci = W.cabin(0x2f6fb8, 0x3a4a6a, true), lu = lci.userData; lcab.add(lci); lu.charm.visible = false; lu.panel.forEach(p => p.visible = false); lci.children.filter(m => m.isMesh && Math.abs(m.position.x) < .01 && m.position.z < -.33 && m.position.z > -.39 && m.position.y > 1.34 && m.position.y < 1.48).forEach(m => lci.remove(m));
sick.userData.lamps?.forEach(l => l.visible = false); sick.userData.haz = [-1, 1].flatMap(q => [glow(sick, 0xff9a18, q * .7, .78, -2.3, 1.5, 1), glow(sick, 0xff9a18, q * .7, .78, 2.3, 1.5, 1)]); lor.userData.haz = [-1, 1].map(q => glow(lor, 0xff9a18, q * 1.1, .85, -8.0, 2.0, 1)); S.add(ex, lor, tri, mon, sick, lcab);
const white = [-1, 1].map(s => glow(ext, 0xffffff, s * .5, .72, 2.32, 1.0, 1)), torn = new T.Group(); S.add(torn); box(torn, PAINT, 0, 0, 0, .2, .15, .1, .04); box(torn, 0xd5e2f4, 0, 0, .05, .15, .1, .01, .004, N);
const mirrorParts = [...ext.children.filter(m => m.isMesh && m.position.x < -.94 && Math.abs(m.position.z + .8) < .05), ...cab.children.filter(m => m.isMesh && Math.abs(m.position.x + 1.05) < .01)];
const heart = heartBox(), hall = flur(), hu = hall.userData, kli = klinik(), HX = 600, KX = -600, MX = 900; S.add(heart, hall, kli); hall.position.x = HX; kli.position.x = KX; mon.position.set(MX, 1.5, 0);
// ---- smoke
const puffT = label(128, 128, g => { const q = g.createRadialGradient(64, 64, 4, 64, 64, 62); q.addColorStop(0, 'rgba(255,255,255,.85)'); q.addColorStop(.5, 'rgba(244,246,250,.4)'); q.addColorStop(1, 'rgba(240,243,250,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); }), puffs = [...Array(30)].map(() => { const m = new T.Sprite(new T.SpriteMaterial({map: puffT, transparent: true, depthWrite: false, fog: false})); S.add(m); return m; });
// rubber smoke behind the tyres of g, or steam that rises from p
const tyreSmoke = (t, g, k = 1) => puffs.forEach((s, i) => { const L = .9, u = mod(t + i * L / 30, L); s.visible = k > 0; s.material.color.setHex(0xffffff); s.position.set(g.position.x + (i % 2 ? .8 : -.8) + .3 * Math.sin(i * 3) * u, .2 + u * .9, g.position.z + 1.6 + u * 5); s.scale.setScalar(.5 + 2.4 * u); s.material.opacity = .6 * k * (1 - u / L) * Math.min(1, u * 9); });
const ENV = who => t => { const e = D.env[who]; return e[Math.min(e.length - 1, Math.max(0, Math.round(t * 30)))] || 0; }, mO = ENV('oma'), mG = ENV('gabi'), mF = ENV('finn'), mK = ENV('trucker'), mP = ENV('polizist'), mA = ENV('aerztin'), talk = (v, a = 1.3) => Math.min(1.25, v * a), blink = (t, p) => { const k = (t + p) % 3.1; return k < .14 ? Math.sin(k / .14 * Math.PI) : 0; };
const view = {};
function at(p, q, fov, sh = 0, t = 0, roll = 0) { cam.position.copy(p); cam.position.x += sh * Math.sin(t * 61) * .02; cam.position.y += sh * Math.sin(t * 73 + 1) * .02; cam.up.set(0, 1, 0); cam.fov = fov; cam.lookAt(q); cam.rotateZ(roll); cam.updateProjectionMatrix(); }
function look(g, p, q, fov, sh = 0, t = 0, roll = 0) { g.updateWorldMatrix(true, true); const m = g.matrixWorld; at(V(...p).applyMatrix4(m), V(...q).applyMatrix4(m), fov, sh, t, roll); }
const lp = (p, x, y, z, g = us) => { g.updateWorldMatrix(true, false); p.updateWorldMatrix(true, false); const q = p.worldToLocal(g.localToWorld(V(x, y, z))); return [q.x, q.y, q.z]; };
const ld = (p, v, g = us) => { p.updateWorldMatrix(true, false); const q = V(...v).applyQuaternion(g.getWorldQuaternion(new T.Quaternion())).applyQuaternion(p.getWorldQuaternion(new T.Quaternion()).invert()); return [q.x, q.y, q.z]; };
const FEAR = {smile: -1, curve: 1, brow: 2, browUp: 1.3, wide: 1.2, pupil: .8, lid: 0}, SHOUT = {...FEAR, mw: 1.35, mh: 1.5, pupil: .7, wide: 1.4}, RAGE = {smile: -1, curve: .9, brow: -2, browUp: 0, wide: .5, pupil: .75, mw: 1.35, mh: 1.5, lid: .12}, SAD = {smile: -1, curve: 1, brow: 2, browUp: 1.1};
const seg = (q, A, K, F) => { W.aim(q.a, A, K, .078); W.aim(q.b, K, F, .06); q.k.position.copy(K); q.f.position.set(F.x, F.y, F.z - .04); };
function legs(p, ph, a) { p.userData.legs.forEach(q => { const f = Math.sin(ph + (q.s > 0 ? 0 : Math.PI)), l = Math.max(0, Math.cos(ph + (q.s > 0 ? 0 : Math.PI))); seg(q, V(q.s * .09, -.02, 0), V(q.s * .095, -.39, -.02 - .16 * f * a), V(q.s * .1, -.75 + .17 * l * a, -.22 * f * a + .1 * l * a)); }); }
const Y = .84, put = (p, x, z, turn, o, y = Y) => { S.add(p); p.visible = true; p.userData.legs.forEach(q => [q.a, q.b, q.k, q.f].forEach(m => m.visible = true)); p.position.set(x, y, z); p.rotation.set(0, turn, 0, 'YXZ'); pose(p, {stand: 1, ...(typeof o === 'function' ? o() : o)}); p.rotation.set(0, turn, 0, 'YXZ'); };
const wheelAt = (st, q) => { const an = st + (q > 0 ? .25 : Math.PI - .25), r = .165; return [-.38 + Math.cos(an) * r, .93 + Math.sin(an) * r * .91, -.4 + Math.sin(an) * r * .41]; }, val = o => typeof o === 'function' ? o() : o || {};
function crew(t, inside, o = {}) {
  ext.visible = !inside; cab.visible = inside; us.visible = true; us.add(oma, gabi, finn); const st = o.st ?? .06 * Math.sin(t * 2.3), dy = inside ? 0 : -.05; [oma, gabi, finn].forEach(p => p.visible = true); cu.rim.rotation.z = st;
  gabi.position.set(-.38, .5 + dy, .05); oma.position.set(.38, .5 + dy, .05); finn.position.set(0, .5 + dy, .72);
  pose(gabi, {mouth: talk(mG(t), 1.5), lid: blink(t, .9), ...FEAR, wide: .7, hands: [lp(gabi, ...wheelAt(st, -1)), lp(gabi, ...wheelAt(st, 1))], grip: [1.1, 1.1], ...val(o.gabi)});
  pose(oma, {mouth: talk(mO(t), 1.5), lid: blink(t, 0), hands: [[-.09, .08, -.33], [.12, .1, -.33]], hdir: [[.5, -.2, -.6], [-.5, -.2, -.6]], palm: [[0, -1, 0], [0, -1, 0]], grip: [.5, .5], ...val(o.oma)});
  pose(finn, {mouth: talk(mF(t), 1.4), lid: blink(t, .3), smile: 0, hands: [[-.3, .32, -.34], [.3, .32, -.34]], hdir: [[0, .2, -1], [0, .2, -1]], palm: [[0, -1, 0], [0, -1, 0]], grip: [.6, .6], ...val(o.finn)});
  [oma, gabi, finn].forEach(p => p.userData.legs.forEach(q => [q.a, q.b, q.k, q.f].forEach(m => m.visible = inside))); if (inside) { view.inside = us; view.light = [-5, 8, -5]; }
}
const lapBag = (y = .0, z = -.35) => { oma.add(heart); heart.visible = true; heart.position.set(0, y, z); heart.rotation.set(-.06, 0, 0); return {hands: [[-.235, y + .13, z], [.235, y + .13, z]], hdir: [[.25, .1, -.95], [-.25, .1, -.95]], palm: [[1, 0, .1], [-1, 0, .1]], grip: [.35, .35]}; };
const STERN = {smile: -1, curve: .35, brow: -1.1, browUp: .1, wide: .35, lid: .06};
const HUG = () => { heart.visible = true; oma.add(heart); heart.position.set(0, .06, -.33); heart.rotation.set(-.06, 0, 0); return {hands: [[-.235, .19, -.33], [.235, .19, -.33]], hdir: [[.35, .25, -.9], [-.35, .25, -.9]], palm: [[1, 0, .1], [-1, 0, .1]], grip: [.35, .35]}; };
const DOWNH = {hands: [[-.235, -.12, -.05], [.235, -.12, -.05]], hdir: [[0, -1, -.1], [0, -1, -.1]], grip: [.35, .35]}, CHEEK = {hands: [[-.17, .54, -.2], [.17, .54, -.2]], hdir: [[.15, .95, .1], [-.15, .95, .1]], palm: [[.8, 0, .6], [-.8, 0, .6]], grip: [.25, .25]};
// the corridor of the hospital
const H = (x, y, z) => V(HX + x, y, z);
function flurAt(t, k = 0, red = true) { hall.visible = true; hu.sign.visible = true; view.ward = 1; view.light = [2.5, 7, -5]; hu.leaf(k); hu.lamp(red); hu.doors.forEach(q => q.d.visible = true); }
const at0 = (p, x, z, turn, o, y) => put(p, HX + x, z, turn, o, y);
const pad = new T.Group(); { box(pad, 0x20242f, 0, 0, 0, .17, .22, .018, .008); box(pad, 0xfdfdf8, 0, -.004, .012, .15, .195, .008, .003, N); for (let i = 0; i < 5; i++) box(pad, 0x8fa3c4, 0, .06 - i * .03, .0175, .12, .004, .002, .001, N); pad.position.set(-.1, .27, -.33); pad.rotation.set(-.75, 0, 0); }
const pen = new T.Group(); rod(pen, 0x1f55c0, [.11, .44, -.31], [.055, .3, -.375], .009); cop.add(pen);
const NOTE = (t, k) => ({hands: [[-.17, .22, -.3], [.1 + .015 * k * Math.sin(t * 22), .33 + .01 * k * Math.sin(t * 31), -.33]], hdir: [[.5, .3, -.8], [-.55, -.1, -.8]], palm: [[.3, .9, 0], [0, -1, .2]], grip: [.5, .8]});
function doctor(t, a, b, o) { doc.userData.mask.visible = true; at0(doc, .08, mix(.9, -.75, sm(a / .45)), 0, () => ({smile: mix(0, 1, b), curve: mix(.3, -.9, b), brow: mix(.8, 1.2, b), browUp: mix(.4, 1.2, b), wide: .5, lid: mix(.35, .08, b), mouth: talk(mA(t), 1.5), hands: [[-.235, -.05, -.1], [.235, -.05, -.1]], grip: [.4, .4], ...o})); legs(doc, t * 12, a < .45 ? 1.2 : 0); }
//@@SHOTS@@