// "Kindness chain" – seamless 24s loop, 1080x1920
const W = 1080, H = 1920, T = 52.5, GY = 1250, LOOP = 2520;
const LABEL = "🔁 Hast du den Anfang gefunden?";
const COL = {
  girl: '#FF5C8A', grandpa: '#FFB547', homeless: '#5EF0A0', biz: '#5CC8FF',
  courier: '#FF8A3D', nurse: '#3FF0DC', woman: '#B98CFF', umb: '#FFD23F'
};
const GREY_FILL = '#524C74', GREY_LINE = '#1B1832', LIT_FILL = '#FBF8FF';

// ---------- utils ----------
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, k) => a + (b - a) * k;
const sm = k => k * k * (3 - 2 * k);
const ss = (t, a, b) => sm(clamp((t - a) / (b - a)));
const lin = (t, a, b) => clamp((t - a) / (b - a));
const easeIn = k => k * k * k;
const easeOut = k => 1 - Math.pow(1 - k, 3);
const qf = f => Math.max(1, Math.round(f * T)) / T;             // loop-safe frequency
const wave = (t, f, ph = 0) => Math.sin(2 * Math.PI * qf(f) * t + ph);
function hex2rgb(h) { const n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
function mix(a, b, k) { const A = hex2rgb(a), B = hex2rgb(b); return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], k))).join(',')})`; }
function rgba(h, a) { const A = hex2rgb(h); return `rgba(${A[0]},${A[1]},${A[2]},${a})`; }
function rnd(seed) { let s = seed * 9301 + 49297; return () => { s = (s * 9301 + 49297) % 233280; return s / 233280; }; }
// piecewise eased keyframes [[t,v],...]
function kf(t, keys, ease = sm) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    if (t <= keys[i][0]) { const [t0, v0] = keys[i - 1], [t1, v1] = keys[i]; return lerp(v0, v1, ease((t - t0) / (t1 - t0))); }
  }
  return keys[keys.length - 1][1];
}
const kl = (t, keys) => kf(t, keys, k => k);

// monotone cubic periodic spline for camera
function makeSpline(keys, period, offset) {
  const ext = [];
  for (let c = -1; c <= 1; c++) for (const [t, v] of keys) ext.push([t + c * period, v + c * offset]);
  const n = ext.length, d = [], m = [];
  for (let i = 0; i < n - 1; i++) d.push((ext[i + 1][1] - ext[i][1]) / (ext[i + 1][0] - ext[i][0]));
  for (let i = 0; i < n; i++) {
    if (i === 0) m.push(d[0]); else if (i === n - 1) m.push(d[n - 2]);
    else m.push(d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2);
  }
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = 0; m[i + 1] = 0; continue; }
    const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b;
    if (s > 9) { const tau = 3 / Math.sqrt(s); m[i] = tau * a * d[i]; m[i + 1] = tau * b * d[i]; }
  }
  return t => {
    let i = 0; while (i < n - 2 && t > ext[i + 1][0]) i++;
    const [t0, v0] = ext[i], [t1, v1] = ext[i + 1], h = t1 - t0, u = (t - t0) / h;
    const h00 = 2 * u * u * u - 3 * u * u + 1, h10 = u * u * u - 2 * u * u + u, h01 = -2 * u * u * u + 3 * u * u, h11 = u * u * u - u * u;
    return h00 * v0 + h10 * h * m[i] + h01 * v1 + h11 * h * m[i + 1];
  };
}

// ---------- canvas / camera ----------
const cv = document.getElementById('c');
cv.width = W; cv.height = H;
let ctx = cv.getContext('2d');
const RC = document.createElement('canvas'); RC.width = W; RC.height = H; const RCTX = RC.getContext('2d');
let MIRROR = false, GHOST = false;
let CAM = { x: 0, y: 1010, z: 1.12 };
const SY0 = 1150;           // screen y of camera center
const sx = wx => (wx - CAM.x) * CAM.z + W / 2;
const sy = wy => (wy - CAM.y) * CAM.z + SY0;
function worldTransform() { if (MIRROR) ctx.setTransform(CAM.z, 0, 0, -CAM.z, W / 2 - CAM.x * CAM.z, SY0 + (2 * GY - CAM.y) * CAM.z); else ctx.setTransform(CAM.z, 0, 0, CAM.z, W / 2 - CAM.x * CAM.z, SY0 - CAM.y * CAM.z); }
function screenTransform() { ctx.setTransform(1, 0, 0, 1, 0, 0); }

// ---------- bus ----------
const BUS_GY = GY - 34;
function busX(t) {
  if (t < 13.9 || t > 23.2) return null;
  if (t < 15.0) return lerp(1900, 3250, easeOut(lin(t, 13.9, 15.0)));
  if (t < 15.45) return 3250;
  if (t < 18.15) return lerp(3250, 5010, (1 - Math.cos(Math.PI * lin(t, 15.45, 18.15))) / 2);
  if (t < 21.3) return 5010;
  return lerp(5010, 6900, easeIn(lin(t, 21.3, 23.2)));
}
function busAccel(t) { const e = 0.04; const a = busX(t - e), b = busX(t), c = busX(t + e); if (a == null || b == null || c == null) return 0; return (a - 2 * b + c) / (e * e); }
function busDoor(t) { // 0 closed, 1 open
  return Math.max(kf(t, [[14.95, 0], [15.05, 1], [15.35, 1], [15.45, 0]]), kf(t, [[18.2, 0], [18.32, 1], [19.0, 1], [19.15, 0]]));
}

// ---------- camera keys ----------
let camSpline;
function buildCam() {
  const keys = [[0, 20], [1.5, 75], [3.3, 830], [4.3, 880], [5.4, 1150], [6.45, 1400], [7.4, 1440], [8.25, 1930], [9.1, 2400],
  [10.0, 2500], [11.2, 2590], [11.7, 2630], [12.6, 3130], [13.4, 3210], [14.3, 3300], [15.1, 3540]];
  for (const tt of [15.8, 16.4, 17.0, 17.5]) keys.push([tt, busX(tt) - 40]);
  keys.push([18.2, 5560], [21, 5595]);
  camSpline = makeSpline(keys, T, LOOP);
}
function camera(t) {
  const z0 = 1.42;
  const zb = kf(t, [[15.6, 0], [16.2, 1], [17.55, 1], [18.15, 0]]);
  CAM.x = camSpline(t);
  CAM.z = z0 + 0.2 * zb;
  CAM.y = 1050 - 110 * zb;
}

// ---------- figure rig ----------
const L = { th: 72, sh: 70, torso: 96, ua: 56, fa: 52, hr: 31, neck: 10 };
function dv(a, dir) { return [Math.sin(a) * dir, Math.cos(a)]; }
function ik(sx0, sy0, tx, ty, l1, l2, dir, bend) {
  let fx = (tx - sx0) * dir, fy = ty - sy0; let d = Math.hypot(fx, fy); const maxd = (l1 + l2) * 0.999;
  if (d > maxd) { fx *= maxd / d; fy *= maxd / d; d = maxd; }
  d = Math.max(d, 1);
  const base = Math.atan2(fx, fy);
  const al = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1));
  const be = Math.acos(clamp((l2 * l2 + d * d - l1 * l1) / (2 * l2 * d), -1, 1));
  const sh = base + bend * al; const fa = base - bend * be;
  return [sh, fa - sh];
}
function walkPose(ph, amp, run = 0) {
  const A = (0.42 + run * 0.25) * amp;
  const a = Math.sin(ph) * A;
  const kb = p => (0.15 + Math.max(0, Math.sin(p + 0.6)) * (0.7 + run * 0.6)) * amp;
  return {
    legs: [[a, kb(ph)], [-a, kb(ph + Math.PI)]],
    arms: [[-a * (0.9 + run * 0.4), (0.25 + run * 1.1) * Math.max(amp, 0.3)], [a * (0.9 + run * 0.4), (0.25 + run * 1.1) * Math.max(amp, 0.3)]],
    lean: (0.04 + run * 0.22) * amp, bob: Math.abs(Math.cos(ph)) * 4 * amp
  };
}
const STAND = { legs: [[0.06, 0.05], [-0.06, 0.05]], arms: [[-0.08, 0.15], [0.08, 0.15]], lean: 0 };

// solve joints. f = {x,dir,s,lean,legs,arms(angles or {to:[x,y],bend}),headTilt,hipY,yOff}
function solve(f) {
  const s = f.s, dir = f.dir;
  const legs = f.legs.map(([th, kn]) => {
    const k = dv(th, dir), sh = dv(th - kn, dir);
    return { k: [k[0] * L.th * s, k[1] * L.th * s], f: [k[0] * L.th * s + sh[0] * L.sh * s, k[1] * L.th * s + sh[1] * L.sh * s] };
  });
  let hipY = f.hipY != null ? f.hipY : (f.gy ?? GY) - Math.max(legs[0].f[1], legs[1].f[1]) - 4 * s;
  hipY += (f.yOff || 0);
  const hip = [f.x, hipY];
  const tv = dv(Math.PI - (f.lean || 0), dir);
  const neck = [hip[0] + tv[0] * L.torso * s, hip[1] + tv[1] * L.torso * s];
  const shoulder = [lerp(neck[0], hip[0], 0.1), lerp(neck[1], hip[1], 0.1)];
  const hv = dv(Math.PI - (f.lean || 0) - (f.headTilt || 0) * 0.5, dir);
  const HR = L.hr * (f.hs || 1); const head = [neck[0] + hv[0] * (L.neck + HR) * s, neck[1] + hv[1] * (L.neck + HR) * s];
  const arms = f.arms.map(a => {
    let sh, el;
    if (Array.isArray(a)) [sh, el] = a; else[sh, el] = ik(shoulder[0], shoulder[1], a.to[0], a.to[1], L.ua * s, L.fa * s, dir, a.bend ?? -1);
    const e = dv(sh, dir), h = dv(sh + el, dir);
    const elb = [shoulder[0] + e[0] * L.ua * s, shoulder[1] + e[1] * L.ua * s];
    return { e: elb, h: [elb[0] + h[0] * L.fa * s, elb[1] + h[1] * L.fa * s] };
  });
  return { hip, neck, shoulder, head, legs: legs.map(l => ({ k: [hip[0] + l.k[0], hip[1] + l.k[1]], f: [hip[0] + l.f[0], hip[1] + l.f[1]] })), arms };
}

function tube(pts, w, fill, line, lw) {
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
  ctx.strokeStyle = line; ctx.lineWidth = w + lw * 2; ctx.stroke();
  ctx.strokeStyle = fill; ctx.lineWidth = w; ctx.stroke();
}

function heartPath(x, y, r) {
  ctx.beginPath();
  ctx.moveTo(x, y + r * 0.9);
  ctx.bezierCurveTo(x - r * 1.6, y - r * 0.1, x - r * 0.9, y - r * 1.3, x, y - r * 0.45);
  ctx.bezierCurveTo(x + r * 0.9, y - r * 1.3, x + r * 1.6, y - r * 0.1, x, y + r * 0.9);
  ctx.closePath();
}

function drawFigure(f, J, t) {
  const s = f.s, dir = f.dir, lit = f.lit || 0, col = f.col;
  const fill = f.fill || mix(GREY_FILL, LIT_FILL, lit), line = f.line || mix(GREY_LINE, col, lit * 0.95);
  const lw = 3.2 * s, limbW = 15 * s, A = f.alpha ?? 1;
  ctx.save(); ctx.globalAlpha = A;
  // aura
  if (lit > 0.01) {
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    const cx = J.hip[0], cy = J.hip[1] - 40 * s;
    let g = ctx.createRadialGradient(cx, cy, 10, cx, cy, 230 * s);
    g.addColorStop(0, rgba(col, 0.22 * lit)); g.addColorStop(1, rgba(col, 0));
    ctx.fillStyle = g; ctx.fillRect(cx - 240 * s, cy - 240 * s, 480 * s, 480 * s);
    // ground pool
    const gy = f.gy ?? GY;
    ctx.translate(cx, gy); ctx.scale(1, 0.18);
    g = ctx.createRadialGradient(0, 0, 5, 0, 0, 170 * s);
    g.addColorStop(0, rgba(col, 0.45 * lit)); g.addColorStop(1, rgba(col, 0));
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, 170 * s, 0, 7); ctx.fill();
    ctx.restore();
  } else if (!f.noShadow) {
    ctx.save(); ctx.translate(J.hip[0], f.gy ?? GY); ctx.scale(1, 0.15);
    ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.beginPath(); ctx.arc(0, 0, 60 * s, 0, 7); ctx.fill(); ctx.restore();
  }
  if (lit > 0.01) { ctx.shadowColor = rgba(col, 0.8 * lit); ctx.shadowBlur = 22 * lit; }
  const acc = f.acc || {};
  // back accessories
  if (acc.backpack) {
    ctx.save(); const bx = lerp(J.neck[0], J.hip[0], 0.45) - dir * 20 * s, by = lerp(J.neck[1], J.hip[1], 0.45);
    ctx.fillStyle = mix('#2E2A48', col, 0.25 + 0.6 * lit); ctx.strokeStyle = line; ctx.lineWidth = lw;
    ctx.beginPath(); ctx.roundRect(bx - 20 * s, by - 32 * s, 32 * s, 60 * s, 10 * s); ctx.fill(); ctx.stroke(); ctx.restore();
  }
  if (acc.hair) { // long hair behind head
    ctx.fillStyle = mix('#2A2642', '#5B3E8C', lit); ctx.beginPath();
    ctx.ellipse(J.head[0] - dir * 10 * s, J.head[1] + 14 * s, 30 * s, 40 * s, 0, 0, 7); ctx.fill();
  }
  if (f.drawBack) f.drawBack(J);
  const backArm = J.arms[0], frontArm = J.arms[1];
  tube([J.hip, J.legs[0].k, J.legs[0].f], limbW, fill, line, lw);
  tube([J.shoulder, backArm.e, backArm.h], limbW * 0.92, fill, line, lw);
  tube([J.hip, J.neck], limbW * 1.45, fill, line, lw);
  if (acc.belly) {
    const bx = lerp(J.neck[0], J.hip[0], 0.62) + dir * 18 * s, by = lerp(J.neck[1], J.hip[1], 0.62);
    ctx.fillStyle = fill; ctx.strokeStyle = line; ctx.lineWidth = lw * 1.2;
    ctx.beginPath(); ctx.arc(bx, by, 25 * s, 0, 7); ctx.fill(); ctx.stroke();
  }
  if (acc.tie) {
    ctx.save(); ctx.shadowBlur = 0; ctx.fillStyle = mix('#3A3F66', col, 0.4 + 0.6 * lit);
    const nx = J.neck[0] + dir * 8 * s, ny = J.neck[1] + 6 * s;
    ctx.beginPath(); ctx.moveTo(nx, ny); ctx.lineTo(nx + dir * 7 * s, ny + 40 * s); ctx.lineTo(nx, ny + 52 * s); ctx.lineTo(nx - dir * 5 * s, ny + 40 * s); ctx.fill(); ctx.restore();
  }
  if (acc.scarf) {
    ctx.save(); ctx.shadowBlur = 0; ctx.strokeStyle = mix('#3A4A44', col, 0.3 + 0.6 * lit); ctx.lineWidth = 12 * s; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(J.neck[0] - 10 * s, J.neck[1] + 4 * s); ctx.lineTo(J.neck[0] + 12 * s, J.neck[1] + 4 * s);
    ctx.moveTo(J.neck[0] - dir * 6 * s, J.neck[1] + 6 * s); ctx.lineTo(J.neck[0] - dir * 18 * s + wave(t, 1.5) * 3, J.neck[1] + 38 * s); ctx.stroke(); ctx.restore();
  }
  tube([J.hip, J.legs[1].k, J.legs[1].f], limbW, fill, line, lw);
  // head
  ctx.fillStyle = fill; ctx.strokeStyle = line; ctx.lineWidth = lw * 1.1;
  ctx.beginPath(); ctx.arc(J.head[0], J.head[1], L.hr * s * (f.hs || 1), 0, 7); ctx.fill(); ctx.stroke();
  ctx.shadowBlur = 0;
  const fh = f.hs ? { ...f, s: s * f.hs } : f;
  drawFace(fh, J, t);
  drawHeadAcc(fh, J, t, line, fill);
  if (lit > 0.01) { ctx.shadowColor = rgba(col, 0.8 * lit); ctx.shadowBlur = 22 * lit; }
  if (f.holdBehind) f.holdBehind(J);
  tube([J.shoulder, frontArm.e, frontArm.h], limbW * 0.92, fill, line, lw);
  ctx.restore();
}

function drawFace(f, J, t) {
  const s = f.s, dir = f.dir, lit = f.lit || 0, F = f.face || {};
  const [hx, hy] = J.head; const tilt = (f.headTilt || 0);
  const fx = hx + dir * 9 * s, fy = hy - tilt * 8 * s;
  const ink = mix('#1A1730', '#1E1838', lit);
  const surprise = F.surprise || 0, smile = F.smile ?? 0.2, happy = F.happy || 0;
  // blink
  const seed = f.seed || 0;
  const bp = ((t + seed) % 4 + 4) % 4;
  let open = (F.open ?? 1) * (bp < 0.12 ? 0.15 : 1);
  ctx.fillStyle = ink; ctx.strokeStyle = ink; ctx.lineCap = 'round';
  const ex = [fx - 9 * s, fx + 9 * s].map(v => v + dir * 2 * s), ey = fy - 4 * s;
  const er = (4.2 + surprise * 2.2) * s;
  for (const x of ex) {
    if (happy > 0.5) { ctx.lineWidth = 3 * s; ctx.beginPath(); ctx.arc(x, ey + 2 * s, 5 * s, Math.PI * 1.15, Math.PI * 1.85); ctx.stroke(); }
    else { ctx.beginPath(); ctx.ellipse(x, ey, er * 0.9, Math.max(0.8, er * 1.15 * open), 0, 0, 7); ctx.fill(); }
    if (F.bags) { ctx.strokeStyle = 'rgba(120,110,160,0.6)'; ctx.lineWidth = 1.6 * s; ctx.beginPath(); ctx.arc(x, ey + 6 * s, 4 * s, 0.2, Math.PI - 0.2); ctx.stroke(); ctx.strokeStyle = ink; }
  }
  // brows
  if (F.worry) {
    ctx.lineWidth = 2.6 * s; const w = F.worry;
    ctx.beginPath(); ctx.moveTo(ex[0] - 5 * s, ey - 9 * s + w * 2 * s); ctx.lineTo(ex[0] + 5 * s, ey - 11 * s - w * 3 * s);
    ctx.moveTo(ex[1] - 5 * s, ey - 11 * s - w * 3 * s); ctx.lineTo(ex[1] + 5 * s, ey - 9 * s + w * 2 * s); ctx.stroke();
  }
  // blush
  if (lit > 0.3 && (smile > 0.4 || happy > 0)) {
    ctx.fillStyle = rgba('#FF7AA2', 0.45 * lit);
    for (const x of ex) { ctx.beginPath(); ctx.ellipse(x + (x > fx ? 4 : -4) * s, ey + 9 * s, 5 * s, 3 * s, 0, 0, 7); ctx.fill(); }
  }
  // mouth
  const mx = fx + dir * 2 * s, my = fy + 11 * s;
  ctx.fillStyle = ink; ctx.strokeStyle = ink; ctx.lineWidth = 2.8 * s;
  if (F.yawn > 0.05) { ctx.beginPath(); ctx.ellipse(mx, my + 2 * s, 4.5 * s, 7 * s * F.yawn, 0, 0, 7); ctx.fill(); }
  else if (surprise > 0.4) { ctx.beginPath(); ctx.ellipse(mx, my + 1 * s, 3.5 * s, 4.8 * s * surprise, 0, 0, 7); ctx.fill(); }
  else if (F.chew) { const c = Math.abs(wave(t, 5)); ctx.beginPath(); ctx.ellipse(mx, my, 5 * s, (1.5 + c * 3) * s, 0, 0, 7); ctx.fill(); }
  else {
    const sm2 = smile;
    ctx.beginPath(); ctx.moveTo(mx - 8 * s, my - sm2 * 2 * s); ctx.quadraticCurveTo(mx, my + sm2 * 10 * s, mx + 8 * s, my - sm2 * 2 * s); ctx.stroke();
    if (sm2 > 0.75) { ctx.beginPath(); ctx.moveTo(mx - 7 * s, my - 1 * s); ctx.quadraticCurveTo(mx, my + 9 * s, mx + 7 * s, my - 1 * s); ctx.closePath(); ctx.fill(); }
  }
  // tears
  if (F.tears > 0.05) {
    ctx.fillStyle = rgba('#8FD3FF', 0.95 * F.tears);
    for (let i = 0; i < 2; i++) {
      const x = ex[i] + (i ? 4 : -4) * s, ph = ((t * 1.25 + i * 0.5) % 1);
      const y = ey + 6 * s + ph * 26 * s;
      ctx.beginPath(); ctx.moveTo(x, y - 5 * s); ctx.quadraticCurveTo(x + 4 * s, y + 2 * s, x, y + 3 * s); ctx.quadraticCurveTo(x - 4 * s, y + 2 * s, x, y - 5 * s); ctx.fill();
    }
  }
  // phone glow
  if (F.phone) {
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    const g = ctx.createRadialGradient(fx, fy + 10 * s, 2, fx, fy + 10 * s, 50 * s);
    g.addColorStop(0, 'rgba(110,170,255,0.35)'); g.addColorStop(1, 'rgba(110,170,255,0)');
    ctx.fillStyle = g; ctx.fillRect(fx - 60 * s, fy - 50 * s, 120 * s, 120 * s); ctx.restore();
  }
}

function drawHeadAcc(f, J, t, line, fill) {
  const s = f.s, dir = f.dir, lit = f.lit || 0, acc = f.acc || {}, col = f.col;
  const [hx, hy] = J.head, r = L.hr * s;
  ctx.lineWidth = 3 * s; ctx.strokeStyle = line;
  if (acc.ponytail) {
    const sw = wave(t, 1.5) * 0.25 + (f.swing || 0);
    ctx.save(); ctx.translate(hx - dir * r * 0.75, hy - r * 0.35); ctx.rotate(dir * (0.5 + sw));
    ctx.fillStyle = mix('#2A2642', col, 0.35 + 0.5 * lit); ctx.beginPath(); ctx.ellipse(-dir * 6 * s, 18 * s, 10 * s, 24 * s, 0, 0, 7); ctx.fill(); ctx.stroke();
    ctx.restore();
    ctx.fillStyle = mix('#2A2642', col, 0.35 + 0.5 * lit);
    ctx.beginPath(); ctx.arc(hx, hy, r + 1, Math.PI * 1.05, Math.PI * 1.95); ctx.closePath(); ctx.fill();
  }
  if (acc.cap) { // flat cap grandpa
    ctx.fillStyle = mix('#3A3550', '#8A6A44', 0.3 + 0.5 * lit);
    ctx.beginPath(); ctx.arc(hx, hy - 2 * s, r + 2, Math.PI * 1.02, Math.PI * 1.98); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(hx + dir * r * 0.9, hy - 6 * s, 16 * s, 5 * s, 0, 0, 7); ctx.fill(); ctx.stroke();
  }
  if (acc.mustache) {
    ctx.fillStyle = mix('#555', '#D9D4E8', 0.5 + 0.5 * lit);
    const mx = hx + dir * 11 * s, my = hy + 6 * s;
    ctx.beginPath(); ctx.ellipse(mx - 5 * s, my, 7 * s, 3.6 * s, 0.25, 0, 7); ctx.ellipse(mx + 5 * s, my, 7 * s, 3.6 * s, -0.25, 0, 7); ctx.fill();
  }
  if (acc.beanie) {
    ctx.fillStyle = mix('#2F3A36', col, 0.25 + 0.55 * lit);
    ctx.beginPath(); ctx.arc(hx, hy - 3 * s, r + 3, Math.PI, Math.PI * 2); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillRect(hx - r - 3, hy - 6 * s, 2 * r + 6, 8 * s);
    ctx.beginPath(); ctx.arc(hx, hy - r - 5 * s, 7 * s, 0, 7); ctx.fill(); ctx.stroke();
  }
  if (acc.beard && false) {
    ctx.fillStyle = mix('#2E2B40', '#8E8AA6', lit);
    for (let i = 0; i < 9; i++) { const a = 0.25 + i * 0.32; ctx.beginPath(); ctx.arc(hx + dir * 4 * s + Math.cos(a) * r * 0.75, hy + Math.sin(a) * r * 0.78, 1.8 * s, 0, 7); ctx.fill(); }
  }
  if (acc.hairNeat) {
    ctx.fillStyle = acc.hairCol ? mix(acc.hairCol, acc.hairCol2 || acc.hairCol, lit) : mix('#2A2642', '#3C3460', lit);
    ctx.beginPath(); ctx.arc(hx, hy, r + 1, Math.PI * 1.0, Math.PI * 1.9); ctx.quadraticCurveTo(hx + dir * 5, hy - r * 0.6, hx - dir * r, hy - 4 * s); ctx.closePath(); ctx.fill();
  }
  if (acc.ccap) { // courier cap
    ctx.fillStyle = mix('#3A3550', col, 0.35 + 0.6 * lit);
    ctx.beginPath(); ctx.arc(hx, hy - 3 * s, r + 2, Math.PI * 1.05, Math.PI * 1.95); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.roundRect(hx + (dir > 0 ? r * 0.5 : -r * 0.5 - 24 * s), hy - 10 * s, 24 * s, 6 * s, 3 * s); ctx.fill(); ctx.stroke();
  }
  if (acc.ncap) { // nurse cap
    ctx.fillStyle = mix('#3A3550', '#FFFFFF', 0.3 + 0.7 * lit);
    ctx.beginPath(); ctx.moveTo(hx - 20 * s, hy - r + 4 * s); ctx.lineTo(hx - 16 * s, hy - r - 14 * s); ctx.lineTo(hx + 16 * s, hy - r - 14 * s); ctx.lineTo(hx + 20 * s, hy - r + 4 * s); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle = mix('#553344', '#FF4D6D', lit);
    ctx.fillRect(hx - 2.5 * s, hy - r - 11 * s, 5 * s, 12 * s); ctx.fillRect(hx - 6 * s, hy - r - 7.5 * s, 12 * s, 5 * s);
    ctx.fillStyle = mix('#2A2642', '#4A3A70', lit);
    ctx.beginPath(); ctx.arc(hx - dir * r * 0.8, hy - r * 0.2, 11 * s, 0, 7); ctx.fill();
  }
  if (acc.pompom) {
    ctx.fillStyle = mix('#2E3550', acc.pompom, 0.35 + 0.6 * lit);
    ctx.beginPath(); ctx.arc(hx, hy - 12 * s, r + 2, Math.PI, Math.PI * 2); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle = mix('#5A6080', '#FFFFFF', 0.4 + 0.6 * lit); ctx.beginPath(); ctx.roundRect(hx - r - 3, hy - 17 * s, 2 * r + 6, 8 * s, 4 * s); ctx.fill();
    ctx.beginPath(); ctx.arc(hx - dir * 4 * s, hy - r - 15 * s, 9 * s, 0, 7); ctx.fill(); ctx.stroke();
  }
  if (acc.fedora && !acc.hatOff) {
    ctx.fillStyle = mix('#2A2845', '#4B3F78', lit);
    ctx.beginPath(); ctx.ellipse(hx, hy - r * 0.55, r * 1.45, 6 * s, 0, 0, 7); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.roundRect(hx - r * 0.85, hy - r * 1.35, r * 1.7, r * 0.85, 8 * s); ctx.fill(); ctx.stroke();
    ctx.fillStyle = mix('#3B3560', col, 0.3 + 0.6 * lit); ctx.fillRect(hx - r * 0.85, hy - r * 0.75, r * 1.7, 5 * s);
  }
  if (acc.bun) {
    ctx.fillStyle = mix('#555872', '#E6E2F2', 0.4 + 0.6 * lit);
    ctx.beginPath(); ctx.arc(hx - dir * 6 * s, hy - r - 2 * s, 12 * s, 0, 7); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(hx, hy, r + 1, Math.PI * 1.02, Math.PI * 1.98); ctx.closePath(); ctx.fill();
  }
  if (acc.glasses) {
    ctx.strokeStyle = mix('#2A2642', '#1E1838', lit); ctx.lineWidth = 2.2 * s;
    const ex = hx + dir * 11 * s, ey = hy - 4 * s;
    ctx.beginPath(); ctx.arc(ex - 9 * s, ey, 7 * s, 0, 7); ctx.moveTo(ex + 16 * s, ey); ctx.arc(ex + 9 * s, ey, 7 * s, 0, 7); ctx.moveTo(ex - 2 * s, ey); ctx.lineTo(ex + 2 * s, ey); ctx.stroke();
  }
  if (acc.longhair) {
    ctx.fillStyle = mix('#2A2642', '#6B4A3A', lit);
    ctx.beginPath(); ctx.arc(hx, hy, r + 2, Math.PI * 1.12, Math.PI * 1.88); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.ellipse(hx - dir * r * 0.7, hy + 4 * s, 13 * s, 30 * s, dir * 0.2, 0, 7); ctx.fill();
  }
  if (acc.whitehair) {
    ctx.fillStyle = mix('#8E8AA6', '#F2F0FA', 0.3 + 0.7 * lit);
    ctx.beginPath(); ctx.ellipse(hx - dir * r * 0.62, hy - 2 * s, 11 * s, 17 * s, 0, 0, 7); ctx.fill();
    ctx.beginPath(); ctx.ellipse(hx - dir * r * 0.1, hy - r * 0.92, 12 * s, 5 * s, -dir * 0.2, 0, 7); ctx.fill();
  }
  if (acc.headphones) {
    ctx.save(); ctx.strokeStyle = mix('#2A2642', col, 0.4 + 0.6 * lit); ctx.lineWidth = 5 * s;
    ctx.beginPath(); ctx.arc(hx, hy, r + 5 * s, Math.PI * 1.08, Math.PI * 1.92); ctx.stroke();
    ctx.fillStyle = mix('#2A2642', col, 0.5 + 0.5 * lit); ctx.beginPath(); ctx.ellipse(hx - dir * r * 0.35, hy - 1 * s, 8 * s, 12 * s, 0, 0, 7); ctx.fill(); ctx.restore();
  }
  if (acc.hood > 0) {
    ctx.save(); ctx.globalAlpha *= acc.hood; ctx.fillStyle = mix('#3A3058', col, 0.5 + 0.4 * lit);
    ctx.beginPath(); ctx.arc(hx - dir * 2 * s, hy - 2 * s, r + 7 * s, Math.PI * (dir > 0 ? 0.45 : -0.45) + Math.PI * 0.55, Math.PI * (dir > 0 ? 0.45 : -0.45) + Math.PI * 1.95 - 0.2); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.restore();
  }
  if (acc.hairNat) { // natural side-swept hair; thin 0..1 = receding hairline (top thins, sides stay)
    const Hn = acc.hairNat, th = clamp(Hn.thin || 0), c = Hn.col;
    const P = (x, y) => [hx + dir * x * r, hy + y * r];
    const L2 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
    // control points (young) and (bald-ish) interpolated by th
    const crown = L2([0.10, -1.34], [0.0, -1.06], th), front = L2([0.62, -1.02], [-0.05, -0.98], th);
    const swC = L2([1.08, -0.86], [0.0, -1.0], th), tip = L2([0.98, -0.46], [-0.2, -0.9], th);
    const und = L2([0.58, -0.70], [-0.3, -0.85], th), hl = L2([0.18, -0.60], [-0.42, -0.7], th);
    ctx.save(); ctx.fillStyle = c;
    ctx.beginPath();
    let p = P(-0.93, 0.12); ctx.moveTo(p[0], p[1]);
    let q = P(-1.13, -0.72); p = P(-0.45, -1.08); ctx.quadraticCurveTo(q[0], q[1], p[0], p[1]);
    q = P(crown[0], crown[1]); p = P(front[0], front[1]); ctx.quadraticCurveTo(q[0], q[1], p[0], p[1]);
    q = P(swC[0], swC[1]); p = P(tip[0], tip[1]); ctx.quadraticCurveTo(q[0], q[1], p[0], p[1]);
    q = P(und[0], und[1]); p = P(hl[0], hl[1]); ctx.quadraticCurveTo(q[0], q[1], p[0], p[1]);
    q = P(-0.3, -0.62); p = P(-0.36, -0.18); ctx.quadraticCurveTo(q[0], q[1], p[0], p[1]);
    p = P(-0.40, 0.06); ctx.lineTo(p[0], p[1]);
    q = P(-0.66, 0.24); p = P(-0.93, 0.12); ctx.quadraticCurveTo(q[0], q[1], p[0], p[1]);
    ctx.closePath(); ctx.fill();
    ctx.strokeStyle = 'rgba(10,8,20,0.45)'; ctx.lineWidth = 1.6 * s; ctx.stroke();
    // inner strand lines (darker) and a soft shine
    ctx.lineCap = 'round';
    ctx.strokeStyle = 'rgba(0,0,0,0.28)'; ctx.lineWidth = 1.6 * s;
    for (let i = 0; i < 3; i++) {
      const o = i * 0.16;
      let a0 = P(-0.62 + o, -0.9 - o * 0.3), c0 = P(0.05 + o * 0.6, -1.2 + o * 0.25 + th * 0.2), e0 = L2([0.75 - o * 0.5, -0.66 - o * 0.1], [-0.1, -0.95], th);
      e0 = P(e0[0], e0[1]);
      ctx.beginPath(); ctx.moveTo(a0[0], a0[1]); ctx.quadraticCurveTo(c0[0], c0[1], e0[0], e0[1]); ctx.stroke();
    }
    ctx.strokeStyle = Hn.hi || '#FFFFFF'; ctx.globalAlpha *= 0.55 * (1 - 0.6 * th); ctx.lineWidth = 3 * s;
    let a1 = P(-0.55, -1.0), c1 = P(-0.1, -1.24 + th * 0.15), e1 = P(0.3 - 0.4 * th, -1.12 + 0.1 * th);
    ctx.beginPath(); ctx.moveTo(a1[0], a1[1]); ctx.quadraticCurveTo(c1[0], c1[1], e1[0], e1[1]); ctx.stroke();
    ctx.restore();
  }
}

// ---------- objects ----------
function drawUmbrella(hx, hy, tilt, open, col = COL.umb, alpha = 1) {
  ctx.save(); ctx.globalAlpha = alpha; ctx.translate(hx, hy); ctx.rotate(tilt);
  const len = 175;
  ctx.strokeStyle = '#2A2440'; ctx.lineWidth = 6; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -len); ctx.stroke();
  ctx.beginPath(); ctx.arc(-9, 0, 9, 0, Math.PI); ctx.stroke(); // hook
  if (open < 0.05) { // closed
    ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(0, -len - 8); ctx.quadraticCurveTo(14, -len * 0.55, 4, -len * 0.25); ctx.lineTo(-4, -len * 0.25); ctx.quadraticCurveTo(-14, -len * 0.55, 0, -len - 8); ctx.fill();
    ctx.restore(); return;
  }
  const R = lerp(30, 155, open), hgt = lerp(150, 70, open);
  const top = -len - 6;
  ctx.shadowColor = rgba(col, 0.7); ctx.shadowBlur = 30;
  const g = ctx.createLinearGradient(-R, top - hgt, R, top);
  g.addColorStop(0, '#FFE680'); g.addColorStop(0.55, col); g.addColorStop(1, '#F2A93B');
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.moveTo(-R, top + 4);
  ctx.bezierCurveTo(-R, top - hgt * 0.9, R, top - hgt * 0.9, R, top + 4);
  const sc = 4; for (let i = sc; i > 0; i--) { const x1 = -R + (2 * R) * (i / sc), x0 = -R + (2 * R) * ((i - 1) / sc); ctx.quadraticCurveTo((x0 + x1) / 2, top - 14 * open, x0, top + 4); }
  ctx.closePath(); ctx.fill();
  ctx.shadowBlur = 0;
  ctx.strokeStyle = 'rgba(255,255,255,0.55)'; ctx.lineWidth = 3;
  for (const k of [-0.5, 0, 0.5]) { ctx.beginPath(); ctx.moveTo(0, top - hgt * 0.68); ctx.quadraticCurveTo(k * R * 0.6, top - hgt * 0.5, k * R * 1.0, top + 2); ctx.stroke(); }
  ctx.fillStyle = '#2A2440'; ctx.beginPath(); ctx.arc(0, top - hgt * 0.7, 5, 0, 7); ctx.fill();
  ctx.restore();
  return { x: hx + Math.sin(tilt) * len, y: hy - Math.cos(tilt) * len, R };
}
function drawBread(x, y, ang, sc = 1, alpha = 1) {
  ctx.save(); ctx.globalAlpha = alpha; ctx.translate(x, y); ctx.rotate(ang); ctx.scale(sc, sc);
  ctx.shadowColor = 'rgba(255,190,90,0.7)'; ctx.shadowBlur = 18;
  const g = ctx.createLinearGradient(0, -14, 0, 14); g.addColorStop(0, '#FFC877'); g.addColorStop(1, '#C97A2E');
  ctx.fillStyle = g; ctx.beginPath(); ctx.roundRect(-55, -13, 110, 26, 13); ctx.fill();
  ctx.shadowBlur = 0; ctx.strokeStyle = '#FFE3B0'; ctx.lineWidth = 3;
  for (let i = -2; i <= 2; i++) { ctx.beginPath(); ctx.moveTo(i * 20 - 7, -6); ctx.lineTo(i * 20 + 7, 4); ctx.stroke(); }
  ctx.restore();
}
function drawWallet(x, y, ang, sc = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(sc, sc);
  ctx.shadowColor = 'rgba(255,107,107,0.8)'; ctx.shadowBlur = 20;
  ctx.fillStyle = '#FF6B6B'; ctx.beginPath(); ctx.roundRect(-22, -15, 44, 30, 6); ctx.fill();
  ctx.shadowBlur = 0; ctx.fillStyle = '#C94B5B'; ctx.beginPath(); ctx.roundRect(4, -7, 18, 14, 4); ctx.fill();
  ctx.fillStyle = '#FFD23F'; ctx.beginPath(); ctx.arc(14, 0, 3, 0, 7); ctx.fill();
  ctx.restore();
}
function drawBox(x, y, ang, sc = 1, c = '#FFB86B') {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(sc, sc);
  ctx.fillStyle = c; ctx.strokeStyle = '#7A4A22'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.roundRect(-30, -22, 60, 44, 5); ctx.fill(); ctx.stroke();
  ctx.fillStyle = 'rgba(255,255,255,0.55)'; ctx.fillRect(-5, -22, 10, 44);
  ctx.restore();
}
function drawCup(x, y, t, sc = 1, heart = 0) {
  ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc);
  ctx.fillStyle = '#F4F1FF'; ctx.strokeStyle = '#2A2440'; ctx.lineWidth = 2.5;
  ctx.beginPath(); ctx.moveTo(-13, -30); ctx.lineTo(13, -30); ctx.lineTo(10, 0); ctx.lineTo(-10, 0); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#3FF0DC'; ctx.fillRect(-12, -20, 24, 10);
  ctx.fillStyle = '#2A2440'; ctx.beginPath(); ctx.roundRect(-15, -36, 30, 7, 3); ctx.fill();
  // steam
  ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 3; i++) {
    ctx.beginPath();
    for (let k = 0; k <= 16; k++) {
      const yy = -40 - k * 5.5, xx = (i - 1) * 9 + Math.sin(k * 0.45 - 2 * Math.PI * qf(1.2) * t * 1 + i * 2) * (3 + k * 0.5);
      k ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy);
    }
    const g = ctx.createLinearGradient(0, -40, 0, -130); g.addColorStop(0, 'rgba(255,255,255,0.55)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.strokeStyle = g; ctx.lineWidth = 4; ctx.stroke();
  }
  if (heart > 0) {
    const yy = -70 - heart * 90; ctx.globalAlpha = Math.sin(Math.PI * clamp(heart)) * 0.95;
    heartPath(0, yy, 15 + heart * 8); ctx.strokeStyle = 'rgba(255,255,255,0.95)'; ctx.lineWidth = 4; ctx.stroke();
  }
  ctx.restore();
}
function drawDog(x, dir, t, lit, mode, ph) {
  const fill = mix(GREY_FILL, LIT_FILL, lit), line = mix(GREY_LINE, COL.homeless, lit);
  ctx.save(); ctx.translate(x, GY); ctx.scale(dir, 1);
  if (lit > 0.01) { ctx.shadowColor = rgba(COL.homeless, 0.8 * lit); ctx.shadowBlur = 16 * lit; }
  ctx.lineCap = 'round'; ctx.strokeStyle = line; ctx.fillStyle = fill; ctx.lineWidth = 3;
  const wag = wave(t, lit > 0.5 ? 8 : 2.5) * (lit > 0.5 ? 0.8 : 0.25);
  if (mode === 'lie') {
    ctx.beginPath(); ctx.ellipse(0, -18, 46, 17, 0, 0, 7); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(42, -26 - lit * 10, 16, 0, 7); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(36, -40 - lit * 10, 6, 12, -0.4, 0, 7); ctx.fill(); ctx.stroke();
    ctx.save(); ctx.translate(-44, -22); ctx.rotate(-1.2 + wag); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -26); ctx.lineWidth = 8; ctx.stroke(); ctx.strokeStyle = fill; ctx.lineWidth = 3; ctx.stroke(); ctx.restore();
  } else {
    const b = Math.abs(Math.sin(ph)) * 4;
    const legs = [[-28, 1], [-20, -1], [22, -1], [30, 1]];
    ctx.lineWidth = 9;
    for (const [lx, sg] of legs) { const a = Math.sin(ph) * 0.5 * sg; ctx.beginPath(); ctx.moveTo(lx, -34 - b); ctx.lineTo(lx + Math.sin(a) * 34, -2); ctx.strokeStyle = line; ctx.stroke(); }
    ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(0, -42 - b, 44, 17, 0, 0, 7); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(46, -62 - b, 17, 0, 7); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(40, -78 - b, 6, 12, -0.4 + Math.sin(ph) * 0.3, 0, 7); ctx.fill(); ctx.stroke();
    ctx.save(); ctx.translate(-42, -48 - b); ctx.rotate(-0.9 + wag); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -28); ctx.lineWidth = 8; ctx.stroke(); ctx.restore();
  }
  ctx.shadowBlur = 0; ctx.fillStyle = '#1A1730';
  const hy = mode === 'lie' ? -28 - lit * 10 : -64 - (mode === 'lie' ? 0 : Math.abs(Math.sin(ph)) * 4);
  const hx = mode === 'lie' ? 46 : 50;
  if (lit > 0.5) { ctx.lineWidth = 2.5; ctx.strokeStyle = '#1A1730'; ctx.beginPath(); ctx.arc(hx + 2, hy, 4, Math.PI * 1.1, Math.PI * 1.9); ctx.stroke(); }
  else { ctx.beginPath(); ctx.arc(hx + 3, hy - 2, 3, 0, 7); ctx.fill(); }
  ctx.beginPath(); ctx.arc(hx + 15, hy + 3, 3.5, 0, 7); ctx.fill();
  ctx.restore();
}
function burst(x, y, col, age) { // age 0..1.2
  if (age < 0 || age > 1.3) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const k = clamp(age / 1.0);
  ctx.strokeStyle = rgba(col, (1 - k) * 0.9); ctx.lineWidth = 6 * (1 - k) + 1;
  ctx.beginPath(); ctx.arc(x, y, 30 + easeOut(k) * 190, 0, 7); ctx.stroke();
  const g = ctx.createRadialGradient(x, y, 0, x, y, 260); g.addColorStop(0, rgba(col, 0.5 * (1 - k))); g.addColorStop(1, rgba(col, 0));
  ctx.fillStyle = g; ctx.fillRect(x - 270, y - 270, 540, 540);
  const r = rnd(Math.round(x));
  for (let i = 0; i < 16; i++) {
    const a = i / 16 * Math.PI * 2 + r() * 0.3, d = easeOut(k) * (90 + r() * 120);
    const px = x + Math.cos(a) * d, py = y + Math.sin(a) * d - k * 40;
    ctx.fillStyle = rgba(i % 3 ? col : '#FFFFFF', (1 - k));
    if (i % 4 === 0) { heartPath(px, py, 9 * (1 - k * 0.5)); ctx.fill(); }
    else { ctx.beginPath(); ctx.arc(px, py, 4 * (1 - k) + 1.5, 0, 7); ctx.fill(); }
  }
  ctx.restore();
}
function floatHeart(x, y, col, age) {
  if (age < 0 || age > 1.2) return;
  const k = age / 1.2;
  ctx.save(); ctx.globalAlpha = Math.sin(Math.PI * k); ctx.shadowColor = col; ctx.shadowBlur = 20;
  ctx.fillStyle = col; heartPath(x + Math.sin(k * 8) * 8, y - k * 90, 16 + 6 * easeOut(k)); ctx.fill(); ctx.restore();
}
function bang(x, y, age) { // "!" pop
  if (age < 0 || age > 0.75) return;
  const sc = age < 0.12 ? easeOut(age / 0.12) * 1.25 : 1.25 - 0.25 * clamp((age - 0.12) / 0.1);
  ctx.save(); ctx.globalAlpha = age > 0.55 ? 1 - (age - 0.55) / 0.2 : 1; ctx.translate(x, y); ctx.scale(sc, sc);
  ctx.fillStyle = '#FFFFFF'; ctx.shadowColor = '#FFFFFF'; ctx.shadowBlur = 14;
  ctx.beginPath(); ctx.roundRect(-6, -46, 12, 32, 6); ctx.fill(); ctx.beginPath(); ctx.arc(0, -4, 6.5, 0, 7); ctx.fill();
  ctx.restore();
}

// ---------- background ----------
const LAMPS = [-680, 20, 900, 1640, 2150, 3420, 20 + LOOP, 900 + LOOP];
const LAMP_TOP = 520;
function farCity(p, period, seed, baseCol, hmin, hmax, winA) {
  const off = CAM.x * p;
  const r = rnd(seed); const bs = []; let x = 0;
  while (x < period) { const w = 70 + r() * 150, h = hmin + r() * (hmax - hmin); bs.push([x, w, h, r() * 1000]); x += w + 6 + r() * 30; }
  ctx.save(); screenTransform();
  const z = CAM.z, horizon = sy(GY - 40);
  for (let rep = -1; rep <= 2; rep++) {
    for (const [bx, bw, bh, sd] of bs) {
      const X = (bx + rep * period - (off % period)) * z * 0.9 + W / 2 - period * z * 0.45;
      const Xs = X; if (Xs > W + 50 || Xs + bw * z < -50) continue;
      const top = horizon - bh * z;
      ctx.fillStyle = baseCol; ctx.fillRect(Xs, top, bw * z * 0.9, horizon - top + 2);
      const rr = rnd(Math.floor(sd));
      for (let wy = top + 18; wy < horizon - 30; wy += 30 * z) for (let wx = Xs + 10; wx < Xs + bw * z * 0.9 - 14; wx += 22 * z) {
        const v = rr();
        if (v < winA) {
          const pal = ['#FFB547', '#FFD9A0', '#5CC8FF', '#B98CFF', '#FF5C8A'];
          const c = pal[Math.floor(rr() * pal.length)];
          ctx.fillStyle = rgba(c, 0.18 + 0.25 * rr()); ctx.fillRect(wx, wy, 9 * z, 13 * z);
        } else rr();
      }
    }
  }
  ctx.restore();
}
function drawSky(t) {
  screenTransform();
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, '#040A20'); g.addColorStop(0.35, '#0B1640'); g.addColorStop(0.58, '#1E2C6A'); g.addColorStop(0.66, '#121B48'); g.addColorStop(1, '#04060F');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  // aurora-ish glow blobs (loop-safe slow drift)
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const blobs = [[200, 560, '#5CC8FF', 0.08], [880, 420, '#B98CFF', 0.08], [560, 780, '#3FF0DC', 0.06]];
  blobs.forEach(([x, y, c, a], i) => {
    const X = x + wave(t, 1 / 24, i * 2) * 80, Y = y + wave(t, 2 / 24, i) * 40;
    const gg = ctx.createRadialGradient(X, Y, 0, X, Y, 520); gg.addColorStop(0, rgba(c, a)); gg.addColorStop(1, rgba(c, 0));
    ctx.fillStyle = gg; ctx.fillRect(0, 0, W, H);
  });
  ctx.restore();
  farCity(0.3, LOOP * 0.3, 7, '#13204E', 260, 620, 0.22);
  farCity(0.6, LOOP * 0.6, 11, '#0C1436', 180, 420, 0.12);
}
function drawGround(t) {
  screenTransform();
  const gy = sy(GY);
  const g = ctx.createLinearGradient(0, gy, 0, H);
  g.addColorStop(0, '#1A1533'); g.addColorStop(0.08, '#100D22'); g.addColorStop(1, '#05040B');
  ctx.fillStyle = g; ctx.fillRect(0, gy, W, H - gy);
  ctx.fillStyle = 'rgba(185,140,255,0.25)'; ctx.fillRect(0, gy, W, 2);
  ctx.fillStyle = 'rgba(255,255,255,0.05)'; ctx.fillRect(0, gy + 34 * CAM.z, W, 2);
}
function lampReflections(t) {
  screenTransform(); ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const gy = sy(GY);
  for (const lx of LAMPS) {
    const X = sx(lx); if (X < -300 || X > W + 300) continue;
    for (let i = 0; i < 26; i++) {
      const yy = gy + 8 + i * 17, k = i / 26;
      const wob = Math.sin(i * 1.7 + 2 * Math.PI * qf(1.5) * t) * 10 * (0.4 + k);
      ctx.fillStyle = `rgba(255,200,130,${0.16 * (1 - k)})`;
      const w = 30 + k * 60;
      ctx.fillRect(X - w / 2 + wob, yy, w, 6);
    }
  }
  ctx.restore();
}
function drawLamp(lx, t) {
  worldTransform();
  const top = LAMP_TOP;
  ctx.strokeStyle = '#2B2648'; ctx.lineWidth = 9; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(lx - 30, GY); ctx.lineTo(lx - 30, top + 20); ctx.quadraticCurveTo(lx - 30, top - 10, lx, top - 6); ctx.stroke();
  ctx.fillStyle = '#2B2648'; ctx.beginPath(); ctx.moveTo(lx - 22, top); ctx.lineTo(lx + 22, top); ctx.lineTo(lx + 14, top - 14); ctx.lineTo(lx - 14, top - 14); ctx.fill();
}
function drawLampLight(lx, t) {
  worldTransform(); ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const top = LAMP_TOP + 4, flick = 1 + 0.03 * wave(t, 7, ((lx % LOOP) + LOOP) % LOOP) + 0.02 * wave(t, 13, (((lx % LOOP) + LOOP) % LOOP) * 0.3);
  const g = ctx.createLinearGradient(0, top, 0, GY);
  g.addColorStop(0, `rgba(255,214,150,${0.26 * flick})`); g.addColorStop(1, `rgba(255,190,120,${0.07 * flick})`);
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(lx - 16, top); ctx.lineTo(lx + 16, top); ctx.lineTo(lx + 270, GY); ctx.lineTo(lx - 270, GY); ctx.closePath(); ctx.fill();
  let gg = ctx.createRadialGradient(lx, top, 0, lx, top, 90); gg.addColorStop(0, `rgba(255,236,200,${0.95 * flick})`); gg.addColorStop(0.2, 'rgba(255,210,150,0.5)'); gg.addColorStop(1, 'rgba(255,190,120,0)');
  ctx.fillStyle = gg; ctx.fillRect(lx - 100, top - 100, 200, 200);
  ctx.translate(lx, GY); ctx.scale(1, 0.14);
  gg = ctx.createRadialGradient(0, 0, 0, 0, 0, 300); gg.addColorStop(0, 'rgba(255,200,140,0.35)'); gg.addColorStop(1, 'rgba(255,200,140,0)');
  ctx.fillStyle = gg; ctx.beginPath(); ctx.arc(0, 0, 300, 0, 7); ctx.fill();
  ctx.restore();
}
function drawStopSign(x) {
  worldTransform();
  ctx.strokeStyle = '#3A3560'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(x, GY); ctx.lineTo(x, GY - 330); ctx.stroke();
  ctx.save(); ctx.shadowColor = '#3FF0DC'; ctx.shadowBlur = 25;
  ctx.fillStyle = '#16353F'; ctx.strokeStyle = '#3FF0DC'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.arc(x, GY - 360, 38, 0, 7); ctx.fill(); ctx.stroke(); ctx.restore();
  // bus pictogram
  ctx.fillStyle = '#3FF0DC'; ctx.beginPath(); ctx.roundRect(x - 20, GY - 380, 40, 32, 6); ctx.fill();
  ctx.fillStyle = '#16353F'; ctx.fillRect(x - 15, GY - 375, 30, 12);
  ctx.beginPath(); ctx.arc(x - 11, GY - 346, 5, 0, 7); ctx.arc(x + 11, GY - 346, 5, 0, 7); ctx.fillStyle = '#3FF0DC'; ctx.fill();
}
function drawBench(x, w = 260) {
  worldTransform();
  ctx.fillStyle = '#3A2F5E'; ctx.strokeStyle = '#1B1832'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.roundRect(x - w / 2, GY - 82, w, 14, 5); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(x - w / 2, GY - 150, w, 12, 5); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(x - w / 2, GY - 126, w, 12, 5); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#2B2648';
  for (const k of [-0.4, 0.4]) { ctx.fillRect(x + k * w - 5, GY - 150, 10, 150); }
}
function drawBakery(t) {
  worldTransform();
  const x0 = 620, x1 = 1010, top = GY - 470;
  ctx.fillStyle = '#211A3E'; ctx.fillRect(x0, top, x1 - x0, GY - top);
  ctx.fillStyle = '#1A1533'; ctx.fillRect(x1, top + 60, 220, GY - top - 60);
  // window
  const wx0 = 645, wx1 = 770, wy0 = GY - 300, wy1 = GY - 90;
  let g = ctx.createLinearGradient(0, wy0, 0, wy1); g.addColorStop(0, '#FFCF8A'); g.addColorStop(1, '#FF9A4D');
  ctx.save(); ctx.shadowColor = '#FFB547'; ctx.shadowBlur = 60; ctx.fillStyle = g; ctx.fillRect(wx0, wy0, wx1 - wx0, wy1 - wy0); ctx.restore();
  // shelves with bread
  ctx.fillStyle = '#B5652A'; ctx.fillRect(wx0, wy0 + 85, wx1 - wx0, 6); ctx.fillRect(wx0, wy0 + 165, wx1 - wx0, 6);
  for (let i = 0; i < 3; i++) { drawBread(wx0 + 30 + i * 35, wy0 + 75, -0.5, 0.35); drawBread(wx0 + 30 + i * 35, wy0 + 155, 0.5, 0.35); }
  ctx.strokeStyle = '#2B2648'; ctx.lineWidth = 6; ctx.strokeRect(wx0, wy0, wx1 - wx0, wy1 - wy0);
  // door
  const dOpen = Math.max(kf(t, [[3.25, 0], [3.35, 1], [3.55, 1], [3.65, 0]]), kf(t, [[3.85, 0], [3.95, 1], [4.1, 1], [4.2, 0]]));
  g = ctx.createLinearGradient(0, GY - 250, 0, GY); g.addColorStop(0, '#FFC877'); g.addColorStop(1, '#FF9A4D');
  ctx.fillStyle = g; ctx.fillRect(800, GY - 250, 100, 250);
  ctx.fillStyle = '#2E2550'; ctx.fillRect(800, GY - 250, 100 * (1 - dOpen * 0.85), 250);
  ctx.fillStyle = 'rgba(255,200,120,0.55)'; ctx.fillRect(812, GY - 236, 76 * (1 - dOpen * 0.85), 110);
  ctx.strokeStyle = '#2B2648'; ctx.lineWidth = 6; ctx.strokeRect(800, GY - 250, 100, 250);
  // awning
  for (let i = 0; i < 8; i++) {
    ctx.fillStyle = i % 2 ? '#FFF2E0' : '#FF5C8A';
    const ax = x0 - 10 + i * ((x1 - x0 + 20) / 8), aw = (x1 - x0 + 20) / 8;
    ctx.beginPath(); ctx.moveTo(ax, GY - 380); ctx.lineTo(ax + aw, GY - 380); ctx.lineTo(ax + aw, GY - 330); ctx.arc(ax + aw / 2, GY - 330, aw / 2, 0, Math.PI); ctx.closePath(); ctx.fill();
  }
  // neon sign: croissant/bread icon
  ctx.save(); ctx.shadowColor = '#FFB547'; ctx.shadowBlur = 25 * (1 + 0.1 * wave(t, 3)); ctx.strokeStyle = '#FFD9A0'; ctx.lineWidth = 6;
  ctx.beginPath(); ctx.ellipse(815, GY - 425, 60, 22, 0, 0, 7); ctx.stroke();
  for (let i = -1; i <= 1; i++) { ctx.beginPath(); ctx.moveTo(815 + i * 28 - 8, GY - 440); ctx.lineTo(815 + i * 28 + 8, GY - 412); ctx.stroke(); }
  ctx.restore();
  // warm light spill on pavement
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  g = ctx.createLinearGradient(0, GY - 10, 0, GY + 200); g.addColorStop(0, 'rgba(255,170,80,0.22)'); g.addColorStop(1, 'rgba(255,170,80,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(wx0, GY); ctx.lineTo(900, GY); ctx.lineTo(960, GY + 200); ctx.lineTo(600, GY + 200); ctx.fill();
  ctx.restore();
}
function drawHospital(t) {
  worldTransform();
  const x0 = 2900, x1 = 3560, top = GY - 560;
  ctx.fillStyle = '#1D2244'; ctx.fillRect(x0, top, x1 - x0, GY - top);
  for (let r = 0; r < 3; r++) for (let c = 0; c < 6; c++) {
    const lit = ((r * 7 + c * 3) % 5) < 2;
    ctx.fillStyle = lit ? 'rgba(140,220,255,0.35)' : 'rgba(80,90,150,0.25)';
    ctx.fillRect(x0 + 40 + c * 105, top + 120 + r * 95, 60, 55);
  }
  // entrance
  let g = ctx.createLinearGradient(0, GY - 230, 0, GY); g.addColorStop(0, '#CFF6FF'); g.addColorStop(1, '#6FD6F0');
  ctx.save(); ctx.shadowColor = '#7FE6FF'; ctx.shadowBlur = 50; ctx.fillStyle = g; ctx.fillRect(3010, GY - 230, 160, 230); ctx.restore();
  ctx.strokeStyle = '#2B2648'; ctx.lineWidth = 6; ctx.strokeRect(3010, GY - 230, 160, 230); ctx.beginPath(); ctx.moveTo(3090, GY - 230); ctx.lineTo(3090, GY); ctx.stroke();
  // cross sign
  ctx.save(); const pulse = 1 + 0.12 * wave(t, 1);
  ctx.shadowColor = '#FF4D6D'; ctx.shadowBlur = 45 * pulse; ctx.fillStyle = '#FF4D6D';
  const cx = 3250, cy = top + 55;
  ctx.beginPath(); ctx.roundRect(cx - 14, cy - 42, 28, 84, 6); ctx.fill(); ctx.beginPath(); ctx.roundRect(cx - 42, cy - 14, 84, 28, 6); ctx.fill();
  ctx.restore();
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  g = ctx.createLinearGradient(0, GY, 0, GY + 220); g.addColorStop(0, 'rgba(120,220,255,0.2)'); g.addColorStop(1, 'rgba(120,220,255,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(3010, GY); ctx.lineTo(3170, GY); ctx.lineTo(3230, GY + 220); ctx.lineTo(2950, GY + 220); ctx.fill(); ctx.restore();
}
function drawTree(x) {
  worldTransform();
  ctx.fillStyle = '#2A2050'; ctx.fillRect(x - 8, GY - 260, 16, 260);
  ctx.fillStyle = '#231B48';
  for (const [dx, dy, r] of [[0, -320, 95], [-70, -270, 70], [70, -270, 75], [0, -230, 80]]) { ctx.beginPath(); ctx.arc(x + dx, GY + dy, r, 0, 7); ctx.fill(); }
}

// ---------- bus drawing ----------
function drawBus(t, interiorFn) {
  const bx = busX(t); if (bx == null) return;
  worldTransform();
  const bg = BUS_GY, top = bg - 470, bot = bg - 40;
  const acc = busAccel(t);
  const tiltB = clamp(-acc / 9000, -0.02, 0.02);
  ctx.save(); ctx.translate(bx, bot); ctx.rotate(tiltB); ctx.translate(-bx, -bot);
  // headlight beam
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const hb = ctx.createLinearGradient(bx + 410, 0, bx + 900, 0); hb.addColorStop(0, 'rgba(255,245,210,0.35)'); hb.addColorStop(1, 'rgba(255,245,210,0)');
  ctx.fillStyle = hb; ctx.beginPath(); ctx.moveTo(bx + 405, bg - 120); ctx.lineTo(bx + 950, bg - 230); ctx.lineTo(bx + 950, bg + 40); ctx.lineTo(bx + 405, bg - 90); ctx.fill(); ctx.restore();
  // body
  ctx.fillStyle = '#262B52'; ctx.strokeStyle = '#14112A'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.roundRect(bx - 410, top, 820, bot - top, [34, 46, 22, 22]); ctx.fill(); ctx.stroke();
  // interior through windows
  const wins = [[-395, -245], [-230, -85], [-70, 75], [90, 235]];
  const wy0 = top + 40, wy1 = top + 260;
  const door = busDoor(t);
  ctx.save(); ctx.beginPath();
  for (const [a, b] of wins) ctx.roundRect(bx + a, wy0, b - a, wy1 - wy0, 12);
  ctx.roundRect(bx + 255, wy0, 120, bot - 30 - wy0, 10); // door glass
  ctx.clip();
  let g = ctx.createLinearGradient(0, wy0, 0, bot); g.addColorStop(0, '#7C86D6'); g.addColorStop(1, '#3B3F7A');
  ctx.fillStyle = g; ctx.fillRect(bx - 410, wy0, 820, bot - wy0);
  ctx.fillStyle = 'rgba(255,255,255,0.35)'; ctx.fillRect(bx - 400, wy0, 800, 10);
  // poles
  ctx.fillStyle = '#C9CCE8'; for (const p of [-170, 60, 230]) ctx.fillRect(bx + p - 3, wy0, 6, bot - wy0);
  // seats
  ctx.fillStyle = '#4A3E8C';
  for (const sx0 of [-330, -40, 160, 330]) { ctx.beginPath(); ctx.roundRect(bx + sx0 - 40, bg - 210, 18, 120, 8); ctx.fill(); }
  interiorFn && interiorFn(bx);
  ctx.restore();
  // window frames & reflections
  ctx.strokeStyle = '#14112A'; ctx.lineWidth = 6;
  for (const [a, b] of wins) { ctx.beginPath(); ctx.roundRect(bx + a, wy0, b - a, wy1 - wy0, 12); ctx.stroke(); }
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = 'rgba(255,255,255,0.06)';
  for (const [a, b] of wins) { ctx.beginPath(); ctx.moveTo(bx + a + 20, wy0); ctx.lineTo(bx + a + 60, wy0); ctx.lineTo(bx + a + 10, wy1); ctx.lineTo(bx + a - 30, wy1); ctx.fill(); }
  ctx.restore();
  // door panels
  ctx.fillStyle = 'rgba(40,46,90,0.55)'; ctx.strokeStyle = '#14112A';
  const pw = 60 * (1 - door * 0.85);
  ctx.beginPath(); ctx.rect(bx + 255, wy0, pw, bot - 30 - wy0); ctx.rect(bx + 375 - pw, wy0, pw, bot - 30 - wy0); ctx.fill(); ctx.stroke();
  // LED strip
  ctx.save(); ctx.shadowColor = '#3FF0DC'; ctx.shadowBlur = 18; ctx.fillStyle = '#3FF0DC'; ctx.fillRect(bx - 400, wy1 + 22, 640, 5); ctx.restore();
  // destination LED: heart pixel icon
  ctx.save(); ctx.fillStyle = '#100D22'; ctx.fillRect(bx + 120, top + 8, 200, 26);
  ctx.shadowColor = '#FFB547'; ctx.shadowBlur = 10; ctx.fillStyle = '#FFB547';
  const hp = ['0110110', '1111111', '0111110', '0011100', '0001000'];
  hp.forEach((row, ry) => [...row].forEach((c, rx) => { if (c === '1') ctx.fillRect(bx + 198 + rx * 4, top + 11 + ry * 4, 3, 3); }));
  for (let i = 0; i < 9; i++) { ctx.fillRect(bx + 130 + i * 6, top + 19, 3, 3); ctx.fillRect(bx + 240 + i * 8, top + 19, 3, 3); }
  ctx.restore();
  // lights
  ctx.save(); ctx.shadowColor = '#FFF4C8'; ctx.shadowBlur = 30; ctx.fillStyle = '#FFF4C8'; ctx.beginPath(); ctx.roundRect(bx + 392, bg - 125, 16, 32, 6); ctx.fill();
  ctx.shadowColor = '#FF3355'; ctx.fillStyle = '#FF3355'; ctx.beginPath(); ctx.roundRect(bx - 408, bg - 125, 12, 30, 5); ctx.fill(); ctx.restore();
  ctx.restore();
  // wheels
  const rot = bx / 48;
  for (const wxo of [-255, 255]) {
    ctx.save(); ctx.translate(bx + wxo, bot); ctx.fillStyle = '#0C0A18'; ctx.beginPath(); ctx.arc(0, 0, 50, 0, 7); ctx.fill();
    ctx.fillStyle = '#4A4570'; ctx.beginPath(); ctx.arc(0, 0, 24, 0, 7); ctx.fill();
    ctx.rotate(rot); ctx.strokeStyle = '#8C88B8'; ctx.lineWidth = 4; for (let i = 0; i < 3; i++) { ctx.rotate(Math.PI * 2 / 3); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(20, 0); ctx.stroke(); }
    ctx.restore();
  }
}

// ---------- rain ----------
const DROPS = (() => { const r = rnd(42); const a = []; for (let i = 0; i < 340; i++) { const near = r() < 0.3; a.push({ x: r() * W, y0: r() * 2400, k: Math.floor((near ? 30 : 22) + r() * 10), len: near ? 46 + r() * 30 : 22 + r() * 22, w: near ? 2.6 : 1.5, a: near ? 0.38 : 0.22 }); } return a; })();
function drawRain(t, shelters) {
  screenTransform();
  const shift = ((-CAM.x * CAM.z * (27 / 28) / CAM.z * 1) % W + W) % W; // loop-safe horizontal parallax
  const lampsS = LAMPS.map(l => [sx(l), sy(LAMP_TOP)]).filter(([x]) => x > -400 && x < W + 400);
  const gy = sy(GY);
  ctx.lineCap = 'round';
  for (const d of DROPS) {
    const span = H + 300;
    const y = ((d.y0 + t * d.k * span / T) % span) - 150;
    let x = ((d.x + shift + y * 0.12) % W + W) % W;
    if (y > gy + 40 + (d.x % 300)) continue;
    let blocked = false;
    for (const s of shelters) if (x > s.x0 && x < s.x1 && y > s.y) { blocked = true; break; }
    if (blocked) continue;
    let bright = 0;
    for (const [lx, ly] of lampsS) { if (y > ly) { const half = 16 + (y - ly) / (gy - ly) * 270 * CAM.z; if (Math.abs(x - lx) < half) bright = Math.max(bright, 1 - Math.abs(x - lx) / half); } }
    ctx.strokeStyle = bright > 0 ? `rgba(255,236,200,${d.a + 0.45 * bright})` : `rgba(170,185,255,${d.a})`;
    ctx.lineWidth = d.w;
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - d.len * 0.12, y - d.len); ctx.stroke();
  }
  // ripples on ground (loop safe)
  for (let i = 0; i < 46; i++) {
    const r = rnd(i + 100); const per = T / (20 + Math.floor(r() * 12));
    const cyc = Math.floor((t + r() * per) / per), ph = ((t + r() * per) % per) / per;
    const rr = rnd(i * 31 + ((cyc % Math.round(T / per)) + Math.round(T / per)) % Math.round(T / per) * 7);
    const x = rr() * W, y = gy + 15 + rr() * (H - gy - 80);
    const k = (y - gy) / (H - gy);
    ctx.strokeStyle = `rgba(190,200,255,${0.28 * (1 - ph)})`; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.ellipse(x, y, 4 + ph * (20 + 30 * k), (1.5 + ph * (5 + 8 * k)), 0, 0, 7); ctx.stroke();
  }
  // splashes on umbrellas
  for (const s of shelters) {
    for (let i = 0; i < 6; i++) {
      const per = T / 60, ph = ((t + i * per / 6) % per) / per;
      const ang = Math.PI + (i + 0.5) / 6 * Math.PI;
      const px = s.cx + Math.cos(ang) * s.r * 0.9, py = s.y + Math.sin(ang) * s.r * 0.35 - 6;
      ctx.fillStyle = `rgba(220,230,255,${0.6 * (1 - ph)})`;
      ctx.beginPath(); ctx.arc(px + (i % 2 ? 1 : -1) * ph * 14, py - Math.sin(ph * Math.PI) * 12, 2.2, 0, 7); ctx.fill();
    }
    // drips from canopy edges
    for (const ex of [-1, 1]) {
      const per = T / 30, ph = ((t + (ex > 0 ? per / 2 : 0)) % per) / per;
      ctx.fillStyle = `rgba(200,215,255,${0.7 * (1 - ph)})`;
      ctx.beginPath(); ctx.arc(s.cx + ex * s.r * 0.98, s.y + 6 + ph * 160, 2.6, 0, 7); ctx.fill();
    }
  }
}
