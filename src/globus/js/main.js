import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { baueGlobus } from './globus.js';
import { baueStube, omaHand } from './stube.js';
import * as niederlande from './szene_niederlande.js';
import { kuba, finnland, deutschland } from './szenen_news.js';
import { zeitplan, TACK1 as TACK, STURZ, LANDUNG, SPRUNG } from './zeitplan.js';

const SZENEN = { niederlande, kuba, finnland, deutschland };
const W = 1080, H = 1920;
const ANLAUF = 0.25, REST = 1.8, DREH = 1.0;          // Schwung holen, Ausrollen, Drehzeit zwischen Ländern
const VORLAUF = (110 * Math.PI) / 180, OMEGA = VORLAUF / TACK, KREIS = 2 * Math.PI;

const kl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const glatt = (x) => { x = kl(x); return x * x * (3 - 2 * x); };
const glatt5 = (x) => { x = kl(x); return x * x * x * (x * (x * 6 - 15) + 10); };
const plopp = (x) => { x = kl(x); return x <= 0 ? 0 : 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2; };
const V = (...a) => new THREE.Vector3(...a);

let F, P, G, S, hand, mitten, renderer, stube, cam, env, ctx, klein, D, winkel, SCHWUNG;

window.bereit = async (folge, basis) => {
  F = folge; P = zeitplan(F); D = P.D;
  for (const [n, d] of [['Unbounded', 'Unbounded_900Black'], ['UnboundedB', 'Unbounded_700Bold']]) { const f = new FontFace(n, `url(/fonts/${d}.ttf)`); await f.load(); document.fonts.add(f); }
  const c = document.getElementById('aus'); c.width = W; c.height = H; ctx = c.getContext('2d', { willReadFrequently: true });
  klein = document.createElement('canvas'); klein.width = W / 4; klein.height = H / 4;
  renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(...(F.schnell ? [720, 1280] : [W, H]), false); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
  cam = new THREE.PerspectiveCamera(35, W / H, 0.1, 100);
  env = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
  stube = new THREE.Scene(); stube.background = new THREE.Color('#140c07'); stube.environment = env; stube.environmentIntensity = 0.45;
  G = await baueGlobus(P.stationen, basis); S = baueStube(); hand = omaHand(); stube.add(G.ganz, S.s, hand);
  mitten = await Promise.all(P.stationen.map(async ({ mitte: x }) => x.szene ? SZENEN[x.szene].baueSzene(env)
    : { bilder: await Promise.all((F.ohneFotos ? [] : x.fotos).map(async (p) => { const i = new Image(); i.src = '/' + (p.datei || p); await i.decode(); i.info = p; return i; })) }));
  // Drehwinkel je Station, fortlaufend; das Ende trifft genau den Startwinkel -> nahtlose Schleife
  winkel = [G.laender[0].thetaStop];
  for (let i = 1; i < G.laender.length; i++) {
    let d = (G.laender[i].thetaStop - winkel[i - 1]) % KREIS; if (d > Math.PI) d -= KREIS; if (d < -Math.PI) d += KREIS;
    if (Math.abs(d) < 1.1) d += KREIS; winkel.push(winkel[i - 1] + d);
  }
  const frei = OMEGA * (REST - ANLAUF / 2);
  let rest = (((winkel[0] - VORLAUF - winkel.at(-1)) % KREIS) + KREIS) % KREIS; if (rest < frei + 0.6) rest += KREIS;
  SCHWUNG = (rest - frei) / (ANLAUF / 2 + (REST - ANLAUF) / 4);
  return D;
};

// ---------- Bewegung ----------
const NAHKAM = { P: V(0, 0.75, 6.9), Z: V(0, 0.28, 0) };
const WEIT = { P: V(0, 1.15, 15.8), Z: V(0, 0.62, 0) };

