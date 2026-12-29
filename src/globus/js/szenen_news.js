// Gezeichnete Szenen für Nachrichten: Kuba, Finnland, Deutschland.
import * as THREE from 'three';
import { wolke, zufall } from './szene_niederlande.js';
const V = (...a) => new THREE.Vector3(...a);
const kl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const glatt = (x) => { x = kl(x); return x * x * (3 - 2 * x); };
const feder = (x) => { x = kl(x); return x <= 0 ? 0 : 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2; };
const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, envMapIntensity: 0.5, ...o });
const L = (c) => new THREE.MeshBasicMaterial({ color: c, toneMapped: false });
const netz = (p, g, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
const box = (p, w, h, d, m, x, y, z) => netz(p, new THREE.BoxGeometry(w, h, d), m, x, y, z);
const zyl = (p, a, b, h, m, x, y, z, n = 32) => netz(p, new THREE.CylinderGeometry(a, b, h, n), m, x, y, z);
const kug = (p, r, m, x, y, z) => netz(p, new THREE.SphereGeometry(r, 28, 20), m, x, y, z);
const tafel = (w, h, px, mal) => { const c = document.createElement('canvas'); c.width = px; c.height = Math.round(px * h / w); mal(c.getContext('2d'), c.width, c.height); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true })); };
const schrift = (g, t, x, y, px, col = '#fff') => { g.font = `${px}px Unbounded`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(t, x, y); };
const kreis = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), k = g.createRadialGradient(32, 32, 0, 32, 32, 32); k.addColorStop(0, '#fff'); k.addColorStop(0.3, 'rgba(255,255,255,.75)'); k.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = k; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();

function buehne(env, bg, nebel, licht) {
  const s = new THREE.Scene(); s.background = new THREE.Color(bg); if (nebel) s.fog = new THREE.Fog(bg, ...nebel);
  s.environment = env; s.environmentIntensity = (licht.env ?? 0.35) * 0.75;
  s.add(new THREE.HemisphereLight(licht.himmel, licht.boden, licht.h * 0.7));
  const d = new THREE.DirectionalLight(licht.farbe, licht.d * 0.72); d.position.set(...licht.pos); d.castShadow = true; d.shadow.mapSize.set(2048, 2048);
  const r = licht.radius || 12; Object.assign(d.shadow.camera, { left: -r, right: r, top: r, bottom: -r, near: 1, far: 60 }); d.shadow.bias = -0.0005; d.shadow.normalBias = 0.03; s.add(d);
  return s;
}
function mensch(p, x, y, z, h, farbe, haut, muetze) {
  const g = new THREE.Group(); g.position.set(x, y, z); p.add(g); const st = M(farbe);
  netz(g, new THREE.CapsuleGeometry(0.2, 0.55 * h, 8, 20), st, 0, 0.5 * h, 0); kug(g, 0.18, M(haut, { roughness: 0.6 }), 0, h + 0.13, 0);
  for (const s of [-1, 1]) { kug(g, 0.024, M('#120c08', { roughness: 0.1 }), 0.065 * s, h + 0.14, 0.17); }
  const mu = netz(g, new THREE.TorusGeometry(0.05, 0.011, 8, 16, Math.PI), M('#6a2c20'), 0, h + 0.075, 0.168); mu.rotation.z = Math.PI;
  if (muetze) netz(g, new THREE.SphereGeometry(0.195, 24, 12, 0, 7, 0, 1.4), M(muetze), 0, h + 0.17, 0);
  const arme = [-1, 1].map((s) => { const a = new THREE.Group(); a.position.set(0.19 * s, h * 0.82, 0.02); g.add(a); netz(a, new THREE.CapsuleGeometry(0.058, 0.32, 6, 12), st, 0, -0.18, 0); kug(a, 0.065, M(haut), 0, -0.4, 0); a.rotation.z = 0.25 * s; return a; });
  return { g, arme };
}
/** Landung von oben und Abflug nach oben, dazwischen Fahrt von A nach B */
function kamera(cam, t, D, a, b, fov, { landen, abheben }) {
  const k = glatt((t - a.t) / (b.t - a.t)), P = V(...a.P).lerp(V(...b.P), k), Z = V(...a.Z).lerp(V(...b.Z), k);
  const an = landen ? 1 - glatt(t / 1.0) : 0, weg = abheben ? kl((t - D + 0.5) / 0.5) ** 2.2 : 0, h = Math.max(an, weg);
  P.y += 24 * h; P.z += 5 * h; cam.fov = fov; cam.near = 0.1; cam.far = 300; cam.up.set(0, 1, 0); cam.position.copy(P); cam.lookAt(Z); cam.updateProjectionMatrix();
}

