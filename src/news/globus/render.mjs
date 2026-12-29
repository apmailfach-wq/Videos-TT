// node globus/render.mjs <ep>            all frames of <ep>/globus.json -> build/<ep>/globus/<clip>/0000.jpg (60 fps)
// node globus/render.mjs <ep> bild 0:1.2 1:0.5   single stills -> build/<ep>/globus/bild_<clip>_<t>.jpg
import { createServer } from 'node:http'; import { readFile, mkdir } from 'node:fs/promises'; import { writeFileSync } from 'node:fs'; import { once } from 'node:events'; import { createRequire } from 'node:module'; import path from 'node:path'; import esbuild from 'esbuild';
const { chromium } = createRequire(import.meta.url)('playwright'), hier = import.meta.dirname, [ep, modus, ...z] = process.argv.slice(2);
const aus = path.resolve(hier, '../../../build', ep, 'globus'), clips = JSON.parse(await readFile(`${hier}/../${ep}/globus.json`, 'utf8')); await mkdir(aus, { recursive: true });
const js = (await esbuild.build({ entryPoints: [`${hier}/seite.js`], bundle: true, write: false, logLevel: 'error' })).outputFiles[0].text;
const server = createServer(async (q, a) => { if (q.url === '/') { a.writeHead(200, { 'content-type': 'text/html' }); return a.end('<!doctype html><meta charset="utf-8"><script src="/b.js"></script>'); } if (q.url === '/b.js') { a.writeHead(200, { 'content-type': 'text/javascript' }); return a.end(js); }
  const p = path.join(hier, path.normalize(q.url)); try { if (!q.url.startsWith('/node_modules/world-atlas/')) throw 0; const b = await readFile(p); a.writeHead(200); a.end(b); } catch { a.writeHead(404); a.end(); } }).listen(0, '127.0.0.1'); await once(server, 'listening');
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const seite = async () => { const p = await browser.newPage(); p.setDefaultTimeout(0); p.on('pageerror', (e) => { console.error(e); process.exit(1); }); await p.goto(`http://127.0.0.1:${server.address().port}/`); await p.evaluate((c) => window.bereit(c, ''), clips); return p; };
const hol = async (p, i, t) => Buffer.from(await p.evaluate(([i, t]) => window.bild(i, t), [i, t]), 'base64');
if (modus === 'bild') { const p = await seite(); for (const x of z) { const [i, t] = x.split(':'), s = Date.now(); writeFileSync(`${aus}/bild_${i}_${t}.jpg`, await hol(p, +i, +t)); console.log(x, Date.now() - s, 'ms'); } }
else { const liste = []; for (const [i, k] of clips.entries()) { await mkdir(`${aus}/${k.name}`, { recursive: true }); for (let n = 0; n < Math.ceil(k.dauer * 60); n++) liste.push([i, n]); } let j = 0;
  await Promise.all([0, 1, 2, 3].map(async () => { const p = await seite(); while (j < liste.length) { const [i, n] = liste[j++]; writeFileSync(`${aus}/${clips[i].name}/${String(n).padStart(4, '0')}.jpg`, await hol(p, i, n / 60)); if (j % 100 === 0) console.log(j, '/', liste.length); } })); }
await browser.close(); server.close();
