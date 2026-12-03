// Work with GhostHeart form (Wake the Heart site, Dom Nov 6 2026): "Tell me what you need" (quote request).
// Dom, Dec 3 2026: GhostHeart does not sell custom songs and shows no price list, so the song order form is gone.
const {chromium}=require('playwright');const assert=require('assert');(async()=>{const b=await chromium.launch();
const base=(process.env.GHOSTHEART_TEST_BASE_URL||'http://127.0.0.1:8765')+'/here-to-help/';
const CFG="window.GHOSTHEART_ORDERS={supabaseUrl:'https://pgqaqqliefpofsktjhjq.supabase.co',supabaseKey:'sb_publishable_test_key_123456',songPayLink:'https://buy.stripe.com/live_abc123'}";
// 1. No custom song form, no price list, and nothing sent on arrival, even with ?pick=song or ?paid=1.
let p=await b.newPage(); let sent=0; p.on('request',r=>{if(/supabase|stripe/.test(r.url()))sent++;});
await p.route('**/assets/help/orders-config.js',r=>r.fulfill({contentType:'text/javascript',body:CFG}));
for(const q of ['','?pick=song#order','?paid=1']){await p.goto(base+q); assert.equal(await p.locator('#story-form, [data-order-fields], .nw-song, .commission-rates, #work-studio table').count(),0);
  assert.doesNotMatch(await p.locator('main').innerText(),/custom song|\$\d/i); assert.equal(await p.locator('[data-order-status]').isVisible(),false);}
assert.equal(sent,0); console.log('no song orders, no price list ok');
// 3. "Tell me what you need": office request with the visitor's choice, name and date in the request text.
p=await b.newPage(); await p.route('**/assets/help/orders-config.js',r=>r.fulfill({contentType:'text/javascript',body:CFG}));
const posts2=[]; await p.route('https://pgqaqqliefpofsktjhjq.supabase.co/**',r=>{posts2.push(JSON.parse(r.request().postData()));r.fulfill({contentType:'application/json',body:'"6b6c7422-b571-4c6c-9923-bbb35058b7b0"',headers:{'access-control-allow-origin':'*'}})});
await p.goto(base); assert.equal(await p.locator('#help-form [data-help-fields]').evaluate(e=>e.disabled),false);
await p.click('[data-help-submit]'); assert.match(await p.locator('[data-help-error]').innerText(),/choose a starting point/i);
// Dom, Dec 3 2026 (Work With + Portfolio blueprint): the choices are the four service groups.
assert.deepEqual(await p.locator('#h-kind option').allTextContents(),['Choose one','A website or digital experience','An app or product design','A connected workspace or playbook','Video or launch creative','Let’s figure out the scope']);
await p.selectOption('#h-kind',{label:'Let’s figure out the scope'}); await p.fill('#h-about','Help me plan a launch video'); await p.fill('#h-email','a@b.co');
await p.fill('#h-name','Sam'); await p.fill('#h-when','Friday'); await p.click('[data-help-submit]');
await p.waitForFunction(()=>/Got it/i.test(document.querySelector('[data-help-status-title]').textContent));
assert.equal(posts2[0].payload.kind,'office'); assert.equal(posts2[0].payload.email,'a@b.co');
assert.equal(posts2[0].payload.details,'Help with: Let’s figure out the scope\nName: Sam\nNeeded by: Friday\n\nHelp me plan a launch video');
assert.ok(['data_entry','word','resume','powerpoint','excel','writing','proofreading'].includes(posts2[0].payload.service));
assert.deepEqual(posts2[0].payload.source,{source:'',medium:'',campaign:'',content:'',referrer:'',landing:'/here-to-help/'},'no tags on the address: only the landing page is noted'); console.log('office ok');
// 4. Project brief (Dom, Dec 3 2026 blueprint): made on the page, sends nothing, and can be added to the request form.
p=await b.newPage(); await p.route('**/assets/help/orders-config.js',r=>r.fulfill({contentType:'text/javascript',body:CFG}));
let briefSent=0; await p.route('https://pgqaqqliefpofsktjhjq.supabase.co/**',r=>{briefSent++;r.fulfill({contentType:'application/json',body:'"6b6c7422-b571-4c6c-9923-bbb35058b7b0"',headers:{'access-control-allow-origin':'*'}})});
await p.goto(base); await p.click('#gh-web-packages [data-brief]'); await p.locator('#gm-brief').waitFor({state:'visible'});
assert.equal(await p.locator('#brief-service').inputValue(),'web_design');
await p.click('#brief-form button[type=submit]'); assert.match(await p.locator('#brief-error').innerText(),/project name/i);
await p.fill('#brief-name','Corner Bakery'); await p.fill('#brief-goal','Help neighbors order bread online'); await p.click('#brief-form button[type=submit]');
assert.match(await p.locator('#brief-preview').innerText(),/Project: Corner Bakery[\s\S]*Starting point: A website or digital experience[\s\S]*Help neighbors order bread online/);
assert.match(await p.locator('#brief-status').innerText(),/Nothing has been sent/);
await p.click('#brief-use'); await p.locator('#gm-brief').waitFor({state:'hidden'});
assert.equal(await p.locator('#h-kind').inputValue(),'web_design');
assert.equal(await p.locator('#h-about').inputValue(),'Project: Corner Bakery\n\nWhat it should help someone do:\nHelp neighbors order bread online\n\nWhat I already have:\nTo be discussed.');
assert.equal(await p.evaluate(()=>document.activeElement.id),'h-email'); assert.match(await p.locator('#gm-brief-added').innerText(),/Nothing has been sent yet/);
assert.equal(briefSent,0,'a brief sends nothing until the visitor presses Send');
await p.fill('#h-email','a@b.co'); await p.click('[data-help-submit]');
await p.waitForFunction(()=>/Got it/i.test(document.querySelector('[data-help-status-title]').textContent)); assert.equal(briefSent,1);
// A project page's "Build something like this" link opens the brief on the right service.
await p.goto(base+'?brief=2#ask'); await p.locator('#gm-brief').waitFor({state:'visible'});
assert.equal(await p.locator('#brief-service').inputValue(),'work_system'); console.log('project brief ok');
// 4c. Ready form shows no status/warning box until there is news.
p=await b.newPage(); await p.goto(base); assert.equal(await p.locator('[data-order-status]').isVisible(),false,'no warning box on a ready form'); console.log('no warning box ok');
await b.close();})().catch(e=>{console.error(e);process.exit(1)});