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
const SN = [7, 7.5, 8, 8.5], GY = 1400, BEAT = .5, T0 = 9;
const COL = [['#7a3fd0', '#ffd75e'], ['#e0359a', '#9be22d'], ['#c42a3a', '#ffc93c'], ['#0f9f86', '#fff3a8']];
function floor(t, off, disco) {
  const Y = r => 1306 + 30 * r + 8 * r * r, X = (x, y) => 540 + (x - 540) * (1 + (y - 1306) / 620), o = ((off % 300) + 300) % 300;
  g.fillStyle = '#f4dfb4'; g.fillRect(-900, 1306, 2900, 1000);
  for (let r = 0; r < 9; r++) for (let i = -9; i < 17; i++) { const odd = (i + r) & 1, x = i * 150 + o, y = Y(r), y2 = Y(r + 1); if (!odd && !disco) continue;
    g.fillStyle = disco ? `hsl(${(rnd(i * 7 + r * 13 + Math.floor((t - T0) / BEAT)) * 5 | 0) * 62 + 190},85%,${odd ? 58 : 40}%)` : '#c9553f'; g.beginPath(); g.moveTo(X(x, y), y); g.lineTo(X(x + 150, y), y); g.lineTo(X(x + 150, y2), y2); g.lineTo(X(x, y2), y2); g.fill(); if (disco) { g.lineWidth = 5; g.strokeStyle = '#2a1040'; g.stroke(); } }
  const q = g.createLinearGradient(0, 1306, 0, 1420); q.addColorStop(0, 'rgba(60,10,70,.55)'); q.addColorStop(1, 'rgba(60,10,70,0)'); g.fillStyle = q; g.fillRect(-900, 1306, 2900, 120); g.fillStyle = '#7c4327'; g.fillRect(-900, 1294, 2900, 20); g.fillStyle = INK; g.fillRect(-900, 1312, 2900, 6);
}
const shadow = (x, w, y = GY + 14, a = .36) => { g.fillStyle = `rgba(50,8,60,${a})`; g.fill(ell(x, y, w, w * .15)); };
function rays(t, a, b, al, x = 540, y = 900) { g.save(); g.globalAlpha = al; burst(t, a, b, x, y); g.restore(); }
// shared choreography: [left wrist, right wrist, hip shift, left kind, right kind]
const MOVES = [[[-205, -70], [165, 300], -26, 'point', 'fist'], [[-165, 300], [205, -70], 26, 'fist', 'point'], [[-205, -70], [165, 300], -26, 'point', 'fist'], [[-215, -60], [215, -60], 0, 'open', 'open'], [[-250, 250], [-60, 300], 34, 'fist', 'fist'], [[60, 300], [250, 250], -34, 'fist', 'fist'], [[-250, 250], [-60, 300], 34, 'fist', 'fist'], [[-225, 20], [225, 20], 0, 'open', 'open']];
function dance(t, sh, wide) {
  const b = (t - T0) / BEAT, n = Math.max(0, Math.floor(b)), k = back((b - n) / .45), A = MOVES[(n + 7) % 8], B = MOVES[n % 8], L = mix(A[0], B[0], k), R = mix(A[1], B[1], k), hop = Math.abs(Math.sin(b * Math.PI));
  return { hop, hip: lerp(A[2], B[2], k), aBack: [[-sh, 130], [-sh - 105, L[1] > 150 ? 290 : 190], [L[0] - wide, L[1]], L[1] > 150 ? -.3 : -.15, B[3], -1], aFront: [[sh, 130], [sh + 105, R[1] > 150 ? 290 : 190], [R[0] + wide, R[1]], R[1] > 150 ? .3 : .15, B[4]], n };
}
const actor = (f, p) => at(p.x, p.y, 0, 1, () => { g.translate(0, 330); g.rotate(p.r); g.translate(0, -330); g.translate(0, 640 * p.sx); g.scale(p.s * (1 + p.sx) * (p.flip ? Math.sign(p.flip) * Math.max(.22, Math.abs(p.flip)) : 1), p.s * (1 - p.sx)); f(p); });

