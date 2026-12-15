// Chef & Kevin – "WIR MÜSSEN ALLE SPAREN!" – 2D-Animation, gezeichnet auf <canvas> (1080x1920).
// Alle Figuren werden von denselben Funktionen gezeichnet -> in jeder Einstellung identisch.
/* global TL */
const W = 1080, H = 1920;
const cv = document.getElementById('c');
const ctx = cv.getContext('2d');

// ------------------------------------------------------------------ helpers
const clamp = (x, a = 0, b = 1) => Math.min(Math.max(x, a), b);
const lerp = (a, b, t) => a + (b - a) * t;
const eo = x => 1 - Math.pow(1 - clamp(x), 3);
const ei = x => Math.pow(clamp(x), 3);
const eio = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const eback = (x, s = 1.8) => { x = clamp(x) - 1; return 1 + (s + 1) * x * x * x + s * x * x; };
const seg = (t, a, b) => clamp((t - a) / (b - a));
function rr(c, x, y, w, h, r) { c.beginPath(); c.roundRect(x, y, w, h, r); }
function ell(c, x, y, rx, ry, rot = 0) { c.beginPath(); c.ellipse(x, y, Math.max(rx, 0.01), Math.max(ry, 0.01), rot, 0, Math.PI * 2); }
function mkCanvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
// deterministic pseudo random
function hash(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
function noise1(t, seed = 0) { const i = Math.floor(t), f = t - i; const a = hash(i + seed * 97), b = hash(i + 1 + seed * 97); return lerp(a, b, eio(f)) * 2 - 1; }

const L = {}; TL.lines.forEach(l => (L[l.id] = l));
const FPS = TL.fps;
function env(spk, t) { const f = Math.round(t * FPS); const a = TL.env[spk]; return a[clamp(f, 0, a.length - 1)] || 0; }
function beat(spk, t) {
  let b = 0;
  for (const l of TL.lines) { if (l.speaker !== spk || t < l.start - 0.1 || t > l.end + 0.6) continue;
    for (const w of l.words) { const d = t - w.start + 0.04; if (d < 0) continue;
      const amp = clamp(0.45 + (w.text.length - 3) * 0.09, 0.4, 1);
      b = Math.max(b, amp * Math.sin(Math.min(d / 0.09, 1) * Math.PI / 2) * Math.exp(-Math.max(0, d - 0.09) / 0.2)); } }
  return b;
}
function speaking(spk, t) { return TL.lines.some(l => l.speaker === spk && t >= l.start - 0.02 && t <= l.end + 0.02); }

// ------------------------------------------------------------------ palette
const P = {
  chefSkin: '#E8B590', chefShade: '#D09572', chefHair: '#2A2420', chefGrey: '#6E6863',
  shirtW: '#F6F6F3', shirtWShade: '#D9DCE1', tie: '#1D2742', tieShade: '#141B30', chefPants: '#2A2B33',
  empSkin: '#DDA67F', empShade: '#C48862', empHair: '#6A4227', empHairHi: '#86593A',
  shirtB: '#8DB2D8', shirtBShade: '#7097C0', empPants: '#343F58', empShoe: '#4A3223', jacket: '#4E5B3C', jacketShade: '#3C4730',
  lip: '#9C4F45', mouth: '#3B1716', teeth: '#FBF8F2', tongue: '#C8605A',
  eyeW: '#FBFBF8', iris: '#4B3426', dark: '#1E1A1A',
};

// ------------------------------------------------------------------ fonts / text
function fitText(c, txt, font, maxW) { c.font = font; return c.measureText(txt).width <= maxW; }

// ================================================================== CHARACTERS
// local coordinates: (0,0) = neck base; up = negative y. Head centre at (0,-175).
const CHAR = {
  chef: { skin: P.chefSkin, shade: P.chefShade, hw: 104, chinY: 122, jaw: 0.72, eyeSep: 43, brow: 15, hair: P.chefHair,
          sw: 168, waist: 150, shirt: P.shirtW, shirtShade: P.shirtWShade, pants: P.chefPants, shoe: '#151515' },
  mit:  { skin: P.empSkin, shade: P.empShade, hw: 93, chinY: 114, jaw: 0.52, eyeSep: 39, brow: 11, hair: P.empHair,
          sw: 150, waist: 118, shirt: P.shirtB, shirtShade: P.shirtBShade, pants: P.empPants, shoe: P.empShoe },
};
const HCY = -152; // head centre y (kurzer, kräftiger Hals)

function headPath(c, ch) {
  const hw = ch.hw, top = HCY - 128, chin = HCY + ch.chinY, j = ch.jaw;
  c.beginPath();
  c.moveTo(0, top);
  c.bezierCurveTo(hw * 0.95, top, hw * 1.02, HCY - 60, hw, HCY + 5);
  c.bezierCurveTo(hw * 0.98, HCY + 70, hw * (j + 0.12), chin, 0, chin);
  c.bezierCurveTo(-hw * (j + 0.12), chin, -hw * 0.98, HCY + 70, -hw, HCY + 5);
  c.bezierCurveTo(-hw * 1.02, HCY - 60, -hw * 0.95, top, 0, top);
  c.closePath();
}

function drawEye(c, ch, x, y, E, side) {
  const ry = 15 * E.eyeOpen, rx = 21;
  // socket shade
  ell(c, x, y + 1, rx + 5, ry + 6); c.fillStyle = ch.shade; c.globalAlpha = 0.14; c.fill(); c.globalAlpha = 1;
  c.save();
  ell(c, x, y, rx, ry); c.fillStyle = P.eyeW; c.fill(); c.clip();
  const px = x + E.px * 9, py = y + E.py * 6;
  ell(c, px, py, 10.5 * E.pupil, 10.5 * E.pupil); c.fillStyle = P.iris; c.fill();
  ell(c, px, py, 5.5 * E.pupil, 5.5 * E.pupil); c.fillStyle = '#120c0a'; c.fill();
  ell(c, px + 3.5 * E.pupil, py - 3.5 * E.pupil, 2.6 * E.pupil, 2.6 * E.pupil); c.fillStyle = '#fff'; c.fill();
  if (E.sparkle) { c.globalAlpha = E.sparkle; ell(c, px - 4 * E.pupil, py + 4 * E.pupil, 1.8 * E.pupil, 1.8 * E.pupil); c.fill(); ell(c, px + 6, py + 1, 1.3 * E.pupil, 1.3 * E.pupil); c.fill(); c.globalAlpha = 1; }
  // upper lid
  const lid = clamp(E.lid + (side < 0 ? E.lidL : E.lidR));
  const ly = y - ry + 2 * ry * lid;
  c.fillStyle = ch.skin; c.fillRect(x - rx - 2, y - ry - 4, rx * 2 + 4, ly - (y - ry - 4));
  c.restore();
  // lash line
  c.lineCap = 'round'; c.strokeStyle = '#2b1d18'; c.lineWidth = 4.2;
  c.beginPath();
  if (lid < 0.06) { c.ellipse(x, y, rx, Math.max(ry, 0.5), 0, Math.PI * 1.05, Math.PI * 1.95); }
  else { c.moveTo(x - rx - 1, Math.min(ly, y + ry * 0.2)); c.quadraticCurveTo(x, ly + (lid > 0.9 ? 3 : -2), x + rx + 1, Math.min(ly, y + ry * 0.2)); }
  c.stroke();
  if (lid > 0.9) return;
}

function drawBrow(c, ch, x, y, ang, side, raise) {
  // ang>0 = angry (inner end down). side -1 = left brow on screen
  const len = 25, innerX = x - side * len, outerX = x + side * len;
  const iy = y - raise + ang * 11, oy = y - raise - ang * 5 - 2;
  c.strokeStyle = ch.hair; c.lineCap = 'round'; c.lineWidth = ch.brow;
  c.beginPath(); c.moveTo(innerX, iy); c.quadraticCurveTo(x, Math.min(iy, oy) - 7, outerX, oy + 4); c.stroke();
}

function drawMouth(c, ch, x, y, w, M) {
  const open = M.open, sm = M.smile, as = M.smirk || 0;
  const lx = x - w / 2, rx = x + w / 2;
  const ly = y - sm * 9 + as * 7, ryy = y - sm * 9 - as * 7;
  if (open < 0.06) {
    c.strokeStyle = P.lip; c.lineWidth = 6.5; c.lineCap = 'round';
    c.beginPath(); c.moveTo(lx, ly); c.quadraticCurveTo(x, y + sm * 13 - (M.frown || 0) * 18, rx, ryy); c.stroke();
    if (sm > 0.5) { // dimples
      c.lineWidth = 3.5; c.strokeStyle = ch.shade;
      c.beginPath(); c.arc(rx + 4, ryy + 2, 7, -0.9, 0.9); c.stroke();
      if (as < 0.5) { c.beginPath(); c.arc(lx - 4, ly + 2, 7, Math.PI - 0.9, Math.PI + 0.9); c.stroke(); }
    }
    return;
  }
  const h = 6 + open * (M.tall || 40);
  const ww = w * (M.wide || 1) * (0.92 + 0.12 * open);
  const l2 = x - ww / 2, r2 = x + ww / 2;
  const mpath = () => {
    c.beginPath();
    c.moveTo(l2, ly);
    c.quadraticCurveTo(x, y - 4 - open * 4 + sm * 6, r2, ryy);
    c.quadraticCurveTo(r2 - 2, ryy + h * 0.75, x, y + h + sm * 4);
    c.quadraticCurveTo(l2 + 2, ly + h * 0.75, l2, ly);
    c.closePath();
  };
  mpath(); c.fillStyle = P.mouth; c.fill();
  c.save(); mpath(); c.clip();
  c.fillStyle = P.teeth; c.fillRect(l2, y - 20, ww, 14 + open * 4 + sm * 4);
  ell(c, x, y + h + 2, ww * 0.3, h * 0.32); c.fillStyle = P.tongue; c.fill();
  c.restore();
  mpath();
  c.strokeStyle = P.lip; c.lineWidth = 4.5; c.lineJoin = 'round'; c.stroke();
}

function drawHair(c, who, ch) {
  const hw = ch.hw;
  if (ch.style) return drawKollegeHair(c, ch);
  if (who === 'chef') {
    // grey sides
    c.fillStyle = P.chefGrey;
    for (const s of [-1, 1]) {
      c.beginPath();
      c.moveTo(s * hw * 1.0, HCY - 2); c.quadraticCurveTo(s * hw * 1.07, HCY - 70, s * hw * 0.78, HCY - 104);
      c.lineTo(s * hw * 0.66, HCY - 88); c.quadraticCurveTo(s * hw * 0.88, HCY - 50, s * hw * 0.88, HCY - 4); c.closePath(); c.fill(); c.lineWidth = 4.5; c.strokeStyle = INK; c.stroke();
    }
    // receding dark top (M hairline)
    c.fillStyle = ch.hair;
    c.beginPath();
    c.moveTo(-hw * 0.92, HCY - 62);
    c.bezierCurveTo(-hw * 0.98, HCY - 150, hw * 0.98, HCY - 150, hw * 0.92, HCY - 62);
    c.quadraticCurveTo(hw * 0.75, HCY - 92, hw * 0.48, HCY - 86);   // right temple recess
    c.quadraticCurveTo(hw * 0.25, HCY - 108, 0, HCY - 100);          // widow's peak
    c.quadraticCurveTo(-hw * 0.25, HCY - 108, -hw * 0.48, HCY - 86);
    c.quadraticCurveTo(-hw * 0.75, HCY - 92, -hw * 0.92, HCY - 62);
    c.closePath(); c.fill(); c.lineWidth = 4.5; c.strokeStyle = INK; c.stroke();
    // comb lines
    c.strokeStyle = '#47403a'; c.lineWidth = 3; c.lineCap = 'round';
    for (let i = -2; i <= 2; i++) { c.beginPath(); c.moveTo(i * 22 - 10, HCY - 112); c.quadraticCurveTo(i * 22 + 18, HCY - 128, i * 22 + 40, HCY - 120); c.stroke(); }
  } else {
    c.fillStyle = ch.hair;
    c.beginPath();
    c.moveTo(-hw * 1.0, HCY - 10);
    c.quadraticCurveTo(-hw * 1.1, HCY - 120, -hw * 0.3, HCY - 150);
    c.quadraticCurveTo(hw * 0.45, HCY - 175, hw * 0.95, HCY - 120);   // quiff
    c.quadraticCurveTo(hw * 1.12, HCY - 70, hw * 1.0, HCY - 10);
    c.lineTo(hw * 0.9, HCY - 12);
    c.quadraticCurveTo(hw * 0.9, HCY - 70, hw * 0.62, HCY - 92);
    c.quadraticCurveTo(hw * 0.1, HCY - 78, -hw * 0.45, HCY - 98);     // fringe swept
    c.quadraticCurveTo(-hw * 0.88, HCY - 80, -hw * 0.9, HCY - 12);
    c.closePath(); c.fill(); c.lineWidth = 4.5; c.strokeStyle = INK; c.stroke();
    c.strokeStyle = P.empHairHi; c.lineWidth = 4; c.lineCap = 'round';
    for (let i = 0; i < 4; i++) { c.beginPath(); c.moveTo(-50 + i * 30, HCY - 110 - i * 6); c.quadraticCurveTo(-20 + i * 30, HCY - 150 - i * 3, 30 + i * 28, HCY - 140 - i * 2); c.stroke(); }
  }
}

function drawHead(c, who, E, t) {
  const ch = CHAR[who];
  const turn = E.turn || 0;
  const fx = turn * 24;
  // neck
  rr(c, -46, -70, 92, 92, 26); fs(c, ch.shade, 4.5);
  c.fillStyle = 'rgba(0,0,0,0.10)'; ell(c, 0, -46, 46, 18); c.fill();
  if (ch.style) drawKollegeHairBack(c, ch);
  // ears
  for (const s of [-1, 1]) {
    const ex = s * ch.hw * 0.98 - turn * 10;
    ell(c, ex, HCY + 8, 18, 30); fs(c, ch.skin, 4.5);
    ell(c, ex + s * 2, HCY + 8, 9, 18); c.fillStyle = ch.shade; c.fill();
  }
  // head
  headPath(c, ch); fs(c, ch.skin, 5.5);
  c.save(); headPath(c, ch); c.clip();
  // side shading
  c.fillStyle = ch.shade; c.globalAlpha = 0.5;
  ell(c, -turn * 70 - ch.hw * 0.95 * (turn >= 0 ? 1 : -1), HCY + 20, ch.hw * 0.45, 190); c.fill();
  c.globalAlpha = 1;
  if (who !== 'chef') { // stubble

  } else { // jowls / double chin
    c.strokeStyle = ch.shade; c.lineWidth = 5; c.lineCap = 'round';
    c.beginPath(); c.arc(fx * 0.5, HCY + ch.chinY - 46, 44, 0.35, Math.PI - 0.35); c.stroke();
  }
  c.restore();
  drawHair(c, who, ch);
  // eyes
  const ey = HCY - 4;
  for (const s of [-1, 1]) drawEye(c, ch, fx + s * ch.eyeSep, ey, E, s);
  if (who !== 'chef') { c.fillStyle = 'rgba(230,120,100,0.16)'; for (const s of [-1, 1]) { ell(c, fx + s * 62, ey + 44, 24, 13); c.fill(); } }
  if (E.tired) { // tired under-eye lines
    c.strokeStyle = ch.shade; c.lineWidth = 3.5; c.lineCap = 'round';
    for (const s of [-1, 1]) { c.beginPath(); c.arc(fx + s * ch.eyeSep, ey + 8, 19, 0.45, Math.PI - 0.45); c.stroke(); }
  }
  // brows
  const by = ey - 36;
  drawBrow(c, ch, fx - ch.eyeSep, by, E.browL ?? E.brow, -1, (E.raiseL || 0) + (E.raise || 0));
  drawBrow(c, ch, fx + ch.eyeSep, by, E.browR ?? E.brow, 1, (E.raiseR || 0) + (E.raise || 0));
  if (ch.glasses) { c.strokeStyle = '#1d1d22'; c.lineWidth = 5; for (const sd of [-1, 1]) { rr(c, fx + sd * ch.eyeSep - 29, ey - 22, 58, 42, 12); c.stroke(); }
    c.beginPath(); c.moveTo(fx - ch.eyeSep + 29, ey - 6); c.lineTo(fx + ch.eyeSep - 29, ey - 6); c.stroke(); }
  if ((E.vein || 0) > 0) { // pochende Zornesader
    const p = E.vein * (1 + 0.14 * Math.sin((E.t || 0) * 16));
    c.save(); c.translate(fx + 58, HCY - 92); c.scale(p, p); c.strokeStyle = '#D72B2B'; c.lineWidth = 7; c.lineCap = 'round';
    for (let i = 0; i < 4; i++) { c.save(); c.rotate(i * Math.PI / 2); c.beginPath(); c.moveTo(5, -19); c.quadraticCurveTo(5, -5, 19, -5); c.stroke(); c.restore(); }
    c.restore();
  }
  if ((E.blush || 0) > 0) { // peinlich berührt
    c.globalAlpha = clamp(E.blush);
    for (const s of [-1, 1]) { ell(c, fx + s * 64, ey + 46, 32, 16); c.fillStyle = 'rgba(240,90,105,0.5)'; c.fill();
      c.strokeStyle = 'rgba(200,60,80,0.7)'; c.lineWidth = 3; c.lineCap = 'round'; c.beginPath();
      for (let i = -1; i <= 1; i++) { c.moveTo(fx + s * 64 + i * 13 - 4, ey + 52); c.lineTo(fx + s * 64 + i * 13 + 4, ey + 40); } c.stroke(); }
    c.globalAlpha = 1;
  }
  // forehead wrinkles when raising
  const rz = Math.max(E.raise || 0, E.raiseL || 0, E.raiseR || 0);
  if (who === 'chef' && rz > 6) {
    c.strokeStyle = ch.shade; c.lineWidth = 3.5; c.globalAlpha = clamp((rz - 6) / 10);
    for (let i = 0; i < 2; i++) { c.beginPath(); c.moveTo(fx - 38, HCY - 70 - i * 13); c.quadraticCurveTo(fx, HCY - 78 - i * 13, fx + 38, HCY - 70 - i * 13); c.stroke(); }
    c.globalAlpha = 1;
  }
  if (who === 'chef' && (E.brow || 0) > 0.6) { // angry frown lines
    c.strokeStyle = ch.shade; c.lineWidth = 3.5;
    c.beginPath(); c.moveTo(fx - 7, by + 4); c.lineTo(fx - 4, by + 20); c.moveTo(fx + 7, by + 4); c.lineTo(fx + 4, by + 20); c.stroke();
  }
  if (E.shades > 0) { // Sonnenbrille (Malle!)
    const k = E.shades, oy = (1 - k) * -120;
    c.save(); c.globalAlpha = Math.min(1, k * 2); c.translate(0, oy);
    c.strokeStyle = '#111'; c.lineWidth = 8; c.beginPath(); c.moveTo(fx - ch.eyeSep - 30, ey - 6); c.lineTo(fx + ch.eyeSep + 30, ey - 6); c.stroke();
    for (const sd of [-1, 1]) { c.fillStyle = '#15181D'; rr(c, fx + sd * ch.eyeSep - 31, ey - 22, 62, 44, 14); c.fill();
      c.fillStyle = 'rgba(120,200,255,0.55)'; c.beginPath(); c.moveTo(fx + sd * ch.eyeSep - 20, ey - 14); c.lineTo(fx + sd * ch.eyeSep - 6, ey - 14); c.lineTo(fx + sd * ch.eyeSep - 22, ey + 10); c.closePath(); c.fill(); }
    c.restore();
  }
  // nose
  const nx = fx + turn * 12, ny = HCY + 30;
  c.fillStyle = ch.shade;
  const nw = who === 'chef' ? 20 : 16;
  c.beginPath(); c.moveTo(nx - 3 + turn * 4, ny - 46); c.quadraticCurveTo(nx + nw * 0.3 + turn * 8, ny - 18, nx + nw * (0.7 + turn * 0.3), ny + 4);
  c.lineTo(nx - 2, ny + 6); c.closePath(); c.globalAlpha = 0.55; c.fill(); c.globalAlpha = 1;
  ell(c, nx, ny + 4, nw, 11); c.fillStyle = ch.shade; c.fill();
  ell(c, nx + turn * 3, ny, nw * 0.8, 9); c.fillStyle = ch.skin; c.fill();
  if (who === 'chef') { ell(c, nx - 3, ny - 3, 5, 3); c.fillStyle = 'rgba(255,255,255,0.35)'; c.fill(); }
  // cheeks for anger / red face
  if ((E.red || 0) > 0) {
    c.save(); headPath(c, ch); c.clip();
    c.fillStyle = `rgba(220,60,50,${0.42 * E.red})`; c.fillRect(-200, HCY - 150, 400, 300);
    c.restore();
  }
  if ((E.pale || 0) > 0) { c.save(); headPath(c, ch); c.clip(); c.fillStyle = `rgba(215,232,225,${0.5 * E.pale})`; c.fillRect(-200, HCY - 160, 400, 320); c.restore(); }
  // nasolabial lines (age)
  if (who === 'chef') {
    c.strokeStyle = ch.shade; c.lineWidth = 3.5; c.lineCap = 'round';
    for (const s of [-1, 1]) { c.beginPath(); c.moveTo(nx + s * 30, ny + 8); c.quadraticCurveTo(nx + s * 44, ny + 34, nx + s * 42, ny + 54); c.stroke(); }
  }
  // mouth
  const mw = who === 'chef' ? 64 : 56;
  drawMouth(c, ch, fx + turn * 8, HCY + 76, mw, E.mouth);
}

// two-bone IK
function ik(sx, sy, hx, hy, U, F, bend) {
  let dx = hx - sx, dy = hy - sy, d = Math.hypot(dx, dy);
  d = Math.min(d, U + F - 0.5); d = Math.max(d, Math.abs(U - F) + 1);
  const a = Math.acos(clamp((U * U + d * d - F * F) / (2 * U * d), -1, 1));
  const base = Math.atan2(dy, dx) + bend * a;
  return [sx + Math.cos(base) * U, sy + Math.sin(base) * U];
}

const INK = 'rgba(36,24,20,0.92)';
function capsule(c, x, y, len, w, ang) {
  c.save(); c.translate(x, y); c.rotate(ang); rr(c, -w / 2, -w / 2, len + w, w, w / 2); c.restore();
}
function fs(c, fill, lw = 3.6) { c.fillStyle = fill; c.fill(); c.lineWidth = lw; c.strokeStyle = INK; c.stroke(); }
// ================================================================== HANDS v2
// Wrist at origin, hand points along +x, thumb side = -y. Parts are outlined first, then filled
// (one clean silhouette); fingers lie close together and taper; thumb is thick at the base.
function fingerPath(c, x, y, len, w0, w1, a) {
  c.save(); c.translate(x, y); c.rotate(a);
  c.beginPath(); c.moveTo(0, -w0 / 2); c.lineTo(len, -w1 / 2); c.arc(len, 0, w1 / 2, -Math.PI / 2, Math.PI / 2); c.lineTo(0, w0 / 2); c.arc(0, 0, w0 / 2, Math.PI / 2, Math.PI * 1.5);
  c.restore();
}
function handV2Parts(kind, curl = 0) {
  const P2 = [], det = [];
  const F = (x, y, len, w0, w1, a) => P2.push(c => fingerPath(c, x, y, len, w0, w1, a));
  const R = (x, y, w, h, r) => P2.push(c => rr(c, x, y, w, h, r));
  if (kind === 'open') {
    R(-2, -30, 56, 60, 25);                                                   // palm
    const Y = [-20, -6.7, 6.7, 20], Ln = [27, 32, 30, 22], A = [-0.08, -0.025, 0.03, 0.1];
    for (let i = 0; i < 4; i++) { const l = Ln[i] * (1 - curl * 0.45); F(43, Y[i], l, 17, 14, A[i] + curl * 0.5); det.push([43, Y[i], l, A[i] + curl * 0.5]); }
    F(15, -23, 24, 21, 16, -0.8);                                              // thumb
    return { P2, det, palm: true };
  }
  if (kind === 'relaxed') {
    R(-2, -29, 56, 58, 24);
    const Y = [-18, -6, 6, 17], Ln = [28, 33, 31, 24];
    for (let i = 0; i < 4; i++) { F(44, Y[i], Ln[i], 16, 13, 0.18 + i * 0.05); det.push([44, Y[i], Ln[i], 0.18 + i * 0.05]); }
    F(18, -22, 22, 19, 15, -0.45);
    return { P2, det };
  }
  // fist / point
  R(-2, -31, 58, 62, 27);
  R(40, -30, 26, 60, 13);                                                     // curled fingers
  if (kind === 'point') { F(48, -22, 40, 17, 14, -0.04); det.push([48, -22, 40, -0.04]); }
  F(14, -20, 34, 19, 15, kind === 'point' ? -0.05 : 0.12);                    // thumb across / tucked
  return { P2, det, knuckles: kind === 'point' ? [-6, 8] : [-16, -1, 14] };
}
function drawHand(c, ch, x, y, kind, dir, flip = 1, curl = 0) {
  if (kind === 'palm') kind = 'open';
  const hs = ch !== CHAR.chef ? 1.16 : 1.22;
  c.save(); c.translate(x, y); c.rotate(dir); c.scale(hs, flip * hs);
  c.lineJoin = 'round'; c.lineCap = 'round';
  const H = handV2Parts(kind, curl);
  c.strokeStyle = INK; c.lineWidth = 7.5;
  for (const f of H.P2) { f(c); c.stroke(); }
  c.fillStyle = ch.skin;
  for (const f of H.P2) { f(c); c.fill(); }
  // shading: lower edge + soft highlight
  c.save(); c.beginPath(); for (const f of H.P2) f(c); c.clip();
  c.fillStyle = ch.shade; c.globalAlpha = 0.55; ell(c, 30, 36, 80, 16); c.fill();
  c.fillStyle = '#fff'; c.globalAlpha = 0.16; ell(c, 26, -16, 26, 8); c.fill();
  c.restore();
  // finger separations
  c.strokeStyle = 'rgba(70,35,25,0.55)'; c.lineWidth = 2.4;
  for (let i = 1; i < H.det.length; i++) {
    const [fx, fy, len, a] = H.det[i], [, gy, , b] = H.det[i - 1];
    const my = (fy + gy) / 2, aa = (a + b) / 2;
    c.beginPath(); c.moveTo(fx + 2, my); c.lineTo(fx + Math.cos(aa) * len * 0.7, my + Math.sin(aa) * len * 0.7); c.stroke();
  }
  if (H.knuckles) for (const ky of H.knuckles) { c.beginPath(); c.moveTo(48, ky); c.lineTo(64, ky); c.stroke(); }
  if (H.palm) { c.strokeStyle = 'rgba(150,80,60,0.35)'; c.lineWidth = 2.6; c.beginPath(); c.arc(24, 6, 16, -1.3, 0.8); c.stroke(); }
  c.restore();
}

// Close-up arm: elbow sits below the frame, forearm rises to the hand.
function drawArmCU(c, who, ch, side, A) {
  const sh = [side * ch.sw * 0.80, 56];
  const [hx, hy] = A.h;
  const el = A.el || [side * 205 + (hx - side * 205) * 0.18, 265];
  const sleeve = ch.shirt;
  const hose = (a, b, w0, w1, col, t0 = 0, t1 = 1, bend = 0) => {
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const cp = [(a[0] + b[0]) / 2 - (b[1] - a[1]) / d * bend, (a[1] + b[1]) / 2 + (b[0] - a[0]) / d * bend];
    hosePath(c, a, b, cp, t0, t1, w0, w1); c.fillStyle = col; c.fill(); c.lineWidth = 4.5; c.strokeStyle = INK; c.lineJoin = 'round'; c.stroke();
  };
  hose(sh, el, 62, 58, sleeve, 0, 1, side * 6);                               // upper arm along the body
  const dir = Math.atan2(hy - el[1], hx - el[0]);
  const wr = [hx - Math.cos(dir) * 4, hy - Math.sin(dir) * 4];
  if (who !== 'chef') {
    hose(el, wr, 58, 46, ch.skin, 0.3, 1);
    hose(el, wr, 66, 62, sleeve, 0, 0.42);
    hose(el, wr, 72, 70, P.shirtBShade, 0.32, 0.44);                           // rolled cuff
    drawHand(c, ch, hx, hy, A.kind || 'open', dir + (A.rot || 0), A.flip ?? side, A.curl || 0);
  } else {
    drawHand(c, ch, hx, hy, A.kind || 'open', dir + (A.rot || 0), A.flip ?? side, A.curl || 0);
    hose(el, wr, 64, 52, sleeve, 0, 0.9);
    hose(el, wr, 58, 58, ch.shirtShade, 0.83, 0.93);                           // shirt cuff
  }
}
function smoothArms(fn0, t) {
  const fn = tt => { const A = Object.assign({}, fn0(tt) || {}); if (!A.l) A.l = restArm(-1); if (!A.r) A.r = restArm(1); return A; };
  const cur = fn(t);
  const N = 14, dt = 1 / 60, tau = 0.075;
  const avg = (tt) => {
    const out = {};
    for (const key of ['l', 'r']) {
      if (!cur[key]) continue;
      let sx = 0, sy = 0, sr = 0, sc = 0, sw = 0;
      for (let i = 0; i < N; i++) {
        const A = fn(tt - i * dt)[key];
        const w = Math.exp(-i * dt / tau);
        sx += A.h[0] * w; sy += A.h[1] * w; sr += (A.rot || 0) * w; sc += (A.curl || 0) * w; sw += w;
      }
      out[key] = { x: sx / sw, y: sy / sw, rot: sr / sw, curl: sc / sw };
    }
    return out;
  };
  const a = avg(t), p = avg(t - 1 / 30);
  for (const key of ['l', 'r']) {
    if (!cur[key]) continue;
    const sd = key === 'l' ? -1 : 1, A = cur[key];
    const vx = (a[key].x - p[key].x) * 30, vy = (a[key].y - p[key].y) * 30;
    const idle = [noise1(t * 0.7, 11 + sd) * 5, noise1(t * 0.6, 21 + sd) * 6];
    A.h = [a[key].x + idle[0], a[key].y + idle[1]];
    // wrist trails the motion: hand tips against the direction of travel
    A.rot = a[key].rot + clamp(-vx * 0.0006 + vy * 0.0004 * sd, -0.3, 0.3) + noise1(t * 0.9, 31 + sd) * 0.04;
    A.curl = a[key].curl;
  }
  return cur;
}
const REST = side => [side * 178, 168];
function restArm(side) { return { cu: true, h: REST(side), kind: 'open', rot: side * 0.12, el: [side * 222, 255] }; }
function cuArm(side, k, hand, kind, lift = 0, extra = {}) {
  const rest = REST(side);
  return Object.assign({ cu: true, h: [lerp(rest[0], hand[0], k), lerp(rest[1], hand[1], k) - lift], kind }, extra);
}

function limb(c, pts, w, col) {
  c.lineCap = 'round'; c.lineJoin = 'round';
  c.strokeStyle = INK; c.lineWidth = w + 8; c.beginPath(); c.moveTo(pts[0][0], pts[0][1]); for (const p of pts.slice(1)) c.lineTo(p[0], p[1]); c.stroke();
  c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(pts[0][0], pts[0][1]); for (const p of pts.slice(1)) c.lineTo(p[0], p[1]); c.stroke();
}

// ---------------------------------------------------------------- rubber-hose arms
function qpt(a, b, cp, t) { const u = 1 - t; return [u * u * a[0] + 2 * u * t * cp[0] + t * t * b[0], u * u * a[1] + 2 * u * t * cp[1] + t * t * b[1]]; }
function hosePath(c, a, b, cp, t0, t1, w0, w1) {
  const N = 18, Lp = [], Rp = [];
  for (let i = 0; i <= N; i++) {
    const t = lerp(t0, t1, i / N), p = qpt(a, b, cp, t);
    const p2 = qpt(a, b, cp, Math.min(1, t + 0.01)), p1 = qpt(a, b, cp, Math.max(0, t - 0.01));
    let tx = p2[0] - p1[0], ty = p2[1] - p1[1]; const n = Math.hypot(tx, ty) || 1; tx /= n; ty /= n;
    const w = lerp(w0, w1, (t - t0) / Math.max(1e-6, t1 - t0)) / 2;
    Lp.push([p[0] - ty * w, p[1] + tx * w]); Rp.push([p[0] + ty * w, p[1] - tx * w]);
  }
  c.beginPath(); c.moveTo(Lp[0][0], Lp[0][1]);
  for (const q of Lp) c.lineTo(q[0], q[1]);
  const e = qpt(a, b, cp, t1), e2 = qpt(a, b, cp, t1 - 0.01);
  const ang = Math.atan2(e[1] - e2[1], e[0] - e2[0]);
  c.arc(e[0], e[1], w1 / 2, ang + Math.PI / 2, ang - Math.PI / 2, true);
  for (let i = Rp.length - 1; i >= 0; i--) c.lineTo(Rp[i][0], Rp[i][1]);
  const s0 = qpt(a, b, cp, t0), s1 = qpt(a, b, cp, t0 + 0.01);
  const a0 = Math.atan2(s1[1] - s0[1], s1[0] - s0[0]);
  c.arc(s0[0], s0[1], w0 / 2, a0 - Math.PI / 2, a0 + Math.PI / 2, true);
  c.closePath();
}
function drawArm(c, who, ch, side, A) {
  const S0 = [side * ch.sw * 0.80, 58];
  const [hx, hy] = A.h;
  const d = Math.hypot(hx - S0[0], hy - S0[1]) || 1;
  const Lr = Math.max(d * 1.05, Math.min(185, d + 38));
  const bul = Math.sqrt(Math.max(0, Lr * Lr - d * d)) * 0.5 * (A.curl ?? 1);
  let nx = -(hy - S0[1]) / d, ny = (hx - S0[0]) / d;
  if (ny + 0.6 * side * nx < 0) { nx = -nx; ny = -ny; }
  if (A.inward) { nx = -nx; ny = -ny; }
  const cp = [(S0[0] + hx) / 2 + nx * bul, (S0[1] + hy) / 2 + ny * bul];
  const end = qpt(S0, [hx, hy], cp, 0.985), pre = qpt(S0, [hx, hy], cp, 0.94);
  const dir = Math.atan2(end[1] - pre[1], end[0] - pre[0]) + (A.rot || 0);
  // thumb towards the top of the screen
  const flip = A.flip ?? (Math.cos(dir) >= 0 ? 1 : -1);
  const sleeve = ch.shirt, W0 = 56, W1 = 40;
  const fill = (col, t0, t1, w0, w1) => { hosePath(c, S0, [hx, hy], cp, t0, t1, w0, w1); c.fillStyle = col; c.fill(); c.lineWidth = 4.5; c.strokeStyle = INK; c.lineJoin = 'round'; c.stroke(); };
  if (who !== 'chef') {
    fill(ch.skin, 0.36, 0.97, lerp(W0, W1, 0.36) - 6, W1 - 6);
    drawHand(c, ch, end[0], end[1], A.kind || 'relaxed', dir, flip);
    fill(sleeve, 0.0, 0.41, W0, lerp(W0, W1, 0.41));
    fill(ch.shirtShade, 0.34, 0.44, lerp(W0, W1, 0.36) + 6, lerp(W0, W1, 0.44) + 6);
  } else {
    drawHand(c, ch, end[0], end[1], A.kind || 'relaxed', dir, flip);
    fill(sleeve, 0.0, 0.9, W0, W1 + 4);
    fill(ch.shirtShade, 0.84, 0.92, W1 + 8, W1 + 8);
  }
}

function gArm(side, k, hand, kind, B = 0, flip) {
  const hx = lerp(side * 185, hand[0], k), hy = lerp(440, hand[1], k) - B;
  const el = [side * lerp(200, 205, k), Math.max(lerp(560, 228, k), hy + 70)];
  return { h: [hx, hy], el, kind, flip: flip ?? side };
}
function drawLegs(c, ch, G) {
  if (ch === CHAR.chef && !(G.amp > 0)) return drawChefLegs(c, ch, G);
  // hips at y=430; G.walk = phase (radians) or null, G.amp
  const hipY = 430, th = 240, sh = 235;
  for (const s of [-1, 1]) {
    const ph = (G.walk ?? 0) + (s > 0 ? Math.PI : 0);
    const amp = G.amp ?? 0;
    const a1 = Math.sin(ph) * 0.42 * amp;
    const knee = Math.max(0, -Math.cos(ph)) * 0.75 * amp;
    const big = false, hx = s * 50, kx = hx + Math.sin(a1) * th * (G.dir || 1), ky = hipY + Math.cos(a1) * th;
    const a2 = a1 - knee;
    const fx = kx + Math.sin(a2) * sh * (G.dir || 1), fy = ky + Math.cos(a2) * sh;
    limb(c, [[hx, hipY], [kx, ky], [fx, fy]], big ? 86 : 70, ch.pants);
    rr(c, fx - 34 + (G.dir || 1) * 16, fy + 2, 72, 30, 14); fs(c, ch.shoe);
  }
}

function drawTorso(c, who, ch, E) {
  const sw = ch.sw, wa = ch.waist;
  c.beginPath();
  c.moveTo(-40, -22);
  c.bezierCurveTo(-sw * 0.45, 0, -sw * 0.95, -2, -sw * 0.99, 80);
  c.lineTo(-wa * (who === 'chef' ? 1.08 : 1), 440);
  c.lineTo(wa * (who === 'chef' ? 1.08 : 1), 440);
  c.lineTo(sw * 0.99, 80);
  c.bezierCurveTo(sw * 0.95, -2, sw * 0.45, 0, 40, -22);
  c.closePath();
  c.fillStyle = ch.shirt; c.fill(); c.lineWidth = 5; c.strokeStyle = INK; c.stroke();
  c.save(); c.clip();
  c.fillStyle = ch.shirtShade; c.globalAlpha = 0.7;
  ell(c, -sw * 0.95, 260, 60, 260); c.fill(); c.globalAlpha = 1;
  if (who === 'chef') {
    ell(c, 0, 340, 150, 120); c.fillStyle = 'rgba(0,0,0,0.04)'; c.fill(); // belly
  }
  c.restore();
  if (who === 'chef') {
    // collar + tie
    c.fillStyle = P.tie;
    c.beginPath(); c.moveTo(-19, 10); c.lineTo(19, 10); c.lineTo(13, 46); c.lineTo(-13, 46); c.closePath(); c.fill();
    c.beginPath(); c.moveTo(-12, 46); c.lineTo(12, 46); c.lineTo(30, 300); c.lineTo(0, 338); c.lineTo(-30, 300); c.closePath(); c.fill();
    c.fillStyle = P.tieShade; c.beginPath(); c.moveTo(4, 54); c.lineTo(12, 46); c.lineTo(30, 300); c.lineTo(0, 338); c.closePath(); c.fill();
    c.fillStyle = '#fff';
    for (const s of [-1, 1]) { c.beginPath(); c.moveTo(s * 4, 8); c.lineTo(s * 44, -30); c.lineTo(s * 50, 30); c.lineTo(s * 16, 26); c.closePath(); c.fill();
      c.strokeStyle = INK; c.lineWidth = 3.5; c.stroke(); }
  } else {
    // open collar, V of skin, buttons, chest pocket
    c.fillStyle = ch.skin; c.beginPath(); c.moveTo(-36, -22); c.lineTo(36, -22); c.lineTo(0, 62); c.closePath(); c.fill();
    c.fillStyle = ch.shirtShade;
    for (const s of [-1, 1]) { c.beginPath(); c.moveTo(s * 34, -30); c.lineTo(s * 74, -14); c.lineTo(s * 56, 44); c.lineTo(s * 4, 66); c.closePath(); c.fill(); c.lineWidth = 3.5; c.strokeStyle = INK; c.stroke(); }
    c.fillStyle = '#e9eef5'; for (let i = 0; i < 5; i++) { ell(c, 2, 100 + i * 70, 4.5, 4.5); c.fill(); }
    c.strokeStyle = ch.shirtShade; c.lineWidth = 3; c.beginPath(); c.moveTo(2, 66); c.lineTo(2, 440); c.stroke();
    rr(c, 40, 120, 56, 62, 6); c.stroke();
    if (ch.uniform) { ell(c, 68, 146, 15, 15); c.fillStyle = '#F2A33A'; c.fill(); c.lineWidth = 3; c.strokeStyle = INK; c.stroke();
      c.fillStyle = '#fff'; c.font = '900 16px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('€', 68, 147); }
  }
}

function drawJacketHanging(c, x, y, s, swing = 0) {
  // jacket hanging from a point (x,y)
  c.save(); c.translate(x, y); c.rotate(swing); c.scale(s, s);
  c.fillStyle = P.jacket;
  c.beginPath(); c.moveTo(-20, 0); c.lineTo(20, 0); c.lineTo(95, 50); c.lineTo(110, 330); c.lineTo(-110, 330); c.lineTo(-95, 50); c.closePath(); c.fill();
  c.fillStyle = P.jacketShade; c.fillRect(-110, 300, 220, 30);
  c.beginPath(); c.moveTo(-20, 0); c.lineTo(0, 90); c.lineTo(20, 0); c.closePath(); c.fill();
  c.strokeStyle = P.jacketShade; c.lineWidth = 5; c.beginPath(); c.moveTo(0, 90); c.lineTo(0, 300); c.stroke();
  c.restore();
}

// Full character. S = {x,y,s, lean, tilt, bob, arms:{l,r}, legs, jacket, ...E}
function drawFace(c, who, E) {
  const ch = CHAR[who];
  const turn = E.turn || 0;
  const fx = turn * 24;
  // eyes
  const ey = HCY - 4;
  for (const s of [-1, 1]) drawEye(c, ch, fx + s * ch.eyeSep, ey, E, s);
  if (who !== 'chef') { c.fillStyle = 'rgba(230,120,100,0.16)'; for (const s of [-1, 1]) { ell(c, fx + s * 62, ey + 44, 24, 13); c.fill(); } }
  if (E.tired) { // tired under-eye lines
    c.strokeStyle = ch.shade; c.lineWidth = 3.5; c.lineCap = 'round';
    for (const s of [-1, 1]) { c.beginPath(); c.arc(fx + s * ch.eyeSep, ey + 8, 19, 0.45, Math.PI - 0.45); c.stroke(); }
  }
  // brows
  const by = ey - 36;
  drawBrow(c, ch, fx - ch.eyeSep, by, E.browL ?? E.brow, -1, (E.raiseL || 0) + (E.raise || 0));
  drawBrow(c, ch, fx + ch.eyeSep, by, E.browR ?? E.brow, 1, (E.raiseR || 0) + (E.raise || 0));
  // forehead wrinkles when raising
  const rz = Math.max(E.raise || 0, E.raiseL || 0, E.raiseR || 0);
  if (who === 'chef' && rz > 6) {
    c.strokeStyle = ch.shade; c.lineWidth = 3.5; c.globalAlpha = clamp((rz - 6) / 10);
    for (let i = 0; i < 2; i++) { c.beginPath(); c.moveTo(fx - 38, HCY - 70 - i * 13); c.quadraticCurveTo(fx, HCY - 78 - i * 13, fx + 38, HCY - 70 - i * 13); c.stroke(); }
    c.globalAlpha = 1;
  }
  if (who === 'chef' && (E.brow || 0) > 0.6) { // angry frown lines
    c.strokeStyle = ch.shade; c.lineWidth = 3.5;
    c.beginPath(); c.moveTo(fx - 7, by + 4); c.lineTo(fx - 4, by + 20); c.moveTo(fx + 7, by + 4); c.lineTo(fx + 4, by + 20); c.stroke();
  }
  // nose
  const nx = fx + turn * 12, ny = HCY + 30;
  c.fillStyle = ch.shade;
  const nw = who === 'chef' ? 20 : 16;
  c.beginPath(); c.moveTo(nx - 3 + turn * 4, ny - 46); c.quadraticCurveTo(nx + nw * 0.3 + turn * 8, ny - 18, nx + nw * (0.7 + turn * 0.3), ny + 4);
  c.lineTo(nx - 2, ny + 6); c.closePath(); c.globalAlpha = 0.55; c.fill(); c.globalAlpha = 1;
  ell(c, nx, ny + 4, nw, 11); c.fillStyle = ch.shade; c.fill();
  ell(c, nx + turn * 3, ny, nw * 0.8, 9); c.fillStyle = ch.skin; c.fill();
  if (who === 'chef') { ell(c, nx - 3, ny - 3, 5, 3); c.fillStyle = 'rgba(255,255,255,0.35)'; c.fill(); }
  // nasolabial lines (age)
  if (who === 'chef') {
    c.strokeStyle = ch.shade; c.lineWidth = 3.5; c.lineCap = 'round';
    for (const s of [-1, 1]) { c.beginPath(); c.moveTo(nx + s * 30, ny + 8); c.quadraticCurveTo(nx + s * 44, ny + 34, nx + s * 42, ny + 54); c.stroke(); }
  }
  if (who === 'chef') { // big boss moustache
    const mx = fx + turn * 8, my = HCY + 58;
    c.fillStyle = '#5E5752'; c.strokeStyle = INK; c.lineWidth = 4;
    c.beginPath(); c.moveTo(mx, my - 6);
    c.bezierCurveTo(mx + 20, my - 16, mx + 52, my - 10, mx + 60, my + 10);
    c.bezierCurveTo(mx + 40, my + 4, mx + 20, my + 8, mx, my + 4);
    c.bezierCurveTo(mx - 20, my + 8, mx - 40, my + 4, mx - 60, my + 10);
    c.bezierCurveTo(mx - 52, my - 10, mx - 20, my - 16, mx, my - 6);
    c.closePath(); c.fill(); c.stroke();
  }
  // mouth
  const mw = who === 'chef' ? 64 : 56;
  drawMouth(c, ch, fx + turn * 8, HCY + 76, mw, E.mouth);
}

// ================================================================== BEAN CHARACTERS (no arms, no hands)
const BEAN = {
  mit:  { top: -318, wTop: 136, wMid: 146, wBot: 140, bot: 440, collar: -22 },
  chef: { top: -315, wTop: 128, wMid: 150, wBot: 172, bot: 440, collar: -18 },
};
function beanPath(c, b) {
  const { top, wTop, wMid, wBot, bot } = b;
  c.beginPath();
  c.moveTo(0, top);
  c.bezierCurveTo(wTop * 0.8, top, wTop, top + 60, wTop, top + 150);
  c.bezierCurveTo(wTop, top + 260, wMid, 60, wMid, 160);
  c.bezierCurveTo(wMid, 300, wBot, bot - 70, wBot * 0.86, bot - 25);
  c.bezierCurveTo(wBot * 0.6, bot + 4, -wBot * 0.6, bot + 4, -wBot * 0.86, bot - 25);
  c.bezierCurveTo(-wBot, bot - 70, -wMid, 300, -wMid, 160);
  c.bezierCurveTo(-wMid, 60, -wTop, top + 260, -wTop, top + 150);
  c.bezierCurveTo(-wTop, top + 60, -wTop * 0.8, top, 0, top);
  c.closePath();
}
function collarCurve(c, b, x0 = -400, x1 = 400) {
  c.moveTo(x0, b.collar + 30); c.lineTo(-b.wMid * 1.4, b.collar + 30);
  c.quadraticCurveTo(0, b.collar - 34, b.wMid * 1.4, b.collar + 30); c.lineTo(x1, b.collar + 30);
}
function drawBeanHair(c, who, b) {
  c.lineJoin = 'round'; c.lineCap = 'round';
  if (who === 'mit') {
    c.fillStyle = P.empHair;
    c.beginPath();
    c.moveTo(-b.wTop - 4, b.top + 128);
    c.bezierCurveTo(-b.wTop - 10, b.top + 20, -60, b.top - 34, 10, b.top - 40);       // left side up to quiff
    c.bezierCurveTo(80, b.top - 46, 150, b.top - 10, b.wTop + 6, b.top + 120);         // quiff over to the right
    c.bezierCurveTo(b.wTop - 10, b.top + 100, 100, b.top + 70, 60, b.top + 76);        // right temple
    c.bezierCurveTo(30, b.top + 50, -10, b.top + 92, -40, b.top + 70);                 // fringe strands
    c.bezierCurveTo(-60, b.top + 100, -96, b.top + 84, -b.wTop - 4, b.top + 128);
    c.closePath(); c.fill(); c.lineWidth = 6; c.strokeStyle = INK; c.stroke();
    c.strokeStyle = P.empHairHi; c.lineWidth = 6;
    for (let i = 0; i < 3; i++) { c.beginPath(); c.moveTo(-70 + i * 45, b.top + 20 - i * 6); c.quadraticCurveTo(-30 + i * 45, b.top - 18 - i * 4, 20 + i * 45, b.top - 8 - i * 3); c.stroke(); }
  } else {
    // shiny bald top
    c.fillStyle = 'rgba(255,255,255,0.35)'; ell(c, -38, b.top + 42, 30, 14, -0.3); c.fill();
    // grey side hair
    c.fillStyle = '#9A948F'; c.strokeStyle = INK; c.lineWidth = 5;
    for (const sd of [-1, 1]) {
      c.beginPath();
      const x = sd * b.wTop;
      c.moveTo(x - sd * 4, b.top + 175);
      c.bezierCurveTo(x + sd * 22, b.top + 160, x + sd * 22, b.top + 120, x + sd * 6, b.top + 108);
      c.bezierCurveTo(x + sd * 16, b.top + 90, x + sd * 4, b.top + 66, x - sd * 14, b.top + 70);
      c.bezierCurveTo(x - sd * 22, b.top + 100, x - sd * 22, b.top + 150, x - sd * 4, b.top + 175);
      c.closePath(); c.fill(); c.stroke();
    }
    // three brave comb-over strands
    c.strokeStyle = '#6E6863'; c.lineWidth = 4;
    for (let i = 0; i < 3; i++) { c.beginPath(); c.moveTo(-70 + i * 8, b.top + 40 + i * 9); c.quadraticCurveTo(0, b.top - 8 + i * 9, 80 - i * 6, b.top + 44 + i * 9); c.stroke(); }
  }
}
function drawBeanClothes(c, who, b) {
  c.save(); beanPath(c, b); c.clip();
  // body clothes below the collar line
  c.beginPath(); collarCurve(c, b); c.lineTo(400, 600); c.lineTo(-400, 600); c.closePath();
  if (who === 'chef') {
    c.fillStyle = '#2E3A56'; c.fill();
    // white shirt V + red tie
    c.fillStyle = '#F6F6F3'; c.beginPath(); c.moveTo(-56, b.collar - 8); c.lineTo(56, b.collar - 8); c.lineTo(0, 190); c.closePath(); c.fill();
    c.fillStyle = '#C8322B'; c.beginPath(); c.moveTo(-13, b.collar + 4); c.lineTo(13, b.collar + 4); c.lineTo(9, b.collar + 26); c.lineTo(-9, b.collar + 26); c.closePath(); c.fill();
    c.beginPath(); c.moveTo(-9, b.collar + 26); c.lineTo(9, b.collar + 26); c.lineTo(20, 150); c.lineTo(0, 178); c.lineTo(-20, 150); c.closePath(); c.fill();
    c.strokeStyle = INK; c.lineWidth = 3.5; c.stroke();
    // lapels
    c.strokeStyle = '#1F283E'; c.lineWidth = 6;
    for (const sd of [-1, 1]) { c.beginPath(); c.moveTo(sd * 56, b.collar - 6); c.lineTo(sd * 16, 190); c.stroke(); }
    c.fillStyle = '#E8E8E4'; for (const sd of [-1, 1]) { rr(c, sd * 105 - 14, 100, 28, 10, 3); c.fill(); } // pocket square
    c.fillStyle = '#C9A84C'; for (let i = 0; i < 2; i++) { ell(c, 22, 230 + i * 60, 6, 6); c.fill(); }
  } else {
    c.fillStyle = P.shirtB; c.fill();
    c.fillStyle = P.shirtBShade; ell(c, b.wMid * 0.95, 260, 60, 260); c.fill();
    // collar points
    c.fillStyle = '#A7C5E4'; c.strokeStyle = INK; c.lineWidth = 4;
    for (const sd of [-1, 1]) { c.beginPath(); c.moveTo(0, b.collar - 2); c.lineTo(sd * 74, b.collar - 4); c.lineTo(sd * 52, b.collar + 52); c.closePath(); c.fill(); c.stroke(); }
    c.strokeStyle = P.shirtBShade; c.lineWidth = 4; c.beginPath(); c.moveTo(0, b.collar + 10); c.lineTo(0, 460); c.stroke();
    c.fillStyle = '#E9EEF5'; for (let i = 0; i < 4; i++) { ell(c, 0, 70 + i * 80, 6, 6); c.fill(); }
    c.strokeStyle = P.shirtBShade; c.lineWidth = 4; rr(c, 40, 80, 56, 60, 8); c.stroke();
  }
  // collar seam line
  c.beginPath(); c.moveTo(-b.wMid * 1.4, b.collar + 30); c.quadraticCurveTo(0, b.collar - 34, b.wMid * 1.4, b.collar + 30);
  c.strokeStyle = INK; c.lineWidth = 4.5; c.stroke();
  c.restore();
}
function drawBean(c, who, S) {
  const ch = CHAR[who], b = BEAN[who];
  const t = S.t ?? 0, br = Math.sin(t * 2.3 + (who === 'chef' ? 1 : 0));
  const bt = S.beat || 0;
  c.save();
  c.translate(S.x, S.y); c.scale(S.s, S.s);
  // feet (only when the whole figure is visible)
  if (S.legs) {
    const G = S.legs, amp = G.amp || 0;
    for (const sd of [-1, 1]) {
      const ph = (G.walk || 0) + (sd > 0 ? Math.PI : 0);
      const lift = amp ? Math.max(0, Math.sin(ph)) * 26 : 0, fwd = amp ? Math.cos(ph) * 26 * (G.dir || 1) : 0;
      ell(c, sd * 52 + fwd + (G.dir || 0) * 10, b.bot + 14 - lift, 46, 22); fs(c, who === 'chef' ? '#151515' : P.empShoe, 5);
    }
  }
  // whole body: lean + tilt around the bottom, squash & stretch on speech beats, breathing
  const lift = amp0(S);
  c.translate(0, b.bot + (S.bob || 0) - lift); c.rotate((S.lean || 0) + (S.tilt || 0) * 0.6);
  const sq = S.squash || 0;
  c.scale(1 - bt * 0.022 + br * 0.004 + sq * 0.08, 1 + bt * 0.035 + br * 0.008 - sq * 0.1);
  c.translate(0, -b.bot);
  // ears behind the bean
  for (const sd of [-1, 1]) {
    const ex = sd * (b.wTop + 2) - (S.turn || 0) * 12;
    ell(c, ex, b.top + 170, 20, 30); fs(c, ch.skin, 5);
    ell(c, ex + sd * 3, b.top + 170, 9, 17); c.fillStyle = ch.shade; c.fill();
  }
  beanPath(c, b); c.fillStyle = ch.skin; c.fill();
  c.save(); beanPath(c, b); c.clip();
  c.fillStyle = ch.shade; c.globalAlpha = 0.45; ell(c, -(S.turn || 0) * 60 - b.wMid * 1.0, 40, b.wMid * 0.42, 420); c.fill(); c.globalAlpha = 1;
  if ((S.red || 0) > 0) { c.fillStyle = `rgba(225,60,50,${0.32 * S.red})`; c.fillRect(-300, b.top - 10, 600, b.collar - b.top + 30); }
  if ((S.pale || 0) > 0) { c.fillStyle = `rgba(212,232,226,${0.55 * S.pale})`; c.fillRect(-300, b.top - 10, 600, b.collar - b.top + 30); }
  c.restore();
  drawBeanClothes(c, who, b);
  beanPath(c, b); c.lineWidth = 7; c.strokeStyle = INK; c.stroke();
  drawBeanHair(c, who, b);
  // face (re-uses the expression system)
  c.save(); c.translate((S.tilt || 0) * 30, -bt * 4); c.rotate((S.tilt || 0) * 0.5); c.scale(1.14, 1.14);
  drawFace(c, who, S);
  c.restore();
  c.restore();
}
function amp0(S) { return 0; }

function drawPersonRaw(c, who, S) {
  if (USE_BEAN) return drawBean(c, who, S);
  const ch = CHAR[who];
  c.save();
  c.translate(S.x, S.y); c.scale(S.s, S.s);
  if (S.legs && !S.onlyArms) drawLegs(c, ch, Object.assign({ lean: S.lean || 0 }, S.legs));
  c.translate(0, 430); c.rotate(S.lean || 0); c.translate(0, -430 + (S.bob || 0));
  if (S.jacketBack) { const j = S.jacketBack; drawJacketHanging(c, j[0], j[1], 0.9, 0.25); }
  // shadow arms behind (shade) if crossing
  const br = S.t !== undefined ? Math.sin(S.t * 2.3 + (who === 'chef' ? 1 : 0)) : 0;
  if (!S.onlyArms) {
  c.save(); c.translate(0, 440); c.scale(1 + br * 0.006, 1 + br * 0.012); c.translate(0, -440);
  drawTorso(c, who, ch, S);
  if (S.belt) drawBelt(c, ch);
  c.restore();
  }
  const bt = S.beat || 0;
  if (!S.onlyArms) { c.save(); c.translate(0, 4 - br * 2.5 - bt * 7); c.rotate((S.tilt || 0) + bt * 0.035 * (who === 'chef' ? 1 : -1)); c.scale(1.14, 1.14); drawHead(c, who, S, 0); c.restore(); }
  c.translate(0, -br * 2);
  if (S.prop) S.prop(c, -1);
  if (S.arms) for (const [sd, A] of [[-1, S.arms.l], [1, S.arms.r]]) { if (!A) continue; if (A.cu) drawArmCU(c, who, ch, sd, A); else drawArm(c, who, ch, sd, A); }
  c.restore();
}

const USE_BEAN = false;
let LAYER = null;
function drawPerson(c, who, S) {
  if (c !== ctx) return drawPersonRaw(c, who, S);
  if (!LAYER) LAYER = mkCanvas(W, H).getContext('2d');
  const L = LAYER;
  L.setTransform(1, 0, 0, 1, 0, 0); L.clearRect(0, 0, W, H);
  L.setTransform(c.getTransform());
  drawPersonRaw(L, who, S);
  // rim / key light from the window side + soft bottom falloff
  L.setTransform(1, 0, 0, 1, 0, 0);
  L.globalCompositeOperation = 'source-atop';
  let g = L.createLinearGradient(0, 0, W, 0);
  g.addColorStop(0, 'rgba(255,236,205,0.16)'); g.addColorStop(0.45, 'rgba(255,236,205,0)'); g.addColorStop(1, 'rgba(40,60,110,0.10)');
  L.fillStyle = g; L.fillRect(0, 0, W, H);
  L.globalCompositeOperation = 'source-over';
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0);
  const k = S.s;
  c.shadowColor = 'rgba(20,10,5,0.30)'; c.shadowBlur = 26 * k; c.shadowOffsetX = 14 * k; c.shadowOffsetY = 10 * k;
  c.drawImage(L.canvas, 0, 0);
  c.restore();
}

// ================================================================== EXPRESSIONS
function blink(t, seed) {
  // natural blinks every ~2.6-3.8s
  let k = 0.35 + hash(seed) * 1.5;
  while (k < 60) { const d = t - k; if (d >= 0 && d < 0.14) return Math.sin(d / 0.14 * Math.PI); k += 2.6 + hash(k * 7 + seed) * 1.4; }
  return 0;
}
function baseFace(who) {
  return { turn: 0, eyeOpen: 1, pupil: 1, px: 0, py: 0, lid: 0.25, lidL: 0, lidR: 0, brow: 0, raise: 0, raiseL: 0, raiseR: 0,
           mouth: { open: 0, smile: 0, smirk: 0, wide: 1, tall: 40 } };
}
function lipsync(F, who, t, k = 1) {
  if (!speaking(who, t)) return;
  const e = env(who, t) * k * 0.85;
  F.mouth.open = Math.max(F.mouth.open, e);
  F.mouth.wide = (F.mouth.wide || 1) * (0.9 + 0.2 * (0.5 + 0.5 * Math.sin(t * 23.0)));
}

// ================================================================== BACKGROUNDS (cached)
const BG = {};
function skyline(c, x0, y0, w, h, col1, col2) {
  const g = c.createLinearGradient(0, y0, 0, y0 + h); g.addColorStop(0, col1); g.addColorStop(1, col2);
  c.fillStyle = g; c.fillRect(x0, y0, w, h);
  let x = x0;
  let i = 0;
  while (x < x0 + w) {
    const bw = 60 + hash(i) * 90, bh = h * (0.35 + hash(i + 50) * 0.5);
    c.fillStyle = i % 2 ? '#9fb3c8' : '#8ea4bc'; c.fillRect(x, y0 + h - bh, bw - 6, bh);
    c.fillStyle = 'rgba(255,255,255,0.35)';
    for (let yy = y0 + h - bh + 14; yy < y0 + h - 10; yy += 26) for (let xx = x + 10; xx < x + bw - 16; xx += 20) if (hash(xx * 3 + yy) > 0.45) c.fillRect(xx, yy, 9, 12);
    x += bw; i++;
  }
}
function plant(c, x, y, s) {
  c.save(); c.translate(x, y); c.scale(s, s);
  c.fillStyle = '#D9D2C5'; rr(c, -55, -10, 110, 120, 14); c.fill();
  c.fillStyle = '#C9C1B2'; c.fillRect(-55, 90, 110, 20);
  const greens = ['#3E7B4F', '#4C9160', '#2F6440'];
  for (let i = 0; i < 11; i++) {
    c.save(); c.rotate(-1.1 + i * 0.22); c.fillStyle = greens[i % 3];
    ell(c, 0, -110 - hash(i) * 40, 26, 95); c.fill(); c.restore();
  }
  c.restore();
}
function clock(c, x, y, r, hh, mm) {
  ell(c, x, y, r + 8, r + 8); c.fillStyle = '#2d2d2d'; c.fill();
  ell(c, x, y, r, r); c.fillStyle = '#fbfaf6'; c.fill();
  c.strokeStyle = '#2d2d2d'; c.lineCap = 'round';
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; c.lineWidth = i % 3 ? 3 : 6; c.beginPath(); c.moveTo(x + Math.sin(a) * r * 0.8, y - Math.cos(a) * r * 0.8); c.lineTo(x + Math.sin(a) * r * 0.92, y - Math.cos(a) * r * 0.92); c.stroke(); }
  const ha = ((hh % 12) + mm / 60) / 12 * Math.PI * 2, ma = mm / 60 * Math.PI * 2;
  c.lineWidth = 9; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.sin(ha) * r * 0.5, y - Math.cos(ha) * r * 0.5); c.stroke();
  c.lineWidth = 6; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.sin(ma) * r * 0.75, y - Math.cos(ma) * r * 0.75); c.stroke();
  c.strokeStyle = '#d33'; c.lineWidth = 2.5; c.beginPath(); c.moveTo(x, y); c.lineTo(x + r * 0.8 * Math.sin(1.1), y - r * 0.8 * Math.cos(1.1)); c.stroke();
}
function shelf(c, x, y, w) {
  c.fillStyle = '#7A5236'; c.fillRect(x, y, w, 18);
  const cols = ['#2F4A6D', '#B6453A', '#D8A13A', '#3E6B57', '#5B4E7A', '#C9C3B6'];
  let xx = x + 12, i = 0;
  while (xx < x + w - 60) {
    const bw = 34 + hash(i + 9) * 22, bh = 110 + hash(i + 3) * 50;
    c.fillStyle = cols[i % cols.length]; rr(c, xx, y - bh, bw, bh, 4); c.fill();
    c.fillStyle = 'rgba(255,255,255,0.55)'; c.fillRect(xx + 8, y - bh + 22, bw - 16, 18);
    xx += bw + 6; i++;
  }
}

