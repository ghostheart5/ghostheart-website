"""December design review changes applied to the captured public pages."""

from html import escape
import re

from lxml import html

ART = '/assets/redesign/review/'
YOUTUBE = 'https://www.youtube.com/@GhostHeart-M95RTK'
SONG_VIDEO = 'https://www.youtube.com/watch?v=K3_cskmdgsA'
WHY_NOW = '''<section class="gh-why-now" id="why-now" aria-labelledby="gh-why-now-title">
  <h3 id="gh-why-now-title">Why now?</h3>
  <p>I want my kids to see what can come from starting with almost nothing. I want them to remember that I was scared, made mistakes, and kept showing up anyway. They can build something of their own, even if they have to figure it out as they go.</p>
  <p>I want them to see there’s still good in the world, too. It’s in the people who speak up when someone gets mocked, who check in when somebody goes quiet, and who make room for people they don’t fully understand. I want my kids to know they can be those people. I want to show them what that looks like.</p>
</section>'''


def node(markup):
    return html.fragment_fromstring(markup)


def one(parent, expression):
    return parent.xpath(expression)[0]


def by_id(parent, value):
    return one(parent, f'.//*[@id="{value}"]')


def by_class(parent, value):
    return one(parent, f'.//*[contains(concat(" ",normalize-space(@class)," ")," {value} ")]')


def add_class(element, value):
    element.set('class', (element.get('class', '') + ' ' + value).strip())


def replace(old, new):
    old.getparent().replace(old, new)


def remove(element):
    element.getparent().remove(element)


def art_image(image, name, alt):
    image.set('src', ART + name + '.webp')
    image.set('width', '1120')
    image.set('height', '630')
    image.set('alt', alt)


WEBSITE_ALT = 'The hooded GhostHeart Protector looks out from a website mockup on a studio monitor.'
IDENTITY_ALT = 'The hooded GhostHeart Protector, wearing black rectangular glasses, beneath a strip light in a rain-soaked steel corridor.'
PRODUCTION_ALT = 'A cinema camera monitor shows the GhostHeart Protector’s face beside video editing controls.'


def home(doc):
    portrait = by_class(by_id(doc, 'v-home'), 'studio-portrait')
    portrait.set('src', '/assets/protector/protector-crimson-heart-faced.webp')
    old = by_id(doc, 'thread')
    form = by_id(old, 'join')
    form.attrib.pop('style', None)
    form.find('button').text = 'Sign me up'
    one(form, './/label').set('class', 'gh-email-label')
    by_id(form, 'join-email').set('placeholder', 'you@example.com')
    by_id(form, 'join-email').set('aria-describedby', 'join-msg')
    section = node('''<section class="gh-studio-notes" id="thread" aria-labelledby="gh-notes-title">
      <span id="join-the-signal"></span>
      <div class="gh-notes-copy"><h2 id="gh-notes-title">Studio Notes</h2>
        <p>New music, videos and things I’m building at GhostHeart Studios.</p>
        <p id="join-msg">Confirm your email to join. Unsubscribe anytime.</p>
      </div>
      <div class="gh-notes-form"></div>
      <div class="gh-notes-contact"><span>Want to reach me directly?</span>
        <a href="mailto:signal@myghostheart.com">Email GhostHeart</a></div>
    </section>''')
    by_class(section, 'gh-notes-form').append(form)
    wrapper = old.getparent()
    previous = wrapper.getprevious()
    if previous is not None and 'ticker' in previous.get('class', '').split():
        remove(previous)
    replace(wrapper, section)
    live_notes = by_class(by_id(doc, 'v-live'), 'nl-seat')
    heading = by_id(live_notes, 'nl-seat-title')
    heading.text = 'Studio Notes'
    for child in list(heading):
        remove(child)
    one(live_notes, './/p').text = 'Get an email about new GhostHeart releases and projects.'
    one(live_notes, './/a').text = 'Join Studio Notes'
    script = one(doc, '//script[contains(text(),"var ALBUMS=")]')
    script.text = re.sub(
        r'  /\* the Silver Thread:.*?(?=\n\}\)\(\);\n\naddEventListener\("hashchange")',
        '',
        script.text,
        count=1,
        flags=re.S,
    ).replace(
        'Opening Mailchimp to finish joining. Thank you for taking a seat.',
        'Opening Mailchimp to confirm your email.',
    )
    deal = one(by_id(doc, 'v-home'), './/a[@href="/apps/deal-vector/"]')
    one(deal, './/*[contains(text(),"Know your profit")]').text = (
        'Estimate resale profit before you buy. Available on Google Play.'
    )


