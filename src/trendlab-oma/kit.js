// Ink-and-paint toolkit + the two characters. All shapes: wobbly ink outline, flat paint, automatic cel shade + rim light.
const cv = document.getElementById('c'); let g = cv.getContext('2d'); let D;
const INK = '#2a1420', TAU = Math.PI * 2;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, ss = k => (k = cl(k), k * k * (3 - 2 * k));
const back = k => (k = cl(k), 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2), out3 = k => 1 - (1 - cl(k)) ** 3;
const mix = (a, b, k) => Array.isArray(a) ? a.map((v, i) => mix(v, b[i], k)) : typeof a === 'number' ? lerp(a, b, k) : k > .5 ? b : a;
// keyframes that hold: [[time, value], ...]; each change takes d seconds with a little overshoot
function key(t, ks, d = .22, ez = back) { let i = 0; while (i + 1 < ks.length && ks[i + 1][0] <= t) i++; return i ? mix(ks[i - 1][1], ks[i][1], ez((t - ks[i][0]) / d)) : ks[0][1]; }
const rnd = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
let seed = 0, boil = 0, wob = 1.6;
const J = p => { seed++; return [p[0] + (rnd(seed * 3.1 + boil * 17) - .5) * 2 * wob, p[1] + (rnd(seed * 5.7 + boil * 31) - .5) * 2 * wob]; };
function spline(P, pts, closed) {
  const n = pts.length, q = i => closed ? pts[(i + n) % n] : pts[cl(i, 0, n - 1)];
  P.moveTo(...pts[0]);
  for (let i = 0; i < (closed ? n : n - 1); i++) { const a = q(i - 1), b = q(i), c = q(i + 1), d = q(i + 2); P.bezierCurveTo(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, c[0], c[1]); }
  if (closed) P.closePath(); return P;
}
const blob = pts => spline(new Path2D, pts.map(J), 1), curve = pts => spline(new Path2D, pts.map(J), 0);
const poly = pts => { const P = new Path2D; pts.map(J).forEach((p, i) => i ? P.lineTo(...p) : P.moveTo(...p)); P.closePath(); return P; };
const ell = (x, y, a, b = a, n = 10, r = 0) => blob(Array.from({ length: n }, (_, i) => { const u = i / n * TAU, c = Math.cos(u) * a, s = Math.sin(u) * b; return [x + c * Math.cos(r) - s * Math.sin(r), y + c * Math.sin(r) + s * Math.cos(r)]; }));
const rr = (x, y, w, h, r) => { const P = new Path2D; P.roundRect(x, y, w, h, r); return P; };
const at = (x, y, r, s, f) => { g.save(); g.translate(x, y); g.rotate(r); Array.isArray(s) ? g.scale(...s) : g.scale(s, s); f(); g.restore(); };
function ink(P, w = 7, c = INK) { g.lineWidth = w; g.strokeStyle = c; g.lineCap = g.lineJoin = 'round'; g.stroke(P); }
function paint(P, fill, { lw = 8, sh = .26, dx = 26, dy = 22, rim = .35, deco } = {}) {
  g.fillStyle = fill; g.fill(P); g.save(); g.clip(P); deco && deco();
  if (sh) { const G = g.createLinearGradient(-60, -260, 60, 380); G.addColorStop(0, 'rgba(255,244,200,.24)'); G.addColorStop(.45, 'rgba(255,200,160,0)'); G.addColorStop(1, 'rgba(66,16,110,.3)'); g.fillStyle = G; g.fillRect(-900, -900, 1800, 1800); }
  const cut = (x, y) => { const Q = new Path2D; Q.rect(-3000, -3000, 6000, 6000); Q.addPath(P, new DOMMatrix([1, 0, 0, 1, x, y])); return Q; };
  if (sh) { g.fillStyle = `rgba(72,20,92,${sh})`; g.fill(cut(-dx, -dy), 'evenodd'); }
  if (rim) { g.fillStyle = `rgba(255,236,190,${rim})`; g.fill(cut(9, 9), 'evenodd'); }
  g.restore(); lw && ink(P, lw);
}
// limb: outlined tube through points
function tube(pts, w, c, { lw = 8, shade = 1 } = {}) {
  const P = curve(pts); ink(P, w + lw * 2, INK); ink(P, w, c);
  if (shade) { g.save(); g.translate(w * .2, w * .16); g.globalAlpha = .2; ink(P, w * .58, '#48145c'); g.restore(); g.save(); g.translate(-w * .2, -w * .2); g.globalAlpha = .28; ink(P, w * .13, '#fff0c8'); g.restore(); }
}
const SKIN = { boy: '#f7bd94', oma: '#f3bfa2' };
// hand, wrist at 0,0, fingers towards -y. s>0: thumb on the left
function hand(kind, skin, nail) {
  const f = (pts, w = 30) => { tube(pts, w, skin, { lw: 6, shade: 0 }); if (nail) { const a = pts.at(-1), b = pts.at(-2), r = Math.atan2(a[1] - b[1], a[0] - b[0]); g.fillStyle = nail; g.fill(ell(a[0] + Math.cos(r) * 4, a[1] + Math.sin(r) * 4, 11, 8, 8, r)); } };
  const palm = () => { const P = blob([[-34, 14], [-44, -36], [-30, -74], [10, -80], [42, -66], [44, -20], [32, 14]]); g.fillStyle = skin; g.fill(P); ink(P, 6); g.save(); g.clip(P); g.fillStyle = 'rgba(72,20,92,.16)'; g.fillRect(8, -90, 60, 120); g.restore(); };
  if (kind === 'open') { f([[36, -56], [60, -100], [70, -126]], 25); f([[18, -68], [28, -125], [32, -152]]); f([[-4, -70], [-8, -132], [-8, -160]]); f([[-24, -62], [-42, -114], [-48, -140]]); palm(); f([[-28, -12], [-70, -36], [-92, -62]]); }
  if (kind === 'snapA') { f([[-18, -64], [-20, -122], [-4, -152]], 28); palm(); f([[38, -56], [56, -74], [32, -38]], 25); f([[22, -68], [36, -92], [14, -48]], 28); f([[2, -68], [-6, -122], [-50, -128]], 31); f([[-28, -12], [-70, -60], [-58, -112]], 33); }
  if (kind === 'snapB') { f([[-20, -62], [-36, -122], [-44, -164]], 29); palm(); f([[38, -56], [54, -74], [30, -36]], 25); f([[22, -68], [36, -94], [12, -42]], 28); f([[2, -68], [12, -100], [-8, -38]], 30); f([[-28, -10], [-76, -30], [-112, -56]], 33); }
  if (kind === 'point') { f([[-8, -62], [-12, -126], [-14, -164]]); palm(); f([[36, -58], [50, -72], [26, -34]], 25); f([[16, -66], [26, -82], [6, -36]], 28); f([[-30, -12], [-50, -52], [-8, -56]], 30); }
  if (kind === 'fist') { palm(); f([[36, -58], [52, -66], [26, -32]], 25); f([[18, -70], [30, -78], [6, -38]], 28); f([[-4, -74], [4, -80], [-16, -42]], 29); f([[-32, -10], [-54, -36], [-24, -58]], 30); }
  if (kind === 'grip') { for (let i = 0; i < 4; i++) f([[34, -12 - i * 27], [4, -14 - i * 27], [-26, -14 - i * 27]], 25); }
}
function arm(a, w, c, cuff, skin, nail, hs = 1, prop) {                // a = [shoulder, elbow, wrist, angle, kind, flip]
  const [s, e, h, r, kind, flip = 1] = a; tube([s, e, h], w, c);
  const d = Math.atan2(h[1] - e[1], h[0] - e[0]);
  at(h[0], h[1], r, [hs * flip, hs], () => { prop && prop(0); hand(kind, skin, nail); prop && prop(1); });
  if (cuff) at(h[0], h[1], d, 1, () => { paint(rr(-26, -w * .6, 32, w * 1.2, 14), cuff, { lw: 7, dx: 6, dy: 14 }); });
}
// visemes: o open, w width, r roundness
function viseme(who, t) {
  for (const l of D.lines) if (l.who === who && t > l.start - .02 && t < l.end + .05) {
    const e = D.env[Math.floor(t * 60)] || 0; let ch = 'e';
    for (const [w, a, b] of l.words) if (t >= a - .03 && t <= b + .09) { const s = w === '1962.' ? 'neunzehnhundertzweiundsechzig' : w.toLowerCase().replace(/[^a-zäöüß]/g, ''); ch = s[cl(Math.floor((t - a) / Math.max(.08, b - a) * s.length), 0, s.length - 1)] || 'e'; }
    if ('mbp'.includes(ch)) return [0, .8, 0];
    const v = 'aä'.includes(ch) ? [1, 1, .1] : 'oöuüw'.includes(ch) ? [.75, .55, 1] : 'eiy'.includes(ch) ? [.55, 1.15, 0] : [.42, .95, .1];
    return [v[0] * ss(e * 3.2), v[1], v[2]];
  }
  return [0, 1, 0];
}
function mouth(x, y, W, [o, w, r], mood, { old } = {}) {
  W *= lerp(1, w, .7) * 1.1; const H = W * 1.12 * o, c = mood * W * .28;
  if (o < .07) { ink(curve([[x - W, y - c], [x - W * .4, y + c * .5], [x + W * .4, y + c * .5], [x + W, y - c]]), 8); return; }
  const P = blob([[x - W * lerp(1, .75, r), y - c + H * .1], [x - W * .5, y - H * .32 * r + c * .2 - 3], [x, y - H * .4 * r + c * .25], [x + W * .5, y - H * .32 * r + c * .2 - 3], [x + W * lerp(1, .75, r), y - c + H * .1], [x + W * .62, y + H * .8 + c * .4], [x, y + H * 1.05 + c * .5], [x - W * .62, y + H * .8 + c * .4]]);
  g.fillStyle = '#5b1024'; g.fill(P); g.save(); g.clip(P);
  g.fillStyle = '#e8596b'; g.fill(ell(x, y + H * 1.1 + c * .4, W * .6, H * .5)); g.fillStyle = old ? '#fff3d6' : '#fff'; g.fill(rr(x - W * .72, y - H * .5 - 4, W * 1.44, H * .5 + 12 + c * .2, 10));
  if (old) { g.fillStyle = '#f2c14e'; g.fillRect(x + W * .2, y - H * .5, W * .2, H * .5 + 12); } g.restore(); ink(P, 7);
}
function eye(x, y, a, b, { lx = 0, ly = 0, lid = .1, low = 0, skin, iris = '#3d2a1c', pup = 1, lash, side = 1, tilt = 0 }) {
  const P = ell(x, y, a, b); g.fillStyle = '#fffdf6'; g.fill(P); g.save(); g.clip(P);
  const px = x + lx * a * .5, py = y + ly * b * .45, R = Math.min(a, b) * .56 * pup;
  g.fillStyle = iris; g.fill(ell(px, py, R)); g.fillStyle = '#150b10'; g.fill(ell(px, py, R * .6)); g.fillStyle = '#fff'; g.fill(ell(px - R * .35, py - R * .4, R * .28, R * .28, 8));
  g.fillStyle = 'rgba(72,20,92,.16)'; g.fillRect(x - a * 2, y - b - 4, a * 4, b * .42);
  const ty = y - b + 2 * b * lid; g.beginPath(); g.moveTo(x - a * 1.4, y - b * 1.6); g.lineTo(x + a * 1.4, y - b * 1.6); g.lineTo(x + a * 1.4, ty + tilt * side * a); g.quadraticCurveTo(x, ty + b * .22, x - a * 1.4, ty - tilt * side * a); g.closePath(); g.fillStyle = skin; lid > .02 && (g.fill(), ink2(7));
  if (low) { g.beginPath(); g.moveTo(x - a * 1.4, y + b * 1.6); g.lineTo(x + a * 1.4, y + b * 1.6); g.lineTo(x + a * 1.4, y + b - 2 * b * low); g.quadraticCurveTo(x, y + b - 2.5 * b * low, x - a * 1.4, y + b - 2 * b * low); g.closePath(); g.fill(); ink2(5); }
  g.restore(); ink(P, 7);
}
function ink2(w) { g.lineWidth = w; g.strokeStyle = INK; g.stroke(); }
const blink = (t, o) => { const p = (t + o) % 3.1; return p < .14 ? .84 : 0; };

