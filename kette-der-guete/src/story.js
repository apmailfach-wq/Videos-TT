// ---------- timeline ----------
const clus = t => t >= 17 ? { O: LOOP, s: t - 21 } : { O: 0, s: t + 3 };
const vel = (fn, t) => (fn(t + 0.02) - fn(t - 0.02)) / 0.04;
const STEPLOG = []; const PREV = {};
function walkFor(name, x, v, s, run = 0, onScreen = true) {
  const stride = (116 + run * 70) * s;
  const ph = Math.PI * x / stride;
  const amp = clamp(Math.abs(v) / 110);
  if (GHOST) return walkPose(ph, amp, run);
  if (onScreen && amp > 0.4 && PREV[name] != null && Math.floor(PREV[name] / Math.PI) !== Math.floor(ph / Math.PI)) STEPLOG.push([CUR_T, name, run]);
  PREV[name] = ph;
  return walkPose(ph, amp, run);
}
function poseMix(a, b, k) {
  const m = (x, y) => Array.isArray(x) ? x.map((v, i) => m(v, y[i])) : lerp(x, y, k);
  return { legs: m(a.legs, b.legs), arms: m(a.arms, b.arms), lean: lerp(a.lean || 0, b.lean || 0, k) };
}
const SIT_BENCH = { legs: [[1.42, 1.42], [1.55, 1.52]], arms: [[0.5, 0.4], [0.6, 0.3]], lean: 0.1 };
const SIT_GROUND = { legs: [[2.3, 2.6], [2.15, 2.45]], arms: [[1.0, 0.9], [1.1, 0.8]], lean: -0.05 };
const KNEEL = { legs: [[0.15, 1.65], [-0.05, 1.6]], arms: [[0.9, 0.2], [1.0, 0.2]], lean: 0.25 };
const CROUCH = { legs: [[1.25, 2.1], [1.05, 1.9]], arms: [[0.8, 0.2], [0.9, 0.2]], lean: 0.6 };
const standHip = s => GY - 146 * s;
const shiver = t => 1.6 * Math.sin(2 * Math.PI * qf(10.5) * t) + 1.0 * Math.sin(2 * Math.PI * qf(13.7) * t);
const HUG = [[0.55, 1.95], [0.6, 2.0]];
function onScr(x) { const X = sx(x); return X > -60 && X < W + 60; }

// ----- umbrella shared by girl / woman / grandpa (cluster) -----
function womanX(t) { // exterior
  const { O, s } = clus(t);
  if (t < 18.95 && t >= 18.5) return lerp(5340, 5360, ss(t, 18.62, 18.95));
  if (O === LOOP && s < 0) return 5360;
  return kl(s, [[0, 5360], [0.4, 5395], [1.0, 5395], [2.6, 4900]]);
}
function clusterUmb(t) {
  const { O, s } = clus(t);
  if (O === LOOP && s < 0) {
    if (t < 18.62) return null;
    const wx = womanX(t);
    if (t < 18.95) return { hx: wx + 30, hy: GY - 125, tilt: Math.PI, open: 0 };
    if (t < 19.45) { const k = ss(t, 18.95, 19.12); return { hx: wx + 30, hy: lerp(GY - 150, GY - 222, k), tilt: lerp(Math.PI, 0, k), open: ss(t, 19.08, 19.3) }; }
    const k = ss(t, 19.45, 19.95);
    return { hx: lerp(wx + 30, O - 185, k), hy: lerp(GY - 222, GY - 228, k), tilt: lerp(0, 0.24, k), open: 1 };
  }
  if (s > 4.1) return null;
  const sway = 0.03 * wave(t, 0.5);
  if (s < 0.6) { const k = ss(s, 0, 0.6); return { hx: lerp(O - 185, O - 84, k), hy: lerp(GY - 228, GY - 182, k), tilt: lerp(0.24, 0, k) + sway * k, open: 1 }; }
  if (s < 2.85) return { hx: O - 84, hy: GY - 182 + 2 * wave(t, 0.5, 1), tilt: sway, open: 1 };
  if (s < 3.75) { const k = ss(s, 2.85, 3.75); return { hx: lerp(O - 84, O + 22, k), hy: lerp(GY - 182 + 2 * wave(t, 0.5, 1), GY - 232, k), tilt: lerp(sway, 0.3, k), open: 1 }; }
  const k = ss(s, 3.75, 4.1);
  return { hx: lerp(O + 22, O + 112 - 40, k), hy: lerp(GY - 232, GY - 238, k), tilt: lerp(0.3, -0.05, k), open: 1 };
}

