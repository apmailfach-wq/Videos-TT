// ---------- WINTER timeline: "Wärme kommt zurück" ----------
Object.assign(COL, { boy: '#5CC8FF', musician: '#FFB547', mother: '#5EF0A0', oldman: '#B98CFF', courier: '#FF8A3D', kid: '#FF5C8A', oma: '#FFD23F' });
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
const SLIP = { legs: [[1.7, 0.1], [1.35, 0.3]], arms: [[2.5, 0.3], [2.1, 0.5]], lean: -0.5 };
const CROUCH = { legs: [[1.25, 2.1], [1.05, 1.9]], arms: [[0.8, 0.2], [0.9, 0.2]], lean: 0.6 };
const HUG = [[0.55, 1.95], [0.6, 2.0]];
const standHip = s => GY - 146 * s;
const shiver = t => 1.6 * Math.sin(2 * Math.PI * qf(10.5) * t) + 1.0 * Math.sin(2 * Math.PI * qf(13.7) * t);
function onScr(x) { const X = sx(x); return X > -60 && X < W + 60; }
const P0 = () => ({ legs: STAND.legs.map(a => [...a]), arms: STAND.arms.map(a => [...a]), lean: 0 });
function walkP(name, xl, v, S, x) { if (Math.abs(v) < 5) return P0(); const w = walkFor(name, xl, v, S, 0, onScr(x)); return { legs: w.legs, arms: w.arms.map(a => [...a]), lean: w.lean }; }
const neckOf = f => f ? solve(f).neck : null;

// ===== camera =====
const CAMKEYS = [[0, 20], [1.6, 70], [2.4, 150], [3.5, 620], [4.1, 700], [4.7, 950], [5.4, 1010], [6.6, 1420], [7.4, 1590], [8.6, 1620], [9.7, 2080], [10.9, 2160], [12.3, 2700], [13.6, 2810], [14.4, 2880], [15.4, 3300], [17.4, 3360], [19.2, 3900], [20.6, 3990], [22.2, 4060]];
function buildCam() { camSpline = makeSpline(CAMKEYS, T, LOOP); }
function camera(t) { CAM.x = camSpline(t); CAM.z = 1.42; CAM.y = 1050; }

