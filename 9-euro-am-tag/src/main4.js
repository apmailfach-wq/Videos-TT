// "9 € am Tag. 30 Jahre." – Max raucht, Tom investiert. 77 s, 1080x1920
const OX = 470;
const RA = { y0: 330, y1: 930, floor: 885, col: '#FF8A3D' };
const RB = { y0: 1020, y1: 1620, floor: 1575, col: '#5EF0A0' };
const MON = 9 * 365 / 12, RM = 0.07 / 12;
const depot = y => MON * (Math.pow(1 + RM, 12 * y) - 1) / RM;
const D30 = depot(30);
const yearAt = t => clamp((t - 4) / 2, 0, 30);
const fmt = v => Math.round(v).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
const hexL = (a, b, k) => { const A = hex2rgb(a), B = hex2rgb(b); return '#' + A.map((v, i) => Math.round(lerp(v, B[i], clamp(k))).toString(16).padStart(2, '0')).join(''); };
const h1 = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const frac = v => v - Math.floor(v);
const COUGH = [12, 14, 16, 18, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29];
const COINS = []; for (let y = 0; y < 30; y++) COINS.push(4 + 2 * y + 0.3);
const STEPLOG = [];
const EMO = '"Noto Color Emoji"';
const font = (w, px, fam = 'Fred') => `${w} ${px}px ${fam}, ${EMO}`;

// ---------- helpers ----------
function enterRoom(R) { ctx.save(); ctx.beginPath(); ctx.roundRect(40, R.y0, 1000, R.y1 - R.y0, 30); ctx.clip(); ctx.setTransform(1, 0, 0, 1, OX, R.floor - GY); }
function leaveRoom() { ctx.restore(); }
function glowText(txt, x, y, f, fill, glow, blur = 18, align = 'center') {
  ctx.font = f; ctx.textAlign = align; ctx.textBaseline = 'middle';
  ctx.save(); ctx.shadowColor = glow; ctx.shadowBlur = blur; ctx.fillStyle = fill; ctx.fillText(txt, x, y); ctx.restore();
  ctx.fillStyle = fill; ctx.fillText(txt, x, y);
}
function fitFont(txt, w, px, maxW, fam) { ctx.font = font(w, px, fam); let m = ctx.measureText(txt).width; while (m > maxW && px > 18) { px -= 2; ctx.font = font(w, px, fam); m = ctx.measureText(txt).width; } return font(w, px, fam); }
function cloud(x, y, r, a, c = '200,195,175') {
  const g = ctx.createRadialGradient(x, y, 1, x, y, r); g.addColorStop(0, `rgba(${c},${a})`); g.addColorStop(1, `rgba(${c},0)`);
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
}
function coin(x, y, r, spin = 1, a = 1) {
  ctx.save(); ctx.globalAlpha *= a; ctx.translate(x, y); ctx.scale(Math.max(0.15, Math.abs(spin)), 1);
  ctx.shadowColor = 'rgba(255,210,63,0.9)'; ctx.shadowBlur = 12;
  ctx.fillStyle = '#FFD23F'; ctx.strokeStyle = '#B8860B'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.arc(0, 0, r, 0, 7); ctx.fill(); ctx.stroke(); ctx.shadowBlur = 0;
  if (r > 7) { ctx.fillStyle = '#B07A10'; ctx.font = `700 ${Math.round(r * 1.25)}px Fred`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('€', 0, 1); }
  ctx.restore();
}

