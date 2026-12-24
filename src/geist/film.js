// Shots of "Falschfahrer": frame(t) poses the world for a time and renders it.
import * as W from './world.js';
const {T, LANE, pose} = W, V = (...a) => new T.Vector3(...a);
const D = window.DATA, c01 = x => Math.max(0, Math.min(1, x)), mix = (a, b, k) => a + (b - a) * k, sm = x => { x = c01(x); return x * x * (3 - 2 * x); }, out = x => 1 - Math.pow(1 - c01(x), 3);
const s0 = k => D.off[k], s1 = k => D.off[k] + D.dur[k];
const w = (k, p, n = 0) => D.off[k] + D.words[k].filter(x => x.text.startsWith(p))[n].start - .05;
const R = new T.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}); R.setSize(1080, 1920, false); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap; document.body.append(R.domElement);
const S = new T.Scene(); S.fog = new T.Fog(0xc98c9e, 90, 640);
const cam = new T.PerspectiveCamera(50, 1080 / 1920, .05, 1500);
const hemi = new T.HemisphereLight(0xc4c4ff, 0xe8b8a8, 1.55), sun = new T.DirectionalLight(0xffdcb4, 2.3); S.add(hemi, sun, sun.target); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0006; sun.shadow.normalBias = .03; sun.shadow.radius = 2;
const road = W.motorway(), sky = W.sky(); S.add(road.group, sky);

// ---- cast and cars
const us = new T.Group(), ext = W.bmw('OMA 1'), cab = W.cabin(); us.add(ext, cab); S.add(us);
const oma = W.person('oma'), finn = W.person('finn'), opa = W.person('opa');
const truck = new T.Group(), tExt = W.lorry(0x2f73c4, 0xf2f4fa, 'OPAS FRACHT'), tCab = W.cabin(0x2f73c4, 0x2f73c4, true); tCab.position.y = 1.25; truck.add(tExt, tCab); S.add(truck); tCab.add(opa); opa.position.set(-.38, .52, .02);
const tag = V();
const COL = [0xf2b81c, 0x2f9fd8, 0xe8edf5, 0x35a66a, 0xe8682c, 0x8a5cc8, 0xf0f2f8, 0xd9b48a], traffic = [], SLOT = 45, N = 12, SPAN = SLOT * N;
for (let i = 0; i < N; i++) { const L = i === 3 || i === 8; const g = L ? W.lorry([0xd8a02c, 0x2c9a74][+(i === 8)], 0xe9ebf0, ['WINTERPOST', 'BAECKEREI KRUME'][+(i === 8)]) : W.car(COL[i % 8], i % 3); g.rotation.y = Math.PI; S.add(g); traffic.push({g, L, dodge: i % 2 === 0}); }
const right = [0, 1, 2, 3, 4, 5].map(i => { const g = W.car(COL[(i * 3 + 1) % 8], (i + 1) % 3); g.userData.lamps.forEach(l => l.visible = false); S.add(g); return g; });
const big = [W.lorry(0xc8303a, 0xf0f2f8, 'NACHTFRACHT'), W.lorry(0xe8a020, 0xe4e8f2, 'EIL & GUT')]; big.forEach(g => { g.rotation.y = Math.PI; g.userData.lamps.forEach(l => l.scale.setScalar(5)); S.add(g); });
// snow
const NS = 1500, sp = new Float32Array(NS * 3), seed = W.rnd(3), base = Array.from({length: NS}, () => [seed(), seed(), seed(), seed()]);
const sg = new T.BufferGeometry(); sg.setAttribute('position', new T.BufferAttribute(sp, 3));
const flakeT = W.label(32, 32, g => { g.fillStyle = '#fff'; g.beginPath(); g.arc(16, 16, 13, 0, 7); g.fill(); });
const flakes = new T.Points(sg, new T.PointsMaterial({map: flakeT, color: 0xffffff, size: .085, transparent: true, opacity: .85, depthWrite: false, fog: false})); flakes.frustumCulled = false; S.add(flakes);

