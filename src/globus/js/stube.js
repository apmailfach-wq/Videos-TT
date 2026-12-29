// Omas Wohnzimmer mit Tisch, Oma und Opa.
import * as THREE from 'three';
import { ell, cap, uni, sub, netz } from './sdf.js';

const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.7, envMapIntensity: 0.4, ...o });
const V = (...a) => new THREE.Vector3(...a);
const leinwand = (w, h, f) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
const add = (p, geo, m, x = 0, y = 0, z = 0) => {
  const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;
};
const strick = (farbe) => {
  const t = leinwand(256, 256, (g) => {
    g.fillStyle = '#808080'; g.fillRect(0, 0, 256, 256);
    for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) {
      g.strokeStyle = '#e8e8e8'; g.lineWidth = 5; g.lineCap = 'round'; g.beginPath();
      g.moveTo(x * 16 + 2, y * 16 + 2); g.lineTo(x * 16 + 8, y * 16 + 12); g.lineTo(x * 16 + 14, y * 16 + 2); g.stroke();
    }
  });
  t.colorSpace = THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return mat(farbe, { roughness: 0.95, bumpMap: t, bumpScale: 3 });
};
const zylUV = (g, su, sv) => {   // einfache UVs für Strickmuster
  const p = g.attributes.position, uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) { uv[i * 2] = (p.getX(i) + p.getZ(i) * 0.6) * su; uv[i * 2 + 1] = p.getY(i) * sv; }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return g;
};

// ---------- Oma-Hand, Zeigefingerspitze im Ursprung, zeigt nach +x ----------
export function omaHand() {
  const g = new THREE.Group();
  const finger = [];
  for (const [i, z] of [0.12, 0.225, 0.315].entries()) {
    const l = [0.0, -0.02, 0.05][i];
    finger.push(cap([-0.72, 0.1 - i * 0.015, z], [-0.5 - l, 0.03, z], 0.085, 0.08), cap([-0.5 - l, 0.03, z], [-0.62, -0.13, z], 0.078, 0.072), cap([-0.62, -0.13, z], [-0.76, -0.1, z], 0.07, 0.066));
  }
  const f = uni(0.035,
    uni(0.1, ell(-0.95, 0.03, 0.14, 0.3, 0.15, 0.24), cap([-1.05, 0.03, 0.13], [-1.7, 0.02, 0.13], 0.15, 0.14)),
    uni(0.05, cap([-0.075, 0, 0], [-0.24, 0.035, 0], 0.066, 0.074), cap([-0.24, 0.035, 0], [-0.46, 0.075, 0], 0.076, 0.08), cap([-0.46, 0.075, 0], [-0.8, 0.07, 0.03], 0.086, 0.1)),
    ...finger,
    uni(0.05, cap([-1.0, -0.03, -0.08], [-0.76, -0.12, -0.13], 0.095, 0.08), cap([-0.76, -0.12, -0.13], [-0.56, -0.13, -0.05], 0.078, 0.066)));
  // feine Falten an den Gelenken
  const falten = (x, y, z) => f(x, y, z) + (Math.abs(z) < 0.1 && y > 0.05 ? 0.0045 * (Math.exp(-(((x + 0.25) / 0.012) ** 2)) + Math.exp(-(((x + 0.48) / 0.014) ** 2)) + Math.exp(-(((x + 0.445) / 0.012) ** 2))) : 0);
  const haut = mat('#d2946c', { roughness: 0.6 });
  add(g, netz(falten, [-1.8, -0.32, -0.32], [0.04, 0.32, 0.48], 0.013), haut);
  const nagel = add(g, new THREE.SphereGeometry(1, 24, 16), mat('#f4cfc0', { roughness: 0.2 }), -0.085, 0.05, 0);
  nagel.scale.set(0.06, 0.02, 0.043); nagel.rotation.z = 0.2;
  const ring = add(g, new THREE.TorusGeometry(0.083, 0.014, 12, 32), mat('#e0ad4a', { metalness: 1, roughness: 0.2, envMapIntensity: 1.5 }), -0.63, 0.075, 0.125);
  ring.rotation.y = Math.PI / 2 - 0.1;
  const wolle = strick('#8d79b8'); wolle.bumpMap.repeat.set(5, 14);
  const arm = add(g, new THREE.CylinderGeometry(0.25, 0.34, 3, 40), wolle, -2.66, 0, 0.13); arm.rotation.z = Math.PI / 2;
  const bund = add(g, new THREE.TorusGeometry(0.2, 0.075, 16, 40), mat('#e9dfcb', { roughness: 0.95 }), -1.18, 0, 0.13); bund.rotation.y = Math.PI / 2;
  g.traverse((o) => { o.receiveShadow = false; });
  return g;
}

