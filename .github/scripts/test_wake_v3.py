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
NAV = ['Home', 'Wake the Heart', 'Music', 'Enter My World', 'Work with GhostHeart', 'Portfolio',
       'Merch ↗', 'Stay Connected', 'Find Support']
# Dom, Nov 22 2026: "fix the tabs so about is next to home, name about something else" ... "just GhostHeart" (apply_new_home.py).
PROTECTOR_NAV = ['Home', 'GhostHeart', 'The Vault', 'Work with GhostHeart', 'Portfolio', 'Merch', 'Find Support']
NEW_LOOK = {'here-to-help/index.html', 'GhostHeart_Projects.html', 'GhostHeart_Resources.html', 'GhostHeart_Privacy.html',
            'vault/index.html'}


# Dom, Nov 26 2026: the veterans song is off the site, and its name is not written in the repo either (grade fix 1).
SONG = base64.b64decode('VG8gVGhvc2UgV2hvIFNlcnZlZA==').decode().lower()
# The whole published tree, sources included, must not carry it (GitHub Pages serves .github too).
# Dom, Dec 2 2026: "A VETERANS TRIBUTE SHOULD A WEAR THE HEART TAB TOO". The tribute design's Merch card is the one
# exception: it sits between the VETERANS TRIBUTE MERCH comments (home Merch view and .github/new-home/merch-tribute.part).
_TRIBUTE = re.compile(r'<!-- VETERANS TRIBUTE MERCH \(Dom, Dec 2, 2026\) -->.*?<!-- /VETERANS TRIBUTE MERCH -->', re.S)
_home = (ROOT / 'index.html').read_text(encoding='utf-8')
assert len(_TRIBUTE.findall(_home)) == 1 and _home.index('id="v-merch"') < _home.index('<!-- VETERANS TRIBUTE MERCH')
for _f in ROOT.rglob('*'):
    if _f.is_file() and '.git' not in _f.relative_to(ROOT).parts[:1] and _f.suffix not in ('.png', '.jpg', '.webp', '.mp3', '.mp4', '.pdf', '.ico', '.woff2'):
        _low = _TRIBUTE.sub('', _f.read_bytes().decode('utf-8', 'ignore')).lower()
        assert SONG not in _low and SONG.replace(' ', '-') not in _low, _f


def page(relative):
    return BeautifulSoup((ROOT / relative).read_text(encoding='utf-8'), 'html.parser')


