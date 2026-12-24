#!/usr/bin/env python3
"""Checks for Dom's approved steel redesign (Dec 8, 2026; apply_redesign_dec8.py), after the full build.

The 20 redesigned pages replaced the Wake the Heart shell on the same addresses. These checks carry over what the
older checks protected on those pages: addresses and canonicals, one h1, the real Silver Thread signup, the real
order form wiring, the 16 support resources, the app store links, Dom's content rules and the 24-week plan.
"""
from pathlib import Path
from urllib.parse import urlsplit
import base64
import json
import re

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / '.github/scripts/apply_redesign_dec8.py').read_text(encoding='utf-8')
PAGES = dict(re.findall(r"'[a-z-]+\.html': \('([^']+)', '([^']+)'\)", source))
assert len(PAGES) == 20, PAGES
MAILCHIMP = ('https://myghostheart.us22.list-manage.com/subscribe/post'
             '?u=a7ab330423f3b936c48b8d8ba&id=880e8056a6&f_id=00bec2e1f0')
NAV = ['HOME', 'MUSIC', 'APPS', 'WORK', 'SHOP', 'SUPPORT']
SONG = base64.b64decode('VG8gVGhvc2UgV2hvIFNlcnZlZA==').decode().lower()
TRIBUTE = re.compile(r'<!-- VETERANS TRIBUTE MERCH \(Dom, Dec 2, 2026\) -->.*?<!-- /VETERANS TRIBUTE MERCH -->', re.S)


def page(relative):
    return BeautifulSoup((ROOT / relative).read_text(encoding='utf-8'), 'html.parser')


for relative, path in PAGES.items():
    raw = (ROOT / relative).read_text(encoding='utf-8')
    doc = BeautifulSoup(raw, 'html.parser')
    assert doc.select_one('link[rel=canonical]')['href'] == 'https://www.myghostheart.com' + path, relative
    assert len(doc.select('h1')) == 1 and doc.select_one('meta[name=description]')['content'].strip(), relative
    assert [a.get_text(strip=True) for a in doc.select('header nav.nav a')] == NAV, relative
    assert doc.select_one('footer a[href="/GhostHeart_Privacy.html"]') or relative == 'GhostHeart_Privacy.html', relative
    assert doc.select_one('#ghostheart-ga-loader') and doc.select_one('#ghostheart-metricool-loader'), relative
    # Links between the new pages use the public addresses; pictures come from /assets/redesign-dec8/img/.
    for el in doc.select('[href], [src]'):
        url = el.get('href') or el.get('src')
        assert not re.match(r'^[a-z-]+\.html', url) and not url.startswith('img/'), (relative, url)
        target = urlsplit(url).path
        if url.startswith('/') and target.startswith('/assets/'):
            assert (ROOT / target.lstrip('/')).is_file(), (relative, url)
    text = doc.get_text(' ', strip=True)
    low = text.lower()
    # Dom's rules: no "signal" except his email, no prototype notes, nothing "bonus", no AI labels, no Sunday Lives.
    assert 'signal' not in low.replace('signal@myghostheart.com', ''), relative
    assert 'prototype' not in low and 'bonus' not in low and 'sunday live' not in low, relative
    assert not re.search(r'\bAI[- ](generated|made)\b|made with AI', text, re.I), relative
    # Dom, Dec 8 2026: professional copy, no swearing.
    # Dec 21: preserve three exact lines from the approved full lyric sheets.
    # The public copy rule still covers summaries, stories and every other line.
    copy = low
    if relative == 'music/index.html':
        approved_lines = {
            'story-xTg3u7pfwqc': ['And the whole damn world keeps singing along,'],
            'story-9OXkrmGihLk': ['Tell me what the hell that makes me!', 'Then why the hell are we still deciding'],
        }
        for song_id, lines in approved_lines.items():
            lyrics = doc.find('article', id=song_id).select_one('details .words')
            for line in lines:
                assert list(lyrics.stripped_strings).count(line) == 1, (relative, song_id)
                copy = copy.replace(line.lower(), '', 1)
    assert not re.search(r'\b(shit|hell|damn|fuck)\b', copy), relative
    # The veterans song stays off the site, including the curated Shop.
    rest = TRIBUTE.sub('', raw).lower()
    assert SONG not in rest and SONG.replace(' ', '-') not in rest, relative
    for form in doc.select('form'):
        if form.get('id') == 'help-form':  # order form sends by script
            continue
        assert form['action'] == MAILCHIMP and form['method'] == 'post', relative
        assert form.select_one('input[type=email][name=EMAIL][required]'), relative
        assert form.select_one('input[name=b_a7ab330423f3b936c48b8d8ba_880e8056a6][tabindex="-1"]'), relative