// ----- GIRL -----
function girl(t) {
  const { O, s } = clus(t); const S = 0.8;
  const x0 = O + kf(s, [[2.85, -110], [3.6, -52], [3.95, -52], [4.45, -85]]);
  let x = x0, dir = 1, lit = O === LOOP ? ss(s, -0.85, -0.6) : 1;
  let pose = { ...STAND, arms: STAND.arms.map(a => [...a]) }, face = { smile: 0.6 }, headTilt = 0, swing = 0;
  if (O === LOOP && s < -1.25) { pose.arms = HUG; pose.lean = 0.12; face = { smile: -0.6, worry: 1, open: 0.7 }; headTilt = -0.3; x += shiver(t); }
  else if (O === LOOP && s < -0.85) { const k = ss(s, -1.3, -1.0); pose.arms = HUG; headTilt = lerp(-0.3, 0.35, k); face = { smile: -0.3, surprise: ss(s, -1.2, -1.05) * (1 - ss(s, -0.95, -0.8)), worry: 0.5 }; dir = -1; }
  else if (O === LOOP && s < 0.45) { dir = -1; headTilt = 0.3 * (1 - ss(s, 0, 0.4)); pose.arms = [[0.35, 2.1], [0.45, 2.05]]; face = { smile: 1, tears: ss(s, -0.75, -0.45) * (1 - ss(s, 0.3, 0.6)), happy: s > -0.6 && s < -0.15 ? 1 : 0 }; }
  else if (s < 2.2) { dir = -1; face = { smile: 0.9 }; if (s > 1.15 && s < 2.05) { pose.arms[1] = [2.55 + 0.3 * wave(t, 2.5), 0.4]; } }
  else if (s < 2.85) { face = { smile: lerp(0.9, 0.2, ss(s, 2.3, 2.5)), worry: 0.6 * ss(s, 2.3, 2.5), surprise: 0.3 }; }
  else if (s < 4.1) { face = { smile: 0.65, worry: 0.2 }; }
  else { face = { smile: 1, happy: s < 4.75 ? 1 : 0 }; pose.arms = [[-0.4, -0.6], [-0.35, -0.6]]; x += 0; headTilt = 0.1; }
  const vx = vel(tt => O + kf(tt - (tt >= 17 ? 21 : -3), [[2.85, -110], [3.6, -52], [3.95, -52], [4.45, -85]]), t);
  if (Math.abs(vx) > 5) { const w = walkFor('girl', x0 - O, vx, S, 0, onScr(x)); pose.legs = w.legs; }
  const U = clusterUmb(t);
  if (U && s >= 0.45 && s <= 3.85) pose.arms[0] = { to: [U.hx, U.hy], bend: -1 };
  if (s > 4.1 && O === 0) pose.yOff = -Math.abs(wave(t, 1.5)) * 6;
  if (O === 0 && t > 6) return null;
  return { name: 'girl', x, dir, s: S, lit, col: COL.girl, face, headTilt, ...pose, yOff: pose.yOff, swing, seed: 0.7, acc: { ponytail: 1, backpack: 1 } };
}

// ----- GRANDPA -----
function gX(t) {
  const { O, s } = clus(t);
  if (s < 3.3) return O + kl(s, [[1.0, 720], [2.7, 150]]);
  if (O === 0 && t < 3.9) return kl(s, [[3.3, 150], [3.6, 112], [4.65, 112], [6.3, 790]]);
  if (O === 0) return kl(t, [[3.9, 830], [4.6, 960], [5.5, 960], [7.3, 360]]);
  return null;
}
function grandpa(t) {
  const { O, s } = clus(t); const S = 1;
  if (O === LOOP && s < 1) return null;
  if (O === 0 && t > 7.1) return null;
  if (O === 0 && t > 3.52 && t < 3.9) return null;
  const x0 = gX(t); let x = x0;
  let dir = -1, lit = O === 0 && s >= 4.05 ? ss(s, 4.05, 4.3) : 0, alpha = 1;
  let pose = { ...STAND, arms: STAND.arms.map(a => [...a]), lean: 0.14 }, face = { smile: -0.4, worry: 0.9, open: 0.7 }, headTilt = -0.15;
  const v = vel(gX, t);
  if (s < 3.3) { pose.arms = HUG; x += shiver(t); }
  if (Math.abs(v) > 5) { const w = walkFor('grandpa', x0 - O, v, S, 0, onScr(x)); pose.legs = w.legs; pose.lean += w.lean; if (s >= 4.6) pose.arms = w.arms; }
  if (s >= 3.3 && s < 4.1) { pose.arms = [HUG[0], HUG[1]]; headTilt = lerp(-0.15, 0.35, ss(s, 3.3, 3.5)); face = { smile: -0.2, surprise: ss(s, 3.4, 3.55) * (1 - ss(s, 3.95, 4.1)), worry: 0.4 }; }
  if (s >= 4.1 && s < 4.6) { headTilt = 0.15; face = { smile: 1, tears: ss(s, 4.15, 4.35), happy: 0 }; pose.lean = 0.14 + 0.25 * Math.sin(Math.PI * lin(s, 4.2, 4.55)); pose.arms[1] = { to: [x + dir * 16, GY - 205], bend: -1 }; }
  if (s >= 4.6) { dir = 1; face = { smile: 0.85, tears: O === 0 && t < 2.5 ? 1 - ss(t, 1.8, 2.4) : 0 }; headTilt = 0.05; }
  if (O === 0 && t >= 3.3 && t < 3.52) alpha = 1 - ss(t, 3.3, 3.5);
  if (O === 0 && t >= 3.9 && t < 4.05) alpha = ss(t, 3.9, 4.05);
  if (O === 0 && t >= 5.5) dir = -1;
  // umbrella
  let U = clusterUmb(t);
  const bob = Math.abs(Math.cos(Math.PI * (x0 - O) / 116)) * 3;
  if (!U && O === 0 && s > 4.1) U = { hx: x + dir * 40, hy: GY - 238 + bob, tilt: (t > 4.6 && t < 5.4) ? 0.25 * ss(t, 4.6, 4.8) * (1 - ss(t, 5.2, 5.4)) : 0, open: 1 };
  if (U && s >= 3.65) pose.arms[0] = { to: [U.hx, U.hy], bend: -1 };
  // bread
  let bread = null;
  if (O === 0 && t >= 3.9) {
    const hold = [x + dir * 14, GY - 150];
    const giveK = ss(t, 4.75, 5.0) * (1 - ss(t, 5.15, 5.35));
    const target = [1050, GY - 168];
    const bpos = [lerp(hold[0], target[0], giveK), lerp(hold[1], target[1], giveK)];
    pose.arms[1] = { to: bpos, bend: -1 };
    bread = { hold, give: t < 5.02 ? bpos : null };
    if (t > 4.65 && t < 5.5) { face = { smile: 0.95 }; pose.lean = 0.14 + 0.18 * ss(t, 4.7, 4.9); }
  }
  return { name: 'grandpa', x, dir, s: S, lit, col: COL.grandpa, face, headTilt, alpha, ...pose, seed: 1.9, acc: { cap: 1, mustache: 1 }, U, bread };
}