// ---------- background / header ----------
function drawBG(t) {
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#0B0A22'); g.addColorStop(1, '#070616');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}
function drawHeader(t) {
  const y = yearAt(t), fl = 0.92 + 0.08 * Math.sin(t * 11) * Math.sin(t * 3.7);
  ctx.save(); ctx.globalAlpha = fl;
  glowText('9 € am Tag. 30 Jahre.', W / 2, 128, '400 84px Neon', '#FFF6D8', '#FFB547', 30);
  ctx.restore();
  const yi = Math.floor(y), age = 25 + yi;
  const lbl = t < 4 ? 'START · BEIDE 25' : `JAHR ${yi} · ALTER ${age}`;
  const pop = t >= 4 ? 1 + 0.12 * Math.max(0, 1 - frac(y) * 6) * (y < 30 ? 1 : 0) : 1;
  ctx.save(); ctx.translate(W / 2, 228); ctx.scale(pop, pop);
  glowText(lbl, 0, 0, '700 50px Fred', '#FFFFFF', 'rgba(255,255,255,0.5)', 10);
  ctx.restore();
  // progress bar
  const x0 = 140, x1 = 940, by = 284;
  ctx.fillStyle = 'rgba(255,255,255,0.10)'; ctx.beginPath(); ctx.roundRect(x0, by - 8, x1 - x0, 16, 8); ctx.fill();
  const gx = lerp(x0, x1, y / 30);
  const gg = ctx.createLinearGradient(x0, 0, x1, 0); gg.addColorStop(0, '#5EF0A0'); gg.addColorStop(1, '#FFD23F');
  ctx.save(); ctx.shadowColor = '#FFD23F'; ctx.shadowBlur = 14; ctx.fillStyle = gg; ctx.beginPath(); ctx.roundRect(x0, by - 8, Math.max(16, gx - x0), 16, 8); ctx.fill(); ctx.restore();
  ctx.font = '500 22px Fred'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  for (let k = 0; k <= 30; k += 5) { const xx = lerp(x0, x1, k / 30); ctx.fillStyle = k <= y ? 'rgba(255,255,255,0.85)' : 'rgba(255,255,255,0.35)'; ctx.fillText(k, xx, by + 26); }
}

// ---------- room shells ----------
function roomShell(R, t, wallA, wallB, border, borderA) {
  ctx.save(); ctx.beginPath(); ctx.roundRect(40, R.y0, 1000, R.y1 - R.y0, 30); ctx.clip();
  const g = ctx.createLinearGradient(0, R.y0, 0, R.floor); g.addColorStop(0, wallA); g.addColorStop(1, wallB);
  ctx.fillStyle = g; ctx.fillRect(40, R.y0, 1000, R.floor - R.y0);
  const fg = ctx.createLinearGradient(0, R.floor, 0, R.y1); fg.addColorStop(0, '#1C1830'); fg.addColorStop(1, '#0E0C1C');
  ctx.fillStyle = fg; ctx.fillRect(40, R.floor, 1000, R.y1 - R.floor);
  ctx.strokeStyle = 'rgba(255,255,255,0.10)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(40, R.floor); ctx.lineTo(1040, R.floor); ctx.stroke();
  ctx.restore();
}
function roomBorder(R, col, a) {
  ctx.save(); ctx.strokeStyle = rgba(col, a); ctx.lineWidth = 5; ctx.shadowColor = rgba(col, a); ctx.shadowBlur = 24;
  ctx.beginPath(); ctx.roundRect(40, R.y0, 1000, R.y1 - R.y0, 30); ctx.stroke(); ctx.restore();
}

// ---------- MAX ----------
const PACKS = (() => { const a = [], colH = new Array(9).fill(0); for (let i = 0; i < 150; i++) { let c = 0, best = 1e9; for (let q = 0; q < 9; q++) { const sc = colH[q] + Math.abs(q - 4) * 16 + h1(i * 9 + q) * 22; if (sc < best) { best = sc; c = q; } } const hgt = colH[c]; colH[c] += 15 + 6 * h1(i + 77); a.push({ x: 262 + c * 22 + (h1(i + 9) - 0.5) * 8, y: GY - hgt - 11, a: (h1(i + 3) - 0.5) * 1.6 }); } return a; })();
function drawPack(x, y, a, sc = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.scale(sc, sc);
  ctx.fillStyle = '#E9E4F2'; ctx.strokeStyle = '#3A3550'; ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.roundRect(-11, -15, 22, 30, 3); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#D9443A'; ctx.fillRect(-11, -15, 22, 10);
  ctx.restore();
}
function maxState(t) {
  const y = yearAt(t), d = y / 30, yi = Math.floor(y), p = frac(y);
  let smoke = 0, cough = 0, light = 0;
  if (t < 4) { light = ss(t, 0.5, 0.8) * (1 - ss(t, 1.7, 2.0)); smoke = t > 2.6 && t < 3.6 ? Math.sin(Math.PI * (t - 2.6)) : 0; }
  else if (t < 64) {
    smoke = p < 0.05 ? 0 : p < 0.2 ? ss(p, 0.05, 0.2) : p < 0.38 ? 1 : 1 - ss(p, 0.38, 0.52);
    if (COUGH.includes(yi) && p > 0.58 && p < 0.97) cough = Math.sin(Math.PI * (p - 0.58) / 0.39) * (yi >= 22 ? 1 : 0.7);
  } else {
    if (t > 64.6 && t < 66.4) cough = Math.sin(Math.PI * (t - 64.6) / 1.8);
  }
  const inhale = smoke > 0.95 && (t < 4 || (p > 0.2 && p < 0.38));
  return { y, d, p, smoke, cough, light, inhale, lit: t < 4 ? true : true, cigLit: t > 0.9 };
}

// ---------- ending helpers ----------
const MEDIC = '#FF5050';
function lyingFig(hair, face) {
  return { x: 0, dir: -1, s: 1, col: '#C9C4DE', lit: 0.45, noShadow: true, seed: 1.3, legs: STAND.legs, lean: 0, arms: [[0.1, 0.05], [0.12, 0.08]], acc: { hairNat: { col: hair, hi: '#FFFFFF', thin: 0.85 } }, face };
}
function drawLying(cx, cy, ang, t, hair, face) {
  const f = lyingFig(hair, face), J = solve(f);
  ctx.save(); ctx.translate(cx, cy); ctx.rotate(ang); ctx.translate(0, -(GY - 155)); drawFigure(f, J, t); ctx.restore();
}
function strobe(t) { const q = frac(t * 2.4); return (q < 0.1 || (q > 0.2 && q < 0.3)) ? 1 : 0; }
function drawAmbulance(x, y, sc, t, lights) {
  ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc);
  ctx.fillStyle = '#F4F1EA'; ctx.strokeStyle = '#2A2440'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.roundRect(-70, -62, 104, 52, 5); ctx.fill(); ctx.stroke();            // box
  ctx.beginPath(); ctx.moveTo(34, -10); ctx.lineTo(34, -46); ctx.lineTo(54, -46); ctx.lineTo(70, -26); ctx.lineTo(70, -10); ctx.closePath(); ctx.fill(); ctx.stroke(); // cab
  ctx.fillStyle = '#8FD3FF'; ctx.beginPath(); ctx.moveTo(40, -40); ctx.lineTo(52, -40); ctx.lineTo(63, -27); ctx.lineTo(40, -27); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#E23B3B'; ctx.fillRect(-70, -32, 140, 8);
  ctx.fillStyle = '#FFB020'; ctx.fillRect(-70, -24, 140, 5);
  ctx.fillStyle = '#2A2440'; ctx.font = '700 15px Fred'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('RETTUNG 112', -18, -46);
  for (const wx of [-45, 45]) { ctx.fillStyle = '#1A1730'; ctx.beginPath(); ctx.arc(wx, -8, 11, 0, 7); ctx.fill(); ctx.fillStyle = '#8A86A0'; ctx.beginPath(); ctx.arc(wx, -8, 4, 0, 7); ctx.fill(); }
  const on = lights ? strobe(t) : 0;
  ctx.fillStyle = on ? '#6FB8FF' : '#2E4A80'; ctx.fillRect(-60, -70, 16, 8); ctx.fillRect(40, -54, 12, 8);
  if (on) { ctx.globalCompositeOperation = 'lighter'; cloud(-52, -66, 60, 0.8, '80,150,255'); cloud(46, -50, 45, 0.7, '80,150,255'); }
  ctx.restore();
}
function drawStretcher(xc, y) {
  ctx.save(); ctx.strokeStyle = '#C8C4D8'; ctx.lineWidth = 6; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(xc - 175, y); ctx.lineTo(xc + 175, y); ctx.stroke();
  ctx.fillStyle = '#E2584E'; ctx.beginPath(); ctx.roundRect(xc - 150, y - 12, 300, 12, 5); ctx.fill();
  ctx.restore();
}
function medic(x, dir, t, walking, hands, seed) {
  const w = walkPose(t * 9 + seed, walking ? 1 : 0);
  const f = { x, dir, s: 1, col: MEDIC, lit: 0.9, seed, legs: w.legs, lean: w.lean * 0.6, yOff: -(w.bob || 0), arms: [{ to: hands[0], bend: -1 }, { to: hands[1], bend: -1 }], acc: { ccap: true }, face: { smile: 0, worry: 0.6 } };
  drawFigure(f, solve(f), t);
}
function drawEKG(x0, y0, w, h, t) {
  ctx.save(); ctx.fillStyle = '#081210'; ctx.strokeStyle = '#3A4A50'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.roundRect(x0, y0, w, h, 8); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.rect(x0 + 6, y0 + 6, w - 12, h - 12); ctx.clip();
  const per = 0.75, spd = 140;
  ctx.strokeStyle = '#5EF0A0'; ctx.lineWidth = 3; ctx.shadowColor = '#5EF0A0'; ctx.shadowBlur = 10; ctx.beginPath();
  for (let px = 0; px <= w - 12; px += 2) {
    const tt = t - (w - 12 - px) / spd, ph = frac(tt / per);
    let v = 0; if (ph > 0.1 && ph < 0.14) v = -(ph - 0.1) / 0.04 * 0.25; else if (ph >= 0.14 && ph < 0.18) v = -0.25 + (ph - 0.14) / 0.04 * 1.25; else if (ph >= 0.18 && ph < 0.22) v = 1 - (ph - 0.18) / 0.04 * 1.3; else if (ph >= 0.22 && ph < 0.26) v = -0.3 + (ph - 0.22) / 0.04 * 0.3; else if (ph > 0.4 && ph < 0.55) v = 0.18 * Math.sin(Math.PI * (ph - 0.4) / 0.15);
    const yy = y0 + h * 0.6 - v * h * 0.38; px === 0 ? ctx.moveTo(x0 + 6 + px, yy) : ctx.lineTo(x0 + 6 + px, yy);
  }
  ctx.stroke(); ctx.restore();
  ctx.font = '700 22px Fred'; ctx.textAlign = 'right'; ctx.textBaseline = 'top'; ctx.fillStyle = '#5EF0A0'; ctx.fillText('♥ 96', x0 + w - 12, y0 + 10);
}
function drawHospital(t) {
  roomShell(RA, t, '#1E3A44', '#152A32');
  enterRoom(RA);
  // window with daylight-ish blue
  ctx.fillStyle = '#20405A'; ctx.strokeStyle = '#4A6A78'; ctx.lineWidth = 8; ctx.beginPath(); ctx.roundRect(-330, GY - 480, 150, 170, 8); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-255, GY - 480); ctx.lineTo(-255, GY - 310); ctx.stroke();
  // IV stand
  ctx.strokeStyle = '#9AA8B8'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-250, GY); ctx.lineTo(-250, GY - 330); ctx.moveTo(-275, GY - 330); ctx.lineTo(-225, GY - 330); ctx.stroke();
  ctx.fillStyle = 'rgba(200,235,255,0.7)'; ctx.beginPath(); ctx.roundRect(-268, GY - 325, 30, 50, 8); ctx.fill();
  ctx.strokeStyle = 'rgba(200,235,255,0.6)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(-253, GY - 275); ctx.quadraticCurveTo(-240, GY - 160, -150, GY - 140); ctx.stroke();
  // monitor
  ctx.strokeStyle = '#9AA8B8'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(330, GY); ctx.lineTo(330, GY - 250); ctx.stroke();
  drawEKG(235, GY - 400, 190, 130, t);
  // bed
  ctx.fillStyle = '#C8CED8'; ctx.strokeStyle = '#4A5568'; ctx.lineWidth = 4;
  ctx.fillRect(-195, GY - 100, 12, 85); ctx.fillRect(183, GY - 100, 12, 85);
  ctx.beginPath(); ctx.roundRect(205, GY - 200, 14, 185, 6); ctx.fill(); ctx.stroke();
  for (const wx of [-189, 189]) { ctx.fillStyle = '#2A2440'; ctx.beginPath(); ctx.arc(wx, GY - 10, 10, 0, 7); ctx.fill(); }
  ctx.fillStyle = '#E8ECF2'; ctx.beginPath(); ctx.roundRect(-200, GY - 125, 400, 28, 8); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.ellipse(160, GY - 135, 42, 16, -0.25, 0, 7); ctx.fill();
  const hair = '#B9B6C4';
  const br = Math.sin(t * 2.2) * 1.5;
  drawLying(-5, GY - 145 + br * 0.3, Math.PI / 2 - 0.12, t, hair, { worry: 1, open: 0.35, smile: -0.5, bags: true });
  // blanket
  ctx.fillStyle = '#7FA8D8'; ctx.strokeStyle = '#3A5A88'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(-190, GY - 118); ctx.lineTo(-190, GY - 150); ctx.quadraticCurveTo(-40, GY - 168 - br, 95, GY - 168 - br); ctx.lineTo(105, GY - 118); ctx.closePath(); ctx.fill(); ctx.stroke();
  // oxygen tube
  ctx.strokeStyle = 'rgba(210,240,255,0.8)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(170, GY - 176); ctx.quadraticCurveTo(230, GY - 150, 330, GY - 230); ctx.stroke();
  leaveRoom();
  roomBorder(RA, '#8FD3FF', 0.7);
}
function drawMaxRoom(t) {
  if (t >= 79.5) { drawHospital(t); return; }
  const S = maxState(t), d = S.d;
  roomShell(RA, t, hexL('#1B2150', '#3B3424', d), hexL('#141838', '#2A2418', d));
  enterRoom(RA);
  // window
  ctx.save();
  ctx.fillStyle = '#0A1030'; ctx.strokeStyle = hexL('#4A4F80', '#5A5040', d); ctx.lineWidth = 8;
  ctx.beginPath(); ctx.roundRect(70, GY - 500, 170, 190, 8); ctx.fill();
  for (let i = 0; i < 14; i++) { ctx.fillStyle = `rgba(255,255,255,${0.3 + 0.5 * h1(i + 40) * (0.6 + 0.4 * Math.sin(t * 2 + i))})`; ctx.fillRect(78 + h1(i) * 150, GY - 490 + h1(i + 20) * 170, 2.5, 2.5); }
  ctx.beginPath(); ctx.arc(200, GY - 460, 16, 0, 7); ctx.fillStyle = '#F4F0D0'; ctx.fill();
  ctx.stroke(); ctx.beginPath(); ctx.roundRect(70, GY - 500, 170, 190, 8); ctx.moveTo(155, GY - 500); ctx.lineTo(155, GY - 310); ctx.moveTo(70, GY - 405); ctx.lineTo(240, GY - 405); ctx.stroke();
  // fog on window
  ctx.fillStyle = `rgba(190,180,140,${0.55 * d})`; ctx.fillRect(70, GY - 500, 170, 190);
  ctx.restore();
  if (t > 75.5) {
    ctx.save(); ctx.beginPath(); ctx.roundRect(70, GY - 500, 170, 190, 8); ctx.clip();
    const ax = 155 + (1 - ss(t, 75.5, 76.5)) * 260 - ss(t, 79.0, 79.5) * 260;
    drawAmbulance(ax, GY - 318, 0.9, t, true);
    ctx.restore();
  }
  // floor lamp
  ctx.strokeStyle = '#3A3550'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-300, GY); ctx.lineTo(-300, GY - 300); ctx.stroke();
  ctx.fillStyle = '#5A4A3A'; ctx.beginPath(); ctx.moveTo(-335, GY - 300); ctx.lineTo(-265, GY - 300); ctx.lineTo(-280, GY - 345); ctx.lineTo(-320, GY - 345); ctx.closePath(); ctx.fill();
  cloud(-300, GY - 290, 160, 0.16 * (1 - 0.5 * d), '255,190,110');
  // armchair back + seat
  const chC = hexL('#5B3A5E', '#4A3E36', d);
  ctx.fillStyle = chC; ctx.strokeStyle = '#1B1630'; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.roundRect(-215, GY - 250, 48, 210, 18); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-205, GY - 80, 190, 50, 14); ctx.fill(); ctx.stroke();
  ctx.fillRect(-195, GY - 32, 12, 32); ctx.fillRect(-40, GY - 32, 12, 32);
  // side table + ashtray
  ctx.fillStyle = '#3B3150'; ctx.strokeStyle = '#1B1630';
  ctx.beginPath(); ctx.roundRect(-20, GY - 98, 110, 12, 5); ctx.fill(); ctx.stroke();
  ctx.fillRect(30, GY - 88, 10, 88); ctx.fillRect(5, GY - 6, 60, 6);
  // pack on table
  drawPack(72, GY - 113, 0, 0.8);
  // ashtray with butts
  const nb = Math.min(28, Math.floor(2 + S.y * 1.2));
  for (let i = 0; i < nb; i++) { ctx.save(); ctx.translate(18 + h1(i + 200) * 34, GY - 104 - Math.floor(i / 7) * 4 - h1(i + 300) * 3); ctx.rotate((h1(i + 400) - 0.5) * 2.4); ctx.fillStyle = '#EDE7DA'; ctx.fillRect(-7, -2, 11, 4); ctx.fillStyle = '#D79A52'; ctx.fillRect(4, -2, 4, 4); ctx.restore(); }
  ctx.fillStyle = '#6A6A86'; ctx.beginPath(); ctx.ellipse(35, GY - 100, 28, 7, 0, 0, 7); ctx.fill();
  // pack mound
  const np = Math.min(PACKS.length, Math.floor(S.y * 5));
  for (let i = 0; i < np; i++) { const P = PACKS[i]; drawPack(P.x, P.y, P.a); }
  // bin
  ctx.fillStyle = '#2E2A48'; ctx.strokeStyle = '#4A4570'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(220, GY - 70); ctx.lineTo(250, GY - 70); ctx.lineTo(246, GY); ctx.lineTo(224, GY); ctx.closePath(); ctx.fill(); ctx.stroke();

  // ---- Max figure ----
  const lean0 = 0.10 + 0.22 * d + 0.25 * S.cough;
  const shake = S.cough * Math.sin(t * 46) * 3;
  const hair = hexL('#4A3426', '#B9B6C4', Math.pow(d, 0.8));
  const f = {
    x: -110, dir: 1, s: 1, col: RA.col, lit: 1 - 0.78 * d, seed: 1.3,
    legs: [[1.55, 1.55], [1.42, 1.45]], hipY: GY - 82, yOff: shake, lean: lean0, headTilt: -0.15 * d + 0.2 * S.cough,
    arms: [[-0.25, 0.4], [0.3, 0.6]], acc: { hairNat: { col: hair, hi: hexL(hair, '#FFFFFF', 0.5), thin: clamp((d - 0.25) / 0.75) * 0.9 } },
    face: { smile: S.cough > 0.1 ? -0.4 : 0.35 - 0.85 * d, bags: d > 0.3, worry: S.cough > 0.1 ? 1 : d > 0.6 ? 0.5 : 0, surprise: S.cough > 0.2 ? 0.7 : 0, open: S.inhale ? 0.55 : 1 },
  };
  const fallen = t >= 66.75;
  let mouth = [0, 0];
  if (!fallen) {
  ctx.save();
  const fa = ss(t, 66.25, 66.75);
  if (fa > 0) { ctx.translate(-30, GY); ctx.rotate(fa * 1.25); ctx.translate(30, -GY); }
  let J = solve(f);
  mouth = [J.head[0] + 14, J.head[1] + 10];
  const rest = [-8, GY - 112];
  const k = Math.max(S.smoke, S.light);
  const hand = [lerp(rest[0], mouth[0] + 6, k), lerp(rest[1], mouth[1] + 4, k)];
  f.arms = [S.cough > 0.05 ? { to: [lerp(J.hip[0] + 15, mouth[0] - 2, clamp(S.cough * 1.5)), lerp(J.hip[1] - 20, mouth[1] + 4, clamp(S.cough * 1.5))], bend: -1 } : { to: [J.hip[0] + 30, J.hip[1] - 14], bend: -1 },
  { to: hand, bend: -1 }];
  J = solve(f);
  drawFigure(f, J, t);
  // cigarette in front hand
  if (t < 66.25) {
  const H2 = J.arms[1].h;
  const cang = lerp(-0.25, -0.05, k);
  const tip = [H2[0] + Math.cos(cang) * 22, H2[1] + Math.sin(cang) * 22];
  ctx.save(); ctx.lineCap = 'round';
  ctx.strokeStyle = '#F2EEE4'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(H2[0] + 4, H2[1]); ctx.lineTo(tip[0], tip[1]); ctx.stroke();
  ctx.strokeStyle = '#D79A52'; ctx.beginPath(); ctx.moveTo(H2[0] + 2, H2[1]); ctx.lineTo(H2[0] + 7, H2[1] - 1); ctx.stroke();
  if (S.cigLit) {
    const glow = S.inhale ? 1 : 0.45 + 0.15 * Math.sin(t * 9);
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; cloud(tip[0], tip[1], 12 + 14 * glow, 0.8 * glow, '255,110,40'); ctx.restore();
    ctx.fillStyle = `rgb(255,${Math.round(120 + 80 * glow)},60)`; ctx.beginPath(); ctx.arc(tip[0], tip[1], 3.5, 0, 7); ctx.fill();
    // wisps
    for (let i = 0; i < 7; i++) { const ph = frac(t * 0.45 + i / 7); cloud(tip[0] + Math.sin(ph * 7 + i) * 10 * ph, tip[1] - ph * 150, 6 + ph * 22, 0.22 * (1 - ph)); }
  }
  // lighter flame
  if (t > 0.85 && t < 1.55) { const fl = 0.8 + 0.2 * Math.sin(t * 60); ctx.save(); ctx.globalCompositeOperation = 'lighter'; cloud(tip[0] + 2, tip[1] + 2, 26 * fl, 0.9, '255,200,80'); ctx.restore(); ctx.fillStyle = '#C84B4B'; ctx.fillRect(tip[0] - 4, tip[1] + 6, 10, 18); }
  ctx.restore();
  }
  ctx.restore();
  }
  if (fallen) {
    const lift = ss(t, 77.3, 77.8), outK = ss(t, 77.95, 79.3);
    const xc = 20 + outK * 620;
    const sy = lerp(GY - 18, GY - 112, lift);
    const hairL = '#B9B6C4';
    const bounce = t < 67.0 ? Math.sin((t - 66.75) / 0.25 * Math.PI) * 10 : 0;
    // dropped cigarette
    if (t < 75.6) { ctx.fillStyle = '#F2EEE4'; ctx.fillRect(250, GY - 6, 18, 4); cloud(268, GY - 6, 8, 0.8, '255,110,40'); for (let i = 0; i < 4; i++) { const ph = frac(t * 0.45 + i / 4); cloud(268 + Math.sin(ph * 6 + i) * 8, GY - 10 - ph * 120, 5 + ph * 18, 0.2 * (1 - ph)); } }
    if (t >= 75.9) {
      // medics with stretcher
      const inK = ss(t, 75.9, 77.2);
      const sx = lerp(720, 20, inK) + outK * 620;
      const walking = (t < 77.2) || (t > 77.95 && t < 79.3);
      const dir = t < 77.6 ? -1 : 1;
      const hy = lift > 0 ? sy + 2 : GY - 100;
      drawStretcher(sx, lift > 0 ? sy + 8 : GY - 92);
      medic(sx + 195, dir, t, walking, [[sx + 175, hy], [sx + 172, hy + 2]], 0.3);
      if (lift > 0 || t > 77.2) drawLying(xc, sy - bounce, Math.PI / 2, t, hairL, { worry: 1, open: 0.15, smile: -0.5, bags: true });
      medic(sx - 195, dir, t, walking, [[sx - 175, hy], [sx - 172, hy + 2]], 2.1);
      if (t < 77.2) drawLying(20, GY - 18, Math.PI / 2, t, hairL, { worry: 1, open: 0.15, smile: -0.5, bags: true });
    } else drawLying(20, GY - 18 - bounce, Math.PI / 2, t, hairL, { worry: 1, open: 0.15, smile: -0.5, bags: true });
  }
  // exhale puff
  const yy = yearAt(t), p = frac(yy);
  let ex = -1;
  if (t < 4 && t > 1.7) ex = (t - 1.7) / 1.3; else if (t >= 4 && t < 64 && p > 0.42) ex = (p - 0.42) / 0.5; 
  if (!fallen && ex >= 0 && ex <= 1) for (let i = 0; i < 4; i++) { const e = clamp(ex - i * 0.06); cloud(mouth[0] + 10 + 90 * e + i * 8, mouth[1] - 40 * e - i * 6, 10 + 45 * e, 0.38 * (1 - e)); }
  // cough puffs
  if (!fallen && S.cough > 0.2) for (let i = 0; i < 3; i++) { const ph = frac(t * 2.2 + i / 3); cloud(mouth[0] + 14 + 50 * ph, mouth[1] + 4 - 10 * ph, 6 + 20 * ph, 0.3 * (1 - ph) * S.cough); }
  // -3.285 € float
  if (t >= 4 && t < 64) { const fl = clamp((p - 0.45) / 0.5); if (fl > 0 && fl < 1) { ctx.save(); ctx.globalAlpha = Math.sin(Math.PI * fl); glowText('−3.285 €', 40, GY - 140 - 80 * fl, '700 30px Fred', '#FF6B5A', 'rgba(255,80,60,0.8)', 10); ctx.restore(); } }
  // haze
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  const hz = ctx.createLinearGradient(0, RA.y0, 0, RA.y1); hz.addColorStop(0, `rgba(185,175,135,${0.06 + 0.42 * d})`); hz.addColorStop(1, `rgba(185,175,135,${0.02 + 0.12 * d})`);
  ctx.fillStyle = hz; ctx.fillRect(40, RA.y0, 1000, RA.y1 - RA.y0);
  for (let i = 0; i < 6; i++) { const x = 40 + frac(h1(i) + t * 0.012 * (1 + i % 3)) * 1200 - 100; cloud(x, RA.y0 + 60 + 70 * h1(i + 9), 160 + 60 * h1(i + 5), 0.16 * d); }
  if (t > 75.8) { const a = strobe(t) * 0.3 * (1 - ss(t, 79.2, 79.5)); ctx.fillStyle = `rgba(60,130,255,${a})`; ctx.fillRect(40, RA.y0, 1000, RA.y1 - RA.y0); ctx.fillStyle = `rgba(60,130,255,0.08)`; ctx.fillRect(40, RA.y0, 1000, RA.y1 - RA.y0); }
  ctx.restore();
  leaveRoom();
  roomBorder(RA, hexL(RA.col, '#7A7590', d), 0.85);
}