site_js = (ROOT / 'assets/wake-v3/site.js').read_text(encoding='utf-8')
site_css = (ROOT / 'assets/wake-v3/site.css').read_text(encoding='utf-8')
for relative, path in PAGES.items():
    doc = page(relative)
    # Dom, Nov 11 2026: the home page is the new Protected by GhostHeart page (apply_protector_home.py), with its own menu.
    protector_home = relative == 'index.html'
    if not protector_home:
        assert doc.select_one('link[href="/assets/wake-v3/site.css"]') and doc.select_one('script[src="/assets/wake-v3/site.js"]'), relative
    assert doc.select_one('link[rel=canonical]')['href'] == 'https://www.myghostheart.com' + path, relative
    assert len(doc.select('h1')) == 1, relative
    if protector_home:
        nav = doc.select('header.top nav.nav a')
        assert [a.get_text(' ', strip=True) for a in nav] == PROTECTOR_NAV, [a.get_text() for a in nav]
    else:
        nav = doc.select('header.top nav#menu a')
        # Dom, Nov 22 2026 ("make it real"): the pages rebuilt in the new look carry Home's eight tabs (apply_new_pages.py).
        expected = PROTECTOR_NAV if relative in NEW_LOOK else NAV
        assert [a.get_text(' ', strip=True) for a in nav] == expected, (relative, [a.get_text() for a in nav])
        current = [a['href'] for a in nav if a.get('aria-current') == 'page']
        lit = {'/vault/': '/#vault'}.get(path, path)   # How's Your Heart? lights The Vault tab
        in_menu = lit in [a['href'] for a in nav]
        assert current == ([lit] if in_menu else []), (relative, current)
    # Dom, Nov 6: no link may send people to the old site. Every local link stays on these pages or /assets/.
    for el in doc.select('[href], [src]'):
        url = el.get('href') or el.get('src')
        if url.startswith(('https://', 'mailto:', 'tel:', 'sms:', '#')):
            continue
        target = urlsplit(url).path
        asset = target.startswith(('/assets/', '/apps/axiomara/assets/', '/apps/deal-vector/assets/'))
        assert target in PAGES.values() or target in PRODUCT_PAGES or asset or target in ('/favicon.ico', '/site.webmanifest'), (relative, url)
        if target in PRODUCT_PAGES:
            product = page(PRODUCT_PAGES[target])
            assert product.select_one('link[rel=canonical]')['href'] == 'https://www.myghostheart.com' + target, (relative, url)
            assert len(product.select('h1')) == 1 and not product.select_one('meta[http-equiv=refresh]'), (relative, url)
        if asset:
            assert (ROOT / target.lstrip('/')).is_file(), (relative, url)
    text = doc.get_text(' ', strip=True)
    # Dom's rules: no "signal" except his email, no prototype notes, Watch Me Anyway is never "bonus", no AI labels.
    assert 'signal' not in text.lower().replace('signal@myghostheart.com', ''), relative
    assert 'prototype' not in text.lower(), relative
    assert 'bonus' not in text.lower() and 'new idea' not in text.lower(), relative
    assert not re.search(r'\bAI[- ](generated|made)\b|made with AI', text, re.I), relative
    assert not doc.select('.alt-toggle, .alt-a, .proto'), relative
    # Every Silver Thread email box is the real Mailchimp signup (same list as the old homepage form).
    for form in doc.select('form.js-thread'):
        assert form['action'] == MAILCHIMP and form['method'] == 'post', relative
        assert form.select_one('input[type=email][name=EMAIL][required]'), relative
        assert form.select_one('input[name=b_a7ab330423f3b936c48b8d8ba_880e8056a6][tabindex="-1"]'), relative
    forms = doc.select('form')
    if relative == 'here-to-help/index.html':
        # Dom, Dec 3 2026: no custom songs. The project brief form stays on the page and sends nothing.
        assert [f.get('id') for f in forms] == ['help-form', 'brief-form']
        assert not doc.select_one('#brief-form[action], #brief-form [name=email]')
    elif relative == 'vault/index.html':
        assert not forms
    else:
        assert all('js-thread' in f.get('class', []) for f in forms), relative
for word in ('prototype', 'Prototype'):
    assert word not in site_js.split('\n', 1)[1], word

home = page('index.html')
# Protected by GhostHeart home (Dom, Nov 11 2026): one form, the Silver Thread signup. Nov 19 2026: the fire box is gone; the Sunday Live is Words From the Heart.
assert [f.get('id') for f in home.select('form')] == ['join'] and home.select_one('#thread form.js-thread')
assert home.select_one('#q-text') and home.select_one('canvas#living') and not home.select_one('#fire-in')
assert home.select_one('#join-the-signal') and home.select_one('#home')  # old links still land on the home page
for view in ('v-home', 'v-vault', 'v-story', 'v-live', 'v-merch'):
    assert home.select_one('#' + view), view
# Dom, Nov 21 2026: nothing should say veterans anymore; the Week 01 block and the merch tag are gone (apply_no_veterans_home.py).
assert not home.select('section.feat2[data-week="1"]') and 'Veterans Day' not in home.get_text()
assert '24 weeks · Nov 9 to Apr 19' in home.get_text() and '14 weeks' not in home.get_text() and 'Feb 8' not in home.get_text()  # Dom, Nov 26 2026: the final plan runs to Apr 19
# Dec 2 2026: the veterans tribute design's Merch card is the one place the name is written (see _TRIBUTE above).
_merch_tribute = home.select('#v-merch article.m-card h2')
assert sum(SONG == h.get_text().lower() for h in _merch_tribute) == 1
assert SONG not in BeautifulSoup(_TRIBUTE.sub('', _home), 'html.parser').get_text().lower()
assert 'Sunday Live' not in home.get_text()  # grade fixes 1 and 4
#  # Dom, Nov 22 2026: 14 weeks, Nov 9 to Feb 8 (13 weeks + bonus week)
home_raw = (ROOT / 'index.html').read_text(encoding='utf-8')
# Dom, Dec 2 2026: the Vault adds Awakening and You're Not God audio (public on YouTube), apart from the campaign.
assert '/* OLDER ALBUMS IN THE VAULT (Dom, Dec 2, 2026) */' in home_raw
assert home_raw.count('f:"awakening-0') == 7 and home_raw.count('f:"youre-not-god-0') == 3
assert 'papa-didnt' not in home_raw
for asset in re.findall(r'/assets/protector/[a-z0-9-]+\.jpg', home_raw):
    assert (ROOT / asset.lstrip('/')).is_file(), asset

