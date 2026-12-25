"""Serve the steel design's fonts from this site instead of Google Fonts.

Every steel page used to wait for fonts.googleapis.com before it could show anything. These are the same
Cinzel and Cormorant Garamond files Google served (SIL Open Font License, texts beside the files), declared
with exactly the weights each page asked Google for, so the lettering does not change.
"""
from urllib.parse import parse_qs, urlsplit
import html
import re

FILES = {('Cinzel', 'normal'): 'cinzel', ('Cormorant Garamond', 'normal'): 'cormorant-garamond',
         ('Cormorant Garamond', 'italic'): 'cormorant-garamond-italic'}
RANGE = ('U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,'
         'U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD')
STYLESHEET = re.compile(r'<link href="(https://fonts\.googleapis\.com/css2\?[^"]+)" rel="stylesheet"/>\n?')
PRECONNECT = re.compile(r'<link(?: crossorigin="")? href="https://fonts\.(?:googleapis|gstatic)\.com" rel="preconnect"/>\n?')


def local_fonts(page: str) -> str:
    link = STYLESHEET.search(page)
    if not link:
        return page
    faces = []
    for spec in parse_qs(urlsplit(html.unescape(link.group(1))).query)['family']:
        family, axes = spec.split(':')
        for value in axes.split('@')[1].split(';'):
            italic, weight = value.split(',') if ',' in value else ('0', value)
            style = 'italic' if italic == '1' else 'normal'
            faces.append(f"@font-face{{font-family:'{family}';font-style:{style};font-weight:{weight};font-display:swap;"
                         f"src:url('/assets/fonts/{FILES[family, style]}.woff2') format('woff2');unicode-range:{RANGE}}}")
    preload = ''.join(f'<link rel="preload" href="/assets/fonts/{name}.woff2" as="font" type="font/woff2" crossorigin>\n'
                      for name in ('cinzel', 'cormorant-garamond'))
    page = STYLESHEET.sub(lambda _: preload + '<style>' + '\n'.join(faces) + '</style>\n', page, count=1)
    page = PRECONNECT.sub('', page)
    assert 'fonts.googleapis.com' not in page and 'fonts.gstatic.com' not in page
    return page
