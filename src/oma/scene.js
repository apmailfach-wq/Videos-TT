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
// ---------- timeline ----------
const SN = [8.85, 13.85, 18.4, 20.75, 29.75];
// both always in frame: the camera only breathes, tilts and gets hit by snaps
const ZK = [[0, 0], [2.3, .05], [3.5, 0], [4.25, .05], [9, 0], [11.08, .04], [13.9, 0], [14.5, .05], [16.3, .03], [18.5, 0], [19.2, .05], [20.8, .02], [21.5, .07], [25.6, .04], [26.5, .1], [29.7, .02]];
const RK = [[0, 0], [2.3, -.025], [3.5, .015], [8.85, -.03], [9.4, .02], [11.08, 0], [14.0, .03], [14.6, -.025], [16.3, .03], [18.45, -.02], [19.2, .025], [20.75, -.02], [23.55, 0]];
const COL = [['#7a3fd0', '#ffd75e'], ['#0f9f86', '#fff3a8'], ['#e0359a', '#ffe27a'], ['#e2483d', '#ffe27a'], ['#7a3fd0', '#ffd75e']];
function rays(t, a, b, al, x = 540, y = 900) { g.save(); g.globalAlpha = al; burst(t, a, b, x, y); g.restore(); }
function snapFx(t) {
  SN.forEach((s, i) => { const u = t - s; if (u < 0 || u > .62) return; const x = 525, y = 900, [a, b] = COL[i];
    for (const d of [0, .1]) { const k = (u - d) / .5; if (k > 0 && k < 1) { g.globalAlpha = 1 - k; const P = new Path2D; P.arc(x, y, 1150 * out3(k), 0, TAU); ink(P, 42 * (1 - k) + 10, INK); ink(P, 28 * (1 - k) + 2, d ? b : '#fff'); g.globalAlpha = 1; } }
    for (let n = 0; n < 14; n++) { const q = n * 2.4, d = 820 * out3(u / .6); star(x + Math.cos(q) * d * (.6 + rnd(n) * .6), y + Math.sin(q) * d * (.6 + rnd(n) * .6), 44 * (1 - u / .62), n + u * 6, ['#ffd75e', '#ff8fb0', '#8fe3ff'][n % 3]); } });
}
function puff(x, y, k, s = 1) {                                          // cartoon smoke, k 0..1
  if (k <= 0 || k >= 1) return; const n = 13, e = out3(k), C = [];
  for (let i = 0; i < n; i++) { const a = i / n * TAU + i, d = (70 + rnd(i + 4) * 190) * e * s, r = (150 - rnd(i) * 50) * s * Math.min(1, k * 7) * (1 - ss((k - .25) / .75)); r > 16 && C.push([x + Math.cos(a) * d, y + Math.sin(a) * d * 1.3 - e * 50, r, r, 9]); }
  for (const c of C) ink(ell(...c), 16); for (const c of C) { g.fillStyle = '#fff6e4'; g.fill(ell(...c)); } for (const c of C) { g.fillStyle = 'rgba(176,130,214,.3)'; g.fill(ell(c[0] + c[2] * .2, c[1] + c[2] * .25, c[2] * .66, c[2] * .6, 9)); g.fillStyle = '#fff6e4'; g.fill(ell(c[0] - c[2] * .1, c[1] - c[2] * .1, c[2] * .6, c[2] * .55, 9)); }
  for (let i = 0; i < 9; i++) star(x + Math.cos(i * 2.4) * 360 * e * s, y + Math.sin(i * 2.4) * 430 * e * s, 30 * (1 - k), i + k * 4, ['#ffd75e', '#ff8fb0', '#8fe3ff'][i % 3]);
}
function star(x, y, r, a, c, n = 5, lw = 6) { if (r < 2) return; const P = poly(Array.from({ length: n * 2 }, (_, i) => { const R = i % 2 ? r * .45 : r, u = a + i / n * Math.PI; return [x + Math.cos(u) * R, y + Math.sin(u) * R]; })); g.fillStyle = c; g.fill(P); ink(P, lw); }
// food: [kind, x, y, scale, drop time]
const F1 = [[1, 300, 1440, 1.1], [0, 560, 1450, 1.1], [2, 820, 1450, 1.0], [5, 130, 1440, 1], [4, 1000, 1470, .95], [6, 180, 1600, 1.15], [3, 480, 1620, 1.15], [7, 800, 1620, 1.1]].map((f, i) => [...f, 14.05 + i * .075]);
const F2 = [[0, 190, 1310, .95], [3, 420, 1300, .9], [6, 640, 1300, .9], [1, 900, 1310, .95], [2, 60, 1330, .9], [5, 540, 1190, .85], [4, 320, 1180, .9], [7, 180, 1185, .85], [0, 740, 1200, .7], [1, 1010, 1180, .8], [3, 60, 1160, .75], [6, 600, 1060, .7], [0, 960, 1060, .7], [5, 560, 1000, .6]].map((f, i) => [...f, 18.52 + i * .05]);
const food = (t, L) => { for (const [k, x, y, s, t0] of L) { const q = (t - t0) / .2; if (q <= 0) continue; const fall = q < 1 ? (1 - q * q) * -700 : 0, u = t - t0 - .2, sq = u > 0 ? Math.exp(-u * 9) * Math.cos(u * 34) * .22 : -.15; at(x, y + fall, 0, [s * (1 + sq), s * (1 - sq)], FOOD[k]); } };
function table(t) {
  paint(poly([[-400, 1400], [1480, 1400], [1600, 2500], [-520, 2500]]), '#fff3dc', { sh: 0, rim: 0, deco() {
    g.fillStyle = 'rgba(217,48,63,.62)'; for (let i = -14; i < 16; i++) { const a = 540 + i * 110, b = 540 + i * 150; g.beginPath(); g.moveTo(a, 1400); g.lineTo(a + 55, 1400); g.lineTo(b + 75, 2100); g.lineTo(b, 2100); g.fill(); } for (let y = 1430, h = 34; y < 2100; y += h * 2, h *= 1.12) g.fillRect(-500, y, 2100, h);
    const q = g.createLinearGradient(0, 1400, 0, 1900); q.addColorStop(0, 'rgba(72,20,92,.3)'); q.addColorStop(.12, 'rgba(72,20,92,0)'); g.fillStyle = q; g.fillRect(-500, 1400, 2100, 600); } });
}
const say = (who, t) => D.lines.some(l => l.who === who && t > l.start - .05 && t < l.end);
// acting
function boyPose(t) {
  const knit = t > SN[0] + .12, br = Math.sin(t * 2.6) * 3, e = D.env[Math.floor(t * 60)] || 0, sb = say('boy', t);
  const p = { knit, m: viseme('boy', t), bl: blink(t, 1.1), hy: br - (sb ? e * 14 : 0), hb: t * 3, sq: sb ? e * .03 : 0 };
  const up = (x, y, r, k, f) => [[118, 110], [205, 250], [x, y], r, k, f];
  if (t < 3.15) {
    Object.assign(p, { face: key(t, [[0, .55], [1.0, 0], [1.9, .6], [2.3, .15]]), brow: key(t, [[0, [1, 0, 0]], [1.0, [1.5, 0, .5]], [2.3, [.6, .3, .8]]]), lid: key(t, [[0, .02], [2.3, .15]]), wide: 1.08, mood: 1, tilt: key(t, [[0, -.06], [.5, .08], [1, -.08], [1.55, .08], [2.3, -.05], [2.9, .06]]) });
    p.aBack = [[-118, 110], [-210, 260], key(t, [[0, [-150, 110]], [1, [-190, 40]], [2.3, [-185, 120]]]), -.2, 'fist', -1]; p.pBack = phone;
    p.aFront = t < 2.3 ? up(...key(t, [[0, [150, 150, .15]], [.5, [185, 120, .45]], [1, [160, 110, .0]], [1.55, [188, 125, .5]]]), 'open') : up(190, lerp(20, 50, back((t - 2.88) / .1)), .1, t < 2.9 ? 'snapA' : 'snapB');
  } else if (t < 9) {
    Object.assign(p, { face: key(t, [[3, .15], [3.55, .7]]), lx: key(t, [[3, .2], [3.55, 1]]), ly: .2, brow: [.9, -.7, .3], mood: key(t, [[3, .9], [3.3, .1]]), lid: .08, sweat: t > 3.5, tilt: .05 }); p.aBack = [[-118, 110], [-210, 260], [-170, 190], -.2, 'fist', -1]; p.pBack = phone; p.aFront = up(185, 60, .1, 'snapB');
  } else if (t < 14) {
    const u = t - 9.35; Object.assign(p, { face: key(t, [[9, 0], [10.05, .6]]), lx: key(t, [[9, 0], [9.3, -.1], [10, .8]]), ly: key(t, [[9, 1], [9.35, 0], [9.75, .9], [10.05, 0]], .12), wide: key(t, [[9, 1], [9.35, 1.35]], .1), pup: .68, lid: 0, brow: [1.5, -.6, 0], mood: -.6, bob: Math.sin(t * 9) * Math.exp(-Math.max(0, u) * 1.5), tilt: Math.sin(t * 22) * .03 * (u > 0 && u < .6) });
    p.aBack = [[-118, 110], [-235, 230], key(t, [[9, [-200, 200]], [9.35, [-225, 30]], [9.8, [-60, 330]]]), key(t, [[9, 0], [9.35, -.5], [9.8, 1.2]]), 'open', -1]; p.aFront = [[118, 110], [235, 230], key(t, [[9, [200, 200]], [9.35, [225, 30]], [9.8, [60, 330]], [10.3, [205, 110]], [11, [150, 300]]]), key(t, [[9, 0], [9.35, .5], [9.8, -1.2], [10.3, .5]]), 'open'];
  } else if (t < 19.1) {
    const mt = t > 18.52; Object.assign(p, { face: key(t, [[14, 0], [14.6, .55]]), lx: key(t, [[14, 0], [14.15, -.6], [14.35, .6], [14.6, .7], [18.55, 0]], .1), ly: key(t, [[14, .8], [14.6, -.1], [18.5, .7]]), wide: mt ? 1.35 : 1.1, pup: mt ? .6 : 1, lid: key(t, [[14, 0], [14.6, .22], [18.5, 0]]), etilt: mt ? 0 : .12, brow: [1, -1.1, 0], mood: -.9, sweat: 1, tilt: key(t, [[14, 0], [14.55, .1], [15.3, -.08]], .4) });
    const pl = t < 18.5; p.aBack = [[-118, 110], [-235, 240], pl ? [-120, 200] : [-215, 40], pl ? .6 : -.4, 'open', -1]; p.aFront = [[118, 110], [235, 240], pl ? [90, 210] : [215, 40], pl ? -.5 : .4, 'open'];
  } else if (t < 20.9) {
    Object.assign(p, { face: key(t, [[19, 0], [19.9, .25]]), brow: [1.6, 0, 0], wide: 1.15, mood: 1, lid: 0, lx: .3, tilt: key(t, [[19, -.06], [19.5, .07], [20.1, -.05]]) }); p.aBack = [[-118, 110], [-225, 220], [-150, 130], -.3, 'fist', -1]; p.aFront = up(...key(t, [[19, [180, 200, 0]], [19.45, [185, 20, 0]]]), 'fist'); p.pFront = phone;
  } else {
    const q = t - 21.5; Object.assign(p, { face: key(t, [[20.9, .1], [21.35, .5], [24, .8]], .3, ss), lx: key(t, [[20.9, 0], [21.35, .95]], .1), ly: .25, wide: t < 21.35 ? 1 : 1.2, pup: .62, lid: t < 21.35 ? .05 : 0, brow: [key(t, [[20.9, .8], [21.35, 1.6]]), -.6, .6], mood: key(t, [[20.9, 1], [21.35, -.3]], .15), tilt: key(t, [[20.9, 0], [21.6, .14]], .5, ss), m: say('boy', t) ? viseme('boy', t).map((v, i) => i ? v : v * .7) : [t > 21.35 && t < 21.7 ? .25 : 0, .7, .6] });
    p.aFront = up(178, 20 + Math.sin(t * 2) * 4, .05, 'fist'); p.pFront = potato;
  }
  const u = t - SN[0]; if (u > .05 && u < .75) Object.assign(p, { flip: Math.cos(u / .7 * TAU * 2), jy: -Math.sin((u - .05) / .7 * Math.PI) * 130, aBack: [[-118, 110], [-235, 200], [-230, 40], -.5, 'open', -1], aFront: [[118, 110], [235, 200], [230, 40], .5, 'open'], pBack: null });
  for (const h of [14.2, 18.72]) if (t > h && t < h + .32) p.jy = -Math.sin((t - h) / .32 * Math.PI) * 70;      // the table shakes him off his feet
  if (t > 26.3) Object.assign(p, { face: key(t, [[26.3, .8], [26.5, 0]], .3, ss), lx: 0, ly: 0, tilt: Math.sin((t - 27) * 9) * .05 * (t > 27), brow: [1.4, -1, 0], sweat: 1 });
  return p;
}
function omaPose(t) {
  const br = Math.sin(t * 2.1) * 3, e = D.env[Math.floor(t * 60)] || 0, so = say('oma', t), p = { m: viseme('oma', t), bl: blink(t, 0), hy: br + (so ? -e * 9 : 0), gl: Math.sin(t * .8) * .5 };
  const R = (x, y, r, k, f = 1) => [[150, 150], [270, 290], [x, y], r, k, f], Lf = (x, y, r, k) => [[-150, 150], [-262, 300], [x, y], r, k, -1];
  p.aBack = Lf(-120, 330, .9, 'fist'); p.aFront = R(120, 330, -.9, 'fist');
  if (t < 4.2) Object.assign(p, { face: key(t, [[0, -.35], [3.5, -.6]], .5, ss), lx: key(t, [[0, -.7], [.9, 0], [2, -.8]]), lid: key(t, [[0, .46], [3.55, .56]]), brow: [0, 0, key(t, [[0, 0], [3.6, 1]])], mood: -.5 }), p.aFront = R(140, 190, -.15, 'fist'), p.pFront = mug;
  else if (t < 9) Object.assign(p, { face: key(t, [[4.2, -.5], [5.5, -.25]], .4, ss), lx: key(t, [[4.2, -.8], [5.4, -.3]]), lid: key(t, [[4.2, .5], [4.3, .36], [5.2, .5]]), brow: key(t, [[4.2, [0, 0, 1.2]], [5.3, [-.3, .5, .2]]]), mood: -.35, tilt: key(t, [[4.2, 0], [4.35, .07], [5.4, -.04]]) }), p.aFront = R(140, 190, -.15, 'fist'), p.pFront = mug;
  else if (t < 14) Object.assign(p, { face: key(t, [[11, -.3], [12.25, .1]], .3), lx: key(t, [[11, -.9], [12.1, .7], [13.1, -.4]]), lid: .5, brow: key(t, [[11, [0, 0, 0]], [12.25, [-.5, 1, 0]]]), mood: -.7, tilt: key(t, [[11, 0], [12.25, .1]]) }), p.aFront = t < 11.06 || t > 13.5 ? R(120, 330, -.9, 'fist') : Lf(-232, 70 + Math.sin(t * 3) * 6, -.05 + Math.sin(t * 3) * .06, 'fist'), p.pFront = t < 11.06 || t > 13.5 ? null : hoodie;
  else if (t < 18.5) { const sn = false; Object.assign(p, { face: key(t, [[14, -.5], [17.4, -.1]]), lx: key(t, [[14, -.9], [17.4, -.3]]), lid: key(t, [[14, .48], [16.3, .28]]), brow: key(t, [[14, [0, 0, .6]], [16.3, [-.5, 1.3, 0]]]), mood: key(t, [[14, .5], [16.3, -.8]]), etilt: 0, hy: p.hy + (t > 16.3 ? -6 : 0) }); p.aFront = sn ? R(222, 90, .15, t < 18.4 ? 'snapA' : 'snapB') : key(t, [[14, R(120, 330, -.9, 'fist')], [16.4, R(185, 90, .1, 'point')], [17.3, R(185, 50, .25, 'point')]]); if (sn) Object.assign(p, { lx: 0, lid: .5, brow: [0, .6, .8], mood: .3 }); }
  else if (t < 23.5) Object.assign(p, { face: -.4, lx: -.8, lid: .5, mood: .6, brow: [0, 0, .5] });
  else if (t < 25.6) Object.assign(p, { face: key(t, [[23.5, -.1], [24.6, -.25]]), lx: key(t, [[23.5, -.5], [25.2, 0]]), lid: key(t, [[23.5, .55], [25.1, .62]]), mood: .25, brow: [.1, 0, .6], tilt: -.03 }), p.aFront = key(t, [[23.5, R(150, 180, -.15, 'fist')], [25.15, R(70, 120, -.45, 'fist')]], .3, ss), p.pFront = mug;
  else { const k = ss((t - 25.6) / 3.8); Object.assign(p, { face: key(t, [[25.6, -.25], [25.85, 0]], .25), lx: 0, ly: 0, lid: key(t, [[25.6, .6], [25.9, .34], [27.2, .2], [29.1, .44]], .25, ss), pup: lerp(1, .8, k), brow: key(t, [[25.6, [0, 0, .5]], [27.1, [.3, .5, .9]], [29.1, [-.3, 1, 0]]]), mood: key(t, [[25.6, .2], [27, .8], [29.2, 1]], .5, ss), tilt: Math.sin(k * 3) * .06, glare: .4 - .25 * k }); }
  const s = SN.find(s => t > s - .32 && t < s + .5);
  if (s) { const u = t - s, hit = u >= 0, k = u < 0 ? back((u + .32) / .2) : 1 - ss((u - .32) / .18), sh = hit ? Math.exp(-u * 14) * 14 : Math.sin(t * 90) * 3; p.aBack = p.aFront; p.pBack = p.pFront; p.pFront = null; p.aFront = [[-150, 150], [-262, 270], [-270 + sh, lerp(190, 70, k)], -.12 + (hit ? .14 : 0), hit ? 'snapB' : 'snapA', 1]; p.hs = 1 + .75 * k; p.lid = hit ? .5 : .3; p.brow = [-.1, .8, .9]; p.mood = .9; if (!so) p.m = [0, 1, 0]; }
  return p;
}
function world(t) {
  const hits = [...SN, 14.2, 18.72, 30.28].reduce((m, h) => t > h ? Math.max(m, Math.exp(-(t - h) * 6)) : m, 0), punch = SN.reduce((m, h) => t > h ? Math.max(m, Math.exp(-(t - h) * 5)) : m, 0), z = 1.03 + key(t, ZK, .5, ss) + .06 * punch;
  g.save(); g.translate(W / 2, H / 2); g.rotate(key(t, RK, .4, ss)); g.scale(z, z); g.translate(-540 + Math.sin(t * 71) * 24 * hits + Math.sin(t * .9) * 4, -960 + Math.cos(t * 83) * 24 * hits + Math.cos(t * 1.1) * 4);
  g.drawImage(BGs, -210, -90); g.fillStyle = '#7a3a2c'; g.fillRect(-400, 1310, 1900, 200);
  SN.forEach((q, n) => { const u = t - q; if (u >= 0 && u < .5) rays(t, COL[n][0], COL[n][1], .92 * (1 - ss((u - .15) / .35)), 525, 900); });
  // steam from the pot and dust in the light
  for (let n = 0; n < 16; n++) { const u = (t * .05 + rnd(n)) % 1; g.fillStyle = `rgba(255,246,200,${.5 * Math.sin(u * Math.PI)})`; g.fill(ell(80 + rnd(n + 9) * 900 + Math.sin(t + n) * 20, 300 + u * 900, 4 + rnd(n + 3) * 4, 4 + rnd(n + 3) * 4, 6)); }
  const mount = t > 18.5;
  if (mount) food(t, F2.slice(11));
  const front = (t > 11.06 && t < 13.5) || SN.some(s => t > s - .32 && t < s + .5), dOma = () => at(765, 1040, 0, .96, () => oma(omaPose(t))); front || dOma();
  { const p = boyPose(t), f = p.flip ? Math.sign(p.flip) * Math.max(.22, Math.abs(p.flip)) : 1; at(305, 930 + (p.jy || 0), 0, [.94 * f, .94], () => boy(p)); }
  if (front) dOma(); if (t >= 13.5 && t < 13.9) { const u = t - 13.5; at(540 + u * 300, 1090 - u * 3400, u * 14, .96, () => hoodie(0)); }
  puff(305, 860, (t - 8.87) / .75, 1.15); puff(480, 860, (t - 20.8) / .6, .75);
  if (t > 11.06 && t < 13.5) for (let n = 0; n < 5; n++) { const a = t * (3 + n * .4) + n * 1.9, fx = 542 + Math.cos(a) * (70 + n * 16), fy = 1100 + Math.sin(a * 1.4) * 120; g.fillStyle = INK; g.fill(ell(fx, fy, 9, 7)); g.fillStyle = 'rgba(220,240,255,.8)'; g.fill(ell(fx - 6, fy - 9, 8, 4, 6, .6)); g.fill(ell(fx + 6, fy - 9, 8, 4, 6, -.6)); }
  if (t > 11.06 && t < 13.5) for (let n = 0; n < 3; n++) { const o = 482 + n * 60, P = curve([0, 1, 2, 3, 4].map(j => [o + Math.sin(j * 1.6 + t * 4 + n) * 20, 880 - j * 42])); g.globalAlpha = .75; ink(P, 20, '#8fb52f'); g.globalAlpha = 1; }
  table(t);
  if (t < 14) { at(545, 1520, 0, 1.0, () => { plate(150); for (let n = 0; n < 5; n++) paint(ell(-70 + n * 34, -16 - (n % 2) * 18, 30, 12), '#e0a552', { lw: 5, dx: 5, dy: 5 }); }); at(180, 1560, 0, .9, FOOD[5]); }
  else { if (mount) { food(t, F2.slice(0, 11).sort((a, b) => a[2] - b[2])); } food(t, F1); }
  g.restore();
  if (t > 25.6) { const k2 = ss((t - 25.6) / 3) * (1 - ss((t - 29.7) / .2)), q = g.createRadialGradient(540, 900, 560, 540, 900, 1200); q.addColorStop(0, 'rgba(40,5,60,0)'); q.addColorStop(1, `rgba(40,5,60,${.75 * k2})`); g.fillStyle = q; g.fillRect(0, 0, W, H); }
  g.save(); snapFx(t); g.restore();
  if (t > 6.97 && t < 8.7) { const k = t < 8.45 ? back((t - 6.97) / .22) : 1 - ss((t - 8.45) / .2); k > .01 && at(775, 340, .05 + Math.sin(t * 5) * .015, k, () => {   // 1962 polaroid
    g.fillStyle = 'rgba(40,10,50,.35)'; g.fill(rr(-226, -206, 480, 444, 14)); g.fillStyle = '#fffaf0'; g.fill(rr(-240, -222, 480, 444, 14)); ink(rr(-240, -222, 480, 444, 14), 9); g.save(); g.beginPath(); g.rect(-214, -196, 428, 316); g.clip(); g.translate(-214, -196 - 250 * .4); g.scale(.4, .4); sixties(t); g.restore(); lettering('1962', 76, '#d9303f', '#fff', 168); }); }
  if (t > 30.04) { const u = t - 30.08, q = cl(u / .22), d = u - .22, sq = d > 0 ? Math.exp(-d * 8) * Math.cos(d * 32) * .2 : -.12; at(540, 1790 - (1 - q * q) * 2100, 0, [2.9 * (1 + sq), 2.9 * (1 - sq)], FOOD[0]); if (d > 0) { for (let i = 0; i < 3; i++) { const P = curve([0, 1, 2, 3].map(j => [400 + i * 140 + Math.sin(j * 1.5 + t * 6 + i) * 22, 1330 - j * 50])); g.globalAlpha = .7; ink(P, 24, '#fff'); g.globalAlpha = 1; } at(540, 300, -.06, back(d / .14), () => lettering('ISS!', 240, '#fff', '#e2483d')); } }
  SN.slice(0, 5).forEach((q, n) => { const u = t - q; if (u > 0 && u < .4) at(540, 290, -.08 + n * .04, back(u / .14) * (1 - ss((u - .3) / .1)), () => lettering('SCHNIPS!', 138, '#fff', COL[n][0])); });
  if (t >= 2.92 && t < 3.6) at(560, 760 - (t - 2.92) * 90, .1, back((t - 2.92) / .15), () => { g.globalAlpha = 1 - ss((t - 3.35) / .25); lettering('pff', 92, '#fff', '#9f92c6'); g.globalAlpha = 1; });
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
    at(540, 1500, l.who === 'oma' ? .015 : -.015, .8 + .2 * back((t - a) / .13), () => { let x = -tw / 2; C[i].forEach((w, j) => { const on = t >= w[1] - .03, ww = g.measureText(txt[j]).width; g.textAlign = 'left'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.strokeStyle = INK; g.lineWidth = size * .34; g.strokeText(txt[j], x, 6); g.strokeText(txt[j], x, 0); x += ww + sp * size / 78; }); x = -tw / 2; C[i].forEach((w, j) => { g.fillStyle = t >= w[1] - .03 ? col : '#fff'; g.fillText(txt[j], x, 0); x += g.measureText(txt[j]).width + sp * size / 78; }); }); } }
}
function sticker(lines, y, r, k, bg = '#fff', fg = INK) { if (k <= 0) return; at(540, y, r, k, () => { g.font = '900 50px Unb'; lines.forEach((s, i) => { const w = g.measureText(s).width + 64, yy = i * 84; g.fillStyle = INK; g.fill(rr(-w / 2 - 7, yy - 45 - 2, w + 14, 104, 28)); g.fillStyle = bg; g.fill(rr(-w / 2, yy - 42, w, 88, 22)); }); lines.forEach((s, i) => { g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 0, i * 84 + 4); }); }); }

