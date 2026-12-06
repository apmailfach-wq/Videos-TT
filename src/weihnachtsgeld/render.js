// node render.js            -> ../../weihnachtsgeld.mp4
// node render.js stills 1 5 -> build/weihnachtsgeld/stills/*.png
// node render.js sheet      -> figuren-referenz-weihnachtsgeld.png
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const ROOT = path.resolve(__dirname, '../..'), B = path.join(ROOT, 'build/weihnachtsgeld');
const OUT = process.env.VIDEO_OUT || path.join(ROOT, 'weihnachtsgeld.mp4');
fs.writeFileSync(path.join(B, 'timeline.js'), 'window.TL = ' + fs.readFileSync(path.join(B, 'timeline.json')) + ';');

async function page(browser) {
  const p = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => { console.error('PAGE ERROR', e); process.exit(1); });
  p.on('console', m => { if (m.type() === 'error') console.error('console:', m.text()); });
  await p.goto('file://' + path.join(__dirname, 'render.html'));
  await p.evaluate(() => window.init());
  return p;
}
const b64 = s => Buffer.from(s.split(',')[1], 'base64');

(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const mode = process.argv[2];
  if (mode === 'stills' || mode === 'sheet') {
    const p = await page(browser);
    const dir = path.join(B, 'stills'); fs.mkdirSync(dir, { recursive: true });
    if (mode === 'sheet') {
      await p.evaluate(() => window.renderSheet());
      fs.writeFileSync(path.join(ROOT, 'figuren-referenz-weihnachtsgeld.png'), b64(await p.evaluate(() => window.grabPng())));
    } else for (const ts of process.argv.slice(3)) {
      const fi = Math.round(parseFloat(ts) * 30);
      await p.evaluate(f => window.renderFrame(f), fi);
      fs.writeFileSync(path.join(dir, `t${ts}.jpg`), b64(await p.evaluate(() => window.grab(0.85))));
    }
    await browser.close(); return;
  }
  // full render: N parallel pages, each renders a contiguous chunk to its own segment
  const TOTAL = Math.round(JSON.parse(fs.readFileSync(path.join(B, 'timeline.json'))).total * 30), NW = 4, per = Math.ceil(TOTAL / NW);
  const segs = [];
  await Promise.all([...Array(NW).keys()].map(async w => {
    const p = await page(browser);
    const a = w * per, b = Math.min(TOTAL, a + per);
    const file = path.join(B, `seg${w}.mp4`); segs[w] = file;
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', '30', file], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = a; f < b; f++) {
      await p.evaluate(fi => window.renderFrame(fi), f);
      const buf = b64(await p.evaluate(() => window.grab(0.95)));
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (w === 0 && f % 30 === 0) console.log('frame', f * NW, '/', TOTAL);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }));
  await browser.close();
  const list = path.join(B, 'segs.txt');
  fs.writeFileSync(list, segs.map(s => `file '${s}'`).join('\n'));
  await new Promise((res, rej) => {
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-i', path.join(B, 'mix.wav'),
      '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', String(TOTAL / 30), '-movflags', '+faststart', OUT], { stdio: 'inherit' });
    ff.on('close', c => c ? rej(c) : res());
  });
  console.log('wrote', OUT);
})();
