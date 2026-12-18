"""Offline regressions. No live requests or writes to repository/storefront."""
import os
import unittest
from verify_shop_live import (ALL, ROOT, slug_of, collection_pages, equal_sets,
                              wait_for_slugs, visible_slugs, same_destination)
from shop_catalog_guard import check_candidate, validate


def item(slug):
    return {'slug':slug, 'name':slug, 'image':'https://imgproxy.fourthwall.dev/example.png'}


class VerificationTests(unittest.TestCase):
    def test_canonical_product_links(self):
        self.assertEqual(slug_of('/products/example/?ref=x#image'), 'example')
        self.assertEqual(slug_of(ROOT+'/products/example'), 'example')
        for invalid in ['https://elsewhere.example/products/example', '/products/x/y', '/collections/all', 'http://'+ROOT.split('//')[1]+'/products/x']:
            self.assertIsNone(slug_of(invalid))

    def test_pagination_and_duplicate_links(self):
        pages = {ALL: b'<a href="/products/a">A</a><a href="/products/a?x=1">A</a><a rel="next" href="?page=2">Next</a>',
                 ALL+'?page=2':b'<a href="/products/b">B</a>'}
        results, slugs = collection_pages(pages.__getitem__)
        self.assertEqual(len(results),2)
        self.assertEqual(slugs, {'a','b'})

    def test_zero_links_is_unverified(self):
        with self.assertRaisesRegex(ValueError, 'empty store not established'):
            collection_pages(lambda _: b'<html><title>Loading</title></html>')
        with self.assertRaisesRegex(ValueError, 'unverified'):
            equal_sets(set(),set(),'empty')

    def test_pagination_loop_is_unverified(self):
        with self.assertRaisesRegex(ValueError, 'Unexpected pagination'):
            collection_pages(lambda _: b'<a href="/products/a">A</a><a rel="next" href="/collections/all">Next</a>')

    def test_collection_redirects_preserve_page_and_origin(self):
        page = ALL + '?page=2'
        self.assertTrue(same_destination(ALL + '/?page=2', page))
        for wrong in [ALL, ROOT, page.replace('https:', 'http:'), 'https://example.org/collections/all?page=2']:
            self.assertFalse(same_destination(wrong, page))

    def test_identity_not_only_count(self):
        with self.assertRaisesRegex(ValueError, "missing=\\['a'\\], unexpected=\\['b'\\]"):
            equal_sets({'a'},{'b'},'test')

    def test_new_design_auto_accepted(self):
        self.assertEqual(check_candidate([item('a'),item('b')],[item('a')]),{'a','b'})

    def test_missing_branch_differs_from_invalid_previous_catalog(self):
        self.assertEqual(check_candidate([item('a')]), {'a'})
        for bad in (None, [], {}, [item('a'), item('a')]):
            with self.subTest(previous=bad), self.assertRaises(ValueError):
                check_candidate([item('a')], bad)
        with self.assertRaises(ValueError):
            check_candidate([item('a')], approved_removals=['b'])

    def test_partial_catalog_blocked(self):
        with self.assertRaisesRegex(ValueError, 'replacement blocked'):
            check_candidate([item('a')], [item('a'), item('b')])

    def test_truncated_feed_blocked_even_if_count_unchanged(self):
        with self.assertRaisesRegex(ValueError, 'replacement blocked'):
            check_candidate([item('a'),item('c')],[item('a'),item('b')])

    def test_approved_removal_exact_set(self):
        self.assertEqual(check_candidate([item('a')],[item('a'),item('b')],['b']),{'a'})
        with self.assertRaises(ValueError):
            check_candidate([item('a')],[item('a'),item('b')],['c'])

    @unittest.skipUnless(os.environ.get('SHOP_BROWSER_FIXTURE') == '1', 'Enable SHOP_BROWSER_FIXTURE=1 for local Chromium regression')
    def test_delayed_browser_hydration(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            executable = os.environ.get('SHOP_CHROMIUM_EXECUTABLE')
            browser = pw.chromium.launch(executable_path=executable) if executable else pw.chromium.launch(channel='chrome')
            try:
                page = browser.new_page()
                page.set_content('<div id="cards"></div>')
                self.assertEqual(visible_slugs(page, 'a[href*="/products/"]'), [])
                page.evaluate("""root => setTimeout(() => {
                  document.querySelector('#cards').innerHTML =
                    '<a href="'+root+'/products/a">a</a><a href="'+root+'/products/b?ref=x">b</a>';
                }, 300)""", ROOT)
                wait_for_slugs(page, {'a','b'}, 'a[href*="/products/"]', timeout=5000)
                self.assertEqual(set(visible_slugs(page, 'a[href*="/products/"]')), {'a','b'})
            finally:
                browser.close()

    @unittest.skipUnless(os.environ.get('SHOP_BROWSER_FIXTURE') == '1', 'Requires Chromium')
    def test_shop_mirrors_feed(self):
        from pathlib import Path
        from playwright.sync_api import sync_playwright
        from verify_shop_live import FEED, SITE, check_filters
        html = (Path(__file__).resolve().parents[2] / 'shop/index.html').read_text()
        url = SITE + '/shop/'
        with sync_playwright() as pw:
            executable = os.environ.get('SHOP_CHROMIUM_EXECUTABLE')
            browser = pw.chromium.launch(executable_path=executable) if executable else pw.chromium.launch(channel='chrome')
            try:
                for width in [390, 1440]:
                    page = browser.new_page(viewport={'width': width, 'height': 850})
                    page.route('**/*', lambda route: route.abort())
                    page.route(url, lambda route: route.fulfill(content_type='text/html', body=html))
                    slugs = ['new-hoodie', 'trans-heart-sticker', 'freedom-belongs-to-everyone-mug-heart']
                    feed = [dict(item(s), image=f'https://imgproxy.fourthwall.dev/{s}.jpg') for s in slugs]
                    page.route(FEED, lambda route: route.fulfill(json=feed, headers={'Access-Control-Allow-Origin':'*'}))
                    page.goto(url)
                    page.wait_for_selector('.cols[data-source="fourthwall"]', timeout=5000)
                    selector = 'a.pill[data-type]'
                    self.assertEqual(visible_slugs(page, selector), slugs)
                    self.assertEqual(page.locator('.drop img, .col img').evaluate_all('els=>els.map(e=>e.src)'),
                                     [i['image'] for i in feed])
                    self.assertTrue(page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
                    check_filters(page, selector, set(slugs))
                    page.close()
            finally:
                browser.close()

    def test_catalog_rejects_missing_or_duplicate_or_bad_image(self):
        for bad in [[], [item('a'), item('a')], [{**item('a'), 'name': ' '}],
                    [{**item('a'), 'image': None}], [{**item('a'), 'image': ' ' + item('a')['image']}],
                    [{**item('a'), 'image': 'https://imgproxy.fourthwall.dev.evil.example/image'}]]:
            with self.assertRaises(ValueError):
                validate(bad)


if __name__ == '__main__':
    unittest.main()
