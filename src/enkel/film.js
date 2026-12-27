// Shots of "Der falsche Enkel": frame(t) poses the scene for a time and renders it. People face -z, +x is the left side of the picture.
import * as W from './world.js';
import * as Z from './room.js';
import * as Q from './props.js';
import {make, pose as pose0} from './figuren.js';      // the fixed cast: src/serie/figuren.js
const {T, M, ball, box, glow} = W, V = (...a) => new T.Vector3(...a), D = window.DATA, N = {ink: false};
const c01 = x => Math.max(0, Math.min(1, x)), mix = (a, b, k) => a + (b - a) * k, sm = x => { x = c01(x); return x * x * (3 - 2 * x); }, out = x => 1 - Math.pow(1 - c01(x), 3);
const s0 = k => D.off[k], s1 = k => D.off[k] + D.dur[k], w = (k, p, n = 0) => D.off[k] + D.words[k].filter(x => x.text.startsWith(p))[n].start - .05;
const R = new T.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}); R.setSize(1080, 1920, false); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; document.body.append(R.domElement);
const S = new T.Scene(), DARK = new T.Color(0x3a2c2a); S.background = DARK; const cam = new T.PerspectiveCamera(50, 1080 / 1920, .05, 60);
const hemi = new T.HemisphereLight(0xfff6e8, 0xd9b48c, 1.75), sun = new T.DirectionalLight(0xffe6c4, 1.75); S.add(hemi, sun, sun.target); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0006; sun.shadow.normalBias = .03; sun.shadow.radius = 3; { const q = sun.shadow.camera; q.left = q.bottom = -3.4; q.right = q.top = 3.4; q.near = 1; q.far = 18; }
// ---- places: living room at 0, street at x = OX, his car seen from inside at z = CZ further down the road
const OX = 200, CZ = 60, X = (x, y, z) => V(OX + x, y, z), Y = .84, SEAT = .44;
const room = Z.living(), tab = Z.table(), dog = Z.dog(), sofa = Q.sofa(), low = Q.low(), plates = [Q.plate(), Q.plate()], tin = Q.tin(), back = new T.Group(); S.add(room, tab, dog, sofa, low, ...plates, tin, back);
box(back, 0xe3c596, 0, 1.6, -2.4, 9, 3.6, .1, .01, N); box(back, 0x7a4a28, -1.2, 1.75, -2.32, .7, .9, .05, .02); box(back, 0xa9d3ea, -1.2, 1.75, -2.29, .58, .78, .02, .01, N); box(back, 0x8c5a36, 0, .1, -2.33, 9, .2, .05, .01, N);
const str = Q.street(), sky = W.sky(); str.position.x = OX; S.add(str, sky); const CAR = 0x4b5a78, his = W.car(CAR, 0, 'B ÖS 1'); his.rotation.y = Math.PI / 2; his.position.copy(X(0, 0, -1.4)); S.add(his);
const pol = W.police(); pol.rotation.y = -Math.PI / 2; S.add(pol); const bluePt = new T.PointLight(0x3f86ff, 0, 14, 1.1); S.add(bluePt);
const us = new T.Group(), cab = W.cabin(CAR, 0x2f3648); us.add(cab); us.position.set(OX, 0, CZ); S.add(us);
const [oma, opa, finn, cop, bad, erna] = ['oma', 'opa', 'finn', 'polizist', 'betrueger', 'erna'].map(make), all = [oma, opa, finn, cop, bad, erna]; S.add(...all);
const tel = Q.handset(), mob = Q.smart(), fin = Q.smart(Q.dial), bag = Q.sack(), torn = Q.torn(), cuff = Q.cuffs(), fork = Q.fork(), fork2 = Q.fork(), list = Q.list(), pen = Q.pen(), props = [tel, mob, fin, bag, torn, cuff, fork, fork2, list, pen]; S.add(...props);
const FX = 100, flat = Q.flat(), chair = Q.sofa(.95, 0xc98a6a, 0xb37657), low2 = Q.low(), tin2 = Q.tin(['Ernas', 'Erspartes'], [0xc23a4a, 0x4a1620, 0xd8505e]), coin = new T.Group(); flat.position.x = FX; W.cyl(coin, 0xf2c14a, .05, .207, -.09, .026, .007, N); W.cyl(coin, 0xd9dee8, -.06, .207, -.05, .021, .006, N); tin2.add(coin); S.add(flat, chair, low2, tin2);
// snow he falls into: a mound, lumps that fly up, and what sticks to his face
const mound = new T.Group(), puffs = Array.from({length: 26}, () => ball(S, 0xf4f7ff, 0, 0, 0, .05, .05, .05, N)), bits = new T.Group(); for (const [x, y, z, a, b, c] of [[0, 0, 0, .42, .13, .34], [.3, 0, .1, .26, .1, .24], [-.3, 0, -.12, .3, .09, .24], [.12, 0, -.3, .26, .08, .18]]) ball(mound, 0xeef2fc, x, y, z, a, b, c, N); S.add(mound); bad.userData.head.add(bits);
for (const [x, y, z, r] of [[0, -.018, -.186, .026], [.012, -.002, -.18, .018], [.075, -.06, -.15, .024], [-.085, -.05, -.145, .027], [.0, -.135, -.135, .026], [-.05, .115, -.145, .026], [.07, .14, -.12, .024], [.1, .15, -.07, .045], [-.06, .185, -.06, .05], [.02, .195, -.02, .055], [-.12, .13, -.03, .04], [.03, -.052, -.163, .014], [-.028, -.053, -.163, .013]]) ball(bits, 0xf6f9ff, x, y, z, r, r * .75, r * .8, N);
const flakes = Array.from({length: 150}, () => ball(S, M(0xffffff, {flat: 1}), 0, 0, 0, .017, .017, .017, {ink: false, shadow: false}));
const ENV = who => t => { const e = D.env[who]; return e[Math.min(e.length - 1, Math.max(0, Math.round(t * 30)))] || 0; }, mO = ENV('oma'), mP = ENV('opa'), mC = ENV('cop'), mB = ENV('betrueger');
const blink = (t, p) => { const k = (t + p) % 3.1; return k < .14 ? Math.sin(k / .14 * Math.PI) : 0; };
function at(p, q, fov, sh = 0, t = 0, roll = 0) { cam.position.copy(p); cam.position.x += sh * Math.sin(t * 61) * .02; cam.position.y += sh * Math.sin(t * 73 + 1) * .02; cam.up.set(0, 1, 0); cam.fov = fov; cam.lookAt(q); cam.rotateZ(roll); cam.updateProjectionMatrix(); }
const ld = (p, v) => { p.updateMatrixWorld(true); const q = V(...v).applyQuaternion(p.getWorldQuaternion(new T.Quaternion()).invert()); return [q.x, q.y, q.z]; }, lp = (p, v) => { p.updateMatrixWorld(true); const q = p.worldToLocal(v.clone()); return [q.x, q.y, q.z]; };
const CLASP = (y = .17, z = -.25) => ({hands: [[-.075, y, z], [.08, y + .012, z - .036]], hdir: [[.95, -.12, -.12], [-.95, -.12, -.06]], palm: [[0, 0, 1], [0, 0, 1]], grip: [.3, .34]});
const set = (o, i, h, d, p, g) => { for (const [k, v] of [['hands', h], ['hdir', d], ['palm', p], ['grip', g]]) { o[k] = [...(o[k] || [null, null])]; o[k][i] = v; } return o; };
function place(p, x, z, turn = 0, y = Y) { p.visible = true; (p.parent !== S) && S.add(p); p.position.set(x, y, z); p.rotation.set(0, turn, 0); }
function pose(p, o) { const z = o.lean || 0; pose0(p, o); if (z) p.rotation.x = z; }
// a telephone at the ear: the hand follows the head. i = 0 right side of the picture, 1 left side
function ear(p, o, i, m, own = true) {
  const s = i ? 1 : -1, red = m === tel; o.yaw = o.yaw || 0; pose(p, {...o}); const h = p.userData.head; h.updateMatrix(); const tilt = red ? .42 : .3, E = V(s * (red ? .214 : .2), red ? -.045 : -.04, red ? -.05 : -.045), e = E.clone().applyMatrix4(h.matrix), q = new T.Quaternion().setFromEuler(h.rotation), pal = V(-s, .05, .0).applyQuaternion(q), dir = V(-s * .1, 1, .3).applyQuaternion(q).normalize();
  if (own) { const H = e.clone().addScaledVector(pal, red ? -.05 : -.04).addScaledVector(dir, -.065); pose(p, set({...o}, i, [H.x, H.y, H.z], [dir.x, dir.y, dir.z], [pal.x, pal.y, pal.z], red ? .62 : .5)); }
  p.add(m); m.visible = true; m.position.copy(e); m.quaternion.copy(q).multiply(new T.Quaternion().setFromEuler(new T.Euler(tilt, s > 0 ? Math.PI : 0, s * .06, 'XYZ'))); if (s > 0) m.quaternion.copy(q).multiply(new T.Quaternion().setFromEuler(new T.Euler(tilt, 0, .06))).multiply(new T.Quaternion().setFromAxisAngle(V(0, 1, 0), Math.PI)); return e;
}
function clear(mode) {
  const o = mode !== 'room'; all.forEach(p => { p.visible = false; }); [tab, dog, sofa, low, ...plates, tin, back, ...props, his, pol, us, flat, chair, low2, tin2, mound, bits, ...puffs].forEach(m => m.visible = false); all.forEach(p => { p.rotation.order = 'YXZ'; }); props.forEach(m => { if (m.parent !== S) S.add(m); m.rotation.set(0, 0, 0); m.scale.setScalar(1); }); room.visible = !o; str.visible = sky.visible = o; bluePt.intensity = 0; bad.userData.hood.visible = false; bad.userData.cowl.visible = true; room.userData.door.rotation.y = 0; dog.scale.setScalar(1.9); finn.userData.cap.visible = true; finn.userData.front?.forEach(m => m.visible = true); tin.userData.lid.visible = true; plates.forEach(p => p.userData.cake.visible = true); fork.userData.bite.visible = true; opa.userData.head.rotation.set(0, 0, 0);
  sun.castShadow = true; S.background = o ? null : DARK; cam.near = o ? .12 : .05; cam.far = o ? 1800 : 60; flakes.forEach(m => m.visible = false);
  if (o) { hemi.color.setHex(0xc4c4ff); hemi.groundColor.setHex(0xe8c0b0); hemi.intensity = 1.5; sun.color.setHex(0xffdcb4); sun.intensity = 1.6; } else { hemi.color.setHex(0xfff6e8); hemi.groundColor.setHex(0xd9b48c); hemi.intensity = 1.75; sun.color.setHex(0xffe6c4); sun.intensity = 1.75; }
  light(...(o ? [[OX - 1, .8, .5], [2.5, 6.5, -7]] : [[0, .8, 1], [1.6, 4.4, -6]]));
}
function light(p, d) { sun.target.position.set(...p); sun.position.set(p[0] + d[0], p[1] + d[1], p[2] + d[2]); }
function snow(t, cx, cy, cz, n = 150, ww = 5, wh = 4, wd = 3.4) { flakes.forEach((m, i) => { m.visible = i < n; const a = (i * .618) % 1, b = (i * .371) % 1, c = (i * .137) % 1; m.position.set(cx + (a - .5) * ww + .12 * Math.sin(t * 1.3 + i), cy + wh / 2 - ((t * (.55 + b * .3) + c * wh) % wh), cz + (b - .5) * wd); }); }
// ---- living room, sofa: Oma with the telephone
const SX = .75, OZ = 1.45, OMA = [.42, OZ], FIN = [1.04, OZ];
function lounge(t, o = {}, i = 0) {
  clear('room'); sofa.visible = low.visible = true; sofa.position.set(SX, 0, OZ); low.position.set(SX, 0, .42); room.userData.lights.forEach((l, j) => l.material.opacity = .6 + .4 * Math.sin(t * 3 + j * 2)); plates.forEach((p, j) => { p.visible = true; p.position.set([.5, 1.05][j], .393, [.38, .42][j]); p.rotation.y = j; });
  place(oma, ...OMA, 0, SEAT); const q = {mouth: mO(t), lid: blink(t, 0), smile: -1, brow: 2, browUp: 1.2, mw: 1.25, mh: 1.35, curve: .7, wide: .8, ...o}; set(q, 1 - i, ...(o.free || [[i ? -.1 : .1, .06, -.33], [i ? .5 : -.5, -.3, -.85], [0, -1, .2], .25])); ear(oma, q, i, tel);
}
// ---- the crook in his car
function inside(t, o = {}, free, call = true) {
  clear('car'); us.visible = true; light([OX, 1, CZ], [-5, 7, -6]); us.add(bad); bad.visible = true; cab.userData.wheel.visible = t < CUT; bad.position.set(-.38, .5, .08); bad.rotation.set(0, 0, 0);
  const q = {mouth: mB(t), lid: Math.max(.1, blink(t, 1.7)), smile: 1, brow: 1.5, browUp: .8, mw: 1.35, mh: 1.4, curve: -.9, grin: 1.6, look: [.1, 0], ...o}; set(q, 0, ...(free || [[-.21, .3, -.36], [.4, .7, -.5], [.3, 0, -.9], 1])); if (call) ear(bad, q, 1, mob); else { pose(bad, q); } snow(t, OX, 1.6, CZ + 4, 60, 7, 4, 3);
}
const car = (p, q, fov, sh, t, roll) => { us.updateMatrixWorld(true); at(us.localToWorld(V(...p)), us.localToWorld(V(...q)), fov, sh, t, roll); };
// ---- in front of the house
const STAND = [-1.5, -.24], HOOD = 1.0;
function outside(t, o = {}) {
  clear('out'); his.visible = true; his.userData.lamps.forEach(l => l.material.opacity = .4); str.userData.lights.forEach((l, j) => l.material.opacity = .6 + .4 * Math.sin(t * 3 + j * 2)); snow(t, OX - 1, 1.8, .6);
  if (o.pol) { const k = out((t - BLUE + .06) / .5); pol.visible = t > BLUE - .06; pol.position.copy(X(mix(-10.5, -3.15, k), 0, 2.0)); pol.rotation.x = 0; pol.userData.wheels.forEach(q => q.rotation.x = -k * 14); const on = t >= BLUE - .06, b = Math.sin(t * 19) > 0; pol.userData.blue.forEach((l, i) => l.visible = on && (i === 0) === b); pol.userData.lamps.forEach(l => l.visible = on); bluePt.position.copy(X(b ? -3.4 : -2.4, 1.9, .3)); bluePt.intensity = on ? (b ? 2.0 : .8) : 0; }
}
const crook = (t, o = {}, hood = true) => { const [x, z, a, y] = o.at || [...STAND, 0]; place(bad, OX + x, z, a || 0, y); bad.userData.hood.visible = hood; bad.userData.cowl.visible = !hood; pose(bad, {stand: 1, mouth: mB(t), lid: Math.max(.1, blink(t, 1.7)), smile: .6, brow: -1.2, mw: 1.25, mh: 1.35, ...o}); };
const police = (t, o = {}) => { const [x, z, a] = o.at || [-2.05, .95, 0]; place(cop, OX + x, z, a || 0); pose(cop, {stand: 1, mouth: mC(t), lid: blink(t, 2.2), smile: .35, calm: 1, brow: -.5, mw: 1.1, mh: 1.15, ...o}); };
const hound = (x, z, t, turn = 0) => { dog.visible = true; dog.position.set(OX + x, .06, z); dog.rotation.set(0, turn, 0); const u = dog.userData; u.head.rotation.set(.12, .1 * Math.sin(t * 2), .06 * Math.sin(t * 1.4)); u.jaw.visible = Math.sin(t * 11) > 0; };
// both hands in front, wrists in the handcuffs
const BOUND = (y = .08, z = -.3) => ({hands: [[-.075, y, z], [.075, y, z]], hdir: [[.18, -.35, -1], [-.18, -.35, -1]], palm: [[.9, .1, 0], [-.9, .1, 0]], grip: [.6, .6]});
function shackle() { bad.updateWorldMatrix(true, true); bad.add(cuff); cuff.visible = true; const P = bad.userData.arms.map(a => { const p = bad.worldToLocal(a.hand.localToWorld(V(0, .012, 0))), q = bad.worldToLocal(a.hand.localToWorld(V(0, -.1, 0))); return {p, d: q.sub(p).normalize()}; }); cuff.userData.r.forEach((m, i) => { m.position.copy(P[i].p); m.quaternion.setFromUnitVectors(V(0, 0, 1), P[i].d); }); cuff.userData.c.forEach((m, i) => { m.position.lerpVectors(P[0].p, P[1].p, .5 + (i - 1) * .13); m.rotation.set(0, i % 2 ? Math.PI / 2 : 0, 0); }); }
// ---- window: Oma telephones, Finn beside her. Inside floor is higher than the street
// ---- marks
const CUT = w('b1', 'Ich') - .02, GLOAT = s1('g1') + .1, LAUGH = s1('b2') + .04, TIN = s1('g2') + .12, WHO = s0('h1') - .42, HOUR = s1('g3') + .16, BELL = HOUR + .7, OPEN = BELL + .42, EMPTY = s1('b5') + .12, HOODT = EMPTY + .45, HUSH = HOODT + .74, NOTE = HUSH + .75, SLOW = NOTE + .95, BLUE = SLOW + .52, COP = s0('p1') - .3, LISTEND = s1('b3') + .06, PLATE = s1('g4') + .06, SQUINT = PLATE + .66, CAUGHT = s1('p1') + .2, RUN = CAUGHT + .36, BITE = RUN + .8, FALL = BITE + .42, FACE = FALL + .56, FLASH = s1('e1') + .42, WINK = w('g5', 'Finn') + .02, STEP = w('g5', 'junger') - .02, BACK = s1('g5') + .1, CUFF = BACK + 1.25, RING = CUFF + .55, PICK = RING + .66, SEEN = PICK + 1.12, END = s1('p2') + .85;
// two faces: weeps theatrically as long as he speaks, and grins the moment he stops
const talk = t => sm(3.2 * [-.1, 0, .1, .2].reduce((q, d) => q + mB(Math.max(0, t + d)), 0) / 4);
const FAKE = t => { const k = talk(t); return {quiver: .7 * k, brow: mix(-1.9, 2, k), browUp: mix(.1, 1.3, k), smile: k > .5 ? -1 : 1, curve: mix(-1.3, .75, k), grin: 2.1, mw: 1.5, mh: 1.4, lid: Math.max(mix(.36, .13, k), blink(t, .9)), roll: k * .13 * Math.sin(t * 6.5), pitch: k * (.05 + .05 * Math.sin(t * 9))}; };
const SOB = t => ({brow: -1.1, browUp: .5, quiver: 0, smile: 1, curve: -1.25, grin: 1.9, mw: 1.5, mh: 1.25, lid: Math.max(.27, blink(t, .9)), roll: .06 * Math.sin(t * 7)});
const HOLD = (y = .16, z = -.3) => ({hands: [[-.155, y, z], [.155, y, z]], hdir: [[.15, -.05, -1], [-.15, -.05, -1]], palm: [[1, 0, .1], [-1, 0, .1]], grip: [.25, .25]});
const SHOTS = [
  // hook: both ends of the line at once
  [0, CUT, t => split(t)],
  [CUT, s0('g1') - .05, t => { const a = t - CUT; inside(t, {...FAKE(t), look: [.3, mix(.0, .34, talk(t))], yaw: -.1}); car([-.18, 1.22, mix(-.86, -.76, out(a / 1.2))], [-.33, 1.15, .1], 50, .25 * mB(t), t, .02); }],
  [s0('g1') - .05, GLOAT, t => { lounge(t, {wide: 1.4, pupil: .75, lid: 0}); at(V(.46, 1.16, mix(.1, .22, out((t - s0('g1')) / .8))), V(.48, 1.08, 1.5), 50, .1, t); }],
  [GLOAT, s0('g7') - .05, t => gloat(t)],
  [s0('g7') - .05, s0('b2') - .04, t => { lounge(t, {wide: 1.1, cry: .2, look: [.1, .1], yaw: .12}); at(V(.3, 1.14, mix(.38, .46, c01((t - s0('g7')) / 1))), V(.47, 1.1, 1.5), 48, .06, t, -.015); }],
  [s0('b2') - .04, LAUGH, t => { inside(t, {...FAKE(t), yaw: -.05, look: [.1, mix(-.05, .36, talk(t))]}); car([-.44, 1.2, -.84], [-.32, 1.13, .1], 50, .08, t); }],
  [LAUGH, s0('b3') - .06, t => {                                                      // he presses the telephone against his chest and laughs into the camera
    const a = t - LAUGH, k = sm(a / .16), h = Math.sin(t * 24); clear('car'); inside(t, {smile: 1, curve: -1, brow: -.7, browUp: .8, lid: .26 + .12 * Math.max(0, h), mouth: k * (.8 + .2 * h), mw: 1.7, mh: .9, pitch: .04 + .05 * h, look: [.12, -.05], hands: [null, [.07, .37 + .008 * h, -.25]], hdir: [null, [-.75, .55, .12]], palm: [null, [0, 0, 1]], grip: [null, .35]}, [[-.04, .33 + .008 * h, -.28], [.8, .5, .12], [0, 0, 1], .3], false);
    bad.add(mob); mob.visible = true; mob.position.set(.0, .41 + .008 * h, -.2); mob.rotation.set(0, Math.PI / 2, .75, 'YXZ'); car([mix(-.42, -.4, k), 1.2, mix(-.84, -.78, k)], [-.38, 1.1, .1], 51, .1, t); }],
  [s0('b3') - .06, LISTEND, t => victims(t)],
  [LISTEND, s0('b6') - .06, t => robbed(t)],
  [s0('b6') - .06, w('b6', 'GEF') - .03, t => { lounge(t, {wide: 1.3, pupil: .65, lid: 0, cry: .3}); at(V(.46, 1.17, .4), V(.47, 1.1, 1.5), 48, .08, t); }],
  [w('b6', 'GEF') - .03, s0('g2') - .05, t => { const a = t - w('b6', 'GEF'); inside(t, {...FAKE(t), look: [.3, .1], yaw: -.08, mh: 1.6, wide: 1.1 * talk(t)}); car([-.32, 1.2, mix(-.7, -.6, out(a / .5))], [-.34, 1.17, .1], 50, .9 * mB(t), t, -.02); }],
  [s0('g2') - .05, TIN, t => { const k = c01((t - s0('g2')) / 1.5); lounge(t, {cry: mix(.4, 1, k), wide: .4, curve: 1, look: [0, -.2], lid: .15, free: [[.05, .3, -.24], [-.9, .4, .1], [0, 0, 1], .2]}); at(V(mix(.56, .5, k), 1.14, mix(.32, .45, k)), V(.47, 1.07, 1.5), 48, .04, t); }],
  [TIN, w('b4', 'Und') - .04, t => {                                                  // the wedding money: she takes the lid off
    const a = t - TIN, dn = sm(a / .28), k = sm((a - .4) / .4), z = sm((a - .5) / 1.4), TX = -.35; clear('room'); room.userData.lights.forEach((l, j) => l.material.opacity = .6 + .4 * Math.sin(t * 3 + j * 2)); tab.visible = tin.visible = true; tab.position.set(TX, 0, .55); tin.scale.setScalar(.95); tin.position.set(TX - .02, mix(.92, .752, dn), mix(.6, .42, dn)); place(oma, TX, 1.02);
    const L = tin.userData.lid; tin.userData.cash.position.y = mix(-.13, 0, sm((a - .41) / .22)); tin.userData.cash.visible = a > .41; L.position.set(-.33 * k, .2 + .16 * Math.sin(k * Math.PI) - .19 * sm((k - .5) / .5) * 1, -.0 * k); L.rotation.set(0, 0, .35 * Math.sin(k * Math.PI)); tin.updateMatrixWorld(true); const g = L.localToWorld(V(-.1, .09, .02));
    const q = {stand: 1, mouth: 0, lid: blink(t, 0), smile: -1, brow: 2, browUp: 1.2, cry: .7, curve: .8, pitch: -.24, look: [0, -.45]}; set(q, 0, lp(oma, g), [.45, -.75, -.5], [.3, -.6, .7], .4); ear(oma, q, 1, tel); at(V(TX, mix(1.62, 1.5, z), mix(-.85, -.42, z)), V(TX - .01, mix(1.18, 1.11, z), .62), 55, .04 + .5 * Math.exp(-Math.abs(a - .28) * 14), t); }],
  [w('b4', 'Und') - .04, WHO, t => { const a = t - w('b4', 'Und'), k = sm((t - w('b4', 'KEINEM') + .1) / .15); inside(t, {smile: 1, grin: 1.8, brow: mix(-1.2, -2, k), browUp: .3 * (1 - k), lid: mix(.38, .06, k), wide: .9 * k, pupil: mix(1, .75, k), curve: mix(-.4, -.9, sm((t - s1('b4')) / .15)), look: [mix(.45, .05, k), 0], pitch: -.05, yaw: mix(-.2, .02, k), mh: 1.0, mw: 1.1}, [[mix(-.2, .0, k), mix(.26, .49, k), mix(-.34, -.245, k)], [mix(.4, .1, k), 1, -.12], [1, 0, .25], 'point']); car([-.26, 1.2, mix(-.76, -.6, sm(a / 1.6))], [-.35, 1.16, .1], 49, .05, t, .03); }],
  // Opa comes home with the dog
  [WHO, w('h1', 'war') - .02, t => { const a = t - WHO, k = sm((t - s0('h1') + .1) / .2); clear('room'); snow(t, -1.75, 1.5, 3.1, 50, 2.2, 3, 1.4); room.userData.door.rotation.y = -1.95 * sm(a / .24); place(opa, -1.75, mix(2.6, 2.12, sm((a - .05) / .4)), 0); pose(opa, {stand: 1, mouth: mP(t), lid: blink(t, .9), yaw: mix(0, -.25, k), look: [mix(0, .35, k), 0], smile: .1, brow: .4, browUp: .8, mw: 1.15, mh: 1.25, hands: [[-.27, -.02, -.06], [.25, .0, -.12]], grip: [.3, .9]}); dog.visible = true; dog.scale.setScalar(2); dog.position.set(-1.42, .0, 1.65); dog.rotation.set(0, .15, 0); dog.userData.head.rotation.set(.3, .1, 0); dog.userData.jaw.visible = false; at(V(-1.45, 1.42, mix(-.75, -.6, a)), V(-1.7, 1.12, 2), 56, .05, t); }],
  [w('h1', 'war') - .02, s0('g3') - .06, t => { const a = t - w('h1', 'war'), k = sm((a - .15) / .32); hide(t, k); at(V(.05, 1.6, -1.1), V(.02, 1.22, 1), 52, .05, t); }],
  [s0('g3') - .06, HOUR, t => { hide(t, 1); at(V(.08, 1.6, mix(-.12, -.0, c01((t - s0('g3')) / 1))), V(.01, 1.48, 1.1), 48, .04, t); }],
  // one hour later
  [HOUR, OPEN, t => { const a = t - HOUR, k = sm((t - BELL + .22) / .18) * (1 - sm((t - BELL - .16) / .16)); outside(t); his.visible = false; light([OX + .5, 1.2, 1.6], [2.5, 5, -7]); const bx = [.95, mix(.95, 2.22, sm(a / .6))]; crook(t, {at: [.72, mix(1.5, 2.42, sm(a / .56)), Math.PI, mix(Y, Y + .1, sm((a - .25) / .25))], mouth: 0, look: [0, 0], yaw: .25 * Math.sin(a * 5), hands: [[-.24, -.05, -.05], [mix(.25, .38, k), mix(-.04, .37, k), mix(-.05, -.42, k)]], hdir: [null, k > .2 ? [.05, .1, -1] : null], palm: [null, k > .2 ? [-.3, -1, 0] : null], grip: [.4, k > .2 ? 'point' : .4]}); at(X(mix(-.5, -.1, sm(a / 1.4)), 1.75, mix(-3.4, -2.3, sm(a / 1.4))), X(.75, 1.38, 3), 50, .05, t); }],
  [OPEN, s0('g4') - .05, t => { door(t, 0, {smile: 1, grin: 2.1, curve: -1.2, brow: .6, browUp: 1.2, lid: .08, wide: .5}); const a = t - OPEN; room.userData.door.rotation.y = -1.95 * sm(a / .22); at(V(-1.95, 1.56, mix(.5, .75, sm(a / .6))), V(-1.76, 1.44, 2.3), 50, .06, t); }],
  [s0('g4') - .05, PLATE, t => { door(t); const k = c01((t - s0('g4')) / 1.5); bad.visible = false; at(V(-1.62, 1.54, mix(2.75, 2.5, k)), V(-1.47, 1.36, 1.1), 50, .04, t); }],
  [PLATE, SQUINT, t => { const k = c01((t - PLATE) / .66); clear('room'); back.visible = tab.visible = true; tab.position.set(-.35, 0, .1); plates.forEach((p, j) => { p.visible = true; p.position.set([-.23, -.49][j], .755, [.0, .02][j]); p.rotation.y = [2.6, 0][j]; p.userData.cake.visible = j === 0; }); [fork, fork2].forEach((f, j) => { f.visible = true; f.userData.bite.visible = false; f.position.set([-.36, -.42][j], [.757, .773][j], [-.08, .1][j]); f.rotation.set(Math.PI / 2, 0, [0, .6][j]); }); at(V(-.42, 1.5, mix(1.0, .86, out(k))), V(-.36, .77, .03), 50, .05, t); }],
  [SQUINT, w('b5', 'Ja') + .02, t => { const a = t - SQUINT; door(t, 0, {lid: mix(.25, .34, sm(a / .2)), brow: -2, look: [mix(-.6, .25, sm((a - .3) / .12)), mix(-.25, .1, sm((a - .3) / .12))], smile: -1, calm: 1, yaw: mix(-.25, .06, sm((a - .28) / .16)), pitch: -.03}); at(V(-1.9, 1.54, mix(1.45, 1.55, sm(a / .5))), V(-1.76, 1.5, 2.3), 48, .04, t); }],
  [w('b5', 'Ja') + .02, w('b5', 'Her') - .02, t => { const e = Math.sin(c01((t - w('b5', 'Ja') - .05) / .6) * Math.PI); door(t, 0, {look: [mix(-.2, .45, e), .55 * e], lid: mix(.32, .22, e), brow: -.6, browUp: 1.2 * e, roll: .16 * e, pitch: .1 * e, smile: -1, curve: .4, mh: 1.5}); at(V(-1.95, 1.56, 1.0), V(-1.76, 1.48, 2.3), 50, .05, t); }],
  [w('b5', 'Her') - .02, EMPTY, t => { const k = out((t - w('b5', 'Her') - .06) / .2); door(t, k, {brow: -2, lid: .12, wide: .6, curve: .5, mh: 1.7, mw: 1.45, smile: k > .6 && mB(t) < .1 ? 1 : -1, grin: 2}); at(V(-2.62, 1.62, .1), V(-1.6, 1.2, 1.6), 56, .15 + 1.2 * Math.exp(-Math.abs(t - w('b5', 'damit') + .05) * 8), t); }],
  [EMPTY, HOODT, t => { const a = t - EMPTY; door(t, 2); bad.visible = false; at(V(-1.62, 1.54, mix(2.35, 2.75, sm(a / .8))), V(-1.47, 1.34, 1.1), 50, .03, t); }],
  // at the car
  [HOODT, HUSH, t => { const a = t - HOODT, r = sm((a - .43) / .3), j = Math.sin(t * 31) * .012 * r; outside(t); const q = {smile: 1, grin: 2.1, curve: -1.2, brow: -1.7 + .9 * Math.sin(t * 16), browUp: .6 + .6 * Math.sin(t * 16), lid: .12, wide: .7, roll: .07 * Math.sin(t * 12), pitch: -.17 + .04 * Math.sin(t * 24), look: [0, -.45], mouth: .35 + .35 * Math.max(0, Math.sin(t * 24)), mw: 1.5, mh: 1.3}; bag.visible = true; const by = mix(1.12, HOOD, sm(a / .25)); bag.position.copy(X(STAND[0] + j, by, STAND[1] - .5)); bag.rotation.set(0, 0, j * 4); const u = mix(.15, .19, r); place(bad, OX + STAND[0], STAND[1]); crook(t, {...q, hands: [lp(bad, X(STAND[0] - u, by + mix(.17, .3, r) + .02, STAND[1] - .42)), lp(bad, X(STAND[0] + u, by + mix(.17, .3, r) + .02, STAND[1] - .42))], hdir: [[.25, -.1, -1], [-.25, -.1, -1]], palm: [[1, 0, .2], [-1, 0, .2]], grip: [mix(.25, .9, r), mix(.25, .9, r)]}); at(X(mix(-1.2, -1.32, a), 1.72, -2.35 + .15 * a), X(-1.5, 1.3, -.4), 50, .1 + .5 * r, t); }],
  [HUSH, SLOW, t => {                                                                 // no money: cake and a note, seen with his eyes
    const a = t - HUSH, z = sm((t - NOTE + .1) / .7); outside(t); flakes.forEach(m => m.visible = false); place(bad, OX + STAND[0], STAND[1]); torn.visible = true; torn.position.copy(X(STAND[0], HOOD - .012, STAND[1] - .5)); torn.rotation.z = -.0; const u = mix(.19, .21, sm(a / .3)); crook(t, {pitch: -.4, hands: [-1, 1].map(s => lp(bad, X(STAND[0] + s * u, HOOD + .07, STAND[1] - .36))), hdir: [[.35, -.35, -1], [-.35, -.35, -1]], palm: [[.25, -1, .2], [-.25, -1, .2]], grip: [.25, .25]}); arms(false);
    at(X(STAND[0], mix(2.2, 1.86, z), mix(-.55, -.5, z)), X(STAND[0], HOOD, mix(-.76, -.675, z)), 46, .03 + .4 * Math.exp(-a * 9), t); }],
  [SLOW, COP, t => { const a = t - SLOW, k = sm((t - BLUE - .12) / .4); outside(t, {pol: 1}); police(t, {at: [-2.02, .75, 0], look: [.2, -.1]}); torn.visible = true; torn.position.copy(X(STAND[0], HOOD - .012, STAND[1] - .5)); crook(t, {at: [...STAND, 0], smile: -1, brow: 2, browUp: 1.3, wide: 1.5, pupil: mix(1, .5, sm(a / .4)), lid: 0, mouth: .32 * sm(a / .3), curve: .5, pitch: mix(-.18, 0, sm(a / .4)), yaw: 1.0 * k, look: [mix(0, -.7, sm((t - BLUE) / .15)), mix(-.4, 0, sm(a / .3))], hands: [[-.26, -.0, -.3], [.26, .0, -.3]], palm: [[0, -1, 0], [0, -1, 0]], hdir: [[.2, -.2, -1], [-.2, -.2, -1]], grip: [.2, .2]}); at(X(mix(-1.62, -1.66, a), 1.68, mix(-1.5, -1.38, a)), X(-1.7, 1.47, .3), 52, .04, t); }],
  [COP, CAUGHT, t => { const a = t - COP; outside(t, {pol: 1}); his.visible = false; police(t, {at: [-2.1, .55, 0], smile: .5, browUp: .5, hands: [[-.2, .03, -.13], [.27, -.04, -.05]], hdir: [[.6, -.5, -.4], null], palm: [[.3, 0, .9], null], grip: [.85, .4]}); hound(-2.62, .1, t, .25); at(X(-2.3, 1.2, mix(-2.6, -2.3, sm(a / 1.2))), X(-2.42, 1.06, 1), 53, .04, t); }],
  [CAUGHT, RUN, t => { const a = t - CAUGHT; outside(t, {pol: 1}); his.visible = false; light([OX - 1.5, 1.2, -.2], [2, 5, 7]); crook(t, {at: [-1.5, -.24, Math.PI], smile: -1, brow: 2, browUp: 1.3, wide: 1.6, pupil: .5, lid: 0, mouth: .55, curve: .8, quiver: .5, look: [0, .1], hands: [[-.27, .44, -.24], [.27, .44, -.24]], hdir: [[.02, 1, -.1], [-.02, 1, -.1]], palm: [[0, 0, -1], [0, 0, -1]], grip: [.08, .08]}); at(X(-1.52, 1.6, mix(.95, .75, sm(a / .6))), X(-1.5, 1.5, -.3), 50, .12, t); }],
  [RUN, BITE, t => flee(t)], [BITE, FALL, t => bite(t)], [FALL, FACE, t => fall(t)], [FACE, s0('e1') - .1, t => shoes(t)], [s0('e1') - .1, FLASH, t => revenge(t)],
  // what really happened during the call
  [FLASH, WINK, t => { const a = t - FLASH, k = sm((a - .45) / .55), c = sm((a - 1.0) / .3); lounge(t, {cry: .9, mouth: a < .5 ? .35 + .25 * Math.sin(t * 9) : 0, curve: 1, wide: .5, yaw: -.0}); eat(t, a - .6); at(V(mix(.42, 1.0, k), 1.13, mix(.42, .3, k)), V(mix(.41, 1.03, k), mix(1.08, 1.05, k), 1.5), 50, .04, t); }],
  [WINK, STEP, t => { const a = t - WINK; lounge(t, {cry: .5, smile: 1, curve: -1, grin: 1.7, brow: .3, browUp: 1.1, wide: 0, yaw: -.05, look: [0, 0], mouth: 0, lid: 0}); const u = oma.userData; { const k = Math.sin(c01((a - .3) / .5) * Math.PI); u.eyes[1].lid.rotation.x = mix(.6, -1.35, Math.min(1, k * 1.6)); u.eyes[1].iris.visible = k < .4; } eat(t, 9, true); at(V(.77, 1.2, mix(-.66, -.54, a)), V(.77, .98, 1.5), 55, .04, t); }],
  [STEP, BACK, t => { const a = t - STEP; outside(t); his.visible = false; light([OX + 1, 1.2, 2], [2.5, 5, -7]); place(oma, OX + 1.29, 2.15, 0, Y + .1); pose(oma, {stand: 1, mouth: mO(t), lid: Math.max(.2, blink(t, 0)), smile: 1, brow: -.8, browUp: .6, curve: -.5, mw: 1.2, mh: 1.25, pitch: .03, look: [.1, -.1], ...CLASP()}); place(finn, OX + .8, 2.25, 0, Y + .1); pose(finn, {stand: 1, smile: 1, grin: 1.7, curve: -1, brow: .2, browUp: .8, lid: blink(t, 1.3), look: [.1, -.1], hands: [[-.09, .18, -.24], [.11, .22, -.25]], hdir: [[.95, .1, -.1], [-.95, .1, -.1]], palm: [[0, 0, 1], [0, 0, 1]], grip: [.4, .4]}); at(X(1.05, 1.72, mix(.0, .15, a)), X(1.05, 1.56, 2.2), 51, .04, t); }],
  [BACK, CUFF, t => reunion(t)],
  [CUFF, PICK, t => arrest(t)],
  [PICK, SEEN, t => calling(t)],
  [SEEN, s0('p2') - .06, t => caught(t)],
  [s0('p2') - .06, w('p2', 'Soll') - .04, t => { caught(t); const a = t - s0('p2'); at(X(-1.98, 1.6, mix(-1.2, -1.12, a)), X(-1.96, 1.47, .1), 52, .03, t); }],
  [w('p2', 'Soll') - .04, END - .02, t => caught(t, 1)],
  [END - .02, 1e9, t => calling(t, 1)],
];
// ---- his list, seen with his eyes: two names are crossed out, he rings the third
function gloat(t) {      // she said the name! surprise, then the nastiest grin and a clenched fist
  const a = t - GLOAT, k = sm((a - .26) / .24), h = sm((a - .5) / .15), z = sm(a / 1.1), hop = Math.max(0, Math.sin((a - .5) * 21)) * h, fy = mix(.16, .44, k) - .06 * hop;
  inside(t, {wide: mix(1.5, .1, k), pupil: mix(.65, 1, k), brow: mix(.4, -2, k), browUp: mix(1.3, .25 + .6 * hop, k), lid: mix(0, .33, k), smile: 1, grin: 2.2, curve: mix(0, -1.35, k), mouth: mix(.3 * sm(a / .08), .8 + .15 * hop, k), mw: mix(.7, 1.9, k), mh: mix(1.2, .72, k), look: [mix(.35, .06, k), mix(.1, -.02, k)], pitch: mix(.05, -.1, k) + .035 * hop, yaw: mix(-.18, .02, k), roll: -.09 * k}, [[mix(-.2, -.14, k), fy, -.34], [.12, 1, -.05], [.45, 0, .9], 1]);
  car([mix(-.42, -.43, z), 1.2, mix(-.86, -.76, z)], [-.42, 1.12, .1], 51, .05 + .2 * hop, t, -.03 * k);
}
function victims(t) {
  const a = t - s0('b3'), k = sm((a - .4) / .5), aw = sm((a - .92) / .3), z = sm(a / 1.5); inside(t, {hands: [[-.27, .24, -.36], [.2, .4, -.4]]}, null, false); us.add(list, pen); list.visible = pen.visible = true; list.position.set(-.38, .74, -.42); list.rotation.set(.42, .0, 0, 'YXZ'); list.scale.setScalar(.66); list.userData.draw(k); us.updateMatrixWorld(true);
  const tip = us.worldToLocal(list.localToWorld(list.userData.tip(k))).add(V(.1, .03, .16).multiplyScalar(aw)), d = V(.5, .5, .72).normalize(); pen.position.copy(tip); pen.quaternion.setFromUnitVectors(V(0, 1, 0), d); const g = tip.clone().addScaledVector(d, .1), H = g.clone().add(V(.05, .015, .06)), e = us.worldToLocal(list.localToWorld(V(-.27, .03, .3))), q = {};
  const L = v => { const u = bad.worldToLocal(us.localToWorld(v.clone())); return [u.x, u.y, u.z]; }; bad.updateMatrixWorld(true); pose(bad, {stand: 0, hands: [L(e), L(H)], hdir: [[.35, -.1, -.95], [-.62, -.5, -.6]], palm: [[.5, -.85, .1], [-.7, -.3, .65]], grip: [.35, .75]}); arms(false); flakes.forEach(m => m.visible = false);
  car([-.38, mix(1.36, 1.31, z), mix(-.12, -.14, z)], [-.38, .735, mix(-.405, -.395, z)], 49, .04, t);
}
// ---- Erna's living room
function home(t, warm) { clear('room'); room.visible = false; flat.visible = chair.visible = low2.visible = tin2.visible = true; chair.position.set(FX, 0, .3); light([FX, .9, .2], warm ? [1.6, 4.2, -5] : [-3, 4, -4]); if (!warm) { hemi.color.setHex(0xe2e4f4); hemi.groundColor.setHex(0xc4b4b0); hemi.intensity = 1.5; sun.color.setHex(0xe4ecff); sun.intensity = 1.2; } flat.userData.lamp.material.opacity = warm ? .8 : .15; }
const CASH0 = tin2.userData.cash.children.map(q => [q.position.clone(), q.rotation.clone()]);
function cashAt(a) { tin2.userData.cash.children.forEach((q, i) => { const e = c01((a - i * .045) / .34), k = e * e, s = i % 2 ? 1 : -1; q.position.copy(CASH0[i][0]).add(V(s * (.5 + .08 * i) * k, 1.25 * k, -.42 * k)); q.rotation.set(CASH0[i][1].x - 3 * k, CASH0[i][1].y + s * 2 * k, CASH0[i][1].z + s * 3 * k); q.visible = e < 1; }); }
function robbed(t) {      // her savings, full; then the money is gone and only one coin is left
  const a = t - LISTEND, g = a - .5, s = sm(g / .22), k = sm((g - .3) / .4); home(t, false); low2.visible = false; tin2.userData.lid.visible = false; tin2.userData.cash.visible = true; cashAt(g); coin.visible = g > 0; place(erna, FX, .38, 0, SEAT); erna.updateMatrixWorld(true); tin2.scale.setScalar(.9);
  const P = V(0, mix(.1, .13, k), -.36); tin2.position.copy(erna.localToWorld(P.clone())); tin2.rotation.set(mix(-.12, -.52, k), 0, .025 * Math.sin(t * 13) * s); tin2.updateMatrixWorld(true); const h = s => lp(erna, tin2.localToWorld(V(s * .215, .09, .03)));
  pose(erna, {lid: g < 0 ? .12 : 0, wide: mix(.1, 1.2, s), pupil: mix(1.1, .8, s), mouth: s > .5 ? .3 + .14 * Math.sin(t * 11) : 0, smile: s > .5 ? -1 : 1, brow: mix(.6, 2, s), browUp: mix(.6, 1.3, s), cry: k, quiver: k, curve: mix(-1, 1, s), grin: 1.5, mw: 1.3, mh: 1.1, pitch: -.14, roll: .06 * Math.sin(t * 2), look: [0, -.4], hands: [h(-1), h(1)], hdir: [[.1, .1, -1], [-.1, .1, -1]], palm: [[1, 0, 0], [-1, 0, 0]], grip: [.2, .2]});
  at(V(FX + .1, 1.3, mix(-1.2, -1.1, sm(a / 1.6))), V(FX, .84, .3), 50, .03 + .2 * Math.exp(-Math.max(0, g) * 8) * (g > 0), t, -.01);
}
// she gets her money back
function reunion(t) {
  cashAt(0); const a = t - BACK, k = out((a + .05) / .4), sw = .03 * Math.sin(t * 2.6) * k, d = mix(.44, .178, k); home(t, true); tin2.userData.cash.visible = true; tin2.userData.cash.position.y = 0; coin.visible = false; low2.position.set(FX, 0, -.42); low2.scale.y = 1.95; tin2.scale.setScalar(.95); tin2.rotation.set(0, 0, 0); tin2.position.set(FX, .77, -.46); tin2.userData.lid.visible = false; chair.visible = false;
  place(oma, FX + d, .25, 1.12); place(erna, FX - d, .31, -1.12); const b = (p, x, y, z) => { p.updateMatrixWorld(true); return p.localToWorld(V(x, y, z)); };
  const A1 = b(erna, -.27, .18, .07), A0 = b(erna, .1, .2, .2), B0 = b(oma, .275, .33, .03), B1 = b(oma, -.1, .32, .2), sob = .012 * Math.sin(t * 14);
  oma.rotation.z = erna.rotation.z = 0; const f = {stand: 1, smile: 1, grin: 1.8, curve: -1, mw: 1.2, mh: 1.15};
  pose(oma, {...f, lid: .8, mouth: 0, brow: 1, browUp: 1, cry: .35, quiver: 0, yaw: -.55, roll: .1 * k, pitch: .02, hands: [lp(oma, A0), lp(oma, A1)], hdir: [ld(oma, [-1, .2, .1]), ld(oma, [-.95, .25, .25])], palm: [ld(oma, [0, 0, -1]), ld(oma, [.1, 0, 1])], grip: [.3, .3]});
  pose(erna, {...f, lid: .8, mouth: .45 + .2 * Math.sin(t * 9), brow: 1.7, browUp: 1.2, cry: .9, quiver: .4, yaw: .6, roll: -.1 * k, pitch: .03 + sob, hands: [lp(erna, B0), lp(erna, B1)], hdir: [ld(erna, [.95, .25, .2]), ld(erna, [1, .2, .1])], palm: [ld(erna, [-.1, 0, 1]), ld(erna, [0, 0, -1])], grip: [.3, .3]});
  oma.position.x += sw; erna.position.x += sw; at(V(FX, 1.4, mix(-1.85, -1.68, sm(a / 2))), V(FX, 1.31, .25), 52, .02, t);
}
// ---- he runs for it: along the pavement towards the door (+x), the dog behind him
const LZ = .32, HX = .2, OX2 = 1.68;
function seg(q, A, K, F) { W.aim(q.a, A, K, .078); W.aim(q.b, K, F, .06); q.k.position.copy(K); q.f.position.set(F.x, F.y - .01, F.z - .04); }
function legs(p, ph, a) { p.userData.legs.forEach(q => { const f = Math.sin(ph + (q.s > 0 ? 0 : Math.PI)), l = Math.max(0, Math.cos(ph + (q.s > 0 ? 0 : Math.PI))), A = V(q.s * .09, -.02, 0), K = V(q.s * .095, -.37, -.02 - .2 * f * a), F = V(q.s * .1, -.7 + .22 * l * a, -.26 * f * a + .14 * l * a); W.aim(q.a, A, K, .078); W.aim(q.b, K, F, .06); q.k.position.copy(K); q.f.position.set(F.x, F.y - .03, F.z - .05); }); }
const PANIC = {smile: -1, brow: 2, browUp: 1.3, wide: 1.6, pupil: .55, lid: 0, mouth: .75, curve: .6, mw: 1.3, mh: 1.4};
function flee(t) {
  const a = t - RUN, x = mix(-1.35, .15, a / .8), ph = a * 17, s = Math.sin(ph); outside(t, {pol: 1}); his.visible = false; place(bad, OX + x, LZ, -Math.PI / 2, Y + .06 + .03 * Math.abs(Math.cos(ph))); bad.userData.hood.visible = true; bad.userData.cowl.visible = false;
  pose(bad, {stand: 1, ...PANIC, lean: -.2, yaw: .12, look: [.2, 0], hands: [[-.27, .12 + .1 * s, -.16 - .2 * s], [.27, .12 - .1 * s, -.16 + .2 * s]], hdir: [[.1, .5, -1], [-.1, .5, -1]], grip: [.9, .9]}); legs(bad, ph, 1.5);
  police(t, {at: [-2.05, .5, -1.2], mouth: .5, brow: -1.4, hands: [[-.25, -.02, -.1], [.2, .34, -.42]], hdir: [null, [0, .2, -1]], palm: [null, [0, -1, 0]], grip: [.3, .1]}); hound(x - .95, LZ - .12, t, -Math.PI / 2); dog.position.y = .08 + .06 * Math.abs(Math.sin(a * 15)); dog.rotation.x = .16 * Math.sin(a * 15); at(X(x + 1.25, 1.3, -1.5), X(x - .22, 1.02, .4), 55, .5, t, .02);
}
function bite(t) {      // he pulls, the dog does not let go
  const a = t - BITE, j = .02 * Math.sin(t * 52), x = .15 + .16 * out(a / .25) + j; outside(t); his.visible = false; place(bad, OX + x, LZ, -Math.PI / 2, Y + .04); bad.userData.hood.visible = true; bad.userData.cowl.visible = false; pose(bad, {stand: 1, ...PANIC, lean: -.3, hands: [[-.36, .3, -.2], [.36, .34, -.2]], grip: [.1, .1]});
  bad.updateMatrixWorld(true); const w0 = (px, py, pz) => bad.worldToLocal(X(px, py, pz)); bad.userData.legs.forEach(q => q.s < 0 ? seg(q, V(q.s * .09, -.02, 0), w0(x - .14, .5, LZ - .1), w0(x - .46, .28, LZ - .1)) : seg(q, V(q.s * .09, -.02, 0), w0(x + .2, .5, LZ + .1), w0(x + .12, .12, LZ + .1)));
  hound(x - .78, LZ - .1, t, -Math.PI / 2 + .1 * Math.sin(t * 30)); dog.position.y = .06; dog.userData.head.rotation.set(.1, .25 * Math.sin(t * 34), .1 * Math.sin(t * 34)); at(X(x - .75, .55, -1.3), X(x - .5, .42, .4), 52, .25, t, .02);
}
function lying(t, phi, y, o, k = 1) {      // flat on his belly, head towards +x; feet stay on the ground
  place(bad, OX + HX, LZ, -Math.PI / 2, y); pose(bad, {stand: 1, ...o, lean: phi}); bad.updateMatrixWorld(true); bad.userData.legs.forEach(q => { const z = LZ + q.s * .1, w0 = (px, py) => bad.worldToLocal(X(px, py, z)); seg(q, V(q.s * .09, -.02, 0), w0(HX - .36, mix(.4, .15, k)), w0(HX - .7, mix(.7, .16, k))); }); bad.userData.hood.visible = false; bad.userData.cowl.visible = true;
}
function burst(a) { puffs.forEach((m, i) => { const r = (i * .618) % 1, q = (i * .371) % 1, A = i * 2.4, v = 1.6 + 2 * r, y = .15 + (2.0 + 2.2 * q) * a - 4.6 * a * a; m.visible = a > 0 && y > 0; m.position.copy(X(HX + .72 + Math.cos(A) * v * a * .5, y, LZ + Math.sin(A) * v * a * .5)); m.scale.setScalar((.6 + r) * (1 - .8 * a) * .085); }); }
function fall(t) {
  const a = t - FALL, k = c01(a / .26), h = k * k; outside(t); his.visible = false; mound.visible = true; mound.position.copy(X(HX + .74, .05, LZ)); lying(t, mix(-.35, -1.52, h), mix(Y, .23, h), {...PANIC, mouth: .9, hands: [[-.3, mix(.4, .75, h), -.22], [.3, mix(.4, .75, h), -.22]], hdir: [[0, 1, -.4], [0, 1, -.4]], palm: [[0, 0, -1], [0, 0, -1]], grip: [.05, .05]}, h); bad.userData.hood.visible = true; bad.userData.cowl.visible = false; burst(a - .24);
  hound(HX - 1.05, LZ - .1, t, -Math.PI / 2); at(X(.62, .95, -2.35), X(.55, mix(.8, .5, sm(a / .3)), .3), 52, a > .24 ? .9 * Math.exp(-(a - .24) * 7) : .1, t, .02);
}
function down(t, o = {}) { mound.visible = bits.visible = true; mound.position.copy(X(HX + .74, .03, LZ)); mound.scale.set(.9, .7, 1.1); lying(t, -1.2, .24, o); }
function granny(t, o = {}, lean = 0) { place(oma, OX + OX2, LZ + .06, Math.PI / 2, Y + .06); pose(oma, {stand: 1, mouth: mO(t), lid: blink(t, 0), lean, ...o}); }
function shoes(t) {      // he lifts his face out of the snow: two brown shoes
  const a = t - FACE, k = sm((a - .08) / .4), u = sm((a - .5) / .25); outside(t); his.visible = false; granny(t, {hands: [[-.235, -.06, -.08], [.235, -.06, -.08]]});
  down(t, {smile: -1, brow: 2, browUp: 1.3 * k, wide: 1.4 * k, pupil: mix(1, .6, u), lid: mix(1, 0, sm((a - .3) / .15)), mouth: .25 * u, curve: .6, pitch: mix(.35, 1.0, k) + .22 * u, look: [0, mix(0, .5, u)], hands: [[-.34, .62, -.2], [.34, .62, -.2]], hdir: [[.2, 1, -.1], [-.2, 1, -.1]], palm: [[0, 0, -1], [0, 0, -1]], grip: [.15, .15]});
  at(X(2.5, .36, mix(-.42, -.36, a)), X(1.05, .4, .4), 45, .02, t);
}
function revenge(t) {      // from down there Oma is very tall
  const a = t - s0('e1'), k = sm((a + .1) / 1.6); outside(t); his.visible = false; granny(t, {smile: -1, calm: 1, curve: .7, brow: -1.9, browUp: 0, lid: .27, look: [0, -.45], pitch: -.24, mw: .85, mh: .75, hands: [[-.27, .02, .0], [.27, .02, .0]], hdir: [[.7, -.6, -.1], [-.7, -.6, -.1]], palm: [[.5, 0, .8], [-.5, 0, .8]], grip: [.4, .4]}, -.2);
  light([OX + OX2, 1.3, LZ], [-3, 2.4, -3]); at(X(mix(.66, .8, k), mix(.78, .9, k), .31), X(1.52, 1.52, .38), 45, .02, t, .015);
}
function hide(t, k) {                                                                 // bag behind her back, innocent smile
  clear('room'); room.userData.lights.forEach((l, j) => l.material.opacity = .6 + .4 * Math.sin(t * 3 + j * 2)); tab.visible = tin.visible = true; tab.position.set(-1.0, 0, 1.55); tin.scale.setScalar(.95); tin.position.set(-1.0, .752, 1.45); place(oma, 0, 1.1); const f = [mix(0, 0, k), mix(.1, -.0, k), mix(-.33, .2, k)], sw = mix(0, .16, Math.sin(k * Math.PI)); const g = k < .5 ? k * 2 : 1;
  pose(oma, {stand: 1, mouth: mO(t), lid: blink(t, 0), smile: 1, curve: -.5, grin: 1.7, brow: 2, browUp: 1.3, wide: 1.2, pupil: .75, mw: 1.1, mh: 1.1, yaw: mix(.5, .15 + .06 * Math.sin(t * 9), k), look: [mix(-.6, -.35 + .5 * (Math.sin(t * 7) > .4), k), .1], hands: [[mix(-.155, -.23, k) - sw, mix(.16, .02, k), mix(-.3, .14, k)], [mix(.155, .23, k) + sw, mix(.16, .02, k), mix(-.3, .14, k)]], hdir: [k < .5 ? [.15, -.05, -1] : [.75, -.5, .4], k < .5 ? [-.15, -.05, -1] : [-.75, -.5, .4]], palm: [[1, 0, .1], [-1, 0, .1]], grip: [.25, .25]});
  bag.visible = true; oma.updateMatrixWorld(true); bag.position.copy(oma.localToWorld(V(k < .5 ? -sw * 1.6 : -sw * 1.6, f[1] - .1, mix(-.36, .27, k)))); bag.rotation.y = 0;
}
// at the front door: k 0 she holds the bag, 1 he has torn it out of her hands, 2 = he is gone
function door(t, k = 0, bo = {}) {
  clear('room'); back.visible = true; sun.castShadow = !(k === 2 || (t >= s0('g4') - .05 && t < PLATE)); snow(t, -1.75, 1.5, 3.5, 40, 2.4, 3, 1); room.userData.door.rotation.y = -1.95; if (k === 2 || t < PLATE) light([-1.6, 1.2, 1.6], [1.0, 4, t >= s0('g4') - .05 || k === 2 ? 6 : -6]);
  place(oma, -1.42, 1.1, Math.PI + .3); const g = Math.min(1, k), hb = [[-.155, .2, -.27], [.155, .2, -.27]], he = [[-.13, .26, -.38], [.13, .26, -.38]], H = hb.map((h, i) => h.map((v, j) => mix(v, he[i][j], g)));
  pose(oma, {stand: 1, mouth: mO(t), lid: blink(t, 0), smile: -1, brow: 2, browUp: 1.2, curve: .8, cry: .45, wide: k ? 1.1 : .5, mw: 1.15, mh: 1.25, look: [0, .1], pitch: .03, hands: H, hdir: g > .3 ? [[.2, .35, -1], [-.2, .35, -1]] : [[.15, -.05, -1], [-.15, -.05, -1]], palm: g > .3 ? [[.5, 1, 0], [-.5, 1, 0]] : [[1, 0, .1], [-1, 0, .1]], grip: [.25, .25]});
  bag.visible = k < 2; oma.updateMatrixWorld(true); const A = oma.localToWorld(V(0, .07, -.34)), r = sm((t - w('b5', 'Her') + .22) / .24); place(bad, -1.75, t >= w('b5', 'Her') - .02 ? 1.95 : 2.32); bad.updateMatrixWorld(true); const B = bad.localToWorld(V(.06, .1, -.34)), P = A.clone().lerp(B, g); bag.position.copy(P); bag.rotation.y = mix(.3, 0, g);
  const o = {stand: 1, mouth: mB(t), lid: .3, smile: k ? .9 : .3, brow: -1.7, browUp: .1, curve: -.2, mw: 1.25, mh: 1.35, look: [mix(-.2, 0, g), mix(.0, -.3, r)], pitch: -.06 * r, yaw: mix(-.05, .1, g), ...bo}, G = [-1, 1].map(s => lp(bad, P.clone().add(V(s * .16, .17, .06)))), I = [[-.25, -.03, -.06], [.25, -.03, -.06]];
  bad.userData.hood.visible = true; bad.userData.cowl.visible = false; pose(bad, {...o, hands: G.map((h, i) => h.map((v, j) => mix(I[i][j], v, r))), hdir: r > .3 ? [[.2, -.05, -1], [-.2, -.05, -1]] : [null, null], palm: r > .3 ? [[1, 0, .1], [-1, 0, .1]] : [null, null], grip: [.35, .35]}); bad.visible = k < 2;
}
// Finn has been sitting there all the time
function eat(t, a, call = false) {
  place(finn, ...FIN, 0, SEAT); plates[1].visible = false; const pl = plates[0], ch = Math.sin(t * 13), up = call ? 0 : sm(a / .3); finn.visible = true;
  const o = {lid: blink(t, 1.3), smile: 1, grin: 1.7, curve: -1, browUp: 1.2, brow: .5, mouth: call ? 0 : up < .9 ? .55 * up : .14 + .12 * Math.max(0, ch), look: call ? [-.1, -.35] : [mix(0, .1, up), 0], yaw: call ? .12 : 0, pitch: call ? -.1 : 0};
  pl.visible = true; if (call) {      // he shows the telephone with the 110
    pl.position.set(1.05, .393, .4); set(o, 1, [.16, .3, -.32], [-.35, .9, -.15], [-.5, 0, .85], .6); set(o, 0, [-.02, .33, -.42], [.55, .8, .1], [.4, 0, -.9], 'point'); set(o, 0, [-.12, .05, -.33], [.5, -.3, -.85], [0, -1, .2], .25); pose(finn, o); finn.add(fin); fin.visible = true; fin.scale.setScalar(2); fin.position.set(.12, .45, -.4); fin.rotation.set(-.12, -Math.PI / 2, 0, 'YXZ'); return; }
  const fy = mix(.36, .575, up * (1 - .35 * sm((a - .45) / .3))), H = [-.13, fy - .06, mix(-.33, -.31, up)]; set(o, 0, H, [.55, .55, -.35], [.2, .1, .95], .8); set(o, 1, [.13, .16, -.34], [-.75, .0, -.6], [0, 1, 0], .3); pose(finn, o); finn.add(pl); pl.position.set(.045, .185, -.4); pl.rotation.set(0, .5, 0); finn.add(fork); fork.visible = true; const f = finn.userData.arms[0].hand; finn.updateWorldMatrix(true, true); const g = finn.worldToLocal(f.localToWorld(V(0, -.085, .03))); fork.position.copy(g); const to = V(.0, .615, -.2).sub(g).normalize(); fork.quaternion.setFromUnitVectors(V(0, 1, 0), to); fork.position.addScaledVector(to, -.03); fork.userData.bite.visible = a < .32;
}
function outpol(t) { const b = Math.sin(t * 19) > 0; pol.visible = true; pol.position.copy(X(-3.15, 0, 2)); pol.userData.blue.forEach((l, i) => l.visible = (i === 0) === b); }
// handcuffed; his telephone rings and the policeman holds it up. sad 0 defiant .. 1 weeps, this time for real; down = looks at the ground
const copParts = cop.children.map(m => [m, m.visible]), copArms = all => { const A = new Set(cop.userData.arms.flatMap(a => [a.up, a.lo, a.sh, a.el, a.hand])); copParts.forEach(([m, v]) => { m.visible = A.has(m) || (all && v); }); };
function arrestPose(t, sad = 0, down = 0, gr = .5) {
  place(bad, OX - 1.5, .1, 0); const r = t > RING, tw = Math.max(0, Math.sin(t * 9)); bad.userData.hood.visible = false; bad.userData.cowl.visible = true;
  const o = {stand: 1, mouth: t > s1('p2') + .12 ? (.1 + .1 * tw) * sad : 0, smile: -1, lid: mix(r ? .12 : .36, mix(.12, .5, down), sad), brow: mix(r ? -.4 : -1.7, 2, sad), browUp: mix(r ? .8 : 0, 1.3, sad), wide: mix(r ? .3 : 0, .9 * (1 - down), sad), pupil: mix(1, .85, sad), cry: sad, quiver: sad, curve: mix(.3, 1, sad), mw: 1.1, mh: 1.0, look: [mix(r ? -.45 : .5, mix(-.4, 0, down), sad), mix(r ? -.1 : .1, mix(.0, -.6, down), sad)], pitch: mix(.04, -.26, down), yaw: mix(r ? .2 : -.3, mix(.2, .0, down), sad), roll: mix(r ? 0 : .06, .05 * down, sad), ...BOUND()}; pose(bad, o); shackle();
  place(cop, OX - 2.08, .16, -.18); const c = {stand: 1, mouth: mC(t), lid: t > CUFF ? 0 : blink(t, 2.2), smile: -1, calm: 1, brow: -.6, browUp: .3, yaw: .3, look: [r && t < PICK ? -.2 : -.45, 0], mw: 1.1, mh: 1.15, hands: [[-.25, -.02, -.08], [.24, .1, -.1]], grip: [.3, .6]}, p = bad.localToWorld(V(-.2, .2, .02)); set(c, 1, lp(cop, p), ld(cop, [.8, .1, -.5]), ld(cop, [.5, 0, -.8]), .5);
  if (r) { const q = sm((t - RING - .28) / .3), P = bad.localToWorld(V(mix(-.15, -.27, q), mix(.0, .36, q), mix(-.2, -.4, q))); mob.visible = t > RING + .24; mob.userData.sc.material = Q.granny; mob.position.copy(P); mob.position.x += .003 * Math.sin(t * 90) * (t < SEEN || t > END - .02 ? 1 : 0); mob.rotation.set(0, Math.PI / 2 - .35, 0); set(c, 1, lp(cop, P.clone().add(V(-.03, -.075, -.02))), ld(cop, [.35, .9, .1]), ld(cop, [.3, 0, .95]), gr); } pose(cop, c);
}
function arrest(t) { outside(t, {pol: 1}); his.visible = false; arrestPose(t); const a = t - CUFF, q = sm((t - RING + .05) / .3); hound(-1.0, -.25, t, .2); at(X(-1.72, mix(1.35, 1.5, q), mix(-1.65, -1.75, q)), X(-1.74, mix(1.05, 1.26, q), .1), 52, .05 + .5 * Math.exp(-a * 9), t); }
function calling(t, last = 0) {      // seen with his eyes: his own grandmother
  const a = t - (last ? END : PICK), z = sm(a / (last ? 2.6 : 1.1)); outside(t, {pol: 1}); his.visible = false; flakes.forEach(m => m.visible = false); arrestPose(t, 0, 0, .06); bad.visible = false; copArms(false); mob.position.y += .062; mob.position.z += .03; const P = mob.position.clone(), n = V(-1, 0, 0).applyQuaternion(mob.quaternion); at(P.clone().addScaledVector(n, last ? mix(.4, .375, z) : mix(.36, .29, z)).add(V(0, last ? .021 : .015, 0)), P.clone().add(V(0, last ? .008 : -.006, 0)), 42, .03, t, .02);
}
function caught(t, close = 0) {      // now the tears are real
  outside(t, {pol: 1}); his.visible = false; const k = sm((t - SEEN - .15) / .7), d = sm((t - s1('p2') - .05) / .4), a = t - (close ? w('p2', 'Soll') : SEEN); arrestPose(t, k, d); if (close) at(X(-1.58, 1.55, mix(-.98, -.84, sm(a / 1.8))), X(-1.56, 1.46, .1), 48, .02, t); else at(X(-1.52, 1.57, mix(-.9, -.78, sm(a / .9))), X(-1.52, 1.5, .1), 47, .03, t);
}
function half(x0, y0, h) { R.setScissorTest(true); R.setViewport(0, y0, 1080, h); R.setScissor(0, y0, 1080, h); cam.aspect = 1080 / h; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); R.render(S, cam); }
function arms(all) { const u = bad.userData, A = new Set(u.arms.flatMap(a => [a.up, a.lo, a.sh, a.el, a.hand])); bad.children.forEach(m => { if (A.has(m) || m === u.vest || m === u.cowl || m === mob || m === cuff) return; m.visible = all; }); }      // only his arms, for the view through his eyes
function split(t) {      // upper half Oma, lower half the crook
  const z = .05 * sm(t / 1.3), cry = c01(t / .4); lounge(t, {mouth: .25 + .1 * Math.sin(t * 7), wide: 1.45, pupil: .65, lid: 0, look: [.15, 0], cry: .28, curve: .9}); at(V(.42, 1.12, .28 + z), V(.42, 1.045, 1.5), 42, .06, t); half(0, 960, 960);
  inside(t, {...SOB(t), look: [.25, .05]}); car([-.2, 1.19, -.84 + z], [-.36, 1.1, .1], 42, .1, t); half(0, 0, 960); R.setScissorTest(false); R.setViewport(0, 0, 1080, 1920); cam.aspect = 1080 / 1920; return true;
}
window.SHOTS = SHOTS.map(s => s.slice(0, 2)); window.MARKS = {BACK, SEEN, GLOAT, CUT, LAUGH, TIN, WHO, HOUR, BELL, OPEN, EMPTY, HOODT, HUSH, NOTE, SLOW, BLUE, COP, CAUGHT, FLASH, WINK, STEP, CUFF, RING, PICK, END, LISTEND, PLATE, SQUINT, RUN, BITE, FALL, FACE};
window.frame = t => {
  W.clock.t = t; arms(true); copArms(true); const r = (SHOTS.find(q => t < q[1]) || SHOTS.at(-1))[2](t); if (r !== true) { flakes.forEach(m => { if (m.position.distanceTo(cam.position) < 1.25) m.visible = false; }); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); R.render(S, cam); }
  const vis = all.filter(p => p.visible), cross = vis.map(p => { p.updateMatrixWorld(true); const [l, q] = p.userData.arms.map(a => p.worldToLocal(a.hand.getWorldPosition(V())).x); return [p.userData.name, +(l - q).toFixed(3)]; }).filter(q => q[1] > -.005);
  const low = vis.filter(p => p.parent === S).map(p => [p.userData.name, +Math.min(...p.userData.legs.flatMap(q => [q.k.getWorldPosition(V()).y - .05, q.f.getWorldPosition(V()).y - .02])).toFixed(3)]).filter(q => q[1] < 0);
  return {...(cross.length && {cross}), ...(low.length && {low})};
};
window.READY = true;
