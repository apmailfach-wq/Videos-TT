let CUR_T = 0;
buildCam();
const HEADS = {};
const EV_BURST = [['grandpa', 1.1], ['homeless', 5.05], ['biz', 9.35], ['courier', 11.42], ['nurse', 13.75], ['woman', 17.4], ['girl', 20.2]];
const EV_BANG = [['grandpa', 0.38], ['homeless', 6.9], ['biz', 10.12], ['nurseIn', 16.33]];
const EV_HEART = [['grandpa', 1.35], ['homeless', 5.3], ['biz', 9.45], ['courier', 11.6], ['woman', 17.55], ['girl', 20.45]];
function drawBrief(x, y) { ctx.save(); ctx.fillStyle = '#1F3550'; ctx.strokeStyle = '#5CC8FF'; ctx.lineWidth = 3; ctx.beginPath(); ctx.roundRect(x - 26, y - 18, 52, 38, 6); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.roundRect(x - 9, y - 26, 18, 10, 4); ctx.stroke(); ctx.restore(); }
function figWithObjs(f, t) {
  if (!f) return null;
  const J = solve(f); HEADS[f.name] = J.head;
  drawFigure(f, J, t);
  ctx.save(); ctx.globalAlpha = f.alpha ?? 1;
  if (f.bread) { if (f.bread.hold && f.name === 'grandpa') { drawBread(f.bread.hold[0], f.bread.hold[1] + 6, 0.12 * f.dir); if (f.bread.give) drawBread(f.bread.give[0], f.bread.give[1], -0.15 * f.dir); } else if (f.bread.x != null) drawBread(f.bread.x, f.bread.y, f.bread.ang); }
  if (f.wallet) drawWallet(f.wallet.x, f.wallet.y, 0.1);
  if (f.brief) { if (f.brief.onGround) drawBrief(f.brief.x, f.brief.y); else drawBrief(J.arms[0].h[0], J.arms[0].h[1] + 22); }
  if (f.boxes) { const cols = ['#FFB86B', '#FFC98F', '#F6A65A', '#FFD3A1']; f.boxes.forEach((b, i) => drawBox(b[0], b[1], b[2], 1, cols[i % 4])); }
  if (f.cup) drawCup(f.cup[0], f.cup[1], t, 1, f.name === 'nurse' ? f.heart : 0);
  if (f.cupAt) drawCup(f.cupAt[0], f.cupAt[1], t, 0.95);
  if (f.closedUmb) drawUmbrella(J.arms[1].h[0], J.arms[1].h[1], Math.PI - 0.1, 0);
  ctx.restore();
  return J;
}

