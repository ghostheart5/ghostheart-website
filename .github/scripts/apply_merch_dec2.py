#!/usr/bin/env python3
"""New merch on the Merch view (Dom, Dec 2, 2026: "Add the new merch", then "remove still here,
take up space", then "remove you cant change the laws and human too from the website but keep on
fourthwaall").

Adds two design cards at the top of the Merch view in index.html, before the six that are there:
- Call Me, I Will Answer: Neon tee, Street tee, Neon sweatshirt, Street sweatshirt;
- Freedom Belongs to Everyone: Neon, Street and Heart beanies (red, white and blue).
The cards come from .github/new-home/merch-dec2.part and use the same look as the others
("View price", the shop opens in a new tab). Pictures are the design art only, no model photos.
It also takes the Still Here and Take Up Space cards off the Merch view, and on the home page
"Wear the heart" strip the Still Here hoodie tile becomes the Call Me neon tee, so the strip keeps
its five spaces.
Later the same day the You Can’t Change Us and Human Too cards come off the Merch view too (the
products stay in the Fourthwall shop), and the strip's You Can’t Change Us tile becomes the
Freedom neon beanie, so the strip still has five spaces.

Runs after apply_commercial_quality.py in build_site.py. To undo, remove this script's line
from build_site.py, restore index.html and rebuild.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOME = ROOT / 'index.html'
MARK = '<!-- MERCH DEC 2 (Dom, Dec 2, 2026) -->'
OPEN = '<div class="view" id="v-merch" hidden>'
CARDS = '<div class="m-cards">\n'
OLD_TILE = '<li><a href="https://ghostheart-studios-shop.fourthwall.com/products/still-here-hoodie" target="_blank" rel="noopener"><img src="/assets/wake-v3/img/merch-still-here.jpg" alt="Still Here artwork" width="640" height="640" loading="lazy" decoding="async"><span>Still Here hoodie</span></a></li>'
NEW_TILE = '<li><a href="https://ghostheart-studios-shop.fourthwall.com/products/call-me-i-will-answer-neon-tee" target="_blank" rel="noopener"><img src="/assets/protector/merch-call-me.jpg" alt="Call Me, I Will Answer artwork" width="640" height="640" loading="lazy" decoding="async"><span>Call Me tee</span></a></li>'
GONE = ('Still Here', 'Take Up Space')
LATER_GONE = ('You Can’t Change Us', 'Human Too')
YCU_TILE = '<li><a href="https://ghostheart-studios-shop.fourthwall.com/products/you-cant-change-us-heavyweight-tee" target="_blank" rel="noopener"><img src="/assets/protector/merch-you-cant-change-us.jpg" alt="You Can’t Change Us tee back design" width="640" height="640" loading="lazy" decoding="async"><span>You Can’t Change Us tee</span></a></li>'
FREEDOM_TILE = '<li><a href="https://ghostheart-studios-shop.fourthwall.com/products/freedom-belongs-to-everyone-beanie-neon-2" target="_blank" rel="noopener"><img src="/assets/protector/merch-freedom.jpg" alt="Freedom Belongs to Everyone artwork" width="640" height="640" loading="lazy" decoding="async"><span>Freedom beanie</span></a></li>'


def drop_cards(view, names):
    for name in names:
        if f'<h2>{name}</h2>' not in view:
            continue
        a = view.index(f'<h2>{name}</h2>')
        a = view.rindex('<article class="m-card">', 0, a)
        b = view.index('</article>', a) + len('</article>')
        if view[b:b + 1] == '\n':
            b += 1
        view = view[:a] + view[b:]
    return view


html = HOME.read_text(encoding='utf-8')
if MARK not in html:
    start = html.index(OPEN)
    end = html.index('</main>', start)
    view = html[start:end]
    assert view.count(CARDS) == 1 and view.count('<article class="m-card">') == 6, 'Merch view changed upstream'
    new = (ROOT / '.github/new-home/merch-dec2.part').read_text(encoding='utf-8')
    view = view.replace(CARDS, CARDS + MARK + '\n' + new)
    view = drop_cards(view, GONE)
    html = html[:start] + view + html[end:]
    assert html.count(OLD_TILE) == 1, 'home strip changed upstream'
    html = html.replace(OLD_TILE, NEW_TILE)
    HOME.write_text(html, encoding='utf-8')
    print('Merch view: Call Me and Freedom added, Still Here and Take Up Space off (six designs).')

html = HOME.read_text(encoding='utf-8')
start = html.index(OPEN)
end = html.index('</main>', start)
view = drop_cards(html[start:end], LATER_GONE)
html = html[:start] + view + html[end:]
if YCU_TILE in html:
    html = html.replace(YCU_TILE, FREEDOM_TILE)
if html != HOME.read_text(encoding='utf-8'):
    HOME.write_text(html, encoding='utf-8')
    print('Merch view: You Can’t Change Us and Human Too off (four designs); strip tile now the Freedom beanie.')

t = HOME.read_text(encoding='utf-8')
assert t.count(MARK) == 1
view = t[t.index(OPEN):t.index('</main>', t.index(OPEN))]
assert view.count('<article class="m-card">') == 4 and view.count('fourthwall.com/products/') == 15
for slug in ('you-cant-change-us', 'human-too-black-mug', 'human-too-gothic-pride-mug'):
    assert slug not in t, f'{slug} must be off the home page'
assert t.count(FREEDOM_TILE) == 1
assert 'still-here' not in t and 'take-up-space' not in t, 'Still Here and Take Up Space must be off the home page'
assert t.count(NEW_TILE) == 1
assert view.count('<div') == view.count('</div>'), 'Merch view tags do not balance'
for picture in ('assets/protector/merch-call-me.jpg', 'assets/protector/merch-freedom.jpg'):
    assert (ROOT / picture).is_file(), f'missing picture: {picture}'
