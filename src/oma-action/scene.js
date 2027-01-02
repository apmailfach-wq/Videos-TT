const W = 1080, H = 1920, INFO = {};
// ---------- kitchen, painted once ----------
function kitchen() {
  const c = new OffscreenCanvas(1500, 2100), k = g; g = c.getContext('2d'); wob = 0; g.translate(210, 90);
  let gr = g.createLinearGradient(0, 0, 0, 1400); gr.addColorStop(0, '#ffd27a'); gr.addColorStop(.5, '#f2a65a'); gr.addColorStop(1, '#b8604f'); g.fillStyle = gr; g.fillRect(-210, -90, 1500, 2100);
  for (let y = -60; y < 700; y += 150) for (let x = -180; x < 1300; x += 150) { const o = (Math.round(y / 150) & 1) * 75; g.fillStyle = 'rgba(214,92,50,.26)'; for (let i = 0; i < 6; i++) g.fill(ell(x + o + Math.cos(i * 1.047) * 28, y + Math.sin(i * 1.047) * 28, 22, 22, 8)); g.fillStyle = 'rgba(255,236,170,.5)'; g.fill(ell(x + o, y, 15)); }   // 70s wallpaper
  for (let y = 760; y < 1400; y += 92) for (let x = -210; x < 1290; x += 100) { const a = (Math.round((x + 210) / 100) + Math.round(y / 92)) & 1; g.fillStyle = a ? '#4f9c8f' : '#64b3a2'; g.fillRect(x + 3, y, 94, 86); g.fillStyle = 'rgba(255,255,255,.16)'; g.fillRect(x + 6, y + 6, 74, 10); }
  paint(rr(-210, 728, 1500, 36, 4), '#7c4327', { lw: 6 });
  // window with sunset + lace curtain
  paint(rr(-60, 130, 400, 500, 18), '#fff3dc', { lw: 9 }); gr = g.createLinearGradient(0, 160, 0, 600); gr.addColorStop(0, '#6fc3e8'); gr.addColorStop(.6, '#ffe2a0'); gr.addColorStop(1, '#ff9f6b'); g.fillStyle = gr; g.fillRect(-32, 158, 344, 444);
  g.fillStyle = '#5f9a5a'; g.fill(blob([[-32, 540], [80, 470], [180, 520], [312, 460], [330, 620], [-50, 620]])); g.fillStyle = '#fff3dc'; g.fillRect(130, 150, 20, 460); g.fillRect(-40, 350, 360, 20);
  for (const s of [0, 1]) { const x = s ? 236 : -96, P = blob([[x, 110], [x + 140, 110], [x + (s ? 150 : 90), 380], [x + (s ? 130 : 40), 640], [x + (s ? 60 : -20), 640], [x + (s ? 60 : 0), 380]]); paint(P, '#fffaf0', { lw: 6, deco() { for (let i = 0; i < 6; i++) ink(curve([[x + i * 26, 110], [x + i * 22 + 8, 640]]), 4, 'rgba(150,110,160,.25)'); } }); }
  tube([[-130, 108], [420, 108]], 16, '#7c4327', { lw: 5 });
  // cuckoo clock
  tube([[640, 470], [640, 600]], 6, '#3a2014', { lw: 2, shade: 0 }); tube([[690, 470], [690, 560]], 6, '#3a2014', { lw: 2, shade: 0 }); for (const [x, y] of [[640, 620], [690, 580]]) paint(blob([[x - 16, y - 26], [x + 16, y - 26], [x + 20, y + 26], [x - 20, y + 26]]), '#8a5128', { lw: 5 });
  paint(poly([[560, 320], [665, 220], [770, 320], [750, 480], [580, 480]]), '#8a5128', { lw: 8 }); paint(poly([[530, 330], [665, 196], [800, 330], [770, 346], [665, 246], [560, 346]]), '#5a2f18', { lw: 7 }); paint(ell(665, 400, 62), '#fff3dc', { lw: 7 }); for (let i = 0; i < 12; i++) { g.fillStyle = INK; g.fill(ell(665 + Math.cos(i * .5236) * 48, 400 + Math.sin(i * .5236) * 48, 4, 4, 6)); } ink(curve([[665, 400], [665, 362]]), 6); ink(curve([[665, 400], [692, 412]]), 6); paint(rr(645, 272, 40, 46, 8), '#2f1712', { lw: 5, sh: 0 });
  // framed dachshund
  paint(rr(860, 220, 300, 230, 8), '#d9a53a', { lw: 8 }); g.fillStyle = '#b9dfd2'; g.fillRect(886, 246, 248, 178); tube([[940, 350], [1060, 350]], 50, '#8a4a22', { lw: 5 }); paint(ell(1082, 320, 32, 26), '#8a4a22', { lw: 5 }); paint(ell(1064, 332, 14, 28), '#5a2f18', { lw: 4 }); tube([[1096, 328], [1116, 334]], 18, '#8a4a22', { lw: 4 }); g.fillStyle = INK; g.fill(ell(1122, 332, 7)); g.fill(ell(1090, 312, 5)); for (const x of [948, 970, 1034, 1054]) tube([[x, 372], [x, 388]], 14, '#8a4a22', { lw: 4 }); tube([[918, 345], [900, 320]], 10, '#8a4a22', { lw: 4 });
  // shelf + pots + stove
  paint(rr(480, 660, 700, 30, 6), '#7c4327', { lw: 7 }); [['#d9303f', 540], ['#fff3dc', 640], ['#4f86b8', 740], ['#f2c14e', 1010], ['#d9303f', 1100]].forEach(([c, x]) => { paint(rr(x - 36, 572, 72, 88, 12), c, { lw: 6 }); paint(rr(x - 40, 556, 80, 24, 8), '#7c4327', { lw: 5 }); });
  paint(rr(-210, 1080, 1500, 50, 8), '#e9d2a8', { lw: 8 }); paint(rr(-210, 1130, 1500, 900, 0), '#a5543a', { lw: 8 });
  paint(rr(820, 930, 250, 150, 24), '#4f86b8', { lw: 8 }); paint(ell(945, 926, 134, 24), '#6ea3cf', { lw: 7 }); paint(ell(945, 898, 20), '#26283a', { lw: 5 });
  for (const x of [-190, 60, 310, 560]) { paint(rr(x, 1150, 226, 150, 10), '#c8704c', { lw: 7 }); paint(ell(x + 190, 1180, 11), '#ffd75e', { lw: 5, dx: 4, dy: 4 }); }
  paint(rr(812, 1140, 270, 166, 10), '#fff3dc', { lw: 8 }); paint(rr(846, 1180, 202, 104, 14), '#ff9a3c', { lw: 7, deco() { g.fillStyle = '#ffd75e'; g.fill(ell(947, 1290, 70, 40)); } }); for (const x of [860, 905, 950, 995]) { g.fillStyle = INK; g.fill(ell(x + 18, 1160, 8)); } paint(rr(1108, 1150, 170, 150, 10), '#c8704c', { lw: 7 });
  // light beam
  g.globalCompositeOperation = 'soft-light'; gr = g.createLinearGradient(0, 300, 900, 1400); gr.addColorStop(0, 'rgba(255,245,200,.95)'); gr.addColorStop(1, 'rgba(255,220,150,0)'); g.fillStyle = gr; g.beginPath(); g.moveTo(-60, 130); g.lineTo(340, 130); g.lineTo(1180, 1400); g.lineTo(300, 1400); g.fill(); g.globalCompositeOperation = 'source-over';
  g = k; wob = 1.6; return c;
}
let BG, BGb, GR;
function init() {
  BG = kitchen(); BGb = new OffscreenCanvas(1500, 2100); const b = BGb.getContext('2d'); b.filter = 'blur(7px)'; b.drawImage(BG, 0, 0);
  GR = new OffscreenCanvas(540, 960); const x = GR.getContext('2d'), d = x.createImageData(540, 960); for (let i = 0; i < d.data.length; i += 4) { const v = rnd(i * .37) * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } x.putImageData(d, 0, 0);
}
function puff(x, y, k, s = 1) {                                          // cartoon smoke, k 0..1
  if (k <= 0 || k >= 1) return; const n = 13, e = out3(k), C = [];
  for (let i = 0; i < n; i++) { const a = i / n * TAU + i, d = (70 + rnd(i + 4) * 190) * e * s, r = (150 - rnd(i) * 50) * s * Math.min(1, k * 7) * (1 - ss((k - .25) / .75)); r > 16 && C.push([x + Math.cos(a) * d, y + Math.sin(a) * d * 1.3 - e * 50, r, r, 9]); }
  for (const c of C) ink(ell(...c), 16); for (const c of C) { g.fillStyle = '#fff6e4'; g.fill(ell(...c)); } for (const c of C) { g.fillStyle = 'rgba(176,130,214,.3)'; g.fill(ell(c[0] + c[2] * .2, c[1] + c[2] * .25, c[2] * .66, c[2] * .6, 9)); g.fillStyle = '#fff6e4'; g.fill(ell(c[0] - c[2] * .1, c[1] - c[2] * .1, c[2] * .6, c[2] * .55, 9)); }
  for (let i = 0; i < 9; i++) star(x + Math.cos(i * 2.4) * 360 * e * s, y + Math.sin(i * 2.4) * 430 * e * s, 30 * (1 - k), i + k * 4, ['#ffd75e', '#ff8fb0', '#8fe3ff'][i % 3]);
}
function star(x, y, r, a, c, n = 5, lw = 6) { if (r < 2) return; const P = poly(Array.from({ length: n * 2 }, (_, i) => { const R = i % 2 ? r * .45 : r, u = a + i / n * Math.PI; return [x + Math.cos(u) * R, y + Math.sin(u) * R]; })); g.fillStyle = c; g.fill(P); ink(P, lw); }
const SN = [4.2, 12.25, 18.05, 22.2, 26.2], GY = 1400, BEAT = 60 / 126;
const COL = [['#7a3fd0', '#ffd75e'], ['#0f9f86', '#fff3a8'], ['#e2483d', '#ffe27a'], ['#e0359a', '#7de8ff'], ['#e2483d', '#ffd75e']];
const scroll = t => { const a = cl(t, 12.95, 18.2) - 12.95; return 1800 * (a < .4 ? a * a / .8 : a - .2); };
const MODE = t => t < 12.35 ? 'duel' : t < 18.22 ? 'chase' : t < 22.28 ? 'table' : 'disco';
function floor(t, off, disco) {
  const Y = r => 1306 + 30 * r + 8 * r * r, X = (x, y) => 540 + (x - 540) * (1 + (y - 1306) / 620), o = ((off % 300) + 300) % 300;
  g.fillStyle = '#f4dfb4'; g.fillRect(-900, 1306, 2900, 1000);
  for (let r = 0; r < 9; r++) for (let i = -9; i < 17; i++) { const odd = (i + r) & 1, x = i * 150 + o, y = Y(r), y2 = Y(r + 1); if (!odd && !disco) continue;
    g.fillStyle = disco ? `hsl(${(rnd(i * 7 + r * 13 + Math.floor((t - 22.2) / BEAT)) * 5 | 0) * 62 + 190},85%,${odd ? 58 : 40}%)` : '#c9553f'; g.beginPath(); g.moveTo(X(x, y), y); g.lineTo(X(x + 150, y), y); g.lineTo(X(x + 150, y2), y2); g.lineTo(X(x, y2), y2); g.fill(); if (disco) { g.lineWidth = 5; g.strokeStyle = '#2a1040'; g.stroke(); } }
  const q = g.createLinearGradient(0, 1306, 0, 1420); q.addColorStop(0, 'rgba(60,10,70,.55)'); q.addColorStop(1, 'rgba(60,10,70,0)'); g.fillStyle = q; g.fillRect(-900, 1306, 2900, 120); g.fillStyle = '#7c4327'; g.fillRect(-900, 1294, 2900, 20); g.fillStyle = INK; g.fillRect(-900, 1312, 2900, 6);
}
const shadow = (x, w, y = GY + 14, a = .36) => { g.fillStyle = `rgba(50,8,60,${a})`; g.fill(ell(x, y, w, w * .15)); };
function rays(t, a, b, al, x = 540, y = 900) { g.save(); g.globalAlpha = al; burst(t, a, b, x, y); g.restore(); }
function table(t) {
  paint(poly([[-400, 1400], [1480, 1400], [1600, 2500], [-520, 2500]]), '#fff3dc', { sh: 0, rim: 0, deco() {
    g.fillStyle = 'rgba(217,48,63,.62)'; for (let i = -14; i < 16; i++) { const a = 540 + i * 110, b = 540 + i * 150; g.beginPath(); g.moveTo(a, 1400); g.lineTo(a + 55, 1400); g.lineTo(b + 75, 2200); g.lineTo(b, 2200); g.fill(); } for (let y = 1430, h = 34; y < 2200; y += h * 2, h *= 1.12) g.fillRect(-500, y, 2100, h);
    const q = g.createLinearGradient(0, 1400, 0, 1900); q.addColorStop(0, 'rgba(72,20,92,.35)'); q.addColorStop(.12, 'rgba(72,20,92,0)'); g.fillStyle = q; g.fillRect(-500, 1400, 2100, 600); } });
}
const FT = [[3, 110, 1215, .8], [1, 960, 1225, .85], [0, 540, 1215, .85], [7, 330, 1240, .7], [6, 770, 1245, .75], [2, 150, 1400, .95], [4, 400, 1380, .8], [3, 650, 1400, .9], [5, 860, 1390, .85], [0, 1010, 1420, .85]].map((f, i) => [...f, 18.24 + i * .04]);
const food = (t, L) => { for (const [k, x, y, s, t0] of L) { const q = (t - t0) / .2; if (q <= 0) continue; const fall = q < 1 ? (1 - q * q) * -800 : 0, u = t - t0 - .2, sq = u > 0 ? Math.exp(-u * 9) * Math.cos(u * 34) * .24 : -.15; at(x, y + fall, 0, [s * (1 + sq), s * (1 - sq)], FOOD[k]); } };
const say = (who, t) => D.lines.some(l => l.who === who && t > l.start - .05 && t < l.end);
// a run cycle: feet on ellipses, half a turn apart
const run = (t, hz, rx, lift, fy, lean) => [0, .5].map(o => { const a = (t * hz + o) * TAU, x = Math.cos(a) * rx, y = fy - Math.max(0, Math.sin(a)) * lift; return [[x * .45 - lean * 60, (fy + 400) / 2 - 20 - Math.max(0, Math.sin(a)) * lift * .45], [x, y], Math.sin(a) > 0 ? lean * -.7 : 0]; });
// shared choreography: [left wrist, right wrist, hip shift, left kind, right kind]
const MOVES = [[[-205, -70], [165, 300], -26, 'point', 'fist'], [[-165, 300], [205, -70], 26, 'fist', 'point'], [[-205, -70], [165, 300], -26, 'point', 'fist'], [[-215, -60], [215, -60], 0, 'open', 'open'], [[-250, 250], [-60, 300], 34, 'fist', 'fist'], [[60, 300], [250, 250], -34, 'fist', 'fist'], [[-250, 250], [-60, 300], 34, 'fist', 'fist'], [[-225, 20], [225, 20], 0, 'open', 'open']];
function dance(t, sh, wide) {
  const b = (t - 22.2) / BEAT, n = Math.max(0, Math.floor(b)), k = back((b - n) / .45), A = MOVES[(n + 7) % 8], B = MOVES[n % 8], L = mix(A[0], B[0], k), R = mix(A[1], B[1], k), hop = Math.abs(Math.sin(b * Math.PI));
  return { hop, hip: lerp(A[2], B[2], k), aBack: [[-sh, 130], [-sh - 105, L[1] > 150 ? 290 : 190], [L[0] - wide, L[1]], L[1] > 150 ? -.3 : -.15, B[3], -1], aFront: [[sh, 130], [sh + 105, R[1] > 150 ? 290 : 190], [R[0] + wide, R[1]], R[1] > 150 ? .3 : .15, B[4]], n };
}
function boyP(t) {
  const M = MODE(t), e = D.env[Math.floor(t * 60)] || 0, sb = say('boy', t), p = { x: 292, y: 744, s: .82, r: 0, sx: 0, knit: t > 5.3, m: viseme('boy', t), bl: blink(t, 1.1), hy: Math.sin(t * 2.6) * 3 - (sb ? e * 16 : 0), hb: t * 3, sq: sb ? e * .03 : 0 };
  const R = (x, y, r, k) => [[118, 110], [215, 250], [x, y], r, k], Lf = (x, y, r, k) => [[-118, 110], [-215, 250], [x, y], r, k, -1];
  if (M === 'duel') {
    if (t < 4.28) {
      const hype = t < 2, j = hype ? Math.abs(Math.sin(t * 7.2)) : 0; Object.assign(p, { y: 744 - j * 46, sx: hype ? (j < .25 ? .05 : -.03) : 0, face: key(t, [[0, .5], [.9, .1], [2.4, .65]]), lx: key(t, [[0, .6], [.9, 0], [2.4, 1]]), brow: key(t, [[0, [1.3, 0, .4]], [2.4, [1, -.8, .3]]]), lid: .02, wide: 1.1, mood: key(t, [[0, 1], [2.45, -.2], [3.3, -.6]]), sweat: t > 2.6, tilt: key(t, [[0, -.08], [.45, .08], [.9, -.09], [1.3, .08], [1.7, -.07], [2.07, .08], [2.5, .03]]) });
      p.aBack = Lf(...key(t, [[0, [-175, 60, -.2]], [.9, [-190, -10, -.3]], [1.7, [-175, 90, -.2]]]), 'fist'); p.pBack = phone;
      p.aFront = t < 1.7 ? R(...key(t, [[0, [185, 20, .3]], [.45, [215, -40, .5]], [.9, [170, 40, .1]], [1.3, [215, -30, .5]]]), 'open') : R(180, t < 2.05 ? 50 : 10, .1, t < 2.07 ? 'snapA' : 'snapB');
      const l = j * 40; p.legs = [[[-90 - l, 590], [-90 - l * .4, 772 - l * .3], l * .01], [[90 + l, 590], [90 + l * .4, 772 - l * .3], -l * .01]];
    } else if (t < 7.72) {                                             // tornado
      const u = t - 4.28, up = ss(u / .7) * (1 - ss((t - 7.45) / .25) * .999), w = t * 17;
      Object.assign(p, { x: 292 + Math.sin(u * 5.2) * 46 * up, y: 744 - 130 * up - Math.sin(u * 4) * 34 * up, r: Math.sin(u * 6.3) * .3 * up, s: lerp(.82, .72, up), flip: u < 3.1 ? Math.cos(u * 12.2) : 1, wide: 1.35, pup: .55, lid: 0, lx: Math.cos(t * 20) * .7, ly: Math.sin(t * 20) * .7, brow: [1.6, -.6, 0], m: [.9, .8, .8], bl: 0 });
      p.aBack = Lf(-230 + Math.sin(w) * 20, 20 + Math.cos(w) * 70, -.7, 'open'); p.aFront = R(230 + Math.cos(w) * 20, 20 + Math.sin(w) * 70, .7, 'open'); p.legs = [[[-130, 560], [-170 + Math.sin(w) * 50, 720], .5], [[130, 560], [170 + Math.cos(w) * 50, 720], -.5]];
    } else {                                                           // new look
      const u = t - 7.72, q = Math.exp(-u * 8) * Math.cos(u * 30) * .22, sm = t > 9.95; Object.assign(p, { sx: q, face: key(t, [[7.7, 0], [8.7, .6], [10.3, .45]]), lx: key(t, [[7.7, 0], [8.7, .9]]), ly: key(t, [[7.7, .3], [8.3, .9], [8.65, 0], [10.05, -.5]], .12), wide: key(t, [[7.7, 1], [8, 1.3]], .1), pup: .68, lid: key(t, [[7.7, 0], [10.4, .2]]), brow: [1.4, -.7, 0], mood: -.7, bob: Math.sin(t * 9) * Math.exp(-u * 1.2), tilt: Math.sin(t * 22) * .05 * Math.exp(-Math.abs(u - .4) * 3), skin: t > 10.5 ? '#b9cf7c' : 0 });
      p.aBack = Lf(...key(t, [[7.7, [-225, 180, -.3]], [8, [-215, 10, -.4]], [8.35, [-70, 330, 1.1]], [8.75, [-215, 120, -.5]], [10.4, [-60, 300, 1]]]), 'open'); p.aFront = R(...key(t, [[7.7, [225, 180, .3]], [8, [215, 10, .4]], [8.35, [70, 330, -1.1]], [8.75, [215, 120, .5]], [10.45, [72, -44, -.5]]]), 'open');
      if (sm) p.r = -.05;
    }
  } else if (M === 'chase') {
    const go = t > 12.9, film = t > 16.5, a = Math.sin(t * 21); Object.assign(p, { x: 290 + Math.sin(t * 2.3) * 22, y: 744 - (go ? Math.abs(Math.sin(t * 4.2 * Math.PI)) * 44 : 0), r: go ? -.13 : 0, face: key(t, [[12.3, .5], [13, .7], [16.5, .3]]), lx: key(t, [[12.3, .8], [13, 1], [16.5, .4]]), ly: key(t, [[12.3, -.8], [12.9, 0]]), wide: film ? 1.12 : 1.3, pup: film ? 1 : .6, lid: 0, brow: film ? [1.5, 0, 0] : [1.5, -1, 0], mood: film ? 1 : -.8, sweat: !film, tilt: .1 + a * .03, bob: -1.1 + a * .3 });
    if (go) { p.legs = run(t, 4.2, 165, 210, 772, 1); p.fd = [-1, -1]; }
    p.aBack = go ? Lf(-215, 30 + a * 60, -.5, 'open') : Lf(-215, 10, -.4, 'open'); p.aFront = film ? R(188, -20 + a * 8, .12, 'fist') : go ? R(215, 30 - a * 60, .5, 'open') : R(215, 10, .4, 'open'); if (film) p.pFront = phone;
  } else if (M === 'table') {
    Object.assign(p, { face: key(t, [[18.2, .1], [18.6, .5], [20.6, .75]], .3, ss), lx: key(t, [[18.2, 0], [18.55, .95]], .1), ly: .2, wide: 1.22, pup: .62, lid: 0, brow: [1.5, -.6, .6], mood: -.3, tilt: key(t, [[18.2, 0], [18.7, .15]], .5, ss), r: 0, m: sb ? viseme('boy', t) : [t < 18.75 ? .3 : 0, .7, .6] });
    p.aBack = Lf(...key(t, [[18.2, [-150, 200, -.2]], [19.4, [-215, 120, -.6]]]), 'open'); p.aFront = R(182, 24 + Math.sin(t * 2) * 4, .05, 'fist'); p.pFront = potato;
  } else {
    const d = dance(t, 118, 0), end = t > 26.25; Object.assign(p, { x: 292 + d.hip, y: 744 - d.hop * 40, r: d.hip * .0016, sx: d.hop < .25 ? .05 : -.02, face: -.1, lx: 0, wide: 1.1, lid: .05, mood: 1, brow: [1.2, 0, .4], tilt: d.hip * -.004, bob: d.hip * .04, m: [end ? .8 : .45, 1.1, 0], aBack: d.aBack, aFront: d.aFront });
    p.legs = [[[-96 - d.hip * .6, 590 - d.hop * 20], [-92 - d.hip, 772 + (d.hip > 0 ? -d.hop * 50 : 0)]], [[96 - d.hip * .6, 590 - d.hop * 20], [92 - d.hip, 772 + (d.hip < 0 ? -d.hop * 50 : 0)]]];
    if (end) Object.assign(p, { y: 744, r: 0, x: 292, sx: 0, tilt: -.05, aBack: Lf(-215, 0, -.4, 'open'), aFront: R(215, 0, .4, 'open'), legs: null, ly: .8, wide: 1.3 });
  }
  return p;
}
function omaP(t) {
  const M = MODE(t), e = D.env[Math.floor(t * 60)] || 0, so = say('oma', t), p = { x: 775, y: 806, s: .9, r: 0, sx: so ? e * .018 : 0, m: viseme('oma', t), bl: blink(t, 0), hy: Math.sin(t * 2.1) * 3 - (so ? e * 11 : 0), gl: Math.sin(t * .8) * .5 };
  const R = (x, y, r, k) => [[150, 150], [255, 290], [x, y], r, k], Lf = (x, y, r, k) => [[-150, 150], [-255, 290], [x, y], r, k, -1], hip = R(120, 330, -.9, 'fist');
  p.aBack = Lf(-120, 330, .9, 'fist'); p.aFront = hip;
  if (M === 'duel') {
    if (t < 4.7) Object.assign(p, { face: key(t, [[0, -.35], [2.3, -.6]], .5, ss), lx: key(t, [[0, -.7], [2.3, -.9]]), lid: key(t, [[0, .46], [2.4, .58], [3.2, .34]]), brow: key(t, [[0, [0, 0, 0]], [2.4, [0, 0, 1.2]], [3.7, [-.3, 1, .6]]]), mood: key(t, [[0, -.5], [4.1, .6]]), tilt: key(t, [[0, 0], [3.25, .08], [3.8, -.04]]) }), p.aFront = R(140, 190, -.15, 'fist'), p.pFront = mug;
    else if (t < 7.8) Object.assign(p, { face: key(t, [[4.7, -.5], [6.1, -.1]], .4, ss), lx: key(t, [[4.7, -.9], [6.1, 0]]), ly: key(t, [[4.7, -.2], [6.1, -.7], [7.3, 0]]), lid: key(t, [[4.7, .4], [7.2, .55]]), brow: [0, .3, .9], mood: .7, tilt: key(t, [[4.7, 0], [6.1, .08]]) }), p.aFront = R(140, 190 - (t > 6.9 ? 40 : 0), -.15, 'fist'), p.pFront = mug;
    else Object.assign(p, { face: key(t, [[7.8, -.4], [9.6, -.55], [10.8, -.2]], .3), lx: key(t, [[7.8, -.9], [10, -.7], [10.8, -.9]]), ly: key(t, [[7.8, 0], [9.9, -.8], [10.9, 0]]), lid: .46, brow: key(t, [[7.8, [0, 0, 1]], [10.8, [-.5, 1, 0]]]), mood: key(t, [[7.8, .6], [9.8, -.7]]), tilt: key(t, [[7.8, 0], [10.8, .1]]) }), p.aFront = t < 9.7 ? hip : t < 10.75 ? R(190, 60, .1, 'point') : R(...key(t, [[10.75, [190, 60, .1]], [10.8, [84, 40, -.55]]]), 'open');
  } else if (M === 'chase') {
    const k = cl((t - 12.35) / .42), a = Math.sin(t * 26), top = 1400 - 540 - 660 * .6; p.x = 775 + Math.sin(t * 3) * 10; p.s = lerp(.9, .6, ss(k)); p.y = lerp(806, top, k) - Math.sin(k * Math.PI) * 190 + (t > 12.9 ? Math.sin(t * 19) * 8 : 0); p.r = k < 1 ? Math.sin(k * Math.PI) * .3 : Math.sin(t * 6) * .05;
    if (k >= 1) { p.legs = run(t, 5, 70, 90, 632, -.3); p.fd = [-1, -1]; }
    Object.assign(p, { face: -.5, lx: -.8, ly: .5, lid: key(t, [[12.3, .2], [14.7, .25], [16.5, .46]]), brow: key(t, [[12.3, [.6, 0, .6]], [14.7, [-.5, 1.3, 0]], [16.5, [0, 0, 1]]]), mood: key(t, [[12.3, .9], [14.7, -.3], [16.4, .8]]), aFront: R(190, 20 + a * 12, .4, 'open'), aBack: t > 14.7 && t < 16.5 ? Lf(-245, 40 + Math.sin(t * 15) * 30, -.9, 'point') : Lf(-210, 40 - a * 12, -.5, 'open') });
  } else if (M === 'table') Object.assign(p, { face: key(t, [[18.2, -.5], [21.2, -.1]]), lx: key(t, [[18.2, -.8], [21.3, 0]]), lid: key(t, [[18.2, .4], [20.4, .5], [21.4, .6]]), mood: key(t, [[18.2, .7], [20.4, .1], [21.4, .8]]), brow: key(t, [[18.2, [0, 0, .6]], [20.4, [-.3, .7, .2]], [21.4, [0, 0, 1.2]]]), aFront: t < 20.4 ? R(140, 180, -.2, 'fist') : R(200, 40 + Math.sin(t * 13) * 14 * (t < 21.6), .1, 'point'), pFront: t < 20.4 ? mug : null, shades: t > 21.75 });
  else {
    const d = dance(t, 150, 12), end = t > 26.1; Object.assign(p, { x: 775 + d.hip, y: 806 - d.hop * 34, r: d.hip * .0018, sx: d.hop < .25 ? .05 : -.02, face: 0, lx: 0, lid: .2, mood: 1, brow: [.5, 0, .8], tilt: d.hip * -.004, shades: t < 24.35, aBack: d.aBack, aFront: d.aFront });
    p.legs = [[[-72 - d.hip * .5, 560], [-76 - d.hip, 632 + (d.hip > 0 ? -d.hop * 40 : 0)]], [[72 - d.hip * .5, 560], [76 - d.hip, 632 + (d.hip < 0 ? -d.hop * 40 : 0)]]];
    if (end) Object.assign(p, { x: 775, y: 806, r: 0, sx: 0, legs: null, aBack: Lf(-120, 330, .9, 'fist'), aFront: hip, lid: .4, ly: 0, tilt: .05 });
  }
  const s = SN.find(s => t > s - .32 && t < s + .5);                   // THE snap: hand swells towards the viewer
  if (s) { const u = t - s, hit = u >= 0, k = u < 0 ? back((u + .32) / .2) : 1 - ss((u - .32) / .18), sh = hit ? Math.exp(-u * 14) * 14 : Math.sin(t * 90) * 3; p.aBack = p.aFront; p.pBack = p.pFront; p.pFront = null; p.aFront = [[-150, 150], [-262, 270], [-278 + sh, lerp(190, 70, k)], -.12 + (hit ? .14 : 0), hit ? 'snapB' : 'snapA', 1]; p.hs = 1 + .75 * k; p.lid = hit ? .5 : .3; p.brow = [-.1, .8, .9]; p.mood = .9; if (!so) p.m = [0, 1, 0]; }
  return p;
}
const actor = (f, p) => at(p.x, p.y, 0, 1, () => { g.translate(0, 330); g.rotate(p.r); g.translate(0, -330); g.translate(0, 640 * p.sx); g.scale(p.s * (1 + p.sx) * (p.flip ? Math.sign(p.flip) * Math.max(.22, Math.abs(p.flip)) : 1), p.s * (1 - p.sx)); f(p); });
function tornado(t, front) {
  const u = t - 4.3, a = ss(u / .3) * (1 - ss((t - 7.4) / .3)); if (a <= 0) return;
  for (let i = 0; i < 9; i++) { const y = 1390 - i * 112, w = (70 + i * 30) * a, x = 292 + Math.sin(t * 6 + i * .7) * (10 + i * 4), q = t * 16 + i * 1.3; g.lineCap = 'round';
    for (const [lw, c] of [[34, INK], [20, i % 2 ? '#dff4ff' : '#a5d8ee']]) { g.globalAlpha = front ? .85 * a : .7 * a; g.lineWidth = lw * (.6 + i * .06); g.strokeStyle = c; g.beginPath(); front ? g.ellipse(x, y, w, w * .24, 0, .25 + Math.sin(q) * .2, Math.PI * .8 + Math.sin(q) * .2) : g.ellipse(x, y, w, w * .24, 0, Math.PI, TAU); g.stroke(); } }
  g.globalAlpha = 1; if (front) for (let i = 0; i < 9; i++) { const q = t * 7 + i * .7, h = (i * 97 + t * 420) % 900; at(292 + Math.cos(q) * (110 + h * .24), 1370 - h, q * 2, .3, FOOD[[4, 5, 6, 0][i % 4]]); }
}
function snapFx(t) {
  SN.forEach((s, i) => { const u = t - s; if (u < 0 || u > .62) return; const x = 525, y = i === 2 ? 480 : 790, [a, b] = COL[i];
    for (const d of [0, .1]) { const k = (u - d) / .5; if (k > 0 && k < 1) { g.globalAlpha = 1 - k; const P = new Path2D; P.arc(x, y, 1150 * out3(k), 0, TAU); ink(P, 42 * (1 - k) + 10, INK); ink(P, 28 * (1 - k) + 2, d ? b : '#fff'); g.globalAlpha = 1; } }
    for (let n = 0; n < 14; n++) { const q = n * 2.4, d = 820 * out3(u / .6); star(x + Math.cos(q) * d * (.6 + rnd(n) * .6), y + Math.sin(q) * d * (.6 + rnd(n) * .6), 44 * (1 - u / .62), n + u * 6, ['#ffd75e', '#ff8fb0', '#8fe3ff'][n % 3]); } });
}
function world(t) {
  const M = MODE(t), off = scroll(t), B = boyP(t), O = omaP(t), chase = M === 'chase', run1 = t > 12.95 && t < 18.2;
  const hit = [4.2, 7.72, 12.25, 12.62, 18.05, 22.2, 26.2, 26.56].reduce((m, h) => t > h ? Math.max(m, Math.exp(-(t - h) * 7)) : m, 0), punch = SN.reduce((m, h) => t > h ? Math.max(m, Math.exp(-(t - h) * 5)) : m, 0), rum = run1 ? .22 : 0;
  const beat = M === 'disco' && t < 26.2 ? Math.exp(-((t - 22.2) / BEAT % 1) * 4) : 0;
  const z = 1.03 + .07 * punch + .018 * beat + key(t, [[0, 0], [3.2, .035], [4.7, 0], [9.7, .03], [12.3, 0], [18.3, .03], [22.2, 0]], .5, ss), rot = key(t, [[0, 0], [4.2, -.03], [7.72, .02], [9.7, 0], [12.9, .035], [14.7, -.025], [16.5, .03], [18.2, 0]], .4, ss) + (M === 'disco' ? Math.sin((t - 22.2) / BEAT * Math.PI / 2) * .018 : 0);
  g.save(); g.translate(W / 2, H / 2); g.rotate(rot); g.scale(z, z); g.translate(-540 + Math.sin(t * 71) * 24 * (hit + rum), -950 + Math.cos(t * 83) * 24 * (hit + rum) + Math.cos(t * 1.1) * 4);
  const o = ((off % 1500) + 1500) % 1500; for (const k of [-2, -1, 0, 1]) g.drawImage(BGs, -210 + o + k * 1500, -90); 
  if (M === 'disco') { g.fillStyle = 'rgba(46,8,92,.66)'; g.fillRect(-400, -200, 1900, 1600); }
  SN.forEach((s, i) => { const u = t - s; if (u >= 0 && u < .5) rays(t, COL[i][0], COL[i][1], .92 * (1 - ss((u - .15) / .35)), 525, i === 2 ? 480 : 790); });
  if (run1) { g.fillStyle = 'rgba(255,250,225,.55)'; for (let i = 0; i < 16; i++) { const x = (rnd(i) * 2400 + off * (1.6 + rnd(i + 5))) % 2400 - 700, y = 120 + rnd(i + 9) * 1150; g.fillRect(x, y, 260 + rnd(i + 2) * 320, 5 + rnd(i) * 7); } }
  floor(t, off, M === 'disco');
  for (let n = 0; n < 16; n++) { const u = (t * .05 + rnd(n)) % 1; g.fillStyle = `rgba(255,246,200,${.5 * Math.sin(u * Math.PI)})`; g.fill(ell(80 + rnd(n + 9) * 900 + Math.sin(t + n) * 20, 300 + u * 900, 4 + rnd(n + 3) * 4, 4 + rnd(n + 3) * 4, 6)); }
  if (M === 'disco') {
    g.save(); g.globalCompositeOperation = 'screen'; for (let i = 0; i < 6; i++) { const a = Math.sin(t * 1.7 + i * 1.9) * .6 + (i - 2.5) * .16, q = g.createLinearGradient(540, 100, 540 + Math.sin(a) * 1500, 1500); q.addColorStop(0, `hsla(${i * 60 + t * 60},95%,62%,.75)`); q.addColorStop(1, `hsla(${i * 60 + t * 60},95%,50%,0)`); g.fillStyle = q; g.beginPath(); g.moveTo(540, 110); g.lineTo(540 + Math.sin(a - .09) * 1800, 1500); g.lineTo(540 + Math.sin(a + .09) * 1800, 1500); g.fill(); } g.restore();
    const by = lerp(-250, 110, back((t - 22.3) / .4)); tube([[540, -200], [540, by - 80]], 8, '#cfd6e6', { lw: 4, shade: 0 }); paint(ell(540, by, 88), '#cfd6f2', { deco() { for (let y = -4; y < 4; y++) for (let x = -5; x < 5; x++) { g.fillStyle = `hsl(${rnd(x * 9 + y * 5 + Math.floor(t * 8)) * 360},80%,${60 + rnd(x + y * 7 + Math.floor(t * 8)) * 35}%)`; g.fillRect(540 + x * 20 + 2, by + y * 24 + 2, 16, 20); } } });
    const hop = Math.abs(Math.sin((t - 22.2) / BEAT * Math.PI)); if (t < 26.3) { shadow(535, 90, 1345); kloss(535, 1255 - hop * 70, 84, Math.sin(t * 6) * .3, t, hop < .25 ? .1 : -.04); }
    for (const [k, x, d] of [[4, 90, 0], [5, 1000, .5]]) { const h2 = Math.abs(Math.sin(((t - 22.2) / BEAT + d) * Math.PI)); at(x, 1340 - h2 * 60, Math.sin(t * 6 + d) * .15, .62, FOOD[k]); }
  }
  if (chase) { const q = cl((t - 12.38) / .24), sq = t > 12.62 ? Math.exp(-(t - 12.62) * 7) * Math.cos((t - 12.62) * 28) * .2 : 0;
    for (let i = 0; i < 5; i++) { const x = (i * 520 + off) % 2600 - 600; if (run1) at(x, 1345 - Math.abs(Math.sin(t * 9 + i * 2)) * 90, Math.sin(t * 8 + i) * .5, .6, FOOD[[2, 5, 3, 7, 4][i]]); }
    shadow(775, 250 * q); if (q > 0) kloss(775 + (run1 ? Math.sin(t * 5) * 12 : 0), 1130 - (1 - q * q) * 1500 - (run1 ? Math.abs(Math.sin(t * 9.5)) * 18 : 0), 270, -off / 270, t, sq);
  } else if (M !== 'table') shadow(O.x, 200 - (806 - O.y) * .8);
  const air = Math.max(0, 744 - B.y); M !== 'table' && shadow(B.x, 150 - air * .25);
  if (run1) for (let i = 0; i < 12; i++) { const q = (t * 2.6 + i / 12) % 1, src = i % 2 ? 360 : 960, x = src + q * 340, r = (20 + 46 * q) * (1 - q); g.fillStyle = 'rgba(255,244,220,.85)'; const P = ell(x, 1400 - q * 70 - rnd(i) * 30, r, r, 8); g.fill(P); ink(P, 5); }
  tornado(t, 0);
  actor(boy, B); tornado(t, 1);
  if (t > 9.45 && t < 12.5) {                                          // laundry arrives by zip line
    const x = key(t, [[9.4, 1300], [9.5, 540]], .55), y = 300; tube([[-300, 215], [x, 262], [1400, 205]], 8, '#fff3dc', { lw: 5, shade: 0 }); at(x, y + 34, Math.sin((t - 9.5) * 7) * .35 * Math.exp(-(t - 9.5) * .9), .84, () => { g.translate(0, 150); hoodie(0); });
    for (let n = 0; n < 3; n++) { const P = curve([0, 1, 2, 3, 4].map(j => [x - 60 - j * 34, 520 + n * 46 + Math.sin(j * 1.6 - t * 7 + n) * 20])); g.globalAlpha = .8 * ss((t - 9.9) / .3); ink(P, 20, '#8fb52f'); g.globalAlpha = 1; }
    for (let n = 0; n < 6; n++) { const a = t * (3 + n * .4) + n * 1.9, fx = x + Math.cos(a) * (90 + n * 14), fy = 470 + Math.sin(a * 1.4) * 130; g.fillStyle = INK; g.fill(ell(fx, fy, 10, 8)); g.fillStyle = 'rgba(220,240,255,.85)'; g.fill(ell(fx - 7, fy - 10, 9, 5, 6, .6)); g.fill(ell(fx + 7, fy - 10, 9, 5, 6, -.6)); }
  }
  actor(oma, O);
  if (M === 'table') { g.save(); g.translate(0, -225 + (1 - out3((t - 18.22) / .2)) * 700); table(t); g.restore(); food(t, FT); }
  puff(292, 760, (t - 5.15) / .7, 1.05); puff(292, 1330, (t - 7.72) / .5, .5); puff(540, 960, (t - 18.08) / .6, 2.1); puff(540, 1000, (t - 22.2) / .5, 1.9);
  if (run1) for (let i = 0; i < 3; i++) { const x = (i * 1100 + off * 1.7) % 3300 - 700; at(x, 1700 - Math.abs(Math.sin(t * 7 + i * 2)) * 60, Math.sin(t * 7 + i) * .4, 1.25, FOOD[[1, 6, 0][i]]); }
  snapFx(t); g.restore();
  if (t > 6.1 && t < 7.9) { const k = t < 7.6 ? back((t - 6.1) / .22) : 1 - ss((t - 7.6) / .2); k > .01 && at(775, 290, .05 + Math.sin(t * 5) * .015, k, () => {   // 1962 polaroid
    g.fillStyle = 'rgba(40,10,50,.35)'; g.fill(rr(-226, -206, 480, 444, 14)); g.fillStyle = '#fffaf0'; g.fill(rr(-240, -222, 480, 444, 14)); ink(rr(-240, -222, 480, 444, 14), 9); g.save(); g.beginPath(); g.rect(-214, -196, 428, 316); g.clip(); g.translate(-214, -196 - 250 * .4); g.scale(.4, .4); sixties(t + 1); g.restore(); lettering('1962', 76, '#d9303f', '#fff', 168); }); }
  if (t > 26.26) { const u = t - 26.34, q = cl(u / .22), d = u - .22, sq = d > 0 ? Math.exp(-d * 8) * Math.cos(d * 32) * .2 : -.12; at(540, 1800 - (1 - q * q) * 2100, 0, [2.9 * (1 + sq), 2.9 * (1 - sq)], FOOD[0]); if (d > 0) { for (let i = 0; i < 3; i++) { const P = curve([0, 1, 2, 3].map(j => [400 + i * 140 + Math.sin(j * 1.5 + t * 6 + i) * 22, 1390 - j * 50])); g.globalAlpha = .7; ink(P, 24, '#fff'); g.globalAlpha = 1; } at(540, 290, -.06, back(d / .14), () => lettering('ISS!', 240, '#fff', '#e2483d')); } }
  SN.slice(0, 4).forEach((s, i) => { const u = t - s; if (u > 0 && u < .55) at(540, 290, -.08 + i * .05, back(u / .14) * (1 - ss((u - .42) / .13)), () => lettering('SCHNIPS!', 138, '#fff', COL[i][0])); });
  if (t >= 2.07 && t < 2.75) at(545, 690 - (t - 2.07) * 90, .1, back((t - 2.07) / .15), () => { g.globalAlpha = 1 - ss((t - 2.5) / .25); lettering('pff', 92, '#fff', '#9f92c6'); g.globalAlpha = 1; });
}
function burst(t, a, b, x = 540, y = 960) { g.fillStyle = a; g.fillRect(0, 0, W, H); g.fillStyle = b; for (let i = 0; i < 16; i++) { const u = i / 16 * TAU + t * .5; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(u) * 1800, y + Math.sin(u) * 1800); g.lineTo(x + Math.cos(u + .17) * 1800, y + Math.sin(u + .17) * 1800); g.fill(); }
  for (let y2 = 0; y2 < H; y2 += 44) for (let x2 = (y2 / 44 & 1) * 22; x2 < W; x2 += 44) { const d = Math.hypot(x2 - x, y2 - y) / 1100, r = 15 * cl(d - .35); if (r > 1) { g.fillStyle = 'rgba(42,20,32,.28)'; g.beginPath(); g.arc(x2, y2, r, 0, TAU); g.fill(); } } }
