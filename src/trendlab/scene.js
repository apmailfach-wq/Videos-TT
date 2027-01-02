// POV Trend Lab: draw(t) paints one deterministic 1080x1920 frame. 120 BPM, so every cut sits on a beat.
const W = 1080, H = 1920, TAU = Math.PI * 2;
const g = document.getElementById('c').getContext('2d');
const INK = '#1b1030', SKIN = '#e9a577', SKIN_D = '#c97f55', SKIN_L = '#f8c6a0', NAIL = '#ffd9c7';
const PINK = '#ff3d81', YEL = '#ffd60a', CYAN = '#22d3ee', VIO = '#7c3aed', LIME = '#a3e635', CREAM = '#fff6e6';
let T = [];                                   // word timings, set by render.mjs
const SNAPS = [7, 7.5, 8, 8.5];

// ---------- helpers
const cl = x => Math.max(0, Math.min(1, x));
const pr = (t, a, d) => cl((t - a) / d);
const out = x => 1 - Math.pow(1 - cl(x), 3);
const io = x => (x = cl(x), x * x * (3 - 2 * x));
const back = (x, s = 1.9) => (x = cl(x) - 1, 1 + (s + 1) * x * x * x + s * x * x);
const mix = (a, b, k) => a + (b - a) * k;
const mixP = (a, b, k) => a.map((p, i) => [mix(p[0], b[i][0], k), mix(p[1], b[i][1], k)]);
const pulse = (t, r = 7) => Math.exp(-(((t % .5) + .5) % .5) * r);     // decays after each beat
const at = (f, x = 0, y = 0, s = 1, r = 0, sy = s) => { g.save(); g.translate(x, y); g.rotate(r); g.scale(s, sy); f(); g.restore(); };
function curve(p) {                            // smooth path through points
  g.beginPath(); g.moveTo(...p[0]);
  if (p.length === 2) return g.lineTo(...p[1]);
  for (let i = 1; i < p.length - 1; i++) {
    const e = i === p.length - 2 ? p[i + 1] : [(p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2];
    g.quadraticCurveTo(...p[i], ...e);
  }
}
function stroke(p, w, col) { g.lineCap = g.lineJoin = 'round'; g.lineWidth = w; g.strokeStyle = col; curve(p); g.stroke(); }
function limb(p, w, col, ol = 7) { if (ol) stroke(p, w + ol * 2, INK); stroke(p, w, col); }
function shape(path, fill, ol = 7) { g.beginPath(); path(); if (fill) { g.fillStyle = fill; g.fill(); } if (ol) { g.lineWidth = ol; g.strokeStyle = INK; g.lineJoin = 'round'; g.stroke(); } }
const rr = (x, y, w, h, r) => () => g.roundRect(x, y, w, h, r);
const ell = (x, y, a, b = a, r = 0) => () => g.ellipse(x, y, a, b, r, 0, TAU);
function lin(x0, y0, x1, y1, ...c) { const q = g.createLinearGradient(x0, y0, x1, y1); c.forEach((k, i) => q.addColorStop(i / (c.length - 1), k)); return q; }
function rad(x, y, r, a, b) { const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, a); q.addColorStop(1, b); return q; }
function text(s, x, y, size, col, { font = 'Unb', weight = 900, ol = 0, olc = INK, align = 'center' } = {}) {
  g.font = `${weight} ${size}px ${font}`; g.textAlign = align; g.textBaseline = 'middle'; g.lineJoin = 'round';
  if (ol) { g.lineWidth = ol * 2; g.strokeStyle = olc; g.strokeText(s, x, y); }
  g.fillStyle = col; g.fillText(s, x, y);
}
function star(x, y, R, r, n, rot = 0) { for (let i = 0; i < n * 2; i++) { const a = rot + i * Math.PI / n, q = i % 2 ? r : R; g[i ? 'lineTo' : 'moveTo'](x + Math.cos(a) * q, y + Math.sin(a) * q); } g.closePath(); }
function rays(x, y, c1, c2, rot, n = 14) {
  g.fillStyle = c1; g.fillRect(-1000, -1000, W + 2000, H + 2000); g.fillStyle = c2;
  for (let i = 0; i < n; i++) { const a = rot + i * TAU / n; g.beginPath(); g.moveTo(x, y); g.arc(x, y, 2200, a, a + TAU / n / 2); g.fill(); }
}
function dots(col, x0, y0, x1, y1, max, step = 44) {  // halftone fading upwards
  g.fillStyle = col;
  for (let y = y0, j = 0; y < y1; y += step / 2, j++) for (let x = x0 + (j % 2) * step / 2; x < x1; x += step) { g.beginPath(); g.arc(x, y, max * (y - y0) / (y1 - y0), 0, TAU); g.fill(); }
}