function buildChefBG() {
  // wall behind the chef: warm, window with skyline, shelf, clock (09:47 – he's late!)
  const c0 = mkCanvas(W, H), c = c0.getContext('2d');
  let g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#EADBC6'); g.addColorStop(1, '#D9C4A6');
  c.fillStyle = g; c.fillRect(0, 0, W, H);
  // wood panel lower wall
  c.fillStyle = '#9B6C47'; c.fillRect(0, 1180, W, 800);
  c.fillStyle = 'rgba(0,0,0,0.08)'; for (let x = 0; x < W; x += 120) c.fillRect(x, 1180, 4, 800);
  // window
  c.fillStyle = '#F7F2EA'; rr(c, 90, 150, 560, 900, 10); c.fill();
  skyline(c, 112, 172, 516, 856, '#CFE4F5', '#EAF2F7');
  c.fillStyle = '#F7F2EA'; c.fillRect(362, 172, 16, 856); c.fillRect(112, 600, 516, 14);
  // blinds shadow
  c.fillStyle = 'rgba(80,60,40,0.06)'; for (let y = 180; y < 1030; y += 44) c.fillRect(112, y, 516, 12);
  shelf(c, 700, 600, 330);
  shelf(c, 700, 900, 330);
  clock(c, 870, 300, 82, 9, 47);
  xmasTree(c, 975, 1175, 0.85);
  xmasLights(c, 90, 650, 140, 30, 13);
  // blur for depth of field
  const out = mkCanvas(W, H), o = out.getContext('2d');
  o.filter = 'blur(9px)'; o.drawImage(c0, 0, 0); o.filter = 'none';
  o.fillStyle = 'rgba(255,200,140,0.10)'; o.fillRect(0, 0, W, H);
  return out;
}

