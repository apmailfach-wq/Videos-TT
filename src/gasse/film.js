// Shots of "Rettungsgasse": frame(t) poses the world for a time and renders it.
import * as W from './world.js';
import * as X from './extra.js';
const {T, pose} = W, V = (...a) => new T.Vector3(...a), D = window.DATA;
const c01 = x => Math.max(0, Math.min(1, x)), mix = (a, b, k) => a + (b - a) * k, sm = x => { x = c01(x); return x * x * (3 - 2 * x); }, out = x => 1 - Math.pow(1 - c01(x), 3);
const s0 = k => D.off[k], s1 = k => D.off[k] + D.dur[k], w = (k, p, n = 0) => D.off[k] + D.words[k].filter(x => x.text.startsWith(p))[n].start - .05;
const R = new T.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}); R.setSize(1080, 1920, false); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; document.body.append(R.domElement);
const S = new T.Scene(); S.fog = new T.Fog(0xc98c9e, 90, 640);
const cam = new T.PerspectiveCamera(50, 1080 / 1920, .05, 1500);
const hemi = new T.HemisphereLight(0xc4c4ff, 0xe8b8a8, 1.55), sun = new T.DirectionalLight(0xffdcb4, 2.3); S.add(hemi, sun, sun.target); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0006; sun.shadow.normalBias = .03; sun.shadow.radius = 2;
const road = W.motorway(), sky = W.sky(); S.add(road.group, sky);
const us = new T.Group(), ext = W.bmw('OMA 1'), cab = W.cabin(); us.add(ext, cab); S.add(us);
const oma = W.person('oma'), finn = W.person('finn'), opa = W.person('opa'), sick = W.person('sick'), med = [W.person('medic'), W.person('driver')]; S.add(opa, sick, ...med);
const amb = X.ambulance(), wreck = X.wreck(), bag = X.key(), str = X.stretcher(), room = X.room(); S.add(amb, wreck, wreck.userData.tri, bag, str, room);
sick.userData.legs.forEach(q => [q.a, q.b, q.k, q.f].forEach(m => m.visible = false));
W.ball(opa.userData.head, new T.MeshToonMaterial({color: 0xd6f2ff, transparent: true, opacity: .62}), 0, -.075, -.165, .06, .058, .05);
{ const h = sick.userData.head, b = new T.Mesh(new T.CylinderGeometry(.178, .176, .055, 36, 1, true), W.M(0xffffff)); b.position.set(0, .095, .0); b.rotation.x = .16; h.add(b); }                       // bandage
const dog = X.dachshund(); dog.position.set(.1, .925, -.77); dog.scale.setScalar(1); cab.add(dog); const bluePt = new T.PointLight(0x3f86ff, 0, 26, 1.2); S.add(bluePt);
const mir = document.createElement('canvas'); mir.width = 768; mir.height = 176; const mirT = new T.CanvasTexture(mir); mirT.colorSpace = T.SRGBColorSpace; { const m = new T.Mesh(new T.PlaneGeometry(.27, .062), new T.MeshBasicMaterial({map: mirT})); m.position.set(0, 1.38, -.349); cab.add(m); }
function mirror(t) {                                                               // the ambulance in Oma's mirror, coming closer
  const c = mir.getContext('2d'), b = Math.sin(t * 19) > 0, k = 1.05 + .5 * c01(t / 18), q = c.createLinearGradient(0, 0, 0, 176); q.addColorStop(0, '#4a3f86'); q.addColorStop(.5, '#e79aa0'); q.addColorStop(.51, '#e9e4f2'); q.addColorStop(.6, '#4c4f60'); q.addColorStop(1, '#5b5e70'); c.fillStyle = q; c.fillRect(0, 0, 768, 176);
  const R = (col, x, y, w, h, r = 3) => { c.fillStyle = col; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); };
  for (const [x, w, col] of [[60, 120, '#e8682c'], [205, 70, '#2f9fd8'], [500, 75, '#35a66a'], [600, 125, '#b0323c']]) { R(col, x, 92, w, w * .42, 9); R('#2b3d5c', x + w * .16, 92 - w * .2, w * .68, w * .3, 8); }
  c.save(); c.translate(384 + Math.sin(t * 2) * 8, 100 + Math.sin(t * 31)); c.scale(k, k); c.lineWidth = 3; c.strokeStyle = '#1d1418';
  R('#f4f6fb', -62, -76, 124, 34, 12); c.stroke(); R('#f1f4fa', -60, -46, 120, 92, 12); c.stroke(); c.fillStyle = '#22304f'; c.beginPath(); c.moveTo(-54, 0); c.lineTo(-46, -38); c.lineTo(46, -38); c.lineTo(54, 0); c.fill();
  for (const [x, h] of [[-24, '#d9a94e'], [24, '#4a3226']]) { c.fillStyle = '#c2242c'; c.beginPath(); c.ellipse(x, 0, 15, 10, 0, Math.PI, 0); c.fill(); c.fillStyle = '#f6cfab'; c.beginPath(); c.arc(x, -17, 10, 0, 7); c.fill(); c.fillStyle = h; c.beginPath(); c.arc(x, -19, 10.5, Math.PI, 0); c.fill(); }
  R('#16171d', -28, 12, 56, 18, 5); for (let i = 0; i < 3; i++) R('#b9c1cf', -24, 15 + i * 5, 48, 2, 1); for (const s of [-1, 1]) { R('#16171d', s * 44 - 13, 11, 26, 16, 6); R('#fffbe0', s * 44 - 9, 14, 18, 10, 5); R('#16171d', s * 72 - 6, -30, 12, 24, 4); } R('#2a2e3a', -60, 34, 120, 14, 5); R('#e01f2b', -52, 34, 18, 5, 1); R('#e01f2b', 34, 34, 18, 5, 1); R('#f4f4ee', -17, 38, 34, 8, 1);
  for (const s of [-1, 1]) R('#2f7dff', s * 30 - 22, -52, 44, 9, 4); c.globalCompositeOperation = 'lighter'; { const s = b ? -1 : 1, g = c.createRadialGradient(s * 34, -50, 2, s * 34, -50, 80); g.addColorStop(0, '#cfe4ff'); g.addColorStop(.2, 'rgba(60,130,255,.7)'); g.addColorStop(1, 'rgba(40,100,255,0)'); c.fillStyle = g; c.fillRect(-200, -160, 400, 300); }
  c.restore(); mirT.needsUpdate = true;
}
const foil = W.box(S, W.M(0xf0cf6a, {glow: .25}), 0, 0, 0, .6, .24, 1.05, .1);
const COL = [0xf2b81c, 0x2f9fd8, 0xe8edf5, 0x35a66a, 0xe8682c, 0x8a5cc8, 0xf0f2f8, 0xd9b48a, 0xb0323c], NQ = 13, GAPQ = 7.6, queue = [];
for (const s of [0, 1]) for (let i = 0; i < NQ; i++) { const g = W.car(COL[(i * 4 + s * 5) % 9], (i + s) % 3); g.userData.lamps.forEach(l => l.scale.setScalar(.9)); const h = [-1, 1].map(q => W.glow(g, 0xff9a18, q * .7, .8, 2.3, 1.1, 1)); S.add(g); queue.push({g, s, i, h}); }
const other = [0, 1, 2, 3, 4, 5].map(i => { const g = W.car(COL[(i * 3 + 1) % 9], (i + 1) % 3); g.rotation.y = Math.PI; S.add(g); return g; });
// tinted but clear glass, so that Oma and Finn can be seen from outside
ext.traverse(m => { if (m.isMesh && m.material.color?.getHex() === 0x24324c) { m.material = new T.MeshBasicMaterial({color: 0x24324c, transparent: true, opacity: .5, depthWrite: false}); m.castShadow = false; } });
const NS = 1500, sp = new Float32Array(NS * 3), seed = W.rnd(3), base = Array.from({length: NS}, () => [seed(), seed(), seed(), seed()]);
const sg = new T.BufferGeometry(); sg.setAttribute('position', new T.BufferAttribute(sp, 3)); const flakeT = W.label(32, 32, g => { g.fillStyle = '#fff'; g.beginPath(); g.arc(16, 16, 13, 0, 7); g.fill(); });
const flakes = new T.Points(sg, new T.PointsMaterial({map: flakeT, color: 0xffffff, size: .085, transparent: true, opacity: .85, depthWrite: false, fog: false})); flakes.frustumCulled = false; S.add(flakes);
const mod = (a, b) => ((a % b) + b) % b;

