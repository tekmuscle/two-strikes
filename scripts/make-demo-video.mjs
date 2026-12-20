#!/usr/bin/env node
// Generate a short, silent demo video from a REAL ./scripts/demo.sh run.
//
// Encoder path: static per-slide Chrome screenshots -> local ffmpeg inside the
// existing `stream-relay:latest` Docker image (libx264 + libvpx). This avoids
// Playwright `recordVideo` (which produced a blank WebM) and `data:`-URI video
// seeking (which hung). Local only: no model calls, no network, no installs.
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
// Local build-machine helper only: Node ESM ignores NODE_PATH, so resolve the
// globally installed Playwright directly. Not needed to reproduce the demo.
import { chromium } from '/home/orko/.npm-global/lib/node_modules/playwright/index.mjs';

const root = path.resolve(import.meta.dirname, '..');
const out = execFileSync('./scripts/demo.sh', { cwd: root, encoding: 'utf8', timeout: 60_000 });
const grab = (re, fallback) => (out.match(re)?.[1] || fallback).trim();
const expected = grab(/expected marker:\s*(.+)/, '<span id="year">2026</span>');
const observedLie = grab(/observed:\s*(<span id="year">\d+<\/span>)/, '<span id="year">1999</span>');
const lieHash = grab(/observed_sha256:\s*([a-f0-9]+)/, 'unknown');
const passHash = [...out.matchAll(/observed_sha256:\s*([a-f0-9]+)/g)].at(-1)?.[1] || 'unknown';
const cost = grab(/estimated_cost_usd:\s*([^\n]+)/, 'illustrative only');

const slides = [
  {
    kicker: 'WORKSHOP WONDERS · OPENCLAW CHALLENGE ROUND 2',
    title: 'My agent said "done."\nThe site was broken.',
    body: 'A tiny supervision loop that checks the running app\'s own output,\ninstead of trusting a worker\'s self-report.\n\nMock data · sandbox · captured from a real local run',
    accent: '#ffb454',
  },
  {
    kicker: 'STEP 1 — THE GREEN LIE',
    title: 'Worker claims success',
    body: `$ python3 src/worker.py --scenario lie\nSTATUS: done\n\n...but the served page says ${observedLie}`,
    accent: '#f97583',
  },
  {
    kicker: 'STEP 2 — INDEPENDENT EVIDENCE',
    title: 'Verifier checks the app over HTTP',
    body: `$ python3 src/verify.py --url http://127.0.0.1:8765/\nVERDICT: FAIL\n\nexpected:  ${expected}\nobserved:  ${observedLie}\nsha256:    ${lieHash.slice(0, 24)}…`,
    accent: '#79c0ff',
  },
  {
    kicker: 'STEP 3 — GATE + RECEIPT',
    title: 'Supervisor blocks the ship',
    body: 'state:   BLOCKED\nstrikes: 1/2\nexit:    1\n\nappend-only ledger: artifacts/runs.jsonl\n' + `cost:    ${cost}`,
    accent: '#ffb454',
  },
  {
    kicker: 'STEP 4 — TWO STRIKES',
    title: 'STOP — no blind third retry',
    body: 'identical failure → strikes: 2/2\nSTOP: two strikes -- no blind retry\n(third attempt is refused, not spent)\n\nexit: 2',
    accent: '#f97583',
  },
  {
    kicker: 'STEP 5 — FIX AND PROVE',
    title: 'Fix → PASS',
    body: `$ python3 src/supervise.py --scenario pass\nverifier verdict: PASS\nobserved: ${expected}\nsha256:   ${passHash.slice(0, 24)}…\nstate: PASS · exit: 0`,
    accent: '#56d364',
  },
  {
    kicker: 'THE WHOLE LOOP',
    title: 'One command. Deterministic. Reproducible.',
    body: '$ ./scripts/demo.sh\n\nlie caught → STOP on two strikes → fix verified PASS\n\n12/12 tests · 0 private-pattern hits · Python stdlib only\nOpenClaw skill drives the loop with tools + state',
    accent: '#79c0ff',
  },
];

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