shop = (ROOT / 'shop/index.html').read_text(encoding='utf-8')
assert not TRIBUTE.search(shop), 'Legacy tribute products belong only on Fourthwall'

# The order form keeps the live wiring: a real request saves to the order list through help-form.js.
start = page('start-a-project/index.html')
for src in ('/assets/help/orders-config.js', '/assets/help/order-form.js', '/assets/help/help-form.js'):
    assert start.select_one(f'script[src$="{src}"]'), src
help_form = start.select_one('form#help-form')
assert help_form.select_one('fieldset[data-help-fields][disabled]') and help_form.select_one('[data-help-submit]')
for name in ('name', 'email', 'service', 'details', 'when', 'website'):
    assert help_form.select_one(f'[name={name}]'), name
services = [o['value'] for o in help_form.select('select[name=service] option')]
assert services == ['', 'web_design', 'app_design', 'work_system', 'video_creative', 'other'], services
help_js = (ROOT / 'assets/help/help-form.js').read_text(encoding='utf-8')
saved_as = dict(re.findall(r"(\w+): '(\w+)'", re.search(r'var savedAs = \{([^}]*)\}', help_js).group(1)))
assert set(services[1:]) <= set(saved_as), saved_as
for relative in ('start-a-project/index.html', 'here-to-help/index.html'):
    work = page(relative)
    # Dom, Dec 3 2026: no custom songs and no price list.
    assert not re.search(r'custom song|\$\d', work.get_text(), re.I), relative
assert page('here-to-help/index.html').select_one('a[href^="/start-a-project/"]')

# Find Support: the same 16 resources with the same links, now as cards with data-need tags.
resources = page('GhostHeart_Resources.html')
baseline = json.loads((ROOT / '.github/reviewed-inputs/resources-baseline.json').read_text(encoding='utf-8'))
wanted = sorted(link for card in baseline['cards'].values() for link in card['links'])
found = sorted(a['href'] for a in resources.select('main a[href]'))
missing = [link for link in wanted if link not in found]
assert not missing, missing

# App pages keep the store links; Deal Vector's privacy policy keeps its address and effective date.
assert page('apps/deal-vector/index.html').select_one('a[href*="play.google.com/store/apps/details?id=com.ghostheart.flipmath"]')
assert page('apps/axiomara/index.html').select_one('a[href*="play.google.com/store/apps/details?id=com.ghostheart5.chronospark"]')
# Axiomara demonstrates authored examples only, with no input or account connection.
ax = page('apps/axiomara/index.html')
ax_demo = page('apps/axiomara/demo/index.html')
assert ax.select_one('.hero a[href="/apps/axiomara/demo/"]')
assert ax_demo.select_one('link[rel="canonical"]')['href'] == 'https://www.myghostheart.com/apps/axiomara/demo/'
assert ax_demo.select_one('a[href="/apps/axiomara/"]')
assert ax_demo.select_one('a[href="/GhostHeart_Privacy.html"]')
assert ax_demo.select_one('a[href="https://ghostheart5.github.io/fantastic-guacamole/"]')
assert ax_demo.select_one('a[href="https://play.google.com/store/apps/details?id=com.ghostheart5.chronospark"]')
assert not ax_demo.select('form, input, textarea, select, [contenteditable]')
for loader in ('ghostheart-ga-loader', 'ghostheart-metricool-loader', 'gh-commercial-analytics'):
    assert len(ax_demo.select('#' + loader)) == 1, loader

