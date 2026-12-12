#!/usr/bin/env python3
"""Wake the Heart site (prototype v3, confirmed by Dom Nov 6 2026): static checks after the full build."""
from pathlib import Path
from urllib.parse import urlsplit
import base64
import re

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
MAILCHIMP = ('https://myghostheart.us22.list-manage.com/subscribe/post'
             '?u=a7ab330423f3b936c48b8d8ba&id=880e8056a6&f_id=00bec2e1f0')
PAGES = {
    'index.html': '/', 'wake-the-heart/index.html': '/wake-the-heart/', 'music/index.html': '/music/',
    'GhostHeart_Videos.html': '/GhostHeart_Videos.html',
    'GhostHeart_Story.html': '/GhostHeart_Story.html', 'journal/index.html': '/journal/',
    'vault/index.html': '/vault/', 'here-to-help/index.html': '/here-to-help/',
    'GhostHeart_Projects.html': '/GhostHeart_Projects.html', 'follow/index.html': '/follow/',
    'GhostHeart_Resources.html': '/GhostHeart_Resources.html', 'GhostHeart_Privacy.html': '/GhostHeart_Privacy.html',
}
# Product landing pages are separate from the campaign shell. Allow only these
# exact local destinations and verify both real pages and their canonicals.
PRODUCT_PAGES = {
    '/apps/axiomara/': 'apps/axiomara/index.html',
    '/apps/deal-vector/': 'apps/deal-vector/index.html',
}
# Dom, Nov 26 2026 (site grade fixes, apply_grade_fixes.py): Lives are off the site.
# Dom, Dec 2 2026: "PORTOFILIO INSTEAD OF PROJECTS" (apply_portfolio_dec2.py); the address stays GhostHeart_Projects.html.
# Dom, Nov 22 2026: "fix the tabs so about is next to home, name about something else" ... "just GhostHeart" (apply_new_home.py).
PROTECTOR_NAV = ['Home', 'GhostHeart', 'The Vault', 'Work with GhostHeart', 'Portfolio', 'Merch', 'Find Support']


# Dom, Nov 26 2026: the veterans song is off the site, and its name is not written in the repo either (grade fix 1).
SONG = base64.b64decode('VG8gVGhvc2UgV2hvIFNlcnZlZA==').decode().lower()
# The whole published tree, sources included, must not carry it (GitHub Pages serves .github too).
# Dom, Dec 2 2026: "A VETERANS TRIBUTE SHOULD A WEAR THE HEART TAB TOO". The tribute design's Merch card is the one
# exception: it sits between the VETERANS TRIBUTE MERCH comments (home Merch view and .github/new-home/merch-tribute.part).
_TRIBUTE = re.compile(r'<!-- VETERANS TRIBUTE MERCH \(Dom, Dec 2, 2026\) -->.*?<!-- /VETERANS TRIBUTE MERCH -->', re.S)
_home = (ROOT / 'index.html').read_text(encoding='utf-8')
# Dom, Dec 8 2026 (steel redesign): the tribute merch card moved from the old home's Merch view to the Shop page.
_home = (ROOT / 'shop/index.html').read_text(encoding='utf-8')
assert len(_TRIBUTE.findall(_home)) == 1
for _f in ROOT.rglob('*'):
    if _f.is_file() and '.git' not in _f.relative_to(ROOT).parts[:1] and _f.suffix not in ('.png', '.jpg', '.webp', '.mp3', '.mp4', '.pdf', '.ico', '.woff2'):
        _low = _TRIBUTE.sub('', _f.read_bytes().decode('utf-8', 'ignore')).lower()
        assert SONG not in _low and SONG.replace(' ', '-') not in _low, _f


def page(relative):
    return BeautifulSoup((ROOT / relative).read_text(encoding='utf-8'), 'html.parser')


site_js = (ROOT / 'assets/wake-v3/site.js').read_text(encoding='utf-8')
site_css = (ROOT / 'assets/wake-v3/site.css').read_text(encoding='utf-8')

# Dom, Dec 8 2026: these 12 addresses took the approved steel redesign (apply_redesign_dec8.py). Their page checks
# (one h1, canonicals, menu, Mailchimp signup, order form, 16 resources, no banned words) are in test_redesign_dec8.py.

for word in ('prototype', 'Prototype'):
    assert word not in site_js.split('\n', 1)[1], word