// ---------- hands (local space: palm at 0,0, fingers point to -y)
const HAND = {
  open: { i: [[-62, -60], [-85, -170], [-92, -262]], m: [[-8, -80], [-12, -200], [-12, -300]], r: [[48, -70], [62, -180], [70, -265]], p: [[92, -40], [122, -120], [140, -190]], t: [[-80, 60], [-165, -10], [-205, -95]] },
  pinch: { i: [[-62, -60], [-110, -175], [-150, -262]], m: [[-8, -80], [-45, -205], [-118, -292]], r: [[48, -70], [48, -180], [10, -255]], p: [[92, -40], [104, -130], [80, -195]], t: [[-80, 60], [-178, -60], [-178, -215]] },
  ready: { i: [[-62, -60], [-72, -180], [-52, -285]], m: [[-8, -80], [-40, -215], [-150, -190]], r: [[52, -70], [76, -165], [20, -70]], p: [[98, -40], [122, -115], [76, -25]], t: [[-80, 60], [-185, -40], [-178, -165]] },
  snap: { i: [[-62, -60], [-82, -180], [-85, -290]], m: [[-8, -80], [-20, -185], [-42, -30]], r: [[52, -70], [76, -165], [20, -50]], p: [[98, -40], [122, -115], [76, -10]], t: [[-80, 60], [-200, 0], [-270, -85]] },
};
const poseMix = (a, b, k) => Object.fromEntries(Object.keys(a).map(f => [f, mixP(a[f], b[f], k)]));
function hand(x, y, s, r, pose, { cuff = CYAN, flip = 1, len = 900 } = {}) {
  g.save(); g.translate(x, y); g.rotate(r); g.scale(s * flip, s);
  const arm = [[14, 190], [20, len]], palm = [[-4, -8], [6, 70]], wrist = [[2, 60], [14, 260]];
  const curled = f => pose[f][2][1] > pose[f][1][1] + 40;
  const fw = { i: 64, m: 66, r: 62, p: 54, t: 70 };
  const finger = f => {
    const p = pose[f]; limb(p, fw[f], SKIN);
    stroke(p.map(([a, b]) => [a - fw[f] * .2, b]), fw[f] * .2, SKIN_L);
    if (!curled(f)) { // nail
      const [a, b] = [p[2], p[1]], q = Math.atan2(a[1] - b[1], a[0] - b[0]);
      g.save(); g.translate(a[0], a[1]); g.rotate(q); shape(rr(-8, -17, 34, 34, 15), NAIL, 4); g.restore();
    } else { const m = p[1]; stroke([[m[0] - 14, m[1] + 30], [m[0] + 12, m[1] + 30]], 4, SKIN_D); }
  };
  stroke(wrist, 134, INK); stroke(palm, 204, INK);
  for (const f of ['p', 'r', 'm', 'i']) if (!curled(f)) finger(f);
  stroke(wrist, 120, SKIN); stroke(palm, 190, SKIN);
  stroke([[70, -20], [74, 90]], 34, SKIN_D); g.globalAlpha = .55; stroke([[62, -22], [64, 90]], 30, SKIN); g.globalAlpha = 1;
  for (const f of ['p', 'r', 'm', 'i']) if (curled(f)) finger(f);
  finger('t'); stroke([[-80, 60], [-50, 90]], 56, SKIN);
  limb(arm.map(([a, b]) => [a, b + 60]), 190, cuff); shape(rr(-92, 190, 212, 74, 26), cuff, 7);
  for (let i = -66; i < 110; i += 26) stroke([[i, 208], [i, 246]], 4, 'rgba(27,16,48,.45)');
  g.restore();
}