// ---------- TOM ----------
function treeK(y) { return Math.max(0.07, Math.sqrt(depot(y) / D30)); }
function drawTree(t, y, burst) {
  const k = treeK(y), x = 452, potY = GY - 58;
  const h = 30 + 225 * k, R = 24 + 94 * k, top = potY - h;
  // trunk
  ctx.strokeStyle = '#8A5A3A'; ctx.lineCap = 'round'; ctx.lineWidth = 6 + 14 * k;
  ctx.beginPath(); ctx.moveTo(x, potY); ctx.quadraticCurveTo(x - 10 * k, potY - h * 0.5, x, top + R * 0.3); ctx.stroke();
  ctx.lineWidth = 3 + 7 * k;
  for (const [dx, dy] of [[-0.6, 0.55], [0.6, 0.45], [-0.25, 0.25], [0.35, 0.15]]) { ctx.beginPath(); ctx.moveTo(x, top + R * 0.3 + h * 0.18); ctx.lineTo(x + dx * R, top + R * 0.3 - dy * R * 0.7); ctx.stroke(); }
  // canopy
  const sway = Math.sin(t * 1.1) * 3;
  ctx.save(); ctx.shadowColor = 'rgba(94,240,160,0.7)'; ctx.shadowBlur = 26;
  ctx.fillStyle = '#1E6B47'; ctx.strokeStyle = '#5EF0A0'; ctx.lineWidth = 4;
  const blobs = [[0, -0.15, 0.75], [-0.5, 0.15, 0.55], [0.5, 0.12, 0.58], [-0.25, -0.5, 0.5], [0.3, -0.48, 0.52], [0, 0.3, 0.55]];
  ctx.beginPath(); for (const [bx, by, br] of blobs) { ctx.moveTo(x + bx * R + sway + br * R, top + by * R); ctx.arc(x + bx * R + sway, top + by * R, br * R, 0, 7); } ctx.stroke(); ctx.fill();
  ctx.restore();
  // coin leaves
  const nf = 3 + 46 * Math.pow(k, 1.25), n = Math.floor(nf);
  for (let i = 0; i < n + 1; i++) {
    const sc = i < n ? 1 : nf - n; if (sc <= 0.02) continue;
    const rr = R * 0.82 * Math.sqrt((i + 0.5) / (n + 1)), th = i * 2.39996;
    const cx = x + sway + Math.cos(th) * rr, cy = top + Math.sin(th) * rr * 0.85;
    coin(cx, cy, (7 + 5 * k) * sc, Math.cos(t * 2 + i), 1);
  }
  // pot
  ctx.fillStyle = '#C0603A'; ctx.strokeStyle = '#5A2A1A'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(x - 46, potY); ctx.lineTo(x + 46, potY); ctx.lineTo(x + 34, GY); ctx.lineTo(x - 34, GY); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillRect(x - 52, potY - 12, 104, 14); ctx.strokeRect(x - 52, potY - 12, 104, 14);
  // floor coin pile
  const nc = Math.floor(clamp((y - 17) * 7, 0, 90));
  for (let i = 0; i < nc; i++) { const row = Math.floor(Math.sqrt(i * 2)); const cx = x - 180 + h1(i + 900) * 110 + row * 0, cy = GY - 6 - (1 - Math.abs(cx - (x - 125)) / 70) * Math.min(40, nc * 0.5) * h1(i + 700); coin(cx, cy, 9, 0.35 + 0.2 * h1(i)); }
  // burst
  if (burst > 0 && burst < 1) for (let i = 0; i < 26; i++) { const a = -Math.PI * (0.1 + 0.8 * h1(i + 50)), v = 260 + 260 * h1(i + 60); const bx = x + Math.cos(a) * v * burst, by = top + Math.sin(a) * v * burst + 500 * burst * burst; coin(bx, by, 10, Math.cos(burst * 20 + i), 1 - burst * 0.6); }
  return { top, R, x };
}
function drawChart(t, y) {
  const x0 = 40, x1 = 300, y0 = GY - 505, y1 = GY - 305;
  ctx.save();
  ctx.fillStyle = '#0B1426'; ctx.strokeStyle = '#3A6A8A'; ctx.lineWidth = 7; ctx.shadowColor = 'rgba(94,240,160,0.35)'; ctx.shadowBlur = 20;
  ctx.beginPath(); ctx.roundRect(x0, y0, x1 - x0, y1 - y0, 12); ctx.fill(); ctx.stroke(); ctx.shadowBlur = 0;
  const px0 = x0 + 16, px1 = x1 - 54, py0 = y0 + 42, py1 = y1 - 18;
  const X = v => lerp(px0, px1, v / 30), Y = v => lerp(py1, py0, v / 350000);
  ctx.font = '600 18px Fred'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  for (const v of [100000, 200000, 300000]) { ctx.strokeStyle = 'rgba(255,255,255,0.13)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(px0, Y(v)); ctx.lineTo(px1, Y(v)); ctx.stroke(); ctx.fillStyle = 'rgba(220,230,255,0.6)'; ctx.fillText((v / 1000) + 'k', px1 + 8, Y(v)); }
  ctx.setLineDash([7, 6]); ctx.strokeStyle = 'rgba(210,210,230,0.75)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(X(0), Y(0)); ctx.lineTo(X(y), Y(3285 * y)); ctx.stroke(); ctx.setLineDash([]);
  ctx.beginPath(); ctx.moveTo(X(0), Y(0)); for (let v = 0; v <= y + 1e-6; v += 0.25) ctx.lineTo(X(v), Y(depot(v))); ctx.lineTo(X(y), Y(depot(y)));
  ctx.shadowColor = '#5EF0A0'; ctx.shadowBlur = 14; ctx.strokeStyle = '#5EF0A0'; ctx.lineWidth = 5; ctx.stroke(); ctx.shadowBlur = 0;
  ctx.lineTo(X(y), py1); ctx.lineTo(X(0), py1); ctx.closePath(); ctx.fillStyle = 'rgba(94,240,160,0.16)'; ctx.fill();
  ctx.fillStyle = '#5EF0A0'; ctx.beginPath(); ctx.arc(X(y), Y(depot(y)), 7, 0, 7); ctx.fill();
  ctx.font = '700 21px Fred'; ctx.fillStyle = '#5EF0A0'; ctx.textAlign = 'left'; ctx.fillText('ETF-Depot', x0 + 14, y0 + 21);
  ctx.font = '600 17px Fred'; ctx.textAlign = 'right'; ctx.fillStyle = 'rgba(220,220,240,0.85)'; ctx.fillText('- - eingezahlt', x1 - 12, y0 + 21);
  ctx.restore();
}
function drawTomRoom(t) {
  const y = yearAt(t), d = y / 30, p = frac(y);
  roomShell(RB, t, '#122A3A', '#0E1C2C');
  enterRoom(RB);
  // shelf + plant deco
  drawChart(t, y);
  // desk legs
  ctx.fillStyle = '#2A3550'; ctx.fillRect(-100, GY - 100, 10, 100); ctx.fillRect(110, GY - 100, 10, 100);
  // office chair
  ctx.fillStyle = '#2B3B5A'; ctx.strokeStyle = '#111A2E'; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.roundRect(-232, GY - 230, 30, 150, 12); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-225, GY - 86, 130, 18, 8); ctx.fill(); ctx.stroke();
  ctx.fillRect(-165, GY - 70, 8, 52); ctx.fillRect(-205, GY - 22, 88, 8);
  ctx.fillStyle = '#111A2E'; for (const wx of [-200, -122]) { ctx.beginPath(); ctx.arc(wx, GY - 7, 7, 0, 7); ctx.fill(); }

  // tree (burst at reveal)
  const burst = (t - 67.6) / 1.8;
  const TR = drawTree(t, y, burst);

  // Tom figure
  const stand = ss(t, 67.4, 68.0) * (1 - ss(t, 71.0, 71.6));
  const relax = ss(t, 79.5, 80.2);
  const typing = t < 64 ? 1 : t < 71 ? 1 - stand : 1 - relax;
  const hair = hexL('#2B1D16', '#8E8A9C', Math.pow(clamp((d - 0.4) / 0.6), 1.2) * 0.7);
  const sitLegs = [[1.55, 1.55], [1.42, 1.45]];
  const f = {
    x: -150, dir: 1, s: 1, col: RB.col, lit: 1, seed: 0.4,
    legs: sitLegs,
    hipY: GY - 82, lean: lerp(lerp(0.16, -0.05, stand), -0.2, relax), headTilt: lerp(0.05, -0.15, stand),
    acc: { hairNat: { col: hair, hi: hexL(hair, '#FFE0B0', 0.45), thin: 0 }, glasses: y >= 18 },
    face: { smile: 0.45 + 0.35 * d + stand * 0.4 + relax * 0.3, happy: stand > 0.5 ? 1 : 0 },
  };
  if (stand >= 1) f.hipY = GY - 82 - Math.abs(Math.sin((t - 68) * 6)) * 10;
  let J = solve({ ...f, arms: STAND.arms });
  const tp = Math.sin(t * 18) * 3 * typing, tp2 = Math.sin(t * 18 + 2) * 3 * typing;
  const kA = [-72, GY - 112 + tp], kB = [-56, GY - 112 + tp2];
  if (stand > 0) {
    const up = [J.shoulder[0] - 30, J.shoulder[1] - 100], up2 = [J.shoulder[0] + 35, J.shoulder[1] - 98];
    f.arms = [{ to: [lerp(kA[0], up[0], stand), lerp(kA[1], up[1], stand)], bend: 1 }, { to: [lerp(kB[0], up2[0], stand), lerp(kB[1], up2[1], stand)], bend: -1 }];
  } else if (relax > 0) {
    const bh = [J.head[0] - 30, J.head[1] - 6];
    f.arms = [{ to: [lerp(kA[0], bh[0], relax), lerp(kA[1], bh[1], relax)], bend: 1 }, { to: [lerp(kB[0], bh[0] + 8, relax), lerp(kB[1], bh[1] + 4, relax)], bend: 1 }];
  } else f.arms = [{ to: kA, bend: -1 }, { to: kB, bend: -1 }];
  J = solve(f);
  drawFigure(f, J, t);
  if (relax > 0.5) { const gx = J.head[0] + 13, gy = J.head[1] - 5; ctx.fillStyle = '#0A0A14'; ctx.beginPath(); ctx.roundRect(gx - 17, gy - 6, 14, 11, 4); ctx.roundRect(gx + 1, gy - 6, 14, 11, 4); ctx.fill(); ctx.fillRect(gx - 4, gy - 3, 6, 3); }
  // desk top + laptop
  ctx.fillStyle = '#34446A'; ctx.strokeStyle = '#141E36'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.roundRect(-115, GY - 108, 250, 12, 5); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#9AA4C0'; ctx.fillRect(-85, GY - 114, 75, 6);
  ctx.save(); ctx.translate(-10, GY - 112); ctx.rotate(-0.28);
  ctx.fillStyle = '#B8C0D8'; ctx.beginPath(); ctx.roundRect(-4, -78, 8, 78, 3); ctx.fill(); ctx.restore();
  cloud(-40, GY - 150, 70, 0.2, '94,240,160');
  // mug
  ctx.fillStyle = '#E9E4F2'; ctx.fillRect(60, GY - 132, 22, 24); ctx.strokeStyle = '#E9E4F2'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(84, GY - 120, 6, -1.4, 1.4); ctx.stroke();
  // coin flights
  for (const tc of COINS) {
    const k = (t - tc) / 0.8;
    if (k < 0 || k > 1) continue;
    const sx0 = -20, sy0 = GY - 170, tx = TR.x + (h1(tc) - 0.5) * TR.R, ty = TR.top + (h1(tc + 1) - 0.3) * TR.R * 0.5;
    const cx = lerp(sx0, tx, k), cy = lerp(sy0, ty, k) - Math.sin(Math.PI * k) * 120;
    coin(cx, cy, 12, Math.cos(k * 18), 1);
  }
  // +3.285 € float
  for (const tc of COINS) {
    const k = (t - tc - 0.8) / 1.0; if (k < 0 || k > 1) continue;
    ctx.save(); ctx.globalAlpha = Math.sin(Math.PI * k);
    glowText('+3.285 €', TR.x, TR.top - TR.R - 10 - 50 * k, '700 30px Fred', '#9CFFC8', 'rgba(94,240,160,0.9)', 10); ctx.restore();
  }
  leaveRoom();
  roomBorder(RB, RB.col, 0.9);
}

