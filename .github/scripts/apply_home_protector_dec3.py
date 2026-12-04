#!/usr/bin/env python3
"""Home page, Dom, Dec 3, 2026, 8:53 PM Central: "i want this image on my homepage myghostheart.com instead".
The creator section's Protector portrait becomes Dom's new picture, the hooded Protector with the
cracked crimson heart, flags in the rain (assets/protector/protector-crimson-heart.jpg, 941 x 1672).
It is a tall picture, so the slot shows the whole of it instead of a square crop, 340px tall on a laptop
(the size guard in test_size_caps.cjs caps pictures at 345px; Dom, Nov 21, 2026).
Runs after apply_home_new_dec2.py, which puts the portrait in.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / 'index.html'
MARK = '<!-- NEW PROTECTOR PICTURE (Dom, Dec 3, 2026) -->'
NEW = '/assets/protector/protector-crimson-heart.jpg'
assert (ROOT / NEW.lstrip('/')).is_file()

OLD_TAG = ('<img class="studio-portrait" src="/assets/versions/official-ghostheart.webp" width="1254" height="1254" '
           'alt="The faceless GhostHeart Protector with a cracked crimson heart glowing through his chest." '
           'decoding="async" fetchpriority="high">')
NEW_TAG = (f'<img class="studio-portrait tall" src="{NEW}" width="941" height="1672" '
           'alt="The hooded GhostHeart Protector in the rain, a cracked crimson heart glowing through his chest, '
           'one hand on a flagpole with the American flag behind him and a Pride flag in the distance." '
           'decoding="async" fetchpriority="high">')
CSS = MARK + '''
<style>
@media (min-width:701px) {
  html body #v-home .studio-entry .studio-grid:has(img.tall) { grid-template-rows: 1fr auto auto 1fr; }
  html body #v-home .studio-entry .studio-grid:has(img.tall) > .stack:first-child { grid-row: 2; }
  html body #v-home .studio-entry .studio-grid:has(img.tall) > .every { grid-row: 3; }
  html body #v-home .studio-entry .studio-grid img.studio-portrait.tall:not(#_) { grid-row: 1 / 5; }
}
html body #v-home .studio-entry img.studio-portrait.tall:not(#_) {
  max-height: 340px; height: 340px; object-fit: contain; object-position: 50% 50%;
  mask-image: linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent),
              linear-gradient(0deg,transparent,#000 9%,#000 97%,transparent);
  mask-composite: intersect;
}
@media (max-width:700px) {
  html body #v-home .studio-entry img.studio-portrait.tall:not(#_) {
    grid-row: 1 / 4; width: 100%; height: 250px; max-height: 250px; object-fit: contain;
    mask-image: linear-gradient(0deg,transparent,#000 12%,#000 97%,transparent);
  }
}
</style>
'''

t = P.read_text(encoding='utf-8')
if MARK not in t:
    assert t.count(OLD_TAG) == 1, 'home portrait'
    t = t.replace(OLD_TAG, NEW_TAG, 1)
    sec = t.index('<section class="studio lit studio-entry" id="wall">')
    t = t[:sec] + CSS + t[sec:]
    P.write_text(t, encoding='utf-8')

t = P.read_text(encoding='utf-8')
h = t[t.index('id="v-home"'):t.index('id="v-vault"')]
assert h.count(MARK) == 1 and h.count(NEW_TAG) == 1 and 'official-ghostheart.webp' not in h
print('Home: new Protector picture in the creator section.')
