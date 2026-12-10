#!/usr/bin/env node
// Rook Studio — frame renderer. Reads <out>/timeline.json (from audio.py), renders with Chromium,
// encodes with ffmpeg, muxes <out>/master.wav. Local only.
//
//   node render.cjs <out> --stills [--shots S01,S05] [--at 0.6]   one PNG per shot + contact sheet
//   node render.cjs <out> [--scale 0.5] [--workers 3] [--from 0 --to 300] [--name draft]
const fs = require('fs'), path = require('path'), { spawn, execFileSync } = require('child_process');
const { chromium } = require('playwright');

const args = process.argv.slice(2);
const out = path.resolve(args[0] || '.');
const opt = k => { const i = args.indexOf('--' + k); return i >= 0 ? (args[i + 1] && !args[i + 1].startsWith('--') ? args[i + 1] : true) : undefined; };
const TL = JSON.parse(fs.readFileSync(path.join(out, 'timeline.json'), 'utf8'));
const scale = parseFloat(opt('scale') || '1');
const W = Math.round(TL.width * scale / 2) * 2, H = Math.round(TL.height * scale / 2) * 2;
const stageUrl = 'file://' + path.join(__dirname, 'stage', 'stage.html');
const paperUrl = 'data:image/png;base64,' + fs.readFileSync(path.join(out, 'paper.png')).toString('base64');

async function openPage(browser) {
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  page.on('pageerror', e => console.error('PAGE ERROR', e.message));
  await page.goto(stageUrl);
  await page.evaluate(([tl, p]) => window.initStage(tl, p), [TL, paperUrl]);
  await page.evaluate(() => document.fonts.ready);
  return page;
}

async function stills() {
  const browser = await chromium.launch();
  const page = await openPage(browser);
  const dir = path.join(out, 'stills'); fs.mkdirSync(dir, { recursive: true });
  for (const f of fs.readdirSync(dir)) fs.unlinkSync(path.join(dir, f));
  const only = opt('shots') ? String(opt('shots')).split(',') : null;
  const at = parseFloat(opt('at') || '0.6');
  for (const s of TL.shots) {
    if (only && !only.includes(s.id)) continue;
    const fr = Math.floor((s.start + s.dur * at) * TL.fps);
    await page.evaluate(i => window.renderFrame(i), fr);
    await page.screenshot({ path: path.join(dir, `${s.id}.png`) });
  }
  await browser.close();
  const n = fs.readdirSync(dir).length, cols = Math.min(6, n), rows = Math.ceil(n / cols);
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-pattern_type', 'glob', '-i', path.join(dir, '*.png'),
    '-vf', `scale=270:-1,tile=${cols}x${rows}:padding=6:color=white`, '-frames:v', '1', path.join(out, 'contact.png')]);
  console.log(`stills: ${n} -> ${dir}  contact sheet -> ${path.join(out, 'contact.png')}`);
}

function encoder(file) {
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(TL.fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', file], { stdio: ['pipe', 'inherit', 'inherit'] });
  return ff;
}

async function renderRange(browser, a, b, file, tag) {
  const page = await openPage(browser);
  const ff = encoder(file);
  const t0 = Date.now();
  for (let i = a; i < b; i++) {
    await page.evaluate(k => window.renderFrame(k), i);
    const buf = await page.screenshot({ type: 'jpeg', quality: 94 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if ((i - a) % 300 === 0) console.log(`[${tag}] ${i - a}/${b - a} frames (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await page.close();
}

async function video() {
  const total = TL.frames;
  const from = parseInt(opt('from') || '0'), to = Math.min(total, parseInt(opt('to') || String(total)));
  const workers = parseInt(opt('workers') || '3');
  const name = opt('name') || (scale < 1 ? 'draft' : TL.id || 'episode');
  const tmp = path.join(out, 'segments'); fs.mkdirSync(tmp, { recursive: true });
  const browser = await chromium.launch();
  const per = Math.ceil((to - from) / workers), jobs = [], files = [];
  for (let w = 0; w < workers; w++) {
    const a = from + w * per, b = Math.min(to, a + per); if (a >= b) continue;
    const f = path.join(tmp, `seg${w}.mp4`); files.push(f);
    jobs.push(renderRange(browser, a, b, f, 'w' + w));
  }
  await Promise.all(jobs);
  await browser.close();
  fs.writeFileSync(path.join(tmp, 'list.txt'), files.map(f => `file '${f}'`).join('\n'));
  const final = path.join(out, `${name}.mp4`);
  const ss = (from / TL.fps).toFixed(3), dur = ((to - from) / TL.fps).toFixed(3);
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(tmp, 'list.txt'),
    '-ss', ss, '-t', dur, '-i', path.join(out, 'master.wav'),
    '-vf', 'noise=alls=3:allf=t', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', '-r', String(TL.fps),
    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-shortest', '-movflags', '+faststart', final], { stdio: 'inherit' });
  console.log('video ->', final);
}

(opt('stills') ? stills() : video()).catch(e => { console.error(e); process.exit(1); });
