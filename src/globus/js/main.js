import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { baueGlobus } from './globus.js';
import { baueStube, omaHand } from './stube.js';
import * as niederlande from './szene_niederlande.js';

const SZENEN = { niederlande };
const W = 1080, H = 1920;
// ---------- fester Zeitplan (für jede Folge gleich) ----------
const ANFANG = 3, ENDE = 5, TACK = 1.3, STURZ = 2.0, SCHUBS = 3.2, ANLAUF = 0.25;
// Drehung: Start- und Endtempo sind gleich, zusammen genau eine Umdrehung -> nahtlose Schleife
const VORLAUF = (110 * Math.PI) / 180, OMEGA = VORLAUF / TACK, REST = ENDE - SCHUBS;
const SCHWUNG = (2 * Math.PI - VORLAUF - OMEGA * (REST - ANLAUF / 2)) / (ANLAUF / 2 + (REST - ANLAUF) / 4);

const kl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const glatt = (x) => { x = kl(x); return x * x * (3 - 2 * x); };
const glatt5 = (x) => { x = kl(x); return x * x * x * (x * (x * 6 - 15) + 10); };
const plopp = (x) => { x = kl(x); return x <= 0 ? 0 : 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2; };
const V = (...a) => new THREE.Vector3(...a);

let F, G, S, hand, mitte, bilder, renderer, stube, cam, env, ctx, klein, D, M;

window.bereit = async (folge, basis) => {
  F = folge; M = F.mitte.dauer; D = ANFANG + M + ENDE;
  for (const [n, d] of [['Unbounded', 'Unbounded_900Black'], ['UnboundedB', 'Unbounded_700Bold']]) { const f = new FontFace(n, `url(/fonts/${d}.ttf)`); await f.load(); document.fonts.add(f); }
  const c = document.getElementById('aus'); c.width = W; c.height = H; ctx = c.getContext('2d', { willReadFrequently: true });
  klein = document.createElement('canvas'); klein.width = W / 4; klein.height = H / 4;
  renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(W, H, false); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
  cam = new THREE.PerspectiveCamera(35, W / H, 0.1, 100);
  env = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
  stube = new THREE.Scene(); stube.background = new THREE.Color('#140c07'); stube.environment = env; stube.environmentIntensity = 0.45;
  G = await baueGlobus(F, basis); S = baueStube(); hand = omaHand(); stube.add(G.ganz, S.s, hand);
  if (F.mitte.szene) mitte = SZENEN[F.mitte.szene].baueSzene();
  else bilder = await Promise.all(F.mitte.fotos.map(async (p) => { const i = new Image(); i.src = '/' + p; await i.decode(); return i; }));
  return D;
};

// ---------- Bewegung ----------
const NAHKAM = { P: V(0, 0.75, 6.9), Z: V(0, 0.28, 0) };
const WEIT = { P: V(0, 1.15, 15.8), Z: V(0, 0.62, 0) };

function theta(t) {
  if (t < TACK) return G.thetaStop - OMEGA * (TACK - t);
  const e = t - (D - ENDE + SCHUBS);
  if (e <= 0) { const s = t - TACK; return G.thetaStop - 0.035 * Math.exp(-s * 9) * Math.sin(s * 38); }
  // sanfter Anlauf (Integral von smoothstep), danach konstant
  const a = Math.min(e, ANLAUF) / ANLAUF, w = ANLAUF * (a ** 3 - a ** 4 / 2) + Math.max(0, e - ANLAUF);
  const r = REST - ANLAUF, u = kl((e - ANLAUF) / r);
  return G.thetaStop + OMEGA * w + SCHWUNG * (ANLAUF * (a ** 3 - a ** 4 / 2) + (r / 4) * (1 - (1 - u) ** 4));
}
/** s=0: normale Kamera, s=1: mitten im Land */
function sturzKamera(von, s) {
  G.dreh.rotation.y = G.thetaStop; const f = G.fokusWelt(), n = f.clone().normalize();
  const d0 = von.P.clone().sub(f), l0 = d0.length(), ziel = 0.045;
  const dir = d0.normalize().lerp(n, glatt(s)).normalize();
  const l = l0 * Math.pow(ziel / l0, s);
  cam.position.copy(f).addScaledVector(dir, l);
  cam.up.set(0, 1, 0); cam.lookAt(von.Z.clone().lerp(f, glatt(kl(s * 2.2))));
  cam.near = Math.max(0.004, l * 0.2); cam.far = l + 30; cam.fov = 35; cam.updateProjectionMatrix();
}
function kamera(a, b, k) {
  cam.position.lerpVectors(a.P, b.P, k); cam.up.set(0, 1, 0); cam.lookAt(a.Z.clone().lerp(b.Z, k));
  cam.near = 0.3; cam.far = 60; cam.fov = 35; cam.updateProjectionMatrix();
}

