// Alter Schulglobus: Landkarte wird aus echten Ländergrenzen (Natural Earth) gezeichnet.
import * as THREE from 'three';
import { geoEquirectangular, geoPath, geoArea, geoCentroid, geoGraticule10, geoContains, geoDistance } from 'd3-geo';
import { feature, neighbors, mesh as topoMesh } from 'topojson-client';
import iso from 'i18n-iso-countries';
import de from 'i18n-iso-countries/langs/de.json';
iso.registerLocale(de);

const FARBEN = ['#cfa550', '#8f9f5c', '#c08443', '#b79f78', '#7d8f58', '#dcbd72', '#a07a48'];
const MEER = '#6c8877';
const RAD = Math.PI / 180;
export const NEIGUNG = 23.5 * RAD;

export const punkt = (lon, lat, r = 1) => new THREE.Vector3(
  Math.cos(lon * RAD) * Math.cos(lat * RAD), Math.sin(lat * RAD), -Math.sin(lon * RAD) * Math.cos(lat * RAD)).multiplyScalar(r);

function rnd(seed) { let s = seed; return () => ((s = (s * 16807) % 2147483647) / 2147483647); }

function laden(topo) {
  const geo = topo.objects.countries;
  const fs = feature(topo, geo).features;
  // Mini-Inseln mit verdrehter Umlaufrichtung würden sonst die ganze Kugel füllen
  for (const f of fs) {
    const ok = teile(f).filter((t) => geoArea(t) < 2 * Math.PI);
    f.geometry = { type: 'MultiPolygon', coordinates: ok.map((t) => t.coordinates) };
  }
  const nb = neighbors(geo.geometries);
  const farbe = [];
  fs.forEach((_, i) => {
    const used = new Set(nb[i].map((j) => farbe[j]));
    let c = i % FARBEN.length, n = 0;
    while (used.has(c) && n++ < FARBEN.length) c = (c + 1) % FARBEN.length;
    farbe[i] = c;
  });
  return { topo, fs, farbe };
}
const teile = (f) => f.geometry.type === 'Polygon' ? [f.geometry]
  : f.geometry.coordinates.map((c) => ({ type: 'Polygon', coordinates: c }));