// ---------- counters ----------
function counterPanel(R, name, emoji, val, valCol, sub, sub2, sub2Col, a) {
  if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a;
  ctx.fillStyle = 'rgba(8,6,22,0.66)'; ctx.beginPath(); ctx.roundRect(62, R.y0 + 20, 430, 210, 22); ctx.fill();
  glowText(name + ' ' + emoji, 86, R.y0 + 56, font(700, 40), R.col, rgba(R.col, 0.8), 12, 'left');
  glowText(val, 86, R.y0 + 114, '700 68px Fred', valCol, valCol, 16, 'left');
  ctx.font = '500 25px Fred'; ctx.fillStyle = 'rgba(230,228,245,0.85)'; ctx.textAlign = 'left'; ctx.fillText(sub, 88, R.y0 + 166);
  glowText(sub2, 88, R.y0 + 203, '700 30px Fred', sub2Col, sub2Col, 8, 'left');
  ctx.restore();
}
function drawCounters(t) {
  const y = yearAt(t), a = 1 - ss(t, 63.6, 64.0);
  const lost = 3285 * y, dep = depot(y);
  counterPanel(RA, 'MAX', '🚬', (lost > 0.5 ? '−' : '') + fmt(lost) + ' €', '#FF4D4D', `verraucht · ${fmt(365 * y)} Schachteln`, 'Übrig: 0 € ❌', '#FF8A8A', a);
  counterPanel(RB, 'TOM', '📈', fmt(dep) + ' €', '#5EF0A0', `eingezahlt: ${fmt(lost)} €`, `Zinsen: +${fmt(dep - lost)} € ✅`, '#FFD23F', a);
}
// ---------- captions ----------
const CAPS = [
  [0, 2.7, 'Wer hat mit 55 mehr? 🤔'],
  [2.7, 5.6, 'Beide 25. Beide 9 € am Tag.'],
  [5.8, 9.6, 'Max raucht. Tom legt die 9 € an.'],
  [9.8, 13.6, 'Max: „Ich hör nächstes Jahr auf.“'],
  [14, 18.6, 'Jahr 5: fast gleich viel. 😐'],
  [24, 29, 'Jahr 10: 14.532 € sind schon Zinsen 📈'],
  [29.4, 33.8, 'Max hustet. „Wird schon.“ 😷'],
  [34, 39.5, 'Jahr 15: Toms Baum trägt Früchte 🌳'],
  [44, 49.5, 'Jahr 20: mehr als die Hälfte sind Zinsen 🤯'],
  [50, 53.5, 'Gleiches Geld. Jeden Tag.'],
  [54, 59.5, 'Jahr 25: ~16.000 € Zinsen im Jahr – von allein'],
  [60, 63.8, 'Gleich sind beide 55… ⏳'],
  [75.8, 79.3, '🚨 Max, 55. Notruf 112.'],
  [80.2, 83.5, 'Gleiche 9 € am Tag. Zwei Leben.'],
];
function drawCaption(t) {
  const cy = (RA.y1 + RB.y0) / 2;
  for (const [a, b, txt] of CAPS) {
    if (t < a || t > b) continue;
    const al = ss(t, a, a + 0.25) * (1 - ss(t, b - 0.25, b)), sc = 0.9 + 0.1 * easeOut(clamp((t - a) / 0.3));
    ctx.save(); ctx.globalAlpha = al; ctx.translate(W / 2, cy); ctx.scale(sc, sc);
    const f = fitFont(txt, 600, 46, 960);
    glowText(txt, 0, 0, f, '#FFFFFF', 'rgba(255,255,255,0.35)', 8);
    ctx.restore();
  }
}