// leg = [knee, foot, foot angle]; shoe points to side d
function leg(hip, [k, f, r = 0], w, c, shoe, d) { tube([hip, k, f], w, c); at(f[0], f[1], r, [d, 1], shoe); }
const sneaker = () => { paint(blob([[-44, -24], [0, -44], [34, -24], [92, 2], [98, 30], [-46, 30]]), '#fff', { dx: 10, dy: 12, deco() { g.fillStyle = '#ff5a4e'; g.fillRect(-60, 14, 180, 24); } }); for (const x of [10, 30]) ink(curve([[x, -26], [x + 16, -8]]), 5); };
const slipper = () => { paint(blob([[-46, -14], [-10, -34], [50, -26], [84, 4], [80, 30], [-48, 30]]), '#ff7fb0', { dx: 10, dy: 12 }); paint(blob(Array.from({ length: 14 }, (_, i) => { const R = i % 2 ? 19 : 28, u = i / 14 * TAU; return [44 + Math.cos(u) * R, -24 + Math.sin(u) * R]; })), '#fff6ea', { dx: 6, dy: 6, lw: 5 }); };
// ---------- the boy: lanky, broccoli hair ----------
function boy(p) {                                                     // origin: neck
  const L = p.look || {}, sk = p.skin || SKIN.boy, f = p.face || 0, knit = p.knit, main = L.top || (knit ? '#d8502f' : '#20c7a2'), cuff = L.cuff || (knit ? '#f4e3c0' : '#14967b');
  const body = blob([[-150, 130], [-120, 52], [-40, 18], [40, 18], [120, 52], [150, 130], [158, 330], [146, 432], [-146, 432], [-158, 330]]);
  const Lg = p.legs || [[[-74, 590], [-84, 772]], [[74, 590], [84, 772]]]; Lg.forEach((l, i) => leg([i ? 62 : -62, 410], l, 92, '#3d5a9e', sneaker, p.fd?.[i] ?? (i ? 1 : -1)));
  if (p.aBack) arm(p.aBack, 74, main, cuff, sk, null, .95, p.pBack);
  paint(body, main, { deco() {
    if (L.deco) { L.deco(.72); return; }
    if (knit) {                                                       // Oma's hand-knitted cat jumper
      for (let y = 20; y < 640; y += 26) for (let x = -180; x < 190; x += 26) { g.strokeStyle = 'rgba(60,10,20,.2)'; g.lineWidth = 4; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 13, y + 14); g.lineTo(x + 26, y); g.stroke(); }
      for (const y of [110, 372]) { g.fillStyle = '#f4e3c0'; g.fillRect(-200, y, 400, 54); g.fillStyle = '#2d6a5f'; for (let x = -190; x < 200; x += 44) g.fill(poly([[x, y + 50], [x + 22, y + 6], [x + 44, y + 50]])); }
      at(0, 276, 0, .92, () => { g.fillStyle = '#f6c23e'; g.fill(poly([[-74, -20], [-70, -98], [-26, -62], [26, -62], [70, -98], [74, -20], [58, 52], [-58, 52]])); ink(poly([[-74, -20], [-70, -98], [-26, -62], [26, -62], [70, -98], [74, -20], [58, 52], [-58, 52]]), 6); g.fillStyle = INK; g.fill(ell(-32, -14, 11, 15)); g.fill(ell(22, -10, 15, 9)); g.fillStyle = '#e8596b'; g.fill(ell(0, 12, 12, 8)); ink(curve([[-24, 24], [-10, 34], [0, 20], [12, 34], [30, 20]]), 5); for (const s of [-1, 1]) for (const y of [4, 18]) ink(curve([[s * 44, y + 6], [s * 92, y]]), 4); });
    } else { g.fillStyle = '#17a586'; g.fill(blob([[-96, 330], [96, 330], [116, 410], [-116, 410]])); g.fillStyle = '#fff'; g.font = '900 62px Unb'; g.textAlign = 'center'; g.fillText('SWAG', 0, 272); }
  } });
  if (!knit && !L.top) { paint(blob([[-120, 62], [-60, -6], [60, -6], [120, 62], [60, 110], [-60, 110]]), '#1bb191', { dx: 10 }); for (const s of [-1, 1]) { ink(curve([[s * 34, 84], [s * 40, 150], [s * 34, 200]]), 9, '#fff'); } }
  tube([[0, 50], [f * 14, -20]], 70, sk, { lw: 7 }); L.neck && L.neck(.8);
  if (knit) paint(rr(-62, -4, 124, 62, 26), '#f4e3c0', { dx: 10 });
  at(f * 22 + (p.hx || 0), -215 + (p.hy || 0), (p.tilt || 0), [1 - (p.sq || 0), 1 + (p.sq || 0)], () => {
    L.back && L.back(f);
    for (const s of [-1, 1]) { paint(ell(s * 138 - f * 26, 26, 30, 42), sk, { dx: 8 }); ink(curve([[s * 138 - f * 26 - s * 8, 8], [s * 148 - f * 26, 22], [s * 134 - f * 26, 40]]), 5); }
    paint(blob([[-128, -120], [0, -170], [128, -120], [138, 0], [122, 96], [58, 178], [-10, 196], [-70, 174], [-124, 92], [-138, 0]]), sk, { deco() {
      g.fillStyle = 'rgba(110,60,40,.3)'; g.fill(blob([[-160, -190], [160, -190], [160, -40], [118, -20], [104, -90], [0, -120], [-104, -90], [-118, -20], [-160, -40]]));
      g.fillStyle = 'rgba(240,90,90,.35)'; for (const s of [-1, 1]) g.fill(ell(f * 42 + s * 84, 76, 32, 20)); } });
    const ey = -4;
    for (const s of [-1, 1]) eye(f * 42 + s * 56, ey, 45 * (1 - f * s * .1), 55 * (p.wide || 1), { lx: p.lx ?? f * .5, ly: p.ly || 0, lid: Math.max(p.lid ?? .1, p.bl || 0), low: p.low || 0, skin: '#eaa67d', iris: '#3f7f5f', pup: p.pup || 1, side: s, tilt: p.etilt || 0 });
    for (const s of [-1, 1]) { const b = p.brow || [0, 0], x = f * 46 + s * 58, y = ey - 84 - b[0] * 26 - (s > 0 ? b[2] || 0 : 0) * 20; ink(curve([[x - 38, y + s * b[1] * -16 + 6], [x, y - 10], [x + 38, y + s * b[1] * 16 + 6]]), 20, '#54301f'); }
    L.eyes && L.eyes(f * 42, 56, -2, 56);
    ink(curve([[f * 60 - 4, 40], [f * 60 + (f < 0 ? -20 : 20), 64], [f * 60 - 6, 74]]), 7);
    mouth(f * 48, 120, 48, p.m || [0, 1, 0], p.mood || 0);
    if (p.sweat) for (const [x, y] of [[-118, -60], [126, -30]]) { paint(blob([[x, y - 24], [x + 14, y + 6], [x, y + 20], [x - 14, y + 6]]), '#8fdcff', { lw: 5, sh: 0 }); }
    if (knit) {                                                       // bobble hat
      paint(blob([[-146, -86], [-140, -190], [-60, -262], [60, -262], [140, -190], [146, -86]]), '#2d6a5f', { deco() { for (let x = -150; x < 150; x += 30) ink(curve([[x, -80], [x * .8, -180], [x * .4, -270]]), 4, 'rgba(0,0,0,.25)'); g.fillStyle = '#f4e3c0'; g.fillRect(-170, -190, 340, 30); } });
      paint(rr(-160, -128, 320, 66, 30), '#d8502f', { dx: 12, deco() { for (let x = -150; x < 160; x += 24) ink(curve([[x, -126], [x, -66]]), 4, 'rgba(0,0,0,.25)'); } });
      const bx = (p.bob || 0) * 30; paint(blob(Array.from({ length: 18 }, (_, i) => { const r = i % 2 ? 42 : 58, u = i / 18 * TAU; return [bx + Math.cos(u) * r, -300 + Math.sin(u) * r]; })), '#f4e3c0', { dx: 14 });
    } else {                                                          // broccoli
      (L.front || brocc)(f, p.hb || 0); L.hat && L.hat(f, 0);
    }
  });
  if (p.aFront) arm(p.aFront, 74, main, cuff, sk, null, .95, p.pFront);
}
// ---------- Oma: small, round, in charge ----------
function oma(p) {
  const sk = SKIN.oma, f = p.face || 0, y0 = p.young, L = p.look || {}, dress = y0 ? '#d9303f' : '#7a55c7', slv = L.top || (y0 ? sk : '#f0a13a'), cuff = L.cuff || '#d98520';
  if (!y0) { const Lg = p.legs || [[[-66, 560], [-72, 632]], [[66, 560], [72, 632]]]; Lg.forEach((l, i) => leg([i ? 62 : -62, 450], l, 72, '#d9a98a', slipper, p.fd?.[i] ?? (i ? 1 : -1))); }
  if (p.aBack) arm(p.aBack, y0 ? 52 : 84, slv, y0 ? null : cuff, sk, '#d9303f', 1.0, p.pBack);
  paint(blob(y0 ? [[-96, 120], [-70, 50], [0, 30], [70, 50], [96, 120], [70, 290], [170, 640], [-170, 640], [-70, 290]] : [[-182, 170], [-130, 66], [-40, 30], [40, 30], [130, 66], [182, 170], [208, 340], [206, 500], [0, 520], [-206, 500], [-208, 340]]), slv === sk ? dress : slv, { deco() {
    if (y0) { g.fillStyle = '#fff'; for (let i = 0; i < 60; i++) g.fill(ell((i % 8) * 52 - 190 + (i >> 3) % 2 * 26, (i >> 3) * 70 + 70, 13, 13, 7)); return; }
    (L.deco || apron)(1);
  } });
  tube([[0, 60], [f * 10, 0]], y0 ? 58 : 86, sk, { lw: 7 });
  L.neck && L.neck(1);
  if (!y0) for (let i = -3; i <= 3; i++) paint(ell(i * 24, 66 - i * i * 3, 14), '#fffaf0', { lw: 5, dx: 6, dy: 6 });
  at(f * 18 + (p.hx || 0), -140 + (p.hy || 0), p.tilt || 0, [1 - (p.sq || 0), 1 + (p.sq || 0)], () => {
    const hc = y0 ? '#4b2a20' : '#cfc6e6', hd = y0 ? '#2f1712' : '#9f92c6';
    if (y0) paint(blob([[-150, 40], [-160, -120], [-120, -300], [0, -370], [120, -300], [160, -120], [150, 40]]), hc, { deco() { for (let i = 0; i < 6; i++) ink(curve([[-150, -60 - i * 50], [0, -110 - i * 50], [150, -60 - i * 50]]), 6, hd); } });
    else {
      (L.back || omaBack)(f);
    }
    for (const s of [-1, 1]) { paint(ell(s * (y0 ? 132 : 160) - f * 26, 36, 26, 40), sk, { dx: 8 }); paint(ell(s * (y0 ? 134 : 162) - f * 26, 84, 13), '#fffaf0', { lw: 5, dx: 5, dy: 5 }); }
    paint(blob(y0 ? [[-116, -120], [0, -150], [116, -120], [132, 0], [110, 90], [40, 160], [-40, 160], [-110, 90], [-132, 0]] : [[-122, -116], [0, -148], [122, -116], [150, -10], [170, 84], [112, 158], [0, 182], [-112, 158], [-170, 84], [-150, -10]]), sk, { deco() { g.fillStyle = 'rgba(235,80,100,.38)'; for (const s of [-1, 1]) g.fill(ell(f * 36 + s * 106, 82, 36, 25)); } });
    if (y0) { paint(blob([[-130, -60], [-110, -150], [0, -176], [110, -150], [130, -60], [60, -118], [-60, -100]]), hc, { dx: 8 }); }
    else { (L.front || omaFront)(f, 0); for (const k of [0, 1]) ink(curve([[f * 30 - 44 + k * 10, -84 + k * 14 - 4], [f * 30, -90 + k * 14], [f * 30 + 44 - k * 10, -84 + k * 14 - 4]]), 4, '#b9775f'); }
    const ey = 4, ex = y0 ? 52 : 62, R = y0 ? 42 : 58;
    for (const s of [-1, 1]) {
      const x = f * 38 + s * ex; eye(x, ey, R * .8, R * .78, { lx: p.lx ?? f * .5, ly: p.ly || 0, lid: Math.max(p.lid ?? .42, p.bl || 0), low: p.low ?? .08, skin: y0 ? '#6fb5d8' : '#e3a68c', iris: '#4f86b8', pup: p.pup || 1, side: s, tilt: p.etilt || 0 });
      if (y0) { ink(curve([[x + s * 28, ey - 14], [x + s * 56, ey - 36]]), 9); } else {
        const G = ell(x, ey, R, R * .98, 12); g.save(); g.clip(G); g.fillStyle = 'rgba(190,235,255,.16)'; g.fillRect(x - 90, ey - 90, 180, 180); g.fillStyle = `rgba(255,255,255,${p.glare ?? .4})`; const q = x - 34 + (p.gl || 0) * 120; g.beginPath(); g.moveTo(q, ey - 80); g.lineTo(q + 26, ey - 80); g.lineTo(q - 24, ey + 80); g.lineTo(q - 50, ey + 80); g.fill(); g.restore(); L.eyes || (ink(G, 21), ink(G, 10, '#e2483d'));
      }
      if (p.shades && !y0) { const G = ell(x, ey, R, R * .98, 12); paint(G, '#1b1030', { lw: 0, deco() { g.fillStyle = 'rgba(255,120,220,.75)'; g.fillRect(x - 60, ey + 6, 120, 16); g.fillStyle = 'rgba(110,230,255,.75)'; g.fillRect(x - 60, ey - 26, 120, 14); } }); ink(G, 21); ink(G, 10, '#ffd75e'); }
      const b = p.brow || [0, 0], y = ey - R - 20 - b[0] * 22 - (s > 0 ? b[2] || 0 : 0) * 24; ink(curve([[x - 34, y - s * b[1] * 15 + 5], [x, y - 8], [x + 34, y + s * b[1] * 15 + 5]]), y0 ? 11 : 19, y0 ? hd : '#a79bca');
    }
    L.eyes && L.eyes(f * 38, 62, ey, 60);
    L.hat && L.hat(f, 1);
    if (!y0) { L.eyes || ink(curve([[f * 38 - 10, ey], [f * 38, ey - 7], [f * 38 + 10, ey]]), 15); paint(ell(f * 58, 56, 36, 31), '#eda48c', { dx: 10, dy: 9, lw: 7 }); for (const s of [-1, 1]) ink(curve([[f * 44 + s * 48, 78], [f * 44 + s * 74, 104], [f * 44 + s * 70, 134]]), 5, '#b9775f'); } else ink(curve([[f * 50 - 6, 36], [f * 50 + 14, 52], [f * 50 - 8, 58]]), 6);
    mouth(f * 42, y0 ? 98 : 118, y0 ? 36 : 46, p.m || [0, 1, 0], p.mood || 0, { old: !y0 });
  });
  if (p.aFront) arm(p.aFront, y0 ? 52 : 84, slv, y0 ? null : cuff, sk, '#d9303f', p.hs || 1, p.pFront);
}
// ---------- props ----------
const phone = k => { if (k) return hand('grip', SKIN.boy); at(0, -84, 0, 1, () => { paint(rr(-62, -112, 124, 224, 22), '#26283a', { dx: 8 }); paint(rr(-50, -98, 44, 62, 14), '#3a3d55', { lw: 5, sh: 0 }); for (const y of [-82, -54]) { g.fillStyle = '#0d0d16'; g.fill(ell(-28, y, 11)); g.fillStyle = '#7fc4ff'; g.fill(ell(-31, y - 3, 4, 4, 6)); } g.fillStyle = '#ffd75e'; g.fill(ell(30, 50, 20)); ink(curve([[20, 54], [30, 62], [40, 54]]), 4); }); };
const potato = k => { if (k) return hand('grip', SKIN.boy); at(0, -96, .1, 1, () => { paint(blob([[-62, -70], [-10, -124], [58, -92], [78, -10], [58, 84], [-10, 118], [-66, 74], [-80, 0]]), '#c98f4a', { dx: 18, deco() { g.fillStyle = '#9a6530'; for (const [x, y, r] of [[-30, -60, 9], [30, -50, 12], [44, 30, 9], [-44, 10, 8], [6, 60, 11], [-10, -20, 7], [20, 88, 6]]) g.fill(ell(x, y, r, r * .6)); } }); }); };
const hoodie = k => { if (k) return hand('grip', SKIN.oma, '#d9303f'); tube([[0, -20], [0, -150]], 12, '#b9c2d0', { lw: 5, shade: 0 }); at(0, -150, 0, 1, () => { tube([[-70, 40], [-118, 150], [-104, 240]], 52, '#20c7a2'); tube([[70, 40], [112, 150], [120, 236]], 52, '#20c7a2'); paint(blob([[-60, 10], [0, -12], [60, 10], [90, 70], [84, 270], [-84, 270], [-90, 70]]), '#20c7a2', { deco() { g.fillStyle = '#5d7d22'; for (const [x, y, r] of [[-40, 200, 22], [30, 150, 16], [50, 230, 26]]) g.fill(ell(x, y, r, r * .8)); g.fillStyle = '#fff'; g.font = '900 32px Unb'; g.textAlign = 'center'; g.fillText('SWAG', 0, 120); } }); paint(blob([[-60, 20], [0, -40], [60, 20], [30, 56], [-30, 56]]), '#1bb191', { dx: 8 }); }); };
const mug = k => { if (k) return hand('grip', SKIN.oma, '#d9303f'); at(0, -66, 0, 1, () => { ink(ell(74, 6, 30, 34), 26); ink(ell(74, 6, 30, 34), 11, '#fff8e8'); paint(rr(-66, -70, 132, 140, 22), '#fff8e8', { dx: 18, deco() { g.fillStyle = '#d9303f'; g.fill(blob([[0, 38], [-44, -4], [-28, -36], [0, -18], [28, -36], [44, -4]])); } }); g.fillStyle = '#4a2716'; g.fill(ell(0, -68, 56, 12)); ink(ell(0, -68, 62, 15), 6); }); };
const plate = (w = 110) => { paint(ell(0, 0, w, w * .26), '#fff8e8', { dx: 8, dy: 6, lw: 7 }); ink(ell(0, -3, w * .72, w * .16), 4, '#7fb0d8'); };
const FOOD = [
  () => { plate(130); for (const [x, y] of [[-52, -36], [50, -36], [0, -76]]) paint(ell(x, y, 50, 46), '#f8e6b0', { dx: 14, dy: 12 }); g.fillStyle = '#7a3f1c'; g.fill(blob([[-46, -92], [0, -124], [48, -96], [38, -56], [20, -72], [4, -40], [-16, -70]])); for (const [x, y] of [[-10, -100], [14, -92], [0, -84]]) { g.fillStyle = '#4fa83d'; g.fillRect(x, y, 12, 6); } },            // Klöße
  () => { plate(150); paint(blob([[-120, -8], [-116, -70], [-50, -106], [50, -104], [118, -64], [122, -8]]), '#a3532a', { dx: 20, deco() { for (let x = -120; x < 130; x += 34) { ink(curve([[x, -110], [x + 30, -10]]), 6, '#6e2f14'); ink(curve([[x + 30, -110], [x, -10]]), 6, '#6e2f14'); } } }); for (const x of [-90, 96]) paint(ell(x, -6, 20, 16), '#4fa83d', { lw: 5, dx: 6 }); },   // Braten
  () => { paint(rr(-92, -150, 184, 150, 26), '#d9303f', { deco() { g.fillStyle = '#fff'; for (let i = 0; i < 12; i++) g.fill(ell((i % 4) * 50 - 70, Math.floor(i / 4) * 48 - 124, 9, 9, 7)); } }); for (const s of [-1, 1]) tube([[s * 92, -110], [s * 118, -92], [s * 92, -74]], 14, '#26283a', { lw: 4, shade: 0 }); paint(ell(0, -152, 98, 24), '#f0a13a', { dx: 6, dy: 6 }); for (const [x, y] of [[-40, -156], [10, -148], [46, -158]]) { g.fillStyle = '#b5451f'; g.fill(ell(x, y, 15, 9)); } },    // Eintopf
  () => { plate(124); paint(poly([[-96, -12], [-96, -104], [96, -104], [96, -12]]), '#4a2413', { deco() { g.fillStyle = '#fff6ea'; g.fillRect(-100, -84, 200, 18); g.fillRect(-100, -46, 200, 18); } }); paint(ell(0, -106, 98, 26), '#fff6ea', { dx: 6, dy: 8 }); for (let i = -2; i <= 2; i++) { paint(ell(i * 38, -124 + Math.abs(i) * 5, 19, 16), '#fff6ea', { lw: 5, dx: 6, dy: 6 }); paint(ell(i * 38, -142 + Math.abs(i) * 5, 12), '#d9303f', { lw: 5, dx: 4, dy: 4 }); } },   // Schwarzwälder
  () => { const P = [[-20, 0], [-84, -46], [-74, -112], [-20, -104], [26, -40], [62, -8]], Q = [[20, 0], [84, -46], [74, -112], [20, -104], [-26, -40], [-62, -8]]; tube(P, 36, '#b5652a', { lw: 7 }); tube(Q, 36, '#b5652a', { lw: 7 }); g.fillStyle = '#fff'; for (const [x, y] of [[-80, -70], [-60, -30], [-50, -110], [78, -60], [54, -108], [40, -26], [0, -72]]) g.fillRect(x - 5, y - 4, 10, 8); },     // Brezel
  () => { paint(rr(-52, -150, 104, 150, 18), '#bfe08a', { deco() { for (const [x, y, r] of [[-22, -50, .3], [18, -60, -.2], [-4, -100, .1]]) { g.fillStyle = '#4c8a34'; g.fill(ell(x, y, 18, 42, 10, r)); } g.fillStyle = 'rgba(255,255,255,.5)'; g.fillRect(-40, -140, 12, 120); } }); paint(rr(-58, -176, 116, 34, 10), '#e2483d', { dx: 8 }); },  // Gurken
  () => { plate(128); for (const [x, y] of [[-60, -30], [56, -30], [0, -62]]) { paint(blob([[x - 62, y], [x - 54, y - 26], [x + 54, y - 26], [x + 62, y], [x + 54, y + 22], [x - 54, y + 22]]), '#c4622f', { dx: 10, dy: 10 }); for (const k of [-26, 0, 26]) ink(curve([[x + k, y - 14], [x + k + 10, y + 8]]), 5, '#7c3212'); } },   // Würste
  () => { paint(blob([[-76, -4], [-92, -70], [-60, -120], [60, -120], [92, -70], [76, -4]]), '#8fc7e8', { deco() { g.fillStyle = '#fff'; for (const x of [-50, 0, 50]) g.fill(ell(x, -56, 16)); } }); paint(blob([[-70, -116], [-40, -160], [0, -142], [36, -168], [72, -116]]), '#f4e6a4', { dx: 10 }); for (const x of [-30, 14]) ink(curve([[x - 16, -128], [x, -142], [x + 18, -126]]), 5, '#c9b25a'); },   // Sauerkraut
];