function stubeBild(t) {
  const e = t - (D - ENDE);
  let zoom = 0;
  const pop = F.vergroesserung || 1;
  if (t < ANFANG) {
    const p = t - TACK;
    if (t < STURZ) { // nach dem Tack rückt die Kamera leicht heran
      kamera(NAHKAM, NAHKAM, 0);
      const k = Math.exp(-Math.max(0, p) * 11) * (p > 0 ? 1 : 0); cam.position.x += 0.035 * k * Math.sin(p * 60); cam.position.y += 0.03 * k * Math.sin(p * 47);
    } else { const s = kl((t - STURZ) / (ANFANG - STURZ)); sturzKamera(NAHKAM, s ** 1.9); zoom = s ** 1.5 * 0.16; }
    G.rot(p > 0 ? kl(p / 0.06) : 0, 1 + (pop - 1) * plopp(p / 0.32), Math.max(0, p), p > 0 ? kl(p / 0.08) * (1 - glatt((t - STURZ) / 0.6)) : 0);
  } else {
    const an = 1.15;
    if (e < an) { const s = 1 - e / an; sturzKamera(WEIT, s ** 1.7); zoom = -(s ** 1.5) * 0.16; }
    else kamera(WEIT, NAHKAM, glatt5((e - 3.75) / 1.2));
    const weg = 1 - glatt((e - SCHUBS + 0.12) / 0.2);
    G.rot(weg, 1 + (pop - 1) * weg, 0, 0.55 * glatt((e - 0.7) / 0.4) * weg);
  }
  G.dreh.rotation.y = theta(t);
  // Omas Finger
  hand.visible = t > 0.8 && t < ANFANG;
  if (hand.visible) {
    const th = G.dreh.rotation.y; G.dreh.rotation.y = G.thetaStop; const f = G.fokusWelt(); G.dreh.rotation.y = th;
    const z = f.clone().add(V(-0.3, -0.3, 0.1)).normalize();
    const k = kl((t - 0.85) / (TACK - 0.85)), rein = k * k * (1.6 - 0.6 * k), raus = glatt((t - STURZ - 0.05) / 0.4);
    const richtung = V(0.8, 0.32, -0.62).normalize();
    const ab = (1 - rein) * 3.2 + raus * 2.6;
    hand.position.copy(z).multiplyScalar(1.012).addScaledVector(richtung, -ab); hand.position.y -= (1 - rein) * 0.4;
    const x = richtung, y = V(-0.1, 1, 0.25), zz = x.clone().cross(y).normalize(), yy = zz.clone().cross(x);
    hand.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, yy, zz));
  }
  // Oma nickt, Opa schüttelt den Kopf und gibt den Schubs
  const da = glatt((e - 1.35) / 0.3) * (1 - glatt((e - 2.7) / 0.35));
  const q = e - SCHUBS, ruhe = S.RUHE, kontakt = V(0.5, -0.12, 1.0), ende = V(1.35, -0.05, 0.75);
  let hp = ruhe.clone(), hd = V(-0.5, -0.1, 0.6);
  if (q > -0.55 && q < 1.1) {
    if (q < 0) { const k = glatt((q + 0.55) / 0.45); hp.lerp(kontakt, k); hp.z += 0.35 * Math.sin(k * Math.PI); hd.lerp(V(-0.9, 0.25, 0.1), k); }
    else if (q < 0.22) { const k = glatt(q / 0.22); hp = kontakt.clone().lerp(ende, k); hp.z += 0.12 * Math.sin(k * Math.PI); hd.set(-0.9, 0.25, 0.1).lerp(V(-0.5, 0.5, 0.4), k); }
    else { const k = glatt((q - 0.22) / 0.6); hp = ende.clone().lerp(ruhe, k); hd.set(-0.5, 0.5, 0.4).lerp(V(-0.5, -0.1, 0.6), k); }
  }
  const bl = Math.max(0, 1 - Math.abs(e - 2.45) / 0.09);
  S.pose({ t, nick: 0.14 * da * Math.sin((e - 1.35) * 11), schuettel: 0.32 * da * Math.sin((e - 1.35) * 9), hand: { pos: hp, dir: hd }, blick: glatt((q + 0.5) / 0.3) * (1 - glatt((q - 0.6) / 0.4)), blinzel: bl });
  renderer.render(stube, cam);
  return zoom;
}