// ---------------------------------------------------------------- KUBA
export const kuba = { baueSzene(env) {
  const s = buehne(env, '#1a2550', [26, 95], { himmel: '#8ea0e6', boden: '#3a2a30', h: 1.1, farbe: '#ffcf9a', d: 1.3, pos: [-8, 14, 12], radius: 16 });
  // Himmel mit Morgenrot
  const hi = tafel(180, 110, 512, (g, w, h) => { const k = g.createLinearGradient(0, 0, 0, h); k.addColorStop(0, '#121a42'); k.addColorStop(0.745, '#3a3f7c'); k.addColorStop(0.924, '#c98a5a'); k.addColorStop(1, '#f0b060'); g.fillStyle = k; g.fillRect(0, 0, w, h); }); hi.material.fog = false; hi.position.set(0, 52, -90); s.add(hi);
  const meer = netz(s, new THREE.PlaneGeometry(200, 120), M('#1d4a6b', { roughness: 0.18, metalness: 0.1 }), 0, -0.6, -40); meer.rotation.x = -Math.PI / 2;
  box(s, 60, 0.6, 24, M('#6a625c'), 0, -0.3, 10.5); box(s, 60, 0.75, 0.5, M('#b7a88e'), 0, 0.35, -1.5);
  for (let i = -6; i < 7; i++) box(s, 1.1, 0.02, 0.12, M('#e6dcc0'), i * 2.6, 0.02, 1.8);
  // bunte Kolonialhäuser rechts und links
  const farben = ['#4fa7a0', '#e0a93f', '#d88f6a', '#6f8fc4', '#8fb267', '#d9c48e'], weiss = M('#f3ead6');
  for (const q of [-1, 1]) for (let i = 0; i < 4; i++) {
    const h = 5 + zufall(i + q * 7 + 9) * 2.2, g = new THREE.Group(); g.position.set(q * 3.5, 0, 10.5 - i * 2.5); g.rotation.y = -q * Math.PI / 2; s.add(g);
    box(g, 2.4, h, 2.4, M(farben[(i + (q > 0 ? 3 : 0)) % 6]), 0, h / 2, -1.2); box(g, 2.5, 0.22, 2.6, weiss, 0, h, -1.1); box(g, 2.46, 0.12, 0.2, weiss, 0, 2.1, 0.02);
    for (const x of [-0.98, 0, 0.98]) zyl(g, 0.09, 0.11, 2.0, weiss, x, 1.0, 0.16, 16);
    for (const e of [0, 1]) for (const x of [-0.55, 0.55]) { const y = 3 + e * 1.55; if (y + 0.7 > h) continue; box(g, 0.62, 1.05, 0.06, weiss, x, y, 0.02); box(g, 0.46, 0.9, 0.06, zufall(i * 5 + e + x + q) > 0.4 ? L('#ffd88a') : M('#2c4550'), x, y, 0.05); box(g, 0.85, 0.05, 0.36, weiss, x, y - 0.56, 0.2); for (let k = -3; k < 4; k++) box(g, 0.02, 0.32, 0.02, M('#222'), x + k * 0.12, y - 0.38, 0.36); box(g, 0.82, 0.03, 0.03, M('#222'), x, y - 0.22, 0.36); }
  }
  // Palmen
  const palmen = [[-2.5, -0.7, 4.6], [2.7, -0.6, 5.2], [-3.6, 0.2, 4]].map(([x, z, h], n) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); s.add(g); const k = new THREE.CatmullRomCurve3([V(0, 0, 0), V(0.15, h * 0.5, 0), V(0.5 - n * 0.4, h, 0)]);
    netz(g, new THREE.TubeGeometry(k, 20, 0.12, 10), M('#8a6b4a')); const kr = new THREE.Group(); kr.position.copy(k.getPoint(1)); g.add(kr);
    for (let i = 0; i < 11; i++) { const a = (i / 11) * 6.283, sh = new THREE.Shape(); sh.moveTo(0, 0); sh.quadraticCurveTo(0.9, 0.36, 2.1, 0); sh.quadraticCurveTo(0.9, -0.36, 0, 0); const gg = new THREE.ShapeGeometry(sh, 14); gg.rotateX(-Math.PI / 2); const p = gg.attributes.position; for (let j = 0; j < p.count; j++) { const X = p.getX(j); p.setY(j, 0.35 * X - 0.4 * X * X + -Math.abs(p.getZ(j)) * 0.5); } gg.computeVertexNormals(); const b = netz(kr, gg, M(i % 2 ? '#3f7d45' : '#57964b', { side: THREE.DoubleSide })); b.rotation.y = a; }
    return kr;
  });
  // Oldtimer
  const auto = new THREE.Group(); s.add(auto); const lack = M('#2f9aa5', { roughness: 0.2, envMapIntensity: 1.4 }), chrom = M('#ddd', { metalness: 1, roughness: 0.15, envMapIntensity: 1.6 });
  const kar = netz(auto, new THREE.CapsuleGeometry(0.36, 2.0, 10, 24), lack, 0, 0.5, 0); kar.rotation.z = Math.PI / 2; kar.scale.z = 1.35; const dach = netz(auto, new THREE.CapsuleGeometry(0.33, 0.6, 10, 24), weiss, -0.1, 0.92, 0); dach.rotation.z = Math.PI / 2; dach.scale.z = 1.2; box(auto, 1.0, 0.24, 0.84, M('#1c2a35', { roughness: 0.1 }), -0.1, 0.93, 0);
  for (const x of [-0.8, 0.8]) for (const z of [-0.45, 0.45]) { const r = zyl(auto, 0.25, 0.25, 0.16, M('#1a1a1a'), x, 0.25, z); r.rotation.x = Math.PI / 2; const c = zyl(auto, 0.13, 0.13, 0.18, chrom, x, 0.25, z); c.rotation.x = Math.PI / 2; }
  box(auto, 2.6, 0.06, 1.02, chrom, 0, 0.45, 0); for (const z of [-0.3, 0.3]) kug(auto, 0.1, L('#fff0b8'), 1.32, 0.55, z);
  // Hafen in der Ferne: Hallen, Kran, Rauch
  const hafen = new THREE.Group(); hafen.position.set(0.5, -0.6, -34); s.add(hafen); const grau = M('#3d4358');
  box(hafen, 26, 1, 6, M('#2e3246'), 0, 0.3, 0); for (let i = 0; i < 4; i++) { box(hafen, 3.6, 2.6, 3, grau, -6.6 + i * 4.3, 2.0, 0); const d = netz(hafen, new THREE.CylinderGeometry(1.8, 1.8, 3, 32), grau, -6.6 + i * 4.3, 2.9, 0); d.rotation.x = Math.PI / 2; d.scale.z = 0.75; }
  for (const x of [-10.5, 10]) { box(hafen, 0.35, 8, 0.35, grau, x, 4.5, 0); const a = box(hafen, 7, 0.3, 0.3, grau, x + (x < 0 ? 2 : -2), 8.4, 0); a.rotation.z = x < 0 ? 0.12 : -0.12; }
  const rauchM = new THREE.SpriteMaterial({ map: kreis, color: '#2b2a35', transparent: true, depthWrite: false, fog: false });
  const rauch = [...Array(70)].map((_, i) => { const p = new THREE.Sprite(rauchM.clone()); s.add(p); return p; });
  const glut = [0, 1].map((i) => { const p = new THREE.Sprite(new THREE.SpriteMaterial({ map: kreis, color: '#ff9a3a', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); p.position.set(-2 + i * 4.8, 2.2, -31.5); p.scale.set(6, 4, 1); s.add(p); return p; });

  // ---- UN-Sicherheitsrat
  const u = buehne(env, '#1b2a3c', null, { himmel: '#dfeaff', boden: '#5a4632', h: 0.9, farbe: '#ffe6c0', d: 1.7, pos: [-4, 12, 9], radius: 10 });
  box(u, 30, 0.2, 30, M('#3f4f63'), 0, -0.1, 0); box(u, 24, 12, 0.3, M('#37546f'), 0, 6, -6.2);
  for (let i = -6; i <= 6; i++) if (Math.abs(i) > 1) box(u, 0.12, 12, 0.2, M('#a98a57'), i * 1.3, 6, -6);
  box(u, 4.1, 5.2, 0.2, M('#a98a57'), 0, 5.3, -5.95);
  const wand = tafel(3.7, 4.8, 700, (g, w, h) => { g.fillStyle = '#4b92cf'; g.fillRect(0, 0, w, h); g.strokeStyle = '#eef6ff'; g.lineWidth = 9; const r = w * 0.34; g.translate(w / 2, h * 0.42); g.beginPath(); g.arc(0, 0, r, 0, 7); g.stroke(); for (const k of [0.33, 0.72]) { g.beginPath(); g.ellipse(0, 0, r * k, r, 0, 0, 7); g.stroke(); } for (const y of [-0.5, 0, 0.5]) { const b = Math.sqrt(1 - y * y) * r; g.beginPath(); g.moveTo(-b, y * r); g.lineTo(b, y * r); g.stroke(); } schrift(g, 'UN', 0, h * 0.4, 130); }); wand.position.set(0, 5.3, -5.8); u.add(wand);
  const tisch = netz(u, new THREE.TorusGeometry(3.0, 0.42, 16, 80, Math.PI * 1.25), M('#8d5f35', { roughness: 0.3 }), 0, 0.95, -0.4); tisch.rotation.set(-Math.PI / 2, 0, -Math.PI * 0.125); tisch.scale.z = 0.3;
  const wa = netz(u, new THREE.CylinderGeometry(3.25, 3.25, 0.95, 80, 1, true, -Math.PI * 0.625 + Math.PI, Math.PI * 1.25), M('#6b4526', { side: THREE.DoubleSide }), 0, 0.47, -0.4);
  const hf = ['#e8b490', '#8a5a3c', '#f0c0a0', '#6b432b', '#d9a079'], kf = ['#2f3d55', '#5d6672', '#4c7a5d', '#8d79b8', '#38424d', '#b79a5a', '#41637f'];
  const rat = [...Array(13)].map((_, i) => { const a = Math.PI * (-0.1 + (i / 12) * 1.2), R = 3.75; const m = mensch(u, Math.cos(a) * R, 0.45, -0.4 - Math.sin(a) * R, 1.0, kf[i % 7], hf[(i * 2) % 5]); m.g.lookAt(0, 0.45, 1.6); const sch = box(u, 0.5, 0.16, 0.04, M('#f3ead6'), Math.cos(a) * 3.0, 1.18, -0.4 - Math.sin(a) * 3.0); sch.lookAt(0, 1.18, -0.4); return m; });
  const redner = [2, 6, 10];
  return { aktualisiere(t, cam, D, mk) {
    const un = mk[4] ?? D * 0.7;
    if (t < un - 0.12) {
      kamera(cam, t, D, { t: 0.4, P: [0, 3.0, 16], Z: [0, 4.6, -10] }, { t: un, P: [0.3, 2.9, 11.5], Z: [0.4, 6.0, -20] }, 60, { landen: true });
      auto.position.set(-5.2 + t * 1.35, 0, 1.0); palmen.forEach((p, i) => p.rotation.set(0.04 * Math.sin(t * 1.7 + i), 0, 0.05 * Math.sin(t * 1.3 + i * 2)));
      rauch.forEach((p, i) => { const q = (i * 0.0457 + t * 0.075) % 1, x = i % 2; p.position.set(-2 + x * 4.8 + q * 5 + Math.sin(i * 2.4 + t * 0.4) * (0.3 + q * 1.6), 2.3 + q * 17, -32 + zufall(i)); p.scale.setScalar(2 + q * 7); p.material.opacity = 0.62 * Math.min(1, q * 8) * (1 - q); });
      glut.forEach((g, i) => (g.material.opacity = 0.75 + 0.2 * Math.sin(t * 11 + i * 2) * Math.sin(t * 7)));
      return s;
    }
    kamera(cam, t, D, { t: un - 0.12, P: [0, 4.6, 9.4], Z: [0, 4.1, -2] }, { t: D, P: [0, 3.9, 7.6], Z: [0, 4.0, -2] }, 52, { abheben: true });
    rat.forEach((m, i) => { const r = redner.includes(i) ? 1 : 0; m.arme[1].rotation.z = 0.25 + r * 2.1 * glatt((t - un - 0.25 * redner.indexOf(i)) / 0.4); m.arme[0].rotation.x = m.arme[1].rotation.x = -0.7 * (1 - r); m.g.children[1].position.x = 0.012 * Math.sin(t * 5 + i); });
    return u;
  } };
} };

