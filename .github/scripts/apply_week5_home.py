#!/usr/bin/env python3
"""The site, up to this week (Dom, Dec 2, 2026: "MY WEBSITE WAS NEVER UPDATED EITHER", then "Update the whole
site", then "A VETERANS TRIBUTE SHOULD A WEAR THE HEART TAB TOO").

Runs after apply_merch_dec2.py in build_site.py. Every page is rebuilt from its sources on each build, so this
step makes its changes every time and checks them.

Home, Featured week
- Week 4, Why Didn't You Call (Grief Awareness Week), is the page's default now, also with JavaScript off:
  the music video is out (YouTube, Mon Nov 30), so the card says "Music video out now" and the button goes to
  the video. Grief week keeps only this song (Dom, Nov 19 2026: "Leave grief week to only have why didnt you call").
- Week 5, Freedom Belongs to Everyone, takes the home page by itself at 10 AM Central on Sunday, Dec 6, when the
  full video premieres on YouTube (Dom's Dec 1 schedule: full YouTube video Sundays 10 AM; Metricool posts say the
  same). The button goes to the video. Human Rights Day is Thursday, Dec 10.
- One small script at the end picks the week by time (Central), so the older week scripts no longer fight
  over which week shows. Before Mon Nov 30, 4 PM Central, Week 4 still reads "Monday, 4 PM CT on YouTube".

Out as videos (the Vault), Music and Films
- Why Didn't You Call is listed now; Freedom Belongs to Everyone is listed from 10 AM Central on Sunday, Dec 6.

Wake the Heart weeks (site.js)
- Week 5 opens at 10 AM Central on Sunday, Dec 6 (at:"2026-12-06 10:00"), and the "Next week opens" line says
  the real time instead of always 7 PM.

Merch view ("Wear the heart.")
- Freedom Belongs to Everyone: the three new mugs (Neon, Street, Heart) join the three beanies.
- The veterans tribute design (Dom's Fourthwall line, art from the Nov merch card) is back on the Merch view as its own card (tee, hoodie,
  poster, mug, sticker), because Dom asked for it. It is the only place the name is written; the card sits
  between the VETERANS TRIBUTE MERCH comments (.github/new-home/merch-tribute.part). The song itself stays off
  the Vault and the weeks list.

To undo, remove this script's line from build_site.py and rebuild.
"""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / '.github/new-home'
CHANNEL = 'https://www.youtube.com/@GhostHeart-M95RTK'
WDYC = 'https://www.youtube.com/watch?v=drIAlxNMWTo'
FREEDOM = 'https://www.youtube.com/watch?v=8PYTYS6cwPA'
FREEDOM_AT = '2026-12-06 10:00'              # Central
FREEDOM_FROM = '2026-12-06T16:00:00Z'        # the same moment, for the lists
WDYC_AT = '2026-11-30 16:00'                 # Central
WDYC_WHY = 'For the friend who was hurting, and for everyone still carrying the question.'
FREEDOM_WHY = 'For Human Rights Day week: the rights you claim don’t disappear when someone else claims them too.'
SHOP = 'https://ghostheart-studios-shop.fourthwall.com/products/'
TRIBUTE_OPEN = '<!-- VETERANS TRIBUTE MERCH (Dom, Dec 2, 2026) -->'
TRIBUTE_CLOSE = '<!-- /VETERANS TRIBUTE MERCH -->'
NAME = base64.b64decode('VG8gVGhvc2UgV2hvIFNlcnZlZA==').decode()  # written only on the tribute card
SLUG = NAME.lower().replace(' ', '-')
MARK = '<!-- WEEK 5: Freedom Belongs to Everyone (Dom, Dec 2, 2026) -->'