function buildMitBG() {
  // Kevins Büro: Wand mit Pinnwand, Aktenregal, Uhr, Fenster ins Großraumbüro, Pflanze
  const c0 = mkCanvas(W, H), c = c0.getContext('2d');
  let g = c.createLinearGradient(0, 0, 0, 1320); g.addColorStop(0, '#E4E9EE'); g.addColorStop(1, '#CBD3DB');
  c.fillStyle = g; c.fillRect(0, 0, W, H);
  c.fillStyle = '#B9C2CB'; c.fillRect(0, 1180, W, 140);                         // Wandsockel
  c.fillStyle = '#FFFFFF'; for (let i = 0; i < 3; i++) { rr(c, 60 + i * 360, 40, 240, 22, 11); c.fill(); }   // Deckenlampen
  // Fenster zum Großraumbüro (rechts)
  c.fillStyle = '#5E6B78'; rr(c, 600, 300, 470, 560, 8); c.fill();
  g = c.createLinearGradient(0, 312, 0, 848); g.addColorStop(0, '#DDEBF5'); g.addColorStop(1, '#B9CCDB');
  c.fillStyle = g; c.fillRect(614, 314, 442, 532);
  for (let i = 0; i < 3; i++) { const x = 630 + i * 150, y = 760;
    c.fillStyle = '#E8EDF1'; c.fillRect(x, y, 130, 16);
    c.fillStyle = '#39424E'; rr(c, x + 30, y - 75, 70, 50, 5); c.fill();
    c.fillStyle = '#7DD3FC'; rr(c, x + 34, y - 71, 62, 42, 3); c.fill();
    if (i !== 1) { c.fillStyle = ['#7C8B99', '#8A7F72', '#6F8497'][i]; ell(c, x + 8, y - 50, 20, 22); c.fill(); rr(c, x - 16, y - 30, 50, 46, 18); c.fill(); } }
  c.fillStyle = '#5E6B78'; c.fillRect(828, 300, 14, 560);
  // Pinnwand (links) mit Zetteln + Kalender
  c.fillStyle = '#7A5236'; rr(c, 40, 330, 400, 280, 10); c.fill();
  c.fillStyle = '#C9A27A'; rr(c, 52, 342, 376, 256, 6); c.fill();
  const notes = [[80, 370, '#FFF3A3', -0.06], [180, 360, '#FFFFFF', 0.04], [300, 375, '#A5D8FF', -0.03], [95, 480, '#B2F2BB', 0.05], [330, 480, '#FFC9C9', -0.05]];
  for (const [x, y, col, r] of notes) { c.save(); c.translate(x, y); c.rotate(r); c.fillStyle = col; c.fillRect(0, 0, 90, 80);
    c.fillStyle = 'rgba(0,0,0,0.25)'; for (let k = 0; k < 4; k++) c.fillRect(10, 18 + k * 14, 60 - k * 8, 5);
    c.fillStyle = '#E03131'; ell(c, 45, 6, 6, 6); c.fill(); c.restore(); }
  c.fillStyle = '#FFFFFF'; rr(c, 200, 470, 110, 110, 4); c.fill(); c.fillStyle = '#E03131'; c.fillRect(200, 470, 110, 26);
  c.fillStyle = '#333'; for (let r = 0; r < 4; r++) for (let k = 0; k < 5; k++) c.fillRect(210 + k * 19, 506 + r * 18, 11, 9);
  // Aktenregal mit Ordnern
  shelf(c, 40, 980, 440);
  clock(c, 930, 205, 55, 4, 50);
  xmasTree(c, 985, 1180, 0.75);
  xmasLights(c, 0, 1080, 90, 40, 18);
  const out = mkCanvas(W, H), o = out.getContext('2d');
  o.filter = 'blur(4px)'; o.drawImage(c0, 0, 0); o.filter = 'none';
  return out;
}