// ---------------------------------------------------------------- FINNLAND
export const finnland = { baueSzene(env) {
  const s = buehne(env, '#0c1838', [22, 90], { himmel: '#8fb6e8', boden: '#5a6a92', h: 0.8, farbe: '#b9ccff', d: 1.0, pos: [-9, 16, 8], radius: 18 });
  const schnee = M('#dfe9f7', { roughness: 0.95 });
  const bg = new THREE.PlaneGeometry(120, 110, 90, 90); bg.rotateX(-Math.PI / 2); { const p = bg.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, Math.sin(x * 0.21 + 1) * Math.cos(z * 0.17) * 0.8 + Math.max(0, Math.abs(x) - 5) * 0.16); } bg.computeVertexNormals(); } netz(s, bg, schnee, 0, 0, -30);
  const gruen = M('#1f4a3e'), stamm = M('#4a3322');
  for (let i = 0; i < 75; i++) { const q = i % 2 ? 1 : -1, x = q * (3.6 + zufall(i) * 15), z = 3 - zufall(i + 100) * 44, h = 2.6 + zufall(i + 40) * 3.4, y = Math.sin(x * 0.21 + 1) * Math.cos((z + 30) * 0.17) * 0.8 + Math.max(0, Math.abs(x) - 5) * 0.16; const g = new THREE.Group(); g.position.set(x, y, z); s.add(g); zyl(g, 0.1, 0.14, 0.8, stamm, 0, 0.3, 0, 8); for (let k = 0; k < 4; k++) { const r = (1 - k * 0.22) * h * 0.27, yy = 0.7 + k * h * 0.2; netz(g, new THREE.ConeGeometry(r, h * 0.34, 14), gruen, 0, yy, 0); netz(g, new THREE.ConeGeometry(r * 0.8, h * 0.2, 14), schnee, 0, yy + h * 0.08, 0); } }
  // Hütte
  const hu = new THREE.Group(); hu.position.set(-0.7, 0.45, -7); hu.rotation.y = 0.35; s.add(hu); const holz = M('#7a4b2a');
  for (let i = 0; i < 8; i++) { const b = zyl(hu, 0.15, 0.15, 3.4, i % 2 ? holz : M('#8a5833'), 0, 0.12 + i * 0.28, 1.2, 12); b.rotation.z = Math.PI / 2; } box(hu, 3.1, 2.3, 2.3, holz, 0, 1.15, 0);
  for (const q of [-1, 1]) { const d = box(hu, 3.9, 0.2, 2.1, schnee, 0, 2.8, 0.75 * q); d.rotation.x = 0.62 * q; } const gi = box(hu, 3.0, 1.1, 1.1, holz, 0, 2.35, 0); gi.rotation.x = Math.PI / 4; gi.scale.set(1, 1.1, 1.1);
  for (const x of [-0.95, 0.95]) { box(hu, 0.72, 0.72, 0.1, M('#f0e6d0'), x, 1.35, 1.36); box(hu, 0.58, 0.58, 0.1, L('#ffcc70'), x, 1.35, 1.39); box(hu, 0.04, 0.6, 0.12, M('#f0e6d0'), x, 1.35, 1.4); } box(hu, 0.6, 1.3, 0.1, M('#3f5f6e'), 0, 0.7, 1.37); box(hu, 0.4, 1.0, 0.4, M('#8b8b90'), 0.9, 3.3, -0.3);
  const wl = new THREE.PointLight('#ffb45e', 22, 9, 1.8); wl.position.set(0, 1.4, -4.6); s.add(wl);
  const rk = [...Array(14)].map(() => { const p = new THREE.Sprite(new THREE.SpriteMaterial({ map: kreis, color: '#b9c4dc', transparent: true, depthWrite: false })); s.add(p); return p; });
  // Polarlicht
  const pl = [0, 1, 2].map((i) => { const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, o: { value: i * 2.1 } }, vertexShader: 'varying vec2 u;uniform float t,o;void main(){u=uv;vec3 p=position;p.z+=sin(p.x*.09+t*.5+o)*6.;p.y+=sin(p.x*.06+o)*3.;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}', fragmentShader: 'varying vec2 u;uniform float t,o;void main(){float r=.55+.45*sin(u.x*60.+sin(u.x*23.+t)*3.+o);float a=smoothstep(0.,.12,u.y)*pow(1.-u.y,1.6)*r*smoothstep(0.,.2,u.x)*smoothstep(1.,.8,u.x);gl_FragColor=vec4(mix(vec3(.1,.95,.55),vec3(.35,.3,.95),u.y)*a*.6,1.);}' }); const p = new THREE.Mesh(new THREE.PlaneGeometry(110, 22, 90, 1), m); p.position.set(0, 24 + i * 5, -62 - i * 5); s.add(p); return m; });
  const st = wolke(420, kreis, 1500); st.start(); for (let i = 0; i < 420; i++) { const a = zufall(i) * 6.28, e = 0.1 + zufall(i + 900) * 1.2; st.setz(Math.cos(a) * Math.cos(e) * 150, Math.sin(e) * 150, Math.sin(a) * Math.cos(e) * 150, 0.4 + zufall(i + 50) * 0.7, 0.85, 0.9, 1, 0.8); } st.fertig(); s.add(st);
  const fl = wolke(1200, kreis, 1500); s.add(fl);
  // Marschflugkörper
  const ra = new THREE.Group(); s.add(ra); const rm = M('#c9ced6', { metalness: 0.4, roughness: 0.4 }); const rr = zyl(ra, 0.22, 0.22, 3.0, rm, 0, 0, 0); rr.rotation.z = Math.PI / 2; const rn = netz(ra, new THREE.SphereGeometry(0.22, 20, 12), rm, 1.5, 0, 0); rn.scale.x = 2.2; box(ra, 0.5, 0.05, 2.6, rm, 0, 0, 0); box(ra, 0.4, 0.8, 0.05, rm, -1.35, 0.3, 0); box(ra, 0.4, 0.05, 1.0, rm, -1.35, 0, 0);
  const fu = wolke(1500, kreis, 1500); s.add(fu); const bl = new THREE.PointLight('#ffc27a', 0, 60, 1); s.add(bl);

  // ---- Telefon
  const u = buehne(env, '#131c30', null, { himmel: '#ffe2b8', boden: '#2a1a10', h: 0.55, farbe: '#ffd29a', d: 2.0, pos: [-5, 9, 7], radius: 7, env: 0.6 });
  const pl2 = box(u, 14, 0.3, 7, M('#6b3d1d', { roughness: 0.3, envMapIntensity: 0.8 }), 0, -0.15, 0); box(u, 22, 14, 0.3, M('#2b3b52'), 0, 5, -5);
  box(u, 4.6, 5.4, 0.2, M('#e8dfc9'), 0, 4.6, -4.8); const fe = tafel(4.1, 4.9, 512, (g, w, h) => { const k = g.createLinearGradient(0, 0, 0, h); k.addColorStop(0, '#0b1636'); k.addColorStop(0.5, '#1f6a63'); k.addColorStop(0.8, '#27406e'); g.fillStyle = k; g.fillRect(0, 0, w, h); g.fillStyle = '#dfe9f7'; g.beginPath(); g.ellipse(w / 2, h * 1.02, w * 0.8, h * 0.2, 0, 0, 7); g.fill(); g.fillStyle = '#17392f'; for (let i = 0; i < 7; i++) { const x = (i + 0.5) * w / 7, b = 46 + zufall(i) * 20, y = h * 0.87; for (let k = 0; k < 3; k++) { g.beginPath(); g.moveTo(x - b / (1 + k * 0.4), y - k * 48); g.lineTo(x + b / (1 + k * 0.4), y - k * 48); g.lineTo(x, y - 90 - k * 48); g.fill(); } } }); fe.position.set(0, 4.6, -4.65); u.add(fe); box(u, 0.12, 5, 0.1, M('#e8dfc9'), 0, 4.6, -4.6); box(u, 4.2, 0.12, 0.1, M('#e8dfc9'), 0, 4.8, -4.6);
  const te = new THREE.Group(); u.add(te); const ba = M('#5f9c8c', { roughness: 0.22, envMapIntensity: 1 }), gold = M('#c99a45', { metalness: 1, roughness: 0.25, envMapIntensity: 1.4 });
  const ko = netz(te, new THREE.CylinderGeometry(0.85, 1.55, 1.15, 4, 6), ba, 0, 0.62, 0); ko.rotation.y = Math.PI / 4; ko.scale.set(1, 1, 0.85); box(te, 2.4, 0.12, 2.0, gold, 0, 0.07, 0);
  const sr = Math.atan2(0.42, 1.15), ws = new THREE.Group(); ws.position.set(0, 0.62, 0.8); ws.rotation.x = -sr - 0.12; te.add(ws); const s1 = zyl(ws, 0.56, 0.6, 0.1, gold, 0, 0, 0.06, 48); s1.rotation.x = Math.PI / 2; const sch = new THREE.Group(); sch.position.z = 0.13; ws.add(sch); const s2 = zyl(sch, 0.52, 0.52, 0.05, ba, 0, 0, 0, 48); s2.rotation.x = Math.PI / 2; for (let i = 0; i < 10; i++) { const a = i * 0.52 + 0.4, l = zyl(sch, 0.075, 0.075, 0.03, M('#2a2018'), Math.cos(a) * 0.38, Math.sin(a) * 0.38, 0.025, 20); l.rotation.x = Math.PI / 2; } const s3 = zyl(sch, 0.2, 0.2, 0.07, gold, 0, 0, 0.01, 32); s3.rotation.x = Math.PI / 2;
  for (const x of [-0.5, 0.5]) box(te, 0.14, 0.34, 0.5, gold, x, 1.3, 0);
  const ho = new THREE.Group(); te.add(ho); netz(ho, new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(-1.15, -0.1, 0), V(-0.85, 0.18, 0), V(0, 0.26, 0), V(0.85, 0.18, 0), V(1.15, -0.1, 0)]), 40, 0.15, 16), ba); for (const x of [-1.2, 1.2]) { const m = zyl(ho, 0.24, 0.34, 0.3, ba, x, -0.2, 0); m.rotation.z = x < 0 ? -0.25 : 0.25; }
  const wellen = [0, 1, 2].flatMap((i) => [-1, 1].map((q) => { const r = netz(u, new THREE.TorusGeometry(1, 0.035, 8, 32, 0.9), L('#ffe3a6'), 0, 1.6, 0.3); r.rotation.z = q > 0 ? -0.45 : Math.PI - 0.45; r.castShadow = false; r.material.transparent = true; r.userData = { i }; return r; }));
  // Schraubenschlüssel + Zahnrad für "technischer Defekt"
  const zr = new THREE.Group(); u.add(zr); const zs = new THREE.Shape(); for (let i = 0; i < 40; i++) { const a = (i / 40) * 6.2832, r = i % 4 < 2 ? 0.72 : 0.55; i ? zs.lineTo(Math.cos(a) * r, Math.sin(a) * r) : zs.moveTo(r, 0); } const lo = new THREE.Path(); lo.absarc(0, 0, 0.24, 0, 7); zs.holes.push(lo); const zg = new THREE.ExtrudeGeometry(zs, { depth: 0.18, bevelSize: 0.03, bevelThickness: 0.03 }); const za = netz(zr, zg, M('#9fb2c4', { metalness: 0.8, roughness: 0.35, envMapIntensity: 1.3 }), -0.45, 0, 0), zb = netz(zr, zg, gold, 0.72, 0.62, 0); zb.scale.setScalar(0.72);
  return { aktualisiere(t, cam, D, mk) {
    const ruf = mk[2] ?? D * 0.5, def = mk[3] ?? D * 0.8, kn = (mk[1] ?? 1) + 2.85;
    if (t < ruf - 0.1) {
      kamera(cam, t, D, { t: 0.4, P: [0, 2.6, 6.5], Z: [0, 6.0, -14] }, { t: ruf, P: [0.4, 2.3, 3.6], Z: [0.2, 7.0, -14] }, 56, { landen: true });
      pl.forEach((m) => (m.uniforms.t.value = t));
      const f = t - kn, ort = (q) => V(-11 + (q + 2.6) * 4.6, 13.2 - (q + 2.6) * 0.5, -18); ra.position.copy(ort(Math.min(f, 0))); ra.rotation.z = -0.1; ra.visible = f < 0;
      fu.start(); for (let i = 0; i < 90; i++) { const a = f - i * 0.022, l = 1 - i / 90; if (a > 0) continue; const p = ort(a); fu.setz(p.x - 1.7, p.y + 0.15 + (zufall(i) - 0.5) * i * 0.006, p.z, 0.5 + i * 0.012, 0.75, 0.8, 0.95, 0.32 * l * (f > 0 ? kl(1 - f / 1.2) : 1)); } if (f < 0) { const p = ort(f); fu.setz(p.x - 1.7, p.y + 0.15, p.z, 1.1, 1, 0.75, 0.4, 0.9); }
      if (f > 0) { const p = ort(0); fu.setz(p.x, p.y, p.z, 9 * Math.exp(-f * 3) + 1, 1, 0.85, 0.6, Math.exp(-f * 4.5)); for (let i = 0; i < 110; i++) { const a = zufall(i) * 6.283, v = (0.5 + zufall(i + 7) * 2.6) * (1 - Math.exp(-f * 3)); fu.setz(p.x + Math.cos(a) * v, p.y + Math.sin(a) * v - f * f * 1.6, p.z, 0.26, 1, 0.72, 0.35, kl(1 - f / 1.3) * 0.9); } bl.position.copy(p); } fu.fertig(); bl.intensity = f > 0 ? 260 * Math.exp(-f * 4) : 0;
      fl.start(); for (let i = 0; i < 700; i++) { const y = 11 - ((zufall(i) * 11 + t * (0.7 + zufall(i + 3) * 0.6)) % 11); fl.setz(-7 + zufall(i + 11) * 14 + Math.sin(t + i) * 0.25, y, 4 - zufall(i + 23) * 17, 0.055, 0.85, 0.92, 1, 0.75); } fl.fertig();
      rk.forEach((p, i) => { const q = (i / 14 + t * 0.12) % 1; p.position.set(0.05 + q * 1.2, 4.4 + q * 3.4, -7.4); p.scale.setScalar(0.35 + q * 1.4); p.material.opacity = 0.35 * Math.min(1, q * 6) * (1 - q); });
      return s;
    }
    const v = t - ruf, ab = glatt((v - 0.95) / 0.35), kl2 = v < 0.95 ? 1 : 0;
    kamera(cam, t, D, { t: ruf - 0.1, P: [0, 3.3, 8.6], Z: [0, 2.9, 0] }, { t: D, P: [0.5, 3.1, 7.6], Z: [0, 2.95, 0] }, 47, { abheben: true });
    te.rotation.z = 0.025 * Math.sin(t * 70) * kl2; ho.position.set(0, 1.62 + ab * 0.95 + kl2 * 0.05 * Math.abs(Math.sin(t * 45)), ab * 0.35); ho.rotation.set(0.15 * ab, 0, 0.28 * ab + 0.03 * Math.sin(t * 3) * ab);
    wellen.forEach((r) => { const q = (v * 1.8 + r.userData.i / 3) % 1; r.scale.setScalar(1.5 + q * 0.9); r.material.opacity = kl2 * (1 - q); r.visible = kl2 > 0; });
    const z = feder((t - def + 0.1) / 0.35); zr.visible = z > 0; zr.scale.setScalar(Math.max(0.001, z * 0.72)); zr.position.set(-0.05, 3.72, 0.2); const ruck = Math.sin(t * 6) > 0.2 ? Math.sin(t * 40) * 0.05 : 0; za.rotation.z = t * 0.9 + ruck; zb.rotation.z = -t * 1.25 - ruck;
    return u;
  } };
} };