// ===== MUSICIAN (cluster, then market) =====
const SIT_Y = GY - 80;
function mX(t) {
  const { O, s } = clus(t);
  if (s < 2.6) return O + kl(s, [[1.0, 700], [2.6, 165]]);
  if (O === LOOP || t < 2.3) return O + 165;
  return kf(t, [[2.3, 165], [3.6, 600], [4.1, 600], [4.6, 880]]);
}
function musician(t) {
  const { O, s } = clus(t); const S = 1;
  if (O === LOOP && s < 1.0) return null;
  if (O === 0 && t > 7.3) return null;
  const x0 = mX(t); let x = x0, dir = -1;
  const lit = O === 0 ? ss(s, 4.1, 4.35) : 0;
  let pose = P0(), face = { smile: -0.4, worry: 0.9, open: 0.75 }, headTilt = -0.15, hipY = null;
  let guitar = 'back', scarf = O === 0 && s >= 3.9, cone = null, coin = null, notes = false;
  const v = vel(mX, t);
  if (s < 2.6) { pose = walkP('musician', x0 - O, v, S, x); pose.arms = HUG.map(a => [...a]); pose.lean += 0.12; x += shiver(t) * 0.6; }
  else if (s < 2.9) { const k = ss(s, 2.6, 2.9); pose = poseMix(STAND, SIT_BENCH, k); hipY = lerp(standHip(S), SIT_Y, k); guitar = k > 0.5 ? 'lap' : 'back'; }
  else if (O === LOOP || t < 2.2) {
    pose = { ...SIT_BENCH, arms: SIT_BENCH.arms.map(a => [...a]) }; hipY = SIT_Y; guitar = 'lap';
    if (s < 3.6) x += shiver(t) * 0.5;
    if (s >= 3.6 && s < 4.1) { const k = Math.sin(Math.PI * lin(s, 3.6, 4.15)); pose.lean = 0.1 + 0.3 * k; headTilt = 0.25; face = { smile: 0, surprise: ss(s, 3.6, 3.75), worry: 0.3 }; }
    if (s >= 4.1) { face = { smile: 1, tears: ss(s, 4.15, 4.35) * (1 - ss(s, 4.9, 5.2)), happy: s > 4.5 ? 1 : 0 }; headTilt = 0.1; notes = s > 4.45; }
  } else if (t < 2.35) { const k = ss(t, 2.2, 2.35); pose = poseMix(SIT_BENCH, STAND, k); hipY = lerp(SIT_Y, standHip(S), k); dir = 1; face = { smile: 0.9 }; }
  else {
    dir = 1; pose = walkP('musician', x0, v, S, x); face = { smile: 0.85 };
    if (t >= 3.55 && t < 4.1) {
      if (t < 3.8) { const k = Math.sin(Math.PI * lin(t, 3.58, 3.82)); pose.arms[1] = { to: [lerp(x + 20, 655, k), lerp(GY - 150, GY - 150, k)], bend: -1 }; if (t < 3.72) coin = [lerp(x + 20, 655, k), GY - 152]; }
      if (t >= 3.95) { const k = ss(t, 3.95, 4.1); const p = [lerp(668, x + 24, k), lerp(GY - 150, GY - 165, k)]; pose.arms[1] = { to: p, bend: -1 }; cone = p; }
      face = { smile: 1, happy: t > 3.85 && t < 4.05 ? 1 : 0 };
    }
    if (t >= 4.1) {
      let p = [x + 24, GY - 165];
      if (t >= 4.75) { const k = ss(t, 4.78, 5.0); p = [lerp(x + 24, 968, k), lerp(GY - 165, GY - 168, k)]; }
      if (t < 5.06) { pose.arms[1] = { to: p, bend: -1 }; cone = p; }
      if (t > 5.06) face = { smile: 1, happy: t < 5.6 ? 1 : 0 };
    }
  }
  // guitar strumming arms
  if (guitar === 'lap') {
    const G = [x + dir * 50, (hipY ?? standHip(S)) - 30];
    const nd = [dir * 0.94, -0.34];
    const fast = O === 0 && s > 4.45, still = s >= 3.6 && s < 4.45;
    const st = still ? 0 : Math.sin(2 * Math.PI * qf(fast ? 4 : 1.5) * t) * (fast ? 9 : 5);
    if (!(s >= 3.6 && s < 4.1)) {
      pose.arms[0] = { to: [G[0] + nd[0] * 62, G[1] + nd[1] * 62], bend: -1 };
      pose.arms[1] = { to: [G[0] - nd[0] * 18, G[1] + 8 + st], bend: -1 };
    } else pose.arms = [[0.7, 0.9], [0.8, 0.8]];
    guitar = { G, ang: dir > 0 ? -0.35 : Math.PI + 0.35 };
  }
  const f = { name: 'musician', x, dir, s: S, lit, col: COL.musician, face, headTilt, hipY, ...pose, seed: 1.3, acc: { longhair: 1 }, guitar, scarf, cone, coin, notes, notesT0: 1.45 };
  return f;
}