// ---------- the creator, head centre at 0,0
const LOOKS = [
  { hair: 'curl', hc: '#3b2016', top: '#14b8a6', acc: '' },
  { hair: 'curl', hc: '#ff4f9a', top: '#ffb800', acc: 'shades' },
  { hair: 'cap', hc: '#3b2016', top: '#3b82f6', acc: 'phones' },
  { hair: 'spike', hc: '#9be22d', top: '#6d28d9', acc: 'star' },
  { hair: 'long', hc: '#7dd3fc', top: '#ef2e4e', acc: 'crown' },
];
const POSES = {
  idle: { l: [[-96, 190], [-150, 300], [-130, 410]], r: [[96, 190], [150, 300], [130, 410]], ll: [[-48, 430], [-58, 590], [-64, 740]], rl: [[48, 430], [58, 590], [64, 740]] },
  point: { l: [[-96, 190], [-190, 260], [-110, 360]], r: [[96, 185], [180, 90], [262, -60]], ll: [[-48, 430], [-120, 580], [-150, 740]], rl: [[48, 430], [110, 560], [84, 740]] },
  point2: { l: [[-96, 190], [-175, 300], [-250, 400]], r: [[96, 185], [190, 130], [300, 30]], ll: [[-48, 430], [-90, 580], [-90, 740]], rl: [[48, 430], [130, 570], [150, 740]] },
  cross: { l: [[-96, 190], [-130, 330], [70, 250]], r: [[96, 190], [130, 330], [-70, 250]], ll: [[-48, 430], [-130, 560], [-90, 740]], rl: [[48, 430], [130, 560], [90, 740]] },
  cross2: { l: [[-96, 190], [-200, 230], [-250, 90]], r: [[96, 190], [200, 230], [250, 90]], ll: [[-48, 430], [-90, 590], [-120, 740]], rl: [[48, 430], [90, 590], [120, 740]] },
  spin: { l: [[-96, 190], [-210, 200], [-310, 180]], r: [[96, 190], [210, 200], [310, 180]], ll: [[-48, 430], [-50, 590], [-40, 740]], rl: [[48, 430], [130, 530], [60, 640]] },
  spin2: { l: [[-96, 190], [-170, 60], [-90, -130]], r: [[96, 190], [170, 60], [90, -130]], ll: [[-48, 430], [-90, 580], [-110, 740]], rl: [[48, 430], [90, 580], [110, 740]] },
};
function hairBack(L) {
  if (L.hair === 'long') shape(() => { g.moveTo(-112, -40); g.bezierCurveTo(-150, 100, -150, 180, -120, 260); g.lineTo(120, 260); g.bezierCurveTo(150, 180, 150, 100, 112, -40); g.closePath(); }, L.hc);
}
function hairFront(L, t) {
  if (L.hair === 'curl') {
    const c = [[-98, -38, 32], [-100, -78, 36], [-74, -116, 40], [-32, -136, 42], [16, -140, 42], [60, -124, 40], [94, -88, 37], [102, -42, 31], [-46, -88, 34], [0, -96, 32], [44, -88, 34]];
    for (const [x, y, r] of c) shape(ell(x, y, r + 6), INK, 0);
    for (const [x, y, r] of c) shape(ell(x, y, r), L.hc, 0);
    g.globalAlpha = .28; for (const [x, y, r] of c) { g.beginPath(); g.arc(x - 2, y + 1, r * .6, Math.PI * 1.05, Math.PI * 1.7); g.lineWidth = 7; g.strokeStyle = '#fff'; g.stroke(); } g.globalAlpha = 1;
  } else if (L.hair === 'spike') {
    shape(() => { const p = [[-102, -20], [-132, -90], [-96, -84], [-104, -160], [-56, -124], [-40, -196], [0, -136], [44, -200], [58, -126], [110, -158], [98, -84], [134, -84], [102, -20], [78, -66], [40, -78], [0, -62], [-40, -78], [-78, -66]]; p.forEach((q, i) => g[i ? 'lineTo' : 'moveTo'](...q)); g.closePath(); }, L.hc);
    stroke([[-44, -160], [-30, -110]], 8, 'rgba(255,255,255,.5)'); stroke([[46, -164], [34, -112]], 8, 'rgba(255,255,255,.5)');
  } else if (L.hair === 'long') {
    shape(() => { g.moveTo(-108, 30); g.bezierCurveTo(-140, -150, -50, -160, 0, -152); g.bezierCurveTo(60, -160, 140, -140, 108, 30); g.bezierCurveTo(98, -30, 70, -66, 10, -98); g.bezierCurveTo(-30, -60, -88, -50, -108, 30); g.closePath(); }, L.hc);
    stroke([[-84, -74], [-50, -112], [-16, -124]], 9, 'rgba(255,255,255,.55)');
  } else {
    for (const [x, y, r] of [[-96, -30, 24], [96, -30, 24]]) shape(ell(x, y, r), L.hc, 6);
    shape(() => { g.moveTo(-112, -44); g.bezierCurveTo(-118, -190, 118, -190, 112, -44); g.quadraticCurveTo(0, -84, -112, -44); g.closePath(); }, PINK);
    shape(() => { g.moveTo(-104, -52); g.bezierCurveTo(-50, -100, 50, -100, 104, -52); g.bezierCurveTo(150, -30, 90, -34, 0, -50); g.bezierCurveTo(-90, -34, -150, -30, -104, -52); g.closePath(); }, '#d61f62');
    text('V', 0, -112, 46, '#fff');
  }
}
function face(L, t, { m = 0, wink = 0, look = [0, 0], brow = 0 } = {}) {
  for (const s of [-1, 1]) shape(ell(s * 98, 8, 20, 27), SKIN);
  shape(() => { g.moveTo(-96, -50); g.bezierCurveTo(-104, 50, -70, 118, 0, 120); g.bezierCurveTo(70, 118, 104, 50, 96, -50); g.bezierCurveTo(90, -140, -90, -140, -96, -50); g.closePath(); }, lin(-90, 0, 100, 40, SKIN_L, SKIN, SKIN));
  g.globalAlpha = .38; for (const s of [-1, 1]) shape(ell(s * 62, 38, 21, 13), '#ff5f6d', 0); g.globalAlpha = 1;
  const blink = (t % 2.6) > 2.5 ? 1 : 0;
  for (const s of [-1, 1]) {
    const shut = Math.max(blink, s === 1 ? wink : 0);
    if (shut > .5) stroke([[s * 38 - 20, 0], [s * 38, -13], [s * 38 + 20, 0]], 8, INK);
    else {
      shape(ell(s * 38, -4, 20, 23), '#fff', 5);
      shape(ell(s * 38 + look[0] * 6, -2 + look[1] * 6, 13.5, 15), '#6b3f1d', 0); shape(ell(s * 38 + look[0] * 6, -2 + look[1] * 6, 7.5), INK, 0);
      shape(ell(s * 38 + look[0] * 6 - 5, -9 + look[1] * 6, 4.6), '#fff', 0);
      stroke([[s * 38 - 20, -15], [s * 38, -28], [s * 38 + 20, -15]], 7, INK);
    }
    const b = -48 - brow * 9 - (s === 1 ? brow * 5 : 0);
    stroke([[s * 18, b + 5], [s * 40, b - 6], [s * 62, b + 6]], 10, L.hair === 'curl' || L.hair === 'cap' ? INK : L.hc === '#9be22d' ? '#4d7c0f' : '#1e5f8a');
  }
  stroke([[-3, 12], [-9, 32], [7, 34]], 5, SKIN_D);
  const op = 12 + m * 20;                       // confident, slightly lopsided grin
  const mp = () => { g.moveTo(-38, 56); g.quadraticCurveTo(2, 66, 42, 50); g.bezierCurveTo(36, 62 + op * 1.5, -28, 66 + op * 1.5, -38, 56); g.closePath(); };
  shape(mp, '#7a1230', 0);
  g.save(); g.beginPath(); mp(); g.clip(); shape(() => { g.rect(-50, 44, 100, 24); }, '#fff', 0); if (m > .3) shape(ell(4, 96 + op * .3, 24, 18), '#ff6b81', 0); g.restore();
  shape(mp, null, 5.5); stroke([[40, 44], [47, 50], [45, 56]], 5, INK); stroke([[-36, 50], [-42, 55]], 5, INK);
}
function accessory(L) {
  if (L.acc === 'shades') { stroke([[-94, -12], [94, -12]], 9, INK); for (const s of [-1, 1]) { shape(rr(s * 40 - 33, -26, 66, 46, 17), lin(0, -26, 0, 20, '#2b1a4d', VIO), 7); stroke([[s * 40 - 14, -14], [s * 40 - 22, 4]], 7, 'rgba(255,255,255,.75)'); } }
  if (L.acc === 'star') { for (const s of [-1, 1]) { shape(() => star(s * 41, -4, 43, 21, 5, -Math.PI / 2), YEL, 7); shape(ell(s * 41, -2, 12), '#3a1d00', 0); } stroke([[-8, -6], [8, -6]], 8, INK); }
  if (L.acc === 'phones') { stroke([[-112, 0], [-130, -140], [0, -205], [130, -140], [112, 0]], 30, INK); stroke([[-112, 0], [-130, -140], [0, -205], [130, -140], [112, 0]], 16, LIME); for (const s of [-1, 1]) shape(rr(s * 112 - 22, -34, 44, 82, 20), LIME); }
  if (L.acc === 'crown') { shape(() => { const p = [[-62, -134], [-78, -206], [-36, -174], [0, -226], [36, -174], [78, -206], [62, -134]]; p.forEach((q, i) => g[i ? 'lineTo' : 'moveTo'](...q)); g.closePath(); }, YEL); for (const [x, c] of [[-34, PINK], [0, CYAN], [34, PINK]]) shape(ell(x, -152, 8), c, 4); }
}
function person(x, y, s, t, { look = 0, pose = POSES.idle, rot = 0, flip = 1, legs = true, arms = true, headRot = 0, ...f } = {}) {
  const L = LOOKS[look];
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(s * flip, s);
  if (legs) for (const k of ['ll', 'rl']) { limb(pose[k], 66, '#2b2350'); const e = pose[k][2], d = k === 'll' ? -1 : 1; shape(rr(e[0] - 36 + d * 12, e[1] - 4, 72, 46, 20), '#fff'); stroke([[e[0] - 28 + d * 12, e[1] + 32], [e[0] + 28 + d * 12, e[1] + 32]], 7, PINK); }
  g.save(); g.rotate(headRot); hairBack(L); g.restore();
  limb([[0, 80], [0, 160]], 58, SKIN_D);
  shape(() => { g.moveTo(-52, 138); g.bezierCurveTo(-110, 146, -134, 170, -128, 220); g.lineTo(-100, 440); g.quadraticCurveTo(0, 470, 100, 440); g.lineTo(128, 220); g.bezierCurveTo(134, 170, 110, 146, 52, 138); g.quadraticCurveTo(0, 190, -52, 138); }, lin(-120, 0, 130, 0, L.top, L.top, L.top));
  g.globalAlpha = .16; shape(() => { g.moveTo(70, 150); g.bezierCurveTo(120, 160, 128, 190, 122, 220); g.lineTo(96, 436); g.lineTo(50, 448); g.closePath(); }, INK, 0); g.globalAlpha = 1;
  for (const d of [-1, 1]) stroke([[d * 24, 176], [d * 27, 232]], 7, '#fff');
  shape(() => star(0, 300, 38, 17, 5, -Math.PI / 2), 'rgba(255,255,255,.92)', 0);
  g.save(); g.rotate(headRot); face(L, t, f); hairFront(L, t); accessory(L); g.restore();
  if (arms) for (const k of ['l', 'r']) {
    const p = pose[k], e = p[2], a = Math.atan2(e[1] - p[1][1], e[0] - p[1][0]);
    const tip = [e[0] + Math.cos(a) * 34, e[1] + Math.sin(a) * 34];
    limb([[e[0] + Math.cos(a) * 20, e[1] + Math.sin(a) * 20], tip], 48, SKIN);
    if (k === 'r') limb([tip, [tip[0] + Math.cos(a) * 44, tip[1] + Math.sin(a) * 44]], 20, SKIN, 6);
    limb(p, 58, L.top);
  }
  g.restore();
}