// ---- motion
const VO = 25, V0 = 27.8, BR = w('f4', 'Ganz'), STOP = s0('f5') - .45, PASS = BR + 1.0, TURN = w('o3', 'Dann'), BACK = w('f3', 'Blo');
const run = t => t < BR ? V0 * t : (() => { const T0 = STOP - BR, u = Math.min(t - BR, T0); return V0 * BR + V0 * (u - u * u / 2 / T0); })();
const speed = t => 100 * (t < BR ? 1 : c01(1 - (t - BR) / (STOP - BR)));
const turn = t => sm((t - TURN - .5) / .7) * (1 - sm((t - BACK) / .5));
const xOf = t => mix(LANE.slow + 1.5 * turn(t), LANE.shoulder - .3, sm((t - PASS + .72) / .62));
const mod = (a, b) => ((a % b) + b) % b;
const lorryD = t => run(PASS) - run(t) + VO * (PASS - t);
let ourS = 0, avoid = true;
function placeTraffic(t, S0, x0, us2) {              // S0: metres driven by the wrong-way vehicle
  let near = 1e9; const lt = t > s0('f4') - .8 && t < PASS + 2.2, ld = lorryD(t);
  traffic.forEach((q, i) => {
    const d = mod(i * SLOT + 20 - S0 - VO * t, SPAN) - 60; let x = q.dodge ? LANE.slow : LANE.fast;
    if (q.dodge && avoid) { x = mix(LANE.slow, LANE.fast + .2, sm((78 - d) / 42)); if (d > 0) near = Math.min(near, d); q.g.rotation.y = Math.PI + Math.sin(c01((78 - d) / 42) * Math.PI) * .16; q.g.rotation.z = Math.sin(c01((78 - d) / 42) * Math.PI * 2) * .04; } else q.g.rotation.set(0, Math.PI, 0);
    q.g.position.set(x, 0, -S0 - d); q.g.visible = !(lt && !us2 && d < ld + 60 && d > ld - 160);
    const f = q.dodge && avoid && d > 5 && Math.sin(t * 24) > 0; q.g.userData.lamps.forEach(l => l.scale.setScalar((q.L ? 3 : 2.2) * (f ? 2.1 : 1)));   // flashing at us
    q.g.userData.wheels.forEach(a => a.rotation.x = t * 40);
  });
  big.forEach((g, i) => { g.visible = lt && !us2; g.position.set(i ? LANE.fast : LANE.slow, 0, -S0 - ld - i * 5); });
  if (lt && !us2) near = ld > 0 ? ld : near;
  right.forEach((g, i) => { g.position.set(i % 2 ? 4 : 7.75, 0, -S0 - (mod(i * 37 + (i % 2 ? 9 : 2) * t + 25, 222) - 70)); });
  return near;
}
const ENV = who => t => { const e = D.env[who]; return e[Math.min(e.length - 1, Math.max(0, Math.round(t * 30)))] || 0; };
const mO = ENV('oma'), mF = ENV('finn'), mH = ENV('herbert');
const blink = (t, p) => { const k = (t + p) % 3.1; return k < .14 ? Math.sin(k / .14 * Math.PI) : 0; };

