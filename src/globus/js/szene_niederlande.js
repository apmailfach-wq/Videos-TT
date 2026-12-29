// Gezeichnete Szene: Gracht in Amsterdam. Erst Feuerwerk, dann Stille, dann Wunderkerzen.
import * as THREE from 'three';
import { FEUERWERK, SCHLUSS } from './feuerwerk.js';
const V = (...a) => new THREE.Vector3(...a);
const kl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const glatt = (x) => { x = kl(x); return x * x * (3 - 2 * x); };
export const zufall = (n) => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };

const punktMat = (tex, px) => new THREE.ShaderMaterial({
  uniforms: { map: { value: tex }, h: { value: px } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  vertexShader: 'attribute float gr;attribute vec4 fa;varying vec4 c;uniform float h;void main(){c=fa;vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=min(90.,gr*h/max(.1,-p.z));}',
  fragmentShader: 'uniform sampler2D map;varying vec4 c;void main(){float a=texture2D(map,gl_PointCoord).a;gl_FragColor=vec4(c.rgb*c.a*a,1.);}',
});
export function wolke(n, tex, px) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  g.setAttribute('gr', new THREE.BufferAttribute(new Float32Array(n), 1));
  g.setAttribute('fa', new THREE.BufferAttribute(new Float32Array(n * 4), 4));
  const p = new THREE.Points(g, punktMat(tex, px)); p.frustumCulled = false;
  let i = 0;
  p.start = () => { i = 0; };
  p.setz = (x, y, z, gr, r, gg, b, a) => { if (i >= n) return; g.attributes.position.setXYZ(i, x, y, z); g.attributes.gr.setX(i, gr); g.attributes.fa.setXYZW(i, r, gg, b, a); i++; };
  p.fertig = () => { g.setDrawRange(0, i); for (const a of Object.values(g.attributes)) a.needsUpdate = true; };
  return p;
}

