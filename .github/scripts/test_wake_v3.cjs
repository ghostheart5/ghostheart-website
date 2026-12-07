// Wake the Heart site (prototype v3, confirmed by Dom Nov 6 2026): the new pages in a real browser, no external requests.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const base = process.env.GHOSTHEART_TEST_BASE_URL || 'http://127.0.0.1:8765';
const PAGES = ['/', '/wake-the-heart/', '/music/', '/GhostHeart_Videos.html', '/GhostHeart_Story.html', '/journal/',
  '/vault/', '/here-to-help/', '/GhostHeart_Projects.html', '/follow/', '/GhostHeart_Resources.html', '/GhostHeart_Privacy.html'];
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
  const open = async (path, when, width = 390) => {
    const page = await context.newPage();
    page.on('pageerror', e => errors.push(path + ': ' + e));
    await page.setViewportSize({width, height: 860});
    if (when) await page.clock.install({time: new Date(when)});
    const response = await page.goto(base + path);
    assert.equal(response.status(), 200, path);
    return page;
  };

  // Every page: loads clean, one heading, no sideways scroll on a phone or a laptop, phone menu opens.
  for (const width of [390, 1280]) {
    for (const path of PAGES) {
      const page = await open(path, null, width);
      assert.equal(await page.locator('h1').count(), 1, path);
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false, path + ' overflow at ' + width);
      // Dom, Nov 26 2026 (grade fix 7): every page, Home and the new-look pages too, has a Menu button on a phone.
      if (width === 390) {
        const btn = path === '/' ? '#nh-menu-btn' : '#menu-btn';
        const nav = path === '/' ? '#nh-nav' : '#menu';
        assert.equal(await page.locator(nav).isVisible(), false, path + ' menu starts closed');
        await page.click(btn);
        assert.equal(await page.getAttribute(btn, 'aria-expanded'), 'true', path + ' menu');
        assert.equal(await page.locator(nav).isVisible(), true, path + ' menu opens');
        assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false, path + ' open menu overflow');
      } else {
        assert.equal(await page.locator(path === '/' ? '#nh-menu-btn' : '#menu-btn').isVisible(), false, path + ' no Menu button on a laptop');
      }
      await page.close();
    }
  }

  // Home (Dom, Nov 11 2026): Protected by GhostHeart (apply_protector_home.py). The Vault, About, Live and Merch open on the page.
  // Dom, Nov 21 2026: nothing should say veterans anymore (apply_no_veterans_home.py), so the Week 01 block is gone.
  let page = await open('/', '2026-11-11T18:00:00Z', 1280);  // laptop width: the tabs are in the bar (phones use the Menu button)
  assert.equal(await page.locator('.feat2:visible').count(), 1);
  assert.match(await page.locator('.feat2:visible .deck h3').innerText(), /The Parts You Hide/i);
  assert.doesNotMatch(await page.locator('body').innerText(), /veteran/i);
  assert.ok((await page.locator('#q-text').innerText()).length > 10, 'daily line');
  assert.equal(await page.locator('#v-vault').isVisible(), false);
  await page.click('header.top a[href="#vault"]');
  await page.locator('#v-vault').waitFor();
  // Dec 2 2026: Awakening (7) and You're Not God (3) join the Vault, audio only, apart from the campaign.
  assert.equal(await page.locator('.gh-campaign-song button[data-play="the-heart-wakes"]').count(), 1, 'The Heart Wakes songs (grade fix 1: the veterans song is off)');
  assert.equal(await page.locator('#albums [data-album="awakening"] .trk').count(), 7);
  assert.equal(await page.locator('#albums [data-album="youre-not-god"] .trk').count(), 3);
  assert.equal(await page.locator('#albums .trk').count(), 10);
  assert.equal(await page.locator('#vcount').innerText(), '11 songs, 6 videos, 17 quotes in the Vault.');
  assert.ok(!(await page.locator('#v-vault').innerText()).toLowerCase().includes(Buffer.from('VG8gVGhvc2UgV2hvIFNlcnZlZA==', 'base64').toString().toLowerCase()));
  assert.equal(await page.locator('#v-vault a[href="https://www.youtube.com/watch?v=-ZtyZCxKBM8"]').count(), 1, 'Too Small, public video');
  // Dom, Nov 26 2026 (grade fix 4): Lives are off the site, no Live tab.
  assert.equal(await page.locator('header.top a[href="#live"]').count(), 0);
  assert.equal(await page.locator('#fire-in').count(), 0);
  await page.click('header.top a[href="#merch"]');
  assert.equal(await page.locator('#v-merch .gh-merch-collection').count(), 5);   // Dec 2 (later): the veterans tribute design back (Dom: "A VETERANS TRIBUTE SHOULD A WEAR THE HEART TAB TOO"). Dom, Nov 22 2026: Trans Heart and You Can't Change Us added; Nov 26: the veterans song off (grade fix 1); Dec 2: Call Me and Freedom in, Still Here and Take Up Space out, then You Can't Change Us and Human Too out
  assert.equal(await page.locator('header.top a[href="/here-to-help/"]').count(), 1);
  await page.close();
  // Week 2 (Dom, Nov 14 2026, apply_week2_home.py): The Parts You Hide takes over at 7 PM Central on Sunday, Nov 15.
  for (const [when, title] of [['2026-11-16T00:59:00Z', /The Parts You Hide/i], ['2026-11-16T01:00:00Z', /The Parts You Hide/i],
                               ['2026-11-16T17:59:00Z', /The Parts You Hide/i], ['2026-11-18T18:00:00Z', /The Parts You Hide/i],
                               ['2026-11-23T00:59:00Z', /The Parts You Hide/i]]) {
    page = await open('/', when);
    assert.equal(await page.locator('.feat2:visible').count(), 1, when);
    assert.match(await page.locator('.feat2:visible .deck h3').innerText(), title, when);
    if (String(title).includes('Parts')) assert.equal(await page.locator('[data-week2-video]').getAttribute('href'),
      when < '2026-11-16T18:00:00Z' ? 'https://www.youtube.com/@GhostHeart-M95RTK' : 'https://www.youtube.com/watch?v=XfF_B-_ZNxM', when);
    if (String(title).includes('Parts')) assert.match(await page.locator('.feat2:visible .also2').innerText(), /The Man Beneath the Moon/, when);
    await page.close();
  }
  // Week 3 (apply_week3_home.py): from 7 PM Central Sun Nov 22. Dom, Nov 23 2026: Kitchen is the feature,
  // Too Small is the "Also this week" line (video Wed Nov 25 4 PM).
  for (const when of ['2026-11-23T01:00:00Z', '2026-11-23T02:30:00Z', '2026-11-23T21:59:00Z', '2026-11-23T22:00:00Z',
                      '2026-11-25T21:59:00Z', '2026-11-25T22:00:00Z', '2026-11-26T18:00:00Z']) {
    page = await open('/', when);
    assert.equal(await page.locator('.feat2:visible').count(), 1, when);
    assert.match(await page.locator('.feat2:visible .deck h3').innerText(), /When It Isn.t Your Kitchen/i, when);
    assert.match(await page.locator('.feat2:visible .stamp').innerText(), /Week 03 . When It Isn.t Your Kitchen/i, when);
    assert.equal(await page.locator('.feat2:visible a[href="tel:18007997233"]').count(), 1, when);
    assert.equal(await page.locator('[data-week3-kitchen]').getAttribute('href'),
      when < '2026-11-23T22:00:00Z' ? 'https://www.youtube.com/@GhostHeart-M95RTK' : 'https://www.youtube.com/watch?v=z00btt9OHWg', when);
    assert.equal(await page.locator('[data-week3-song]').getAttribute('href'), 'https://www.youtube.com/watch?v=-ZtyZCxKBM8', when);  // grade fix 2
    const deck = await page.locator('.feat2:visible .deck').innerText();
    assert.doesNotMatch(deck, /Sunday, Nov 22|8 PM/i, when);
    assert.match(deck, when < '2026-11-23T22:00:00Z' ? /Monday, Nov 23, 4 PM Central/i : /Music video out now/i, when);
    assert.match(deck, /Also this week[\s\S]*Too Small is on YouTube now/i, when);  // grade fix 3
    assert.doesNotMatch(await page.locator('body').innerText(), /Out tonight at 8 PM/i, when);
    await page.close();
  }
  // Week 4 (Dom, Nov 18 2026, apply_week4_home.py): Grief Awareness Week, Why Didn't You Call, from 7 PM Central Sun Nov 29.
  for (const [when, title] of [['2026-11-30T00:59:00Z', /When It Isn.t Your Kitchen/i], ['2026-11-30T01:00:00Z', /Why Didn.t You Call/i],
                               ['2026-11-30T21:59:00Z', /Why Didn.t You Call/i], ['2026-11-30T22:00:00Z', /Why Didn.t You Call/i],
                               ['2026-12-02T23:00:00Z', /Why Didn.t You Call/i], ['2026-12-06T15:59:00Z', /Why Didn.t You Call/i]]) {
    page = await open('/', when);
    assert.equal(await page.locator('.feat2:visible').count(), 1, when);
    assert.match(await page.locator('.feat2:visible .deck h3').innerText(), title, when);
    if (String(title).includes('Call')) {
      assert.equal(await page.locator('.feat2:visible a[href="tel:988"]').count(), 1, when);
      assert.equal(await page.locator('.feat2:visible a[href="sms:988"]').count(), 1, when);
      const deck = await page.locator('.feat2:visible .deck').innerText();
      // Dom, Dec 2 2026 ("Update the whole site", apply_week5_home.py): the video is out since Mon Nov 30, 4 PM Central.
      const out = when >= '2026-11-30T22:00:00Z';
      assert.match(deck, out ? /Music video out now/i : /Monday, 4 PM CT on YouTube/i, when);
      assert.equal(await page.locator('[data-week4-video]').getAttribute('href'),
        out ? 'https://www.youtube.com/watch?v=drIAlxNMWTo' : 'https://www.youtube.com/@GhostHeart-M95RTK', when);
      assert.doesNotMatch(deck, /Freedom/i, when);  // grief week keeps only this song (Dom, Nov 19)
      assert.doesNotMatch(await page.locator('body').innerText(), /Get the Chance/i, when); // cancelled (Dom, Nov 19)
      assert.doesNotMatch(await page.locator('body').innerText(), /I Can.t/i, when);
      assert.match(await page.title(), /GhostHeart Studios.*Apparel.*Apps.*Website Design/, when);
    }
    await page.close();
  }
  // Week 5 (Dom, Dec 2 2026, apply_week5_home.py): Freedom Belongs to Everyone from 10 AM Central Sun Dec 6 (the video premiere).
  for (const when of ['2026-12-06T16:00:00Z', '2026-12-09T18:00:00Z']) {
    page = await open('/', when);
    assert.equal(await page.locator('.feat2:visible').count(), 1, when);
    assert.match(await page.locator('.feat2:visible .deck h3').innerText(), /Freedom Belongs to Everyone/i, when);
    assert.equal(await page.locator('.feat2:visible [data-week5-video]').getAttribute('href'), 'https://www.youtube.com/watch?v=9OXkrmGihLk', when);
    assert.match(await page.locator('.feat2:visible').innerText(), /Human Rights Day is Thursday, Dec 10/i, when);
    await page.close();
  }
  // No JavaScript: Week 4 is the page's own default now.
  {
    const nojs = await browser.newContext({javaScriptEnabled: false});
    await nojs.route(/^https:\/\//, route => route.fulfill({status: 200, contentType: 'text/html', body: ''}));
    const p = await nojs.newPage();
    await p.goto(base + '/');
    assert.equal(await p.locator('.feat2:visible').count(), 1, 'no-JS featured week');
    assert.match(await p.locator('.feat2:visible .deck h3').innerText(), /Why Didn.t You Call/i);
    await nojs.close();
  }
  // Out as videos: Freedom joins the Vault list at its premiere.
  for (const [when, n] of [['2026-12-06T15:59:00Z', 6], ['2026-12-06T16:00:00Z', 7]]) {
    page = await open('/', when, 1280);  // laptop width: the tabs are in the bar
    await page.click('header.top a[href="#vault"]');
    await page.locator('#v-vault').waitFor();
    assert.equal(await page.locator('#nv-vidlist li:visible').count(), n, when);
    assert.equal(await page.locator('#nv-lines blockquote').count(), 17, when);   // Dom, Dec 2 2026: the lines are in the Vault
    await page.close();
  }
  // The live message counts the rows a visitor can see, including a premiere while a search is open.
  {
    const vaultPage = await open('/#vault', '2026-12-06T15:59:00Z', 1280);
    const search = vaultPage.locator('#vq');
    const checkResults = async (message, songs, videos, quotes) => {
      assert.equal(await vaultPage.locator('#vcount').innerText(), message);
      assert.equal(await vaultPage.locator('#albums .trk:visible, .gh-campaign-song button:visible').count(), songs, message);
      assert.equal(await vaultPage.locator('#nv-vidlist li:visible').count(), videos, message);
      assert.equal(await vaultPage.locator('#nv-lines blockquote:visible').count(), quotes, message);
      assert.equal(await vaultPage.locator('#nv-vids').isVisible(), videos > 0, message);
      assert.equal(await vaultPage.locator('#nv-lines').isVisible(), quotes > 0, message);
      assert.equal(await vaultPage.locator('#vempty').isVisible(), songs + videos + quotes === 0, message);
    };
    await vaultPage.locator('#v-vault').waitFor();
    await checkResults('11 songs, 6 videos, 17 quotes in the Vault.', 11, 6, 17);
    await search.fill('Awakening');
    await checkResults('7 songs found.', 7, 0, 0);
    await search.fill("Why Didn't You Call");
    await checkResults('1 video found.', 0, 1, 0);
    await search.fill("can't fight");
    await checkResults('1 quote found.', 0, 0, 1);
    await search.fill('  TOO  ');
    await checkResults('1 song, 1 video found.', 1, 1, 0);
    await search.fill('door');
    await checkResults('1 song, 1 quote found.', 1, 0, 1);
    await search.fill('not-a-vault-entry');
    await checkResults('No results found.', 0, 0, 0);
    await search.fill('');
    await vaultPage.getByRole('button', {name: 'I’m thinking about love'}).click();
    await checkResults('3 songs, 1 video found.', 3, 1, 0);
    await search.fill('Freedom Belongs to Everyone');
    await vaultPage.getByRole('button', {name: 'Everything', exact: true}).click();
    await checkResults('No results found.', 0, 0, 0);
    await vaultPage.clock.fastForward(62_000);
    await checkResults('1 video found.', 0, 1, 0);
    assert.equal(await vaultPage.locator('#nv-vidlist li:visible .ti').textContent(), 'Freedom Belongs to Everyone');
    await search.fill('');
    await checkResults('11 songs, 7 videos, 17 quotes in the Vault.', 11, 7, 17);
    await vaultPage.close();
  }
  page = await open('/#thread');
  assert.equal(await page.locator('#v-home').isVisible(), true, 'old /#thread links land on the home page');
  await page.close();
  // The Music page's album list follows the same opening time.
  page = await open('/music/', '2026-11-09T17:59:00Z');
  assert.equal(await page.locator('#album-songs audio').count(), 0, 'Music page waits for the premiere');
  await page.close();
  page = await open('/music/', '2026-11-09T18:00:00Z');
  assert.equal(await page.locator('#album-songs audio').count(), 1);
  assert.equal(await page.locator('#music-videos a[href^="https://www.youtube.com/watch?v="]').count(), 6, 'Music lists the songs out as videos');
  assert.equal(await page.locator('#music-videos a[href="https://www.youtube.com/watch?v=9OXkrmGihLk"]').isVisible(), false, 'Freedom waits for its premiere');
  await page.close();
  // Dom, Nov 8 2026: the campaign page is on again (confirmed prototype).
  page = await open('/wake-the-heart/');
  assert.match(await page.locator('h1').innerText(), /Wake the\s*Heart/i);
  assert.equal(new URL(page.url()).pathname, '/wake-the-heart/');
  await page.close();

  // Dom, Nov 26 2026 (grade fix 4): the old Lives address forwards to Home.
  page = await open('/live/');
  await page.waitForURL(u => new URL(u).pathname === '/');
  await page.close();

  // Blog: Dom, Nov 8 2026: older songs off everywhere; the Blog waits for The Heart Wakes notes,
  // and an old song note forwards to it.
  page = await open('/journal/');
  assert.equal(await page.locator('.nb-item').count(), 0);
  assert.match(await page.locator('.nb-empty').innerText(), /The Heart Wakes/);
  await page.close();
  page = await open('/journal/cruel-something-needs-to-change.html');
  await page.waitForURL(/\/journal\/$/);
  await page.close();

  // Heart Dial: a feeling gives one pick with a working link on this site or outside it.
  page = await open('/vault/');
  await page.click('.dial-m[data-m="strength"]');
  await page.locator('.dial-out a.btn').waitFor();
  const href = await page.locator('.dial-out a.btn').getAttribute('href');
  assert.ok(/^https:\/\//.test(href) || PAGES.includes(href.split('#')[0]), href);
  // Audit Dec 3 2026 (GH-02): every time choice on show gives a pick, for every feeling. No choice that always comes back empty.
  const dialChoices = await page.locator('.dial-how .chip').evaluateAll(list => list.map(c => c.dataset.h));
  assert.ok(dialChoices.includes('') && dialChoices.includes('line'), String(dialChoices));
  for (const feeling of await page.locator('.dial-m').all()) for (const choice of dialChoices) {
    await feeling.click(); await page.click(`.dial-how .chip[data-h="${choice}"]`);
    assert.equal(await page.locator('.dial-out a.btn').count(), 1, 'Heart Dial has a pick for time choice "' + choice + '"');
  }
  await page.close();

  // Audit Dec 3 2026 (GH-01): on Films, a video waiting for its date is not on show, and comes on show at its time.
  page = await open('/GhostHeart_Videos.html', '2026-12-06T15:59:55Z', 1280);
  assert.equal(await page.locator('#film-freedom-belongs-to-everyone').isVisible(), false);
  assert.equal(await page.locator('a[href*="9OXkrmGihLk"]:visible').count(), 0);
  await page.clock.fastForward(7000);
  assert.equal(await page.locator('#film-freedom-belongs-to-everyone').isVisible(), true);
  await page.close();

  // Old deep links still land on the right card.
  // Dom, Nov 8 2026: older songs left Music, so /music/#song-cruel just opens Music.
  for (const [path, id] of [['/music/#song-cruel', 'album-songs'], ['/GhostHeart_Videos.html#film-rebellion', 'film-the-heart-wakes'],
                            ['/GhostHeart_Story.html#behind-the-scars', 'behind-the-scars']]) {
    page = await open(path);
    assert.equal(await page.locator('#' + id).count(), 1, path);
    await page.close();
  }

  // Silver Thread: posts the email straight to Mailchimp.
  page = await open('/');
  await page.fill('#join-email', 'fan@example.com');
  await Promise.all([page.waitForURL(/list-manage\.com/), page.click('#thread form.js-thread button[type=submit]')]);
  assert.ok(mailchimp.some(body => body.includes('EMAIL=fan%40example.com')), 'Mailchimp got the email');
  await page.close();

  // Commercial quality: stable metadata, featured shopping links, app showcase and honest quote flow.
  page = await open('/', '2026-12-02T23:00:00Z', 390);
  assert.match(await page.title(), /GhostHeart Studios.*Apparel.*Apps.*Website Design/);
  assert.equal(await page.locator('.gh-commercial-links a').count(), 3);
  assert.equal(await page.locator('.nh-wear').count(), 0);   // Dom, Dec 2 2026: the Merch tab has the designs, not the home page too
  assert.equal(await page.locator('.nh-wake').count(), 0);   // Dom, Dec 2 2026: the big Scars banner is off the home page
  await page.click('.gh-commercial-links a[href="#merch"]');
  assert.equal(await page.locator('#v-merch .gh-merch-collection').count(), 5);
  assert.equal(await page.locator('#v-merch .gh-product-link').count(), 22);   // Dec 2: Freedom mugs and the veterans tribute design. Dec 3: the Cracked Heart beanie the shop no longer has is off
  assert.equal(await page.locator('a[href*="cracked-heart-cuffed-beanie"]').count(), 0);
  assert.ok((await page.locator('#v-merch .gh-product-link').allTextContents()).every(x=>x==='View in shop'));
  await page.close();
  page = await open('/here-to-help/', null, 390);
  assert.match(await page.locator('h1').innerText(), /MAKE IT\s*REAL\./i);   // Dom, Dec 3 2026 (Work With + Portfolio blueprint)
  assert.equal(await page.locator('details.gm-service').count(), 4);
  assert.equal(await page.locator('#gh-web-packages').count(), 1);
  assert.equal(await page.locator('#h-kind option[value="web_design"]').count(), 1);
  assert.equal(await page.locator('#story-form, .commission-rates').count(), 0);   // Dom, Dec 3: no custom songs, no price list
  await page.locator('main a[href="#help-form"]').first().click();
  assert.equal(new URL(page.url()).hash, '#help-form');
  assert.equal(await page.evaluate(() => document.activeElement.id), 'help-form');
  assert.equal(await page.locator('#h-kind').isEnabled(), true);
  await page.close();
  page = await open('/GhostHeart_Projects.html', '2026-12-06T15:59:55Z', 390);
  assert.equal(await page.locator('a[href="/apps/axiomara/"]').count(), 1);
  assert.equal(await page.locator('a[href="/apps/deal-vector/"]').count(), 1);
  // The combined Worksite and Playbooks project follows the website.
  assert.match(await page.locator('h1').innerText(), /THE WORK\.\s*THE HEART\./i);
  assert.deepEqual(
    await page.locator('#gm-grid .gm-card:visible').evaluateAll(cards => cards.map(card => card.dataset.project)),
    ['website', 'worksite', 'axiomara', 'deal-vector', 'video', 'music', 'identity']
  );
  assert.equal(await page.locator('#gm-count').innerText(), '7 projects');
  await page.click('[data-filter="apps"]');
  assert.equal(await page.locator('#gm-grid .gm-card:visible').count(), 2);
  assert.equal(await page.locator('#gm-count').innerText(), '2 projects');
  await page.click('[data-filter="all"]');
  assert.equal(await page.locator('#video').isVisible(), false);
  await page.click('.gm-card[data-project="video"]');
  await page.locator('#gm-project').waitFor({state: 'visible'});
  assert.equal(new URL(page.url()).hash, '#video');
  assert.equal(await page.evaluate(() => document.activeElement.id), 'video-title');
  const portfolioPremiere = page.locator('main a[href*="9OXkrmGihLk"]');
  assert.equal(await portfolioPremiere.count(), 1);
  assert.equal(await portfolioPremiere.isVisible(), false);
  await page.clock.fastForward(7000);
  assert.equal(await portfolioPremiere.isVisible(), true);
  await page.keyboard.press('Escape');
  await page.locator('#gm-project').waitFor({state: 'hidden'});
  // The dialog's close event lands a moment after the box is hidden, so give it a short while.
  for (let i = 0; i < 50 && new URL(page.url()).hash !== ''; i++) await new Promise(r => setTimeout(r, 100));
  assert.equal(new URL(page.url()).hash, '');
  assert.ok(await page.evaluate(() => document.activeElement.matches('.gm-card[data-project="video"]')));
  await page.close();
  page = await open('/GhostHeart_Projects.html#deal-vector', null, 1280);   // Work With GhostHeart links straight to a project
  await page.locator('#gm-project').waitFor({state: 'visible'});
  assert.equal(await page.locator('#gm-project h2:visible').innerText(), 'DEAL VECTOR');
  await page.close();
  page = await open('/GhostHeart_Projects.html#pf-apps-title', null, 1280);   // the app pages' "Portfolio / Apps" link
  assert.equal(await page.locator('#gm-grid .gm-card:visible').count(), 2);
  await page.close();
  page = await open('/apps/axiomara/', null, 390);
  assert.equal(await page.locator('h1').count(), 1);
  assert.ok(await page.locator('a[href*="com.ghostheart5.chronospark"]').count() >= 2);
  assert.match(await page.title(), /Axiomara Daily Planner/);
  assert.equal(await page.locator('#app-screens img').count(), 2);
  await page.locator('#app-screens img').last().scrollIntoViewIfNeeded();
  await page.waitForFunction(() => [...document.querySelectorAll('#app-screens img')].every(i=>i.complete && i.naturalWidth>0));
  assert.match(await page.locator('#app-screens').innerText(), /Google Play/);
  const screenshot = page.locator('#app-screens figure a').first();
  await screenshot.focus();
  await page.keyboard.press('Enter');
  const viewer = page.locator('#studio-viewer');
  await viewer.waitFor({state: 'visible'});
  assert.match(await viewer.locator('img').getAttribute('src'), /play-today/);
  await page.keyboard.press('ArrowRight');
  assert.match(await viewer.locator('img').getAttribute('src'), /play-schedule/);
  await page.keyboard.press('Escape');
  assert.equal(await viewer.isVisible(), false);
  assert.ok(await screenshot.evaluate(link => link === document.activeElement));
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false);
  await page.close();
  page = await open('/apps/deal-vector/', null, 390);
  assert.match(await page.title(), /Deal Vector Profit Calculator/);
  assert.equal(await page.locator('#dv-sale').inputValue(), '');
  assert.equal(await page.locator('#dv-profit').innerText(), '—');
  for (const [field, value] of [['sale', '100'], ['purchase', '40'], ['costs', '5'], ['rate', '13.25'], ['fixed', '0.30']]) {
    await page.locator('#dv-' + field).fill(value);
  }
  assert.equal(await page.locator('#dv-profit').innerText(), '$41.45');
  assert.equal(await page.locator('#dv-fees').innerText(), '$13.55');
  assert.equal(await page.locator('#dv-break-even').innerText(), '$52.22');
  assert.match(await page.locator('#walkthroughs').innerText(), /earlier version/i);
  assert.equal(await page.locator('a[href*="play.google.com/store/apps/details?id=com.ghostheart.flipmath"]').count(), 2);   // Deal Vector is on Google Play (PR 203, Dec 2 2026)
  await page.close();
  assert.deepEqual(errors, []);
  await browser.close();
  console.log('PASS site browser: 12 pages, Menu button on every phone page, campaign page on, at phone and laptop width, weeks, no Lives, Blog, Heart Dial, old links, Films with every video, Mailchimp signup.');
})().catch(e => { console.error(e); process.exit(1); });
