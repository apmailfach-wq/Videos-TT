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
function draw(t) {
  CUR_T = t; camera(t);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  drawSky(t); drawGround(t); lampReflections(t);
  // props
  drawTree(2240); drawBakery(t); drawHospital(t);
  for (const l of LAMPS) drawLamp(l, t);
  drawBench(1430); drawBench(3350, 170);
  drawStopSign(380); drawStopSign(380 + LOOP); drawStopSign(3640);
  // bus + interior
  worldTransform();
  drawBus(t, bx => { for (const f of interior(t, bx)) figWithObjs(f, t); });
  for (const l of LAMPS) drawLampLight(l, t);
  worldTransform();
  // wallet on bench
  if (t < 7.05 && t > 2) drawWallet(1450, GY - 92, -0.15, 0.95);
  dog(t);
  const H_ = figWithObjs(homeless(t), t);
  const nf = nurse(t); figWithObjs(nf, t);
  const g = grandpa(t); figWithObjs(g, t);
  figWithObjs(girl(t), t);
  figWithObjs(womanExt(t), t);
  figWithObjs(biz(t), t);
  figWithObjs(courier(t), t);
  // umbrella
  const shelters = [];
  let U = clusterUmb(t), ua = 1;
  if (!U && g && g.U) { U = g.U; ua = g.alpha ?? 1; }
  if (U) {
    worldTransform();
    const c = drawUmbrella(U.hx, U.hy, U.tilt, U.open, COL.umb, ua);
    if (c && U.open > 0.6 && ua > 0.5) { const top = c.y - 6; shelters.push({ x0: sx(c.x - c.R * 0.95), x1: sx(c.x + c.R * 0.95), y: sy(top - 20), cx: sx(c.x), r: c.R * CAM.z }); }
  }
  // effects
  worldTransform();
  for (const [n, te] of EV_BURST) if (HEADS[n] && t >= te && t < te + 1.3) burst(HEADS[n][0], HEADS[n][1], COL[n], t - te);
  for (const [n, te] of EV_BANG) if (HEADS[n] && t >= te && t < te + 0.75) bang(HEADS[n][0] + 10, HEADS[n][1] - 45, t - te);
  for (const [n, te] of EV_HEART) if (HEADS[n] && t >= te && t < te + 1.2) floatHeart(HEADS[n][0] + 30, HEADS[n][1] - 60, COL[n], t - te);
  for (const k in HEADS) delete HEADS[k];
  drawRain(t, shelters);
  // vignette
  screenTransform();
  const vg = ctx.createRadialGradient(W / 2, H * 0.52, H * 0.25, W / 2, H * 0.52, H * 0.75);
  vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
  // label
  const la = t < 2.0 ? 1 : t < 2.6 ? 1 - ss(t, 2.0, 2.6) : (t > 23.4 ? ss(t, 23.4, 24) : 0);
  if (la > 0.001) {
    ctx.save(); ctx.globalAlpha = la;
    ctx.font = '600 44px "DejaVu Sans", "Noto Color Emoji", sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    const tw = ctx.measureText(LABEL).width + 64;
    ctx.fillStyle = 'rgba(255,255,255,0.10)'; ctx.strokeStyle = 'rgba(255,255,255,0.25)'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.roundRect(W / 2 - tw / 2, 168, tw, 84, 42); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#FFFFFF'; ctx.shadowColor = 'rgba(185,140,255,0.8)'; ctx.shadowBlur = 18;
    ctx.fillText(LABEL, W / 2, 212);
    ctx.restore();
  }
}
window.draw = draw; window.STEPLOG = STEPLOG;
