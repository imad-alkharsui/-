// Render build/index.html frame by frame (deterministic seek) and pipe into ffmpeg.
// node export.mjs <index.html> <out.mp4> [fps] [extra query string, e.g. "&vo=assets/vo.m4a"]
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process';
const { chromium } = createRequire(import.meta.url)('playwright');
const [file, out, fpsArg = '30', qs = '', audio = ''] = process.argv.slice(2); const FPS = +fpsArg;
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('pageerror', e => console.log('pageerror:', e.message));
await p.goto('file://' + file + '?clean=1' + qs);
await p.waitForFunction('window.OPENER && window.OPENER.ready && window.OPENER.clipsReady()', { timeout: 60000 });
const DUR = await p.evaluate(() => window.OPENER.DURATION), N = Math.ceil(DUR * FPS);
const args = ['-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-'];
if (audio) args.push('-i', audio, '-map', '0:v', '-map', '1:a', '-af', 'apad', '-c:a', 'aac', '-b:a', '192k', '-t', String(DUR));
args.push('-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out);
const ff = spawn('ffmpeg', args, { stdio: ['pipe', 'ignore', 'inherit'] });
for (let i = 0; i < N; i++) {
  await p.evaluate(async t => { await window.OPENER.seekFrame(t); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); }, i / FPS);
  const buf = await p.screenshot({ type: 'jpeg', quality: 95 });
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  if (i % FPS === 0) process.stdout.write(`\r${i}/${N}`);
}
ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close(); console.log('\nsaved', out);
