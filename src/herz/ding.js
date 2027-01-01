// Folge 13: police motorcycle, helmets, corridor in front of the operating theatre.
import * as W from './world.js';
const {T, M, ball, box, cyl, rod, mesh, glow, label} = W, V = (...a) => new T.Vector3(...a), N = {ink: false}, DK = 0x1b1d26;
const pic = (p, w0, h0, W0, H0, f, x, y, z, r = [0, 0, 0]) => { const m = new T.Mesh(new T.PlaneGeometry(w0, h0), new T.MeshBasicMaterial({map: label(W0, H0, f), transparent: true})); m.position.set(x, y, z); m.rotation.set(...r); p.add(m); return m; };
export const helmet = (p, c, c2) => { const g = new T.Group(); p.userData.head.add(g); g.position.set(0, .025, .012); g.rotation.x = .52; mesh(g, new T.SphereGeometry(.222, 44, 26, 0, Math.PI * 2, 0, 1.72), c, 0, 0, 0); mesh(g, new T.TorusGeometry(.2195, .012, 10, 60), DK, 0, -.033, 0, {r: [Math.PI / 2, 0, 0]}); const st = mesh(g, new T.TorusGeometry(.2235, .016, 8, 40, Math.PI), c2, 0, 0, 0, {r: [0, Math.PI / 2, 0], ink: false}); st.scale.set(1, 1, 2.2); return g; };
// front = -z. Hips of the rider at y .8, z 0; pillion at z .74; open top case at z 1.12. userData: wheels, blue (glows), lid
export function polizeirad() {
  const g = new T.Group(), u = g.userData, C = 0xc3cad8, F = M(0xf4f7fc, {soft: 1}), B = 0x1f55c0, Y = M(0xe4ff2a, {glow: .35}); u.wheels = [-.98, .98].map(z => { const q = new T.Group(); q.position.set(0, .33, z); g.add(q); mesh(q, new T.TorusGeometry(.265, .072, 14, 44), 0x17181e, 0, 0, 0, {r: [0, Math.PI / 2, 0]}); for (let i = 0; i < 9; i++) { const a = i * .698; rod(q, 0xd5dbe6, [0, 0, 0], [0, Math.cos(a) * .22, Math.sin(a) * .22], .011, N); } cyl(q, 0xb9c0cf, 0, 0, 0, .05, .14, {r: [0, 0, Math.PI / 2]}); return q; });
  for (const s of [-1, 1]) { rod(g, C, [s * .09, .33, -.98], [s * .09, .95, -.62], .028); rod(g, C, [s * .1, .3, .98], [s * .1, .56, .3], .024); rod(g, DK, [s * .06, 1.02, -.56], [s * .3, 1.12, -.36], .018); rod(g, 0x17181e, [s * .27, 1.115, -.385], [s * .4, 1.13, -.3], .025); rod(g, C, [s * .2, .27, -.1], [s * .2, .29, 1.1], .05); rod(g, 0x17181e, [s * .12, .3, -.3], [s * .32, .3, -.3], .022); rod(g, 0x17181e, [s * .12, .33, .5], [s * .32, .33, .5], .022);
    box(g, F, s * .33, .55, 1.0, .2, .36, .52, .06); box(g, B, s * .435, .6, 1.0, .012, .1, .5, .004, N); box(g, Y, s * .435, .49, 1.0, .012, .07, .5, .004, N); pic(g, .44, .1, 440, 100, (c, a, h) => { c.fillStyle = '#fff'; c.font = '900 92px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('POLIZEI', a / 2, h / 2 + 6, a - 10); }, s * .444, .6, 1.0, [0, s * Math.PI / 2, 0]);
    ball(g, F, s * .16, .68, -.52, .1, .24, .3, {r: [.35, 0, 0]}); box(g, B, s * .245, .7, -.5, .02, .09, .3, .01, {ink: false, r: [.3, 0, 0]}); rod(g, DK, [s * .2, 1.05, -.6], [s * .34, 1.2, -.62], .012, N); ball(g, F, s * .36, 1.22, -.62, .065, .045, .03); }
  box(g, 0x3c4150, 0, .43, .05, .26, .32, .62, .05); for (let i = 0; i < 4; i++) box(g, 0x8f98ae, 0, .36 + i * .055, .02, .31, .02, .5, .006, N);
  ball(g, F, 0, .76, -.32, .17, .13, .28); box(g, B, 0, .765, -.32, .345, .03, .3, .01, N); ball(g, DK, 0, .72, .05, .18, .06, .26); ball(g, DK, 0, .76, .66, .17, .06, .3);
  ball(g, F, 0, .95, -.72, .19, .2, .13); ball(g, M(0xfff6d8, {flat: 1}), 0, .95, -.835, .11, .085, .03, N); const gm = new T.Mesh(new T.PlaneGeometry(.36, .3), new T.MeshBasicMaterial({color: 0xbfe0ff, transparent: true, opacity: .3, side: T.DoubleSide, depthWrite: false})); gm.position.set(0, 1.24, -.66); gm.rotation.x = -.45; g.add(gm);
  mesh(g, new T.TorusGeometry(.35, .055, 10, 26, Math.PI * .5), F, 0, .33, -.98, {r: [0, Math.PI / 2, .8]}); mesh(g, new T.TorusGeometry(.35, .06, 10, 26, Math.PI * .7), F, 0, .33, .98, {r: [0, Math.PI / 2, 0]});
  // open top case, a size too small
  for (const [x, z, a, b] of [[0, .99, .38, .03], [0, 1.27, .38, .03], [-.175, 1.13, .03, .3], [.175, 1.13, .03, .3]]) box(g, F, x, .94, z, a, .2, b, .01); box(g, DK, 0, .855, 1.13, .36, .03, .3, .01); u.lid = new T.Group(); u.lid.position.set(0, 1.05, 1.28); g.add(u.lid); box(u.lid, F, 0, .0, -.15, .39, .06, .31, .025); box(u.lid, B, 0, .032, -.15, .3, .008, .06, .003, N);
  box(g, M(0xff2a20, {glow: .8}), 0, .74, 1.3, .16, .07, .04, .015); W.plate(g, 'P 110', .52, 1.36, true); u.lamp = glow(g, 0xfff2cc, 0, .95, -.88, 1.1, .8);
  u.blue = [[-.3, 1.02, -.66], [.3, 1.02, -.66], [-.26, 1.32, 1.24]].map(([x, y, z], i) => { if (i > 1) rod(g, DK, [x, .9, z], [x, 1.28, z], .012, N); ball(g, M(0x2f8dff, {glow: 1}), x, y, z, .05, .06, .05); return glow(g, 0x3f8dff, x, y, z, 1.5, 1); });
  return g;
}
// name of the hospital: big green MHH, below it the full name
const mhh = (c, a, h) => { c.fillStyle = '#ffffff'; c.beginPath(); c.roundRect(4, 4, a - 8, h - 8, 26); c.fill(); c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#0d7a5f'; c.font = `900 ${h * .5}px Inter`; c.fillText('MHH HANNOVER', a / 2, h * .36, a * .92); c.fillStyle = '#39404f'; c.font = `800 ${h * .2}px Inter`; c.fillText('Medizinische Hochschule Hannover', a / 2, h * .77, a * .9); };
// the hospital from outside, entrance at z = 0, seen from +z. userData: leaf(k) opens the sliding doors
export function klinik() {
  const g = new T.Group(), u = g.userData, WA = 0xe9eef2, GL = 0x7fb0d2, R = 0xd2222c;
  box(g, 0x6d7482, 0, -.05, 12, 60, .1, 26, .01, N); box(g, 0xb9c2c9, 0, .02, 1.1, 26, .1, 2.2, .01, N); box(g, 0x8fc46a, 0, -.06, 40, 90, .1, 32, .01, N); for (let i = -4; i < 5; i++) box(g, 0xf4f6f8, i * 2.9, .005, 13.5, .1, .01, 4, .003, N);
  box(g, WA, 0, 6.2, -3.2, 26, 6.6, 6, .03); for (const s of [-1, 1]) box(g, WA, s * 7.3, 1.5, -3.2, 11.4, 3.1, 6, .03); box(g, 0xcfe3e4, 0, 1.5, -2.6, 3.4, 3.1, .1, .01, N); box(g, 0xffffff, 0, 9.55, -3.2, 26.4, .2, 6.4, .03);
  for (const y of [4.25, 8.3]) for (let i = -5; i < 6; i++) { box(g, 0xffffff, i * 2.1, y, -.2, 1.62, 1.3, .1, .02, N); box(g, GL, i * 2.1, y, -.16, 1.44, 1.12, .1, .01, N); box(g, 0xffffff, i * 2.1, y, -.1, .05, 1.12, .03, .005, N); }
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { box(g, 0xffffff, s * (3.2 + i * 2.1), 1.6, -.2, 1.62, 1.5, .1, .02, N); box(g, GL, s * (3.2 + i * 2.1), 1.6, -.16, 1.44, 1.32, .1, .01, N); }
  pic(g, 5.0, 1.35, 1500, 405, mhh, 0, 6.3, .02);
  box(g, R, 0, 3.0, 1.0, 4.2, .5, 2.4, .04); pic(g, 3.7, .42, 1480, 168, (c, a, h) => { c.fillStyle = '#fff'; c.font = '900 150px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('NOTAUFNAHME', a / 2, h / 2 + 8, a - 20); }, 0, 3.0, 2.215); for (const s of [-1, 1]) rod(g, 0xdfe5ea, [s * 1.95, 0, 2.0], [s * 1.95, 2.8, 2.0], .07);
  box(g, M(0xffffff, {flat: 1}), 0, 2.74, 1.0, 2.6, .03, .5, .01, N);
  u.doors = [-1, 1].map(s => { const d = new T.Group(); d.position.set(s * .78, 0, -.1); g.add(d); const q = new T.Mesh(new T.BoxGeometry(1.5, 2.5, .05), new T.MeshBasicMaterial({color: 0xbfe2f2, transparent: true, opacity: .55})); q.position.y = 1.3; d.add(q); for (const x of [-.74, .74]) box(d, 0x8b98a4, x, 1.3, 0, .06, 2.55, .08, .01, N); return {s, d}; }); u.leaf = k => u.doors.forEach(q => q.d.position.x = q.s * (.78 + 1.0 * k));
  for (let i = 0; i < 16; i++) { const x = -26 + i * 3.5 + Math.sin(i * 5) * .8, z = 27 + 3 * Math.sin(i * 2.3), k = 1 + .25 * Math.sin(i * 7); cyl(g, 0x7a5a42, x, .7 * k, z, .16, 1.4 * k); ball(g, i % 3 ? 0x4f9a4e : 0x63ab55, x, 2.5 * k, z, 1.25 * k, 1.5 * k, 1.25 * k); }
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) ball(g, 0x4f9a4e, s * (2.9 + i * .95), .42, .75, .55, .45, .42);
  return g;
}
// corridor along z, doors of the theatre at z = 0 (seen from -z), 3.6 m wide. userData: leaf(k) 0..1 opens the doors, lamp(on)
export function flur() {
  const g = new T.Group(), u = g.userData, WA = 0xdcebec, F = 0xa9c4c6, D = 0x3f9f97;
  box(g, F, 0, -.05, -4, 5, .1, 12, .01, N); box(g, 0xf4f8f8, 0, 3.05, -2, 5, .1, 16, .01, N); for (const s of [-1, 1]) { box(g, WA, s * 2.05, 1.5, -4, .1, 3.2, 12, .01, N); box(g, D, s * 1.99, .95, -4, .04, .14, 12, .01, N); box(g, 0x7fa9a8, s * 1.99, .1, -4, .04, .2, 12, .01, N); box(g, WA, s * 1.62, 1.5, .05, .84, 3.2, .16, .01, N); box(g, 0xf6fafa, s * 1.18, 1.15, -.02, .08, 2.34, .2, .02); }
  box(g, WA, 0, 2.7, .05, 2.5, .8, .16, .01, N); box(g, 0xf6fafa, 0, 2.32, -.02, 2.44, .08, .2, .02); box(g, WA, 0, 1.5, -9.9, 5, 3.2, .1, .01, N); box(g, 0xcfe3e4, 0, 1.5, 3.4, 5, 3.2, .1, .01, N); box(g, 0xbfd6d8, 0, -.04, 2, 5, .1, 3, .01, N);
  for (const s of [-1, 1]) box(g, 0xcfe3e4, s * 2.1, 1.5, 1.7, .1, 3.2, 3.5, .01, N);
  for (let i = 0; i < 4; i++) box(g, M(0xffffff, {flat: 1}), 0, 2.99, -1.5 - i * 2.4, 1.3, .03, .5, .01, N);
  u.doors = [-1, 1].map(s => { const d = new T.Group(); d.position.set(s * 1.13, 0, 0); g.add(d); box(d, M(0x5fb8ae, {soft: 1}), -s * .56, 1.13, 0, 1.11, 2.24, .07, .02); box(d, 0xc9d6da, -s * .56, .28, -.04, 1.0, .4, .01, .004, N); mesh(d, new T.TorusGeometry(.17, .022, 10, 36), 0xf4f8f8, -s * .56, 1.62, -.04, N); const w = new T.Mesh(new T.CircleGeometry(.165, 30), new T.MeshBasicMaterial({color: 0xeafaff})); w.position.set(-s * .56, 1.62, -.041); w.rotation.y = Math.PI; d.add(w); box(d, 0x9fb0b6, -s * .98, 1.1, -.06, .035, .34, .03, .01, N); return {s, d}; });
  u.leaf = k => u.doors.forEach(q => q.d.rotation.y = q.s * -1.45 * k);
  const sign = (bg, fg) => new T.MeshBasicMaterial({map: label(700, 220, (c, a, h) => { c.fillStyle = bg; c.fillRect(0, 0, a, h); c.fillStyle = fg; c.font = '900 150px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('OP', a / 2, h / 2 + 8); })}), on = sign('#e0202c', '#ffffff'), off = sign('#1f9d62', '#ffffff'); box(g, 0x2a2e3a, 0, 2.62, -.08, .96, .34, .08, .02); const m = new T.Mesh(new T.PlaneGeometry(.9, .28), on); m.position.set(0, 2.62, -.125); m.rotation.y = Math.PI; g.add(m); const gl = glow(g, 0xff3030, 0, 2.62, -.2, 1.7, .7); u.lamp = q => { m.material = q ? on : off; gl.material.color.setHex(q ? 0xff3030 : 0x40e090); };
  u.sign = pic(g, 2.3, .62, 1150, 310, mhh, 0, 2.3, -9.83);
  for (const z of [-2.1, -2.82]) { box(g, 0x4a8fc0, 1.62, .46, z, .5, .06, .56, .03); box(g, 0x4a8fc0, 1.87, .82, z, .06, .56, .56, .03); rod(g, 0x8d9aa4, [1.62, .4, z], [1.62, 0, z], .02); }
  // chairs along the wall at -x (they look to +x)
  for (let i = 0; i < 3; i++) { const z = -1.5 - i * .72; box(g, 0x4a8fc0, -1.62, .46, z, .5, .06, .56, .03); box(g, 0x4a8fc0, -1.87, .82, z, .06, .56, .56, .03); } rod(g, 0x8d9aa4, [-1.62, .4, -1.2], [-1.62, .4, -3.2], .02); for (const z of [-1.3, -3.1]) rod(g, 0x8d9aa4, [-1.62, .4, z], [-1.62, 0, z], .02);
  return g;
}