// ----- HOMELESS + DOG -----
function hX(t) { return kl(t, [[0, 1110], [5.55, 1110], [6.4, 1365], [7.62, 1365], [8.95, 2290], [9.95, 2290], [12.0, 1660]]); }
function homeless(t) {
  if (t > 12 || t < 2.2) return null;
  const S = 1; let x = hX(t), dir = t < 5.45 ? -1 : (t < 9.95 ? 1 : -1);
  let lit = ss(t, 5.0, 5.25), pose, face = { smile: -0.5, worry: 0.8, open: 0.6 }, headTilt = -0.35, hipY = null;
  const v = vel(hX, t);
  if (t < 5.4) { pose = { ...SIT_GROUND }; hipY = GY - 30; }
  else if (t < 5.6) { const k = ss(t, 5.4, 5.6); pose = poseMix(SIT_GROUND, STAND, k); hipY = lerp(GY - 30, standHip(S), k); }
  else if (t >= 6.4 && t < 6.55) { const k = ss(t, 6.4, 6.55); pose = poseMix(STAND, SIT_BENCH, k); hipY = lerp(standHip(S), GY - 92, k); }
  else if (t >= 6.55 && t < 7.5) { pose = { ...SIT_BENCH }; hipY = GY - 92; }
  else if (t >= 7.5 && t < 7.62) { const k = ss(t, 7.5, 7.62); pose = poseMix(SIT_BENCH, STAND, k); hipY = lerp(GY - 92, standHip(S), k); }
  else { const run = t > 7.6 && t < 8.95 ? 1 : 0; const w = walkFor('homeless', x, v, S, run, onScr(x)); pose = { legs: w.legs, arms: w.arms, lean: w.lean }; if (Math.abs(v) < 5) pose = { ...STAND, arms: STAND.arms.map(a => [...a]) }; }
  pose.arms = pose.arms.map(a => Array.isArray(a) ? [...a] : a);
  let bread = null, wallet = null;
  if (t >= 4.65) { headTilt = lerp(-0.35, 0.25, ss(t, 4.65, 4.8)); face = { smile: -0.2, surprise: ss(t, 4.75, 4.9), worry: 0.3 }; }
  if (t >= 4.85 && t < 5.05) pose.arms[1] = { to: [1050, GY - 168], bend: -1 };
  if (t >= 5.0) {
    face = { smile: 1, tears: ss(t, 5.1, 5.3) * (1 - ss(t, 6.2, 6.5)), happy: t > 5.15 && t < 5.5 ? 1 : 0 }; headTilt = 0.15;
    let bp;
    if (t < 5.25) { const k = ss(t, 5.02, 5.25); bp = [lerp(1050, x + dir * 16, k), lerp(GY - 168, (hipY ?? standHip(S)) - 70, k)]; }
    else if (t < 6.55) bp = [x + dir * 16, (hipY ?? standHip(S)) - 70];
    else if (t < 6.9) { const k = Math.sin(Math.PI * lin(t, 6.55, 6.9)); bp = [x + dir * lerp(16, 34, k), (hipY) - lerp(70, 110, k)]; face.chew = t > 6.6; }
    else bp = [x + dir * 22, (hipY ?? standHip(S)) - 40];
    if (t < 9.95) { pose.arms[0] = { to: bp, bend: 1 }; bread = { x: bp[0], y: bp[1], ang: t < 6.55 ? 1.2 * dir : 0.3 * dir }; }
  }
  if (t >= 6.9 && t < 7.5) { face = { smile: 0.1, surprise: ss(t, 6.9, 7.0) * (1 - ss(t, 7.35, 7.5)) }; headTilt = -0.2; }
  if (t >= 7.0) {
    let wp;
    if (t < 7.25) { const k = ss(t, 7.05, 7.25); wp = [lerp(1450, x + dir * 40, k), lerp(GY - 92, GY - 180, k)]; pose.lean = 0.3 * Math.sin(Math.PI * lin(t, 7.0, 7.3)) + 0.1; }
    else if (t < 7.62) wp = [x + dir * 40, GY - 180];
    else if (t < 8.95) wp = [x + dir * 62, GY - 215];
    else if (t < 9.32) { const k = ss(t, 8.95, 9.25); wp = [lerp(x + dir * 62, 2370, k), lerp(GY - 215, GY - 195, k)]; }
    else wp = null;
    if (wp) { pose.arms[1] = { to: wp, bend: -1 }; wallet = { x: wp[0], y: wp[1] }; }
    if (t >= 7.6 && t < 8.95) { face = { smile: 0.3, worry: -0.5 }; headTilt = 0.1; }
  }
  if (t >= 9.32 && t < 9.9) { pose.arms[1] = { to: [2370, GY - 188 + 9 * Math.sin(Math.PI * 2 * 4 * lin(t, 9.4, 9.9))], bend: -1 }; face = { smile: 1, happy: 1 }; }
  if (t >= 9.9) { face = { smile: 0.9 }; }
  return { name: 'homeless', x, dir, s: S, lit, col: COL.homeless, face, headTilt, hipY, ...pose, seed: 2.6, acc: { beanie: 1, scarf: 1 }, bread, wallet };
}
function dog(t) {
  if (t > 12.3 || t < 2.2) return;
  const lit = ss(t, 5.05, 5.3);
  if (t < 5.5) { drawDog(1205, -1, t, lit, 'lie', 0); return; }
  const off = kf(t, [[9.9, -85], [10.3, 85]]);
  const x = lerp(1205, hX(t - 0.22) + off, ss(t, 5.5, 5.8));
  const v = vel(tt => hX(tt - 0.22), t);
  const dir = t < 9.95 ? 1 : -1;
  drawDog(x, dir, t, lit, 'stand', Math.abs(v) > 5 ? Math.PI * x / 60 : 0);
}