function drawProps(t) {
  drawTree(2240); drawBakery(t); drawHospital(t);
  for (const l of LAMPS) drawLamp(l, t);
  drawBench(1430); drawBench(3350, 170);
  drawStopSign(380); drawStopSign(380 + LOOP); drawStopSign(3640);
  worldTransform();
  drawBus(t, bx => { for (const f of interior(t, bx)) figWithObjs(f, t); });
}
function drawActors(t) {
  worldTransform();
  if (t < 7.05 && t > 2) drawWallet(1450, GY - 92, -0.15, 0.95);
  dog(t);
  figWithObjs(homeless(t), t);
  figWithObjs(nurse(t), t);
  const g = grandpa(t); figWithObjs(g, t);
  figWithObjs(girl(t), t);
  figWithObjs(womanExt(t), t);
  figWithObjs(biz(t), t);
  figWithObjs(courier(t), t);
  const shelters = [];
  let U = clusterUmb(t), ua = 1;
  if (!U && g && g.U) { U = g.U; ua = g.alpha ?? 1; }
  if (U) {
    worldTransform();
    const c = drawUmbrella(U.hx, U.hy, U.tilt, U.open, COL.umb, ua);
    if (c && U.open > 0.6 && ua > 0.5) { const top = c.y - 6; shelters.push({ x0: sx(c.x - c.R * 0.95), x1: sx(c.x + c.R * 0.95), y: sy(top - 20), cx: sx(c.x), r: c.R * CAM.z }); }
  }
  return shelters;
}
const umbPos = tt => { const U = clusterUmb(tt); return U ? [U.hx + Math.sin(U.tilt) * 230, U.hy - Math.cos(U.tilt) * 230] : null; };
const TRAILS = [
  { env: t => { const { s } = clus(t); return ss(s, 2.85, 3.0) * (1 - ss(s, 3.95, 4.15)); }, col: COL.girl, pos: umbPos, ok: tt => clus(tt).s >= 2.85 },
  { env: t => ss(t, 19.45, 19.6) * (1 - ss(t, 21.45, 21.65)), col: COL.woman, pos: umbPos, ok: tt => tt >= 19.45 && tt < 21.65 },
  { env: t => ss(t, 4.75, 4.85) * (1 - ss(t, 5.15, 5.3)), col: COL.grandpa, pos: tt => { const g = grandpa(tt); return g && g.bread && g.bread.give ? g.bread.give : null; }, ok: tt => tt >= 4.75 },
  { env: t => ss(t, 7.0, 7.15) * (1 - ss(t, 9.35, 9.6)), col: COL.homeless, pos: tt => { const h = homeless(tt); return h && h.wallet ? [h.wallet.x, h.wallet.y] : null; }, ok: tt => tt >= 7.0 },
  { env: t => ss(t, 13.3, 13.4) * (1 - ss(t, 13.75, 13.95)), col: COL.courier, pos: tt => { const c = courier(tt); return c && c.cup ? [c.cup[0], c.cup[1] - 20] : null; }, ok: tt => tt >= 13.3 && tt < 13.72 },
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
const BOKEH = (() => { const r = rnd(77); const pal = ['#FF5C8A', '#FFB547', '#5CC8FF', '#B98CFF', '#3FF0DC']; const a = []; for (let i = 0; i < 9; i++) a.push({ x: r() * W, y: 300 + r() * 1500, r: 50 + r() * 90, c: pal[i % 5], a: 0.022 + r() * 0.03, k: 1 + Math.floor(r() * 3) }); return a; })();
function drawBokeh(t) {
  screenTransform(); ctx.save(); ctx.globalCompositeOperation = 'lighter';
  const shift = -CAM.x * (1080 * 6 / LOOP);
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
    ctx.globalAlpha = 0.42 * Math.pow(1 - k, 1.6);
    ctx.drawImage(RC, 0, y, W, 3, off, y, W, 3);
  }
  ctx.restore();
}
function neonOn(t) { // flicker-on like a real neon tube, fully lit at t=24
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
function drawSign(t, a, a2) {
  screenTransform();
  const fl = 1 + 0.04 * wave(t, 6) + 0.03 * wave(t, 17);
  // soft halo behind the sign
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = a;
  const g = ctx.createRadialGradient(W / 2, 200, 20, W / 2, 200, 520);
  g.addColorStop(0, 'rgba(255,92,138,0.16)'); g.addColorStop(1, 'rgba(255,92,138,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, 520); ctx.restore();
  ctx.save(); ctx.font = '400 92px Neon';
  const main = 'Das Gute kommt zurück';
  const mw = ctx.measureText(main).width; ctx.restore();
  const emo = '☂️🔁';
  ctx.save(); ctx.font = '64px "Noto Color Emoji"'; const ew = ctx.measureText(emo).width + 22; ctx.restore();
  let scale = Math.min(1, 1000 / (mw + ew));
  const x0 = W / 2 - (mw + ew) * scale / 2;
  ctx.save(); ctx.translate(x0, 0); ctx.scale(scale, scale);
  neonText(main, mw / 2, 190, '400 92px Neon', '#FF5C8A', a, fl);
  ctx.globalAlpha = a; ctx.font = '64px "Noto Color Emoji"'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.shadowColor = 'rgba(255,210,63,0.9)'; ctx.shadowBlur = 25 * fl; ctx.fillText(emo, mw + 22, 200);
  ctx.restore();
  if (a2 > 0.001) neonText('Wo fängt die Geschichte an? 👀', W / 2, 300, '600 46px Fred, "Noto Color Emoji"', '#FFD23F', a2 * 0.95, fl * 0.7);
}
function draw(t) {
  CUR_T = t; camera(t);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  drawSky(t); drawGround(t);
  drawReflection(t);
  lampReflections(t);
  drawProps(t);
  for (const l of LAMPS) drawLampLight(l, t);
  const shelters = drawActors(t);
  drawTrails(t);
  worldTransform();
  for (const [n, te] of EV_BURST) if (HEADS[n] && t >= te && t < te + 1.3) burst(HEADS[n][0], HEADS[n][1], COL[n], t - te);
  for (const [n, te] of EV_BANG) if (HEADS[n] && t >= te && t < te + 0.75) bang(HEADS[n][0] + 10, HEADS[n][1] - 45, t - te);
  for (const [n, te] of EV_HEART) if (HEADS[n] && t >= te && t < te + 1.2) floatHeart(HEADS[n][0] + 30, HEADS[n][1] - 60, COL[n], t - te);
  for (const k in HEADS) delete HEADS[k];
  drawRain(t, shelters);
  drawBokeh(t);
  screenTransform();
  const vg = ctx.createRadialGradient(W / 2, H * 0.52, H * 0.25, W / 2, H * 0.52, H * 0.75);
  vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
  const la = t < 2.4 ? 1 : t < 3.0 ? 1 - ss(t, 2.4, 3.0) : (t > 23.3 ? neonOn(t) : 0);
  drawSign(t, 1, la);
}
window.draw = draw; window.STEPLOG = STEPLOG;
