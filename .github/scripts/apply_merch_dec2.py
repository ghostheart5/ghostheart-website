#!/usr/bin/env python3
"""New merch on the Merch view (Dom, Dec 2, 2026: "Add the new merch").

Adds two design cards at the top of the Merch view in index.html, before the six that are there:
- Call Me, I Will Answer: Neon tee, Street tee, Neon sweatshirt, Street sweatshirt;
- Freedom Belongs to Everyone: Neon, Street and Heart beanies (red, white and blue).
The cards come from .github/new-home/merch-dec2.part and use the same look as the others
("View price", the shop opens in a new tab). Pictures are the design art only, no model photos.

Runs after apply_commercial_quality.py in build_site.py. To undo, remove this script's line
from build_site.py, restore index.html and rebuild.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOME = ROOT / 'index.html'
MARK = '<!-- MERCH DEC 2 (Dom, Dec 2, 2026) -->'
OPEN = '<div class="view" id="v-merch" hidden>'
CARDS = '<div class="m-cards">\n'

html = HOME.read_text(encoding='utf-8')
if MARK not in html:
    start = html.index(OPEN)
    end = html.index('</main>', start)
    view = html[start:end]
    assert view.count(CARDS) == 1 and view.count('<article class="m-card">') == 6, 'Merch view changed upstream'
    new = (ROOT / '.github/new-home/merch-dec2.part').read_text(encoding='utf-8')
    view = view.replace(CARDS, CARDS + MARK + '\n' + new)
    html = html[:start] + view + html[end:]
    HOME.write_text(html, encoding='utf-8')
    print('Merch view: Call Me, I Will Answer and Freedom Belongs to Everyone added (eight designs).')

t = HOME.read_text(encoding='utf-8')
assert t.count(MARK) == 1
view = t[t.index(OPEN):t.index('</main>', t.index(OPEN))]
assert view.count('<article class="m-card">') == 8 and view.count('fourthwall.com/products/') == 26
assert view.count('<div') == view.count('</div>'), 'Merch view tags do not balance'
for picture in ('assets/protector/merch-call-me.jpg', 'assets/protector/merch-freedom.jpg'):
    assert (ROOT / picture).is_file(), f'missing picture: {picture}'
