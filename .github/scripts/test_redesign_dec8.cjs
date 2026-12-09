// Dom's approved steel redesign (Dec 8, 2026; apply_redesign_dec8.py): the 20 pages in a real browser, no external requests.
// Replaces test_wake_v3.cjs, whose pages all took the redesign. Static checks are in test_redesign_dec8.py.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const base = process.env.GHOSTHEART_TEST_BASE_URL || 'http://127.0.0.1:8765';
const PAGES = ['/', '/music/', '/apps/', '/here-to-help/', '/shop/', '/GhostHeart_Resources.html', '/GhostHeart_Projects.html',
  '/GhostHeart_Videos.html', '/apps/deal-vector/', '/apps/axiomara/', '/apps/deal-vector/privacy/', '/journal/',
  '/start-a-project/', '/GhostHeart_Story.html', '/GhostHeart_Version_Mission.html', '/GhostHeart_Quotes.html',
  '/GhostHeart_Privacy.html', '/follow/', '/vault/', '/wake-the-heart/'];
(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_EXECUTABLE || undefined});
  const context = await browser.newContext({reducedMotion: 'reduce'});
  const mailchimp = [];
  await context.route(/^https:\/\//, route => {
    const req = route.request();
    if (req.url().includes('list-manage.com/subscribe/post')) mailchimp.push(req.postData() || '');
    route.fulfill({status: 200, contentType: 'text/html', body: '<title>external</title>'});
  });
  const errors = [];
  const open = async (path, width = 390) => {
    const page = await context.newPage();
    page.on('pageerror', e => errors.push(path + ': ' + e));
    await page.setViewportSize({width, height: 860});
    const response = await page.goto(base + path);
    assert.equal(response.status(), 200, path);
    return page;
  };

  // Every page: loads clean, one heading, the six tabs, no sideways scroll on a phone or a laptop.
  for (const width of [390, 1280]) {
    for (const path of PAGES) {
      const page = await open(path, width);
      assert.equal(await page.locator('h1').count(), 1, path);
      assert.deepEqual(await page.locator('header nav.nav a').allInnerTexts(), ['HOME', 'MUSIC', 'APPS', 'WORK', 'SHOP', 'SUPPORT'], path);
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false, path + ' overflow at ' + width);
      await page.close();
    }
  }

  // Old addresses still forward (Dom, Nov 26 2026: Lives are off the site; Nov 8: older song notes forward to the Blog).
  let page = await open('/live/');
  await page.waitForURL(u => new URL(u).pathname === '/');
  await page.close();
  page = await open('/journal/cruel-something-needs-to-change.html');
  await page.waitForURL(/\/journal\/$/);
  await page.close();

  // Quote Vault: an old #quote-NN link opens that quote.
  page = await open('/GhostHeart_Quotes.html#quote-05');
  const fifth = await page.locator('#quote-05 span').innerText();
  await page.waitForFunction(text => document.getElementById('quote').textContent === text, fifth);
  await page.close();

  // How's Your Heart: a feeling gives an answer.
  page = await open('/vault/');
  await page.click('.mood[data-m="strength"]');
  await page.waitForFunction(() => document.getElementById('answer').textContent.trim().length > 0);
  await page.close();

  // Deal Vector calculator: the same sums as before the redesign.
  page = await open('/apps/deal-vector/');
  assert.equal(await page.locator('#o-profit').innerText(), '—');
  for (const [field, value] of [['sale', '100'], ['buy', '40'], ['ship', '5'], ['pct', '13.25'], ['fixed', '0.30']]) {
    await page.locator('#' + field).fill(value);
  }
  await page.click('#run');
  assert.match(await page.locator('#o-profit').innerText(), /41\.45/);
  assert.match(await page.locator('#o-fees').innerText(), /13\.55/);
  assert.match(await page.locator('#o-be').innerText(), /52\.22/);
  await page.close();

  // Silver Thread signup on Mission: posts the email straight to Mailchimp.
  page = await open('/GhostHeart_Version_Mission.html');
  await page.locator('form[action*="list-manage.com"] input[name=EMAIL]').fill('reader@example.com');
  const popup = page.waitForEvent('popup');
  await page.locator('form[action*="list-manage.com"] [type=submit]').click();
  await (await popup).waitForLoadState();
  assert.ok(mailchimp.some(body => body.includes('EMAIL=reader%40example.com')), mailchimp.join(' | '));
  await page.close();

  assert.deepEqual(errors, []);
  await browser.close();
  console.log('PASS redesign browser: 20 pages at phone and laptop width, old addresses forward, Quote Vault links, How\'s Your Heart, Deal Vector sums, Mailchimp signup.');
})().catch(e => { console.error(e); process.exit(1); });