# Dom, Nov 8 2026 (later): "release the entire site and 1st weeks songs ... no other song should be listed".
# The confirmed prototype's campaign pieces are on; only The Heart Wakes songs are listed (apply_week1_songs_only.py).
wake = page('wake-the-heart/index.html')
assert not wake.select_one('meta[http-equiv=refresh]') and wake.select_one('h1'), 'wake-the-heart page is live'
assert 'href="/wake-the-heart/"' in (ROOT / 'index.html').read_text(encoding='utf-8')
assert '/wake-the-heart/' in (ROOT / 'sitemap.xml').read_text(encoding='utf-8')
moved = page('journal/wake-the-heart-week.html')  # old post about the retired album
assert moved.select_one('meta[http-equiv=refresh]')['content'] == '0; url=/journal/'
assert moved.select_one('meta[name=robots]')['content'] == 'noindex'
assert 'wake-the-heart-week' not in (ROOT / 'sitemap.xml').read_text(encoding='utf-8')
music_raw = (ROOT / 'music/index.html').read_text(encoding='utf-8')
assert 'Where it started' not in music_raw and 'class="tplay"' not in music_raw and 'id="album-songs"' in music_raw
for relative in PAGES:
    raw = (ROOT / relative).read_text(encoding='utf-8')
    assert relative == 'index.html' or 'Awakening' not in raw, relative  # Dec 2: the Vault (home) lists the album
weeks = re.findall(r'\{nm:"([^"]+)",up:"(\d{4}-\d\d-\d\d)"', site_js)
# Dom, Nov 26 2026: the final plan, 24 weeks, Week 1 is The Heart Wakes and the finale is Carry the Light on Apr 19.
assert len(weeks) == 24 and weeks[0] == ('The Heart Wakes', '2026-11-08') and weeks[-1] == ('Carry the Light', '2027-04-18'), weeks
assert SONG not in site_js.lower() and SONG.replace(' ', '-') not in site_js.lower()
for mp3 in re.findall(r'"/assets/wake-v3/audio/([^"]+\.mp3)"', site_js):
    assert (ROOT / 'assets/wake-v3/audio' / mp3).stat().st_size > 1_000_000, mp3

music = page('music/index.html')
# Dom, Nov 8 2026: only The Heart Wakes songs are listed on Music (filled in by site.js as each week opens).
assert not music.select('.tracks li[id^="song-"]') and music.select_one('ul#album-songs')

# Dom, Nov 8 2026: older songs off everywhere; Films points to The Heart Wakes premiere only.
films = page('GhostHeart_Videos.html')
assert [a['id'] for a in films.select('article.film[id^="film-"]')] == ['film-the-parts-you-hide', 'film-the-man-beneath-the-moon', 'film-kitchen', 'film-too-small', 'film-why-didnt-you-call', 'film-freedom-belongs-to-everyone', 'film-the-heart-wakes']

# Dom, Nov 26 2026: Lives are off the site; the old Lives address forwards to Home.
live = page('live/index.html')
assert live.select_one('meta[http-equiv=refresh]')['content'] == '0; url=/' and live.select_one('meta[name=robots]')['content'] == 'noindex'

# Dom, Nov 8 2026: the Blog's entries were all about older songs, so it waits for The Heart Wakes notes.
blog = page('journal/index.html')
assert not blog.select('li.nb-item') and blog.select_one('.nb-empty')

