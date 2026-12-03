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
await p.click('[data-help-submit]'); assert.match(await p.locator('[data-help-error]').innerText(),/choose a job/i);
await p.selectOption('#h-kind',{label:'Something else'}); await p.fill('#h-about','Help me write a eulogy'); await p.fill('#h-email','a@b.co');
await p.fill('#h-name','Sam'); await p.fill('#h-when','Friday'); await p.click('[data-help-submit]');
await p.waitForFunction(()=>/Got it/i.test(document.querySelector('[data-help-status-title]').textContent));
assert.equal(posts2[0].payload.kind,'office'); assert.equal(posts2[0].payload.email,'a@b.co');
assert.equal(posts2[0].payload.details,'Help with: Something else\nName: Sam\nNeeded by: Friday\n\nHelp me write a eulogy');
assert.ok(['data_entry','word','resume','powerpoint','excel','writing','proofreading'].includes(posts2[0].payload.service));
assert.deepEqual(posts2[0].payload.source,{source:'',medium:'',campaign:'',content:'',referrer:'',landing:'/here-to-help/'},'no tags on the address: only the landing page is noted'); console.log('office ok');
// 4c. Ready form shows no status/warning box until there is news.
p=await b.newPage(); await p.goto(base); assert.equal(await p.locator('[data-order-status]').isVisible(),false,'no warning box on a ready form'); console.log('no warning box ok');
await b.close();})().catch(e=>{console.error(e);process.exit(1)});