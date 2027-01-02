// node render.mjs                 -> ../../pov-trend-lab-3d.mp4 (finished frames are kept, --fresh starts over)
// node render.mjs still 1 4.2     -> build/trendlab3d/stills/
import { createRequire } from 'module'; import { spawnSync } from 'child_process'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import { build } from 'esbuild';
const { chromium } = createRequire(import.meta.url)('playwright');
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../..'), B = path.join(root, 'build/trendlab3d'), FPS = 30, N = 15 * FPS;
fs.mkdirSync(path.join(B, 'frames'), { recursive: true }); fs.mkdirSync(path.join(B, 'stills'), { recursive: true });
await build({ entryPoints: [path.join(here, 'main.js')], bundle: true, outfile: path.join(B, 'bundle.js'), plugins: [{ name: 'local-opentype', setup(b) { b.onResolve({ filter: /^https:.*opentype/ }, () => ({ path: path.join(here, 'node_modules/opentype.js/dist/opentype.module.js') })); } }], loader: { '.ttf': 'binary' }, logLevel: 'error' });
const TT = JSON.parse(fs.readFileSync(path.join(root, 'build/trendlab/timings.json')));
TT[0].words.at(-1)[0] += '?'; [[0, 1], [0, 3], [1, 1], [2, 1], [3, 1], [4, 2], [4, 5]].forEach(([s, w]) => TT[s].words[w][3] = 1);
const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const open = async () => { const p = await br.newPage({ viewport: { width: 1080, height: 1920 } }); p.setDefaultTimeout(0); p.on('pageerror', e => { console.error(e); process.exit(1); }); p.on('console', m => { if (m.type() === 'error') console.log(m.text().slice(0, 600)); }); await p.goto('file://' + path.join(here, 'page.html')); await p.evaluate(async t => { await ready; await init(t); }, TT); return p; };
const save = async (p, t, n, f) => { const d = await p.evaluate(([t, n]) => frame(t, n), [t, n]); fs.writeFileSync(f + '.tmp', Buffer.from(d.split(',')[1], 'base64')); fs.renameSync(f + '.tmp', f); };
// motion blur only where something moves fast
const HOT = [[0, .2], [2.5, 3.5], [3.8, 4.1], [4.25, 4.6], [5.55, 6.4], [6.8, 7.2], [7.3, 7.7], [7.8, 8.2], [8.3, 8.65], [8.72, 9.3], [9.5, 9.7], [10, 10.2], [10.5, 10.7], [11, 12.45], [13.3, 13.6], [14.4, 15]], sub = t => HOT.some(([a, b]) => t >= a && t < b) ? 3 : 1;
if (process.argv[2] === 'still') { const p = await open(); for (const a of process.argv.slice(3)) { const s = Date.now(); await save(p, +a, 1, path.join(B, 'stills', (+a).toFixed(2).padStart(5, '0') + '.jpg')); console.log(a, Date.now() - s, 'ms'); } await br.close(); }
else {
  if (process.argv.includes('--fresh')) for (const f of fs.readdirSync(path.join(B, 'frames'))) fs.unlinkSync(path.join(B, 'frames', f));
  const todo = [...Array(N).keys()].filter(i => !fs.existsSync(path.join(B, 'frames', `${String(i).padStart(4, '0')}.jpg`))); let done = 0;
  await Promise.all([0, 1].map(async () => { const p = await open(); while (todo.length) { const i = todo.shift(); await save(p, i / FPS, sub(i / FPS), path.join(B, 'frames', `${String(i).padStart(4, '0')}.jpg`)); if (++done % 50 === 0) console.log(done); } })); await br.close();
  const o = path.join(root, 'pov-trend-lab-3d.mp4'), r = spawnSync('ffmpeg', ['-y', '-v', 'error', '-framerate', FPS, '-i', path.join(B, 'frames/%04d.jpg'), '-i', path.join(B, 'audio.wav'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-t', '15', '-movflags', '+faststart', o].map(String), { stdio: 'inherit' }); console.log('ffmpeg exit', r.status);
}