// ---------- reveal ----------
function card(R, lines, a, sc) {
  if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a;
  ctx.fillStyle = 'rgba(6,4,18,0.3)'; ctx.beginPath(); ctx.roundRect(40, R.y0, 1000, R.y1 - R.y0, 30); ctx.fill();
  ctx.translate(W / 2, R.y0 + 128); ctx.scale(sc, sc);
  ctx.fillStyle = 'rgba(10,8,28,0.85)'; ctx.strokeStyle = rgba(R.col, 0.9); ctx.lineWidth = 4; ctx.shadowColor = R.col; ctx.shadowBlur = 30;
  ctx.beginPath(); ctx.roundRect(-430, -105, 860, 210, 30); ctx.fill(); ctx.stroke(); ctx.shadowBlur = 0;
  let yy = -100;
  for (const [txt, f, col, h] of lines) { yy += h / 2; glowText(txt, 0, yy, fitFont(txt, f[0], f[1], 800, f[2]), col, col, 14); yy += h / 2; }
  ctx.restore();
}

// ---------- brand signature: the receipt ("DIE RECHNUNG") ----------
function drawReceipt(t) {
  const a0 = 71, a1 = 73.6;
  if (t < a0 - 0.01 || t > a1) return;
  const k = (t - a0) / (a1 - a0);
  const al = ss(t, a0, a0 + 0.15) * (1 - ss(t, a1 - 0.15, a1));
  ctx.save(); ctx.globalAlpha = al;
  ctx.fillStyle = 'rgba(4,3,14,0.72)'; ctx.fillRect(0, 300, W, 1360);
  const cx = W / 2, slotY = 560, PW = 640, PH = 660;
  const vis = PH * easeOut(clamp(k / 0.72));
  // paper
  ctx.save(); ctx.beginPath(); ctx.rect(0, slotY, W, vis + 14); ctx.clip();
  const top = slotY + (k > 0.72 ? 0 : Math.sin(t * 60) * 1.2);
  ctx.save(); ctx.shadowColor = 'rgba(255,230,160,0.45)'; ctx.shadowBlur = 40;
  ctx.fillStyle = '#FBF6EA'; ctx.beginPath(); ctx.moveTo(cx - PW / 2, top); ctx.lineTo(cx + PW / 2, top); ctx.lineTo(cx + PW / 2, top + PH);
  for (let i = 0; i <= 20; i++) ctx.lineTo(cx + PW / 2 - i * PW / 20, top + PH + (i % 2 ? 0 : 12));
  ctx.closePath(); ctx.fill(); ctx.restore();
  const ink = '#221E36', L0 = cx - PW / 2 + 40, R0 = cx + PW / 2 - 40;
  let y = top + 62;
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'center'; ctx.fillStyle = ink; ctx.font = '400 50px Neon'; ctx.fillText('Die Lebensrechnung', cx, y); y += 52;
  ctx.font = '700 24px "DejaVu Sans Mono", monospace'; ctx.fillText('*** 30 JAHRE · 9 € AM TAG ***', cx, y); y += 40;
  const dash = () => { ctx.textAlign = 'center'; ctx.font = '700 24px "DejaVu Sans Mono", monospace'; ctx.fillStyle = 'rgba(34,30,54,0.6)'; ctx.fillText('- - - - - - - - - - - - - - - - - - -', cx, y); y += 40; };
  const row = (l, r, col = ink, px = 30, wt = 700) => { ctx.fillStyle = col; ctx.font = `${wt} ${px}px "DejaVu Sans Mono", monospace, ${EMO}`; ctx.textAlign = 'left'; ctx.fillText(l, L0, y); ctx.textAlign = 'right'; ctx.fillText(r, R0, y); y += px + 18; };
  dash();
  row('9 € × 365 Tage × 30 Jahre', '', ink, 26, 600);
  row('Beide bezahlt:', '98.550 €', ink, 30);
  dash();
  row('MAX 🚬', '0 €', '#C8322E', 34);
  row('TOM 📈', '333.967 €', '#138A4E', 34);
  ctx.fillStyle = ink; ctx.font = '700 24px "DejaVu Sans Mono", monospace'; ctx.textAlign = 'center'; ctx.fillText('= = = = = = = = = = = = = = = = = = =', cx, y); y += 52;
  // total (pops in after printing)
  const pk = ss(t, a0 + (a1 - a0) * 0.72, a0 + (a1 - a0) * 0.8);
  ctx.save(); ctx.translate(cx, y); ctx.scale(0.8 + 0.2 * pk, 0.8 + 0.2 * pk);
  ctx.fillStyle = ink; ctx.font = '800 32px "DejaVu Sans Mono", monospace'; ctx.textAlign = 'center'; ctx.fillText('UNTERSCHIED', 0, -8);
  ctx.font = '700 66px Fred'; ctx.fillStyle = '#138A4E'; ctx.fillText('333.967 €', 0, 52);
  ctx.restore();
  ctx.restore();
  // printer
  ctx.fillStyle = '#1C1932'; ctx.strokeStyle = '#FFD23F'; ctx.lineWidth = 4; ctx.shadowColor = '#FFD23F'; ctx.shadowBlur = 26;
  ctx.beginPath(); ctx.roundRect(cx - PW / 2 - 50, slotY - 70, PW + 100, 82, 22); ctx.fill(); ctx.stroke(); ctx.shadowBlur = 0;
  ctx.fillStyle = '#05040C'; ctx.fillRect(cx - PW / 2 - 6, slotY - 6, PW + 12, 10);
  ctx.fillStyle = k < 0.72 ? (frac(t * 6) < 0.5 ? '#5EF0A0' : '#1E6B47') : '#5EF0A0'; ctx.beginPath(); ctx.arc(cx + PW / 2 + 15, slotY - 30, 8, 0, 7); ctx.fill();
  ctx.font = '700 26px Fred'; ctx.fillStyle = '#FFD23F'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText('🧾 Die Lebensrechnung', cx - PW / 2 - 24, slotY - 30);
  ctx.restore();
}
function drawReveal(t) {
  if (t < 63.9) return;
  // dim rooms slightly outside their card
  const aM = ss(t, 64, 64.35) * (1 - ss(t, 70.8, 71.2)), sM = 0.8 + 0.2 * easeOut(clamp((t - 64) / 0.35));
  card(RA, [['MAX nach 30 Jahren: verloren', [600, 34], '#FFD8C8', 50], ['−' + fmt(98550) + ' €', [700, 88], '#FF4D4D', 96], ['weg. In Rauch aufgelöst 💨', [600, 40], '#FFFFFF', 54]], aM * (t < 64.6 ? 1 : 0.92), sM);
  const aT = ss(t, 67.5, 67.85) * (1 - ss(t, 70.8, 71.2)), sT = 0.8 + 0.2 * easeOut(clamp((t - 67.5) / 0.35));
  card(RB, [['TOM nach 30 Jahren: im Depot', [600, 34], '#D8FFE8', 50], [fmt(D30) + ' €', [700, 88], '#5EF0A0', 96], ['98.550 € eingezahlt + 235.417 € Zinsen', [600, 36], '#FFFFFF', 54]], aT, sT);
  // center panels
  const panels = [
    [73.6, 75.6, [['Und das Geld war', [600, 52], '#FFFFFF', 70], ['nicht mal das Teuerste.', [700, 56], '#FF8A8A', 86]]],
    [83.6, 86.1, [['Was gibst du jeden Tag aus,', [700, 58], '#FFFFFF', 80], ['ohne nachzudenken? 👇', [700, 62], '#FFD23F', 84]]],
  ];
  for (const [a, b, lines] of panels) {
    if (t < a - 0.01 || t > b) continue;
    const al = ss(t, a, a + 0.25) * (b > 86 ? 1 : 1 - ss(t, b - 0.2, b)), sc = 0.85 + 0.15 * easeOut(clamp((t - a) / 0.3));
    ctx.save(); ctx.globalAlpha = al;
    ctx.fillStyle = 'rgba(4,3,14,0.55)'; ctx.fillRect(0, 300, W, 1360);
    ctx.translate(W / 2, (RA.y1 + RB.y0) / 2); ctx.scale(sc, sc);
    ctx.fillStyle = 'rgba(12,10,32,0.92)'; ctx.strokeStyle = '#FFD23F'; ctx.lineWidth = 4; ctx.shadowColor = '#FFD23F'; ctx.shadowBlur = 34;
    ctx.beginPath(); ctx.roundRect(-460, -130, 920, 260, 32); ctx.fill(); ctx.stroke(); ctx.shadowBlur = 0;
    const tot = lines.reduce((s, l) => s + l[3], 0); let yy = -tot / 2;
    for (const [txt, f, col, h] of lines) { yy += h / 2; glowText(txt, 0, yy, fitFont(txt, f[0], f[1], 860, f[2]), col, col, 14); yy += h / 2; }
    ctx.restore();
  }
}