function poseCar(t, o = {}) {
  const x = xOf(t), a = turn(t), z = -run(t), v = speed(t) / 100;
  us.position.set(x, 0, z); const dx = (xOf(t + .05) - xOf(t - .05)) / .1; us.rotation.set(0, -Math.atan2(dx, 26) * 1.3 - a * .08, 0);
  const st = -(a * 1.5) - (dx < -.3 ? dx * .16 : 0) + Math.sin(t * 2.1) * .06 * v; const u = cab.userData; u.rim.rotation.z = st; W.screen(u, speed(t), t > w('f4', 'Warn')); u.haz.scale.setScalar(t > w('f4', 'Warn') && Math.sin(t * 9) > 0 ? 1.15 : 1);
  u.charm.rotation.set(Math.sin(t * 5) * .07 * v, 0, Math.sin(t * 3.3) * .1 + dx * .05);
  const hz = t > w('f4', 'Warn') && Math.sin(t * 9) > -.1; ext.userData.hazard.forEach(l => l.visible = hz); ext.userData.wheels.forEach(q => q.rotation.x = -run(t) / .36);
  const wh = q => { const an = st + (q > 0 ? .25 : Math.PI - .25), r = .165; return [Math.cos(an) * r, .41 + Math.sin(an) * r * .91, -.445 - Math.sin(an) * r * -.41 + .02]; };
  const bob = Math.sin(t * 13) * .003 * v;
  oma.position.set(-.38, .52 + bob, .05); finn.position.set(.38, .52 + bob, .05); oma.rotation.y = finn.rotation.y = 0;
  pose(oma, {mouth: mO(t), lid: blink(t, 0), smile: .4, look: [0, 0], hands: [wh(-1), wh(1)], grip: [1.1, 1.1], ...o.oma});
  pose(finn, {mouth: mF(t), lid: blink(t, 1.3) * .9, smile: -1, brow: 1, browUp: 1, wide: .8, hands: [[-.13, .1, -.3], [.16, .08, -.3]], ...o.finn});
}
const view = {};
function look(parent, p, q, fov, roll = 0, shake = 0, t = 0) {
  parent.updateWorldMatrix(true, true); const m = parent.matrixWorld, a = V(...p).applyMatrix4(m), b = V(...q).applyMatrix4(m), n = shake;
  a.x += n * Math.sin(t * 61) * .02; a.y += n * Math.sin(t * 73 + 1) * .02; b.y += n * Math.sin(t * 53) * .03; b.x += n * Math.sin(t * 47) * .03;
  cam.position.copy(a); cam.up.set(0, 1, 0); cam.fov = fov; cam.lookAt(b); cam.rotateZ(roll); cam.updateProjectionMatrix();
}
const inside = f => t => { ext.visible = false; finn.userData.front.forEach(m => m.visible = true); cab.visible = oma.visible = finn.visible = true; us.add(oma, finn); oma.userData.vest.visible = finn.userData.vest.visible = finn.userData.phone.visible = false; truck.visible = false; avoid = t < BR; view.near = placeTraffic(t, run(t), xOf(t)); view.light = [-5, 7, -6]; view.inside = us; f(t); };
const outside = f => t => { ext.visible = true; cab.visible = oma.visible = finn.visible = truck.visible = false; avoid = t < BR; view.near = placeTraffic(t, run(t), xOf(t)); poseCar(t); view.light = [-6, 9, 6]; view.inside = null; f(t); };
const roadV = {light: [-6, 9, 6]};
const show = on => { cab.userData.charm.visible = on; cab.userData.panel.forEach(p => p.visible = on); };
const point = t => { const k = Math.sin(t * 16) * .012; return {hands: [[-.27, .5 + k, -.56], [.2, .05, -.25]], grip: ['point', .4]}; };

const pov = (o = {}) => inside(t => { poseCar(t, {finn: {...(o.point ? point(t) : {}), ...(o.finn ? o.finn(t) : {})}}); view.light = roadV.light; show(true); oma.userData.head.visible = finn.userData.head.visible = false; const z = o.zoom ? o.zoom(t) : 0; look(us, [.0, 1.27, .42 - z * .3], [-.02 + (o.pan ? o.pan(t) : 0), 1.09, -1.5], 70 - z * 14, turn(t) * -.09 + (o.roll ? o.roll(t) : 0), .12 + (o.shake ? o.shake(t) : 0), t); });
const face = (who, o) => inside(t => { show(false); poseCar(t, {[who]: o.pose(t), [who === 'oma' ? 'finn' : 'oma']: {}}); const s = who === 'oma' ? -1 : 1, z = o.z ? o.z(t) : 0; look(us, [s * -.17, 1.2 - z * .01, -.72 + z * .22], [s * .43, 1.13 + z * .06, .1], 46 - z * 9, 0, .05 + (o.shake || 0), t); });
const duo = o => inside(t => { show(false); poseCar(t, {oma: o.oma(t), finn: o.finn(t)}); look(us, [o.x || 0, 1.42, -1.62 + (o.z ? o.z(t) : 0)], [0, 1.05, 0], 64, 0, .06 + (o.shake || 0), t); });
const aerial = (h, back, ahead) => outside(t => { const k = c01((t - s0('r1')) / 5); look(us, [mix(7, 3, k), h(k), back(k)], [mix(3, 1.2, k), 0, ahead(k)], 50, 0, 0, t); view.tag = ['WIR', us.localToWorld(tag.set(0, 1.5, 0)).clone()]; });

