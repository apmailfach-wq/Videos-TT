// "300 € auf der Straße" – qualderwahl. 48 s, 1080x1920
const EMO = '"Noto Color Emoji"';
const font = (w, px, fam = 'Fred') => `${w} ${px}px ${fam}, ${EMO}`;
const h1 = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const frac = v => v - Math.floor(v);
const easeOutBack = k => { k = clamp(k); return 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2); };
const STEPLOG = [];
const RA = { y0: 330, y1: 930 }, RB = { y0: 1020, y1: 1620 };
const DEV = '#FF3B4E', ANG = '#6FB8FF', LEONC = '#FFD23F', MANC = '#B98CFF', COPC = '#4DA3FF';

// ---------- helpers ----------
function glowText(txt, x, y, f, fill, glow, blur = 18, align = 'center') {
  ctx.font = f; ctx.textAlign = align; ctx.textBaseline = 'middle';
  ctx.save(); ctx.shadowColor = glow; ctx.shadowBlur = blur; ctx.fillStyle = fill; ctx.fillText(txt, x, y); ctx.restore();
  ctx.fillStyle = fill; ctx.fillText(txt, x, y);
}
function fitFont(txt, w, px, maxW, fam) { ctx.font = font(w, px, fam); while (ctx.measureText(txt).width > maxW && px > 18) { px -= 2; ctx.font = font(w, px, fam); } return font(w, px, fam); }
function cloud(x, y, r, a, c = '200,195,175') {
  const g = ctx.createRadialGradient(x, y, 1, x, y, r); g.addColorStop(0, `rgba(${c},${a})`); g.addColorStop(1, `rgba(${c},0)`);
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
}
function wrap(txt, maxW) {
  const out = [];
  for (const para of txt.split('\n')) {
    let cur = '';
    for (const w of para.split(' ')) { const tr = cur ? cur + ' ' + w : w; if (ctx.measureText(tr).width > maxW && cur) { out.push(cur); cur = w; } else cur = tr; }
    out.push(cur);
  }
  return out;
}
function popA(t, t0, t1) { return { a: ss(t, t0, t0 + 0.12) * (1 - ss(t, t1 - 0.15, t1)), pop: t < t0 + 0.3 ? 0.6 + 0.4 * easeOutBack((t - t0) / 0.3) : 1 }; }
// speech bubble, screen coords. x=center, y=top
function bubble(t, t0, t1, x, y, txt, o = {}) {
  if (t < t0 || t > t1) return;
  const { a, pop } = popA(t, t0, t1); if (a <= 0.01) return;
  const px = o.px || 42; ctx.font = font(600, px);
  const lines = wrap(txt, o.maxW || 760);
  const lh = px * 1.22, w = Math.max(...lines.map(l => ctx.measureText(l).width)) + px * 1.3, h = lines.length * lh + px * 0.75;
  const bx = clamp(x - w / 2, o.minX ?? 55, 945 - w), col = o.col || '#FFFFFF';
  screenTransform(); ctx.save(); ctx.globalAlpha = a;
  ctx.translate(bx + w / 2, y + h / 2); ctx.scale(pop, pop); ctx.translate(-(bx + w / 2), -(y + h / 2));
  ctx.fillStyle = '#FFFDF6'; ctx.strokeStyle = col; ctx.lineWidth = 5; ctx.lineJoin = 'round';
  let tailP = null;
  if (o.tail) {
    const [tx, ty] = o.tail, cx = clamp(tx, bx + 50, bx + w - 50), by = ty > y + h / 2 ? y + h - 3 : y + 3;
    tailP = () => { ctx.beginPath(); ctx.moveTo(cx - 20, by); ctx.lineTo(tx, ty); ctx.lineTo(cx + 20, by); ctx.closePath(); };
    tailP(); ctx.fill(); ctx.stroke();
  }
  ctx.shadowColor = col; ctx.shadowBlur = 26;
  ctx.beginPath(); ctx.roundRect(bx, y, w, h, 28); ctx.fill(); ctx.shadowBlur = 0; ctx.stroke();
  if (tailP) { tailP(); ctx.fill(); }
  ctx.fillStyle = '#1A1530'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  lines.forEach((l, i) => ctx.fillText(l, bx + w / 2, y + px * 0.38 + lh * (i + 0.5)));
  ctx.restore();
}
function pill(txt, x, y, px, bg, fg, a = 1, sc = 1, w2) {
  if (a <= 0.01) return; screenTransform();
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.scale(sc, sc);
  ctx.font = font(700, px); const w = ctx.measureText(txt).width + px * 1.1, h = px * 1.6;
  ctx.shadowColor = bg; ctx.shadowBlur = 30; ctx.fillStyle = bg; ctx.beginPath(); ctx.roundRect(-w / 2, -h / 2, w, h, h / 2); ctx.fill();
  ctx.shadowBlur = 0; ctx.fillStyle = fg; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(txt, 0, 2);
  ctx.restore();
}
function star(x, y, r) {
  if (r <= 0.3) return; ctx.save(); ctx.fillStyle = '#FFF4C0'; ctx.shadowColor = '#FFD23F'; ctx.shadowBlur = 10; ctx.beginPath();
  for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, rr = i % 2 ? r * 0.3 : r; ctx.lineTo(x + Math.sin(a) * rr, y - Math.cos(a) * rr); }
  ctx.closePath(); ctx.fill(); ctx.restore();
}
function flash(t, t0, amt = 0.8, col = '255,255,255') { if (t < t0 || t > t0 + 0.45) return; screenTransform(); ctx.fillStyle = `rgba(${col},${amt * Math.exp(-(t - t0) * 9)})`; ctx.fillRect(0, 0, W, H); }

// ---------- view ----------
const V = (sx, sy, wx, z) => ({ sx, sy, wx, z });
function setV(v) { ctx.setTransform(v.z, 0, 0, v.z, v.sx - v.wx * v.z, v.sy - GY * v.z); }
function toS(v, x, y) { return [v.sx + (x - v.wx) * v.z, v.sy + (y - GY) * v.z]; }
function clipRect(R, dy = 0) { screenTransform(); ctx.save(); ctx.beginPath(); ctx.roundRect(40, R.y0 + dy, 1000, R.y1 - R.y0, 30); ctx.clip(); }
function panelBorder(R, dy, col) { screenTransform(); ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = 6; ctx.shadowColor = col; ctx.shadowBlur = 26; ctx.beginPath(); ctx.roundRect(40, R.y0 + dy, 1000, R.y1 - R.y0, 30); ctx.stroke(); ctx.restore(); }

