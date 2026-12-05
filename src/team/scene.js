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
  const lo = clamp(E.lower || 0), lb = y + ry - 2 * ry * lo * 0.6;
  if (lo > 0) { c.beginPath(); c.moveTo(x - rx - 3, y + ry + 6); c.lineTo(x - rx - 3, lb + 4); c.quadraticCurveTo(x, lb - 7 * lo, x + rx + 3, lb + 4); c.lineTo(x + rx + 3, y + ry + 6); c.closePath(); c.fill(); }
  c.restore();
  if (lo > 0.12) { c.strokeStyle = ch.shade; c.lineWidth = 3.5; c.lineCap = 'round'; c.globalAlpha = clamp(lo * 2);
    c.beginPath(); c.moveTo(x - rx + 2, lb + 5); c.quadraticCurveTo(x, lb - 6 * lo, x + rx - 2, lb + 5); c.stroke(); c.globalAlpha = 1; }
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
  if (M.o > 0.05 && open < 0.5) { // small round "o" of shock
    const r = 9 + M.o * 13 + open * 12;
    ell(c, x, y + 8, r * 0.78, r); c.fillStyle = P.mouth; c.fill();
    c.save(); ell(c, x, y + 8, r * 0.78, r); c.clip(); ell(c, x, y + 8 + r * 0.8, r * 0.6, r * 0.45); c.fillStyle = P.tongue; c.fill(); c.restore();
    ell(c, x, y + 8, r * 0.78, r); c.strokeStyle = P.lip; c.lineWidth = 4.5; c.stroke(); return;
  }
  if (M.grit && open < 0.06) { // gritted teeth
    const ww = w * 1.1, hh = 28, top = y - hh / 2 + 2;
    rr(c, x - ww / 2, top, ww, hh, 11); c.fillStyle = P.teeth; c.fill(); c.strokeStyle = P.lip; c.lineWidth = 4.5; c.stroke();
    c.lineWidth = 2.5; c.strokeStyle = 'rgba(70,45,35,0.55)'; c.beginPath(); c.moveTo(x - ww / 2 + 3, top + hh / 2); c.lineTo(x + ww / 2 - 3, top + hh / 2);
    for (let i = 1; i < 6; i++) { const xx = x - ww / 2 + ww * i / 6; c.moveTo(xx, top + 3); c.lineTo(xx, top + hh - 3); } c.stroke(); return;
  }
  if (M.grin > 0.05 && open < 0.06) { // closed toothy grin
    const g = M.grin, ww = w * (1.05 + 0.25 * g), l2 = x - ww / 2, r2 = x + ww / 2;
    const yl = y - 10 - sm * 4 + as * 6, yr = y - 10 - sm * 4 - as * 8, bot = y + 10 + 20 * g;
    const gp = () => { c.beginPath(); c.moveTo(l2, yl); c.quadraticCurveTo(x, y + 2, r2, yr); c.quadraticCurveTo(r2 - 6, bot - 4, x, bot); c.quadraticCurveTo(l2 + 6, bot - 4, l2, yl); c.closePath(); };
    gp(); c.fillStyle = P.mouth; c.fill();
    c.save(); gp(); c.clip(); c.fillStyle = P.teeth; c.fillRect(l2, y - 20, ww, 26 + 8 * g);
    c.strokeStyle = 'rgba(70,45,35,0.35)'; c.lineWidth = 2; c.beginPath();
    for (let i = 1; i < 5; i++) { const xx = l2 + ww * i / 5; c.moveTo(xx, y - 14); c.lineTo(xx, y + 6 + 6 * g); } c.stroke(); c.restore();
    gp(); c.strokeStyle = P.lip; c.lineWidth = 4.5; c.lineJoin = 'round'; c.stroke();
    c.lineWidth = 3.5; c.strokeStyle = ch.shade;
    c.beginPath(); c.arc(r2 + 5, yr + 3, 8, -0.9, 0.9); c.stroke(); c.beginPath(); c.arc(l2 - 5, yl + 3, 8, Math.PI - 0.9, Math.PI + 0.9); c.stroke();
    return;
  }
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
  if ((E.blush || 0) > 0) { // embarrassed / flattered
    c.globalAlpha = E.blush;
    for (const s of [-1, 1]) { ell(c, fx + s * 64, ey + 46, 32, 16); c.fillStyle = 'rgba(240,90,105,0.45)'; c.fill();
      c.strokeStyle = 'rgba(200,60,80,0.7)'; c.lineWidth = 3; c.lineCap = 'round'; c.beginPath();
      for (let i = -1; i <= 1; i++) { c.moveTo(fx + s * 64 + i * 13 - 4, ey + 52); c.lineTo(fx + s * 64 + i * 13 + 4, ey + 40); } c.stroke(); }
    c.globalAlpha = 1;
  }
  if (E.tired) { // tired under-eye lines
    c.strokeStyle = ch.shade; c.lineWidth = 3.5; c.lineCap = 'round';
    for (const s of [-1, 1]) { c.beginPath(); c.arc(fx + s * ch.eyeSep, ey + 8, 19, 0.45, Math.PI - 0.45); c.stroke(); }
  }
  // brows
  const by = ey - 36;
  drawBrow(c, ch, fx - ch.eyeSep, by, E.browL ?? E.brow, -1, (E.raiseL || 0) + (E.raise || 0));
  drawBrow(c, ch, fx + ch.eyeSep, by, E.browR ?? E.brow, 1, (E.raiseR || 0) + (E.raise || 0));
  if ((E.vein || 0) > 0) { // pulsing anger mark on the forehead
    const p = E.vein * (1 + 0.14 * Math.sin((E.t || 0) * 16));
    c.save(); c.translate(fx + 58, HCY - 92); c.scale(p, p); c.strokeStyle = '#D72B2B'; c.lineWidth = 7; c.lineCap = 'round';
    for (let i = 0; i < 4; i++) { c.save(); c.rotate(i * Math.PI / 2); c.beginPath(); c.moveTo(5, -19); c.quadraticCurveTo(5, -5, 19, -5); c.stroke(); c.restore(); }
    c.restore();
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
    c.fillStyle = `rgba(220,60,50,${0.28 * E.red})`; c.fillRect(-200, HCY - 150, 400, 300);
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
  // hips at y=430; G.walk = phase (radians) or null, G.amp
  const hipY = 430, th = 240, sh = 235;
  for (const s of [-1, 1]) {
    const ph = (G.walk ?? 0) + (s > 0 ? Math.PI : 0);
    const amp = G.amp ?? 0;
    const a1 = Math.sin(ph) * 0.42 * amp;
    const knee = Math.max(0, -Math.cos(ph)) * 0.75 * amp;
    const hx = s * 50, kx = hx + Math.sin(a1) * th * (G.dir || 1), ky = hipY + Math.cos(a1) * th;
    const a2 = a1 - knee;
    const fx = kx + Math.sin(a2) * sh * (G.dir || 1), fy = ky + Math.cos(a2) * sh;
    limb(c, [[hx, hipY], [kx, ky], [fx, fy]], 70, ch.pants);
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
  c.save(); c.translate(0, 4 - br * 2.5 - bt * 7); c.rotate((S.tilt || 0) + bt * 0.035 * (who === 'chef' ? 1 : -1)); const sq = S.squash || 0; c.translate(0, HCY * 1.14); c.scale(1.14 * (1 - sq * 0.07), 1.14 * (1 + sq * 0.09)); c.translate(0, -HCY); drawHead(c, who, S, 0); c.restore();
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
  plant(c, 960, 1170, 1.25);
  // blur for depth of field
  const out = mkCanvas(W, H), o = out.getContext('2d');
  o.filter = 'blur(9px)'; o.drawImage(c0, 0, 0); o.filter = 'none';
  o.fillStyle = 'rgba(255,200,140,0.10)'; o.fillRect(0, 0, W, H);
  return out;
}

function buildMitBG() {
  // reverse angle: glass wall + open-plan office (cool tones), door frame
  const c0 = mkCanvas(W, H), c = c0.getContext('2d');
  let g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#DCE5EC'); g.addColorStop(1, '#BFCCD8');
  c.fillStyle = g; c.fillRect(0, 0, W, H);
  // ceiling lights
  c.fillStyle = '#FFFFFF'; for (let i = 0; i < 4; i++) { rr(c, 40 + i * 280, 120, 200, 22, 11); c.fill(); }
  // office floor beyond glass
  c.fillStyle = '#A8B6C3'; c.fillRect(0, 1150, W, 800);
  // desks + monitors + colleagues
  for (let i = 0; i < 5; i++) {
    const x = -40 + i * 250, y = 1010 + (i % 2) * 40;
    c.fillStyle = '#E8EDF1'; c.fillRect(x, y, 220, 26);
    c.fillStyle = '#39424E'; rr(c, x + 60, y - 120, 120, 80, 6); c.fill();
    c.fillStyle = '#7DD3FC'; c.globalAlpha = 0.6; rr(c, x + 66, y - 114, 108, 68, 4); c.fill(); c.globalAlpha = 1;
    if (i % 2 === 0) { c.fillStyle = ['#7C8B99', '#8A7F72', '#6F8497'][i % 3]; ell(c, x + 30, y - 90, 32, 36); c.fill(); rr(c, x - 10, y - 55, 80, 90, 30); c.fill(); }
  }
  plant(c, 980, 1140, 1.1);
  // glass wall mullions
  c.fillStyle = 'rgba(255,255,255,0.35)'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#5E6B78'; c.fillRect(330, 0, 22, H); c.fillRect(0, 1300, W, 26);
  // door frame on the right
  c.fillStyle = '#4E5965'; c.fillRect(760, 260, 30, 1100); c.fillRect(760, 260, 400, 30);
  const out = mkCanvas(W, H), o = out.getContext('2d');
  o.filter = 'blur(10px)'; o.drawImage(c0, 0, 0); o.filter = 'none';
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
  plant(c, 70, 1440, 1.1);
  return c.canvas;
}
function shelfMini(c, x, y) {
  const cols = ['#2F4A6D', '#B6453A', '#D8A13A', '#3E6B57'];
  for (let i = 0; i < 6; i++) { c.fillStyle = cols[i % 4]; rr(c, x + i * 34, y - 90 - hash(i) * 20, 28, 90 + hash(i) * 20, 3); c.fill(); }
}

// ------------------------------------------------------------------ desk / props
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

function mitDeskCU(c, topY, s) {
  // Kevin's desk: lighter wood, monitor back, coffee mug, sticky notes
  let g = c.createLinearGradient(0, topY, 0, H); g.addColorStop(0, '#8A6A4C'); g.addColorStop(1, '#5E4630');
  c.fillStyle = g; c.fillRect(-50, topY, W + 100, H);
  c.fillStyle = '#9C7A59'; c.fillRect(-50, topY, W + 100, 14 * s);
  c.fillStyle = '#2B2F36'; rr(c, 735, topY - 210 * s * 0.5, 215, 200 * s * 0.5, 10); c.fill();
  c.fillStyle = '#3A3F47'; c.fillRect(822, topY - 14, 40, 14);
  c.fillStyle = '#FFE066'; c.save(); c.translate(770, topY - 150 * s * 0.5); c.rotate(-0.08); c.fillRect(0, 0, 44, 40); c.restore();
  c.fillStyle = '#74C0FC'; c.save(); c.translate(880, topY - 160 * s * 0.5); c.rotate(0.1); c.fillRect(0, 0, 40, 38); c.restore();
  const mx = 175, my = topY - 6;
  c.fillStyle = '#E8590C'; rr(c, mx - 34, my - 82, 68, 82, 9); c.fill();
  c.strokeStyle = '#E8590C'; c.lineWidth = 9; c.beginPath(); c.arc(mx + 38, my - 42, 17, -1.3, 1.3); c.stroke();
  c.strokeStyle = 'rgba(255,255,255,0.55)'; c.lineWidth = 4; c.lineCap = 'round';
  for (const dx of [-10, 6]) { c.beginPath(); c.moveTo(mx + dx, my - 92); c.quadraticCurveTo(mx + dx + 10, my - 108, mx + dx, my - 124); c.stroke(); }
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
  k1: L.k1.start - 0.08, c2: L.c2.start - 0.08, k2: L.k2.start - 0.08, c3: L.c3.start - 0.06, kx: L.kx.start - 0.06, k3: L.k3.start - 0.08,
  c4: L.c4.start - 0.1, c5: L.c5.start - 0.1, k5: L.k5.start - 0.12, c6: L.c6.start - 0.08,
  k6: L.k6.start - 0.08, c7: L.k6.end + 0.15, freeze: FR,
};
const SHOTS = [
  [0, T.k1, 'chefMCU', { team: true }],
  [T.k1, T.c2, 'mitCU', { share: true }],
  [T.c2, T.k2, 'chefCU', { confused: true }],
  [T.k2, T.c3, 'mitCU', { fifty: true }],
  [T.c3, T.kx, 'chefMCU', { stop: true }],
  [T.kx, T.k3, 'mitCU', { mimic: true }],
  [T.k3, T.c4, 'mitCU', { keys: true }],
  [T.c4, T.c5, 'chefMCU', { slam: true }],
  [T.c5, T.k5, 'chefMCU', { files: true }],
  [T.k5, T.c6, 'mitCU', { sick: true }],
  [T.c6, T.k6, 'chefCU', { who: true }],
  [T.k6, T.c7, 'mitCU', { roster: true }],
  [T.c7, END + 0.01, 'chefCU', { stunned: true }],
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
    c.fillStyle = '#082A30'; c.font = '900 17px Inter'; c.textAlign = 'center';
    c.fillText('GEWERK-', 30, -64); c.fillText('SCHAFT', 30, -44);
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
// ---------------------------------------------------------------- expression helpers (Folge 2: mehr Mimik)
function spring(t, t0, f = 28, damp = 7) { const d = t - t0; return d < 0 ? 0 : Math.exp(-d * damp) * Math.sin(d * f); }
function liven(F, who, t) {
  // brows lift on stressed words, tiny saccades keep the eyes alive
  if (speaking(who, t)) F.raise = (F.raise || 0) + beat(who, t) * 8;
  const k = Math.floor(t * 1.7 + (who === 'chef' ? 0.37 : 0));
  F.px += (hash(k * 3.1 + (who === 'chef' ? 1 : 9)) - 0.5) * 0.32;
  F.py += (hash(k * 5.7 + 2) - 0.5) * 0.22;
}
function confetti(c, t, t0, n = 70) {
  const d = t - t0; if (d < 0) return;
  const cols = ['#FF4D6D', '#FFD43B', '#4DABF7', '#51CF66', '#B197FC', '#FF922B'];
  for (let i = 0; i < n; i++) {
    const st = hash(i * 1.7) * 0.35; if (d < st) continue;
    const dd = d - st, sp = 520 + hash(i * 2.3) * 520;
    const y = ((-80 - hash(i * 4.1) * 500 + dd * sp) % (H + 200)) - 60;
    const x = hash(i * 3.3) * W + Math.sin(t * 3 + i) * 40;
    c.save(); c.translate(x, y); c.rotate(t * (2 + hash(i) * 4) + i);
    c.scale(1, Math.abs(Math.sin(t * 7 + i)) + 0.15);
    c.fillStyle = cols[i % cols.length]; c.fillRect(-11, -6, 22, 12); c.restore();
  }
}
function fileStack(c, x, base, t, tLand) {
  // a tower of folders falling onto the desk
  const k = ei(seg(t, tLand - 0.3, tLand));
  if (k <= 0) return;
  const wob = t > tLand ? Math.exp(-(t - tLand) * 6) * Math.sin((t - tLand) * 30) * 0.05 : 0;
  c.save(); c.translate(x, base - (1 - k) * 1700); c.rotate(wob);
  const cols = ['#3B6FB6', '#C0392B', '#E1B12C', '#2E8B57', '#7D5BA6', '#D35400'];
  for (let i = 0; i < 13; i++) {
    const h = 34 + hash(i * 9) * 14, w = 250 + hash(i * 5) * 40, ox = (hash(i * 7) - 0.5) * 34;
    const y = -(i + 1) * 40;
    c.fillStyle = '#F4EFE4'; rr(c, ox - w / 2 + 8, y - 4, w - 6, h, 4); c.fill();
    c.fillStyle = cols[i % cols.length]; rr(c, ox - w / 2, y, w, h, 6); c.fill();
    c.lineWidth = 4; c.strokeStyle = INK; c.stroke();
    c.fillStyle = 'rgba(255,255,255,0.85)'; rr(c, ox - 40, y + h / 2 - 8, 80, 16, 3); c.fill();
  }
  c.restore();
}

// ---------------------------------------------------------------- faces
function chefFace(t, o) {
  const F = baseFace('chef');
  F.turn = 0.35; F.lid = 0.3; F.brow = 0.5; F.px = 0.6; F.red = 0.15; F.mouth.smile = -0.1;
  if (o.team) { const k = eo(seg(t, wordT('c1', 6) - 0.15, wordT('c1', 6) + 0.1));
    F.brow = -0.3; F.raise = 6 + 8 * k; F.lid = 0.2; F.eyeOpen = 1.1; F.red = 0; F.mouth.smile = 0.8; F.mouth.grin = 1; F.lower = 0.35 * k; F.sparkle = k; }
  if (o.confused) { const k = eo(seg(t, L.c2.start - 0.05, L.c2.start + 0.12));
    F.brow = -0.7; F.raise = 22 * k; F.lid = 0; F.eyeOpen = lerp(1, 1.4, k); F.pupil = lerp(1, 0.55, k); F.px = 0.2;
    F.mouth.smile = -0.2; F.mouth.o = k; F.red = 0; }
  if (o.stop) { F.brow = 0.7; F.raiseL = 6; F.lid = 0.1; F.eyeOpen = 1.2; F.pupil = 0.8; F.red = 0.4; F.mouth.tall = 50; F.mouth.smile = -0.4; }
  if (o.slam) { F.brow = 1.3; F.red = 0.9; F.lid = 0.05; F.eyeOpen = 1.2; F.pupil = 0.6; F.mouth.wide = 1.3; F.mouth.tall = 60;
    F.vein = eo(seg(t, L.c4.start - 0.05, L.c4.start + 0.15));
    if (!speaking('chef', t)) F.mouth.grit = 1; }
  if (o.files) { const k = eo(seg(t, L.c5.start, L.c5.start + 0.4));
    F.brow = 0.45; F.raiseR = 10 * k; F.lid = 0.4; F.lower = 0.45 * k; F.red = 0; F.px = 0.3;
    F.mouth.smile = 0.9; F.mouth.smirk = 0.6; F.mouth.grin = k; }
  if (o.who) { const k = eo(seg(t, L.c6.start - 0.05, L.c6.start + 0.2));
    F.browL = 1.0; F.browR = -0.5; F.raiseR = 18 * k; F.raiseL = -3; F.lid = 0.3; F.lower = 0.4 * k; F.eyeOpen = 1.0; F.red = 0.35; F.px = 0.1;
    F.mouth.smile = -0.35; F.mouth.tall = 44; }
  if (o.stunned) { const d = t - T.c7, tw = (d % 0.45) < 0.09 && d > 0.3 ? 1 : 0;
    F.brow = -0.2; F.raise = 16; F.lid = 0.25 * tw; F.eyeOpen = 1.3 - 0.25 * tw; F.pupil = 0.55; F.red = 0; F.pale = eo(seg(d, 0.1, 0.8)) * 0.8; F.px = 0; F.py = 0;
    F.mouth.smile = -0.15; F.mouth.open = 0.18; F.mouth.wide = 0.6; F.mouth.tall = 30; F.squint = tw; }
  if (o.flattered) { const k = eo(seg(t, T.c7 + 0.1, T.c7 + 0.8));
    F.brow = -0.8; F.raise = 10; F.lid = 0.15; F.eyeOpen = 1.12; F.pupil = 1.35; F.sparkle = 1; F.red = 0; F.blush = k; F.px = 0; F.py = 0.2;
    F.mouth.smile = 0.45 * k; F.mouth.wide = 0.8; F.mouth.tall = 30; }
  liven(F, 'chef', t);
  F.lid = Math.max(F.lid, blink(t, 1));
  return F;
}
function mitFace(t, o) {
  const F = baseFace('mit');
  F.turn = -0.35; F.px = -0.6; F.lid = 0.4; F.mouth.smile = 0.1; F.mouth.smirk = 0.1;
  if (o.share) { const k = eo(seg(t, L.k1.start, L.k1.start + 0.3));
    F.lid = 0.3; F.brow = -0.2; F.raise = 4; F.lower = 0.3 * k; F.mouth.smile = 0.7; F.mouth.grin = speaking('mit', t) ? 0 : k; }
  if (o.fifty && t > wordT('k2', 11) - 0.05) { // after the chop: smug grin
    F.lid = 0.3; F.brow = -0.3; F.raiseR = 12; F.lower = 0.35; F.mouth.smile = 0.9; F.mouth.smirk = 0.5; F.mouth.grin = speaking('mit', t) ? 0 : 1; F.px = -0.7; }
  else if (o.fifty && t > wordT('k2', 3) - 0.1) { // innocent, sincere puppy eyes
    F.lid = 0.1; F.brow = -0.6; F.raise = 14; F.eyeOpen = 1.18; F.pupil = 1.25; F.sparkle = 1; F.mouth.smile = 0.8; F.lower = 0.1; }
  else if (o.fifty) { F.lid = 0.2; F.brow = -0.3; F.raise = 8; F.eyeOpen = 1.08; F.mouth.smile = 0.6; F.sparkle = 0.6; }
  if (o.mimic) { // whiny parody of the boss: eyes rolled up, sad brows, pursed mouth
    F.lid = 0.45; F.eyeOpen = 1.0; F.py = -0.9; F.px = 0.2; F.brow = 1.0; F.raise = 12; F.mouth.smile = -0.35; F.mouth.wide = 0.65; F.mouth.tall = 34; F.lower = 0.2; }
  if (o.keys && t > wordT('k3', 9) - 0.1) { // generous: "du kriegst mein Deutschlandticket"
    F.lid = 0.2; F.brow = -0.5; F.raise = 12; F.eyeOpen = 1.1; F.mouth.smile = 0.85; F.lower = 0.2; F.sparkle = 0.5; F.px = -0.8; F.py = 0; }
  else if (o.keys) { // dreaming of the Porsche
    F.lid = 0.15; F.eyeOpen = 1.1; F.pupil = 1.3; F.sparkle = 1; F.px = -0.4; F.py = -0.9; F.brow = -0.4; F.raise = 10; F.mouth.smile = 0.75; F.mouth.grin = 0.7; }
  if (o.lounge) { F.lid = 0.05; F.eyeOpen = 1.15; F.brow = -0.5; F.raise = 12; F.mouth.smile = 0.9; F.mouth.grin = 1; F.lower = 0.25; F.sparkle = 0.8; }
  if (o.sick) { const tg = wordT('k5', 0), tk = wordT('k5', 3), tc = wordT('k5', 8);
    if (t < tg - 0.05) { // theatrical cough
      F.lid = 0.75; F.brow = 0.5; F.lower = 0.6; F.mouth.smile = -0.2; F.px = 0; F.py = 0.3; }
    else if (t < tk - 0.1) { F.lid = 0.45; F.brow = 0.6; F.raise = 6; F.mouth.smile = -0.3; F.px = -0.6; }
    else if (t < tc - 0.15) { // fake-sick, suffering
      F.lid = 0.6; F.brow = 1.0; F.raise = 10; F.mouth.smile = -0.6; F.pale = 0.5; F.px = -0.5; F.py = -0.4; }
    else { F.lid = 0.25; F.brow = -0.3; F.raise = 8; F.mouth.smile = 0.8; F.mouth.grin = speaking('mit', t) ? 0 : 1; F.sparkle = 0.6; F.lower = 0.2; } }
  if (o.calm2) { F.lid = 0.55; F.brow = -0.1; F.raiseR = 6; F.lower = 0.15; F.mouth.smile = 0.5; F.mouth.smirk = 0.7; F.px = -0.7; }
  if (o.roster) { const ti = wordT('k6', 9) - 0.1;
    if (t < ti) { F.lid = 0.3; F.brow = -0.3; F.raiseR = 12; F.lower = 0.3; F.mouth.smile = 0.8; F.mouth.smirk = 0.6; F.mouth.grin = speaking('mit', t) ? 0 : 1; F.px = -0.7; }
    else { // parodies the boss: pompous, chin up, chef's own grin + fist pump
      const k = eo(seg(t, wordT('k6', 13) - 0.15, wordT('k6', 13) + 0.1));
      F.brow = -0.3; F.raise = 6 + 8 * k; F.lid = 0.35; F.eyeOpen = 1.05; F.py = 0.5; F.px = -0.2; F.lower = 0.3 + 0.1 * k;
      F.mouth.smile = 0.8; F.mouth.wide = 1.2; F.mouth.grin = speaking('mit', t) ? 0 : 1; F.sparkle = k; } }
  if (o.congrats) { const k = eo(seg(t, wordT('k6', 1) - 0.1, wordT('k6', 1) + 0.15));
    F.lid = lerp(0.3, 0.05, k); F.eyeOpen = lerp(1, 1.12, k); F.brow = -0.4; F.raise = 4 + 8 * k; F.lower = 0.35 * k; F.sparkle = k;
    F.mouth.smile = 0.9; F.mouth.grin = speaking('mit', t) ? 0 : 1; }
  liven(F, 'mit', t);
  F.lid = Math.max(F.lid, blink(t, 5) * (F.sparkle ? 0.5 : 1));
  return F;
}

// ---------------------------------------------------------------- close-up scenes
function chefState(t, o, type) {
  const s = 1.3, ny = 1070, deskTop = ny + 182 * s;
  const F = chefFace(t, o);
  lipsync(F, 'chef', t, o.slam || o.who ? 1.1 : 1);
  if (F.mouth.o) F.mouth.o = Math.max(F.mouth.o, 0);
  const B = beat('chef', t);
  const S = Object.assign(F, { x: 540, y: ny, s, lean: 0, tilt: noise1(t * 1.3, 4) * 0.03, bob: 0, t, beat: B, squash: 0 });
  if (o.team) { // points at Kevin, then fist pump on "Team!"
    S.lean = -0.03;
    const tw = wordT('c1', 6), k = eo(seg(t, L.c1.start + 0.05, L.c1.start + 0.35));
    const pump = eback(seg(t, tw - 0.2, tw + 0.05), 1.6);
    S.arms = { l: cuArm(-1, k, [-175, 130], 'open', B * 14, { rot: -0.25 }),
               r: cuArm(1, k, [lerp(185, 205, pump), lerp(170, -70, pump)], 'fist', 0, { rot: -0.2 }) };
    S.bob = -14 * pump; S.squash = spring(t, tw, 26, 6) * 0.8;
  }
  if (o.confused) { S.tilt = 0.1; S.bob = -14 * eo(seg(t, L.c2.start - 0.05, L.c2.start + 0.1)); S.squash = spring(t, L.c2.start - 0.02) * 1.3; S.lean = -0.04; }
  if (o.stop) { const k = eback(seg(t, T.c3, T.c3 + 0.2), 1.5), w = Math.sin(t * 9) * 7;
    S.arms = { l: cuArm(-1, k, [-205 + w, 90], 'open', 0, { rot: 0.1 }), r: cuArm(1, k, [205 + w, 90], 'open', 0, { rot: -0.1 }) };
    S.tilt = Math.sin(t * 14) * 0.05; S.lean = -0.03; }
  if (o.slam) { const ts = L.c4.start + 0.02;
    const hy = t < ts - 0.07 ? lerp(120, -60, eo(seg(t, T.c4, ts - 0.07))) : lerp(-60, 175, ei(seg(t, ts - 0.07, ts)));
    S.arms = { r: cuArm(1, 1, [190, hy], 'fist', 0, { rot: -0.2 }) };
    S.lean = 0.06; S.bob = t > ts ? 8 : 0; S.squash = -spring(t, ts, 30, 8) * 1.2; }
  if (o.files) { // evil steeple, then presents the tower of work
    const tl = wordT('c5', 7), k = eo(seg(t, L.c5.start, L.c5.start + 0.35)), p = eback(seg(t, tl + 0.05, tl + 0.35), 1.3);
    const tap = Math.sin(t * 9) * 4 * (1 - p);
    S.arms = { l: cuArm(-1, k, [lerp(-22 + tap, -160, p), lerp(150, 175, p)], 'open', B * 6, { rot: lerp(0.12, -0.3, p), el: [-180, 310] }),
               r: cuArm(1, k, [lerp(22 - tap, 215, p), lerp(145, 120, p)], 'open', B * 6, { rot: lerp(-0.12, 0.4, p), el: [lerp(180, 215, p), 310] }) };
    S.lean = -0.05 + 0.04 * p; S.tilt = -0.05; }
  if (o.who) { S.lean = 0.07; S.tilt = 0.09;
    const k = eback(seg(t, L.c6.start, L.c6.start + 0.3), 1.4);
    S.arms = { l: cuArm(-1, k, [-150, 125], 'open', B * 25, { rot: -0.4 }), r: cuArm(1, k, [150, 125], 'open', B * 25, { rot: 0.45 }) };
    S.bob = -10 * eo(seg(t, L.c6.start - 0.05, L.c6.start + 0.15)); S.squash = spring(t, L.c6.start, 24, 7) * 0.7; }
  if (o.flattered) { const k = eo(seg(t, T.c7 + 0.2, T.c7 + 0.6));
    S.tilt = -0.12 + Math.sin(t * 1.6) * 0.02; S.lean = -0.02;
    S.arms = { l: cuArm(-1, k, [-40, 105], 'open', B * 6, { rot: 0.95, flip: 1, el: [-220, 305] }) }; }
  return { S, s, deskTop };
}
function chefSceneCU(c, t, o, type) {
  c.drawImage(BG.chef, 0, 0);
  const { S, s, deskTop } = chefState(t, o, type);
  S.arms = smoothArms(tt => chefState(tt, o, type).S.arms, t);
  drawPerson(c, 'chef', S);
  if (o.team) emojiPop(c, t, wordT('c1', 6), '🤝', 850, 470, 150, 0.15);
  if (o.confused) emojiPop(c, t, wordT('c2', 0) + 0.05, '😳', 850, 470, 150, 0.15);
  if (o.files) emojiPop(c, t, wordT('c5', 1), '😏', 850, 470, 140, -0.1);
  if (o.who) emojiPop(c, t, wordT('c6', 3), '🤨', 850, 470, 150, 0.15);
  if (o.stunned) { emojiPop(c, t, T.c7 + 0.35, '😶', 850, 470, 150, -0.1); sweat(c, 690, 700, 1.4, seg(t, T.c7 + 0.5, T.c7 + 2.2)); }
  chefDeskCU(c, deskTop, s);
  deskPhone(c, 330, deskTop + 40, 0.9, false, t);
  if (o.files) fileStack(c, 770, deskTop + 30, t, wordT('c5', 7));
}

function mitState(t, o, type) {
  const s = 1.3, ny = 1070;
  const F = mitFace(t, o);
  lipsync(F, 'mit', t, 0.9);
  const B = beat('mit', t);
  const S = Object.assign(F, { x: 540, y: ny, s, lean: 0, tilt: -0.02 + noise1(t * 1.1, 7) * 0.025, bob: 0, t, beat: B, squash: 0 });
  if (o.share) { // hands together ... then split apart on "teilen"
    const k = eo(seg(t, L.k1.start + 0.1, L.k1.start + 0.4)), ws = wordT('k1', 2);
    const sp = eback(seg(t, ws - 0.05, ws + 0.3), 1.3);
    S.arms = { l: cuArm(-1, k, [lerp(-24, -195, sp), lerp(150, 140, sp)], 'open', B * 10, { rot: lerp(0.12, -0.3, sp), el: [lerp(-180, -215, sp), 310] }),
               r: cuArm(1, k, [lerp(24, 195, sp), lerp(145, 140, sp)], 'open', B * 10, { rot: lerp(-0.12, 0.3, sp), el: [lerp(180, 215, sp), 310] }) };
    S.bob = -8 * Math.max(0, Math.sin(clamp(seg(t, L.k1.start, L.k1.start + 0.5)) * Math.PI)); S.tilt = -0.05; }
  if (o.fifty) { // scales ... presents the pot ... karate chop on "durch zwei"
    const tB = wordT('k2', 3), tC = wordT('k2', 10), tZ = wordT('k2', 11);
    const k = eback(seg(t, L.k2.start + 0.1, L.k2.start + 0.4), 1.3) * (1 - eo(seg(t, tB - 0.2, tB))), sw = Math.sin(t * 6) * 26;
    const pres = eback(seg(t, tB - 0.15, tB + 0.15), 1.3) * (1 - eo(seg(t, tC - 0.25, tC - 0.05)));
    const raise = eo(seg(t, tC - 0.25, tC)), chop = ei(seg(t, tZ - 0.1, tZ));
    if (t < tB - 0.2) S.arms = { l: cuArm(-1, k, [-175, 165 + sw], 'open', 0, { rot: -0.25 }), r: cuArm(1, k, [175, 165 - sw], 'open', 0, { rot: 0.25 }) };
    else if (t < tC - 0.25) S.arms = { l: cuArm(-1, pres, [-140, 125], 'open', B * 10, { rot: -0.5 }), r: cuArm(1, pres, [200, 120], 'open', B * 10, { rot: 0.9 }) };
    else S.arms = { r: cuArm(1, 1, [lerp(175, 150, raise), lerp(lerp(150, -60, raise), 150, chop)], 'open', 0, { rot: lerp(0.4, -1.45, raise) }) };
    S.tilt = t < tB - 0.2 ? Math.sin(t * 6) * 0.04 : -0.05; S.bob = 6 * chop * (t < tZ + 0.2 ? 1 : 0); S.squash = -spring(t, tZ, 28, 8) * 0.5; }
  if (o.mimic) { const k = eback(seg(t, T.kx, T.kx + 0.2), 1.5), w = Math.sin(t * 9) * 7;
    S.arms = { l: cuArm(-1, k, [-205 + w, 90], 'open', 0, { rot: 0.1 }), r: cuArm(1, k, [205 + w, 90], 'open', 0, { rot: -0.1 }) };
    S.tilt = Math.sin(t * 14) * 0.07; S.lean = -0.03; S.bob = Math.sin(t * 14) * 3; }
  if (o.keys) { const k = eback(seg(t, L.k3.start + 0.2, L.k3.start + 0.5));
    const tT = wordT('k3', 12), up = eback(seg(t, tT - 0.25, tT + 0.05), 1.5);
    const grab = t > L.k3.start + 0.6 ? (0.5 - 0.5 * Math.cos((t - L.k3.start - 0.6) * 8)) : 0;
    S.arms = { r: cuArm(1, k, [lerp(160, 175, up), lerp(165, -20, up)], up > 0.5 ? 'fist' : 'open', B * 20 * (1 - up) - grab * 8 * (1 - up), { rot: lerp(0.15, -0.1, up), curl: grab * 0.9 * (1 - up) }) };
    S.tilt = lerp(0.06, -0.06, up); S.bob = -8 * up; }
  if (o.lounge) { const k = eback(seg(t, wordT('k4', 5) - 0.15, wordT('k4', 5) + 0.15), 1.3);
    S.arms = { l: cuArm(-1, k, [-205, 105], 'open', B * 8, { rot: -0.35, el: [-215, 310] }), r: cuArm(1, k, [205, 105], 'open', B * 8, { rot: 0.35, el: [215, 310] }) };
    S.bob = -10 * k; S.squash = spring(t, wordT('k4', 5), 24, 7) * 0.5; }
  if (o.sick) { const tg = wordT('k5', 0), tk = wordT('k5', 3), tc = wordT('k5', 8);
    const kc = eo(seg(t, L.k5.start - 0.15, L.k5.start + 0.1)) * (1 - eo(seg(t, tg - 0.1, tg + 0.15)));
    const hk = eo(seg(t, tk - 0.2, tk + 0.1)) * (1 - eo(seg(t, tc - 0.25, tc)));
    const kt = eback(seg(t, tc - 0.1, tc + 0.2), 1.3);
    const cough = t < tg ? Math.max(0, Math.sin((t - L.k5.start) * 11)) : 0;
    if (kc > 0.02) S.arms = { r: cuArm(1, kc, [10, 40], 'fist', 0, { rot: -0.4, el: [175, 290] }) };
    else if (hk > 0.02) S.arms = { l: cuArm(-1, hk, [-40, -290], 'open', 0, { rot: 1.4, flip: 1, el: [-200, 120] }) }; // back of hand on forehead
    else if (t >= tc - 0.1) S.arms = { l: cuArm(-1, kt, [-150, 120], 'open', B * 18, { rot: -0.4 }), r: cuArm(1, kt, [150, 120], 'open', B * 18, { rot: 0.4 }) };
    S.bob = 10 * cough; S.squash = -0.35 * cough; S.lean = 0.04 * cough;
    S.tilt = t < tc - 0.15 && t > tk - 0.2 ? -0.16 : (t < tg ? 0.02 : -0.04); }
  if (o.calm2) { S.tilt = -0.08; S.lean = -0.03;
    const k = eo(seg(t, L.k5.start + 0.1, L.k5.start + 0.5));
    S.arms = { r: cuArm(1, k, [155, 195], 'open', B * 14, { rot: -0.15 + Math.sin(t * 3) * 0.1 }) }; }
  if (o.roster) { const t1 = wordT('k6', 1), ti = wordT('k6', 9);
    const up = eback(seg(t, t1 - 0.3, t1 + 0.0), 1.5) * (1 - eio(seg(t, ti - 0.3, ti)));
    const inn = eo(seg(t, ti - 0.2, ti + 0.15)), sw = Math.sin(t * 2.2) * 6 * inn;
    if (inn < 0.05) S.arms = { r: cuArm(1, up, [175, 30], 'fist', 0, { rot: -0.1 }) };
    else { // copies the chef's opening gesture: open hand + fist pump on "Team!"
      const tw = wordT('k6', 13), pump = eback(seg(t, tw - 0.2, tw + 0.05), 1.6);
      S.arms = { l: cuArm(-1, inn, [-175, 130], 'open', 0, { rot: -0.25 }),
                 r: cuArm(1, inn, [lerp(185, 205, pump), lerp(170, -70, pump)], 'fist', 0, { rot: -0.2 }) };
      S.bob = -14 * pump - 8 * inn; S.lean = -0.04 * inn; S.squash = spring(t, tw, 26, 6) * 0.8 - 0.25 * inn * (1 - pump); }
    if (inn <= 0.05) S.bob = -6 * up;
    S.tilt = inn > 0.05 ? 0.06 : 0.04; }
  if (o.congrats) { const tw = wordT('k6', 1);
    const kp = eo(seg(t, L.k6.start, L.k6.start + 0.25)) * (1 - eo(seg(t, tw - 0.2, tw)));
    const kc = eo(seg(t, tw - 0.15, tw + 0.05)), gap = 34 + 40 * Math.abs(Math.sin((t - tw) * 11));
    const tM = wordT('k6', 5), tO = wordT('k6', 11);
    const km = eback(seg(t, tM - 0.15, tM + 0.15), 1.3), kg = eo(seg(t, wordT('k6', 7) - 0.15, wordT('k6', 7) + 0.1));
    const ko = eback(seg(t, tO - 0.2, tO + 0.1), 1.4);
    if (t < tw - 0.1) S.arms = { l: cuArm(-1, kp, [-170, 130], 'point', 0, { rot: -0.3, flip: 1 }) };
    else if (t > tO - 0.25) S.arms = { l: cuArm(-1, ko, [-205, 150], 'open', 0, { rot: -0.5 }), r: cuArm(1, ko, [215, 135], 'open', 0, { rot: 0.7 }) }; // ta-daa
    else if (t > tM - 0.2) S.arms = { r: cuArm(1, km, [lerp(185, 150, kg), lerp(-60, 150, kg)], 'open', 0, { rot: lerp(0.1, 1.45, kg) }), // MEHR (up high) -> gleich (flat)
                                      l: cuArm(-1, kg, [-150, 150], 'open', 0, { rot: -1.45 }) };
    else S.arms = { l: cuArm(-1, kc, [-gap, 150], 'open', 0, { rot: 0.12, el: [-180, 310] }), r: cuArm(1, kc, [gap, 145], 'open', 0, { rot: -0.12, el: [180, 310] }) };
    S.bob = t < tM - 0.2 ? -6 * kc * Math.abs(Math.sin((t - tw) * 11)) : -8 * ko; }
  return { S, s, deskTop: ny + 182 * s };
}
function mitSceneCU(c, t, o, type) {
  c.drawImage(BG.mit, 0, 0);
  const { S, s, deskTop } = mitState(t, o, type);
  S.arms = smoothArms(tt => mitState(tt, o, type).S.arms, t);
  drawPerson(c, 'mit', S);
  mitDeskCU(c, deskTop, s);
  if (o.share) emojiPop(c, t, wordT('k1', 7), '💰', 850, 470, 150, 0.15);
  if (o.fifty) { emojiPop(c, t, wordT('k2', 2), '⚖️', 850, 470, 150, -0.1);
    if (t > wordT('k2', 3) - 0.3) moneyPot(c, 790, deskTop + 6, t, wordT('k2', 3), wordT('k2', 4), wordT('k2', 11)); }
  if (o.mimic) emojiPop(c, t, wordT('kx', 1), '😝', 850, 470, 150, 0.12);
  if (o.keys) { if (t < wordT('k3', 9)) porschePop(c, t, wordT('k3', 1), 815, 500); if (t < wordT('k3', 9)) {} else emojiPop(c, t, wordT('k3', 12) + 0.1, '🚆', 850, 470, 150, 0.1); }
  if (o.keys && t > wordT('k3', 12) - 0.3) ticket(c, S, t, wordT('k3', 12));
  if (o.lounge) emojiPop(c, t, wordT('k4', 5), '🛋️', 850, 470, 150, 0.12);
  if (o.sick) { emojiPop(c, t, wordT('k5', 7), '🤒', 850, 470, 150, 0.12); if (t < wordT('k5', 0)) coughPuffs(c, t, L.k5.start); }
  if (o.calm2) emojiPop(c, t, wordT('k5', 5), '😎', 850, 470, 150, 0.12);
  if (o.roster) { const ti = wordT('k6', 9); if (t > wordT('k6', 1) - 0.3 && t < ti) roster(c, S, t, wordT('k6', 1), ti);
    emojiPop(c, t, wordT('k6', 9), '🎭', 850, 470, 150, -0.1); emojiPop(c, t, wordT('k6', 13), '🤝', 760, 560, 130, 0.15); }
  if (o.congrats) { emojiPop(c, t, wordT('k6', 1), '🎉', 850, 470, 160, -0.15); confetti(c, t, wordT('k6', 1));
    if (t > wordT('k6', 11) - 0.3) fruitBasket(c, 820, deskTop + 8, t, wordT('k6', 11)); }
}
function porschePop(c, t, t0, x, y) { // classic 911 side view (no logo)
  const d = t - t0; if (d < 0) return;
  const k = eback(seg(d, 0, 0.25), 2.0), drive = Math.sin(d * 18) * 1.5;
  c.save(); c.translate(x - 30 * eo(seg(d, 0, 0.3)), y + drive); c.scale(k, k); c.rotate(-0.04);
  // speed lines
  c.strokeStyle = 'rgba(255,255,255,0.9)'; c.lineWidth = 6; c.lineCap = 'round';
  for (const [yy, l] of [[-60, 40], [-38, 55], [-18, 35]]) { c.beginPath(); c.moveTo(138, yy); c.lineTo(138 + l, yy); c.stroke(); }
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
function roster(c, S, t, t0, t1) { // Dienstplan: CHEF in every slot
  const h = S.arms.r.h, x = S.x + h[0] * S.s + 25, y = S.y + h[1] * S.s - 125;
  const k = 0.85 * eback(seg(t, t0 - 0.3, t0), 1.8) * (1 - ei(seg(t, t1 - 0.25, t1)));
  c.save(); c.translate(x, y); c.rotate(-0.07 + Math.sin(t * 4) * 0.02); c.scale(k, k);
  c.fillStyle = INK; rr(c, -160, -150, 320, 300, 16); c.fill();
  c.fillStyle = '#FFFDF5'; rr(c, -153, -143, 306, 286, 12); c.fill();
  c.fillStyle = '#5EF0C8'; rr(c, -153, -143, 306, 52, [12, 12, 0, 0]); c.fill();
  c.fillStyle = '#111'; c.font = '700 30px DejaVuB'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('DIENSTPLAN', 0, -116);
  const rows = [['FRÜH', 'CHEF'], ['SPÄT', 'CHEF'], ['SA/SO', 'CHEF'], ['KEVIN', '🤒']];
  rows.forEach(([a, b], i) => { const ta = wordT('k6', [1, 2, 3, 8][i]) - 0.05, yy = -60 + i * 52, shown = t > ta;
    c.strokeStyle = '#D6D0C4'; c.lineWidth = 2; c.beginPath(); c.moveTo(-140, yy + 26); c.lineTo(140, yy + 26); c.stroke();
    c.fillStyle = '#555'; c.font = '700 24px DejaVuB'; c.textAlign = 'left'; c.fillText(a, -138, yy);
    if (shown) { const kk = eback(seg(t, ta, ta + 0.15), 2);
      c.save(); c.translate(70, yy); c.scale(kk, kk); c.textAlign = 'center';
      if (b === '🤒') { c.font = '36px "Noto Color Emoji"'; c.fillText(b, 0, 0); }
      else { c.fillStyle = '#E03131'; c.font = '700 32px DejaVuB'; c.fillText(b, 0, 2); }
      c.restore(); } });
  c.restore();
}
function bundle(c, x, y, w, h, label, rot = 0) {
  c.save(); c.translate(x, y); c.rotate(rot);
  c.fillStyle = INK; rr(c, -w / 2 - 5, -h / 2 - 5, w + 10, h + 10, 8); c.fill();
  c.fillStyle = '#8FD19E'; rr(c, -w / 2, -h / 2, w, h, 6); c.fill();
  c.fillStyle = '#6BB57E'; for (let i = 1; i < Math.min(6, h / 7); i++) c.fillRect(-w / 2, -h / 2 + i * 7, w, 2);
  c.fillStyle = '#F4E3A1'; c.fillRect(-11, -h / 2, 22, h);
  if (label) { c.fillStyle = '#1B4D2B'; c.font = `700 ${Math.max(14, Math.min(24, h * 0.5))}px DejaVuB`; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillStyle = 'rgba(255,255,255,0.85)'; const tw = c.measureText(label).width + 10; rr(c, -tw / 2, -12, tw, 24, 5); c.fill();
    c.fillStyle = '#1B4D2B'; c.fillText(label, 0, 1); }
  c.restore();
}
function moneyPot(c, x, base, t, tBig, tSmall, tSplit) { // Chef's fat salary + Kevin's tiny one -> pot -> "durch zwei"
  const kp = eback(seg(t, tBig - 0.3, tBig), 1.6);
  // flying bundles (before split)
  if (t < tSplit) {
    const fb = seg(t, tBig, tBig + 0.45), fs = seg(t, tSmall + 0.15, tSmall + 0.75);
    if (fb < 1) bundle(c, lerp(x + 60, x, fb), lerp(base - 760, base - 120, fb * fb), 170, 90, 'CHEF', 0.25 - fb * 0.25);
    if (t > tSmall && fs < 1) bundle(c, lerp(x - 40, x, fs), lerp(base - 700, base - 110, fs * fs), 50, 18, '', 0.4 + fs * 2);
  }
  // two equal halves pop out on the split
  if (t >= tSplit - 0.02) { const ks = eback(seg(t, tSplit, tSplit + 0.25), 2);
    for (const sd of [-1, 1]) bundle(c, x + sd * 72 * ks, base - 150 - 40 * ks, 120 * ks, 56 * ks, '50 %', sd * 0.15); }
  // the pot
  c.save(); c.translate(x, base); c.scale(kp, kp);
  c.fillStyle = INK; rr(c, -112, -112, 224, 112, 22); c.fill(); rr(c, -128, -120, 256, 22, 11); c.fill();
  c.fillStyle = '#9AA3AD'; rr(c, -105, -104, 210, 98, 18); c.fill();
  c.fillStyle = '#C3CAD2'; rr(c, -121, -114, 242, 12, 6); c.fill(); c.fillStyle = 'rgba(255,255,255,0.35)'; c.fillRect(-80, -92, 18, 70);
  c.fillStyle = INK; rr(c, -150, -96, 34, 16, 8); c.fill(); rr(c, 116, -96, 34, 16, 8); c.fill();
  c.fillStyle = '#1B1F24'; c.font = '700 26px DejaVuB'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('GEHÄLTER', 0, -55);
  c.restore();
}
function ticket(c, S, t, t0) { // Deutschlandticket held up in Kevin's right hand
  const h = S.arms.r.h, x = S.x + h[0] * S.s, y = S.y + h[1] * S.s - 85;
  const k = eback(seg(t, t0 - 0.2, t0 + 0.1), 1.8);
  c.save(); c.translate(x, y); c.rotate(-0.12 + Math.sin(t * 5) * 0.04); c.scale(k, k);
  c.fillStyle = INK; rr(c, -96, -62, 192, 124, 14); c.fill();
  c.fillStyle = '#E03131'; rr(c, -90, -56, 180, 112, 10); c.fill();
  c.fillStyle = '#FFFFFF'; rr(c, -78, -40, 60, 60, 8); c.fill();
  c.fillStyle = '#E03131'; c.font = '700 44px DejaVuB'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('D', -48, -9);
  c.fillStyle = '#FFFFFF'; c.font = '700 54px DejaVuB'; c.fillText('63€', 42, -10);
  c.font = '700 15px DejaVuB'; c.fillText('DEUTSCHLANDTICKET', 0, 38);
  c.restore();
}
function coughPuffs(c, t, t0) {
  for (let i = 0; i < 3; i++) { const d = t - t0 - 0.15 - i * 0.42; if (d < 0 || d > 0.7) continue;
    const k = d / 0.7; c.save(); c.globalAlpha = 0.85 * (1 - k); c.fillStyle = '#FFFFFF'; c.strokeStyle = INK; c.lineWidth = 4;
    for (const [dx, dy, r] of [[0, 0, 22], [26, -14, 17], [18, 18, 15]]) { c.beginPath(); c.arc(470 - 160 * k + dx, 980 - 40 * k + dy, r * (0.6 + k), 0, 7); c.fill(); c.stroke(); }
    c.restore(); }
}
function fruitBasket(c, x, base, t, t0) { // the "reward": a sad little fruit basket drops on the desk
  const d = t - t0, fall = ei(seg(d, -0.25, 0)), sq = d > 0 ? spring(t, t0, 30, 9) * 0.25 : 0;
  const y = lerp(base - 600, base, fall);
  c.save(); c.translate(x, y); c.scale(1 + sq, 1 - sq);
  c.font = '64px "Noto Color Emoji"'; c.textAlign = 'center'; c.textBaseline = 'middle';
  for (const [em, dx, dy, r] of [['🍌', -38, -92, -0.4], ['🍎', 30, -88, 0.1], ['🍇', -2, -112, 0.2], ['🍐', 62, -66, 0.3], ['🍊', -66, -64, 0]]) {
    c.save(); c.translate(dx, dy); c.rotate(r); c.fillText(em, 0, 0); c.restore(); }
  c.fillStyle = INK; c.beginPath(); c.moveTo(-112, -72); c.lineTo(112, -72); c.lineTo(88, 0); c.lineTo(-88, 0); c.closePath(); c.fill();
  c.fillStyle = '#C08A4E'; c.beginPath(); c.moveTo(-104, -66); c.lineTo(104, -66); c.lineTo(83, -6); c.lineTo(-83, -6); c.closePath(); c.fill();
  c.strokeStyle = '#8C5A2B'; c.lineWidth = 5; for (let i = -3; i <= 3; i++) { c.beginPath(); c.moveTo(i * 28, -64); c.lineTo(i * 23, -8); c.stroke(); }
  c.beginPath(); c.moveTo(-98, -44); c.lineTo(98, -44); c.moveTo(-90, -24); c.lineTo(90, -24); c.stroke();
  c.strokeStyle = INK; c.lineWidth = 10; c.beginPath(); c.ellipse(0, -72, 96, 118, 0, Math.PI * 1.06, Math.PI * 1.94); c.stroke();
  c.strokeStyle = '#C08A4E'; c.lineWidth = 5; c.stroke();
  c.fillStyle = '#E03131'; rr(c, 40, -60, 64, 34, 6); c.fill(); c.fillStyle = '#FFF'; c.font = '700 22px DejaVuB'; c.fillText('-30%', 72, -42);
  c.restore();
}

function chefPhone(c, t) {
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
    F.mouth = { open: 0.1, smile: 0.1, smirk: 0, wide: 0.5, tall: 30 };
    lipsync(F, 'chef', t, 0.55);
  }
  const S = Object.assign(F, { t, x: 540, y: 1310, s: 1.85, tilt: lerp(lerp(0, 0.08, look), -0.1, meek), lean: 0,
    bob: -12 * eo(seg(d, 0, 0.2)) + 16 * meek + Math.sin(t * 40) * 2 * meek, beat: beat('chef', t) * 0.4 });
  drawPerson(c, 'chef', S);
  sweat(c, 540 + 170, 1310 - 330 * 1.0, 1.4, seg(d, 0.6, 1.8));
  chefDeskCU(c, 1440, 1.85);
  deskPhone(c, 540, 1560, 1.55, t >= TL.ring && t < pick, t, t >= pick);
  if (t >= L.c7.start) emojiPop(c, t, wordT('c7', 1), '😰', 880, 430, 140, 0.15);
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
    chefY = standY; CF.brow = 0.9; CF.red = 0.5; CF.px = 1;
    const p = 1 - eo(seg(t, T.walk, T.walk + 0.6));
    cArms = { r: { h: [lerp(170, 290, p), lerp(380, -170, p)], kind: p > 0.5 ? 'point' : 'fist', bend: 1 }, l: { h: [-170, 380], kind: 'fist', bend: -1 } };
  }
  lipsync(CF, 'chef', t, 1.1);
  const [sx, sy] = o.fired ? shake(t, L.c5.start, 14, 0.45) : [0, 0];
  chair(c, 255, 1090, 0.8);
  drawPerson(c, 'chef', Object.assign(CF, { x: 255 + sx, y: chefY + sy, s: 0.8, arms: cArms, lean: o.fired ? 0.04 : 0, t, beat: beat('chef', t) }));
  if (o.fired) emojiPop(c, t, L.c5.start, '💢', 420, 660, 120);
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
    const tArrive = L.k7.start - 0.12;
    const k = seg(t, T.walk, tArrive);
    ex = lerp(620, 990, eio(k));
    if (t < tArrive) { MF.turn = 0.5; MF.px = 1; dir = 1; walk = (t - T.walk) * 12; amp = 0.6;
      mArms.l = { h: [-150 + Math.sin(walk) * 55, 395], kind: 'relaxed', bend: -1, flip: 1 }; mArms.r = { h: [150 - Math.sin(walk) * 55, 395], kind: 'relaxed', bend: 1, flip: -1 }; }
    else { MF.mouth.smile = 0.7; MF.mouth.smirk = 0.5; MF.raiseR = 10; }   // turns back at the door
  }
  lipsync(MF, 'mit', t, 0.9);
  drawPerson(c, 'mit', Object.assign(MF, { x: ex, y: 726, s: 0.82, arms: mArms, t, beat: beat('mit', t), legs: { walk, amp, dir }, bob: amp ? -Math.abs(Math.sin(walk)) * 10 : 0 }));
  c.fillStyle = '#7E5A3E'; c.fillRect(1068, 560, 30, 900);
}

