#!/usr/bin/env python3
"""Dom's approved steel redesign (Dec 8, 2026): 20 pages, built page by page and approved one at a time.

Sources: .github/redesign-dec8/pages/*.html.src (the approved pages, as reviewed) and .github/redesign-dec8/img/.
Each page replaces the live page at the same public address, so every old link keeps working.
Links between the new pages are rewritten to the public addresses, pictures move to /assets/redesign-dec8/img/,
and each page keeps the old page's canonical address, description, share tags and analytics loaders.
Runs last in build_site.py, so no earlier step rewrites these pages.
"""
from pathlib import Path
import json
import re
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from site_fonts import local_fonts

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / '.github/redesign-dec8'
IMG_URL = '/assets/redesign-dec8/img/'

# approved page -> (file it becomes, public address)
PAGES = {
    'index.html': ('index.html', '/'),
    'music.html': ('music/index.html', '/music/'),
    'apps.html': ('apps/index.html', '/apps/'),
    'work.html': ('here-to-help/index.html', '/here-to-help/'),
    'shop.html': ('shop/index.html', '/shop/'),
    'support.html': ('GhostHeart_Resources.html', '/GhostHeart_Resources.html'),
    'portfolio.html': ('GhostHeart_Projects.html', '/GhostHeart_Projects.html'),
    'films.html': ('GhostHeart_Videos.html', '/GhostHeart_Videos.html'),
    'deal-vector.html': ('apps/deal-vector/index.html', '/apps/deal-vector/'),
    'axiomara.html': ('apps/axiomara/index.html', '/apps/axiomara/'),
    'deal-vector-privacy.html': ('apps/deal-vector/privacy/index.html', '/apps/deal-vector/privacy/'),
    'journal.html': ('journal/index.html', '/journal/'),
    'project.html': ('start-a-project/index.html', '/start-a-project/'),
    'story.html': ('GhostHeart_Story.html', '/GhostHeart_Story.html'),
    'mission.html': ('GhostHeart_Version_Mission.html', '/GhostHeart_Version_Mission.html'),
    'quotes.html': ('GhostHeart_Quotes.html', '/GhostHeart_Quotes.html'),
    'privacy.html': ('GhostHeart_Privacy.html', '/GhostHeart_Privacy.html'),
    'follow.html': ('follow/index.html', '/follow/'),
    'heart.html': ('vault/index.html', '/vault/'),
    'wake.html': ('wake-the-heart/index.html', '/wake-the-heart/'),
}
DESCRIPTIONS = {  # only for the two addresses that are new
    'shop.html': 'Original GhostHeart designs, grouped by collection.',
    'project.html': 'Start a project with GhostHeart Studios: websites, apps, work systems and video.',
    'apps.html': 'GhostHeart Studios apps: Axiomara and Deal Vector on Google Play, with more in development.',
}
KEEP_HEAD = [  # tags carried over from the page being replaced
    r'<link[^>]*rel="canonical"[^>]*>', r'<link[^>]*href="[^"]*"[^>]*rel="canonical"[^>]*>',
    r'<meta[^>]*property="og:[^"]*"[^>]*>', r'<meta[^>]*name="twitter:[^"]*"[^>]*>',
    r'<meta[^>]*name="description"[^>]*>', r'<meta name="description"[^>]*>',
]
LOADERS = ('ghostheart-metricool-loader', 'ghostheart-ga-loader', 'gh-commercial-analytics')


def head_tags(old: str) -> list[str]:
    head = old.split('</head>', 1)[0]
    found = []
    for pattern in KEEP_HEAD:
        for tag in re.findall(pattern, head, re.I):
            if tag not in found:
                found.append(tag)
    for ident in LOADERS:
        m = re.search(r'<script[^>]*id="%s"[^>]*></script>' % ident, old)
        if m and m.group(0) not in found:
            found.append(m.group(0))
    return found


def site_data(home: str) -> str:
    """Search-engine description of the studio. Profile links are read from the Home footer, so they cannot drift."""
    social = re.search(r'<div class="social".*?</div>', home, re.S).group(0)
    site = 'https://www.myghostheart.com/'
    data = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Organization', '@id': site + '#studio', 'name': 'GhostHeart Studios', 'url': site,
         'logo': site + 'icon-512.png', 'sameAs': re.findall(r'href="(https://[^"]+)"', social)},
        {'@type': 'WebSite', '@id': site + '#website', 'name': 'GhostHeart Studios', 'url': site,
         'publisher': {'@id': site + '#studio'}}]}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace('<', '\\u003c') + '</script>'


def rewrite_links(html: str) -> str:
    for name, (_, url) in PAGES.items():
        for quote in ('"', "'"):
            html = html.replace(f'href={quote}{name}#', f'href={quote}{url}#')
            html = html.replace(f'href={quote}{name}?', f'href={quote}{url}?')
            html = html.replace(f'href={quote}{name}{quote}', f'href={quote}{url}{quote}')
    html = re.sub(r'(src=")img/', r'\1' + IMG_URL, html)
    html = re.sub(r'url\((["\']?)img/', r'url(\1' + IMG_URL, html)
    # Scripts from this site load from this site (the previews pointed them at the live address).
    html = html.replace('src="https://www.myghostheart.com/assets/', 'src="/assets/')
    return html


