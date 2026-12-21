"""Read-only verification of public Fourthwall and GhostHeart Shop; no checkout actions."""
import json
import re
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
from bs4 import BeautifulSoup
from shop_catalog_guard import validate

ROOT = "https://ghostheart-studios-shop.fourthwall.com"
ALL = ROOT + "/collections/all"
SITE = "https://www.myghostheart.com"
FEED = "https://raw.githubusercontent.com/ghostheart5/ghostheart-website/shop-data/catalog.json"
UA = "GhostHeartStudios-Catalog/1.0"
FILTERS = {"all", "tee", "sticker", "mug", "beanie"}
SELECTION = ["freedom-belongs-to-everyone-eagle-tee","love-beyond-labels-sticker","love-is-not-a-crime-sticker","crescent-watch-sticker","freedom-belongs-to-everyone-mug-heart","freedom-belongs-to-everyone-mug-neon","freedom-belongs-to-everyone-mug-street","freedom-belongs-to-everyone-beanie-heart-2","freedom-belongs-to-everyone-beanie-street-2","freedom-belongs-to-everyone-beanie-neon-2"]


def slug_of(href, base=ROOT):
    if not isinstance(href, str):
        return None
    u = urlsplit(urljoin(base, href))
    match = re.fullmatch(r"/products/([A-Za-z0-9_-]+)/?", u.path)
    if u.scheme == "https" and u.netloc == urlsplit(ROOT).netloc and match:
        return match.group(1)
    return None


def slugs_of(hrefs, base=ROOT):
    return {slug for href in hrefs if (slug := slug_of(href, base)) is not None}


def same_destination(actual, expected):
    a, b = urlsplit(actual), urlsplit(expected)
    return (a.scheme == b.scheme and a.netloc == b.netloc
            and a.path.rstrip('/') == b.path.rstrip('/') and a.query == b.query)


def read_public(url):
    with urlopen(Request(url, headers={"User-Agent": UA}), timeout=30) as response:
        if response.status != 200 or not same_destination(response.url, url):
            raise ValueError(f"Unexpected HTTP response: {response.status}, {response.url}")
        if "html" not in response.headers.get("Content-Type", "").lower():
            raise ValueError(f"Unexpected content type: {response.headers.get('Content-Type')}")
        return response.read()


def collection_pages(fetch=read_public):
    pages, seen, found = [], set(), set()
    url = ALL
    while url:
        u = urlsplit(url)
        if url in seen or len(seen) >= 50 or u.scheme != 'https' or u.netloc != urlsplit(ROOT).netloc or u.path.rstrip('/') != '/collections/all' or u.fragment:
            raise ValueError(f"Unexpected pagination URL: {url}")
        seen.add(url)
        soup = BeautifulSoup(fetch(url), 'html.parser')
        slugs = slugs_of([a['href'] for a in soup.select('a[href]')], url)
        if not slugs or not slugs - found:
            raise ValueError(f"No new public product links at {url}; empty store not established")
        pages.append((url, slugs))
        found |= slugs
        nxt = soup.select_one('a[rel=next][href], a[aria-label*="next" i][href*="page="], a.pagination__next[href]')
        if not nxt:
            nxt = next((a for a in soup.select('a[href*="page="]') if re.search(r'[?&]page='+str(len(seen)+1)+r'(&|$)', a['href'])), None)
        url = urljoin(url, nxt['href']) if nxt else None
    return pages, found


def equal_sets(expected, actual, label):
    if not expected:
        raise ValueError(f"{label}: authoritative catalog is empty/unverified")
    if expected != actual:
        raise ValueError(f"{label}: missing={sorted(expected-actual)}, unexpected={sorted(actual-expected)}")


