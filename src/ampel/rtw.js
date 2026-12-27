// Ambulance from inside (episode 3): origin on the floor, Opa's head towards +z, wall with cupboards at +x
import * as W from './world.js';
const {T, M, ball, box, cyl, rod, glow, label} = W;
export const RX = 400;
export function interior(S) {
const rtw = new T.Group(); rtw.position.set(RX, 0, 0); S.add(rtw); const N = {ink: false}, ru = rtw.userData;
{ const g = rtw, WH = 0xeaf0f7, GR = 0xb9c4d4; box(g, 0x59657c, 0, -.05, .2, 3.4, .1, 5.4, .02, N); box(g, WH, 1.42, 1.2, .2, .08, 2.6, 5.4, .02, N); box(g, 0xf4f7fb, 0, 2.42, .2, 3.4, .08, 5.4, .02, N); box(g, 0xdde6f0, 0, 1.2, -2.1, 3.4, 2.6, .08, .02, N); box(g, 0xdde6f0, 0, 1.2, 2.3, 3.4, 2.6, .08, .02, N);
  box(g, 0xe01f2b, 1.375, .98, .2, .02, .07, 5.2, .005, N); box(g, 0xe8ff2e, 1.375, .9, .2, .02, .05, 5.2, .005, N);
  for (let i = 0; i < 5; i++) { const z = -1.55 + i * .82; if (i === 1 || i === 2) continue; box(g, 0xf7faff, 1.24, 1.98, z, .34, .56, .76, .04); box(g, 0x8fb6d8, 1.06, 1.98, z, .015, .4, .6, .03, N); box(g, GR, 1.05, 1.76, z, .02, .03, .2, .01, N); }
  // window: night, passing blue light
  const sk = label(512, 300, (c, a, b) => { const q = c.createLinearGradient(0, 0, 0, b); q.addColorStop(0, '#2b2f66'); q.addColorStop(.62, '#d98a98'); q.addColorStop(.64, '#e8e6f4'); q.addColorStop(1, '#b9bcd6'); c.fillStyle = q; c.fillRect(0, 0, a, b); c.fillStyle = '#2f4a48'; for (let i = 0; i < 9; i++) { const x = i * 64 + (i % 3) * 12, y = 205, h = 80 + (i * 37) % 50; c.beginPath(); c.moveTo(x - 26, y); c.lineTo(x, y - h); c.lineTo(x + 26, y); c.fill(); } }); sk.wrapS = T.RepeatWrapping; ru.sky = sk;
  const wn = new T.Mesh(new T.PlaneGeometry(1.42, .62), new T.MeshBasicMaterial({map: sk})); wn.position.set(1.37, 1.98, -.32); wn.rotation.y = -Math.PI / 2; g.add(wn); for (const [y, z, h, d] of [[2.31, -.32, .06, 1.54], [1.65, -.32, .06, 1.54], [1.98, -1.05, .7, .06], [1.98, .41, .7, .06]]) box(g, 0x9aa6b8, 1.35, y, z, .06, h, d, .02);
  ru.flash = glow(g, 0x3f86ff, 1.3, 2.0, -.3, 2.2, .7);
  // heart monitor on its arm, oxygen, infusion, seat of the companion
  const m = new T.Group(); m.position.set(1.12, 1.52, .55); m.rotation.y = -Math.PI / 2 - .12; g.add(m); box(m, 0x2a2e3a, 0, 0, -.06, .54, .42, .12, .04); box(m, 0xe0a020, 0, .235, -.06, .3, .04, .06, .015); ru.cv = document.createElement('canvas'); ru.cv.width = 512; ru.cv.height = 360; ru.tex = new T.CanvasTexture(ru.cv); ru.tex.colorSpace = T.SRGBColorSpace; const sc = new T.Mesh(new T.PlaneGeometry(.47, .34), new T.MeshBasicMaterial({map: ru.tex})); sc.position.z = .003; m.add(sc);
  rod(g, GR, [.95, 2.4, 1.32], [.95, 1.95, 1.32], .012); box(g, 0xe8f6ff, .95, 1.84, 1.32, .06, .28, .18, .04); for (const z of [-1.25, -1.0]) { cyl(g, 0x3b8fd0, 1.24, .62, z, .1, .7); cyl(g, 0xe8eef6, 1.24, 1.0, z, .06, .1); } box(g, 0x3a4152, 1.12, .5, .95, .42, .12, .5, .05); box(g, 0x3a4152, 1.3, .85, .95, .1, .6, .48, .05); }
return rtw; }
