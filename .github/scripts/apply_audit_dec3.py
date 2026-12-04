#!/usr/bin/env python3
"""Fixes from the whole-site audit of Dec 3, 2026 (findings GH-02 and GH-03).

GH-03: Home linked to a Cracked Heart cuffed beanie the shop no longer has. The link is taken off.

GH-02: the Heart Dial on the Vault page offered "Watch", "Listen" and "Read", but every pick is a line,
so those three choices always came back empty. The page's script now takes away any time choice
that has no picks. When picks of that kind are added later, the choice comes back by itself.

Safe to run again: it does nothing when the change is already there.
"""
import re
from pathlib import Path

BEANIE = re.compile(r'<li><a href="https://ghostheart-studios-shop\.fourthwall\.com/products/ghostheart-cracked-heart-cuffed-beanie"[^<]*(?:<(?!/li>)[^<]*)*</li>')

ROOT = Path(__file__).resolve().parents[2]
JS = ROOT / 'assets/wake-v3/site.js'
MARK = '/* audit GH-02 */'
HAS = 'function(h){return !h||FY.picks.some(function(p){return p.how===h})}'
EDITS = (
    # the Heart Dial's time chips
    ('hw=document.querySelector(".dial-how");',
     'hw=document.querySelector(".dial-how");' + MARK +
     'hw.querySelectorAll(".chip").forEach(function(c){if(!(' + HAS + ')(c.dataset.h))c.remove()});'),
    # the older "for you" form, where a page still has one
    ('var f=document.querySelector(".fy-form");if(!f)return;',
     'var f=document.querySelector(".fy-form");if(!f)return;'
     '[].forEach.call(f.querySelectorAll(".fy-how option"),function(o){if(!(' + HAS + ')(o.value))o.remove()});'),
)


def main():
    js = JS.read_text(encoding='utf-8')
    if MARK not in js:
        for old, new in EDITS:
            assert js.count(old) == 1, old
            js = js.replace(old, new, 1)
        JS.write_text(js, encoding='utf-8', newline='\n')
    # GH-03: the shop no longer has the Cracked Heart cuffed beanie (its page is "not found"), so Home stops linking to it.
    home = ROOT / 'index.html'
    page = home.read_text(encoding='utf-8')
    page, taken = BEANIE.subn('', page)
    assert taken <= 1 and 'cracked-heart-cuffed-beanie' not in page
    if taken:
        home.write_text(page, encoding='utf-8', newline='\n')
    print('Audit Dec 3: the Heart Dial only offers time choices that have picks; the missing beanie link is off Home.')


main()