function buildWideBG() {
  const c = mkCanvas(W, H).getContext('2d');
  // back wall
  let g = c.createLinearGradient(0, 0, 0, 1460); g.addColorStop(0, '#E6D8C4'); g.addColorStop(1, '#D6C2A4');
  c.fillStyle = g; c.fillRect(0, 0, W, 1460);
  // floor
  g = c.createLinearGradient(0, 1460, 0, H); g.addColorStop(0, '#8C6A4E'); g.addColorStop(1, '#6E523C');
  c.fillStyle = g; c.fillRect(0, 1460, W, H - 1460);
  c.strokeStyle = 'rgba(0,0,0,0.12)'; c.lineWidth = 3;
  for (let i = -10; i < 20; i++) { c.beginPath(); c.moveTo(540 + i * 90, 1460); c.lineTo(540 + i * 220, H); c.stroke(); }
  c.fillStyle = '#5E4532'; c.fillRect(0, 1452, W, 14);
  // rug
  c.fillStyle = 'rgba(60,70,90,0.35)'; ell(c, 450, 1640, 430, 110); c.fill();
  // window
  c.fillStyle = '#F7F2EA'; rr(c, 60, 250, 520, 620, 10); c.fill();
  skyline(c, 80, 270, 480, 580, '#CFE4F5', '#EAF2F7');
  c.fillStyle = '#F7F2EA'; c.fillRect(312, 270, 14, 580);
  // clock & shelf
  clock(c, 700, 360, 60, 9, 47);
  c.fillStyle = '#7A5236'; c.fillRect(620, 560, 220, 14);
  shelfMini(c, 630, 560);
  // ceiling lamp
  c.fillStyle = '#2E2E2E'; c.fillRect(380, 0, 6, 120); rr(c, 300, 120, 166, 40, 20); c.fill();
  ell(c, 383, 160, 70, 10); c.fillStyle = 'rgba(255,240,200,0.9)'; c.fill();
  // door frame (right)
  c.fillStyle = '#7E5A3E'; c.fillRect(890, 560, 22, 900); c.fillRect(890, 560, 200, 22);
  c.fillStyle = '#2C2B30'; c.fillRect(912, 582, 180, 878);        // dark corridor
  c.fillStyle = '#4A4850'; c.fillRect(912, 1300, 180, 160);
  // plant left
  xmasTree(c, 95, 1450, 0.9);
  xmasLights(c, 60, 580, 240, 26, 12);
  return c.canvas;
}
function shelfMini(c, x, y) {
  const cols = ['#2F4A6D', '#B6453A', '#D8A13A', '#3E6B57'];
  for (let i = 0; i < 6; i++) { c.fillStyle = cols[i % 4]; rr(c, x + i * 34, y - 90 - hash(i) * 20, 28, 90 + hash(i) * 20, 3); c.fill(); }
}

// ------------------------------------------------------------------ desk / props
function mitMonitor(c, topY) { // großer Bildschirm auf Kevins Tisch (steht hinter ihm, Bildschirm zur Kamera)
  const x = 708, w = 262, h = 158, y = topY - 135 - h;   // Breitbild-Monitor 16:9
  c.fillStyle = '#3A3F47'; c.fillRect(x + w / 2 - 18, y + h, 36, 125); rr(c, x + w / 2 - 70, topY - 14, 140, 16, 6); c.fill();
  c.fillStyle = '#1E2228'; rr(c, x, y, w, h, 4); c.fill();
  c.save(); c.beginPath(); c.rect(x + 10, y + 10, w - 20, h - 20); c.clip();
  let g = c.createLinearGradient(0, y + 12, 0, y + h - 12); g.addColorStop(0, '#0B1E46'); g.addColorStop(1, '#27407A');
  c.fillStyle = g; c.fillRect(x, y, w, h);
  c.fillStyle = '#FFFFFF'; for (let i = 0; i < 26; i++) { ell(c, x + 14 + hash(i) * (w - 28), y + 14 + hash(i + 50) * (h - 28), 2.5, 2.5); c.fill(); }
  c.fillStyle = '#EEF3FF'; c.fillRect(x, y + h - 34, w, 34);
  c.font = '64px "Noto Color Emoji"'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('🎄', x + 52, y + h - 62);
  c.font = '900 30px Inter'; c.lineJoin = 'round'; c.lineWidth = 6; c.strokeStyle = '#7A1010';
  for (const [tx, ty] of [['FROHE', y + 52], ['WEIH-', y + 86], ['NACHTEN', y + 120]]) { c.strokeText(tx, x + w / 2 + 40, ty); c.fillStyle = '#FFD43B'; c.fillText(tx, x + w / 2 + 40, ty); }
  c.restore();
  c.fillStyle = '#FFE066'; c.save(); c.translate(x + 6, y + 10); c.rotate(-0.1); c.fillRect(-10, -10, 42, 40); c.restore();
  c.fillStyle = '#74C0FC'; c.save(); c.translate(x + w - 34, y + h - 32); c.rotate(0.12); c.fillRect(0, 0, 40, 38); c.restore();
}
function mitDeskCU(c, topY, s) {
  // Kevin's desk: lighter wood, monitor back, coffee mug, sticky notes
  let g = c.createLinearGradient(0, topY, 0, H); g.addColorStop(0, '#8A6A4C'); g.addColorStop(1, '#5E4630');
  c.fillStyle = g; c.fillRect(-50, topY, W + 100, H);
  c.fillStyle = '#9C7A59'; c.fillRect(-50, topY, W + 100, 14 * s);
  const mx = 175, my = topY - 6;
  c.fillStyle = '#E8590C'; rr(c, mx - 34, my - 82, 68, 82, 9); c.fill();
  c.strokeStyle = '#E8590C'; c.lineWidth = 9; c.beginPath(); c.arc(mx + 38, my - 42, 17, -1.3, 1.3); c.stroke();
  c.strokeStyle = 'rgba(255,255,255,0.55)'; c.lineWidth = 4; c.lineCap = 'round';
  for (const dx of [-10, 6]) { c.beginPath(); c.moveTo(mx + dx, my - 92); c.quadraticCurveTo(mx + dx + 10, my - 108, mx + dx, my - 124); c.stroke(); }
  c.fillStyle = '#2B2F36'; rr(c, 400, topY - 16, 280, 22, 6); c.fill();                       // Tastatur
  c.fillStyle = '#4A505A'; for (let k = 0; k < 12; k++) c.fillRect(410 + k * 22, topY - 12, 16, 5);
  c.fillStyle = '#2B2F36'; ell(c, 725, topY - 8, 22, 12); c.fill();                            // Maus
  const cols = ['#2F4A6D', '#B6453A', '#D8A13A'];                                               // Akten
  for (let k = 0; k < 3; k++) { c.fillStyle = cols[k]; rr(c, 250 - k * 4, topY - 18 - k * 16, 110, 16, 3); c.fill(); c.fillStyle = 'rgba(255,255,255,0.6)'; c.fillRect(262 - k * 4, topY - 13 - k * 16, 40, 5); }
}
function chefDeskCU(c, topY, s) {
  // foreground desk in chef close-ups
  let g = c.createLinearGradient(0, topY, 0, H); g.addColorStop(0, '#5B3B26'); g.addColorStop(1, '#3A2517');
  c.fillStyle = g; c.fillRect(-50, topY, W + 100, H);
  c.fillStyle = '#6E4A31'; c.fillRect(-50, topY, W + 100, 16 * s);
  // laptop back (left), mug (right), nameplate
  c.fillStyle = '#B9BEC5'; c.beginPath(); c.moveTo(70, topY + 4); c.lineTo(330, topY + 4); c.lineTo(350, topY - 150 * s * 0.5); c.lineTo(90, topY - 150 * s * 0.5); c.closePath(); c.fill();
  c.fillStyle = '#A7ACB3'; ell(c, 215, topY - 45 * s * 0.5, 20, 20); c.fill();
  // mug "BESTER CHEF"
  const mx = 840, my = topY - 10;
  c.fillStyle = '#F4F1EA'; rr(c, mx - 60 * s * 0.5, my - 150 * s * 0.5, 120 * s * 0.5, 150 * s * 0.5, 10); c.fill();
  c.strokeStyle = '#F4F1EA'; c.lineWidth = 12 * s * 0.5; c.beginPath(); c.arc(mx + 66 * s * 0.5, my - 78 * s * 0.5, 26 * s * 0.5, -1.3, 1.3); c.stroke();
  c.fillStyle = '#C0392B'; c.font = `900 ${20 * s * 0.5}px Inter`; c.textAlign = 'center';
  c.fillText('BESTER', mx, my - 92 * s * 0.5); c.fillText('CHEF', mx, my - 66 * s * 0.5);

}

function wideDesk(c) {
  // desk in the wide shot (chef sits behind it, left)
  c.fillStyle = '#4A3020'; c.fillRect(30, 1170, 500, 300);
  c.fillStyle = '#6E4A31'; c.fillRect(10, 1150, 540, 26);
  c.fillStyle = '#3A2517'; c.fillRect(60, 1200, 440, 6);
  // monitor + mug
  c.fillStyle = '#2B2F36'; rr(c, 330, 980, 170, 120, 6); c.fill(); c.fillRect(405, 1100, 20, 50); c.fillRect(370, 1140, 90, 12);
  c.fillStyle = '#7DD3FC'; c.globalAlpha = 0.5; rr(c, 338, 988, 154, 104, 4); c.fill(); c.globalAlpha = 1;
  c.fillStyle = '#F4F1EA'; rr(c, 80, 1095, 44, 55, 6); c.fill();
}

function chair(c, x, y, s) {
  c.save(); c.translate(x, y); c.scale(s, s);
  c.fillStyle = '#1F1F22'; rr(c, -150, -330, 300, 520, 60); c.fill();
  c.fillStyle = '#2C2C30'; rr(c, -125, -305, 250, 470, 50); c.fill();
  c.restore();
}

function coatRack(c, x, floorY, s) {
  c.fillStyle = '#3A2A1F'; c.fillRect(x - 7, floorY - 640 * s, 14, 640 * s);
  c.fillRect(x - 70 * s, floorY - 10, 140 * s, 12);
  c.strokeStyle = '#3A2A1F'; c.lineWidth = 8; c.lineCap = 'round';
  for (const d of [-1, 1]) { c.beginPath(); c.moveTo(x, floorY - 610 * s); c.lineTo(x + d * 45 * s, floorY - 650 * s); c.stroke(); }
}

function shake(t, t0, amp, dur = 0.35) {
  const d = t - t0; if (d < 0 || d > dur) return [0, 0];
  const k = amp * Math.pow(1 - d / dur, 2);
  return [noise1(t * 60, 3) * k, noise1(t * 60, 9) * k];
}
function handheld(t, a = 4) { return [noise1(t * 0.9, 1) * a, noise1(t * 0.8, 2) * a]; }
function withCam(c, cx, cy, zoom, fn) { c.save(); c.translate(W / 2, H / 2); c.scale(zoom, zoom); c.translate(-cx, -cy); fn(); c.restore(); }
const wordT = (id, i) => L[id].words[Math.min(i, L[id].words.length - 1)].start;
function porschePop(c, t, t0, x, y, lines = true) { // classic 911 side view (no logo)
  const d = t - t0; if (d < 0) return;
  const k = eback(seg(d, 0, 0.25), 2.0), drive = Math.sin(d * 18) * 1.5;
  c.save(); c.translate(x - 30 * eo(seg(d, 0, 0.3)), y + drive); c.scale(k, k); c.rotate(-0.04);
  // speed lines
  c.strokeStyle = 'rgba(255,255,255,0.9)'; c.lineWidth = 6; c.lineCap = 'round';
  if (lines) for (const [yy, l] of [[-60, 40], [-38, 55], [-18, 35]]) { c.beginPath(); c.moveTo(138, yy); c.lineTo(138 + l, yy); c.stroke(); }
  const body = () => { c.beginPath(); c.moveTo(-126, -16); c.lineTo(-129, -30); c.quadraticCurveTo(-127, -42, -110, -44);
    c.quadraticCurveTo(-94, -60, -74, -47); c.lineTo(-38, -50); c.quadraticCurveTo(-22, -75, 4, -80);
    c.bezierCurveTo(42, -82, 96, -60, 123, -32); c.lineTo(126, -16); c.closePath(); };
  body(); c.lineWidth = 12; c.strokeStyle = INK; c.lineJoin = 'round'; c.stroke();
  const g = c.createLinearGradient(0, -84, 0, -14); g.addColorStop(0, '#F25555'); g.addColorStop(1, '#B3171E');
  body(); c.fillStyle = g; c.fill();
  // windows: small front + teardrop rear side window
  c.fillStyle = '#2F3B48'; c.beginPath(); c.moveTo(-30, -53); c.quadraticCurveTo(-16, -71, 6, -74); c.lineTo(8, -53); c.closePath(); c.fill();
  c.beginPath(); c.moveTo(14, -53); c.lineTo(14, -74); c.quadraticCurveTo(52, -73, 74, -53); c.closePath(); c.fill();
  c.fillStyle = 'rgba(255,255,255,0.35)'; c.beginPath(); c.moveTo(-22, -55); c.lineTo(-8, -69); c.lineTo(-2, -69); c.lineTo(-16, -55); c.fill();
  // shine line, door, frog-eye headlight, tail light, chrome bumper strip
  c.strokeStyle = 'rgba(255,255,255,0.45)'; c.lineWidth = 4; c.beginPath(); c.moveTo(-70, -42); c.lineTo(100, -38); c.stroke();
  c.strokeStyle = 'rgba(90,0,0,0.5)'; c.lineWidth = 3; c.beginPath(); c.moveTo(-34, -50); c.lineTo(-38, -18); c.moveTo(40, -52); c.lineTo(38, -18); c.stroke();
  c.fillStyle = '#FFF8D6'; c.strokeStyle = INK; c.lineWidth = 3; c.beginPath(); c.ellipse(-106, -46, 6, 9, 0.2, 0, 7); c.fill(); c.stroke();
  c.fillStyle = '#FFB000'; rr(c, 114, -32, 9, 8, 3); c.fill();
  c.fillStyle = '#D9DDE3'; rr(c, -128, -24, 14, 6, 3); c.fill(); rr(c, 112, -24, 14, 6, 3); c.fill();
  // wheels
  for (const wx of [-80, 80]) { c.fillStyle = INK; c.beginPath(); c.arc(wx, -14, 25, 0, 7); c.fill();
    c.fillStyle = '#C9CED6'; c.beginPath(); c.arc(wx, -14, 13, 0, 7); c.fill();
    c.strokeStyle = '#7A828C'; c.lineWidth = 3; for (let i = 0; i < 5; i++) { const a = i * 1.2566 + d * 20; c.beginPath(); c.moveTo(wx, -14); c.lineTo(wx + Math.cos(a) * 12, -14 + Math.sin(a) * 12); c.stroke(); } }
  c.restore();
}
function sweat(c, x, y, s, k) {
  if (k <= 0) return;
  c.save(); c.translate(x, y + k * 40); c.scale(s, s); c.globalAlpha = Math.min(1, k * 3);
  c.fillStyle = '#9FDDF7'; c.beginPath(); c.moveTo(0, -26); c.quadraticCurveTo(16, 0, 14, 10); c.arc(0, 10, 14, 0, Math.PI); c.quadraticCurveTo(-16, 0, 0, -26); c.fill();
  c.fillStyle = 'rgba(255,255,255,0.8)'; ell(c, -4, 8, 4, 6); c.fill();
  c.restore();
}