vault = page('vault/index.html')
assert len(vault.select('.dial-ring button.dial-m[data-m]')) == 6 and vault.select_one('.dial-out[aria-live]')
picks = re.findall(r'"href": "([^"]+)"', site_js)
assert not re.search(r'"kind": "(?:Film|Song|Blog|Passage|Short)"', site_js), 'Heart Dial still picks older songs'
assert 'That Ain’t Holy' not in site_js and "That Ain't Holy" not in site_js
assert picks and all(h.startswith('https://') or urlsplit(h).path in PAGES.values() for h in picks), picks

work = page('here-to-help/index.html')
for src in ('/assets/help/orders-config.js', '/assets/help/order-form.js', '/assets/help/help-form.js'):
    assert work.select_one(f'script[src="{src}"]'), src
help_form = work.select_one('form#help-form')
assert help_form.select_one('fieldset[data-help-fields][disabled]') and help_form.select_one('[data-help-submit]')
for name in ('name', 'email', 'service', 'details', 'when', 'website'):
    assert help_form.select_one(f'[name={name}]'), name
allowed = {'data_entry', 'word', 'resume', 'powerpoint', 'excel', 'writing', 'proofreading'}  # story-orders.review.sql
# Dom, Dec 3 2026 (Work With + Portfolio blueprint): the choices are the four service groups, in the same order
# as the project brief. help-form.js saves each one under a service name the order database allows.
services = [o['value'] for o in help_form.select('select[name=service] option')]
assert services == ['', 'web_design', 'app_design', 'work_system', 'video_creative', 'other'], services
assert [o['value'] for o in work.select('#brief-service option')] == services[1:]
help_js = (ROOT / 'assets/help/help-form.js').read_text(encoding='utf-8')
saved_as = dict(re.findall(r"(\w+): '(\w+)'", re.search(r'var savedAs = \{([^}]*)\}', help_js).group(1)))
assert set(services[1:]) <= set(saved_as) and set(saved_as.values()) <= allowed, saved_as
# Dom, Dec 3 2026: GhostHeart does not sell custom songs and shows no document or writing price list.
assert not work.select_one('#story-form, .nw-song, .song-opt, [data-order-fields]')
assert not work.select_one('.commission-rates, .tablewrap, table')
assert not re.search(r'custom song|\$\d', work.get_text(), re.I)
assert work.select_one('[data-order-status] [data-order-status-title]') and not work.select_one('details [data-order-status]')
assert work.select_one('a[href="mailto:signal@myghostheart.com"]')
# Same limits as the order database (story-orders.review.sql), so a long story is never silently refused.
limits = {'#h-name': 100, '#h-email': 254, '#h-about': 3600, '#h-when': 100}
for sel, n in limits.items():
    assert work.select_one(sel)['maxlength'] == str(n), sel
assert len('Help with: A connected workspace or playbook\nName: \nNeeded by: \n\n') + 100 + 100 + 3600 <= 4000
# A brief added to the request form must fit the request box (studio-make.js cuts it at 3600 as well).
brief_room = sum(int(work.select_one(sel)['maxlength']) for sel in ('#brief-name', '#brief-goal', '#brief-have'))
assert brief_room + len('Project: \n\nWhat it should help someone do:\n\n\nWhat I already have:\n') <= 3600

# Dom, Dec 3 2026 ("GhostHeart: Work With + Portfolio Blueprint"): "MAKE IT REAL." with four service groups,
# each tied to real work in the Portfolio. No custom songs, no documents and writing offer, no price list.
assert not work.select_one('[href*="/work-samples/"], [src*="/work-samples/"]')
assert work.select_one('h1').get_text(' ', strip=True) == 'Make it real.'
service_names = [s.get_text(strip=True) for s in work.select('details.gm-service .gm-service-name')]
assert service_names == ['Websites & digital experiences', 'Apps & product design',
                         'Connected workspaces & playbooks', 'Video & launch creative'], service_names
