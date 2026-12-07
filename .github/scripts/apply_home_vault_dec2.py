#!/usr/bin/env python3
"""Home, Vault and Merch fixes (Dom, Dec 2, 2026, 3:48 PM Central):
"THE VAULT THE SONGS ARENT IN ORDER ... THIERS NO QUOTES. REMOVE THE HUGE IMAGE SCARS WAKE THE HEART FROM THE
HOME PAGE. IM THE CREATOR OF GHOSTHEART ON HOMEPAGE EXPLAINS NOTHING. ... MERCH TAB HAS THE EXACT SAME STUFF AS
HOME PAGE, THAT SEEMS DUMB."

Runs after apply_week5_home.py in build_site.py.
- Out as videos (the Vault), Music and Films: the music videos in the order they came out, first to last.
  Freedom Belongs to Everyone still waits for its premiere (Sun Dec 6, 10 AM Central).
- The Vault gets the 17 GhostHeart lines (the same lines as the home page's "Today's line" and the Quote Vault).
- Home: the big GhostHeart's Scars Wakes the Heart banner is gone.
- Home: under "I'm the creator. GhostHeart stands guard." a short line says who GhostHeart is, in Dom's own
  About words (the GhostHeart tab), with a link to that tab.
- Home: the "Wear the heart" strip is gone, because the Merch tab shows the same designs. The top "Shop merch"
  button still opens the Merch tab.

To undo, remove this script's line from build_site.py and rebuild.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARK = '<!-- HOME AND VAULT FIXES (Dom, Dec 2, 2026) -->'
FREEDOM_FROM = '2026-12-06T16:00:00Z'
# (title, YouTube link, line, shows from) in the order they came out.
VIDEOS = [
    ('The Parts You Hide', 'https://www.youtube.com/watch?v=XfF_B-_ZNxM', 'A Country and Americana song, released for Trans Awareness Week.', ''),
    ('The Man Beneath the Moon', 'https://www.youtube.com/watch?v=l_ftyUginiA', 'Back as a new music video.', ''),
    ('When It Isn’t Your Kitchen', 'https://www.youtube.com/watch?v=z00btt9OHWg', 'It follows a mother whose husband is admired all over town.', ''),
    ('Too Small', 'https://www.youtube.com/watch?v=-ZtyZCxKBM8', 'Told through the eyes of a little boy in a house that does not feel safe.', ''),
    ('Why Didn’t You Call', 'https://www.youtube.com/watch?v=drIAlxNMWTo',
     'Released for Grief Awareness Week. For the friend who was hurting, and for everyone still carrying the question.', ''),
    ('Freedom Belongs to Everyone', 'https://www.youtube.com/watch?v=9OXkrmGihLk',
     'For Human Rights Day week: the rights you claim don’t disappear when someone else claims them too.', FREEDOM_FROM),
]
FILM_IDS = ['film-the-parts-you-hide', 'film-the-man-beneath-the-moon', 'film-kitchen', 'film-too-small',
            'film-why-didnt-you-call', 'film-freedom-belongs-to-everyone']


def read(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def write(rel, text):
    (ROOT / rel).write_text(text, encoding='utf-8')


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


QUOTES = json.loads(re.search(r'const quotes = (\[.*?\]);', read('assets/journal/daily-quote.js'), re.S).group(1))
assert len(QUOTES) == 17

t = read('index.html')
if MARK not in t:
    # --- Vault: videos in release order ---
    a = t.index('<ol class="nv-list" id="nv-vidlist">')
    b = t.index('</ol>', a)
    items = ''.join(
        '\n      <li' + (f' data-from="{f}" hidden' if f else '') + f'><a class="nv-vid" href="{u}" target="_blank" rel="noopener">'
        f'<span class="no">{n}</span><span><span class="ti">{ti}</span><span class="why">{why}</span></span><span class="go">Watch ↗</span></a></li>'
        for n, (ti, u, why, f) in enumerate(VIDEOS, 1))
    t = t[:a] + '<ol class="nv-list" id="nv-vidlist">' + items + '\n    ' + t[b:]
    # --- Vault: the 17 lines ---
    end = t.index('</section>', t.index('<section class="nv-vids" id="nv-vids"')) + len('</section>')
    lines = ''.join(f'\n      <li><blockquote>{esc(q)}</blockquote></li>' for q in QUOTES)
    t = t[:end] + '''
  <section class="nv-vids nv-lines" id="nv-lines" aria-labelledby="nv-lines-title">
    <h2 class="vh2" id="nv-lines-title">Lines from the heart</h2>
    <p class="nv-say">Seventeen GhostHeart lines. One of them is the home page’s line of the day.</p>
    <ol class="nv-qlist">''' + lines + '''
    </ol>
  </section>
<style>
html body #v-vault .nv-qlist{list-style:none;margin:14px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,280px),1fr));gap:10px}
html body #v-vault .nv-qlist li{margin:0;padding:14px 16px;background:var(--nh-panel,#16171a);border:1px solid var(--nh-line,#2a2c31);border-left:3px solid var(--nh-red,#c8102e)}
html body #v-vault .nv-qlist blockquote{margin:0;font:400 17px/1.45 var(--nh-body,system-ui,sans-serif);color:var(--nh-white,#f3f3f1)}
</style>''' + t[end:]

    # --- Home: the big banner goes ---
    a = t.index('<section class="nh-wake"')
    b = t.index('</section>', a) + len('</section>')
    t = t[:a] + t[b:].lstrip('\n')

    # --- Home: who GhostHeart is ---
    old = '<p class="creator"><span class="chrome">I’m the creator.</span> <span class="tag">GhostHeart stands guard.</span></p>'
    assert t.count(old) == 1, 'creator line changed upstream'
    t = t.replace(old, old + '\n        <p class="who">GhostHeart is the dark, faceless protector I created. I’m the person behind '
                  'the vision, the heart he protects. GhostHeart Studios is where that vision becomes songs, music videos, '
                  'apparel, apps and websites. <a href="#story">Meet GhostHeart</a></p>')
    t = t.replace('</head>', '<style>html body #v-home .studio .who{max-width:52ch;margin:14px 0 0;font:400 17px/1.5 '
                  'var(--nh-body,system-ui,sans-serif);color:#d6d6d4}html body #v-home .studio .who a{color:var(--nh-white,#fff);'
                  'text-decoration:underline;text-underline-offset:3px}</style>\n</head>', 1)

    # --- Home: the merch strip goes (the Merch tab has the same designs) ---
    a = t.index('<section class="nh-wear"')
    b = t.index('</section>', a) + len('</section>')
    t = t[:a] + t[b:].lstrip('\n')

    t = t.replace('<ol class="nv-list" id="nv-vidlist">', MARK + '<ol class="nv-list" id="nv-vidlist">', 1)
    write('index.html', t)

t = read('index.html')
assert t.count(MARK) == 1
home = t[t.index('id="v-home"'):t.index('<div class="view" id="v-vault"')]
assert 'scars-banner' not in home and '<section class="nh-wake"' not in t and '<section class="nh-wear"' not in t
assert home.count('class="who"') == 1 and 'href="#merch"' in t
vault = t[t.index('<div class="view" id="v-vault" hidden>'):t.index('<!-- ================= STORY')]
assert re.findall(r'<span class="ti">(.*?)</span>', vault) == [v[0] for v in VIDEOS]
assert vault.count('<blockquote>') == 17 and vault.count('<div') == vault.count('</div>')

# --- Music: release order ---
m = read('music/index.html')
a = m.index('<ul class="songlist">', m.index('<section id="music-videos">'))
b = m.index('</ul>', a)
m = m[:a] + '<ul class="songlist">' + ''.join(
    '<li' + (f' data-from="{f}" hidden' if f else '') + f'><b>{ti}</b><p class="why-song">{why}</p>'
    f'<a class="btn ghost" href="{u}" rel="noopener" target="_blank">Watch on YouTube ↗</a></li>'
    for ti, u, why, f in VIDEOS) + m[b:]
write('music/index.html', m)
mv = m[m.index('<section id="music-videos">'):m.index('</section>', m.index('<section id="music-videos">'))]
assert re.findall(r'<li[^>]*><b>(.*?)</b>', mv) == [v[0] for v in VIDEOS]

# --- Films: release order, The Heart Wakes premiere card stays last ---
f = read('GhostHeart_Videos.html')
cards = {}
for i in FILM_IDS:
    a = f.index(f'<article class="film panel" id="{i}"')
    b = f.index('</article>', a) + len('</article>')
    cards[i] = f[a:b]
first = min(f.index(c) for c in cards.values())
for c in cards.values():
    f = f.replace(c, '', 1)
f = f[:first] + ''.join(cards[i] for i in FILM_IDS) + f[first:]
write('GhostHeart_Videos.html', f)
order = re.findall(r'<article class="film panel" id="([^"]+)"', f)
assert order == FILM_IDS + ['film-the-heart-wakes'], order

print('Vault, Music and Films in release order; 17 lines in the Vault; home banner and merch strip off; who GhostHeart is on home.')