function emojiPop(c, t, t0, em, x, y, size = 120, rot = 0) {
  const d = t - t0; if (d < 0) return;
  const k = eback(seg(d, 0, 0.22), 2.2);
  c.save(); c.translate(x, y - d * 25); c.rotate(rot + Math.sin(d * 6) * 0.06); c.scale(k, k);
  c.globalAlpha = 1 - seg(d, 1.6, 2.0);
  c.font = `${size}px "Noto Color Emoji"`; c.textAlign = 'center'; c.textBaseline = 'middle';
  c.fillText(em, 0, 0); c.restore();
}
// ---------------------------------------------------------------- faces
function vignette(c, a = 0.38) {
  if (!BG.vig) {
    const v = mkCanvas(W, H), g = v.getContext('2d');
    const gr = g.createRadialGradient(W / 2, H * 0.45, H * 0.25, W / 2, H * 0.5, H * 0.72);
    gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,1)');
    g.fillStyle = gr; g.fillRect(0, 0, W, H); BG.vig = v;
  }
  c.globalAlpha = a; c.drawImage(BG.vig, 0, 0); c.globalAlpha = 1;
}
function grain(c, t) {
  if (!BG.grain) {
    const g = mkCanvas(512, 512), x = g.getContext('2d'), im = x.createImageData(512, 512);
    for (let i = 0; i < im.data.length; i += 4) { const v = Math.random() * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
    x.putImageData(im, 0, 0); BG.grain = g;
  }
  c.save(); c.globalAlpha = 0.035; c.globalCompositeOperation = 'overlay';
  const ox = Math.floor(hash(Math.floor(t * 30)) * 512), oy = Math.floor(hash(Math.floor(t * 30) + 3) * 512);
  for (let y = -oy; y < H; y += 512) for (let x = -ox; x < W; x += 512) c.drawImage(BG.grain, x, y);
  c.restore();
}


// ================================================================== FOLGE „WIR MÜSSEN ALLE SPAREN!“
// Kollegen: eine einheitliche Gruppe (gleiches grünes Firmen-Poloshirt), klar unterscheidbare Gesichter/Frisuren.
const UNI = { shirt: '#4F8A6B', shirtShade: '#3E7157', pants: '#3A3D45', shoe: '#2A2420', uniform: true };
Object.assign(CHAR, {
  ava:   Object.assign({ skin: '#EDBB98', shade: '#D49A77', hw: 88, chinY: 108, jaw: 0.46, eyeSep: 38, brow: 9,  hair: '#5A3424', sw: 136, waist: 108, style: 'long' }, UNI),
  felix: Object.assign({ skin: '#C98E62', shade: '#AE7349', hw: 94, chinY: 116, jaw: 0.6,  eyeSep: 40, brow: 12, hair: '#1E1A1A', sw: 152, waist: 120, style: 'crop', glasses: true }, UNI),
  jonas: Object.assign({ skin: '#F1C7A3', shade: '#D9A680', hw: 92, chinY: 112, jaw: 0.55, eyeSep: 39, brow: 10, hair: '#D8B25A', sw: 148, waist: 118, style: 'curly' }, UNI),
  mia:   Object.assign({ skin: '#E7B48F', shade: '#CC946F', hw: 86, chinY: 106, jaw: 0.45, eyeSep: 37, brow: 9,  hair: '#B5532A', sw: 132, waist: 106, style: 'bun' }, UNI),
});
function drawKollegeHairBack(c, ch) {
  const hw = ch.hw; c.fillStyle = ch.hair; c.strokeStyle = INK; c.lineWidth = 4.5;
  if (ch.style === 'long') { c.beginPath(); c.moveTo(-hw * 1.18, HCY + 150); c.bezierCurveTo(-hw * 1.4, HCY - 40, -hw * 1.0, HCY - 150, 0, HCY - 150);
    c.bezierCurveTo(hw * 1.0, HCY - 150, hw * 1.4, HCY - 40, hw * 1.18, HCY + 150); c.quadraticCurveTo(0, HCY + 175, -hw * 1.18, HCY + 150); c.closePath(); c.fill(); c.stroke(); }
  if (ch.style === 'bun') { ell(c, 0, HCY - 160, 50, 40); c.fill(); c.stroke(); }
}
function drawKollegeHair(c, ch) {
  const hw = ch.hw; c.fillStyle = ch.hair; c.strokeStyle = INK; c.lineWidth = 4.5; c.lineJoin = 'round'; c.lineCap = 'round';
  if (ch.style === 'long') { // Seitenscheitel, Strähnen über die Wangen
    c.beginPath(); c.moveTo(-hw * 1.02, HCY + 70); c.quadraticCurveTo(-hw * 1.15, HCY - 120, -hw * 0.2, HCY - 140);
    c.quadraticCurveTo(hw * 0.9, HCY - 150, hw * 1.05, HCY - 20); c.lineTo(hw * 1.02, HCY + 70); c.quadraticCurveTo(hw * 0.82, HCY - 20, hw * 0.55, HCY - 80);
    c.quadraticCurveTo(0, HCY - 60, -hw * 0.35, HCY - 100); c.quadraticCurveTo(-hw * 0.8, HCY - 40, -hw * 0.82, HCY + 70); c.closePath(); c.fill(); c.stroke();
    c.strokeStyle = '#7A4A34'; c.lineWidth = 3.5; for (let i = 0; i < 3; i++) { c.beginPath(); c.moveTo(-30 + i * 28, HCY - 128 + i * 3); c.quadraticCurveTo(10 + i * 26, HCY - 118, 40 + i * 18, HCY - 95); c.stroke(); }
  } else if (ch.style === 'crop') { // kurzer, dunkler Kurzhaarschnitt
    c.beginPath(); c.moveTo(-hw * 0.98, HCY - 30); c.quadraticCurveTo(-hw * 1.02, HCY - 128, 0, HCY - 138); c.quadraticCurveTo(hw * 1.02, HCY - 128, hw * 0.98, HCY - 30);
    c.lineTo(hw * 0.9, HCY - 34); c.quadraticCurveTo(hw * 0.86, HCY - 84, hw * 0.5, HCY - 92); c.lineTo(-hw * 0.5, HCY - 92); c.quadraticCurveTo(-hw * 0.86, HCY - 84, -hw * 0.9, HCY - 34); c.closePath(); c.fill(); c.stroke();
  } else if (ch.style === 'curly') { // blonde Locken
    for (let i = 0; i < 9; i++) { const a = Math.PI * (1.05 + i * 0.112), r = hw * 1.02; ell(c, Math.cos(a) * r, HCY - 40 + Math.sin(a) * r * 1.0, 30, 28); c.fill(); c.stroke(); }
    ell(c, 0, HCY - 112, hw * 0.8, 34); c.fill();
    for (let i = -2; i <= 2; i++) { ell(c, i * 30, HCY - 92 + Math.abs(i) * 4, 20, 18); c.fill(); c.stroke(); }
  } else if (ch.style === 'bun') { // zurückgebunden, Dutt
    c.beginPath(); c.moveTo(-hw * 0.98, HCY - 10); c.quadraticCurveTo(-hw * 1.05, HCY - 130, 0, HCY - 136); c.quadraticCurveTo(hw * 1.05, HCY - 130, hw * 0.98, HCY - 10);
    c.quadraticCurveTo(hw * 0.86, HCY - 80, 0, HCY - 96); c.quadraticCurveTo(-hw * 0.86, HCY - 80, -hw * 0.98, HCY - 10); c.closePath(); c.fill(); c.stroke();
    c.strokeStyle = '#D0703F'; c.lineWidth = 3.5; for (let i = -1; i <= 1; i++) { c.beginPath(); c.moveTo(i * 34, HCY - 100); c.quadraticCurveTo(i * 30, HCY - 125, i * 18, HCY - 134); c.stroke(); }
  }
}

// ---------------------------------------------------------------- Chef-Beine: Anzughose, gebückt, Hose rutscht runter
function boxers(c, wa, top, bot) {
  c.beginPath(); c.moveTo(-wa - 4, top); c.lineTo(wa + 4, top); c.lineTo(wa + 2, bot); c.lineTo(16, bot); c.lineTo(8, bot - 50); c.lineTo(-8, bot - 50); c.lineTo(-16, bot); c.lineTo(-wa - 2, bot); c.closePath();
  c.fillStyle = '#FBFBF6'; c.fill(); c.save(); c.clip();
  c.fillStyle = '#E23B4E';
  for (let y = top + 18; y < bot; y += 44) for (let x = -wa + 16 + ((y / 44) % 2) * 22; x < wa; x += 46) { // Herzchen
    c.beginPath(); c.moveTo(x, y + 10); c.bezierCurveTo(x - 16, y - 2, x - 8, y - 14, x, y - 5); c.bezierCurveTo(x + 8, y - 14, x + 16, y - 2, x, y + 10); c.fill(); }
  c.restore(); c.lineWidth = 5; c.strokeStyle = INK; c.stroke();
}
function drawChefLegs(c, ch, G) {
  const wa = ch.waist * 1.08, drop = clamp(G.drop || 0), lean = G.lean || 0;
  const rot = (x, y) => [x * Math.cos(lean) - (y - 430) * Math.sin(lean), x * Math.sin(lean) + (y - 430) * Math.cos(lean) + 430];
  const cL = rot(-wa, 440), cR = rot(wa, 440);
  if (drop > 0.02) { // nackte Beine + Herzchen-Boxershorts
    for (const sd of [-1, 1]) limb(c, [[sd * 62, 520], [sd * 64, 720], [sd * 60, 900]], 66, ch.skin);
    c.beginPath(); c.moveTo(cL[0], cL[1]); c.lineTo(cR[0], cR[1]); c.lineTo(wa + 4, 470); c.lineTo(-wa - 4, 470); c.closePath(); c.fillStyle = '#FBFBF6'; c.fill();
    boxers(c, wa, 425, 585);
  }
  // Hüftkeil (füllt die Lücke, wenn der Oberkörper nach vorne kippt)
  const D = drop * 440;
  if (drop < 0.2) { c.save(); c.globalAlpha = 1 - drop * 5;
    c.beginPath(); c.moveTo(cL[0], cL[1]); c.lineTo(cR[0], cR[1]); c.lineTo(wa, 500); c.lineTo(-wa, 500); c.closePath(); c.fillStyle = ch.pants; c.fill(); c.restore(); }
  const top = 425 + D, crotch = Math.min(505 + D, 860), bot = 905;
  const squash = drop > 0 ? 1 + drop * 0.25 : 1, wt = wa * squash;
  c.beginPath(); c.moveTo(-wt, top); c.lineTo(wt, top); c.lineTo(wa - 6 + drop * 20, bot); c.lineTo(30, bot); c.lineTo(6, crotch);
  c.lineTo(-6, crotch); c.lineTo(-30, bot); c.lineTo(-wa + 6 - drop * 20, bot); c.closePath();
  c.fillStyle = ch.pants; c.fill(); c.lineWidth = 5; c.strokeStyle = INK; c.stroke();
  if (drop > 0.3) { c.strokeStyle = 'rgba(0,0,0,0.35)'; c.lineWidth = 4; for (let i = 0; i < 4; i++) { const y = top + 12 + i * (bot - top - 20) / 4; c.beginPath(); c.moveTo(-wt + 10, y); c.quadraticCurveTo(0, y + 12, wt - 10, y); c.stroke(); } }
  else { c.strokeStyle = 'rgba(255,255,255,0.07)'; c.lineWidth = 4; for (const sd of [-1, 1]) { c.beginPath(); c.moveTo(sd * wa * 0.5, top + 45); c.lineTo(sd * wa * 0.5, 895); c.stroke(); } }
  if (drop > 0.02) { // Gürtelschlaufen am Hosenbund
    c.fillStyle = '#23242B'; for (const x of [-wt * 0.7, -wt * 0.2, wt * 0.2, wt * 0.7]) { rr(c, x - 6, top - 2, 12, 22, 3); c.fill(); } }
  for (const sd of [-1, 1]) { rr(c, sd > 0 ? 20 : -wa - 4, 900, wa - 16, 34, 14); fs(c, ch.shoe); }
}
function drawBelt(c, ch) {
  const wa = ch.waist * 1.08;
  rr(c, -wa - 2, 416, wa * 2 + 4, 26, 6); fs(c, '#4A2E1C', 4);
  rr(c, -24, 411, 48, 36, 6); c.lineWidth = 6; c.strokeStyle = '#D8B04A'; c.stroke();
  c.fillStyle = '#D8B04A'; c.fillRect(-3, 418, 6, 22);
}
// lokaler Punkt einer Figur -> Bildkoordinate (berücksichtigt Bücken)
function toW(S, lx, ly) {
  const l = S.lean || 0, b = S.bob || 0, y = ly - 430 + b;
  return [S.x + S.s * (lx * Math.cos(l) - y * Math.sin(l)), S.y + S.s * (lx * Math.sin(l) + y * Math.cos(l) + 430)];
}
function fromW(S, wx, wy) { return [(wx - S.x) / S.s, (wy - S.y) / S.s]; }

// Gürtel in Kevins Hand (nach dem Rausziehen)
function beltInHand(c, hx, hy, t, t0, s) {
  const d = t - t0, sw = Math.exp(-d * 2.5) * Math.sin(d * 14) * 0.6 + Math.sin(t * 2) * 0.05;
  const len = 330 * s, seg = 16;
  c.save(); c.lineCap = 'round'; c.lineJoin = 'round';
  const pts = [];
  for (let i = 0; i <= seg; i++) { const k = i / seg, a = Math.PI / 2 + sw * k * 1.4 + Math.sin(k * 3 + d * 6) * 0.15 * Math.exp(-d);
    const p = i ? pts[i - 1] : [hx, hy]; pts.push(i ? [p[0] + Math.cos(a) * len / seg, p[1] + Math.sin(a) * len / seg] : [hx, hy]); }
  c.strokeStyle = INK; c.lineWidth = 30 * s; c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.stroke();
  c.strokeStyle = '#4A2E1C'; c.lineWidth = 22 * s; c.stroke();
  const e = pts[seg]; c.save(); c.translate(e[0], e[1]); rr(c, -22 * s, -4 * s, 44 * s, 34 * s, 6 * s); c.lineWidth = 6 * s; c.strokeStyle = '#D8B04A'; c.stroke(); c.restore();
  c.restore();
}

// ---------------------------------------------------------------- Gesichter
function face(who, t, m = {}) {
  const F = baseFace(who);
  if (who === 'chef') { F.turn = 0.3; F.px = 0.5; F.lid = 0.3; F.brow = 0.3; F.mouth.smile = 0; }
  else if (who === 'mit') { F.turn = -0.3; F.px = -0.5; F.lid = 0.42; F.mouth.smile = 0.08; F.mouth.smirk = 0.12; }
  else { F.lid = 0.15; F.mouth.smile = 0.2; }
  const md = m.mood;
  if (md === 'panic') { F.eyeOpen = 1.4; F.lid = 0; F.pupil = 0.6; F.brow = -0.8; F.raise = 20; F.red = 0.5; F.mouth.tall = 60; F.mouth.wide = 1.1; F.mouth.smile = -0.4; }
  if (md === 'serious') { F.brow = 0.55; F.lid = 0.25; F.mouth.smile = -0.25; F.red = 0.1; }
  if (md === 'stern') { F.brow = 0.9; F.lid = 0.2; F.red = 0.45; F.mouth.smile = -0.35; F.mouth.tall = 50; }
  if (md === 'angry') { F.brow = 1.3; F.red = 1; F.vein = 1; F.lid = 0.05; F.eyeOpen = 1.25; F.pupil = 0.6; F.mouth.wide = 1.3; F.mouth.tall = 64; F.mouth.smile = -0.5; }
  if (md === 'jovial') { F.brow = -0.35; F.raise = 8; F.lid = 0.3; F.mouth.smile = 0.9; F.mouth.wide = 1.15; F.red = 0; F.shades = 1; F.px = 0.2; }
  if (md === 'busted') { F.shades = 1; F.brow = -0.6; F.raise = 14; F.pale = 0.7; F.mouth.smile = -0.2; F.mouth.open = 0.12; F.mouth.wide = 0.6; F.mouth.tall = 26; }
  if (md === 'embarr') { F.brow = -0.7; F.raise = 12; F.blush = 1; F.red = 0.4; F.lid = 0.2; F.eyeOpen = 1.15; F.px = 0.6; F.py = 0.5; F.mouth.smile = -0.35; F.mouth.wide = 0.7; }
  if (md === 'deadpan') { F.lid = 0.5; F.brow = 0.05; F.mouth.smile = 0.05; F.mouth.smirk = 0.15; }
  if (md === 'smirk') { F.lid = 0.42; F.brow = -0.1; F.raiseR = 9; F.mouth.smile = 0.5; F.mouth.smirk = 0.7; F.lower = 0.2; }
  if (md === 'nodSerious') { F.lid = 0.3; F.brow = 0.35; F.mouth.smile = -0.15; F.mouth.smirk = 0; F.py = 0.2; }
  if (md === 'grip') { F.lid = 0.35; F.brow = 0.3; F.mouth.smile = 0.1; F.mouth.smirk = 0.3; F.px = -0.9; F.py = 0.6; }
  if (md === 'sad') { F.brow = 0.9; F.raise = 10; F.lid = 0.25; F.mouth.smile = -0.6; F.eyeOpen = 1.05; F.py = 0.3; }
  if (md === 'outraged') { F.brow = -0.6; F.raise = 18; F.eyeOpen = 1.35; F.lid = 0; F.pupil = 0.75; F.mouth.tall = 50; F.mouth.smile = -0.3; }
  if (md === 'squint') { F.lid = 0.55; F.brow = 0.8; F.mouth.smile = -0.4; F.py = 0.3; }
  if (md === 'excited') { F.eyeOpen = 1.3; F.lid = 0; F.brow = -0.6; F.raise = 16; F.mouth.smile = 0.4; F.mouth.tall = 46; }
  if (md === 'tense') { F.eyeOpen = 1.25; F.lid = 0; F.brow = -0.4; F.raise = 10; F.pupil = 0.85; F.mouth.smile = -0.1; F.mouth.open = 0.1; F.mouth.wide = 0.6; F.mouth.tall = 26; }
  if (md === 'shock') { F.eyeOpen = 1.4; F.lid = 0; F.pupil = 0.7; F.brow = -0.8; F.raise = 20; F.mouth.open = 0.45; F.mouth.o = 1; F.mouth.wide = 0.7; F.mouth.tall = 46; }
  if (md === 'laugh') { F.lid = 0.62; F.brow = -0.5; F.raise = 8; F.mouth.open = 0.55 + 0.25 * Math.abs(Math.sin(t * 13 + (m.seed || 0))); F.mouth.smile = 1; F.mouth.wide = 1.25; F.mouth.tall = 48; F.lower = 0.4; }
  if (md === 'grin') { F.lid = 0.3; F.brow = -0.3; F.raise = 6; F.mouth.smile = 0.85; F.mouth.grin = 1; F.lower = 0.25; }
  if (m.turn !== undefined) F.turn = m.turn;
  if (m.px !== undefined) F.px = m.px;
  if (m.py !== undefined) F.py = m.py;
  lipsync(F, who, t, md === 'panic' || md === 'angry' ? 1.15 : 0.95);
  liven(F, who, t);
  F.lid = Math.max(F.lid, blink(t, { chef: 1, mit: 5, ava: 7, felix: 9, jonas: 11, mia: 13 }[who] || 3));
  F.t = t;
  return F;
}
function spring(t, t0, f = 28, damp = 7) { const d = t - t0; return d < 0 ? 0 : Math.exp(-d * damp) * Math.sin(d * f); }
function liven(F, who, t) {
  if (speaking(who, t)) F.raise = (F.raise || 0) + beat(who, t) * 8;
  const k = Math.floor(t * 1.7 + (who === 'chef' ? 0.37 : 0));
  F.px += (hash(k * 3.1 + who.length) - 0.5) * 0.3; F.py += (hash(k * 5.7 + 2) - 0.5) * 0.2;
}

// ---------------------------------------------------------------- Kulissen
function blurCopy(c0, px = 8, tint) {
  const out = mkCanvas(W, H), o = out.getContext('2d');
  o.filter = `blur(${px}px)`; o.drawImage(c0, 0, 0); o.filter = 'none';
  if (tint) { o.fillStyle = tint; o.fillRect(0, 0, W, H); }
  return out;
}
function box(c, x, y, w, h) { c.fillStyle = '#C9965E'; rr(c, x, y, w, h, 4); c.fill(); c.fillStyle = 'rgba(0,0,0,0.12)'; c.fillRect(x, y + h * 0.45, w, 8); c.fillStyle = '#E8D7B4'; c.fillRect(x + w * 0.15, y + h * 0.15, w * 0.3, h * 0.2); }
function rack(c, x, y0, w, h) {
  c.fillStyle = '#3F6FA8'; c.fillRect(x, y0, 18, h); c.fillRect(x + w - 18, y0, 18, h);
  for (let i = 0; i < 4; i++) { const y = y0 + 40 + i * (h - 60) / 3; c.fillStyle = '#E6862A'; c.fillRect(x, y, w, 16);
    if (i < 3) for (let k = 0; k < 3; k++) box(c, x + 26 + k * (w - 52) / 3, y - 110 + hash(x + i + k) * 30, (w - 70) / 3, 108 - hash(x + i + k) * 30); }
}
function buildHallBG(variant) {
  const c0 = mkCanvas(W, H), c = c0.getContext('2d');
  let g = c.createLinearGradient(0, 0, 0, 1040); g.addColorStop(0, '#DCD8D0'); g.addColorStop(1, '#CFC9BE');
  c.fillStyle = g; c.fillRect(0, 0, W, 1040);
  // Fensterband
  for (let i = 0; i < 5; i++) { c.fillStyle = '#F3F1EC'; c.fillRect(30 + i * 214, 110, 190, 300); g = c.createLinearGradient(0, 120, 0, 400); g.addColorStop(0, '#BFDCF2'); g.addColorStop(1, '#E3EFF7'); c.fillStyle = g; c.fillRect(42 + i * 214, 122, 166, 276); c.fillStyle = '#F3F1EC'; c.fillRect(121 + i * 214, 122, 8, 276); }
  // Stahlträger
  c.fillStyle = '#8B8F96'; c.fillRect(0, 60, W, 26); for (let i = 0; i < 6; i++) c.fillRect(i * 214, 60, 20, 980);
  rack(c, -40, 520, 300, 520); rack(c, 830, 520, 300, 520);
  // Firmenschild
  c.fillStyle = '#2F5D46'; rr(c, 340, 470, 400, 90, 14); c.fill(); c.fillStyle = '#F2A33A'; ell(c, 392, 515, 26, 26); c.fill();
  c.fillStyle = '#fff'; c.font = '900 40px Inter'; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText('LAGER & BÜRO', 432, 517);
  // Boden
  g = c.createLinearGradient(0, 1040, 0, H); g.addColorStop(0, '#9EA2A6'); g.addColorStop(1, '#7E8387'); c.fillStyle = g; c.fillRect(0, 1040, W, H - 1040);
  c.fillStyle = '#6C7075'; c.fillRect(0, 1034, W, 12);
  c.strokeStyle = '#E8C547'; c.lineWidth = 14; c.beginPath(); c.moveTo(-50, 1180); c.lineTo(W + 50, 1180); c.stroke();
  c.strokeStyle = 'rgba(255,255,255,0.08)'; c.lineWidth = 3; for (let i = -8; i < 16; i++) { c.beginPath(); c.moveTo(540 + i * 80, 1046); c.lineTo(540 + i * 230, H); c.stroke(); }
  // Paletten
  for (const [x, y] of [[60, 1030], [880, 1020]]) { c.fillStyle = '#B98A55'; c.fillRect(x, y, 150, 22); c.fillRect(x, y + 30, 150, 12); box(c, x + 10, y - 90, 130, 92); }
  if (variant === 'meet') { // Flipchart für die Betriebsversammlung
    c.fillStyle = '#5E6066'; c.fillRect(800, 700, 10, 560); c.fillRect(1000, 700, 10, 560); c.fillRect(900, 760, 10, 520);
    c.fillStyle = '#FDFDFB'; rr(c, 770, 300, 270, 420, 6); c.fill(); c.lineWidth = 4; c.strokeStyle = '#555'; c.stroke();
    c.fillStyle = '#C0392B'; c.font = '900 44px Inter'; c.textAlign = 'center'; c.fillText('SPAREN!', 905, 360);
    c.strokeStyle = '#C0392B'; c.lineWidth = 10; c.lineCap = 'round'; c.beginPath(); c.moveTo(800, 430); c.lineTo(860, 470); c.lineTo(910, 455); c.lineTo(1000, 640); c.stroke();
    c.beginPath(); c.moveTo(975, 625); c.lineTo(1002, 646); c.lineTo(1008, 612); c.stroke();
    c.fillStyle = '#333'; c.font = '700 28px Inter'; c.fillText('Kosten', 870, 690);
  }
  return blurCopy(c0, variant === 'wide' ? 4 : 9);
}
function buildKitchenBG() {
  const c0 = mkCanvas(W, H), c = c0.getContext('2d');
  c.fillStyle = '#E9EEF0'; c.fillRect(0, 0, W, H);
  c.strokeStyle = '#D3DADD'; c.lineWidth = 3; for (let y = 560; y < 1300; y += 70) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); } for (let x = 0; x < W; x += 70) { c.beginPath(); c.moveTo(x, 560); c.lineTo(x, 1300); c.stroke(); }
  c.fillStyle = '#4F8A6B'; c.fillRect(0, 120, W, 400); c.fillStyle = '#3E7157'; for (let i = 0; i < 4; i++) c.fillRect(i * 270 + 132, 120, 6, 400);
  c.fillStyle = '#C8CDD0'; for (let i = 0; i < 4; i++) { rr(c, i * 270 + 108, 300, 54, 14, 7); c.fill(); }
  // Pinnwand „Kaffeekasse“
  c.fillStyle = '#C59A6A'; rr(c, 90, 620, 300, 220, 8); c.fill(); c.fillStyle = '#FFE066'; c.fillRect(120, 650, 110, 90); c.fillStyle = '#9EE3F2'; c.fillRect(250, 670, 110, 100);
  c.fillStyle = '#333'; c.font = '700 22px Inter'; c.textAlign = 'center'; c.fillText('Kaffee-', 175, 690); c.fillText('kasse', 175, 718);
  // Steckdose
  c.fillStyle = '#FAFAF8'; rr(c, 905, 900, 90, 90, 12); c.fill(); c.lineWidth = 3; c.strokeStyle = '#999'; c.stroke(); ell(c, 950, 945, 28, 28); c.stroke(); c.fillStyle = '#555'; ell(c, 940, 945, 4, 4); c.fill(); ell(c, 960, 945, 4, 4); c.fill();
  return blurCopy(c0, 7);
}
function counter(c, y) {
  c.fillStyle = '#8F6B4A'; c.fillRect(-20, y, W + 40, H - y); c.fillStyle = '#B9C2C7'; c.fillRect(-20, y - 18, W + 40, 30);
  c.fillStyle = 'rgba(0,0,0,0.1)'; for (let x = 0; x < W; x += 270) c.fillRect(x, y + 40, 4, H - y);
}
function coffeeMachine(c, x, y, on, t) { // y = Standfläche
  c.save(); c.translate(x, y);
  rr(c, -120, -330, 240, 330, 20); fs(c, '#2C2F35', 5);
  rr(c, -100, -310, 200, 90, 10); c.fillStyle = on ? '#9FE6FF' : '#38404A'; c.fill();
  if (on) { c.fillStyle = '#073845'; c.font = '900 30px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('BEREIT ☕', 0, -265); }
  ell(c, 70, -190, 14, 14); c.fillStyle = on ? '#3DDC6B' : '#5A2222'; c.fill();
  rr(c, -50, -200, 100, 40, 8); c.fillStyle = '#555B63'; c.fill();
  rr(c, -36, -100, 72, 90, 10); fs(c, '#F2EFE8', 4);                        // Tasse
  if (on) { c.strokeStyle = 'rgba(255,255,255,0.8)'; c.lineWidth = 5; c.lineCap = 'round';
    for (const dx of [-12, 10]) { c.beginPath(); c.moveTo(dx, -110); c.quadraticCurveTo(dx + 12 * Math.sin(t * 5 + dx), -135, dx, -160); c.stroke(); } }
  c.restore();
}
function buildToiletBG() {
  const c0 = mkCanvas(W, H), c = c0.getContext('2d');
  c.fillStyle = '#E2DED6'; c.fillRect(0, 0, W, H); c.fillStyle = '#C8BFB2'; c.fillRect(0, 1180, W, H);
  c.fillStyle = '#B9AFA1'; c.fillRect(0, 1172, W, 14);
  c.fillStyle = '#8B8F96'; c.fillRect(0, 40, W, 20);
  plant(c, 1010, 1180, 1.0);
  return blurCopy(c0, 3);
}
function toiletDoor(c) {
  c.fillStyle = '#7E5A3E'; c.fillRect(300, 330, 480, 860);
  c.fillStyle = '#D8C3A5'; c.fillRect(322, 350, 436, 840);
  c.strokeStyle = 'rgba(0,0,0,0.08)'; c.lineWidth = 4; rr(c, 360, 400, 360, 330, 8); c.stroke(); rr(c, 360, 790, 360, 340, 8); c.stroke();
  c.fillStyle = '#B8BBC0'; rr(c, 690, 780, 50, 16, 8); c.fill();
  c.fillStyle = '#2E5E8C'; rr(c, 470, 220, 140, 90, 12); c.fill(); c.fillStyle = '#fff'; c.font = '900 50px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('WC', 540, 267);
}
function toiletSign(c, t, t0) {
  const d = t - t0; if (d < 0) return;
  const k = eback(seg(d, 0, 0.18), 2.2), wob = Math.exp(-d * 6) * Math.sin(d * 24) * 0.05;
  c.save(); c.translate(540, 640); c.rotate(-0.03 + wob); c.scale(k, k);
  c.fillStyle = 'rgba(0,0,0,0.25)'; rr(c, -232, -162, 476, 336, 10); c.fill();
  rr(c, -240, -172, 480, 336, 10); fs(c, '#FFFDF5', 5);
  c.fillStyle = '#C8C8C8'; c.save(); c.rotate(0.5); c.fillRect(-250, -40, 80, 26); c.restore(); c.save(); c.rotate(-0.5); c.fillRect(170, -30, 80, 26); c.restore(); // Klebeband
  c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#1A1A1A';
  c.font = '900 44px Inter'; c.fillText('Maximal zwei Blatt', 0, -95);
  c.fillText('Toilettenpapier', 0, -32); c.fillText('pro Besuch.', 0, 31);
  c.fillStyle = '#C0392B'; c.font = '900 34px Inter'; c.fillText('– Die Geschäftsleitung', 0, 104);
  c.restore();
}
function buildOfficeBG() {
  const c0 = mkCanvas(W, H), c = c0.getContext('2d');
  let g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#E3E7EA'); g.addColorStop(1, '#C9D0D6'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  c.fillStyle = '#F4F5F6'; c.fillRect(0, 0, W, 170);
  c.fillStyle = '#B2BBC3'; c.fillRect(0, 1180, W, H);
  for (let i = 0; i < 4; i++) { const x = -20 + i * 290, y = 1000; c.fillStyle = '#E8EDF1'; c.fillRect(x, y, 240, 24); c.fillStyle = '#39424E'; rr(c, x + 60, y - 120, 120, 80, 6); c.fill(); }
  shelf(c, 700, 700, 330);
  return blurCopy(c0, 6);
}
function pendant(c, x, y, on, t) {
  c.fillStyle = '#333'; c.fillRect(x - 3, 0, 6, y - 40);
  c.beginPath(); c.moveTo(x - 80, y); c.lineTo(x - 36, y - 46); c.lineTo(x + 36, y - 46); c.lineTo(x + 80, y); c.closePath(); fs(c, '#2E3238', 4);
  ell(c, x, y + 6, 30, 22); c.fillStyle = on ? '#FFF4C2' : '#7D7A70'; c.fill(); c.lineWidth = 3; c.strokeStyle = INK; c.stroke();
  if (on) { const g = c.createRadialGradient(x, y + 10, 10, x, y + 200, 420); g.addColorStop(0, 'rgba(255,240,190,0.35)'); g.addColorStop(1, 'rgba(255,240,190,0)');
    c.fillStyle = g; c.beginPath(); c.moveTo(x - 80, y); c.lineTo(x + 80, y); c.lineTo(x + 330, y + 900); c.lineTo(x - 330, y + 900); c.closePath(); c.fill(); }
}
function ladder(c, x, top, bot) {
  c.strokeStyle = INK; c.lineWidth = 22; c.lineCap = 'round';
  for (const sd of [-1, 1]) { c.beginPath(); c.moveTo(x + sd * 70, top); c.lineTo(x + sd * 110, bot); c.stroke(); }
  c.strokeStyle = '#C9CED6'; c.lineWidth = 14; for (const sd of [-1, 1]) { c.beginPath(); c.moveTo(x + sd * 70, top); c.lineTo(x + sd * 110, bot); c.stroke(); }
  c.strokeStyle = '#9AA1AA'; c.lineWidth = 12; for (let y = top + 40; y < bot - 20; y += 90) { const k = (y - top) / (bot - top), w = 70 + 40 * k; c.beginPath(); c.moveTo(x - w, y); c.lineTo(x + w, y); c.stroke(); }
}
function buildParkBG() {
  const c0 = mkCanvas(W, H), c = c0.getContext('2d');
  let g = c.createLinearGradient(0, 0, 0, 700); g.addColorStop(0, '#8EC5F0'); g.addColorStop(1, '#D8ECF8'); c.fillStyle = g; c.fillRect(0, 0, W, 700);
  c.fillStyle = '#fff'; for (const [x, y] of [[180, 160], [760, 110]]) { ell(c, x, y, 90, 34); c.fill(); ell(c, x + 60, y - 18, 60, 30); c.fill(); }
  // Firmengebäude
  c.fillStyle = '#D6D1C8'; c.fillRect(0, 260, W, 560); c.fillStyle = '#B9B2A6'; c.fillRect(0, 250, W, 18);
  for (let r = 0; r < 3; r++) for (let i = 0; i < 6; i++) { c.fillStyle = '#8FB4CF'; c.fillRect(30 + i * 180, 300 + r * 160, 130, 110); c.fillStyle = 'rgba(255,255,255,0.35)'; c.fillRect(30 + i * 180, 300 + r * 160, 40, 110); }
  c.fillStyle = '#2F5D46'; rr(c, 380, 760, 320, 50, 10); c.fill(); c.fillStyle = '#fff'; c.font = '900 30px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('LAGER & BÜRO', 540, 786);
  // Asphalt
  g = c.createLinearGradient(0, 820, 0, H); g.addColorStop(0, '#6E7277'); g.addColorStop(1, '#55595E'); c.fillStyle = g; c.fillRect(0, 820, W, H);
  c.fillStyle = '#9EA2A6'; c.fillRect(0, 812, W, 14);
  c.strokeStyle = '#F2F2EE'; c.lineWidth = 10; for (let i = 0; i < 6; i++) { c.beginPath(); c.moveTo(40 + i * 210, 860); c.lineTo(-60 + i * 250, 1300); c.stroke(); }
  // Schild „Reserviert: CHEF“
  c.fillStyle = '#555'; c.fillRect(905, 700, 10, 200); c.fillStyle = '#1F4E8C'; rr(c, 840, 620, 140, 100, 8); c.fill();
  c.fillStyle = '#fff'; c.font = '900 26px Inter'; c.fillText('RESERVIERT', 910, 655); c.font = '900 34px Inter'; c.fillText('CHEF', 910, 694);
  return blurCopy(c0, 4);
}
function porscheBig(c, t, x, y, s, wheelT = 0) { // gleiche 911-Seitenansicht wie in der Serie, groß
  c.save(); c.translate(x, y); c.scale(s, s);
  porschePop(c, 1, 0, 0, 0, false);
  c.restore();
}

// ---------------------------------------------------------------- Kollegen (Halbkreis)
function colleague(c, who, x, y, s, t, o = {}) {
  const F = face(who, t, { mood: o.mood, seed: x * 0.01, turn: o.turn ?? (x < 540 ? 0.35 : -0.35), px: o.px ?? (x < 540 ? 0.7 : -0.7), py: o.py });
  const S = Object.assign(F, { x, y, s, t, beat: beat(who, t), legs: o.legs ?? { amp: 0 }, lean: o.lean || 0, bob: o.bob || 0, tilt: o.tilt || 0, arms: o.arms,
    prop: o.prop });
  if (!S.arms) S.arms = { l: { h: [-150, 400], kind: 'relaxed', bend: -1, flip: 1 }, r: { h: [150, 400], kind: 'relaxed', bend: 1, flip: -1 } };
  drawPerson(c, who, S);
  return S;
}
function phoneProp(c, x, y, s) { // Handy, Rückseite zur Kamera, filmt
  c.save(); c.translate(x, y); c.scale(s, s);
  rr(c, -46, -86, 92, 172, 16); fs(c, '#1E1F24', 5);
  ell(c, -18, -58, 12, 12); c.fillStyle = '#3B4250'; c.fill(); ell(c, 12, -58, 8, 8); c.fill();
  ell(c, -18, -58, 5, 5); c.fillStyle = '#8FB4CF'; c.fill();
  c.fillStyle = (Math.floor(Date.now() / 1) % 1 === 0) ? '#FF3B30' : '#FF3B30'; ell(c, 26, -70, 6, 6); c.fill();
  c.restore();
}

// ================================================================== SHOTS
const FR = TL.freeze, FE = TL.freeze_end, END = TL.total, EV = TL.ev, LAUGH = TL.laugh, ENDC = TL.endcard;
const T = {
  meetK: L.k2.start - 0.08, coffee: EV.coffee, toilet: EV.toilet, lamps: EV.lamps, park: EV.park, c3: L.c3.start - 0.1,
  k6: L.k6.start - 0.08, react: EV.react, hall: EV.hall, k7: L.k7.start - 0.08, wide: L.k7.end + 0.12,
};
const SHOTS = [
  [TL.intro, FR, 'hall', { hook: true }],
  [FE, T.meetK, 'meetChef', {}],
  [T.meetK, T.coffee, 'meetKevin', {}],
  [T.coffee, T.toilet, 'kitchen', {}],
  [T.toilet, T.lamps, 'toilet', {}],
  [T.lamps, T.park, 'lamps', {}],
  [T.park, T.c3, 'parkWide', {}],
  [T.c3, T.k6, 'parkChef', {}],
  [T.k6, T.react, 'parkKevin', {}],
  [T.react, T.hall, 'parkReact', {}],
  [T.hall, T.k7, 'hallChef', {}],
  [T.k7, T.wide, 'hallKevin', {}],
  [T.wide, ENDC, 'hall', {}],
];


// ================================================================== HALLE (Hook + Finale + Lachen)
const HC = { x: 470, y: 800, s: 0.78 }, HK = { x: 700, y: 780, s: 0.8 };
const CREW = [ // Halbkreis hinten
  { who: 'mia', x: 112, y: 610, s: 0.48 },
  { who: 'ava', x: 468, y: 600, s: 0.47 },
  { who: 'felix', x: 622, y: 600, s: 0.47 },
  { who: 'jonas', x: 962, y: 610, s: 0.48 },
];
function hallPhase(t, hook) {
  // liefert den Zustand der Schlüsselszene; im Hook = Moment kurz vor dem Rausziehen
  if (hook) return { bend: 1, grip: 1, kx: HK.x, walk: 0, belt: true, pull: 0, drop: 0, cov: 0, straight: 0 };
  const tg = EV.grab, tb = EV.belt;
  const kwalk = seg(t, tg, tg + 0.7);
  return {
    bend: eio(seg(t, tg + 0.35, tg + 0.85)), grip: eo(seg(t, tg + 0.55, tg + 0.85)),
    kx: lerp(900, HK.x, eio(kwalk)), walk: kwalk > 0 && kwalk < 1 ? (t - tg) * 12 : 0,
    belt: t < tb + 0.06, pull: eback(seg(t, tb, tb + 0.28), 1.4), drop: eo(seg(t, EV.drop, EV.drop + 0.5)),
    cov: eo(seg(t, EV.drop + 0.55, EV.drop + 0.9)), straight: eio(seg(t, L.c5.start - 0.1, L.c5.start + 0.25)),
  };
}
function chefHallMood(t, hook) {
  if (hook) return speaking('chef', t) ? 'panic' : 'tense';
  if (t < EV.grab + 0.3) return 'stern';
  if (t < L.c1b.end + 0.05) return 'panic';
  if (t < EV.drop) return 'tense';
  if (t < L.k8.start) return 'shock';
  if (t >= L.c5.start - 0.05 && t < L.c5.end + 0.25) return 'angry';
  return 'embarr';
}
function crewMood(t, hook, i) {
  if (hook || t < EV.drop) return 'tense';
  if (t < EV.drop + 0.7) return 'shock';
  if (t < LAUGH) return 'grin';
  return 'laugh';
}
function hallScene(c, t, o) {
  c.drawImage(BG.hallWide, 0, 0);
  const hook = !!o.hook, ph = hallPhase(t, hook);
  const laugh = !hook && t >= LAUGH, lk = laugh ? 1 : 0;
  // --- Kollegen im Halbkreis
  for (const [i, m] of CREW.entries()) {
    const md = crewMood(t, hook, i), bounce = laugh ? -Math.abs(Math.sin((t - LAUGH) * 9 + i)) * 18 : 0;
    const o2 = { mood: md, bob: bounce, lean: laugh ? Math.sin((t - LAUGH) * 4.5 + i) * 0.03 : (md === 'tense' ? (m.x < 540 ? 0.03 : -0.03) : 0) };
    if (m.who === 'jonas') { // filmt mit dem Handy
      o2.arms = { l: { h: [-60, 230], kind: 'relaxed', bend: -1, flip: 1 }, r: { h: [-20, 200], kind: 'fist', bend: 1, flip: -1 } };
      o2.px = -0.8; o2.turn = -0.3;
    }
    if (m.who === 'mia' && laugh) { const g = 30 + 46 * Math.abs(Math.sin((t - LAUGH) * 8.5));
      o2.arms = { l: { h: [-g, 200], kind: 'open', bend: -1, flip: 1, rot: 0.3 }, r: { h: [g, 200], kind: 'open', bend: 1, flip: -1, rot: -0.3 } }; }
    if ((m.who === 'ava' || m.who === 'felix') && laugh) { // High Five
      const up = eback(seg(t, EV.hifive - 0.35, EV.hifive), 1.3) * (1 - eio(seg(t, EV.hifive + 0.5, EV.hifive + 0.9)));
      const sd = m.who === 'ava' ? 1 : -1;
      const A = { h: [lerp(sd * 150, sd * 175, up), lerp(400, -250, up)], kind: 'open', bend: sd, flip: -sd, rot: -sd * 0.2 * up };
      o2.arms = sd > 0 ? { l: { h: [-150, 400], kind: 'relaxed', bend: -1, flip: 1 }, r: A } : { l: A, r: { h: [150, 400], kind: 'relaxed', bend: 1, flip: -1 } };
    }
    const S = colleague(c, m.who, m.x, m.y + (o2.bob || 0) * 0, m.s, t, o2);
    if (m.who === 'jonas') { const [hx, hy] = toW(S, -20, 200); phoneProp(c, hx - 4, hy - 62, 0.75); }
  }
  if (!hook && Math.abs(t - EV.hifive) < 0.12) { // Klatsch-Blitz beim High Five
    const k = 1 - Math.abs(t - EV.hifive) / 0.12; c.strokeStyle = `rgba(255,225,77,${k})`; c.lineWidth = 8; c.lineCap = 'round';
    for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; c.beginPath(); c.moveTo(545 + Math.cos(a) * 40, 470 + Math.sin(a) * 40); c.lineTo(545 + Math.cos(a) * 80, 470 + Math.sin(a) * 80); c.stroke(); }
  }
  // --- Chef
  const lean = -0.55 * ph.bend * (1 - 0.45 * ph.straight);
  const CF = face('chef', t, { mood: chefHallMood(t, hook), turn: ph.bend > 0.5 ? -0.25 : 0.35, px: ph.bend > 0.5 ? 0.9 : 0.8, py: ph.bend > 0.5 ? -0.2 : 0 });
  if (!hook && t >= EV.drop + 0.4) CF.blush = Math.max(CF.blush || 0, 0.8);
  const hold = { l: { h: [-120, 420], kind: 'fist', bend: -1, flip: 1 }, r: { h: [128, 425], kind: 'fist', bend: 1, flip: -1 } };
  const cover = { l: { h: [-40, 470], kind: 'open', bend: -1, flip: 1, rot: 0.6 }, r: { h: [45, 480], kind: 'open', bend: 1, flip: -1, rot: -0.6 } };
  const hips = { l: { h: [-185, 380], kind: 'fist', bend: -1, flip: 1 }, r: { h: [190, 380], kind: 'fist', bend: 1, flip: -1 } };
  let cArms;
  if (ph.bend < 0.3) cArms = hips;
  else if (ph.cov > 0) cArms = { l: { h: [lerp(-120, -40, ph.cov), lerp(420, 470, ph.cov)], kind: ph.cov > 0.5 ? 'open' : 'fist', bend: -1, flip: 1, rot: 0.6 * ph.cov },
                                 r: { h: [lerp(128, 45, ph.cov), lerp(425, 480, ph.cov)], kind: ph.cov > 0.5 ? 'open' : 'fist', bend: 1, flip: -1, rot: -0.6 * ph.cov } };
  else cArms = hold;
  if (!hook && t >= L.c5.start - 0.1 && t < L.c5.end + 0.2) { const k = eback(seg(t, L.c5.start - 0.1, L.c5.start + 0.15), 1.3); // fuchtelt mit einer Hand, die andere hält die Boxershorts
    cArms = { l: cover.l, r: { h: [lerp(45, 200, k), lerp(480, 120, k)], kind: 'fist', bend: 1, flip: -1 } }; }
  const shk = !hook ? shake(t, L.c5.start, 10, 0.4) : [0, 0];
  const CS = Object.assign(CF, { x: HC.x + shk[0], y: HC.y, s: HC.s, lean, t, beat: beat('chef', t), legs: { amp: 0, drop: ph.drop }, belt: ph.belt, arms: cArms,
    tilt: ph.bend > 0.5 ? 0.12 : 0 });
  // --- Kevin (Körper hinter dem Chef, Hände vorne am Gürtel)
  const KF = face('mit', t, { mood: (ph.grip > 0.5 && ph.pull < 0.5) ? 'grip' : (t > EV.drop + 0.2 && !hook ? (laugh ? 'smirk' : 'deadpan') : 'deadpan'),
    turn: -0.4, px: ph.grip > 0.5 && ph.pull < 0.5 ? -0.9 : -0.85 });
  const KS = Object.assign(KF, { x: ph.kx, y: HK.y, s: HK.s, t, beat: beat('mit', t), lean: -0.05 * ph.grip + 0.07 * ph.pull * (1 - seg(t, EV.belt + 0.4, EV.belt + 1.0)),
    legs: { walk: ph.walk, amp: ph.walk ? 0.55 : 0, dir: -1 }, bob: ph.walk ? -Math.abs(Math.sin(ph.walk)) * 10 : 0 });
  // Gürtelpunkte am (gebückten) Chef in Bildkoordinaten
  const tmpC = Object.assign({}, CS);
  const bR = toW(tmpC, 150, 430), bR2 = toW(tmpC, 95, 432);
  const relax = { l: { h: [-150, 400], kind: 'relaxed', bend: -1, flip: 1 }, r: { h: [150, 400], kind: 'relaxed', bend: 1, flip: -1 } };
  if (ph.walk) { relax.l.h = [-150 + Math.sin(ph.walk) * 50, 395]; relax.r.h = [150 - Math.sin(ph.walk) * 50, 395]; }
  let kArms = relax;
  if (ph.grip > 0) {
    const gl = fromW(KS, bR2[0], bR2[1]), gr = fromW(KS, bR[0] + 8, bR[1] - 4);
    const tug = !hook && t > L.c1b.end && t < EV.belt ? Math.sin((t - L.c1b.end) * 3) * 4 : 0;
    kArms = { l: { h: [lerp(-150, gl[0], ph.grip), lerp(400, gl[1] + tug, ph.grip)], kind: 'fist', bend: -1, flip: 1 },
              r: { h: [lerp(150, gr[0], ph.grip), lerp(400, gr[1] + tug, ph.grip)], kind: 'fist', bend: 1, flip: -1 } };
    if (ph.pull > 0) { const p = clamp(ph.pull, 0, 1.3);
      kArms = { l: { h: [lerp(gl[0], -150, eo(p)), lerp(gl[1], 400, eo(p))], kind: 'relaxed', bend: -1, flip: 1 },
                r: { h: [lerp(gr[0], 230, p), lerp(gr[1], -170, p)], kind: 'fist', bend: 1, flip: -1 } }; }
  }
  KS.arms = kArms;
  const gripping = ph.grip > 0.02 && ph.pull < 0.02;
  drawPerson(c, 'mit', Object.assign({}, KS, gripping ? { arms: null } : {}));
  drawPerson(c, 'chef', CS);
  if (gripping) drawPerson(c, 'mit', Object.assign({}, KS, { onlyArms: true }));
  if (!ph.belt) { const [hx, hy] = toW(KS, kArms.r.h[0], kArms.r.h[1]); beltInHand(c, hx, hy - 10, t, EV.belt, KS.s); }
  // Emojis
  if (hook) emojiPop(c, t, L.c1.start + 0.05, '😱', 860, 330, 140, 0.12);
  else { emojiPop(c, t, L.c1b.start + 0.05, '😱', 860, 330, 140, 0.12); emojiPop(c, t, EV.drop + 0.1, '🩲', 860, 330, 140, -0.1);
    emojiPop(c, t, L.c5.start, '💢', 860, 330, 140, 0.1); emojiPop(c, t, LAUGH + 0.05, '😂', 860, 330, 150, -0.12); }
  if (!hook && t > L.k9.start) sweat(c, toW(CS, -95, -230)[0], toW(CS, -95, -230)[1], 1.0, seg(t, L.k9.start, L.k9.start + 1.6));
}

