#!/usr/bin/env python3
"""Work with GhostHeart, Portfolio and the two app pages (Dom, Dec 2, 2026).

Dom said yes to this plan on Dec 2, 2026:
  Work with GhostHeart: only what people can hire GhostHeart for (websites and document help), with one form.
    The "See what we build" block comes off, so it doesn't overlap the portfolio.
  Portfolio: replaces Projects in the menu, and becomes a gallery of what GhostHeart has made:
    the apps, the music videos and the books coming next (Websites and design taken off on Dom's word).
  Axiomara and Deal Vector: redesigned in the site's dark look, with the site's menu.

The address of the portfolio stays /GhostHeart_Projects.html, so old links keep working.
Runs last among the page scripts (after apply_app_discovery.py), on the freshly generated pages.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARK = '<!-- PORTFOLIO AND WORK (Dom, Dec 2, 2026) -->'
FREEDOM_FROM = '2026-12-06T16:00:00Z'
RULE = ('<svg class="nw-rule" viewBox="0 0 1200 30" preserveAspectRatio="none" aria-hidden="true"><path d="M0 15 H470 '
        'L486 15 L498 4 L512 27 L526 1 L540 22 L552 15 H640 L652 9 L664 21 L676 15 H1200"/></svg>')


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

# ---------------------------------------------------------------- 2. Work with GhostHeart: hiring only
work = read('here-to-help/index.html')
if MARK not in work:
    form_a, form_b = between(work, '<form aria-label="Tell me what you need"', '</form>')
    help_form = work[form_a:form_b]
    st_a, st_b = between(work, '<div class="nw-wrap" aria-label="Existing order status">', '</div></div>')
    status = work[st_a:st_b]
    song_a, song_b = between(work, '<section class="nw-song nw-wrap" hidden="">', '</section>')
    song = work[song_a:song_b]
    pk_a, pk_b = between(work, '<section class="nw-wrap" aria-labelledby="gh-web-packages">', '</section>')
    packages = work[pk_a:pk_b]
    tb_a, tb_b = between(work, '<div class="tablewrap"><table>', '</table></div>')
    table = work[tb_a:tb_b]
    sm_a, sm_b = between(work, '<ul>\n      <li><a href="/assets/work-samples/resume.pdf"', '</ul>')
    samples = work[sm_a:sm_b]
    assert 'nw-job' in work and 'help-form' in help_form and 'data-order-status' in status and 'story-form' in song

    main = MARK + '''
  <section class="nw-ask nw-wrap" aria-labelledby="nw-title">
    <h1 id="nw-title"><span>Work with</span> <span class="nw-spray">GhostHeart.</span></h1>
    <div>
      <p class="nw-say">Hire GhostHeart Studios for a website, or for help with documents and writing. Tell us what you need. You get a quote by email before any work begins, and asking costs nothing.</p>
      <a class="nw-btn" href="#help-form">Ask for a quote</a>
    </div>
  </section>

  <section class="nw-wrap gh-hire" aria-label="What you can hire GhostHeart for">
    <ul class="nw-can">
      <li><b>Websites</b>New sites, redesigns and ongoing care for small businesses, creators and organizations. <a href="#gh-web-packages">See website options</a></li>
      <li><b>Documents and writing</b>Resumes, flyers, presentations, trackers, typing, editing and the right words. <a href="#docs">See prices</a></li>
    </ul>
  </section>

  ''' + packages + '''

  ''' + RULE + '''

  <section class="nw-shown nw-wrap" id="docs" aria-labelledby="gh-docs-title">
    <h2 id="gh-docs-title">Documents and writing.</h2>
    <p class="nw-say">Set prices for everyday work. Pick it in the form below and you get the total by email first. You only pay once you agree to it.</p>
    ''' + table + '''
    <details class="gh-samples"><summary>See examples</summary><p class="nw-say">These samples are made up, to show the kind of work.</p>
    ''' + samples + '''</details>
  </section>

  ''' + RULE + '''

  <section class="nw-tell nw-wrap" id="ask">
    <div class="nw-card">
      <h2>Tell us what you need</h2>
<p class="note">For a website, include your current site (if any), the pages you need and your goal. For documents, say what it is and when you need it. No passwords or private customer data.</p>
''' + help_form + '''
    </div>
    <div class="nw-card nw-side">
      <p>Rather email?</p>
      <p class="nw-mail"><a href="mailto:signal@myghostheart.com">signal@myghostheart.com</a></p>
      <p class="note">Every job is quoted first. Nothing is charged until you agree to the total.</p>
    </div>
  </section>

  <p class="nw-wrap gh-port-line">Want to see what GhostHeart has made? <a href="/GhostHeart_Projects.html">Visit the portfolio</a>.</p>
  ''' + status + '''
  ''' + song + '''
<style>
html body.newlook .gh-hire{padding-top:22px}
html body.newlook .gh-hire .nw-can{grid-template-columns:repeat(2,minmax(0,1fr))}
html body.newlook .gh-hire .nw-can a,html body.newlook .gh-port-line a{color:var(--nh-white)}
html body.newlook #docs table{width:100%;border-collapse:collapse;margin:14px 0 0;background:var(--nh-panel);border:1px solid var(--nh-line)}
html body.newlook #docs th,html body.newlook #docs td{text-align:left;padding:10px 14px;border-bottom:1px solid var(--nh-line);color:#d6d6d4}
html body.newlook #docs th{font:400 17px/1.1 var(--nh-title);letter-spacing:.04em;text-transform:uppercase;color:var(--nh-white)}
html body.newlook #docs td.p{white-space:nowrap;color:var(--nh-white);font-weight:600}
html body.newlook #docs details{margin-top:16px}
html body.newlook #docs summary{cursor:pointer;color:var(--nh-white);font-weight:600}
html body.newlook .gh-port-line{margin:26px auto 0;color:var(--nh-silver)}
@media(max-width:640px){html body.newlook .gh-hire .nw-can{grid-template-columns:minmax(0,1fr)}}
</style>
'''
    a = work.index('<div class="view" data-view="work">') + len('<div class="view" data-view="work">')
    b = work.index('</div>\n</main>')
    work = work[:a] + '\n' + main + work[b:]
    desc = ('Hire GhostHeart Studios for website design or help with documents and writing. '
            'Tell us what you need and get a quote by email first.')
    work = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*"', lambda m: m[1] + desc + '"', work)
    write('here-to-help/index.html', work)
w = read('here-to-help/index.html')
assert 'nw-job' not in w and 'See what we build' not in w and w.count('<form') == 2 and 'id="docs"' in w
assert 'Optional document and office service prices' not in w and w.count('$20/hr') == 1

# ---------------------------------------------------------------- 3. Portfolio page
VIDEOS = [  # in the order they came out, as on the home page's Vault (apply_home_vault_dec2.py)
    ('The Parts You Hide', 'https://www.youtube.com/watch?v=XfF_B-_ZNxM', 'A Country and Americana song, released for Trans Awareness Week.', ''),
    ('The Man Beneath the Moon', 'https://www.youtube.com/watch?v=l_ftyUginiA', 'Back as a new music video.', ''),
    ('When It Isn’t Your Kitchen', 'https://www.youtube.com/watch?v=z00btt9OHWg', 'It follows a mother whose husband is admired all over town.', ''),
    ('Too Small', 'https://www.youtube.com/watch?v=-ZtyZCxKBM8', 'Told through the eyes of a little boy in a house that does not feel safe.', ''),
    ('Why Didn’t You Call', 'https://www.youtube.com/watch?v=drIAlxNMWTo',
     'Released for Grief Awareness Week. For the friend who was hurting, and for everyone still carrying the question.', ''),
    ('Freedom Belongs to Everyone', 'https://www.youtube.com/watch?v=8PYTYS6cwPA',
     'For Human Rights Day week: the rights you claim don’t disappear when someone else claims them too.', FREEDOM_FROM),
]
# Dom, Dec 2 2026: "merch designs by ghostheart but then show the designs not the merch". Current designs on the Merch tab;
# the Trans Heart art is cut from its tee picture so only the design shows.
DESIGNS = [
    ('The Cracked Heart', '/assets/protector/merch-cracked-heart.jpg', 'A cracked crimson heart glowing on black', 640),
    ('Trans Heart', '/assets/portfolio/trans-heart-design.jpg', 'A cracked heart in light blue, pink and white with paint drips', 280),
    ('Call Me, I Will Answer', '/assets/protector/merch-call-me.jpg', 'Call Me, I Will Answer in purple neon and street lettering', 640),
    ('Freedom Belongs to Everyone', '/assets/protector/merch-freedom.jpg', 'Freedom Belongs to Everyone in red, white and blue lettering', 640),
]
for _n, _src, _a, _w in DESIGNS:
    assert (ROOT / _src.lstrip('/')).is_file(), _src
proj = read('GhostHeart_Projects.html')
if MARK not in proj:
    ap_a, ap_b = between(proj, '<section class="np-builds nw-wrap" aria-label="The apps">', '</section>')
    apps = proj[ap_a:ap_b].replace('aria-label="The apps">', 'aria-labelledby="pf-apps-title">\n    <h2 class="pf-h" id="pf-apps-title">Apps</h2>', 1)
    assert apps.count('href="/apps/axiomara/"') == 1 and apps.count('href="/apps/deal-vector/"') == 1 and 'id="axiomara"' in apps
    vids = ''.join(
        '\n      <li' + (f' data-from="{f}" hidden' if f else '') + f'><span class="np-state">Music video</span><h3>{t}</h3>'
        f'<p>{why}</p><a class="np-go" href="{u}" target="_blank" rel="noopener">Watch on YouTube ↗</a></li>'
        for t, u, why, f in VIDEOS)
    main = MARK + '''
  <section class="np-lead nw-wrap" aria-labelledby="np-title">
    <div>
      <p class="np-kicker">GhostHeart Studios / Portfolio</p>
      <h1 id="np-title"><span>Made by</span> <span class="nw-spray">GhostHeart.</span></h1>
    </div>
    <div>
      <p class="nw-say">Apps, music videos, designs and the books coming next. Everything here was made by GhostHeart Studios.</p>
    </div>
  </section>

  ''' + RULE + '''

  ''' + apps + '''

  ''' + RULE + '''

  <section class="pf-sec nw-wrap" aria-labelledby="pf-music-title">
    <h2 class="pf-h" id="pf-music-title">Music videos</h2>
    <p class="nw-say">Songs about the things we carry, each with its own video.</p>
    <ul class="pf-list">
      <li class="now"><span class="np-state">Happening now</span><h3>Wake the Heart</h3><p>24 weeks · Nov 9 to Apr 19. A new song for each week.</p><a class="np-go" href="/wake-the-heart/">The 24 weeks</a></li>''' + vids + '''
      <li><span class="np-state">Albums</span><h3>The Vault</h3><p>Every album and every line, in one place.</p><a class="np-go" href="/#vault">Open the Vault</a></li>
    </ul>
  </section>

  ''' + RULE + '''

  <section class="pf-sec nw-wrap" aria-labelledby="pf-design-title">
    <h2 class="pf-h" id="pf-design-title">Designs by GhostHeart</h2>
    <p class="nw-say">GhostHeart Studios designed and built this website, and made every design below.</p>
    <ul class="pf-art">''' + ''.join(f'\n      <li><img src="{src}" alt="{alt}" width="{w}" height="{w}" loading="lazy" decoding="async"><b>{name}</b></li>' for name, src, alt, w in DESIGNS) + '''
    </ul>
  </section>

  ''' + RULE + '''

  <section class="pf-sec nw-wrap" aria-labelledby="pf-next-title">
    <h2 class="pf-h" id="pf-next-title">Coming next</h2>
    <ul class="pf-list">
      <li><span class="np-state">Next</span><h3>Words from the Heart, the book</h3><p>My picture quotes, and the quotes that touched my heart, gathered into one book.</p></li>
      <li><span class="np-state">Next</span><h3>Behind the Scars, the full story</h3><p>The whole story behind GhostHeart, as a book. The first part is on the site now.</p><a class="np-go" href="/GhostHeart_Story.html">Read the story</a></li>
    </ul>
  </section>

  <section class="np-measure nw-wrap" aria-labelledby="np-measure-title">
    <p class="np-kicker">Want one of your own?</p>
    <h2 id="np-measure-title"><span>Let’s build</span> <span class="nw-spray">yours.</span></h2>
    <p class="nw-say">GhostHeart Studios builds websites and helps with documents and writing.</p>
    <div class="np-row"><a class="nw-btn" href="/here-to-help/">Work with GhostHeart</a><a class="nw-btn ghost" href="/follow/">Stay Connected</a></div>
  </section>
<style>
html body.newlook .pf-h{font-size:clamp(26px,3.2vw,36px);margin:0 0 6px}
html body.newlook .np-builds>.pf-h{margin-bottom:-4px}
html body.newlook .pf-sec{padding:24px 0 0}
html body.newlook .pf-sec .nw-say{margin-top:4px}
html body.newlook .pf-list{list-style:none;margin:16px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,270px),1fr));gap:14px}
html body.newlook .pf-list li{background:var(--nh-panel);border:1px solid var(--nh-line);border-top:4px solid var(--nh-silver);padding:16px;display:grid;gap:8px;align-content:start;justify-items:start;color:#d6d6d4;font-size:15px}
html body.newlook .pf-list li[hidden]{display:none}
html body.newlook .pf-list li.now{border-top-color:var(--nh-red)}
html body.newlook .pf-list li .np-state{margin-bottom:2px}
html body.newlook .pf-list h3{font-size:22px;margin:0}
html body.newlook .pf-list p{margin:0}
html body.newlook .pf-art{list-style:none;margin:16px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,220px),1fr));gap:14px}
html body.newlook .pf-art li{margin:0;background:var(--nh-panel);border:1px solid var(--nh-line);padding:10px 10px 14px;display:grid;gap:10px}
html body.newlook .pf-art img{display:block;width:100%;height:auto;aspect-ratio:1;object-fit:cover;background:#000}
html body.newlook .pf-art b{font:400 19px/1.1 var(--nh-title);letter-spacing:.02em;text-transform:uppercase;color:var(--nh-white)}
</style>
<script>(function(){var t=Date.parse("''' + FREEDOM_FROM + '''");function f(){var on=Date.now()>=t;[].forEach.call(document.querySelectorAll("[data-from=\\"''' + FREEDOM_FROM + '''\\"]"),function(e){e.hidden=!on})}f();var w=t-Date.now();if(w>0&&w<2147483647)setTimeout(f,w+1000)})();</script>
'''
    a = proj.index('<div class="view" data-view="projects">') + len('<div class="view" data-view="projects">')
    b = proj.index('</div>\n</main>')
    proj = proj[:a] + '\n' + main + proj[b:]
    title = 'Portfolio: Apps, Music Videos &amp; Websites | GhostHeart Studios'
    desc = ('The GhostHeart Studios portfolio: the Axiomara and Deal Vector apps on Google Play, '
            'music videos, designs and the books coming next.')
    proj = re.sub(r'<title>[^<]*</title>', '<title>' + title + '</title>', proj, count=1)
    proj = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*"', lambda m: m[1] + title + '"', proj)
    proj = re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*"',
                  lambda m: m[1] + desc + '"', proj)
    write('GhostHeart_Projects.html', proj)
p = read('GhostHeart_Projects.html')
assert p.count('<h1') == 1 and p.count('href="/apps/axiomara/"') == 1 and p.count('href="/apps/deal-vector/"') == 1
assert 'com.ghostheart5.chronospark' in p and 'com.ghostheart.flipmath' in p and 'Under construction' not in p
assert p.count('class="np-state">Music video<') == 6 and p.count('<ul class="pf-art">') == 1 and 'fourthwall' not in p.split('<ul class="pf-art">')[1].split('</section>')[0] and p.count(f'data-from="{FREEDOM_FROM}" hidden') == 1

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
print(f'Portfolio and Work (Dom, Dec 2 2026): {renamed} Projects links now say Portfolio; Work with GhostHeart is hiring only; '
      'the portfolio shows apps, music videos, designs (art only) and books next; both app pages wear the site look and menu.')