// ---------- props
function phone(w, h, screen) {
  shape(rr(-w / 2 - 22, -h / 2 - 22, w + 44, h + 44, 74), '#2a2340', 9);
  g.save(); g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 54); g.clip(); screen(); g.restore();
  shape(rr(-w / 2, -h / 2, w, h, 54), null, 6);
  shape(rr(-62, -h / 2 + 18, 124, 30, 15), INK, 0);
}
function tripod(x, y, s) {
  at(() => {
    limb([[0, -40], [-95, 190]], 22, '#4b4370'); limb([[0, -40], [95, 190]], 22, '#4b4370'); limb([[0, -40], [4, 215]], 22, '#5e5590');
    for (const [a, b] of [[-95, 190], [95, 190], [4, 215]]) shape(ell(a, b, 17, 13), PINK, 6);
    limb([[0, -50], [0, -120]], 34, '#4b4370'); shape(ell(0, -56, 29), PINK);
    shape(rr(-84, -160, 168, 34, 12), '#5e5590'); shape(rr(-100, -232, 30, 104, 10), '#5e5590'); shape(rr(70, -232, 30, 104, 10), '#5e5590');
  }, x, y, s);
}
function marker(len, col) { shape(rr(-len / 2, -25, len, 50, 18), col); shape(rr(len / 2 - 170, -28, 170, 56, 20), '#fff'); stroke([[-len / 2 + 40, -9], [len / 2 - 200, -9]], 8, 'rgba(255,255,255,.55)'); }
function viewfinder(x, y, w, h, t) {
  const k = 60; g.lineCap = 'round';
  for (const [a, b, c, d] of [[x, y, 1, 1], [x + w, y, -1, 1], [x, y + h, 1, -1], [x + w, y + h, -1, -1]]) { g.beginPath(); g.moveTo(a + c * k, b); g.lineTo(a, b); g.lineTo(a, b + d * k); g.lineWidth = 9; g.strokeStyle = '#fff'; g.stroke(); }
}
const BG = [['#5eead4', '#2dd4bf'], ['#7c3aed', '#6d28d9'], ['#ffd60a', '#ffc300'], ['#ff5d95', '#ff3d81'], ['#38bdf8', '#0ea5e9']];
function panel(x, y, w, h, look, t, o = {}) {   // one grid tile with the creator in a look
  g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
  const [a, b] = BG[look]; g.fillStyle = a; g.fillRect(x, y, w, h); g.fillStyle = b;
  for (let i = 0; i < 10; i++) { const q = t * .5 + i * TAU / 10; g.beginPath(); g.moveTo(x + w / 2, y + h * .5); g.arc(x + w / 2, y + h * .5, w + h, q, q + .31); g.fill(); }
  person(x + w / 2, y + h * .5, o.s || Math.min(w, h) / 400, t, { look, legs: false, arms: false, ...o });
  g.restore();
}