// ================================================================== NAHE EINSTELLUNGEN
function cuPerson(c, who, t, x, ny, s, mood, armsFn, extra = {}) {
  const F = face(who, t, Object.assign({ mood }, extra.face || {}));
  const S = Object.assign(F, { x, y: ny, s, t, beat: beat(who, t), lean: extra.lean || 0, tilt: (extra.tilt || 0) + noise1(t * 1.2, who.length) * 0.025, bob: extra.bob || 0,
    legs: extra.legs === undefined ? { amp: 0 } : extra.legs, belt: who === 'chef' && extra.belt !== false, prop: extra.prop, squash: 0 });
  S.arms = armsFn ? smoothArms(armsFn, t) : { l: restArm(-1), r: restArm(1) };
  drawPerson(c, who, S);
  return S;
}
function backHeads(c, t) { // sitzende Belegschaft von hinten (Vordergrund)
  const P2 = [['#5A3424', UNI.shirt, 60], ['#1E1A1A', UNI.shirt, 300], [P.empHair, P.shirtB, 560], ['#D8B25A', UNI.shirt, 800], ['#B5532A', UNI.shirt, 1040]];
  for (const [hair, shirt, x] of P2) { const y = 1790 + Math.sin(t * 1.3 + x) * 3;
    rr(c, x - 150, y + 40, 300, 260, 90); fs(c, shirt, 5);
    ell(c, x, y - 20, 92, 104); fs(c, hair, 5); }
}
function meetChef(c, t) {
  c.drawImage(BG.meet, 0, 0);
  const tA = wordT('c2', 11), tG = wordT('c2', 13), tK = wordT('c2', 5);
  cuPerson(c, 'chef', t, 440, 1060, 1.3, t > tA - 0.1 ? 'stern' : 'serious', tt => {
    if (tt < tK - 0.15) { const k = eo(seg(tt, L.c2.start, L.c2.start + 0.3)); return { l: cuArm(-1, k, [-150, 110], 'open', 0, { rot: -0.3 }), r: cuArm(1, k, [150, 110], 'open', 0, { rot: 0.3 }) }; }
    if (tt < tA - 0.2) { const w = Math.sin(tt * 10) * 10; return { r: cuArm(1, 1, [185 + w, -30], 'point', 0, { rot: -0.1 }) }; }
    if (tt < tG - 0.15) { const k = eback(seg(tt, tA - 0.2, tA + 0.05), 1.3); return { l: cuArm(-1, k, [-220, 40], 'open', 0, { rot: -0.6 }), r: cuArm(1, k, [220, 40], 'open', 0, { rot: 0.6 }) }; }
    const k = eo(seg(tt, tG - 0.15, tG + 0.15)), pull = Math.sin(clamp((tt - wordT('c2', 14)) * 5, 0, Math.PI)) * 30;
    return { l: cuArm(-1, k, [-150 + pull, 370], 'fist', 0, { rot: 0.2, el: [-240, 255] }), r: cuArm(1, k, [150 - pull, 370], 'fist', 0, { rot: -0.2, el: [240, 255] }) };
  }, { legs: { amp: 0 } });
  backHeads(c, t);
  emojiPop(c, t, wordT('c2', 5), '💸', 850, 470, 140, 0.12);
  emojiPop(c, t, tG, '🪢', 850, 470, 140, -0.1);
}
function meetKevin(c, t) {
  c.drawImage(BG.meet, 0, 0);
  const low = sd => cuArm(sd, 1, [sd * 200, 440], 'relaxed', 0, { el: [sd * 218, 262], rot: sd * 0.1 });
  colleague(c, 'ava', 80, 1150, 1.05, t, { mood: 'sad', turn: 0.4, px: 0.6, legs: null, arms: { l: low(-1), r: low(1) } });
  colleague(c, 'felix', 1000, 1150, 1.05, t, { mood: 'sad', turn: -0.4, px: -0.6, legs: null, arms: { l: low(-1), r: low(1) } });
  const nod = Math.max(0, Math.sin(clamp((t - EV.nod) / 0.55, 0, 1) * Math.PI * 2)) ;
  cuPerson(c, 'mit', t, 540, 1080, 1.3, 'nodSerious', tt => ({ l: low(-1), r: low(1) }), { bob: 16 * nod, tilt: 0.02, face: { py: 0.2 + 0.6 * nod, px: -0.2 } });
}
function kitchen(c, t) {
  c.drawImage(BG.kitchen, 0, 0);
  const tp = EV.plug, on = t < tp, pulled = eback(seg(t, tp - 0.05, tp + 0.2), 1.3);
  // Ava mit Tasse
  const AS = cuPerson(c, 'ava', t, 260, 1060, 1.02, speaking('ava', t) ? 'sad' : (t > L.k3.start + 0.5 ? 'outraged' : 'sad'),
    tt => ({ l: cuArm(-1, 1, [-40, 130], 'relaxed', 0, { rot: 0.3 }) }), { face: { turn: 0.35, px: 0.8 } });
  const mh = toW(AS, -40, 130); rr(c, mh[0] - 10, mh[1] - 70, 70, 80, 10); fs(c, '#E8590C', 4);
  // Kevin zieht den Stecker
  const sock = [950, 945];
  const KS = cuPerson(c, 'mit', t, 600, 1000, 1.0, 'deadpan', tt => {
    const r = [(sock[0] - 600) / 1.0, (sock[1] - 1000) / 1.0];
    const p = eback(seg(tt, tp - 0.05, tp + 0.2), 1.3), pt = eo(seg(tt, wordT('k3', 6) - 0.15, wordT('k3', 6) + 0.1));
    const R = tt < tp - 0.5 ? cuArm(1, eo(seg(tt, T.coffee, T.coffee + 0.4)), r, 'fist', 0, { rot: -0.6 }) : cuArm(1, 1, [lerp(r[0], 250, p), lerp(r[1], -60, p)], 'fist', 0, { rot: -0.6 });
    const Lh = pt > 0.01 ? cuArm(-1, pt, [-210, 60], 'point', 0, { rot: 0.1, flip: 1 }) : null;
    return Lh ? { r: R, l: Lh } : { r: R };
  }, { face: { turn: -0.3, px: speaking('mit', t) ? -0.8 : -0.5 } });
  coffeeMachine(c, 880, 1408, on, t);
  // Kabel Maschine -> Steckdose / Hand
  const hand = pulled > 0 ? toW(KS, KS.arms.r.h[0], KS.arms.r.h[1]) : sock;
  c.strokeStyle = '#222'; c.lineWidth = 8; c.lineCap = 'round'; c.beginPath(); c.moveTo(990, 1220); c.quadraticCurveTo(1040, 1100, hand[0] + 10, hand[1] + 10); c.stroke();
  c.fillStyle = '#F4F4F0'; rr(c, hand[0] - 14, hand[1] - 18, 40, 36, 8); c.fill(); c.strokeStyle = INK; c.lineWidth = 3; c.stroke();
  counter(c, 1420);
  emojiPop(c, t, tp + 0.05, '🔌', 850, 470, 140, 0.12);
  emojiPop(c, t, wordT('k3', 2), '😴', 850, 470, 140, -0.1);
}
function toiletScene(c, t) {
  c.drawImage(BG.toilet, 0, 0);
  toiletDoor(c);
  const ts = EV.toilet + 0.15;
  colleague(c, 'felix', 190, 870, 0.74, t, { mood: speaking('felix', t) || t < L.k4.start ? 'outraged' : 'sad', turn: 0.35, px: 0.8, legs: { amp: 0 },
    arms: t > L.l2.start - 0.1 ? { l: { h: [-150, 400], kind: 'relaxed', bend: -1, flip: 1 }, r: { h: [300, 60], kind: 'point', bend: 1 } } : undefined });
  toiletSign(c, t, ts);
  const up = eo(seg(t, EV.toilet, ts)) * (1 - eio(seg(t, ts + 0.5, ts + 0.9)));
  const shrug = eback(seg(t, wordT('k4', 8) - 0.2, wordT('k4', 8) + 0.1), 1.3);
  const KF = face('mit', t, { mood: 'deadpan', turn: -0.3, px: -0.8 });
  const KS = Object.assign(KF, { x: 880, y: 870, s: 0.72, t, beat: beat('mit', t), legs: { amp: 0 } });
  KS.arms = up > 0.02 ? { l: { h: [lerp(-150, -260, up), lerp(400, -60, up)], kind: 'open', bend: -1, flip: 1, rot: 0.3 }, r: { h: [150, 400], kind: 'relaxed', bend: 1, flip: -1 } }
    : (shrug > 0.01 ? { l: { h: [-210, lerp(400, 230, shrug)], kind: 'open', bend: -1, flip: 1, rot: -0.5 }, r: { h: [210, lerp(400, 230, shrug)], kind: 'open', bend: 1, flip: -1, rot: 0.5 } }
    : { l: { h: [-150, 400], kind: 'relaxed', bend: -1, flip: 1 }, r: { h: [150, 400], kind: 'relaxed', bend: 1, flip: -1 } });
  drawPerson(c, 'mit', KS);
  // Klebebandrolle in der rechten Hand
  const rh = toW(KS, KS.arms.r.h[0], KS.arms.r.h[1]); ell(c, rh[0] + 6, rh[1] + 10, 20, 20); c.lineWidth = 10; c.strokeStyle = '#C8C8C8'; c.stroke();
  emojiPop(c, t, wordT('l2', 0), '🧻', 850, 470, 140, 0.12);
  emojiPop(c, t, wordT('k4', 7), '💩', 850, 470, 140, -0.1);
}
function lampsScene(c, t) {
  c.drawImage(BG.office, 0, 0);
  const LX = [80, 240, 400, 560, 720, 880], offT = [null, null, null, EV.lamps + 0.78, EV.lamps + 0.53, EV.lamps + 0.28];
  const offN = offT.filter(x => x !== null && t >= x).length;
  for (let i = 0; i < 6; i++) pendant(c, LX[i], 280, offT[i] === null || t < offT[i], t);
  // Ava am Schreibtisch
  const AS = cuPerson(c, 'ava', t, 300, 1180, 1.0, speaking('ava', t) ? (t > wordT('l3', 4) ? 'outraged' : 'squint') : (t > L.k5.start ? 'outraged' : 'squint'), tt => {
    const k = eback(seg(tt, wordT('l3', 4) - 0.2, wordT('l3', 4) + 0.1), 1.3);
    return k > 0.01 ? { l: cuArm(-1, k, [-200, 20], 'open', 0, { rot: -0.4 }), r: cuArm(1, k, [200, 20], 'open', 0, { rot: 0.4 }) } : {};
  }, { face: { turn: 0.4, px: 0.6, py: speaking('ava', t) ? 0.4 : -0.5 } });
  c.fillStyle = '#B9BEC5'; c.beginPath(); c.moveTo(170, 1372); c.lineTo(430, 1372); c.lineTo(450, 1250); c.lineTo(190, 1250); c.closePath(); c.fill(); // Laptop
  c.fillStyle = '#E8EDF1'; c.fillRect(-20, 1370, 700, 40); c.fillStyle = '#C9D0D6'; c.fillRect(-20, 1410, 700, 600);
  // Leiter + Kevin
  ladder(c, 800, 1190, 1720);
  const KF = face('mit', t, { mood: 'deadpan', turn: -0.35, px: -0.8, py: t > L.l3.start ? 0.8 : -0.9 });
  const KS = Object.assign(KF, { x: 800, y: 560, s: 0.66, t, beat: beat('mit', t), legs: { amp: 0 } });
  const reach = i => { const lx = LX[5 - i]; return [(lx - 800) / 0.66, (292 - 560) / 0.66]; };
  let ri = -1; for (let i = 0; i < 3; i++) if (t >= offT[5 - i] - 0.3 && t < offT[5 - i] + 0.15) ri = i;
  const work = t < EV.lamps + 1.0;
  if (work && ri >= 0) { const [hx, hy] = reach(ri); const tw = Math.sin(t * 30) * 4;
    KS.arms = { l: { h: [hx - 40, hy + 30], kind: 'open', bend: -1, flip: 1 }, r: { h: [hx + 10 + tw, hy + 10], kind: 'fist', bend: 1, flip: -1 } }; }
  else if (work) KS.arms = { l: { h: [-60, -300], kind: 'open', bend: -1, flip: 1 }, r: { h: [120, -330], kind: 'fist', bend: 1, flip: -1 } };
  else { const p = eback(seg(t, wordT('k5', 0) - 0.15, wordT('k5', 0) + 0.15), 1.3);
    KS.arms = { l: { h: [-150, 400], kind: 'relaxed', bend: -1, flip: 1 }, r: { h: [lerp(150, 210, p), lerp(400, 120, p)], kind: 'fist', bend: 1, flip: -1 } }; }
  drawPerson(c, 'mit', KS);
  if (!work) { const [bx, by] = toW(KS, KS.arms.r.h[0], KS.arms.r.h[1]); ell(c, bx + 6, by - 30, 20, 26); fs(c, '#F5F0D8', 3); rr(c, bx - 6, by - 8, 24, 18, 3); fs(c, '#AAB', 3); }
  // Raum wird dunkler
  c.fillStyle = `rgba(10,14,30,${0.12 * offN})`; c.fillRect(0, 0, W, H);
  emojiPop(c, t, EV.lamps + 0.3, '💡', 850, 470, 140, 0.12);
  emojiPop(c, t, wordT('k5', 0), '👌', 850, 470, 140, -0.1);
}
function parkWide(c, t) {
  c.drawImage(BG.park, 0, 0);
  const tin = EV.park, car = eo(seg(t, tin, tin + 1.7));
  const cx = lerp(1600, 780, car), cy = 1330;
  // Chef steigt aus (taucht hinter dem Auto auf)
  if (t >= EV.door - 0.2) { const up = eo(seg(t, EV.door - 0.2, EV.door + 0.3));
    const CF = face('chef', t, { mood: 'jovial', turn: -0.2, px: -0.8 });
    drawPerson(c, 'chef', Object.assign(CF, { x: 820, y: 690 + (1 - up) * 180, s: 0.62, t, legs: { amp: 0 }, belt: true,
      arms: { l: { h: [-150, 380], kind: 'relaxed', bend: -1, flip: 1 }, r: { h: [210, 90 - 40 * up], kind: 'open', bend: 1, flip: -1, rot: -0.5 } } })); }
  c.save(); c.translate(cx, cy); c.scale(3.4, 3.4); porschePop(c, t, tin - 1, 0, 0, car < 0.98); c.restore();
  // Kevin + Felix im Vordergrund
  const fp = eback(seg(t, wordT('l4', 0) - 0.1, wordT('l4', 0) + 0.2), 1.3);
  colleague(c, 'felix', 150, 1010, 0.86, t, { mood: 'excited', turn: 0.4, px: 0.9, legs: { amp: 0 },
    arms: { l: { h: [-150, 400], kind: 'relaxed', bend: -1, flip: 1 }, r: { h: [lerp(150, 330, fp), lerp(400, 80, fp)], kind: fp > 0.5 ? 'point' : 'relaxed', bend: 1 } } });
  const KF = face('mit', t, { mood: 'deadpan', turn: 0.35, px: 0.9 });
  drawPerson(c, 'mit', Object.assign(KF, { x: 380, y: 1030, s: 0.86, t, legs: { amp: 0 }, beat: beat('mit', t),
    arms: { l: { h: [-150, 400], kind: 'relaxed', bend: -1, flip: 1 }, r: { h: [150, 400], kind: 'relaxed', bend: 1, flip: -1 } } }));
  emojiPop(c, t, EV.park + 0.9, '🏎️', 850, 470, 150, 0.1);
}
function parkChef(c, t, react) {
  c.drawImage(BG.park, 0, 0);
  c.save(); c.translate(620, 1330); c.scale(3.4, 3.4); porschePop(c, 5, 0, 0, 0, false); c.restore();
  const tF = wordT('c3', 1), tS = wordT('c3', 2), tW = wordT('c3', 7);
  const S = cuPerson(c, 'chef', t, 470, 1090, 1.3, react ? 'busted' : 'jovial', react ? (tt => ({ l: cuArm(-1, 1, [-160, 150], 'open', 0, { rot: -0.2 }), r: cuArm(1, 1, [170, 130], 'open', 0, { rot: 0.3 }) })) : (tt => {
    if (tt < tS - 0.15) { const k = eback(seg(tt, tF - 0.2, tF + 0.1), 1.3); return { r: cuArm(1, k, [225, 70], 'open', 0, { rot: -0.9 }) }; }
    if (tt < tW - 0.25) { const k = eback(seg(tt, tS - 0.15, tS + 0.1), 1.3); return { r: cuArm(1, k, [175, -40], 'point', 0, { rot: -0.1 }) }; }
    const k = eo(seg(tt, tW - 0.25, tW)), tap = Math.max(0, Math.sin((tt - tW) * 12)) * 8;
    return { l: cuArm(-1, k, [-128, -150 + tap], 'point', 0, { rot: 0.25, flip: 1, el: [-230, 150] }) };
  }), { legs: { amp: 0 } });
  if (react) { sweat(c, 690, 700, 1.4, seg(t, T.react + 0.1, T.react + 1.0)); emojiPop(c, t, T.react + 0.1, '😬', 850, 470, 150, -0.1); }
  else { emojiPop(c, t, tF, '😎', 850, 470, 140, 0.12); emojiPop(c, t, wordT('c3', 3), '💸', 850, 470, 140, -0.1); }
}
function parkKevin(c, t) {
  c.drawImage(BG.park, 0, 0);
  const tK = wordT('k6', 5), tP = wordT('k6', 9);
  cuPerson(c, 'mit', t, 540, 1070, 1.3, 'deadpan', tt => {
    const k1 = eo(seg(tt, tK - 0.25, tK)), k2 = eback(seg(tt, tP - 0.25, tP + 0.05), 1.3);
    const out = {};
    if (k1 > 0.01) out.l = cuArm(-1, k1, [-150, 175], 'point', 0, { rot: 0.5, flip: 1 });
    if (k2 > 0.01) out.r = cuArm(1, k2, [195, -110], 'open', 0, { rot: -0.6 });
    return out;
  }, { face: { turn: -0.3, px: -0.7 } });
  emojiPop(c, t, tK, '☕', 230, 470, 130, -0.1);
  emojiPop(c, t, tP, '🏎️', 850, 470, 150, 0.1);
}
function hallChef(c, t) {
  c.drawImage(BG.hall, 0, 0);
  const tk = wordT('c4', 0);
  cuPerson(c, 'chef', t, 520, 1070, 1.3, 'stern', tt => { const k = eback(seg(tt, tk - 0.2, tk + 0.1), 1.3);
    return { r: cuArm(1, k, [210, 60], 'point', 0, { rot: 1.15, el: [240, 245] }), l: cuArm(-1, eo(seg(tt, tk, tk + 0.3)), [-160, 385], 'fist', 0, { el: [-262, 255] }) }; }, { legs: { amp: 0 }, face: { turn: 0.35, px: 0.9 } });
  emojiPop(c, t, tk + 0.1, '😤', 850, 470, 140, 0.12);
}
function hallKevin(c, t) {
  c.drawImage(BG.hall, 0, 0);
  const tA = wordT('k7', 6), tL = wordT('k7', 7);
  cuPerson(c, 'mit', t, 560, 1070, 1.3, 'deadpan', tt => {
    const k = eback(seg(tt, tA - 0.3, tA), 1.3) * (1 - eo(seg(tt, tL - 0.25, tL - 0.05))), u = eback(seg(tt, tL - 0.2, tL + 0.1), 1.4);
    if (u > 0.01) return { r: cuArm(1, u, [175, -60], 'point', 0, { rot: -0.1 }) };
    return k > 0.01 ? { l: cuArm(-1, k, [-200, 130], 'open', 0, { rot: -0.5 }), r: cuArm(1, k, [200, 130], 'open', 0, { rot: 0.5 }) } : {};
  }, { face: { turn: -0.35, px: -0.85 } });
  emojiPop(c, t, tL, '☝️', 850, 470, 140, 0.1);
}