const lookAt = t => t < 7 ? 0 : t < 7.5 ? 1 : t < 8 ? 2 : t < 8.5 ? 3 : t < 10 ? 4 : t < 11 ? 2 : t < 12 ? 1 : 0;
const hop = (t, f = 2) => Math.abs(Math.sin(t * Math.PI * f));
function boyP(t, v = 0) {
  const e = D.env[Math.floor(t * 60)] || 0, n = lookAt(t), p = { x: 292, y: 744, s: .82, r: 0, sx: 0, look: LOOK[n][0], m: viseme('boy', t), bl: blink(t, 1.3), hy: Math.sin(t * 2.6) * 3 - e * 16, hb: t * 3, sq: e * .03, lid: .04, wide: 1.06, mood: 1, brow: [1, 0, .4] };
  const R = (x, y, r, k) => [[118, 110], [215, 250], [x, y], r, k], Lf = (x, y, r, k) => [[-118, 110], [-215, 250], [x, y], r, k, -1];
  if (t < 3) { Object.assign(p, { y: 744 - hop(t) * 26, sx: hop(t) < .25 ? .04 : -.015, face: key(t, [[0, .15], [1.75, .5], [2.3, .1]]), lx: key(t, [[0, 0], [1.75, .9], [2.3, 0]]), tilt: key(t, [[0, .05], [.5, -.07], [1, .07], [1.5, -.06], [2, .05]]), brow: key(t, [[0, [1, 0, .4]], [1.0, [1.3, 0, 1]], [1.8, [.8, .2, 0]]]), aBack: Lf(-180, 60 - hop(t) * 16, -.2, 'fist'), pBack: phone, aFront: t < .85 ? R(205, 20 + Math.sin(t * 16) * 20, .2 + Math.sin(t * 16) * .35, 'open') : R(...key(t, [[.85, [205, 30, .2]], [.95, [176, 30, -.1]], [1.75, [185, 60, .6]]]), 'point') }); }
  else if (t < 6) { const u = t - v * .09; Object.assign(p, { y: 744 - (t > 4.46 ? hop(u) * 34 : 0), face: key(t, [[3, .4], [3.5, .2], [4.46, 0]]), lx: key(t, [[3, .8], [3.5, .7], [4.0, 0], [4.46, 0]]), ly: key(t, [[3, 0], [3.5, -.3], [4.46, 0]]), wide: key(t, [[3, 1], [3.55, 1.3], [4.5, 1.08]], .1), tilt: Math.sin(u * 6.28) * .08, aBack: Lf(...key(u, [[3, [-170, 190, -.3]], [3.55, [-210, 20, -.5]], [4.46, [-190, -40, -.3]], [5, [-225, 90, -.5]], [5.5, [-190, -40, -.3]]]), 'open'), aFront: R(...key(u, [[3, [170, 190, .3]], [3.55, [215, 40, .5]], [4.46, [225, 90, .5]], [5, [190, -40, .3]], [5.5, [225, 90, .5]]]), v & 1 ? 'point' : 'open') }); }
  else if (t < 9) { const my = t < 7.3 || (t > 7.72 && t < 8.3), s = my ? (t < 7.3 ? 7 : 8) : 0, u = s ? t - s : 0, hit = s && u >= 0; Object.assign(p, { face: key(t, [[6, .4], [7.05, 0], [7.4, .4], [7.55, 0], [8.55, .6]]), lx: key(t, [[6, .8], [7.05, 0], [8.62, .9]], .1), ly: key(t, [[6, 0], [7.1, .3], [7.5, 0], [8.75, .9]], .1), wide: t > 8.55 ? 1.3 : 1.06, mood: t > 8.55 ? -.1 : 1, brow: t > 8.55 ? [1.5, -.6, 0] : [1, 0, .5], tilt: Math.sin(t * 12.57) * .05, y: 744 - (t > 7 ? hop(t) * 46 : 0), sx: t > 7 && hop(t) < .25 ? .05 : 0, aBack: Lf(...key(t, [[6, [-120, 320, .9]], [7, [-215, 30, -.4]], [7.5, [-120, 320, .9]], [8, [-215, 30, -.4]], [8.62, [-205, 150, -.5]]]), t < 7 || (t > 7.5 && t < 8) ? 'fist' : 'open'), aFront: R(205, my ? 60 : 150, .12, my ? (hit ? 'snapB' : 'snapA') : 'open'), hs: my ? 1.55 : 1 }); }
  else if (t < 12) { const d = dance(t, 118, 0); Object.assign(p, { x: 292 + d.hip, y: 744 - d.hop * 44, r: d.hip * .0016, sx: d.hop < .25 ? .05 : -.02, wide: 1.1, brow: [1.2, 0, .4], tilt: d.hip * -.004, aBack: d.aBack, aFront: d.aFront, legs: [[[-96 - d.hip * .6, 590 - d.hop * 20], [-92 - d.hip, 772 + (d.hip > 0 ? -d.hop * 50 : 0)]], [[96 - d.hip * .6, 590 - d.hop * 20], [92 - d.hip, 772 + (d.hip < 0 ? -d.hop * 50 : 0)]]] }); }
  else Object.assign(p, { y: 744 - hop(t) * 22, face: key(t, [[12, 0], [12.7, .3], [13.5, 0]]), lx: key(t, [[12, 0], [12.7, .8], [13.3, 0], [13.7, .4], [14.3, 0]]), ly: key(t, [[12, 0], [13.7, .8], [14.3, 0]]), tilt: key(t, [[12, -.06], [12.5, .07], [13, -.06], [13.5, .06], [14, -.05], [14.5, .05]]), aBack: Lf(...key(t, [[12, [-190, 0, -.3]], [12.7, [-215, 60, -.5]], [13.6, [-120, 300, .6]]]), 'open'), aFront: R(...key(t, [[12, [180, 40, -.1]], [12.7, [215, 30, .5]], [13.6, [150, 330, 2.6]]]), 'point') });
  return p;
}
function omaP(t, v = 0) {
  const n = lookAt(t), p = { x: 775, y: 806, s: .9, r: 0, sx: 0, look: LOOK[n][1], bl: blink(t, .4), hy: Math.sin(t * 2.1) * 3, gl: Math.sin(t * .8) * .5, lid: .42, mood: .2, m: [0, 1, 0] };
  const R = (x, y, r, k) => [[150, 150], [255, 290], [x, y], r, k], Lf = (x, y, r, k) => [[-150, 150], [-255, 290], [x, y], r, k, -1], hip = R(120, 330, -.9, 'fist');
  p.aBack = Lf(-120, 330, .9, 'fist'); p.aFront = hip;
  if (t < 3) Object.assign(p, { face: key(t, [[0, -.25], [1, -.45], [1.9, 0]], .4, ss), lx: key(t, [[0, -.3], [1, -.8], [1.9, 0]]), lid: key(t, [[0, .46], [1.9, .34]]), brow: key(t, [[0, [0, 0, 0]], [1, [0, 0, 1.2]], [1.9, [.3, 0, .8]]]), mood: key(t, [[0, -.4], [1.9, .9]]), tilt: key(t, [[0, 0], [1.9, .07]]), aFront: R(140, 190 - (t > 1.9 ? 30 : 0), -.15, 'fist'), pFront: mug });
  else if (t < 6) { const u = t + v * .07, th = (a) => t > a - .2 && t < a + .15; Object.assign(p, { y: 806 - (t > 4.46 ? hop(u + .25) * 26 : 0), face: key(t, [[3, -.3], [4.46, 0]]), lx: key(t, [[3, -.7], [4.46, 0]]), lid: .3, brow: [0, .4, .9], mood: .8, aFront: t < 4.46 ? R(...(th(3.55) || th(4.0) ? [150, 10, -.5] : [215, 30, .5]), 'open') : R(...key(u, [[4.46, [205, -20, .3]], [5, [215, 120, .5]], [5.5, [205, -20, .3]]]), 'open'), aBack: t < 4.46 ? p.aBack : Lf(...key(u, [[4.46, [-215, 120, -.5]], [5, [-205, -20, -.3]], [5.5, [-215, 120, -.5]]]), 'open') }); }
  else if (t < 9) { Object.assign(p, { face: key(t, [[6, -.3], [7.05, 0], [8.62, -.4]]), lx: key(t, [[6, -.8], [7.05, 0], [8.62, -.8]]), lid: .3, brow: [.2, .5, .9], mood: .9, tilt: -Math.sin(t * 12.57) * .05, y: 806 - (t > 7 ? hop(t) * 34 : 0), sx: t > 7 && hop(t) < .25 ? .05 : 0, aFront: R(...key(t, [[6, [120, 330, -.9]], [7, [205, 20, .35]], [7.5, [120, 330, -.9]], [8, [205, 20, .35]], [8.5, [120, 330, -.9]]]), t < 7 || t > 8.5 || (t > 7.5 && t < 8) ? 'fist' : 'open') });
    const s = [7.5, 8.5].find(s => t > s - .24 && t < s + .24); if (s) { const u = t - s, hit = u >= 0, k = u < 0 ? back((u + .24) / .15) : 1; p.aFront = [[-150, 150], [-262, 270], [-278, lerp(190, 70, k)], hit ? .02 : -.12, hit ? 'snapB' : 'snapA', 1]; p.hs = 1 + .7 * k; p.aBack = R(205, 60, .3, 'open'); } }
  else if (t < 12) { const d = dance(t, 150, 12); Object.assign(p, { x: 775 + d.hip, y: 806 - d.hop * 36, r: d.hip * .0018, sx: d.hop < .25 ? .05 : -.02, lid: .25, mood: 1, m: [.5, 1, 0], brow: [.5, 0, .8], tilt: d.hip * -.004, aBack: d.aBack, aFront: d.aFront, legs: [[[-72 - d.hip * .5, 560], [-76 - d.hip, 632 + (d.hip > 0 ? -d.hop * 40 : 0)]], [[72 - d.hip * .5, 560], [76 - d.hip, 632 + (d.hip < 0 ? -d.hop * 40 : 0)]]] }); }
  else Object.assign(p, { y: 806 - hop(t + .25) * 16, lx: key(t, [[12, 0], [13.7, -.3], [14.3, 0]]), ly: key(t, [[12, 0], [13.7, .8], [14.3, 0]]), lid: key(t, [[12, .32], [14.3, .2]]), brow: key(t, [[12, [.2, 0, .9]], [14.3, [.9, 0, .5]]]), mood: 1, tilt: key(t, [[12, .06], [13, -.06], [14, .06]]), aFront: R(...key(t, [[12, [205, 30, .25]], [13.6, [215, 60, .2]]]), 'point'), aBack: t > 14.1 && t < 14.62 ? Lf(-95, 310 + (t > 14.3 && t < 14.42 ? 40 : 0), 2.9, 'point') : p.aBack });
  return p;
}
const _boy = boy; boy = p => { if (!p.hs || p.hs === 1) return _boy(p); const a = p.aFront; _boy({ ...p, aFront: null }); const L = p.look || {}; arm(a, 74, L.top || '#20c7a2', L.cuff || '#14967b', SKIN.boy, null, p.hs); };
function kitchenBack(t) { g.drawImage(BGs, -210, -90); for (const k of [-1500, 1500]) g.drawImage(BGs, -210 + k, -90); }
function lab(t) {                                                      // ring light + phone tripod make the kitchen a studio
  const P = new Path2D; P.arc(540, 560, 232, 0, TAU); tube([[540, 800], [540, 1330]], 16, '#3a3d55', { lw: 6, shade: 0 }); for (const s of [-1, 1]) tube([[540, 1230], [540 + s * 110, 1350]], 14, '#3a3d55', { lw: 6, shade: 0 });
  const q = g.createRadialGradient(540, 560, 120, 540, 560, 480); q.addColorStop(0, 'rgba(255,244,214,.25)'); q.addColorStop(.48, 'rgba(255,244,214,.6)'); q.addColorStop(1, 'rgba(255,244,214,0)'); g.fillStyle = q; g.fillRect(0, 50, 1080, 1050); ink(P, 62); ink(P, 46, '#fffbe9'); ink(P, 20, '#ffffff');
}
function neon(s, x, y, size, c, on = 1) { g.font = `900 ${size}px Unb`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.save(); g.globalAlpha = on; g.shadowColor = c; g.shadowBlur = 50; g.strokeStyle = INK; g.lineWidth = size * .3; g.strokeText(s, x, y); g.shadowBlur = 30; g.strokeStyle = c; g.lineWidth = size * .13; g.strokeText(s, x, y); g.restore(); g.fillStyle = on > .6 ? '#fff' : '#cbb'; g.fillText(s, x, y); }
function pair(t, v = 0) { const B = boyP(t, v), O = omaP(t, v); shadow(O.x, 200 - (806 - O.y) * .8); shadow(B.x, 150 - (744 - B.y) * .25); actor(oma, O); if (t > 6 && t < 9 && B.hs > 1 || t < 6) actor(boy, B); else { actor(boy, B); actor(oma, O); } }
const TILE = [['#9be22d', '#c9f56a', '#4f9c1e'], ['#ff4fa0', '#ff8cc4', '#a81e66'], ['#22b8f0', '#7ddcff', '#12709c'], ['#ff8a2b', '#ffc06a', '#b0480e']];
function trendline(t) {                                                 // the "own trend line": a glowing chart that shoots up behind them
  const P = [[-60, 1180], [120, 1000], [250, 1090], [420, 760], [560, 880], [720, 480], [850, 590], [1010, 250]], k = cl((t - 9.2) / 2.2) * (P.length - 1), n = Math.floor(k), Q = P.slice(0, n + 1); if (n < P.length - 1) Q.push(mix(P[n], P[n + 1], k - n)); if (Q.length < 2) return;
  const L = new Path2D; Q.forEach((p, i) => i ? L.lineTo(...p) : L.moveTo(...p)); g.save(); g.shadowColor = '#5ff0cf'; g.shadowBlur = 60; ink(L, 52); ink(L, 34, '#1fe0b4'); g.restore(); ink(L, 11, '#eafff8'); Q.slice(1, -1).forEach(p => paint(ell(p[0], p[1], 25), '#ffd75e', { lw: 8, dx: 7, dy: 7 }));
  const e = Q.at(-1), b = Q.at(-2), a = Math.atan2(e[1] - b[1], e[0] - b[0]); at(e[0], e[1], a, 1, () => paint(poly([[-30, -74], [84, 0], [-30, 74]]), '#1fe0b4', { lw: 10, dx: 8 }));
}
function part(t) {
  const hits = [...SN, 3.55, 4.0, 4.46, 9, 12, 14.36].reduce((m, h) => t >= h ? Math.max(m, Math.exp(-(t - h) * 9)) : m, 0), disco = t >= 9 && t < 12, beat = disco ? Math.exp(-((t - 9) / .5 % 1) * 4) : 0, lb = t < 3 ? 1 : 0;
  const z = 1.03 + .05 * hits + .02 * beat + (t < 3 ? .012 * Math.sin(t * 2) : 0), rot = lb * Math.sin(t * 2.1) * .014 + key(t, [[0, 0], [3, 0], [6, -.02], [7, .025], [7.5, -.025], [8, .025], [8.5, -.02], [9, 0], [12, .012]], .2, ss) + (disco ? Math.sin((t - 9) * Math.PI) * .018 : 0);
  g.save(); g.translate(W / 2, H / 2); g.rotate(rot); g.scale(z, z); g.translate(-540 + Math.sin(t * 71) * 20 * hits + lb * Math.sin(t * 2.09) * 12, -950 + Math.cos(t * 83) * 20 * hits + lb * Math.cos(t * 2.9) * 9);
  kitchenBack(t);
  if (disco) { g.fillStyle = 'rgba(46,8,92,.7)'; g.fillRect(-400, -200, 1900, 1600); }
  SN.forEach((s, i) => { const u = t - s; if (u >= 0 && u < .5) rays(t, COL[i][0], COL[i][1], i === 3 ? .95 : .95, 540, 820); });
  floor(t, 0, disco);
  if (!disco && !(t >= 7 && t < 9)) lab(t);
  if (disco) {
    g.save(); g.globalCompositeOperation = 'screen'; for (let i = 0; i < 6; i++) { const a = Math.sin(t * 1.7 + i * 1.9) * .6 + (i - 2.5) * .16, q = g.createLinearGradient(540, 100, 540 + Math.sin(a) * 1500, 1500); q.addColorStop(0, `hsla(${i * 60 + t * 60},95%,62%,.7)`); q.addColorStop(1, `hsla(${i * 60 + t * 60},95%,50%,0)`); g.fillStyle = q; g.beginPath(); g.moveTo(540, 60); g.lineTo(540 + Math.sin(a - .09) * 1800, 1500); g.lineTo(540 + Math.sin(a + .09) * 1800, 1500); g.fill(); } g.restore();
    trendline(t); const h2 = hop(t); shadow(535, 90, 1345); kloss(535, 1262 - h2 * 64, 80, Math.sin(t * 6) * .3, t, h2 < .25 ? .1 : -.04);
  }
  pair(t);
  for (const s of SN) { puff(292, 800, (t - s + .04) / .36, .62); puff(775, 860, (t - s + .04) / .36, .62); }
  if (disco) for (const s of [10, 11]) { puff(292, 800, (t - s + .04) / .32, .6); puff(775, 860, (t - s + .04) / .32, .6); }
  snapFx(t);
  if (t >= 3 && t < 4.5) { const b = back((t - 3.37) / .18), r1 = back((t - 3.82) / .18);      // broom + rolling pin = grid
    if (t > 3.37) at(540, lerp(-1900, 0, b), 0, 1, () => { tube([[0, -80], [0, 1560]], 34, '#d9a05a', { lw: 9 }); paint(poly([[-60, 1540], [60, 1540], [130, 1800], [-130, 1800]]), '#f2c14e', { deco() { for (let i = -4; i < 5; i++) ink(curve([[i * 12, 1540], [i * 28, 1810]]), 6, '#b98220'); } }); paint(rr(-70, 1520, 140, 44, 14), '#d9303f', {}); });
    if (t > 3.82) at(lerp(-1700, 540, r1), 960, 0, 1, () => { tube([[-640, 0], [640, 0]], 34, '#d9303f', { lw: 9 }); paint(rr(-430, -52, 860, 104, 46), '#e3ad6b', { dx: 8, dy: 26 }); }); }
  g.restore();
}
function grid(t) {                                                     // the faux split screen: four of everybody
  const u = t - 4.46, o = t > 5.72 ? ss((t - 5.72) / .28) : 0;
  TILE.forEach((c, i) => { const cx = i % 2, cy = i >> 1, k = back((u - i * .05) / .2); if (k <= 0) return; g.save(); g.beginPath(); const gx = cx * 540, gy = cy * 960, m = 9; const dx = (cx ? 1 : -1) * o * 620, dy = (cy ? 1 : -1) * o * 1060; g.translate(gx + 270 + dx, gy + 480 + dy); g.scale(k, k); g.rect(-270 + m, -480 + m, 540 - 2 * m, 960 - 2 * m); g.clip(); g.translate(-270, -480); g.scale(.5, .5);
    burst(t * (i & 1 ? -1 : 1), c[0], c[1], 540, 900); g.translate(0, 120); g.fillStyle = c[2]; g.fillRect(0, 1310, 1080, 700); g.fillStyle = INK; g.fillRect(0, 1306, 1080, 10); pair(t, i); g.restore(); });
  const q = back((u - .12) / .18) * (1 - o); if (q > 0.02) at(540, 960, -.07 + Math.sin(t * 5) * .03, q, () => { g.fillStyle = 'rgba(40,10,50,.35)'; g.fillRect(-140, -128, 300, 280); const P = poly([[-150, -140], [150, -140], [150, 110], [110, 145], [-150, 145]]); paint(P, '#ffe14d', { dx: 10 }); g.fillStyle = INK; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '700 150px Cav'; g.fillText('x4', 0, -42); g.font = '700 84px Cav'; g.fillText('looks!', 0, 68); });
}
function searchbar(t) {
  const k = back((t - 13.45) / .2); if (t < 13.45) return; const S = 'Viral Trends', n = cl(Math.floor((t - 13.7) / .05), 0, S.length), pr = t > 14.34 && t < 14.46 ? .9 : 1;
  at(540, 1290, 0, k, () => { g.fillStyle = 'rgba(40,10,50,.35)'; g.fill(rr(-452, -60, 920, 140, 70)); const P = rr(-460, -72, 920, 140, 70); g.fillStyle = '#fff'; g.fill(P); ink(P, 11); const G = new Path2D; G.arc(-384, -8, 26, 0, TAU); ink(G, 12); ink(curve([[-364, 12], [-342, 34]]), 13); g.fillStyle = INK; g.font = '900 62px Unb'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(S.slice(0, n), -312, 0); if (Math.floor(t * 4) & 1 || n < S.length) g.fillRect(-304 + g.measureText(S.slice(0, n)).width, -34, 7, 66);
    at(388, -2, 0, pr, () => { paint(ell(0, 0, 54), '#ff4fa0', { lw: 8, dx: 8, dy: 8 }); ink(curve([[-20, 0], [20, 0]]), 11, '#fff'); ink(poly([[4, -18], [22, 0], [4, 18], [22, 0]]), 11, '#fff'); }); });
  if (t > 14.36) for (let i = 0; i < 12; i++) { const a = i * .524, d = 300 * out3((t - 14.36) / .4); star(928 + Math.cos(a) * d, 1288 + Math.sin(a) * d, 40 * (1 - cl((t - 14.36) / .4)), i, ['#ffd75e', '#ff8fb0', '#8fe3ff'][i % 3]); }
}
function header(t) {
  const tag = (s, a, b, c) => { if (t >= a && t < b) sticker([s], 150, -.03, back((t - a) / .18) * (1 - ss((t - b + .12) / .12)), c); };
  if (t < 3) { neon('TREND LAB', 540, 268, 118, '#ff4fa0', t > .1 && t < .16 || t > .24 && t < .28 ? .45 : 1); sticker(['POV'], 132, -.05, 1 - ss((t - 2.88) / .12), '#ffd75e'); }
  tag('STEP 1: SPLIT IT', 3, 6, '#9be22d'); tag('STEP 2: SNAP IT', 6, 7, '#ffd75e'); tag('STEP 3: REMIX IT', 9, 12, '#5ff0cf'); tag('YOUR TURN!', 12, 15.2, '#ffd75e');
  SN.forEach((s, i) => { const u = t - s; if (u >= 0 && u < .46) at(540, 158, -.06 + i * .04, back(u / .12) * (1 - ss((u - .38) / .08)), () => lettering(i === 3 ? 'SWAP!' : 'SNAP!', 150, '#fff', COL[i][0])); });
}
function world(t) {
  if (t < 14.62) { part(t); if (t >= 4.46 && t < 6) grid(t); header(t); searchbar(t); return; }
  const k = ss((t - 14.62) / .36), x = k * 1180;                        // whip pan back into frame 0 = endless loop
  g.save(); g.translate(-x, 0); part(t); header(t); searchbar(t); g.restore(); g.save(); g.translate(1180 - x, 0); g.beginPath(); g.rect(-60, 0, 1200, H); g.clip(); part(0); header(0); g.restore();
  g.fillStyle = `rgba(255,250,225,${.6 * Math.sin(k * Math.PI)})`; for (let i = 0; i < 18; i++) g.fillRect((rnd(i) * 1600 - t * 5000 % 1600 + 3200) % 1600 - 400, rnd(i + 4) * H, 420, 6 + rnd(i) * 8);
}
function snapFx(t) {
  SN.forEach((s, i) => { const u = t - s; if (u < 0 || u > .46) return; const x = 540, y = 820, [a, b] = COL[i];
    for (const d of [0, .1]) { const k = (u - d) / .5; if (k > 0 && k < 1) { g.globalAlpha = 1 - k; const P = new Path2D; P.arc(x, y, 1150 * out3(k), 0, TAU); ink(P, 42 * (1 - k) + 10, INK); ink(P, 28 * (1 - k) + 2, d ? b : '#fff'); g.globalAlpha = 1; } }
    for (let n = 0; n < 14; n++) { const q = n * 2.4, d = 820 * out3(u / .6); star(x + Math.cos(q) * d * (.6 + rnd(n) * .6), y + Math.sin(q) * d * (.6 + rnd(n) * .6), 44 * (1 - u / .62), n + u * 6, ['#ffd75e', '#ff8fb0', '#8fe3ff'][n % 3]); } });
}
function burst(t, a, b, x = 540, y = 960) { g.fillStyle = a; g.fillRect(0, 0, W, H); g.fillStyle = b; for (let i = 0; i < 16; i++) { const u = i / 16 * TAU + t * .5; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(u) * 1800, y + Math.sin(u) * 1800); g.lineTo(x + Math.cos(u + .17) * 1800, y + Math.sin(u + .17) * 1800); g.fill(); }
  for (let y2 = 0; y2 < H; y2 += 44) for (let x2 = (y2 / 44 & 1) * 22; x2 < W; x2 += 44) { const d = Math.hypot(x2 - x, y2 - y) / 1100, r = 15 * cl(d - .35); if (r > 1) { g.fillStyle = 'rgba(42,20,32,.28)'; g.beginPath(); g.arc(x2, y2, r, 0, TAU); g.fill(); } } }
function lettering(s, size, fill, edge, y = 0) { g.font = `900 ${size}px Unb`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.strokeStyle = INK; g.lineWidth = size * .3; g.strokeText(s, 0, y + size * .07); g.strokeText(s, 0, y); g.strokeStyle = edge; g.lineWidth = size * .12; g.strokeText(s, 0, y); g.fillStyle = fill; g.fillText(s, 0, y); }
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
  const bl = BL.getContext('2d'); bl.filter = 'blur(9px) brightness(.82) contrast(1.7)'; bl.drawImage(cv, 0, 0, 270, 480); bl.filter = 'none'; g.globalCompositeOperation = 'screen'; g.globalAlpha = t >= 9 && t < 12 ? .38 : .2; g.drawImage(BL, 0, 0, W, H); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  const v = g.createRadialGradient(540, 900, 700, 540, 960, 1250); v.addColorStop(0, 'rgba(40,5,60,0)'); v.addColorStop(1, 'rgba(40,5,60,.5)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
  seed = 9000;
  caption(t);
  g.globalCompositeOperation = 'overlay'; g.globalAlpha = .07; const f = Math.floor(t * 12); g.drawImage(GR, -rnd(f) * 200, -rnd(f + 5) * 200, 1480, 2400); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
}
