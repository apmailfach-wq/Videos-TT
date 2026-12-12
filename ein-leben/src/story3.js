// ---------- "Ein Leben. 24 Sekunden." ----------
Object.assign(COL, { hero: '#5CC8FF', wife: '#FF5C8A', kid: '#FFD23F', baby: '#5CC8FF' });
const vel = (fn, t) => (fn(t + 0.02) - fn(t - 0.02)) / 0.04;
const STEPLOG = []; const PREV = {};
function walkFor(name, x, v, s, run = 0, onScreen = true) {
  const stride = (116 + run * 70) * s;
  const ph = Math.PI * x / stride;
  const amp = clamp(Math.abs(v) / 110);
  if (GHOST) return walkPose(ph, amp, run);
  if (onScreen && amp > 0.35 && PREV[name] != null && Math.floor(PREV[name] / Math.PI) !== Math.floor(ph / Math.PI)) STEPLOG.push([CUR_T, name, run]);
  PREV[name] = ph;
  return walkPose(ph, amp, run);
}
function poseMix(a, b, k) {
  const m = (x, y) => Array.isArray(x) ? x.map((v, i) => m(v, y[i])) : lerp(x, y, k);
  return { legs: m(a.legs, b.legs), arms: m(a.arms, b.arms), lean: lerp(a.lean || 0, b.lean || 0, k) };
}
const SIT_BENCH = { legs: [[1.42, 1.42], [1.55, 1.52]], arms: [[0.5, 0.4], [0.6, 0.3]], lean: 0.1 };
const CROUCH = { legs: [[1.25, 2.1], [1.05, 1.9]], arms: [[0.8, 0.2], [0.9, 0.2]], lean: 0.6 };
const BABY_SIT = { legs: [[1.5, 0.1], [1.4, 0.15]], arms: [[0.6, 0.5], [0.7, 0.4]], lean: -0.05 };
const standHip = s => GY - 146 * s;
function onScr(x) { const X = sx(x); return X > -60 && X < W + 60; }
const P0 = () => ({ legs: STAND.legs.map(a => [...a]), arms: STAND.arms.map(a => [...a]), lean: 0 });
function walkP(name, x, v, S, run = 0) { if (Math.abs(v) < 5) return P0(); const w = walkFor(name, x, v, S, run, onScr(x)); return { legs: w.legs, arms: w.arms.map(a => [...a]), lean: w.lean, bob: w.bob }; }

// ===== camera (zooms in on the baby around the loop point) =====
const CAMKEYS = [[0, 150], [3, 270], [5.6, 560], [6.2, 640], [8.6, 1040], [9.6, 1150], [10.9, 1170], [12, 1330], [15, 1720], [16.6, 1950], [18, 2110], [20.3, 2345], [21.3, 2360], [22.3, 2440], [23, 2560]];
function buildCam() { camSpline = makeSpline(CAMKEYS, T, LOOP); }
function zoomW(t) { return t > 12 ? ss(t, 21.6, 22.6) : 1 - ss(t, 2.4, 3.4); }
function camera(t) { CAM.x = camSpline(t); CAM.z = 1.42 + 0.3 * zoomW(t); CAM.y = GY - 284 / CAM.z; }

