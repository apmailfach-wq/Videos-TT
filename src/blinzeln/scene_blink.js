// „Wer blinzelt, arbeitet an Heiligabend“ – Chef & Kevin (Serien-Look), 25 s.
/* global TL, L, W, H, ctx, BG */
const BLOW = 8.55, KEVIN_STOP = 16.0, KEVIN_BLINK = 16.42, YELL = L.c4.start, BOX_FALL = L.c4.start + 0.27, WINK = 23.95;
const CS = 1.3, CY = 1070, DESK = CY + 182 * CS;                // Chef: Serien-Halbtotale
const EYE = [540, CY + (HCY - 4) * 1.14 * CS];                  // Augenmitte (Welt)
const MOUTH = [540, CY + (HCY + 76) * 1.14 * CS];
const KX = 205, KY = 600, KS = 0.72;                            // Kevin hinten links

// ------------------------------------------------------------------ chef
function chefS(t) {
  const F = baseFace('chef');
  F.turn = 0; F.lid = 0; F.eyeOpen = 1.18; F.brow = 0.55; F.mouth.smile = -0.15;
  F.px = noise1(t * 1.3, 2) * 0.1; F.py = noise1(t * 1.1, 5) * 0.08;            // Mikro-Sakkaden
  let bL = 0.55, bR = 0.55;
  const up = eio(seg(t, 4.3, 5.0)) * (1 - eio(seg(t, 7.6, 8.2)));               // eine Braue hoch
  F.raiseR = 17 * up; bR = lerp(bR, -0.45, up); bL = lerp(bL, 0.8, up);
  F.veins = lerp(0, 1, seg(t, 6, 14)) * (1 - 0.6 * seg(t, 21, 22));
  F.wet = seg(t, 9.5, 12) * (1 - 0.6 * seg(t, 21, 22));
  const inh = eo(seg(t, BLOW - 0.35, BLOW)) * (1 - eio(seg(t, BLOW + 0.15, BLOW + 1.0)));
  const blow = eo(seg(t, BLOW, BLOW + 0.12)) * (1 - eio(seg(t, BLOW + 0.85, BLOW + 1.15)));
  F.puff = Math.max(inh * 0.6, blow);
  const sm = eio(seg(t, 10.45, 10.8)) * (1 - eio(seg(t, 12.6, 13.2)));          // spöttisch
  F.mouth.smirk = 0.75 * sm; F.mouth.smile += 0.55 * sm; F.raiseL = 9 * sm; F.lid = 0.22 * sm; bL = lerp(bL, 0.1, sm);
  const look = eio(seg(t, 17.0, 18.2)) * (1 - eio(seg(t, 20.8, 21.0)));         // nur Pupillen -> Kevin
  F.px = lerp(F.px, -1.0, look); F.py = lerp(F.py, -0.95, look);
  const yell = eback(seg(t, YELL - 0.1, YELL + 0.06), 1.3) * (1 - eio(seg(t, YELL + 0.9, YELL + 1.5)));
  bL = lerp(bL, 1.25, yell); bR = lerp(bR, 1.25, yell);
  F.red = Math.max(0.95 * yell, 0.45 * seg(t, YELL, YELL + 0.3) * (1 - seg(t, 20.6, 21)));
  F.eyeOpen = lerp(F.eyeOpen, 1.25, yell); F.pupil = lerp(1, 0.8, yell);
  F.mouth.wide = lerp(1, 1.3, yell); F.mouth.tall = lerp(40, 62, yell); F.mouth.smile = lerp(F.mouth.smile, -0.3, yell);
  if (t >= 21) {                                                                // flüstern, zwinkern
    F.px = noise1(t * 1.3, 2) * 0.06; F.py = 0.05; F.lid = 0.28; F.eyeOpen = 1.05; F.red = 0;
    bL = 0.35; bR = -0.25; F.raiseR = 8; F.raiseL = 0;
    const k = eio(seg(t, 23.3, 23.9)); F.mouth.smile = lerp(0.05, 0.75, k); F.mouth.smirk = 0.6 * k;
    const w = eo(seg(t, WINK, WINK + 0.12)) * (1 - eo(seg(t, WINK + 0.45, WINK + 0.62)));
    F.lidL = w; F.raiseL = -4 * w; bL = lerp(bL, 0.9, w); F.raiseR = 8 + 6 * w;
  }
  F.browL = bL; F.browR = bR;
  if (blow > 0.05) F.mouth = { open: 0.5 * blow, smile: 0, smirk: 0, wide: 0.38, tall: 26 };
  lipsync(F, 'chef', t, t >= 21 ? 0.55 : (t > YELL - 0.1 && t < YELL + 0.8 ? 1.25 : 1));
  if (t > YELL && t < YELL + 0.6) F.mouth.open = Math.max(F.mouth.open, 1.0);
  const S = Object.assign(F, { x: 540, y: CY, s: CS, lean: 0, tilt: noise1(t * 1.3, 4) * 0.02, bob: 0, t, beat: beat('chef', t) });
  if (t > BLOW - 0.4 && t < BLOW + 1.2) S.bob = -8 * inh + 6 * blow;
  // Faust auf den Tisch beim „KEVIN!“
  if (t > YELL - 0.45 && t < 21) {
    const ts = YELL + 0.02;
    const hy = t < ts - 0.07 ? lerp(168, -60, eo(seg(t, YELL - 0.45, ts - 0.07))) : lerp(-60, 175, ei(seg(t, ts - 0.07, ts)));
    S.arms = { r: cuArm(1, 1, [190, hy], 'fist', 0, { rot: -0.2 }) }; S.lean = 0.05 * yell; S.bob = t > ts ? 8 * (1 - seg(t, ts, ts + 0.6)) : 0;
  }
  return S;
}