// ----- BUSINESSMAN -----
function bX(t) { return kl(t, [[0, 1480], [5.8, 1480], [8.9, 2450], [10.4, 2450], [10.7, 2520], [11.6, 2520], [13.3, 3880]]); }
const BOX_LAND = [[2440, 0.25], [2505, -0.4], [2590, 0.15], [2470, 0.9]];
const STACK = i => [2668, GY - 116 - i * 42];
function boxPickT(i) { return 10.75 + 0.17 * i; }
function biz(t) {
  if (t > 13.3 || t < 3.5) return null;
  const S = 1.02; let x = bX(t), dir = (t >= 9.0 && t < 9.95) ? -1 : 1, lit = ss(t, 9.33, 9.5);
  let pose, hipY = null, face = { smile: -0.1, worry: 0.4 }, headTilt = 0, acc = { tie: 1, hairNeat: 1 };
  const v = vel(bX, t);
  if (t < 5.6) { pose = { ...SIT_BENCH, arms: [[1.0, 1.2], [1.1, 1.1]] }; hipY = GY - 92; face = { smile: 0, phone: 1 }; headTilt = -0.3; }
  else if (t < 5.8) { const k = ss(t, 5.6, 5.8); pose = poseMix(SIT_BENCH, STAND, k); hipY = lerp(GY - 92, standHip(S), k); }
  else if (t >= 10.7 && t < 11.45) { pose = { ...CROUCH, arms: CROUCH.arms.map(a => [...a]) }; }
  else if (t >= 11.45 && t < 11.6) { pose = poseMix(CROUCH, STAND, ss(t, 11.45, 11.6)); }
  else { const run = (t > 10.4 && t < 10.7) || t > 11.6 ? 1 : 0; const w = walkFor('biz', x, v, S, run, onScr(x)); pose = { legs: w.legs, arms: w.arms, lean: w.lean }; if (Math.abs(v) < 5) pose = { ...STAND, arms: STAND.arms.map(a => [...a]) }; }
  pose.arms = pose.arms.map(a => Array.isArray(a) ? [...a] : a);
  const sh = (hipY ?? standHip(S)) - 90;
  if ((t > 6.6 && t < 7.0) || (t > 9.95 && t < 10.15) || (t > 10.25 && t < 10.35)) { pose.arms[0] = { to: [x + dir * 26, sh + 10], bend: 1 }; headTilt = -0.15; }
  let wallet = null;
  if (t >= 9.0 && t < 9.95) {
    face = { smile: 0, surprise: ss(t, 9.0, 9.1) * (1 - ss(t, 9.3, 9.4)) };
    if (t < 9.2) pose.arms[0] = { to: [x - dir * 5, GY - 150], bend: 1 };
    if (t >= 9.22 && t < 9.32) pose.arms[1] = { to: [2372, GY - 195], bend: -1 };
    if (t >= 9.32) { pose.arms[1] = { to: [2370, GY - 188 + 9 * Math.sin(Math.PI * 2 * 4 * lin(t, 9.4, 9.9))], bend: -1 }; face = { smile: 1, happy: t < 9.7 ? 1 : 0 }; if (t < 9.42) wallet = { x: 2370, y: GY - 193 }; }
  }
  if (t >= 9.95) face = { smile: 0.4 };
  if (t >= 10.12 && t < 10.4) face = { smile: -0.2, surprise: t < 10.3 ? 1 : 0, worry: 0.8 };
  if (t >= 10.4) face = { smile: 0.7 };
  if (t >= 11.45) face = { smile: 1 };
  let carry = null;
  if (t >= 10.75 && t < 11.45) {
    const i = Math.min(3, Math.floor((t - 10.75) / 0.17)); const st = boxPickT(i), k = (t - st) / 0.17;
    const g = [BOX_LAND[i][0], GY - 22], tgt = STACK(i);
    const p = k < 0.45 ? [lerp(x + 60, g[0], ss(k, 0, 0.45)), lerp(GY - 120, g[1], ss(k, 0, 0.45))] : [lerp(g[0], tgt[0], ss(k, 0.45, 1)), lerp(g[1], tgt[1], ss(k, 0.45, 1)) - Math.sin(Math.PI * ss(k, 0.45, 1)) * 30];
    pose.arms[1] = { to: p, bend: -1 }; pose.arms[0] = { to: [p[0] - 12, p[1] + 6], bend: -1 };
  }
  // briefcase
  let brief;
  if (t < 5.7) brief = { x: 1585, y: GY - 20, onGround: 1 };
  else if (t >= 10.65 && t < 11.55) brief = { x: 2490, y: GY - 20, onGround: 1 };
  else brief = { hand: 0 };
  return { name: 'biz', x, dir, s: S, lit, col: COL.biz, face, headTilt, hipY, ...pose, seed: 3.1, acc, wallet, brief, carry };
}