# The guided demo stays fixed. The separate web calculator accepts local input.
dv = page('apps/deal-vector/index.html')
demo = page('apps/deal-vector/demo/index.html')
assert len(dv.select('#free-tool input[type="number"]')) == 6
assert len(ax.select('#free-tool select')) == 3
assert ax.select_one('#growth-guide').get_text(strip=True) == 'How to pick a task when your to-do list feels overwhelming'
assert dv.select_one('#growth-guide').get_text(strip=True) == 'How to calculate resale profit before buying inventory'
for product in (ax, dv):
    assert len(product.select('#growth-guide')) == 1
    assert product.select_one('section[aria-labelledby="growth-guide"] a[href="#free-tool"]')
    assert product.select_one('#free-tool output') and not product.select('#free-tool form')
    assert product.select_one('#free-tool a[href^="https://play.google.com/"]')
assert dv.select_one('.hero a[href="/apps/deal-vector/demo/"]') and dv.select_one('#how #run')
assert demo.select_one('link[rel="canonical"]')['href'] == 'https://www.myghostheart.com/apps/deal-vector/demo/'
assert demo.select_one('a[href="/apps/deal-vector/"]') and demo.select_one('a[href="/GhostHeart_Privacy.html"]')
assert not demo.select('form, input, textarea, select, [contenteditable]')
for loader in ('ghostheart-ga-loader', 'ghostheart-metricool-loader', 'gh-commercial-analytics'):
    assert len(demo.select('#' + loader)) == 1, loader
dv_privacy = page('apps/deal-vector/privacy/index.html').get_text(' ', strip=True)
assert 'Effective date: November 26, 2026' in dv_privacy and 'ghostheart131517@gmail.com' in dv_privacy

# Site privacy notice: no inline script, and every section of the live notice.
privacy = page('GhostHeart_Privacy.html')
assert not privacy.select('script:not([src])')
for heading in ('Website visit analytics', 'Google Analytics', 'Blog comments', 'Project requests', 'Films and YouTube',
                'Saved on this device', 'What is collected', 'Why it is collected', 'Who processes it', 'Your control',
                'No sale of signup information'):
    assert privacy.find('h2', string=heading), heading
assert privacy.select_one('#requests')

# Wake the Heart: the final 24-week plan, Week 1 The Heart Wakes, finale Carry the Light.
wake_raw = (ROOT / 'wake-the-heart/index.html').read_text(encoding='utf-8')
weeks = re.findall(r'\{nm:"([^"]+)",up:"(\d{4}-\d\d-\d\d)"', wake_raw)
assert len(weeks) == 24 and weeks[0] == ('The Heart Wakes', '2026-11-08') and weeks[-1] == ('Carry the Light', '2027-04-18'), weeks

# Quote Vault: the 17 quotes and their old deep links; How's Your Heart: the six moods.
quotes_raw = (ROOT / 'GhostHeart_Quotes.html').read_text(encoding='utf-8')
assert len(re.findall(r'"[^"]+"', re.search(r'var Q=\[(.*?)\];', quotes_raw, re.S).group(1))) == 17
assert len(page('vault/index.html').select('button.mood[data-m]')) == 6

# Old links into the home page still land (validate_site.py checks the fragments).
home = page('index.html')
for anchor in ('home', 'story', 'vault', 'merch', 'join-the-signal'):
    assert home.select_one('#' + anchor), anchor
assert 'href="/follow/"' in (ROOT / 'index.html').read_text(encoding='utf-8')

print(f'Redesign Dec 8 checks passed: {len(PAGES)} pages')