function klossFace(R, t, mad = 1) {                                      // giant dumpling with a personality
  for (const s of [-1, 1]) { eye(s * R * .3 - R * .22, -R * .12, R * .19, R * .21, { lx: -.8, ly: .2, lid: .3, tilt: mad ? .35 : 0, skin: '#e5cf8e', iris: '#c0392b', side: s, pup: .8 }); ink(curve([[s * R * .3 - R * .22 - s * R * .2, -R * .27], [s * R * .3 - R * .22, -R * .37], [s * R * .3 - R * .22 + s * R * .2, -R * .5]]), 20, '#7a3f1c'); }
  mouth(-R * .22, R * .34, R * .36, [.45 + .4 * Math.abs(Math.sin(t * 11)), 1, .1], .5);
}
function kloss(x, y, R, rot, t, sq = 0) { at(x, y, 0, [1 + sq, 1 - sq], () => { paint(ell(0, 0, R, R, 16), '#f8e6b0', { dx: R * .24, dy: R * .2, lw: 11, deco() { g.save(); g.rotate(rot); for (let i = 0; i < 26; i++) { const a = i * 2.4, d = R * .95 * Math.sqrt(rnd(i + 2)); g.fillStyle = i % 3 ? 'rgba(190,150,80,.5)' : '#4fa83d'; g.fill(ell(Math.cos(a) * d, Math.sin(a) * d, 9 + rnd(i) * 11, 6 + rnd(i) * 5, 7, a)); } g.fillStyle = '#7a3f1c'; g.fill(blob([[R * .2, -R * 1.1], [R * 1.1, -R * .6], [R * 1.1, R * .1], [R * .76, -R * .1], [R * .7, -R * .44], [R * .42, -R * .4], [R * .3, -R * .7]])); g.restore(); } }); klossFace(R, t); }); }

