// node src/render_animatic.cjs [--stills 0.5,5,12]  → preview_zero_km_v01_DRAFT.mp4
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const D = path.resolve(__dirname, '..'), FPS = 25, DUR = +(process.env.DUR || 34);
const si = process.argv.indexOf('--stills');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, process.env.PAGE || "reel.html"));
  await p.evaluate(() => document.fonts.ready);
  const seek = (t) => p.evaluate((t) => {
    for (const a of document.getAnimations()) { a.pause(); a.currentTime = t * 1000; }
  }, t);
  const tmp = path.join(D, 'build'); fs.rmSync(tmp, { recursive: true, force: true }); fs.mkdirSync(tmp);
  if (si > 0) {
    for (const t of process.argv[si + 1].split(',').map(Number)) { await seek(t); await p.screenshot({ path: path.join(tmp, `t${t}.png`) }); }
    await b.close(); return;
  }
  const n = FPS * DUR;
  for (let i = 0; i < n; i++) { await seek(i / FPS); await p.screenshot({ path: path.join(tmp, `f${String(i).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 92 }); }
  await b.close();
  const out = path.join(D, process.env.OUT || 'preview_zero_km_v01_DRAFT.mp4');
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-i', path.join(tmp, 'f%04d.jpg'),
    '-i', path.join(D, "audio", process.env.AUDIO || "mix_v01.wav"), '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium',
    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], { stdio: 'inherit' });
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(out);
})();