function lettering(s, size, fill, edge, y = 0) { g.font = `900 ${size}px Unb`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.strokeStyle = INK; g.lineWidth = size * .3; g.strokeText(s, 0, y + size * .07); g.strokeText(s, 0, y); g.strokeStyle = edge; g.lineWidth = size * .12; g.strokeText(s, 0, y); g.fillStyle = fill; g.fillText(s, 0, y); }
function sixties(t) {                                                    // 1962
  const sn = t > 7.85, x = Math.sin(t * 40) * 2; burst(0, '#e6a03c', '#f0b95c', 540, 900);
  g.fillStyle = '#b5562b'; g.fillRect(0, 1380, W, 600); for (let i = 0; i < 9; i++) { g.fillStyle = 'rgba(255,230,160,.25)'; g.fill(ell(540 + (i - 4) * 150, 1480, 60, 16)); }
  for (const [i, bx] of [[0, 130], [1, 950]]) at(bx, 980 + (sn ? 30 : 0), (sn ? (i ? .25 : -.25) * back((t - 7.85) / .25) : 0), 1, () => {        // greasers, hats off
    paint(blob([[-120, 620], [-130, 200], [-60, 130], [60, 130], [130, 200], [120, 620]]), '#3a2530', { deco() { g.fillStyle = '#fff3dc'; g.fillRect(-30, 120, 60, 400); } }); tube([[0, 150], [0, 90]], 56, '#f3bfa2'); paint(ell(0, 0, 92, 108), '#f3bfa2'); paint(blob([[-96, -20], [-100, -100], [-20, -150], [90, -130], [110, -60], [40, -84], [-60, -70]]), '#2f1712'); for (const s of [-1, 1]) eye(s * 34, 0, 26, sn ? 36 : 24, { lx: i ? -.9 : .9, lid: sn ? 0 : .3, skin: '#e3a68c', pup: sn ? .6 : 1 }); mouth(0, 56, 26, sn ? [1, .8, 1] : [0, 1, 0], .5);
    if (sn) { const u = t - 7.85; at(0, -150 - u * 900 + u * u * 700, u * 8, 1, () => { paint(ell(0, 0, 100, 22), '#5a2f18'); paint(rr(-60, -70, 120, 70, 20), '#5a2f18'); }); } });
  at(540 + x, 1050, 0, 1.5, () => oma({ young: 1, face: key(t, [[6.9, -.2], [7.8, .1]]), lid: key(t, [[6.9, .5], [7.85, .62]]), low: .05, mood: 1, brow: [.5, 0, .8], m: [0, 1, 0], tilt: Math.sin(t * 6) * .06, hy: -Math.abs(Math.sin(t * 6)) * 8, aBack: [[-82, 110], [-190, 220], [-90, 300], 1, 'fist', -1], aFront: [[82, 110], [200, 210], [190, sn ? 30 : 60], .1, sn ? 'snapB' : 'snapA'] }));
  if (sn) for (let i = 0; i < 10; i++) { const u = (t - 7.85) * 3; star(825 + Math.cos(i * .63) * 260 * out3(u), 900 + Math.sin(i * .63) * 260 * out3(u), 34 * (1 - cl(u * .5)), i, '#fff3dc'); }
  g.globalCompositeOperation = 'color'; g.fillStyle = 'rgba(196,140,70,.62)'; g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'source-over';
  const f = Math.floor(t * 12); for (let i = 0; i < 4; i++) { g.fillStyle = `rgba(255,245,215,${.25 + rnd(f + i) * .3})`; g.fillRect(rnd(f * 3 + i) * W, 0, 2 + rnd(i + f) * 3, H); } for (let i = 0; i < 9; i++) { g.fillStyle = 'rgba(40,20,10,.6)'; g.fill(ell(rnd(f * 7 + i) * W, rnd(f * 5 + i * 3) * H, 3 + rnd(i) * 7, 3, 6)); }
  const q = g.createRadialGradient(540, 960, 600, 540, 960, 1180); q.addColorStop(0, 'rgba(40,15,5,0)'); q.addColorStop(1, 'rgba(40,15,5,.85)'); g.fillStyle = q; g.fillRect(0, 0, W, H);
}
// ---------- type ----------
function chunks(l) { if (l.ch) return l.ch; const r = [[]]; let n = 0; for (const w of l.words) { if (r.at(-1).length && (n + w[0].length > 15 || /[!?.:,]$/.test(r.at(-1).at(-1)[0]))) { r.push([]); n = 0; } r.at(-1).push(w); n += w[0].length + 1; } return l.ch = r; }
function caption(t) {
  for (const l of D.lines) { const C = chunks(l); for (let i = 0; i < C.length; i++) { const a = C[i][0][1] - .04, b = C[i + 1]?.[0][1] - .04 || l.end + .15; if (t < a || t >= b) continue;
    const txt = C[i].map(w => w[0].toUpperCase()), col = l.who === 'oma' ? '#ffd75e' : '#5ff0cf'; let size = 78; g.font = `900 ${size}px Unb`; const sp = 24; let tw = txt.reduce((s, w) => s + g.measureText(w).width, 0) + sp * (txt.length - 1); if (tw > 900) { size *= 900 / tw; tw = 900; g.font = `900 ${size}px Unb`; }
    at(540, 1545, l.who === 'oma' ? .015 : -.015, .8 + .2 * back((t - a) / .13), () => { let x = -tw / 2; C[i].forEach((w, j) => { const on = t >= w[1] - .03, ww = g.measureText(txt[j]).width; g.textAlign = 'left'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.strokeStyle = INK; g.lineWidth = size * .34; g.strokeText(txt[j], x, 6); g.strokeText(txt[j], x, 0); x += ww + sp * size / 78; }); x = -tw / 2; C[i].forEach((w, j) => { g.fillStyle = t >= w[1] - .03 ? col : '#fff'; g.fillText(txt[j], x, 0); x += g.measureText(txt[j]).width + sp * size / 78; }); }); } }
}
function sticker(lines, y, r, k, bg = '#fff', fg = INK) { if (k <= 0) return; at(540, y, r, k, () => { g.font = '900 50px Unb'; lines.forEach((s, i) => { const w = g.measureText(s).width + 64, yy = i * 84; g.fillStyle = INK; g.fill(rr(-w / 2 - 7, yy - 45 - 2, w + 14, 104, 28)); g.fillStyle = bg; g.fill(rr(-w / 2, yy - 42, w, 88, 22)); }); lines.forEach((s, i) => { g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 0, i * 84 + 4); }); }); }