/** Zeichnet den Ausschnitt [lon0,lat0,lon1,lat1] der Karte auf eine Leinwand der Breite w. */
function karte(d, w, [lon0, lat0, lon1, lat1], detail) {
  const pxDeg = w / (lon1 - lon0), h = Math.round((lat1 - lat0) * pxDeg);
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d');
  const k = pxDeg / (8192 / 360);
  const proj = geoEquirectangular().scale(pxDeg / RAD).translate([-lon0 * pxDeg, lat1 * pxDeg]).precision(0.05);
  const path = geoPath(proj, g);
  g.fillStyle = MEER; g.fillRect(0, 0, w, h);
  g.lineJoin = 'round';
  const land = { type: 'FeatureCollection', features: d.fs };
  // Küstenschraffur wie auf alten Karten
  for (const [b, a] of [[16, 0.1], [10, 0.14], [5, 0.22]]) {
    g.beginPath(); path(land); g.strokeStyle = `rgba(236,222,178,${a})`; g.lineWidth = b * k; g.stroke();
  }
  g.beginPath(); path(geoGraticule10()); g.strokeStyle = 'rgba(60,45,25,.28)'; g.lineWidth = 1.3 * k; g.stroke();
  d.fs.forEach((f, i) => { g.beginPath(); path(f); g.fillStyle = FARBEN[d.farbe[i]]; g.fill(); });
  g.beginPath(); path(topoMesh(d.topo, d.topo.objects.countries, (a, b) => a !== b));
  g.strokeStyle = 'rgba(92,62,32,.75)'; g.lineWidth = 1.5 * k; g.stroke();
  g.beginPath(); path(topoMesh(d.topo, d.topo.objects.countries, (a, b) => a === b));
  g.strokeStyle = 'rgba(58,40,22,.9)'; g.lineWidth = 2 * k; g.stroke();
  // Ländernamen
  g.textAlign = 'center'; g.textBaseline = 'middle';
  const wort = (txt, lon, lat, px, col, sp = 0.08) => {
    const [x, y] = [(lon - lon0) * pxDeg, (lat1 - lat) * pxDeg];
    g.save(); g.translate(x, y); g.scale(1 / Math.cos(lat * RAD), 1);
    g.font = `bold ${px * k}px "Liberation Serif","DejaVu Serif",serif`; g.letterSpacing = `${px * k * sp}px`;
    g.fillStyle = col; g.fillText(txt, 0, 0); g.restore();
  };
  for (const f of d.fs) {
    const gross = teile(f).sort((a, b) => geoArea(b) - geoArea(a))[0];
    const deg = Math.sqrt(geoArea(gross)) / RAD;
    if (deg < 2.2) continue;
    const [lon, lat] = geoCentroid(gross);
    if (lat < -70) continue;
    const name = (iso.getName(iso.numericToAlpha2(f.id) || '', 'de') || '').toUpperCase();
    if (!name || name.length > 24) continue;
    const px = Math.min(74, (deg * 22.7 * 1.25) / Math.max(4.5, name.length * 0.78));
    if (px > 4) wort(name, lon, lat, px, 'rgba(52,33,16,.88)');
  }
  const see = 'rgba(38,58,60,.75)';
  wort('ATLANTISCHER', -38, 31, 50, see, 0.3); wort('OZEAN', -38, 26, 50, see, 0.4);
  wort('INDISCHER OZEAN', 78, -25, 54, see, 0.3); wort('STILLER OZEAN', -140, 5, 72, see, 0.35);
  wort('NORDSEE', 3, 56.6, 11, see, 0.2);
  if (!detail) {
    // Altersflecken und vergilbtes Papier
    const r = rnd(77);
    for (let i = 0; i < 420; i++) {
      const x = r() * w, y = r() * h, s = 10 + r() ** 3 * 260;
      const gr = g.createRadialGradient(x, y, 0, x, y, s);
      const a = 0.05 + r() * 0.1;
      gr.addColorStop(0, `rgba(96,58,20,${a})`); gr.addColorStop(1, 'rgba(96,58,20,0)');
      g.fillStyle = gr; g.fillRect(x - s, y - s, 2 * s, 2 * s);
    }
    // Klebenähte der Papiersegmente
    g.strokeStyle = 'rgba(70,45,20,.22)'; g.lineWidth = 2;
    for (let i = 0; i <= 12; i++) { g.beginPath(); g.moveTo((i * w) / 12, 0); g.lineTo((i * w) / 12, h); g.stroke(); }
  }
  return c;
}

function textur(c, r) {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  return t;
}
/** Kugelausschnitt mit UVs für ein lon/lat-Fenster. */
function flicken([lon0, lat0, lon1, lat1], n, r) {
  const g = new THREE.PlaneGeometry(1, 1, n, n), p = g.attributes.position, uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) {
    const v = punkt(lon0 + (lon1 - lon0) * uv.getX(i), lat0 + (lat1 - lat0) * uv.getY(i), r);
    p.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals();
  return g;
}

