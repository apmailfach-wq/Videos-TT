// 3D globe for the news studio. Globe model from the "Omas Globus" series (globus.js), set into our blue studio.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { baueGlobus } from './globus.js';
const W = 1080, H = 1320, V = (...a) => new THREE.Vector3(...a);
const cl = (x) => Math.min(1, Math.max(0, x)), glatt = (x) => { x = cl(x); return x * x * x * (x * (x * 6 - 15) + 10); };
let r, sz, cam, G, C;
window.bereit = async (clips, basis) => {
  C = clips; r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(W, H, false);
  r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.08;
  sz = new THREE.Scene(); sz.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), 0.04).texture; sz.environmentIntensity = 0.55;
  cam = new THREE.PerspectiveCamera(35, W / H, 0.05, 60);
  const c = document.createElement('canvas'); c.width = 1024; c.height = 1024; const g = c.getContext('2d');
  const v = g.createRadialGradient(512, 470, 40, 512, 470, 640); v.addColorStop(0, '#2f5fa8'); v.addColorStop(0.5, '#173563'); v.addColorStop(1, '#0a1733'); g.fillStyle = v; g.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 17; i++) { g.fillStyle = 'rgba(0,0,0,.28)'; g.fillRect(i * 64, 0, 3, 1024); g.fillStyle = 'rgba(255,255,255,.05)'; g.fillRect(i * 64 + 3, 0, 2, 1024); }
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace;
  const wand = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), new THREE.MeshBasicMaterial({ map: tx, toneMapped: false })); wand.position.set(0, 0.2, -4); sz.add(wand);
  const w = document.createElement('canvas'); w.width = w.height = 1024; const h = w.getContext('2d'); h.fillStyle = '#8a5a36'; h.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 260; i++) { const y = (i * 397) % 1024; h.fillStyle = `rgba(${i % 2 ? '60,32,14' : '214,160,108'},${0.05 + (i % 7) * 0.012})`; h.fillRect(0, y, 1024, 1 + (i % 5)); }
  const ht = new THREE.CanvasTexture(w); ht.colorSpace = THREE.SRGBColorSpace;
  const tisch = new THREE.Mesh(new THREE.CylinderGeometry(3.6, 3.6, 0.16, 96), new THREE.MeshStandardMaterial({ map: ht, roughness: 0.38 })); tisch.position.set(0, -1.83, -0.2); tisch.receiveShadow = true; sz.add(tisch);
  const s = new THREE.DirectionalLight('#fff1dc', 2.6); s.position.set(-2.6, 4.2, 4.4); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); s.shadow.radius = 6; Object.assign(s.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3 }); sz.add(s);
  const b = new THREE.DirectionalLight('#6fb2ff', 1.6); b.position.set(3.5, 1.5, -1.5); sz.add(b);
  G = await baueGlobus(clips.map((x) => ({ land: x.land, fokus: x.fokus })), basis); sz.add(G.ganz);
  const e = new Image(); return true;
};
/** clip i at local time t: spins, stops at tack, land lights up, camera pushes in calmly. */
window.bild = (i, t) => {
  const k = C[i], L = G.laender[i]; G.laender.forEach((l, j) => (l.gr.visible = j === i));
  const u = cl(t / k.tack); G.dreh.rotation.y = L.thetaStop - k.weg * Math.pow(1 - u, 2.4);
  const p = t - k.tack; L.rot(k.meer ? 0 : cl((p + 0.12) / 0.25), 1 + (k.pop - 1) * glatt((p + 0.1) / 0.45), Math.max(0, p), k.meer ? 0 : cl((p + 0.12) / 0.2) * (1 - glatt((p - 1.2) / 0.8)));
  const von = V(0, 0.5, 7.3), blick = V(0, k.hoch ?? 0.42, 0), dr = G.dreh.rotation.y; G.dreh.rotation.y = L.thetaStop; const f = L.fokusWelt(); G.dreh.rotation.y = dr;
  const s = glatt((t - k.fahrt[0]) / (k.fahrt[1] - k.fahrt[0])) * k.nah, d = von.clone().sub(f), l0 = d.length(), l = l0 * Math.pow(0.045 / l0, s);
  const dir = d.normalize().lerp(f.clone().normalize(), glatt(s * 1.6)).normalize();
  cam.position.copy(f).addScaledVector(dir, l); cam.lookAt(blick.lerp(f, glatt(cl(s * 3.2)))); cam.near = l * 0.1; cam.far = l + 30; cam.updateProjectionMatrix();
  G.ganz.updateMatrixWorld(true); r.render(sz, cam); return r.domElement.toDataURL('image/jpeg', 0.93).slice(23);
};