// ================================================================== OVERLAYS
const PUNCH = new Set(['KEVIN!', 'ALLE', 'ALLE?', 'SCHNALLEN!', 'ERNST!', 'GESTRICHEN!', 'SCHEISS', 'PERFEKT.', 'KAFFEEWEISE', 'PORSCHEWEISE!', 'FIRMENWAGEN!', 'NICHT!', 'UNTEN,', 'GENAU', 'VOR?!', 'KAFFEE?', 'ERNST?', 'ABSETZBAR!']);
const TAG = { chef: ['CHEF', '#FF8A5B'], mit: ['KEVIN', '#5EF0C8'], ava: ['KOLLEGIN', '#FFB3D9'], felix: ['KOLLEGE', '#9AD0FF'] };
function captions(c, t) {
  if (t < TL.intro || t >= ENDC || (t >= FR && t < FE)) return;
  const line = TL.lines.find(l => t >= l.start - 0.05 && t <= l.end + 0.12);
  if (!line) return;
  const toks = line.text.split(' '), ws = line.words;
  if (!ws.length || t < ws[0].start - 0.06) return;
  const chunks = []; let cur = [];
  toks.forEach((tk, i) => { cur.push(i);
    const len = cur.map(j => toks[j]).join(' ').length;
    if (cur.length >= 3 || len >= 15 || /[.,!?:]$/.test(tk)) { chunks.push(cur); cur = []; } });
  if (cur.length) chunks.push(cur);
  let ch = chunks[0];
  for (const k of chunks) if (ws[k[0]] && t >= ws[k[0]].start - 0.06) ch = k;
  const [tag, spk] = TAG[line.speaker];
  const words = ch.map(j => toks[j].toUpperCase());
  const font = (sz) => `700 ${sz}px DejaVuB`;
  let fs = 62; const sizes = () => words.map(w => PUNCH.has(w) ? fs * 1.22 : fs);
  const meas = () => { const sz = sizes(); return words.map((w, i) => { c.font = font(sz[i]); return c.measureText(w).width; }); };
  let widths = meas(); const gap = () => fs * 0.45;
  while (widths.reduce((a, b) => a + b, 0) + gap() * (words.length - 1) > 800 && fs > 32) { fs -= 3; widths = meas(); }
  const sz = sizes(), total = widths.reduce((a, b) => a + b, 0) + gap() * (words.length - 1);
  const y = 1386, bh = Math.max(...sz) * 1.35;
  let shownW = 0; words.forEach((w, i) => { const wd = ws[ch[i]]; if (!wd || t >= wd.start - 0.05) shownW = widths.slice(0, i + 1).reduce((a, b) => a + b, 0) + gap() * i; });
  c.fillStyle = 'rgba(10,10,14,0.62)'; rr(c, 540 - total / 2 - 30, y - bh / 2 - 4, Math.max(shownW, widths[0]) + 60, bh + 8, 22); c.fill();
  c.font = '800 32px Inter'; const tw = c.measureText(tag).width + 30;
  c.fillStyle = spk; rr(c, 540 - tw / 2, y - bh / 2 - 48, tw, 42, 21); c.fill();
  c.fillStyle = '#111'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(tag, 540, y - bh / 2 - 26);
  let x = 540 - total / 2;
  words.forEach((w, i) => {
    const wi = ch[i], wd = ws[wi];
    const shown = !wd || t >= wd.start - 0.05;
    const active = wd && shown && t <= (ws[wi + 1] ? ws[wi + 1].start : line.end + 0.3);
    const pop = wd ? eback(seg(t, wd.start - 0.05, wd.start + 0.09), 1.6) : 1;
    if (shown) {
      const pp = 1 + (pop - 1) * Math.min(1, 160 / widths[i]);
      c.save(); c.translate(x + widths[i] / 2, y); c.scale(pp, pp);
      c.font = font(sz[i]); c.textAlign = 'center'; c.textBaseline = 'middle';
      c.lineJoin = 'round'; c.lineWidth = sz[i] * 0.16; c.strokeStyle = '#0d0d0d'; c.strokeText(w, 0, 2);
      c.fillStyle = (active || PUNCH.has(w)) ? '#FFE14D' : '#FFFFFF'; c.fillText(w, 0, 2);
      c.restore();
    }
    x += widths[i] + gap();
  });
}
const PALE = '#E79A93';
function textBlock(c, lines, cy, maxW = 860) { // lines: [text, color, size]
  c.textAlign = 'center'; c.textBaseline = 'middle';
  let sc = 1;
  for (const [txt, , sz] of lines) { c.font = `900 ${sz}px Unbounded`; sc = Math.min(sc, maxW / (c.measureText(txt).width + sz * 0.3)); }
  const hs = lines.map(l => l[2] * sc * 1.22), tot = hs.reduce((a, b) => a + b, 0);
  let y = cy - tot / 2;
  lines.forEach(([txt, col, sz], i) => { const s = sz * sc;
    c.font = `900 ${s}px Unbounded`; c.lineJoin = 'round'; c.lineWidth = s * 0.2; c.strokeStyle = '#4A1512';
    c.strokeText(txt, 0, y + hs[i] / 2 + 2); c.fillStyle = col; c.fillText(txt, 0, y + hs[i] / 2 + 2); y += hs[i]; });
}
function paleCard(c) {
  const g = c.createRadialGradient(540, 860, 100, 540, 960, 1300); g.addColorStop(0, '#EDA9A2'); g.addColorStop(1, '#D9837B');
  c.fillStyle = g; c.fillRect(0, 0, W, H);
}
function redSign(c, lines, maxW = 900) { // lines: [text, color, size] — Serien-Schild (rot, wie Titelkarte)
  c.textAlign = 'center'; c.textBaseline = 'middle';
  let sc = 1;
  for (const [txt, , sz] of lines) { c.font = `900 ${sz}px Unbounded`; sc = Math.min(sc, (maxW - 90) / c.measureText(txt).width); }
  const hs = lines.map(l => l[2] * sc * 1.18), tot = hs.reduce((a, b) => a + b, 0);
  let w = 0; lines.forEach(([txt, , sz]) => { c.font = `900 ${sz * sc}px Unbounded`; w = Math.max(w, c.measureText(txt).width); });
  w += 80; const pad = lines[0][2] * sc * 0.32;
  c.save(); c.rotate(-0.025);
  c.shadowColor = 'rgba(0,0,0,0.35)'; c.shadowBlur = 30; c.shadowOffsetY = 10;
  c.fillStyle = '#E0312B'; rr(c, -w / 2, -tot / 2 - pad, w, tot + pad * 2, 28); c.fill();
  c.shadowColor = 'transparent';
  let y = -tot / 2;
  lines.forEach(([txt, col, sz], i) => { c.font = `900 ${sz * sc}px Unbounded`; c.fillStyle = col; c.fillText(txt, 0, y + hs[i] / 2 + 3); y += hs[i]; });
  c.restore();
}
function cardBg(c, tt) { // eingefrorenes, weichgezeichnetes Szenenbild hinter dem Schild
  const sh = SHOTS.find(s => tt >= s[0] && tt < s[1]) || SHOTS[SHOTS.length - 1];
  c.save(); c.filter = 'blur(10px)'; withCam(c, W / 2, H / 2, 1.06, () => renderShot(c, tt, sh)); c.restore();
  c.fillStyle = 'rgba(20,10,10,0.25)'; c.fillRect(0, 0, W, H);
}
function introCard(c, t) {
  cardBg(c, TL.intro + 0.05);
  const k = eback(seg(t, 0, 0.3), 1.6);
  c.save(); c.translate(540, 820); c.scale(k, k);
  redSign(c, [['POV: Dein Chef sagt:', '#FFFFFF', 64], ['WIR MÜSSEN', '#FFE14D', 110], ['ALLE SPAREN!', '#FFE14D', 110]]);
  c.restore();
}
function endCard(c, t) {
  cardBg(c, ENDC - 0.05);
  const d = t - ENDC, k = eback(seg(d, 0, 0.3), 1.6);
  c.save(); c.translate(540, 860); c.scale(k, k);
  redSign(c, [['JETZT MAL EHRLICH:', '#FFFFFF', 70], ['WAS WÄRE BEI', '#FFE14D', 104], ['EUCH ALS ERSTES', '#FFE14D', 104], ['GESTRICHEN', '#FFE14D', 104], ['WORDEN?', '#FFE14D', 104]]);
  c.restore();
}
function freezeOverlay(c, t) {
  const d = t - FR;
  c.save(); c.globalCompositeOperation = 'saturation'; c.fillStyle = 'hsl(0,0%,50%)'; c.globalAlpha = 0.85; c.fillRect(0, 0, W, H); c.restore();
  c.fillStyle = 'rgba(15,15,25,0.35)'; c.fillRect(0, 0, W, H);
  c.fillStyle = `rgba(255,255,255,${0.8 * (1 - eo(seg(d, 0, 0.2)))})`; c.fillRect(0, 0, W, H);
  const k = eback(seg(d, 0.12, 0.35), 1.8);
  c.save(); c.translate(540, 900); c.scale(k, k);
  c.font = '900 84px Unbounded'; c.textAlign = 'center'; c.textBaseline = 'middle';
  const txt = 'Eine Woche vorher …', w = c.measureText(txt).width;
  const sc = Math.min(1, 840 / (w + 80)); c.scale(sc, sc);
  c.fillStyle = 'rgba(12,12,16,0.88)'; rr(c, -w / 2 - 50, -80, w + 100, 160, 30); c.fill();
  c.fillStyle = '#FFFFFF'; c.fillText(txt, 0, 4);
  c.restore();
}