// ---------- 2D: Fotos, Schrift, Farbe ----------
function fotoBild(m) {
  const n = bilder.length, d = M / n, zeig = (i, a) => {
    const b = bilder[i], q = kl((m - i * d) / d), s = Math.max(W / b.width, H / b.height) * (1.05 + 0.13 * (i % 2 ? 1 - q : q));
    ctx.globalAlpha = a; ctx.drawImage(b, W / 2 - (b.width * s) / 2, H / 2 - (b.height * s) / 2, b.width * s, b.height * s); ctx.globalAlpha = 1;
  };
  const i = Math.min(n - 1, Math.floor(m / d)); zeig(i, 1);
  const u = m - i * d; if (i > 0 && u < 0.2) { zeig(i - 1, 1); zeig(i, u / 0.2); }
}
function zeile(txt, x, y, px, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.scale(o.s ?? 1, o.s ?? 1); ctx.globalAlpha = kl(o.a ?? 1);
  ctx.font = `${px}px Unbounded`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.shadowColor = 'rgba(0,0,0,.65)'; ctx.shadowBlur = px * 0.25; ctx.shadowOffsetY = px * 0.06;
  ctx.strokeStyle = 'rgba(18,9,4,.92)'; ctx.lineWidth = px * 0.17; ctx.strokeText(txt, 0, 0);
  ctx.shadowColor = 'transparent'; ctx.fillStyle = '#fff'; ctx.fillText(txt, 0, 0); ctx.restore();
}
const passe = (zeilen, max, breite) => { ctx.font = '100px Unbounded'; return Math.min(max, (breite / Math.max(...zeilen.map((z) => ctx.measureText(z).width))) * 100); };
function schlagzeile(a, dy = 0) {
  if (a <= 0) return; const px = passe(F.schlagzeile, 134, 840), lh = px * 1.42, y0 = 300 + dy;
  ctx.save(); ctx.globalAlpha = kl(a); ctx.translate(W / 2, y0 + (lh * (F.schlagzeile.length - 1)) / 2); ctx.rotate(-0.035);
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.font = `${px}px Unbounded`;
  F.schlagzeile.forEach((z, i) => {
    const y = (i - (F.schlagzeile.length - 1) / 2) * lh, b = ctx.measureText(z).width + px * 0.62;
    ctx.shadowColor = 'rgba(0,0,0,.55)'; ctx.shadowBlur = 34; ctx.shadowOffsetY = 12; ctx.fillStyle = '#d9101c';
    ctx.beginPath(); ctx.roundRect(-b / 2, y - lh / 2 + 3, b, lh - 6, 16); ctx.fill(); ctx.shadowColor = 'transparent';
    ctx.fillStyle = '#fff'; ctx.fillText(z, 0, y + px * 0.04);
  });
  ctx.restore();
}