// ---------- shots
const mouthAt = t => { for (const s of T) for (const [, a, b] of s.words) if (t >= a && t < b) return .45 + .5 * Math.abs(Math.sin((t - a) * 17)); return 0; };
const sway = (t, k = 1) => [(Math.sin(t * 2.1) * 9 + Math.sin(t * 5.3) * 4) * k, (Math.cos(t * 1.7) * 10 + Math.sin(t * 4.4) * 4) * k, (Math.sin(t * 1.5) * .008 + Math.sin(t * 3.7) * .004) * k];

function shot1(t) {
  const [sx, sy, r] = sway(t, 1.5), into = Math.pow(pr(t, 2.72, .28), 2), z = 1.06 + into * 1.1;
  g.save(); g.translate(540, 960); g.scale(z, z); g.rotate(r * .6); g.translate(-540 + sx * .5, -960 + sy * .5);
  g.fillStyle = lin(0, 0, 0, 1000, '#3a1d7a', '#7a2fb8'); g.fillRect(-200, -200, W + 400, 1200);
  dots('rgba(255,255,255,.10)', -100, 200, 1180, 960, 15);
  g.save(); g.shadowColor = PINK; g.shadowBlur = 60; stroke([[-100, 560], [1180, 500]], 16, '#ff8fb8'); g.restore();
  g.fillStyle = rad(165, 690, 380, 'rgba(255,240,200,.75)', 'rgba(255,240,200,0)'); g.fillRect(-250, 250, 830, 900);
  limb([[165, 830], [165, 1000]], 22, '#4b4370'); g.beginPath(); g.arc(165, 690, 128, 0, TAU); g.lineWidth = 54; g.strokeStyle = INK; g.stroke(); g.lineWidth = 38; g.strokeStyle = '#fff3d0'; g.stroke();
  g.fillStyle = lin(0, 940, 0, 1900, '#ffb066', '#f07f4f'); g.fillRect(-200, 940, W + 400, 1200); stroke([[-200, 940], [1300, 940]], 9, INK);
  for (let i = 0; i < 5; i++) stroke([[-200, 1060 + i * 190], [500, 1045 + i * 190], [1300, 1065 + i * 190]], 5, 'rgba(160,60,40,.28)');
  g.globalAlpha = .25; shape(ell(915, 1010, 150, 26), INK, 0); g.globalAlpha = 1;
  tripod(915, 800, 1.18);
  // sticky notes pad waiting on the desk
  at(() => { shape(rr(-80, -60, 160, 120, 8), '#e6b800'); shape(rr(-80, -72, 160, 120, 8), YEL); }, 130, 1150, 1, -.2);
  g.restore();
  // phone in both hands: moves more than the room (parallax)
  const e = back(pr(t, -.12, .5), 1.2), pz = (1 + .02 * pulse(t)) * (1 + into * 1.5);
  g.save(); g.translate(540 + sx * 1.5, mix(1700, 930, e) + sy * 1.5); g.rotate(-.035 + r * 2.2); g.scale(pz, pz);
  for (const d of [-1, 1]) { // forearms + palms behind the phone
    limb([[d * 400, 720], [d * 318, 300]], 150, SKIN);
    for (let i = 0; i < 4; i++) limb([[d * 250, 120 + i * 78], [d * 302, 108 + i * 78]], 62, i % 2 ? SKIN : SKIN_L);
    stroke([[d * 400, 690], [d * 316, 330]], 142, SKIN);
    limb([[d * 490, 1250], [d * 425, 790]], 200, CYAN); at(() => { shape(rr(-122, -42, 244, 84, 30), CYAN); for (let i = -90; i < 100; i += 30) stroke([[i, -22], [i, 22]], 4, 'rgba(27,16,48,.45)'); }, d * 408, 705, 1, d * -.14);
  }
  phone(500, 860, () => {
    const on = pr(t, 1.28, .12);
    const c = on > .5 ? [PINK, '#ff6ea1'] : ['#14b8a6', '#2dd4bf']; rays(0, 0, c[0], c[1], t * .4);
    person(0, 10, 1.5 + .05 * pulse(t), t, { m: mouthAt(t), brow: 1, legs: false, arms: false, headRot: Math.sin(t * 6.28) * .05 });
    viewfinder(-205, -330, 410, 620, t);
    if (t % 1 < .6) shape(ell(-190, -372, 13), '#ff2244', 0); text('REC', -128, -371, 30, '#fff', { weight: 700 });
    shape(ell(0, 360, 46), '#fff', 7); shape(ell(0, 360, 32), '#ff2244', 0);
  });
  for (const d of [-1, 1]) { // thumbs over the bezel
    const press = d === 1 ? Math.sin(pr(t, 1.1, .3) * Math.PI) * 26 : 0;
    const p = [[d * 330, 395], [d * 285, 290], [d * (212 - press), 215 + press]]; limb(p, 82, SKIN); stroke(p.map(([a, b]) => [a - 14, b - 4]), 18, SKIN_L);
    stroke([[d * 352, 430], [d * 318, 352]], 84, SKIN);
    at(() => shape(rr(-20, -30, 40, 44, 18), NAIL, 4), d * (212 - press), 207 + press, 1, d * -.6);
  }
  g.restore();
}