// ===== BABY (exists at the loop point: t<3 at O=0, t>=19 at O=LOOP) =====
function babyXl(s) { return kl(s, [[-1.6, -60], [0, 0], [3, 110]]); }
function babyFig(t) {
  let O, s;
  if (t < 3) { O = 0; s = t; } else if (t >= 19) { O = LOOP; s = t - 24; } else return null;
  const S = 0.42, xl = babyXl(s); let x = O + xl, dir = 1;
  const lit = O === LOOP ? ss(s, -1.72, -1.5) : 1;
  let pose, hipY, face = { smile: 0.4 }, headTilt = 0, hand = null;
  if (s < -1.75) {
    dir = -1; pose = { ...BABY_SIT, arms: BABY_SIT.arms.map(a => [...a]) }; hipY = GY - 8;
    pose.arms[0] = [0.9 + 0.35 * wave(t, 1.5), 0.4]; pose.arms[1] = [1.1 - 0.35 * wave(t, 1.5, 1), 0.3];
    face = { smile: 0.2 }; headTilt = 0.2;
    if (s > -2.6) { face = { smile: 0.3, surprise: ss(s, -3.3, -3.1) }; headTilt = 0.45; }
    if (s > -2.05) { pose.arms[1] = { to: [x - 16, GY - 70], bend: -1 }; hand = [x - 16, GY - 70]; }
  } else {
    const ph = Math.PI * xl / 22;
    const crawl = { legs: [[0.25 * Math.sin(ph), Math.PI / 2], [-0.25 * Math.sin(ph), Math.PI / 2]], arms: [[0, 0], [0, 0]], lean: 1.3 };
    const kk = ss(s, -1.75, -1.55);
    pose = s < -1.55 ? poseMix(BABY_SIT, crawl, kk) : crawl;
    hipY = lerp(GY - 8, GY - L.th * S - 2, kk);
    headTilt = -1.4 * kk;
    const hx = x + 36, sh = GY - 41;
    const h1 = [hx + 8 * Math.sin(ph), GY - 2 - 5 * Math.max(0, Math.cos(ph))], h0 = [hx - 8 * Math.sin(ph), GY - 2 - 5 * Math.max(0, -Math.cos(ph))];
    if (s >= -1.55) { pose.arms = [{ to: h0, bend: 1 }, { to: h1, bend: 1 }]; hand = h1; }
    else { pose.arms[1] = { to: [x - 16, GY - 70], bend: -1 }; hand = [x - 16, GY - 70]; dir = -1; }
    if (s >= -1.6) dir = 1;
    face = { smile: 1, happy: s > -1.7 && s < -1.2 ? 1 : 0 };
    if (Math.abs(vel(tt => babyXl(tt >= 19 ? tt - 24 : tt), t)) > 5 && !GHOST) {
      const pp = PREV.baby; if (pp != null && Math.floor(pp / Math.PI) !== Math.floor(ph / Math.PI) && onScr(x)) STEPLOG.push([CUR_T, 'baby', 0]); PREV.baby = ph;
    }
  }
  return { name: 'baby', x, dir, s: S, hs: 1.5, lit, col: COL.baby, face, headTilt, hipY, ...pose, seed: 0.4, hand, acc: {} };
}