// ---------- environment ----------
function sky(y0, y1, mood) {
  screenTransform(); const g = ctx.createLinearGradient(0, y0, 0, y1);
  if (mood === 'night') { g.addColorStop(0, '#04051A'); g.addColorStop(1, '#151339'); } else { g.addColorStop(0, '#170C33'); g.addColorStop(1, '#3E1B4E'); }
  ctx.fillStyle = g; ctx.fillRect(0, y0, W, y1 - y0);
}
function street(t, mood, o = {}) {
  for (let i = 0; i < 10; i++) {
    const bx = -1300 + i * 270 + h1(i) * 40, bw = 210 + h1(i + 5) * 60, bh = 360 + h1(i + 9) * 430;
    ctx.fillStyle = mood === 'night' ? '#0D0D28' : '#1B1236'; ctx.fillRect(bx, GY - 60 - bh, bw, bh);
    ctx.strokeStyle = mood === 'night' ? 'rgba(90,110,255,0.25)' : 'rgba(255,120,200,0.22)'; ctx.lineWidth = 3; ctx.strokeRect(bx, GY - 60 - bh, bw, bh);
    const rows = Math.floor((bh - 40) / 70);
    for (let r = 0; r < rows; r++) for (let c = 0; c < 3; c++) {
      if (h1(i * 31 + r * 7 + c) < 0.5) continue;
      ctx.fillStyle = h1(i + r + c * 3) > 0.5 ? 'rgba(255,205,120,0.5)' : 'rgba(140,180,255,0.4)';
      ctx.fillRect(bx + 22 + c * (bw - 44) / 3, GY - 60 - bh + 30 + r * 70, 30, 38);
    }
  }
  ctx.fillStyle = '#221E3E'; ctx.fillRect(-1600, GY - 60, 3200, 100);
  ctx.fillStyle = '#0C0B1B'; ctx.fillRect(-1600, GY + 40, 3200, 900);
  ctx.save(); ctx.strokeStyle = mood === 'night' ? '#6F7BFF' : '#FF7AC8'; ctx.lineWidth = 4; ctx.shadowColor = ctx.strokeStyle; ctx.shadowBlur = 16;
  ctx.beginPath(); ctx.moveTo(-1600, GY + 40); ctx.lineTo(1600, GY + 40); ctx.stroke(); ctx.restore();
  ctx.fillStyle = 'rgba(255,255,255,0.18)'; for (let x = -1600; x < 1600; x += 160) ctx.fillRect(x, GY + 170, 80, 10);
  if (o.lamp != null) lamp(o.lamp);
  if (o.cctv) cctv(o.cctv[0], o.cctv[1], t, o.recHi || 0);
}
function lamp(x) {
  ctx.fillStyle = '#2C2A48'; ctx.fillRect(x - 6, GY - 560, 12, 560); ctx.fillRect(x - 6, GY - 560, 70, 10);
  ctx.save(); ctx.fillStyle = '#FFE7A8'; ctx.shadowColor = '#FFD27A'; ctx.shadowBlur = 30; ctx.beginPath(); ctx.ellipse(x + 58, GY - 545, 22, 9, 0, 0, 7); ctx.fill(); ctx.restore();
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const g = ctx.createLinearGradient(0, GY - 540, 0, GY + 20); g.addColorStop(0, 'rgba(255,210,120,0.22)'); g.addColorStop(1, 'rgba(255,210,120,0.04)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x + 40, GY - 540); ctx.lineTo(x + 76, GY - 540); ctx.lineTo(x + 260, GY + 30); ctx.lineTo(x - 140, GY + 30); ctx.closePath(); ctx.fill(); ctx.restore();
}
function cctv(x, y, t, hi) {
  ctx.save(); ctx.fillStyle = '#3A3E5C'; ctx.fillRect(x, y - 6, 70, 10);
  ctx.translate(x, y + 8); ctx.rotate(0.35); ctx.fillStyle = '#C9CCE0'; ctx.strokeStyle = '#2A2C40'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.roundRect(-70, -18, 80, 34, 6); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#111'; ctx.beginPath(); ctx.arc(-72, 0, 11, 0, 7); ctx.fill();
  const on = frac(t * 1.5) < 0.5;
  ctx.fillStyle = on ? '#FF2E3E' : '#5A1018'; ctx.shadowColor = '#FF2E3E'; ctx.shadowBlur = on ? 16 : 0; ctx.beginPath(); ctx.arc(-6, -8, 5, 0, 7); ctx.fill();
  ctx.restore();
  if (hi > 0.01) {
    ctx.save(); ctx.globalAlpha = hi; const p = frac(t * 1.6);
    ctx.strokeStyle = '#FF2E3E'; ctx.lineWidth = 6; ctx.shadowColor = '#FF2E3E'; ctx.shadowBlur = 20;
    ctx.beginPath(); ctx.arc(x - 25, y + 12, 60 + p * 40, 0, 7); ctx.globalAlpha = hi * (1 - p); ctx.stroke(); ctx.globalAlpha = hi;
    ctx.font = '800 44px Fred'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#FF4A5A'; ctx.fillText('● REC', x - 25, y - 70);
    ctx.restore();
  }
}
function bin(x, t, hit) {
  const dt = t - hit, wob = dt > 0 ? Math.exp(-dt * 6) * Math.sin(dt * 30) * 0.12 : 0;
  ctx.save(); ctx.translate(x, GY); ctx.rotate(wob); ctx.fillStyle = '#2C3A4A'; ctx.strokeStyle = '#7A9AB0'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.moveTo(-50, -130); ctx.lineTo(50, -130); ctx.lineTo(40, 0); ctx.lineTo(-40, 0); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.lineWidth = 3; for (const xx of [-22, 0, 22]) { ctx.beginPath(); ctx.moveTo(xx * 1.1, -116); ctx.lineTo(xx, -12); ctx.stroke(); }
  ctx.lineWidth = 5; ctx.fillStyle = '#3A4E62'; ctx.beginPath(); ctx.roundRect(-58, -142, 116, 14, 6); ctx.fill(); ctx.stroke(); ctx.restore();
}
function policeCar(x, t, sc = 1) {
  ctx.save(); ctx.translate(x, GY + 30); ctx.scale(sc, sc);
  ctx.fillStyle = '#E8ECF5'; ctx.strokeStyle = '#0B1230'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.moveTo(-150, -150); ctx.lineTo(-100, -235); ctx.lineTo(120, -235); ctx.lineTo(180, -150); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-270, -150, 540, 110, 22); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#22305A'; ctx.beginPath(); ctx.moveTo(-130, -152); ctx.lineTo(-92, -222); ctx.lineTo(0, -222); ctx.lineTo(0, -152); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.moveTo(14, -152); ctx.lineTo(14, -222); ctx.lineTo(112, -222); ctx.lineTo(160, -152); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#1F6FE0'; ctx.fillRect(-268, -112, 536, 30);
  ctx.font = '800 32px Fred'; ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('POLIZEI', 0, -96);
  for (const wx of [-165, 165]) { ctx.fillStyle = '#0A0A14'; ctx.beginPath(); ctx.arc(wx, -40, 44, 0, 7); ctx.fill(); ctx.fillStyle = '#7A7F95'; ctx.beginPath(); ctx.arc(wx, -40, 18, 0, 7); ctx.fill(); }
  const p = Math.floor(t * 6) % 2;
  ctx.fillStyle = p ? '#FF2E4A' : '#4A1520'; ctx.fillRect(-60, -254, 56, 20); ctx.fillStyle = p ? '#1A2A60' : '#2E7BFF'; ctx.fillRect(4, -254, 56, 20);
  ctx.globalCompositeOperation = 'lighter'; const gx = p ? -32 : 32, gc = p ? '255,46,74' : '46,123,255';
  const g = ctx.createRadialGradient(gx, -244, 5, gx, -244, 360); g.addColorStop(0, `rgba(${gc},0.6)`); g.addColorStop(1, `rgba(${gc},0)`);
  ctx.fillStyle = g; ctx.fillRect(gx - 360, -604, 720, 720);
  ctx.restore();
}
function strobeWash(t, a, x0, y0, w, h) {
  screenTransform(); const p = Math.floor(t * 6) % 2; ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const cx = p ? x0 + w * 0.2 : x0 + w * 0.8, g = ctx.createRadialGradient(cx, y0 + h * 0.4, 10, cx, y0 + h * 0.4, w * 0.8);
  const c = p ? '255,40,70' : '40,110,255'; g.addColorStop(0, `rgba(${c},${a})`); g.addColorStop(1, `rgba(${c},0)`);
  ctx.fillStyle = g; ctx.fillRect(x0, y0, w, h); ctx.restore();
}