function theta(t) {
  if (t < TACK) return winkel[0] - OMEGA * (TACK - t);
  const e = t - P.e0 - P.schubs, ende = winkel.at(-1);
  if (e > 0) { // sanfter Anlauf, Ausrollen auf Starttempo
    const a = Math.min(e, ANLAUF) / ANLAUF, w = ANLAUF * (a ** 3 - a ** 4 / 2) + Math.max(0, e - ANLAUF), r = REST - ANLAUF, u = kl((e - ANLAUF) / r);
    return ende + OMEGA * w + SCHWUNG * (ANLAUF * (a ** 3 - a ** 4 / 2) + (r / 4) * (1 - (1 - u) ** 4));
  }
  const i = P.stationen.findLastIndex((s) => t >= s.tack), n = P.stationen[i + 1], s = t - P.stationen[i].tack;
  if (n && t > n.tack - DREH) { const u = (t - n.tack + DREH) / DREH; return winkel[i] + (winkel[i + 1] - winkel[i]) * u * u * (2 - u); }
  return winkel[i] - 0.035 * Math.exp(-s * 9) * Math.sin(s * 38);
}
/** s=0: normale Kamera, s=1: mitten im Land */
function sturzKamera(von, s, land) {
  G.dreh.rotation.y = land.thetaStop; const f = land.fokusWelt(), n = f.clone().normalize();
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
  const e = t - P.e0, N = P.stationen.length, raus = 0.95;
  let zoom = 0;
  // Ziel = Land, auf das gerade gezeigt wird; vorher = Land, aus dem wir kommen
  const zi = P.stationen.findIndex((s) => t < s.start), ziel = P.stationen[zi], land = G.laender[zi];
  const vi = zi < 0 ? N - 1 : zi - 1, vor = G.laender[vi];
  G.laender.forEach((l, i) => { l.gr.visible = false; });
  if (ziel) {
    const p = t - ziel.tack, h = zi ? t - P.stationen[vi].ende : 99;
    if (h < raus) { const s = 1 - h / raus; sturzKamera(NAHKAM, s ** 1.7, vor); zoom = -(s ** 1.5) * 0.16; }
    else if (p < STURZ) { // nach dem Tack wackelt die Kamera leicht
      kamera(NAHKAM, NAHKAM, 0);
      const k = p > 0 ? Math.exp(-p * 11) : 0; cam.position.x += 0.035 * k * Math.sin(p * 60); cam.position.y += 0.03 * k * Math.sin(p * 47);
    } else { const s = kl((p - STURZ) / (LANDUNG - STURZ)); sturzKamera(NAHKAM, s ** 1.9, land); zoom = s ** 1.5 * 0.16; }
    if (p > 0 || !zi || h > 0.75) {
      const pop = ziel.vergroesserung || 1; land.gr.visible = true;
      land.rot(p > 0 ? kl(p / 0.06) : 0, 1 + (pop - 1) * plopp(p / 0.32), Math.max(0, p), p > 0 ? kl(p / 0.08) * (1 - glatt((p - STURZ) / 0.6)) : 0);
    } else { const weg = 1 - glatt((h - 0.45) / 0.25), pop = P.stationen[vi].vergroesserung || 1; vor.gr.visible = true; vor.rot(weg, 1 + (pop - 1) * weg, 0, 0); }
  } else {
    const an = 1.15, pop = P.stationen[vi].vergroesserung || 1;
    if (e < an) { const s = 1 - e / an; sturzKamera(WEIT, s ** 1.7, vor); zoom = -(s ** 1.5) * 0.16; }
    else kamera(WEIT, NAHKAM, glatt5((e - P.schubs - 0.55) / 1.2));
    const weg = 1 - glatt((e - P.schubs + 0.12) / 0.2); vor.gr.visible = true;
    vor.rot(weg, 1 + (pop - 1) * weg, 0, 0.55 * glatt((e - 0.7) / 0.4) * weg);
  }
  G.dreh.rotation.y = theta(t);
  // Omas Finger
  const p = ziel ? t - ziel.tack : -9;
  hand.visible = p > -0.5;
  if (hand.visible) {
    const th = G.dreh.rotation.y; G.dreh.rotation.y = land.thetaStop; const f = land.fokusWelt(); G.dreh.rotation.y = th;
    const z = f.clone().add(V(-0.3, -0.3, 0.1)).normalize();
    const k = kl((p + 0.45) / 0.45), rein = k * k * (1.6 - 0.6 * k), raus = glatt((p - STURZ - 0.05) / 0.4);
    const richtung = V(0.8, 0.32, -0.62).normalize();
    const ab = (1 - rein) * 3.2 + raus * 2.6;
    hand.position.copy(z).multiplyScalar(1.012).addScaledVector(richtung, -ab); hand.position.y -= (1 - rein) * 0.4;
    const x = richtung, y = V(-0.1, 1, 0.25), zz = x.clone().cross(y).normalize(), yy = zz.clone().cross(x);
    hand.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, yy, zz));
  }
  // Oma nickt, Opa schüttelt den Kopf und gibt den Schubs
  const da = glatt((e - 1.35) / 0.3) * (1 - glatt((e - P.schubs + 0.5) / 0.35));
  const q = e - P.schubs, ruhe = S.RUHE, kontakt = V(0.5, -0.12, 1.0), ende = V(1.35, -0.05, 0.75);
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
function fotoBild(m, bilder, M, marken) {
  // Fotos wechseln gleichmäßig oder am angegebenen Satz ("satz"); "x": 0..1 = Bildausschnitt waagerecht
  const n = bilder.length, ab = bilder.map((b, i) => i && b.info.satz != null ? marken[b.info.satz] + (b.info.nach || 0) : (i * M) / n), zeig = (i, a) => {
    const b = bilder[i], q = kl((m - ab[i]) / ((ab[i + 1] ?? M) - ab[i] + 0.2)), s = Math.max(W / b.width, H / b.height) * (1.04 + 0.12 * (i % 2 ? 1 - q : q));
    const bw = b.width * s, bh = b.height * s, fx = kl((b.info.x ?? 0.5) + (bw > W * 1.3 ? (q - 0.5) * 0.12 * (i % 2 ? -1 : 1) : 0));
    ctx.globalAlpha = a; ctx.drawImage(b, (W - bw) * fx, (H - bh) * (b.info.y ?? 0.5), bw, bh); ctx.globalAlpha = 1;
  };
  let i = 0; while (i + 1 < n && m >= ab[i + 1]) i++; zeig(i, 1);
  const g = ctx.createLinearGradient(0, 0, 0, 900); g.addColorStop(0, 'rgba(10,5,2,.62)'); g.addColorStop(1, 'rgba(10,5,2,0)');
  const u = m - ab[i]; if (i > 0 && u < 0.2) { zeig(i - 1, 1); zeig(i, u / 0.2); }
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, 900); return bilder[i].info;
}
/** Datum als Kalenderblatt-Schild, das ganze Video über an derselben Stelle */
function datum() {
  const [a, b] = F.datum; ctx.save(); ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
  ctx.font = '40px Unbounded'; const w1 = ctx.measureText(a).width; ctx.font = '30px UnboundedB'; const w2 = ctx.measureText(b).width, w = w1 + w2 + 84, x = (W - w) / 2, y = 128;
  ctx.shadowColor = 'rgba(0,0,0,.5)'; ctx.shadowBlur = 18; ctx.fillStyle = '#fbf3e2'; ctx.beginPath(); ctx.roundRect(x, y, w, 70, 16); ctx.fill(); ctx.shadowColor = 'transparent';
  ctx.fillStyle = '#23150b'; ctx.font = '40px Unbounded'; ctx.fillText(a, x + 28, y + 37); ctx.font = '30px UnboundedB'; ctx.fillStyle = '#7a5a38'; ctx.fillText(b, x + 56 + w1, y + 37); ctx.restore();
}
function nachweis(info) {
  if (!info?.nachweis) return; ctx.save(); ctx.font = '25px UnboundedB'; ctx.textBaseline = 'middle'; ctx.textAlign = 'left'; const w = ctx.measureText(info.nachweis).width;
  ctx.fillStyle = 'rgba(12,7,3,.62)'; ctx.beginPath(); ctx.roundRect(40, 1440, w + 40, 48, 12); ctx.fill(); ctx.fillStyle = '#fff'; ctx.fillText(info.nachweis, 60, 1465); ctx.restore();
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
  const e = t - P.e0, si = P.stationen.findIndex((s) => t >= s.start && t < s.ende), st = P.stationen[si], dort = si >= 0;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.filter = 'none';
  let zoom = 0, foto = null;
  if (dort) {
    const m = t - st.start, M = st.dauer, x = mitten[si];
    if (x.bilder) foto = fotoBild(m, x.bilder, M, st.marken);
    else { const sz = x.aktualisiere(m, cam, M, st.marken) || x.scene; renderer.render(sz, cam); ctx.drawImage(renderer.domElement, 0, 0, W, H); zoom = 0.13 * Math.max(0, 1 - m / 0.5) - 0.13 * kl((m - M + 0.4) / 0.4); }
  } else {
    // Bewegungsunschärfe, solange der Globus schnell dreht
    const n = Math.abs(theta(t + 0.018) - theta(t)) > 0.012 ? (F.schnell ? 2 : 4) : 1;
    const stopp = P.stationen.some((s) => t < s.tack && t + 0.02 > s.tack);
    for (let i = 0; i < n; i++) { zoom = stubeBild(t + ((i / n) * 0.55) / 30 - (stopp ? 0.02 : 0)); ctx.globalAlpha = 1 / (i + 1); ctx.drawImage(renderer.domElement, 0, 0, W, H); }
    ctx.globalAlpha = 1;
  }
  if (Math.abs(zoom) > 0.004) { // Tempo-Unschärfe beim Sturzflug
    klein.width = W / 2; klein.height = H / 2; klein.getContext('2d').drawImage(ctx.canvas, 0, 0, W / 2, H / 2);
    for (let i = 1; i <= 7; i++) { const s = 1 + (Math.abs(zoom) * i) / 7; ctx.globalAlpha = 1 / (i + 1.6); ctx.drawImage(klein, (W - W * s) / 2, (H - H * s) / 2, W * s, H * s); }
    ctx.globalAlpha = 1;
  }
  // weiches Leuchten
  klein.width = W / 4; klein.height = H / 4; const kg = klein.getContext('2d'); kg.filter = 'brightness(.95) contrast(1.9) blur(9px)'; kg.drawImage(ctx.canvas, 0, 0, W / 4, H / 4); kg.filter = 'none';
  ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = foto ? 0.05 : dort ? 0.38 : 0.2; ctx.drawImage(klein, 0, 0, W, H); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  // roter Übergang Land <-> Szene
  const rotA = Math.max(...P.stationen.flatMap((s) => [[s.start, 0.3], [s.ende, 0.22]]).map(([z, w]) => t < z ? glatt((t - z + 0.16) / 0.14) : 1 - (t - z) / w));
  if (rotA > 0) { ctx.fillStyle = `rgba(226,18,28,${kl(rotA)})`; ctx.fillRect(0, 0, W, H); }
  const vg = ctx.createRadialGradient(W / 2, H * 0.48, H * 0.28, W / 2, H * 0.48, H * 0.66); vg.addColorStop(0, 'rgba(10,4,0,0)'); vg.addColorStop(1, 'rgba(10,4,0,.6)'); ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);

  // Schrift
  nachweis(foto); if (F.datum) datum();
  schlagzeile(t < 3 ? 1 - glatt((t - 2.5) / 0.12) : 0);
  for (const stn of P.stationen) for (const x of stn.texte) { const m = t - stn.start; if (m < x.von || m >= x.bis) continue;
    const px = passe(x.zeilen, 112, 900), s = plopp((m - x.von) / 0.22);
    x.zeilen.forEach((z, i) => zeile(z, W / 2, (x.y || 370) + (i - (x.zeilen.length - 1) / 2) * px * 1.28 * s, px, { s, a: Math.min((m - x.von) / 0.08, (x.bis - m) / 0.12) }));
  }
  if (e > P.frage - 0.1) {
    const aus = 1 - glatt((e - P.schubs - 0.5) / 0.25), px = passe(F.frage, 104, 900), s = plopp((e - P.frage) / 0.25);
    F.frage.forEach((z, i) => zeile(z, W / 2, 330 + (i - (F.frage.length - 1) / 2) * px * 1.28, px, { s, a: aus }));
    const pj = 1 + 0.06 * Math.sin((e - P.nein) * 9);
    zeile('JA', 212, 668, 128, { s: plopp((e - P.ja) / 0.22) * pj, a: aus }); zeile('NEIN', 836, 668, 128, { s: plopp((e - P.nein) / 0.22) * (2 - pj), a: aus });
    schlagzeile(glatt((e - P.schubs - 0.95) / 0.12), -420 * (1 - plopp((e - P.schubs - 0.95) / 0.4)));
  }
}
window.bild = (t, typ = 'image/jpeg') => { einzelbild(t); return ctx.canvas.toDataURL(typ, 0.95).split(',')[1]; };
