#!/usr/bin/env python3
"""Render the Work and Portfolio views, keep the Portfolio menu label and style the app pages.

The standalone page designs live in .github/new-home. The existing commercial
pipeline still owns the quote form, document rates and legacy order handling.
"""
import re
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
MARK = '<!-- PORTFOLIO AND WORK (Dom, Dec 2, 2026) -->'


def read(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def write(rel, text):
    (ROOT / rel).write_text(text, encoding='utf-8')


def between(text, start, end, include_end=True):
    a = text.index(start)
    b = text.index(end, a) + (len(end) if include_end else 0)
    return a, b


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


work = read('here-to-help/index.html')
work_view = read('.github/new-home/work-studio.part')
work_doc = BeautifulSoup(work, 'html.parser')
for marker, selector in {
    'HELP_FORM': 'form#help-form',
    'DOCUMENT_RATES': '.tablewrap',
    'ORDER_STATUS': '[aria-label="Existing order status"]',
    'LEGACY_ORDER': 'section.nw-song[hidden]',
}.items():
    slot = f'<!-- {marker} -->'
    matches = work_doc.select(selector)
    assert work_view.count(slot) == 1 and len(matches) == 1, (slot, selector)
    if marker == 'HELP_FORM':
        matches[0]['tabindex'] = '-1'  # The quote link moves keyboard focus to the form.
    if marker == 'ORDER_STATUS':
        # Its child already announces payment updates as a live status.
        del matches[0]['aria-label']
    work_view = work_view.replace(slot, str(matches[0]))

write('here-to-help/index.html', render_view(
    work, 'work', work_view, '/assets/new-look/work-studio.css',
    'Work With GhostHeart | Website Design, Documents &amp; Writing',
    'Commission a website, refresh an existing site, or get help with documents and writing. '
    'See studio work and request a quote from GhostHeart Studios.',
))

p = render_view(
    read('GhostHeart_Projects.html'), 'projects', read('.github/new-home/portfolio.part'),
    '/assets/new-look/portfolio.css', 'Portfolio | GhostHeart Studios',
    'Explore work made by GhostHeart Studios, from Axiomara and Deal Vector on Android '
    'to music videos, original artwork and the studio website.',
)
write('GhostHeart_Projects.html', p)

# ---------------------------------------------------------------- 4. App pages in the site's look, with its menu
site_header = p[p.index('<header class="top">'):p.index('</header>', p.index('<header class="top">')) + len('</header>')]
site_header = site_header.replace(' aria-current="page"', '')
site_footer = p[p.index('<footer>'):p.index('</footer>') + len('</footer>')]
assert 'Portfolio</a>' in site_header and 'Portfolio</a>' in site_footer and 'aria-current' not in site_header
HEAD_LINKS = ('<meta name="theme-color" content="#050505"/>'
              '<link href="https://fonts.googleapis.com/css2?family=Anton&amp;family=Sedgwick+Ave+Display&amp;family=Bebas+Neue&amp;family=IBM+Plex+Mono:wght@400;500;600&amp;family=Space+Grotesk:wght@400;500;700&amp;display=swap" rel="stylesheet">'
              '<link rel="stylesheet" href="/assets/wake-v3/site.css"><link rel="stylesheet" href="/assets/new-look/pages.css">')
APP_CSS = '''<style>
html body.newlook.gh-app .skip{position:absolute;left:-10000px}
html body.newlook.gh-app .skip:focus{left:12px;top:12px;padding:8px;background:#181818;z-index:50}
html body.newlook.gh-app .app-bar{width:min(1120px,calc(100% - 32px));margin:18px auto 0;display:flex;flex-wrap:wrap;gap:8px 20px;align-items:center;border-bottom:1px solid var(--nh-line);padding-bottom:12px}
html body.newlook.gh-app .app-bar a{color:var(--nh-silver);text-decoration:none;font:400 15px/1 var(--nh-title);letter-spacing:.05em;text-transform:uppercase}
html body.newlook.gh-app .app-bar a:hover,html body.newlook.gh-app .app-bar a:focus-visible{color:var(--nh-white)}
html body.newlook.gh-app .app-bar .back{color:var(--nh-white)}
html body.newlook.gh-app main.app>section{width:min(1120px,calc(100% - 32px));margin:auto;padding:30px 0;border-bottom:1px solid var(--nh-line)}
html body.newlook.gh-app main.app>section:last-child{border-bottom:0}
html body.newlook.gh-app main.app h1{font-size:clamp(40px,7vw,76px);line-height:.98;margin:12px 0 18px}
html body.newlook.gh-app main.app h1 span{color:var(--nh-red)}
html body.newlook.gh-app main.app h2{font-size:clamp(26px,3.2vw,38px);margin:0 0 12px}
html body.newlook.gh-app main.app h3{font-size:22px;margin:0 0 6px}
html body.newlook.gh-app main.app p{color:#d6d6d4;max-width:70ch}
html body.newlook.gh-app main.app a{color:var(--nh-white)}
html body.newlook.gh-app .kicker,html body.newlook.gh-app .eyebrow{color:var(--nh-red);font:600 13px/1.2 var(--nh-mono,"IBM Plex Mono",monospace);letter-spacing:.14em;text-transform:uppercase}
html body.newlook.gh-app .lead{font-size:19px;color:var(--nh-white)}
html body.newlook.gh-app .badge{display:inline-block;border:1px solid var(--nh-red);padding:4px 12px;color:var(--nh-white);font-size:14px}
html body.newlook.gh-app .note,html body.newlook.gh-app .small{color:var(--nh-silver);font-size:14px}
html body.newlook.gh-app .actions{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}
html body.newlook.gh-app main.app a.primary,html body.newlook.gh-app main.app a.secondary{display:inline-flex;align-items:center;min-height:44px;padding:12px 16px;font:400 16px/1 var(--nh-title);letter-spacing:.05em;text-transform:uppercase;text-decoration:none;border:1px solid var(--nh-red);background:var(--nh-red);color:#fff}
html body.newlook.gh-app main.app a.secondary{background:transparent;border-color:var(--nh-silver);color:var(--nh-white)}
html body.newlook.gh-app main.app a.primary:hover{background:var(--nh-hot);border-color:var(--nh-hot)}
html body.newlook.gh-app main.app a.secondary:hover{background:var(--nh-white);color:#000}
html body.newlook.gh-app .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:14px}
html body.newlook.gh-app article,html body.newlook.gh-app .card{background:var(--nh-panel);border:1px solid var(--nh-line);border-top:4px solid var(--nh-red);padding:18px}
html body.newlook.gh-app .card .step{color:var(--nh-red);font:600 14px/1 var(--nh-mono,"IBM Plex Mono",monospace)}
html body.newlook.gh-app #app-screens img{display:block;width:auto;max-width:100%;height:320px;max-height:38vh;object-fit:contain;margin:10px auto;background:#0a101c;border:1px solid var(--nh-line)}
html body.newlook.gh-app .hero{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:36px;align-items:center}
html body.newlook.gh-app .hero.solo{grid-template-columns:minmax(0,1fr)}
html body.newlook.gh-app .calculation{background:var(--nh-panel);border:1px solid var(--nh-line);border-top:4px solid var(--nh-red);padding:24px}
html body.newlook.gh-app .calculation dl{margin:16px 0}
html body.newlook.gh-app .calculation dl div{display:flex;justify-content:space-between;gap:20px;padding:10px 0;border-bottom:1px solid var(--nh-line);color:#d6d6d4}
html body.newlook.gh-app dd{margin:0;font-variant-numeric:tabular-nums;color:var(--nh-white)}
html body.newlook.gh-app .number{font:400 56px/1.05 var(--nh-title);color:var(--nh-white);margin:8px 0}
html body.newlook.gh-app .boundary{padding:22px;border-left:4px solid var(--nh-red);background:var(--nh-panel)}
html body.newlook.gh-app .walkthroughs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
html body.newlook.gh-app main.app .walkthroughs a{display:block;padding:20px;border:1px solid var(--nh-line);background:var(--nh-panel);text-decoration:none}
html body.newlook.gh-app .walkthroughs strong{display:block;font:400 21px/1.15 var(--nh-title);text-transform:uppercase;letter-spacing:.02em}
html body.newlook.gh-app .walkthroughs span{display:block;color:var(--nh-silver);margin-top:8px}
html body.newlook.gh-app details{padding:16px 0;border-bottom:1px solid var(--nh-line)}
html body.newlook.gh-app summary{font-weight:700;cursor:pointer;color:var(--nh-white)}
html body.newlook.gh-app .app-foot{width:min(1120px,calc(100% - 32px));margin:0 auto 10px;color:var(--nh-silver);font-size:14px}
@media(max-width:760px){html body.newlook.gh-app .hero,html body.newlook.gh-app .walkthroughs{grid-template-columns:minmax(0,1fr);gap:22px}html body.newlook.gh-app .number{font-size:46px}}
</style>'''


def clean(text):
    """Earlier build steps restyle every static page (the old LOUD skin, the library script and a no-script menu).
    Deal Vector's page is not regenerated, so take those back off on every build."""
    def keep(m):
        tag = m[0]
        if re.search(r'rel="preconnect"', tag) or 'library-v3' in tag or 'loud-skin' in tag:
            return ''
        if 'fonts.googleapis.com/css2' in tag and 'Sedgwick' not in tag:
            return ''
        return tag
    head_end = text.index('</head>')
    head = re.sub(r'<link\b[^>]*>', keep, text[:head_end])
    head = re.sub(r'<script\b[^>]*library-v3[^>]*></script>', '', head)
    text = head + text[head_end:]
    text = re.sub(r'<noscript id="no-script-navigation">.*?</noscript>', '', text, flags=re.S)
    text = re.sub(r'(<body\b[^>]*\bclass=")([^"]*)"', lambda m: m[1] + ' '.join(c for c in m[2].split() if c != 'loud-skin') + '"', text, count=1)
    return text


def restyle(text, bar, foot_line):
    """Swap the page's own look and header for the site's, keeping its content."""
    a, b = between(text, '<style>', '</style>')
    text = text[:a] + text[b:]
    for old in ('<link href="/assets/shared/library-v3.css" rel="stylesheet"/>', '<script defer="" src="/assets/shared/library-v3.js"></script>',
                '<link href="/assets/loud/loud-skin.css" rel="stylesheet"/>',
                '<link href="https://fonts.googleapis.com" rel="preconnect"/><link crossorigin="" href="https://fonts.gstatic.com" rel="preconnect"/>'
                '<link href="https://fonts.googleapis.com/css2?family=Anton&amp;family=Space+Grotesk:wght@400;500;700&amp;display=swap" rel="stylesheet"/>'):
        text = text.replace(old, '')
    caps = '<link rel="stylesheet" href="/assets/shared/size-caps.css" id="gh-size-caps">'
    assert text.count(caps) == 1
    text = text.replace(caps, HEAD_LINKS + APP_CSS + caps, 1)
    text = re.sub(r'<body[^>]*>', '<body class="newlook gh-app" data-page="app">' + MARK, text, count=1)
    a, b = between(text, '<header>', '</header>')
    text = text[:a] + site_header + '\n<nav class="app-bar" aria-label="' + bar[0] + '">' + bar[1] + '</nav>' + text[b:]
    text = re.sub(r'<noscript id="no-script-navigation">.*?</noscript>', '', text, flags=re.S)
    text = text.replace('<main id="main">', '<main id="main" class="app">', 1)
    a, b = between(text, '<footer>', '</footer>')
    text = text[:a] + '<p class="app-foot">' + foot_line + '</p>\n' + site_footer + text[b:]
    return text.replace('</body>', '<script src="/assets/wake-v3/site.js"></script></body>', 1)


ax = read('apps/axiomara/index.html')
if MARK not in ax:
    ax = restyle(ax, ('Axiomara', '<a class="back" href="/GhostHeart_Projects.html">← Portfolio</a><a href="#app-screens">Screens</a>'
                      '<a href="https://ghostheart5.github.io/fantastic-guacamole/">App privacy and support</a>'),
                 'Axiomara · GhostHeart Studios · <a href="/GhostHeart_Privacy.html">Website privacy</a>')
    ax = ax.replace('<h1>Axiomara — daily planner.</h1>', '<h1>Axiomara.<br/><span>Daily planner.</span></h1>', 1)
    ax = ax.replace('<section class="hero">', '<section class="hero solo">', 1)
    write('apps/axiomara/index.html', ax)

dv = read('apps/deal-vector/index.html')
if MARK not in dv:
    dv = restyle(dv, ('Deal Vector', '<a class="back" href="/GhostHeart_Projects.html">← Portfolio</a><a href="#how">How it works</a>'
                      '<a href="#walkthroughs">Videos</a><a href="#questions">Questions</a><a href="privacy/">Privacy</a>'),
                 'Deal Vector · GhostHeart Studios · Product information updated December 2, 2026. Deal Vector is available on Google Play. '
                 '<a href="privacy/">Privacy policy</a>')
    write('apps/deal-vector/index.html', dv)
write('apps/deal-vector/index.html', clean(read('apps/deal-vector/index.html')))
write('apps/axiomara/index.html', clean(read('apps/axiomara/index.html')))

for rel in ('apps/axiomara/index.html', 'apps/deal-vector/index.html'):
    t = read(rel)
    assert MARK in t and t.count('<h1') == 1 and 'loud-skin' not in t and 'library-v3' not in t and 'no-script-navigation' not in t
    assert t.count('Sedgwick') == 1 and 'preconnect' not in t and '<header class="top">' in t and t.count('<footer>') == 1, rel
    assert t.index('/assets/new-look/pages.css') < t.index('id="gh-size-caps"'), rel
assert read('apps/deal-vector/index.html').count('com.ghostheart.flipmath') == 2
assert read('apps/axiomara/index.html').count('com.ghostheart5.chronospark') >= 2
print(f'Portfolio menu links updated: {renamed}. Work, Portfolio and both app pages built.')