portfolio = page('GhostHeart_Projects.html').select_one('main')
for service in work.select('details.gm-service'):
    proofs = service.select('a[href^="/GhostHeart_Projects.html#"]')
    assert proofs and service.select_one('a[data-brief][href="#ask"]'), service.get_text()[:40]
    assert all(portfolio.select_one('article[data-case]#' + a['href'].split('#')[1]) for a in proofs)
assert not re.search(r'documents? (&|and) writing|résumé|resume|proofread|data entry', work.get_text(), re.I)
assert not work.select_one('[hidden] [data-order-status]')
assert not page('GhostHeart_Projects.html').select_one('#kitchen-strip-js')

# Portfolio: "THE WORK. THE HEART." Eight projects, each a card that opens its own story.
assert portfolio.select_one('h1').get_text(' ', strip=True) == 'The work. The heart.'
PROJECTS = ['website', 'axiomara', 'deal-vector', 'worksite', 'playbooks', 'video', 'music', 'identity']
assert [c['data-project'] for c in portfolio.select('#gm-grid a.gm-card')] == PROJECTS
assert [a['id'] for a in portfolio.select('#cases article[data-case]')] == PROJECTS
filters = {b['data-filter'] for b in portfolio.select('[data-filter]')}
for card in portfolio.select('#gm-grid a.gm-card'):
    story = portfolio.select_one('article[data-case]#' + card['data-project'])
    assert card['href'] == '#' + card['data-project'] and card['data-category'] in filters, card['data-project']
    assert story.select_one('h2#' + card['data-project'] + '-title') and len(story.select('.gm-case-body h3')) >= 4
for pid, package in (('axiomara', 'com.ghostheart5.chronospark'), ('deal-vector', 'com.ghostheart.flipmath')):
    project = portfolio.select_one(f'#{pid}')
    assert project.select_one('img[alt]') and project.select_one(f'a[href="/apps/{pid}/"]'), pid
    assert project.select_one(f'a[href="https://play.google.com/store/apps/details?id={package}"]'), pid
# Music is creative work in the portfolio, not a service: no brief link, no shop link, no form.
assert not portfolio.select_one('#music a[href^="/here-to-help/"]')
assert not portfolio.select_one('a[href="/#merch"], img[src$="studio-merch-page.webp"], form')
for filename in ('merch-cracked-heart.jpg', 'trans-heart-design.jpg', 'merch-call-me.jpg', 'merch-freedom.jpg'):
    assert portfolio.select_one(f'#identity img[src$="/{filename}"][alt]'), filename
assert all(name in portfolio.get_text(' ', strip=True) for name in ('ShadowFire', 'Behind the Scars', 'Suno'))
# The app pages and Home still link to "Portfolio / Apps"; that address now shows the app projects.
assert portfolio.select_one('#pf-apps-title')
assert page('index.html').select_one('.gh-commercial-links a[href="/GhostHeart_Projects.html#pf-apps-title"]')
# The music videos are listed in the video project; the one other YouTube link is the early Deal Vector walkthrough.
music_section = portfolio.select_one('#video section[aria-labelledby="pf-music-title"]')
film_links = music_section.select('a[href^="https://www.youtube.com/watch?v="]')
films = {a['href'] for a in film_links}
others = [a['href'] for a in portfolio.select('a[href^="https://www.youtube.com/"]') if a not in film_links]
assert len(film_links) == len(films) and others == ['https://www.youtube.com/watch?v=nPHu7humCKg'], others
assert music_section.select_one('a[href$="8PYTYS6cwPA"][data-from="2026-12-06T16:00:00Z"][hidden]')
assert films == {f'https://www.youtube.com/watch?v={video}' for video in
                 ('XfF_B-_ZNxM', 'l_ftyUginiA', 'z00btt9OHWg', '-ZtyZCxKBM8', 'drIAlxNMWTo', '8PYTYS6cwPA')}

support = page('GhostHeart_Resources.html')
assert len(support.select('.res-grid .resource')) == 16
assert support.select_one('a[href="tel:988"]')
assert 'url("data:' not in site_css
print('PASS site: 12 pages, campaign page on, one menu, no old-site links, real Mailchimp and order forms, '
      '24 weeks to Apr 19, no veterans song, no Lives, Films with every video, Heart Dial without older songs, 16 resources')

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