function einzelbild(t) {
  const m = t - ANFANG, e = m - M;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.filter = 'none';
  let zoom = 0;
  if (m >= 0 && e < 0) {
    if (mitte) { mitte.aktualisiere(m, cam, M); renderer.render(mitte.scene, cam); ctx.drawImage(renderer.domElement, 0, 0); zoom = 0.13 * Math.max(0, 1 - m / 0.5) - 0.13 * kl((m - M + 0.4) / 0.4); }
    else fotoBild(m);
  } else {
    // Bewegungsunschärfe, solange der Globus schnell dreht
    const dreht = t < TACK || e > SCHUBS, n = dreht ? 5 : 1;
    for (let i = 0; i < n; i++) { zoom = stubeBild(t + ((i / n) * 0.55) / 30 - (t < TACK && t + 0.02 > TACK ? 0.02 : 0)); ctx.globalAlpha = 1 / (i + 1); ctx.drawImage(renderer.domElement, 0, 0); }
    ctx.globalAlpha = 1;
  }
  if (Math.abs(zoom) > 0.004) { // Tempo-Unschärfe beim Sturzflug
    klein.width = W / 2; klein.height = H / 2; klein.getContext('2d').drawImage(ctx.canvas, 0, 0, W / 2, H / 2);
    for (let i = 1; i <= 7; i++) { const s = 1 + (Math.abs(zoom) * i) / 7; ctx.globalAlpha = 1 / (i + 1.6); ctx.drawImage(klein, (W - W * s) / 2, (H - H * s) / 2, W * s, H * s); }
    ctx.globalAlpha = 1;
  }
  // weiches Leuchten
  klein.width = W / 4; klein.height = H / 4; const kg = klein.getContext('2d'); kg.filter = 'brightness(.95) contrast(1.9) blur(9px)'; kg.drawImage(ctx.canvas, 0, 0, W / 4, H / 4); kg.filter = 'none';
  ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = m >= 0 && e < 0 ? 0.42 : 0.2; ctx.drawImage(klein, 0, 0, W, H); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  // roter Übergang Land <-> Szene
  const rotA = Math.max(m < 0 ? glatt((m + 0.16) / 0.14) : 1 - m / 0.3, e < 0 ? glatt((e + 0.16) / 0.14) : 1 - e / 0.22);
  if (rotA > 0) { ctx.fillStyle = `rgba(226,18,28,${kl(rotA)})`; ctx.fillRect(0, 0, W, H); }
  const vg = ctx.createRadialGradient(W / 2, H * 0.48, H * 0.28, W / 2, H * 0.48, H * 0.66); vg.addColorStop(0, 'rgba(10,4,0,0)'); vg.addColorStop(1, 'rgba(10,4,0,.6)'); ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);

  // Schrift
  if (m < 0) schlagzeile(1 - glatt((m + 0.5) / 0.12));
  for (const x of F.mitte.texte) if (m >= x.von && m < x.bis) {
    const px = passe(x.zeilen, 112, 900), s = plopp((m - x.von) / 0.22);
    x.zeilen.forEach((z, i) => zeile(z, W / 2, 370 + (i - (x.zeilen.length - 1) / 2) * px * 1.28 * s, px, { s, a: Math.min((m - x.von) / 0.08, (x.bis - m) / 0.12) }));
  }
  if (e > 1) {
    const aus = 1 - glatt((e - 3.7) / 0.25), px = passe(F.frage, 104, 900), s = plopp((e - 1.1) / 0.25);
    F.frage.forEach((z, i) => zeile(z, W / 2, 330 + (i - (F.frage.length - 1) / 2) * px * 1.28, px, { s, a: aus }));
    const pj = 1 + 0.06 * Math.sin((e - 1.6) * 9);
    zeile('JA', 212, 668, 128, { s: plopp((e - 1.45) / 0.22) * pj, a: aus }); zeile('NEIN', 836, 668, 128, { s: plopp((e - 1.7) / 0.22) * (2 - pj), a: aus });
    schlagzeile(glatt((e - 4.15) / 0.12), -420 * (1 - plopp((e - 4.15) / 0.4)));
  }
}
window.bild = (t, typ = 'image/jpeg') => { einzelbild(t); return ctx.canvas.toDataURL(typ, 0.95).split(',')[1]; };
