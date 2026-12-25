// Things only this film needs: ambulance, crashed car, smoke, handbag, stretcher, hospital room.
import * as W from './world.js';
const {T, M, ball, box, cyl, rod, glow, label, side, wheel} = W;
const V = (...a) => new T.Vector3(...a);
function text(p, s, w, h, x, y, z, ry, col = '#c8141c', bg) { const t = label(1024, Math.round(1024 * h / w), (c, W1, H1) => { if (bg) { c.fillStyle = bg; c.fillRect(0, 0, W1, H1); } c.fillStyle = col; c.font = `900 ${H1 * .8}px Inter`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s, W1 / 2, H1 * .54, W1 * .96); }); const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({map: t, transparent: true})); m.position.set(x, y, z); m.rotation.y = ry; p.add(m); return m; }
const tex = (w, h, f) => new T.MeshBasicMaterial({map: label(w, h, f), transparent: true, side: T.DoubleSide});
function plane(p, mat, w, h, x, y, z, rx = 0, ry = 0) { const m = new T.Mesh(new T.PlaneGeometry(w, h), mat); m.position.set(x, y, z); m.rotation.set(rx, ry, 0, 'YXZ'); p.add(m); return m; }
function starOfLife(c, x, y, r) { c.save(); c.translate(x, y); for (const [col, k] of [['#fff', 1.12], ['#1d5fd0', 1]]) { c.fillStyle = col; for (let i = 0; i < 3; i++) { c.save(); c.rotate(i * Math.PI / 3); c.fillRect(-r * .2 * k, -r * k, r * .4 * k, 2 * r * k); c.restore(); } } c.strokeStyle = '#fff'; c.lineWidth = r * .09; c.beginPath(); c.moveTo(0, -r * .72); c.lineTo(0, r * .72); c.stroke(); c.beginPath(); for (let i = 0; i <= 30; i++) { const q = i / 30; c.lineTo(Math.sin(q * 11) * r * .17, r * (.55 - q * 1.1)); } c.stroke(); c.restore(); }
const flankT = s => (c, W1, H1) => {                                          // 3.7 x 1.85 m of the box body, drawn once per side
  c.fillStyle = '#fbfcff'; c.fillRect(0, 0, W1, H1); const y = H1 * .6, h = H1 * .2, n = 12;
  for (let r = 0; r < 2; r++) for (let i = 0; i < n; i++) { c.fillStyle = (i + r) % 2 ? '#e8ff2e' : '#e01f2b'; c.fillRect(i * W1 / n, y + r * h / 2, W1 / n + 1, h / 2 + 1); }
  c.fillStyle = '#e01f2b'; c.fillRect(0, H1 * .84, W1, H1 * .05); c.font = `900 ${H1 * .165}px Inter`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('RETTUNGSDIENST', W1 * .5, H1 * .13, W1 * .92);
  c.fillStyle = '#b9d4e8'; c.beginPath(); c.roundRect(W1 * .4, H1 * .27, W1 * .22, H1 * .26, 14); c.fill(); c.strokeStyle = '#59677a'; c.lineWidth = 7; c.stroke(); c.fillStyle = 'rgba(255,255,255,.6)'; c.beginPath(); c.moveTo(W1 * .44, H1 * .53); c.lineTo(W1 * .49, H1 * .27); c.lineTo(W1 * .53, H1 * .27); c.lineTo(W1 * .48, H1 * .53); c.fill();
  const a = s < 0 ? .19 : .81, b = 1 - a; starOfLife(c, W1 * a, H1 * .4, H1 * .15); c.fillStyle = '#e01f2b'; c.font = `900 ${H1 * .25}px Inter`; c.fillText('112', W1 * b, H1 * .41);
  c.strokeStyle = '#8b94a6'; c.lineWidth = 5; c.strokeRect(W1 * .37, H1 * .22, W1 * .28, H1 * .74); c.fillStyle = '#4b5366'; c.beginPath(); c.roundRect(W1 * .385, H1 * .57, W1 * .05, H1 * .035, 6); c.fill();
};
const beamT = label(256, 256, (c, w, h) => { const q = c.createLinearGradient(0, 0, w, 0); q.addColorStop(0, 'rgba(255,255,255,.75)'); q.addColorStop(.3, 'rgba(255,255,255,.28)'); q.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = q; c.beginPath(); c.moveTo(0, h * .47); c.lineTo(w, 0); c.lineTo(w, h); c.lineTo(0, h * .53); c.fill(); });
const washT = label(128, 128, c => { const r = c.createRadialGradient(64, 64, 2, 64, 64, 62); r.addColorStop(0, 'rgba(255,255,255,.8)'); r.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = r; c.fillRect(0, 0, 128, 128); });
export function ambulance() {
  const g = new T.Group(), u = g.userData, P = M(0xf1f4fa), D = 0x16171d, D2 = 0x2a2e3a, R = 0xe01f2b, Y = M(0xe8ff2e, {glow: .4}), BL = M(0x2f7dff, {glow: 1}), N = {ink: false}, CH = 0xb9c1cf;
  // ---- cab: lower body with a sloping bonnet, open above the belt line so that one looks through the glass at the crew
  W.mesh(g, side([[1.0, .38], [1.0, 1.33], [2.1, 1.33], [2.68, 1.14], [2.86, 1.1, 2.92, .99], [2.99, .8, 2.91, .44], [2.9, .38]], 2.0, .03, .07), P);
  W.mesh(g, side([[.9, 2.29], [.9, 2.4], [1.2, 2.39], [1.4, 2.36, 1.5, 2.27], [1.48, 2.25]], 1.72, 0, .05), P);
  for (const s of [-1, 1]) {
    rod(g, P, [s * .9, 1.36, -2.12], [s * .8, 2.28, -1.46], .05); rod(g, P, [s * .92, 1.36, -1.0], [s * .82, 2.3, -.98], .07); rod(g, D, [s * .8, 2.28, -1.46], [s * .82, 2.3, -.98], .035, N);
    box(g, D, s * .965, 1.405, -1.55, .05, .035, 1.1, .012, N); box(g, 0x8d95a6, s * 1.0, 1.17, -1.22, .03, .05, .2, .012, N); box(g, 0xc3cad8, s * .998, .9, -1.03, .012, .86, .015, .003, N); box(g, 0xc3cad8, s * .998, .95, -2.05, .012, .72, .015, .003, N);
    // swept headlight: dark housing, lens, daylight strip
    box(g, D, s * .74, 1.0, -2.95, .46, .25, .2, .07, {r: [-.18, s * -.26, 0]}); ball(g, M(0xfffbe8, {flat: 1}), s * .67, 1.0, -3.045, .075, .075, .035, N); ball(g, M(0xfffbe8, {flat: 1}), s * .85, 1.0, -3.0, .058, .058, .035, N); box(g, M(0xe9f4ff, {flat: 1}), s * .74, 1.105, -3.02, .4, .022, .03, .008, {ink: false, r: [0, s * -.26, 0]}); box(g, M(0xff9a18, {glow: .7}), s * .95, .93, -2.93, .05, .13, .1, .02, N);
    ball(g, M(0xfffbe8, {flat: 1}), s * .7, .5, -3.1, .05, .05, .025, N);
    // big mirrors on arms
    rod(g, D, [s * .96, 1.5, -1.95], [s * 1.2, 1.56, -1.98], .025, N); box(g, D, s * 1.24, 1.68, -1.98, .2, .42, .13, .05); box(g, 0x9db4d8, s * 1.24, 1.7, -1.91, .15, .32, .01, .02, N);
    // arches
    for (const z of [-2.12, 1.72]) W.mesh(g, new T.TorusGeometry(.46, .05, 8, 24, Math.PI), D, s * .99, .42, z, {r: [0, Math.PI / 2, 0], ink: false});
    wheel(g, s * .9, .41, -2.12, .41, .26, 0xd5dbe6); wheel(g, s * .94, .41, 1.72, .41, .28, 0xd5dbe6); box(g, D, s * .97, .42, -.2, .1, .14, 2.6, .03, N);
    // reflective side of the cab
    for (let i = 0; i < 4; i++) for (let r = 0; r < 2; r++) box(g, (i + r) % 2 ? Y : R, s * 1.0, .79 + r * .13, -1.87 + i * .22 + .1, .008, .13, .22, .002, N);
  }
  // face: chrome grille, bumper with warning stripes, bonnet lettering
  box(g, D, 0, .97, -3.02, .94, .34, .09, .06); for (let i = 0; i < 4; i++) box(g, CH, 0, .86 + i * .075, -3.07, .84, .02, .03, .008, N); cyl(g, CH, 0, .97, -3.085, .1, .03, {r: [Math.PI / 2, 0, 0]}); box(g, R, 0, .97, -3.106, .035, .12, .012, .004, N); box(g, R, 0, .97, -3.106, .12, .035, .012, .004, N);
  box(g, D2, 0, .5, -3.0, 1.96, .3, .22, .08); for (let i = -5; i <= 5; i++) if (Math.abs(i) > 1) box(g, i % 2 ? Y : R, i * .165, .635, -3.075, .12, .07, .05, .01, {ink: false, r: [0, 0, 0]}); W.plate(g, 'HH RD 112', .47, -3.125);
  u.hood = plane(g, tex(1024, 200, (c, w, h) => { c.fillStyle = '#e01f2b'; c.font = '900 118px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('RETTUNGSDIENST', w / 2, h / 2, w * .98); }), 1.5, .3, 0, 1.345, -2.47); u.hood.rotation.set(-Math.PI / 2 - .325, 0, Math.PI);
  // glass: thin tint, sky reflection, wipers
  const SL = Math.atan2(.66, .9), gl = new T.MeshBasicMaterial({map: label(512, 300, (c, w, h) => { const q = c.createLinearGradient(0, 0, 0, h); q.addColorStop(0, 'rgba(40,60,120,.62)'); q.addColorStop(.25, 'rgba(110,130,200,.2)'); q.addColorStop(1, 'rgba(160,150,200,.1)'); c.fillStyle = q; c.fillRect(0, 0, w, h); c.fillStyle = 'rgba(255,255,255,.17)'; for (const [a, b] of [[40, 70], [130, 22], [400, 48]]) { c.beginPath(); c.moveTo(a, h); c.lineTo(a + 90, 0); c.lineTo(a + 90 + b, 0); c.lineTo(a + b, h); c.fill(); } }), transparent: true, side: T.DoubleSide, depthWrite: false});
  u.glass = plane(g, gl, 1.7, 1.13, 0, 1.83, -1.82, 0, 0); u.glass.rotation.set(SL, Math.PI, 0, 'YXZ'); u.glass.rotation.set(-SL + Math.PI, 0, Math.PI);
  u.wipers = [-1, 1].map(s => { const w = new T.Group(); w.position.set(s * .42 + .05, 1.4, -2.16); w.rotation.x = SL; g.add(w); const a = new T.Group(); w.add(a); rod(a, D, [0, 0, 0], [0, .62, 0], .012, N); return a; });
  // cockpit
  const c = u.cockpit = new T.Group(); g.add(c); box(c, D2, 0, 1.45, -1.93, 1.72, .14, .42, .06, N); box(c, D, 0, 1.38, -1.76, 1.72, .2, .16, .05, N); box(c, 0x394054, 0, 1.86, -.99, 1.62, .98, .05, .02, N); box(c, 0xf1f4fa, 0, 2.29, -1.2, 1.55, .03, .5, .01, N);
  for (const s of [-1, 1]) { box(c, D, s * .42, 1.62, -1.07, .52, .62, .13, .07, N); box(c, D, s * .42, 2.03, -1.05, .28, .2, .1, .05, N); box(c, R, s * .42, 1.66, -1.14, .2, .46, .03, .02, N); }
  const st = u.wheel = new T.Group(); st.position.set(-.42, 1.56, -1.72); st.rotation.x = -.75; c.add(st); W.mesh(st, new T.TorusGeometry(.17, .02, 12, 36), D, 0, 0, 0, N); box(st, D2, 0, 0, 0, .3, .05, .03, .015, N);
  u.cv = document.createElement('canvas'); u.cv.width = 640; u.cv.height = 256; u.tex = new T.CanvasTexture(u.cv); u.tex.colorSpace = T.SRGBColorSpace; box(c, D, .05, 1.61, -1.88, .4, .18, .04, .02, {ink: false, r: [-.2, 0, 0]}); plane(c, new T.MeshBasicMaterial({map: u.tex}), .37, .148, .05, 1.614, -1.857, -.2);
  u.mic = new T.Group(); box(u.mic, D, 0, 0, 0, .07, .11, .05, .02); box(u.mic, M(0xff3020, {glow: 1}), .02, .03, -.028, .015, .015, .01, .004, N); g.add(u.mic);
  // ---- box body
  box(g, P, 0, 1.75, .93, 2.16, 2.12, 3.86, .16); box(g, P, 0, 2.74, -1.08, 1.94, .62, .3, .13); for (const s of [-1, 1]) { plane(g, tex(1480, 740, flankT(s)), 3.68, 1.84, s * 1.083, 1.77, .93, 0, s * Math.PI / 2); box(g, CH, s * 1.06, .72, .93, .06, .05, 3.7, .015, N); for (const z of [-.6, 2.4]) box(g, BL, s * 1.07, 2.7, z, .05, .09, .3, .03); }
  plane(g, tex(1024, 220, (c, w, h) => { c.fillStyle = '#e01f2b'; c.font = '900 150px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('NOTFALL 112', w / 2, h / 2 + 6, w * .96); }), 1.6, .34, 0, 2.86, -1.236, 0, Math.PI);
  plane(g, tex(860, 840, (c, w, h) => { c.fillStyle = '#e01f2b'; c.fillRect(0, 0, w, h); c.fillStyle = '#e8ff2e'; for (let i = -6; i < 8; i++) for (const s of [-1, 1]) { c.beginPath(); const x = w / 2 + s * i * 130; c.moveTo(x, h); c.lineTo(x + s * 65, h); c.lineTo(x + s * 465, h * .45); c.lineTo(x + s * 400, h * .45); c.fill(); } c.fillStyle = '#fbfcff'; c.fillRect(0, 0, w, h * .45); c.fillStyle = '#9fbdd6'; c.fillRect(70, 110, 310, 230); c.fillRect(w - 380, 110, 310, 230); c.fillStyle = '#e01f2b'; c.font = '900 78px Inter'; c.textAlign = 'center'; c.fillText('RETTUNGSDIENST', w / 2, 84); c.fillStyle = '#596478'; c.fillRect(w / 2 - 3, 0, 6, h); }), 2.0, 1.95, 0, 1.76, 2.868);
  for (const s of [-1, 1]) box(g, M(0xff2a20, {glow: .8}), s * .98, 1.1, 2.86, .13, .4, .06, .03);
  // ---- lights: glass bar on the cab roof, beacons on the box, grille flashers, sweeping beams, blue shine on the snow and road
  box(g, D, 0, 2.45, -1.32, 1.5, .05, .26, .02); for (const s of [-1, 1]) { box(g, BL, s * .5, 2.54, -1.32, .52, .15, .24, .06); box(g, BL, s * .8, 3.1, -1.0, .3, .2, .3, .09); } box(g, 0xf4f6fa, 0, 2.53, -1.32, .4, .12, .2, .04);
  u.blue = [-1, 1].map(s => { const q = new T.Group(); g.add(q); glow(q, 0x3f8cff, s * .5, 2.56, -1.55, 3.4, .95); glow(q, 0xcfe2ff, s * .5, 2.56, -1.56, .9, 1); glow(q, 0x3f8cff, s * .8, 3.12, -1.2, 2.6, .8); return q; });
  u.low = [-1, 1].map(s => { box(g, BL, s * .3, .78, -3.09, .17, .07, .05, .02); return glow(g, 0x3f8cff, s * .3, .78, -3.2, 1.4, 1); });
  const bm = new T.MeshBasicMaterial({map: beamT, color: 0x4a90ff, transparent: true, opacity: .5, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide, fog: false}); u.beams = [-1, 1].map(s => { const q = new T.Group(); q.position.set(s * .6, 2.6, -1.3); g.add(q); for (const r of [0, Math.PI]) { const m = new T.Mesh(new T.PlaneGeometry(9, 2.4).translate(4.5, 0, 0), bm); m.rotation.y = r; m.rotation.x = .35; q.add(m); } return q; });
  const wm = () => new T.MeshBasicMaterial({map: washT, color: 0x2f74ff, transparent: true, opacity: .6, blending: T.AdditiveBlending, depthWrite: false}); u.wash = [-1, 1].map(s => { const m = plane(g, wm(), 7, 11, s * 2.4, .03, -3.6, -Math.PI / 2); m.renderOrder = 2; return m; });
  u.lamps = [-1, 1].map(s => glow(g, 0xfff2cc, s * .74, 1.0, -3.2, 1.6, .85)); return g;
}
export function radio(u, t, dead) { const c = u.cv.getContext('2d'), on = Math.sin(t * 14) > -.2; c.fillStyle = dead && on ? '#c3121e' : '#0c1730'; c.fillRect(0, 0, 640, 256); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = dead ? '#fff' : '#ff4a48'; c.font = '900 62px Inter'; c.fillText(dead ? 'KEINE ATMUNG' : 'NOTRUF · UNFALL', 320, 78, 600); c.fillStyle = '#ffe14a'; c.font = '900 92px Inter'; c.fillText(dead ? 'NOCH 200 m' : 'NOCH 600 m', 320, 182, 600); u.tex.needsUpdate = true; }
// A nodding dachshund on a crocheted mat: every grandma's car has one
export function dachshund() {
  const g = new T.Group(), B = 0x8a4b22, B2 = 0x6d3817, N = {ink: false}; const m = plane(g, tex(256, 256, (c, w) => { c.translate(w / 2, w / 2); c.fillStyle = '#fbf6ea'; for (let i = 0; i < 16; i++) { c.beginPath(); c.arc(Math.cos(i * Math.PI / 8) * 100, Math.sin(i * Math.PI / 8) * 100, 24, 0, 7); c.fill(); } c.beginPath(); c.arc(0, 0, 100, 0, 7); c.fill(); c.fillStyle = '#d9b9c4'; for (let i = 0; i < 16; i++) { c.beginPath(); c.arc(Math.cos(i * Math.PI / 8) * 84, Math.sin(i * Math.PI / 8) * 84, 8, 0, 7); c.fill(); } }), .34, .34, 0, .004, 0, -Math.PI / 2);
  ball(g, B, 0, .075, .03, .05, .045, .11); for (const s of [-1, 1]) for (const z of [-.05, .1]) ball(g, B2, s * .032, .025, z, .018, .028, .022); ball(g, B, 0, .1, -.06, .035, .05, .035); rod(g, B, [0, .085, .12], [.025, .1, .125], .009);
  const h = g.userData.head = new T.Group(); h.position.set(0, .145, -.075); g.add(h); ball(h, B, 0, .02, -.01, .042, .042, .045); ball(h, B, 0, .005, -.055, .024, .021, .045); ball(h, 0x15110f, 0, .012, -.1, .012, .01, .01, N); for (const s of [-1, 1]) { ball(h, B2, s * .045, .005, .005, .013, .042, .026, {r: [0, 0, s * .2]}); ball(h, 0xffffff, s * .018, .035, -.043, .011, .012, .007, N); ball(h, 0x15110f, s * .018, .035, -.05, .006, .007, .004, N); } return g;
}
const puffT = label(128, 128, g => { const r = g.createRadialGradient(64, 64, 4, 64, 64, 62); r.addColorStop(0, 'rgba(255,255,255,.85)'); r.addColorStop(.55, 'rgba(255,255,255,.4)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
export function wreck() {
  const g = new T.Group(), c = W.car(0x2f73c4, 0, 'OPA 1'); g.add(c); c.userData.lamps[1].visible = false; c.userData.lamps[0].material.opacity = .5;
  box(c, M(0x2a66ae), 0, 1.22, -1.32, 1.5, .05, 1.0, .02, {r: [.72, 0, .06]}); box(c, 0x1a1b22, 0, .82, -1.5, 1.35, .16, 1.0, .04); box(c, 0x8d93a2, .3, .5, -2.3, 1.5, .1, .22, .04, {r: [0, .35, .2]});       // bonnet up, bumper torn
  for (const s of [-1, 1]) box(c, M(0xff2a20, {glow: .5}), s * .72, .8, 2.19, .28, .17, .05, .03); box(c, 0x16171d, 0, .36, 2.2, 1.6, .14, .06, .03);
  // clear rear window: on the back seat lies the present for his wife
  c.traverse(m => { if (m.isMesh && m.material.color?.getHex() === 0x2b3d5c) { m.material = new T.MeshBasicMaterial({color: 0x24324c, transparent: true, opacity: .3, depthWrite: false}); m.castShadow = false; } });
  box(c, 0x2c3040, 0, 1.08, .92, 1.36, .34, .16, .06); for (const s of [-1, 1]) box(c, 0x2c3040, s * .4, 1.3, .92, .3, .16, .1, .05);
  const pr = g.userData.gift = gift(); pr.position.set(0, 1.055, 1.24); pr.rotation.y = Math.PI - .07; pr.scale.setScalar(.74); c.add(pr);
  g.userData.haz = [[-.74, .8, 2.3], [.74, .8, 2.3]].map(a => glow(c, 0xff9a18, ...a, 1.8, 1));
  g.userData.puffs = Array.from({length: 16}, (_, i) => { const s = new T.Sprite(new T.SpriteMaterial({map: puffT, color: 0xb9b6c6, transparent: true, depthWrite: false, fog: false})); s.position.set(0, 1.2, -1.6); c.add(s); return s; });
  const tri = new T.Group(); g.userData.tri = tri; for (let i = 0; i < 3; i++) { const a = i * 2.0944 + Math.PI / 2, b = a + 2.0944; rod(tri, M(0xff3020, {glow: .6}), [Math.cos(a) * .3, Math.sin(a) * .3 + .2, 0], [Math.cos(b) * .3, Math.sin(b) * .3 + .2, 0], .034); rod(tri, M(0xffa04a, {glow: .5}), [Math.cos(a) * .19, Math.sin(a) * .19 + .2, 0], [Math.cos(b) * .19, Math.sin(b) * .19 + .2, 0], .02, {ink: false}); } for (const s of [-1, 1]) rod(tri, 0x2a2c34, [s * .18, .03, -.12], [s * .18, .03, .12], .018); return g;
}
export function smoke(u, t) { u.puffs.forEach((s, i) => { const k = ((t * .32 + i / 16) % 1 + 1) % 1; s.position.set(Math.sin(i * 5 + k * 3) * .3 + k * .7, 1.15 + k * 3.2, -1.6 + Math.sin(i * 3) * .25); s.scale.setScalar(.5 + k * 2.1); s.material.opacity = .62 * Math.min(1, k * 6) * (1 - k); }); }
export function gift() {                                                       // from grandpa's car, for Oma
  const g = new T.Group(); box(g, M(0xd4283a, {glow: .65}), 0, .17, 0, .46, .32, .4, .02); box(g, M(0xe03a4a, {glow: .65}), .015, .35, 0, .5, .08, .44, .02, {r: [0, .03, .05]}); const Y = M(0xffd34a, {glow: .6}); box(g, Y, 0, .17, 0, .075, .33, .41, .008, {ink: false}); box(g, Y, .015, .355, 0, .078, .085, .45, .01, {ink: false, r: [0, .03, .05]});
  for (const s of [-1, 1]) W.mesh(g, new T.TorusGeometry(.07, .022, 8, 24), Y, .015 + s * .075, .43, .02, {s: [1.15, .75, 1], r: [0, s * .4, s * .35]}); ball(g, Y, .015, .42, .02, .032);
  const t = tex(512, 300, (c, w, h) => { c.fillStyle = '#fffaf0'; c.beginPath(); c.roundRect(8, 8, w - 16, h - 16, 34); c.fill(); c.strokeStyle = '#3a2420'; c.lineWidth = 9; c.stroke(); c.fillStyle = '#3a2420'; c.font = '900 76px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('Für meine', w / 2, 78, w * .88); c.font = '900 88px Inter'; c.fillText('liebe Hilde', w / 2, 166, w * .9); c.save(); c.translate(w / 2 + 12, 128); c.scale(.55, .55); c.translate(-w / 2 + 6, 28); c.fillStyle = '#e0283a'; c.beginPath(); c.moveTo(w / 2, 262); c.bezierCurveTo(w / 2 - 92, 205, w / 2 - 50, 158, w / 2, 192); c.bezierCurveTo(w / 2 + 50, 158, w / 2 + 92, 205, w / 2, 262); c.fill(); c.restore(); }); plane(g, t, .4, .234, 0, .19, -.225, .0, Math.PI).rotation.set(.12, Math.PI, .07); return g;
}
export function key() {                                                        // Oma's car key: black fob, steel blade, ring, red heart; origin = ring, front = -z
  const g = new T.Group(), D = 0x1b1d26, ST = M(0xd5dbe6, {glow: .12}), N = {ink: false};
  W.mesh(g, new T.TorusGeometry(.042, .007, 8, 28), ST, 0, 0, 0);
  box(g, D, 0, -.125, 0, .115, .175, .036, .03); box(g, 0x3a3f50, 0, -.125, -.017, .088, .145, .008, .02, N);
  for (const [y, c] of [[-.085, 0xf4f6fa], [-.125, 0xf4f6fa], [-.165, 0xe0283a]]) box(g, M(c, {glow: .2}), 0, y, -.024, .05, .024, .008, .008, N);
  box(g, ST, 0, -.225, 0, .05, .04, .024, .008); box(g, ST, 0, -.315, 0, .034, .17, .012, .004); for (const [y, w] of [[-.29, .018], [-.325, .026], [-.36, .016]]) box(g, ST, .02 + w / 2 - .006, y, 0, w, .02, .012, .003); box(g, 0x8d96a8, -.004, -.31, -.007, .008, .14, .003, .001, N);
  const h = new T.Shape(); h.moveTo(0, -.075); h.bezierCurveTo(-.105, -.005, -.06, .075, 0, .03); h.bezierCurveTo(.06, .075, .105, -.005, 0, -.075); const q = new T.Group(); q.position.set(.1, -.09, .0); q.rotation.z = .5; g.add(q); rod(g, ST, [.03, -.03, 0], [.075, -.055, 0], .005, N);
  W.mesh(q, new T.ExtrudeGeometry(h, {depth: .012, bevelEnabled: true, bevelThickness: .006, bevelSize: .006, bevelSegments: 2}), M(0xe8283c, {glow: .2}), 0, 0, -.006); plane(q, tex(256, 128, c => { c.fillStyle = '#fff'; c.font = '900 92px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('OMA', 128, 68); }), .1, .05, 0, .0, -.0135, 0, Math.PI); return g;
}
export function stretcher() { const g = new T.Group(); box(g, 0xd8202a, 0, .3, .05, .62, .1, 1.95, .04); box(g, 0x9aa0ae, 0, .22, .05, .66, .05, 2.0, .02); box(g, 0xf2f4f8, 0, .38, .78, .44, .09, .3, .04); for (const s of [-1, 1]) for (const z of [-.75, .8]) cyl(g, 0x17171c, s * .28, .09, z, .07, .05, {r: [0, 0, Math.PI / 2]}); return g; }
export function room() {
  const g = new T.Group(), N = {ink: false};
  box(g, 0xcfe3ea, 0, 1.6, 2.1, 9, 4.2, .1, .02, N); box(g, 0xe6eef2, 0, 1.6, -5.5, 9, 4.2, .1, .02, N); for (const s of [-1, 1]) box(g, 0xc3dae3, s * 3.4, 1.6, -1.5, .1, 4.2, 8, .02, N); box(g, 0x9fb7c2, 0, -.05, -1.5, 9, .1, 8, .02, N); box(g, 0x8fc0cc, 0, .62, 2.03, 9, .5, .05, .01, N);
  const sk = label(256, 256, (c, w, h) => { const q = c.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#2b2f66'); q.addColorStop(.7, '#c77f95'); q.addColorStop(1, '#f2c6a0'); c.fillStyle = q; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; for (let i = 0; i < 60; i++) { c.beginPath(); c.arc((i * 73) % 256, (i * 131) % 256, 1.5 + i % 3, 0, 7); c.fill(); } });
  const wn = new T.Mesh(new T.PlaneGeometry(1.15, 1.3), new T.MeshBasicMaterial({map: sk})); wn.position.set(1.75, 2.0, 2.04); wn.rotation.y = Math.PI; g.add(wn); for (const [x, y, a, b] of [[1.75, 2.0, .05, 1.3], [1.75, 2.0, 1.15, .05], [1.75, 2.67, 1.3, .07], [1.75, 1.33, 1.3, .1], [1.14, 2, .07, 1.4], [2.36, 2, .07, 1.4]]) box(g, 0xfafcff, x, y, 2.0, a, b, .05, .01, N);
  // bed, head end at +z
  box(g, 0xf4f7fa, 0, .5, .15, 1.0, .2, 2.3, .06); box(g, 0x8fa3ae, 0, .34, .15, .96, .1, 2.2, .03); box(g, 0xd9b48a, 0, .85, 1.35, 1.06, .75, .08, .05); box(g, 0xd9b48a, 0, .65, -1.02, 1.06, .5, .08, .05);
  box(g, 0xffffff, 0, .92, 1.0, .72, .5, .2, .09, {r: [.5, 0, 0]}); g.userData.cover = box(g, 0x9cc4dc, 0, .7, -.32, 1.04, .26, 1.35, .11); box(g, 0x9cc4dc, 0, .86, -.3, .56, .16, 1.2, .08, N); box(g, 0xf4f8fb, 0, .85, .3, 1.05, .07, .2, .03);
  // monitor
  const m = new T.Group(); m.position.set(-.12, 2.12, 1.93); m.rotation.x = -.12; g.add(m); box(m, 0x2a2e3a, 0, 0, 0, .62, .46, .14, .04); const u = g.userData; u.cv = document.createElement('canvas'); u.cv.width = 512; u.cv.height = 360; u.tex = new T.CanvasTexture(u.cv); u.tex.colorSpace = T.SRGBColorSpace; const sc = new T.Mesh(new T.PlaneGeometry(.54, .38), new T.MeshBasicMaterial({map: u.tex})); sc.position.z = -.075; sc.rotation.y = Math.PI; m.add(sc);
  rod(g, 0xb8c2cc, [.85, 0, 1.6], [.85, 2.2, 1.6], .018); box(g, 0xe8f6ff, .85, 2.05, 1.55, .16, .26, .05, .03); return g;
}
export function ecg(u, t) { const c = u.cv.getContext('2d'); c.fillStyle = '#04120e'; c.fillRect(0, 0, 512, 360); c.strokeStyle = '#3dff9a'; c.lineWidth = 7; c.lineJoin = 'round'; c.beginPath(); for (let x = 0; x < 512; x += 4) { const p = ((x / 512 * 2.2 + Math.floor(t / 2.2) * 2.2) % .85) / .85, y = p < .06 ? Math.sin(p / .06 * Math.PI) * -18 : p > .12 && p < .16 ? -130 * Math.sin((p - .12) / .04 * Math.PI) : p > .16 && p < .2 ? 40 * Math.sin((p - .16) / .04 * Math.PI) : 0; const on = x / 512 <= (t % 2.2) / 2.2; if (!on) break; c.lineTo(x, 190 + y); } c.stroke(); c.fillStyle = '#3dff9a'; c.font = '900 74px Inter'; c.fillText('71', 400, 80); u.tex.needsUpdate = true; }