function endLabel(R, title, line, col, a) {
  if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a;
  ctx.fillStyle = 'rgba(8,6,22,0.7)'; ctx.beginPath(); ctx.roundRect(62, R.y0 + 20, 560, 128, 22); ctx.fill();
  glowText(title, 86, R.y0 + 60, font(700, 46), col, col, 14, 'left');
  glowText(line, 86, R.y0 + 112, font(600, 32), '#FFFFFF', 'rgba(255,255,255,0.4)', 6, 'left');
  ctx.restore();
}
function drawEnding(t) {
  if (t < 75.6) return;
  const a = ss(t, 79.8, 80.2);
  endLabel(RA, 'Max, 55 🏥', 'Krankenhaus statt Rente.', '#FF8A8A', a);
  endLabel(RB, 'Tom, 55 😎', '333.967 € und Zeit zum Leben.', '#5EF0A0', ss(t, 80.4, 80.8));
  // flash into hospital
  const fl = t > 79.2 && t < 80.0 ? (t < 79.5 ? ss(t, 79.2, 79.5) : 1 - ss(t, 79.5, 80.0)) : 0;
  if (fl > 0) { ctx.fillStyle = `rgba(255,255,255,${fl})`; ctx.beginPath(); ctx.roundRect(40, RA.y0, 1000, RA.y1 - RA.y0, 30); ctx.fill(); }
}