const A = new OffscreenCanvas(W, H), BL = new OffscreenCanvas(270, 480); let BGs;
function one(t) { g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; seed = 0; world(t); }
function draw(t) {
  if (!BG) { init(); BGs = new OffscreenCanvas(1500, 2100); const b = BGs.getContext('2d'); b.filter = 'blur(2.5px)'; for (const q of [-1500, 1500, 0]) b.drawImage(BG, q, 0); b.filter = 'none'; b.fillStyle = 'rgba(96,30,96,.13)'; b.fillRect(0, 0, 1500, 2100); }
  const main = cv.getContext('2d'), ac = A.getContext('2d'); main.setTransform(1, 0, 0, 1, 0, 0); main.globalAlpha = 1; main.globalCompositeOperation = 'source-over'; boil = Math.floor(t * 8);
  g = ac; one(t); main.drawImage(A, 0, 0);
  main.globalAlpha = 1; g = main;
  const bl = BL.getContext('2d'); bl.filter = 'blur(9px) brightness(.82) contrast(1.7)'; bl.drawImage(cv, 0, 0, 270, 480); bl.filter = 'none'; g.globalCompositeOperation = 'screen'; g.globalAlpha = t > 22.2 ? .4 : .2; g.drawImage(BL, 0, 0, W, H); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  const v = g.createRadialGradient(540, 900, 700, 540, 960, 1250); v.addColorStop(0, 'rgba(40,5,60,0)'); v.addColorStop(1, 'rgba(40,5,60,.5)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
  seed = 9000; if (t < 3.3) sticker(['POV: Du zeigst Oma', 'einen TikTok-Trend'], 190, -.03, t < .12 ? 1 : 1 - ss((t - 3.15) / .15));
  if (t > 24.2 && t < 26.15) sticker(['Antworte Oma!'], 290, -.03, back((t - 24.2) / .2), '#ffd75e');
  caption(t);
  g.globalCompositeOperation = 'overlay'; g.globalAlpha = .07; const f = Math.floor(t * 12); g.drawImage(GR, -rnd(f) * 200, -rnd(f + 5) * 200, 1480, 2400); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
}
