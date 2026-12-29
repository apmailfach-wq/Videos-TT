// node render.mjs <folge>                -> ../../globus-<folge>.mp4
// node render.mjs <folge> globus         -> nur die Globus-Bilder vorab (Fotos dürfen noch fehlen)
// node render.mjs <folge> weiter         -> fertiges Video, benutzt die vorab gerenderten Globus-Bilder
// node render.mjs <folge> bild 0 1.5 12  -> Standbilder in build/
import { createServer } from 'node:http';
import { readFile, mkdir } from 'node:fs/promises';
import { spawn, execFileSync } from 'node:child_process';
import { once } from 'node:events';
import { writeFileSync, readFileSync, existsSync, mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import esbuild from 'esbuild';
import { zeitplan } from './js/zeitplan.js';
const { chromium } = createRequire(import.meta.url)('playwright');

const hier = import.meta.dirname, wurzel = path.resolve(hier, '../..');
const [name = 'niederlande', modus, ...zeiten] = process.argv.slice(2);
const FPS = 30, ARBEITER = 4;
await mkdir(`${hier}/build`, { recursive: true });
await esbuild.build({ entryPoints: [`${hier}/js/main.js`], bundle: true, outfile: `${hier}/build/bundle.js`, logLevel: 'error' });
const folge = JSON.parse(await readFile(`${hier}/folgen/${name}.json`, 'utf8'));
if (modus === 'globus') folge.ohneFotos = true;
if (process.env.SCHNELL) folge.schnell = true; // Globus in 720x1280 rechnen und hochskalieren, wenn es eilt
const plan = zeitplan(folge); writeFileSync(`${hier}/build/${name}.plan.json`, JSON.stringify(plan)); console.log(`Länge ${plan.D.toFixed(1)} s`);
const typ = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg' };
const server = createServer(async (q, a) => {
  const p = path.join(wurzel, decodeURIComponent(new URL(q.url, 'http://x').pathname));
  try { if (!p.startsWith(wurzel)) throw 0; const b = await readFile(p); a.writeHead(200, { 'content-type': typ[path.extname(p)] || 'application/octet-stream' }); a.end(b); } catch { a.writeHead(404); a.end(); }
}).listen(0, '127.0.0.1');
await once(server, 'listening');
const url = `http://127.0.0.1:${server.address().port}/src/globus/seite.html`;
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
let D;
const seite = async () => {
  const p = await browser.newPage(); p.setDefaultTimeout(0);
  p.on('console', (m) => ['error', 'warning'].includes(m.type()) && !/GPU stall|GL Driver/.test(m.text()) && console.error(m.text())); p.on('pageerror', (e) => console.error(e));
  await p.goto(url); D = await p.evaluate(([f, b]) => window.bereit(f, b), [folge, '/src/globus']); return p;
};
if (modus === 'bild') {
  const p = await seite();
  for (const z of zeiten) { const s = Date.now(), t = z === 'ende' ? D - 1 / FPS : +z; writeFileSync(`${hier}/build/bild_${z}.jpg`, Buffer.from(await p.evaluate((x) => window.bild(x), t), 'base64')); console.log(z, Date.now() - s, 'ms'); }
} else if (modus === 'globus') {
  const ord = `${hier}/build/${name}`; mkdirSync(ord, { recursive: true }); const n = Math.round(plan.D * FPS);
  const liste = Array.from({ length: n }, (_, i) => i).filter((i) => !plan.stationen.some((s) => i / FPS >= s.start && i / FPS < s.ende));
  const seiten = await Promise.all(Array.from({ length: ARBEITER }, seite)); let k = 0;
  await Promise.all(seiten.map(async (p) => { while (k < liste.length) { const i = liste[k++]; writeFileSync(`${ord}/${i}.jpg`, Buffer.from(await p.evaluate((t) => window.bild(t), i / FPS), 'base64')); if (k % 40 === 0) console.log(`${k}/${liste.length}`); } }));
  console.log('Globus fertig');
} else {
  const seiten = await Promise.all(Array.from({ length: ARBEITER }, seite)), n = Math.round(D * FPS);
  execFileSync('python3', [`${hier}/audio.py`, name], { stdio: 'inherit' });
  const aus = `${wurzel}/globus-${name}.mp4`;
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', FPS, '-i', '-', '-i', `${hier}/build/${name}.wav`,
    '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
    '-c:v', 'libx264', '-preset', modus === 'weiter' ? 'medium' : 'slow', '-crf', '18', '-c:a', 'aac', '-b:a', '192k', '-t', String(n / FPS), '-movflags', '+faststart', aus], { stdio: ['pipe', 'inherit', 'inherit'] });
  const fertig = new Map(); let naechstes = 0, schreib = 0, kette = Promise.resolve();
  const raus = () => (kette = kette.then(async () => { while (fertig.has(schreib)) { const b = fertig.get(schreib); fertig.delete(schreib++); if (!ff.stdin.write(b)) await once(ff.stdin, 'drain'); if (schreib % 30 === 0) console.log(`${schreib}/${n}`); } }));
  await Promise.all(seiten.map(async (p) => { while (naechstes < n) { const i = naechstes++; const vor = `${hier}/build/${name}/${i}.jpg`; fertig.set(i, modus === 'weiter' && existsSync(vor) ? readFileSync(vor) : Buffer.from(await p.evaluate((t) => window.bild(t), i / FPS), 'base64')); await raus(); } }));
  await kette; ff.stdin.end(); const [code] = await once(ff, 'close'); if (code) throw new Error('ffmpeg ' + code); console.log(aus);
}
await browser.close(); server.close();