// ------------------------------------------------------------------ kevin
const BOXES = [[130, 300, 200, 110, '#C99A62'], [140, 188, 185, 112, '#B98A52'], [122, 76, 210, 112, '#D3A86F'],
               [150, -34, 175, 110, '#C08F57'], [134, -146, 200, 112, '#CFA36A'], [158, -252, 160, 106, '#C49456']];
function boxPose(i, t) {
  if (t < BOX_FALL) return [0, 0, 0];
  const u = t - BOX_FALL, vx = [-80, 160, -240, 280, -60, 200][i], vy = [-150, -380, -560, -700, -900, -1000][i], w = [1.2, -2.0, 2.6, -3.1, 3.8, -4.2][i];
  return [vx * u, Math.min(vy * u + 1300 * u * u, 2200), w * u];
}
function kevinS(t) {
  if (t < 13.3 || t >= 21) return null;
  const F = baseFace('mit');
  let x = KX, walk = 0, amp = 0;
  if (t < KEVIN_STOP) { const u = seg(t, 13.3, KEVIN_STOP); x = lerp(-320, KX, eo(u * 0.85 + u * 0.15)); walk = (t - 13.3) * 11; amp = 0.55 * (1 - seg(t, KEVIN_STOP - 0.3, KEVIN_STOP));
    F.turn = 0.45; F.px = 0.9; F.lid = 0.3; F.mouth.smile = 0.1; }
  else { F.turn = -0.15; F.px = -0.1; F.py = 0.1; F.lid = 0.25; F.mouth.smile = 0.15; }
  F.lid = Math.max(F.lid, eo(seg(t, KEVIN_BLINK - 0.05, KEVIN_BLINK + 0.03)) * (1 - eo(seg(t, KEVIN_BLINK + 0.26, KEVIN_BLINK + 0.36))));
  const sh = eback(seg(t, BOX_FALL - 0.05, BOX_FALL + 0.15), 1.3) * (1 - eio(seg(t, BOX_FALL + 0.55, BOX_FALL + 0.8)));
  const ang = eio(seg(t, L.k1.start - 0.15, L.k1.start + 0.1));
  if (sh > 0) { F.lid = 0; F.eyeOpen = lerp(1, 1.45, sh); F.pupil = lerp(1, 0.6, sh); F.brow = -0.9 * sh; F.raise = 22 * sh;
    F.mouth = { open: 0.75 * sh, smile: -0.3, smirk: 0, wide: 0.8, tall: 64 }; F.turn = 0; F.px = 0.6; F.py = 0.3; }
  if (ang > 0) { F.brow = lerp(F.brow, 0.95, ang); F.raise = 4; F.lid = 0.05; F.eyeOpen = 1.12; F.px = 0.55; F.py = 0.35; F.turn = 0.1; F.mouth.smile = -0.25; }
  lipsync(F, 'mit', t, 0.95);
  let arms;
  const hold = t < BOX_FALL;
  if (hold) arms = { l: { h: [140, 210], kind: 'fist', flip: 1, inward: true }, r: { h: [338, 150], kind: 'fist', flip: -1 } };
  else if (ang < 0.5) arms = { l: { h: [-235, -70], kind: 'open', flip: -1 }, r: { h: [235, -70], kind: 'open', flip: 1 } };
  else { const wv = Math.sin(t * 7) * 10; arms = { l: { h: [-265, 150 + wv], kind: 'open', flip: -1 }, r: { h: [265, 150 - wv], kind: 'open', flip: 1 } }; }
  const jump = 46 * sh;
  return Object.assign(F, { x, y: KY - jump, s: KS, legs: { walk, amp, dir: 1 }, bob: amp ? -Math.abs(Math.sin(walk)) * 10 : 0, t, beat: beat('mit', t), arms, hold });
}
function drawKevin(c, t) {
  const S = kevinS(t); if (!S) return;
  drawPerson(c, 'mit', S);
  c.save(); c.translate(S.x, S.y); c.scale(S.s, S.s); c.translate(0, S.bob || 0);
  BOXES.forEach(([bx, by, bw, bh, col], i) => {
    const [dx, dy, r] = boxPose(i, t);
    c.save(); c.translate(bx + bw / 2 + dx, by + bh / 2 + dy); c.rotate(r);
    rr(c, -bw / 2, -bh / 2, bw, bh, 6); fs(c, col, 5);
    c.fillStyle = 'rgba(240,222,176,0.9)'; c.fillRect(-bw * 0.08, -bh / 2 + 2, bw * 0.16, bh - 4);
    c.fillStyle = 'rgba(0,0,0,0.08)'; c.fillRect(bw * 0.18, -bh / 2 + 3, bw * 0.3, bh - 6);
    c.restore();
  });
  if (S.hold) { drawHand(c, CHAR.mit, 140, 210, 'fist', 0.1, 1); drawHand(c, CHAR.mit, 338, 150, 'fist', Math.PI - 0.2, -1); }
  c.restore();
}