// ===== BOY (cluster) =====
function bXl(s) { return kf(s, [[3.3, -110], [3.65, 70], [4.1, 70], [4.35, 30], [4.7, 30], [6.3, -440]]); }
function boy(t) {
  const { O, s } = clus(t); const S = 0.8;
  if (O === 0 && s > 6.3) return null;
  const xl = bXl(s); let x = O + xl, dir = 1;
  const lit = O === LOOP ? ss(s, -0.8, -0.55) : 1;
  let pose = P0(), face = { smile: 0.6 }, headTilt = 0, yOff = 0;
  let scarf = 'none', held = null;
  const v = vel(tt => O + bXl(clus(tt).s), t);
  if (Math.abs(v) > 5) pose = walkP('boy', xl, v, S, x);
  const iL = O === LOOP;
  if (iL && s < -2.05) { pose.arms = HUG.map(a => [...a]); pose.lean = 0.1; face = { smile: -0.6, worry: 1, open: 0.7 }; headTilt = -0.3; x += shiver(t); }
  else if (iL && s < -1.7) { pose.arms = HUG.map(a => [...a]); dir = -1; headTilt = 0.3; face = { smile: -0.2, surprise: ss(s, -2.05, -1.95), worry: 0.5 }; }
  else if (iL && s < -0.8) { dir = -1; headTilt = 0.3; face = { smile: lerp(0, 0.7, ss(s, -1.3, -0.9)), surprise: 1 - ss(s, -1.4, -1.1), worry: 0.2 }; }
  else if (s < 0.9 && iL) {
    dir = -1; headTilt = 0.3 * (1 - ss(s, 0, 0.4));
    pose.arms = [[0.35, 2.1], [0.45, 2.05]];
    face = { smile: 1, tears: ss(s, -0.75, -0.45) * (1 - ss(s, 0.3, 0.6)), happy: (s > -0.6 && s < -0.15) || (s > 0.2 && s < 0.6) ? 1 : 0 };
    if (s > 0.2 && s < 0.6) headTilt = -0.1;
  } else if (s < 2.2) { dir = -1; face = { smile: 0.9 }; if (s > 1.0 && s < 2.05) pose.arms[1] = [2.55 + 0.3 * wave(t, 2.5), 0.4]; }
  else if (s < 2.85) { face = { smile: lerp(0.9, 0.1, ss(s, 2.3, 2.5)), worry: 0.6 * ss(s, 2.3, 2.5) }; }
  else if (s < 4.1) { face = { smile: 0.6, worry: 0.2 }; }
  else if (s < 4.7) { face = { smile: 1, happy: 1 }; pose.arms = [[-0.4, -0.6], [-0.35, -0.6]]; yOff = -Math.abs(wave(t, 1.5)) * 8; }
  else { dir = -1; face = { smile: 0.9 }; pose.arms[1] = [2.55 + 0.3 * wave(t, 2.5), 0.4]; }
  // scarf states
  const J0 = solve({ x, dir, s: S, ...pose, yOff });
  const nk = J0.neck;
  if (iL && s < -1.25) scarf = 'none';
  else if (s < 3.05) scarf = 'worn';
  if (s >= 2.85 && s < 3.05) { pose.arms[0] = { to: [nk[0] - 8, nk[1] + 10], bend: -1 }; pose.arms[1] = { to: [nk[0] + 14, nk[1] + 14], bend: -1 }; }
  if (s >= 3.05 && s < 3.9) {
    let p1, p2;
    const hy = GY - 160;
    if (s < 3.3) { const k = ss(s, 3.05, 3.3); p1 = [lerp(nk[0] - 10, x + 10, k), lerp(nk[1] + 8, hy, k)]; p2 = [lerp(nk[0] + 14, x + 46, k), lerp(nk[1] + 12, hy, k)]; }
    else if (s < 3.62) { p1 = [x + 10, hy]; p2 = [x + 46, hy]; }
    else { const mn = neckOf(musician(t)) || [O + 140, GY - 176]; const k = ss(s, 3.62, 3.88); p1 = [lerp(x + 10, mn[0] - 22, k), lerp(hy, mn[1] + 4, k)]; p2 = [lerp(x + 46, mn[0] + 22, k), lerp(hy, mn[1] + 4, k)]; }
    pose.arms[0] = { to: p1, bend: -1 }; pose.arms[1] = { to: p2, bend: -1 }; held = [p1, p2];
  }
  if (s >= 3.9 && s < 4.1) { const mn = neckOf(musician(t)) || [O + 140, GY - 176]; pose.arms[0] = { to: [mn[0] - 18, mn[1] + 6], bend: -1 }; pose.arms[1] = { to: [mn[0] + 16, mn[1] + 8], bend: -1 }; }
  return { name: 'boy', x, dir, s: S, lit, col: COL.boy, face, headTilt, ...pose, yOff, seed: 0.7, acc: { pompom: COL.boy }, scarf, held };
}

