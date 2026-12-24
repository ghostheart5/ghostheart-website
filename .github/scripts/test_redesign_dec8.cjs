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

  function verifyPlay(href, expected, surface, source = 'myghostheart') {
    const u = new URL(href), p = new URL(expected);
    assert.equal(u.origin + u.pathname, p.origin + p.pathname);
    assert.equal(u.searchParams.get('id'), p.searchParams.get('id'));
    const campaign = (expected.endsWith('flipmath') ? 'deal-vector' : 'axiomara') + '_' + surface;
    assert.equal(u.searchParams.get('utm_campaign'), campaign);
    assert.equal(u.searchParams.get('utm_source'), source);
    assert.equal(new URLSearchParams(u.searchParams.get('referrer')).get('utm_source'), source);
    assert.equal(new URLSearchParams(u.searchParams.get('referrer')).get('utm_campaign'), campaign);
  }
  // Growth outreach sources survive the public website-to-Play handoff, while unknown tags do not.
  for (const [tag,source] of [['brownjefferson','brownjefferson'],['thriftandtell','thriftandtell'],
    ['dpoisn','dpoisn'],['launchingnext','launchingnext'],['getindieapps','getindieapps'],
    ['appbrain','appbrain'],['alternativeto','alternativeto'],['handdaily','handdaily'],
    ['toolhype','toolhype'],['talmyn','talmyn'],['resaleroadmap','resaleroadmap'],
    ['internal_qa','myghostheart'],['unknown@example.test','myghostheart']]) {
    const isolated = await browser.newContext();
    const tagged = await isolated.newPage();
    await tagged.route(/^https:\/\//, route=>route.fulfill({status:200,contentType:'text/html',body:'<title>external</title>'}));
    for (const [slug,id] of [['axiomara','com.ghostheart5.chronospark'],['deal-vector','com.ghostheart.flipmath']]) {
      await tagged.goto(base+'/apps/'+slug+'/?utm_source='+encodeURIComponent(tag));
      const href = await tagged.locator('a[href^="https://play.google.com/store/apps/details?"]').first().getAttribute('href');
      const surface = new URL(href).searchParams.get('utm_campaign').split('_').at(-1);
      verifyPlay(href,'https://play.google.com/store/apps/details?id='+id,surface,source);
    }
    await isolated.close();
  }
  // Apps directory: store, direct walkthrough and product details stay with the right app.
  for (const width of [320, 390, 1280]) {
    page = await open('/apps/', width);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'apps overflow at ' + width);
    for (const [slug, app, id] of [
      ['axiomara', 'Axiomara', 'com.ghostheart5.chronospark'],
      ['deal-vector', 'Deal Vector', 'com.ghostheart.flipmath'],
    ]) {
      const links = page.locator('section[aria-labelledby="' + slug.replace('-', '') + '"] .actions');
      const product = '/apps/' + slug + '/';
      verifyPlay(await links.locator('a').first().getAttribute('href'), 'https://play.google.com/store/apps/details?id=' + id, 'directory');
      assert.equal(await links.getByText('LEARN MORE').getAttribute('href'), product);
      const demo = links.getByRole('link', {name: 'Try demo for ' + app});
      assert.equal(await demo.getAttribute('href'), product + 'demo/');
      await demo.click();
      await page.waitForURL(base + product + 'demo/');
      await page.locator('#next').waitFor();
      await page.goBack();
      await page.waitForURL(base + '/apps/');
    }
    await page.close();
  }

  // Check the local estimate, then the fixed walkthrough.
  for (const width of [320, 390, 1280]) {
    page = await open('/apps/deal-vector/', width);
    const play = 'https://play.google.com/store/apps/details?id=com.ghostheart.flipmath';
    verifyPlay(await page.locator('.hero a.btn').first().getAttribute('href'), play, 'product');
    verifyPlay(await page.locator('#free-tool a').getAttribute('href'), play, 'tool');
    await page.evaluate(() => { window.recorded = []; window.gtag = (...args) => window.recorded.push(args); });
    const result = page.locator('#free-tool output');
    assert.match(await result.innerText(), /loss \$0\.80/);
    await page.getByLabel('Sale price ($)').fill('35');
    assert.match(await result.innerText(), /profit \$5\.50/);
    await page.getByLabel('Selling fee (%)').fill('100');
    assert.match(await result.innerText(), /below 100%/);
    await page.getByText('Reset example',{exact:true}).click();
    assert.deepEqual(await page.evaluate(() => window.recorded.filter(a => a[1] === 'gh_dv_tool' || a[2]?.action_type === 'tool_result')), [
      ['event','commercial_navigation',{action_type:'tool_result',app_slug:'deal-vector'}], ['event','gh_dv_tool']
    ]);
    assert.match(await result.innerText(), /28\.89/);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
    await page.getByRole('link', {name: /Try the interactive demo/i}).first().click();
    await page.waitForURL(base + '/apps/deal-vector/demo/');
    await page.locator('#pages button[aria-current="step"]').waitFor();
    assert.equal(new URL(page.url()).pathname, '/apps/deal-vector/demo/');
    assert.equal(await page.locator('input, textarea, select, [contenteditable]').count(), 0);
    assert.equal(await page.locator('#pages button').count(), 7);
    const profit = page.locator('#profit');
    for (const [step, expected] of ['$14.00', '$10.00', '$10.00', '$10.00', '−$0.80', '$10.00', '$5.50'].entries()) {
      assert.equal(await profit.innerText(), expected);
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'demo overflow at ' + width);
      if (step === 4) {
        const prices = page.locator('#prices button');
        assert.deepEqual(await prices.allTextContents(), ['$28', '$28.89', '$30', '$35', '$40']);
        for (const [index, value] of ['−$0.80', '$0.00', '$1.00', '$5.50', '$10.00'].entries()) {
          await prices.nth(index).click();
          assert.equal(await profit.innerText(), value);
          assert.equal(await prices.nth(index).getAttribute('aria-pressed'), 'true');
        }
      }
      if (step === 6) {
        assert.ok(await page.locator('#purchase a').isVisible());
        verifyPlay(await page.locator('#purchase a').getAttribute('href'), play, 'demo');
      }
      await page.click('#next');
    }
    assert.equal(await profit.innerText(), '$14.00');
    await page.click('.return');
    assert.equal(new URL(page.url()).pathname, '/apps/deal-vector/');
    await page.close();
  }


  // Axiomara walks through fixed examples. Previewing a choice never completes a step.
  for (const [width, sample] of [[320, 0], [390, 1], [1280, 2]]) {
    page = await open('/apps/axiomara/', width);
    const store = 'https://play.google.com/store/apps/details?id=com.ghostheart5.chronospark';
    verifyPlay(await page.locator('.hero a.btn').first().getAttribute('href'), store, 'product');
    await page.evaluate(() => { window.recorded = []; window.gtag = (...args) => window.recorded.push(args); });
    await page.locator('[data-choose]').click();
    await page.locator('[data-smaller]').click();
    assert.deepEqual(await page.evaluate(() => window.recorded.filter(a => a[1] === 'gh_ax_tool' || a[2]?.action_type === 'tool_result')), [
      ['event','commercial_navigation',{action_type:'tool_result',app_slug:'axiomara'}], ['event','gh_ax_tool']
    ]);
    assert.match(await page.locator('#free-tool output').innerText(), /One minute/);
    verifyPlay(await page.locator('#free-tool a').getAttribute('href'), store, 'tool');
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
    await page.locator('.hero a[href="/apps/axiomara/demo/"]').click();
    await page.waitForURL(base + '/apps/axiomara/demo/');
    await page.locator('#tasks button').first().waitFor();
    assert.equal(await page.locator('input, textarea, select, [contenteditable]').count(), 0);
    assert.equal(await page.locator('#tasks button').count(), 3);
    await page.locator('#tasks button').nth(sample).click();
    const next = async label => {
      assert.equal(await page.locator('#next').innerText(), label);
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
      await page.click('#next');
    };
    await next('Get a suggestion');
    const original = await page.locator('#choice').innerText();
    await page.click('#shrink');
    assert.notEqual(await page.locator('#choice').innerText(), original);
    assert.match(await page.locator('#duration').innerText(), /^1 minute/);
    await next('Use this plan');
    assert.equal(await page.locator('#status').innerText(), 'Draft');
    await next('Review before saving');
    assert.equal(await page.locator('#status').innerText(), 'Draft');
    await next('Save task');
    assert.equal(await page.locator('#status').innerText(), 'In sample schedule');
    await next('Open schedule');
    const tip = await page.locator('#tip').innerText();
    assert.match(tip, /Insights → Future outcomes → Try a custom what-if/);
    assert.match(tip, /return to Schedule and tap Complete/);
    for (const option of ['Complete', 'Delay', 'Remove']) {
      await page.getByRole('button', {name: option, exact: true}).click();
      assert.ok((await page.locator('#outcome').innerText()).startsWith(option));
      assert.equal(await page.locator('#finish').isVisible(), false);
    }
    await next('Mark sample step complete');
    assert.equal(await page.locator('#title').innerText(), 'Task completed');
    assert.ok(await page.locator('#finish a').isVisible());
    verifyPlay(await page.locator('#finish a').getAttribute('href'), store, 'demo');
    await page.click('#restart');
    assert.equal(await page.locator('#next').innerText(), 'Get a suggestion');
    await page.click('.return');
    await page.waitForURL(base + '/apps/axiomara/');
    await page.close();
  }

  // Offline fallback, then a delayed refresh while filtering on a phone.
  page = await open('/shop/');
  const expected = {"all":10,"tee":1,"sticker":3,"mug":3,"beanie":3};
  for (const [type,count] of Object.entries(expected)) {
    await page.click('[data-f="'+type+'"]');
    assert.equal(await page.locator('.pill[data-type]:visible').count(),count);
    assert.equal(await page.innerText('#n'),String(count));
  }
  const items = await page.locator('.pill[data-type]').evaluateAll(links =>
    links.map(a => ({slug:a.href.split('/').pop(),name:a.closest('.col,.drop').querySelector('h3').textContent,image:a.closest('.col,.drop').querySelector('img').src})));
  assert.equal(new Set(items.map(p=>p.slug)).size,10);
  assert.deepEqual(items.map(i=>i.slug),["freedom-belongs-to-everyone-eagle-tee","love-beyond-labels-sticker","love-is-not-a-crime-sticker","crescent-watch-sticker","freedom-belongs-to-everyone-mug-heart","freedom-belongs-to-everyone-mug-neon","freedom-belongs-to-everyone-mug-street","freedom-belongs-to-everyone-beanie-heart-2","freedom-belongs-to-everyone-beanie-street-2","freedom-belongs-to-everyone-beanie-neon-2"]);
  let release;
  const delayed = new Promise(resolve => {release=resolve});
  await page.route('https://raw.githubusercontent.com/**', async route => {
    await delayed;
    await route.fulfill({json:[{slug:'new-design-mug',name:'A new design',image:'https://imgproxy.fourthwall.dev/new-design.jpg'},...items.slice().reverse(),{...items[0],image:'https://imgproxy.fourthwall.dev/updated.jpg'}],
      headers:{'access-control-allow-origin':'*'}});
  });
  await page.reload({waitUntil:'domcontentloaded'});
  await page.click('[data-f="mug"]');
  release();
  await page.waitForSelector('.cols[data-source="fourthwall"]',{state:'attached',timeout:5000});
  assert.equal(await page.innerText('#n'),'3');
  await page.click('[data-f="all"]');
  assert.equal(await page.innerText('#n'),'10');
  assert.equal(await page.locator('a[href$="/new-design-mug"]').count(),0);
  assert.equal(await page.locator('.drop img').getAttribute('src'),'https://imgproxy.fourthwall.dev/updated.jpg');
  assert.deepEqual(await page.locator('.pill[data-type]').evaluateAll(links=>links.map(a=>a.href.split('/').pop())),items.map(i=>i.slug));
  assert.equal(await page.locator('a[href="https://ghostheart-studios-shop.fourthwall.com/collections/all"]').count(),2);
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await page.close();

  // Silver Thread signup on Mission: posts the email straight to Mailchimp.
  page = await open('/GhostHeart_Version_Mission.html');
  await page.locator('form[action*="list-manage.com"] input[name=EMAIL]').fill('reader@example.com');
  const popup = page.waitForEvent('popup');
  await page.locator('form[action*="list-manage.com"] [type=submit]').click();
  await (await popup).waitForLoadState();
  assert.ok(mailchimp.some(body => body.includes('EMAIL=reader%40example.com')), mailchimp.join(' | '));
  await page.close();

  // Approved Music entries must open directly, match their video and keep every sung line.
  for (const width of [360,1440]) {
    const lyricPage = await open('/music/#lyrics',width);
    const cards = lyricPage.locator('#lyrics .song-story');
    assert.equal(await cards.count(),8);
    assert.ok(!(await lyricPage.locator('#lyrics').textContent()).includes('\\n'));
    assert.ok(await lyricPage.locator('#lyrics').isVisible());
    const counts = [69,48,72,49,45,63,92,42];
    for (const [i,card] of (await cards.all()).entries()) {
      const row = lyricPage.locator('#songlist .row').nth(i);
      assert.equal(await row.locator('h3').textContent(), (await card.locator('h3').textContent()).toUpperCase());
      if (await card.getAttribute('id') === 'story-z00btt9OHWg') {
        assert.equal(await row.locator('a').count(),0);
      } else {
        assert.equal(await card.getAttribute('id'),'story-' + (await row.locator('a').getAttribute('href')).split('v=')[1]);
      }
      assert.equal(await card.locator('a, video, iframe, embed, object').count(),0);
      assert.ok((await card.locator(':scope > p').textContent()).length > 60);
      await card.locator('summary').click();
      assert.ok(await card.locator('.words').isVisible());
      assert.equal(await card.locator('.words p').evaluateAll(ps=>ps.reduce((n,p)=>n+1+p.querySelectorAll('br').length,0)),counts[i]);
      assert.ok(await lyricPage.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      await card.locator('summary').click();
    }
    assert.equal(await lyricPage.locator('#story-z00btt9OHWg').count(),1);
    assert.equal(await lyricPage.locator('#videos a').count(),7);
    assert.equal(await lyricPage.locator('[href*="z00btt9OHWg"],[src*="z00btt9OHWg"]').count(),0);
    await lyricPage.locator('#tab-visual').click();
    await lyricPage.locator('#tab-lyrics').click();
    assert.ok(await cards.first().isVisible());
    await lyricPage.close();
  }

  // Two Sundays, a delayed refresh, and an unrelated/future entry.
  const weeklyFeed = 'https://raw.githubusercontent.com/ghostheart5/ghostheart-website/sunday-data/songs.json';
  const releases = [
    {id:'abc12345678', date:'2026-12-27', title:'Winter & Light',story:'A story <em>as text</em>',lyrics:'Line one\nLine two\n\nLine three'},
    {id:'xyz12345678', date:'2027-01-03', title:'Second Release'},
    {id:'future12345', date:'2027-01-10', title:'Future Release'}
  ];
  for (const path of ['/', '/music/', '/GhostHeart_Videos.html']) {
    const testPage = await context.newPage();
    await testPage.clock.setFixedTime(new Date('2027-01-03T22:30:00Z'));
    await testPage.route(weeklyFeed, route => route.fulfill({json:releases, headers:{'access-control-allow-origin':'*'}}));
    await testPage.goto(base + path);
    const selector = path==='/' ? '#week' : path==='/music/' ? '#songlist a' : '.feat:visible a';
    await testPage.waitForSelector(selector + '[href$="xyz12345678"]',{timeout:6000});
    assert.ok((await testPage.locator(selector).first().getAttribute('href')).endsWith('xyz12345678'));
    assert.equal(await testPage.locator('a[href$="future12345"]').count(),0);
    if(path==='/music/') {
      const stories = testPage.locator('#lyrics .song-story');
      await testPage.waitForSelector('#story-abc12345678',{state:'attached'});
      assert.equal(await stories.count(),9);
      assert.equal(await stories.first().locator('em').count(),0);
      assert.equal(await stories.first().locator('.words p').count(),2);
      Object.assign(releases[1],{story:'Second story',lyrics:'Another song\nAnother verse'});
      await testPage.evaluate(()=>document.dispatchEvent(new Event('visibilitychange')));
      await testPage.waitForSelector('#story-xyz12345678',{state:'attached'});
      assert.equal(await stories.count(),10);
      assert.equal(await testPage.locator('#lyrics .song-story a, #lyrics video, #lyrics iframe, #lyrics embed, #lyrics object, #lyrics a[href*="youtu"]').count(),0);
      assert.equal(await stories.first().locator('h3').textContent(),'Second Release');
      assert.equal(await testPage.locator('#story-future12345').count(),0);
      for(const list of ['#videos','#songlist']){
        assert.equal(await testPage.locator(list+' a').count(),9);
        assert.equal(await testPage.locator(list+' a[href$="abc12345678"]').count(),1);
        assert.equal(await testPage.locator(list+' a[href$="xyz12345678"]').count(),1);
      }
    }
    if(path==='/GhostHeart_Videos.html'){
      assert.equal(await testPage.locator('.film:visible').count(),8);
      assert.equal(await testPage.locator('.film:visible a[href$="xTg3u7pfwqc"]').count(),1);
      await testPage.click('.feat:visible button');
      assert.ok((await testPage.locator('.feat:visible iframe').getAttribute('src')).includes('xyz12345678'));
    }
    await testPage.close();
  }

  assert.deepEqual(errors, []);
  await browser.close();
  console.log('PASS redesign browser: 20 pages at phone and laptop width, old addresses forward, Quote Vault links, How\'s Your Heart, Deal Vector fixed offers, Axiomara guided steps, Mailchimp signup.');
})().catch(e => { console.error(e); process.exit(1); });