// ---------- wardrobe ----------
function brocc(f, hb) { const p = { hb };
      const C = [[-120, -128, 48], [-78, -186, 56], [-10, -214, 62], [62, -198, 58], [118, -140, 50], [-70, -122, 46], [-8, -132, 50], [58, -126, 48], [-30, -172, 50], [34, -170, 48]].map(([x, y, r], i) => [x + f * 14 + Math.sin(i * 2 + (p.hb || 0)) * 3, y + Math.cos(i + (p.hb || 0)) * 3, r]);
      for (const c of C) ink(ell(...c), 16); for (const c of C) { g.fillStyle = '#6b3d24'; g.fill(ell(...c)); }
      C.forEach(([x, y, r], i) => { ink(curve([[x - r * .5, y + r * .1], [x - r * .2, y - r * .5], [x + r * .4, y - r * .3], [x + r * .3, y + r * .25], [x - r * .05, y + r * .15]]), 7, i % 3 ? '#4a2716' : '#93592f'); });
}
function omaBack(f) { const hc = '#cfc6e6', hd = '#9f92c6';
      paint(ell(-f * 20, -226, 72, 62), hc, { deco() { ink(curve([[-50, -210], [-10, -262], [40, -230], [10, -200], [-14, -226]]), 7, hd); } });
      tube([[-120 - f * 20, -272], [110 - f * 20, -190]], 10, '#e0913a', { lw: 5, shade: 0 }); paint(ell(-124 - f * 20, -274, 15), '#d9303f', { lw: 5, sh: 0 });
      const C = [[-150, -40, 56], [-142, -116, 58], [-82, -172, 60], [0, -190, 62], [82, -172, 60], [142, -116, 58], [150, -40, 56]].map(c => [c[0] - f * 14, c[1], c[2]]);
      for (const c of C) ink(ell(...c), 16); for (const c of C) { g.fillStyle = hc; g.fill(ell(...c)); } C.forEach(([x, y, r]) => ink(curve([[x - r * .5, y], [x - r * .1, y - r * .5], [x + r * .4, y - r * .1], [x + r * .1, y + r * .3]]), 7, hd));
}
function omaFront(f) { const hc = '#cfc6e6', hd = '#9f92c6'; { const P = blob([[-136, -50], [-120, -140], [0, -176], [120, -140], [136, -50], [84, -98], [30, -116], [-20, -100], [-80, -110]]); paint(P, hc, { dx: 8, deco() { for (const x of [-70, -10, 50]) ink(curve([[x, -170], [x + 22, -130], [x + 10, -100]]), 6, hd); } });  } }
function apron(w) { const dress = '#7a55c7'; g.save(); g.scale(w, 1);
    const P = blob([[-106, 40], [0, 96], [106, 40], [128, 200], [150, 640], [-150, 640], [-128, 200]]); g.fillStyle = dress; g.fill(P); g.save(); g.clip(P);   // the legendary Kittelschürze
    for (let i = 0; i < 42; i++) { const x = (i % 6) * 62 - 160 + (Math.floor(i / 6) % 2) * 31, y = Math.floor(i / 6) * 66 + 90, c = ['#ffd75e', '#ff8fb0', '#8fe3ff'][i % 3]; g.fillStyle = c; for (let k = 0; k < 5; k++) g.fill(ell(x + Math.cos(k * 1.257) * 11, y + Math.sin(k * 1.257) * 11, 8, 8, 6)); g.fillStyle = '#fff'; g.fill(ell(x, y, 6, 6, 6)); }
    g.restore(); ink(P, 7); for (const y of [170, 270, 370, 450]) { g.fillStyle = '#fff3d6'; g.fill(ell(0, y, 13)); ink(ell(0, y, 13), 5); }
  g.restore(); }

