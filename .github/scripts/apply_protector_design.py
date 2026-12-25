"""Apply the approved Protector design to the generated production pages."""
from pathlib import Path
from urllib.parse import urlsplit
import hashlib

from lxml import html

import protector_design

ROOT = Path(__file__).resolve().parents[2]
LABELS = {
 '/':'Home', '/GhostHeart_Story.html':'Behind the Scars',
 '/GhostHeart_Projects.html':'Portfolio', '/here-to-help/':'Work with GhostHeart',
 '/GhostHeart_Resources.html':'Find Support', '/wake-the-heart/':'Wake the Heart',
 '/music/':'Music', '/GhostHeart_Videos.html':'Films & Music Videos',
 '/GhostHeart_Quotes.html':'Quotes', '/vault/':'How’s Your Heart?',
 '/woman-behind-the-scenes/':'The Woman Behind the Scenes',
 '/GhostHeart_Version_Mission.html':'The Mission', '/journal/':'Behind the Songs',
 '/apps/axiomara/':'Axiomara', '/apps/deal-vector/':'Deal Vector',
 '/follow/':'Stay Connected', '/GhostHeart_Privacy.html':'Website Privacy',
 '/apps/deal-vector/privacy/':'Deal Vector Privacy',
}
NAV = [('/#home','Home','home'),('/#story','GhostHeart','story'),('/#vault','The Vault','vault'),
       ('/here-to-help/','Work with GhostHeart',''),('/GhostHeart_Projects.html','Portfolio',''),
       ('/#merch','Merch','merch'),('/GhostHeart_Resources.html','Find Support','')]

def fragment(markup):
    return html.fragment_fromstring(markup)

def revision(path):
    return hashlib.sha256((ROOT/path.lstrip('/')).read_bytes()).hexdigest()[:12]

def header(route):
    home = route == '/'
    button_id, nav_id = ('nh-menu-btn','nh-nav') if home else ('menu-btn','menu')
    links = []
    for href,label,key in NAV:
        href = href[1:] if home and href.startswith('/#') else href
        attrs = f' data-nav="{key}"' if home and key else ''
        if not home and (href == route or (route == '/vault/' and key == 'vault')):
            attrs += ' aria-current="page"'
        if label == 'Find Support': attrs += ' class="support"'
        links.append(f'<a href="{href}"{attrs}>{label}</a>')
    return fragment(f'''<header class="top gh-top"><div class="wrap">
      <a class="logo" href="/#home" aria-label="GhostHeart Studios home"><img src="/assets/wake-v3/img/logo.webp" alt="GhostHeart Studios" width="126" height="46"></a>
      <button class="menu-btn" id="{button_id}" aria-controls="{nav_id}" aria-expanded="false" type="button">Menu</button>
      <nav class="{'nav' if home else 'menu'}" id="{nav_id}" aria-label="Main">{''.join(links)}</nav>
    </div></header>''')

def footer():
    return fragment('''<footer class="gh-footer"><div class="gh-footer-inner">
      <div class="gh-signature"><img src="/assets/wake-v3/img/logo.webp" alt="GhostHeart Studios" width="126" height="46"><p>Real stories. Real people. Same heart.</p><small>© 2026 GhostHeart Studios</small></div>
      <nav aria-label="Explore"><a href="/#story">GhostHeart</a><a href="/#vault">The Vault</a><a href="/here-to-help/">Work with GhostHeart</a><a href="/GhostHeart_Projects.html">Portfolio</a><a href="/#merch">Merch</a><a href="/GhostHeart_Resources.html">Find Support</a></nav>
      <nav aria-label="Stories and music"><a href="/wake-the-heart/">Wake the Heart</a><a href="/music/">Music</a><a href="/GhostHeart_Videos.html">Films</a><a href="/GhostHeart_Quotes.html">Quotes</a><a href="/GhostHeart_Version_Mission.html">The Mission</a><a href="/journal/">Behind the Songs</a></nav>
      <nav aria-label="Follow GhostHeart"><a href="https://www.youtube.com/@GhostHeart-M95RTK">YouTube</a><a href="https://www.tiktok.com/@ghosthearted1">TikTok</a><a href="https://www.instagram.com/ghostheart131517/">Instagram</a><a href="https://open.spotify.com/artist/68OskMXP10WmzJPexLzRc7">Spotify</a><a href="/follow/">Every channel</a><a href="/GhostHeart_Privacy.html">Privacy</a></nav>
    </div></footer>''')

