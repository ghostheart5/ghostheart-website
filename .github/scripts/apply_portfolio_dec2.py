#!/usr/bin/env python3
"""Render the Work and Portfolio views, keep the Portfolio menu label and style the app pages.

The standalone page designs live in .github/new-home. The existing commercial
pipeline still owns the quote form. Dom, Dec 3 2026: no document or writing price list and no
custom songs, so the rates table and the hidden song order section are left out of the page.

Dom, Dec 3 2026 ("GhostHeart: Work With + Portfolio Blueprint"): both views follow the blueprint.
Work With GhostHeart is "MAKE IT REAL." with four service groups; Portfolio is "THE WORK. THE HEART."
with eight projects. The request form's choices are the four service groups.
"""
import re
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
MARK = '<!-- PORTFOLIO AND WORK (Dom, Dec 2, 2026) -->'
VIEWER = ('<link rel="stylesheet" href="/assets/new-look/studio-viewer.css">\n'
          '<script defer src="/assets/new-look/studio-viewer.js"></script>')


def read(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def write(rel, text):
    (ROOT / rel).write_text(text, encoding='utf-8')


# ---------------------------------------------------------------- 1. Projects becomes Portfolio in every menu
NAMES = {'Projects': 'Portfolio', 'Go to Projects': 'Go to the Portfolio',
         'All GhostHeart projects': 'The GhostHeart portfolio', 'Open GhostHeart projects': 'Open the GhostHeart portfolio'}
LINK = re.compile(r'(<a\b[^>]*\bhref="(?:\.\./|/)?GhostHeart_Projects\.html(?:#[^"]*)?"[^>]*>)(' +
                  '|'.join(map(re.escape, NAMES)) + r')(</a>)')
renamed = 0
for path in sorted(ROOT.rglob('*.html')):
    parts = path.relative_to(ROOT).parts
    if parts[0] in ('.git', '.github', 'node_modules'):
        continue
    text = path.read_text(encoding='utf-8')
    new, n = LINK.subn(lambda m: m[1] + NAMES[m[2]] + m[3], text)
    if n:
        path.write_text(new, encoding='utf-8')
        renamed += n
assert renamed >= 40, renamed

# ---------------------------------------------------------------- Work and Portfolio
def render_view(page, name, content, stylesheet, title, description):
    """Replace the view only. Keep the generated navigation, tracking and footer."""
    start_tag = f'<div class="view" data-view="{name}">'
    assert page.count(start_tag) == 1, name
    start = page.index(start_tag) + len(start_tag)
    end = page.index('</div>\n</main>', start)
    page = page[:start] + '\n' + content.strip() + '\n' + page[end:]

    caps = '<link rel="stylesheet" href="/assets/shared/size-caps.css" id="gh-size-caps">'
    assert page.count(caps) == 1 and (ROOT / stylesheet.lstrip('/')).is_file(), stylesheet
    page = page.replace(caps, f'<link rel="stylesheet" href="{stylesheet}">\n' + caps)
    page = re.sub(r'<title>[^<]*</title>', f'<title>{title}</title>', page, count=1)
    for fields, value in (('property="og:title"|name="twitter:title"', title),
                          ('name="description"|property="og:description"|name="twitter:description"', description)):
        page = re.sub(rf'(<meta (?:{fields}) content=")[^"]*"', lambda m: m[1] + value + '"', page)
    return page


# The request form's choices: the four service groups. help-form.js saves each under a service name
# the order database already accepts (story-orders.review.sql); the visitor's choice rides in the request text.
SERVICES = (('', 'Choose one'), ('web_design', 'A website or digital experience'),
            ('app_design', 'An app or product design'), ('work_system', 'A connected workspace or playbook'),
            ('video_creative', 'Video or launch creative'), ('other', 'Let’s figure out the scope'))

work = read('here-to-help/index.html')
work_view = read('.github/new-home/work-studio.part')
work_doc = BeautifulSoup(work, 'html.parser')
for marker, selector in {
    'HELP_FORM': 'form#help-form',
    'ORDER_STATUS': '[aria-label="Existing order status"]',
}.items():
    slot = f'<!-- {marker} -->'
    matches = work_doc.select(selector)
    assert work_view.count(slot) == 1 and len(matches) == 1, (slot, selector)
    if marker == 'HELP_FORM':
        matches[0]['tabindex'] = '-1'  # The quote link moves keyboard focus to the form.
        choices = matches[0].select_one('select[name=service]')
        choices.clear()
        for value, label in SERVICES:
            option = work_doc.new_tag('option', value=value)
            option.string = label
            choices.append(option)
    if marker == 'ORDER_STATUS':
        # Its child already announces payment updates as a live status.
        del matches[0]['aria-label']
    work_view = work_view.replace(slot, str(matches[0]))

write('here-to-help/index.html', render_view(
    work, 'work', work_view, '/assets/new-look/studio-make.css',
    'Work With GhostHeart | Websites, Apps, Systems &amp; Video',
    'I design and build websites, apps, connected workspaces and video. See the real work behind '
    'each service and start a project brief with GhostHeart Studios.',
))

p = render_view(
    read('GhostHeart_Projects.html'), 'projects', read('.github/new-home/portfolio.part'),
    '/assets/new-look/studio-make.css', 'Portfolio | GhostHeart Studios',
    'The websites, systems, apps, videos and music I’ve designed, built, written and directed, '
    'with my role in each project.',
)
write('GhostHeart_Projects.html', p)

# ---------------------------------------------------------------- App detail pages
# Reuse the portfolio navigation so the app pages stay inside the studio site.
site_header = p[p.index('<header class="top">'):p.index('</header>', p.index('<header class="top">')) + len('</header>')]
site_header = site_header.replace(' aria-current="page"', '')
site_footer = p[p.index('<footer>'):p.index('</footer>') + len('</footer>')]
assert 'Portfolio</a>' in site_header and 'Portfolio</a>' in site_footer

APP_PAGES = {
    'axiomara': {
        'title': 'Axiomara Daily Planner | GhostHeart Studios',
        'description': 'Plan tasks around today’s time and energy, compare changes and review your next step. Explore the Android app through real screens from Axiomara on Google Play.',
        'icon': '/apps/axiomara/assets/app-icon.webp',
        'share_image': '/assets/story/ghostheart-share-1200x630.jpg',
    },
    'deal-vector': {
        'title': 'Deal Vector Profit Calculator | GhostHeart Studios',
        'description': 'Check your own resale numbers. Calculate selling fees, estimated profit and a break-even sale price, then explore Deal Vector on Android.',
        'icon': '/assets/portfolio/deal-vector-icon.png',
        'share_image': '/apps/deal-vector/assets/deal-vector-feature.png',
    },
}

for slug, product in APP_PAGES.items():
    route = f'/apps/{slug}/'
    page_path = f'apps/{slug}/index.html'
    canonical = 'https://www.myghostheart.com' + route
    # Keep each page’s existing analytics configuration. Axiomara's generator sets
    # the optional measurement ID from the site config earlier in the pipeline.
    previous_head = BeautifulSoup(read(page_path), 'html.parser').head
    scripts = '\n'.join(str(tag) for tag in previous_head.select('script#ghostheart-ga-loader, script#gh-commercial-analytics'))
    content = read(f'.github/new-home/{slug}.part').strip()
    title, description = product['title'], product['description']
    calculator_css = ('<link rel="stylesheet" href="/apps/deal-vector/assets/calculator.css"/>'
                      if slug == 'deal-vector' else '')
    write(page_path, f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<meta name="referrer" content="strict-origin-when-cross-origin"/>
<title>{title}</title>
<meta name="description" content="{description}"/>
<meta property="og:title" content="{title}"/>
<meta property="og:description" content="{description}"/>
<meta property="og:type" content="website"/>
<meta property="og:url" content="{canonical}"/>
<meta property="og:image" content="https://www.myghostheart.com{product['share_image']}"/>
<meta name="twitter:card" content="summary_large_image"/>
<meta name="theme-color" content="#101012"/>
<link rel="canonical" href="{canonical}"/>
<link rel="icon" href="{product['icon']}"/>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&amp;family=Sedgwick+Ave+Display&amp;family=Bebas+Neue&amp;family=IBM+Plex+Mono:wght@400;500;600&amp;family=Space+Grotesk:wght@400;500;700&amp;display=swap"/>
<link rel="stylesheet" href="/assets/wake-v3/site.css"/>
<link rel="stylesheet" href="/assets/new-look/pages.css"/>
<link rel="stylesheet" href="/assets/new-look/studio-app.css"/>
{calculator_css}
{VIEWER}
<link rel="stylesheet" href="/assets/shared/size-caps.css" id="gh-size-caps"/>
{scripts}
</head>
<body class="newlook gh-app" data-page="app">
{MARK}
<a class="skip" href="#main">Skip to content</a>
{site_header}
<main class="app" id="main">
{content}
</main>
{site_footer}
<script src="/assets/wake-v3/site.js"></script>
</body>
</html>
''')
print(f'Portfolio menu links updated: {renamed}. Work, Portfolio and both app pages built.')
