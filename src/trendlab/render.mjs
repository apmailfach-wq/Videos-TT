// node render.mjs                -> ../../pov-trend-lab.mp4
// node render.mjs still 1 4.2    -> build/trendlab/stills/*.jpg
import { createRequire } from 'module'; import { spawn } from 'child_process'; import fs from 'fs'; import os from 'os'; import path from 'path';
import { fileURLToPath } from 'url';
const { chromium } = createRequire(import.meta.url)('playwright');
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../..'), build = path.join(root, 'build/trendlab');
const FPS = 30, N = 15 * FPS, T = JSON.parse(fs.readFileSync(path.join(build, 'timings.json')));
// edge-tts drops punctuation; the captions keep the question mark of the hook
T[0].words.at(-1)[0] += '?';
[[0, 1], [0, 3], [1, 1], [2, 1], [3, 1], [4, 2], [4, 5]].forEach(([s, w]) => T[s].words[w][3] = 1);   // caption breaks at commas
const br = await chromium.launch();
async function open() {
  const p = await br.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => { console.error(e); process.exit(1); });
  await p.goto('file://' + path.join(here, 'scene.html'));
  await p.evaluate(async T_ => { T = T_; await Promise.all(['900 50px Unb', '700 50px Unb', '700 50px Cav', '900 50px Inter'].map(f => document.fonts.load(f))); }, T);
  return p;
}
const shot = async (p, t) => Buffer.from((await p.evaluate(t => { draw(t); return document.getElementById('c').toDataURL('image/jpeg', .95); }, t)).split(',')[1], 'base64');
if (process.argv[2] === 'still') {
  const d = path.join(build, 'stills'); fs.mkdirSync(d, { recursive: true }); const p = await open();
  for (const a of process.argv.slice(3)) fs.writeFileSync(path.join(d, `${(+a).toFixed(2).padStart(5, '0')}.jpg`), await shot(p, +a));
} else {
  const outFile = path.join(root, 'pov-trend-lab.mp4'), frames = Array(N); let next = 0;
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', FPS, '-i', '-', '-i', path.join(build, 'audio.wav'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-t', '15', '-movflags', '+faststart', outFile].map(String), { stdio: ['pipe', 'inherit', 'inherit'] });
  await Promise.all(Array.from({ length: os.cpus().length }, async () => { const p = await open(); while (next < N) { const i = next++; frames[i] = await shot(p, i / FPS); } }));
  for (const f of frames) if (!ff.stdin.write(f)) await new Promise(r => ff.stdin.once('drain', r));
  ff.stdin.end(); await new Promise(r => ff.on('close', c => { console.log('ffmpeg exit', c, outFile); r(); }));
}
await br.close();