// ---------- Figuren ----------
function kopf(typ) {
  const g = new THREE.Group(), oma = typ === 'oma';
  const haut = mat(oma ? '#eeb491' : '#e3a27c', { roughness: 0.6 });
  const teile = [
    ell(0, 0, 0, 0.5, 0.56, 0.48), ell(0, -0.3, 0.08, 0.36, 0.3, 0.34),
    ell(-0.25, -0.13, 0.34, 0.17, 0.14, 0.13), ell(0.25, -0.13, 0.34, 0.17, 0.14, 0.13),
    oma ? ell(0, -0.08, 0.52, 0.09, 0.09, 0.1) : ell(0, -0.1, 0.56, 0.13, 0.125, 0.14),
    cap([0, 0.1, 0.45], [0, -0.06, 0.52], 0.045, 0.06),
    ell(-0.51, -0.03, 0, 0.08, 0.14, 0.09), ell(0.51, -0.03, 0, 0.08, 0.14, 0.09)];
  if (!oma) teile.push(ell(0, -0.48, 0.16, 0.26, 0.14, 0.2));
  let f = uni(0.09, ...teile);
  for (const s of [-1, 1]) f = sub(0.08, f, ell(0.18 * s, 0.08, 0.5, 0.09, 0.075, 0.07));
  add(g, netz(f, [-0.72, -0.76, -0.62], [0.72, 0.68, 0.8], 0.03), haut);
  const weiss = mat('#fffaf0', { roughness: 0.15 }), dunkel = mat('#1c120c', { roughness: 0.08, envMapIntensity: 1.4 });
  const lid = [];
  for (const s of [-1, 1]) {
    const e = add(g, new THREE.SphereGeometry(0.088, 24, 20), weiss, 0.18 * s, 0.07, 0.4);
    const p = add(g, new THREE.SphereGeometry(0.05, 20, 16), dunkel, 0.18 * s + (oma ? 0.018 : -0.018), 0.062, 0.45);
    const l = add(g, new THREE.SphereGeometry(0.096, 24, 12, 0, 7, 0, Math.PI / 2), haut, 0.18 * s, 0.07, 0.4); l.rotation.x = -0.35; lid.push(l);
    e.castShadow = p.castShadow = false;
    const ba = add(g, new THREE.SphereGeometry(1, 20, 12), mat(oma ? '#e9957f' : '#dc8f6d', { transparent: true, opacity: 0.5 }), 0.27 * s, -0.13, 0.43); ba.scale.set(0.1, 0.075, 0.05);
  }
  const haar = mat(oma ? '#dcd7d0' : '#e9e4da', { roughness: 0.85 });
  if (oma) {
    let h = uni(0.07, ell(0, 0.14, -0.08, 0.57, 0.56, 0.52), ell(0, 0.78, -0.05, 0.25, 0.22, 0.24),
      ...[-0.42, -0.25, 0.25, 0.42].map((x) => ell(x, 0.4 - Math.abs(x) * 0.35, 0.27, 0.15, 0.14, 0.13)), ell(0, 0.43, 0.3, 0.16, 0.12, 0.12));
    h = sub(0.05, h, ell(0, -0.2, 0.42, 0.45, 0.56, 0.44));
    const h2 = (x, y, z) => h(x, y, z) + 0.008 * Math.sin(Math.atan2(x, z + 0.3) * 34);
    add(g, netz(h2, [-0.75, -0.5, -0.75], [0.75, 1.1, 0.6], 0.03), haar);
    for (const s of [-1, 1]) add(g, new THREE.SphereGeometry(0.05, 20, 16), mat('#f7efe2', { roughness: 0.15, envMapIntensity: 1.2 }), 0.54 * s, -0.2, 0.05);
  } else {
    const h = uni(0.06, ...[-1, 1].flatMap((s) => [ell(0.49 * s, 0.1, -0.08, 0.13, 0.2, 0.22), ell(0.42 * s, 0.0, -0.32, 0.18, 0.24, 0.2)]), ell(0, 0, -0.44, 0.36, 0.25, 0.14));
    add(g, netz(h, [-0.75, -0.4, -0.7], [0.75, 0.45, 0.25], 0.03), haar);
    const bart = uni(0.05, cap([0, -0.23, 0.52], [-0.24, -0.31, 0.42], 0.085, 0.04), cap([0, -0.23, 0.52], [0.24, -0.31, 0.42], 0.085, 0.04));
    add(g, netz(bart, [-0.35, -0.45, 0.25], [0.35, -0.08, 0.68], 0.022), haar);
    // Schiebermütze
    const mu = uni(0.05, ell(0, 0.43, -0.04, 0.56, 0.2, 0.56), ell(0, 0.36, 0.42, 0.38, 0.055, 0.26));
    const karo = leinwand(256, 256, (c) => {
      c.fillStyle = '#5b5140'; c.fillRect(0, 0, 256, 256);
      for (let i = 0; i < 4; i++) { c.fillStyle = 'rgba(30,24,18,.45)'; c.fillRect(i * 64, 0, 24, 256); c.fillRect(0, i * 64, 256, 24); c.fillStyle = 'rgba(214,186,130,.4)'; c.fillRect(i * 64 + 42, 0, 5, 256); c.fillRect(0, i * 64 + 42, 256, 5); }
    }); karo.wrapS = karo.wrapT = THREE.RepeatWrapping;
    add(g, zylUV(netz(mu, [-0.7, 0.2, -0.7], [0.7, 0.75, 0.78], 0.03), 1.6, 2.2), mat('#ffffff', { map: karo, roughness: 0.95 }));
  }
  // Brauen, Brille, Mund
  for (const s of [-1, 1]) {
    const b = netz(cap([0.09 * s, oma ? 0.24 : 0.2, 0.47], [0.28 * s, oma ? 0.235 : 0.26, 0.4], oma ? 0.022 : 0.045, oma ? 0.014 : 0.03), [Math.min(0.02 * s, 0.35 * s), 0.12, 0.32], [Math.max(0.02 * s, 0.35 * s), 0.33, 0.55], 0.014);
    add(g, b, haar);
  }
  const gestell = mat(oma ? '#d8a94c' : '#3a2a1e', { metalness: oma ? 1 : 0, roughness: 0.25, envMapIntensity: 1.3 });
  for (const s of [-1, 1]) {
    const r = add(g, new THREE.TorusGeometry(0.145, oma ? 0.013 : 0.02, 12, 48), gestell, 0.185 * s, 0.06, 0.54); r.rotation.y = 0.16 * s;
    const bg = add(g, new THREE.CylinderGeometry(0.011, 0.011, 0.52, 8), gestell, 0.42 * s, 0.08, 0.25); bg.quaternion.setFromUnitVectors(V(0, 1, 0), V(0.17 * s, 0.02, -0.5).normalize());
  }
  const st = add(g, new THREE.CylinderGeometry(0.012, 0.012, 0.08, 8), gestell, 0, 0.09, 0.565); st.rotation.z = Math.PI / 2;
  const mk = oma ? [V(-0.15, -0.29, 0.415), V(-0.07, -0.345, 0.445), V(0.07, -0.345, 0.445), V(0.15, -0.29, 0.415)] : [V(-0.11, -0.4, 0.4), V(0, -0.372, 0.425), V(0.11, -0.4, 0.4)];
  add(g, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(mk), 24, oma ? 0.021 : 0.018, 10), mat('#7d3b2c', { roughness: 0.5 }));
  return { g, lid };
}

