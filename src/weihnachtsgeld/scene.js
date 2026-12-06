// "Der Chef hat immer Recht!" – 2D-Animation, gezeichnet auf <canvas> (1080x1920).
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
  if (who === 'mit') { // stubble

  } else { // jowls / double chin
    c.strokeStyle = ch.shade; c.lineWidth = 5; c.lineCap = 'round';
    c.beginPath(); c.arc(fx * 0.5, HCY + ch.chinY - 46, 44, 0.35, Math.PI - 0.35); c.stroke();
  }
  c.restore();
  drawHair(c, who, ch);
  // eyes
  const ey = HCY - 4;
  for (const s of [-1, 1]) drawEye(c, ch, fx + s * ch.eyeSep, ey, E, s);
  if (who === 'mit') { c.fillStyle = 'rgba(230,120,100,0.16)'; for (const s of [-1, 1]) { ell(c, fx + s * 62, ey + 44, 24, 13); c.fill(); } }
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
  const hs = ch === CHAR.mit ? 1.16 : 1.22;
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
  const el = A.el || [side * 212 + (hx - side * 212) * 0.18, 305];
  const sleeve = ch.shirt;
  const hose = (a, b, w0, w1, col, t0 = 0, t1 = 1, bend = 0) => {
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const cp = [(a[0] + b[0]) / 2 - (b[1] - a[1]) / d * bend, (a[1] + b[1]) / 2 + (b[0] - a[0]) / d * bend];
    hosePath(c, a, b, cp, t0, t1, w0, w1); c.fillStyle = col; c.fill(); c.lineWidth = 4.5; c.strokeStyle = INK; c.lineJoin = 'round'; c.stroke();
  };
  hose(sh, el, 62, 58, sleeve, 0, 1, side * 6);                               // upper arm along the body
  const dir = Math.atan2(hy - el[1], hx - el[0]);
  const wr = [hx - Math.cos(dir) * 4, hy - Math.sin(dir) * 4];
  if (who === 'mit') {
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
function restArm(side) { return { cu: true, h: REST(side), kind: 'open', rot: side * 0.12, el: [side * 215, 300] }; }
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
  const Lr = Math.max(d * 1.12, Math.min(215, d + 70));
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
  if (who === 'mit') {
    fill(ch.skin, 0.45, 0.97, lerp(W0, W1, 0.45) - 6, W1 - 6);
    drawHand(c, ch, end[0], end[1], A.kind || 'relaxed', dir, flip);
    fill(sleeve, 0.0, 0.5, W0, lerp(W0, W1, 0.5));
    fill(ch.shirtShade, 0.43, 0.53, lerp(W0, W1, 0.45) + 6, lerp(W0, W1, 0.53) + 6);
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
  if (ch === CHAR.chef && !(G.amp > 0)) { // Chef steht: weite Anzughose wie vorher, nur mit Spalt zwischen den Beinen
    const wa = ch.waist * 1.08;
    c.beginPath(); c.moveTo(-wa, 425); c.lineTo(wa, 425); c.lineTo(wa - 6, 905); c.lineTo(30, 905); c.lineTo(6, 505);
    c.lineTo(-6, 505); c.lineTo(-30, 905); c.lineTo(-wa + 6, 905); c.closePath();
    c.fillStyle = ch.pants; c.fill(); c.lineWidth = 5; c.strokeStyle = INK; c.stroke();
    c.strokeStyle = 'rgba(255,255,255,0.07)'; c.lineWidth = 4;                       // Bügelfalten
    for (const sd of [-1, 1]) { c.beginPath(); c.moveTo(sd * wa * 0.5, 470); c.lineTo(sd * wa * 0.5, 895); c.stroke(); }
    for (const sd of [-1, 1]) { rr(c, sd > 0 ? 20 : -wa - 4, 900, wa - 16, 34, 14); fs(c, ch.shoe); }
    return;
  }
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
  if (who === 'mit') { c.fillStyle = 'rgba(230,120,100,0.16)'; for (const s of [-1, 1]) { ell(c, fx + s * 62, ey + 44, 24, 13); c.fill(); } }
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
  if (S.legs) drawLegs(c, ch, S.legs);
  c.translate(0, 430); c.rotate(S.lean || 0); c.translate(0, -430 + (S.bob || 0));
  if (S.jacketBack) { const j = S.jacketBack; drawJacketHanging(c, j[0], j[1], 0.9, 0.25); }
  // shadow arms behind (shade) if crossing
  const br = S.t !== undefined ? Math.sin(S.t * 2.3 + (who === 'chef' ? 1 : 0)) : 0;
  c.save(); c.translate(0, 440); c.scale(1 + br * 0.006, 1 + br * 0.012); c.translate(0, -440);
  drawTorso(c, who, ch, S);
  c.restore();
  const bt = S.beat || 0;
  c.save(); c.translate(0, 4 - br * 2.5 - bt * 7); c.rotate((S.tilt || 0) + bt * 0.035 * (who === 'chef' ? 1 : -1)); c.scale(1.14, 1.14); drawHead(c, who, S, 0); c.restore();
  c.translate(0, -br * 2);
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

// ================================================================== SHOTS
const FR = TL.freeze, END = TL.total;
const T = {
  stare: L.c1.end + 0.15, c2: L.c2.start - 0.06, k1: L.k1.start - 0.06, c3: L.c3.start - 0.06, k3: L.k3.start - 0.06,
  c5: L.c5.start - 0.1, k4: L.k4.start - 0.08, open: L.k4.end + 0.15, k5: L.k5.start - 0.06, search: L.k5.end + 0.15,
  k7: L.k7.start - 0.08, turn: L.k7.end + 0.3, door: L.c8.start - 0.9, shock: L.c8.end + 0.12, freeze: FR,
};
const SHOTS = [
  [0, T.stare, 'chefMCU', { give: true }],
  [T.stare, T.c2, 'mitCU', { stare: true }],
  [T.c2, T.k1, 'chefCU', { brag: true }],
  [T.k1, T.c3, 'mitCU', { bite: true }],
  [T.c3, T.k3, 'chefCU', { box: true }],
  [T.k3, T.c5, 'mitCU', { motiv: true }],
  [T.c5, T.k4, 'chefMCU', { slam: true }],
  [T.k4, T.open, 'mitCU', { calShow: true }],
  [T.open, T.k5, 'chefCU', { cal: true }],
  [T.k5, T.search, 'mitCU', { motiv: true, k25: true }],
  [T.search, T.k7, 'chefCU', { cal: true, search: true }],
  [T.k7, T.turn, 'mitCU', { eben: true }],
  [T.turn, T.shock, 'chefCU', { cal: true, evil: true }],
  [T.shock, END + 0.01, 'mitCU', { shock: true }],
];

function shake(t, t0, amp, dur = 0.35) {
  const d = t - t0; if (d < 0 || d > dur) return [0, 0];
  const k = amp * Math.pow(1 - d / dur, 2);
  return [noise1(t * 60, 3) * k, noise1(t * 60, 9) * k];
}
function handheld(t, a = 4) { return [noise1(t * 0.9, 1) * a, noise1(t * 0.8, 2) * a]; }
function withCam(c, cx, cy, zoom, fn) { c.save(); c.translate(W / 2, H / 2); c.scale(zoom, zoom); c.translate(-cx, -cy); fn(); c.restore(); }
const wordT = (id, i) => L[id].words[Math.min(i, L[id].words.length - 1)].start;

// ---------------------------------------------------------------- props
function deskPhone(c, x, y, s, ringing, t, call = false) {
  const j = ringing ? Math.sin(t * 90) * 3 : 0;
  c.save(); c.translate(x + j, y); c.scale(s, s);
  c.fillStyle = 'rgba(0,0,0,0.25)'; ell(c, 0, 8, 175, 22); c.fill();
  c.fillStyle = '#26282C'; rr(c, -165, -95, 330, 105, 18); c.fill();
  c.fillStyle = '#1A1B1E'; rr(c, -165, -150, 120, 70, 26); c.fill();           // handset
  c.fillStyle = '#33363B'; for (let i = 0; i < 3; i++) for (let k = 0; k < 4; k++) { rr(c, 80 + i * 24 - 40, -80 + k * 20, 18, 13, 3); c.fill(); }
  const lit = call || (ringing && Math.sin(t * 18) > -0.4);
  c.fillStyle = lit ? '#BFF7FF' : '#4A5A5E'; rr(c, -30, -86, 120, 56, 6); c.fill();
  if (call) { c.fillStyle = '#2BD96B'; ell(c, -140, -20, 9, 9); c.fill(); }
  if (ringing || call) {
    c.fillStyle = '#082A30'; c.font = '900 21px Inter'; c.textAlign = 'center';
    c.fillText('FINANZ-', 30, -64); c.fillText('AMT', 30, -44);
    if (ringing) { ell(c, -140, -20, 8, 8); c.fillStyle = Math.sin(t * 20) > 0 ? '#FF3B30' : '#5a1a18'; c.fill(); }
  }
  c.restore();
  if (ringing) { // ring waves
    c.strokeStyle = 'rgba(255,255,255,0.8)'; c.lineWidth = 6; c.lineCap = 'round';
    for (let k = 0; k < 3; k++) { const ph = ((t * 3 + k / 3) % 1); c.globalAlpha = 1 - ph;
      for (const d of [-1, 1]) { c.beginPath(); c.arc(x + d * (190 + ph * 80) * s, y - 90 * s, 40 * s + ph * 30, d > 0 ? -0.7 : Math.PI - 0.7, d > 0 ? 0.7 : Math.PI + 0.7); c.stroke(); } }
    c.globalAlpha = 1;
  }
}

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
function malleFoto(c, t, t0, tStamp, px = 735, py = 1010, rot = 0.07, sc = 1.2) { // Urlaubsfoto vom Chef + Stempel FIRMENKONTO
  const k = eback(seg(t, t0 - 0.2, t0 + 0.1), 1.8); if (k <= 0) return;
  c.save(); c.translate(px, py); c.rotate(rot + Math.sin(t * 3) * 0.015); c.scale(k * sc, k * sc);
  c.fillStyle = 'rgba(0,0,0,0.25)'; rr(c, -128, -150, 270, 320, 8); c.fill();
  c.fillStyle = '#FFFEF8'; rr(c, -140, -165, 270, 320, 8); c.fill(); c.strokeStyle = INK; c.lineWidth = 4; c.stroke();
  c.save(); c.beginPath(); c.rect(-122, -147, 234, 230); c.clip();
  let g = c.createLinearGradient(0, -147, 0, 83); g.addColorStop(0, '#7CC8F8'); g.addColorStop(0.55, '#BDE6FF'); g.addColorStop(0.56, '#1C9AD6'); g.addColorStop(0.75, '#2FB3E8'); g.addColorStop(0.76, '#F4D58D'); g.addColorStop(1, '#E9C46A');
  c.fillStyle = g; c.fillRect(-122, -147, 234, 230);
  c.fillStyle = '#FFE066'; ell(c, 75, -115, 22, 22); c.fill();
  const F = baseFace('chef'); F.shades = 1; F.mouth.smile = 0.9; F.red = 0.35; F.lid = 0.2;
  drawPersonRaw(c, 'chef', Object.assign(F, { x: -15, y: 20, s: 0.27, t, arms: { l: { h: [-150, 380], kind: 'relaxed', bend: -1 }, r: { h: [150, 120], kind: 'open', bend: 1 } } }));
  c.font = '64px "Noto Color Emoji"'; c.textAlign = 'center'; c.textBaseline = 'middle';
  c.fillText('👒', -12, -102); c.fillText('🍹', 70, -10); c.font = '80px "Noto Color Emoji"'; c.fillText('🌴', -88, -40);
  c.restore();
  c.fillStyle = '#333'; c.font = '700 26px DejaVuB'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('Malle 2026 ☀️', -5, 118);
  const ks = eback(seg(t, tStamp - 0.08, tStamp + 0.08), 2.5);
  if (ks > 0) { c.save(); c.translate(-5, -30); c.rotate(-0.25); c.scale(1.6 - 0.6 * ks, 1.6 - 0.6 * ks); c.globalAlpha = Math.min(1, ks);
    c.strokeStyle = '#E03131'; c.lineWidth = 7; rr(c, -150, -34, 300, 68, 10); c.stroke();
    c.fillStyle = '#E03131'; c.font = '700 29px DejaVuB'; c.fillText('FIRMENKONTO', 0, 3); c.restore(); }
  c.restore();
}
function creditCard(c, S, t, t0) { // goldene Kreditkarte des Chefs
  const h = S.arms.r.h, x = S.x + h[0] * S.s - 15, y = S.y + h[1] * S.s - 95;
  const k = eback(seg(t, t0 - 0.25, t0 + 0.05), 1.8); if (k <= 0) return;
  c.save(); c.translate(x, y); c.rotate(-0.12 + Math.sin(t * 5) * 0.03); c.scale(k, k);
  c.fillStyle = INK; rr(c, -135, -86, 270, 172, 18); c.fill();
  const g = c.createLinearGradient(-130, -80, 130, 80); g.addColorStop(0, '#FFE58A'); g.addColorStop(0.5, '#E8B931'); g.addColorStop(1, '#B8860B');
  c.fillStyle = g; rr(c, -129, -80, 258, 160, 14); c.fill();
  c.fillStyle = 'rgba(255,255,255,0.35)'; c.beginPath(); c.moveTo(-129, -20); c.lineTo(60, -80); c.lineTo(110, -80); c.lineTo(-129, 10); c.fill();
  c.fillStyle = '#D9D2B6'; rr(c, -100, -38, 46, 36, 6); c.fill(); c.strokeStyle = '#9C8A55'; c.lineWidth = 2; c.strokeRect(-92, -30, 30, 20);
  c.fillStyle = '#3B2C05'; c.font = '700 17px DejaVuB'; c.textAlign = 'left'; c.textBaseline = 'middle';
  c.fillText('4711 0815 2026 0001', -105, 28); c.font = '700 18px DejaVuB'; c.fillText('HR. CHEF', -105, 58);
  c.fillStyle = '#3B2C05'; c.font = '900 22px Inter'; c.textAlign = 'right'; c.fillText('GOLD', 112, -54);
  c.restore();
}
function wishList(c, S, t, list) { // Wunschzettel: Kevin hält ihn oben, er rollt bis auf den Boden aus
  const hl = S.arms.l.h, hr = S.arms.r.h;
  const x0 = S.x + hl[0] * S.s - 10, x1 = S.x + hr[0] * S.s + 10, top = S.y + Math.min(hl[1], hr[1]) * S.s + 6;
  const u = eo(seg(t, T.k3 + 0.25, wordT('k3', 4) + 0.35)), len = lerp(60, 1950 - top, u);
  if (t < T.k3 + 0.2) return;
  const w = x1 - x0;
  c.save();
  c.fillStyle = 'rgba(0,0,0,0.25)'; c.fillRect(x0 + 10, top + 12, w, len);
  c.fillStyle = '#FFFDF4'; c.fillRect(x0, top, w, len); c.lineWidth = 4; c.strokeStyle = INK; c.strokeRect(x0, top, w, len);
  c.fillStyle = '#E8DFC8'; rr(c, x0 - 8, top + len - 14, w + 16, 30, 14); c.fill(); c.stroke();      // Papierrolle unten
  c.beginPath(); c.rect(x0 + 2, top + 2, w - 4, len - 18); c.clip();
  c.strokeStyle = 'rgba(120,160,220,0.35)'; c.lineWidth = 2;
  for (let y = top + 78; y < top + len; y += 40) { c.beginPath(); c.moveTo(x0 + 14, y + 8); c.lineTo(x1 - 14, y + 8); c.stroke(); }
  c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#C92A2A'; c.font = '900 30px Inter';
  c.fillText('WUNSCHZETTEL', (x0 + x1) / 2, top + 38);
  c.font = '30px "Noto Color Emoji"'; c.fillText('🎄', x0 + 26, top + 38); c.fillText('🎁', x1 - 26, top + 38);
  const items = ['PlayStation 5', 'iPhone 17 Pro', 'Porsche 911 (deiner)', 'Weihnachtsgeld x2', 'Deine Villa', 'Dein Gehalt', 'Mehr Urlaub', 'Pony', 'Rolex', 'Jacht', 'Firmenanteile', 'Weltfrieden'];
  c.textAlign = 'left'; c.font = '700 25px DejaVuB';
  items.forEach((it, i) => { const y = top + 78 + i * 40; if (y > top + len - 20) return;
    const on = list && wordT('k4', Math.min(i, 3)) <= t && i < 3;
    if (on) { c.fillStyle = 'rgba(255,224,77,0.85)'; c.fillRect(x0 + 12, y - 16, w - 24, 34); }
    c.fillStyle = '#1E3A8A'; c.fillText(`${i + 1}. ${it}`, x0 + 18, y + 2); });
  c.restore();
}
const BITES = [[-0.95, -0.2], [0.75, 0.75]];
function coin(c, x, y, r, t, bitten, tSpark = -1) { // Schoko-Goldtaler (Folie, €-Prägung); bitten: 0/1/2 Bisse (Schoko-Kante sichtbar)
  const spin = tSpark > 0 ? Math.cos(clamp(seg(t, tSpark, tSpark + 0.6)) * Math.PI * 4) : 1, sx = 0.25 + 0.75 * Math.abs(spin);
  const P = Math.ceil(r + 12), cv2 = mkCanvas(2 * P, 2 * P), g2 = cv2.getContext('2d'); g2.translate(P, P);
  const g = g2.createLinearGradient(-r, -r, r, r); g.addColorStop(0, '#FFF1A8'); g.addColorStop(0.45, '#F2C230'); g.addColorStop(1, '#A97C0E');
  g2.fillStyle = INK; ell(g2, 0, 0, r + 4, r + 4); g2.fill(); g2.fillStyle = g; ell(g2, 0, 0, r, r); g2.fill();
  g2.strokeStyle = 'rgba(120,80,0,0.6)'; g2.lineWidth = r * 0.06; ell(g2, 0, 0, r * 0.78, r * 0.78); g2.stroke();
  for (let i = 0; i < 28; i++) { const a = i / 28 * Math.PI * 2; g2.beginPath(); g2.moveTo(Math.cos(a) * r * 0.84, Math.sin(a) * r * 0.84); g2.lineTo(Math.cos(a) * r * 0.97, Math.sin(a) * r * 0.97); g2.stroke(); }
  g2.fillStyle = '#8A6206'; g2.font = `900 ${r * 0.9}px Inter`; g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.fillText('€', 0, r * 0.05);
  g2.fillStyle = 'rgba(255,255,255,0.5)'; ell(g2, -r * 0.35, -r * 0.4, r * 0.25, r * 0.12, -0.6); g2.fill();
  const holes = (k) => { const out = []; for (let b = 0; b < k; b++) { const [bx, by] = BITES[b], cx = bx * r, cy = by * r, a0 = Math.atan2(-cy, -cx);
    out.push([cx, cy, r * 0.55]); for (let i = -2; i <= 2; i++) { const a = a0 + i * 0.42; out.push([cx + Math.cos(a) * r * 0.55, cy + Math.sin(a) * r * 0.55, r * 0.13]); } } return out; };
  if (bitten) { const H = holes(bitten);
    g2.globalCompositeOperation = 'source-atop'; g2.fillStyle = '#4A2A12';               // Schokokante unter der Folie
    for (const [hx, hy, hr] of H) { ell(g2, hx, hy, hr + r * 0.11, hr + r * 0.11); g2.fill(); }
    g2.globalCompositeOperation = 'destination-out';
    for (const [hx, hy, hr] of H) { ell(g2, hx, hy, hr, hr); g2.fill(); }
    g2.globalCompositeOperation = 'source-over'; }
  c.save(); c.translate(x, y); c.scale(sx, 1); c.drawImage(cv2, -P, -P); c.restore();
  if (tSpark > 0) { const d = t - tSpark; if (d > 0 && d < 1.6) { c.save(); c.fillStyle = '#FFFFFF'; c.globalAlpha = 1 - d / 1.6;
    for (let i = 0; i < 6; i++) { const a = i * 1.05 + d * 2, rr_ = r * (1.3 + 0.5 * Math.sin(d * 6 + i)); const px = x + Math.cos(a) * rr_, py = y + Math.sin(a) * rr_, sz = 10 + 8 * Math.sin(d * 9 + i);
      c.beginPath(); c.moveTo(px, py - sz); c.lineTo(px + sz * 0.3, py - sz * 0.3); c.lineTo(px + sz, py); c.lineTo(px + sz * 0.3, py + sz * 0.3); c.lineTo(px, py + sz); c.lineTo(px - sz * 0.3, py + sz * 0.3); c.lineTo(px - sz, py); c.lineTo(px - sz * 0.3, py - sz * 0.3); c.closePath(); c.fill(); }
    c.restore(); } }
}
function heldCoin(c, S, A, side, ch, r, t, bitten, tSpark = -1) { // Taler zwischen Daumen und Fingern (Pinzettengriff)
  const hs = ch === CHAR.mit ? 1.16 : 1.22, [hx, hy] = A.h, el = A.el || [side * 212 + (hx - side * 212) * 0.18, 305];
  const dir = Math.atan2(hy - el[1], hx - el[0]) + (A.rot || 0), fl = A.flip ?? side, rl = r / S.s / hs;
  const toHand = () => { c.translate(S.x, S.y); c.scale(S.s, S.s); c.translate(0, 430); c.rotate(S.lean || 0); c.translate(0, -430 + (S.bob || 0));
    c.translate(hx, hy); c.rotate(dir); c.scale(hs, fl * hs); };
  c.save(); toHand(); const p = c.getTransform().transformPoint(new DOMPoint(58 + rl * 0.62, -4)); c.restore();
  coin(c, p.x, p.y, r, t, bitten, tSpark);
  c.save(); toHand(); c.lineJoin = 'round'; c.lineCap = 'round';           // Daumen vorne über dem Talerrand
  fingerPath(c, 40, -22, 20, 30, 27, 0.35); c.fillStyle = ch.skin; c.fill(); c.lineWidth = 5.5; c.strokeStyle = INK; c.stroke();
  c.fillStyle = 'rgba(255,255,255,0.35)'; ell(c, 60, -14, 7, 5); c.fill(); c.strokeStyle = "rgba(150,80,60,0.5)"; c.lineWidth = 2.5; c.beginPath(); c.arc(62, -13, 8, -1.2, 1.2); c.stroke();
  c.restore();
}
function crunch(c, t, t0, x, y) { // CRUNCH!-Schriftzug + Schokokrümel
  const d = t - t0; if (d < 0 || d > 1.0) return;
  c.save(); c.fillStyle = '#4A2A12';
  for (let i = 0; i < 12; i++) { const side = i % 2 ? 1 : -1, a = (side > 0 ? 0 : Math.PI) - side * (0.2 + hash(i + 11) * 0.9), v = 700 + hash(i + 40) * 500;
    if (d > 0.5) continue; const px = x + Math.cos(a) * v * d, py = y + Math.sin(a) * v * d + 1600 * d * d; c.globalAlpha = 1 - d * 2; ell(c, px, py, 7 + hash(i) * 6, 6 + hash(i + 5) * 5); c.fill(); }
  c.restore();
  const k = eback(clamp(d / 0.12), 2), a = 1 - clamp((d - 0.6) / 0.4);
  c.save(); c.globalAlpha = a; c.translate(x + 230, y - 330); c.rotate(-0.15); c.scale(k, k);
  c.font = '900 92px Unbounded'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round';
  c.lineWidth = 18; c.strokeStyle = INK; c.strokeText('KNACK!', 0, 0); c.fillStyle = '#FFD43B'; c.fillText('KNACK!', 0, 0); c.restore();
}
function giftBox(c, t, x, y, s, tRip, tOpen, tIn = -1) { // große Geschenkbox; y = Unterkante. Papier reißt, Deckel fliegt, Motte
  const kin = tIn < 0 ? 1 : eback(seg(t, tIn, tIn + 0.25), 1.6); if (kin <= 0) return;
  c.save(); c.translate(x, y); c.scale(s * kin, s * kin);
  const w = 300, h = 210, rip = clamp(seg(t, tRip, tRip + 0.7)), op = eo(seg(t, tOpen, tOpen + 0.25));
  c.fillStyle = 'rgba(0,0,0,0.25)'; ell(c, 0, 4, w * 0.6, 18); c.fill();
  c.fillStyle = rip > 0.95 ? '#C8A26B' : '#D63A3A'; rr(c, -w / 2, -h, w, h, 8); c.fill(); c.lineWidth = 5; c.strokeStyle = INK; c.stroke();     // Karton / Papier
  if (rip < 0.95) { c.fillStyle = '#FFD43B'; c.fillRect(-18, -h, 36, h); c.strokeRect(-18, -h, 36, h);
    c.fillStyle = 'rgba(255,255,255,0.5)'; for (let i = 0; i < 5; i++) { ell(c, -110 + i * 55, -h + 40 + (i % 2) * 70, 9, 9); c.fill(); } }
  if (op < 1) { c.save(); c.translate(0, -h - 300 * op); c.rotate(op * -0.8);   // Deckel + Schleife
    c.fillStyle = rip > 0.95 ? '#B8915A' : '#C92A2A'; rr(c, -w / 2 - 14, -34, w + 28, 40, 6); c.fill(); c.stroke();
    if (rip < 0.95) { c.fillStyle = '#FFD43B'; c.fillRect(-18, -34, 36, 40); c.strokeRect(-18, -34, 36, 40);
      for (const d of [-1, 1]) { c.beginPath(); c.ellipse(d * 42, -48, 44, 24, d * 0.35, 0, Math.PI * 2); c.fillStyle = '#FFD43B'; c.fill(); c.stroke(); }
      ell(c, 0, -46, 16, 16); c.fill(); c.stroke(); }
    c.globalAlpha = 1 - op; c.restore(); }
  if (op > 0) { c.fillStyle = '#3B2A1A'; c.beginPath(); c.moveTo(-w / 2 + 6, -h + 2); c.lineTo(w / 2 - 6, -h + 2); c.lineTo(w / 2 - 30, -h + 30); c.lineTo(-w / 2 + 30, -h + 30); c.closePath(); c.fill(); }
  // Papierfetzen
  if (rip > 0 && rip < 1) for (let i = 0; i < 9; i++) { const a = -Math.PI / 2 + (i - 4) * 0.35, d = rip * (220 + hash(i) * 160);
    c.save(); c.translate(Math.cos(a) * d, -h / 2 + Math.sin(a) * d + rip * rip * 200); c.rotate(rip * 8 + i); c.globalAlpha = 1 - rip;
    c.fillStyle = i % 2 ? '#D63A3A' : '#FFD43B'; c.fillRect(-26, -16, 52, 32); c.restore(); }
  // Motte
  const dm = t - tOpen - 0.1; if (dm > 0 && dm < 2.2) { const mx = Math.sin(dm * 5) * 60 * dm, my = -h - dm * 280, fl = Math.abs(Math.sin(dm * 30));
    c.save(); c.translate(mx, my); c.fillStyle = '#9A9182'; c.strokeStyle = INK; c.lineWidth = 3;
    for (const d of [-1, 1]) { c.beginPath(); c.ellipse(d * 22, 0, 24, 14 + 12 * fl, d * 0.4, 0, Math.PI * 2); c.fill(); c.stroke(); }
    c.fillStyle = '#5E564A'; ell(c, 0, 0, 7, 18); c.fill(); c.stroke(); c.restore(); }
  c.restore();
}
function adventCal(c, t, x, y, w, h, tOpen, search, tK = 0) { // Adventskalender = Kevins Dienstplan; y = Mitte
  c.save(); c.translate(x, y);
  c.fillStyle = INK; rr(c, -w / 2 - 6, -h / 2 - 6, w + 12, h + 12, 14); c.fill();
  const g = c.createLinearGradient(0, -h / 2, 0, h / 2); g.addColorStop(0, '#1B3B6F'); g.addColorStop(1, '#2C5AA0'); c.fillStyle = g; rr(c, -w / 2, -h / 2, w, h, 10); c.fill();
  c.fillStyle = '#FFFFFF'; for (let i = 0; i < 30; i++) { ell(c, -w / 2 + hash(i + 3) * w, -h / 2 + hash(i + 70) * h, 2.5, 2.5); c.fill(); }
  const cols = 6, rows = 4, dw = w / cols, dh = h / rows;
  const order = [6, 13, 1, 20, 9, 17], labels = ['KRANK', 'HOME-OFFICE', 'GLÜHWEIN', 'KRANK', 'URLAUB', 'BRÜCKEN-TAG'];
  const nums = [7, 3, 15, 11, 22, 1, 18, 5, 24, 9, 13, 20, 2, 16, 8, 23, 12, 4, 19, 6, 14, 21, 10, 17];
  for (let i = 0; i < 24; i++) { const cx = -w / 2 + (i % cols) * dw, cy = -h / 2 + Math.floor(i / cols) * dh;
    const isK = tK && nums[i] === 24, oi = order.indexOf(i), op = isK ? eo(seg(t, tK, tK + 0.2)) : oi < 0 ? 0 : eo(seg(t, tOpen + oi * 0.24, tOpen + oi * 0.24 + 0.15));
    c.fillStyle = '#FFF4E0'; c.fillRect(cx + 5, cy + 5, dw - 10, dh - 10);
    if (isK && op > 0) { c.fillStyle = '#111'; c.fillRect(cx + 5, cy + 5, dw - 10, dh - 10); c.fillStyle = '#FFFFFF'; c.font = '900 15px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('KÜNDI-', cx + dw / 2, cy + dh / 2 - 9); c.fillText('GUNG', cx + dw / 2, cy + dh / 2 + 9); }
    else if (oi >= 0 && op > 0) { c.fillStyle = '#C92A2A'; c.font = `900 ${Math.min(dw * 0.16, 22)}px Inter`; c.textAlign = 'center'; c.textBaseline = 'middle';
      const L2 = labels[oi].split('-'); L2.forEach((p, j) => c.fillText(p + (j < L2.length - 1 ? '-' : ''), cx + dw / 2, cy + dh / 2 + (j - (L2.length - 1) / 2) * dw * 0.17)); }
    c.save(); c.translate(cx + 5, cy + 5); c.scale(1 - op * 0.85, 1);                         // Türchen klappt auf
    c.fillStyle = ['#C92A2A', '#2F7D44', '#D8A13A'][i % 3]; c.fillRect(0, 0, dw - 10, dh - 10); c.strokeStyle = 'rgba(0,0,0,0.35)'; c.lineWidth = 2; c.strokeRect(0, 0, dw - 10, dh - 10);
    if (op < 0.5) { c.fillStyle = '#FFFFFF'; c.font = `900 ${dh * 0.42}px Inter`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(String(nums[i]), (dw - 10) / 2, (dh - 10) / 2 + 2); }
    c.restore();
    if (search && nums[i] === 24) { const p = 0.5 + 0.5 * Math.sin(t * 12); c.strokeStyle = `rgba(255,212,59,${0.5 + 0.5 * p})`; c.lineWidth = 7; c.strokeRect(cx + 3, cy + 3, dw - 6, dh - 6); }
  }
  if (w > 480 && !search) { let last = -1; order.forEach((_, oi) => { if (t >= tOpen + oi * 0.24) last = oi; });
    const d = t - tOpen - last * 0.24;
    if (tK && t >= tK + 0.1) { const k = eback(clamp((t - tK - 0.1) / 0.15), 1.8), sh = t < tK + 0.5 ? Math.sin(t * 70) * 6 : 0;
      c.save(); c.translate(sh, 480 - y); c.rotate(-0.04); c.scale(k, k); c.font = '900 92px Inter'; const tw = c.measureText('KÜNDIGUNG').width + 60;
      c.fillStyle = '#111'; rr(c, -tw / 2, -62, tw, 124, 20); c.fill(); c.lineWidth = 8; c.strokeStyle = '#C92A2A'; c.stroke();
      c.fillStyle = '#FFFFFF'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('KÜNDIGUNG', 0, 5); c.restore(); }
    else if (last >= 0 && t < tOpen + order.length * 0.24 + 0.5) { const k = eback(clamp(d / 0.12), 1.8);
      c.save(); c.translate(0, 480 - y); c.rotate(last % 2 ? 0.05 : -0.05); c.scale(k, k);
      const tx = labels[last].replace('-', ''); c.font = '900 76px Inter'; const tw = c.measureText(tx).width + 50;
      c.fillStyle = '#FFFFFF'; rr(c, -tw / 2, -50, tw, 100, 18); c.fill(); c.lineWidth = 7; c.strokeStyle = INK; c.stroke();
      c.fillStyle = '#C92A2A'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(tx, 0, 4); c.restore(); } }
  c.restore();
  if (search) { const k = eback(seg(t, T.search + 0.3, T.search + 0.6), 1.6); if (k > 0) { c.save(); c.translate(x + w / 2 - 40, y - h / 2 - 50); c.rotate(0.08); c.scale(k, k);
    c.fillStyle = '#FFD43B'; rr(c, -120, -40, 240, 80, 16); c.fill(); c.lineWidth = 5; c.strokeStyle = INK; c.stroke();
    c.fillStyle = '#C92A2A'; c.font = '900 44px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('NR. 25 ?', 0, 3); c.restore(); } }
}
function xmasLights(c, x0, x1, y, sag, n) { // Lichterkette
  c.strokeStyle = '#2B3A2E'; c.lineWidth = 4; c.beginPath();
  for (let i = 0; i <= 40; i++) { const u = i / 40, x = lerp(x0, x1, u), yy = y + Math.sin(u * Math.PI * 3) ** 2 * sag; i ? c.lineTo(x, yy) : c.moveTo(x, yy); } c.stroke();
  const cols = ['#FF4D4D', '#FFD43B', '#51CF66', '#4DABF7', '#F783AC'];
  for (let i = 0; i < n; i++) { const u = (i + 0.5) / n, x = lerp(x0, x1, u), yy = y + Math.sin(u * Math.PI * 3) ** 2 * sag;
    c.fillStyle = cols[i % 5]; c.shadowColor = cols[i % 5]; c.shadowBlur = 18; ell(c, x, yy + 14, 8, 13); c.fill(); c.shadowBlur = 0;
    c.fillStyle = '#555'; c.fillRect(x - 5, yy, 10, 6); }
}
function xmasTree(c, x, y, s) { // kleiner Weihnachtsbaum, y = Fuß
  c.save(); c.translate(x, y); c.scale(s, s);
  c.fillStyle = '#B5562E'; rr(c, -45, -40, 90, 40, 6); c.fill(); c.fillStyle = '#6B3E1E'; c.fillRect(-12, -70, 24, 32);
  const g = '#2F7D44';
  for (const [w, yy] of [[150, -70], [120, -150], [88, -222], [56, -285]]) { c.fillStyle = g; c.beginPath(); c.moveTo(-w, yy); c.lineTo(0, yy - 110); c.lineTo(w, yy); c.closePath(); c.fill(); c.strokeStyle = '#1F5A30'; c.lineWidth = 4; c.stroke(); }
  const cols = ['#FF4D4D', '#FFD43B', '#4DABF7', '#F783AC', '#FFFFFF'];
  [[-80, -95], [60, -105], [-20, -130], [-50, -175], [45, -190], [0, -235], [-25, -270], [28, -300], [100, -82], [-110, -80]].forEach(([bx, by], i) => { c.fillStyle = cols[i % 5]; ell(c, bx, by, 12, 12); c.fill(); });
  c.fillStyle = '#FFD43B'; c.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 14 : 34; c.lineTo(Math.cos(a) * r, -400 + Math.sin(a) * r); } c.closePath(); c.fill();
  c.restore();
}
function brochure(c, S, t, t0) { // Prospekt: Seniorenheim Sparfuchs
  const x = 735, y = 1000;
  const k = 1.0 * eback(seg(t, t0 - 0.25, t0 + 0.05), 1.8);
  if (k <= 0) return;
  c.save(); c.translate(x, y); c.rotate(0.06 + Math.sin(t * 4) * 0.02); c.scale(k, k);
  c.fillStyle = INK; rr(c, -130, -170, 260, 340, 14); c.fill();
  c.fillStyle = '#FFFDF5'; rr(c, -123, -163, 246, 326, 10); c.fill();
  c.fillStyle = '#7A8C3A'; rr(c, -123, -163, 246, 92, [10, 10, 0, 0]); c.fill();
  c.fillStyle = '#fff'; c.font = '900 26px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle';
  c.fillText('SENIORENHEIM', 0, -134); c.fillStyle = '#FFE066'; c.font = '900 34px Inter'; c.fillText('SPARFUCHS', 0, -96);
  c.font = '64px "Noto Color Emoji"'; c.fillText('🦊', 0, -15);
  c.fillStyle = '#333'; c.font = '700 21px Inter';
  c.fillText('Zimmer: 6 m²', 0, 45); c.fillText('Essen: 1× pro Woche', 0, 75);
  c.fillStyle = '#E03131'; rr(c, -95, 100, 190, 46, 8); c.fill();
  c.fillStyle = '#fff'; c.font = '900 26px Inter'; c.fillText('NUR 9,99 €', 0, 124);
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
function chefFace(t, o) {
  const F = baseFace('chef');
  F.turn = 0.35; F.lid = 0.3; F.brow = 0.5; F.px = 0.6; F.red = 0.15; F.mouth.smile = -0.1;
  if (o.family) { F.brow = -0.25; F.raise = 4; F.lid = 0.45; F.mouth.smile = 0.7; F.red = 0; F.px = 0.5; }
  if (o.confused) { const k = eo(seg(t, L.c2.start - 0.05, L.c2.start + 0.15)); F.browL = 0.6; F.browR = -0.5; F.raiseR = 16 * k; F.raiseL = -2; F.lid = 0.2; F.eyeOpen = lerp(1, 1.15, k); F.mouth.smile = -0.2; F.red = 0.3; }
  if (o.stop) { F.brow = 0.7; F.lid = 0.15; F.eyeOpen = 1.15; F.red = 0.75; F.mouth.tall = 50; }
  if (o.slam) { F.brow = 1.2; F.red = 1.0; F.lid = 0.1; F.eyeOpen = 1.15; F.mouth.wide = 1.25; F.mouth.tall = 60; }
  if (o.again) { const k = eo(seg(t, wordT('c2', 0) - 0.5, wordT('c2', 0))); F.py = -1 * k; F.px = 0.1; F.lid = 0.35; F.brow = -0.2; F.raise = 8 * k; F.mouth.smile = -0.35; F.red = 0.2; }
  if (o.shock) { F.eyeOpen = 1.35; F.lid = 0; F.pupil = 0.75; F.brow = -0.7; F.raise = 18; F.mouth.tall = 56; F.mouth.wide = 0.9; F.red = 0.35; F.px = 0.2; }
  if (o.give) { F.brow = -0.25; F.raise = 6; F.lid = 0.35; F.mouth.smile = 0.75; F.red = 0; F.px = 0.4; }
  if (o.brag) { F.brow = -0.4; F.raise = 10; F.lid = 0.45; F.mouth.smile = 0.85; F.mouth.wide = 1.15; F.red = 0; F.px = 0.3; F.py = -0.3; }
  if (o.box) { const open = eo(seg(t, L.c4.start - 0.35, L.c4.start));
    F.brow = lerp(-0.5, -0.9, open); F.raise = lerp(10, 20, open); F.lid = lerp(0.1, 0, open); F.eyeOpen = lerp(1.1, 1.35, open); F.sparkle = 1 - open; F.pupil = lerp(1.3, 0.75, open);
    F.mouth.smile = lerp(0.8, -0.3, open); F.red = 0; F.px = 0; F.py = lerp(0, 0.8, open); }
  if (o.cal) { F.brow = 0.6; F.red = 0.55; F.eyeOpen = 1.2; F.lid = 0.05; F.py = 0.5; F.px = 0; }
  if (o.evil) { const k = eio(seg(t, T.turn, T.turn + 0.5)); F.red = lerp(0.55, 0, k); F.brow = lerp(0.6, 0.45, k); F.eyeOpen = lerp(1.2, 0.95, k); F.lid = lerp(0.05, 0.45, k);
    F.mouth.smile = lerp(0, 0.9, k); F.mouth.wide = lerp(1, 1.2, k); F.px = lerp(0, 0.5, eio(seg(t, T.door - 0.4, T.door))) * (1 - eio(seg(t, T.door + 0.4, T.door + 0.7))); F.py = 0.2; }
  if (o.search) { F.brow = -0.8; F.raise = 16; F.red = 0.35; F.eyeOpen = 1.35; F.pupil = 0.7; F.px = Math.sin(t * 9) * 0.9; F.py = 0.6; F.mouth.tall = 50; F.mouth.wide = 0.8; }
  if (o.headdown) { F.red = 0.4; F.lid = 0.9; F.brow = 0.3; }
  if (o.mama) { F.browL = 0.9; F.browR = 0.2; F.raiseR = 10; F.red = 0.75; F.eyeOpen = 1.2; F.lid = 0.05; F.mouth.tall = 56; F.mouth.wide = 1.15; }
  F.lid = Math.max(F.lid, blink(t, 1));
  return F;
}
function mitFace(t, o) {
  const F = baseFace('mit');
  F.turn = -0.35; F.px = -0.6; F.lid = 0.4; F.mouth.smile = 0.1; F.mouth.smirk = 0.1;
  if (o.ask) { F.lid = 0.1; F.brow = -0.5; F.raise = 7; F.pupil = 1.3; F.sparkle = 0.6; F.mouth.smile = 0.05; F.mouth.smirk = 0; }
  if (o.papa) { // blank stare during the awkward beat, then puppy eyes on "Papa"
    F.lid = 0.45; F.mouth.smile = 0; F.mouth.smirk = 0; F.px = -0.3;
    const k = eo(seg(t, wordT('k2', 1) - 0.1, wordT('k2', 1) + 0.15));
    if (k > 0) { F.pupil = lerp(1, 1.55, k); F.sparkle = k; F.lid = lerp(0.45, 0.05, k); F.eyeOpen = lerp(1, 1.15, k); F.brow = -0.6 * k; F.raise = 8 * k; F.mouth.smile = 0.45 * k; }
  }
  if (o.puppy) { F.pupil = 1.55; F.sparkle = 1; F.lid = 0.05; F.eyeOpen = 1.15; F.brow = -0.6; F.raise = 8; F.mouth.smile = 0.35; F.mouth.smirk = 0; F.px = -0.4; }
  if (o.gimme) F.shades = eback(seg(t, wordT('k3', 1) - 0.15, wordT('k3', 1) + 0.15), 1.4);
  if (o.whiny) { // frech, dann Zwinkern bei "Notfall"
    F.brow = 0.1; F.raiseR = 12; F.lid = 0.3; F.mouth.smile = 0.7; F.mouth.smirk = 0.55; F.px = -0.6;
    const w = wordT('k5', 7), wink = eo(seg(t, w - 0.05, w + 0.1)) * (1 - eo(seg(t, w + 0.55, w + 0.7)));
    F.lidR = wink; F.raiseL = 10 * wink; F.mouth.smirk = lerp(0.55, 0.9, wink); }
  if (o.mimic) { // äfft den Chef nach: Augen verdreht, Brauen hoch, Schnute
    F.lid = 0.45; F.eyeOpen = 1.0; F.py = -0.9; F.px = 0.2; F.brow = 1.0; F.raise = 12; F.mouth.smile = -0.35; F.mouth.wide = 0.65; F.mouth.tall = 34; F.lower = 0.2; }
  if (o.calm) { F.lid = 0.35; F.brow = -0.15; F.raise = 3; F.mouth.smile = 0.3; F.px = -0.5; }
  if (o.eben) { F.lid = 0.45; F.brow = 0.05; F.raiseR = 12; F.mouth.smile = 0.5; F.mouth.smirk = 0.6; F.px = -0.5; }
  if (o.shock) { const k = eback(seg(t, T.shock, T.shock + 0.25), 1.3); F.lid = lerp(0.4, 0, k); F.eyeOpen = lerp(1, 1.45, k); F.pupil = lerp(1, 0.6, k); F.brow = -0.9 * k; F.raise = 22 * k;
    F.mouth.open = 0.75 * k; F.mouth.tall = 64; F.mouth.wide = 0.8; F.mouth.smile = -0.3; F.mouth.smirk = 0; F.px = 0; F.py = 0; F.sparkle = 0; }
  if (o.stare) { F.lid = 0.5; F.brow = 0.05; F.mouth.smile = -0.05; F.mouth.smirk = 0; F.px = 0; F.py = 0.7; }
  if (o.bite) { F.lid = 0.45; F.brow = 0.1; F.mouth.smile = 0.05; F.mouth.smirk = 0.15; F.px = -0.5;
    const tb = o.papa2 ? L.k6.start - 0.15 : L.k1.start + 0.35;
    if (t > tb - 0.32 && t < tb) { const k = eo(seg(t, tb - 0.32, tb - 0.1)); F.mouth.open = k; F.mouth.tall = 40 + 30 * k; F.mouth.wide = 1 + 0.2 * k; F.lid = 0.2; F.eyeOpen = 1.1; }
    if (t >= tb && t < tb + 0.7 && !speaking('mit', t)) F.mouth.open = 0.35 * Math.abs(Math.sin((t - tb) * 14)); }
  if (o.papa2) { F.mouth.smile = 0.6; F.mouth.smirk = 0.5; F.raiseR = 10; F.lid = 0.35; }
  if (o.motiv) { F.lid = 0.4; F.brow = -0.1; F.mouth.smile = 0.35; F.mouth.smirk = 0.35; F.px = -0.6; }
  if (o.calShow) { F.lid = 0.15; F.brow = -0.3; F.raise = 6; F.mouth.smile = 0.75; F.sparkle = 0.5; F.px = -0.4; }
  if (o.xmas) { F.lid = 0.15; F.brow = -0.3; F.raise = 6; F.mouth.smile = 0.75; F.mouth.smirk = 0.1; F.px = -0.4; F.sparkle = 0.6; }
  if (o.hr || o.smug) { F.raiseR = 15; F.browR = -0.3; F.browL = 0.3; F.lid = 0.35; F.mouth.smile = 0.8; F.mouth.smirk = 0.6; F.px = -0.8; }
  F.lid = Math.max(F.lid, blink(t, 5) * (F.sparkle ? 0.5 : 1));
  return F;
}

// ---------------------------------------------------------------- close-up scenes
function chefState(t, o, type) {
  const s = 1.3, ny = 1070, deskTop = ny + 182 * s;   // Halbtotale (Serienstandard)
  const F = chefFace(t, o);
  lipsync(F, 'chef', t, o.slam || o.mama ? 1.1 : 1);
  const B = beat('chef', t);
  const S = Object.assign(F, { x: 540, y: ny, s, lean: 0, tilt: noise1(t * 1.3, 4) * 0.03, bob: 0, t, beat: B });
  if (o.family) { // hand on heart, leaning back, benevolent
    S.lean = -0.05; S.tilt = -0.06 + 0.02 * Math.sin(t * 2);
    const k = eo(seg(t, L.c1.start + 0.2, L.c1.start + 0.6));
    const k2 = eback(seg(t, wordT('c1', 4) - 0.2, wordT('c1', 4) + 0.15), 1.3);
    S.arms = { l: cuArm(-1, k, [-40, 105], 'open', B * 6, { rot: 0.95, flip: 1, el: [-220, 305] }),
               r: cuArm(1, k2, [230, 95], 'open', B * 18, { rot: 0.25 + Math.sin(t * 2.2) * 0.05 }) };
  }
  if (o.again) { S.tilt = -0.05; S.lean = -0.04; S.bob = 6 * eo(seg(t, wordT('c2', 0) - 0.4, wordT('c2', 0))); }
  if (o.shock) { S.lean = 0.05; S.bob = -14 * eback(seg(t, L.c3.start - 0.05, L.c3.start + 0.2), 1.5); }
  if (o.give) { const k = eback(seg(t, 0.2, 0.6), 1.3), up = eback(seg(t, wordT('c1', 4) - 0.2, wordT('c1', 4) + 0.2), 1.4);
    S.arms = { r: cuArm(1, k, [lerp(200, 150, up), lerp(90, -60, up)], 'fist', 0, { rot: -0.2 }) }; S.lean = -0.04; S.tilt = -0.05; }
  if (o.brag) { S.lean = -0.07; S.bob = -10 * eback(seg(t, T.c2, T.c2 + 0.3), 1.5); S.tilt = -0.06 + 0.03 * Math.sin(t * 3);
    const k = eback(seg(t, T.c2 + 0.05, T.c2 + 0.35), 1.3);
    S.arms = { l: cuArm(-1, k, [-60, 40], 'open', 0, { rot: 0.9, flip: 1, el: [-220, 290] }), r: cuArm(1, k, [60, 40], 'open', 0, { rot: -0.9, el: [220, 290] }) }; }
  if (o.cal || o.search) { const k = eback(seg(t, T.open, T.open + 0.2), 1.2), sh = o.cal && !o.search ? Math.sin(t * 30) * 4 * seg(t, L.c6.start, L.c6.end) : 0;
    S.arms = { l: cuArm(-1, 1, [-235, 120 + sh], 'fist', 0, { rot: 0.15 }), r: cuArm(1, 1, [235, 120 - sh], 'fist', 0, { rot: -0.15 }) }; S.lean = 0.04; }
  if (o.headdown) { const k = ei(seg(t, L.k6.end + 0.22, L.k6.end + 0.37)); S.bob = lerp(0, 330, k); S.lean = lerp(0, 0.12, k); S.tilt = lerp(0, 0.08, k); }
  if (o.confused) { S.tilt = 0.1; S.bob = -12 * eo(seg(t, L.c2.start - 0.05, L.c2.start + 0.1)); }
  if (o.stop) { // both palms up "stop!" + head shake
    const k = eback(seg(t, T.c3, T.c3 + 0.2), 1.5);
    const w = Math.sin(t * 9) * 7;
    S.arms = { l: cuArm(-1, k, [-205 + w, 90], 'open', 0, { rot: 0.1 }), r: cuArm(1, k, [205 + w, 90], 'open', 0, { rot: -0.1 }) };
    S.tilt = Math.sin(t * 14) * 0.05; S.lean = -0.03;
  }
  if (o.slam) {
    const ts = L.c5.start + 0.02;
    const hy = t < ts - 0.07 ? lerp(120, -60, eo(seg(t, T.c5, ts - 0.07))) : lerp(-60, 175, ei(seg(t, ts - 0.07, ts)));
    S.arms = { r: cuArm(1, 1, [190, hy], 'fist', 0, { rot: -0.2 }) };
    S.lean = 0.06; S.bob = t > ts ? 8 : 0;
  }
  if (o.mama) { S.lean = 0.05; S.tilt = 0.08;
    const k = eback(seg(t, L.c6.start, L.c6.start + 0.3), 1.4);
    S.arms = { l: cuArm(-1, k, [-150, 125], 'open', B * 25, { rot: -0.4 }), r: cuArm(1, k, [150, 125], 'open', B * 25, { rot: 0.45 }) }; S.bob = -10 * eo(seg(t, L.c6.start - 0.05, L.c6.start + 0.15)); }
  return { S, s, deskTop };
}
function chefSceneCU(c, t, o, type) {
  c.drawImage(BG.chef, 0, 0);
  const { S, s, deskTop } = chefState(t, o, type);
  S.arms = smoothArms(tt => chefState(tt, o, type).S.arms, t);
  drawPerson(c, 'chef', S);
  if (o.family) emojiPop(c, t, wordT('c1', 7), '❤️', 850, 560, 130, 0.2);
  if (o.confused) emojiPop(c, t, wordT('c2', 1), '❓', 850, 560, 150, 0.2);
  if (o.slam) emojiPop(c, t, L.c5.start, '💢', 850, 560, 150);
  if (o.again) emojiPop(c, t, wordT('c2', 0), '🙄', 850, 560, 140, 0.15);
  if (o.shock) emojiPop(c, t, wordT('c3', 1), '😳', 850, 560, 140, 0.15);
  if (o.mama) emojiPop(c, t, wordT('c6', 3), '😱', 850, 560, 160, 0.2);
  if (o.give) { const h = S.arms.r.h; heldCoin(c, S, S.arms.r, 1, CHAR.chef, 62, t, 0, wordT('c1', 5)); emojiPop(c, t, wordT('c1', 5), '✨', 850, 560, 140, 0.1); }
  if (o.brag) { emojiPop(c, t, wordT('c2', 3), '🥇', 850, 560, 150, 0.12); coin(c, 540, deskTop - 8, 46, t, false, wordT('c2', 3)); }
  chefDeskCU(c, deskTop, s);
  if (o.box) { giftBox(c, t, 540, deskTop + 30, 1.25, L.c3.end + 0.05, L.c4.start - 0.35); emojiPop(c, t, wordT('c3', 3), '🥹', 850, 560, 140, 0.1); }
  if (o.cal || o.search) adventCal(c, t, 540, deskTop - 125, 560, 340, T.open + 0.15, o.search, o.evil ? T.door : 0);
  if (o.cal && !o.search && !o.evil) emojiPop(c, t, L.c6.start, '😤', 850, 560, 140, 0.1);
  if (o.evil) emojiPop(c, t, L.c8.start + 0.2, '😈', 870, 660, 140, 0.1);
  if (o.search) { emojiPop(c, t, T.search + 0.2, '❓', 850, 560, 150, 0.15); emojiPop(c, t, T.search + 0.6, '❓', 230, 600, 120, -0.15); }
  if (o.headdown) emojiPop(c, t, L.k6.end + 0.37, '😵', 850, 560, 150, 0.1);
  if (!o.box && !o.cal && !o.search) deskPhone(c, 330, deskTop + 40, 0.9, false, t);
}

function mitState(t, o, type) {
  const s = 1.3, ny = 1070;   // Halbtotale (Serienstandard)
  const F = mitFace(t, o);
  lipsync(F, 'mit', t, 0.9);
  const B = beat('mit', t);
  const S = Object.assign(F, { x: 540, y: ny, s, lean: 0, tilt: -0.02 + noise1(t * 1.1, 7) * 0.025, bob: 0, t, beat: B });
  if (o.ask) { S.bob = -6 * Math.sin(clamp(seg(t, 0.15, 0.6)) * Math.PI);
    const k = eback(seg(t, L.k1.start + 0.05, L.k1.start + 0.4), 1.3), pr = Math.sin(t * 6) * 6 * k;   // Hände gefaltet, bettelt
    S.arms = { l: cuArm(-1, k, [-20, 140 + pr], 'open', B * 10, { rot: 0.1, el: [-180, 310] }), r: cuArm(1, k, [20, 136 + pr], 'open', B * 10, { rot: -0.1, el: [180, 310] }) }; }
  if (o.papa) { S.tilt = -0.04 + 0.08 * eo(seg(t, wordT('k2', 1) - 0.1, wordT('k2', 1) + 0.2));
    const k = eback(seg(t, wordT('k2', 1) - 0.15, wordT('k2', 1) + 0.15), 1.2), wob = Math.sin(t * 5) * 4;
    S.arms = { l: cuArm(-1, k, [-24, 150 + wob], 'open', B * 10, { rot: 0.12, el: [-180, 310] }), r: cuArm(1, k, [24, 145 + wob], 'open', B * 10, { rot: -0.12, el: [180, 310] }) }; }
  if (o.puppy) { S.tilt = 0.08 + 0.02 * Math.sin(t * 3); }
  if (o.gimme) { const k = eback(seg(t, L.k3.start + 0.25, L.k3.start + 0.55), 1.4);
    const beck = (0.5 - 0.5 * Math.cos(t * 7)) * 0.8 * k;
    S.arms = { r: cuArm(1, k, [160, 180], 'open', B * 22, { rot: 0.2, curl: beck }), l: cuArm(-1, k, [-160, 190], 'open', B * 18, { rot: -0.2, curl: beck }) }; }
  if (o.mimic) { const k = eback(seg(t, T.kx, T.kx + 0.2), 1.5), w = Math.sin(t * 9) * 7;   // dieselbe Stopp-Geste wie der Chef
    S.arms = { l: cuArm(-1, k, [-205 + w, 90], 'open', 0, { rot: 0.1 }), r: cuArm(1, k, [205 + w, 90], 'open', 0, { rot: -0.1 }) };
    S.tilt = Math.sin(t * 14) * 0.07; S.lean = -0.03; S.bob = Math.sin(t * 14) * 3; }
  if (o.keys) { // "Schlüssel her" – grabbing hand
    const k = eback(seg(t, L.k4.start + 0.2, L.k4.start + 0.5));
    const grab = t > L.k4.start + 0.6 ? (0.5 - 0.5 * Math.cos((t - L.k4.start - 0.6) * 8)) : 0;
    S.arms = { r: cuArm(1, k, [160, 165], 'open', B * 20 - grab * 8, { rot: 0.15, curl: grab * 0.9 }) };
  }
  if (o.whiny) { // rubs his hands greedily, then presents "the company"
    const fw = wordT('k5', 2), sp = eback(seg(t, fw - 0.25, fw + 0.05), 1.3), wv = Math.sin(t * 5) * 6 * sp;   // hält die Karte hoch
    S.arms = { r: cuArm(1, sp, [190 + wv, 60], 'fist', B * 8, { rot: 0.25 }) };
    S.tilt = lerp(0, -0.05, sp);
  }
  if (o.calm) { S.tilt = -0.07;
    const k = eo(seg(t, L.k6.start + 0.2, L.k6.start + 0.6));
    S.arms = { r: cuArm(1, k, [155, 195], 'open', B * 14, { rot: -0.15 + Math.sin(t * 3) * 0.08 }) }; }
  if (o.wish) { const k = eback(seg(t, T.k3 + 0.1, T.k3 + 0.45), 1.3), wv = Math.sin(t * 4) * 4;   // hält den Wunschzettel oben an beiden Ecken
    S.arms = { l: cuArm(-1, k, [-150, 15 + wv], 'fist', 0, { rot: 0.15 }), r: cuArm(1, k, [150, 15 - wv], 'fist', 0, { rot: -0.15 }) }; }
  if (o.stare) { S.tilt = 0; S.lean = 0.03; }
  if (o.bite) { const tb = o.papa2 ? L.k6.start - 0.15 : L.k1.start + 0.35, tEnd = o.papa2 ? L.k6.end : wordT('k2', 0) - 0.25;
    const up = eio(seg(t, tb - 0.42, tb - 0.08)), show = eio(seg(t, tb + 0.12, tb + 0.4)), down = eio(seg(t, tEnd, tEnd + 0.35));
    let hx = lerp(170, 30, up), hy = lerp(130, -52, up); hx = lerp(hx, 175, show); hy = lerp(hy, -10, show); hx = lerp(hx, 170, down); hy = lerp(hy, 130, down);
    S.arms = { r: cuArm(1, 1, [hx, hy], 'fist', 0, { rot: lerp(-0.1, -0.6, up * (1 - show)) }) };
    S.tilt = -0.04 * up * (1 - show) + (t > tb && t < tb + 0.15 ? Math.sin((t - tb) * 60) * 0.02 : 0); }
  if (o.eben) S.arms = { r: cuArm(1, 1, [175, -10], 'fist', 0, { rot: -0.1 }) };
  if (o.shock) { S.arms = { r: cuArm(1, 1, [175, 5], 'open', 0, { rot: -0.1 }) }; S.lean = 0.05 * eback(seg(t, T.shock, T.shock + 0.3), 1.5); }
  if (o.calShow) { const k = eback(seg(t, T.k4 + 0.1, T.k4 + 0.45), 1.3);
    S.arms = { l: cuArm(-1, k, [-150, 15], 'fist', 0, { rot: 0.15 }), r: cuArm(1, k, [150, 15], 'fist', 0, { rot: -0.15 }) }; }
  if (o.xmas) { S.tilt = -0.06 + 0.03 * Math.sin(t * 3); S.bob = Math.sin(t * 6) * 3; }
  if (o.hr || o.smug) { S.tilt = -0.08 + 0.015 * Math.sin(t * 2); }
  return { S, s, deskTop: ny + 182 * s };
}
function mitSceneCU(c, t, o, type) {
  c.drawImage(BG.mit, 0, 0);
  const { S, s, deskTop } = mitState(t, o, type);
  S.arms = smoothArms(tt => mitState(tt, o, type).S.arms, t);
  mitMonitor(c, deskTop);
  drawPerson(c, 'mit', S);
  mitDeskCU(c, deskTop, s);
  if (o.papa) emojiPop(c, t, wordT('k2', 1), '🥺', 850, 560, 130, 0.15);
  if (o.ask) { emojiPop(c, t, wordT('k1', 1), '🙏', 870, 680, 140, 0.1); emojiPop(c, t, wordT('k1', 4), '💶', 210, 600, 140, -0.12); }
  if (o.wish) wishList(c, S, t, o.list);
  if (o.stare) { coin(c, 540, deskTop - 10, 58, t, false, T.stare); emojiPop(c, t, T.stare + 0.25, '🦗', 210, 620, 120, -0.1); emojiPop(c, t, T.stare + 0.8, '😐', 850, 560, 140, 0.1); }
  if (o.bite) { const h = S.arms.r.h, tb = o.papa2 ? L.k6.start - 0.15 : L.k1.start + 0.35;
    const show = eio(seg(t, tb + 0.12, tb + 0.4)) * (1 - eio(seg(t, o.papa2 ? L.k6.end : wordT('k2', 0) - 0.25, (o.papa2 ? L.k6.end : wordT('k2', 0) - 0.25) + 0.35)));
    heldCoin(c, S, S.arms.r, 1, CHAR.mit, 46 + 26 * show, t, o.papa2 ? (t > tb ? 2 : 1) : (t > tb ? 1 : 0), -1);
    crunch(c, t, tb, S.x + 30, S.y - 115);
    if (!o.papa2) { emojiPop(c, t, wordT('k1', 1), '🍫', 850, 560, 140, 0.1); emojiPop(c, t, wordT('k1', 4), '😒', 210, 600, 130, -0.1);
      giftBox(c, t, 250, deskTop + 18, 0.8, 1e9, 1e9, wordT('k2', 2) - 0.2); emojiPop(c, t, wordT('k2', 6), '😇', 850, 560, 140, 0.1); }
    else emojiPop(c, t, wordT('k6', 2), '😏', 850, 560, 140, 0.1); }
  if (o.eben) { heldCoin(c, S, S.arms.r, 1, CHAR.mit, 72, t, 1, -1); emojiPop(c, t, L.k7.start + 0.1, '😏', 850, 560, 140, 0.1); }
  if (o.shock) { const d = Math.max(0, t - T.shock - 0.35), x0 = S.x + 175 * S.s + 95, y0 = S.y - 10 * S.s - 95;
    coin(c, x0 + d * 60, Math.min(y0 + 1400 * d * d, deskTop - 40), 72, t, 1, -1); emojiPop(c, t, T.shock + 0.15, '😳', 210, 600, 150, -0.1); }
  if (o.motiv && !o.k25) emojiPop(c, t, wordT('k3', 4), '🪫', 850, 560, 150, 0.1);
  if (o.k25) emojiPop(c, t, wordT('k5', 2), '😌', 850, 560, 140, 0.1);
  if (o.calShow) { const h = S.arms.l.h, h2 = S.arms.r.h; const k = eback(seg(t, T.k4 + 0.15, T.k4 + 0.5), 1.4);
    if (k > 0) { c.save(); const cx = S.x + (h[0] + h2[0]) / 2 * S.s, cy = S.y + h[1] * S.s + 150; c.translate(cx, cy); c.scale(k, k); adventCal(c, t, 0, 0, 420, 290, 1e9, false); c.restore(); }
    emojiPop(c, t, wordT('k4', 3), '📅', 850, 560, 140, 0.1); }
  if (o.list) { emojiPop(c, t, wordT('k4', 0), '🎮', 210, 560, 140, -0.12); emojiPop(c, t, wordT('k4', 1), '📱', 870, 700, 130, 0.12);
    c.save(); c.translate(835, 520); c.scale(0.85, 0.85); porschePop(c, t, wordT('k4', 3), 0, 0, false); c.restore(); }
  if (o.xmas) { emojiPop(c, t, wordT('k5', 1), '🎄', 850, 560, 150, 0.1); emojiPop(c, t, wordT('k5', 5), '🏠', 210, 600, 130, -0.1); }
  if (o.smug) { emojiPop(c, t, wordT('k8', 0), '😏', 850, 560, 140, 0.1); emojiPop(c, t, wordT('k8', 2), '💶', 210, 600, 140, -0.12); }
  if (o.gimme) { emojiPop(c, t, wordT('k3', 1), '🌴', 850, 560, 150, 0.15); emojiPop(c, t, wordT('k3', 5), '💸', 160, 470, 140, -0.15); }
  if (o.keys) { emojiPop(c, t, wordT('k4', 2), '✈️', 230, 560, 150, -0.1);
    c.save(); c.translate(835, 570); c.scale(0.9, 0.9); porschePop(c, t, wordT('k4', 8), 0, 0, false); c.restore(); }
  if (o.vier) emojiPop(c, t, L.k9.start, '😏', 850, 560, 140, 0.1);
  if (o.hr) { malleFoto(c, t, wordT('k8', 8), wordT('k8', 11)); emojiPop(c, t, wordT('k8', 10), '🚨', 850, 560, 150, 0.1); }
  if (o.whiny) { creditCard(c, S, t, wordT('k5', 2)); emojiPop(c, t, wordT('k5', 2), '💳', 850, 560, 150, -0.12); emojiPop(c, t, wordT('k5', 7), '😉', 230, 520, 130, 0.12); }
}

function chefPhone(c, t, o = {}) {
  c.drawImage(BG.chef, 0, 0);
  const F = chefFace(t, {});
  const d = t - T.phone;
  const look = eio(seg(t, TL.ring + 0.1, TL.ring + 0.45));          // looks down at the phone
  F.brow = -0.6; F.raise = 14; F.eyeOpen = 1.35; F.lid = 0; F.pupil = 0.7; F.px = lerp(0.2, -0.5, look); F.py = lerp(0, 1, look);
  F.mouth = { open: lerp(0.15, 0.45, eo(seg(d, 0, 0.4))), smile: -0.4, smirk: 0, wide: 0.75, tall: 46 };
  F.red = 0; F.pale = eo(seg(d, 0.1, 0.9));
  const pick = L.c7.start - 0.35, meek = eio(seg(t, pick - 0.1, pick + 0.35));
  if (t >= pick - 0.1) {              // takes the call: shrinks, tiny obedient voice
    F.px = lerp(F.px, 0, meek); F.py = lerp(F.py, 0.3, meek); F.brow = -0.9; F.raise = 18; F.eyeOpen = 1.2;
    F.mouth = { open: 0.1, smile: 0.85, smirk: 0, wide: 1.15, tall: 40 };   // gequältes Dauergrinsen
    F.brow = -0.5; F.raise = 22; F.eyeOpen = 1.3; F.pale = 0.6; F.red = 0.25;
    lipsync(F, 'chef', t, 0.85);
  }
  if (o.rage) { // "Vier." -> Chef läuft knallrot an
    const k = eo(seg(t, T.rage, T.rage + 0.3));
    F.pale = 0; F.red = k; F.brow = lerp(-0.5, 1.2, k); F.raise = lerp(22, 0, k); F.lid = 0.1; F.eyeOpen = 1.25; F.px = 0; F.py = 0;
    F.mouth = { open: 0.35 * k, smile: -0.6, smirk: 0, wide: 1.25, tall: 58 };
  }
  const S = Object.assign(F, { t, x: 540, y: 1070, s: 1.3, arms: smoothArms(() => ({}), t), tilt: lerp(lerp(0, 0.08, look), -0.1, meek), lean: 0,
    bob: -12 * eo(seg(d, 0, 0.2)) + 16 * meek + Math.sin(t * 40) * 2 * meek, beat: beat('chef', t) * 0.4 });
  drawPerson(c, 'chef', S);
  sweat(c, 540 + 120, 1070 - 330 * 0.7, 1.1, seg(d, 0.6, 1.8));
  for (const [dx, dy, t0] of [[-185, -300, 0.4], [150, -250, 1.4], [-140, -220, 2.3], [190, -320, 3.0]]) if (t >= pick) sweat(c, 540 + dx * 0.7, 1070 + dy * 0.7, 0.95, seg(t - pick, t0 % 2.2, t0 % 2.2 + 1.1));
  chefDeskCU(c, 1070 + 182 * 1.3, 1.3);
  deskPhone(c, 300, 1070 + 182 * 1.3 + 20, 1.1, t >= TL.ring && t < pick, t, t >= pick);
  if (o.doppelt) { emojiPop(c, t, L.c8.start, '💸', 850, 560, 150, 0.12); emojiPop(c, t, L.c8.start + 0.25, '💸', 230, 620, 130, -0.15); }
  else if (t >= L.c7.start && !o.rage) emojiPop(c, t, wordT('c7', 2), '😅', 850, 560, 140, 0.15);
  if (o.rage) emojiPop(c, t, T.rage + 0.1, '💢', 850, 560, 150);
}

// ---------------------------------------------------------------- wide scene
function wideScene(c, t, o) {
  c.drawImage(BG.wide, 0, 0);
  const seatedY = 870, standY = 650;
  let chefY = seatedY, cArms;
  const CF = chefFace(t, { slam: true });
  CF.turn = 0.45; CF.px = 1;
  if (o.fired) {
    const jump = eback(seg(t, L.c5.start - 0.12, L.c5.start + 0.1), 1.2);
    chefY = lerp(seatedY, standY, jump);
    const p = eo(seg(t, wordT('c5', 1) - 0.1, wordT('c5', 1) + 0.1));
    cArms = { r: { h: [lerp(170, 290, p), lerp(380, -170, p)], kind: p > 0.5 ? 'point' : 'fist', bend: 1 }, l: { h: [-170, 330], kind: 'fist', bend: -1 } };
    CF.mouth.tall = 62; CF.mouth.wide = 1.25;
  }
  if (o.door) {
    chefY = standY; CF.brow = 0.9; CF.red = 0.8; CF.px = 1;
    const p = 1 - eo(seg(t, T.walk, T.walk + 0.6));
    cArms = { r: { h: [lerp(170, 290, p), lerp(380, -170, p)], kind: p > 0.5 ? 'point' : 'fist', bend: 1 }, l: { h: [-170, 380], kind: 'fist', bend: -1 } };
  }
  lipsync(CF, 'chef', t, 1.1);
  const [sx, sy] = o.fired ? shake(t, L.c5.start, 14, 0.45) : [0, 0];
  const standK = clamp((seatedY - chefY) / (seatedY - standY));   // Stuhl rollt weg, wenn er aufsteht
  chair(c, lerp(255, -10, standK), 1090, 0.8);
  drawPerson(c, 'chef', Object.assign(CF, { x: 290 + sx, y: chefY + sy, s: 0.8, arms: cArms, legs: { amp: 0 }, lean: o.fired ? 0.04 : 0, t, beat: beat('chef', t) }));
  if (o.fired) emojiPop(c, t, L.c5.start, '💢', 420, 660, 120);
  if (o.door) { emojiPop(c, t, wordT('k6', 2), '😏', 850, 560, 130, 0.1); emojiPop(c, t, wordT('k6', 5), '💌', 560, 560, 130, -0.12); }
  wideDesk(c);
  coatRack(c, 790, 1478, 1.0);
  drawJacketHanging(c, 835, 828, 0.78, 0.05);
  // Kevin
  const MF = mitFace(t, { calm: true });
  MF.turn = -0.5; MF.px = -1;
  let ex = 620, walk = 0, amp = 0, dir = -1;
  const mArms = { l: { h: [-150, 400], kind: 'relaxed', bend: -1, flip: 1 }, r: { h: [150, 400], kind: 'relaxed', bend: 1, flip: -1 } };
  if (o.fired) { MF.lid = 0.4; MF.mouth.smile = 0.15; }
  if (o.door) {
    const tArrive = L.k6.start - 0.12;
    const k = seg(t, T.walk, tArrive);
    ex = lerp(620, 845, eio(k));
    if (t < tArrive) { MF.turn = 0.5; MF.px = 1; dir = 1; walk = (t - T.walk) * 12; amp = 0.6;
      mArms.l = { h: [-150 + Math.sin(walk) * 55, 395], kind: 'relaxed', bend: -1, flip: 1 }; mArms.r = { h: [150 - Math.sin(walk) * 55, 395], kind: 'relaxed', bend: 1, flip: -1 }; }
    else { MF.mouth.smile = 0.7; MF.mouth.smirk = 0.5; MF.raiseR = 10; }   // turns back at the door
  }
  lipsync(MF, 'mit', t, 0.9);
  drawPerson(c, 'mit', Object.assign(MF, { x: ex, y: 726, s: 0.82, arms: mArms, t, beat: beat('mit', t), legs: { walk, amp, dir }, bob: amp ? -Math.abs(Math.sin(walk)) * 10 : 0 }));
  c.fillStyle = '#7E5A3E'; c.fillRect(1068, 560, 30, 900);
}

// ================================================================== OVERLAYS
const PUNCH = new Set(['WEIHNACHTSGELD!', 'SCHOKO-GOLD!', 'ZARTBITTER.', 'LAUNE.', 'DICH.', 'LEER!', 'MOTIVATION', 'KEVIN!', 'DIENSTPLAN', 'DU?!', '25.', '25!', 'EBEN.']);
function captions(c, t) {
  if (t < 0 || t >= T.freeze) return;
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
  const spk = line.speaker === 'chef' ? '#FF8A5B' : '#5EF0C8';
  const words = ch.map(j => toks[j].toUpperCase());
  const font = (sz) => `700 ${sz}px DejaVuB`;
  let fs = 62; const sizes = () => words.map(w => PUNCH.has(w) ? fs * 1.22 : fs);
  const meas = () => { const sz = sizes(); return words.map((w, i) => { c.font = font(sz[i]); return c.measureText(w).width; }); };
  let widths = meas(); const gap = () => fs * 0.45;
  while (widths.reduce((a, b) => a + b, 0) + gap() * (words.length - 1) > 800 && fs > 32) { fs -= 3; widths = meas(); }
  const sz = sizes(), total = widths.reduce((a, b) => a + b, 0) + gap() * (words.length - 1);
  const y = 1386, bh = Math.max(...sz) * 1.35;
  // dark box + speaker tag
  let shownW = 0; words.forEach((w, i) => { const wd = ws[ch[i]]; if (!wd || t >= wd.start - 0.05) shownW = widths.slice(0, i + 1).reduce((a, b) => a + b, 0) + gap() * i; });
  c.fillStyle = 'rgba(10,10,14,0.62)'; rr(c, 540 - total / 2 - 30, y - bh / 2 - 4, Math.max(shownW, widths[0]) + 60, bh + 8, 22); c.fill();
  c.font = '800 32px Inter'; const tag = line.speaker === 'chef' ? 'CHEF' : 'KEVIN', tw = c.measureText(tag).width + 30;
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

function titleCard(c, t) {
  if (t > T.freeze) return;
  const k = eio(seg(t, 1.9, 2.3));
  const pop = eback(seg(t, 0.0, 0.3), 2);
  const y = lerp(320, 225, k), fs = lerp(84, 44, k);   // exakt wie im Familie-Video (Nutzerwunsch)
  c.save(); c.translate(540, y); c.scale(pop, pop); c.rotate(lerp(-0.03, 0, k));
  c.font = `900 ${fs}px Unbounded`; c.textAlign = 'center'; c.textBaseline = 'middle';
  const ls = ['ZAHLT DEIN CHEF', 'AUCH WEIH-', 'NACHTSGELD?'], cols = ['#fff', '#FFE14D', '#FFE14D'];
  const lh = fs * 1.18, hh = lh * ls.length;
  const w = Math.max(...ls.map(l => c.measureText(l).width)) + fs * 0.9;
  if (w > 860) { const sc = 860 / w; c.scale(sc, sc); }                  // TikTok-Safe-Zone
  c.fillStyle = '#E0312B'; rr(c, -w / 2, -hh / 2 - fs * 0.25, w, hh + fs * 0.5, fs * 0.3); c.fill();
  ls.forEach((l, i) => { c.fillStyle = cols[i]; c.fillText(l, 0, -hh / 2 + lh * (i + 0.5) + 2); });
  c.restore();
}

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

function freezeText(c, t) {
  const d = t - T.freeze;
  c.fillStyle = `rgba(255,255,255,${0.85 * (1 - eo(seg(d, 0, 0.22)))})`; c.fillRect(0, 0, W, H);
  const lines = ['TEAM CHEF', 'ODER', 'TEAM KEVIN?'];
  const cols = ['#FFFFFF', '#FFE14D', '#FFE14D'];
  const pop = eback(seg(d, 0.1, 0.32), 2.6);
  c.save(); c.translate(540, 480); c.rotate(-0.045); c.scale(pop, pop);
  c.textAlign = 'center'; c.textBaseline = 'middle';
  const fs = 76, lh = 98;
  c.font = `900 ${fs}px Unbounded`;
  const w = Math.max(...lines.map(l => c.measureText(l).width)) + 90;
  c.fillStyle = 'rgba(12,12,16,0.88)'; rr(c, -w / 2, -lh * 1.5 - 40, w, lh * 3 + 80, 34); c.fill();
  c.fillStyle = '#E0312B'; rr(c, -w / 2, -lh * 1.5 - 40, w, 16, 8); c.fill();
  lines.forEach((l, i) => { const y = (i - 1) * lh + 6;
    c.lineJoin = 'round'; c.lineWidth = 18; c.strokeStyle = '#000'; c.strokeText(l, 0, y); c.fillStyle = cols[i]; c.fillText(l, 0, y); });
  c.restore();
  // comment bait
  const k = eo(seg(d, 0.45, 0.7));
  c.save(); c.globalAlpha = k; c.translate(540, 1130 + (1 - k) * 30);
  c.font = '900 52px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle';
  const txt = '💬 SCHREIB’S UNTEN';
  const tw = c.measureText(txt).width + 80; c.fillStyle = 'rgba(12,12,16,0.92)'; rr(c, -tw / 2, -52, tw, 104, 52); c.fill();
  c.fillStyle = '#fff'; c.fillText(txt, 0, 2);
  c.restore();
  // follow button "+"
  const k2 = eback(seg(d, 0.9, 1.15), 2.2), tap = d > 1.4 ? Math.max(0, Math.sin((d - 1.4) * 7)) : 0;
  c.save(); c.translate(540, 1290); c.scale(k2 * (1 - 0.06 * tap), k2 * (1 - 0.06 * tap));
  c.font = '900 52px Inter'; c.textAlign = 'left'; c.textBaseline = 'middle';
  const ft = 'FOLGEN', fw = c.measureText(ft).width, bw = fw + 190;
  c.fillStyle = '#FE2C55'; rr(c, -bw / 2, -56, bw, 112, 56); c.fill();
  c.fillStyle = '#fff'; ell(c, -bw / 2 + 64, 0, 40, 40); c.fill();
  c.strokeStyle = '#FE2C55'; c.lineWidth = 12; c.lineCap = 'round';
  c.beginPath(); c.moveTo(-bw / 2 + 64 - 20, 0); c.lineTo(-bw / 2 + 64 + 20, 0); c.moveTo(-bw / 2 + 64, -20); c.lineTo(-bw / 2 + 64, 20); c.stroke();
  c.fillStyle = '#fff'; c.fillText(ft, -bw / 2 + 128, 3);
  c.restore();
  if (d > 1.15) { // tapping finger on the "+"
    c.font = '900 52px Inter'; const px = 540 - (c.measureText(ft).width + 190) / 2 + 64;
    const a = eo(seg(d, 1.15, 1.35));
    c.save(); c.globalAlpha = a; c.translate(px + 55, 1290 + 160 + 30 * (1 - tap) + (1 - a) * 60); c.scale(1.7, 1.7);
    drawHand(c, CHAR.mit, 0, 0, 'point', -Math.PI / 2 - 0.15, 1, 0);
    c.restore();
  }
}

// ================================================================== FRAME
function renderShot(c, t, sh) {
  const [a, b, type, o] = sh;
  if (type === 'chefCU' || type === 'chefMCU') chefSceneCU(c, t, o, type);
  else if (type === 'mitCU' || type === 'mitECU') mitSceneCU(c, t, o, type);
  else if (type === 'wide') wideScene(c, t, o);
  else if (type === 'chefPhone') chefPhone(c, t, o);
}

function camFor(t, sh) {
  const [a, b, type, o] = sh;
  const d = t - a;
  let z = 1, cx = W / 2, cy = H / 2;
  const [hx, hy] = handheld(t, 5); cx += hx; cy += hy;
  if (o.ask) { z = 1.03 + d * 0.01; }
  else if (o.family) { z = 1.0 + d * 0.025; }
  else if (o.papa) { z = 1.03 + eio(seg(d, 0, 1.6)) * 0.08; cy -= 40 * eio(seg(d, 0, 1.6)); }   // slow awkward push-in
  else if (o.confused) { z = 1.06; cy -= 30; }
  else if (o.mama) { z = 1.06; cy -= 30; }
  else if (type === 'chefMCU') { z = 1.0 + d * 0.025; }
  else if (type === 'mitCU') { z = 1.02 + d * 0.02; cy -= 20; }
  else if (type === 'mitECU') { z = 1.06 + d * 0.01; cy -= 30; }
  else if (type === 'wide') { z = 1.0; cx = 540; }
  else if (type === 'chefPhone') { z = 1.03 + eio(seg(d, 0, 2.2)) * 0.04; }
  if (o.slam) { const [sx, sy] = shake(t, L.c5.start + 0.02, 24, 0.4); cx += sx; cy += sy; }
  if (o.fired) { const [sx, sy] = shake(t, L.c5.start, 8, 0.4); cx += sx; cy += sy; }
  if (type === 'chefPhone') { const [sx, sy] = shake(t, TL.ring, 6, 0.3); cx += sx; cy += sy; }
  if (o.rage) { const [sx, sy] = shake(t, T.rage + 0.1, 14, 0.4); cx += sx; cy += sy; }
  z = Math.max(z, 1.035);
  const hw = W / (2 * z), hh = H / (2 * z);
  cx = clamp(cx, hw, W - hw); cy = clamp(cy, hh, H - hh);
  return [cx, cy, z];
}

function renderFrame(fi) {
  const t = fi / FPS;
  const frozen = t >= T.freeze;
  const tt = frozen ? T.freeze - 0.0001 : t;
  const sh = SHOTS.find(s => tt >= s[0] && tt < s[1]) || SHOTS[SHOTS.length - 1];
  ctx.save();
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  let [cx, cy, z] = camFor(tt, sh);
  if (frozen) { const d = t - T.freeze; z *= 1 + 0.06 * eo(seg(d, 0, 1)); }
  withCam(ctx, cx, cy, z, () => renderShot(ctx, tt, sh));
  if (frozen) { ctx.fillStyle = 'rgba(20,20,30,0.25)'; ctx.fillRect(0, 0, W, H); }
  vignette(ctx, frozen ? 0.55 : 0.35);
  if (sh[3].mama || sh[2] === 'chefPhone') {
    const d = tt - sh[0];
    ctx.save(); ctx.globalAlpha = 0.16 * (1 - seg(d, 0.25, 0.7)); ctx.strokeStyle = '#000'; ctx.lineWidth = 6;
    for (let i = 0; i < 40; i++) { const a = i / 40 * Math.PI * 2 + hash(i) * 0.1; ctx.beginPath(); ctx.moveTo(540 + Math.cos(a) * 1500, 900 + Math.sin(a) * 1500); ctx.lineTo(540 + Math.cos(a) * (620 + hash(i + 4) * 120), 900 + Math.sin(a) * (620 + hash(i + 4) * 120)); ctx.stroke(); }
    ctx.restore();
  }
  titleCard(ctx, t);
  captions(ctx, t);
  if (frozen) freezeText(ctx, t);
  grain(ctx, t);
  ctx.restore();
}

// ================================================================== REFERENCE SHEET
function renderSheet() {
  const c = ctx;
  c.fillStyle = '#EDEAE4'; c.fillRect(0, 0, W, H);
  c.font = '900 64px Unbounded'; c.textAlign = 'center'; c.fillStyle = '#1b1b1b';
  c.fillText('FIGUREN-REFERENZ', 540, 140);
  const cf = chefFace(0, { family: true }); cf.lid = 0.35;
  drawPerson(c, 'chef', Object.assign(cf, { x: 290, y: 640, s: 0.95, legs: { amp: 0 }, arms: { l: { h: [-175, 400], kind: 'fist', bend: -1 }, r: { h: [175, 400], kind: 'fist', bend: 1 } } }));
  const mf = mitFace(0, {}); mf.turn = -0.2;
  drawPerson(c, 'mit', Object.assign(mf, { x: 790, y: 660, s: 0.95, legs: { amp: 0 }, arms: { l: { h: [-160, 410], kind: 'fist', bend: 1 }, r: { h: [160, 410], kind: 'fist', bend: -1 } } }));
  c.font = '900 52px Inter'; c.fillStyle = '#E0312B'; c.fillText('CHEF', 290, 1650); c.fillStyle = '#1F8A70'; c.fillText('MITARBEITER', 790, 1650);
  c.font = '600 32px Inter'; c.fillStyle = '#333';
  ['~50 Jahre · weißes Hemd', 'dunkle Krawatte · Geheimratsecken', 'selbstgefällig, tiefe Stimme'].forEach((s, i) => c.fillText(s, 290, 1710 + i * 44));
  ['~35 Jahre · Ärmel hochgekrempelt', 'braune Haare · Dreitagebart', 'müde, trocken, ironisch'].forEach((s, i) => c.fillText(s, 790, 1710 + i * 44));
}

async function init() {
  await document.fonts.load('900 80px Unbounded'); await document.fonts.load('900 80px Inter'); await document.fonts.load('800 30px Inter'); await document.fonts.load('700 62px DejaVuB');
  BG.chef = buildChefBG(); BG.mit = buildMitBG(); BG.wide = buildWideBG();
  return true;
}
window.init = init; window.renderFrame = renderFrame; window.renderSheet = renderSheet;
window.grab = (q = 0.93) => cv.toDataURL('image/jpeg', q);
window.grabPng = () => cv.toDataURL('image/png');
