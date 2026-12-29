// capture_site.mjs — step 3 (steal the brand): full-page screenshot + section map + auto crops + 1080-wide page for B-roll.
// usage: node capture_site.mjs <url> <assets_dir> [--width 1280] [--no-crops]
// needs: npm i playwright (in the project), first run downloads Chromium unless PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD.
// outputs: <assets_dir>/site-full.png, sections.json, palette.json, site/<slug>.png (one crop per section ≥150 px), broll/page-1080.png
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
// playwright is resolved from the CURRENT project (npm i playwright there), not from the skill folder
const require = createRequire(path.join(process.cwd(), 'package.json')); const { chromium } = require('playwright');
const [url, outDir] = process.argv.slice(2); if (!url || !outDir) { console.error('usage: capture_site.mjs <url> <assets_dir>'); process.exit(1); }
const width = Number((process.argv.find(a => a.startsWith('--width=')) || '--width=1280').split('=')[1]);
fs.mkdirSync(path.join(outDir, 'site'), { recursive: true }); fs.mkdirSync(path.join(outDir, 'broll'), { recursive: true });
const browser = await chromium.launch({ headless: true });
const ctx = await browser.newContext({ viewport: { width, height: 800 }, deviceScaleFactor: 2 });
const page = await ctx.newPage();
await page.goto(url, { waitUntil: 'networkidle', timeout: 60000 });
await page.addStyleTag({ content: '[id*="cookie"],[class*="cookie"],[class*="consent"],[class*="chat"],[class*="intercom"],[class*="crisp"],[class*="hubspot"]{display:none!important}' });
await page.waitForTimeout(1200);
const full = path.join(outDir, 'site-full.png'); await page.screenshot({ path: full, fullPage: true });
const sections = await page.evaluate(() => Array.from(document.querySelectorAll('header, section, footer, main > div, article')).map(e => { const r = e.getBoundingClientRect(); return { tag: e.tagName.toLowerCase(), id: e.id, cls: (e.className || '').toString().slice(0, 40), top: Math.round(r.top + scrollY), height: Math.round(r.height), text: (e.innerText || '').trim().slice(0, 80).replace(/\n/g, ' | ') }; }).filter(s => s.height >= 150));
const palette = await page.evaluate(() => { const c = {}; for (const el of document.querySelectorAll('*')) { const cs = getComputedStyle(el); for (const k of ['color', 'backgroundColor', 'borderColor']) { const v = cs[k]; if (v && v !== 'rgba(0, 0, 0, 0)') c[v] = (c[v] || 0) + 1; } } return Object.entries(c).sort((a, b) => b[1] - a[1]).slice(0, 24); });
const fonts = await page.evaluate(() => { const c = {}; for (const el of document.querySelectorAll('h1,h2,h3,p,a,button,span')) { const f = getComputedStyle(el).fontFamily; c[f] = (c[f] || 0) + 1; } return Object.entries(c).sort((a, b) => b[1] - a[1]).slice(0, 6); });
fs.writeFileSync(path.join(outDir, 'sections.json'), JSON.stringify(sections, null, 1));
fs.writeFileSync(path.join(outDir, 'palette.json'), JSON.stringify({ colors: palette, fonts }, null, 1));
await browser.close();
// crops + 1080-wide page (sharp-free: use ffmpeg)
import { execSync } from 'node:child_process';
const H = Number(execSync(`ffprobe -v error -show_entries stream=height -of csv=p=0 "${full}"`).toString().trim());
const Wpx = Number(execSync(`ffprobe -v error -show_entries stream=width -of csv=p=0 "${full}"`).toString().trim());
execSync(`ffmpeg -nostdin -v error -y -i "${full}" -vf scale=1080:-2 "${path.join(outDir, 'broll', 'page-1080.png')}"`);
if (!process.argv.includes('--no-crops')) {
  let k = 0;
  for (const s of sections) {
    const slug = (s.id || s.cls.split(' ')[0] || s.tag).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || `section-${k}`;
    const y = Math.max(0, s.top * 2 - 20), h = Math.min(H - y, s.height * 2 + 40); if (h < 200) continue;
    execSync(`ffmpeg -nostdin -v error -y -i "${full}" -vf "crop=${Wpx}:${h}:0:${y}" "${path.join(outDir, 'site', `${String(k).padStart(2, '0')}-${slug}.png`)}"`); k++;
  }
  console.log(`crops: ${k} → ${outDir}/site/`);
}
console.log(`full page ${Wpx}x${H} → ${full}\nsections: ${sections.length} (see sections.json) · palette.json written · broll/page-1080.png`);