// ----- COURIER -----
function cX(t) { return kl(t, [[9.0, 3010], [10.1, 2720], [10.1, 2720], [11.65, 2710], [12.55, 3060], [12.9, 3060], [13.35, 3200], [14.1, 3200], [14.45, 3060], [14.65, 3060], [15.9, 2560]]); }
function courier(t) {
  if (t < 9.0 || t > 15.9) return null;
  const S = 1; let x = cX(t), dir = (t < 11.62 || t >= 14.05) ? -1 : 1, lit = ss(t, 11.4, 11.6);
  let pose, hipY = null, face = { smile: 0.2 }, headTilt = 0;
  const v = vel(cX, t);
  if (t >= 10.1 && t < 10.35) { const k = ss(t, 10.1, 10.35); pose = poseMix({ ...STAND, lean: 0 }, KNEEL, k); pose.lean = KNEEL.lean + 0.6 * Math.sin(Math.PI * k); hipY = lerp(standHip(S), GY - 78, k); }
  else if (t >= 10.35 && t < 11.45) { pose = { ...KNEEL, arms: KNEEL.arms.map(a => [...a]) }; hipY = GY - 78; }
  else if (t >= 11.45 && t < 11.65) { const k = ss(t, 11.45, 11.65); pose = poseMix(KNEEL, STAND, k); hipY = lerp(GY - 78, standHip(S), k); }
  else if ((t >= 12.55 && t < 12.9) || (t >= 14.45 && t < 14.65)) { const k = Math.sin(Math.PI * lin(t, t < 13 ? 12.55 : 14.45, t < 13 ? 12.9 : 14.65)); pose = poseMix(STAND, CROUCH, k * 0.8); }
  else { const w = walkFor('courier', x, v, S, 0, onScr(x)); pose = { legs: w.legs, arms: w.arms, lean: w.lean }; if (Math.abs(v) < 5) pose = { ...STAND, arms: STAND.arms.map(a => [...a]) }; }
  pose.arms = pose.arms.map(a => Array.isArray(a) ? [...a] : a);
  const hip = hipY ?? standHip(S);
  // stack & cup
  let boxes = [], cup = null, cupHeart = 0;
  const holdingStack = t < 10.1 || (t >= 11.45 && t < 12.7) || t >= 14.6;
  const stackBase = [x + dir * 44, hip - 40];
  if (holdingStack) {
    for (let i = 0; i < 4; i++) boxes.push([stackBase[0], stackBase[1] - i * 42, 0]);
    if (t < 12.7) cup = [stackBase[0], stackBase[1] - 4 * 42 + 22];
    pose.arms[0] = { to: [stackBase[0] - dir * 22, stackBase[1] + 12], bend: -1 }; pose.arms[1] = { to: [stackBase[0] + dir * 6, stackBase[1] + 14], bend: -1 };
  }
  if (t >= 10.1 && t < 11.45) { // falling / receiving
    for (let i = 0; i < 4; i++) {
      const pt = boxPickT(i);
      if (t < pt + 0.09) { // flying or on ground
        const k = ss(t, 10.1, 10.5 + i * 0.04);
        const from = [2720 - 44, standHip(S) - 40 - i * 42], to = [BOX_LAND[i][0], GY - 22];
        boxes.push([lerp(from[0], to[0], k), lerp(from[1], to[1], k) - Math.sin(Math.PI * k) * (120 + i * 30), lerp(0, BOX_LAND[i][1] + (k < 1 ? k * 6 : 0), k)]);
      } else if (t < pt + 0.17) { // being carried (biz)
        const k = (t - pt) / 0.17; const g = [BOX_LAND[i][0], GY - 22], tgt = STACK(i);
        boxes.push([lerp(g[0], tgt[0], ss(k, 0.45, 1)), lerp(g[1], tgt[1], ss(k, 0.45, 1)) - Math.sin(Math.PI * ss(k, 0.45, 1)) * 30, BOX_LAND[i][1] * (1 - ss(k, 0.45, 1))]);
      } else boxes.push([...STACK(i), 0]);
    }
    const ck = ss(t, 10.1, 10.55);
    if (t < 11.25) cup = [lerp(2676, 2560, ck), lerp(standHip(S) - 40 - 4 * 42 + 22, GY, ck) - Math.sin(Math.PI * ck) * 200];
    else { const k = ss(t, 11.25, 11.42); cup = [lerp(2560, 2668, k), lerp(GY, STACK(3)[1] - 22, k) - Math.sin(Math.PI * k) * 40]; }
    pose.arms[0] = { to: [2682, GY - 100], bend: -1 }; pose.arms[1] = { to: [2672, GY - 96], bend: -1 };
    face = t < 10.35 ? { smile: -0.3, surprise: 1 } : { smile: -0.6, worry: 1, open: 0.8 };
    if (t > 10.8) face = { smile: 0.3, surprise: 0.6 * (1 - ss(t, 11.0, 11.2)), worry: 0.3 };
    headTilt = t < 10.5 ? -0.2 : 0.1;
  }
  if (t >= 11.42) face = { smile: 1, happy: t > 11.5 && t < 11.9 ? 1 : 0 };
  if (t >= 12.7 && t < 14.6) {
    for (let i = 0; i < 4; i++) boxes.push([3100, GY - 22 - i * 42, 0]);
    let cp;
    if (t < 12.9) { const k = ss(t, 12.7, 12.9); cp = [lerp(3100, x + dir * 30, k), lerp(GY - 22 - 4 * 42 + 22, hip - 50, k)]; }
    else if (t < 13.35) cp = [x + dir * 30, hip - 50];
    else if (t < 13.72) { const k = ss(t, 13.35, 13.6); cp = [lerp(x + dir * 30, 3282, k), lerp(hip - 50, GY - 170, k)]; }
    if (cp) { cup = cp; pose.arms[1] = { to: [cp[0] - dir * 4, cp[1] - 8], bend: -1 }; }
    if (t >= 13.75 && t < 14.05) pose.arms[1] = [2.7 + 0.35 * wave(t, 3), 0.3];
    face = { smile: 0.9 };
  }
  if (t > 14.6 && t < 14.65) boxes = boxes.slice(0, 4);
  return { name: 'courier', x, dir, s: S, lit, col: COL.courier, face, headTilt, hipY, ...pose, seed: 0.3, acc: { ccap: 1 }, boxes, cup };
}