function arm(p, stoff, haut, seite) {
  // zwei Glieder mit IK + Fäustling-Hand
  const L1 = 1.0, L2 = 1.05;
  const o = add(p, new THREE.CapsuleGeometry(0.2, L1, 10, 24), stoff), u = add(p, new THREE.CapsuleGeometry(0.17, L2 - 0.1, 10, 24), stoff);
  const hf = uni(0.05, ell(0, -0.16, 0, 0.13, 0.18, 0.075), ...[-0.09, -0.03, 0.035, 0.09].map((x, i) => cap([x, -0.26, 0.0], [x * 1.15, -0.43 + Math.abs(i - 1.4) * 0.025, 0.035], 0.04, 0.034)),
    cap([-0.1 * seite, -0.12, 0], [-0.2 * seite, -0.27, 0.04], 0.045, 0.038));
  const hand = add(p, netz(hf, [-0.28, -0.52, -0.14], [0.28, 0.06, 0.14], 0.018), haut);
  const auf = V(0, 1, 0), nn = V();
  const leg = (m, a, b) => { m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(auf, nn.copy(b).sub(a).normalize()); };
  return (schulter, ziel, handDir, pol) => {
    const d = ziel.clone().sub(schulter), l = Math.min(d.length(), L1 + L2 - 0.01); d.normalize();
    const a = (L1 * L1 - L2 * L2 + l * l) / (2 * l), h = Math.sqrt(Math.max(0, L1 * L1 - a * a));
    const q = pol.clone().addScaledVector(d, -pol.dot(d)).normalize();
    const el = schulter.clone().addScaledVector(d, a).addScaledVector(q, h), end = schulter.clone().addScaledVector(d, l);
    leg(o, schulter, el); leg(u, el, end);
    hand.position.copy(end); hand.quaternion.setFromUnitVectors(V(0, -1, 0), handDir.clone().normalize());
  };
}