// ---------- characters ----------
const leon = o => ({ x: 0, dir: 1, s: 1, col: LEONC, lit: 1, seed: 0.3, legs: STAND.legs, arms: STAND.arms, lean: 0, acc: { hairNat: { col: '#5A3A22', hi: '#E0A060', thin: 0 } }, face: { smile: 0.3 }, ...o });
const man = o => ({ x: 0, dir: -1, s: 1, col: MANC, lit: 1, seed: 1.7, legs: STAND.legs, arms: STAND.arms, lean: 0, acc: { tie: true, glasses: true, hairNat: { col: '#C9C5D8', hi: '#FFFFFF', thin: 0.5 } }, face: { smile: 0.35 }, ...o });
const cop = o => ({ x: 0, dir: 1, s: 1, col: COPC, lit: 1, seed: 2.9, legs: STAND.legs, arms: STAND.arms, lean: 0, acc: {}, face: { smile: 0 }, cop: 1, ...o });
function drawF(f, t, armsF) { if (armsF) f.arms = armsF(solve({ ...f, arms: STAND.arms })); const J = solve(f); drawFigure(f, J, t); if (f.cop) copCap(J, f); return J; }
function copCap(J, f) {
  const s = f.s, dir = f.dir, [hx, hy] = J.head, r = L.hr * s;
  ctx.save(); ctx.fillStyle = '#1B2A5C'; ctx.strokeStyle = '#0A1030'; ctx.lineWidth = 3 * s;
  ctx.beginPath(); ctx.moveTo(hx - dir * r * 1.05, hy - r * 0.45); ctx.lineTo(hx - dir * r * 1.0, hy - r * 1.2); ctx.quadraticCurveTo(hx + dir * r * 0.1, hy - r * 1.65, hx + dir * r * 1.05, hy - r * 1.15); ctx.lineTo(hx + dir * r * 0.95, hy - r * 0.45); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#0A1030'; ctx.beginPath(); ctx.ellipse(hx + dir * r * 1.0, hy - r * 0.47, r * 0.55, r * 0.14, 0, 0, 7); ctx.fill();
  ctx.fillStyle = '#FFD23F'; ctx.beginPath(); ctx.arc(hx + dir * r * 0.35, hy - r * 0.95, 5 * s, 0, 7); ctx.fill(); ctx.restore();
}
function eyeX(J, f) { const s = f.s * (f.hs || 1), dir = f.dir, [hx, hy] = J.head, fx = hx + dir * 9 * s; return { e: [fx - 9 * s + dir * 2 * s, fx + 9 * s + dir * 2 * s].sort((a, b) => a - b), ey: hy - (f.headTilt || 0) * 8 * s - 4 * s, s }; }
function horns(J, f) {
  const s = f.s * (f.hs || 1), [hx, hy] = J.head, r = L.hr * s;
  ctx.save(); ctx.fillStyle = '#FF2238'; ctx.strokeStyle = '#5A0010'; ctx.lineWidth = 2 * s; ctx.shadowColor = '#FF3B4E'; ctx.shadowBlur = 14;
  for (const sg of [-1, 1]) { const bx = hx + sg * r * 0.55, by = hy - r * 0.78; ctx.beginPath(); ctx.moveTo(bx - sg * 8 * s, by + 3 * s); ctx.quadraticCurveTo(bx + sg * 4 * s, by - 10 * s, bx + sg * 15 * s, by - 28 * s); ctx.quadraticCurveTo(bx + sg * 5 * s, by - 10 * s, bx + sg * 10 * s, by + 5 * s); ctx.closePath(); ctx.fill(); ctx.stroke(); }
  ctx.restore();
}
function evilBrows(J, f) { const { e, ey, s } = eyeX(J, f); ctx.save(); ctx.strokeStyle = '#3A0010'; ctx.lineWidth = 3.2 * s; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(e[0] - 7 * s, ey - 14 * s); ctx.lineTo(e[0] + 5 * s, ey - 8 * s); ctx.moveTo(e[1] - 5 * s, ey - 8 * s); ctx.lineTo(e[1] + 7 * s, ey - 14 * s); ctx.stroke(); ctx.restore(); }
function wink(J, f) { const { e, ey, s } = eyeX(J, f); const x = f.dir > 0 ? e[1] : e[0]; ctx.save(); ctx.fillStyle = f.fill; ctx.beginPath(); ctx.arc(x, ey, 7.5 * s, 0, 7); ctx.fill(); ctx.strokeStyle = '#2A0010'; ctx.lineWidth = 3 * s; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x - 6 * s, ey); ctx.quadraticCurveTo(x, ey + 5 * s, x + 6 * s, ey); ctx.stroke(); ctx.restore(); }
function halo(J, f, t) { const s = f.s * (f.hs || 1), [hx, hy] = J.head, r = L.hr * s; ctx.save(); ctx.strokeStyle = '#FFE27A'; ctx.lineWidth = 5 * s; ctx.shadowColor = '#FFD23F'; ctx.shadowBlur = 20; ctx.beginPath(); ctx.ellipse(hx, hy - r * 1.45 + Math.sin(t * 4) * 2 * s, r * 0.8, r * 0.24, 0, 0, 7); ctx.stroke(); ctx.restore(); }
function wings(J, s, t) {
  const fl = Math.sin(t * 7) * 0.15; ctx.save(); ctx.fillStyle = 'rgba(235,245,255,0.95)'; ctx.strokeStyle = ANG; ctx.lineWidth = 3 * s; ctx.shadowColor = ANG; ctx.shadowBlur = 18;
  const [x, y] = J.shoulder; for (const sg of [-1, 1]) { ctx.save(); ctx.translate(x + sg * 6 * s, y + 14 * s); ctx.rotate(sg * (0.95 + fl)); ctx.beginPath(); ctx.ellipse(0, -40 * s, 17 * s, 44 * s, 0, 0, 7); ctx.fill(); ctx.stroke(); ctx.restore(); }
  ctx.restore();
}
function tail(J, s, dir, t) {
  const [x, y] = J.hip, w = Math.sin(t * 4) * 10 * s, ex = x - dir * 72 * s, ey = y - 32 * s + w;
  ctx.save(); ctx.strokeStyle = DEV; ctx.lineWidth = 5 * s; ctx.lineCap = 'round'; ctx.shadowColor = DEV; ctx.shadowBlur = 12;
  ctx.beginPath(); ctx.moveTo(x, y); ctx.bezierCurveTo(x - dir * 40 * s, y + 42 * s, x - dir * 72 * s, y + 12 * s, ex, ey); ctx.stroke();
  ctx.fillStyle = DEV; ctx.beginPath(); ctx.moveTo(ex, ey - 13 * s); ctx.lineTo(ex - dir * 12 * s, ey + 6 * s); ctx.lineTo(ex + dir * 10 * s, ey + 6 * s); ctx.closePath(); ctx.fill(); ctx.restore();
}
// floating spirit; (x,y) = hip position in world
function spirit(kind, x, y, s, t, o = {}) {
  const dev = kind === 'd', dir = o.dir ?? 1;
  const bob = Math.sin(t * 3 + (dev ? 0 : 1.7)) * 8 * s;
  const f = {
    x, dir, s, col: dev ? DEV : ANG, lit: 1, seed: dev ? 1.1 : 2.3, hipY: y + bob + (o.yOff || 0), gy: y + 9000, hs: 1.18,
    legs: o.legs || [[0.35, 0.75], [0.05, 0.6]], lean: o.lean || 0, headTilt: o.tilt || 0, alpha: o.a ?? 1,
    fill: dev ? '#FF6D7A' : '#F4FAFF', line: dev ? '#7A0018' : '#2F7FD8',
    face: o.face || (dev ? { smile: 0.95 } : { smile: 0.7 }),
    drawBack: J => { if (dev) tail(J, s, dir, t); else wings(J, s, t); },
  };
  f.arms = o.arms ? (typeof o.arms === 'function' ? o.arms(solve({ ...f, arms: STAND.arms })) : o.arms) : (dev ? [[-0.5, 1.2], [0.6, 1.6]] : [[-0.3, 0.4], [0.3, 0.4]]);
  const J = solve(f);
  drawFigure(f, J, t);
  ctx.save(); ctx.globalAlpha = f.alpha;
  if (dev) { horns(J, f); evilBrows(J, f); } else halo(J, f, t);
  if (o.wink) wink(J, f);
  ctx.restore();
  return J;
}
const devTalk = t => J => [[-0.6, 1.4], [2.0 + Math.sin(t * 9) * 0.25, 0.4]];
const angTalk = t => J => [[-0.4, 0.5], [1.5 + Math.sin(t * 6) * 0.15, 1.2]];
const cheer = t => J => [[-2.7 + Math.sin(t * 10) * 0.2, -0.3], [2.7 + Math.sin(t * 10 + 1) * 0.2, 0.3]];

function drawWalletW(x, y, ang, sc) { drawWallet(x, y, ang, sc); }
function walletGlow(x, y, t, a = 1, R = 120) {
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; const p = 0.7 + 0.3 * Math.sin(t * 6);
  const g = ctx.createRadialGradient(x, y, 4, x, y, R); g.addColorStop(0, `rgba(255,200,80,${0.55 * p * a})`); g.addColorStop(1, 'rgba(255,200,80,0)');
  ctx.fillStyle = g; ctx.fillRect(x - R, y - R, 2 * R, 2 * R); ctx.restore();
  for (let i = 0; i < 3; i++) { const q = t * 0.9 + i / 3, ph = frac(q); star(x + (h1(i + Math.floor(q)) - 0.5) * R * 0.7, y - R * 0.15 - ph * R * 0.5, R * 0.07 * (1 - ph) * a); }
}