function shot2(t) {
  const u = t - 3, [sx, sy, r] = sway(t, 1);
  const V = 3.55, Hh = 4.0, N = 4.46, lit = pr(t, N, .12);
  const z = mix(1.25, 1.0, out(u / .35)) * (1 + .035 * pulse(t) * (t > 3.5)) * mix(1, 1.06, pr(t, 5, 1));
  g.save(); g.translate(540, 960); g.scale(z, z); g.rotate(r - .05); g.translate(-540 + sx, -960 + sy);
  g.fillStyle = '#ff9a5c'; g.fillRect(-300, -300, W + 600, H + 600);
  for (let i = 0; i < 14; i++) stroke([[-300, i * 170 - 100], [500, i * 170 - 70 + (i % 3) * 20], [1400, i * 170 - 110]], 6, 'rgba(170,70,40,.3)');
  g.globalAlpha = .28; shape(rr(132, 372, 860, 1260, 90), '#5a1f2a', 0); g.globalAlpha = 1;
  g.save(); g.translate(540, 1000);
  phone(780, 1180, () => {
    if (lit <= 0) { g.fillStyle = '#39305c'; g.fillRect(-500, -700, 1000, 1400); dots('rgba(255,255,255,.07)', -400, -600, 400, 600, 16); person(0, -80, 2.15, t, { m: .1, look: 0, legs: false, arms: false, headRot: .04 * Math.sin(t * 6), brow: .5 }); g.fillStyle = 'rgba(40,28,80,.42)'; g.fillRect(-500, -700, 1000, 1400); }
    else for (let i = 0; i < 4; i++) { const k = back(pr(t, N + i * .07, .22)); panel(-390 + (i % 2) * 390, -590 + (i >> 1) * 590, 390, 590, [0, 4, 2, 3][i], t, { look: 0, s: .98 * k, headRot: Math.sin(t * TAU + i) * .08 }); if (i) { const c = [0, 'rgba(255,61,129,.55)', 'rgba(255,214,10,.5)', 'rgba(124,58,237,.5)'][i]; g.globalCompositeOperation = 'multiply'; g.fillStyle = c; g.fillRect(-390 + (i % 2) * 390, -590 + (i >> 1) * 590, 390, 590); g.globalCompositeOperation = 'source-over'; } }
  });
  // vertical marker, horizontal marker, sticky note: each lands on a hit, carried by a hand
  const carry = (T0, from, to, f, grip, rot) => {
    const k = out(pr(t, T0 - .42, .42)); if (t < T0 - .42) return;
    const x = mix(from[0], to[0], k), y = mix(from[1], to[1], k), away = io(pr(t, T0 + .06, .32)), lift = 1 + .12 * (1 - k);
    g.globalAlpha = .25; at(f.shadow, x + 14 + 30 * (1 - k), y + 18 + 40 * (1 - k), lift, rot); g.globalAlpha = 1; at(f.draw, x, y, lift, rot);
    return () => { if (away < 1) hand(x + grip[0] + away * 700, y + grip[1] + away * 900, 1.35, -.42, poseMix(HAND.pinch, HAND.open, Math.min(1, away * 3)), { cuff: CYAN }); };
  };
  const mk = (l, c) => ({ draw: () => marker(l, c), shadow: () => shape(rr(-l / 2, -28, l, 56, 20), '#300', 0) });
  const hs = [
    carry(V, [700, 500], [0, 0], mk(1240, PINK), [290, 560], -Math.PI / 2),
    carry(Hh, [900, 500], [0, 0], mk(880, CYAN), [470, 330], 0),
    carry(N, [700, 700], [0, 0], {
      shadow: () => shape(rr(-120, -120, 240, 240, 6), '#300', 0),
      draw: () => { shape(() => { g.moveTo(-120, -120); g.lineTo(120, -120); g.lineTo(120, 84); g.quadraticCurveTo(90, 96, 84, 120); g.lineTo(-120, 120); g.closePath(); }, lin(0, -120, 0, 120, '#ffe34d', YEL)); shape(() => { g.moveTo(120, 84); g.lineTo(84, 120); g.quadraticCurveTo(90, 92, 120, 84); }, '#d9a900', 5); text('4', 0, -28, 130, INK, { font: 'Cav', weight: 700 }); text('looks!', 0, 62, 76, INK, { font: 'Cav', weight: 700 }); },
    }, [285, 400], .07)];
  hs.forEach(f => f && f());
  g.restore(); g.restore();
  if (lit > 0 && lit < 1) { g.fillStyle = `rgba(255,255,255,${.35 * (1 - lit)})`; g.fillRect(0, 0, W, H); }
}