const A = new OffscreenCanvas(W, H), BL = new OffscreenCanvas(270, 480); let BGs;
function one(t) { g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; seed = 0; world(t); }
function draw(t) {
  if (!BG) { init(); BGs = new OffscreenCanvas(1500, 2100); const b = BGs.getContext('2d'); b.filter = 'blur(2.5px)'; for (const q of [-1500, 1500, 0]) b.drawImage(BG, q, 0); b.filter = 'none'; b.fillStyle = 'rgba(96,30,96,.13)'; b.fillRect(0, 0, 1500, 2100); }
  const main = cv.getContext('2d'), ac = A.getContext('2d'); main.setTransform(1, 0, 0, 1, 0, 0); main.globalAlpha = 1; main.globalCompositeOperation = 'source-over'; boil = Math.floor(t * 8);
  g = ac; one(t); main.drawImage(A, 0, 0);
  main.globalAlpha = 1; g = main;
  const bl = BL.getContext('2d'); bl.filter = 'blur(9px) brightness(.82) contrast(1.7)'; bl.drawImage(cv, 0, 0, 270, 480); bl.filter = 'none'; g.globalCompositeOperation = 'screen'; g.globalAlpha = .2; g.drawImage(BL, 0, 0, W, H); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  const v = g.createRadialGradient(540, 900, 700, 540, 960, 1250); v.addColorStop(0, 'rgba(40,5,60,0)'); v.addColorStop(1, 'rgba(40,5,60,.5)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
  seed = 9000; if (t < 4.25) sticker(['POV: Du zeigst Oma', 'einen TikTok-Trend'], 190, -.03, t < .12 ? 1 : 1 - ss((t - 4.1) / .15));
  if (t > 27.2 && t < 29.6) sticker(['Antworte Oma!'], 290, -.03, back((t - 27.2) / .2), '#ffd75e');
  caption(t);
  g.globalCompositeOperation = 'overlay'; g.globalAlpha = .07; const f = Math.floor(t * 12); g.drawImage(GR, -rnd(f) * 200, -rnd(f + 5) * 200, 1480, 2400); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
}