// ===== VENDOR (grey, behind counter) =====
function vendor(t) {
  if (t > 6 || t < 1.5) return null;
  const x = 735, dir = -1; let pose = P0(), face = { smile: 0.5 };
  let cone = null;
  pose.arms[1] = [0.5 + 0.15 * wave(t, 1), 0.9];
  if (t >= 3.78 && t < 4.0) { const k = ss(t, 3.78, 3.95); const p = [lerp(x - 30, 668, k), GY - 150]; pose.arms[1] = { to: p, bend: -1 }; cone = p; }
  if (t >= 3.55 && t < 3.78) { pose.arms[0] = { to: [665, GY - 145], bend: -1 }; face = { smile: 0.9 }; }
  if (t >= 3.0 && t < 3.6) { pose.arms[1] = { to: [x - 40, GY - 150 + 4 * wave(t, 3)], bend: -1 }; }
  if (t < 3.78 && t >= 3.6) cone = [x - 34, GY - 150];
  return { name: 'vendor', x, dir, s: 1, lit: 0, col: '#FFB547', face, headTilt: 0, ...pose, seed: 2.2, acc: { pompom: '#8A86A8', mustache: 1 }, cone, noShadow: true };
}

// ===== MOTHER + STROLLER =====
function moX(t) { return kf(t, [[5.6, 1060], [6.5, 1300], [7.2, 1300], [7.6, 1530], [7.8, 1530], [8.0, 1585]]); }
function strollerX(t) { if (t < 5.55) return 1150 + 6 * Math.sin(2 * Math.PI * qf(1.5) * t); return Math.min(moX(t), 1300) + 95; }
function mother(t) {
  if (t < 2.5 || t > 10.5) return null;
  const S = 0.95; const x0 = moX(t); let x = x0, dir = 1;
  const lit = ss(t, 5.05, 5.3);
  let pose = walkP('mother', x0, vel(moX, t), S, x), face = { smile: -0.3, worry: 0.9, open: 0.7 }, headTilt = -0.15, hipY = null, cone = null, hat = null;
  const sxv = strollerX(t);
  if (t < 4.75) { pose.arms[1] = { to: [sxv - 58, GY - 150], bend: -1 }; pose.arms[0] = { to: [sxv - 62, GY - 145], bend: -1 }; pose.lean = 0.12; }
  else if (t < 5.5) {
    dir = -1; headTilt = 0.1;
    face = { smile: -0.1, surprise: ss(t, 4.75, 4.85) * (1 - ss(t, 4.95, 5.05)) };
    if (t < 5.06) pose.arms[1] = { to: [972, GY - 168], bend: -1 };
    else { const k = ss(t, 5.06, 5.25); const p = [lerp(972, x - 22, k), lerp(GY - 168, GY - 175, k)]; pose.arms[1] = { to: p, bend: -1 }; cone = p; face = { smile: 1, tears: ss(t, 5.1, 5.3), happy: t > 5.2 && t < 5.45 ? 1 : 0 }; }
  } else {
    face = { smile: 0.9, tears: 1 - ss(t, 5.6, 6.2) };
    if (t < 6.5) { pose.arms[1] = { to: [sxv - 58, GY - 150], bend: -1 }; const p = t < 6.35 ? [x + 14, GY - 180] : [lerp(x + 14, sxv + 20, ss(t, 6.35, 6.5)), lerp(GY - 180, GY - 112, ss(t, 6.35, 6.5))]; pose.arms[0] = { to: p, bend: -1 }; cone = p; pose.lean = 0.15; }
    if (t >= 7.0) { face = { smile: 0, surprise: ss(t, 7.02, 7.12) * (1 - ss(t, 7.5, 7.7)), worry: 0.8 }; }
    if (t >= 7.6 && t < 7.85) { const k = Math.sin(Math.PI * lin(t, 7.6, 7.85)); pose = poseMix(P0(), CROUCH, k); const p = [lerp(x + 40, 1548, k), lerp(GY - 150, GY - 14, k)]; pose.arms[1] = { to: p, bend: -1 }; if (t > 7.72) hat = [p[0], p[1] - 6]; }
    if (t >= 7.85 && t < 8.0) { hat = [x + 40, GY - 175]; pose.arms[1] = { to: hat, bend: -1 }; }
    if (t >= 8.0 && t < 8.15) { const k = ss(t, 8.0, 8.13); const p = [lerp(x + 40, 1648, k), lerp(GY - 175, GY - 192, k)]; pose.arms[1] = { to: p, bend: -1 }; hat = p; pose.lean = 0.25 * k; }
    if (t >= 8.15 && t < 8.6) { const k = ss(t, 8.18, 8.55); const hp = [1614, lerp(GY - 140, GY - 200, k)]; pose.arms[0] = { to: hp, bend: -1 }; pose.arms[1] = { to: [hp[0] + 3, hp[1] - 4], bend: -1 }; pose.lean = -0.18 * (1 - k) + 0.05; face = { smile: 0.6, worry: 0.3 }; }
    if (t >= 8.6) { face = { smile: 1, happy: t < 9 ? 1 : 0 }; }
  }
  return { name: 'mother', x, dir, s: S, lit, col: COL.mother, face, headTilt, hipY, ...pose, seed: 3.1, acc: { hair: 1 }, cone, hat };
}
function strollerDraw(t) {
  if (t < 2.5 || t > 11) return;
  const x = strollerX(t);
  drawStroller(x, t, ss(t, 5.05, 5.3), t < 5.1 ? 'cry' : 'smile');
  if (t >= 6.5) { worldTransform(); drawCone(x + 20, GY - 108, 0.8, t); }
}