def vault(doc):
    view = by_id(doc, 'v-vault')
    videos = by_id(view, 'nv-vids')
    albums = by_id(view, 'albums')
    archive = node('''<section class="nv-vids gh-vault-archive" aria-label="Earlier albums">
      <h2 class="vh2" id="gh-vault-archive-title">Earlier albums</h2>
    </section>''')
    archive.append(albums)
    videos.addnext(archive)
    heading = by_id(videos, 'nv-vids-title')
    banner = node(f'''<div class="gh-vault-banner">
      <div><h2 id="gh-scars-title">GhostHeart’s Scars <span>Wake the Heart</span></h2>
        <a href="{YOUTUBE}" target="_blank" rel="noopener">GhostHeart on YouTube</a>
      </div>
      <img src="{ART}ghosthearts-scars-youtube.webp" width="1060" height="175" alt="">
    </div>''')
    heading.addprevious(banner)
    one(videos, './p').text = 'Play the title song or watch the campaign music videos on YouTube.'
    rows = by_id(videos, 'nv-vidlist')
    rows.insert(0, node(f'''<li class="gh-campaign-song">
      <div class="nv-vid">
        <span class="no">1</span>
        <span><strong class="ti">The Heart Wakes</strong><span class="why">The title song of the Wake the Heart campaign.</span></span>
        <span class="gh-campaign-actions"><button class="go" type="button" data-play="the-heart-wakes">Play song</button>
          <a class="go" href="{SONG_VIDEO}" target="_blank" rel="noopener">Watch</a></span>
      </div>
    </li>'''))
    script = one(doc, '//script[contains(text(),"var ALBUMS=")]')
    start = script.text.index('var ALBUMS=[')
    end = script.text.index(' /* OLDER ALBUMS', start)
    script.text = script.text[:start] + '''var CAMPAIGN_TRACK={f:"the-heart-wakes",yt:"K3_cskmdgsA",t:"The Heart Wakes",why:"A playful duet about taking a chance on joy.",m:["love"],album:"GhostHeart’s Scars Wake the Heart",i:0};
var ALBUMS=[
''' + script.text[end:]
    script.text = script.text.replace('var ALL=[];', 'var ALL=[CAMPAIGN_TRACK];')
    script.text = script.text.replace(
        '''    row.hidden=!!mood || !released || !searchText(text).includes(query);
    if(!row.hidden) row.querySelector(".no").textContent=++counts.video;''',
        '''    var campaign=row.classList.contains("gh-campaign-song");
    if(campaign) text+=" "+CAMPAIGN_TRACK.album+" "+CAMPAIGN_TRACK.why;
    row.hidden=(mood && (!campaign || !CAMPAIGN_TRACK.m.includes(mood))) ||
      !released || !searchText(text).includes(query);
    if(!row.hidden) {
      row.querySelector(".no").textContent=++counts.video;
      if(campaign) counts.song++;
    }''',
    ).replace(
        '  videoRows.forEach(function(row) {',
        '''  var visibleAlbums=counts.song;
  $("#gh-vault-archive-title").hidden=visibleAlbums===0;
  videoRows.forEach(function(row) {''',
        1,
    )


def story(doc):
    view = by_id(doc, 'v-story')
    add_class(view, 'gh-founder-story')
    opener = by_class(view, 'ng-open')
    replace(by_class(opener, 'ng-words'), node('''<div class="ng-words">
      <p>I started GhostHeart Studios to turn personal stories into music, films and things people can use. GhostHeart is the protector I created to help me tell those stories.</p>
    </div>'''))
    title = by_id(view, 'ng-scars-title')
    replace(title.getparent(), node('''<header class="gh-scars-heading">
      <h2 id="ng-scars-title">Behind the Scars</h2>
    </header>'''))
    effects = one(doc, '//script[contains(text(),"var WORDS={vault:")]')
    effects.text = effects.text.replace(
        'story:["BEHIND THE SCARS","NOT ONE WOUND","NOT ONE LABEL","STILL HERE"],', '', 1
    ).replace('["vault","story","live"].forEach', '["vault","live"].forEach', 1)
    narrative = by_class(view, 'ng-tell')
    transition = one(narrative, './p[contains(@class,"hit") and contains(.,"A way to hide")]')
    replace(transition, node('<p>I created GhostHeart as a way to hide and still tell my story.</p>'))
    one(narrative, './p[contains(@class,"last")]/span').attrib.pop('class', None)
    by_class(view, 'ng-scars').addnext(node(WHY_NOW))
    remove(by_class(view, 'ng-rule'))


