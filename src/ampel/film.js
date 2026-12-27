// Shots of episode 6 "Rot. Und hinter dir Blaulicht!": frame(t) poses the world for a time and renders it. Everybody looks towards -z; Opa drives, he sits on the -x side.
import * as W from './world.js';
import * as X from './extra.js';
import * as C from './city.js';
import {pose, make, zuschauer} from './figuren.js';      // the fixed cast: src/serie/figuren.js
const {T, M, ball, box, cyl, rod, glow, label} = W, V = (...a) => new T.Vector3(...a), D = window.DATA, N = {ink: false};
const c01 = x => Math.max(0, Math.min(1, x)), mix = (a, b, k) => a + (b - a) * k, sm = x => { x = c01(x); return x * x * (3 - 2 * x); }, out = x => 1 - Math.pow(1 - c01(x), 3);
const s0 = k => D.off[k], s1 = k => D.off[k] + D.dur[k], w = (k, p, n = 0) => D.off[k] + D.words[k].filter(x => x.text.startsWith(p))[n].start - .05;
const R = new T.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}); R.setSize(1080, 1920, false); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; document.body.append(R.domElement);
const S = new T.Scene(), FOG = new T.Fog(0x7d6a92, 40, 210); S.fog = FOG; const cam = new T.PerspectiveCamera(50, 1080 / 1920, .05, 1500);
const hemi = new T.HemisphereLight(0xc4c4ff, 0xe8b8a8, 1.55), sun = new T.DirectionalLight(0xffdcb4, 2.3); S.add(hemi, sun, sun.target); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0006; sun.shadow.normalBias = .03; sun.shadow.radius = 2;
const town = C.city(), sky = W.sky(), wet = C.wet(); S.add(town, sky, wet);
// Opa's blue car: see-through glass outside, cabin inside
const BLUE = 0x2f73c4, us = new T.Group(), ext = W.car(BLUE, 0, 'OPA 1'), cab = W.cabin(BLUE, 0x7d8aa6); us.add(ext, cab); S.add(us);
ext.traverse(m => { if (m.isMesh && m.material.color?.getHex() === 0x2b3d5c) { m.material = new T.MeshBasicMaterial({color: 0x24324c, transparent: true, opacity: .32, depthWrite: false}); m.castShadow = false; } }); cab.userData.panel.forEach(p => p.visible = false); cab.userData.charm.visible = false; cab.children.filter(m => m.isMesh && Math.abs(m.position.x) < .01 && m.position.z < -.33 && m.position.z > -.39 && m.position.y > 1.36 && m.position.y < 1.48).forEach(m => cab.remove(m));      // its small mirror, we have a bigger one
box(cab, 0x15161d, 0, .42, .66, 1.62, .9, .05, .01, N); box(cab, 0x15161d, 0, .06, .1, 1.62, .04, 1.3, .01, N);
ext.userData.lamps.forEach(l => l.scale.setScalar(1)); const brake = [-1, 1].map(s => glow(ext, 0xff2010, s * .68, .8, 2.3, 1.2, .9)), ind = [glow(ext, 0xff9a18, .78, .72, -2.2, 1.3, 1), glow(ext, 0xff9a18, .78, .8, 2.25, 1.3, 1)];
const [oma, opa, medic, driver] = ['oma', 'opa', 'sanitaeter', 'fahrer'].map(make), rider = zuschauer(5), velo = C.bike(), all = [oma, opa, medic, driver, rider]; S.add(oma, opa, medic, driver, velo); velo.add(rider);
const amb = X.ambulance(); S.add(amb); const bluePt = new T.PointLight(0x3f86ff, 0, 26, 1.2); S.add(bluePt);
// other cars: beside us and behind, all of them wait
const COL = [0xf2b81c, 0xe8edf5, 0x35a66a, 0xe8682c, 0x8a5cc8, 0xd9b48a, 0xb0323c], wait = [], other = []; [[-3.4, 0, 1], [3.4, .1, 2], [-3.4, 6.2, 0], [3.4, 6.4, 1], [-3.4, 12.2, 2], [3.4, 12.6, 0], [0, 15.5, 1], [0, 21.5, 2]].forEach(([x, z, k], i) => { const g = W.car(COL[(i * 3) % 7], k); g.position.set(x, 0, z); g.userData.lamps.forEach(l => l.scale.setScalar(.9)); S.add(g); wait.push(g); });
// the opposite side: car after car comes towards us, in the middle of them a lorry. [lane x, second at which it passes us, kind]
const LORRY = w('g2', 'ENTG') + .85; for (const [x, p, k] of [[-7.1, .3, 0], [-10.3, 1.0, 2], [-7.1, 1.9, 1], [-10.3, 2.6, 0], [-7.1, 3.3, 2], [-10.3, 4.0, 1], [-7.1, 4.5, 0], [-7.1, 5.4, 1], [-10.3, 5.0, 2], [-10.3, 6.2, 0], [-7.1, 6.5, 2], [-10.3, 7.2, 1], [-7.1, LORRY, 9], [-10.3, LORRY + .9, 0], [-7.1, LORRY + 1.9, 1]]) { const g = k === 9 ? W.lorry(0xd8202a, 0xe9ebf0, 'FRISCHFISCH') : W.car(COL[(other.length * 5 + 2) % 7], k); g.rotation.y = Math.PI; S.add(g); other.push({g, x, p}); }
const drops = new Float32Array(900 * 3), seed = W.rnd(3), base = Array.from({length: 900}, () => [seed(), seed(), seed(), seed()]), dg = new T.BufferGeometry(); dg.setAttribute('position', new T.BufferAttribute(drops, 3)); const rain = new T.Points(dg, new T.PointsMaterial({map: label(32, 64, g => { const q = g.createLinearGradient(0, 0, 0, 64); q.addColorStop(0, 'rgba(255,255,255,0)'); q.addColorStop(1, 'rgba(235,242,255,1)'); g.fillStyle = q; g.fillRect(14.5, 0, 3, 64); }), color: 0xdfe8ff, size: .2, transparent: true, opacity: .5, depthWrite: false, fog: false})); rain.frustumCulled = false; S.add(rain);
const mod = (a, b) => ((a % b) + b) % b;
// headphones: once on his head, once on the road
function phones() { const g = new T.Group(), c = 0xffd21e; C0(g, new T.TorusGeometry(.205, .02, 10, 30, Math.PI), c, 0, .0, .015); C0(g, new T.TorusGeometry(.19, .012, 8, 30, Math.PI), 0x20222c, 0, .0, .015); for (const s of [-1, 1]) { cyl(g, c, s * .212, -.03, .015, .068, .04, {r: [0, 0, Math.PI / 2]}); cyl(g, 0x20222c, s * .188, -.03, .015, .06, .035, {r: [0, 0, Math.PI / 2]}); ball(g, M(0x4affc0, {flat: 1}), s * .235, -.03, -.03, .007, .007, .007, N); } return g; }
function C0(g, geo, c, x, y, z) { return W.mesh(g, geo, M(c), x, y, z); }
const hp = phones(), hpG = phones(); rider.userData.head.add(hp); S.add(hpG); hpG.position.set(C.HP[0], .245, C.HP[1]); hpG.rotation.set(-1.55, 2.75, 0, 'YXZ'); hpG.position.y = .075;
const kit = new T.Group(); S.add(kit); box(kit, 0xd8202a, 0, .12, 0, .42, .24, .28, .03); for (const [a, b] of [[.16, .05], [.05, .16]]) { box(kit, 0xffffff, 0, .12, -.142, a, b, .01, .003, N); box(kit, 0xffffff, 0, .12, .142, a, b, .01, .003, N); } W.mesh(kit, new T.TorusGeometry(.06, .013, 8, 20, Math.PI), M(0x16171d), 0, .24, 0);
const smoke = label(128, 128, g => { const q = g.createRadialGradient(64, 64, 4, 64, 64, 62); q.addColorStop(0, 'rgba(235,238,248,.8)'); q.addColorStop(1, 'rgba(235,238,248,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); }), puffs = Array.from({length: 16}, () => { const s = new T.Sprite(new T.SpriteMaterial({map: smoke, transparent: true, depthWrite: false})); S.add(s); return s; });

// ---- timing: the oncoming cars stop, the cyclist gets green, Opa floors it, slow motion, flash
const GREEN = s0('g3') - 1.0, START = GREEN + .3, GO = s1('g3') + .12, SLOW = s0('g4') - .12, BLITZ = s1('g4') - .02, F = .2, WHEEL = BLITZ + .5, PHONE = WHEEL + 1.75, WALK = PHONE + 1.65, KNEEL = s0('h4') - .55, HAND = s1('h4') + .1, RUN = s0('m1') - .75, RADIO = s1('f2') + .1, HEART = RADIO + 1.35, OPEN = s0('r1') - .95, PHOTO = s1('r1') + 1.55;
const wt = t => t < SLOW ? t : SLOW + F * (Math.min(t, BLITZ) - SLOW), WB = wt(BLITZ);      // time runs slowly from SLOW to BLITZ
const after = t => t > BLITZ + .1, ACC = 2 * 2.82 / (WB - GO) ** 2, car = t => after(t) ? {x: 0, z: -4.3, r: .05} : {x: 0, z: t < GO ? 0 : -.5 * ACC * (wt(t) - GO) ** 2, r: 0};
const BX0 = 7.35, BX1 = .1, BV = (BX0 - BX1) / (WB - START - .45), bikeX = t => { const a = wt(t) - START; return a < 0 ? BX0 : BX0 - BV * (a < .9 ? a * a / 1.8 : a - .45); };
const ambZ = t => after(t) ? 2.5 : 7.1;
const ENV = who => t => { const e = D.env[who]; return e[Math.min(e.length - 1, Math.max(0, Math.round(t * 30)))] || 0; }, mO = ENV('oma'), mP = ENV('opa'), mD = ENV('fahrer'), mM = ENV('medic'), mR = ENV('rad');
const blink = (t, p) => { const k = (t + p) % 3.1; return k < .14 ? Math.sin(k / .14 * Math.PI) : 0; };
const view = {};
function at(p, q, fov, sh = 0, t = 0, roll = 0) { cam.position.copy(p); cam.position.x += sh * Math.sin(t * 61) * .02; cam.position.y += sh * Math.sin(t * 73 + 1) * .02; cam.up.set(0, 1, 0); cam.fov = fov; cam.lookAt(q); cam.rotateZ(roll); cam.updateProjectionMatrix(); }
function look(parent, p, q, fov, roll = 0, sh = 0, t = 0) { parent.updateWorldMatrix(true, true); const m = parent.matrixWorld; at(V(...p).applyMatrix4(m), V(...q).applyMatrix4(m), fov, sh, t, roll); }
const ld = (p, v) => { p.updateMatrixWorld(true); const q = V(...v).applyQuaternion(p.getWorldQuaternion(new T.Quaternion()).invert()); return [q.x, q.y, q.z]; }, lp = (p, v) => { p.updateMatrixWorld(true); const q = p.worldToLocal(v.clone()); return [q.x, q.y, q.z]; };
const LX = -.1, LZ = -9.35, acc = new T.Group(); acc.position.set(LX, 0, LZ); acc.rotation.y = -Math.PI / 2; S.add(acc); const P = (x, y, z) => V(LX - z, y, LZ + x), Q = (p, x, y, z) => lp(p, P(x, y, z)), Dd = (p, x, y, z) => ld(p, [-z, y, x]);      // where he lies: own axes, head towards +z, Opa on +x
const seg = (q, A, K, F) => { W.aim(q.a, A, K, .078); W.aim(q.b, K, F, .06); q.k.position.copy(K); q.f.position.set(F.x, F.y, F.z - .04); }, kneel = p => p.userData.legs.forEach(q => { const A = V(q.s * .09, -.02, 0), K = V(q.s * .11, -.36, -.1), F = V(q.s * .11, -.38, .28); seg(q, A, K, F); q.f.position.set(F.x, F.y + .02, F.z + .05); });
function legs(p, ph, a) { p.userData.legs.forEach(q => { const f = Math.sin(ph + (q.s > 0 ? 0 : Math.PI)), l = Math.max(0, Math.cos(ph + (q.s > 0 ? 0 : Math.PI))); seg(q, V(q.s * .09, -.02, 0), V(q.s * .095, -.39, -.02 - .16 * f * a), V(q.s * .1, -.75 + .17 * l * a, -.22 * f * a + .1 * l * a)); }); }
const YS = .8; function put(p, x, z, tx, tz, y = YS) { S.add(p); p.visible = true; p.position.set(x, y, z); p.rotation.set(0, Math.atan2(x - tx, z - tz), 0, 'YXZ'); }
function world(t) {
  town.visible = sky.visible = wet.visible = us.visible = amb.visible = rain.visible = true; wet.material.uniforms.time.value = t * 2; wait.forEach(g => g.visible = true); other.forEach(({g, x, p}) => { const z = 13.5 * (t - p); g.visible = z > -75 && z < 45; g.position.set(x, 0, z); g.userData.wheels?.forEach(a => a.rotation.x = -t * 40); });
  C.greenBike(town.userData.bikeSig, t > GREEN && !after(t));
  const z = ambZ(t), b = Math.sin(t * 19) > 0, u = amb.userData; amb.position.set(-.12, 0, z); u.glass.visible = true; [u.hood, ...u.wipers, ...u.lamps, ...u.beams].forEach(q => q.visible = true);
  u.blue.forEach((l, i) => l.visible = (i === 0) === b); u.beams.forEach((q, i) => q.rotation.y = t * 9 * (i ? 1 : -1)); u.wash.forEach((m, i) => m.material.opacity = (i === 0) === b ? .75 : .1); u.low.forEach((l, i) => l.visible = (i === 1) === b); bluePt.position.set(b ? -1.3 : 1.3, 3.1, z - 2.4); bluePt.intensity = b ? 14 : 7; const fl = after(t) || Math.sin(t * 13) > .2; u.lamps.forEach(l => l.scale.setScalar(fl ? 2.1 : 1.3)); u.wipers.forEach(q => q.rotation.z = .1 + .55 * Math.sin(t * 4)); u.mic.visible = false;
  { const c = u.cv.getContext('2d'), two = t > s0('m1'); c.fillStyle = two && Math.sin(t * 14) > -.2 ? '#c3121e' : '#0c1730'; c.fillRect(0, 0, 640, 256); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#fff'; c.font = '900 84px Inter'; c.fillText(two ? 'ZWEITER WAGEN' : 'NOTFALL', 320, 78, 610); c.fillStyle = '#ffe14a'; c.font = '900 100px Inter'; c.fillText(two ? 'KOMMT' : 'AMPEL ROT!', 320, 184, 600); u.tex.needsUpdate = true; }
  // the driver: both hands on the wheel, twice he hits it
  driver.visible = !after(t); if (driver.visible) { amb.add(driver); const an0 = Math.sin(t * 2.6) * .06, hit = [w('f1', 'fahr'), w('f1', 'Mann')].reduce((m, x) => Math.max(m, t < x - .28 || t > x + .5 ? 0 : t < x ? sm((t - x + .28) / .18) * (1 - sm((t - x + .08) / .08)) : 0), 0), wh = q => { const an = an0 + (q > 0 ? .3 : Math.PI - .3), r = .17; return [Math.cos(an) * r, .4 + Math.sin(an) * r * .73 + .2 * hit, -.42 - Math.sin(an) * r * .68 + .06 * hit]; }; u.wheel.rotation.z = an0; driver.position.set(-.42, 1.18 + Math.sin(t * 15) * .004, -1.3); driver.rotation.set(0, 0, 0);
    pose(driver, {mouth: Math.min(1.25, mD(t) * 1.35), lid: blink(t, .7), smile: -1, brow: -2, curve: .6, mw: 1.25, mh: 1.4, wide: .4, pupil: .85, look: [0, -.2], pitch: -.05 * hit, hands: [wh(-1), wh(1)], grip: [1.1, 1.1]}); }
  // cyclist
  const bx = bikeX(t); velo.visible = rider.visible = true; if (!after(t)) { velo.add(rider); velo.position.set(bx, bx > 5.4 ? .12 : .12 * sm((bx - 5) / .4), -5.45); velo.rotation.set(0, Math.PI / 2, 0, 'YXZ'); hp.visible = true; hpG.visible = false; ride(t, bx); }
  else { velo.position.set(1.75, .13, -8.55); velo.rotation.set(0, 2.2, 1.36, 'YXZ'); hp.visible = false; hpG.visible = true; velo.userData.w[0].rotation.x = -26 * (1 - Math.exp(-(t - BLITZ) * .42)); velo.userData.w[1].rotation.x = 1; velo.userData.crank.rotation.x = .7; lie(t); }
  // our car
  const q = car(t), a = t > GO && !after(t); us.position.set(q.x, 0, q.z); us.rotation.set(a ? .028 * sm((t - GO) / .15) : 0, q.r, 0); ext.userData.wheels.forEach(o => o.rotation.x = a ? -(wt(t) - GO) * 60 : 0); brake.forEach(l => l.visible = !a); ind.forEach(l => l.visible = after(t) && Math.sin(t * 9.5) > 0);
  puffs.forEach((s, i) => { const l = (wt(t) - GO) - (i >> 1) * .07, v = a && l > 0; s.visible = v; if (v) { const e = i % 2 ? 1 : -1; s.position.set(e * (.85 + l * .5 + .1 * Math.sin(i * 5)), .25 + l * .7, 1.5 + (i >> 1) * -.05 + l * 1.6); s.scale.setScalar(.4 + l * 1.5); s.material.opacity = .42 * Math.exp(-l * 2); s.material.rotation = i; } });
  town.userData.cam.userData.lens.visible = town.userData.cam.userData.flash.visible = t > BLITZ && t < BLITZ + .13;
}
// on the bike: waiting with one foot on the kerb, then pedalling; o adds to his face
const rf = {};
function ride(t, bx) {
  const g = sm((t - START) / .35), ph = (BX0 - bx) / .34 * .42, u = velo.userData, ry = mix(.88, 1.0, g), rz = mix(-.02, .16, g), rx = mix(-.12, -.3, g); u.w.forEach(q => q.rotation.x = bx / .35); u.crank.rotation.x = -ph; rider.position.set(0, ry, rz); rider.rotation.set(rx, 0, 0); velo.rotation.z = -.07 * (1 - g); const loc = p => p.sub(rider.position).applyAxisAngle(V(1, 0, 0), -rx), nod = Math.sin(t * 2 * Math.PI * 1.9);
  pose(rider, {smile: 1, curve: -.5, browUp: .5, lid: Math.max(blink(t, 1), .14), pitch: -rx - .1 + .07 * nod * (1 - .5 * g), roll: .05 * Math.sin(t * Math.PI * 1.9), hands: [[-.23, 1.05, -.36], [.23, 1.05, -.36]].map(p => loc(V(...p)).toArray()), grip: [1.1, 1.1], ...rf}); rider.rotation.set(rx, 0, velo.rotation.z ? 0 : 0);
  rider.userData.legs.forEach(q => { const an = q.s > 0 ? 0 : Math.PI, up = V(0, Math.cos(ph + an), -Math.sin(ph + an)).multiplyScalar(.16), pd = V(q.s * .1, .32 + up.y + .07, .02 + up.z), gr = V(q.s * .27, .09, -.04), F = loc(q.s < 0 ? gr.lerp(pd, g) : pd), A = V(q.s * .09, -.02, 0), d = F.clone().sub(A), l = d.length(), L = .39, n = V(0, .2, -1); n.addScaledVector(d, -n.dot(d) / (l * l)).normalize(); const K = A.clone().add(F).multiplyScalar(.5).addScaledVector(n, Math.sqrt(Math.max(.0004, L * L - l * l / 4))); W.aim(q.a, A, K, .078); W.aim(q.b, K, F, .06); q.k.position.copy(K); q.f.position.set(F.x, F.y - .02, F.z - .05); });
}
// after the crash: on his back on the wet road. His right hand is held by Opa, the left one lies on the asphalt
const HOLD = [.36, .4, .16];
function lie(t) {
  acc.add(rider); rider.visible = true; const held = t >= KNEEL ? 1 : 0, o = sm((t - OPEN) / .45), br = Math.sin(t * 1.7) * .006, f = Math.max(0, Math.sin((t - HEART - .75) * 6.5)) * (t > HEART + .75 && t < HEART + 1.75), aw = t > OPEN ? 1 : 0, tl = sm((t - OPEN - .35) / .4), R0 = () => rider.rotation.set(1.52, 0, 0, 'YXZ'); rider.position.set(0, .19 + br, -.12); R0();
  pose(rider, {stand: 1, mouth: Math.min(.8, mR(t) * .8) * aw, mw: .95, mh: .9, lid: aw ? Math.max(mix(1, .3, o), blink(t, .8) * o) : 1, smile: -1, curve: 1.1, brow: mix(.4, 1.3, o), browUp: .6 * o, yaw: mix(.12, -.62, tl), roll: mix(.1, 0, tl), look: [.35 * tl, 0], hands: [[-.4, .0, .07], held ? Q(rider, HOLD[0] - .01, HOLD[1], HOLD[2] - .085) : [.42, .05, .07]], hdir: [[-.25, -1, 0], held ? Dd(rider, .05, -.02, 1) : [.3, -1, 0]], palm: [[0, 0, 1], held ? Dd(rider, .45, -1, 0) : [0, 0, 1]], grip: [mix(.28, .75, f), held ? mix(.3, .5, o) : .3]}); R0();
  rider.updateMatrixWorld(true); const l = (x, y, z) => rider.worldToLocal(P(x, y, z)); rider.userData.legs.forEach(q => q.s > 0 ? seg(q, V(.09, -.02, 0), l(.2, .32, -.43), l(.24, .1, -.72)) : seg(q, V(-.09, -.02, 0), l(-.13, .13, -.5), l(-.18, .1, -.88)));
}
// Opa on his knees beside him, holding his hand
function opaKneels(t, o = {}) {
  acc.add(opa); opa.visible = true; const tr = .006 * Math.sin(t * 41), R0 = () => opa.rotation.set(-.2, Math.PI / 2, 0, 'YXZ'); opa.position.set(.76, .43, .12); R0(); opa.updateMatrixWorld(true);
  pose(opa, {stand: 1, mouth: Math.min(1.1, mP(t) * 1.1), lid: Math.max(.12, blink(t, .9)), smile: -1, curve: 1, brow: 2, browUp: 1.2, cry: .9, quiver: 1, mw: 1.15, mh: 1.15, pitch: -.12, yaw: -.2, look: [-.15, -.45], ...o, hands: [Q(opa, HOLD[0] + .07, HOLD[1] - .055 + tr, HOLD[2] + .05), Q(opa, HOLD[0] + .06, HOLD[1] + .055 + tr, HOLD[2] - .02)], hdir: [Dd(opa, -.9, .1, .3), Dd(opa, -.95, .02, -.1)], palm: [Dd(opa, 0, 1, 0), Dd(opa, 0, -1, 0)], grip: [.4, .42]}); R0(); kneel(opa);
}
// Oma stands behind them, both hands before her mouth
function omaStands(t, o = {}) { put(oma, -1.35, -7.75, LX - .2, LZ); pose(oma, {stand: 1, lid: Math.max(.05, blink(t, 0)), smile: -1, curve: 1, brow: 2, browUp: 1.3, wide: .8, pupil: .85, cry: .9, quiver: 1, pitch: -.2, look: [0, -.35], hands: [[-.032, .465, -.235], [.03, .485, -.25]], hdir: [[.55, .83, .02], [-.55, .83, .02]], palm: [[0, 0, 1], [0, 0, 1]], grip: [.25, .25], ...o}); }
// ---- in the car. o.opa / o.oma add to the calm pose
const wheelAt = (st, q) => { const an = st + (q > 0 ? .25 : Math.PI - .25), r = .165; return [Math.cos(an) * r, .43 + Math.sin(an) * r * .91, -.445 - Math.sin(an) * r * -.41 + .02]; };
function crew(t, o = {}, inside = true) {
  ext.visible = !inside; cab.visible = inside; us.add(oma, opa); oma.visible = opa.visible = true; const st = Math.sin(t * 1.9) * .03, dy = inside ? 0 : -.05, g = t > GO ? .05 * sm((t - GO) / .15) : 0; cab.userData.rim.rotation.z = st; opa.position.set(-.38, .5 + dy, .05 + g); opa.rotation.set(0, 0, 0); oma.position.set(o.ox ?? .38, .5 + dy, .05 + g); oma.rotation.set(0, 0, 0);
  const h = [wheelAt(st, -1), wheelAt(st, 1)]; h.forEach(q => q[2] -= g);
  pose(opa, {mouth: Math.min(1.25, mP(t) * 1.15), lid: blink(t, .9), smile: -1, brow: .6, browUp: .6, mw: 1.2, mh: 1.3, hands: h, grip: [1.1, 1.1], ...o.opa, ...(o.opaHands?.(h) ?? {})});
  pose(oma, {mouth: Math.min(1.25, mO(t) * 1.15), lid: blink(t, 0), smile: -1, brow: 1, browUp: .8, mw: 1.2, mh: 1.3, hands: [[-.1, .12, -.33], [.12, .1, -.33]], grip: [.4, .4], ...o.oma});
}
const inside = (t, o) => { world(t); crew(t, o); view.light = [-4, 7, -6]; view.inside = us; }, outside = (t, o) => { world(t); crew(t, o, false); view.light = [-5, 9, -5]; }, scene = (t, o = {}) => { world(t); ext.visible = true; cab.visible = false; view.light = [-5, 9, -6]; if (o.opa !== 0) opaKneels(t, o.opa); if (o.oma !== 0) omaStands(t, o.oma); };
const face = (who, t, z = 0, sh = .05) => { const s = who === 'oma' ? 1 : -1; look(us, [s * .2, 1.21 - z * .01, -.76 + z * .22], [s * .41, 1.15 + z * .03, .1], 57 - z * 8, 0, sh, t); };
const duo = (t, z = 0, sh = .06, y = 1.26) => look(us, [0, 1.42, mix(-2.1, -1.72, z)], [0, y, .1], 60, 0, sh, t);
const SHOUT = {brow: 2, browUp: 1.2, wide: .9, pupil: .92, curve: .8, mw: 1.35, mh: 1.5, lid: 0};
// medic and driver come running from the ambulance
const mic = amb.userData.mic; function crewRuns(t, o = {}) {
  const k = c01((t - RUN) / .95), stop = 1 - sm((t - RUN - .8) / .2), a = t * 13; for (const [p, x0, z0, x1, z1, i] of [[medic, -1.75, 1.0, -1.75, -5.0, 0], [driver, -2.5, 1.7, -2.48, -4.7, 1]]) { put(p, mix(x0, x1, k), mix(z0, z1, k), mix(x0, x1, k) + .2, -14, YS + .03 * Math.abs(Math.sin(a + i)) * stop); const f = Math.sin(a + i * 2), L = [-.24, .08 + .1 * f * stop, -.14 - .16 * f * stop], Rr = [.24, .08 - .1 * f * stop, -.14 + .16 * f * stop];
    pose(p, {stand: 1, lid: blink(t, i), smile: -1, brow: -.6, browUp: .6, curve: .5, wide: .5, mouth: (i ? mD(t) : mM(t)) * 1.15, mw: 1.2, mh: 1.25, hands: [L, i ? Rr : [.27, -.1, -.05]], grip: [.9, 1], ...(i ? o.driver : o.medic)}); legs(p, a + i * 2, .9 * stop); }
  kit.visible = true; medic.updateMatrixWorld(true); kit.position.copy(medic.localToWorld(V(.29, -.46, -.05))); kit.rotation.y = medic.rotation.y + Math.PI / 2;
}
function light(t) {
  cam.near = .05; if (!view.inside) cam.near = .12; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); sky.position.set(cam.position.x, 0, cam.position.z); const b = Math.sin(t * 19) > 0, d = after(t) ? .8 : 1; hemi.color.setHex(b ? 0x94a8ff : 0xb0b2f4); hemi.groundColor.setHex(0x9a86a8); hemi.intensity = (1.35 + (b ? .2 : 0)) * d + (view.inside ? .2 : 0); sun.color.setHex(0xffcfa0); sun.intensity = 1.75 * d;
  const f = cam.getWorldDirection(V()), c = cam.position.clone().addScaledVector(f, view.inside ? 4 : 9); c.y = 0; sun.target.position.copy(c); sun.position.copy(c).addScaledVector(V(...view.light), 6); const q = sun.shadow.camera, e = view.inside ? 10 : view.near ? 7 : 22; q.left = -e; q.right = e; q.top = e; q.bottom = -e; q.near = 5; q.far = 140; q.updateProjectionMatrix();
}
function drizzle(t) {
  if (!rain.visible) return; const f = cam.getWorldDirection(V()), BX = 16, BY = 9, BZ = 22, A = cam.position.clone().addScaledVector(f, 10); us.updateWorldMatrix(true, true); const inv = us.matrixWorld.clone().invert(), p = V(), tt = wt(t) + (t > BLITZ ? t - BLITZ : 0); base.forEach((b, i) => { p.set(A.x + mod(b[0] * BX - A.x, BX) - BX / 2, A.y - BY / 2 + mod(b[1] * BY - tt * (6 + b[3] * 2) - A.y + 500, BY), A.z + mod(b[2] * BZ - A.z, BZ) - BZ / 2); const a = p.clone().applyMatrix4(inv); if (Math.abs(a.x) < 1.0 && Math.abs(a.z) < 2.6 && a.y < 1.8) p.y = -50; if (p.distanceTo(cam.position) < 1.2) p.y = -50; drops[i * 3] = p.x; drops[i * 3 + 1] = p.y; drops[i * 3 + 2] = p.z; }); dg.attributes.position.needsUpdate = true;
}
const reset = () => { Object.assign(view, {inside: null, near: null, light: [-5, 9, -5]}); for (const k in rf) delete rf[k]; [velo, hpG, kit, ...puffs, ...all].forEach(m => m.visible = false); flashPt.intensity = 0; S.add(mic); amb.add(mic); };
const flashPt = new T.PointLight(0xfff4ea, 0, 12, .6); S.add(flashPt);
const LEFT = k => h => ({hands: [h[0].map((v, i) => mix(v, [-.27, .6, -.3][i], k)), h[1]], hdir: [k > .5 ? [-1, .1, .1] : null, null], palm: [k > .5 ? [0, -1, 0] : null, null], grip: [k > .5 ? 'point' : 1.1, 1.1]}), AHEAD = k => h => ({hands: [h[0], h[1].map((v, i) => mix(v, [.2, .56, -.42][i], k))], hdir: [null, k > .5 ? [1, .28, -.35] : null], palm: [null, k > .5 ? [0, -1, 0] : null], grip: [1.1, k > .5 ? 'point' : 1.1]});
const PANIC = {hands: [[-.14, .42, -.42], [.2, .42, -.42]], hdir: [[.1, .8, -.6], [-.1, .8, -.6]], palm: [[0, -.5, -1], [0, -.5, -1]], grip: [.1, .1]};
const crash = (t, o = {}) => { inside(t, {opa: {...SHOUT, mouth: .9, wide: 1.6, pupil: .55, look: [0, -.1], yaw: 0, pitch: 0}, oma: {...SHOUT, mouth: Math.max(.75, mO(t) * 1.2), mw: 1.45, mh: 1.7, wide: 1.4, pupil: .6, look: [0, -.1], hands: [[-.2, .5, -.44], [.24, .52, -.42]], hdir: [[-.1, .9, -.4], [.1, .9, -.4]], palm: [[0, 0, -1], [0, 0, -1]], grip: [.05, .05]}, ...o}); };
const SHOTS = [
  // hook: her face, his face, the red light, both vehicles
  [0, s0('h1') - .06, t => { inside(t, {opa: {look: [.2, .3], wide: 1}, oma: {...SHOUT, mouth: Math.max(.8 * (1 - t / .35), Math.min(1.25, mO(t) * 1.15)), yaw: mix(.35, .1, out(t / .5)), look: [.45, .05], ...PANIC}}); duo(t, .1 + .7 * out(t / 1.2), .5, 1.36); }],
  [s0('h1') - .06, w('h1', 'ROT') - .02, t => { const k = out((t - w('h1', 'ROT')) / .2); inside(t, {opa: {...SHOUT, brow: 1.2, look: [.1, .3], pitch: .06, wide: 1}, oma: {look: [.5, 0]}}); face('opa', t, .15 + .45 * k, .4); }],
  [w('h1', 'ROT') - .02, s1('h1') + .2, t => { const k = out((t - w('h1', 'ROT')) / .5); outside(t); amb.visible = false; view.light = [-5, 9, 6]; at(V(-.75, mix(2.0, 2.2, k), mix(1.9, 1.3, k)), V(.0, mix(3.7, 4.1, k), -3.1), 62 - 6 * k, .5, t); }],
  [s1('h1') + .2, s0('h2') - .05, t => { const k = (t - s1('h1')) / .8; outside(t, {opa: {look: [0, .4], wide: 1.2}, oma: {look: [.4, 0], brow: 2}}); velo.visible = false; at(V(mix(-1.5, -1.2, k), .75, mix(-7.8, -7.1, k)), V(.05, 1.75, 0), 58, .3, t, .02); }],
  // his excuse
  [s0('h2') - .05, w('h2', 'GEG') - .05, t => { const k = sm((t - s0('h2')) / .28); inside(t, {opaHands: LEFT(k), opa: {...SHOUT, brow: -1.2, browUp: .8, curve: .3, wide: .5, yaw: .3 * k, look: [-.1, 0]}, oma: {yaw: .45, look: [.4, 0], brow: 2, browUp: 1.2, wide: .8, ...PANIC}}); look(us, [-.3, 1.4, -1.5], [-.5, 1.14, .1], 58, 0, .15, t); }],
  [w('h2', 'GEG') - .05, s1('h2') + .35, t => { const k = (t - w('h2', 'GEG')) / 1.4; outside(t); view.light = [-6, 9, 4]; at(V(mix(-2.9, -3.1, k), mix(5.6, 5.3, k), mix(17.6, 16.6, k)), V(-3.0, .6, -3), 54, .12, t); }],
  [s1('h2') + .35, s0('g2') - .05, t => { const k = (t - s1('h2')) / 1.2; outside(t); view.light = [-6, 9, -6]; at(V(mix(-5.4, -5.3, k), .8, mix(3.6, 2.8, k)), V(-7.6, 1.1, -14), 54, .3, t); }],
  [s0('g2') - .05, w('g2', 'ENTG') - .04, t => { inside(t, {opa: {look: [-.3, 0], brow: -1}, oma: {...SHOUT, yaw: .4, look: [.35, 0], roll: .05 * Math.sin(t * 9), ...PANIC}}); face('oma', t, .15, .25); }],
  [w('g2', 'ENTG') - .04, LORRY - .32, t => { inside(t, {opa: {yaw: .5, look: [-.35, 0], brow: -.8, wide: .3, lid: .1}, oma: {...SHOUT, yaw: .4, look: [.35, 0], hands: [[-.3, .5, -.42], [.2, .4, -.42]], hdir: [[-.9, .3, -.4], [-.1, .8, -.6]], palm: [[0, -1, 0], [0, -.5, -1]], grip: ['point', .1]}}); duo(t, .75, .3); }],
  [LORRY - .32, s0('f1') - .1, t => { const a = t - LORRY; outside(t); view.light = [-6, 9, -6]; at(V(-4.9, 1.25, 4.6), V(-6.9, 1.9, -6), 62, .2 + 1.6 * Math.exp(-(((a - .1) / .3) ** 2)), t); }],
  [s0('f1') - .1, s0('h3') - .08, t => { outside(t); us.visible = false; const u = amb.userData; u.glass.visible = false; [...u.beams, ...u.wipers].forEach(b => b.visible = false); bluePt.intensity *= .15; view.light = [-4, 7, -7]; const k = out((t - s0('f1')) / .5), h = Math.max(...[w('f1', 'fahr'), w('f1', 'Mann')].map(x => t > x ? Math.exp(-(t - x) * 12) : 0)); look(amb, [-.3, 1.98, mix(-3.2, -2.8, k)], [-.38, 1.72, -1.2], 40, .02, .3 + 2 * h, t); }],
  // the speed camera
  [s0('h3') - .08, w('h3', 'BLI') + .1, t => { const k = sm((t - s0('h3')) / .28); inside(t, {opaHands: AHEAD(k), opa: {...SHOUT, brow: 1.2, wide: 1.2, yaw: -.3 * k, look: [.4 * k, .1]}, oma: {yaw: -.2, look: [-.3, 0], brow: .5, wide: .5}}); duo(t, .7, .2); }],
  [w('h3', 'BLI') + .1, s1('h3') + .55, t => { const k = out((t - w('h3', 'BLI')) / .9); outside(t); velo.visible = false; at(V(mix(2.4, 4.8, k), mix(1.6, 2.1, k), mix(-1.2, -5.1, k)), V(6.0, 2.3, -7.3), 46, .3 * (1 - k) + .04, t); }],
  // the cyclist: headphones on, he hears nothing; his light turns green
  [s1('h3') + .55, GREEN - .12, t => { const k = sm((t - s1('h3') - .55) / 1.3); outside(t); view.light = [-6, 7, -4]; view.near = 1; at(V(mix(5.35, 5.5, k), 1.85, mix(-6.35, -6.2, k)), V(7.5, 1.68, -5.42), 40, .04, t); }],
  [GREEN - .12, s0('g3') - .06, t => { const k = sm((t - GREEN) / 1); outside(t); view.light = [6, 7, 4]; at(V(mix(9.3, 9.0, k), 2.2, -6.25), V(5.4, 1.75, -4.55), 50, .04, t); }],
  [s0('g3') - .06, w('g3', 'endl') + .05, t => { inside(t, {opa: {yaw: -.35, look: [.3, 0], brow: 1.4, wide: .8}, oma: {...SHOUT, yaw: .4, look: [.35, 0], mw: 1.45, mh: 1.7, brow: -1.4, ...PANIC, hands: [[-.17, .44 + .05 * Math.sin(t * 24), -.42], [.2, .44 + .05 * Math.sin(t * 24), -.42]]}}); face('oma', t, .25, .5); }],
  [w('g3', 'endl') + .05, GO + .06, t => { const k = sm((t - s1('g3') + .15) / .2); inside(t, {opa: {brow: mix(1.4, -2, k), browUp: 1 - k, lid: .18 * k, wide: .6 * (1 - k), look: [0, 0], curve: .6, pitch: -.06 * k}, oma: {...SHOUT, yaw: .35, look: [.3, 0]}}); face('opa', t, .3 + .5 * k, .25); }],
  // full throttle
  [GO + .06, SLOW, t => { outside(t, {opa: {look: [0, 0]}}); view.light = [-6, 8, 4]; velo.visible = true; const q = car(t).z; at(V(-1.75, .5, 4.2 + q * .55), V(.1, .75, -1.5 + q), 64, .9, t, -.03); }],
  [SLOW, mix(SLOW, BLITZ, .4), t => { const k = (t - SLOW) / (BLITZ - SLOW); Object.assign(rf, {yaw: mix(.2, 1.15, sm(k * 3.2)), look: [-.35, 0], wide: 1.5 * sm(k * 4 - .3), pupil: .6, lid: 0, mouth: .7 * sm(k * 4 - .5), smile: -1, curve: 1, brow: 1.9, browUp: 1.2, mw: 1.1, mh: 1.3}); outside(t); view.light = [-3, 6, 9]; view.near = 1; const x = bikeX(t); flashPt.position.set(x - .4, 1.1, -3.6); flashPt.intensity = 2.6 * sm(k * 2.5); at(V(x - .95, 1.72, -4.2 + .1 * k), V(x + .1, 1.62, -5.45), 47, .12, t, .03); }],
  [mix(SLOW, BLITZ, .4), mix(SLOW, BLITZ, .74), t => { const k = (t - SLOW) / (BLITZ - SLOW); crash(t); duo(t, .6 + .6 * k, .5, 1.2); }],
  [mix(SLOW, BLITZ, .74), BLITZ + .1, t => { Object.assign(rf, {yaw: 1.15, look: [-.35, 0], wide: 1.5, pupil: .6, lid: 0, mouth: .7, curve: 1, smile: -1, brow: 1.9, browUp: 1.2}); outside(t, {}); view.light = [-5, 9, -4]; const k = c01((t - mix(SLOW, BLITZ, .74)) / .3); at(V(-3.5, 1.0, mix(-7.6, -7.3, k)), V(-.1, .95, -4.7), 50, .25, t, -.04); }],
  // silence: the wheel still turns, the music still plays
  [BLITZ + .1, PHONE, t => { const k = sm((t - BLITZ) / 2.4); scene(t, {opa: 0, oma: 0}); rider.visible = false; view.light = [-6, 7, -5]; view.near = 1; at(V(mix(2.7, 2.55, k), mix(1.15, 1.0, k), mix(-10.6, -10.3, k)), V(1.85, .28, -8.5), 50, 0, t); }],
  [PHONE, WALK, t => { const k = sm((t - PHONE) / 1.7); scene(t, {opa: 0, oma: 0}); rider.visible = false; view.light = [-6, 7, -5]; view.near = 1; at(V(mix(-2.3, -2.15, k), mix(1.05, .9, k), mix(-11.3, -11.1, k)), V(C.HP[0] + .03, .06, C.HP[1] + .05), 40, 0, t); }],
  // Opa gets out
  [WALK, KNEEL, t => { const a = t - WALK, k = c01(a / 1.35), st = 1 - sm((a - 1.15) / .2); scene(t, {opa: 0, oma: 0}); put(opa, mix(-1.35, -.45, k), mix(-5.9, -8.0, k), LX, LZ, YS + .015 * Math.abs(Math.sin(a * 8))); opa.rotation.x = -.08; const f = Math.sin(a * 8) * st; pose(opa, {stand: 1, lid: 0, wide: 1.4, pupil: .7, smile: -1, curve: 1, brow: 2, browUp: 1.3, mouth: .35, cry: .4, quiver: 1, pitch: -.2, look: [0, -.4], hands: [[-.26, .1 + .05 * f, -.2], [.26, .1 - .05 * f, -.2]], hdir: [[-.1, -.3, -1], [.1, -.3, -1]], palm: [[.5, .3, 0], [-.5, .3, 0]], grip: [.25, .25]}); opa.rotation.x = -.08; legs(opa, a * 8, .6 * st); at(V(.2, .62, -12.2), V(-.5, .85, -7.5), 48, .03, t); }],
  [KNEEL, w('h4', 'nur') - .02, t => { const k = sm((t - KNEEL) / 1.6); scene(t); at(V(mix(.2, .05, k), mix(1.15, 1.08, k), mix(-12.4, -12.0, k)), V(-.45, .74, -8.8), 50, .03, t); }],
  [w('h4', 'nur') - .02, HAND, t => { const k = sm((t - w('h4', 'nur')) / 1.2); scene(t); view.near = 1; at(V(mix(-.1, -.12, k), 1.0, mix(-9.75, -9.62, k)), V(-.2, 1.06, -8.55), 44, .03, t); }],
  [HAND, RUN, t => { const k = sm((t - HAND) / 1); scene(t); view.near = 1; at(V(-1.22, 1.3, mix(-9.1, -8.95, k)), V(-1.32, 1.42, -7.75), 44, .03, t); }],
  // two emergencies
  [RUN, s0('f2') - .06, t => { scene(t); crewRuns(t); const k = sm((t - RUN - .7) / .5); at(V(mix(-1.7, -2.05, k), mix(1.3, 1.45, k), mix(-8.6, -7.3, k)), V(-2.08, 1.38, mix(-2, -4.8, k)), 52, .15, t); oma.visible = false; }],
  [s0('f2') - .06, RADIO, t => { const k = sm((t - s0('f2')) / 1); scene(t); crewRuns(t, {driver: {brow: -1.6, browUp: .3, curve: .4, wide: .2, pitch: -.08, look: [-.1, -.1], hands: [[-.24, .02, -.1], [.085, .47, -.27]], hdir: [null, [-.5, .85, -.1]], palm: [null, [0, 0, 1]], grip: [.4, .8]}}); oma.visible = false; driver.updateMatrixWorld(true); S.add(mic); mic.visible = true; mic.position.copy(driver.localToWorld(V(.06, .56, -.265))); mic.rotation.y = driver.rotation.y; view.near = 1; at(V(-2.38, 1.36, mix(-5.85, -5.75, k)), V(-2.48, 1.4, -4.7), 42, .05, t); }],
  [RADIO, HEART, t => { const k = out((t - RADIO) / 1.2); world(t); ext.visible = true; cab.visible = false; const u = amb.userData; u.glass.visible = false; [...u.beams, ...u.wipers].forEach(b => b.visible = false); view.light = [-4, 7, 5]; view.inside = amb; look(amb, [.05, 1.74, mix(-1.42, -1.5, k)], [.05, 1.61, -1.88], 86, 0, .1, t); }],
  // is he alive?
  [HEART, OPEN - .05, t => { const k = sm((t - HEART) / 1.8); scene(t, {oma: 0}); view.near = 1; at(V(mix(-.24, -.22, k), mix(.85, .75, k), mix(-11.05, -10.9, k)), V(-.2, .1, -9.5), 56, .0, t); }],
  [OPEN - .05, s1('r1') + .1, t => { const k = sm((t - OPEN) / 2.4); scene(t, {oma: 0}); view.near = 1; view.light = [-5, 9, -3]; at(V(-.5, mix(1.2, 1.1, k), mix(-8.8, -8.85, k)), V(-.68, .22, -9.36), 42, .02, t, 1.15); }],
  [s1('r1') + .1, PHOTO, t => { const a = t - s1('r1'), k = sm(a / 1.5); scene(t, {opa: {cry: 1, mouth: .3 + .12 * Math.sin(t * 13), roll: .05 * Math.sin(t * 5), look: [-.2, -.4], pitch: -.2 - .1 * k, lid: Math.max(.15, .75 * sm((a - .7) / .3))}}); view.near = 1; at(V(mix(-.1, -.12, k), 1.0, mix(-9.8, -9.64, k)), V(-.2, 1.02, -8.55), 44, .04, t); }],
  // the photo
  [PHOTO, 1e9, t => { const k = sm((t - PHOTO) / 4), T0 = BLITZ - .01; W.clock.t = T0; photo(T0); at(V(-1.75, 1.75, -8.2), V(.12, 1.1, -4.2), 52 - 3 * k, 0, 0); }],
];
function photo(t) { Object.assign(rf, {yaw: .1, look: [-.6, 0], wide: 1.5, pupil: .6, lid: 0, mouth: .75, smile: -1, brow: 1.9, browUp: 1.2}); crash(t); amb.userData.beams.forEach(b => b.visible = false); rain.visible = false; view.inside = null; }
window.SHOTS = SHOTS.map(s => s.slice(0, 2)); window.MARKS = {GREEN, START, GO, SLOW, BLITZ, WHEEL, PHONE, WALK, KNEEL, HAND, RUN, RADIO, HEART, OPEN, PHOTO, LORRY, FAKT: F};
window.frame = t => {
  reset(); W.clock.t = t; (SHOTS.find(q => t < q[1]) || SHOTS.at(-1))[2](t); if (view.inside) wet.visible = false; light(t < PHOTO ? t : BLITZ - .01); drizzle(t); R.render(S, cam);
  const cross = [oma, opa].filter(p => p.visible).map(p => { p.updateMatrixWorld(true); const [l, q] = p.userData.arms.map(a => p.worldToLocal(a.hand.getWorldPosition(V())).x); return [p.userData.name, +(l - q).toFixed(3)]; }).filter(q => q[1] > -.005); return cross.length ? {cross} : {};
};
window.READY = true;
