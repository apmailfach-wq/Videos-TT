let CUR_T = 0;
buildCam();
const HEADS = {};
const EV_BURST = [['musician', 1.1], ['mother', 5.05], ['oldman', 8.6], ['courier', 10.75], ['kid', 13.7], ['oma', 15.8], ['boy', 20.2]];
const EV_BANG = [['mother', 7.05], ['courier', 9.95], ['kid', 13.25], ['boy', 19.0]];
const EV_HEART = [['musician', 1.35], ['mother', 5.3], ['oldman', 8.85], ['courier', 11.0], ['kid', 13.95], ['oma', 16.05], ['boy', 20.45]];
const NOTE_COLS = ['#FFB547', '#FFD23F', '#FF4D6D', '#5CC8FF'];
function drawNotesFor(t) {
  // notes float from the musician's guitar (cluster O=0 only, t 1.45..2.2 spawns)
  for (let i = 0; i < 6; i++) {
    const ts = 1.45 + i * 0.15, age = t - ts; if (age < 0 || age > 1.3) continue;
    const k = age / 1.3;
    drawNote(130 + Math.sin(i * 2.1 + k * 6) * 18 - k * 40 * (i % 2 ? 1 : -0.4), GY - 120 - k * 230, Math.sin(Math.PI * k), NOTE_COLS[i % 4]);
  }
}
function figWithObjs(f, t) {
  if (!f) return null;
  const scarfWorn = f.scarf === true || f.scarf === 'worn';
  if (f.guitar === 'back') f.drawBack = J => { const bx = lerp(J.neck[0], J.hip[0], 0.45) - f.dir * 24, by = lerp(J.neck[1], J.hip[1], 0.45); drawGuitar(bx, by, Math.atan2(-0.9, -f.dir * 0.45), 0.72); };
  f.holdBehind = J => {
    if (f.guitar && f.guitar.G) drawGuitar(f.guitar.G[0], f.guitar.G[1], f.guitar.ang, 0.75);
    if (scarfWorn) drawScarfWorn(J, f, t);
    if (f.knit || f.scarfLen > 2) drawKnitting(J, f, t, f.knit ? f.knit.speed : 0, f.scarfLen);
    if (f.pinned) drawStar(J.neck[0] + f.dir * 12, J.neck[1] + 30, 11, 0, 0.8);
  };
  const J = solve(f); HEADS[f.name] = J.head;
  drawFigure(f, J, t);
  ctx.save(); ctx.globalAlpha = f.alpha ?? 1;
  if (f.name === 'oma' && t < 17.3) drawYarn(f.x + 70, GY - 98, J.arms[0].h[0], J.arms[0].h[1], t);
  if (f.held) drawScarfHeld(f.held[0], f.held[1], f.name === 'oma' ? 46 : 30, f.name === 'oma' ? 24 : 0);
  if (f.cone) drawCone(f.cone[0], f.cone[1] - 8, 0.9, t);
  if (f.coin) { ctx.fillStyle = '#FFD23F'; ctx.shadowColor = '#FFD23F'; ctx.shadowBlur = 12; ctx.beginPath(); ctx.arc(f.coin[0], f.coin[1], 7, 0, 7); ctx.fill(); ctx.shadowBlur = 0; }
  if (f.hat) drawFedora(f.hat[0], f.hat[1], 0.1, 0);
  if (f.box) { drawBox(f.box[0], f.box[1], -0.1, 0.9, BOXC[3]); drawStar(f.box[0] + 6, f.box[1] - 26, 12, 0.2, 0.7); }
  if (f.boxes) f.boxes.forEach((b, i) => { drawBox(b[0], b[1], b[2], 0.9, BOXC[i % 4]); if (i === 3 && f.topStar) drawStar(b[0] + 6, b[1] - 26, 12, 0.2, 0.7); });
  if (f.star) drawStar(f.star[0], f.star[1] - 4, 16, 0.15 * wave(t, 1), 1);
  if (f.cane) { ctx.strokeStyle = '#6B4A2A'; ctx.lineWidth = 6; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(f.cane.foot[0], f.cane.foot[1]); ctx.lineTo(f.cane.hand[0], f.cane.hand[1]); ctx.arc(f.cane.hand[0] + f.dir * 9, f.cane.hand[1], 9, Math.PI, 0, f.dir < 0); ctx.stroke(); }
  if (!MIRROR) drawBreath(J.head[0] + f.dir * 34 * f.s, J.head[1] + 12 * f.s, f.dir, t, f.seed || 0, f.face && f.face.surprise > 0.5 ? 0.3 : 1);
  ctx.restore();
  return J;
}
function drawProps(t) {
  for (const l of LAMPS) drawLampW(l, t);
  drawGarlands(t);
  drawStand(t);
  worldTransform(); figWithObjs(vendor(t), t);
  drawStandCounter();
  drawToyShop(t);
  drawBench(3400); worldTransform(); snowCap(3270, 3530, GY - 150, 8);
  drawBusk(0); drawBusk(LOOP);
  drawIce(1650);
}
function drawActors(t) {
  worldTransform();
  figWithObjs(oma(t), t);
  figWithObjs(kid(t), t);
  figWithObjs(courier(t), t);
  strollerDraw(t); worldTransform();
  // cane lying on the ice after the fall
  if (t >= 7.0 && t < 12.6) {
    const k = ss(t, 7.0, 7.3), a = lerp(-1.75, -0.05, k) + 6.28 * k;
    const cx = lerp(1618, 1712, k), cy = lerp(GY - 60, GY - 5, k) - 50 * Math.sin(Math.PI * k);
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(a); ctx.strokeStyle = '#6B4A2A'; ctx.lineWidth = 6; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(-55, 0); ctx.lineTo(55, 0); ctx.arc(55, -9, 9, Math.PI / 2, -Math.PI / 2, true); ctx.stroke(); ctx.restore();
  }
  figWithObjs(oldman(t), t);
  figWithObjs(mother(t), t);
  const h = hatObj(t); if (h) { worldTransform(); drawFedora(h.x, h.y, h.a, 0); }
  figWithObjs(musician(t), t);
  figWithObjs(boy(t), t);
  if (!MIRROR) drawNotesFor(t);
  return [];
}
const mid = h => h ? [(h[0][0] + h[1][0]) / 2, (h[0][1] + h[1][1]) / 2 + 20] : null;
const TRAILS = [
  { env: t => { const { s } = clus(t); return ss(s, 3.05, 3.2) * (1 - ss(s, 3.85, 4.0)); }, col: COL.boy, pos: tt => { const b = boy(tt); return b ? mid(b.held) : null; }, ok: tt => { const s = clus(tt).s; return s >= 3.05 && s < 3.9; } },
  { env: t => ss(t, 4.75, 4.85) * (1 - ss(t, 5.0, 5.15)), col: COL.musician, pos: tt => { const m = musician(tt); return m && m.cone; }, ok: tt => tt >= 4.75 && tt < 5.06 },
  { env: t => ss(t, 7.72, 7.8) * (1 - ss(t, 8.1, 8.25)), col: COL.mother, pos: tt => { const m = mother(tt); return m && m.hat; }, ok: tt => tt >= 7.72 && tt < 8.15 },
  { env: t => ss(t, 10.4, 10.5) * (1 - ss(t, 10.7, 10.85)), col: COL.oldman, pos: tt => { const o = oldman(tt); return o && o.box; }, ok: tt => tt >= 10.4 && tt < 10.75 },
  { env: t => ss(t, 12.72, 12.85) * (1 - ss(t, 13.6, 13.75)), col: COL.courier, pos: tt => { const c = courier(tt); return c && c.star; }, ok: tt => tt >= 12.72 && tt < 13.66 },
  { env: t => ss(t, 14.3, 14.45) * (1 - ss(t, 15.7, 15.85)), col: COL.kid, pos: tt => { const k = kid(tt); return k && k.star; }, ok: tt => tt >= 14.3 && tt < 15.76 },
  { env: t => ss(t, 17.45, 17.6) * (1 - ss(t, 19.65, 19.8)), col: COL.oma, pos: tt => { const o = oma(tt); return o ? mid(o.held) : null; }, ok: tt => tt >= 17.45 && tt < 19.75 },
];
function drawTrails(t) {
  worldTransform(); ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const wasG = GHOST; GHOST = true;
  for (const tr of TRAILS) {
    const e = tr.env(t); if (e <= 0.001) continue;
    const K = 20;
    for (let k = K; k >= 0; k--) {
      const tt = t - k * 0.022; if (!tr.ok(tt)) continue;
      const p = tr.pos(tt); if (!p) continue;
      const a = (1 - k / K) * e, r = 3 + 9 * (1 - k / K);
      const g = ctx.createRadialGradient(p[0], p[1], 0, p[0], p[1], r * 3);
      g.addColorStop(0, rgba(tr.col, 0.7 * a)); g.addColorStop(1, rgba(tr.col, 0));
      ctx.fillStyle = g; ctx.fillRect(p[0] - r * 3, p[1] - r * 3, r * 6, r * 6);
      const h = rnd(k * 131 + Math.floor((((tt % 24) + 24) % 24) * 30));
      const ox = (h() - 0.5) * 40, oy = (h() - 0.5) * 40, sz = 3 + h() * 6;
      ctx.fillStyle = rgba('#FFFFFF', 0.9 * a);
      ctx.beginPath(); ctx.moveTo(p[0] + ox, p[1] + oy - sz); ctx.lineTo(p[0] + ox + sz * 0.3, p[1] + oy); ctx.lineTo(p[0] + ox, p[1] + oy + sz); ctx.lineTo(p[0] + ox - sz * 0.3, p[1] + oy); ctx.closePath(); ctx.fill();
      ctx.beginPath(); ctx.moveTo(p[0] + ox - sz, p[1] + oy); ctx.lineTo(p[0] + ox, p[1] + oy + sz * 0.3); ctx.lineTo(p[0] + ox + sz, p[1] + oy); ctx.lineTo(p[0] + ox, p[1] + oy - sz * 0.3); ctx.closePath(); ctx.fill();
    }
  }
  GHOST = wasG; ctx.restore();
}
const BOKEH = (() => { const r = rnd(77); const pal = ['#FF4D6D', '#FFD23F', '#5CC8FF', '#B98CFF', '#5EF0A0']; const a = []; for (let i = 0; i < 9; i++) a.push({ x: r() * W, y: 300 + r() * 1500, r: 50 + r() * 90, c: pal[i % 5], a: 0.022 + r() * 0.03, k: 1 + Math.floor(r() * 3) }); return a; })();
function drawBokeh(t) {
  screenTransform(); ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const shift = -CAM.x * (1080 * 5 / LOOP);
  for (const b of BOKEH) {
    let x = ((b.x + shift) % W + W) % W; const y = b.y + 25 * wave(t, b.k / 24, b.x);
    for (const X of [x, x - W, x + W]) {
      if (X < -b.r || X > W + b.r) continue;
      const g = ctx.createRadialGradient(X, y, b.r * 0.6, X, y, b.r);
      g.addColorStop(0, rgba(b.c, b.a)); g.addColorStop(0.85, rgba(b.c, b.a * 1.3)); g.addColorStop(1, rgba(b.c, 0));
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(X, y, b.r, 0, 7); ctx.fill();
    }
  }
  ctx.restore();
}
function drawReflection(t) {
  const main = ctx; ctx = RCTX; MIRROR = true; GHOST = true;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.clearRect(0, 0, W, H);
  drawProps(t); drawActors(t);
  for (const k in HEADS) delete HEADS[k];
  ctx = main; MIRROR = false; GHOST = false;
  screenTransform(); ctx.save();
  const gy = Math.floor(sy(GY)), span = H - gy;
  for (let y = gy; y < H; y += 3) {
    const k = (y - gy) / span;
    const off = Math.sin(y * 0.05 - 2 * Math.PI * qf(1.5) * t) * (1.5 + 9 * k) + Math.sin(y * 0.13 + 2 * Math.PI * qf(2.5) * t) * 2 * k;
    ctx.globalAlpha = 0.36 * Math.pow(1 - k, 1.6);
    ctx.drawImage(RC, 0, y, W, 3, off, y, W, 3);
  }
  ctx.restore();
}
function neonOn(t) {
  const k = (t - 23.3) / 0.7; if (k >= 0.86) return 1;
  const pat = [0, 0.8, 0, 0, 1, 0.3, 1, 1, 0.5, 1, 1, 1, 1, 1];
  return pat[Math.floor(k * pat.length / 0.86) % pat.length] * 0.95;
}
function neonText(txt, x, y, font, col, a, flick) {
  ctx.font = font; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.save(); ctx.globalAlpha = a;
  ctx.shadowColor = col; ctx.fillStyle = rgba(col, 0.9);
  ctx.shadowBlur = 60 * flick; ctx.fillText(txt, x, y);
  ctx.shadowBlur = 22 * flick; ctx.fillText(txt, x, y);
  ctx.shadowBlur = 6; ctx.fillStyle = mix(col, '#FFFFFF', 0.72); ctx.fillText(txt, x, y);
  ctx.restore();
}
const SIGN1 = 'Wärme kommt zurück', SIGN_EMO = '🧣🔁', SIGN2 = 'Wo fängt die Geschichte an? 👀', SIGN_COL = '#FF4D6D';
function drawSign(t, a, a2) {
  screenTransform();
  const fl = 1 + 0.04 * wave(t, 6) + 0.03 * wave(t, 17);
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = a;
  const g = ctx.createRadialGradient(W / 2, 200, 20, W / 2, 200, 520);
  g.addColorStop(0, 'rgba(255,77,109,0.16)'); g.addColorStop(1, 'rgba(255,77,109,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, 520); ctx.restore();
  ctx.save(); ctx.font = '400 92px Neon'; const mw = ctx.measureText(SIGN1).width; ctx.restore();
  ctx.save(); ctx.font = '64px "Noto Color Emoji"'; const ew = ctx.measureText(SIGN_EMO).width + 22; ctx.restore();
  const scale = Math.min(1, 1000 / (mw + ew));
  const x0 = W / 2 - (mw + ew) * scale / 2;
  ctx.save(); ctx.translate(x0, 0); ctx.scale(scale, scale);
  neonText(SIGN1, mw / 2, 190, '400 92px Neon', SIGN_COL, a, fl);
  ctx.globalAlpha = a; ctx.font = '64px "Noto Color Emoji"'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.shadowColor = 'rgba(255,59,92,0.9)'; ctx.shadowBlur = 25 * fl; ctx.fillText(SIGN_EMO, mw + 22, 200);
  ctx.restore();
  if (a2 > 0.001) neonText(SIGN2, W / 2, 300, '600 46px Fred, "Noto Color Emoji"', '#FFD23F', a2 * 0.95, fl * 0.7);
}
function draw(t) {
  CUR_T = t; camera(t);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  drawSky(t); drawMoon(t); drawGround(t);
  drawReflection(t);
  lampReflections(t);
  drawSnowGround(t);
  drawProps(t);
  for (const l of LAMPS) drawLampLight(l, t);
  drawActors(t);
  drawTrails(t);
  worldTransform();
  for (const [n, te] of EV_BURST) if (HEADS[n] && t >= te && t < te + 1.3) burst(HEADS[n][0], HEADS[n][1], COL[n], t - te);
  for (const [n, te] of EV_BANG) if (HEADS[n] && t >= te && t < te + 0.75) bang(HEADS[n][0] + 10, HEADS[n][1] - 45, t - te);
  for (const [n, te] of EV_HEART) if (HEADS[n] && t >= te && t < te + 1.2) floatHeart(HEADS[n][0] + 30, HEADS[n][1] - 60, COL[n], t - te);
  for (const k in HEADS) delete HEADS[k];
  drawSnow(t);
  drawBokeh(t);
  screenTransform();
  const vg = ctx.createRadialGradient(W / 2, H * 0.52, H * 0.25, W / 2, H * 0.52, H * 0.75);
  vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
  const la = t < 2.4 ? 1 : t < 3.0 ? 1 - ss(t, 2.4, 3.0) : (t > 23.3 ? neonOn(t) : 0);
  drawSign(t, 1, la);
}
window.draw = draw; window.STEPLOG = STEPLOG;