// ------------------------------------------------------------------ camera
const shotEye = (z, sy) => [540, EYE[1] + (960 - sy) / z, z];
const MED = [420, 820, 1.25];
function camRaw(t) {
  if (t < 2) return shotEye(5.0 + 0.05 * t, 600);
  if (t < 12.75) { const z = t < 8 ? lerp(5.05, 5.6, eio(seg(t, 2, 8))) : lerp(5.6, 5.8, seg(t, 8, 12.75));
    const sy = lerp(600, 470, eio(seg(t, 8.3, 8.6)) * (1 - eio(seg(t, 9.6, 10.4)))); return shotEye(z, sy); }
  if (t < 18.3) { const k = eio(seg(t, 12.75, 13.5)), a = shotEye(5.8, 600), z0 = Math.exp(lerp(Math.log(a[2]), Math.log(MED[2]), k));
    return [lerp(a[0], MED[0], k), lerp(a[1], MED[1], k), z0 * (1 + 0.06 * seg(t, 13.5, 18.3))]; }
  if (t < 19.05) { const k = eio(seg(t, 18.3, 18.45)), a = [MED[0], MED[1], MED[2] * 1.06], b = [540, 930, 2.3];
    return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; }
  if (t < 21) { const k = eio(seg(t, 19.05, 19.35)), a = [540, 930, 2.3], b = [330, 560, 1.75];
    return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k) * (1 + 0.04 * seg(t, 19.35, 21))]; }
  return shotEye(5.5 + 0.5 * eio(seg(t, 21, 25)), 600);
}
function cam(t) {
  let [cx, cy, z] = camRaw(t);
  const [hx, hy] = handheld(t, 3 / Math.sqrt(z)); cx += hx; cy += hy;
  const s1 = BLOW + 0.1 < t && t < BLOW + 0.95 ? shake(t, BLOW + 0.1, 16 / z, 0.85) : [0, 0];
  const s2 = shake(t, YELL, 26 / z, 0.7), s3 = shake(t, BOX_FALL + 0.5, 8 / z, 0.4);
  cx += s1[0] + s2[0] + s3[0]; cy += s1[1] + s2[1] + s3[1];
  const hw = W / (2 * z), hh = H / (2 * z);
  return [clamp(cx, hw, W - hw), clamp(cy, hh, H - hh), z];
}
const toScreen = (p, C) => [(p[0] - C[0]) * C[2] + W / 2, (p[1] - C[1]) * C[2] + H / 2];

