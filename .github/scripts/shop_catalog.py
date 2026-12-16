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
    for a in page.select('a[href*="/products/"]'):
        href = urlsplit(urljoin(SHOP, a['href']))
        if href.netloc != urlsplit(SHOP).netloc or not re.fullmatch(r'/products/[a-zA-Z0-9_-]+/?', href.path):
            continue
        slug = href.path.rstrip('/').split('/')[-1]
        item = products.setdefault(slug, {'slug':slug, 'name':slug.replace('-', ' ').title()})
        img = a.find('img')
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
                    item['image'] = src
                    break
        if 4 <= len(label) <= 140:
            item['name'] = label
    if len(products) == before:
        raise ValueError('No new product cards found')
    nxt = page.select_one('a[rel=next], a[aria-label*="next" i][href*="page="], a.pagination__next[href]')
    if not nxt:
        nxt = next((a for a in page.select('a[href*="page="]') if re.search(r'[?&]page='+str(len(seen)+1)+r'(&|$)',a['href'])), None)
    url = urljoin(url,nxt['href']) if nxt else None

fallback = BeautifulSoup(Path('shop/index.html').read_text(), 'html.parser')
expected = {a['href'].split('/')[-1] for a in fallback.select('a[data-type][href]')}
print('Products:',len(products),'Images:',sum('image' in p for p in products.values()),'Pages:',len(seen))
print('Missing from public listing:',sorted(expected-products.keys()))
if not any('image' in p for p in products.values()):
    raise ValueError('No product images, retaining previous data')
if len(products) < max(1, len(expected)*0.8):
    raise ValueError('Unexpectedly short collection, retaining last published data')
Path('catalog.json').write_text(json.dumps(list(products.values()),ensure_ascii=False,indent=2)+'\n')

# Check public product destinations only in review, never call checkout or mutate a cart.
import os
if os.environ.get('GITHUB_EVENT_NAME') == 'pull_request':
    from concurrent.futures import ThreadPoolExecutor
    def verify(item):
        url = SHOP + '/products/' + item['slug']
        try:
            with urlopen(url, timeout=20) as response:
                doc = BeautifulSoup(response.read(), 'html.parser')
                if not doc.title or urlsplit(response.url).path.rstrip('/') != urlsplit(url).path:
                    raise ValueError('wrong page')
                print('Product:',item['slug'],doc.title.get_text(strip=True)[:90])
            if item['slug']==next(iter(products)):
                print('Image sample:',item.get('image','')[:150], 'name:',item['name'])
                meta = doc.select_one('meta[property="og:image"]')
                print('Social image:',meta.get('content','')[:150] if meta else 'none')
            if 'image' in item:
                with urlopen(item['image'],timeout=20) as image:
                    if not image.headers.get_content_type().startswith('image/') or not image.read(16):
                        raise ValueError('invalid image')
            return True
        except Exception as e:
            print('Check failed:',item['slug'],type(e).__name__,str(e)[:80])
            return False
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(verify, products.values()))
    print('Verified listings:',sum(results),'of',len(results))
    if not all(results):
        raise RuntimeError('Check product and image failures')