// ----- NURSE (exterior) -----
function nX(t) { return kl(t, [[0, 3350], [14.45, 3350], [15.05, 3580], [15.3, 3590]]); }
function nurse(t) {
  if (t < 11.0 || t > 15.32) return null;
  const S = 0.95; let x = nX(t), dir = t < 14.35 ? -1 : 1, lit = ss(t, 13.72, 13.9);
  let pose, hipY = null, face = { smile: -0.3, open: 0.45, bags: 1, worry: 0.4 }, headTilt = -0.45, alpha = 1, yOff = 0;
  const v = vel(nX, t);
  if (t < 14.3) { pose = { ...SIT_BENCH, arms: [[0.6, 0.15], [0.7, 0.1]], lean: 0.35 }; hipY = GY - 90; }
  else if (t < 14.45) { const k = ss(t, 14.3, 14.45); pose = poseMix(SIT_BENCH, STAND, k); hipY = lerp(GY - 90, standHip(S), k); }
  else { const w = walkFor('nurse', x, v, S, 0, onScr(x)); pose = { legs: w.legs, arms: w.arms, lean: w.lean }; }
  pose.arms = pose.arms.map(a => Array.isArray(a) ? [...a] : a);
  const yawn = Math.max(0, Math.sin(Math.PI * lin(t, 12.55, 13.15)));
  if (yawn > 0) { face.yawn = yawn; headTilt = -0.2 + yawn * 0.3; pose.arms[1] = { to: [x + dir * 22, GY - 215], bend: -1 }; }
  let cup = null, heart = 0;
  if (t >= 13.42) { headTilt = 0.2; face = { smile: 0, surprise: ss(t, 13.45, 13.6) * (1 - ss(t, 13.75, 13.85)), bags: 1 }; }
  if (t >= 13.6) {
    let cp;
    if (t < 13.72) cp = [3282, GY - 170];
    else if (t < 13.95) { const k = ss(t, 13.72, 13.95); cp = [lerp(3282, x + dir * 26, k), lerp(GY - 170, (hipY ?? standHip(S)) - 60, k)]; }
    else if (t < 14.25) { const k = Math.sin(Math.PI * lin(t, 13.95, 14.25)); cp = [x + dir * lerp(26, 30, k), (hipY ?? standHip(S)) - lerp(60, 105, k)]; }
    else cp = [x + dir * 26, (hipY ?? standHip(S)) - 60];
    if (t > 14.45) cp = [x + dir * 30, standHip(S) - 55];
    cup = cp; pose.arms[1] = { to: [cp[0] + dir * 6, cp[1] - 10], bend: -1 }; pose.arms[0] = { to: [cp[0] - dir * 8, cp[1] - 8], bend: 1 };
    heart = lin(t, 13.8, 14.6);
  }
  if (t >= 13.75) { face = { smile: 1, happy: t > 13.9 && t < 14.3 ? 1 : 0, bags: 0 }; headTilt = 0.1; }
  if (t >= 15.05) { alpha = 1 - ss(t, 15.05, 15.3); yOff = -30 * ss(t, 15.05, 15.3); }
  return { name: 'nurse', x, dir, s: S, lit, col: COL.nurse, face, headTilt, hipY, yOff, alpha, ...pose, seed: 1.2, acc: { ncap: 1 }, cup, heart };
}