// ------------------------------------------------------------------ effects
function snowflake(c, x, y, r, rot, a) {
  c.save(); c.translate(x, y); c.rotate(rot); c.globalAlpha = a; c.lineCap = 'round';
  for (const [col, lw] of [['#4DABF7', 0.17], ['#FFFFFF', 0.09]]) {
    c.strokeStyle = col; c.lineWidth = Math.max(2, r * lw); c.beginPath();
    for (let k = 0; k < 6; k++) { const an = k * Math.PI / 3, ca = Math.cos(an), sa = Math.sin(an);
      c.moveTo(0, 0); c.lineTo(ca * r, sa * r);
      for (const [d, l] of [[0.45, 0.32], [0.72, 0.22]]) for (const sg of [-1, 1]) { const b = an + sg * 0.75;
        c.moveTo(ca * r * d, sa * r * d); c.lineTo(ca * r * d + Math.cos(b) * r * l, sa * r * d + Math.sin(b) * r * l); } }
    c.stroke(); }
  c.restore();
}
function blowFx(c, t, C) {
  const [mx, my] = toScreen(MOUTH, C);
  const b = eio(seg(t, BLOW + 0.05, BLOW + 0.2)) * (1 - eio(seg(t, BLOW + 0.8, BLOW + 1.05)));
  if (b > 0) { c.save(); c.lineCap = 'round';
    for (let k = 0; k < 14; k++) { const a = k / 14 * Math.PI * 2 + 0.3, ph = ((t - BLOW) * 2.4 + k * 0.37) % 1;
      const r0 = 60 + 900 * ph, r1 = r0 + 160 + 200 * ph;
      c.strokeStyle = `rgba(255,255,255,${0.55 * b * (1 - ph)})`; c.lineWidth = 5 + 14 * ph; c.beginPath();
      c.moveTo(mx + Math.cos(a) * r0, my + Math.sin(a) * r0 * 0.8); c.lineTo(mx + Math.cos(a + 0.05) * r1, my + Math.sin(a + 0.05) * r1 * 0.8); c.stroke(); }
    c.restore(); }
  const u = seg(t, BLOW + 0.2, BLOW + 1.65);
  if (u > 0 && u < 1) { const e = Math.pow(u, 2.2);
    snowflake(c, lerp(mx, 520, eio(u)) + 40 * Math.sin(u * 6), lerp(my, 900, eio(u)), 22 + 1400 * e, u * 5, u < 0.9 ? 1 : (1 - u) / 0.1); }
  const f = clamp(Math.min(seg(t, 10.0, 10.25), 1 - 0.4 * seg(t, 10.25, 10.9)) * (1 - seg(t, 10.9, 12.6)));
  if (f > 0) { const g = c.createRadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.7);
    g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(1, `rgba(215,236,255,${0.75 * f})`); c.fillStyle = g; c.fillRect(0, 0, W, H); }
}
function heartbeat(c, t) {
  if (t < 2 || t >= KEVIN_BLINK) return;
  const ph = t < 9.4 ? (t - 2) % 1 : ((t - 9.4) * 1.65) % 1;
  const p = Math.exp(-ph * 9) + (ph > 0.22 ? 0.6 * Math.exp(-(ph - 0.22) * 11) : 0);
  const st = 0.12 + 0.2 * seg(t, 9, 13);
  const g = c.createRadialGradient(W / 2, H * 0.45, H * 0.3, W / 2, H * 0.45, H * 0.72);
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(${Math.round(90 * p)},0,0,${st + 0.25 * p})`);
  c.fillStyle = g; c.fillRect(0, 0, W, H);
}

// ------------------------------------------------------------------ overlays (Serien-Stil)
function redCard(c, lines, cols, y, fs0, pop, alpha = 1) {
  c.save(); c.globalAlpha = alpha; c.translate(540, y); c.scale(pop, pop);
  c.font = `900 ${fs0}px Unbounded`; c.textAlign = 'center'; c.textBaseline = 'middle';
  const lh = fs0 * 1.18, hh = lh * lines.length, w = Math.max(...lines.map(l => c.measureText(l).width)) + fs0 * 0.9;
  if (w > 860) { const sc = 860 / w; c.scale(sc, sc); }
  c.fillStyle = '#E0312B'; rr(c, -w / 2, -hh / 2 - fs0 * 0.25, w, hh + fs0 * 0.5, fs0 * 0.3); c.fill();
  lines.forEach((l, i) => { c.fillStyle = cols[i]; c.fillText(l, 0, -hh / 2 + lh * (i + 0.5) + 2); });
  c.restore();
}
function countdown(c, t) {
  if (t < 2 || t >= 18.6) return;
  const v = Math.max(0, 15 - Math.floor(t - 2)), app = eback(seg(t, 2, 2.25), 1.6), fade = 1 - seg(t, 18.3, 18.6);
  const tick = (t - 2) % 1, pulse = t >= 17 ? 1 + 0.22 * Math.exp(-(t - 17) * 6) : 1 + (v <= 3 ? 0.2 : 0.08) * Math.exp(-tick * 8);
  c.save(); c.globalAlpha = fade; c.translate(540, 290); c.scale(app, app);
  const w = 320, h = 270;
  c.fillStyle = v <= 3 ? '#E0312B' : 'rgba(12,12,16,0.88)'; rr(c, -w / 2, -h / 2, w, h, 34); c.fill();
  if (v > 3) { c.fillStyle = '#E0312B'; rr(c, -w / 2, -h / 2, w, 16, 8); c.fill(); }
  c.textAlign = 'center'; c.textBaseline = 'middle';
  c.save(); c.scale(pulse, pulse); c.font = '900 150px Unbounded'; c.fillStyle = '#FFFFFF'; c.fillText(String(v), 0, -22); c.restore();
  c.font = '800 30px Inter'; c.fillStyle = v > 3 ? '#FFE14D' : '#FFFFFF'; c.fillText(v > 0 ? 'NICHT BLINZELN' : 'GEBLINZELT!', 0, 92);
  c.restore();
}
function klack(c, t, C) {
  const d = t - KEVIN_BLINK; if (d < 0 || d > 0.6) return;
  const [x, y] = toScreen([KX, KY - 30], C), k = 1 + 0.3 * Math.exp(-d * 10);
  c.save(); c.globalAlpha = 1 - seg(d, 0.35, 0.6); c.translate(x - 10, y); c.rotate(-0.08); c.scale(k, k);
  c.font = '900 64px Unbounded'; c.textAlign = 'center'; c.textBaseline = 'middle';
  c.lineJoin = 'round'; c.lineWidth = 14; c.strokeStyle = '#111'; c.strokeText('KLACK!', 0, 0); c.fillStyle = '#FFE14D'; c.fillText('KLACK!', 0, 0);
  c.restore();
}
const PUNCH = new Set(['HEILIGABEND.', 'SEHE', 'TROCKENE', 'KEVIN!', 'NICHT', 'GEBLINZELT.']);
function captions(c, t) {
  const line = TL.lines.find(l => t >= l.start - 0.05 && t <= l.end + 0.25);
  if (!line) return;
  const toks = line.text.split(' '), ws = line.words;
  if (!ws.length || t < ws[0].start - 0.06) return;
  const chunks = []; let cur = [];
  toks.forEach((tk, i) => { cur.push(i); const len = cur.map(j => toks[j]).join(' ').length;
    if (cur.length >= 3 || len >= 15 || /[.,!?:…]$/.test(tk)) { chunks.push(cur); cur = []; } });
  if (cur.length) chunks.push(cur);
  let ch = chunks[0];
  for (const k of chunks) if (ws[k[0]] && t >= ws[k[0]].start - 0.06) ch = k;
  const spk = line.speaker === 'chef' ? '#FF8A5B' : '#5EF0C8';
  const words = ch.map(j => toks[j].toUpperCase());
  const font = (sz) => `700 ${sz}px DejaVuB`;
  let fsz = 62; const sizes = () => words.map(w => PUNCH.has(w) ? fsz * 1.22 : fsz);
  const meas = () => { const sz = sizes(); return words.map((w, i) => { c.font = font(sz[i]); return c.measureText(w).width; }); };
  let widths = meas(); const gap = () => fsz * 0.45;
  while (widths.reduce((a, b) => a + b, 0) + gap() * (words.length - 1) > 800 && fsz > 32) { fsz -= 3; widths = meas(); }
  const sz = sizes(), total = widths.reduce((a, b) => a + b, 0) + gap() * (words.length - 1);
  const y = 1386, bh = Math.max(...sz) * 1.35;
  let shownW = 0; words.forEach((w, i) => { const wd = ws[ch[i]]; if (!wd || t >= wd.start - 0.05) shownW = widths.slice(0, i + 1).reduce((a, b) => a + b, 0) + gap() * i; });
  if (!shownW) return;
  c.fillStyle = 'rgba(10,10,14,0.62)'; rr(c, 540 - total / 2 - 30, y - bh / 2 - 4, Math.max(shownW, widths[0]) + 60, bh + 8, 22); c.fill();
  c.font = '800 32px Inter'; const tag = line.speaker === 'chef' ? 'CHEF' : 'KEVIN', tw = c.measureText(tag).width + 30;
  c.fillStyle = spk; rr(c, 540 - tw / 2, y - bh / 2 - 48, tw, 42, 21); c.fill();
  c.fillStyle = '#111'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(tag, 540, y - bh / 2 - 26);
  let x = 540 - total / 2;
  words.forEach((w, i) => {
    const wi = ch[i], wd = ws[wi], shown = !wd || t >= wd.start - 0.05;
    const active = wd && shown && t <= (ws[wi + 1] ? ws[wi + 1].start : line.end + 0.3);
    const pop = wd ? eback(seg(t, wd.start - 0.05, wd.start + 0.09), 1.6) : 1;
    if (shown) { const pp = 1 + (pop - 1) * Math.min(1, 160 / widths[i]);
      c.save(); c.translate(x + widths[i] / 2, y); c.scale(pp, pp);
      c.font = font(sz[i]); c.textAlign = 'center'; c.textBaseline = 'middle';
      c.lineJoin = 'round'; c.lineWidth = sz[i] * 0.16; c.strokeStyle = '#0d0d0d'; c.strokeText(w, 0, 2);
      c.fillStyle = (active || PUNCH.has(w)) ? '#FFE14D' : '#FFFFFF'; c.fillText(w, 0, 2); c.restore(); }
    x += widths[i] + gap();
  });
}

// ------------------------------------------------------------------ frame
function renderFrame(fi) {
  const t = fi / FPS, C = cam(t);
  ctx.save(); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  const zb = Math.max(1.0, 1 + (C[2] - 1) * 0.16), hb = W / (2 * zb), vb = H / (2 * zb);
  withCam(ctx, clamp(540 + (C[0] - 540) * 0.35, hb, W - hb), clamp(960 + (C[1] - 960) * 0.35, vb, H - vb), zb, () => ctx.drawImage(BG.chef, 0, 0));
  LWK = C[2] > 1.4 ? Math.pow(1.4 / C[2], 0.6) : 1;
  withCam(ctx, C[0], C[1], C[2], () => {
    drawKevin(ctx, t);
    const S = chefS(t);
    S.arms = smoothArms(tt => chefS(tt).arms, t);
    drawPerson(ctx, 'chef', S);
    chefDeskCU(ctx, DESK, CS);
  });
  LWK = 1;
  blowFx(ctx, t, C);
  heartbeat(ctx, t);
  vignette(ctx, 0.3);
  emojiPop(ctx, t, L.c2.words[1].start, '👀', 860, 1060, 130, 0.12);
  emojiPop(ctx, t, BLOW + 0.1, '💨', 860, 760, 140, 0.1);
  emojiPop(ctx, t, L.c3.words[0].start, '😏', 860, 1060, 130, 0.1);
  emojiPop(ctx, t, YELL, '💢', 850, 520, 150, 0);
  if (t > BOX_FALL && t < 21) { const [kx, ky] = toScreen([KX + 120, KY - 330], C); emojiPop(ctx, t, BOX_FALL + 0.05, '😳', Math.min(kx, 860), Math.max(ky, 520), 130, -0.1); }
  emojiPop(ctx, t, WINK, '😉', 860, 1060, 140, 0.12);
  klack(ctx, t, C);
  if (t < 2.35) redCard(ctx, ['SCHAFFST', 'DU ES?'], ['#FFFFFF', '#FFE14D'], 300, 92, eback(seg(t, 0, 0.3), 2), 1 - seg(t, 2.0, 2.35));
  countdown(ctx, t);
  if (t >= 23.6) redCard(ctx, ['EHRLICH:', 'BEI WELCHER', 'SEKUNDE?'], ['#FFE14D', '#FFFFFF', '#FFFFFF'], 330, 74, eback(seg(t, 23.6, 23.9), 2));
  captions(ctx, t);
  grain(ctx, t);
  ctx.restore();
}

async function init() {
  await document.fonts.load('900 80px Unbounded'); await document.fonts.load('900 80px Inter'); await document.fonts.load('800 30px Inter'); await document.fonts.load('700 62px DejaVuB');
  await document.fonts.load('80px "Noto Color Emoji"');
  BG.chef = buildChefBG();
  return true;
}
window.init = init; window.renderFrame = renderFrame;
window.grab = (q = 0.93) => cv.toDataURL('image/jpeg', q);
