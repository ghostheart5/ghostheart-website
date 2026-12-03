#!/usr/bin/env python3
"""When It Isn't Your Kitchen headline strip on every page (Dom, Nov 19, 2026, 19:07 UTC: "needs to go on distrokid as a single
and be the feature and main attraction across all my platforms. I want it headlined"; plan yes Nov 19, 22:06 UTC; release day
Monday, Nov 23 picked on the card at 20:52 UTC).

Adds one script tag (/assets/shared/kitchen-strip.js, no inline script) before </head> on every page. The script draws a slim strip at
the top of the page: "NEW SINGLE · <title> · Out now · Watch the music video", for the newest entry in STEPS whose start has passed.
It hides itself at UNTIL. Set SHOW = False and rebuild to remove it everywhere.
"""
from pathlib import Path
import re
from html import escape

ROOT = Path(__file__).resolve().parents[2]
SKIP = ('.github', '.git', 'node_modules', 'apps')
# Keep the release promotion off the support, hiring, and portfolio entry points.
CALM = ('GhostHeart_Resources.html', 'here-to-help/index.html', 'GhostHeart_Projects.html')

SHOW = True
# The newest single shows (Dom, Dec 2, 2026: "new single is wrong" while the strip still said Kitchen).
# (start in Central time, title, YouTube video id), oldest first. Ids, not links: page checks count watch links. Freedom's video is private until its premiere, Sun Dec 6, 10 AM Central.
STEPS = [
    ('2026-11-30 16:00', 'Why Didn\u2019t You Call', 'drIAlxNMWTo'),
    ('2026-12-06 10:00', 'Freedom Belongs to Everyone', '8PYTYS6cwPA'),
]
UNTIL = '2026-12-14 00:00'

TAG_ID = 'kitchen-strip-js'
# Any earlier copy of the tag, whatever its attribute order (later build steps re-write tags and sort attributes).
OLD_TAG = re.compile(r'<script\b[^>]*\bid="' + TAG_ID + r'"[^>]*>\s*</script>')


def tag() -> str:
    steps = ';'.join('|'.join(x) for x in STEPS)
    assert all('|' not in v and ';' not in v for x in STEPS for v in x)
    attrs = {'steps': steps, 'until': UNTIL}
    data = ' '.join(f'data-{k}="{escape(v, quote=True)}"' for k, v in attrs.items())
    return f'<script defer id="{TAG_ID}" src="/assets/shared/kitchen-strip.js?v=2" {data}></script>'


def main() -> None:
    n = 0
    t = tag()
    for p in sorted(ROOT.rglob('*.html')):
        rel = p.relative_to(ROOT).as_posix()
        if rel.split('/')[0] in SKIP or '/node_modules/' in rel:
            continue
        old = p.read_text(encoding='utf-8')
        if '</head>' not in old:
            continue
        new = OLD_TAG.sub('', old)  # settings may have changed since the last build: always write a fresh tag
        show = SHOW and rel not in CALM
        if show:
            new = new.replace('</head>', t + '</head>', 1)
        assert new.count(f'id="{TAG_ID}"') == (1 if show else 0), rel
        if new != old:
            p.write_text(new, encoding='utf-8')
            n += 1
    print(f'Kitchen headline strip: added to {n} pages.' if SHOW else 'Kitchen headline strip: off.')


main()
