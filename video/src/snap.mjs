// Snapshot key seconds of build/index.html into a contact sheet. node snap.mjs <index.html> <outdir> t1 t2 ...
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
import { mkdir } from 'node:fs/promises';
const [file, out, ...ts] = process.argv.slice(2);
await mkdir(out, { recursive: true });
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
p.on('console', m => { if (m.type() === 'error') console.log('console:', m.text()); }); p.on('pageerror', e => console.log('pageerror:', e.message));
await p.goto('file://' + file + '?clean=1' + (process.env.QS || ''));
await p.waitForFunction('window.OPENER && window.OPENER.ready && window.OPENER.clipsReady()', { timeout: 60000 });
for (const t of ts) { await p.evaluate(async t => { await window.OPENER.seekFrame(+t); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); }, t);
  await p.screenshot({ path: `${out}/s_${String(t).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 70 }); }
await b.close(); console.log('done');