export function baueSzene() {
  const sc = new THREE.Scene();
  const nacht = new THREE.Color('#0d1430'); sc.background = nacht; sc.fog = new THREE.Fog('#141c3c', 18, 75);
  const kreis = document.createElement('canvas'); kreis.width = kreis.height = 64;
  { const g = kreis.getContext('2d'), k = g.createRadialGradient(32, 32, 0, 32, 32, 32); k.addColorStop(0, '#fff'); k.addColorStop(0.25, 'rgba(255,255,255,.8)'); k.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = k; g.fillRect(0, 0, 64, 64); }
  const tex = new THREE.CanvasTexture(kreis);

  const stadt = new THREE.Group();
  const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.85, side: THREE.DoubleSide, ...o });
  const rahmen = M('#e9e0cc'), fensterAn = [], tuer = M('#20352f'), stein = M('#5d5148'), dunkel = M('#1b1a20');
  const box = (p, w, h, d, m, x, y, z) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); p.add(b); return b; };
  const HAUS = ['#8a6a45', '#4f5d63', '#a5884f', '#6d5a4a', '#3f5350', '#b59b6c', '#5a4a3e', '#7b7f72'];
  // Grachtenhäuser mit Treppen-, Hals- und Glockengiebel
  const giebel = [
    (s, w, h) => { const n = 4, q = w / 2 / n; for (let i = 0; i < n; i++) { s.lineTo(w / 2 - i * q, h + i * 0.42); s.lineTo(w / 2 - i * q, h + (i + 1) * 0.42); } for (let i = n - 1; i >= 0; i--) { s.lineTo(-w / 2 + i * q, h + (i + 1) * 0.42); s.lineTo(-w / 2 + i * q, h + i * 0.42); } },
    (s, w, h) => { s.lineTo(w / 2, h); s.quadraticCurveTo(w * 0.22, h + 0.2, w * 0.22, h + 1.3); s.quadraticCurveTo(0, h + 1.9, -w * 0.22, h + 1.3); s.quadraticCurveTo(-w * 0.22, h + 0.2, -w / 2, h); },
    (s, w, h) => { s.lineTo(w / 2, h); s.bezierCurveTo(w / 2, h + 0.9, w * 0.18, h + 0.6, w * 0.16, h + 1.5); s.lineTo(-w * 0.16, h + 1.5); s.bezierCurveTo(-w * 0.18, h + 0.6, -w / 2, h + 0.9, -w / 2, h); },
  ];
  let nr = 0;
  const haus = (w, h) => {
    const g = new THREE.Group(), n = nr++;
    const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); giebel[n % 3](s, w, h); s.closePath();
    const front = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 0.25, bevelEnabled: false }), M(HAUS[(n * 3) % 8])); g.add(front);
    const rf = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 0.1, bevelEnabled: false }), rahmen); rf.scale.set(1.05, 1.02, 1); rf.position.z = -0.0; rf.position.z = 0.05; g.add(rf);
    box(g, w * 0.98, h, 3, M(HAUS[(n * 3) % 8]), 0, h / 2, -1.5);
    const dach = new THREE.Mesh(new THREE.ConeGeometry(w * 0.7, 1.3, 4), dunkel); dach.rotation.y = Math.PI / 4; dach.scale.z = 1.8; dach.position.set(0, h + 0.6, -1.7); g.add(dach);
    const et = Math.floor((h - 1.5) / 1.25);
    for (let e = 0; e < et; e++) for (const q of [-1, 0, 1]) {
      const x = q * w * 0.3, y = 2.15 + e * 1.25;
      box(g, w * 0.23, 0.92, 0.06, rahmen, x, y, 0.27);
      const m = new THREE.MeshBasicMaterial({ color: '#141a2c' }); m.userData = { an: zufall(n * 31 + e * 7 + q) > 0.3, w: zufall(n + e * 3 + q * 5) };
      fensterAn.push(m); box(g, w * 0.18, 0.8, 0.06, m, x, y, 0.3); box(g, 0.035, 0.8, 0.08, rahmen, x, y, 0.31); box(g, w * 0.18, 0.035, 0.08, rahmen, x, y + 0.1, 0.31);
    }
    box(g, w * 0.26, 1.15, 0.08, tuer, w * 0.28, 0.6, 0.28); box(g, w * 0.34, 0.1, 0.5, stein, w * 0.28, 0.05, 0.4);
    for (const x of [-0.28, 0]) { const m = new THREE.MeshBasicMaterial({ color: '#141a2c' }); m.userData = { an: true, w: 0.5 }; fensterAn.push(m); box(g, w * 0.24, 0.85, 0.06, rahmen, x * w, 0.78, 0.27); box(g, w * 0.19, 0.73, 0.06, m, x * w, 0.78, 0.3); }
    const m = new THREE.MeshBasicMaterial({ color: '#141a2c' }); m.userData = { an: n % 2 === 0, w: 0.3 }; fensterAn.push(m); box(g, 0.34, 0.5, 0.05, m, 0, h + 0.45, 0.28);
    box(g, 0.07, 0.07, 0.7, dunkel, 0, h + 0.95, 0.5);
    return g;
  };
  for (const q of [-1, 1]) {
    let z = 9;
    while (z > -34) { const w = 1.9 + zufall(nr * 5 + 3) * 0.9, g = haus(w, 4.3 + zufall(nr * 9 + 1) * 2.2); g.position.set(q * 5.9, 0.7, z - w / 2); g.rotation.y = -q * Math.PI / 2; stadt.add(g); z -= w + 0.06; }
    box(stadt, 2.4, 1.2, 60, stein, q * 4.9, 0.1, -13); box(stadt, 0.25, 0.16, 60, M('#8d8171'), q * 3.75, 0.74, -13);
    for (let i = 0; i < 9; i++) {   // Laternen
      const x = q * 4.0, zz = 6 - i * 4.6; box(stadt, 0.07, 1.7, 0.07, dunkel, x, 1.55, zz);
      const l = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.1, 0.3, 6), new THREE.MeshBasicMaterial({ color: '#ffd68a', toneMapped: false })); l.position.set(x, 2.5, zz); stadt.add(l);
    }
    for (let i = 0; i < 6; i++) {   // Boote
      const b = new THREE.Group(); b.position.set(q * 3.0, 0, 3 - i * 6 - (q > 0 ? 2.5 : 0)); stadt.add(b);
      const sh = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 12, 0, 7, Math.PI / 2, Math.PI / 2), M(['#2f5a55', '#c9b68c', '#39506e'][i % 3])); sh.scale.set(0.5, 0.42, 1.6); sh.position.y = 0.28; b.add(sh);
      box(b, 0.62, 0.35, 1.2, M('#d9cdb0'), 0, 0.42, -0.2);
    }
  }
  // Brücke
  const br = new THREE.Group(); br.position.z = -5; stadt.add(br);
  const bs = new THREE.Shape(); bs.moveTo(-4.4, -0.5); bs.lineTo(-4.4, 0.75); bs.quadraticCurveTo(0, 2.0, 4.4, 0.75); bs.lineTo(4.4, -0.5); bs.lineTo(2.7, -0.5); bs.absellipse(0, -0.5, 2.7, 1.55, 0, Math.PI, false); bs.closePath();
  const bk = new THREE.Mesh(new THREE.ExtrudeGeometry(bs, { depth: 1.8, bevelEnabled: false, curveSegments: 40 }), M('#7b6250')); bk.position.z = -0.9; br.add(bk);
  const bogen = (x) => 0.75 + 0.625 * (1 - (x / 4.4) ** 2);
  for (let i = -10; i <= 10; i++) { const x = i * 0.42; box(br, 0.05, 0.6, 0.05, dunkel, x, bogen(x) + 0.3, 0.82); }
  const gel = new THREE.CatmullRomCurve3([...Array(13)].map((_, i) => { const x = -4.4 + i * 8.8 / 12; return V(x, bogen(x) + 0.62, 0.82); }));
  br.add(new THREE.Mesh(new THREE.TubeGeometry(gel, 40, 0.045, 8), dunkel));
  // Lichterkette unter dem Bogen
  const lk = new THREE.MeshBasicMaterial({ color: '#ffe0a0', toneMapped: false });
  for (let i = 0; i <= 26; i++) { const a = (i / 26) * Math.PI, l = new THREE.Mesh(new THREE.SphereGeometry(0.045, 8, 6), lk); l.position.set(Math.cos(a) * 2.78, -0.5 + Math.sin(a) * 1.63, 0.95); br.add(l); }
  // Leute auf der Brücke
  const leute = [[-1.75, 0.95, '#3f6f8f', '#e0a884'], [-1.05, 0.72, '#d8a33e', '#8a5a3c'], [-0.2, 1.05, '#4c7a5d', '#f0c0a0'], [0.65, 0.98, '#8d79b8', '#e6ad88'], [1.3, 0.66, '#e0d3b4', '#e8b490'], [2.0, 1.02, '#4a5a86', '#a87350']].map(([x, h, c, ht], i) => {
    const g = new THREE.Group(); g.position.set(x, bogen(x), 0.55); br.add(g);
    const st = M(c), k = new THREE.Mesh(new THREE.CapsuleGeometry(0.19 * h ** 0.5, 0.55 * h, 8, 20), st); k.position.y = 0.5 * h; g.add(k);
    const kp = new THREE.Mesh(new THREE.SphereGeometry(0.17, 24, 18), M(ht, { roughness: 0.6 })); kp.position.y = h + 0.13; g.add(kp);
    const mz = new THREE.Mesh(new THREE.SphereGeometry(0.182, 24, 12, 0, 7, 0, 1.45), M(['#e9dfcb', '#39506e', '#c98f3a'][i % 3])); mz.position.y = h + 0.16; g.add(mz);
    const bo = new THREE.Mesh(new THREE.SphereGeometry(0.06, 12, 8), M('#fff')); bo.position.y = h + 0.36; g.add(bo);
    for (const s of [-1, 1]) { const a = new THREE.Mesh(new THREE.SphereGeometry(0.022, 10, 8), M('#120c08', { roughness: 0.1 })); a.position.set(0.06 * s, h + 0.13, 0.163); g.add(a); }
    const mu = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.011, 8, 16, Math.PI), M('#6a2c20')); mu.rotation.z = Math.PI; mu.position.set(0, h + 0.075, 0.163); g.add(mu);
    const s = i % 2 ? 1 : -1, hx = 0.32 * s, hy = h + 0.02;
    const arm = new THREE.Mesh(new THREE.CapsuleGeometry(0.055, 0.32, 6, 12), st); arm.position.set(0.24 * s, h * 0.86 - 0.02, 0.12); arm.rotation.z = -0.5 * s; g.add(arm);
    const drt = box(g, 0.014, 0.42, 0.014, M('#999'), hx + 0.05 * s, hy + 0.22, 0.14); drt.rotation.z = -0.2 * s;
    return { g, x: x + hx + 0.09 * s, y: bogen(x) + hy + 0.42, z: -5 + 0.55 + 0.14, i };
  });
  // Windmühle im Hintergrund
  const wm = new THREE.Group(); wm.position.set(0, 2.2, -36); stadt.add(wm);
  const turm = new THREE.Mesh(new THREE.CylinderGeometry(1.5, 2.6, 7, 8), M('#5a4632')); turm.position.y = 2.6; wm.add(turm);
  box(wm, 5.4, 0.18, 5.4, M('#c9b68c'), 0, 1.6, 0);
  const kap = new THREE.Mesh(new THREE.SphereGeometry(1.6, 24, 12, 0, 7, 0, Math.PI / 2), M('#33413a')); kap.position.y = 6.1; wm.add(kap);
  const flg = new THREE.Group(); flg.position.set(0, 6.6, 1.9); wm.add(flg);
  for (let i = 0; i < 4; i++) { const f = new THREE.Group(); f.rotation.z = (i * Math.PI) / 2; flg.add(f); box(f, 0.16, 5.2, 0.12, M('#e6dcc2'), 0, 2.6, 0); for (let k = 0; k < 9; k++) box(f, 0.95, 0.07, 0.06, M('#e6dcc2'), 0.5, 1.1 + k * 0.5, 0); box(f, 0.06, 4.2, 0.06, M('#e6dcc2'), 0.97, 3.05, 0); }

  sc.add(stadt);
  const spiegel = stadt.clone(); spiegel.scale.y = -1; spiegel.position.y = 0; sc.add(spiegel);
  const flgS = []; spiegel.traverse((o) => { if (o.children.length === 4 && Math.abs(o.position.z - 1.9) < 1e-6 && o.position.y === 6.6) flgS.push(o); });
  // Wasser
  const wasser = new THREE.Mesh(new THREE.PlaneGeometry(90, 120, 1, 1), new THREE.ShaderMaterial({
    transparent: true, uniforms: { t: { value: 0 } },
    vertexShader: 'varying vec3 w;void main(){w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}',
    fragmentShader: 'varying vec3 w;uniform float t;void main(){float a=sin(w.z*5.+sin(w.x*1.7+t*1.6)*1.4+t*2.2)*.5+.5;a*=sin(w.z*13.+sin(w.x*3.1-t)*2.-t*3.)*.5+.5;gl_FragColor=vec4(mix(vec3(.012,.02,.055),vec3(.07,.1,.2),a),mix(.62,.86,a));}',
  })); wasser.rotation.x = -Math.PI / 2; wasser.position.set(0, 0.0, -10); sc.add(wasser);

  sc.add(new THREE.HemisphereLight('#7f8fd0', '#2a2030', 1.0));
  const mond = new THREE.DirectionalLight('#a9bcff', 0.7); mond.position.set(6, 14, 10); sc.add(mond);
  const warm = new THREE.PointLight('#ffc070', 0, 14, 1.5); warm.position.set(0.1, 2.8, -2.6); sc.add(warm);
  const blitz = new THREE.PointLight('#fff', 0, 90, 0.8); sc.add(blitz);
  const strassen = [-1, 1].flatMap((q) => [3, -7, -18].map((z) => { const l = new THREE.PointLight('#ffbd66', 16, 13, 1.7); l.position.set(q * 3.7, 2.6, z); sc.add(l); return l; }));

  const sterne = wolke(500, tex, 1500); sterne.start();
  for (let i = 0; i < 500; i++) { const a = zufall(i) * 6.28, e = 0.12 + zufall(i + 900) * 1.2; sterne.setz(Math.cos(a) * Math.cos(e) * 160, Math.sin(e) * 160, Math.sin(a) * Math.cos(e) * 160, 0.35 + zufall(i + 50) * 0.7, 0.8, 0.88, 1, 0.8); }
  sterne.fertig(); sc.add(sterne);
  const funken = wolke(16000, tex, 1500); sc.add(funken);
  const wk = wolke(4000, tex, 1500); sc.add(wk);
  const c = new THREE.Color();

  return {
    scene: sc,
    /** Kamerafahrt; t in Sekunden seit Landung, D = Dauer */
    aktualisiere(t, cam, D) {
      const an = glatt(t / 1.15), nah = glatt((t - 2.3) / 2.1), weg = kl((t - (D - 0.55)) / 0.55) ** 2.2;
      const P = V(0, 34, 14).lerp(V(0, 2.5, 7.4), 1 - (1 - an) ** 1).lerp(V(0.1, 3.1, 1.6), nah);
      const Z = V(0, 0, -5).lerp(V(0, 5.6, -14), an).lerp(V(0.1, 3.0, -5), nah);
      P.x += Math.sin(t * 0.9) * 0.25 * an * (1 - nah);
      P.lerp(V(0, 34, 8), weg); Z.lerp(V(0, 0, -5), weg);
      cam.fov = 58 - 12 * nah * (1 - weg); cam.near = 0.1; cam.far = 400; cam.up.set(0, 1, 0); cam.position.copy(P); cam.lookAt(Z); cam.updateProjectionMatrix();
      flg.rotation.z = t * 0.5; flgS.forEach((f) => (f.rotation.z = t * 0.5));
      wasser.material.uniforms.t.value = t;
      // Fenster gehen nach und nach an, wenn es still wird
      for (const m of fensterAn) { const s = m.userData.an ? glatt((t - SCHLUSS - 0.1 - m.userData.w * 0.7) / 0.25) : 0, b = m.userData.w > 0.75 ? 0.75 : 0.1; m.color.set('#1b2340').lerp(c.set('#ffca70'), Math.max(s, m.userData.an ? b : 0)); }
      // Feuerwerk
      funken.start(); let hell = 0; const bp = V(0, 14, -20); const bf = new THREE.Color(0, 0, 0);
      const doppelt = (x, y, z, gr, r, g, b, a) => { funken.setz(x, y, z, gr, r, g, b, a); if (y > 0) funken.setz(x + Math.sin(y * 9 + t * 5) * 0.12, -y, z, gr * 1.2, r, g, b, a * 0.4); };
      FEUERWERK.forEach((f, fi) => {
        const d = t - f.t; c.set(f.farbe);
        if (d < 0 && d > -0.75) {   // aufsteigende Rakete
          for (let k = 0; k < 22; k++) { const s = kl(1 + (d - k * 0.012) / 0.75), y = 1 + (f.y - 1) * (1 - (1 - s) ** 1.7); doppelt(f.x + Math.sin(s * 20 + fi) * 0.08, y, f.z, 0.22 - k * 0.008, 1, 0.8, 0.45, 0.9 - k * 0.04); }
        }
        if (d < 0) return;
        if (f.pfft) {   // die letzte verpufft
          for (let k = 0; k < 26; k++) { const q = zufall(k + 5) * 6.28, l = 1 - d / 0.55; if (l > 0) doppelt(f.x + Math.cos(q) * d * 0.9, f.y + Math.sin(q) * d * 0.9 - d * d * 3, f.z, 0.14, 1, 0.75, 0.4, l * zufall(k * 3 + Math.floor(t * 30))); }
          return;
        }
        const leben = 1.35; if (d > leben) return;
        const n = 130, R = f.r * (1 - Math.exp(-d * 4.2)), l = 1 - d / leben;
        hell += Math.exp(-d * 5); bp.set(f.x, f.y, f.z); bf.add(c.clone().lerp(new THREE.Color(1, 0.9, 0.75), 0.5).multiplyScalar(Math.exp(-d * 4)));
        for (let i = 0; i < n; i++) {
          const y = 1 - (2 * (i + 0.5)) / n, w = i * 2.39996, rr = Math.sqrt(1 - y * y), v = 0.88 + zufall(i + fi * 77) * 0.2;
          for (let k = 0; k < 7; k++) {
            const dk = Math.max(0, d - k * 0.035), Rk = f.r * (1 - Math.exp(-dk * 4.2)) * v, fall = dk * dk * 1.5, w2 = d < 0.12 ? 0.6 : 0;
            const fl = d > 0.7 ? 0.35 + 0.65 * zufall(i * 7 + Math.floor(t * 30)) : 1;
            doppelt(f.x + Math.cos(w) * rr * Rk, f.y + y * Rk - fall, f.z + Math.sin(w) * rr * Rk, 0.42 * (1 - k * 0.1), c.r * 1.5 + w2 + 0.12, c.g * 1.5 + w2 + 0.1, c.b * 1.5 + w2 + 0.08, l ** 0.6 * fl * (1 - k / 7) * 0.85);
          }
        }
      });
      funken.fertig(); blitz.position.copy(bp); blitz.color.copy(bf); blitz.intensity = Math.min(1.6, hell) * 60; blitz.position.z += 8;
      // Wunderkerzen
      const wa = glatt((t - 3.35) / 0.5); wk.start();
      if (wa > 0) for (const p of leute) {
        const an2 = glatt((t - 3.35 - p.i * 0.09) / 0.2); if (!an2) continue; const fr = Math.floor(t * 30);
        wk.setz(p.x, p.y, p.z, 1.1, 1, 0.62, 0.2, 0.4 * an2); wk.setz(p.x, p.y, p.z, 0.35, 1, 0.95, 0.8, an2);
        for (let i = 0; i < 46; i++) { const q = zufall(i * 3.3 + fr * 1.7 + p.i * 13) * 6.283, l = 0.08 + 0.42 * zufall(i * 5.1 + fr * 2.3 + p.i) ** 1.4; for (let k = 0; k < 6; k++) { const m = l * (0.55 + k * 0.09); wk.setz(p.x + Math.cos(q) * m, p.y + Math.sin(q) * m - m * m * 0.4, p.z + 0.05, 0.028 + 0.004 * k, 1, 0.84, 0.5, an2 * 0.9); } }
      }
      wk.fertig(); warm.intensity = wa * (15 + 3 * Math.sin(t * 47) + 2 * Math.sin(t * 71));
      leute.forEach((p) => { p.g.rotation.z = 0.05 * Math.sin(t * 3 + p.i * 1.3); });
    },
  };
}