function standing(t, o) {
  ext.visible = true; cab.visible = truck.visible = false; oma.visible = finn.visible = true; avoid = false; view.near = null; placeTraffic(t, run(t), 0); poseCar(t);
  S.add(oma, finn); const z = -run(STOP) - 7.5; const y = W.ground(-14.3, 0) + .8; view.C = V(-14.4, y, z); view.light = [-9, 8, 5]; view.inside = null;
  oma.position.set(-14.75, y, z + .1); finn.position.set(-14.0, y, z - .12); finn.position.x = -13.98; oma.rotation.y = -.3; finn.rotation.y = .3;
  oma.userData.vest.visible = finn.userData.vest.visible = true; finn.userData.front.forEach(m => m.visible = false); finn.userData.phone.visible = !!o.phone;
  pose(oma, {stand: 1, lid: blink(t, 0), mouth: mO(t), smile: .4, hands: [[-.12, .12, -.24], [.12, .14, -.24]], ...o.oma}); pose(finn, {stand: 1, lid: blink(t, 1.3), mouth: mF(t), smile: .5, browUp: .3, hands: [[-.27, -.08, -.03], [.27, -.08, -.03]], ...o.finn});
}
const at = (p, q, fov, sh, t) => { cam.position.copy(p); if (sh) { cam.position.x += Math.sin(t * 61) * .02 * sh; cam.position.y += Math.sin(t * 73) * .02 * sh; } cam.up.set(0, 1, 0); cam.fov = fov; cam.lookAt(q); cam.updateProjectionMatrix(); };

