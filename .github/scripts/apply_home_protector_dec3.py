#!/usr/bin/env python3
"""Home page, Dom, Dec 3, 2026, 8:53 PM Central: "i want this image on my homepage myghostheart.com instead".
The creator section's Protector portrait becomes Dom's new picture, the hooded Protector with the
cracked crimson heart, flags in the rain (assets/protector/protector-crimson-heart.jpg, 941 x 1672).
Dom, Dec 3, 9:03 PM: "DO THE SAME SIZE AS THE CURRENT ONE". The picture keeps the old portrait's box on laptop
and phone; it is tall, so the box shows the band from the hood to the glowing heart.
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
html body #v-home .studio-entry img.studio-portrait.tall:not(#_) { object-position: 50% 24%; }
@media (max-width:700px) {
  html body #v-home .studio-entry img.studio-portrait.tall:not(#_) { object-position: 50% 26%; }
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