// ===== OLD MAN =====
function omX(t) { return kf(t, [[5.6, 1850], [7.0, 1650], [8.75, 1650], [9.95, 2090]], k => k); }
function oldman(t) {
  if (t < 5.5 || t > 12.6) return null;
  const S = 1; const x0 = omX(t); let x = x0, dir = -1;
  const lit = ss(t, 8.6, 8.85);
  let pose = walkP('oldman', x0, vel(omX, t), S, x), face = { smile: -0.2, worry: 0.6, open: 0.7 }, headTilt = -0.1, hipY = null, hatOff = false, cane = null, box = null;
  if (t < 7.0) { pose.lean = 0.18; pose.arms[1] = { to: [x - 32, GY - 120], bend: -1 }; cane = { hand: [x - 32, GY - 120], foot: [x - 42 + 6 * Math.sin(Math.PI * x / 116), GY] }; }
  else if (t < 7.12) { const k = ss(t, 7.0, 7.12); pose = poseMix(STAND, SLIP, k); hipY = lerp(standHip(S), standHip(S) - 18, k); face = { surprise: 1, smile: 0 }; hatOff = true; }
  else if (t < 7.32) { const k = ss(t, 7.12, 7.32); pose = poseMix(SLIP, SIT_GROUND, k); hipY = lerp(standHip(S) - 18, GY - 30, easeIn(k)); face = { surprise: 1, smile: 0 }; hatOff = true; }
  else if (t < 8.15) { pose = { ...SIT_GROUND, arms: SIT_GROUND.arms.map(a => [...a]) }; hipY = GY - 30; hatOff = t < 8.13; face = { smile: -0.6, worry: 1, open: 0.6 }; headTilt = t > 7.9 ? 0.3 : -0.2; pose.arms[0] = [0.9, 0.3]; }
  else if (t < 8.6) {
    const k = ss(t, 8.18, 8.55); pose = poseMix(SIT_GROUND, STAND, k); hipY = lerp(GY - 30, standHip(S), k);
    const hp = [1617, lerp(GY - 140, GY - 200, k) - 2]; pose.arms[0] = { to: hp, bend: -1 }; pose.arms[1] = { to: [hp[0] - 3, hp[1] + 3], bend: -1 };
    face = { smile: 0.4, surprise: 0.4 }; headTilt = 0.3;
  } else {
    face = { smile: 1, tears: ss(t, 8.65, 8.85) * (1 - ss(t, 9.6, 10)), happy: t > 8.7 && t < 9.0 ? 1 : 0 };
    if (t >= 8.75) dir = 1;
    if (t >= 9.95) {
      face = { smile: 0.6, surprise: ss(t, 9.95, 10.02) * (1 - ss(t, 10.15, 10.3)) };
      let bp = null;
      if (t < 10.05) { const k = ss(t, 9.97, 10.05); bp = [lerp(x + 30, 2136, k), lerp(GY - 150, GY - 196, k)]; }
      else if (t < 10.45) bp = [2136, GY - 196];
      else if (t < 10.75) { const k = ss(t, 10.45, 10.72); bp = [lerp(2136, 2166, k), lerp(GY - 196, GY - 272, k) - 25 * Math.sin(Math.PI * k)]; }
      if (bp) { pose.arms[0] = { to: [bp[0] - 28, bp[1] + 6], bend: -1 }; pose.arms[1] = { to: [bp[0] + 26, bp[1] + 6], bend: -1 }; if (t >= 10.05) box = bp; }
      if (t >= 10.75) { face = { smile: 1, happy: t < 11.2 ? 1 : 0 }; if (t > 11.0) pose.arms[1] = [2.55 + 0.3 * wave(t, 2.5), 0.4]; }
    }
  }
  return { name: 'oldman', x, dir, s: S, lit, col: COL.oldman, face, headTilt, hipY, ...pose, seed: 1.7, acc: { fedora: 1, hatOff, mustache: 1 }, cane, box };
}
function hatObj(t) { // flying / lying hat when not on a head and not in mother's hand
  if (t < 7.0 || t >= 7.72) return null;
  if (t < 7.45) { const k = (t - 7.0) / 0.45; return { x: lerp(1650, 1548, k), y: lerp(GY - 262, GY - 12, k) - 120 * Math.sin(Math.PI * k) * (1 - k * 0.3), a: k * 7 }; }
  return { x: 1548, y: GY - 12, a: 0.15 };
}