function snapBurst(x, y, k, s = 1) {
  if (k >= 1) return; const q = out(k);
  for (let i = 0; i < 11; i++) { const a = i * TAU / 11 + .2, r0 = (60 + q * 150) * s, r1 = (110 + q * 240) * s; stroke([[x + Math.cos(a) * r0, y + Math.sin(a) * r0], [x + Math.cos(a) * r1, y + Math.sin(a) * r1]], 24 * (1 - k) * s + 8, INK); stroke([[x + Math.cos(a) * r0, y + Math.sin(a) * r0], [x + Math.cos(a) * r1, y + Math.sin(a) * r1]], 20 * (1 - k) * s, i % 2 ? '#fff' : YEL); }
}
function shot3(t) {
  const n = SNAPS.filter(s => t >= s).length, last = n ? SNAPS[n - 1] : 6, dt = t - last, [sx, sy, r] = sway(t, 1);
  const next = SNAPS[n], k = n ? out(dt / .07) : 0, rew = next ? io(pr(t, next - .2, .16)) : 0;
  const pose = poseMix(HAND.ready, HAND.snap, n ? k * (1 - rew) : 0);
  if (n && dt < .23) { // hard cut: full-screen look on the beat
    const z = 1.18 - .18 * out(dt / .2); g.save(); g.translate(540, 960); g.scale(z, z); g.rotate((n % 2 ? .03 : -.03)); g.translate(-540, -960);
    panel(-150, -150, W + 300, H + 300, n, t, { s: 3.1, m: .7, brow: 1, headRot: n % 2 ? -.08 : .08 }); g.restore();
    hand(880 + sx, 1690 + sy, 1.25, -.1, pose); snapBurst(700, 1470, dt / .26, 1.2);
  } else {
    const z = (n ? 1 : mix(1.15, 1, out((t - 6) / .3))) * (1 + .025 * pulse(t));
    g.save(); g.translate(540, 960); g.scale(z, z); g.rotate(r); g.translate(-540 + sx, -960 + sy);
    g.fillStyle = '#21133f'; g.fillRect(-200, -200, W + 400, H + 400);
    const w = 500, h = 560, X = 30, Y = 400;
    for (let i = 0; i < 4; i++) {
      const x = X + (i % 2) * (w + 20), y = Y + (i >> 1) * (h + 20);
      if (i < n) panel(x, y, w, h, i + 1, t, { s: 1.3, m: .5, brow: 1, headRot: Math.sin(t * TAU + i * 1.6) * .1 });
      else { const a = back(pr(t, 6.02 + i * .1, .25)); at(() => { shape(rr(-w / 2, -h / 2, w, h, 0), i === n ? '#43307a' : '#33235f', 0); g.beginPath(); g.rect(-w / 2, -h / 2, w, h); g.clip(); person(0, 10, 1.3, t, { legs: false, arms: false }); g.fillStyle = `rgba(36,20,74,${i === n ? .72 : .86})`; g.fillRect(-w / 2, -h / 2, w, h); text(i + 1, 0, 0, 200, i === n ? YEL : 'rgba(255,255,255,.55)'); }, x + w / 2, y + h / 2, Math.max(.01, a)); }
      shape(rr(x, y, w, h, 0), null, 12); if (i === n - 1) { g.lineWidth = 12; g.strokeStyle = '#fff'; g.strokeRect(x + 8, y + 8, w - 16, h - 16); }
    }
    g.restore();
    const in_ = n ? 1 : back(pr(t, 6.1, .35), 1.2);
    hand(880 + sx, mix(2400, 1730, in_) + sy - 14 * pulse(t), 1.15, -.12, pose);
  }
}

function trendLine(t, y0 = 0) {
  const p = [[-40, 1300], [130, 1180], [260, 1240], [430, 1010], [560, 1090], [740, 800], [850, 870], [1010, 540]];
  const k = pr(t, 10.72, .75); if (!k) return; const n = k * (p.length - 1), i = Math.floor(n), q = p.slice(0, i + 1);
  if (i < p.length - 1) q.push([mix(p[i][0], p[i + 1][0], n - i), mix(p[i][1], p[i + 1][1], n - i)]);
  g.lineJoin = g.lineCap = 'round'; const draw = (w, c) => { g.beginPath(); q.forEach((a, j) => g[j ? 'lineTo' : 'moveTo'](a[0], a[1] + y0)); g.lineWidth = w; g.strokeStyle = c; g.stroke(); };
  draw(50, INK); draw(34, '#fff'); draw(20, LIME);
  const e = q[q.length - 1]; const b = q[q.length - 2] || e, a = Math.atan2(e[1] - b[1], e[0] - b[0]);
  at(() => shape(() => { g.moveTo(74, 0); g.lineTo(-30, -62); g.lineTo(-30, 62); g.closePath(); }, LIME, 10), e[0], e[1] + y0, 1, a);
}
function shot4(t) {
  const cuts = [9, 9.5, 10, 10.5, 11, 11.25, 11.5, 11.75], c = cuts.filter(x => t >= x).length - 1, dt = t - cuts[c];
  const mv = [0, 0, 1, 1, 2, 0, 1, 2][c], P = [['point', 'point2'], ['cross2', 'cross'], ['spin', 'spin2']][mv], close = c % 2 === 1; if (c === 3) P.reverse();
  const b = BG[[0, 3, 1, 2, 4, 3, 2, 1][c]], lk = [0, 1, 0, 2, 0, 1, 3, 4][c], z = 1 + .12 * (1 - out(dt / .16));
  const q = c < 4 ? back(pr(t, cuts[c] + .2, .16)) : back(dt / .14), pose = {}; for (const f of ['l', 'r', 'll', 'rl']) pose[f] = mixP(POSES[P[0]][f], POSES[P[1]][f], c < 4 ? q : q);
  g.save(); g.translate(540, 960); g.scale(z, z); g.rotate((c % 2 ? -1 : 1) * .035); g.translate(-540, -960);
  rays(540, 900, b[0], b[1], t * .8); dots('rgba(27,16,48,.16)', -100, 1150, 1180, 2050, 24);
  trendLine(t);
  const bob = -24 * pulse(t, 6) + 12, duo = c >= 4;
  const spin = mv === 2 ? Math.cos(out(dt / .24) * TAU) : 1, fl = Math.abs(spin) < .3 ? .3 * (spin < 0 ? -1 : 1) : spin;
  const one = (x, s, look, mir) => { g.globalAlpha = .22; if (!close) shape(ell(x, 640 + 785 * s, 230 * s, 34), INK, 0); g.globalAlpha = 1; g.save(); g.translate(x, close ? 760 : 620); g.scale(fl * mir, 1); person(0, bob, s, t, { look, pose, m: .6, brow: 1, rot: Math.sin(t * TAU) * .03, headRot: Math.sin(t * TAU) * .09 }); g.restore(); };
  if (duo) { const s = close ? 1.35 : 1.0; one(close ? 265 : 285, s, lk, 1); one(close ? 815 : 795, s, [3, 2, 4, 1][c - 4], -1); }
  else one(540, close ? 1.85 : 1.2, lk, 1);
  g.restore();
  g.globalAlpha = .9; viewfinder(50, 400, 980, 960, t); g.globalAlpha = 1;
  const lab = ['1 POINT', '2 CROSS', '3 SPIN'][mv]; at(() => { shape(rr(-170, -46, 340, 92, 24), INK, 0); text(lab, 0, 3, 42, YEL); }, 232, 1290, 1 + .12 * (1 - out(dt / .15)), -.04);
}