def add_chrome(doc,route):
    head,body=doc.find('head'),doc.find('body')
    classes = body.get('class', '').split()
    body.set('class', ' '.join(dict.fromkeys([*classes, 'gh-refresh'])))
    previous_assets = doc.xpath(
        '//link[@id="gh-size-caps" or starts-with(@href, "/assets/redesign/")]'
        ' | //script[starts-with(@src, "/assets/redesign/site.js")]'
    )
    for asset in previous_assets:
        asset.getparent().remove(asset)
    head.append(fragment(f'<script src="/assets/redesign/site.js?v={revision("/assets/redesign/site.js")}"></script>'))
    for link in doc.xpath('//a[@href]'):
        href=link.get('href')
        if href.startswith(('https://www.myghostheart.com/','https://myghostheart.com/')):
            u=urlsplit(href)
            if u.path in LABELS or u.path=='/':
                link.set('href',u.path+('?' +u.query if u.query else '')+('#'+u.fragment if u.fragment else ''))
    existing=doc.xpath('//body/header')
    if existing:
        existing[0].getparent().replace(existing[0],header(route))
    else:
        body.insert(0,header(route))
    for old in doc.xpath('//body/footer'):
        old.getparent().replace(old,footer())
    if not doc.xpath('//body/footer'):
        body.append(footer())
    # This design brings its own fonts, and its sheets load last in the head so the page never repaints in the old look.
    for font in doc.xpath('//link[contains(@href, "fonts.googleapis.com") or contains(@href, "fonts.gstatic.com")]'):
        font.getparent().remove(font)
    head.append(fragment(f'<link rel="stylesheet" href="/assets/redesign/core.css?v={revision("/assets/redesign/core.css")}">'))
    head.append(fragment(f'<link rel="stylesheet" href="/assets/redesign/pages.css?v={revision("/assets/redesign/pages.css")}">'))
    head.append(fragment(f'<link rel="stylesheet" href="/assets/redesign/december-review.css?v={revision("/assets/redesign/december-review.css")}">'))
    return doc

def home_edits(doc):
    # Retain the owner's already requested professional introduction and left/right placement.
    nodes=doc.xpath('//*[@id="wall"]//*[contains(concat(" ",normalize-space(@class)," ")," stack ")]')[0]
    for child in nodes:
        cls=child.get('class','').split()
        if 'mono' in cls:
            child.clear();child.set('class','mono');child.text='The founder behind the vision'
        elif 'studio-h' in cls:
            child.clear();child.set('class','studio-h');child.text='Creative vision. Technical craft.'
        elif 'creator' in cls:
            child.clear();child.set('class','creator');child.text='GhostHeart stands guard.'
        elif 'who' in cls:
            child.clear();child.set('class','who')
            child.text='I’m the founder and creator of GhostHeart Studios. I turn original ideas into music, visual stories, apparel, apps and websites—connecting creative direction, product design and the technical work that brings them to life. '
            child.append(fragment('<a href="#story">Meet GhostHeart</a>'))
    return doc

def apply_design():
    for route in LABELS:
        relative = route.lstrip('/')
        if route.endswith('/'):
            relative += 'index.html'
        page = ROOT / relative
        doc = html.document_fromstring(page.read_text(encoding='utf-8'))
        add_chrome(doc, route)
        if route == '/':
            home_edits(doc)
        protector_design.apply(doc, route)
        # Keep the existing anchor targets and production metadata in the generated pages.
        page.write_text(html.tostring(doc, encoding='unicode', doctype='<!DOCTYPE html>'), encoding='utf-8')
    print(f'Applied the approved Protector design to {len(LABELS)} pages.')


if __name__ == '__main__':
    apply_design()