wake = page('wake-the-heart/index.html')
assert not wake.select_one('meta[http-equiv=refresh]') and wake.select_one('h1'), 'wake-the-heart page is live'
# Home now uses a single primary menu. Wake the Heart remains available from Music.
home = page('index.html')
assert not home.select_one('nav.quick, a[href="/wake-the-heart/"]')
assert [a['href'] for a in home.select('header nav[aria-label="Main"] a')] == [
    '/', '/music/', '/apps/', '/here-to-help/', '/shop/', '/GhostHeart_Resources.html',
]
assert 'href="/wake-the-heart/"' in (ROOT / 'music/index.html').read_text(encoding='utf-8')
assert '/wake-the-heart/' in (ROOT / 'sitemap.xml').read_text(encoding='utf-8')
moved = page('journal/wake-the-heart-week.html')  # old post about the retired album
assert moved.select_one('meta[http-equiv=refresh]')['content'] == '0; url=/journal/'
assert moved.select_one('meta[name=robots]')['content'] == 'noindex'
assert 'wake-the-heart-week' not in (ROOT / 'sitemap.xml').read_text(encoding='utf-8')
for relative in PAGES:
    raw = (ROOT / relative).read_text(encoding='utf-8')
    assert relative == 'index.html' or 'Awakening' not in raw, relative  # Dec 2: the Vault (home) lists the album
weeks = re.findall(r'\{nm:"([^"]+)",up:"(\d{4}-\d\d-\d\d)"', site_js)
# Dom, Nov 26 2026: the final plan, 24 weeks, Week 1 is The Heart Wakes and the finale is Carry the Light on Apr 19.
assert len(weeks) == 24 and weeks[0] == ('The Heart Wakes', '2026-11-08') and weeks[-1] == ('Carry the Light', '2027-04-18'), weeks
assert SONG not in site_js.lower() and SONG.replace(' ', '-') not in site_js.lower()
for mp3 in re.findall(r'"/assets/wake-v3/audio/([^"]+\.mp3)"', site_js):
    assert (ROOT / 'assets/wake-v3/audio' / mp3).stat().st_size > 1_000_000, mp3


# Dom, Nov 26 2026: Lives are off the site; the old Lives address forwards to Home.
live = page('live/index.html')
assert live.select_one('meta[http-equiv=refresh]')['content'] == '0; url=/' and live.select_one('meta[name=robots]')['content'] == 'noindex'


picks = re.findall(r'"href": "([^"]+)"', site_js)
assert not re.search(r'"kind": "(?:Film|Song|Blog|Passage|Short)"', site_js), 'Heart Dial still picks older songs'
assert 'That Ain’t Holy' not in site_js and "That Ain't Holy" not in site_js
assert picks and all(h.startswith('https://') or urlsplit(h).path in PAGES.values() for h in picks), picks

# The order form moved to Start a Project with the redesign. Same limits as the order database (story-orders.review.sql).
work = page('start-a-project/index.html')
# Same limits as the order database (story-orders.review.sql), so a long story is never silently refused.
limits = {'#h-name': 100, '#h-email': 254, '#h-about': 3600, '#h-when': 100}
for sel, n in limits.items():
    assert work.select_one(sel)['maxlength'] == str(n), sel
assert len('Help with: A connected workspace or playbook\nName: \nNeeded by: \n\n') + 100 + 100 + 3600 <= 4000

print('PASS site: campaign page on, 24 weeks to Apr 19, no veterans song outside the Shop tribute card, no Lives, '
      'Heart Dial without older songs, order form limits')

# Metricool website counter (Nov 18, 2026): every main page must load it. The Nov 11 home page dropped it
# and Metricool recorded 0 visits from Nov 15. A page counts when it loads one of the three loaders.
METRICOOL_LOADERS = ('/assets/shared/ghostheart-metricool.js', 'assets/shared/ghostheart-world.js', '/assets/wake-v3/site.js')
METRICOOL_HASH = "hash: '9e25430c6db07385d4e58579695b9e8b'"
for loader in ('assets/shared/ghostheart-metricool.js', 'assets/shared/ghostheart-world.js', 'assets/wake-v3/site.js'):
    assert METRICOOL_HASH in (ROOT / loader).read_text(encoding='utf-8'), f'{loader}: Metricool brand hash missing'
for relative in PAGES:
    srcs = [s.get('src', '') for s in page(relative).find_all('script')]
    assert any(src.endswith(l.lstrip('/')) for src in srcs for l in METRICOOL_LOADERS), f'{relative}: no Metricool website counter'
print('Metricool website counter on every main page.')