// ===== COURIER =====
function cX(t) { return kf(t, [[8.7, 2420], [9.9, 2200], [11.1, 2200], [12.3, 2650], [12.95, 2650], [13.3, 2770]]); }
const BOXC = ['#FFB86B', '#FFC98F', '#F6A65A', '#FFD3A1'];
function courier(t) {
  if (t < 8.7 || t > 15.2) return null;
  const S = 1; const x0 = cX(t); let x = x0, dir = t < 11.0 ? -1 : 1;
  const lit = ss(t, 10.75, 11.0);
  let pose = walkP('courier', x0, vel(cX, t), S, x), face = { smile: -0.1, worry: 0.5 }, headTilt = 0, hipY = null, boxes = [], star = null;
  const stackAt = (bx, by) => { const b = []; for (let i = 0; i < 4; i++) b.push([bx + (i % 2 ? 2 : -2), by - i * 42, (i % 2 ? 0.04 : -0.03)]); return b; };
  if (t < 12.3) {
    const bx = x + dir * 34, by = GY - 160;
    let st = stackAt(bx, by);
    if (t >= 9.9 && t < 10.75) st = st.slice(0, 3);
    if (t >= 9.9 && t < 10.05) { const k = ss(t, 9.9, 10.05); st.push([lerp(bx, 2136, k), lerp(by - 126, GY - 196, k) - 50 * Math.sin(Math.PI * k), -k * 1.4]); }
    boxes = st;
    pose.arms[0] = { to: [bx - 26, by + 4], bend: -1 }; pose.arms[1] = { to: [bx + 26, by + 4], bend: -1 };
    if (t >= 9.88 && t < 10.0) { pose.lean = -0.2; face = { surprise: 1, smile: 0 }; }
    if (t >= 10.0 && t < 10.75) { face = { smile: 0, surprise: 1 - ss(t, 10.4, 10.6), worry: 0.4 }; headTilt = 0.15; }
    if (t >= 10.75) { face = { smile: 1, tears: ss(t, 10.8, 11.0) * (1 - ss(t, 11.6, 12)), happy: t > 10.9 && t < 11.2 ? 1 : 0 }; }
  } else {
    face = { smile: 0.9 };
    const gb = stackAt(2684, GY - 23);
    if (t < 12.55) { const k = Math.sin(Math.PI * lin(t, 12.3, 12.6)) * 0; const kk = ss(t, 12.3, 12.5); pose = poseMix(P0(), CROUCH, kk); const by = lerp(GY - 160, GY - 23, kk); boxes = stackAt(x + 34, by); pose.arms[0] = { to: [x + 8, by + 4], bend: -1 }; pose.arms[1] = { to: [x + 60, by + 4], bend: -1 }; }
    else if (t < 12.7) { pose = poseMix(CROUCH, P0(), ss(t, 12.55, 12.7)); boxes = gb; }
    else {
      boxes = gb;
      if (t < 12.95) { const k = ss(t, 12.72, 12.92); const p = [lerp(2684, x + 26, k), lerp(GY - 165, GY - 175, k)]; pose.arms[1] = { to: p, bend: -1 }; star = p; face = { smile: 1, happy: 1 }; }
      else if (t < 13.4) { star = [x + 26, GY - 175]; pose.arms[1] = { to: star, bend: -1 }; }
      else if (t < 13.66) { const k = ss(t, 13.4, 13.6); star = [lerp(x + 26, 2810, k), lerp(GY - 175, GY - 158, k)]; pose.arms[1] = { to: star, bend: -1 }; }
      else face = { smile: 1, happy: t < 14.2 ? 1 : 0 };
    }
  }
  return { name: 'courier', x, dir, s: S, lit, col: COL.courier, face, headTilt, hipY, ...pose, seed: 2.9, acc: { ccap: 1 }, boxes, star, topStar: t < 12.72 };
}

