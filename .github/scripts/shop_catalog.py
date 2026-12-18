"""Read only public Fourthwall product cards. Never publish a failed or truncated fetch."""
import json
import re
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
from bs4 import BeautifulSoup

SHOP = 'https://ghostheart-studios-shop.fourthwall.com'
ALL = SHOP + '/collections/all'
products = {}
seen = set()
url = ALL
while url:
    if url in seen or len(seen) >= 50 or url.split('?')[0] != ALL:
        raise ValueError('Unexpected pagination')
    seen.add(url)
    with urlopen(Request(url, headers={'User-Agent': 'GhostHeartStudios-Catalog/1.0'}), timeout=30) as res:
        if urlsplit(res.url).netloc != urlsplit(SHOP).netloc:
            raise ValueError('Unexpected redirect')
        page = BeautifulSoup(res.read(), 'html.parser')
    before = len(products)
    for a in (page.find('main') or page).select('a[href*="/products/"]'):
        href = urlsplit(urljoin(SHOP, a['href']))
        if href.netloc != urlsplit(SHOP).netloc or not re.fullmatch(r'/products/[a-zA-Z0-9_-]+/?', href.path):
            continue
        slug = href.path.rstrip('/').split('/')[-1]
        item = products.setdefault(slug, {'slug':slug, 'name':slug.replace('-', ' ').title()})
        img = a.select_one('img[data-preview="first"]') or a.find('img')
        if not img and a.parent and len({l['href'] for l in a.parent.select('a[href*="/products/"]')}) == 1:
            img = a.parent.find('img')
        label = a.get_text(' ', strip=True).split('$')[0].strip()
        if img:
            label = img.get('alt','').strip() or label
            for attr in ('src','srcset','data-src','data-srcset'):
                src = (img.get(attr) or '').strip()
                if not src:
                    continue
                src = urljoin(SHOP,src.split()[0].rstrip(','))
                host = urlsplit(src).hostname or ''
                if '{' in src or '%7B' in src.upper():
                    continue
                if src.startswith('https://') and host == 'imgproxy.fourthwall.dev':
                    item.setdefault('image', src)
                    break
        if 4 <= len(label) <= 140:
            item['name'] = label
    if len(products) == before:
        raise ValueError('No new product cards found')
    nxt = page.select_one('a[rel=next], a[aria-label*="next" i][href*="page="], a.pagination__next[href]')
    if not nxt:
        nxt = next((a for a in (page.find('main') or page).select('a[href*="page="]') if re.search(r'[?&]page='+str(len(seen)+1)+r'(&|$)',a['href'])), None)
    url = urljoin(url,nxt['href']) if nxt else None

fallback = BeautifulSoup(Path('shop/index.html').read_text(), 'html.parser')
expected = {a['href'].split('/')[-1] for a in fallback.select('a[data-type][href]')}
print('Products:',len(products),'Images:',sum('image' in p for p in products.values()),'Pages:',len(seen))
print('Missing from public listing:',sorted(expected-products.keys()))
if not any('image' in p for p in products.values()):
    raise ValueError('No product images, retaining previous data')
if len(products) < max(1, len(expected)*0.8):
    raise ValueError('Unexpectedly short collection, retaining last published data')
# Prefer the collection preview. Use the share photo only when the tile lacks an image.
from concurrent.futures import ThreadPoolExecutor
import os
def verify(item):
    url = SHOP + '/products/' + item['slug']
    with urlopen(url, timeout=20) as response:
        doc = BeautifulSoup(response.read(), 'html.parser')
        if not doc.title or urlsplit(response.url).path.rstrip('/') != urlsplit(url).path:
            raise ValueError('wrong product page: ' + item['slug'])
        item['name'] = doc.title.get_text(strip=True).split(' | ')[0][:140]
        meta = doc.select_one('meta[property="og:image"]')
        if meta and meta.get('content','').startswith('https://imgproxy.fourthwall.dev/'):
            item.setdefault('image', meta['content'])
    return item

with ThreadPoolExecutor(max_workers=3) as pool:
    verified = list(pool.map(verify,products.values()))
print('Verified listings:',len(verified))
Path('catalog.json').write_text(json.dumps(verified,ensure_ascii=False,indent=2)+'\n')

# Verify using the same browser image element as the customer-facing page.
if os.environ.get('GITHUB_EVENT_NAME') == 'pull_request':
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel='chrome')
        page = browser.new_page()
        page.goto('https://www.myghostheart.com/shop/',wait_until='domcontentloaded')
        failed = page.evaluate("""async items => {
          const bad = [];
          for (const item of items) {
            const img = new Image();
            img.referrerPolicy = 'no-referrer';
            img.src = item.image;
            try { await img.decode(); if (!img.naturalWidth) bad.push(item.slug); }
            catch { bad.push(item.slug); }
          }
          return bad;
        }""",verified)
        browser.close()
        print('Browser image failures:',failed)
        if failed:
            raise RuntimeError('Photo verification failed')