const none = () => {};
const shades = (c1, c2, rim) => (x0, ex, ey, R) => { ink(curve([[x0 - 20, ey - 8], [x0 + 20, ey - 8]]), 16); for (const s of [-1, 1]) { const x = x0 + s * ex, P = blob([[x - R, ey - R * .62], [x + R, ey - R * .62], [x + R * .9, ey + R * .5], [x, ey + R * .8], [x - R * .9, ey + R * .5]]); paint(P, c1, { lw: 0, deco() { g.fillStyle = c2; g.fillRect(x - 80, ey - 8, 160, 15); g.fillRect(x - 80, ey + 18, 160, 9); } }); ink(P, 17); ink(P, 7, rim); } };
const starEyes = (c, rim) => (x0, ex, ey, R) => { ink(curve([[x0 - 16, ey], [x0 + 16, ey]]), 14); for (const s of [-1, 1]) { const P = poly(Array.from({ length: 10 }, (_, i) => { const q = i % 2 ? R * .6 : R * 1.12, u = -Math.PI / 2 + i / 10 * TAU; return [x0 + s * ex + Math.cos(u) * q, ey + Math.sin(u) * q]; })); paint(P, c, { lw: 0 }); ink(P, 18); ink(P, 8, rim); } };
const omaSpecs = (x0, ex, ey, R) => { for (const s of [-1, 1]) { const G = ell(x0 + s * ex, ey, R, R, 12); g.save(); g.clip(G); g.fillStyle = 'rgba(255,255,255,.35)'; g.beginPath(); const q = x0 + s * ex - 30; g.moveTo(q, ey - 70); g.lineTo(q + 24, ey - 70); g.lineTo(q - 20, ey + 70); g.lineTo(q - 44, ey + 70); g.fill(); g.restore(); ink(G, 20); ink(G, 9, '#e2483d'); } };
const cap = (c, c2) => f => { paint(blob([[-150, -78], [-142, -176], [-70, -238], [70, -238], [142, -176], [150, -78], [0, -112]]), c, { deco() { for (const x of [-70, 0, 70]) ink(curve([[x, -90], [x * .7, -170], [x * .2, -240]]), 5, 'rgba(0,0,0,.25)'); } }); paint(ell(0, -240, 17, 11), c2, { lw: 6, dx: 4, dy: 4 }); paint(blob([[-172, -74], [-120, -112], [0, -126], [120, -112], [172, -74], [60, -84], [-60, -84]]), c2, { dx: 10, dy: 8 }); star(f * 20, -172, 34, -Math.PI / 2, '#ffd75e'); };
const mohawk = (c, c2) => f => { paint(blob([[-142, -56], [-132, -140], [-60, -184], [60, -184], [132, -140], [142, -56], [100, -104], [0, -128], [-100, -104]]), '#3a2530', { dx: 8 }); for (const i of [-3, 3, -2, 2, -1, 1, 0]) { const a = i * .25, x = Math.sin(a) * 120 + f * 8, n = 250 - Math.abs(i) * 26; paint(poly([[x - 44, -140 + Math.abs(i) * 6], [Math.sin(a) * (150 + n), -150 - Math.cos(a) * n], [x + 44, -140 + Math.abs(i) * 6]]), i & 1 ? c2 : c, { dx: 14, lw: 8 }); } };
const crown = (f, o) => { const y = o ? -214 : -222; paint(poly([[-120, y + 40], [-138, y - 84], [-66, y - 26], [0, y - 118], [66, y - 26], [138, y - 84], [120, y + 40]]), '#ffc93c', { dx: 20, deco() { g.fillStyle = '#d9303f'; g.fill(ell(0, y - 6, 20)); g.fillStyle = '#2f8fe0'; g.fill(ell(-70, y + 4, 14)); g.fill(ell(70, y + 4, 14)); } }); for (const [x, q] of [[-138, -92], [0, -126], [138, -92]]) paint(ell(x, y + q, 17), '#ff6fae', { lw: 6, dx: 5, dy: 5 }); };
const chain = w => { const P = [[-86 * w, 34], [-62 * w, 120], [0, 168], [62 * w, 120], [86 * w, 34]]; ink(curve(P), 30); ink(curve(P), 17, '#ffc93c'); for (let i = 0; i < 11; i++) { const u = i / 10 * 2 - 1; g.fillStyle = '#c98a14'; g.fill(ell(u * 84 * w, 166 - u * u * 128, 5, 5, 6)); } star(0, 196, 54, -Math.PI / 2, '#ffc93c', 5, 9); };
const track = c => w => { g.fillStyle = '#fff'; for (const s of [-1, 1]) for (const q of [0, 1]) { g.beginPath(); g.moveTo(s * (70 + q * 34) * w - 9, 0); g.lineTo(s * (70 + q * 34) * w + 9, 0); g.lineTo(s * (150 + q * 34) * w + 9, 540); g.lineTo(s * (150 + q * 34) * w - 9, 540); g.fill(); } ink(curve([[0, 30], [0, 540]]), 12); ink(curve([[0, 30], [0, 540]]), 5, '#ffd75e'); };
const leather = w => { for (const s of [-1, 1]) { paint(poly([[s * 20, 20], [s * 120 * w, 50], [s * 96 * w, 190], [s * 12, 250]]), '#423a55', { lw: 7, dx: 8 }); for (let i = 0; i < 5; i++) { g.fillStyle = '#dfe6f2'; g.fill(ell(s * (104 - i * 18) * w, 100 + i * 30, 7, 7, 6)); } } ink(curve([[0, 240], [0, 540]]), 10, '#dfe6f2'); star(-86 * w, 320, 42, .3, '#ff4fa0'); star(88 * w, 350, 30, -.2, '#ffd75e'); };
const robe = w => { g.fillStyle = '#fffaf0'; g.fillRect(-54 * w, 0, 108 * w, 560); g.fill(rr(-240, 20, 480, 84, 30)); g.fillStyle = INK; for (let i = 0; i < 12; i++) g.fill(ell((i % 2 ? 22 : -22) * w, 120 + i * 36, 6, 13, 7)); for (let i = -4; i < 5; i++) g.fill(ell(i * 42, 62 + (i & 1) * 16, 6, 12, 7)); for (const s of [-1, 1]) ink(curve([[s * 58 * w, 104], [s * 58 * w, 540]]), 10, '#ffc93c'); };
const swag = () => { g.fillStyle = '#17a586'; g.fill(blob([[-110, 350], [110, 350], [134, 450], [-134, 450]])); g.fillStyle = '#fff'; g.font = '900 72px Unb'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillText('SWAG', 0, 270); for (const s of [-1, 1]) ink(curve([[s * 34, 90], [s * 40, 150], [s * 34, 200]]), 9, '#fff'); };
const LOOK = [[{}, {}],
  [{ top: '#7a3fd0', cuff: '#ffd75e', deco: track(), neck: chain, front: cap('#ff4fa0', '#ffd75e'), eyes: shades('#1b1030', '#ff78dc', '#ffd75e') }, { top: '#ff4fa0', cuff: '#ffd75e', deco: track(), neck: chain, front: cap('#7a3fd0', '#35d6ff'), eyes: shades('#1b1030', '#6ee6ff', '#ffd75e') }],
  [{ top: '#2b2536', cuff: '#dfe6f2', deco: leather, front: mohawk('#9be22d', '#4fd05a') }, { top: '#2b2536', cuff: '#dfe6f2', deco: leather, back: none, front: mohawk('#ff4fa0', '#ffa13c'), eyes: starEyes('#35d6ff', '#fff') }],
  [{ top: '#b3202e', cuff: '#fffaf0', deco: robe, hat: crown }, { top: '#4a2fb0', cuff: '#fffaf0', deco: robe, hat: crown }],
  [{ top: '#f0a13a', cuff: '#d98520', deco: apron, back: omaBack, front: omaFront, eyes: omaSpecs }, { top: '#20c7a2', cuff: '#14967b', deco: swag, back: none, front: (f, hb) => { g.save(); g.scale(1.12, 1); brocc(f, hb); g.restore(); }, eyes: shades('#1b1030', '#6ee6ff', '#5ff0cf') }]];
