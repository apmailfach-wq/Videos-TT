// ---------- winter props & objects ----------
const SCARF = '#FF3B5C';
function snowCap(x0, x1, y, h = 10) {
  ctx.fillStyle = '#E6EEFF';
  ctx.beginPath(); ctx.moveTo(x0 - 4, y + 2);
  const n = Math.max(2, Math.floor((x1 - x0) / 30));
  for (let i = 0; i <= n; i++) { const x = lerp(x0 - 4, x1 + 4, i / n); ctx.lineTo(x, y - h * (0.6 + 0.4 * Math.sin(i * 2.3 + (((x0 % LOOP) + LOOP) % LOOP)))); }
  ctx.lineTo(x1 + 4, y + 2); ctx.closePath(); ctx.fill();
}
function drawLampW(lx) {
  drawLamp(lx); worldTransform(); snowCap(lx - 24, lx + 24, LAMP_TOP - 14, 9);
}
function drawGarlands(t) {
  worldTransform();
  const ls = [...LAMPS].sort((a, b) => a - b);
  for (let i = 0; i < ls.length - 1; i++) {
    const a = ls[i], b = ls[i + 1]; if (b - a > 950) continue;
    if (sx(b) < -50 || sx(a) > W + 50) continue;
    const y0 = LAMP_TOP + 40, sag = 95;
    ctx.strokeStyle = '#1A1F3A'; ctx.lineWidth = 2.5; ctx.beginPath();
    for (let k = 0; k <= 30; k++) { const u = k / 30, x = lerp(a, b, u), y = y0 + sag * 4 * u * (1 - u); k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
    ctx.stroke();
    const pal = ['#FF4D6D', '#FFD23F', '#5CC8FF', '#5EF0A0', '#B98CFF'];
    const nb = Math.round((b - a) / 55);
    for (let k = 1; k < nb; k++) {
      const u = k / nb, x = lerp(a, b, u), y = y0 + sag * 4 * u * (1 - u) + 7;
      const id = k + Math.round(((a % LOOP) + LOOP) % LOOP);
      const c = pal[id % 5];
      const tw = 0.65 + 0.35 * Math.sin(2 * Math.PI * qf(0.5) * t * 2 + id * 1.7);
      ctx.save(); ctx.globalCompositeOperation = 'lighter';
      const g = ctx.createRadialGradient(x, y, 0, x, y, 26); g.addColorStop(0, rgba(c, 0.55 * tw)); g.addColorStop(1, rgba(c, 0));
      ctx.fillStyle = g; ctx.fillRect(x - 26, y - 26, 52, 52); ctx.restore();
      ctx.fillStyle = mix(c, '#FFFFFF', 0.45 * tw); ctx.beginPath(); ctx.ellipse(x, y, 5, 7, 0, 0, 7); ctx.fill();
    }
  }
}
function drawSnowGround(t) {
  screenTransform();
  const gy = sy(GY), g2 = sy(GY + 30);
  const g = ctx.createLinearGradient(0, gy - 6, 0, g2);
  g.addColorStop(0, '#DCE6FF'); g.addColorStop(1, '#8D9CCB');
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(0, g2);
  for (let x = 0; x <= W; x += 40) { const wx = (x - W / 2) / CAM.z + CAM.x; ctx.lineTo(x, gy - 6 - 4 * Math.sin(wx * 2 * Math.PI * 14 / LOOP) - 3 * Math.sin(wx * 2 * Math.PI * 37 / LOOP)); }
  ctx.lineTo(W, g2); ctx.closePath(); ctx.fill();
  // sparkles in the snow (world anchored, loop safe)
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 40; i++) {
    const wx0 = i * 103.7 % LOOP; let wx = wx0 + Math.floor((CAM.x - wx0 + 800) / LOOP) * LOOP;
    for (const X of [wx, wx + LOOP, wx - LOOP]) {
      const x = sx(X); if (x < 0 || x > W) continue;
      const y = gy + 4 + (i * 37 % 20) * CAM.z;
      const tw = Math.max(0, Math.sin(2 * Math.PI * qf(0.75) * t + i * 2.1)); if (tw < 0.6) continue;
      ctx.fillStyle = `rgba(255,255,255,${(tw - 0.6) * 2})`; ctx.fillRect(x - 1, y - 1, 3, 3);
    }
  }
  ctx.restore();
}
const FLAKES = (() => { const r = rnd(99); const a = []; for (let i = 0; i < 420; i++) { const near = r() < 0.22; a.push({ x: r() * W, y0: r() * 2400, k: near ? 5 + Math.floor(r() * 3) : 2 + Math.floor(r() * 3), r: near ? 4 + r() * 4 : 1.4 + r() * 2.2, a: near ? 0.75 : 0.55, sw: 10 + r() * 30, sf: 1 + Math.floor(r() * 5), ph: r() * 6.28 }); } return a; })();
function drawSnow(t) {
  screenTransform();
  const shiftRaw = -CAM.x * (1080 * 4 / LOOP);
  const lampsS = LAMPS.map(l => [sx(l), sy(LAMP_TOP)]).filter(([x]) => x > -400 && x < W + 400);
  const gy = sy(GY);
  for (const d of FLAKES) {
    const span = H + 200;
    const y = ((d.y0 + t * d.k * span / T) % span) - 100;
    if (y > gy + 20 + (d.x % 260) * 1.5) continue;
    const x = ((d.x + ((shiftRaw * (d.r > 4 ? 1 : 0.5)) % W) + d.sw * Math.sin(2 * Math.PI * d.sf * t / T + d.ph)) % W + W) % W;
    let bright = 0;
    for (const [lx, ly] of lampsS) { if (y > ly) { const half = 16 + (y - ly) / (gy - ly) * 270 * CAM.z; if (Math.abs(x - lx) < half) bright = Math.max(bright, 1 - Math.abs(x - lx) / half); } }
    ctx.fillStyle = bright > 0 ? `rgba(255,240,215,${Math.min(1, d.a + 0.3 * bright)})` : `rgba(225,235,255,${d.a})`;
    if (d.r > 4) { ctx.save(); ctx.shadowColor = 'rgba(255,255,255,0.6)'; ctx.shadowBlur = 8; }
    ctx.beginPath(); ctx.arc(x, y, d.r, 0, 7); ctx.fill();
    if (d.r > 4) ctx.restore();
  }
}
function drawMoon(t) {
  screenTransform(); ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const x = 860, y = 470;
  const g = ctx.createRadialGradient(x, y, 20, x, y, 220); g.addColorStop(0, 'rgba(200,220,255,0.35)'); g.addColorStop(1, 'rgba(200,220,255,0)');
  ctx.fillStyle = g; ctx.fillRect(x - 230, y - 230, 460, 460); ctx.restore();
  ctx.fillStyle = '#E8EEFF'; ctx.beginPath(); ctx.arc(860, 470, 46, 0, 7); ctx.fill();
  ctx.fillStyle = 'rgba(160,175,220,0.35)'; ctx.beginPath(); ctx.arc(845, 460, 9, 0, 7); ctx.arc(875, 488, 6, 0, 7); ctx.fill();
}
// --- seg0 props: crate + guitar case (also at LOOP)
function drawBusk(O) {
  worldTransform();
  const x = O + 150;
  ctx.fillStyle = '#5A3B2A'; ctx.strokeStyle = '#2A1A14'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.roundRect(x - 40, GY - 74, 80, 74, 4); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(x - 40, GY - 37); ctx.lineTo(x + 40, GY - 37); ctx.stroke();
  snowCap(x - 40, x + 40, GY - 74, 7);
  // open guitar case
  const cx = O + 270;
  ctx.fillStyle = '#1C1A2E'; ctx.beginPath(); ctx.ellipse(cx, GY - 8, 62, 14, 0, 0, 7); ctx.fill();
  ctx.fillStyle = '#7A2E4A'; ctx.beginPath(); ctx.ellipse(cx, GY - 10, 54, 9, 0, 0, 7); ctx.fill();
  ctx.fillStyle = '#FFD23F'; for (const [dx, dy] of [[-20, -11], [6, -9], [24, -12]]) { ctx.beginPath(); ctx.ellipse(cx + dx, GY + dy, 5, 2.5, 0, 0, 7); ctx.fill(); }
}
// --- chestnut stand
function drawStand(t) {
  worldTransform();
  const x0 = 560, x1 = 860, top = GY - 420;
  // back wall + warm interior
  let g = ctx.createLinearGradient(0, top + 80, 0, GY - 130); g.addColorStop(0, '#FFB86B'); g.addColorStop(1, '#E0702E');
  ctx.save(); ctx.shadowColor = '#FFB547'; ctx.shadowBlur = 50; ctx.fillStyle = g; ctx.fillRect(x0 + 20, top + 80, x1 - x0 - 40, 210); ctx.restore();
  // roof
  ctx.fillStyle = '#3A2440'; ctx.beginPath(); ctx.moveTo(x0 - 40, top + 85); ctx.lineTo((x0 + x1) / 2, top - 10); ctx.lineTo(x1 + 40, top + 85); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#E6EEFF'; ctx.beginPath(); ctx.moveTo(x0 - 44, top + 86); ctx.lineTo((x0 + x1) / 2, top - 16); ctx.lineTo(x1 + 44, top + 86); ctx.lineTo(x1 + 30, top + 90); ctx.lineTo((x0 + x1) / 2, top + 6); ctx.lineTo(x0 - 30, top + 90); ctx.closePath(); ctx.fill();
  // posts
  ctx.fillStyle = '#3A2440'; ctx.fillRect(x0 + 6, top + 80, 16, GY - top - 80); ctx.fillRect(x1 - 22, top + 80, 16, GY - top - 80);
  // roof bulbs
  for (let i = 0; i < 9; i++) { const x = lerp(x0 - 20, x1 + 20, i / 8), y = top + 94; const c = ['#FFD23F', '#FF4D6D', '#5EF0A0'][i % 3]; const tw = 0.6 + 0.4 * Math.sin(2 * Math.PI * qf(1) * t + i); ctx.save(); ctx.shadowColor = c; ctx.shadowBlur = 16 * tw; ctx.fillStyle = mix(c, '#FFFFFF', 0.3 * tw); ctx.beginPath(); ctx.arc(x, y, 5, 0, 7); ctx.fill(); ctx.restore(); }
  // chestnut icon (sign)
  ctx.save(); ctx.shadowColor = '#FFB547'; ctx.shadowBlur = 20; ctx.strokeStyle = '#FFD9A0'; ctx.lineWidth = 5;
  const sx0 = (x0 + x1) / 2, sy0 = top + 40;
  ctx.beginPath(); ctx.moveTo(sx0 - 22, sy0 + 10); ctx.quadraticCurveTo(sx0, sy0 - 34, sx0 + 22, sy0 + 10); ctx.quadraticCurveTo(sx0, sy0 + 20, sx0 - 22, sy0 + 10); ctx.stroke(); ctx.restore();
  // roasting pan with steam
  ctx.fillStyle = '#222'; ctx.beginPath(); ctx.ellipse(x1 - 80, GY - 136, 46, 10, 0, 0, 7); ctx.fill();
  ctx.fillStyle = '#8A4B26'; for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.arc(x1 - 110 + i * 12, GY - 140, 6, 0, 7); ctx.fill(); }
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 3; i++) { ctx.beginPath(); for (let k = 0; k <= 14; k++) { const yy = GY - 150 - k * 9, xx = x1 - 95 + i * 16 + Math.sin(k * 0.5 - 2 * Math.PI * qf(1) * t + i) * (3 + k * 0.6); k ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy); } ctx.strokeStyle = 'rgba(255,255,255,0.22)'; ctx.lineWidth = 5; ctx.stroke(); }
  ctx.restore();
}
function drawStandCounter() {
  worldTransform();
  const x0 = 560, x1 = 860;
  ctx.fillStyle = '#5A3B2A'; ctx.strokeStyle = '#2A1A14'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.roundRect(x0, GY - 130, x1 - x0, 130, 4); ctx.fill(); ctx.stroke();
  ctx.strokeStyle = 'rgba(0,0,0,0.25)'; for (let i = 1; i < 6; i++) { ctx.beginPath(); ctx.moveTo(x0 + i * 50, GY - 128); ctx.lineTo(x0 + i * 50, GY); ctx.stroke(); }
  // greenery + bulbs on counter
  ctx.strokeStyle = '#1F5A3A'; ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(x0, GY - 126); ctx.quadraticCurveTo((x0 + x1) / 2, GY - 100, x1, GY - 126); ctx.stroke();
  snowCap(x0, x1, GY - 130, 6);
}
function drawCone(x, y, sc = 1, t = 0) {
  ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc);
  ctx.fillStyle = '#C89A62'; ctx.strokeStyle = '#6B4A2A'; ctx.lineWidth = 2.5;
  ctx.beginPath(); ctx.moveTo(-16, -22); ctx.lineTo(16, -22); ctx.lineTo(0, 20); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#7A3E1E'; for (const [dx, dy] of [[-8, -26], [2, -28], [10, -25], [-3, -32]]) { ctx.beginPath(); ctx.arc(dx, dy, 6, 0, 7); ctx.fill(); }
  ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 2; i++) { ctx.beginPath(); for (let k = 0; k <= 10; k++) { const yy = -34 - k * 6, xx = (i - 0.5) * 10 + Math.sin(k * 0.6 - 2 * Math.PI * qf(1.2) * t + i * 2) * (2 + k * 0.5); k ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy); } ctx.strokeStyle = 'rgba(255,255,255,0.4)'; ctx.lineWidth = 3; ctx.stroke(); }
  ctx.restore();
}
function drawStroller(x, t, lit, babyFace) {
  worldTransform(); ctx.save(); ctx.translate(x, GY);
  const rock = babyFace === 'cry' ? Math.sin(2 * Math.PI * qf(1.6) * t) * 0.04 : 0;
  const col = COL.mother;
  ctx.rotate(rock);
  if (lit > 0.01) { ctx.shadowColor = rgba(col, 0.8 * lit); ctx.shadowBlur = 18 * lit; }
  const fill = mix('#4A4570', '#F4F0FF', lit), line = mix('#1B1832', col, lit);
  ctx.strokeStyle = line; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.moveTo(-58, -150); ctx.lineTo(-38, -70); ctx.stroke(); // handle
  ctx.fillStyle = fill; ctx.beginPath(); ctx.moveTo(-45, -75); ctx.lineTo(55, -75); ctx.quadraticCurveTo(58, -30, 30, -30); ctx.lineTo(-30, -30); ctx.quadraticCurveTo(-48, -40, -45, -75); ctx.fill(); ctx.stroke();
  // hood
  ctx.fillStyle = mix('#3A3560', col, 0.4 + 0.5 * lit); ctx.beginPath(); ctx.moveTo(10, -75); ctx.quadraticCurveTo(20, -125, 60, -75); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.shadowBlur = 0;
  // baby
  const bx = -8, by = -84;
  ctx.fillStyle = mix('#5A5478', '#FFF2EA', lit); ctx.beginPath(); ctx.arc(bx, by, 15, 0, 7); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#1A1730'; ctx.strokeStyle = '#1A1730'; ctx.lineWidth = 2;
  if (babyFace === 'cry') {
    ctx.beginPath(); ctx.moveTo(bx - 8, by - 3); ctx.lineTo(bx - 3, by - 1); ctx.moveTo(bx + 3, by - 1); ctx.lineTo(bx + 8, by - 3); ctx.stroke();
    const m = 3 + 2 * Math.abs(Math.sin(2 * Math.PI * qf(3) * t)); ctx.beginPath(); ctx.ellipse(bx, by + 6, 4, m, 0, 0, 7); ctx.fill();
    ctx.fillStyle = 'rgba(143,211,255,0.95)'; const ph = (t * 1.5) % 1; ctx.beginPath(); ctx.arc(bx - 9, by + ph * 14, 2.4, 0, 7); ctx.arc(bx + 9, by + ((ph + 0.5) % 1) * 14, 2.4, 0, 7); ctx.fill();
  } else {
    ctx.beginPath(); ctx.arc(bx - 5, by - 1, 3, Math.PI * 1.1, Math.PI * 1.9); ctx.stroke(); ctx.beginPath(); ctx.arc(bx + 5, by - 1, 3, Math.PI * 1.1, Math.PI * 1.9); ctx.stroke();
    ctx.beginPath(); ctx.arc(bx, by + 4, 4, 0.2, Math.PI - 0.2); ctx.stroke();
    ctx.fillStyle = 'rgba(255,122,162,0.5)'; ctx.beginPath(); ctx.arc(bx - 9, by + 4, 3, 0, 7); ctx.arc(bx + 9, by + 4, 3, 0, 7); ctx.fill();
  }
  // wheels
  ctx.fillStyle = '#14112A'; ctx.strokeStyle = line; ctx.lineWidth = 3;
  for (const wx of [-28, 36]) { ctx.beginPath(); ctx.arc(wx, -16, 15, 0, 7); ctx.fill(); ctx.stroke(); }
  ctx.restore();
}
function drawIce(x) {
  worldTransform(); ctx.save(); ctx.translate(x, GY - 2); ctx.scale(1, 0.18);
  const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 90); g.addColorStop(0, 'rgba(190,240,255,0.85)'); g.addColorStop(1, 'rgba(160,220,255,0.2)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(0, 0, 90, 60, 0, 0, 7); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.9)'; ctx.beginPath(); ctx.ellipse(-25, -15, 30, 10, 0, 0, 7); ctx.fill(); ctx.restore();
}
function drawFedora(x, y, ang, lit = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
  ctx.fillStyle = mix('#2A2845', '#4B3F78', lit); ctx.strokeStyle = mix('#1B1832', COL.oldman, lit); ctx.lineWidth = 3;
  ctx.beginPath(); ctx.ellipse(0, 0, 45, 9, 0, 0, 7); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-26, -28, 52, 27, 8); ctx.fill(); ctx.stroke();
  ctx.restore();
}
function drawToyShop(t) {
  worldTransform();
  const x0 = 2700, x1 = 3080, top = GY - 520;
  ctx.fillStyle = '#1A2150'; ctx.fillRect(x0 - 30, top, x1 - x0 + 60, GY - top);
  const wy0 = GY - 380, wy1 = GY - 110;
  let g = ctx.createLinearGradient(0, wy0, 0, wy1); g.addColorStop(0, '#FFC2D6'); g.addColorStop(1, '#FF7AA2');
  ctx.save(); ctx.shadowColor = '#FF7AA2'; ctx.shadowBlur = 60; ctx.fillStyle = g; ctx.fillRect(x0, wy0, x1 - x0, wy1 - wy0); ctx.restore();
  // teddy
  ctx.fillStyle = '#B5652A'; const tx = x0 + 90, ty = wy1 - 50;
  ctx.beginPath(); ctx.arc(tx, ty, 34, 0, 7); ctx.arc(tx, ty - 50, 24, 0, 7); ctx.fill();
  ctx.beginPath(); ctx.arc(tx - 18, ty - 68, 9, 0, 7); ctx.arc(tx + 18, ty - 68, 9, 0, 7); ctx.fill();
  ctx.fillStyle = '#1A1730'; ctx.beginPath(); ctx.arc(tx - 8, ty - 54, 3, 0, 7); ctx.arc(tx + 8, ty - 54, 3, 0, 7); ctx.fill();
  // gifts
  for (const [gx, gw, gh, c] of [[x0 + 170, 60, 50, '#5CC8FF'], [x0 + 240, 50, 70, '#5EF0A0'], [x0 + 300, 55, 40, '#B98CFF']]) {
    ctx.fillStyle = c; ctx.fillRect(gx, wy1 - gh, gw, gh); ctx.fillStyle = '#FFD23F'; ctx.fillRect(gx + gw / 2 - 4, wy1 - gh, 8, gh); ctx.fillRect(gx, wy1 - gh / 2 - 4, gw, 8);
  }
  // hanging stars
  for (const [sx_, sy_, r] of [[x0 + 210, wy0 + 60, 22], [x0 + 300, wy0 + 40, 15], [x0 + 130, wy0 + 45, 13]]) {
    ctx.strokeStyle = 'rgba(255,255,255,0.6)'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(sx_, wy0); ctx.lineTo(sx_, sy_ - r); ctx.stroke();
    drawStar(sx_, sy_ + 3 * wave(t, 0.5, sx_), r, wave(t, 0.5, sx_) * 0.15, 0.8);
  }
  ctx.strokeStyle = '#2B2648'; ctx.lineWidth = 8; ctx.strokeRect(x0, wy0, x1 - x0, wy1 - wy0);
  snowCap(x0 - 10, x1 + 10, wy1 + 4, 8); snowCap(x0 - 30, x1 + 30, top, 12);
  // awning stripes
  for (let i = 0; i < 8; i++) { ctx.fillStyle = i % 2 ? '#FFF2E0' : '#5CC8FF'; const aw = (x1 - x0 + 40) / 8, ax = x0 - 20 + i * aw; ctx.beginPath(); ctx.moveTo(ax, wy0 - 70); ctx.lineTo(ax + aw, wy0 - 70); ctx.lineTo(ax + aw, wy0 - 30); ctx.arc(ax + aw / 2, wy0 - 30, aw / 2, 0, Math.PI); ctx.closePath(); ctx.fill(); }
  snowCap(x0 - 20, x1 + 20, wy0 - 70, 8);
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  g = ctx.createLinearGradient(0, GY, 0, GY + 220); g.addColorStop(0, 'rgba(255,122,162,0.22)'); g.addColorStop(1, 'rgba(255,122,162,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x0, GY); ctx.lineTo(x1, GY); ctx.lineTo(x1 + 60, GY + 220); ctx.lineTo(x0 - 60, GY + 220); ctx.fill(); ctx.restore();
}
function drawStar(x, y, r, rot = 0, glow = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  ctx.shadowColor = '#FFD23F'; ctx.shadowBlur = 30 * glow; ctx.fillStyle = '#FFE680';
  ctx.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.45 : r; ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); } ctx.closePath(); ctx.fill();
  ctx.shadowBlur = 0; ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.beginPath(); ctx.arc(-r * 0.15, -r * 0.2, r * 0.18, 0, 7); ctx.fill();
  ctx.restore();
}
function drawGuitar(x, y, ang, sc = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(sc, sc);
  ctx.fillStyle = '#2A1A14'; ctx.fillRect(10, -5, 105, 10); ctx.fillRect(110, -9, 26, 18);
  const g = ctx.createRadialGradient(-10, -6, 4, 0, 0, 50); g.addColorStop(0, '#F2A65A'); g.addColorStop(1, '#B5652A');
  ctx.fillStyle = g; ctx.strokeStyle = '#2A1A14'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.ellipse(-30, 0, 34, 30, 0, 0, 7); ctx.ellipse(12, 0, 25, 22, 0, 0, 7); ctx.fill();
  ctx.beginPath(); ctx.ellipse(-30, 0, 34, 30, 0, 0, 7); ctx.stroke();
  ctx.fillStyle = '#2A1A14'; ctx.beginPath(); ctx.arc(-6, 0, 9, 0, 7); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.lineWidth = 1; for (let i = -1; i <= 1; i++) { ctx.beginPath(); ctx.moveTo(-40, i * 3); ctx.lineTo(130, i * 3); ctx.stroke(); }
  ctx.restore();
}
function drawNote(x, y, a, c) {
  ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = c; ctx.strokeStyle = c; ctx.shadowColor = c; ctx.shadowBlur = 14; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.ellipse(x, y, 9, 7, -0.4, 0, 7); ctx.fill(); ctx.beginPath(); ctx.moveTo(x + 8, y - 2); ctx.lineTo(x + 8, y - 34); ctx.quadraticCurveTo(x + 18, y - 26, x + 22, y - 18); ctx.stroke();
  ctx.restore();
}
// scarf worn around a neck
function drawScarfWorn(J, f, t) {
  const s = f.s, dir = f.dir, [nx, ny] = J.neck;
  ctx.save(); ctx.lineCap = 'round';
  ctx.shadowColor = rgba(SCARF, 0.7); ctx.shadowBlur = 14;
  ctx.strokeStyle = SCARF; ctx.lineWidth = 15 * s;
  ctx.beginPath(); ctx.moveTo(nx - 15 * s, ny + 2 * s); ctx.quadraticCurveTo(nx, ny + 12 * s, nx + 15 * s, ny + 2 * s); ctx.stroke();
  const sw = 4 * Math.sin(2 * Math.PI * qf(1.2) * t + (f.seed || 0));
  ctx.lineWidth = 12 * s;
  ctx.beginPath(); ctx.moveTo(nx + dir * 6 * s, ny + 6 * s); ctx.quadraticCurveTo(nx + dir * 14 * s + sw, ny + 30 * s, nx + dir * 10 * s + sw * 1.5, ny + 55 * s); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(nx - dir * 8 * s, ny + 6 * s); ctx.quadraticCurveTo(nx - dir * 26 * s - sw, ny + 22 * s, nx - dir * 34 * s - sw * 2, ny + 40 * s); ctx.stroke();
  ctx.shadowBlur = 0; ctx.strokeStyle = 'rgba(255,255,255,0.75)'; ctx.lineWidth = 3 * s;
  for (const k of [0.6, 0.85]) { const yy = ny + 6 * s + 49 * s * k; ctx.beginPath(); ctx.moveTo(nx + dir * 4 * s + sw * k, yy); ctx.lineTo(nx + dir * 16 * s + sw * k, yy); ctx.stroke(); }
  ctx.restore();
}
function drawScarfHeld(p1, p2, sag, len = 0) {
  ctx.save(); ctx.lineCap = 'round'; ctx.shadowColor = rgba(SCARF, 0.7); ctx.shadowBlur = 14;
  ctx.strokeStyle = SCARF; ctx.lineWidth = 13;
  const mx = (p1[0] + p2[0]) / 2, my = Math.max(p1[1], p2[1]) + sag;
  ctx.beginPath(); ctx.moveTo(p1[0], p1[1]); ctx.quadraticCurveTo(mx, my, p2[0], p2[1]); ctx.stroke();
  // hanging ends
  ctx.lineWidth = 11;
  ctx.beginPath(); ctx.moveTo(p1[0], p1[1]); ctx.lineTo(p1[0] - 4, p1[1] + 30 + len); ctx.moveTo(p2[0], p2[1]); ctx.lineTo(p2[0] + 4, p2[1] + 30 + len); ctx.stroke();
  ctx.shadowBlur = 0; ctx.strokeStyle = 'rgba(255,255,255,0.75)'; ctx.lineWidth = 3;
  for (const p of [p1, p2]) { ctx.beginPath(); ctx.moveTo(p[0] - 6, p[1] + 18 + len); ctx.lineTo(p[0] + 6, p[1] + 18 + len); ctx.stroke(); }
  ctx.restore();
}
function drawBreath(x, y, dir, t, seed, amt = 1) {
  const per = 2.0, ph = (((t + seed) % per) + per) % per / per;
  if (ph > 0.55) return;
  const k = ph / 0.55;
  ctx.save(); ctx.globalAlpha = 0.45 * Math.sin(Math.PI * k) * amt;
  const g = ctx.createRadialGradient(x + dir * k * 40, y - k * 10, 0, x + dir * k * 40, y - k * 10, 10 + k * 22);
  g.addColorStop(0, 'rgba(235,240,255,0.9)'); g.addColorStop(1, 'rgba(235,240,255,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x + dir * k * 40, y - k * 10, 10 + k * 22, 0, 7); ctx.fill();
  ctx.restore();
}
function drawKnitting(J, f, t, speed, scarfLen) {
  const [a, b] = [J.arms[0].h, J.arms[1].h];
  const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  const w = Math.sin(2 * Math.PI * qf(speed) * t) * 0.25;
  ctx.save(); ctx.strokeStyle = '#D9D4E8'; ctx.lineWidth = 3; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(a[0] + 34 * Math.cos(-0.9 + w), a[1] + 34 * Math.sin(-0.9 + w));
  ctx.moveTo(b[0], b[1]); ctx.lineTo(b[0] - 34 * Math.cos(-0.9 - w), b[1] + 34 * Math.sin(-0.9 - w)); ctx.stroke();
  // scarf growing from the needles
  if (scarfLen > 2) {
    ctx.shadowColor = rgba(SCARF, 0.7); ctx.shadowBlur = 12; ctx.strokeStyle = SCARF; ctx.lineWidth = 16;
    ctx.beginPath(); ctx.moveTo(m[0], m[1] + 4); ctx.quadraticCurveTo(m[0] + f.dir * 10, m[1] + scarfLen * 0.6, m[0] - f.dir * 6, m[1] + scarfLen); ctx.stroke();
    ctx.shadowBlur = 0; ctx.strokeStyle = 'rgba(255,255,255,0.7)'; ctx.lineWidth = 3;
    for (let k = 20; k < scarfLen; k += 26) { ctx.beginPath(); ctx.moveTo(m[0] - 8, m[1] + k); ctx.lineTo(m[0] + 8, m[1] + k); ctx.stroke(); }
  }
  ctx.restore();
}
function drawYarn(x, y, toX, toY, t) {
  ctx.save(); ctx.fillStyle = SCARF; ctx.shadowColor = rgba(SCARF, 0.6); ctx.shadowBlur = 10;
  ctx.beginPath(); ctx.arc(x, y, 16, 0, 7); ctx.fill(); ctx.shadowBlur = 0;
  ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 2; for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.arc(x, y, 10 - i * 3, i, i + 2.5); ctx.stroke(); }
  ctx.strokeStyle = SCARF; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x, y - 10); ctx.quadraticCurveTo((x + toX) / 2, Math.max(y, toY) + 30, toX, toY); ctx.stroke();
  ctx.restore();
}
