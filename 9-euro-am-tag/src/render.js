const { chromium } = require('playwright'); const { spawn } = require('child_process'); const fs = require('fs'); const path = require('path');
(async () => {
  const mode = process.argv[2] || 'stills'; const out = process.argv[3];
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  const errs = []; page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await page.goto('file://' + path.join(__dirname, 'index.html'));
  await page.evaluate(async () => { await document.fonts.load('400 84px Neon', '9 € am Tag. 30 Jahre.'); await document.fonts.load('700 46px Fred', 'JAHR 0123456789 €'); await document.fonts.load('600 46px Fred', 'Wer hat'); await document.fonts.load('64px "Noto Color Emoji"', '🤔📈🚬💨🌳🤯👇'); await document.fonts.ready; });
  const grab = async t => Buffer.from((await page.evaluate(t => { draw(t); return document.getElementById('c').toDataURL('image/jpeg', 0.95); }, t)).split(',')[1], 'base64');
  if (mode === 'stills') {
    const times = (process.argv[4] || '0,1,2').split(',').map(Number);
    for (const t of times) { try { fs.writeFileSync(path.join(out, `f_${t.toFixed(2)}.jpg`), await grab(t)); } catch (e) { console.log('ERR', t, e.message); } }
  } else {
    const fps = 30, N = 77 * fps;
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', '30', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = 0; i < N; i++) { const b = await grab(i / fps); if (!ff.stdin.write(b)) await new Promise(r => ff.stdin.once('drain', r)); if (i % 60 === 0) console.log('frame', i); }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
    fs.writeFileSync(out + '.steps.json', JSON.stringify(await page.evaluate(() => STEPLOG)));
  }
  if (errs.length) console.log('ERRORS:', errs.slice(0, 10).join('\n'));
  await browser.close();
})();