// ---------------------------------------------------------------- DEUTSCHLAND
export const deutschland = { baueSzene(env) {
  const licht = { himmel: '#ffe9c8', boden: '#5b4a3a', h: 0.8, farbe: '#ffe0b0', d: 2.0, pos: [-6, 12, 9], radius: 10, env: 0.5 };
  // ---- Mindestlohn: Münzstapel
  const s = buehne(env, '#27384a', null, licht); box(s, 40, 0.2, 30, M('#4a5a64'), 0, -0.1, 0); box(s, 40, 20, 0.3, M('#31475c'), 0, 9, -6);
  for (let i = 0; i < 7; i++) { const x = -7.5 + i * 2.5, h = 3 + zufall(i + 3) * 2.4; box(s, 2.2, h, 1, M(['#c9a86a', '#7f95a3', '#b98d62', '#8fa287'][i % 4]), x, h / 2, -5); const d = netz(s, new THREE.ConeGeometry(1.65, 1.3, 4), M('#5b4034'), x, h + 0.6, -5); d.rotation.y = Math.PI / 4; d.scale.z = 0.5; for (let e = 0; e < Math.floor(h / 1.2); e++) for (const q of [-0.5, 0.5]) box(s, 0.45, 0.6, 0.05, zufall(i * 9 + e + q) > 0.35 ? L('#ffd58a') : M('#33434f'), x + q, 0.9 + e * 1.15, -4.47); }
  const gold = M('#e0aa3c', { metalness: 0.95, roughness: 0.28, envMapIntensity: 1.5 }), mg = new THREE.CylinderGeometry(0.62, 0.62, 0.17, 48), rg = new THREE.TorusGeometry(0.55, 0.035, 10, 48);
  const muenze = (x, i) => { const g = new THREE.Group(); s.add(g); netz(g, mg, gold); const r = netz(g, rg, gold, 0, 0.09, 0); r.rotation.x = Math.PI / 2; g.userData = { x: x + (zufall(i + x) - 0.5) * 0.09, y: 0.1 + i * 0.19, i }; return g; };
  const alt = [...Array(9)].map((_, i) => muenze(-1.15, i)), neu = [...Array(13)].map((_, i) => muenze(1.15, i));
  const schild = (z, t, col) => { const m = tafel(1.75, 0.95, 560, (g, w, h) => { g.fillStyle = col; g.beginPath(); g.roundRect(6, 6, w - 12, h - 12, 44); g.fill(); schrift(g, t, w / 2, h * 0.53, 118, col === '#f3ead6' ? '#2b2118' : '#fff'); }); z.add(m); return m; };
  const p1 = schild(s, '13,90', '#6d7a84'), p2 = schild(s, '14,60', '#2f8a5b');
  const leute = [mensch(s, -2.35, 0, 1.0, 1.1, '#3f6f8f', '#e8b490', '#e0b23c'), mensch(s, 2.4, 0, 0.9, 1.05, '#f0ece2', '#8a5a3c', '#f3efe4'), mensch(s, 0, 0, 1.7, 0.95, '#4c7a5d', '#f0c0a0', '#8d79b8')];
  // ---- Tankstelle
  const u = buehne(env, '#1c2c44', [20, 60], { ...licht, h: 0.7, d: 1.5 }); box(u, 60, 0.2, 50, M('#4b5158'), 0, -0.1, 0);
  const hi = tafel(90, 45, 256, (g, w, h) => { const k = g.createLinearGradient(0, 0, 0, h); k.addColorStop(0, '#16233f'); k.addColorStop(1, '#8a7a86'); g.fillStyle = k; g.fillRect(0, 0, w, h); }); hi.position.set(0, 18, -28); hi.material.fog = false; u.add(hi);
  const weiss = M('#eee8da'), blau = M('#2c6f9c'), dunkel = M('#23272c');
  box(u, 9.5, 0.7, 5, weiss, 0, 5.6, -3.4); box(u, 9.6, 0.28, 5.1, blau, 0, 5.45, -3.4); for (const x of [-3.9, 3.9]) zyl(u, 0.17, 0.17, 5.3, weiss, x, 2.6, -3.4); for (const x of [-2.6, 0, 2.6]) box(u, 1.6, 0.04, 0.5, L('#fff3d6'), x, 5.28, -2.4);
  box(u, 6.5, 2.7, 2, M('#d5c6a5'), 0, 1.35, -7.4); box(u, 5.4, 1.6, 0.1, L('#ffdf9e'), 0, 1.35, -6.36); for (let i = -2; i < 3; i++) box(u, 0.08, 1.6, 0.14, weiss, i * 1.1, 1.35, -6.34);
  box(u, 3.4, 0.25, 1.7, M('#a9a398'), 0, 0.12, 0);
  const ps = new THREE.Group(); ps.position.y = 0.25; u.add(ps); box(ps, 1.35, 2.3, 0.8, weiss, 0, 1.15, 0); box(ps, 1.4, 0.4, 0.84, blau, 0, 2.2, 0); box(ps, 1.05, 0.62, 0.05, dunkel, 0, 1.6, 0.41);
  const anz = tafel(1.0, 0.56, 420, (g, w, h) => { g.fillStyle = '#10181c'; g.fillRect(0, 0, w, h); schrift(g, '?,?? €', w / 2, h * 0.53, 92, '#ffd873'); }); anz.position.set(0, 1.6, 0.445); ps.add(anz);
  for (const [x, c] of [[-0.3, '#2f8a5b'], [0, '#e0b23c'], [0.3, '#23272c']]) { box(ps, 0.17, 0.42, 0.12, M(c), x, 0.95, 0.46); } const sl = netz(ps, new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(0.7, 1.9, 0), V(1.15, 1.5, 0.1), V(1.1, 0.4, 0.2), V(0.85, 0.5, 0.3), V(0.7, 1.0, 0.25)]), 40, 0.05, 10), dunkel);
  const rab = tafel(2.3, 1.05, 700, (g, w, h) => { g.fillStyle = '#e0b23c'; g.beginPath(); g.roundRect(6, 6, w - 12, h - 12, 36); g.fill(); schrift(g, 'TANK-', w / 2, h * 0.3, 104, '#2b2118'); schrift(g, 'RABATT', w / 2, h * 0.7, 104, '#2b2118'); }); const rg2 = new THREE.Group(); rg2.add(rab); rab.position.set(1.15, -0.5, 0); u.add(rg2);
  // Topfdeckel = Preisdeckel
  const de = new THREE.Group(); u.add(de); const st = M('#c8d0d6', { metalness: 0.95, roughness: 0.22, envMapIntensity: 1.6, side: THREE.DoubleSide }); netz(de, new THREE.LatheGeometry([[1.36, 0], [1.4, 0.05], [1.3, 0.12], [1.0, 0.3], [0.55, 0.44], [0.12, 0.49], [0, 0.49]].map((p) => new THREE.Vector2(...p)), 64), st); zyl(de, 0.07, 0.1, 0.18, st, 0, 0.57, 0); kug(de, 0.19, dunkel, 0, 0.75, 0);
  // Auto
  const au = new THREE.Group(); au.position.set(-2.6, 0, 1.2); au.rotation.y = 0.5; u.add(au); const la = M('#d8a13a', { roughness: 0.2, envMapIntensity: 1.3 }); const k1 = netz(au, new THREE.CapsuleGeometry(0.42, 1.5, 10, 24), la, 0, 0.62, 0); k1.rotation.z = Math.PI / 2; k1.scale.z = 1.35; const k2 = netz(au, new THREE.CapsuleGeometry(0.42, 0.45, 10, 24), la, -0.1, 1.05, 0); k2.rotation.z = Math.PI / 2; k2.scale.z = 1.15; box(au, 1.0, 0.32, 0.98, M('#1c2a35', { roughness: 0.08, envMapIntensity: 1.3 }), -0.1, 1.12, 0); for (const x of [-0.7, 0.7]) for (const z of [-0.5, 0.5]) { const r = zyl(au, 0.29, 0.29, 0.18, dunkel, x, 0.29, z); r.rotation.x = Math.PI / 2; const c = zyl(au, 0.14, 0.14, 0.2, st, x, 0.29, z); c.rotation.x = Math.PI / 2; } for (const z of [-0.33, 0.33]) kug(au, 0.1, L('#fff3c8'), 1.14, 0.68, z);
  const fahrer = mensch(u, 2.0, 0, 1.3, 1.15, '#41637f', '#e8b490', '#4c5a41');
  return { aktualisiere(t, cam, D, mk) {
    const lohn = (mk[1] ?? 0.6), tank = mk[2] ?? D * 0.45, deck = mk[3] ?? D * 0.7;
    if (t < tank - 0.1) {
      kamera(cam, t, D, { t: 0.4, P: [0, 3.2, 10.6], Z: [0, 2.9, 0] }, { t: tank, P: [0, 2.7, 8.9], Z: [0, 2.9, 0] }, 52, { landen: true });
      alt.forEach((m) => m.position.set(m.userData.x, m.userData.y, 0)); neu.forEach((m) => { const { x, y, i } = m.userData, q = kl((t - lohn - 0.2 - i * 0.12) / 0.3); m.visible = q > 0; m.position.set(x, y + 5 * (1 - q * q), 0); m.rotation.x = 0.7 * (1 - q); });
      p1.position.set(-1.15, 2.45, 0.35); const hoch = Math.min(13, Math.max(0, (t - lohn) / 0.12)), z = feder((t - lohn - 1.75) / 0.3); p2.position.set(1.15, 3.2, 0.35); p2.scale.setScalar(Math.max(0.001, z * 1.1)); p2.visible = z > 0;
      const j = glatt((t - lohn - 1.7) / 0.3); leute.forEach((m, i) => { m.g.position.y = 0.32 * j * Math.abs(Math.sin(t * 7 + i)); m.arme.forEach((a, k) => (a.rotation.z = (k ? 1 : -1) * (0.25 + 2.4 * j))); });
      return s;
    }
    kamera(cam, t, D, { t: tank - 0.1, P: [0.3, 2.7, 8.6], Z: [0, 3.0, 0] }, { t: D, P: [-0.2, 2.5, 7.6], Z: [0, 3.0, 0] }, 50, { abheben: true });
    const f = t - tank - 0.75, sw = f > 0 ? Math.min(1.35, 1.35 * feder(f / 0.45)) : 0, fall = Math.max(0, f - 0.85); rg2.position.set(-1.15, 4.35 - 7 * fall * fall, 0.75); rg2.rotation.z = -sw; rg2.visible = rg2.position.y > -3;
    const q = kl((t - deck - 0.35) / 0.55), h = 1 - q * q * (3 - 2 * q) + 0.05 * Math.sin(kl((t - deck - 0.9) / 0.4) * 9) * (1 - kl((t - deck - 0.9) / 0.4)); de.position.set(0, 2.68 + h * 4.5, 0); de.rotation.z = 0.25 * h; de.visible = t > deck; ps.scale.y = 1 - 0.05 * Math.sin(kl((t - deck - 0.88) / 0.3) * Math.PI);
    fahrer.arme[1].rotation.z = 0.25 + 2.2 * glatt((t - tank - 0.9) / 0.25); fahrer.g.rotation.y = -0.35;
    return u;
  } };
} };