function drawFoot(t) {
  ctx.font = '400 21px Fred'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = 'rgba(200,198,225,0.55)';
  ctx.fillText('Annahmen: 9 €/Tag, ETF 7 % p.a. (hist. Ø), ohne Steuern & Inflation · keine Anlageberatung', W / 2, 1648);
}


// ---------- time warp: real time (58 s) -> story time (86 s layout) ----------
const WARP = [[0, 0], [3, 4], [39, 64], [42.0, 67.5], [44.2, 71], [47.4, 73.6], [49.2, 75.6], [52.6, 79.5], [55.6, 83.6], [58, 86]];
function storyT(t) { for (let i = 1; i < WARP.length; i++) { const [a0, b0] = WARP[i - 1], [a1, b1] = WARP[i]; if (t <= a1 || i === WARP.length - 1) return b0 + (t - a0) * (b1 - b0) / (a1 - a0); } }
function draw(t) {
  t = storyT(t);
  screenTransform(); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  drawBG(t);
  drawHeader(t);
  drawMaxRoom(t);
  drawTomRoom(t);
  screenTransform();
  drawCounters(t);
  drawCaption(t);
  drawEnding(t);
  drawReveal(t);
  drawReceipt(t);
  drawFoot(t);
  // vignette
  const g = ctx.createRadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1250); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.45)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}
window.draw = draw; window.STEPLOG = STEPLOG;
