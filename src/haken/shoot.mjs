// node shoot.mjs <worker> <workers> <fps> <out dir> [times,comma separated]: renders frames as jpg and HUD data as json
import {createRequire} from 'module'; import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url';
const {chromium} = createRequire(import.meta.url)('playwright'), H = path.dirname(fileURLToPath(import.meta.url)), [, , wi, wn, fps, dir, times] = process.argv;
const THREE = process.env.THREE_DIR, data = JSON.parse(fs.readFileSync(path.join(dir, '../data.json')));
const b = await chromium.launch({args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']}), p = await b.newPage({viewport: {width: 1080, height: 1920}});
p.on('console', m => m.type() === 'error' && console.log('JS', m.text())); p.on('pageerror', e => console.log('ERR', e.message));
await p.route('http://film/**', r => { const u = new URL(r.request().url()).pathname; if (u === '/') return r.fulfill({contentType: 'text/html; charset=utf-8', body: `<body style="margin:0"><script>window.DATA=${JSON.stringify(data)}</script><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script><script type="module" src="/film.js"></script>`}); const f = u.startsWith('/three/') ? path.join(THREE, u.slice(7)) : [path.join(H, u), path.join(H, '../ampel', u), path.join(H, '../gasse', u), path.join(H, '../serie', u), path.join(H, '../opa', u), path.join(H, '../geist', u)].find(q => fs.existsSync(q)) ?? ''; return fs.existsSync(f) ? r.fulfill({contentType: 'text/javascript', body: fs.readFileSync(f)}) : r.fulfill({status: 404}); });
await p.goto('http://film/'); await p.waitForFunction('window.READY', null, {timeout: 12000});
const list = times === 'shots' ? (await p.evaluate(() => SHOTS)).flatMap(([a, z]) => { z = Math.min(z, data.total); return [a + .3 * (z - a), a + .92 * (z - a)]; }).map((t, i) => [i, t]) : times ? times.split(',').map((t, i) => [i, +t]) : Array.from({length: Math.floor(data.total * fps)}, (_, i) => [i, i / fps]);
if (wi === '0') fs.writeFileSync(path.join(dir, '../marks.json'), JSON.stringify(await p.evaluate(() => ({...MARKS, shots: SHOTS}))));
const t0 = Date.now(); let n = 0;
for (const [i, t] of list) { if (i % wn != wi) continue; const f = path.join(dir, String(i).padStart(5, '0')); if (!times && fs.existsSync(f + '.json')) continue;
  const [hud, url] = await p.evaluate(t => { const h = frame(t); return [h, document.querySelector('canvas').toDataURL('image/jpeg', .95)]; }, t); fs.writeFileSync(f + '.jpg', Buffer.from(url.split(',')[1], 'base64')); fs.writeFileSync(f + '.json', JSON.stringify({t, ...hud})); n++; }
console.log('worker', wi, n, 'frames', ((Date.now() - t0) / n).toFixed(0), 'ms each'); await b.close();
