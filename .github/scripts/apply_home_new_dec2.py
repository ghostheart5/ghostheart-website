#!/usr/bin/env python3
"""Home page, Dom, Dec 2, 2026, 5:20 PM Central:
"todays line needs to go to the top of the page. why didnt you call should have its own cover art. add a section for new:
so new merch would be the call merch and new app would be deal vector. all on the home page."

1. Today's line moves to the top of the home view, right under the three Explore buttons.
2. Why Didn't You Call gets its own cover: a square cut of its YouTube thumbnail (assets/protector/wdyc-cover.jpg).
3. A "New" section after the featured week: new merch (Call Me, I Will Answer, on the Merch tab) and new app (Deal Vector).
Runs after every other home script, so it sees the final page.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / 'index.html'
MARK = '<!-- NEW ON GHOSTHEART (Dom, Dec 2, 2026) -->'
COVER = '/assets/protector/wdyc-cover.jpg'
assert (ROOT / COVER.lstrip('/')).exists()
assert (ROOT / 'assets/protector/merch-call-me.jpg').exists() and (ROOT / 'assets/portfolio/deal-vector-icon.png').exists()

t = P.read_text(encoding='utf-8')
home_at = t.index('id="v-home"')
home_end = t.index('id="v-vault"')

if MARK not in t:
    # 1. Today's line to the top of the home view.
    q = re.search(r'\n<section class="quote2 lit">.*?</section>\n', t[home_at:home_end], re.S)
    assert q, 'quote section'
    qs, qe = home_at + q.start(), home_at + q.end()
    quote = q.group(0)
    t = t[:qs] + '\n' + t[qe:]
    nav_end = t.index('</nav>', t.index('class="gh-commercial-links"', home_at)) + len('</nav>')
    t = t[:nav_end] + '\n<!-- TODAY\'S LINE AT THE TOP (Dom, Dec 2, 2026) -->' + quote + t[nav_end:]

    # 2. Why Didn't You Call cover.
    w4 = t.index('<section class="wall2 feat2 w04')
    w4_end = t.index('</section>', w4)
    old = re.search(r'<img class="cover2" src="/assets/wake-v3/img/heart-wakes\.jpg"[^>]*>', t[w4:w4_end])
    assert old, 'week 4 cover'
    new_img = (f'<img class="cover2" src="{COVER}" alt="Why Didn’t You Call cover: a woman in a dark hoodie in purple rain, '
               'the song title in white and purple script" width="640" height="640" loading="lazy" decoding="async">')
    t = t[:w4 + old.start()] + new_img + t[w4 + old.end():]

    # 3. The New section, after the last featured week.
    last_week = max(t.index(f'<section class="wall2 feat2 w0{n}') for n in (2, 3, 4, 5))
    after = t.index('</section>', last_week) + len('</section>')
    s = t.find('</script>', after)
    nxt = t.find('<', after + 1)
    if s != -1 and t[after:nxt].strip() == '' and t.startswith('<script', nxt):
        after = s + len('</script>')
    new = MARK + '''
<style>
html body #v-home section.gh-new{padding-block:22px 26px;border-top:1px solid var(--nh-line,#2a2a2e)}
html body #v-home .gh-new .wrap{max-width:1100px}
html body #v-home .gh-new h2{font:400 clamp(26px,3vw,34px)/1 var(--nh-title);letter-spacing:.03em;text-transform:uppercase;color:var(--nh-white,#fff);margin:0 0 14px}
html body #v-home .gh-new h2 b{color:var(--nh-red,#d71920);font-weight:400}
html body #v-home .gh-new ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}
html body #v-home .gh-new li a{display:flex;gap:14px;align-items:center;padding:12px;border:1px solid var(--nh-line,#2a2a2e);background:var(--nh-panel,#141417);color:inherit;text-decoration:none;height:100%}
html body #v-home .gh-new li a:hover,html body #v-home .gh-new li a:focus-visible{border-color:var(--nh-red,#d71920)}
html body #v-home .gh-new img{flex:0 0 96px;width:96px;height:96px;object-fit:cover;display:block}
html body #v-home .gh-new .k{display:block;font:400 13px/1.2 var(--nh-title);letter-spacing:.1em;text-transform:uppercase;color:var(--nh-red,#d71920)}
html body #v-home .gh-new .t{display:block;font:400 22px/1.15 var(--nh-title);text-transform:uppercase;color:var(--nh-white,#fff);margin:4px 0}
html body #v-home .gh-new .d{display:block;font:400 15px/1.45 var(--nh-body);color:var(--nh-silver,#c0c5cc)}
</style>
<section class="gh-new lit" aria-labelledby="gh-new-h"><div class="wrap">
  <h2 id="gh-new-h"><b>New</b> from GhostHeart</h2>
  <ul>
    <li><a href="#merch"><img src="/assets/protector/merch-call-me.jpg" alt="Call Me, I Will Answer in purple neon and street lettering" width="640" height="640" loading="lazy" decoding="async"><span><span class="k">New merch</span><span class="t">Call Me, I Will Answer</span><span class="d">The Neon and Street designs, on the Merch tab.</span></span></a></li>
    <li><a href="/apps/deal-vector/"><img src="/assets/portfolio/deal-vector-icon.png" alt="Deal Vector app icon" width="192" height="192" loading="lazy" decoding="async"><span><span class="k">New app</span><span class="t">Deal Vector</span><span class="d">Know your profit before a resale deal. On Google Play.</span></span></a></li>
  </ul>
</div></section>
'''
    t = t[:after] + '\n' + new + t[after:]
    # The commercial entrance and creator portrait use the same links, first-person
    # introduction and campaign schedule that the previous steps generated.
    nav_start = t.index('<nav class="gh-commercial-links"', home_at)
    nav_end = t.index('</nav>', nav_start) + len('</nav>')
    nav = t[nav_start:nav_end]
    assert nav.count('<a ') == 3 and 'href="/here-to-help/"' in nav
    nav = re.sub(r' style="[^"]*"', '', nav)
    nav = nav.replace('>Get a website</a>', '>Hire GhostHeart</a>')
    t = t[:nav_start] + nav + t[nav_end:]

    studio_start = t.index('<section class="studio lit" id="wall">', home_at)
    studio_end = t.index('</section>', studio_start)
    studio = t[studio_start:studio_end]
    portrait = '/assets/versions/official-ghostheart.webp'
    assert (ROOT / portrait.lstrip('/')).is_file()
    studio = studio.replace('class="studio lit"', 'class="studio lit studio-entry"', 1)
    art_slot = '<div class="heartfx rv"'
    assert studio.count(art_slot) == 1
    studio = studio.replace(art_slot, f'<img class="studio-portrait" src="{portrait}" width="1254" height="1254" '
                                      'alt="The faceless GhostHeart Protector with a cracked crimson heart glowing through his chest." '
                                      'decoding="async" fetchpriority="high">\n      ' + art_slot)
    t = t[:studio_start] + studio + t[studio_end:]
    P.write_text(t, encoding='utf-8')

t = P.read_text(encoding='utf-8')
h = t[t.index('id="v-home"'):t.index('id="v-vault"')]
assert h.count(MARK) == 1 and h.count('id="q-text"') == 1
assert h.index('id="q-text"') < h.index('class="studio') and h.index('class="gh-commercial-links"') < h.index('id="q-text"')
w4 = t[t.index('<section class="wall2 feat2 w04'):]
assert COVER in w4[:w4.index('</section>')] and 'heart-wakes.jpg' not in w4[:w4.index('</section>')]
assert h.index(MARK) > h.index('feat2 w05') and h.index(MARK) < h.index('id="thread"')
print('Home: today\'s line at the top, Why Didn\'t You Call cover, New section (merch and app).')