export async function baueGlobus(stationen, basis) {
  const hole = async (n) => laden(await (await fetch(`${basis}/node_modules/world-atlas/${n}.json`)).json());
  const [mittel, fein] = await Promise.all([hole('countries-50m'), hole('countries-10m')]);
  // gleiche Farben in beiden Kartenfassungen
  const nachId = new Map(mittel.fs.map((f, i) => [f.id, mittel.farbe[i]]));
  fein.farbe = fein.fs.map((f, i) => nachId.get(f.id) ?? fein.farbe[i]);
  const gruppe = new THREE.Group();           // Achse geneigt
  const dreh = new THREE.Group(); gruppe.add(dreh);
  gruppe.rotation.set(0.2, 0, -NEIGUNG, 'XYZ');

  const papier = { roughness: 0.42, metalness: 0, envMapIntensity: 0.35 };
  const kugel = new THREE.Mesh(new THREE.SphereGeometry(1, 128, 96),
    new THREE.MeshStandardMaterial({ map: textur(karte(mittel, 8192, [-180, -90, 180, 90], false)), ...papier }));
  kugel.castShadow = true; kugel.receiveShadow = false; dreh.add(kugel);

  // Messingbügel, Achse, Holzfuß
  const messing = new THREE.MeshStandardMaterial({ color: '#c08a3a', metalness: 0.95, roughness: 0.3, envMapIntensity: 1.3 });
  const holz = new THREE.MeshStandardMaterial({ color: '#5a2f16', roughness: 0.35, envMapIntensity: 0.6 });
  const buegel = new THREE.Mesh(new THREE.TorusGeometry(1.11, 0.032, 16, 96, Math.PI + NEIGUNG), messing);
  buegel.rotation.z = Math.PI / 2; buegel.scale.z = 1.7; buegel.castShadow = true; gruppe.add(buegel);
  for (const s of [1, -1]) {
    const st = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.2, 20), messing); st.position.y = 1.06 * s; gruppe.add(st);
    const kn = new THREE.Mesh(new THREE.SphereGeometry(0.062, 24, 16), messing); kn.position.y = 1.18 * s; kn.castShadow = true; gruppe.add(kn);
    const sch = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.02, 32), messing); sch.position.y = 1.005 * s; gruppe.add(sch);
  }
  const fuss = new THREE.Group();
  const profil = [[0, 0], [0.72, 0], [0.74, 0.05], [0.7, 0.1], [0.5, 0.14], [0.42, 0.2], [0.2, 0.25], [0.12, 0.32], [0.1, 0.4], [0.15, 0.45], [0.15, 0.5], [0.07, 0.56], [0.06, 0.66], [0, 0.66]]
    .map(([x, y]) => new THREE.Vector2(x, y));
  const dreher = new THREE.Mesh(new THREE.LatheGeometry(profil, 64), holz); dreher.castShadow = dreher.receiveShadow = true;
  dreher.position.set(0, -1.75, 0); dreher.scale.y = 1.07; fuss.add(dreher);

  const ganz = new THREE.Group(); ganz.add(gruppe, fuss);
  const baueLand = (folge) => {
  const [flon, flat] = folge.fokus, gr = new THREE.Group(); dreh.add(gr);
  // scharfer Ausschnitt rund um das Land (für den Sturzflug)
  const hw = 13, hh = 9;
  const fen = [flon - hw, flat - hh, flon + hw, flat + hh];
  const fk = karte(fein, 4096, fen, true);
  const fg = fk.getContext('2d');
  fg.globalCompositeOperation = 'destination-in';
  for (const [x1, y1] of [[1, 0], [0, 1]]) {
    const gr = fg.createLinearGradient(0, 0, fk.width * x1, fk.height * y1);
    gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(0.12, '#000'); gr.addColorStop(0.88, '#000'); gr.addColorStop(1, 'rgba(0,0,0,0)');
    fg.fillStyle = gr; fg.fillRect(0, 0, fk.width, fk.height);
  }
  const detail = new THREE.Mesh(flicken(fen, 48, 1.0008),
    new THREE.MeshStandardMaterial({ map: textur(fk), transparent: true, ...papier }));
  gr.add(detail);

  // das Land in Rot
  const num = iso.alpha2ToNumeric(folge.land);
  const landF = fein.fs.find((f) => f.id === num);
  if (!landF) throw new Error('Land nicht gefunden: ' + folge.land);
  // nur Landesteile in der Nähe des Fokus (keine Überseegebiete)
  const nah = teile(landF).filter((t) => geoDistance(geoCentroid(t), folge.fokus) < 25 * RAD);
  if (!nah.some((t) => geoContains(t, folge.fokus))) console.warn('Fokus liegt nicht im Land!');
  const nahG = { type: 'MultiPolygon', coordinates: nah.map((t) => t.coordinates) };
  const [[x0, y0], [x1, y1]] = geoPath(geoEquirectangular().scale(1 / RAD).translate([0, 0])).bounds(nahG);
  const m = Math.max(x1 - x0, y1 - y0) * 0.18;
  const rf = [x0 - m, -y1 - m, x1 + m, -y0 + m];
  const rw = 2048, rs = rw / (rf[2] - rf[0]), rh = Math.round((rf[3] - rf[1]) * rs);
  const zeichneRot = (schatten) => {
    const c = document.createElement('canvas'); c.width = rw; c.height = rh;
    const g = c.getContext('2d');
    const p = geoPath(geoEquirectangular().scale(rs / RAD).translate([-rf[0] * rs, rf[3] * rs]).precision(0.01), g);
    g.lineJoin = 'round'; g.beginPath(); p(nahG);
    if (schatten) { g.filter = 'blur(26px)'; g.fillStyle = 'rgba(25,8,0,.8)'; g.fill(); } else {
      g.strokeStyle = '#fff'; g.lineWidth = 44; g.stroke(); g.fillStyle = '#ea1420'; g.fill();
    }
    return textur(c);
  };
  const rotG = flicken(rf, 40, 1);
  const basisPos = rotG.attributes.position.array.slice();
  const f0 = punkt(flon, flat);
  const rotM = (map, o) => new THREE.Mesh(rotG.clone(), new THREE.MeshBasicMaterial({ map, transparent: true, toneMapped: false, depthWrite: false, ...o }));
  const schatten = rotM(zeichneRot(true)), rot = rotM(zeichneRot(false));
  schatten.renderOrder = 2; rot.renderOrder = 4; gr.add(schatten, rot);
  const setze = (me, s, r, off = [0, 0, 0]) => {
    const p = me.geometry.attributes.position, v = new THREE.Vector3();
    for (let i = 0; i < p.count; i++) {
      v.fromArray(basisPos, i * 3).sub(f0).multiplyScalar(s).add(f0).normalize().multiplyScalar(r);
      p.setXYZ(i, v.x + off[0], v.y + off[1], v.z + off[2]);
    }
    p.needsUpdate = true; me.geometry.computeBoundingSphere();
  };
  // Lichtschein + Wellenringe
  const schein = document.createElement('canvas'); schein.width = schein.height = 256;
  const sg = schein.getContext('2d'), vl = sg.createRadialGradient(128, 128, 0, 128, 128, 128);
  vl.addColorStop(0, 'rgba(255,40,30,.95)'); vl.addColorStop(0.35, 'rgba(255,30,20,.45)'); vl.addColorStop(1, 'rgba(255,20,10,0)');
  sg.fillStyle = vl; sg.fillRect(0, 0, 256, 256);
  const halo = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: textur(schein), transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, toneMapped: false }));
  halo.position.copy(punkt(flon, flat, 1.01)); halo.lookAt(punkt(flon, flat, 3)); halo.renderOrder = 3; gr.add(halo);
  const ringe = [0, 1].map(() => {
    const r = new THREE.Mesh(new THREE.RingGeometry(0.93, 1, 96), new THREE.MeshBasicMaterial({ color: '#ff2a22', transparent: true, depthWrite: false, depthTest: false, toneMapped: false }));
    r.position.copy(punkt(flon, flat, 1.012)); r.lookAt(punkt(flon, flat, 3)); r.renderOrder = 3; gr.add(r); return r;
  });

  return {
    gr, thetaStop: (-90 - flon - 14) * RAD,
    fokusWelt() { ganz.updateMatrixWorld(true); return dreh.localToWorld(punkt(flon, flat)); },
    /** an: 0..1 Aufleuchten, s: Größe des Landes, puls: Sekunden seit "Tack" */
    rot(an, s, puls, scheinAn) {
      rot.visible = schatten.visible = an > 0; halo.visible = scheinAn > 0;
      if (an > 0) {
        rot.material.opacity = an; schatten.material.opacity = an;
        setze(rot, s, 1.004 + 0.012 * (s - 1)); setze(schatten, s * 1.02, 1.002, [0.006, -0.012, 0]);
      }
      halo.scale.setScalar(0.75 + 0.12 * Math.sin(puls * 14)); halo.material.opacity = scheinAn;
      ringe.forEach((r, i) => {
        const q = (puls - i * 0.28) / 0.7; r.visible = scheinAn > 0 && q > 0 && q < 1;
        r.scale.setScalar(0.08 + 0.5 * Math.max(0, q)); r.material.opacity = Math.max(0, 1 - q) * scheinAn;
      });
    },
  };
  };
  return { ganz, dreh, gruppe, laender: stationen.map(baueLand) };
}