def full_story(doc):
    article = by_id(doc, 'behind-the-scars')
    one(article, './div[contains(@class,"row")]').addprevious(node(WHY_NOW))
    for link in doc.xpath('//main//a[@href="/#thread"]'):
        link.text = 'Studio Notes'


def merch(doc):
    view = by_id(doc, 'v-merch')
    cards = by_class(view, 'm-cards')
    shop_row = cards.getnext()
    shop_link = shop_row.find('a')
    shop_link.text = 'Open Fourthwall shop'
    shop_link.set('class', 'gh-shop-link')
    remove(shop_row)
    heading = by_class(view, 'bigtitle')
    intro = one(view, './/p[@class="lede"]')
    header = node('''<header class="gh-catalog-header">
      <div><h2 class="gh-merch-title">GhostHeart Merch</h2><p>Original GhostHeart designs, grouped by collection.</p></div>
    </header>''')
    header.append(shop_link)
    replace(heading, header)
    remove(intro)
    remove(one(view, './/div[@class="stack"]/p[@class="mono"]'))
    cards.set('class', 'gh-catalog-list')
    categories = {
        'tee': ('Tees', 'tees'),
        'sweatshirt': ('Sweatshirts', 'layers'),
        'hoodie': ('Hoodies', 'layers'),
        'beanie': ('Beanies', 'beanies'),
        'mug': ('Mugs', 'mugs'),
        'poster': ('Posters', 'posters'),
        'sticker': ('Stickers', 'stickers'),
    }
    groups = {}
    for card in cards.findall('article'):
        title = one(card, './/h2')
        collection = re.sub(r'[^a-z0-9]+', '-', title.text_content().lower()).strip('-')
        card.set('id', 'merch-' + collection)
        card.set('class', 'gh-merch-collection')
        title.set('id', 'collection-' + collection)
        card.set('aria-labelledby', title.get('id'))
        art = by_class(card, 'm-art')
        art.set('class', 'gh-collection-art')
        details = by_class(card, 'm-body')
        products = by_class(details, 'm-list')
        products.set('class', 'gh-product-list')
        details.set('class', 'gh-collection-heading')
        summary = node('<div class="gh-collection-summary"></div>')
        details.insert(0, summary)
        summary.extend((title, details.find('p')))
        details.insert(0, art)
        card.append(products)
        for product in products.findall('li'):
            link = product.find('a')
            name = link.find('span')
            label = name.text_content().lower()
            name.set('class', 'gh-product-name')
            price = link.find('b')
            replace(price, node('<span class="gh-product-link">View in shop</span>'))
            remove(link.find('i'))
            for keyword, group in categories.items():
                if re.search(rf'\b{keyword}s?\b', label):
                    product.set('data-product-type', group[1])
                    groups[group[1]] = {'layers': 'Sweatshirts & hoodies'}.get(group[1], group[0])
                    break
    filters = ''.join(
        f'<button type="button" data-merch-filter="{value}" aria-pressed="false">{escape(groups[value])}</button>'
        for value in ('tees', 'layers', 'beanies', 'mugs', 'stickers', 'posters') if value in groups
    )
    toolbox = node(f'''<div class="gh-merch-tools">
      <div class="gh-merch-filters" role="group" aria-label="Filter merch by product type" hidden>
        <button type="button" data-merch-filter="all" aria-pressed="true">All products</button>{filters}
      </div>
      <p class="gh-merch-count" role="status"></p>
    </div>''')
    cards.addprevious(toolbox)
    cards.getnext().text = 'Fourthwall lists current prices, sizes and shipping.'
    add_class(view, 'gh-merch-catalog')
    by_class(view, 'stack').set('class', 'gh-catalog')


def work(doc):
    hero = by_class(doc, 'gm-hero-art')
    art_image(one(hero, './img'), 'production-faced', PRODUCTION_ALT)
    caption = by_class(hero, 'gm-art-caption')
    if len(caption):
        caption[-1].text = 'Independent creative production'
    website = one(doc, '//a[contains(@class,"gm-feature") and contains(@href,"#website")]')
    art_image(one(website, './/img'), 'website-faced', WEBSITE_ALT)
    by_class(website, 'gm-label').text = 'Website design'
    apps = one(doc, '//a[contains(@class,"gm-feature") and contains(@href,"#deal-vector")]')
    add_class(by_class(apps, 'gm-feature-media'), 'gh-app-art')
    one(apps, './/span[text()="Axiomara and Deal Vector."]').text = 'Axiomara and Deal Vector. Both available on Google Play.'
    by_class(apps, 'gm-label').text = 'Actual app screens'