// ===== KID =====
function kidX(t) { return kf(t, [[14.3, 2850], [15.35, 3290]]); }
function kid(t) {
  if (t < 10.5 || t > 19.5) return null;
  const S = 0.75; const x0 = kidX(t); let x = x0, dir = 1;
  const lit = ss(t, 13.7, 13.95);
  let pose = walkP('kid', x0, vel(kidX, t), S, x), face = { smile: -0.2, worry: 0.5 }, headTilt = 0.35, hipY = null, yOff = 0, star = null;
  if (t < 13.25) { pose.arms = [[0.3, 2.2], [0.4, 2.1]]; x += 1.5 * wave(t, 0.5); }
  else if (t < 14.3) {
    dir = -1; headTilt = 0.1;
    face = { smile: 0, surprise: ss(t, 13.25, 13.35) };
    if (t >= 13.4 && t < 13.66) pose.arms[1] = { to: [2812, GY - 156], bend: -1 };
    if (t >= 13.66) {
      face = { smile: 1, happy: 1, tears: ss(t, 13.75, 13.95) * (1 - ss(t, 14.3, 14.6)) };
      const hop = lin(t, 13.85, 14.25); yOff = -Math.abs(Math.sin(Math.PI * 2 * hop)) * 34;
      const p = t < 13.85 ? [lerp(2812, x, ss(t, 13.66, 13.85)), lerp(GY - 156, GY - 230, ss(t, 13.66, 13.85))] : [x, GY - 232 + yOff];
      pose.arms[1] = { to: p, bend: -1 }; pose.arms[0] = [2.6, 0.3]; star = p;
    }
  } else if (t < 15.9) {
    face = { smile: 1 }; headTilt = 0;
    let p = [x + 22, GY - 150];
    if (t >= 15.35) { headTilt = 0.15; const k = ss(t, 15.4, 15.6); p = [lerp(x + 22, 3336, k), lerp(GY - 150, GY - 152, k)]; }
    if (t < 15.76) { pose.arms[1] = { to: p, bend: -1 }; star = p; }
    else face = { smile: 1, happy: 1 };
  } else {
    const k = ss(t, 15.9, 16.2); pose = poseMix(P0(), SIT_BENCH, k); hipY = lerp(standHip(S), GY - 90, k);
    const swing = 0.25 * wave(t, 1.2) * k; pose.legs[0][1] += swing; pose.legs[1][1] -= swing;
    face = { smile: 0.9, happy: t > 17.4 && t < 17.9 ? 1 : 0 }; headTilt = 0.1;
    if (t > 18.6) headTilt = 0.15;
  }
  return { name: 'kid', x, dir, s: S, lit, col: COL.kid, face, headTilt, hipY, ...pose, yOff, seed: 0.3, acc: { pompom: COL.kid }, star };
}