// ===== HERO =====
function heroX(t) { return kl(t, [[3, 110], [5.55, 500], [6.1, 515], [9.6, 1110], [9.8, 1095], [11.0, 1095], [12, 1260], [15, 1660], [18, 2040], [20.3, 2310], [21.65, 2310], [21.95, 2395], [22.9, 2395], [24, 2215]]); }
function heroS(t) { return kl(t, [[3, 0.6], [5.8, 0.66], [6.2, 0.86], [8.8, 0.9], [9.2, 1], [17.8, 1], [18.2, 0.95]]); }
function heroHs(t) { return kl(t, [[3, 1.32], [5.8, 1.26], [6.2, 1.1], [8.8, 1.06], [9.2, 1]]); }
function heroLit(t) {
  if (t < 5.6) return 1; if (t < 10.5) return lerp(1, 0.38, ss(t, 5.6, 6.1));
  if (t < 16.6) return lerp(0.38, 1, ss(t, 10.5, 10.75));
  if (t < 21.2) return 1 - ss(t, 16.6, 18.3);
  return ss(t, 21.2, 21.45);
}
function hero(t) {
  if (t < 3 || t >= 24) return null;
  const S = heroS(t), hs = heroHs(t); const x0 = heroX(t); let x = x0, dir = t >= 22.85 ? -1 : 1;
  const v = vel(heroX, t);
  let pose = walkP('hero', x0, v, S), face = { smile: 0.6 }, headTilt = 0, hipY = null, yOff = 0;
  let acc, phone = null, book = null, holdW = false, cane = null;
  if (t < 6) acc = { hairNeat: 1, backpack: 1 }; else if (t < 9) acc = { hairNeat: 1, headphones: 1 }; else if (t < 15) acc = { hairNeat: 1 }; else if (t < 18) acc = { hairNeat: 1, hairCol: '#4E4A66', hairCol2: '#9A96B0', glasses: 1 }; else acc = { whitehair: 1, mustache: 1, glasses: 1 };
  if (t < 5.55) { face = { smile: 1, happy: wave(t, 0.5) > 0.6 ? 1 : 0 }; yOff = -Math.abs(Math.sin(Math.PI * x0 / (116 * S))) * 12; }
  else if (t < 6.1) {
    face = { smile: lerp(0.3, -0.6, ss(t, 5.75, 5.95)), surprise: ss(t, 5.6, 5.68) * (1 - ss(t, 5.85, 5.95)), worry: ss(t, 5.75, 5.95), tears: ss(t, 5.85, 6.05) };
    headTilt = 0.5; if (t < 5.95) { pose.arms[1] = { to: [x + 20, GY - 150 - 40 * Math.sin(Math.PI * lin(t, 5.6, 5.95))], bend: -1 }; yOff = -Math.sin(Math.PI * lin(t, 5.65, 5.9)) * 22; }
  } else if (t < 9.62) {
    face = { smile: 0, open: 0.8, phone: 1 }; headTilt = -0.35; pose.lean += 0.08;
    const J = solve({ x, dir, s: S, hs, ...pose }); phone = [J.head[0] + 26 * S, J.head[1] + 34 * S];
    pose.arms[1] = { to: phone, bend: -1 };
  } else if (t < 11.0) {
    face = { smile: 0, surprise: ss(t, 9.62, 9.7) * (1 - ss(t, 9.85, 9.95)) };
    if (t >= 9.9 && t < 10.25) { const k = Math.sin(Math.PI * lin(t, 9.88, 10.28)); pose = poseMix(P0(), CROUCH, k); const p = [lerp(x + 40, 1142, k), lerp(GY - 150, GY - 10, k)]; pose.arms[1] = { to: p, bend: -1 }; if (t > 10.05) book = p; }
    if (t >= 10.25 && t < 10.47) { const k = ss(t, 10.25, 10.45); book = [lerp(x + 40, 1146, k), lerp(GY - 140, GY - 165, k)]; pose.arms[1] = { to: book, bend: -1 }; face = { smile: 0.4 }; }
    if (t >= 10.47) { face = { smile: 1, happy: t > 10.55 && t < 10.9 ? 1 : 0 }; headTilt = 0.1; }
  } else if (t < 20.3) {
    face = { smile: 1 }; holdW = true;
    if (t >= 16.5) face = { smile: lerp(1, 0.1, ss(t, 16.7, 17.3)), worry: ss(t, 16.8, 17.4) * 0.6 };
    if (t >= 18) { face = { smile: 0.1, open: 0.7, worry: 0.3 }; pose.lean += 0.18; }
  } else {
    // sitting on the bench, then the balloon comes back
    if (t < 20.6) { const k = ss(t, 20.3, 20.6); pose = poseMix(pose, SIT_BENCH, k); hipY = lerp(standHip(S), GY - 92, k); }
    else if (t < 21.45) { pose = { ...SIT_BENCH, arms: SIT_BENCH.arms.map(a => [...a]) }; hipY = GY - 92; }
    else if (t < 21.65) { const k = ss(t, 21.45, 21.65); pose = poseMix(SIT_BENCH, P0(), k); hipY = lerp(GY - 92, standHip(S), k); }
    face = { smile: 0, open: 0.7, worry: 0.2 }; headTilt = -0.2;
    if (t >= 20.6) { headTilt = 0.55 * (1 - ss(t, 21.1, 21.3)); face = { smile: 0.2, surprise: ss(t, 20.65, 20.8) }; }
    if (t >= 21.2) face = { smile: 1, tears: ss(t, 21.25, 21.45) * (1 - ss(t, 22.6, 23)), happy: t > 21.3 && t < 21.6 ? 1 : 0 };
    if (t >= 21.95 && t < 22.45) { const k = Math.sin(Math.PI * lin(t, 21.95, 22.5)); pose = poseMix(P0(), CROUCH, k * 0.8); }
    if (t >= 22.45 && t < 22.85) { pose.arms[1] = [2.6 + 0.3 * wave(t, 2.5), 0.4]; face = { smile: 1, happy: 1 }; }
    if (t >= 22.85) { face = { smile: 0.9 }; headTilt = 0; pose.lean += 0.15; }
  }
  if (t < 5.6) pose.arms[1] = { to: [x + 20, GY - 112 + yOff], bend: -1 };
  if (t >= 12 && t < 15) pose.arms[0] = { to: [x + 12, GY - 262], bend: -1 };
  if (t >= 22.9) holdW = true;
  if (t >= 20.9 && t < 21.45) pose.arms[1] = { to: [x + 20, GY - 262 + 30 * ss(t, 21.2, 21.45)], bend: -1 };
  if (t >= 21.45 && t < 21.95) pose.arms[1] = { to: [x + 26, GY - 180], bend: -1 };
  if (t >= 21.95 && t < 22.32) { const b = babyFig(t); const h = b && b.hand ? b.hand : [x + 50, GY - 70]; const k = ss(t, 21.95, 22.12); pose.arms[1] = { to: [lerp(x + 26, h[0] - 4, k), lerp(GY - 180, h[1] - 2, k)], bend: -1 }; }
  if ((t >= 18 && t < 20.4) || t >= 22.9) { cane = true; pose.arms[0] = { to: [x + 10, GY - 112], bend: -1 }; }

  return { name: 'hero', x, dir, s: S, hs, lit: heroLit(t), col: COL.hero, face, headTilt, hipY, ...pose, yOff, seed: 1.1, acc, phone, book, holdW, cane };
}
// ===== WIFE =====
function wifeX(t) { return kl(t, [[8.6, 1650], [9.65, 1180], [9.8, 1195], [10.9, 1195], [11.0, 1160], [12, 1325], [15, 1725], [18, 2105], [20.3, 2375], [21.6, 2375], [21.9, 2335], [22.9, 2335], [24, 2150]]); }
function wifeLit(t) { if (t < 10.5) return 0.35; if (t < 16.6) return lerp(0.35, 1, ss(t, 10.5, 10.75)); if (t < 21.25) return 1 - ss(t, 16.6, 18.3); return ss(t, 21.25, 21.5); }
function wife(t) {
  if (t < 8.6 || t >= 24) return null;
  const S = kl(t, [[9, 0.92], [17.8, 0.92], [18.2, 0.88]]); const x0 = wifeX(t); let x = x0;
  let dir = (t < 10.95 || t >= 22.85) ? -1 : 1;
  if (t >= 21.6 && t < 21.9) dir = -1;
  const v = vel(wifeX, t);
  let pose = walkP('wife', x0, v, S), face = { smile: 0.2 }, headTilt = 0, hipY = null, book = null, cane = null;
  const acc = t < 15 ? { ponytail: 1 } : t < 18 ? { ponytail: 1, glasses: 1 } : { bun: 1, glasses: 1 };
  if (t < 9.72) { book = [x - 18, GY - 140]; pose.arms[1] = { to: book, bend: -1 }; face = { smile: 0.1, open: 0.85 }; headTilt = -0.2; }
  else if (t < 10.47) {
    face = { smile: -0.1, surprise: ss(t, 9.65, 9.72) * (1 - ss(t, 9.95, 10.1)) };
    if (t < 9.86) { const k = ss(t, 9.72, 9.86); book = [lerp(x - 18, 1142, k), lerp(GY - 140, GY - 10, easeIn(k))]; }
    if (t >= 10.25) { pose.arms[1] = { to: [1146, GY - 165], bend: -1 }; face = { smile: 0.5, surprise: 0.3 }; }
  } else if (t < 11.0) { const p = [lerp(1146, x - 20, ss(t, 10.47, 10.7)), lerp(GY - 165, GY - 150, ss(t, 10.47, 10.7))]; if (t < 10.95) { pose.arms[1] = { to: p, bend: -1 }; book = p; } face = { smile: 1, happy: t > 10.55 && t < 10.9 ? 1 : 0 }; headTilt = 0.1; }
  else if (t < 20.3) {
    face = { smile: 1 }; if (t >= 16.5) face = { smile: lerp(1, 0.1, ss(t, 16.7, 17.3)), worry: ss(t, 16.8, 17.4) * 0.6 };
    if (t >= 18) { face = { smile: 0.2, open: 0.75 }; pose.lean += 0.12; }
  } else {
    if (t < 20.6) { const k = ss(t, 20.3, 20.6); pose = poseMix(pose, SIT_BENCH, k); hipY = lerp(standHip(S), GY - 90, k); }
    else if (t < 21.6) { pose = { ...SIT_BENCH, arms: SIT_BENCH.arms.map(a => [...a]) }; hipY = GY - 90; }
    else if (t < 21.8) { const k = ss(t, 21.6, 21.8); pose = poseMix(SIT_BENCH, P0(), k); hipY = lerp(GY - 90, standHip(S), k); }
    face = { smile: 0.1, open: 0.75 }; headTilt = -0.15;
    if (t >= 20.65) { headTilt = 0.5 * (1 - ss(t, 21.1, 21.3)); face = { smile: 0.3, surprise: ss(t, 20.7, 20.85) }; }
    if (t >= 21.25) face = { smile: 1, happy: t > 21.35 && t < 21.7 ? 1 : 0, tears: ss(t, 21.3, 21.5) * (1 - ss(t, 22.6, 23)) };
    if (t >= 22.45 && t < 22.85) pose.arms[0] = [2.6 + 0.3 * wave(t, 2.5, 1), 0.4];
  }
  return { name: 'wife', x, dir, s: S, lit: wifeLit(t), col: COL.wife, face, headTilt, hipY, ...pose, seed: 2.3, acc, book };
}
// ===== KID =====
function kidX(t) { const hx = heroX(t); if (t < 16.75) return hx - 72; return lerp(heroX(16.75) - 72, 2580, easeIn(lin(t, 16.75, 17.8))); }
function kid(t, heroJ) {
  if (t < 12 || t > 17.8) return null;
  if (t < 15) {
    if (!heroJ) return null;
    const S = 0.48; const top = heroJ.head[1] - L.hr * heroJ.hsS - 6;
    const k = { legs: [[1.0, 1.25], [1.15, 1.35]], arms: [[2.8 + 0.25 * wave(t, 2), 0.2], [2.5 - 0.25 * wave(t, 2, 1), 0.3]], lean: 0.05 };
    return { name: 'kid', x: heroJ.head[0] - 4, dir: 1, s: S, hs: 1.35, lit: 1, col: COL.kid, face: { smile: 1, happy: wave(t, 0.5) > 0.3 ? 1 : 0 }, headTilt: 0.1, hipY: top, ...k, seed: 0.9, acc: { ponytail: 1 }, noShadow: true };
  }
  const S = 0.74; const x0 = kidX(t); const v = vel(kidX, t);
  let pose = walkP('kid', x0, v, S, t > 16.75 ? 1 : 0), dir = 1, face = { smile: 1 }, headTilt = 0;
  if (t >= 16.45 && t < 16.75) { dir = -1; pose.arms[1] = [2.6 + 0.3 * wave(t, 3), 0.4]; face = { smile: 1, happy: 1 }; }
  if (t >= 16.75) pose.arms[1] = [2.4 + 0.3 * wave(t, 3), 0.3];
  return { name: 'kid', x: x0, dir, s: S, hs: 1.12, lit: 1, col: COL.kid, face, headTilt, ...pose, seed: 0.9, acc: { ponytail: 1, backpack: 1 } };
}
// ===== BALLOON =====
function balloonState(t, J) { // J: map of solved joints by name
  const off = (h, sc = 1) => [h[0] + 14 * sc + 6 * wave(t, 0.5), h[1] - 150 * sc + 5 * wave(t, 0.75, 1)];
  if (t < 3 || t >= 22.3) { const b = J.baby && J.babyHand; if (!b) return null; return { hand: b, pos: off(b, 0.8) }; }
  if (t < 5.6) { const h = J.hero && J.hero.arms[1].h; if (!h) return null; return { hand: h, pos: off(h) }; }
  if (t < 7.8) {
    const k = (t - 5.6) / 2.2; const p0 = [heroX(5.6) + 30, GY - 300];
    const pos = [p0[0] + 160 * k + 20 * Math.sin(k * 9), p0[1] - 1200 * Math.pow(k, 1.25)];
    return { hand: [pos[0] - 10 + 15 * Math.sin(k * 12), pos[1] + 170], pos };
  }
  if (t < 20.6) return null;
  const h = J.hero && J.hero.arms[1].h;
  if (t < 21.2) {
    const k = ss(t, 20.6, 21.2); const target = h ? off(h) : [2330, GY - 380];
    const pos = [lerp(2380, target[0], k) + 25 * Math.sin(t * 5) * (1 - k), lerp(GY - 1250, target[1], k)];
    return { hand: k > 0.85 && h ? h : [pos[0] + 8, pos[1] + 170], pos };
  }
  if (t < 22.1) return h ? { hand: h, pos: off(h) } : null;
  const b = J.babyHand; if (!h || !b) return null;
  const k = ss(t, 22.1, 22.3); const hand = [lerp(h[0], b[0], k), lerp(h[1], b[1], k)];
  return { hand, pos: off(hand, lerp(1, 0.8, k)) };
}