def main() -> None:
    img_out = ROOT / IMG_URL.strip('/')
    img_out.mkdir(parents=True, exist_ok=True)
    for picture in sorted((SRC / 'img').iterdir()):
        shutil.copyfile(picture, img_out / picture.name)
    index_loaders = head_tags((ROOT / 'index.html').read_text(encoding='utf-8'))
    index_loaders = [t for t in index_loaders if any(i in t for i in LOADERS)]
    for name, (target, url) in PAGES.items():
        new = (SRC / 'pages' / (name + '.src')).read_text(encoding='utf-8')
        out = ROOT / target
        old = out.read_text(encoding='utf-8') if out.exists() else ''
        if 'http-equiv="refresh"' in old:  # /apps/ was a forward to the Portfolio; it is a real page again
            old = ''
        # The address is this page's own: carried canonical and og:url tags are replaced, never kept.
        tags = [t for t in (head_tags(old) if old else []) if 'canonical' not in t and 'og:url' not in t]
        tags.insert(0, f'<link rel="canonical" href="https://www.myghostheart.com{url}">')
        if any('property="og:' in t for t in tags):
            tags.insert(1, f'<meta content="https://www.myghostheart.com{url}" property="og:url">')
        # Same visit analytics as Home: the old pages loaded Metricool through wake-v3/site.js, which these don't use.
        for loader in index_loaders:
            ident = re.search(r'id="([^"]+)"', loader).group(1)
            if not any(f'id="{ident}"' in t for t in tags):
                tags.append(loader)
        if not any('name="description"' in t for t in tags):
            tags.insert(1, f'<meta name="description" content="{DESCRIPTIONS[name]}">')
        if name == 'apps.html' and not any('property="og:image"' in t for t in tags):
            tags += [f'<meta content="https://www.myghostheart.com{url}" property="og:url">',
                     '<meta content="website" property="og:type"/>', '<meta content="GhostHeart" property="og:site_name"/>',
                     '<meta content="Apps | GhostHeart Studios" property="og:title"/>',
                     f'<meta content="{DESCRIPTIONS[name]}" property="og:description"/>',
                     '<meta content="https://www.myghostheart.com/assets/story/ghostheart-share-1200x630.jpg" property="og:image"/>',
                     '<meta content="summary_large_image" name="twitter:card"/>']
        if name == 'index.html':
            tags.append(site_data(new))
        tool_descriptions = {'axiomara.html': 'Choose a task that fits your time and energy. Get one free next step in your browser, then plan your day in Axiomara for Android.', 'deal-vector.html': 'Calculate resale profit, selling fees and break-even price in your browser. Save deals and compare offers offline with Deal Vector for Android.'}
        if name in tool_descriptions:
            tags = [re.sub(r'content="[^"]*"', 'content="' + tool_descriptions[name] + '"', tag)
                    if 'name="description"' in tag or 'property="og:description"' in tag else tag for tag in tags]
        new = local_fonts(rewrite_links(new))
        new = re.sub(r'(<p class="legal">[^<]*GhostHeart Studios)(?=</p>)', r'\1™', new, count=1)
        # Every page links the site privacy notice from its footer (analytics are disclosed there).
        if name != 'privacy.html':
            new = re.sub(r'(<p class="legal">.*?)</p>', r'\1 · <a href="/GhostHeart_Privacy.html">Privacy</a></p>', new, count=1, flags=re.S)
        if name == 'privacy.html':
            # The privacy notice carries no inline script; its table-of-contents script is a file.
            scripts = re.findall(r'<script>(.*?)</script>', new, re.S)
            js = ROOT / 'assets/redesign-dec8/privacy.js'
            js.write_text('\n'.join(s.strip() for s in scripts) + '\n', encoding='utf-8', newline='\n')
            new = re.sub(r'<script>.*?</script>', '', new, flags=re.S)
            new = new.replace('</body>', '<script defer src="/assets/redesign-dec8/privacy.js"></script>\n</body>', 1)
        new = re.sub(r'<meta name="description"[^>]*>\n?', '', new)
        tags.append('<meta name="ghostheart-design" content="steel-dec8">')  # sets its own sizes (test_size_caps.cjs)
        new = new.replace('</head>', '\n'.join(tags) + '\n</head>', 1)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(new, encoding='utf-8', newline='\n')
    # Build each guided demo from its own source, including on a clean checkout.
    for app in ('deal-vector', 'axiomara'):
        demo = (SRC / f'pages/{app}-demo.html.src').read_text(encoding='utf-8')
        demo = demo.replace('</head>', '\n'.join(index_loaders) + '\n</head>', 1)
        demo_path = ROOT / 'apps' / app / 'demo/index.html'
        demo_path.parent.mkdir(parents=True, exist_ok=True)
        demo_path.write_text(demo, encoding='utf-8', newline='\n')
    print(f'Redesign Dec 8: {len(PAGES)} approved pages placed at their public addresses.')


main()
