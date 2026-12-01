// OJ RUN — ريندر الريلز والبوستات من قوالب HTML
// node render.cjs reel day03            → out/day03_reel.mp4
// node render.cjs reel day03 --stills 2,5,8,11   → build/day03_tXX.png
// node render.cjs post day03            → out/day03_post.png
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');

const ROOT = __dirname;
const days = JSON.parse(fs.readFileSync(path.join(ROOT, 'days.json'), 'utf8'));
const [kind, day, ...rest] = process.argv.slice(2);
const cfg = days[day];
if (!cfg) { console.error('يوم غير معروف:', day); process.exit(1); }
const stillsArg = rest.indexOf('--stills') >= 0 ? rest[rest.indexOf('--stills') + 1] : null;

function fill(tpl) {
  return fs.readFileSync(path.join(ROOT, 'src', tpl), 'utf8').replace(/\{\{(\w+)\}\}/g, (_, k) => cfg[k] ?? '');
}

(async () => {
  fs.mkdirSync(path.join(ROOT, 'build'), { recursive: true });
  fs.mkdirSync(path.join(ROOT, 'out'), { recursive: true });
  const isReel = kind === 'reel';
  const tpl = isReel ? cfg.reelTemplate : cfg.postTemplate;
  const page_ = path.join(ROOT, 'src', `_${day}_${kind}.html`);
  fs.writeFileSync(page_, fill(tpl));
  const W = 1080, H = isReel ? 1920 : 1350;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.goto('file://' + page_);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);

  const seek = (t) => page.evaluate((ms) => {
    for (const a of document.getAnimations()) { a.pause(); a.currentTime = ms; }
  }, t * 1000);

  if (!isReel) {
    await seek(1e6);
    const out = path.join(ROOT, 'out', `${day}_post.png`);
    await page.screenshot({ path: out });
    console.log(out);
  } else if (stillsArg) {
    for (const t of stillsArg.split(',').map(Number)) {
      await seek(t);
      const out = path.join(ROOT, 'build', `${day}_t${String(t).replace('.', '_')}.png`);
      await page.screenshot({ path: out });
      console.log(out);
    }
  } else {
    const fps = 30, dur = cfg.duration, n = Math.round(fps * dur);
    const fdir = path.join(ROOT, 'build', `${day}_frames`);
    fs.rmSync(fdir, { recursive: true, force: true }); fs.mkdirSync(fdir);
    for (let i = 0; i < n; i++) {
      await seek(i / fps);
      await page.screenshot({ path: path.join(fdir, `f${String(i).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 95 });
      if (i % 60 === 0) process.stdout.write(`${i}/${n} `);
    }
    await browser.close();
    const out = path.join(ROOT, 'out', `${day}_reel.mp4`);
    const audio = path.join(ROOT, cfg.audio);
    const args = ['-v', 'error', '-y', '-framerate', String(fps), '-i', path.join(fdir, 'f%04d.jpg')];
    if (fs.existsSync(audio)) args.push('-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k',
      '-af', `afade=t=out:st=${dur - 0.8}:d=0.8`, '-shortest');
    args.push('-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out);
    execFileSync('ffmpeg', args, { stdio: 'inherit' });
    console.log('\n' + out);
    return;
  }
  await browser.close();
})();