function shot5(t) {
  const u = t - 12, [sx, sy, r] = sway(t, 1.2), z = mix(1.22, 1, out(u / .35)) * mix(1, 1.05, u / 3);
  g.save(); g.translate(540, 900); g.scale(z, z); g.rotate(r); g.translate(-540 + sx, -900 + sy);
  rays(540, 850, PINK, '#ff5d95', t * .35, 16); dots('rgba(124,58,237,.35)', -100, 900, 1180, 2000, 26);
  g.fillStyle = rad(540, 800, 720, 'rgba(255,240,200,.65)', 'rgba(255,240,200,0)'); g.fillRect(-200, 0, 1480, 1700);
  const wk = t > 12.45 && t < 12.85 || t > 14.45 ? 1 : 0;
  person(540, 850 - 12 * pulse(t, 5), 2.95, t, { m: Math.max(.25, mouthAt(t)), brow: .9, wink: wk, legs: false, arms: false, headRot: -.05 + Math.sin(t * Math.PI) * .03 });
  g.restore();
  const k = back(pr(t, 13.55, .3)); if (k > 0) at(() => { // search bar
    g.globalAlpha = .3; shape(rr(-430, -58, 860, 140, 70), INK, 0); g.globalAlpha = 1; shape(rr(-430, -70, 860, 140, 70), '#fff', 10);
    g.beginPath(); g.arc(-360, -6, 25, 0, TAU); g.lineWidth = 11; g.strokeStyle = INK; g.stroke(); stroke([[-341, 13], [-322, 32]], 12, INK);
    const s = 'Viral Trends', n = Math.floor(pr(t, 13.8, .55) * s.length + .001); text(s.slice(0, n), -290, 3, 56, INK, { weight: 700, align: 'left' });
    if (t % .5 < .28) { g.font = '700 56px Unb'; const w = g.measureText(s.slice(0, n)).width; stroke([[-280 + w, -28], [-280 + w, 30]], 6, PINK); }
    const pz = 1 + .12 * pulse(t); at(() => { shape(ell(0, 0, 50), PINK, 7); stroke([[-18, 0], [18, 0]], 10, '#fff'); stroke([[4, -15], [19, 0], [4, 15]], 10, '#fff'); }, 362, 0, pz);
  }, 540, 1265, k);
}

// ---------- overlays
function headline(t) {
  const H_ = [['POV', 'TREND LAB'], ['STEP 1', 'FAKE THE SPLIT'], ['STEP 2', 'SNAP & SWITCH'], ['STEP 3', 'REMIX IT'], ['YOUR TURN', 'TRY IT NOW']];
  const i = Math.min(4, Math.floor(t / 3)), u = t - i * 3, k = i ? back(u / .25) : back((u + .3) / .3), [a, b] = H_[i];
  at(() => { g.font = '900 46px Unb'; const w = g.measureText(a).width + 64; shape(rr(-w / 2, -44, w, 88, 26), i === 4 ? VIO : PINK, 8); text(a, 0, 3, 46, '#fff'); }, 540, 172, k, -.03);
  g.font = '900 100px Unb'; const sz = Math.min(104, 100 * 900 / g.measureText(b).width);
  at(() => { text(b, 0, 8, sz, INK, { ol: 15 }); text(b, 0, 0, sz, i === 4 ? YEL : '#fff', { ol: 13 }); }, 540, 288, Math.max(.01, i ? back((u - .06) / .25) : k));
}
function groups() { // max 3 words / 17 chars per caption
  const o = []; for (const s of T) { let c = []; s.words.forEach((w, i) => { const txt = [...c, w].map(x => x[0]).join(' '); if (c.length && (c.length === 3 || txt.length > 17 || c[c.length - 1][3])) { o.push(c); c = []; } c.push(w); }); o.push(c); }
  o.forEach((c, i) => { c.a = c[0][1]; c.b = Math.min(c[c.length - 1][2] + .35, o[i + 1] ? o[i + 1][0][1] : 99); }); return o;
}
let G;
function caption(t) {
  G = G || groups(); const c = G.find(c => t >= c.a - .04 && t < c.b - .04); if (!c) return;
  const size = 78; g.font = `900 ${size}px Inter`; const sp = 22, ws = c.map(w => g.measureText(w[0]).width), tot = ws.reduce((a, b) => a + b, 0) + sp * (c.length - 1);
  at(() => { let x = -tot / 2; c.forEach((w, i) => { const on = t >= w[1] - .03 && (i === c.length - 1 || t < c[i + 1][1] - .03); text(w[0], x, 0, size, on ? YEL : '#fff', { font: 'Inter', ol: 11, align: 'left' }); x += ws[i] + sp; }); }, 540, 1455, mix(.85, 1, back(pr(t, c.a - .04, .12))) * Math.min(1, 900 / tot));
}
function draw(t) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  [shot1, shot2, shot3, shot4, shot5][Math.min(4, Math.floor(t / 3))](t);
  const d = Math.min(...[3, 6, 9, 12].map(c => t >= c ? t - c : 9)); if (d < .1) { g.fillStyle = `rgba(255,255,255,${.3 * (1 - d / .1)})`; g.fillRect(0, 0, W, H); }
  headline(t); caption(t);
}