// ----- interior (nurse, woman, passengers) -----
function interior(t, bx) {
  const floor = BUS_GY - 60, acc = busAccel(t), sway = clamp(-acc / 2500, -0.25, 0.25);
  const sitHip = floor - 80;
  const figs = [];
  // grey passengers
  figs.push({ name: 'p1', x: bx - 330, dir: 1, s: 0.95, lit: 0, col: '#888', hipY: sitHip, gy: floor, ...SIT_BENCH, arms: [[1.0, 1.3], [1.1, 1.2]], face: { smile: 0, phone: 1, open: 0.8 }, headTilt: -0.4, seed: 0.5, acc: { hairNeat: 1 }, noShadow: 1 });
  figs.push({ name: 'p2', x: bx + 160, dir: 1, s: 0.95, lit: 0, col: '#888', hipY: sitHip, gy: floor, ...SIT_BENCH, arms: [[0.5, 0.6], [0.6, 0.5]], face: { smile: 0, open: 0.05 }, headTilt: -0.5 + 0.08 * wave(t, 1), seed: 2.2, acc: { beanie: 1 }, noShadow: 1 });
  // woman
  if (t < 18.65) {
    const ix = kl(t, [[0, -170], [17.05, -170], [17.3, -40], [18.35, -40], [18.62, 330]]);
    const v = vel(tt => kl(tt, [[0, -170], [17.05, -170], [17.3, -40], [18.35, -40], [18.62, 330]]), t);
    let pose, hipY = null, face = { smile: -0.2, worry: 0.6, open: 0.8 }, headTilt = -0.1, lit = ss(t, 17.38, 17.55);
    if (t < 17.05) { pose = { ...STAND, arms: STAND.arms.map(a => [...a]), lean: sway }; pose.arms[0] = { to: [bx - 170, floor - 300], bend: 1 }; pose.arms[1] = { to: [bx + ix + 22, floor - 140], bend: -1 }; }
    else if (t >= 17.3 && t < 17.45) { const k = ss(t, 17.3, 17.45); pose = poseMix(STAND, SIT_BENCH, k); hipY = lerp(floor - 146 * 0.97, sitHip, k); }
    else if (t >= 17.45 && t < 18.2) { pose = { ...SIT_BENCH, arms: [[0.3, 1.5], [0.4, 1.6]], lean: 0.02 }; hipY = sitHip; }
    else if (t >= 18.2 && t < 18.35) { const k = ss(t, 18.2, 18.35); pose = poseMix(SIT_BENCH, STAND, k); hipY = lerp(sitHip, floor - 146 * 0.97, k); }
    else { const w = walkFor('woman', ix, v, 0.97, 0, false); pose = { legs: w.legs, arms: w.arms, lean: w.lean }; }
    pose.arms = pose.arms.map(a => Array.isArray(a) ? [...a] : a);
    if (t >= 16.95 && t < 17.05) { headTilt = 0.1; face = { smile: 0.2, surprise: 0.6 }; }
    if (t >= 17.38) { face = { smile: 1, happy: t > 17.5 && t < 17.9 ? 1 : 0, tears: 0 }; headTilt = 0.05; }
    figs.push({ name: 'woman', x: bx + ix, dir: 1, s: 0.97, lit, col: COL.woman, hipY, gy: floor, ...pose, face, headTilt, seed: 3.3, acc: { hair: 1, belly: 1 }, noShadow: 1, closedUmb: true });
  }
  // nurse inside
  if (t >= 15.3) {
    const keys = [[15.3, 330], [15.7, -40], [16.75, -40], [17.0, 60]];
    const ix = kl(t, keys), v = vel(tt => kl(tt, keys), t);
    let dir = t < 15.72 ? -1 : (t < 16.35 ? 1 : (t < 16.75 ? -1 : (t < 17.0 ? 1 : -1)));
    let pose, hipY = null, face = { smile: 0.9 }, headTilt = 0;
    if (t >= 15.7 && t < 15.82) { const k = ss(t, 15.7, 15.82); pose = poseMix(STAND, SIT_BENCH, k); hipY = lerp(floor - 146 * 0.95, sitHip, k); }
    else if (t >= 15.82 && t < 16.5) { pose = { ...SIT_BENCH, arms: SIT_BENCH.arms.map(a => [...a]) }; hipY = sitHip; }
    else if (t >= 16.5 && t < 16.75) { const k = ss(t, 16.5, 16.75); pose = poseMix(SIT_BENCH, STAND, k); hipY = lerp(sitHip, floor - 146 * 0.95, k); }
    else if (Math.abs(v) > 5) { const w = walkFor('nurseIn', ix, v, 0.95, 0, false); pose = { legs: w.legs, arms: w.arms, lean: w.lean }; }
    else pose = { ...STAND, arms: STAND.arms.map(a => [...a]), lean: sway };
    pose.arms = pose.arms.map(a => Array.isArray(a) ? [...a] : a);
    const hip = hipY ?? floor - 146 * 0.95;
    // cup in back hand
    let cp = [bx + ix + dir * 24, hip - 55];
    if (t > 15.9 && t < 16.25) { const k = Math.sin(Math.PI * lin(t, 15.9, 16.25)); cp = [bx + ix + dir * lerp(24, 28, k), hip - lerp(55, 100, k)]; face = { smile: 1, happy: k > 0.5 ? 1 : 0 }; }
    pose.arms[0] = { to: [cp[0] - dir * 4, cp[1] - 8], bend: 1 };
    if (t >= 16.3 && t < 16.75) { face = { smile: 0.3, surprise: ss(t, 16.35, 16.45) }; }
    if (t >= 17.0 && t < 17.3) pose.arms[1] = { to: [bx - 20, floor - 175], bend: -1 };
    if (t >= 17.3) pose.arms[1] = { to: [bx + 60, floor - 300], bend: -1 };
    if (t >= 19.0 && t < 20.0) pose.arms[1] = [2.7 + 0.35 * wave(t, 3), 0.3];
    figs.push({ name: 'nurseIn', x: bx + ix, dir, s: 0.95, lit: 1, col: COL.nurse, hipY, gy: floor, ...pose, face, headTilt, seed: 1.2, acc: { ncap: 1 }, noShadow: 1, cupAt: cp });
  }
  return figs;
}

