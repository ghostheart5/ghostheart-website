#!/usr/bin/env python3
"""The Vault, Dom, Dec 2, 2026, 6:16 PM Central:
"WHY DOES THE VAULT SAY OUT AS VIDEOS WHEN ALL THE SONGS LISTED HAVE VIDEOS ON YOUTUBE?"

Every song in the Vault's albums has a video on the GhostHeart YouTube channel (checked on the channel's
Videos tab, Dec 3, 2026 00:20 UTC). So:
1. Each album song gets a "Watch ↗" link to its video, next to "▶ Play".
2. The list under the albums is named for what it is, "Wake the Heart music videos", not "Out as videos".
3. The Vault's "Audio only" stamp becomes "Listen or watch".
Video ids are stored, and the page builds the address, so other checks that count watch links still hold.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / 'index.html'
MARK = '/* VAULT WATCH LINKS (Dom, Dec 2, 2026) */'
YT = {
    'the-heart-wakes': 'K3_cskmdgsA',
    'awakening-01-cruel': '9sbFgjM_SDE',
    'awakening-02-im-not-staying-silent': 'Fpc7ef0oQ5w',
    'awakening-04-she-got-to-me': 'wVmrZrCKLsU',
    'awakening-05-this-is-ghostheart': 'AOCRvtz92JM',
    'awakening-06-ghosthearts-oath': 'mBAsUNX3vHQ',
    'awakening-07-you-can-be-ghostheart-too': 'aaQftvUkpL8',
    'awakening-08-one-heart-many-voices': 'ORbkV2hMo1E',
    'youre-not-god-01-i-wont-pretend': 'z-FRCpG9vfw',
    'youre-not-god-02-hey-preacher-man': '2SEng4dmgUc',
    'youre-not-god-03-that-aint-holy': 'ptYn4vh6DCQ',
}

t = P.read_text(encoding='utf-8')
if MARK not in t:
    a = t.index('var ALBUMS=[')
    b = t.index('var MOODS=', a)
    albums = t[a:b]
    for f, vid in YT.items():
        key = '{f:"%s",' % f
        assert albums.count(key) == 1, f
        albums = albums.replace(key, '{f:"%s",yt:"%s",' % (f, vid))
    assert albums.count('{f:"') == len(YT), 'every Vault song has a video'
    t = t[:a] + albums + t[b:]

    old = '<span class="go">▶ Play</span></button></li>\'}).join("")'
    assert t.count(old) == 1, 'track row'
    t = t.replace(old, '<span class="go">▶ Play</span></button>\'+(t.yt?\'<a class="vw" href="https://www.youtube.com/watch?v=\'+t.yt+\'" target="_blank" rel="noopener" aria-label="Watch \'+esc(t.t)+\' on YouTube">Watch ↗</a>\':"")+\'</li>\'}).join("")')
    t = t.replace('var box=$("#albums");', MARK + '\nvar box=$("#albums");', 1)

    for o, n in [
        ('<h2 class="vh2" id="nv-vids-title">Out as videos</h2>', '<h2 class="vh2" id="nv-vids-title">Wake the Heart music videos</h2>'),
        ('<p class="nv-say">These play on YouTube.</p>', '<p class="nv-say">The campaign songs so far, newest last. Each one plays on YouTube.</p>'),
        ('<span class="stamp">Audio only</span>', '<span class="stamp">Listen or watch</span>'),
    ]:
        assert t.count(o) == 1, o
        t = t.replace(o, n)

    css = ('html body #v-vault #albums li:not([hidden]){display:flex;gap:8px;align-items:stretch}'
           'html body #v-vault #albums li>.trk{flex:1 1 auto;min-width:0}'
           'html body #v-vault #albums .vw{display:flex;align-items:center;flex:0 0 auto;font:400 15px/1 var(--nh-title);letter-spacing:.05em;'
           'text-transform:uppercase;color:var(--nh-white);border:2px solid var(--nh-red);padding:0 12px;text-decoration:none;white-space:nowrap}'
           'html body #v-vault #albums .vw:hover,html body #v-vault #albums .vw:focus-visible{background:var(--nh-red);color:#fff}'
           '@media (max-width:820px){html body #v-vault #albums .vw{padding:0 9px;font-size:13px}}\n')
    anchor = '/* out as videos */'
    assert t.count(anchor) == 1
    t = t.replace(anchor, '/* Vault watch links (Dom, Dec 2, 2026) */\n' + css + '/* Wake the Heart music videos */')

    P.write_text(t, encoding='utf-8')
    print('Vault: every album song links to its video; list renamed Wake the Heart music videos.')

t = P.read_text(encoding='utf-8')
assert MARK in t and 'Out as videos</h2>' not in t and 'Audio only' not in t