// ---- motion: everybody drives towards -z, the free lane lies between left and right queue
const GX = 10.85, V0 = 11, BR = s1('a2') + .5, STOP = BR + 1.2, run = t => t < BR ? V0 * t : V0 * BR + V0 * (Math.min(t, STOP) - BR) * (1 - Math.min(t - BR, STOP - BR) / (STOP - BR) / 2), END = run(STOP), speed = t => 3.6 * V0 * (t < BR ? 1 : c01(1 - (t - BR) / (STOP - BR)));
const gap = t => t < 1.3 ? 8.2 - .5 * t : t < STOP ? mix(15, 6.9, sm(t / s0('f2'))) + Math.sin(t * 1.7) * .25 : 6.9;
const AC = V(8.6, 0, -END - 15);                                                     // the crashed car
function world(t) {
  const z = -run(t), cz = cam.userData.z ?? z, b = Math.sin(t * 19) > 0;
  queue.forEach(({g, s, i, h}) => { const n = Math.floor((-cz - 34) / (NQ * GAPQ)) , base = i * GAPQ + s * 3.1; let q = base + n * NQ * GAPQ; while (q < -cz - 34) q += NQ * GAPQ; g.position.set(s ? 14.35 + Math.sin(q) * .12 : 7.2 + Math.sin(q * 2) * .12, 0, -q); g.rotation.y = (s ? -1 : 1) * (.07 + .03 * Math.sin(q)); g.visible = q < END + 1; h.forEach(l => l.visible = (i % 3 !== 1) && Math.sin(t * 8.5 + i) > 0); });
  other.forEach((g, i) => { g.position.set(i % 2 ? -4 : -7.75, 0, cz - 110 + mod(i * 41 + 30 * t, 190)); g.userData.wheels.forEach(a => a.rotation.x = t * 40); });
  amb.visible = true; amb.position.set(GX + .05, 0, z + gap(t)); amb.rotation.y = 0; crew(t); mirror(t); amb.userData.blue.forEach((l, i) => l.visible = (i === 0) === b); amb.userData.beams.forEach((q, i) => { q.visible = t < STOP + 1; q.rotation.y = t * 9 * (i ? 1 : -1); }); amb.userData.wash.forEach((m, i) => m.material.opacity = (i === 0) === b ? .75 : .1); bluePt.position.set(GX + (b ? -1.3 : 1.3), 3.1, z + gap(t) - 2.4); bluePt.intensity = b ? 11 : 6; amb.userData.low.forEach((l, i) => l.visible = (i === 1) === b); const fl = t < STOP && Math.sin(t * 13) > .2; amb.userData.lamps.forEach(l => l.scale.setScalar(fl ? 2.3 : 1.4)); amb.userData.wheels.forEach(a => a.rotation.x = -run(t) / .4);
  wreck.visible = true; wreck.position.copy(AC); wreck.rotation.set(0, .8, 0); wreck.userData.haz.forEach(l => l.visible = Math.sin(t * 8) > 0); X.smoke(wreck.userData, t); wreck.userData.tri.visible = true; wreck.userData.tri.position.set(9.8, 0, AC.z + 6.8);
}
const ENV = who => t => { const e = D.env[who]; return e[Math.min(e.length - 1, Math.max(0, Math.round(t * 30)))] || 0; }, mO = ENV('oma'), mF = ENV('finn'), mM = ENV('medic'), mP = ENV('opa'), mD = ENV('fahrer');
const blink = (t, p) => { const k = (t + p) % 3.1; return k < .14 ? Math.sin(k / .14 * Math.PI) : 0; };
// the crew in the ambulance: blond driver at the wheel, colleague with the radio
function crew(t) {
  const u = amb.userData, a = Math.sin(t * 2.6) * .16, wh = q => { const an = a + (q > 0 ? .3 : Math.PI - .3), r = .17; return [Math.cos(an) * r, .4 + Math.sin(an) * r * .73, -.42 - Math.sin(an) * r * .68]; }, q = t > s0('a2') - .3; amb.add(...med); med.forEach(m => { m.visible = true; }); u.wheel.rotation.z = a; u.wipers.forEach(w => w.rotation.z = -.95 + .95 * Math.sin(t * 5)); X.radio(u, t, t > w('a2', 'Er') - .1); u.mic.visible = q;
  const [B, A] = med, bob = Math.sin(t * 15) * .004; A.position.set(-.42, 1.18 + bob, -1.3); B.position.set(.42, 1.18 - bob, -1.3); A.rotation.set(0, 0, 0); B.rotation.set(0, 0, 0); const sh = c01((t - s0('a1')) / .15) * c01((s1('a1') + .2 - t) / .2), hit = t > s0('a1') && t < s1('a1');
  pose(A, {mouth: Math.min(1.25, mD(t) * 1.3), lid: hit ? 0 : blink(t, .7), smile: -1, brow: -1.9, browUp: 0, wide: .35 * sh, pitch: -.04 + .05 * sh, yaw: q ? .5 * c01((t - w('a2', 'nicht')) * 4) : 0, look: [0, -.2], hands: [wh(-1), hit ? [.12, .36 + .05 * Math.max(0, Math.sin(t * 16)), -.4] : wh(1)], grip: [1.1, hit ? .1 : 1.1]});
  pose(B, {mouth: mM(t), lid: q ? 0 : blink(t, 2.1), smile: -1, brow: q ? 1 : -.4, browUp: q ? 1 : .3, wide: q ? .9 : .2, yaw: q ? .45 * sm((t - s0('a2')) * 4) : -.15, look: [q ? .3 : -.2, -.1], hands: [q ? [-.02, .5, -.29] : [-.2, .32, -.4], [.24, .2, -.42]], grip: [q ? .9 : .3, .5]}); u.mic.position.set(.42 - .02, 1.18 + .54, -1.3 - .3);
}
const point = t => ({hands: [[-.27, .5, -.56], [.2, .05, -.25]], grip: ['point', .4]});
function poseCar(t, o = {}) {
  const v = speed(t) / 100; us.position.set(GX + Math.sin(t * 1.3) * .1 * Math.min(1, v * 4), 0, -run(t)); us.rotation.set(0, Math.cos(t * 1.3) * -.012, 0); const st = Math.sin(t * 1.9) * .12 * Math.min(1, v * 4), u = cab.userData; u.rim.rotation.z = st; panel(u, speed(t)); dog.userData.head.rotation.set(.16 * Math.sin(t * 7.3), .22 * Math.sin(t * 3.1), .08 * Math.sin(t * 5.2)); u.charm.rotation.set(Math.sin(t * 5) * .1 * v, 0, Math.sin(t * 3.3) * .1);
  ext.userData.hazard.forEach(l => l.visible = false); ext.userData.wheels.forEach(q => q.rotation.x = -run(t) / .36); ext.userData.tail.forEach(l => l.scale.setScalar(t > BR ? 2 : .8));
  const wh = q => { const an = st + (q > 0 ? .25 : Math.PI - .25), r = .165; return [Math.cos(an) * r, .41 + Math.sin(an) * r * .91, -.445 - Math.sin(an) * r * -.41 + .02]; }, bob = Math.sin(t * 13) * .003 * v; u.wh = wh;
  us.add(oma, finn); oma.position.set(-.38, .52 + bob, .05); finn.position.set(.38, .52 + bob, .05); oma.rotation.set(0, 0, 0); finn.rotation.set(0, 0, 0); const g = typeof o.oma === 'function' ? o.oma(wh) : o.oma;
  pose(oma, {mouth: mO(t), lid: blink(t, 0), smile: .6, hands: [wh(-1), wh(1)], grip: [1.1, 1.1], ...g}); pose(finn, {mouth: mF(t), lid: blink(t, 1.3) * .9, smile: -1, brow: 1, browUp: .8, wide: .6, hands: [[-.13, .1, -.3], [.16, .08, -.3]], ...o.finn});
}
function panel(u, v) { W.screen(u, v, false); const c = u.cv.getContext('2d'); c.fillStyle = '#10182c'; c.fillRect(510, 12, 500, 232); c.fillStyle = '#e03030'; c.fillRect(530, 32, 460, 74); c.fillStyle = '#fff'; c.textAlign = 'center'; c.font = '900 44px Inter'; c.fillText('STAU  8 km', 760, 70); c.font = '800 46px Inter'; c.fillText('UNFALL  A7', 760, 170); }
const view = {};
function look(parent, p, q, fov, roll = 0, sh = 0, t = 0) { parent.updateWorldMatrix(true, true); const m = parent.matrixWorld, a = V(...p).applyMatrix4(m), b = V(...q).applyMatrix4(m); at(a, b, fov, sh, t, roll); }
function at(p, q, fov, sh = 0, t = 0, roll = 0) { cam.position.copy(p); cam.position.x += sh * Math.sin(t * 61) * .02; cam.position.y += sh * Math.sin(t * 73 + 1) * .02; cam.up.set(0, 1, 0); cam.fov = fov; cam.lookAt(q); cam.rotateZ(roll); cam.updateProjectionMatrix(); }
const show = on => { cab.userData.charm.visible = false; cab.userData.panel.forEach(p => p.visible = on); };
const inside = f => t => { ext.visible = false; finn.userData.front.forEach(m => m.visible = true); us.visible = cab.visible = oma.visible = finn.visible = true; world(t); view.light = [-5, 7, -6]; view.inside = us; f(t); };
const outside = f => t => { ext.visible = us.visible = true; cab.visible = false; oma.visible = finn.visible = true; world(t); poseCar(t, {oma: wh => ({smile: 1, browUp: .8, look: [.2, 0], ...(t < 1.4 ? queen(t, wh) : {})})}); oma.position.y -= .07; finn.position.y -= .05; view.light = [-6, 9, -6]; f(t); };
const pov = (o = {}) => inside(t => { poseCar(t, {oma: o.oma?.(t), finn: o.finn?.(t)}); view.light = [-6, 9, 6]; show(true); oma.userData.head.visible = finn.userData.head.visible = false; const z = o.zoom?.(t) ?? 0; look(us, [0, 1.27, .42 - z * .3], [o.pan?.(t) ?? 0, 1.09, -1.5], 70 - z * 14, 0, .12 + (o.shake?.(t) ?? 0), t); });
const face = (who, o) => inside(t => { show(false); poseCar(t, {[who]: o.pose(t)}); const s = who === 'oma' ? -1 : 1, z = o.z?.(t) ?? 0; look(us, [s * -.17, 1.2 - z * .01, -.72 + z * .22], [s * .43, 1.13 + z * .06 + (o.up || 0), .1], 46 - z * 9, 0, .05 + (o.shake || 0), t); });
const duo = o => inside(t => { show(false); poseCar(t, {oma: wh => o.oma(t, wh), finn: o.finn(t)}); look(us, [o.x || 0, 1.42, -1.62 + (o.z?.(t) ?? 0)], [0, 1.05, 0], 64, 0, .06 + (o.shake || 0), t); });
const queen = (t, wh) => ({hands: [wh(-1), [.37 + Math.sin(t * 9) * .02, .66, -.2]], grip: [1.1, .12], twist: [0, Math.sin(t * 9) * .7]});