// ================================================================== FRAME
function renderShot(c, t, sh) {
  const [a, b, type, o] = sh;
  if (type === 'hall') hallScene(c, t, o);
  else if (type === 'meetChef') meetChef(c, t);
  else if (type === 'meetKevin') meetKevin(c, t);
  else if (type === 'kitchen') kitchen(c, t);
  else if (type === 'toilet') toiletScene(c, t);
  else if (type === 'lamps') lampsScene(c, t);
  else if (type === 'parkWide') parkWide(c, t);
  else if (type === 'parkChef') parkChef(c, t, false);
  else if (type === 'parkKevin') parkKevin(c, t);
  else if (type === 'parkReact') parkChef(c, t, true);
  else if (type === 'hallChef') hallChef(c, t);
  else if (type === 'hallKevin') hallKevin(c, t);
}
function camFor(t, sh) {
  const z = 1.035; let [cx, cy] = handheld(t, 3); cx += W / 2; cy += H / 2;
  if (sh[2] === 'hall' && !sh[3].hook) { const [sx, sy] = shake(t, EV.belt + 0.05, 10, 0.3); cx += sx; cy += sy; }
  return [cx, cy, z];
}
function renderFrame(fi) {
  const t = fi / FPS;
  ctx.save();
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  if (t < TL.intro) introCard(ctx, t);
  else if (t >= ENDC) endCard(ctx, t);
  else {
    const frozen = t >= FR && t < FE, tt = frozen ? FR - 0.001 : t;
    const sh = SHOTS.find(s => tt >= s[0] && tt < s[1]) || SHOTS[SHOTS.length - 1];
    const [cx, cy, z] = camFor(tt, sh);
    withCam(ctx, cx, cy, z, () => renderShot(ctx, tt, sh));
    vignette(ctx, 0.3);
    if (frozen) freezeOverlay(ctx, t);
    captions(ctx, t);
  }
  grain(ctx, t);
  ctx.restore();
}
function renderSheet() {
  const c = ctx;
  c.fillStyle = '#EDEAE4'; c.fillRect(0, 0, W, H);
  c.font = '900 56px Unbounded'; c.textAlign = 'center'; c.fillStyle = '#1b1b1b'; c.fillText('FIGUREN: SPAREN', 540, 120);
  const rows = [['chef', 290, 330, 0.62], ['mit', 790, 330, 0.62], ['ava', 160, 1120, 0.5], ['felix', 420, 1120, 0.5], ['jonas', 680, 1120, 0.5], ['mia', 930, 1120, 0.5]];
  for (const [who, x, y, s] of rows) { const F = face(who, 0.5, { mood: who === 'chef' ? 'serious' : 'deadpan', turn: 0, px: 0 });
    drawPerson(c, who, Object.assign(F, { x, y, s, t: 0.5, legs: { amp: 0 }, belt: who === 'chef', arms: { l: { h: [-150, 400], kind: 'relaxed', bend: -1, flip: 1 }, r: { h: [150, 400], kind: 'relaxed', bend: 1, flip: -1 } } }));
    c.font = '900 34px Inter'; c.fillStyle = '#222'; c.fillText(who === 'mit' ? 'KEVIN' : who.toUpperCase(), x, y + 640 * s + 30); }
}

async function init() {
  await document.fonts.load('900 80px Unbounded'); await document.fonts.load('900 80px Inter'); await document.fonts.load('800 30px Inter'); await document.fonts.load('700 62px DejaVuB');
  BG.hall = buildHallBG('cu'); BG.hallWide = buildHallBG('wide'); BG.meet = buildHallBG('meet');
  BG.kitchen = buildKitchenBG(); BG.toilet = buildToiletBG(); BG.office = buildOfficeBG(); BG.park = buildParkBG();
  return true;
}
window.init = init; window.renderFrame = renderFrame; window.renderSheet = renderSheet;
window.grab = (q = 0.93) => cv.toDataURL('image/jpeg', q);
window.grabPng = () => cv.toDataURL('image/png');
