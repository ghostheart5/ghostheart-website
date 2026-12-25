#!/usr/bin/env python3
"""Showcase (Dom, Dec 9, 2026): five working builds Dom can link from LinkedIn, plus one page listing them.

Sources: .github/showcase-dec9/pages/*.html.src and .github/showcase-dec9/img/.
- showcase.html.src becomes /showcase/ (the approved Portfolio page's steel design, one row per build).
- Each build becomes /showcase/<name>/. The builds are self-contained concept pieces with made-up clients,
  labelled as such on the page; they keep their own design, collect nothing and send nothing.
Every page gets its own canonical address, share tags (for LinkedIn previews) and the site's visit analytics.
Runs right after the steel redesign, before the sitemap is rebuilt.
"""
from pathlib import Path
import html
import re
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from site_fonts import local_fonts

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / '.github/showcase-dec9'
SITE = 'https://www.myghostheart.com'
IMG_URL = '/assets/showcase-dec9/img/'
LOADERS = ('ghostheart-metricool-loader', 'ghostheart-ga-loader', 'gh-commercial-analytics')
# links inside the Showcase page, which was made from the Portfolio page source
STEEL_LINKS = {'index.html': '/', 'music.html': '/music/', 'apps.html': '/apps/', 'work.html': '/here-to-help/',
               'shop.html': '/shop/', 'support.html': '/GhostHeart_Resources.html', 'project.html': '/start-a-project/',
               'portfolio.html': '/GhostHeart_Projects.html', 'story.html': '/GhostHeart_Story.html'}
PAGES = {  # source -> (public address, share title, description)
    'showcase.html': ('/showcase/', 'Showcase | GhostHeart Studios',
                      'Five working builds by GhostHeart Studios: an app, a website, a product redesign, a business automation and a creative campaign.'),
    'lyric-sheet-builder.html': ('/showcase/lyric-sheet-builder/', 'Lyric Sheet Builder | GhostHeart Studios',
                                 'Paste your lyrics, add the song details once, and print a clean one-page lyric sheet. A working app by GhostHeart Studios.'),
    'thaw-records.html': ('/showcase/thaw-records/', 'Thaw Records, a concept website | GhostHeart Studios',
                          'A concept website for a made-up Wisconsin record shop, designed and built by GhostHeart Studios.'),
    'pickup-schedule-redesign.html': ('/showcase/pickup-schedule-redesign/', 'Pickup schedule redesign | GhostHeart Studios',
                                      'A before-and-after product redesign of a made-up town\'s trash and recycling schedule, by GhostHeart Studios.'),
    'thaw-automation.html': ('/showcase/thaw-automation/', 'Small business automation concept | GhostHeart Studios',
                             'A working simulation of small business automations with owner approval, designed and built by GhostHeart Studios.'),
    'cedar-smoke-campaign.html': ('/showcase/cedar-smoke-campaign/', 'Cedar Smoke release campaign | GhostHeart Studios',
                                  'A creative campaign concept for a made-up album release, designed and built by GhostHeart Studios.'),
}


def main() -> None:
    img_out = ROOT / IMG_URL.strip('/')
    img_out.mkdir(parents=True, exist_ok=True)
    for picture in sorted((SRC / 'img').iterdir()):
        shutil.copyfile(picture, img_out / picture.name)
    home = (ROOT / 'index.html').read_text(encoding='utf-8')
    loaders = [m.group(0) for i in LOADERS for m in [re.search(r'<script[^>]*id="%s"[^>]*></script>' % i, home)] if m]
    for name, (url, title, desc) in PAGES.items():
        page = (SRC / 'pages' / (name + '.src')).read_text(encoding='utf-8')
        slug = url.strip('/').split('/')[-1]
        picture = f'{SITE}{IMG_URL}{slug}.jpg' if slug != 'showcase' else f'{SITE}{IMG_URL}thaw-records.jpg'
        if name == 'showcase.html':
            page = local_fonts(page)
            for src_name, public in STEEL_LINKS.items():
                for quote in ('"', "'"):
                    page = page.replace(f'href={quote}{src_name}#', f'href={quote}{public}#')
                    page = page.replace(f'href={quote}{src_name}{quote}', f'href={quote}{public}{quote}')
            page = re.sub(r'(src=")img/', r'\1/assets/redesign-dec8/img/', page)
            page = re.sub(r'url\((["\']?)img/', r'url(\1/assets/redesign-dec8/img/', page)
            page = re.sub(r'(<p class="legal">[^<]*GhostHeart Studios)(?=</p>)', r'\1™', page, count=1)
            page = re.sub(r'(<p class="legal">.*?)</p>', r'\1 · <a href="/GhostHeart_Privacy.html">Privacy</a></p>', page, count=1, flags=re.S)
            design = '<meta name="ghostheart-design" content="steel-dec8">'
        else:
            # the studio credit on each build leads back to the Showcase page
            page = page.replace('href="https://www.myghostheart.com"', 'href="/showcase/"')
            design = '<meta name="ghostheart-design" content="showcase-dec9">'
        page = re.sub(r'<meta name="description"[^>]*>\n?', '', page)
        page = re.sub(r'<meta name="robots"[^>]*>\n?', '', page)
        tags = [f'<link rel="canonical" href="{SITE}{url}">',
                f'<meta name="description" content="{html.escape(desc)}">',
                f'<meta content="{html.escape(title)}" property="og:title">',
                f'<meta content="{html.escape(desc)}" property="og:description">',
                f'<meta content="{SITE}{url}" property="og:url">',
                '<meta content="website" property="og:type">',
                f'<meta content="{picture}" property="og:image">',
                '<meta content="summary_large_image" name="twitter:card">',
                *loaders, design]
        page = page.replace('</head>', '\n'.join(tags) + '\n</head>', 1)
        out = ROOT / url.strip('/') / 'index.html'
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding='utf-8', newline='\n')
    print(f'Showcase Dec 9: {len(PAGES)} pages placed under /showcase/.')


main()