function figur(typ) {
  const oma = typ === 'oma', g = new THREE.Group();
  const wolle = strick(oma ? '#8d79b8' : '#77643f'); wolle.bumpMap.repeat.set(1, 1);
  const rumpf = uni(0.3, ell(0, -1.75, 0, 0.78, 0.95, 0.55), ell(0, -1.2, 0, 0.82, 0.42, 0.42), ell(0, -0.9, 0, 0.35, 0.3, 0.3));
  add(g, zylUV(netz(rumpf, [-1.1, -2.9, -0.8], [1.1, -0.5, 0.8], 0.05), 2.5, 2.5), wolle);
  const hemd = mat(oma ? '#f1e8d6' : '#c9d3d6', { roughness: 0.8 });
  add(g, netz(uni(0.1, ell(0, -1.05, 0.26, 0.2, 0.5, 0.24), ell(0, -0.72, 0.04, 0.3, 0.13, 0.28)), [-0.5, -1.7, -0.4], [0.5, -0.45, 0.65], 0.035), hemd);
  if (oma) for (let i = 0; i < 15; i++) { const a = ((i / 14) - 0.5) * 2.7; add(g, new THREE.SphereGeometry(0.045, 16, 12), mat('#f8f0e4', { roughness: 0.15, envMapIntensity: 1.2 }), Math.sin(a) * 0.32, -0.72 - Math.cos(a) * 0.17, 0.12 + Math.cos(a) * 0.31); }
  else for (const s of [-1, 1]) { const fl = add(g, new THREE.ConeGeometry(0.13, 0.2, 4), mat('#2f4a4f'), 0.12 * s, -0.8, 0.38); fl.rotation.z = (Math.PI / 2) * s; fl.scale.z = 0.5; }
  const k = kopf(typ); g.add(k.g);
  const haut = mat(oma ? '#eeb491' : '#e3a27c', { roughness: 0.6 });
  const stoff = strick(oma ? '#8d79b8' : '#77643f'); stoff.bumpMap.repeat.set(3, 3);
  return { g, kopf: k.g, lid: k.lid, armL: arm(g, stoff, haut, 1), armR: arm(g, stoff, haut, -1) };
}