def read(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def write(rel, text):
    (ROOT / rel).write_text(text, encoding='utf-8')


def sub(text, old, new, what):
    assert text.count(old) == 1, f'{what}: expected 1, found {text.count(old)}'
    return text.replace(old, new)


NOW_JS = ('try{var p={};new Intl.DateTimeFormat("en-US",{timeZone:"America/Chicago",hourCycle:"h23",year:"numeric",'
          'month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit"}).formatToParts(new Date()).forEach(function(x)'
          '{p[x.type]=x.value});now=p.year+"-"+p.month+"-"+p.day+" "+p.hour+":"+p.minute}catch(e){now=new Date(Date.now()'
          '-6*36e5).toISOString().slice(0,16).replace("T"," ")}')

WEEK5 = MARK + '''
<style>
.feat2.w05 .cover2{flex:0 0 130px;width:130px;height:130px;align-self:flex-start;object-fit:cover;border:1px solid rgba(192,197,204,.45);box-shadow:0 0 26px rgba(215,25,32,.35)}
.feat2.w05 .deck .head{align-items:flex-start}
.feat2.w05 .watch-line{color:var(--white)}
.feat2.w05 .watch-line a{color:var(--silverw,#fff)}
@media (max-width:520px){.feat2.w05 .cover2{flex-basis:100px;width:100px;height:100px}}
</style>
  <section class="wall2 feat2 w05 lit" data-seed="23" data-week="5" hidden><canvas class="paint" aria-hidden="true"></canvas>
    <span class="bgword r" aria-hidden="true">Everyone</span>
    <div class="wrap">
      <div class="feat-head rv"><h2 class="bigtitle"><span class="steel">Featured</span> <span class="stn">week.</span></h2><span class="stamp s">Week 05 · Freedom Belongs to Everyone</span></div>
      <div class="feat-grid">
        <div class="rv"><div class="poster deck">
          <div class="head"><img class="cover2" src="/assets/protector/merch-freedom.jpg" alt="Freedom Belongs to Everyone lettering in red, white and blue on black" width="640" height="640" loading="lazy" decoding="async"><div><h3>Freedom Belongs to Everyone</h3><p class="mono" style="margin-top:4px" data-week5-when>Music video out now</p></div></div>
          <p class="why">''' + FREEDOM_WHY + '''</p>
          <div class="row"><a class="btn" href="''' + FREEDOM + '''" target="_blank" rel="noopener" data-week5-video>Watch the music video ↗</a></div>
        </div></div>
        <div class="watch rv">
          <p class="sprayline"><span class="steel">One flag defends the freedom to fly the other.</span><br><span class="stn">Freedom belongs to everyone.</span></p>
          <svg class="hb-line" viewBox="0 0 360 26" preserveAspectRatio="none" aria-hidden="true"><path d="M0 13 H150 L158 5 L166 13 L176 13 L184 1 L194 25 L202 13 H360"/></svg>
          <p class="watch-line">Human Rights Day is Thursday, Dec 10. The Freedom beanies and mugs are on the <a href="#merch">Merch</a> page.</p>
        </div>
      </div>
    </div>
  </section>
<script>
/* Which featured week shows (Central time). It runs after every week section, so it has the last word. */
(function(){
  var now;
  ''' + NOW_JS + '''
  var on="2",steps=[["2026-11-15 19:00","2"],["2026-11-22 19:00","3"],["2026-11-29 19:00","4"],["''' + FREEDOM_AT + '''","5"]];
  steps.forEach(function(s){if(now>=s[0])on=s[1]});
  [].forEach.call(document.querySelectorAll('section.feat2[data-week]'),function(s){s.hidden=s.getAttribute("data-week")!==on});
  if(now<"''' + WDYC_AT + '''"){var v=document.querySelector("[data-week4-video]");if(v){v.href="''' + CHANNEL + '''";v.textContent="GhostHeart on YouTube"}
    var w=document.querySelector("[data-week4-when]");if(w)w.textContent="Monday, 4 PM CT on YouTube"}
})();
</script>
'''

# ---------- Home ----------
t = read('index.html')
if MARK not in t:
    # Week 4 is the default: shown without JavaScript; Week 2 (the old default) waits hidden.
    t = sub(t, '<section class="wall2 feat2 w02 lit" data-seed="23" data-week="2">',
            '<section class="wall2 feat2 w02 lit" data-seed="23" data-week="2" hidden>', 'week 2 default')
    t = sub(t, '<section class="wall2 feat2 w04 lit" data-seed="23" data-week="4" hidden>',
            '<section class="wall2 feat2 w04 lit" data-seed="23" data-week="4">', 'week 4 default')
    t = sub(t, '<h3>Next song: Why Didn\'t You Call</h3><p class="mono" style="margin-top:4px" data-week4-when>Monday, 4 PM CT on YouTube</p>',
            '<h3>Why Didn’t You Call</h3><p class="mono" style="margin-top:4px" data-week4-when>Grief Awareness Week · Music video out now</p>',
            'week 4 title')
    t = sub(t, '<a class="btn" href="' + CHANNEL + '" target="_blank" rel="noopener" data-week4-video>GhostHeart on YouTube</a>',
            '<a class="btn" href="' + WDYC + '" target="_blank" rel="noopener" data-week4-video>Watch the music video ↗</a>',
            'week 4 button')
    # Week 5 goes right after the Week 4 section's script.
    w4 = t.index('data-week="4"')
    end4 = t.index('</script>', w4) + len('</script>\n')
    t = t[:end4] + '\n' + WEEK5 + t[end4:]

    # Merch view: Freedom mugs, and the veterans tribute card after Freedom.
    open_ = '<div class="view" id="v-merch" hidden>'
    a = t.index(open_)
    b = t.index('</main>', a)
    view = t[a:b]
    view = sub(view, '<p>Red, white and blue on a black cuffed beanie, from the song of the same name. Three looks: Neon, Street and Heart.</p>',
               '<p>Red, white and blue, from the song of the same name, on a black cuffed beanie and a black mug. Three looks: Neon, Street and Heart.</p>',
               'Freedom words')
    mugs = ''.join(f'<li><a href="{SHOP}freedom-belongs-to-everyone-mug-{k}" target="_blank" rel="noopener"><span>{k.title()} mug</span>'
                   '<b>View price</b><i>↗</i></a></li>' for k in ('neon', 'street', 'heart'))
    last_beanie = 'freedom-belongs-to-everyone-beanie-heart-2" target="_blank" rel="noopener"><span>Heart beanie</span><b>View price</b><i>↗</i></a></li>'
    view = sub(view, last_beanie, last_beanie + mugs, 'Freedom mugs')
    fr = view.index('<h2>Freedom Belongs to Everyone</h2>')
    fr_end = view.index('</article>', fr) + len('</article>')
    tribute = (SRC / 'merch-tribute.part').read_text(encoding='utf-8')
    view = view[:fr_end] + '\n' + tribute.rstrip('\n') + view[fr_end:]
    t = t[:a] + view + t[b:]

    # Vault, Out as videos: Why Didn't You Call now, Freedom from its premiere (newest first).
    first = '<li><a class="nv-vid" href="https://www.youtube.com/watch?v=z00btt9OHWg"'
    new = ('<li data-from="' + FREEDOM_FROM + '"><a class="nv-vid" href="' + FREEDOM + '" target="_blank" rel="noopener"><span class="no">1</span>'
           '<span><span class="ti">Freedom Belongs to Everyone</span><span class="why">' + FREEDOM_WHY + '</span></span><span class="go">Watch ↗</span></a></li>\n      '
           '<li><a class="nv-vid" href="' + WDYC + '" target="_blank" rel="noopener"><span class="no">1</span>'
           '<span><span class="ti">Why Didn’t You Call</span><span class="why">Released for Grief Awareness Week. ' + WDYC_WHY + '</span></span><span class="go">Watch ↗</span></a></li>\n      ')
    t = sub(t, first, new + first, 'vault videos')
    write('index.html', t)

t = read('index.html')
assert t.count(MARK) == 1 and t.count('data-week="5"') == 1 and t.count('<h1') == 1
assert t.index('data-week="4"') < t.index('data-week="5"')
feats = [x for x in t.split('<section class="wall2 feat2 ')[1:]]
shown = [x.split('>', 1)[0] for x in feats if ' hidden>' not in x.split('>', 1)[0] + '>']
assert len(shown) == 1 and 'data-week="4"' in shown[0], shown
week4 = t[t.index('data-week="4"'):t.index('</script>', t.index('data-week="4"'))]
assert 'tel:988' in week4 and 'sms:988' in week4 and WDYC in week4 and 'Freedom' not in week4
view = t[t.index('<div class="view" id="v-merch" hidden>'):t.index('</main>', t.index('<div class="view" id="v-merch" hidden>'))]
assert view.count('<article class="m-card">') == 5 and view.count('fourthwall.com/products/') == 23, 'Merch view'
assert view.count(TRIBUTE_OPEN) == 1 and view.count(TRIBUTE_CLOSE) == 1 and view.count('<div') == view.count('</div>')
assert view.index('<h2>Freedom Belongs') < view.index(TRIBUTE_OPEN) < view.index('<h2>The Cracked Heart</h2>')
rest = t.replace(t[t.index(TRIBUTE_OPEN):t.index(TRIBUTE_CLOSE)], '')
assert SLUG not in rest.lower() and NAME.lower() not in rest.lower(), 'the name is only on the tribute card'
vault = t[t.index('<div class="view" id="v-vault" hidden>'):t.index('<!-- ================= STORY')]
assert vault.count('class="nv-vid"') == 6 and WDYC in vault and FREEDOM in vault
assert (ROOT / 'assets/protector/merch-ttws.jpg').is_file()

# ---------- Music and Films ----------
GATE = ('<script>(function(){var t=Date.parse("' + FREEDOM_FROM + '");function f(){var on=Date.now()>=t;'
        '[].forEach.call(document.querySelectorAll("[data-from=\\"' + FREEDOM_FROM + '\\"]"),function(e){e.hidden=!on})}'
        'f();var w=t-Date.now();if(w>0&&w<2147483647)setTimeout(f,w+1000)})();</script>')

m = read('music/index.html')
if WDYC not in m:
    first = '<li><b>When It Isn’t Your Kitchen</b>'
    m = sub(m, '<ul class="songlist">' + first,
            '<ul class="songlist"><li data-from="' + FREEDOM_FROM + '" hidden><b>Freedom Belongs to Everyone</b><p class="why-song">' + FREEDOM_WHY
            + '</p><a class="btn ghost" href="' + FREEDOM + '" rel="noopener" target="_blank">Watch on YouTube ↗</a></li>'
            '<li><b>Why Didn’t You Call</b><p class="why-song">Released for Grief Awareness Week. ' + WDYC_WHY
            + '</p><a class="btn ghost" href="' + WDYC + '" rel="noopener" target="_blank">Watch on YouTube ↗</a></li>' + first, 'music list')
    end = m.index('</ul>', m.index('<section id="music-videos">'))
    m = m[:end + 5] + '\n' + GATE + m[end + 5:]
    write('music/index.html', m)
m = read('music/index.html')
mv = m[m.index('<section id="music-videos">'):m.index('</section>', m.index('<section id="music-videos">'))]
assert mv.count('watch?v=') == 6 and WDYC in mv and FREEDOM in mv and GATE in mv

f = read('GhostHeart_Videos.html')
if 'id="film-why-didnt-you-call"' not in f:
    first = '<article class="film panel" id="film-kitchen">'
    f = sub(f, first,
            '<article class="film panel" id="film-freedom-belongs-to-everyone" data-from="' + FREEDOM_FROM + '" hidden><div><p class="mono k">Music video</p>'
            '<h3>Freedom Belongs to Everyone</h3><p>' + FREEDOM_WHY + '</p><div class="row"><a class="btn red" href="' + FREEDOM
            + '" rel="noopener" target="_blank">Watch on YouTube ↗</a></div></div></article>'
            '<article class="film panel" id="film-why-didnt-you-call"><div><p class="mono k">Music video</p>'
            '<h3>Why Didn’t You Call</h3><p>Released for Grief Awareness Week. ' + WDYC_WHY + '</p><div class="row"><a class="btn red" href="' + WDYC
            + '" rel="noopener" target="_blank">Watch on YouTube ↗</a></div></div></article>' + first, 'films')
    last = f.index('</article>', f.index('id="film-the-heart-wakes"')) + len('</article>')
    f = f[:last] + GATE + f[last:]
    write('GhostHeart_Videos.html', f)
f = read('GhostHeart_Videos.html')
assert f.count('id="film-why-didnt-you-call"') == 1 and f.count('id="film-freedom-belongs-to-everyone"') == 1 and GATE in f

# ---------- Wake the Heart weeks (site.js) ----------
JS = 'assets/wake-v3/site.js'
js = read(JS)
old5 = '{nm:"Freedom Belongs to Everyone",up:"2026-12-06",a:"2026-12-07",b:"2026-12-13"}'
new5 = '{nm:"Freedom Belongs to Everyone",up:"2026-12-06",at:"' + FREEDOM_AT + '",a:"2026-12-07",b:"2026-12-13"}'
if old5 in js:
    js = sub(js, old5, new5, 'week 5 time')
old_next = '\'Next week opens <b class="red">Sunday, \'+short(nx.up)+\'</b>, at 7 PM Central\''
new_next = ('\'Next week opens <b class="red">Sunday, \'+short(nx.up)+\'</b>, at \'+(function(h){h=+h;return (h%12||12)+(h<12?" AM":" PM")})'
            '((nx.at||"x 19:00").split(" ")[1].split(":")[0])+\' Central\'')
if old_next in js:
    js = sub(js, old_next, new_next, 'next week line')
write(JS, js)
assert new5 in js and new_next in js and js.count('{nm:') == 24
assert NAME.lower() not in js.lower() and SLUG not in js.lower()

print('Week 4 (Why Didn’t You Call) is the home default with its video; Week 5 (Freedom) takes over Sun Dec 6, 10 AM Central; '
      'both on the Vault, Music and Films; Freedom mugs and the veterans tribute card on Merch.')