# Canonicalize links inside the browser; wait for actual DOM visibility, not just a count.
VISIBLE_JS = """({root, selector}) => Array.from(document.querySelectorAll(selector)).filter(a => {
  const style = getComputedStyle(a); return a.getClientRects().length && style.visibility === 'visible' && !a.closest('[hidden]');
}).map(a => {try {const u = new URL(a.href, location.href); const m = u.pathname.match(/^\\/products\\/([A-Za-z0-9_-]+)\\/?$/); return u.origin === root && m ? m[1] : null;} catch {return null;}}).filter(Boolean)"""
WAIT_JS = """({root, selector, expected}) => { const current = new Set((""" + VISIBLE_JS + """)({root, selector})); return expected.every(s => current.has(s)); }"""


def visible_slugs(page, selector):
    return page.evaluate(VISIBLE_JS, {'root': ROOT, 'selector': selector})


def wait_for_slugs(page, expected, selector, timeout=20000):
    if not expected:
        raise ValueError('Cannot wait for an unverified empty catalog')
    page.wait_for_function(WAIT_JS, arg={'root': ROOT, 'selector': selector, 'expected': sorted(expected)}, timeout=timeout)


def navigate(page, url):
    response = page.goto(url, wait_until='domcontentloaded', timeout=30000)
    print(f"Navigation: status={response.status if response else None}, url={page.url}, title={page.title()!r}")
    if not response or response.status != 200 or not same_destination(page.url, url):
        raise ValueError('Unexpected browser response; cannot verify storefront')


def check_collection_browser(browser, pages):
    page = browser.new_page(viewport={'width':1280,'height':850})
    try:
        for url, expected in pages:
            navigate(page, url)
            wait_for_slugs(page, expected, 'a[href*="/products/"]')
            equal_sets(expected, set(visible_slugs(page, 'a[href*="/products/"]')), 'Fourthwall browser collection')
        print('Fourthwall collection: browser links match independent public HTML')
    except Exception:
        detected = visible_slugs(page, 'a[href*="/products/"]')
        print(f"Fourthwall browser diagnostic: url={page.url}, title={page.title()!r}, visible product links={len(detected)}")
        raise
    finally:
        page.close()


def check_filters(page, selector, all_slugs):
    buttons = page.locator('.filters button')
    kinds = buttons.evaluate_all('els => els.map(el => el.dataset.f)')
    if len(kinds) != len(FILTERS) or set(kinds) != FILTERS:
        raise ValueError(f'Unexpected Shop filters: {kinds}')
    # Derive expected groups while every active link is still visible.
    by_type = {kind: set(visible_slugs(page, selector + f'[data-type="{kind}"]'))
               for kind in FILTERS - {'all'}}
    by_type['all'] = all_slugs
    for kind in sorted(FILTERS - {'all'}) + ['all']:
        button = page.locator(f'.filters button[data-f="{kind}"]')
        button.click()
        actual = visible_slugs(page, selector)
        if (button.get_attribute('aria-pressed') != 'true' or set(actual) != by_type[kind]
                or len(actual) != len(by_type[kind]) or page.locator('#n').inner_text() != str(len(actual))):
            raise ValueError(f'Incorrect visible products or count for filter {kind}')