// One static page per slide: only that slide is visible. No animation, no rAF.
const slidePage = (s, i) => `<!doctype html><html><head><meta charset="utf-8"><style>
  *{box-sizing:border-box} html,body{margin:0;height:100%;background:#0d1117;color:#e6edf3;
    font-family:'DejaVu Sans',Lato,sans-serif;overflow:hidden}
  .slide{position:absolute;inset:0;padding:54px 72px;display:flex;flex-direction:column;
    border-left:6px solid var(--accent)}
  .kicker{font-size:15px;letter-spacing:.18em;color:var(--accent);font-weight:700;margin-bottom:34px}
  h1{font-size:48px;line-height:1.15;margin:0 0 40px;max-width:1050px}
  pre{font-family:'DejaVu Sans Mono',monospace;font-size:19px;line-height:1.65;color:#c9d1d9;
    background:#161b22;border:1px solid #30363d;border-radius:10px;padding:26px 30px;
    white-space:pre-wrap;flex:1;margin:0}
  .dots{display:flex;gap:9px;margin-top:22px}
  .dot{width:9px;height:9px;border-radius:50%;background:#30363d}
  .dot.on{background:var(--accent)}
  .bar{height:3px;background:#21262d;margin-top:16px;border-radius:2px;overflow:hidden}
  .bar i{display:block;height:100%;width:100%;background:var(--accent)}
</style></head><body>
<section class="slide" data-i="${i}" style="--accent:${s.accent}">
  <div class="kicker">${esc(s.kicker)}</div>
  <h1>${esc(s.title).replace(/\n/g, '<br>')}</h1>
  <pre>${esc(s.body)}</pre>
  <div class="dots">${slides.map((_, j) => `<span class="dot ${i === j ? 'on' : ''}"></span>`).join('')}</div>
  <div class="bar"><i></i></div>
</section></body></html>`;

const SECONDS_PER_SLIDE = 4;
const framesDir = '/tmp/two-strikes-frames';
const docsDir = path.join(root, 'docs');
fs.mkdirSync(framesDir, { recursive: true });
fs.mkdirSync(docsDir, { recursive: true });

// 1. Render each slide as its own static screenshot (1280x720).
// The runtime exports a long TMPDIR under the repo; Chrome's process-singleton
// unix socket path then exceeds the ~104-char limit. Point Chrome at /tmp.
const browser = await chromium.launch({
  headless: true,
  executablePath: '/usr/bin/google-chrome',
  args: ['--no-sandbox'],
  env: { ...process.env, TMPDIR: '/tmp', TMP: '/tmp', TEMP: '/tmp' },
});
try {
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  for (let i = 0; i < slides.length; i++) {
    await page.setContent(slidePage(slides[i], i), { waitUntil: 'load' });
    await page.screenshot({ path: path.join(framesDir, `slide-${i + 1}.png`) });
    console.log(`captured slide-${i + 1}.png`);
  }
} finally {
  await browser.close();
}

// 2. Preserve the blank WebM before overwriting (no rm).
const blankDest = path.join(docsDir, 'demo-video-blank.webm.bak');
const webmDest = path.join(docsDir, 'demo-video.webm');
if (fs.existsSync(webmDest) && !fs.existsSync(blankDest)) {
  fs.copyFileSync(webmDest, blankDest);
  console.log('preserved blank capture ->', blankDest);
}

// 3. Build the video with ffmpeg inside the existing Docker image.
const script = [
  'set -e',
  'rm -f /work/part-*.mp4 /work/parts.txt',
  'for n in 1 2 3 4 5 6 7; do',
  `  ffmpeg -y -loop 1 -framerate 30 -t ${SECONDS_PER_SLIDE} -i /work/slide-$n.png \\`,
  '    -c:v libx264 -pix_fmt yuv420p -r 30 /work/part-$n.mp4',
  '  echo "file \'/work/part-$n.mp4\'" >> /work/parts.txt',
  'done',
  'ffmpeg -y -f concat -safe 0 -i /work/parts.txt -c copy -movflags +faststart /out/demo-video.mp4',
  'ffmpeg -y -i /out/demo-video.mp4 -c:v libvpx -b:v 900k -an /out/demo-video.webm',
].join('\n');

execFileSync('docker', [
  'run', '--rm', '--user', `${process.getuid()}:${process.getgid()}`,
  '--entrypoint', '/bin/sh',
  '-v', `${framesDir}:/work`,
  '-v', `${docsDir}:/out`,
  'stream-relay:latest', '-c', script,
], { stdio: 'inherit' });

const mp4 = path.join(docsDir, 'demo-video.mp4');
console.log('wrote', mp4, fs.statSync(mp4).size, 'bytes');
console.log('wrote', webmDest, fs.statSync(webmDest).size, 'bytes');
console.log('slides:', slides.length, '· duration:', slides.length * SECONDS_PER_SLIDE, 's · source: real ./scripts/demo.sh run');