export function baueStube() {
  const s = new THREE.Group();
  const TISCH = -1.75;
  // Wand mit Tapete
  const tapete = leinwand(512, 512, (g) => {
    g.fillStyle = '#33291f'; g.fillRect(0, 0, 512, 512);
    g.fillStyle = 'rgba(0,0,0,.16)'; for (let i = 0; i < 4; i++) g.fillRect(i * 128, 0, 64, 512);
    g.strokeStyle = 'rgba(214,170,98,.3)'; g.fillStyle = 'rgba(214,170,98,.22)'; g.lineWidth = 3;
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) {
      const cx = x * 128 + 32 + (y % 2) * 64, cy = y * 128 + 64;
      for (let i = 0; i < 6; i++) { g.save(); g.translate(cx, cy); g.rotate((i * Math.PI) / 3); g.beginPath(); g.ellipse(0, -17, 7, 13, 0, 0, 7); g.fill(); g.stroke(); g.restore(); }
      g.beginPath(); g.moveTo(cx, cy + 30); g.quadraticCurveTo(cx + 16, cy + 46, cx, cy + 64); g.stroke();
    }
  });
  tapete.wrapS = tapete.wrapT = THREE.RepeatWrapping; tapete.repeat.set(9, 9);
  add(s, new THREE.PlaneGeometry(26, 26), mat('#ffffff', { map: tapete, roughness: 0.95 }), 0, 3, -4.6).castShadow = false;
  // Holzvertäfelung unten
  const taefel = mat('#2c180b', { roughness: 0.6 });
  add(s, new THREE.BoxGeometry(26, 6, 0.2), taefel, 0, -4.6, -4.55); add(s, new THREE.BoxGeometry(26, 0.18, 0.4), taefel, 0, -1.55, -4.45);
  // Bilderrahmen
  const gold = mat('#a87a34', { metalness: 0.8, roughness: 0.4, envMapIntensity: 0.8 });
  const bild = (x, y, w, h, mal) => {
    add(s, new THREE.BoxGeometry(w + 0.3, h + 0.3, 0.14), gold, x, y, -4.5);
    add(s, new THREE.PlaneGeometry(w, h), mat('#ffffff', { map: leinwand(512, Math.round(512 * h / w), mal), roughness: 0.6 }), x, y, -4.42);
  };
  bild(-0.1, 2.9, 2.5, 1.7, (g, w, h) => {
    const k = g.createLinearGradient(0, 0, 0, h); k.addColorStop(0, '#6d8794'); k.addColorStop(0.6, '#d8b77c'); g.fillStyle = k; g.fillRect(0, 0, w, h);
    g.fillStyle = '#56645a'; g.beginPath(); g.moveTo(0, h * 0.65); g.lineTo(w * 0.25, h * 0.25); g.lineTo(w * 0.45, h * 0.55); g.lineTo(w * 0.68, h * 0.18); g.lineTo(w, h * 0.62); g.lineTo(w, h); g.lineTo(0, h); g.fill();
    g.fillStyle = '#e9e2d2'; g.beginPath(); g.moveTo(w * 0.68, h * 0.18); g.lineTo(w * 0.61, h * 0.3); g.lineTo(w * 0.68, h * 0.27); g.lineTo(w * 0.75, h * 0.31); g.fill();
    g.fillStyle = '#39472f'; g.fillRect(0, h * 0.72, w, h); g.fillStyle = '#7f8e4c'; g.beginPath(); g.ellipse(w / 2, h, w * 0.7, h * 0.2, 0, 0, 7); g.fill();
  });
  // Stehlampe links hinten
  const schirm = new THREE.MeshBasicMaterial({ color: '#ffc777', side: THREE.DoubleSide, toneMapped: false });
  const la = add(s, new THREE.CylinderGeometry(0.48, 0.85, 1.0, 48, 1, true), schirm, -2.75, 2.35, -3.6); la.castShadow = false;
  add(s, new THREE.CylinderGeometry(0.04, 0.04, 6, 12), gold, -2.75, -1, -3.6);
  const lampe = new THREE.PointLight('#ffb45e', 26, 12, 1.8); lampe.position.set(-2.6, 2.2, -3.0); s.add(lampe);
  // Kuckucksuhr rechts
  const dholz = mat('#4a2812', { roughness: 0.5 }), hholz = mat('#7a4a22', { roughness: 0.5 });
  const uhr = new THREE.Group(); uhr.position.set(2.75, 2.8, -4.3); s.add(uhr);
  add(uhr, new THREE.BoxGeometry(0.9, 1.0, 0.4), dholz);
  for (const q of [-1, 1]) { const d = add(uhr, new THREE.BoxGeometry(0.95, 0.12, 0.6), hholz, 0.33 * q, 0.68, 0.05); d.rotation.z = -0.72 * q; }
  const zb = add(uhr, new THREE.CylinderGeometry(0.3, 0.3, 0.05, 40), mat('#efe0bd'), 0, -0.08, 0.22); zb.rotation.x = Math.PI / 2;
  for (const [l, a] of [[0.24, 0.12], [0.17, -0.12]]) { const z = add(uhr, new THREE.BoxGeometry(0.03, l, 0.02), dholz, Math.sin(-a) * l / 2, -0.08 + l / 2, 0.26); z.rotation.z = a; }
  const pendel = new THREE.Group(); pendel.position.set(0, -0.5, 0); uhr.add(pendel);
  add(pendel, new THREE.BoxGeometry(0.03, 0.8, 0.02), gold, 0, -0.4, 0); const ps = add(pendel, new THREE.CylinderGeometry(0.12, 0.12, 0.04, 24), gold, 0, -0.8, 0); ps.rotation.x = Math.PI / 2;
  // Sessel
  for (const q of [-1, 1]) {
    const st = mat(q < 0 ? '#4c5a41' : '#4a3f35', { roughness: 0.95 });
    add(s, netz(uni(0.25, ell(2.1 * q, -0.75, -2.0, 1.05, 1.5, 0.3), cap([1.45 * q, 0.35, -2], [2.75 * q, 0.35, -2], 0.28)), [2.1 * q - 1.4, -2.4, -2.6], [2.1 * q + 1.4, 1.0, -1.4], 0.07), st);
  }
  // Tisch
  const maser = leinwand(1024, 1024, (g) => {
    g.fillStyle = '#6b3d1d'; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 260; i++) { const y = (i * 397) % 1024; g.strokeStyle = `rgba(${i % 3 ? '40,18,6' : '176,112,58'},${0.08 + (i % 7) * 0.02})`; g.lineWidth = 1 + (i % 5); g.beginPath(); for (let x = 0; x <= 1024; x += 32) g.lineTo(x, y + Math.sin(x / 170 + i) * 9); g.stroke(); }
  });
  const tm = mat('#ffffff', { map: maser, roughness: 0.32, envMapIntensity: 0.6 });
  add(s, new THREE.CylinderGeometry(3.6, 3.6, 0.16, 128), tm, 0, TISCH - 0.09, 0.2);
  add(s, new THREE.TorusGeometry(3.6, 0.1, 16, 128), dholz, 0, TISCH - 0.09, 0.2).rotation.x = Math.PI / 2;
  add(s, new THREE.CylinderGeometry(0.5, 0.9, 5, 48), dholz, 0, TISCH - 2.7, 0.2);
  add(s, new THREE.CylinderGeometry(3.3, 3.3, 0.35, 96), hholz, 0, TISCH - 0.32, 0.2);
  add(s, new THREE.PlaneGeometry(30, 30), mat('#241509'), 0, -6, 0).rotation.x = -Math.PI / 2;
  // Häkeldeckchen
  const deckchen = leinwand(1024, 1024, (g) => {
    g.translate(512, 512); g.strokeStyle = '#fbf1dc'; g.fillStyle = '#fbf1dc'; g.lineWidth = 9;
    for (let r = 60; r < 440; r += 62) { g.beginPath(); g.arc(0, 0, r, 0, 7); g.stroke(); const n = Math.round(r / 11); for (let i = 0; i < n; i++) { g.save(); g.rotate((i / n) * Math.PI * 2); g.beginPath(); g.ellipse(0, -r - 31, 13, 27, 0, 0, 7); (r / 62 | 0) % 2 ? g.fill() : g.stroke(); g.restore(); } }
    for (let i = 0; i < 32; i++) { g.save(); g.rotate((i / 32) * Math.PI * 2); g.beginPath(); g.arc(0, -455, 40, 0, 7); g.stroke(); g.beginPath(); g.arc(0, -455, 13, 0, 7); g.fill(); g.restore(); }
  });
  const dk = add(s, new THREE.PlaneGeometry(3.5, 3.5), mat('#ffffff', { map: deckchen, transparent: true, roughness: 1 }), 0, TISCH + 0.004, 0.1); dk.rotation.x = -Math.PI / 2; dk.castShadow = false;
  // Kaffeetasse und Kekse
  const porz = mat('#f3ead8', { roughness: 0.2, envMapIntensity: 0.8, side: THREE.DoubleSide });
  const tasse = new THREE.Group(); tasse.position.set(-1.55, TISCH, 1.75); s.add(tasse);
  add(tasse, new THREE.LatheGeometry([[0, 0.02], [0.2, 0.02], [0.4, 0.07], [0.41, 0.09]].map((p) => new THREE.Vector2(...p)), 48), porz);
  add(tasse, new THREE.LatheGeometry([[0, 0.06], [0.13, 0.06], [0.21, 0.2], [0.24, 0.38]].map((p) => new THREE.Vector2(...p)), 48), porz);
  add(tasse, new THREE.TorusGeometry(0.095, 0.022, 12, 32), porz, -0.27, 0.24, 0);
  const kaf = add(tasse, new THREE.CircleGeometry(0.225, 40), mat('#2b1408', { roughness: 0.1 }), 0, 0.33, 0); kaf.rotation.x = -Math.PI / 2;
  const teller = new THREE.Group(); teller.position.set(1.6, TISCH, 1.8); s.add(teller);
  add(teller, new THREE.LatheGeometry([[0, 0.02], [0.3, 0.02], [0.52, 0.09], [0.53, 0.11]].map((p) => new THREE.Vector2(...p)), 48), porz);
  for (const [x, y, z] of [[-0.14, 0.07, 0.05], [0.16, 0.07, 0.1], [0.02, 0.07, -0.17], [0.02, 0.14, 0.02]]) add(teller, new THREE.CylinderGeometry(0.15, 0.16, 0.06, 24), mat('#c48b45', { roughness: 0.9 }), x, y, z);

  // Oma & Opa
  const oma = figur('oma'), opa = figur('opa');
  oma.g.position.set(-1.98, 0.22, -0.95); opa.g.position.set(1.98, 0.3, -0.95);
  oma.g.rotation.y = 0.28; opa.g.rotation.y = -0.28;
  s.add(oma.g, opa.g);

  // Licht
  const key = new THREE.SpotLight('#ffd09a', 135, 40, 0.5, 0.6, 1.8); key.position.set(-3.6, 6.8, 7.5); key.target.position.set(0, -0.3, -0.3);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0006; key.shadow.normalBias = 0.02; key.shadow.radius = 6; key.shadow.camera.near = 3; key.shadow.camera.far = 20;
  s.add(key, key.target);
  const rand = new THREE.PointLight('#ff9a4a', 22, 14, 1.8); rand.position.set(3.4, 2.4, -2.6); s.add(rand);
  s.add(new THREE.HemisphereLight('#ffdcae', '#3a2010', 0.3));

  const welt = (fig, v) => fig.g.worldToLocal(v.clone());
  return {
    s,
    /** nick/schuettel: Kopfbewegung, schubs: 0..1 Handweg von Opa (0 Ruhe) */
    pose({ t, nick, schuettel, hand, blick = 0, blinzel = 0 }) {
      s.updateMatrixWorld(true);
      oma.kopf.rotation.set(0.05 + nick, 0.05, 0.03); opa.kopf.rotation.set(0.05 + blick * 0.12, schuettel - blick * 0.2, -0.03);
      for (const l of [...oma.lid, ...opa.lid]) l.rotation.x = -0.35 + blinzel * 1.5;
      pendel.rotation.z = 0.22 * Math.sin(t * Math.PI * 2);
      const sL = V(-0.72, -1.15, 0), sR = V(0.72, -1.15, 0), ab = V(0, -0.35, 1);
      oma.armL(sL, welt(oma, V(-1.95, TISCH + 0.2, 0.55)), V(0.35, -0.12, 0.6), V(-1, -0.4, 0));
      oma.armR(sR, welt(oma, V(-1.3, TISCH + 0.2, 0.55)), V(-0.35, -0.12, 0.6), V(1, -0.4, 0));
      opa.armR(sR, welt(opa, V(2.15, TISCH + 0.2, 0.5)), V(-0.35, -0.12, 0.6), V(1, -0.4, 0));
      opa.armL(sL, welt(opa, hand.pos), hand.dir.clone().applyAxisAngle(V(0, 1, 0), 0.28), V(-0.5, -1, 0.2));
    },
    RUHE: V(1.42, TISCH + 0.2, 0.6),
  };
}
