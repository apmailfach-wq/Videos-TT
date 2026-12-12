let CUR_T = 0;
buildCam();
const HEADS = {};
const EV_BURST = [['hero', 10.5, '#5CC8FF'], ['wife', 10.55, '#FF5C8A'], ['hero', 21.2, '#5CC8FF'], ['wife', 21.28, '#FF5C8A'], ['baby', 22.3, '#5CC8FF']];
const EV_BANG = [['hero', 5.62], ['hero', 9.64], ['wife', 9.66], ['hero', 20.68]];
const EV_HEART = [['hero', 10.75, '#5CC8FF'], ['wife', 10.82, '#FF5C8A'], ['kid', 13.2, '#FFD23F'], ['hero', 21.45, '#5CC8FF'], ['wife', 21.55, '#FF5C8A'], ['baby', 22.55, '#5CC8FF'], ['hero', 1.0, '#5CC8FF']];
const AGE_FLASH = [3, 6, 9, 12, 15, 18];
let FRAME = {};
function buildFrame(t) {
  const F = {};
  F.baby = babyFig(t);
  F.hero = hero(t); F.wife = wife(t);
  if (F.hero && F.wife && F.hero.holdW && (t >= 11 && t < 20.35 || t >= 22.9)) {
    const S = F.hero.s; const H = [(F.hero.x + F.wife.x) / 2, GY - 120 * S + (F.hero.yOff || 0)];
    F.hero.arms[1] = { to: H, bend: -1 }; F.wife.arms[0] = { to: H, bend: -1 };
  }
  const hJ = F.hero ? solve(F.hero) : null; if (hJ) hJ.hsS = F.hero.s * (F.hero.hs || 1);
  F.kid = kid(t, hJ);
  const J = { hero: hJ, baby: F.baby ? solve(F.baby) : null, babyHand: F.baby ? F.baby.hand : null };
  F.balloon = balloonState(t, J);
  return F;
}
function figWithObjs(f, t) {
  if (!f) return null;
  const J = solve(f); HEADS[f.name] = J.head;
  drawFigure(f, J, t);
  ctx.save();
  if (f.phone) drawPhone(J.arms[1].h[0], J.arms[1].h[1] - 6);
  if (f.book) drawBook(f.book[0], f.book[1], 0.2);
  if (f.cane) { const h = J.arms[0].h; ctx.strokeStyle = '#8A6A44'; ctx.lineWidth = 6; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(h[0] + f.dir * 6, GY); ctx.lineTo(h[0], h[1]); ctx.arc(h[0] + f.dir * 9, h[1], 9, Math.PI, 0, f.dir < 0); ctx.stroke(); }
  ctx.restore();
  return J;
}
function drawProps(t) {
  for (const x of TREES) drawTree(x, t);
  for (const l of LAMPS) drawLamp(l, t);
  for (const o of [0, LOOP]) { drawBench(BENCH_X - LOOP + o); drawBlanket(BLANKET_X - LOOP + o); }
}
function drawActors(t) {
  const F = FRAME;
  worldTransform();
  figWithObjs(F.kid && t >= 15 ? F.kid : null, t);
  figWithObjs(F.wife, t);
  figWithObjs(F.hero, t);
  figWithObjs(F.kid && t < 15 ? F.kid : null, t);
  figWithObjs(F.baby, t);
  if (F.balloon) { worldTransform(); drawBalloon(F.balloon.pos[0], F.balloon.pos[1], F.balloon.hand[0], F.balloon.hand[1], t); }
  return [];
}
const balloonPos = tt => { const F = buildFrame(tt); return F.balloon ? F.balloon.pos : null; };
const TRAILS = [
  { env: t => ss(t, 10.05, 10.15) * (1 - ss(t, 10.4, 10.55)), col: '#5CC8FF', pos: tt => { const h = hero(tt); return h && h.book; }, ok: tt => tt >= 10.05 && tt < 10.47 },
  { env: t => ss(t, 20.6, 20.75) * (1 - ss(t, 21.1, 21.3)), col: '#FF3B5C', pos: balloonPos, ok: tt => tt >= 20.6 && tt < 21.25 },
  { env: t => ss(t, 21.95, 22.05) * (1 - ss(t, 22.25, 22.4)), col: '#5CC8FF', pos: balloonPos, ok: tt => tt >= 21.95 && tt < 22.32 },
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
const BOKEH = (() => { const r = rnd(77); const pal = ['#FF5C8A', '#FFD23F', '#5CC8FF', '#B98CFF', '#5EF0A0']; const a = []; for (let i = 0; i < 9; i++) a.push({ x: r() * W, y: 300 + r() * 1500, r: 50 + r() * 90, c: pal[i % 5], a: 0.022 + r() * 0.03, k: 1 + Math.floor(r() * 3) }); return a; })();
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
const SIGN1 = 'Ein Leben. 24 Sekunden.', SIGN_EMO = '🎈🔁', SIGN2 = 'Wann hast du zuletzt angerufen? 👀', SIGN_COL = '#FF5C8A';
function drawSign(t, a, a2) {
  screenTransform();
  const fl = 1 + 0.04 * wave(t, 6) + 0.03 * wave(t, 17);
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = a;
  const g = ctx.createRadialGradient(W / 2, 200, 20, W / 2, 200, 520);
  g.addColorStop(0, 'rgba(255,92,138,0.16)'); g.addColorStop(1, 'rgba(255,92,138,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, 520); ctx.restore();
  ctx.save(); ctx.font = '400 84px Neon'; const mw = ctx.measureText(SIGN1).width; ctx.restore();
  ctx.save(); ctx.font = '64px "Noto Color Emoji"'; const ew = ctx.measureText(SIGN_EMO).width + 22; ctx.restore();
  const scale = Math.min(1, 1000 / (mw + ew));
  const x0 = W / 2 - (mw + ew) * scale / 2;
  ctx.save(); ctx.translate(x0, 0); ctx.scale(scale, scale);
  neonText(SIGN1, mw / 2, 190, '400 84px Neon', SIGN_COL, a, fl);
  ctx.globalAlpha = a; ctx.font = '64px "Noto Color Emoji"'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.shadowColor = 'rgba(255,59,92,0.9)'; ctx.shadowBlur = 25 * fl; ctx.fillText(SIGN_EMO, mw + 22, 200);
  ctx.restore();
  if (a2 > 0.001) neonText(SIGN2, W / 2, 300, '600 46px Fred, "Noto Color Emoji"', '#FFD23F', a2 * 0.95, fl * 0.7);
}
function draw(t) {
  CUR_T = t; camera(t);
  FRAME = buildFrame(t);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  drawSky(t); drawGround(t);
  drawReflection(t);
  lampReflections(t);
  drawGrass(t);
  drawProps(t);
  for (const l of LAMPS) drawLampLight(l, t);
  drawActors(t);
  drawTrails(t);
  worldTransform();
  for (const [n, te, c] of EV_BURST) if (HEADS[n] && t >= te && t < te + 1.3) burst(HEADS[n][0], HEADS[n][1], c, t - te);
  for (const [n, te] of EV_BANG) if (HEADS[n] && t >= te && t < te + 0.75) bang(HEADS[n][0] + 10, HEADS[n][1] - 45, t - te);
  for (const [n, te, c] of EV_HEART) if (HEADS[n] && t >= te && t < te + 1.2) floatHeart(HEADS[n][0] + 30, HEADS[n][1] - 60, c, t - te);
  for (const te of AGE_FLASH) { const hh = te === 3 ? null : HEADS.hero; const p = te === 3 ? (HEADS.hero || null) : hh; if (p && t >= te - 0.15 && t < te + 0.6) ageFlash(p[0], p[1] + 20, t - te + 0.15); }
  for (const k in HEADS) delete HEADS[k];
  drawParticles(t);
  drawBokeh(t);
  screenTransform();
  const vg = ctx.createRadialGradient(W / 2, H * 0.52, H * 0.25, W / 2, H * 0.52, H * 0.75);
  vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
  const la = t < 2.4 ? 1 : t < 3.0 ? 1 - ss(t, 2.4, 3.0) : (t > 23.3 ? neonOn(t) : 0);
  drawSign(t, 1, la);
}
window.draw = draw; window.STEPLOG = STEPLOG;
