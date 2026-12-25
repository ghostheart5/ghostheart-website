// Runs Lighthouse (phone settings) on key pages of the local copy and fails under these scores.
// The goals are speed 90 and accessibility 95; the speed limit is 85 because shared machines vary.
const {execFileSync} = require('node:child_process');
const base = process.env.GHOSTHEART_TEST_BASE_URL || 'http://127.0.0.1:8765';
const PAGES = ['/', '/music/', '/GhostHeart_Videos.html', '/shop/', '/journal/', '/here-to-help/', '/GhostHeart_Projects.html', '/woman-behind-the-scenes/'];
const LIMITS = {performance: 85, accessibility: 95, 'best-practices': 90, seo: 95};
let failed = false;
for (const page of PAGES) {
  const out = execFileSync(process.env.LIGHTHOUSE_BIN || 'lighthouse',
    [base + page, '--quiet', '--chrome-flags=--headless --no-sandbox', '--output=json', '--output-path=stdout', '--only-categories=' + Object.keys(LIMITS)],
    {encoding: 'utf8', maxBuffer: 1 << 28, stdio: ['ignore', 'pipe', 'ignore']});
  const report = JSON.parse(out);
  const scores = Object.keys(LIMITS).map(k => [k, Math.round(report.categories[k].score * 100)]);
  const low = scores.filter(([k, v]) => v < LIMITS[k]);
  failed ||= low.length > 0;
  console.log(`${low.length ? 'LOW ' : 'ok  '} ${page} ${scores.map(s => s.join(' ')).join(', ')}, largest paint ${report.audits['largest-contentful-paint'].displayValue}, layout shift ${report.audits['cumulative-layout-shift'].displayValue}`);
}
process.exit(failed ? 1 : 0);
