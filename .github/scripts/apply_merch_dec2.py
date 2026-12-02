#!/usr/bin/env python3
"""New merch on the Merch view (Dom, Dec 2, 2026: "Add the new merch", then "remove still here,
take up space").

Adds two design cards at the top of the Merch view in index.html, before the six that are there:
- Call Me, I Will Answer: Neon tee, Street tee, Neon sweatshirt, Street sweatshirt;
- Freedom Belongs to Everyone: Neon, Street and Heart beanies (red, white and blue).
The cards come from .github/new-home/merch-dec2.part and use the same look as the others
("View price", the shop opens in a new tab). Pictures are the design art only, no model photos.
It also takes the Still Here and Take Up Space cards off the Merch view, and on the home page
"Wear the heart" strip the Still Here hoodie tile becomes the Call Me neon tee, so the strip keeps
its five spaces.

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

html = HOME.read_text(encoding='utf-8')
if MARK not in html:
    start = html.index(OPEN)
    end = html.index('</main>', start)
    view = html[start:end]
    assert view.count(CARDS) == 1 and view.count('<article class="m-card">') == 6, 'Merch view changed upstream'
    new = (ROOT / '.github/new-home/merch-dec2.part').read_text(encoding='utf-8')
    view = view.replace(CARDS, CARDS + MARK + '\n' + new)
    for name in GONE:
        a = view.index(f'<h2>{name}</h2>')
        a = view.rindex('<article class="m-card">', 0, a)
        b = view.index('</article>', a) + len('</article>')
        if view[b:b + 1] == '\n':
            b += 1
        view = view[:a] + view[b:]
    html = html[:start] + view + html[end:]
    assert html.count(OLD_TILE) == 1, 'home strip changed upstream'
    html = html.replace(OLD_TILE, NEW_TILE)
    HOME.write_text(html, encoding='utf-8')
    print('Merch view: Call Me and Freedom added, Still Here and Take Up Space off (six designs).')

t = HOME.read_text(encoding='utf-8')
assert t.count(MARK) == 1
view = t[t.index(OPEN):t.index('</main>', t.index(OPEN))]
assert view.count('<article class="m-card">') == 6 and view.count('fourthwall.com/products/') == 18
assert 'still-here' not in t and 'take-up-space' not in t, 'Still Here and Take Up Space must be off the home page'
assert t.count(NEW_TILE) == 1
assert view.count('<div') == view.count('</div>'), 'Merch view tags do not balance'
for picture in ('assets/protector/merch-call-me.jpg', 'assets/protector/merch-freedom.jpg'):
    assert (ROOT / picture).is_file(), f'missing picture: {picture}'