// ================= A: hook =================
function sceneHook(t) {
  const z = 1.42 + 0.1 * clamp(t / 3.2), v = V(500, 1460, 40, z);
  sky(0, H, 'night'); setV(v); street(t, 'night', { lamp: -560 });
  policeCar(330, t, 1);
  const L0 = leon({ x: -20, headTilt: -0.6, lean: 0.1, face: { smile: -0.4, worry: 0.9, tears: 0.7 } });
  const J0 = solve(L0);
  drawF(cop({ x: -125, face: { smile: -0.2 } }), t, J => [[-0.05, 0.15], { to: [J0.shoulder[0] - 14, J0.shoulder[1] + 8], bend: -1 }]);
  // devil peeking out from behind Leon's head
  const pk = ss(t, 0.85, 1.35), hd = J0.head;
  if (t > 0.8) spirit('d', hd[0] + lerp(0, 90, pk), hd[1] + lerp(80, 25, pk), 0.75, t, { dir: -1, wink: t > 1.6 && t < 2.1, face: { smile: 1 } });
  const cuffs = [J0.hip[0] - 26, J0.hip[1] + 4];
  const JL = drawF(L0, t, J => [{ to: cuffs, bend: 1 }, { to: [cuffs[0] + 4, cuffs[1] + 2], bend: 1 }]);
  handcuffs(cuffs[0], cuffs[1] + 2, 1);
  strobeWash(t, 0.14, 0, 0, W, H);
  screenTransform();
  const k = easeOutBack(clamp(t / 0.3));
  ctx.save(); ctx.translate(540, 300); ctx.scale(k, k); glowText('Alles wegen 300 €.', 0, 0, fitFont('Alles wegen 300 €.', 400, 104, 900, 'Neon'), '#FFFFFF', '#FF3B4E', 34); ctx.restore();
  const dh = toS(v, hd[0] + 90, hd[1] + 25 - 0.75 * 150);
  bubble(t, 1.35, 3.6, 540, 470, 'Psst … du hättest es auch genommen. 😈', { col: DEV, tail: [dh[0] - 20, dh[1] - 30], maxW: 700 });
}
function handcuffs(x, y, a) {
  ctx.save(); ctx.globalAlpha *= a; ctx.strokeStyle = '#E8ECF8'; ctx.lineWidth = 4; ctx.shadowColor = '#AFC8FF'; ctx.shadowBlur = 10;
  ctx.beginPath(); ctx.arc(x - 6, y, 9, 0, 7); ctx.stroke(); ctx.beginPath(); ctx.arc(x + 10, y + 2, 9, 0, 7); ctx.stroke(); ctx.restore();
}
// ================= B: rewind =================
function vhs(t) {
  screenTransform(); RCTX.setTransform(1, 0, 0, 1, 0, 0); RCTX.drawImage(cv, 0, 0);
  for (let b = 0; b < 24; b++) { const y = b * 80, off = (h1(b * 13 + Math.floor(t * 24)) - 0.5) * 90; ctx.drawImage(RC, 0, y, W, 80, off, y, W, 80); }
  ctx.fillStyle = 'rgba(40,20,110,0.3)'; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = 'rgba(0,0,0,0.28)'; for (let y = 0; y < H; y += 6) ctx.fillRect(0, y, W, 2);
  const ny = frac(t * 1.7) * H; ctx.fillStyle = 'rgba(255,255,255,0.16)'; ctx.fillRect(0, ny, W, 46);
  ctx.font = '700 50px monospace'; ctx.fillStyle = '#FFFFFF'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText('◀◀ REW', 80, 210);
  ctx.fillStyle = 'rgba(0,0,0,0.55)'; ctx.fillRect(0, 860, W, 200);
  glowText('⏪ 24 Stunden vorher …', 540, 960, fitFont('⏪ 24 Stunden vorher …', 400, 84, 920, 'Neon'), '#FFFFFF', '#8FA8FF', 26);
}
// ================= C: pick up =================
const WX = 40;
function leonPick(t) {
  const xw = lerp(-560, -60, lin(t, 4.0, 6.0));
  const walk = t < 6.0 ? 1 : Math.max(0, 1 - (t - 6.0) / 0.25);
  const w = walkPose((t - 4) * 8.5, walk);
  const bend = ss(t, 6.3, 6.9) * (1 - ss(t, 7.05, 7.6));
  const f = leon({
    x: xw, legs: w.legs.map((l, i) => [lerp(l[0], i ? -0.1 : 0.7, bend), lerp(l[1], i ? 0.6 : 1.4, bend)]),
    lean: lerp(w.lean, 1.0, bend), yOff: -w.bob * walk,
    face: { smile: 0.3 * (1 - ss(t, 6.0, 6.2)), surprise: ss(t, 6.0, 6.15) * (1 - ss(t, 8.6, 9.2)) },
    headTilt: lerp(0, -0.25, ss(t, 5.8, 6.2) * (1 - ss(t, 7.2, 7.6))),
  });
  const J0 = solve({ ...f, arms: STAND.arms });
  if (t < 6.3) f.arms = w.arms.map(a => [a[0] * walk, a[1]]);
  else {
    const rest = [J0.shoulder[0] + 10, J0.shoulder[1] + 100], ground = [WX - 8, GY - 14], chest = [J0.neck[0] + 34, J0.neck[1] + 52];
    const k = ss(t, 6.3, 6.9), hold = ss(t, 7.05, 7.6);
    const to = t < 7.05 ? [lerp(rest[0], ground[0], k), lerp(rest[1], ground[1], k)] : [lerp(ground[0], chest[0], hold), lerp(ground[1], chest[1], hold)];
    f.arms = [[-0.1, 0.25], { to, bend: -1 }];
  }
  return f;
}
function sceneStreet(t, freeze, FR) {
  const tf = freeze ? 7.6 : t;
  let v;
  if (freeze) v = V(540, 1600, -40, lerp(1.45, 1.6, lin(t, 9.5, 20.5)));
  else { const zk = ss(t, 6.6, 7.6); v = V(540, lerp(1420, 1520, zk), lerp(lerp(-330, -40, lin(t, 4, 6.2)), -40, zk), lerp(1.3, 1.5, zk)); }
  sky(0, H, 'eve'); setV(v); street(tf, 'eve', { lamp: -520 });
  if (freeze) { screenTransform(); ctx.fillStyle = 'rgba(5,3,15,0.6)'; ctx.fillRect(0, 0, W, H); washes(t); setV(v); }
  if (tf < 7.05) { walletGlow(WX, GY - 10, tf); drawWallet(WX, GY - 8, 0.15, 1.2); }
  const f = leonPick(tf); const J = drawF(f, tf);
  if (tf >= 7.05) { const h = J.arms[1].h; walletGlow(h[0], h[1], t, 0.6, 90); drawWallet(h[0] + 4, h[1] - 4, -0.2, 1.25); }
  if (!freeze) {
    setV(v); bang(J.head[0] + 10, J.head[1] - 45, t - 6.0);
    const p = toS(v, J.head[0], J.head[1]);
    pill('Leon, 19', p[0] + 40, p[1] - 130, 40, 'rgba(255,210,63,0.92)', '#1A1530', ss(t, 4.4, 4.6) * (1 - ss(t, 6.4, 6.6)));
  }
  return { v, J };
}
function washes(t) {
  screenTransform(); ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const a = ss(t, 9.5, 10.0);
  let g = ctx.createRadialGradient(150, 1000, 20, 150, 1000, 700); g.addColorStop(0, `rgba(255,40,70,${0.35 * a})`); g.addColorStop(1, 'rgba(255,40,70,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  g = ctx.createRadialGradient(930, 1000, 20, 930, 1000, 700); g.addColorStop(0, `rgba(80,160,255,${0.35 * a})`); g.addColorStop(1, 'rgba(80,160,255,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  ctx.restore();
}
function walletCard(t) {
  const a = ss(t, 7.55, 7.75) * (1 - ss(t, 9.3, 9.5)); if (a <= 0) return; screenTransform();
  ctx.save(); ctx.globalAlpha = a * 0.6; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H); ctx.restore();
  const k = easeOutBack((t - 7.55) / 0.35);
  ctx.save(); ctx.globalAlpha = a; ctx.translate(510, 930); ctx.scale(k, k);
  ctx.shadowColor = '#FF6B6B'; ctx.shadowBlur = 40; ctx.fillStyle = '#7E2836'; ctx.strokeStyle = '#FF6B6B'; ctx.lineWidth = 8;
  for (const x0 of [-410, 10]) { ctx.beginPath(); ctx.roundRect(x0, -270, 400, 540, 30); ctx.fill(); ctx.stroke(); }
  ctx.shadowBlur = 0; ctx.setLineDash([10, 10]); ctx.strokeStyle = 'rgba(255,190,190,0.5)'; ctx.lineWidth = 3;
  for (const x0 of [-390, 30]) { ctx.beginPath(); ctx.roundRect(x0, -250, 360, 500, 20); ctx.stroke(); } ctx.setLineDash([]);
  const it = d => easeOutBack((t - d) / 0.3);
  // bills
  const k1 = it(7.75); if (t > 7.75) {
    ctx.save(); ctx.translate(-210, -60); ctx.scale(k1, k1);
    for (let i = 0; i < 3; i++) { ctx.save(); ctx.rotate(-0.22 + i * 0.22); ctx.translate(0, -20); ctx.fillStyle = '#7FD18B'; ctx.strokeStyle = '#2E7A3A'; ctx.lineWidth = 4; ctx.shadowColor = '#7FFF9A'; ctx.shadowBlur = 16; ctx.beginPath(); ctx.roundRect(-130, -65, 260, 130, 12); ctx.fill(); ctx.stroke(); ctx.shadowBlur = 0; ctx.fillStyle = '#2E7A3A'; ctx.font = '800 54px Fred'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('100 €', 0, 3); ctx.restore(); }
    ctx.restore();
    glowText('💶 300 €', -210, 170, '800 62px Fred, ' + EMO, '#FFFFFF', '#7FFF9A', 16);
  }
  const k2 = it(8.3); if (t > 8.3) {
    ctx.save(); ctx.translate(210, -150); ctx.scale(k2, k2);
    ctx.fillStyle = '#D8E4F4'; ctx.strokeStyle = '#6A86B0'; ctx.lineWidth = 4; ctx.beginPath(); ctx.roundRect(-145, -78, 290, 156, 14); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#6A86B0'; ctx.fillRect(-145, -78, 290, 34); ctx.font = '800 26px Fred'; ctx.fillStyle = '#FFF'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('AUSWEIS', 0, -60);
    ctx.fillStyle = '#9AAAC8'; ctx.beginPath(); ctx.arc(-85, 18, 34, 0, 7); ctx.fill();
    ctx.fillStyle = '#4A5C80'; ctx.font = '700 26px Fred'; ctx.textAlign = 'left'; ctx.fillText('M. BECKER', -35, 0); ctx.fillRect(-35, 28, 140, 8); ctx.fillRect(-35, 46, 100, 8);
    ctx.restore(); glowText('🪪 Ausweis', 210, -30, '700 44px Fred, ' + EMO, '#FFFFFF', '#8FB8FF', 12);
  }
  const k3 = it(8.9); if (t > 8.9) {
    ctx.save(); ctx.translate(210, 95); ctx.scale(k3, k3); ctx.rotate(0.05);
    ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.roundRect(-95, -75, 190, 150, 6); ctx.fill();
    ctx.fillStyle = '#8FD0FF'; ctx.fillRect(-82, -62, 164, 110);
    ctx.fillStyle = '#FFE27A'; ctx.beginPath(); ctx.arc(55, -38, 14, 0, 7); ctx.fill();
    ctx.strokeStyle = '#3A3050'; ctx.lineWidth = 5; ctx.lineCap = 'round'; ctx.fillStyle = '#FFF7E8';
    // adult + child
    ctx.beginPath(); ctx.arc(-30, -18, 13, 0, 7); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-30, -5); ctx.lineTo(-30, 25); ctx.moveTo(-30, 25); ctx.lineTo(-40, 45); ctx.moveTo(-30, 25); ctx.lineTo(-20, 45); ctx.moveTo(-30, 5); ctx.lineTo(-5, 15); ctx.stroke();
    ctx.beginPath(); ctx.arc(10, 8, 10, 0, 7); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(10, 18); ctx.lineTo(10, 34); ctx.moveTo(10, 34); ctx.lineTo(3, 46); ctx.moveTo(10, 34); ctx.lineTo(17, 46); ctx.moveTo(10, 24); ctx.lineTo(-5, 15); ctx.stroke();
    ctx.fillStyle = '#FF5A7A'; heartPath(52, 18, 10); ctx.fill();
    ctx.restore(); glowText('📷 Kinderfoto', 210, 200, '700 44px Fred, ' + EMO, '#FFFFFF', '#FFB0C8', 12);
  }
  ctx.restore();
}
// ================= D: freeze =================
function sceneFreeze(t) {
  const { v, J } = sceneStreet(t, true, FRZ);
  setV(v);
  const hd = J.head, da = ss(t, 9.55, 9.8), aa = ss(t, 9.85, 10.1);
  const dTalk = (t > 9.75 && t < 13.2) || (t > 17.1 && t < 18.6), aTalk = t > 13.3 && t < 17.0;
  if (da > 0) { cloud(hd[0] - 170, hd[1] - 20, 90 * (1 - da) + 10, 0.6 * (1 - da), '255,60,80'); }
  const Jd = spirit('d', hd[0] - 175, hd[1] + 55, 0.78, t, { a: da, dir: 1, arms: dTalk ? devTalk(t) : undefined, face: { smile: dTalk ? 0.95 : 0.8, open: 1 } });
  const Ja = spirit('a', hd[0] + 175, hd[1] + 55, 0.78, t, { a: aa, dir: -1, arms: aTalk ? angTalk(t) : undefined, face: { smile: aTalk ? 0.3 : 0.6, worry: aTalk ? 0.6 : 0 } });
  const dS = toS(v, Jd.head[0], Jd.head[1] - 50), aS = toS(v, Ja.head[0], Ja.head[1] - 50);
  bubble(t, 9.75, 13.2, 420, 420, '300 €! Niemand sieht’s! Neue Sneaker! 😈', { col: DEV, tail: dS, maxW: 640 });
  bubble(t, 13.3, 17.0, 600, 420, 'Da ist ein Ausweis drin … und ein Kinderfoto. 😇', { col: ANG, tail: aS, maxW: 640 });
  bubble(t, 17.1, 18.6, 420, 420, 'Und? Selbst schuld! 😈', { col: DEV, tail: dS, maxW: 640, px: 48 });
  if (t > 18.6) {
    screenTransform(); const a = ss(t, 18.6, 18.75), k = easeOutBack((t - 18.6) / 0.3);
    ctx.save(); ctx.globalAlpha = a; ctx.translate(540, 470); ctx.scale(k, k);
    glowText('Was würdest du tun?', 0, 0, fitFont('Was würdest du tun?', 400, 92, 900, 'Neon'), '#FFFFFF', '#FFD23F', 30);
    ctx.font = '100px ' + EMO; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#fff'; ctx.fillText('😇', -170, 150); ctx.fillText('😈', 170, 150);
    glowText('oder', 0, 150, '700 52px Fred', '#FFFFFF', '#FFFFFF', 8);
    ctx.restore();
  }
}
// ================= E: split =================
const sitLegs = [[1.55, 1.55], [1.42, 1.45]];
const STAND_HIP = (() => solve({ x: 0, dir: 1, s: 1, legs: STAND.legs, arms: STAND.arms }).hip[1])();
function topEve(t, v) {
  sky(0, H, 'eve'); setV(v);
  street(t, 'eve', { lamp: -420, cctv: [400, GY - 400], recHi: ss(t, 20.2, 20.5) * (1 - ss(t, 21.8, 22)) });
  // flying wallet + bin
  const rel = 19.45, land = 20.05;
  if (t > rel && t < land + 0.2) { const k = clamp((t - rel) / (land - rel)); const x = lerp(30, 250, k), y = lerp(GY - 250, GY - 90, k) - Math.sin(Math.PI * k) * 160; drawWallet(x, y, k * 9, 1.1); }
  bin(250, t, land);
  let x = -90, dir = 1, walk = 0;
  if (t > 20.5) { dir = -1; walk = 1; x = -90 - (t - 20.5) * 330; }
  const w = walkPose((t - 20.5) * 9, walk);
  const f = leon({ x, dir, legs: walk ? w.legs : STAND.legs, lean: walk ? w.lean : 0.02, yOff: walk ? -w.bob : 0, face: { smile: 0.85 } });
  const J = drawF(f, t, J0 => {
    const chest = [J0.neck[0] + 30, J0.neck[1] + 55], pocket = [J0.hip[0] + 16, J0.hip[1] + 10];
    if (walk) return w.arms;
    let back = { to: chest, bend: -1 }, front = [0.1, 0.2];
    if (t < 18.6) { const p = clamp((t - 16.8) / 0.6); const q = t < 16.8 ? 0 : Math.abs(Math.sin(Math.PI * frac((t - 16.8) / 0.6))); front = { to: [lerp(chest[0] + 10, pocket[0], q), lerp(chest[1] - 6, pocket[1], q)], bend: -1 }; }
    if (t > 18.8) {
      const wind = ss(t, 18.8, 19.2), thr = ss(t, 19.2, 19.45);
      const behind = [J0.shoulder[0] - 50, J0.shoulder[1] - 70], fwd = [J0.shoulder[0] + 90, J0.shoulder[1] - 60];
      back = { to: [lerp(lerp(chest[0], behind[0], wind), fwd[0], thr), lerp(lerp(chest[1], behind[1], wind), fwd[1], thr)], bend: -1 };
    }
    return [front, back];
  });
  if (t < 19.45) { const h = J.arms[0].h; drawWallet(h[0], h[1] - 4, -0.2, 1.1); }
  // bills to pocket
  for (const tb of [16.8, 17.4, 18.0]) { const k = (t - tb) / 0.6; if (k < 0 || k > 0.5) continue; const h = J.arms[1].h; ctx.save(); ctx.translate(h[0], h[1]); ctx.rotate(0.3); ctx.fillStyle = '#7FD18B'; ctx.shadowColor = '#7FFF9A'; ctx.shadowBlur = 12; ctx.fillRect(-20, -10, 40, 20); ctx.restore(); }
  spirit('d', J.head[0] - dir * 85, J.head[1] + 40, 0.5, t, { dir, face: { smile: 1 }, arms: cheer(t) });
  const hd = toS(v, J.head[0], J.head[1]);
  return { hd };
}
function topParty(t, v, R, dy) {
  screenTransform(); ctx.fillStyle = '#12071F'; ctx.fillRect(0, R.y0 + dy, W, R.y1 - R.y0);
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const cols = ['255,60,180', '60,220,255', '255,220,60', '140,90,255', '60,255,140'];
  for (let i = 0; i < 5; i++) {
    const bx = 140 + i * 200, ang = Math.sin(t * 1.6 + i * 1.3) * 0.5;
    ctx.save(); ctx.translate(bx, R.y0 + dy); ctx.rotate(ang);
    const g = ctx.createLinearGradient(0, 0, 0, 600); g.addColorStop(0, `rgba(${cols[i]},0.45)`); g.addColorStop(1, `rgba(${cols[i]},0)`);
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-10, 0); ctx.lineTo(10, 0); ctx.lineTo(110, 620); ctx.lineTo(-110, 620); ctx.closePath(); ctx.fill(); ctx.restore();
  }
  ctx.restore();
  // disco ball
  ctx.save(); ctx.fillStyle = '#CCD2E8'; ctx.shadowColor = '#FFFFFF'; ctx.shadowBlur = 30; ctx.beginPath(); ctx.arc(540, R.y0 + dy + 40, 34, 0, 7); ctx.fill(); ctx.restore();
  setV(v);
  ctx.save(); ctx.strokeStyle = '#FF4FD8'; ctx.lineWidth = 4; ctx.shadowColor = '#FF4FD8'; ctx.shadowBlur = 16; ctx.beginPath(); ctx.moveTo(-1000, GY + 4); ctx.lineTo(1000, GY + 4); ctx.stroke(); ctx.restore();
  const d = Math.sin(t * 10.47), ad = Math.abs(d);
  const f = leon({ x: -40, legs: [[0.3 + 0.15 * d, 0.5 + 0.4 * ad], [-0.3 + 0.15 * d, 0.5 + 0.4 * (1 - ad)]], lean: 0.05 * d, yOff: -ad * 10, face: { smile: 1, happy: 1 } });
  f.arms = [[-2.6 + 0.3 * d, -0.4], [2.6 - 0.3 * d, 0.4]];
  const J = drawF(f, t);
  for (const lg of J.legs) { const [fx, fy] = lg.f; ctx.save(); ctx.fillStyle = '#3FF5FF'; ctx.shadowColor = '#3FF5FF'; ctx.shadowBlur = 22; ctx.beginPath(); ctx.ellipse(fx + 10, fy + 2, 24, 10, 0, 0, 7); ctx.fill(); ctx.restore(); }
  star(J.legs[1].f[0] + 40, J.legs[1].f[1] - 30, 12 * (0.5 + 0.5 * Math.sin(t * 9)));
  spirit('d', J.head[0] + 110, J.head[1] + 30, 0.5, t, { dir: -1, face: { smile: 1, happy: 1 }, arms: cheer(t + 0.3), yOff: -ad * 12 });
  pill('👟 Neue Sneaker. 🎉', 470, R.y0 + dy + 60, 40, 'rgba(255,60,180,0.9)', '#FFFFFF', ss(t, 22.2, 22.4));
}
function botEve(t, v) {
  sky(0, H, 'eve'); setV(v); street(t, 'eve', { lamp: -420 });
  const mx = t < 19.6 ? 700 : lerp(700, 50, lin(t, 19.6, 21.4)), mWalk = t > 19.6 && t < 21.4 ? 1 : 0;
  const give = ss(t, 21.3, 21.75), back = ss(t, 21.95, 22.4), got = t > 21.85;
  const mid = [-40, GY - 190];
  // Leon
  const fl = leon({ x: -130, face: { smile: t > 24 ? 0.6 : 0.4 } });
  const JL = drawF(fl, t, J0 => {
    const chest = [J0.neck[0] + 30, J0.neck[1] + 55];
    const phone = ss(t, 16.5, 16.8) * (1 - ss(t, 19.5, 19.9));
    const front = phone > 0 ? { to: [lerp(J0.shoulder[0] + 15, J0.head[0] + 6, phone), lerp(J0.shoulder[1] + 100, J0.head[1] + 14, phone)], bend: -1 } : [0.1, 0.2];
    const wb = got ? { to: [lerp(mid[0], chest[0], back), lerp(mid[1], chest[1] + 40, back)], bend: -1 } : { to: [lerp(chest[0], mid[0], give), lerp(chest[1], mid[1], give)], bend: -1 };
    return [wb, front];
  });
  const ph = ss(t, 16.5, 16.8) * (1 - ss(t, 19.5, 19.9));
  if (ph > 0.6) { const h = JL.arms[1].h; ctx.save(); ctx.fillStyle = '#1A1A2E'; ctx.strokeStyle = '#8FB8FF'; ctx.lineWidth = 3; ctx.shadowColor = '#8FB8FF'; ctx.shadowBlur = 12; ctx.beginPath(); ctx.roundRect(h[0] - 7, h[1] - 22, 14, 30, 4); ctx.fill(); ctx.stroke(); ctx.restore(); }
  // man
  const w = walkPose((t - 19.6) * 9, mWalk);
  const fm = man({ x: mx, legs: mWalk ? w.legs : STAND.legs, lean: mWalk ? w.lean : 0, yOff: mWalk ? -w.bob : 0, face: { smile: t > 21.9 ? 0.85 : 0.35, happy: t > 22.1 && t < 24 ? 1 : 0 } });
  const JM = drawF(fm, t, J0 => {
    const chest = [J0.neck[0] - 30, J0.neck[1] + 60];
    if (mWalk) return w.arms;
    const reach = ss(t, 21.4, 21.8);
    const to = got ? [lerp(mid[0] + 6, chest[0], back), lerp(mid[1], chest[1], back)] : [lerp(J0.shoulder[0] - 10, mid[0] + 6, reach), lerp(J0.shoulder[1] + 100, mid[1], reach)];
    return [[0.05, 0.2], { to, bend: -1 }];
  });
  const wh = got ? JM.arms[1].h : JL.arms[0].h;
  if (t > 16.4) drawWallet(wh[0], wh[1] - 4, -0.2, 1.1);
  if (t > 25.4 && t < 26.4) { const g = JM.head; star(g[0] - 14, g[1] - 6, 14 * Math.sin(Math.PI * (t - 25.4))); }
  spirit('a', JL.head[0] - 85, JL.head[1] + 40, 0.5, t, { dir: 1, face: { smile: 0.8 } });
  return { hl: toS(v, JL.head[0], JL.head[1]), hm: toS(v, JM.head[0], JM.head[1]) };
}
function office(t, v, R, dy) {
  screenTransform(); const g = ctx.createLinearGradient(0, R.y0 + dy, 0, R.y1 + dy); g.addColorStop(0, '#26295A'); g.addColorStop(1, '#171A3E'); ctx.fillStyle = g; ctx.fillRect(0, R.y0 + dy, W, R.y1 - R.y0);
  setV(v);
  ctx.fillStyle = '#5E8ED0'; ctx.strokeStyle = '#8FA8E0'; ctx.lineWidth = 8; ctx.beginPath(); ctx.roundRect(-470, GY - 480, 200, 230, 8); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-370, GY - 480); ctx.lineTo(-370, GY - 250); ctx.stroke();
  cloud(-420, GY - 410, 40, 0.5, '255,255,255');
  ctx.fillStyle = '#2E2A58'; ctx.fillRect(330, GY - 470, 140, 470); ctx.fillStyle = '#1A1840'; for (let i = 0; i < 4; i++) ctx.fillRect(338, GY - 455 + i * 115, 124, 8);
  for (let i = 0; i < 12; i++) { ctx.fillStyle = ['#FF8A9A', '#8FD0FF', '#FFD23F', '#9AF0B0'][i % 4]; ctx.fillRect(345 + (i % 4) * 28, GY - 545 + Math.floor(i / 4) * 115 + 100, 20, 52); }
  ctx.fillStyle = '#2A2852'; ctx.fillRect(-1000, GY, 2000, 300);
  ctx.save(); ctx.strokeStyle = '#8FA8FF'; ctx.lineWidth = 3; ctx.shadowColor = '#8FA8FF'; ctx.shadowBlur = 12; ctx.beginPath(); ctx.moveTo(-1000, GY); ctx.lineTo(1000, GY); ctx.stroke(); ctx.restore();
}
function chair(x) { ctx.fillStyle = '#3B3466'; ctx.strokeStyle = '#141230'; ctx.lineWidth = 4; ctx.beginPath(); ctx.roundRect(x - 62, GY - 220, 26, 140, 10); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.roundRect(x - 60, GY - 86, 120, 16, 7); ctx.fill(); ctx.stroke(); ctx.fillRect(x - 4, GY - 70, 8, 56); ctx.fillRect(x - 40, GY - 18, 80, 8); }
function desk(t, turn) {
  ctx.fillStyle = '#3A4470'; ctx.strokeStyle = '#141E36'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.roundRect(-30, GY - 112, 300, 14, 5); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#2C3560'; ctx.fillRect(-20, GY - 98, 280, 92);
  // laptop
  ctx.fillStyle = '#9AA4C0'; ctx.fillRect(60, GY - 118, 90, 6);
  const hx = lerp(150, 60, turn), tx = lerp(132, 78, turn);
  ctx.strokeStyle = '#C8D0E8'; ctx.lineWidth = 8; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(hx, GY - 116); ctx.lineTo(tx, GY - 192); ctx.stroke();
  if (turn > 0.5) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; cloud(lerp(hx, tx, 0.5) - 30, GY - 155, 70, 0.3, '120,255,170'); ctx.restore(); }
}
function officePanel(t, v, R, dy, top) {
  office(t, v, R, dy);
  const turn = ss(t, 28.6, 29.1);
  // man behind desk
  const stand = top ? 0 : ss(t, 36.3, 36.8);
  const mx = top ? 175 : lerp(175, 110, stand);
  const fm = man({ x: mx, legs: stand > 0.5 ? STAND.legs : sitLegs, hipY: lerp(GY - 82, STAND_HIP, stand), lean: 0.05,
    face: top ? { smile: t > 30 ? -0.35 : 0.3, worry: 0 } : { smile: t > 30 ? 0.9 : 0.3, happy: t > 37 ? 1 : 0 } });
  const shake = Math.sin(t * 14) * 7 * (t > 36.9 && t < 38.5 ? 1 : 0), hs = [30, GY - 178 + shake];
  const talking = (t > 30 && t < 33.5) || (top ? t > 33.5 && t < 35.6 : t > 33.5 && t < 36.3);
  const JM = drawF(fm, t, J0 => {
    if (!top && stand > 0) return [[0.1, 0.2], { to: [lerp(J0.shoulder[0] - 20, hs[0] + 4, stand), lerp(J0.shoulder[1] + 90, hs[1], stand)], bend: -1 }];
    if (turn > 0 && turn < 1) return [[0.1, 0.3], { to: [lerp(140, 100, turn), GY - 170], bend: -1 }];
    return [[0.3, 0.9], talking ? [1.3 + Math.sin(t * 7) * 0.2, 0.9] : [0.6, 1.4]];
  });
  desk(t, turn);
  chair(-190);
  // Leon
  let lst = top ? ss(t, 35.6, 36.1) : ss(t, 36.3, 36.8);
  const lx = top ? -190 : lerp(-190, -45, ss(t, 36.4, 36.9));
  const sad = top && t > 33.5;
  const fl = leon({ x: lx, legs: lst > 0.5 ? STAND.legs : sitLegs, hipY: lerp(GY - 82, STAND_HIP, lst), lean: lst > 0.5 ? 0 : 0.1,
    headTilt: sad ? -0.35 : 0,
    face: { smile: sad ? -0.4 : (!top && t > 33.5 ? 1 : 0.3), worry: sad ? 0.9 : (t > 28.6 && t < 33.5 ? 0.5 : 0), surprise: (t > 27.8 && t < 28.6) || (top && t > 34.2 && t < 35) ? 1 : 0, tears: sad && t > 34.4 ? 0.8 : 0, happy: !top && t > 37 ? 1 : 0 } });
  const cuffT = ss(t, 37.4, 37.9);
  const JL = drawF(fl, t, J0 => {
    if (top && cuffT > 0) { const c = [J0.hip[0] - 26, J0.hip[1] + 4]; return [{ to: c, bend: 1 }, { to: [c[0] + 4, c[1] + 2], bend: 1 }]; }
    if (!top && lst > 0) return [[-0.1, 0.2], { to: [lerp(J0.shoulder[0] + 30, hs[0] - 4, lst), lerp(J0.shoulder[1] + 80, hs[1], lst)], bend: -1 }];
    if (lst > 0.5) return [[-0.1, 0.15], [0.2, 0.2]];
    return [[0.9, 0.9], [1.0, 0.8]];
  });
  if (top && cuffT > 0.9) handcuffs(JL.hip[0] - 24, JL.hip[1] + 8, 1);
  if (top) {
    // cop
    if (t > 36.0) {
      const cx = lerp(-700, -295, lin(t, 36.1, 37.3)), cw = t < 37.3 ? 1 : 0, w = walkPose((t - 36.1) * 9, cw);
      drawF(cop({ x: cx, legs: cw ? w.legs : STAND.legs, lean: cw ? w.lean : 0, yOff: cw ? -w.bob : 0, face: { smile: -0.2 } }), t, J0 => cw ? w.arms : [[0.1, 0.2], { to: [lerp(J0.shoulder[0] + 20, JL.shoulder[0] - 14, ss(t, 37.3, 37.6)), lerp(J0.shoulder[1] + 90, JL.shoulder[1] + 6, ss(t, 37.3, 37.6))], bend: -1 }]);
    }
    const lau = t > 34.2;
    spirit('d', -330, GY - 250, 0.5, t, { dir: 1, face: { smile: 1, happy: lau ? 1 : 0 }, arms: lau ? cheer(t) : undefined, yOff: lau ? -Math.abs(Math.sin(t * 12)) * 8 : 0 });
  } else {
    spirit('a', -330, GY - 250, 0.5, t, { dir: 1, face: { smile: 0.9, happy: t > 37 ? 1 : 0 }, arms: t > 36.9 ? cheer(t) : undefined });
  }
  return { hm: toS(v, JM.head[0], JM.head[1]), hl: toS(v, JL.head[0], JL.head[1]), turn };
}
function inset(t, R, dy, top) {
  const a = ss(t, 29.0, 29.2) * (1 - ss(t, 33.2, 33.4)); if (a <= 0) return;
  const x0 = 560, y0 = R.y0 + dy + 30, w = 370, h = 230, k = easeOutBack((t - 29.0) / 0.3);
  screenTransform(); ctx.save(); ctx.globalAlpha = a; ctx.translate(x0 + w / 2, y0 + h / 2); ctx.scale(k, k); ctx.translate(-(x0 + w / 2), -(y0 + h / 2));
  ctx.fillStyle = '#0B0E14'; ctx.strokeStyle = '#C8D0E8'; ctx.lineWidth = 8; ctx.shadowColor = '#5EF0A0'; ctx.shadowBlur = 30; ctx.beginPath(); ctx.roundRect(x0, y0, w, h, 14); ctx.fill(); ctx.stroke(); ctx.shadowBlur = 0;
  ctx.beginPath(); ctx.rect(x0 + 8, y0 + 8, w - 16, h - 16); ctx.clip();
  const vv = V(x0 + w / 2, y0 + h - 22, 0, 0.42); setV(vv);
  ctx.fillStyle = '#16241C'; ctx.fillRect(-500, GY - 600, 1000, 600); ctx.fillStyle = '#0E1A12'; ctx.fillRect(-500, GY, 1000, 200);
  const p = frac((t - 29.0) / 1.8), tt = t;
  const mini = o => ({ ...o, lit: 0.55, col: '#9CFFC0' });
  if (top) {
    bin(140, tt, 99);
    const thr = ss(p, 0.15, 0.35);
    const J = drawF(mini(leon({ x: -150 })), tt, J0 => [[0.1, 0.2], { to: [lerp(J0.neck[0] + 30, J0.shoulder[0] + 90, thr), lerp(J0.neck[1] + 55, J0.shoulder[1] - 60, thr)], bend: -1 }]);
    const fk = clamp((p - 0.35) / 0.35); const wx = p < 0.35 ? J.arms[1].h[0] : lerp(J.arms[1].h[0], 140, fk), wy = p < 0.35 ? J.arms[1].h[1] : lerp(J.arms[1].h[1], GY - 120, fk) - Math.sin(Math.PI * fk) * 120;
    if (p < 0.72) drawWallet(wx, wy, p * 8, 1.2);
  } else {
    const g = ss(p, 0.2, 0.5);
    const J = drawF(mini(leon({ x: -120 })), tt, J0 => [{ to: [lerp(J0.neck[0] + 30, -35, g), lerp(J0.neck[1] + 55, GY - 190, g)], bend: -1 }, [0.1, 0.2]]);
    drawF(mini(man({ x: 60 })), tt, J0 => [[0.1, 0.2], { to: [lerp(J0.shoulder[0] - 10, -30, g), lerp(J0.shoulder[1] + 100, GY - 190, g)], bend: -1 }]);
    drawWallet(J.arms[0].h[0], J.arms[0].h[1], 0, 1.2);
  }
  screenTransform(); ctx.fillStyle = 'rgba(60,255,140,0.10)'; ctx.fillRect(x0, y0, w, h);
  ctx.fillStyle = 'rgba(0,0,0,0.25)'; for (let y = y0; y < y0 + h; y += 5) ctx.fillRect(x0, y, w, 2);
  ctx.font = '700 22px monospace'; ctx.textAlign = 'left'; ctx.textBaseline = 'top'; ctx.fillStyle = '#C8FFD8'; ctx.fillText('CAM 03  21:47', x0 + 16, y0 + 14);
  ctx.fillStyle = frac(t * 1.5) < 0.5 ? '#FF3B4E' : 'rgba(255,59,78,0.3)'; ctx.fillText('● REC', x0 + w - 100, y0 + 14);
  ctx.restore();
}
function confetti(t, t0, R, dy) {
  if (t < t0) return; screenTransform();
  const cols = ['#FFD23F', '#5EF0A0', '#6FB8FF', '#FF7AC8', '#FFFFFF'];
  for (let i = 0; i < 70; i++) {
    const age = t - t0 - h1(i) * 0.6; if (age < 0) continue;
    const x = 60 + h1(i + 3) * 960 + Math.sin(age * 3 + i) * 30, y = R.y0 + dy - 20 + age * (180 + h1(i + 7) * 160);
    if (y > R.y1 + dy) continue;
    ctx.save(); ctx.translate(x, y); ctx.rotate(age * 6 + i); ctx.fillStyle = cols[i % 5]; ctx.fillRect(-7, -4, 14, 8); ctx.restore();
  }
}
function header(t) {
  screenTransform();
  const segs = [[16.6, 27, 'Gleicher Abend.', 'Zwei Entscheidungen.', '#FFFFFF'], [27, 30, 'Am nächsten Tag:', 'Vorstellungsgespräch 💼', '#FFFFFF'],
    [30, 33.5, '„Wir haben ihn', 'absichtlich hingelegt.“ 😳', '#E2CCFF'], [33.5, 40, 'Ein Geldbeutel.', 'Zwei Leben.', '#FFFFFF']];
  for (const [a0, a1, l1, l2, c] of segs) {
    if (t < a0 || t > a1) continue;
    const a = ss(t, a0, a0 + 0.15) * (a1 >= 40 ? 1 : 1 - ss(t, a1 - 0.12, a1)), k = easeOutBack((t - a0) / 0.3);
    ctx.save(); ctx.globalAlpha = a; ctx.translate(540, 0); ctx.scale(k, 1);
    glowText(l1, 0, 150, fitFont(l1, 400, 74, 920, 'Neon'), c, c === '#FFFFFF' ? '#FFD23F' : MANC, 24);
    glowText(l2, 0, 255, fitFont(l2, 700, 62, 920), c, c === '#FFFFFF' ? '#FFD23F' : MANC, 14);
    ctx.restore();
  }
}
function scenePanels(t) {
  screenTransform(); ctx.fillStyle = '#070616'; ctx.fillRect(0, 0, W, H);
  const sl = 1 - easeOut(clamp((t - 16.5) / 0.4)), dyA = -700 * sl, dyB = 700 * sl;
  const vA = V(470, RA.y1 + dyA - 50, 0, 0.92), vB = V(470, RB.y1 + dyB - 50, 0, 0.92);
  const off = t >= 27;
  // TOP
  clipRect(RA, dyA);
  let A, B;
  if (!off) { if (t < 22) A = topEve(t, vA); else topParty(t, vA, RA, dyA); }
  else { A = officePanel(t, vA, RA, dyA, true); if (t > 35.9) strobeWash(t, 0.3, 40, RA.y0, 1000, 600); }
  ctx.restore();
  clipRect(RB, dyB);
  if (!off) B = botEve(t, vB); else B = officePanel(t, vB, RB, dyB, false);
  ctx.restore();
  panelBorder(RA, dyA, DEV); panelBorder(RB, dyB, ANG);
  if (!off && t >= 22) flash(t, 22.0, 0.6);
  // overlays
  if (!off) {
    bubble(t, 16.8, 19.4, 470, RB.y0 + 28, 'Hallo? Ich hab Ihren Geldbeutel gefunden.', { col: ANG, tail: [B.hl[0] + 20, B.hl[1] - 40], maxW: 640, px: 38 });
    if (B.hm) {
      bubble(t, 22.2, 24.0, 600, RB.y0 + 28, 'Danke! … Wie heißt du?', { col: MANC, tail: [B.hm[0], B.hm[1] - 40], px: 40 });
      bubble(t, 24.1, 25.2, 320, RB.y0 + 60, 'Leon.', { col: LEONC, tail: [B.hl[0] + 10, B.hl[1] - 40], px: 46 });
      bubble(t, 25.3, 27.0, 620, RB.y0 + 28, 'Hm. Leon. 🤔', { col: MANC, tail: [B.hm[0], B.hm[1] - 40], px: 46 });
    }
  } else {
    inset(t, RA, dyA, true); inset(t, RB, dyB, false);
    bubble(t, 33.5, 35.6, 560, RA.y0 + 28, 'Bewerbung abgelehnt.', { col: DEV, tail: [A.hm[0], A.hm[1] - 40], px: 44 });
    bubble(t, 33.5, 36.3, 560, RB.y0 + 24, 'Du bist der Erste, der ihn zurückgebracht hat.', { col: ANG, tail: [B.hm[0], B.hm[1] - 40], px: 38, maxW: 600 });
    // stamp
    if (t > 34.2 && t < 36.0) {
      const k = clamp((t - 34.2) / 0.14), sc = lerp(2.4, 1, easeIn(k)), a = ss(t, 34.2, 34.25) * (1 - ss(t, 35.8, 36.0));
      screenTransform(); ctx.save(); ctx.globalAlpha = a; ctx.translate(470, 690); ctx.rotate(-0.16); ctx.scale(sc, sc);
      ctx.strokeStyle = '#FF2E3E'; ctx.lineWidth = 10; ctx.shadowColor = '#FF2E3E'; ctx.shadowBlur = 24; ctx.beginPath(); ctx.roundRect(-250, -60, 500, 120, 16); ctx.stroke();
      ctx.font = '900 84px Fred'; ctx.fillStyle = '#FF2E3E'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('ABGELEHNT', 0, 4); ctx.restore();
    }
    if (t > 37.6) {
      const a = ss(t, 37.6, 37.8), k = easeOutBack((t - 37.6) / 0.3);
      pill('🚨 Anzeige wegen Unterschlagung', 490, RA.y0 + 62, 42, 'rgba(220,30,50,0.95)', '#FFFFFF', a, k);
      screenTransform(); ctx.save(); ctx.globalAlpha = a; ctx.font = '600 27px Fred'; ctx.textAlign = 'center'; ctx.fillStyle = '#FFD0D6'; ctx.fillText('Fund behalten = Unterschlagung (§ 246 StGB)', 490, RA.y0 + 130); ctx.restore();
    }
    confetti(t, 37.0, RB, dyB);
    if (t > 37.0) pill('Willkommen im Team! ✅', 490, RB.y0 + 62, 46, 'rgba(40,150,255,0.95)', '#FFFFFF', ss(t, 37.0, 37.2), easeOutBack((t - 37.0) / 0.3));
  }
  // gap labels
  const ga = 1 - sl;
  pill('▲ 😈 Behalten', 285, 975, 34, 'rgba(255,59,78,0.9)', '#FFFFFF', ga);
  pill('▼ 😇 Zurückgeben', 700, 975, 34, 'rgba(60,140,255,0.9)', '#FFFFFF', ga);
  header(t);
  flash(t, 27.0, 0.7);
}
// ================= F: finale =================
function sceneScales(t) {
  screenTransform(); const g = ctx.createRadialGradient(540, 900, 50, 540, 900, 1100); g.addColorStop(0, '#1E1844'); g.addColorStop(1, '#06050F'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  const cx = 540, py = 720, Lb = 300;
  let a = -0.2 * ss(t, 40.2, 40.9) + Math.sin(t * 5) * 0.015 * (t < 41.6 ? 1 : 0);
  if (t > 41.6) { const k = clamp((t - 41.6) / 0.2); a = lerp(-0.2, 0.32, easeIn(k)); if (t > 41.8) a = 0.32 - 0.06 * Math.exp(-(t - 41.8) * 5) * Math.cos((t - 41.8) * 18); }
  // stand
  ctx.save(); ctx.strokeStyle = '#E8DFC0'; ctx.lineWidth = 16; ctx.lineCap = 'round'; ctx.shadowColor = '#FFD23F'; ctx.shadowBlur = 24;
  ctx.beginPath(); ctx.moveTo(cx, py); ctx.lineTo(cx, 1380); ctx.moveTo(cx - 150, 1385); ctx.lineTo(cx + 150, 1385); ctx.stroke();
  ctx.fillStyle = '#FFD23F'; ctx.beginPath(); ctx.arc(cx, py, 18, 0, 7); ctx.fill();
  const ends = [-1, 1].map(sg => [cx + sg * Lb * Math.cos(a), py + sg * Lb * Math.sin(a)]);
  ctx.beginPath(); ctx.moveTo(ends[0][0], ends[0][1]); ctx.lineTo(ends[1][0], ends[1][1]); ctx.stroke(); ctx.restore();
  ends.forEach(([ex, ey], i) => {
    const col = i ? ANG : DEV, pyy = ey + 240;
    ctx.save(); ctx.strokeStyle = 'rgba(232,223,192,0.8)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(ex, ey); ctx.lineTo(ex - 120, pyy); ctx.moveTo(ex, ey); ctx.lineTo(ex + 120, pyy); ctx.stroke();
    ctx.fillStyle = col; ctx.shadowColor = col; ctx.shadowBlur = 30; ctx.beginPath(); ctx.moveTo(ex - 135, pyy); ctx.quadraticCurveTo(ex, pyy + 90, ex + 135, pyy); ctx.closePath(); ctx.fill(); ctx.restore();
    if (!i) {
      for (let j = 0; j < 3; j++) { ctx.save(); ctx.translate(ex - 40 + j * 40, pyy - 22 - j * 6); ctx.rotate(-0.1 + j * 0.1); ctx.fillStyle = '#7FD18B'; ctx.strokeStyle = '#2E7A3A'; ctx.lineWidth = 3; ctx.beginPath(); ctx.roundRect(-55, -26, 110, 52, 8); ctx.fill(); ctx.stroke(); ctx.restore(); }
      glowText('300 €', ex, pyy - 110, '800 64px Fred', '#FFFFFF', DEV, 20);
    } else {
      ctx.fillStyle = '#FFFFFF'; ctx.font = '96px ' + EMO; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('🤝', ex, pyy - 50);
      glowText('0 €', ex, pyy - 140, '800 64px Fred', '#FFFFFF', ANG, 20);
    }
  });
  if (t > 41.8 && t < 42.8) { const k = (t - 41.8) / 1.0; const [ex, ey] = ends[1]; for (let i = 0; i < 6; i++) cloud(ex + (i - 2.5) * 50 * (1 + k), ey + 300 - k * 30, 60 * (0.5 + k), 0.4 * (1 - k)); }
  const ttl = t < 41.75 ? 'Was wiegt mehr?' : 'Ehrlichkeit. 😇';
  glowText(ttl, 540, 330, fitFont(ttl, 400, 96, 900, 'Neon'), '#FFFFFF', t < 41.75 ? '#FFD23F' : ANG, 30);
  screenTransform();
  const la = ss(t, 40.3, 40.5);
  ctx.save(); ctx.globalAlpha = la;
  glowText('😈 300 € → 1 Abend + Anzeige', 500, 1480, fitFont('😈 300 € → 1 Abend + Anzeige', 700, 46, 840), '#FFC2C8', DEV, 12);
  glowText('😇 0 € → Ausbildungsplatz', 500, 1560, fitFont('😇 0 € → Ausbildungsplatz', 700, 46, 840), '#CDE6FF', ANG, 12);
  ctx.restore();
  flash(t, 41.8, 0.5);
}
function sceneDevil(t) {
  screenTransform(); const g = ctx.createRadialGradient(540, 1000, 50, 540, 1000, 1100); g.addColorStop(0, '#5A0818'); g.addColorStop(1, '#0A0206'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  const z = lerp(2.3, 2.7, lin(t, 43.5, 45.8)), v = V(540, 1620, 0, z); setV(v);
  spirit('d', 0, GY - 170, 1, t, { dir: -1, face: { smile: 1 }, wink: t > 44.9 && t < 45.4, yOff: Math.sin(t * 30) * 2 * (t > 44.6 ? 1 : 0), arms: J0 => [{ to: [J0.neck[0] - 30, J0.neck[1] + 60 + Math.sin(t * 14) * 4], bend: 1 }, { to: [J0.neck[0] - 40, J0.neck[1] + 56 - Math.sin(t * 14) * 4], bend: -1 }] });
  bubble(t, 43.75, 46.0, 540, 300, 'Nächstes Mal kriege ich dich. 😈', { col: DEV, px: 52, maxW: 760 });
  flash(t, 43.5, 0.6, '255,60,80');
}
function sceneEnd(t) {
  sky(0, H, 'night'); screenTransform();
  ctx.fillStyle = '#0C0B1B'; ctx.fillRect(0, 1050, W, 870);
  ctx.save(); ctx.strokeStyle = '#6F7BFF'; ctx.lineWidth = 5; ctx.shadowColor = '#6F7BFF'; ctx.shadowBlur = 18; ctx.beginPath(); ctx.moveTo(0, 1050); ctx.lineTo(W, 1050); ctx.stroke(); ctx.restore();
  ctx.fillStyle = 'rgba(255,255,255,0.15)'; for (let i = -4; i <= 4; i++) { ctx.beginPath(); ctx.moveTo(540 + i * 30, 1050); ctx.lineTo(540 + i * 420, 1920); ctx.lineTo(540 + i * 420 + 14, 1920); ctx.lineTo(540 + i * 30 + 2, 1050); ctx.fill(); }
  const tl = 46.35; let y, rot;
  if (t < tl) { const k = clamp((t - 45.8) / (tl - 45.8)); y = lerp(-250, 1290, easeIn(k)); rot = (1 - k) * 4; }
  else { const k = t - tl; y = 1290 - Math.max(0, Math.sin(Math.min(k / 0.3, 1) * Math.PI)) * 70 * Math.exp(-k * 2); rot = 0.12 * Math.exp(-k * 4) * Math.sin(k * 20); }
  const sh = clamp((y + 250) / 1540); ctx.save(); ctx.fillStyle = `rgba(0,0,0,${0.5 * sh})`; ctx.beginPath(); ctx.ellipse(540, 1360, 130 * sh, 22 * sh, 0, 0, 7); ctx.fill(); ctx.restore();
  if (t > tl) walletGlow(540, 1300, t, ss(t, tl, tl + 0.3), 280);
  drawWallet(540, y, rot, 6.5);
  if (t > 46.5) {
    const k = easeOutBack((t - 46.5) / 0.3); ctx.save(); ctx.translate(540, 520); ctx.scale(k, k);
    glowText('Jetzt bist DU dran. 👇', 0, 0, fitFont('Jetzt bist DU dran. 👇', 400, 96, 920, 'Neon'), '#FFFFFF', '#FFD23F', 32); ctx.restore();
  }
  if (t > 47.0) {
    const a = ss(t, 47.0, 47.2); ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = '#FFFFFF'; ctx.font = '110px ' + EMO; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('😇', 380, 720); ctx.fillText('😈', 700, 720);
    glowText('oder', 540, 720, '700 56px Fred', '#FFFFFF', '#FFFFFF', 8); ctx.restore();
  }
  flash(t, tl, 0.35);
}
// ================= main =================
const FRZ = 1;
function draw(t) {
  if (t >= 20.5) t -= 4;
  else if (t >= 16.5) { drawFreeze(t); return; }
  drawStory(t);
}
function drawFreeze(t) { screenTransform(); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; sceneFreeze(t); vign(); }
function vign() { screenTransform(); const g = ctx.createRadialGradient(W / 2, H / 2, 520, W / 2, H / 2, 1250); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.45)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }
function drawStory(t) {
  screenTransform(); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  ctx.fillStyle = '#070616'; ctx.fillRect(0, 0, W, H);
  if (t < 3.0) sceneHook(t);
  else if (t < 4.0) { sceneHook(3.0 - (t - 3.0) * 2.6); vhs(t); }
  else if (t < 9.5) { sceneStreet(t, false); walletCard(t); flash(t, 4.0, 0.8); }
  else if (t < 16.5) sceneFreeze(t);
  else if (t < 40) scenePanels(t);
  else if (t < 43.5) { sceneScales(t); flash(t, 40.0, 0.7); }
  else if (t < 45.8) sceneDevil(t);
  else sceneEnd(t);
  screenTransform();
  const g = ctx.createRadialGradient(W / 2, H / 2, 520, W / 2, H / 2, 1250); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.45)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}
window.draw = draw; window.STEPLOG = STEPLOG;