def check_website(browser, authoritative, width):
    page = browser.new_page(viewport={'width':width,'height':850})
    try:
        with page.expect_response(lambda r: r.url == FEED and r.request.method == 'GET', timeout=30000) as received:
            navigate(page, SITE + '/shop/')
        response = received.value
        if not response.ok:
            raise ValueError(f'Feed HTTP {response.status}')
        items = response.json()
        feed_slugs = validate(items)
        equal_sets(authoritative, feed_slugs, 'Live feed vs independent Fourthwall collection')
        by_slug = {i['slug']: i for i in items}
        selected = [by_slug[slug] for slug in SELECTION]
        selector = 'a.pill[data-type]'
        page.wait_for_function(
            "({root, selector, expected}) => { const current = new Set((" + VISIBLE_JS +
            ")({root, selector})); return current.size === expected.length && expected.every(s => current.has(s)); }",
            arg={'root': ROOT, 'selector': selector, 'expected': sorted(SELECTION)}, timeout=20000)
        page.wait_for_selector('.cols[data-source="fourthwall"]', state='attached')
        links = visible_slugs(page, selector)
        photos = page.locator('.drop img, .col img').evaluate_all('els => els.map(el => el.src)')
        if links != SELECTION or photos != [i['image'] for i in selected]:
            raise ValueError('Shop order or product photos differ from the feed')
        equal_sets(set(SELECTION), set(links), f'GhostHeart Shop at {width}px')
        if len(links) != len(set(links)) or page.locator('#n').inner_text() != str(len(links)):
            raise ValueError('Duplicate product links or incorrect visible count')
        if page.locator(f'a[href="{ALL}"]:visible').count() != 2:
            raise ValueError('Both direct All Products links must remain present')
        if not page.evaluate('document.documentElement.scrollWidth <= innerWidth'):
            raise ValueError('Horizontal overflow')
        # Check all catalog images, including images not individually shown in curated cards.
        bad = [] if width != 390 else page.evaluate("""async items => {
          const failures=[];
          for(let i=0;i<items.length;i+=4) {
            await Promise.all(items.slice(i,i+4).map(async item => {
              const img = new Image(); img.referrerPolicy='no-referrer'; img.src=item.image;
              let timer; try { await Promise.race([img.decode(),new Promise((_,reject)=>timer=setTimeout(()=>reject(Error('timeout')),10000))]);
                if(!img.naturalWidth) failures.push(item.slug);
              } catch { failures.push(item.slug); } finally { clearTimeout(timer); }
            }));
          }
          return failures;
        }""", items)
        if bad:
            raise ValueError(f'Image decode failed: {sorted(bad)}')
        # Static product links can match the feed before the page has rendered its photos.
        for card in page.locator('.col:visible').all():
            img = card.locator('img').first
            img.wait_for(state='visible', timeout=10000)
            img.scroll_into_view_if_needed(timeout=10000)
            if not img.evaluate('async img => { await img.decode(); return img.naturalWidth > 0; }'):
                raise ValueError('Displayed collection image failed')
        check_filters(page, selector, set(SELECTION))
        navigate(page, SITE + '/')
        if page.locator('a[href*="fourthwall.com/products/"], a.pill[data-type], img.product').count():
            raise ValueError('Merchandise product links appeared on GhostHeart homepage')
        print(f'GhostHeart Shop {width}px: {len(links)} matching products; images, filters, links, overflow, homepage checks passed')
    finally:
        page.close()


def main():
    from playwright.sync_api import sync_playwright
    failures = []
    try:
        pages, authoritative = collection_pages()
        print(f'Independent Fourthwall HTML: {len(authoritative)} unique products, {len(pages)} pages')
    except Exception as exc:
        raise SystemExit(f'PUBLIC_CATALOG_UNVERIFIED: {exc}; no conclusion that storefront is empty')
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome')
        try:
            try:
                check_collection_browser(browser, pages)
            except Exception as exc:
                failures.append(f'FOURTHWALL_BROWSER_UNVERIFIED: {exc}; public HTML listed {len(authoritative)} products')
            # Root landing page is not the All Products source of truth.
            page = browser.new_page()
            try:
                navigate(page, ROOT)
                print('Fourthwall landing page (informational, not a completeness check):', len(set(visible_slugs(page, 'a[href*="/products/"]'))))
            except Exception as exc:
                failures.append(f'FOURTHWALL_LANDING_UNVERIFIED: {exc}')
            finally:
                page.close()
            for width in (390,1280):
                try:
                    check_website(browser, authoritative, width)
                except Exception as exc:
                    failures.append(f'GHOSTHEART_WEBSITE_{width}_UNVERIFIED: {exc}')
        finally:
            browser.close()
    if failures:
        raise SystemExit('\n'.join(failures))
    print('PASS: independent Fourthwall collection, browser and live feed/website agree')


if __name__ == '__main__':
    main()