// ================================================================== OVERLAYS
const PUNCH = new Set(['TEAM!', 'GEHALT.', 'FIFTY-FIFTY.', 'TOPF,', 'ZWEI.', 'NICHT!', 'PORSCHE', 'DEUTSCHLANDTICKET.', 'KEVIN!', 'ARBEIT!', 'KRANK.', 'EIN?!', 'TEAMLEITER!', 'WOCHENENDE,', 'EINGETRAGEN.']);
function captions(c, t) {
  if (t < 0 || t >= TL.loop) return;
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

function ctaOverlay(c, t) {
  const t0 = L.k6.end + 1.3, d = t - t0;
  if (d < 0 || t >= TL.loop) return;
  const k = eback(seg(d, 0, 0.25), 2);
  c.save(); c.translate(540, 1120); c.scale(k, k);
  c.font = '900 50px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle';
  const txt = '💬 MARKIER DEINEN CHEF', tw = c.measureText(txt).width + 80;
  c.fillStyle = 'rgba(12,12,16,0.92)'; rr(c, -tw / 2, -50, tw, 100, 50); c.fill();
  c.fillStyle = '#fff'; c.fillText(txt, 0, 2); c.restore();
  const k2 = eback(seg(d, 0.35, 0.6), 2.2), tap = d > 0.8 ? Math.max(0, Math.sin((d - 0.8) * 7)) : 0;
  c.save(); c.translate(540, 1255); c.scale(k2 * (1 - 0.06 * tap), k2 * (1 - 0.06 * tap));
  c.font = '900 50px Inter'; c.textAlign = 'left'; c.textBaseline = 'middle';
  const ft = 'FOLGEN', bw = c.measureText(ft).width + 190;
  c.fillStyle = '#FE2C55'; rr(c, -bw / 2, -52, bw, 104, 52); c.fill();
  c.fillStyle = '#fff'; ell(c, -bw / 2 + 62, 0, 38, 38); c.fill();
  c.strokeStyle = '#FE2C55'; c.lineWidth = 12; c.lineCap = 'round';
  c.beginPath(); c.moveTo(-bw / 2 + 42, 0); c.lineTo(-bw / 2 + 82, 0); c.moveTo(-bw / 2 + 62, -20); c.lineTo(-bw / 2 + 62, 20); c.stroke();
  c.fillStyle = '#fff'; c.fillText(ft, -bw / 2 + 124, 3); c.restore();
}

function titleCard(c, t) {
  if (t > T.freeze) return;
  const k = eio(seg(t, 1.9, 2.3));
  const pop = eback(seg(t, 0.0, 0.3), 2);
  const y = lerp(410, 318, k), fs = lerp(62, 40, k);
  c.save(); c.translate(540, y); c.scale(pop, pop); c.rotate(lerp(-0.03, 0, k));
  c.font = `900 ${fs}px Unbounded`; c.textAlign = 'center'; c.textBaseline = 'middle';
  const ls = ['POV: DU NIMMST', 'DEINEN CHEF', 'BEIM WORT'], cols = ['#fff', '#FFE14D', '#FFE14D'];
  const lh = fs * 1.18, hh = lh * ls.length;
  const w = Math.max(...ls.map(l => c.measureText(l).width)) + fs * 0.9;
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
  const lines = ['SAG NIEMALS', '„WIR SIND', 'EIN TEAM.“'];
  const cols = ['#FFFFFF', '#FFE14D', '#FFE14D'];
  const pop = eback(seg(d, 0.1, 0.32), 2.6);
  c.save(); c.translate(540, 400); c.rotate(-0.045); c.scale(pop, pop);
  c.textAlign = 'center'; c.textBaseline = 'middle';
  const fs = 100, lh = 128;
  c.font = `900 ${fs}px Unbounded`;
  const w = Math.max(...lines.map(l => c.measureText(l).width)) + 90;
  c.fillStyle = 'rgba(12,12,16,0.88)'; rr(c, -w / 2, -lh * 1.5 - 40, w, lh * 3 + 80, 34); c.fill();
  c.fillStyle = '#E0312B'; rr(c, -w / 2, -lh * 1.5 - 40, w, 16, 8); c.fill();
  lines.forEach((l, i) => { const y = (i - 1) * lh + 6;
    c.lineJoin = 'round'; c.lineWidth = 18; c.strokeStyle = '#000'; c.strokeText(l, 0, y); c.fillStyle = cols[i]; c.fillText(l, 0, y); });
  c.restore();
  // comment bait
  const k = eo(seg(d, 0.45, 0.7));
  c.save(); c.globalAlpha = k; c.translate(540, 1240 + (1 - k) * 30);
  c.font = '900 52px Inter'; c.textAlign = 'center'; c.textBaseline = 'middle';
  const txt = '💬 MARKIER DEINEN CHEF';
  const tw = c.measureText(txt).width + 80; c.fillStyle = 'rgba(12,12,16,0.92)'; rr(c, -tw / 2, -52, tw, 104, 52); c.fill();
  c.fillStyle = '#fff'; c.fillText(txt, 0, 2);
  c.restore();
  // follow button "+"
  const k2 = eback(seg(d, 0.9, 1.15), 2.2), tap = d > 1.4 ? Math.max(0, Math.sin((d - 1.4) * 7)) : 0;
  c.save(); c.translate(540, 1420); c.scale(k2 * (1 - 0.06 * tap), k2 * (1 - 0.06 * tap));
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
    c.save(); c.globalAlpha = a; c.translate(px + 55, 1420 + 205 + 30 * (1 - tap) + (1 - a) * 60); c.scale(1.7, 1.7);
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
  else if (type === 'chefPhone') chefPhone(c, t);
}

function camFor(t, sh) {
  const [a, b, type, o] = sh;
  const d = t - a;
  let z = 1, cx = W / 2, cy = H / 2;
  const [hx, hy] = handheld(t, 5); cx += hx; cy += hy;
  if (o.team) { z = 1.03 + Math.max(d, 0) * 0.01; }
  else if (o.who) { z = lerp(1.03, 1.14, eo(seg(d, 0, 0.25))); cy -= 40; }
  else if (o.stunned) { z = 1.03 + eio(seg(d, 0, 2.5)) * 0.08; cy -= 40 * eio(seg(d, 0, 2.5)); }
  else if (o.flattered) { z = 1.04 + eio(seg(d, 0, 2.5)) * 0.06; cy -= 30 * eio(seg(d, 0, 2.5)); }
  else if (o.lounge) { z = 1.03; }
  else if (o.family) { z = 1.0 + d * 0.025; }
  else if (o.papa) { z = 1.02 + eio(seg(d, 0, 1.6)) * 0.22; cy -= 90 * eio(seg(d, 0, 1.6)); }   // slow awkward push-in
  else if (o.confused) { z = lerp(1.03, 1.12, eo(seg(t, L.c2.start - 0.05, L.c2.start + 0.12))); cy -= 40; }
  else if (o.mama) { z = lerp(1.0, 1.2, eo(seg(d, 0, 0.15))); cy -= 70; }
  else if (type === 'chefMCU') { z = 1.0 + d * 0.025; }
  else if (type === 'mitCU') { z = 1.02 + d * 0.02; cy -= 20; }
  else if (type === 'mitECU') { z = 1.0 + d * 0.05; cy -= 40; }
  else if (type === 'wide') { z = o.fired ? 1.04 : 1.0; cx = o.door ? lerp(520, 640, eio(seg(t, T.walk, L.k7.start))) : 520; }
  else if (type === 'chefPhone') { z = 1.0 + eio(seg(d, 0, 2.2)) * 0.12; cy += 60 * eio(seg(d, 0.4, 1.4)); }
  if (o.slam) { const [sx, sy] = shake(t, L.c4.start + 0.02, 24, 0.4); cx += sx; cy += sy; }
  if (o.files) { const [sx, sy] = shake(t, wordT('c5', 7), 20, 0.45); cx += sx; cy += sy; }
  if (o.fired) { const [sx, sy] = shake(t, L.c5.start, 16, 0.5); cx += sx; cy += sy; z += 0.05 * eo(seg(t, L.c5.start - 0.05, L.c5.start + 0.2)); }
  if (type === 'chefPhone') { const [sx, sy] = shake(t, TL.ring, 6, 0.3); cx += sx; cy += sy; }
  z = Math.max(z, 1.035);
  const hw = W / (2 * z), hh = H / (2 * z);
  cx = clamp(cx, hw, W - hw); cy = clamp(cy, hh, H - hh);
  return [cx, cy, z];
}

function renderFrame(fi) {
  const t0 = fi / FPS;
  const looping = t0 >= TL.loop;
  const t = looping ? t0 - END : t0;
  const frozen = false;
  const tt = t;
  const sh = looping ? SHOTS[0] : (SHOTS.find(s => tt >= s[0] && tt < s[1]) || SHOTS[SHOTS.length - 1]);
  ctx.save();
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  let [cx, cy, z] = camFor(tt, sh);
  if (frozen) { const d = t - T.freeze; z *= 1 + 0.06 * eo(seg(d, 0, 1)); }
  withCam(ctx, cx, cy, z, () => renderShot(ctx, tt, sh));
  if (frozen) { ctx.fillStyle = 'rgba(20,20,30,0.25)'; ctx.fillRect(0, 0, W, H); }
  vignette(ctx, frozen ? 0.55 : 0.35);
  if (sh[3].who || sh[3].confused) {
    const d = tt - sh[0];
    ctx.save(); ctx.globalAlpha = 0.16 * (1 - seg(d, 0.25, 0.7)); ctx.strokeStyle = '#000'; ctx.lineWidth = 6;
    for (let i = 0; i < 40; i++) { const a = i / 40 * Math.PI * 2 + hash(i) * 0.1; ctx.beginPath(); ctx.moveTo(540 + Math.cos(a) * 1500, 900 + Math.sin(a) * 1500); ctx.lineTo(540 + Math.cos(a) * (620 + hash(i + 4) * 120), 900 + Math.sin(a) * (620 + hash(i + 4) * 120)); ctx.stroke(); }
    ctx.restore();
  }
  titleCard(ctx, t);
  captions(ctx, t0);
  if (!looping) ctaOverlay(ctx, t0);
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
