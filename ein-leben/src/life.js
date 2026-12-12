// ---------- "Ein Leben" environment: seasons follow the life (all periodic in t) ----------
LAMPS.length = 0; LAMPS.push(-840, 0, 840, 1680, 2520, 3360);
const TREES = [-420, 420, 1260, 2100, 2940];
const BENCH_X = LOOP - 180, BLANKET_X = LOOP - 60;
const BALLOON = '#FF3B5C';
function hexMix(a, b, k) { const A = hex2rgb(a), B = hex2rgb(b); return '#' + A.map((v, i) => Math.round(lerp(v, B[i], k)).toString(16).padStart(2, '0')).join(''); }
function seasonW(t) {
  t = ((t % 24) + 24) % 24;
  if (t < 10.5) { const a = ss(t, 3.5, 4.5); return { sp: 1 - a, su: a, au: 0, wi: 0 }; }
  if (t < 16.5) { const b = ss(t, 10.5, 11.5); return { sp: 0, su: 1 - b, au: b, wi: 0 }; }
  if (t < 21.5) { const c = ss(t, 16.5, 17.5); return { sp: 0, su: 0, au: 1 - c, wi: c }; }
  const d = ss(t, 21.5, 22.5); return { sp: d, su: 0, au: 0, wi: 1 - d };
}
const seasonCol = (w, sp, su, au, wi) => { let c = hexMix(sp, su, w.su); c = hexMix(c, au, w.au); return hexMix(c, wi, w.wi); };
function drawSky(t) {
  screenTransform();
  const w = seasonW(t);
  const top = seasonCol(w, '#140A2A', '#06142A', '#1A0E1E', '#060C22');
  const mid = seasonCol(w, '#3A1A4E', '#0E3A4A', '#4A2422', '#1E2C6A');
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, top); g.addColorStop(0.35, hexMix(top, mid, 0.5)); g.addColorStop(0.6, mid); g.addColorStop(0.68, hexMix(mid, '#000000', 0.4)); g.addColorStop(1, '#06050C');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const blobs = [[200, 520, seasonCol(w, '#FF5C8A', '#3FF0DC', '#FF8A3D', '#5CC8FF'), 0.11], [880, 430, seasonCol(w, '#B98CFF', '#5CC8FF', '#FFB547', '#B98CFF'), 0.09], [560, 780, seasonCol(w, '#FFB3D1', '#5EF0A0', '#FF5C3A', '#8FE3FF'), 0.10]];
  blobs.forEach(([x, y, c, a], i) => {
    const X = x + wave(t, 1 / 24, i * 2) * 80, Y = y + wave(t, 2 / 24, i) * 40;
    const gg = ctx.createRadialGradient(X, Y, 0, X, Y, 520); gg.addColorStop(0, rgba(c, a)); gg.addColorStop(1, rgba(c, 0));
    ctx.fillStyle = gg; ctx.fillRect(0, 0, W, H);
  });
  // moon
  const mg = ctx.createRadialGradient(860, 470, 20, 860, 470, 220); mg.addColorStop(0, 'rgba(220,225,255,0.3)'); mg.addColorStop(1, 'rgba(220,225,255,0)');
  ctx.fillStyle = mg; ctx.fillRect(630, 240, 460, 460);
  ctx.restore();
  ctx.fillStyle = '#EEF0FF'; ctx.beginPath(); ctx.arc(860, 470, 44, 0, 7); ctx.fill();
  ctx.fillStyle = 'rgba(160,170,220,0.3)'; ctx.beginPath(); ctx.arc(846, 460, 9, 0, 7); ctx.arc(874, 486, 6, 0, 7); ctx.fill();
  farCity(0.3, LOOP * 0.3, 7, seasonCol(w, '#1F1440', '#0E2440', '#2A1630', '#13204E'), 260, 620, 0.22);
  farCity(0.6, LOOP * 0.6, 11, seasonCol(w, '#160E2C', '#0A1A2E', '#1E1022', '#0C1436'), 180, 420, 0.12);
}
function drawGrass(t) {
  screenTransform();
  const w = seasonW(t);
  const c1 = seasonCol(w, '#5FBF8A', '#2FA866', '#C9762E', '#E2EAFF'), c2 = seasonCol(w, '#2E7A55', '#1C6B45', '#7A3E1E', '#9AA8D6');
  const gy = sy(GY), g2 = sy(GY + 30);
  const g = ctx.createLinearGradient(0, gy - 8, 0, g2); g.addColorStop(0, c1); g.addColorStop(1, c2);
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(0, g2);
  for (let x = 0; x <= W; x += 30) { const wx = (x - W / 2) / CAM.z + CAM.x; ctx.lineTo(x, gy - 6 - 4 * Math.sin(wx * 2 * Math.PI * 14 / LOOP) - 3 * Math.sin(wx * 2 * Math.PI * 37 / LOOP)); }
  ctx.lineTo(W, g2); ctx.closePath(); ctx.fill();
  // flowers in spring / summer
  const fl = w.sp + w.su * 0.6;
  if (fl > 0.02) {
    for (let i = 0; i < 60; i++) {
      const wx0 = (i * 97.3) % LOOP;
      for (const X0 of [wx0 - LOOP, wx0, wx0 + LOOP]) {
        const x = sx(X0); if (x < -10 || x > W + 10) continue;
        const y = gy - 4 + (i * 13 % 9) * CAM.z;
        const c = ['#FFB3D1', '#FFFFFF', '#FFD23F', '#B98CFF'][i % 4];
        ctx.fillStyle = rgba(c, 0.9 * fl); ctx.beginPath(); ctx.arc(x, y, 3.2 * CAM.z, 0, 7); ctx.fill();
      }
    }
  }
}
function drawTree(x, t) {
  worldTransform();
  const w = seasonW(t);
  ctx.strokeStyle = '#2A2040'; ctx.lineCap = 'round';
  ctx.lineWidth = 22; ctx.beginPath(); ctx.moveTo(x, GY); ctx.lineTo(x, GY - 300); ctx.stroke();
  const br = [[0, -300, -90, -420], [0, -280, 100, -400], [0, -330, 10, -470], [-50, -370, -140, -390], [60, -360, 150, -370]];
  ctx.lineWidth = 10;
  for (const [x0, y0, x1, y1] of br) { ctx.beginPath(); ctx.moveTo(x + x0, GY + y0); ctx.quadraticCurveTo(x + (x0 + x1) / 2, GY + Math.min(y0, y1) - 10, x + x1, GY + y1); ctx.stroke(); }
  // foliage
  const fa = 1 - w.wi * 0.97;
  const fc = seasonCol(w, '#FF9EC4', '#2FA866', '#FF7A2E', '#FF7A2E');
  const fc2 = seasonCol(w, '#FFD0E2', '#5ED18F', '#FFB547', '#FFB547');
  if (fa > 0.02) {
    const B = [[-90, -420, 70], [90, -410, 75], [0, -480, 85], [-150, -380, 50], [150, -370, 50], [40, -400, 60], [-40, -380, 55]];
    const sway = 4 * wave(t, 0.25, ((x % LOOP) + LOOP) % LOOP);
    ctx.save(); ctx.globalAlpha = fa;
    for (const [dx, dy, r] of B) { ctx.fillStyle = fc; ctx.beginPath(); ctx.arc(x + dx + sway, GY + dy, r, 0, 7); ctx.fill(); }
    for (const [dx, dy, r] of B) { ctx.fillStyle = fc2; ctx.beginPath(); ctx.arc(x + dx + sway - r * 0.25, GY + dy - r * 0.3, r * 0.45, 0, 7); ctx.fill(); }
    if (w.sp > 0.05) { ctx.globalAlpha = fa * w.sp; ctx.fillStyle = '#FFFFFF'; for (let i = 0; i < 24; i++) { const a = i * 2.4, rr = 40 + (i * 37) % 70; ctx.beginPath(); ctx.arc(x + Math.cos(a) * rr * 1.4 + sway, GY - 430 + Math.sin(a) * rr * 0.7, 4, 0, 7); ctx.fill(); } }
    ctx.restore();
  }
  if (w.wi > 0.02) { ctx.save(); ctx.globalAlpha = w.wi; ctx.strokeStyle = '#E6EEFF'; ctx.lineWidth = 6; for (const [x0, y0, x1, y1] of br) { ctx.beginPath(); ctx.moveTo(x + x0, GY + y0 - 6); ctx.quadraticCurveTo(x + (x0 + x1) / 2, GY + Math.min(y0, y1) - 16, x + x1, GY + y1 - 6); ctx.stroke(); } ctx.restore(); }
}
function drawBlanket(x) {
  worldTransform(); ctx.save(); ctx.translate(x, GY - 2); ctx.scale(1, 0.2);
  ctx.fillStyle = '#B98CFF'; ctx.beginPath(); ctx.ellipse(0, 0, 80, 60, 0, 0, 7); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.35)'; for (let i = -2; i <= 2; i++) { ctx.beginPath(); ctx.ellipse(i * 30, 0, 6, 50, 0, 0, 7); ctx.fill(); }
  ctx.restore();
}
// particles: petals / fireflies / leaves / snow
const PART = (() => { const r = rnd(5); const a = []; for (let i = 0; i < 260; i++) a.push({ x: r() * W, y0: r() * 2400, k: 1 + Math.floor(r() * 3), sz: 0.7 + r() * 0.8, sw: 15 + r() * 40, sf: 1 + Math.floor(r() * 4), ph: r() * 6.28, c: Math.floor(r() * 3), near: r() < 0.25 }); return a; })();
function drawParticles(t) {
  screenTransform();
  const w = seasonW(t), gy = sy(GY);
  const shiftRaw = -CAM.x * (1080 * 4 / LOOP);
  const span = H + 200;
  PART.forEach((d, i) => {
    const typ = i % 3; // 0 petals/leaves, 1 snow, 2 fireflies
    const par = d.near ? 1 : 0.5;
    const x = ((d.x + ((shiftRaw * par) % W) + d.sw * Math.sin(2 * Math.PI * d.sf * t / T + d.ph)) % W + W) % W;
    if (typ === 0) {
      const a = Math.max(w.sp, w.au); if (a < 0.02) return;
      const y = ((d.y0 + t * d.k * span / T) % span) - 100; if (y > gy + 10) return;
      const rot = 2 * Math.PI * d.sf * t / T * 3 + d.ph, s = d.sz * (d.near ? 1.6 : 1);
      ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(1, 0.5 + 0.5 * Math.sin(rot * 2 + d.ph));
      if (w.sp > 0.02) { ctx.globalAlpha = w.sp * 0.9; ctx.fillStyle = ['#FFB3D1', '#FFD0E2', '#FF9EC4'][d.c]; ctx.beginPath(); ctx.ellipse(0, 0, 7 * s, 4.5 * s, 0, 0, 7); ctx.fill(); }
      if (w.au > 0.02) { ctx.globalAlpha = w.au * 0.95; ctx.fillStyle = ['#FF7A2E', '#FFB547', '#E0442E'][d.c]; ctx.beginPath(); ctx.moveTo(-10 * s, 0); ctx.quadraticCurveTo(0, -7 * s, 10 * s, 0); ctx.quadraticCurveTo(0, 7 * s, -10 * s, 0); ctx.fill(); }
      ctx.restore();
    } else if (typ === 1) {
      if (w.wi < 0.02) return;
      const y = ((d.y0 + t * (d.k + 2) * span / T) % span) - 100; if (y > gy + 20) return;
      ctx.fillStyle = `rgba(230,238,255,${0.75 * w.wi})`; ctx.beginPath(); ctx.arc(x, y, (d.near ? 4.5 : 2.2) * d.sz, 0, 7); ctx.fill();
    } else {
      if (w.su < 0.02 || i % 2) return;
      const y = gy - 120 - (d.y0 % 700) + 40 * Math.sin(2 * Math.PI * d.sf * t / T * 2 + d.ph);
      const bl = Math.max(0, Math.sin(2 * Math.PI * (d.k + 1) * t / T * 6 + d.ph));
      ctx.save(); ctx.globalCompositeOperation = 'lighter';
      const g = ctx.createRadialGradient(x, y, 0, x, y, 16); g.addColorStop(0, `rgba(220,255,140,${0.8 * bl * w.su})`); g.addColorStop(1, 'rgba(220,255,140,0)');
      ctx.fillStyle = g; ctx.fillRect(x - 16, y - 16, 32, 32); ctx.restore();
    }
  });
}
// ---- objects ----
function drawBalloon(bx, by, hx, hy, t) {
  ctx.save();
  ctx.strokeStyle = 'rgba(255,255,255,0.75)'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(hx, hy); ctx.quadraticCurveTo((hx + bx) / 2 + 12 * Math.sin(2 * Math.PI * qf(1) * t), (hy + by) / 2 + 20, bx, by + 40); ctx.stroke();
  ctx.shadowColor = BALLOON; ctx.shadowBlur = 30;
  const g = ctx.createRadialGradient(bx - 10, by - 14, 4, bx, by, 40); g.addColorStop(0, '#FF9AAE'); g.addColorStop(0.5, BALLOON); g.addColorStop(1, '#B0102E');
  ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(bx, by, 30, 37, 0, 0, 7); ctx.fill();
  ctx.shadowBlur = 0; ctx.fillStyle = '#B0102E'; ctx.beginPath(); ctx.moveTo(bx - 5, by + 42); ctx.lineTo(bx + 5, by + 42); ctx.lineTo(bx, by + 35); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.beginPath(); ctx.ellipse(bx - 11, by - 15, 6, 10, -0.4, 0, 7); ctx.fill();
  ctx.restore();
}
function drawBook(x, y, ang) { ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.fillStyle = '#5CC8FF'; ctx.strokeStyle = '#1B3550'; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.roundRect(-16, -12, 32, 24, 3); ctx.fill(); ctx.stroke(); ctx.fillStyle = '#FFFFFF'; ctx.fillRect(-12, -3, 18, 3); ctx.restore(); }
function drawPhone(x, y) { ctx.save(); ctx.fillStyle = '#14112A'; ctx.beginPath(); ctx.roundRect(x - 7, y - 12, 14, 24, 3); ctx.fill(); ctx.fillStyle = '#8FD3FF'; ctx.shadowColor = '#8FD3FF'; ctx.shadowBlur = 16; ctx.fillRect(x - 5, y - 9, 10, 17); ctx.restore(); }
function ageFlash(x, y, age) {
  if (age < 0 || age > 0.7) return; const k = age / 0.7;
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  ctx.strokeStyle = `rgba(255,255,255,${0.8 * (1 - k)})`; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.arc(x, y, 20 + 110 * easeOut(k), 0, 7); ctx.stroke();
  for (let i = 0; i < 10; i++) { const a = i / 10 * 6.28, d = 30 + 90 * easeOut(k); const px = x + Math.cos(a) * d, py = y + Math.sin(a) * d, s = 6 * (1 - k);
    ctx.fillStyle = `rgba(255,255,255,${1 - k})`; ctx.beginPath(); ctx.moveTo(px, py - s); ctx.lineTo(px + s * 0.3, py); ctx.lineTo(px, py + s); ctx.lineTo(px - s * 0.3, py); ctx.fill(); }
  ctx.restore();
}