// ----- WOMAN (exterior) -----
function womanExt(t) {
  const { O, s } = clus(t);
  if (!(O === LOOP && t >= 18.6 && s < 2.6)) return null;
  const S = 0.97; const x = womanX(t);
  const v = vel(womanX, t);
  let dir = s < 0.95 ? 1 : -1, pose, face = { smile: 0.8 }, headTilt = 0, yOff = 0, alpha = 1, hood = ss(s, 0.9, 1.15);
  if (t < 18.95) { yOff = -36 * (1 - ss(t, 18.62, 18.95)); alpha = ss(t, 18.6, 18.7); }
  if (Math.abs(v) > 5) { const w = walkFor('womanExt', x, v, S, 0, onScr(x)); pose = { legs: w.legs, arms: w.arms, lean: w.lean }; }
  else pose = { ...STAND, arms: STAND.arms.map(a => [...a]) };
  pose.arms = pose.arms.map(a => Array.isArray(a) ? [...a] : a);
  const U = clusterUmb(t);
  if (U && s < 0.5) pose.arms[0] = { to: [U.hx, U.hy], bend: -1 };
  if (s < 0.5) pose.arms[1] = { to: [x + dir * 30, standHip(S) - 40], bend: -1 }; // hand on belly
  if (t > 19.2 && t < 19.5) { face = { smile: 0.2, worry: 0.7 }; }
  if (s >= 0.55 && s < 0.95) { pose.arms[1] = { to: [O - 112 + 6 * Math.sin(Math.PI * 2 * 3 * lin(s, 0.55, 0.95)), GY - 252], bend: -1 }; face = { smile: 1, happy: 1 }; }
  
  return { name: 'woman', x, dir, s: S, lit: 1, col: COL.woman, face, headTilt, yOff, alpha, ...pose, seed: 3.3, acc: { hair: 1, belly: 1 } };
}
