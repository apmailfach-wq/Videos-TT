// Things only this film needs: ambulance, crashed car, smoke, handbag, stretcher, hospital room.
import * as W from './world.js';
const {T, M, ball, box, cyl, rod, glow, label, side, wheel} = W;
const V = (...a) => new T.Vector3(...a);
function text(p, s, w, h, x, y, z, ry, col = '#c8141c', bg) { const t = label(1024, Math.round(1024 * h / w), (c, W1, H1) => { if (bg) { c.fillStyle = bg; c.fillRect(0, 0, W1, H1); } c.fillStyle = col; c.font = `900 ${H1 * .8}px Inter`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s, W1 / 2, H1 * .54, W1 * .96); }); const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({map: t, transparent: true})); m.position.set(x, y, z); m.rotation.y = ry; p.add(m); return m; }
export function ambulance() {
  const g = new T.Group(), P = M(0xd9dfea), D = 0x16171d, R = 0xd8202a, Y = M(0xe4ff3a, {glow: .35});
  W.mesh(g, side([[-2.95, .42], [-3.0, 1.05, -2.8, 1.16], [-2.2, 1.3], [-1.4, 2.25, -1.2, 2.32], [2.7, 2.36], [2.8, .36], [-2.95, .34]], 2.02, 0, .08), P);
  box(g, P, 0, 1.75, .85, 2.16, 1.95, 3.85, .12);                                                          // box body
  box(g, M(0x24324c), 0, 1.8, -1.84, 1.74, 1.04, .05, .06, {r: [.71, 0, 0]});
  for (const s of [-1, 1]) {
    box(g, M(0x24324c), s * 1.015, 1.75, -1.35, .03, .55, .5, .05, {ink: false});
    box(g, R, s * 1.09, 1.35, .85, .02, .34, 3.7, .005, {ink: false}); box(g, Y, s * 1.09, 1.02, .85, .02, .22, 3.7, .005, {ink: false}); box(g, R, s * 1.02, 1.0, -1.85, .02, .28, 1.5, .005, {ink: false});
    text(g, 'RETTUNGSDIENST', 3.1, .4, s * 1.105, 1.95, .85, s * Math.PI / 2); text(g, '112', .9, .5, s * 1.105, 2.36, 1.9, s * Math.PI / 2);
    box(g, M(0xfff6d8, {flat: 1}), s * .74, .82, -2.99, .36, .22, .08, .05); box(g, D, s * 1.16, 1.6, -1.85, .16, .34, .12, .04);
    wheel(g, s * .92, .4, -1.95, .4, .26); wheel(g, s * .92, .4, 1.7, .4, .26); box(g, M(0xff2a20, {glow: .8}), s * .92, 1.0, 2.8, .16, .4, .06, .03);
  }
  box(g, D, 0, .74, -3.0, .9, .2, .08, .04); box(g, 0x9aa0ae, 0, .46, -3.0, 1.9, .16, .12, .05); box(g, R, 0, 1.12, -2.75, 1.5, .02, .3, .01, {ink: false, r: [.1, 0, 0]});
  text(g, 'RETTUNGSDIENST', 1.75, .24, 0, 2.52, -1.085, Math.PI); text(g, 'RETTUNGSDIENST', 1.7, .24, 0, 2.3, 2.79, 0);
  g.userData.blue = [-1, 1].map(s => { box(g, M(0x2f7dff, {glow: 1}), s * .68, 2.82, -.75, .55, .2, .34, .08); return glow(g, 0x3f8cff, s * .68, 2.86, -1.0, 5, 1); });
  g.userData.low = [-1, 1].map(s => { box(g, M(0x2f7dff, {glow: 1}), s * .3, .95, -3.02, .16, .07, .05, .02); return glow(g, 0x3f8cff, s * .3, .95, -3.15, 1.6, 1); });
  g.userData.lamps = [-1, 1].map(s => glow(g, 0xfff2cc, s * .74, .82, -3.2, 2.2, .9)); return g;
}
const puffT = label(128, 128, g => { const r = g.createRadialGradient(64, 64, 4, 64, 64, 62); r.addColorStop(0, 'rgba(255,255,255,.85)'); r.addColorStop(.55, 'rgba(255,255,255,.4)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
export function wreck() {
  const g = new T.Group(), c = W.car(0x2f73c4, 0, 'OPA 1'); g.add(c); c.userData.lamps[1].visible = false; c.userData.lamps[0].material.opacity = .5;
  box(c, M(0x2a66ae), 0, 1.22, -1.32, 1.5, .05, 1.0, .02, {r: [.72, 0, .06]}); box(c, 0x1a1b22, 0, .82, -1.5, 1.35, .16, 1.0, .04); box(c, 0x8d93a2, .3, .5, -2.3, 1.5, .1, .22, .04, {r: [0, .35, .2]});       // bonnet up, bumper torn
  for (const s of [-1, 1]) box(c, M(0xff2a20, {glow: .5}), s * .72, .8, 2.19, .28, .17, .05, .03); box(c, 0x16171d, 0, .36, 2.2, 1.6, .14, .06, .03);
  const cr = label(512, 256, (k, w, h) => { k.strokeStyle = 'rgba(235,245,255,.85)'; k.lineWidth = 3; for (let i = 0; i < 13; i++) { const a = i / 13 * 6.283; k.beginPath(); k.moveTo(300, 120); let x = 300, y = 120; for (let j = 1; j < 5; j++) { x += Math.cos(a + Math.sin(i * 7 + j) * .4) * 45; y += Math.sin(a + Math.sin(i * 7 + j) * .4) * 30; k.lineTo(x, y); } k.stroke(); } });
  const m = new T.Mesh(new T.PlaneGeometry(1.2, .55), new T.MeshBasicMaterial({map: cr, transparent: true})); m.position.set(0, 1.27, 1.98); m.rotation.x = -.75; c.add(m);
  g.userData.haz = [[-.74, .8, 2.3], [.74, .8, 2.3]].map(a => glow(c, 0xff9a18, ...a, 1.8, 1));
  g.userData.puffs = Array.from({length: 16}, (_, i) => { const s = new T.Sprite(new T.SpriteMaterial({map: puffT, color: 0xb9b6c6, transparent: true, depthWrite: false, fog: false})); s.position.set(0, 1.2, -1.6); c.add(s); return s; });
  const tri = new T.Group(); g.userData.tri = tri; for (let i = 0; i < 3; i++) { const a = i * 2.094 + .5236, b = a + 2.094; rod(tri, M(0xff3020, {glow: .6}), [Math.cos(a) * .3, Math.sin(a) * .3 + .2, 0], [Math.cos(b) * .3, Math.sin(b) * .3 + .2, 0], .032); } return g;
}
export function smoke(u, t) { u.puffs.forEach((s, i) => { const k = ((t * .32 + i / 16) % 1 + 1) % 1; s.position.set(Math.sin(i * 5 + k * 3) * .3 + k * .7, 1.15 + k * 3.2, -1.6 + Math.sin(i * 3) * .25); s.scale.setScalar(.5 + k * 2.1); s.material.opacity = .62 * Math.min(1, k * 6) * (1 - k); }); }
export function bag() { const g = new T.Group(); box(g, 0x7a2a3c, 0, .13, 0, .36, .25, .15, .05); box(g, 0x5e1f2e, 0, .2, -.077, .37, .12, .02, .02); ball(g, 0xf2c94c, 0, .16, -.095, .022); W.mesh(g, new T.TorusGeometry(.11, .012, 8, 24, Math.PI), 0x5e1f2e, 0, .25, 0); return g; }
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