def portfolio(doc):
    projects = {
        'website': ('website-faced', WEBSITE_ALT, 'Website design'),
        'video': ('production-faced', PRODUCTION_ALT, 'Video production'),
        'identity': ('identity-faced', IDENTITY_ALT, 'GhostHeart Protector'),
    }
    for project, (asset, alt, label) in projects.items():
        card = one(doc, f'//*[@data-project="{project}"]')
        art_image(one(card, './/img'), asset, alt)
        add_class(by_class(card, 'gm-visual'), 'gh-portfolio-photo')
        by_class(card, 'gm-label').text = label
    for project in ('axiomara', 'deal-vector'):
        add_class(by_class(one(doc, f'//*[@data-project="{project}"]'), 'gm-visual'), 'gh-app-art')
    deal = one(doc, '//*[@data-project="deal-vector"]')
    by_class(deal, 'gm-card-say').text = 'My resale profit calculator. Available on Google Play.'
    by_class(by_id(doc, 'deal-vector'), 'gm-eyebrow').text = 'Available on Google Play'
    # Keep actual case study evidence and historical videos reachable.
    figure = by_class(by_id(doc, 'website'), 'gm-case-media')
    art_image(one(figure, './img'), 'website-faced', WEBSITE_ALT)
    one(figure, './figcaption').text = 'Editorial artwork inspired by the GhostHeart website.'


def support(doc):
    view = one(doc, '//*[@data-view="support"]')
    add_class(view, 'gh-support')
    intro = by_class(view, 'pagehead')
    intro.set('class', 'gh-support-intro')
    title = intro.find('h1')
    replace(title, node('<h1>Find Support</h1>'))
    intro.find('p').text = 'You don’t have to figure this out alone. Find U.S. resources you can call, text, chat with, or read at your own pace.'
    intro.append(node('''<div class="gh-support-nav">
      <a class="gh-browse-support" href="#resources">Browse resources</a>
      <a class="gh-quick-exit" href="https://www.weather.gov/" rel="noreferrer" aria-describedby="gh-exit-note">Quick exit</a>
    </div>'''))

    urgent = by_class(view, 'crisis')
    urgent.set('class', 'gh-urgent-list')
    urgent.set('aria-labelledby', 'gh-urgent-title')
    urgent.insert(0, node('<h2 id="gh-urgent-title">Get help now</h2>'))
    options = (
        ('988 Suicide &amp; Crisis Lifeline', 'Emotional support for you or someone you care about.',
         '<a href="tel:988">Call 988</a><a href="sms:988">Text 988</a><a href="https://chat.988lifeline.org/" rel="noopener" target="_blank">Chat with 988</a>'),
        ('911 Emergency Services', 'For immediate danger or a serious emergency.',
         '<a href="tel:911">Call 911</a>'),
        ('Childhelp', '24/7 support for questions about child abuse. If you text, send GO.',
         '<a href="tel:18004224453">Call Childhelp</a><a href="sms:18004224453">Text Childhelp</a>'),
    )
    for panel, (name, description, actions) in zip(list(urgent)[1:], options, strict=True):
        replace(panel, node(f'''<div class="gh-urgent-row"><div>
          <h3>{name}</h3><p>{description}</p>
        </div><div class="gh-support-actions">{actions}</div></div>'''))
    overview = node('<div class="gh-support-overview"></div>')
    intro.addprevious(overview)
    overview.extend((intro, urgent))

    directory = by_id(view, 'resources')
    remove(directory.find('p'))
    replace(directory.find('h2'), node('<h2 id="gh-resources-title">Browse by need</h2>'))
    directory.find('p').text = 'Choose a topic to find organizations and ways to reach them.'
    directory.find('p').attrib.pop('style', None)
    controls = node('<div class="gh-resource-controls"></div>')
    directory.insert(0, controls)
    controls.extend((by_id(directory, 'gh-resources-title'), directory.find('p'), by_class(directory, 'chips')))

    privacy = by_class(view, 'res-privacy')
    one(privacy, './div[2]/p[last()]').set('id', 'gh-exit-note')

def apply(doc, route):
    if route == '/':
        home(doc)
        vault(doc)
        story(doc)
        merch(doc)
    elif route == '/GhostHeart_Story.html':
        full_story(doc)
    elif route == '/here-to-help/':
        work(doc)
    elif route == '/GhostHeart_Projects.html':
        portfolio(doc)
    elif route == '/GhostHeart_Resources.html':
        support(doc)