const s2 = t => 24 * (t + 40);
function opas(t, ex) {
  us.visible = false; oma.visible = finn.visible = false; truck.visible = true; tExt.visible = ex; tCab.visible = opa.visible = !ex; avoid = true; placeTraffic(t + 6, s2(t) - 24 * 0, 0, true); truck.position.set(LANE.slow, 0, -s2(t)); truck.rotation.set(0, 0, 0);
  view.near = null; tCab.userData.rim.rotation.z = Math.sin(t * 2) * .08; W.screen(tCab.userData, 80, false); tCab.userData.charm.rotation.z = Math.sin(t * 3) * .12; tExt.userData.wheels.forEach(q => q.rotation.x = -s2(t) / .52);
}
const SHOTS = [
  [0, w('f1', 'Warum') - .12, pov({point: 1, shake: t => .3 * Math.exp(-t * 2)})],
  [w('f1', 'Warum') - .12, w('f1', 'Autos'), face('finn', {pose: t => ({yaw: mix(.0, .75, sm((t - w('f1', 'Warum')) / .35)), look: [mix(.6, -.9, sm((t - w('f1', 'Warum')) / .25)), 0], wide: 1})})],
  [w('f1', 'Autos'), s0('o1'), pov({point: 1, zoom: t => sm((t - w('f1', 'Autos')) / 1.2) * .5})],
  [s0('o1'), w('o1', 'Können'), face('oma', {pose: t => ({brow: -1, smile: -.5, yaw: -.12 + Math.sin(t * 5) * .08, pitch: -.05, look: [.1, 0]})})],
  [w('o1', 'Können'), s0('r1'), duo({z: t => -.1 * (t - w('o1', 'Können')), oma: t => ({brow: -1, yaw: -.4 * sm((t - w('o1', 'alle')) / .3), roll: Math.sin(t * 9) * .03, look: [.4, 0], hands: t > w('o1', 'die') ? [[-.17, .47, -.42], [-.02 + Math.sin(t * 15) * .03, .62, -.4]] : undefined, grip: [1.1, .1]}), finn: t => ({yaw: .5, look: [-.8, 0], hands: [[-.13, .56, -.17], [.13, .56, -.17]], grip: [.4, .4], roll: .05})})],
  [s0('r1'), w('r1', 'Ein'), aerial(k => mix(34, 20, k), k => mix(34, 24, k), k => mix(-22, -12, k))],
  [w('r1', 'Ein'), s0('o2'), outside(t => { const k = sm((t - w('r1', 'Ein')) / 1.3); look(us, [mix(-2.9, -1.7, k), mix(1.1, .75, k), mix(-6.6, -4.9, k)], [0, .75, -1], 44, -.04, .1, t); view.light = [-5, 8, -8]; })],
  [s0('o2'), w('o2', 'Na'), face('oma', {pose: t => ({brow: 0, browUp: 1, smile: .8, yaw: -.35, look: [.5, .1], roll: .08})})],
  [w('o2', 'Na'), s0('f2'), duo({x: .12, oma: t => ({brow: 0, browUp: .7, smile: 1, yaw: -.35 + .3 * sm((t - w('o2', 'den')) / .4), look: [.5, 0], roll: Math.sin(t * 4) * .06, lid: t > w('o2', 'nicht') + .3 ? 0 : blink(t, 0)}), finn: t => ({yaw: mix(.15, .8, sm((t - w('o2', 'hoff')) / .3)), look: [mix(0, -.9, sm((t - w('o2', 'hoff')) / .2)), 0], lid: .28, browUp: -.4, brow: 0})})],
  [s0('f2'), w('f2', 'WIR'), face('finn', {z: t => sm((t - s0('f2')) / 1.5), pose: t => ({yaw: .55, look: [-.5, 0], wide: .3})})],
  [w('f2', 'WIR'), w('f2', 'BMW') + .1, face('finn', {z: t => 1.1, shake: .3, pose: t => ({yaw: .5, look: [-.5, 0], wide: 1.3, pitch: -.05})})],
  [w('f2', 'BMW') + .1, s0('o3'), outside(t => { const k = out((t - w('f2', 'BMW')) / .5); look(us, [-.25, .8, mix(-9, -5.6, k)], [0, .78, 0], 40, .05, .15, t); view.light = [-5, 8, -8]; })],
  [s0('o3'), TURN, face('oma', {z: t => .5 * out((t - s0('o3')) / .5), pose: t => ({wide: 1.4, brow: 1, browUp: 1.4, smile: -1, yaw: -.1, look: [0, 0]})})],
  [TURN, s0('f3'), pov({zoom: t => .3, shake: t => .3 * turn(t)})],
  [s0('f3'), w('f3', 'Blo'), face('finn', {z: t => 1.3, shake: .9, pose: t => ({yaw: .5, look: [-.6, 0], wide: 1.4, pitch: -.1})})],
  [w('f3', 'Blo'), s0('f4'), duo({z: t => .25, shake: .3, oma: t => ({brow: 1, browUp: 1, wide: .8, smile: -1, yaw: -.4, look: [.6, 0]}), finn: t => ({yaw: .5, look: [-.6, 0], hands: [[-.52, .5, -.42], [.2, .3, -.3]], grip: [1, .4]})})],
  [s0('f4'), w('f4', 'Warn'), pov({point: 1, zoom: t => .55 * sm((t - s0('f4')) / 1), shake: t => .4})],
  [w('f4', 'Warn'), BR, outside(t => { look(us, [.9, 2.4, 9], [1.0, 1.0, -14], 44, 0, .4, t); })],
  [BR, PASS + .42, pov({point: 1, zoom: t => .6 * sm((t - BR) / .6), pan: t => .75 * Math.exp(-Math.pow((t - PASS + .12) / .26, 2)), shake: t => .5 + 2.2 * Math.exp(-Math.pow((t - PASS) / .3, 2)), roll: t => .12 * Math.sin(c01((t - PASS + .75) / .9) * Math.PI)})],
  [PASS + .42, s0('f5') - .1, outside(t => { const z = -run(STOP); const k = c01((t - PASS) / 2); at(V(-9.3, .55, z - 6.6), V(-11.2, .8, us.position.z), 50, 1.2 * Math.exp(-k * 3), t); view.light = [-5, 8, -8]; })],
  [s0('f5') - .1, s0('o4') - .2, t => { standing(t, {oma: {brow: 1, browUp: .8, yaw: .5}, finn: {brow: 1, browUp: 1, wide: .7, hands: [[-.27, -.08, -.03], [.42, .55, -.2]], grip: [.3, .1], yaw: -.3}}); const C = view.C; at(V(C.x + .5, C.y + .75, C.z - 4.3), V(C.x + .3, C.y + .22, C.z + 1), 46, 0, t); }],
  [s0('o4') - .2, s1('o4') + .25, t => { const k = sm((t - s0('o4')) / 3); standing(t, {oma: {yaw: -.75, look: [.5, .1], brow: 1, browUp: .6, smile: 1, roll: .08, lid: Math.max(blink(t, 0), .1), hands: [[-.1, .3, -.18], [.5, .36, -.2]]}, finn: {yaw: .7, look: [-.5, 0], smile: 1, brow: .6, browUp: .6}}); const C = view.C; at(V(C.x - .5, C.y + .62, C.z - mix(2.5, 2.05, k)), V(C.x + .02, C.y + .5, C.z), 47, 0, t); }],
  [s1('o4') + .25, w('g1', 'Ich'), t => { standing(t, {phone: 1, oma: {yaw: -.6, look: [.6, 0], browUp: .5, smile: .6}, finn: {yaw: .1, look: [-.2, .1], smile: .8, browUp: .7, brow: 0, hands: [[-.27, -.08, -.03], [.24, .62, -.09]], grip: [.3, 1.1]}}); const C = view.C; at(V(C.x + .15, C.y + .72, C.z - 1.9), V(C.x + .33, C.y + .56, C.z), 44, 0, t); }],
  [w('g1', 'Ich'), s1('g1') + .25, t => { opas(t, false); const pr = sm((t - w('g1', 'Ich', 1)) / .3); pose(opa, {mouth: mH(t), lid: blink(t, .7), smile: 1, browUp: .4 + pr, brow: 0, yaw: Math.sin(t * 2.2) * .12 - .1, look: [.1, 0], roll: Math.sin(t * 6) * .04, hands: [[-.15, .47, -.42], pr > .1 ? [.36, .56 + .05 * Math.sin(t * 9), -.26] : [.15, .47, -.42]], grip: [1.1, pr > .1 ? 1.4 : 1.1]}); tCab.userData.panel.forEach(p => p.visible = false); tCab.userData.charm.visible = false; look(tCab, [-.12, 1.22, -.84 + pr * .06], [-.36, 1.1, .1], 52, -.03, .08, t); view.light = [-5, 7, -6]; view.inside = tCab; }],
  [s1('g1') + .25, s0('r2'), t => { const n = t > w('f6', 'NEIN'); standing(t, {phone: 1, oma: {}, finn: {yaw: .05, look: [0, 0], smile: -1, brow: 1, browUp: 1.2, wide: n ? 1.5 : .9, lid: 0, pitch: n ? -.08 : 0, hands: [[-.27, -.08, -.03], [.24, .62, -.09]], grip: [.3, 1.1]}}); const C = view.C, k = n ? 1 : .6 * sm((t - s1('g1')) / 1.2); at(V(C.x + .28, C.y + .74, C.z - mix(1.7, .95, k)), V(C.x + .4, C.y + .69, C.z), 42, n ? .5 : 0, t); }],
  [s0('r2'), 1e9, t => { opas(t, true); const k = sm((t - s0('r2')) / 4.6); view.light = [-6, 9, 6]; view.inside = null; look(truck, [mix(6, 5, k), mix(9, 26, k), mix(19, 33, k)], [mix(2, 2.5, k), 0, mix(-12, -20, k)], 50, 0, 0, t); view.tag = ['OPA', truck.localToWorld(tag.set(0, 4.6, -5)).clone()]; }],
];
window.SHOTS = SHOTS.map(s => s.slice(0, 2)); window.MARKS = {TURN, BACK, BR, PASS, STOP, lorry: s0('f4')};
window.frame = t => {
  const s = SHOTS.find(q => t < q[1]) || SHOTS.at(-1); view.tag = null; us.visible = true; oma.userData.head.visible = finn.userData.head.visible = true; if (us !== oma.parent) us.add(oma, finn); s[2](t);
  cam.updateMatrixWorld(true); road.place(cam.position.z); sky.position.set(cam.position.x, 0, cam.position.z);
  const f = cam.getWorldDirection(V()), near = view.inside ? 6 : 26, c = cam.position.clone().addScaledVector(f, near); c.y = 0; sun.target.position.copy(c); sun.position.copy(c).addScaledVector(V(...view.light), 6); const q = sun.shadow.camera, e = view.inside ? 24 : 42; q.left = -e; q.right = e; q.top = e; q.bottom = -e; q.near = 5; q.far = 160; q.updateProjectionMatrix();
  const BX = 26, BY = 12, BZ = 44, C = cam.position.clone().addScaledVector(f, 18), inv = view.inside && view.inside.matrixWorld.clone().invert(), p = V();
  base.forEach((b, i) => { p.set(C.x + mod(b[0] * BX + Math.sin(t * .9 + b[3] * 9) * .5 - C.x, BX) - BX / 2, C.y - BY / 2 + mod(b[1] * BY - t * (1.1 + b[3]) - C.y + 50, BY), C.z + mod(b[2] * BZ - C.z, BZ) - BZ / 2); if (inv) { const a = p.clone().applyMatrix4(inv); if (Math.abs(a.x) < 1.2 && a.z > -2.8 && a.z < 2.5 && a.y < 1.8) p.y = -50; } if (p.distanceTo(cam.position) < 1.3) p.y = -50; sp[i * 3] = p.x; sp[i * 3 + 1] = p.y; sp[i * 3 + 2] = p.z; }); sg.attributes.position.needsUpdate = true;
  R.render(S, cam); const r = {near: view.near > 400 ? null : view.near}; if (view.tag) { const v = view.tag[1].project(cam); r.tag = [view.tag[0], (v.x + 1) * 540, (1 - v.y) * 960]; } return r;
};
window.READY = true;