// ===== OMA =====
function omaX(t) { return kf(t, [[17.45, 3370], [19.2, 3910], [21.9, 3910], [23.4, 3540]]); }
function oma(t) {
  if (t < 12 || t > 23.4) return null;
  const S = 0.92; const x0 = omaX(t); let x = x0, dir = -1;
  const lit = ss(t, 15.8, 16.05);
  let pose = { ...SIT_BENCH, arms: SIT_BENCH.arms.map(a => [...a]) }, face = { smile: -0.3, worry: 0.6, open: 0.6 }, headTilt = -0.3, hipY = GY - 92;
  let knit = null, held = null, star = null, pinned = t >= 15.97, scarfLen = 0;
  if (t < 17.3) {
    knit = { speed: t > 16.2 ? 5 : 1.2 };
    const kx = x - 26, ky = GY - 150;
    pose.arms[0] = { to: [kx - 6 + 3 * wave(t, knit.speed), ky], bend: -1 }; pose.arms[1] = { to: [kx + 14 - 3 * wave(t, knit.speed), ky + 2], bend: -1 };
    if (t > 15.2) { headTilt = 0.15; face = { smile: 0, surprise: ss(t, 15.2, 15.35) * (1 - ss(t, 15.6, 15.75)) }; }
    if (t >= 15.4 && t < 15.97) {
      knit = null;
      let p;
      if (t < 15.76) p = [lerp(kx + 10, 3338, ss(t, 15.45, 15.62)), lerp(ky, GY - 154, ss(t, 15.45, 15.62))];
      else { star = p = [lerp(3338, x - 12, ss(t, 15.78, 15.95)), lerp(GY - 154, GY - 200, ss(t, 15.78, 15.95))]; }
      pose.arms[1] = { to: p, bend: -1 }; pose.arms[0] = { to: [kx - 6, ky + 4], bend: -1 };
    }
    if (t >= 15.8) face = { smile: 1, tears: ss(t, 15.85, 16.05) * (1 - ss(t, 16.8, 17.2)), happy: t > 15.95 && t < 16.3 ? 1 : 0 };
    if (t >= 16.2) { headTilt = -0.1; scarfLen = 150 * ss(t, 16.2, 17.25); }
  } else if (t < 17.45) {
    const k = ss(t, 17.3, 17.45); pose = poseMix(SIT_BENCH, P0(), k); hipY = lerp(GY - 92, standHip(S), k); dir = 1; face = { smile: 1 }; headTilt = 0;
  } else {
    pose = walkP('oma', x0, vel(omaX, t), S, x); hipY = null; dir = t < 21.85 ? 1 : -1; face = { smile: 1 }; headTilt = 0;
  }
  // holding scarf
  if (t >= 17.3 && t < 19.75) {
    let p1, p2;
    const base1 = [x + 8, GY - 175], base2 = [x + 44, GY - 175];
    if (t < 19.3) { p1 = base1; p2 = base2; }
    else { const bn = neckOf(boy(t)) || [3990, GY - 194]; const k = ss(t, 19.3, 19.7); p1 = [lerp(base1[0], bn[0] - 22, k), lerp(base1[1], bn[1] + 4, k)]; p2 = [lerp(base2[0], bn[0] + 22, k), lerp(base2[1], bn[1] + 4, k)]; pose.lean = 0.3 * k; }
    pose.arms[0] = { to: p1, bend: -1 }; pose.arms[1] = { to: p2, bend: -1 }; held = [p1, p2];
  }
  if (t >= 19.75 && t < 20.1) { const bn = neckOf(boy(t)) || [3990, GY - 194]; pose.arms[0] = { to: [bn[0] - 18, bn[1] + 6], bend: -1 }; pose.arms[1] = { to: [bn[0] + 16, bn[1] + 9], bend: -1 }; pose.lean = 0.3; }
  if (t >= 20.1 && t < 20.4) pose.lean = 0.3 * (1 - ss(t, 20.1, 20.4));
  if (t >= 19.3 && t < 21.85) { face = { smile: 1, happy: t > 20.2 && t < 20.7 ? 1 : 0 }; headTilt = -0.1; }
  if (t >= 21.2 && t < 21.6) { const bh = solve(boy(t)).head; pose.arms[1] = { to: [bh[0] - 6, bh[1] - 30 + 6 * Math.sin(2 * Math.PI * 4 * lin(t, 21.2, 21.6))], bend: -1 }; pose.lean = 0.2; }
  if (t >= 21.85 && t < 22.6) pose.arms[0] = [2.6 + 0.3 * wave(t, 2.5), 0.4];
  return { name: 'oma', x, dir, s: S, lit, col: COL.oma, face, headTilt, hipY, ...pose, seed: 2.4, acc: { bun: 1, glasses: 1 }, knit, held, star, pinned, scarfLen };
}
