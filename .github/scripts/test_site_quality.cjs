// Site quality guard (Dec 25, 2026): every page in sitemap.xml, plus the 404 page, in a real browser.
// Fails on: sideways scrolling at phone, tablet or laptop width; WCAG A/AA accessibility errors;
// a missing <main>; a script error; a missing local file; a missing or repeated title or description;
// a wrong canonical address; a missing share picture.
// Outside requests are blocked, so this never depends on another website being up.
const {chromium} = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const base = process.env.GHOSTHEART_TEST_BASE_URL || 'http://127.0.0.1:8765';
const ROOT = path.resolve(__dirname, '..', '..');
const SITE = 'https://www.myghostheart.com';
const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const WIDTHS = [320, 375, 390, 768, 1440];
const AXE_WIDTHS = new Set([390, 1440]);
const RULES = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'];

// Known and left alone on purpose. Each entry is the page, the axe rule, and why.
// The Showcase concept pieces keep the colors Dom approved on Dec 9, 2026; changing them needs his yes.
const ACCEPTED = {
  '/showcase/cedar-smoke-campaign/': ['color-contrast'],
  '/showcase/thaw-automation/': ['color-contrast'],
  '/showcase/thaw-records/': ['color-contrast'],
};

const pages = [...fs.readFileSync(path.join(ROOT, 'sitemap.xml'), 'utf8').matchAll(/<loc>([^<]+)<\/loc>/g)]
  .map(m => m[1].replace(SITE, ''));
if (pages.length < 20) throw new Error('sitemap.xml lists only ' + pages.length + ' pages');
pages.push('/404.html');

(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_EXECUTABLE || undefined});
  const problems = [];
  const titles = new Map(), descriptions = new Map();
  const once = (map, key, url, what) => {
    if (!key) problems.push(`${url}: no ${what}`);
    else if (map.has(key)) problems.push(`${url}: same ${what} as ${map.get(key)}`);
    else map.set(key, url);
  };

  async function check(url, width) {
    // bypassCSP only lets the axe script in; the pages' own policy is unchanged.
    const context = await browser.newContext({viewport: {width, height: width < 700 ? 800 : 900}, reducedMotion: 'reduce', bypassCSP: true});
    const page = await context.newPage();
    await page.route('**/*', route => route.request().url().startsWith(base) ? route.continue() : route.abort());
    page.on('pageerror', e => problems.push(`${url} at ${width}px: script error: ${e.message}`));
    page.on('response', r => { if (r.status() >= 400) problems.push(`${url}: ${r.status()} for ${r.url().replace(base, '')}`); });
    await page.goto(base + url, {waitUntil: 'load'});
    // Ask for every picture, including the ones lower down, and undo clipping that would hide sideways overflow.
    await page.evaluate(async () => {
      for (const img of document.images) img.loading = 'eager';
      await Promise.all([...document.images].map(img => img.complete || new Promise(done => { img.onload = img.onerror = done; })));
      await document.fonts.ready;
    });
    await page.addStyleTag({content: 'html,body{overflow-x:visible!important}'});
    const size = await page.evaluate(() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]);
    if (size[0] > size[1]) problems.push(`${url} at ${width}px: scrolls sideways (${size[0]}px wide)`);
    if (width === 390) {
      const head = await page.evaluate(() => ({
        title: document.title.trim(),
        description: document.querySelector('meta[name=description]')?.content.trim(),
        canonical: document.querySelector('link[rel=canonical]')?.getAttribute('href'),
        picture: document.querySelector('meta[property="og:image"]')?.content,
        main: document.querySelectorAll('main').length,
        badData: [...document.querySelectorAll('script[type="application/ld+json"]')].filter(s => { try { JSON.parse(s.textContent); } catch { return true; } }).length,
      }));
      once(titles, head.title, url, 'title');
      once(descriptions, head.description, url, 'description');
      if (head.canonical !== SITE + url) problems.push(`${url}: canonical is ${head.canonical}`);
      if (head.main !== 1) problems.push(`${url}: ${head.main} <main> elements, expected 1`);
      if (head.badData) problems.push(`${url}: structured data is not valid JSON`);
      if (!head.picture) problems.push(`${url}: no share picture (og:image)`);
      else if (head.picture.startsWith(SITE) && !fs.existsSync(path.join(ROOT, new URL(head.picture).pathname))) problems.push(`${url}: share picture is missing: ${head.picture}`);
    }
    if (AXE_WIDTHS.has(width)) {
      await page.evaluate(AXE);
      const found = await page.evaluate(rules => axe.run({runOnly: rules, resultTypes: ['violations']}).then(r => r.violations.map(v => ({id: v.id, help: v.help, count: v.nodes.length, first: v.nodes[0].target.join(' ')}))), RULES);
      for (const v of found) if (!(ACCEPTED[url] || []).includes(v.id)) problems.push(`${url} at ${width}px: ${v.id} (${v.count}): ${v.help}. First: ${v.first}`);
    }
    await context.close();
  }

  const jobs = pages.flatMap(url => WIDTHS.map(width => [url, width]));
  await Promise.all([1, 2, 3, 4].map(async () => { for (let job; (job = jobs.shift());) await check(...job); }));
  await browser.close();
  if (problems.length) {
    console.error('Site quality problems:\n- ' + [...new Set(problems)].sort().join('\n- '));
    process.exit(1);
  }
  console.log(`Site quality passed: ${pages.length} pages at ${WIDTHS.length} screen sizes.`);
})().catch(e => { console.error(e); process.exit(1); });