const crewCam = f => outside(t => { us.visible = false; amb.userData.glass.visible = false; amb.userData.beams.forEach(b => b.visible = false); amb.userData.wipers.forEach(w => w.visible = false); bluePt.position.y -= .2; bluePt.position.z -= 2.2; bluePt.intensity *= .2; view.light = [-4, 7, -7]; view.site = true; f(t); });
const behind = z => outside(t => { const u = amb.userData; med.forEach(m => m.visible = false); u.mic.visible = false; u.wipers.forEach(b => b.visible = false); u.beams.forEach(b => b.visible = false); u.glass.visible = false; u.lamps.forEach(b => b.visible = false); u.blue.forEach(b => b.visible = false); u.hood.visible = false; view.light = [-6, 9, 6]; const k = z(t); look(amb, [mix(-.02, .05, k), mix(2.1, 2.02, k), mix(-1.12, -1.3, k)], [mix(0, .05, k), mix(1.26, 1.24, k), -3], mix(66, 60, k), 0, .5, t); });

// ---- at the crash site
const Y = .84, OP = V(10.9, 0, AC.z + 4.6);                                                  // where Opa lies, head towards +z
function site(t, o = {}) {
  ext.visible = us.visible = true; cab.visible = false; world(t); poseCar(t); amb.position.x = GX + .05; S.add(oma, finn); oma.visible = finn.visible = true; finn.userData.front.forEach(m => m.visible = false); view.light = [6, 8, 6]; view.site = true;
  oma.position.set(10.2, Y, -END - 4.6); finn.position.set(11.0, Y, -END - 4.4); oma.rotation.set(0, 0, 0); finn.rotation.set(0, 0, 0);
  str.visible = opa.visible = foil.visible = true; str.position.copy(OP); opa.position.set(OP.x, .5, OP.z); opa.rotation.set(Math.PI / 2, 0, 0); pose(opa, {stand: 1, lid: 1, smile: 0, brow: .5, hands: [[-.26, -.05, .02], [.26, -.05, .02]], ...o.opa}); opa.rotation.z = 0; foil.position.set(OP.x, .53, OP.z - .42);
  S.add(...med); amb.userData.mic.visible = false; const cp = o.cpr ? Math.max(0, Math.sin(t * 11.5)) : 0; med.forEach(m => m.visible = true); const [a, b] = med; a.position.set(OP.x + .5, .6 - cp * .04, OP.z + .3); a.rotation.set(0, Math.PI / 2, 0); pose(a, {stand: 1, mouth: mM(t), smile: -1, brow: .3, lid: blink(t, .4), pitch: -.35, hands: [[-.03, .05 - cp * .04, -.42], [.03, .07 - cp * .04, -.42]], grip: [.25, .25], ...o.a});
  b.position.set(OP.x - .02, .42, OP.z + 1.3); b.rotation.set(0, 0, 0); pose(b, {stand: 1, smile: -1, brow: .8, lid: blink(t, 2), pitch: -.3, hands: [[-.2, .17, -.44], [.2, .17, -.44]], ...o.b}); a.rotation.x = b.rotation.x = 0;
  pose(oma, {stand: 1, lid: blink(t, 0), mouth: mO(t), smile: -1, brow: 1, browUp: 1, hands: [[-.1, .3, -.2], [.1, .32, -.22]], ...o.oma}); pose(finn, {stand: 1, lid: blink(t, 1.3), mouth: mF(t), smile: -1, brow: 1, browUp: .8, ...o.finn});
}
// ---- hospital
const RX = 400;
function ward(t, o = {}) {
  road.group.visible = sky.visible = flakes.visible = us.visible = false; [...queue, ...other.map(g => ({g}))].forEach(q => q.g.visible = false); amb.visible = wreck.visible = wreck.userData.tri.visible = false; room.visible = sick.visible = oma.visible = finn.visible = true; room.position.set(RX, 0, 0); X.ecg(room.userData, t); view.light = [3, 6, -5]; view.ward = true; S.add(oma, finn);
  sick.position.set(RX, .72, .42); pose(sick, {mouth: mP(t), lid: 1, smile: 0, hands: [[-.3, -.02, -.3], [.34, .05, -.34]], grip: [.2, .3], ...o.sick}); sick.rotation.set(.62, 0, 0);
  oma.position.set(RX + .98, .66, .12); oma.rotation.set(0, 1.0, 0); pose(oma, {lid: blink(t, 0), mouth: mO(t), smile: -.5, brow: 1, browUp: .7, tear: .8, hands: [[-.24, .16, -.42], [.02, .2, -.46]], grip: [.6, .6], ...o.oma});
  finn.position.set(RX + 1.62, .98, .42); finn.rotation.set(0, .85, 0); finn.userData.front.forEach(m => m.visible = true); pose(finn, {stand: 1, lid: blink(t, 1.3), mouth: mF(t), smile: -.5, brow: 1, browUp: .6, hands: [[-.165, .19, -.5], [.27, -.06, -.04]], ...o.finn});
}
const P = (x, y, z) => V(RX + x, y, z), FL = s1('g6') + .42, HOSP = s0('h1') - 1.35;
const slow = (t, a, r) => a + (t - a) * r;
const SHOTS = [
  [0, 1.3, outside(t => { const k = t / 1.3; look(us, [mix(-1.7, -1.4, k), mix(2.5, 2.2, k), mix(-9.2, -6.6, k)], [mix(.2, .1, k), 1.75, 1], 46, .03, .4, t); })],
  [1.3, s0('f1'), duo({z: t => -.05 * t, oma: (t, wh) => ({smile: 1, browUp: 1, yaw: .25 * Math.sin(t * 2.2), look: [.3, 0], roll: Math.sin(t * 5) * .06, ...queen(t, wh)}), finn: t => ({yaw: mix(-.5, .3, sm((t - 2) / .5)), look: [mix(.6, -.4, sm((t - 2) / .5)), 0], browUp: .3})})],
  [s0('f1'), s0('g2'), face('finn', {shake: .2, z: t => .35 * out((t - s0('f1')) / .4) + .5 * out((t - w('f1', 'RETT')) / .25), pose: t => ({yaw: .5, look: [-.5, 0], wide: 1.2, browUp: 1.1})})],
  [s0('g2'), w('g2', 'Dann') + .1, face('oma', {pose: t => ({smile: 1, browUp: .9, yaw: -.35, look: [.5, 0], roll: .1})})],
  [w('g2', 'Dann') + .1, w('g2', 'eben'), pov({finn: t => point(t), zoom: t => .5 * sm((t - w('g2', 'Dann')) / 2)})],
  [w('g2', 'eben'), s0('a1') - .05, outside(t => { const k = c01((t - w('g2', 'eben')) / 1.2); look(amb, [mix(-1.5, -1.0, k), mix(2.75, 2.35, k), mix(-9.2, -7.9, k)], [.1, 1.5, -2], 46, 0, .5, t); view.light = [-6, 9, 6]; })],
  [s0('a1') - .05, w('a1', 'Da'), crewCam(t => { const k = out((t - s0('a1')) / .5), z = out((t - w('a1', 'Oma')) / .22); look(amb, [mix(0, -.3, z), 1.98, mix(-4.7, -4.05, k) + 1.35 * z], [mix(0, -.38, z), mix(1.72, 1.8, z), -1.2], 48, .02, .6, t); })],
  [w('a1', 'Da'), s0('f2') - .05, behind(t => 0)],
  [s0('f2') - .05, s0('g3'), duo({x: .1, shake: .2, z: t => .12 * sm((t - s0('f2')) / 1.5), oma: (t, wh) => ({smile: .8, look: [-.2, 0], yaw: .1}), finn: t => ({yaw: t < w('f2', 'Lass') ? 1.35 : .55, look: [-.5, 0], wide: 1, browUp: 1, hands: t < w('f2', 'Lass') ? [[-.13, .1, -.3], [.3, .5, .12]] : [[-.42, .42, -.32], [.16, .08, -.3]], grip: [.2, t < w('f2', 'Lass') ? 'point' : .3]})})],
  [s0('g3'), w('g3', 'Ich'), face('oma', {pose: t => ({brow: -1, smile: -.6, yaw: -.1 - .35 * sm((t - s0('g3')) / .3), pitch: .08, look: [.5, .5], roll: Math.sin(t * 7) * .03})})],
  [w('g3', 'Ich'), s0('a2') - .04, face('oma', {z: t => .55, pose: t => ({brow: .5, browUp: 1.1, wide: .7, smile: -.4, yaw: -.12 + Math.sin(t * 9) * .05, look: [.1, 0], roll: .07 * Math.sin(t * 5), pitch: .02})})],
  [s0('a2') - .04, w('a2', 'Er') - .08, crewCam(t => { const k = sm((t - s0('a2')) / 1.2); look(amb, [mix(.12, .2, k), 1.98, mix(-3.0, -2.7, k)], [.3, 1.84, -1.2], 46, -.03, .25, t); })],
  [w('a2', 'Er') - .08, s1('a2') + .1, behind(t => sm((t - w('a2', 'Er')) / 1.1))],
  [s1('a2') + .1, BR + .1, outside(t => { const k = c01((t - s1('a2')) / .6); look(us, [mix(.4, .1, k), 13, 17], [0, 0, mix(-9, -13, k)], 50, 0, .1, t); view.light = [-6, 9, 6]; })],
  [BR + .1, s0('f3') - .1, pov({oma: t => ({}), zoom: t => 1.25 * sm((t - BR) / 1.15), pan: t => -.12})],
  [s0('f3') - .1, w('f3', 'das'), face('finn', {z: t => .5 + .5 * (t - s0('f3')), pose: t => ({yaw: .05, look: [0, 0], wide: 1.4, browUp: 1.3, pitch: -.03})})],
  [w('f3', 'das'), s1('f3') + 1.2, outside(t => {                                   // number plate, then up to the back seat
    us.visible = false; const k = sm((t - w('f3', 'das')) / 1.0), g = sm((t - s1('f3') + .12) / .45), z = c01((t - s1('f3') - .3) / .9), L = (x, y, z) => V(x, y, z).applyAxisAngle(V(0, 1, 0), .8).add(AC);
    at(L(0, mix(mix(1.15, .72, k), 1.42, g), mix(mix(5.3, 3.65, k), 2.85 - .15 * z, g)), L(0, mix(mix(.75, .58, k), 1.17, g), mix(2.2, 1.4, g)), 40, .1, t); view.light = [7, 8, 6]; })],
  [s1('f3') + 1.2, s1('g4') + .1, face('oma', {z: t => .3 + .55 * sm((t - s1('f3') - 1.05) / 1.2), pose: t => { const k = sm((t - s1('f3') - 1.2) / .4); return {smile: mix(.7, -1, k), browUp: mix(.2, 1.3, k), brow: k, wide: 1.2 * k, yaw: 0, look: [0, 0], lid: 0}; }})],
  [s1('g4') + .1, s1('g4') + 1.0, t => { const k = (t - s1('g4') - .1) / .9; site(t, {oma: {wide: 1.3, yaw: 0, look: [0, 0], hands: [[-.1, .3, -.2], [.17, .27, -.32]], grip: [.7, 1.25]}, finn: {yaw: .5, look: [-.4, 0]}}); const C = oma.position; finn.visible = false; bag.visible = true; bag.scale.setScalar(.6); bag.position.set(C.x + .17, C.y + .19, C.z - .35); bag.rotation.set(0, 0, Math.sin(t * 5) * .15); med.forEach((m, i) => { m.position.set(C.x + (i ? .62 : -.68), Y + Math.abs(Math.sin(k * 5 + i)) * .05, C.z + mix(1.9, -1.35, k) + i * .55 - .2); m.rotation.set(-.12, 0, Math.sin(k * 5 + i) * .05); const q = Math.sin(k * 5 + i * 2) * .3; pose(m, {stand: 1, smile: -1, brow: .3, look: [0, 0], hands: [[-.24, .12, -.2 - q], [.24, .12, -.2 + q]], grip: [1, 1]}); }); at(V(C.x + .05, C.y + .6, C.z - 2.1 + .2 * k), V(C.x, C.y + .52, C.z), 50, .1, t); }],
  [s1('g4') + 1.0, s0('g5') - .08, t => {                                         // the hand opens, we follow the key down to the road
    const u = t - s1('g4') - 1.0, f = c01((u - .16) / .42), land = u > .58, v = c01((u - .58) / .3); site(t, {oma: {wide: 1.3, hands: [[-.1, .3, -.2], [.17, .27, -.32]], grip: [.7, mix(1.25, .05, out(u / .16))]}}); med.forEach(m => m.visible = false); const C = V(oma.position.x + .17, 0, oma.position.z - .37);
    bag.visible = true; bag.scale.setScalar(.72); const y = land ? .03 + .1 * Math.sin(v * Math.PI) * (1 - v * .4) : mix(1.03, .03, f * f); bag.position.set(C.x, y, C.z - .1 * f - .05 * v); bag.rotation.set(land ? Math.PI / 2 - .5 * Math.sin(v * Math.PI) : 1.1 * f, 0, .25 * f + (land ? .3 * out(v) : 0));
    const k = f * f, z = sm((u - .55) / .6); at(V(C.x + .03, mix(1.2, .62, k) - .1 * z, C.z - mix(.82, .84, k) + .1 * z), V(C.x + .01 + .03 * k, mix(1.0, .03, k), C.z - .02 - .23 * k), 44, land ? .25 * (1 - v) : .05, t); }],
  [s0('g5') - .08, s1('g5') + .1, t => { const k = out((t - s0('g5')) / .5); site(t, {oma: {wide: 1.4, yaw: 0, tear: .5, pitch: .05, hands: [[-.25, .5, -.42], [.1, .42, -.45]], grip: [0, 0]}, finn: {yaw: .5, look: [-.5, 0], lid: .3, tear: .3, hands: [[-.62, .28, -.12], [-.3, .2, -.3]], grip: [.9, .9]}}); finn.position.x = oma.position.x + .52; finn.rotation.y = .35; const C = oma.position; at(V(C.x + .15, C.y + .58, C.z - mix(2.1, 1.35, k)), V(C.x + .15, C.y + .55, C.z), 48, .9, t); }],
  [s1('g5') + .1, s0('m2') - .1, t => { const k = (t - s1('g5')) / 1.3; site(t, {cpr: 1}); at(V(OP.x - 1.75 + .25 * k, 1.35, OP.z - .55), V(OP.x + .1, .78, OP.z + .52), 50, .35, t); }],
  [s0('m2') - .1, w('m2', 'hier'), t => { const k = (t - s0('m2')) / 2; site(t, {cpr: 1, a: {pitch: .02, yaw: .1, look: [.15, 0], brow: .9, browUp: .5}}); const a = med[0].position; at(V(a.x - 1.25 + .15 * k, a.y + .78, a.z - .5), V(a.x, a.y + .62, a.z), 40, .15, t); }],
  [w('m2', 'hier'), FL, t => { const k = sm((t - w('m2', 'hier')) / 3.6); site(t, {oma: {yaw: 0, look: [0, -.2], wide: .5, pitch: -.12, roll: .06 + Math.sin(t * 29) * .004, tear: c01((t - s0('m2') - 1.3) / 2.4), lid: Math.max(blink(t, 0), t > s1('g6') + .05 ? sm((t - s1('g6') - .05) / .3) : .15), hands: [[-.09, .16, -.2], [.09, .18, -.2]], grip: [.7, .7]}}); finn.visible = false; med.forEach(m => m.visible = false); const C = oma.position; at(V(C.x + .12, C.y + .66, C.z - mix(1.55, .82, k)), V(C.x, C.y + mix(.6, .68, k), C.z), 46, .12, t); }],
  [FL, HOSP, t => { ward(t); at(P(0, 1.5, -2), P(0, 1, .5), 40); }],
  [HOSP, s0('h1') - .25, t => { const k = sm((t - HOSP) / 1.2); ward(t, {oma: {pitch: -.18, lid: .55}, finn: {look: [-.2, -.4], pitch: -.12}}); at(P(mix(-.95, -.7, k), mix(1.95, 1.85, k), mix(-3.0, -2.6, k)), P(.62, 1.25, .55), 50, 0, t); }],
  [s0('h1') - .25, w('h1', 'stand'), t => { const k = out((t - s0('h1') + .1) / .5), g = sm((t - w('h1', 'welcher')) / .3); ward(t, {sick: {lid: mix(1, mix(.45, .3, g), k), brow: -g * .9, yaw: -.35 * k - .1, look: [.55 * k, 0], pitch: -.35, smile: -g}}); at(P(.42, 1.66, -.42), P(.0, 1.28, .84), 40 - 5 * g, 0, t); }],
  [w('h1', 'stand'), 1e9, t => { const a = sm((t - s1('h1') - .15) / .3), b = sm((t - s1('h1') - .5) / .3), c = sm((t - s1('h1') - 1.75) / .3); ward(t, {oma: {wide: 1.2 * (1 - c * .3), brow: .6, browUp: 1.2, tear: 1, smile: -1, pitch: .02, yaw: mix(.15, -.75, b) + c * .75, look: [mix(-.1, .5, b) * (1 - c), 0], lid: 0}, finn: {wide: 1.2, browUp: 1.2, smile: -1, yaw: mix(-.05, .7, a) - c * .75, look: [mix(0, -.6, a) * (1 - c), mix(0, -.15, a)], lid: 0}}); at(P(.3, 1.6, mix(-1.5, -1.35, c)), P(1.24, 1.45, .4), 48, 0, t); }],
];
window.SHOTS = SHOTS.map(s => s.slice(0, 2)); window.MARKS = {BR, STOP, FL, HOSP};
window.frame = t => {
  { const u = amb.userData; u.glass.visible = true; [u.hood, ...u.wipers, ...u.lamps, ...u.beams].forEach(b => b.visible = true); bluePt.intensity = 0; }
  W.clock.t = t; const s = SHOTS.find(q => t < q[1]) || SHOTS.at(-1); view.inside = view.site = view.ward = null; road.group.visible = sky.visible = flakes.visible = true; room.visible = sick.visible = opa.visible = str.visible = foil.visible = bag.visible = false; med.forEach(m => m.visible = false); oma.userData.head.visible = finn.userData.head.visible = true; cam.userData.z = t > STOP ? -END : -run(t); s[2](t);
  cam.updateMatrixWorld(true); road.place(cam.position.z); sky.position.set(cam.position.x, 0, cam.position.z);
  const b = Math.sin(t * 19) > 0, near = view.ward ? 0 : Math.min(1, 7 / gap(t)); hemi.color.setHex(view.ward ? 0xffffff : b ? 0xa8b8ff : 0xc4c4ff); hemi.groundColor.setHex(view.ward ? 0xe8dcd0 : 0xe8b8a8); hemi.intensity = view.ward ? 1.9 : 1.55 + (b ? .25 : 0) * near; sun.intensity = view.ward ? 1.5 : 2.3;
  const f = cam.getWorldDirection(V()), nr = view.inside || view.ward || view.site ? 5 : 22, c = cam.position.clone().addScaledVector(f, nr); c.y = 0; sun.target.position.copy(c); sun.position.copy(c).addScaledVector(V(...view.light), 6); const q = sun.shadow.camera, e = view.ward || view.site ? 14 : view.inside ? 24 : 40; q.left = -e; q.right = e; q.top = e; q.bottom = -e; q.near = 5; q.far = 160; q.updateProjectionMatrix(); sun.castShadow = !view.ward;
  if (flakes.visible) { const BX = 26, BY = 12, BZ = 44, C = cam.position.clone().addScaledVector(f, 18), inv = view.inside && us.matrixWorld.clone().invert(), p = V(), st = view.site ? 100 + slow(t, STOP, .45) : t; base.forEach((b, i) => { p.set(C.x + mod(b[0] * BX + Math.sin(st * .9 + b[3] * 9) * .5 - C.x, BX) - BX / 2, C.y - BY / 2 + mod(b[1] * BY - st * (1.1 + b[3]) - C.y + 50, BY), C.z + mod(b[2] * BZ - C.z, BZ) - BZ / 2); if (inv) { const a = p.clone().applyMatrix4(inv); if (Math.abs(a.x) < 1.2 && a.z > -2.8 && a.z < 2.5 && a.y < 1.8) p.y = -50; } if (p.distanceTo(cam.position) < (view.site ? 2.2 : 1.1)) p.y = -50; sp[i * 3] = p.x; sp[i * 3 + 1] = p.y; sp[i * 3 + 2] = p.z; }); sg.attributes.position.needsUpdate = true; }
  R.render(S, cam); return {};
};
window.READY = true;
