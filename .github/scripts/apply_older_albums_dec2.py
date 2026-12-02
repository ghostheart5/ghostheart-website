"""Dom, Dec 2 2026: "ADD AWAKENING AND YOUR NOT GOD AUDIO IF THEY ARE PUBLIC ON YOUTUBE" and
"THAT ISNT PART OF THE CAMPAIGN".

The Vault gets two albums after The Heart Wakes, kept apart from the campaign: Awakening and
You're Not God, audio only, from assets/music/preview. Only songs public on YouTube on Dec 2 are
listed; Papa Didn't Raise No Fool's full song is not, so it stays off. Nothing else changes: the
rest of the site still keeps older songs off (Dom, Nov 8).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MARK = '/* OLDER ALBUMS IN THE VAULT (Dom, Dec 2, 2026) */'
ANCHOR = 'm:["love"]}]}];\nvar MOODS='
ALBUMS = '''m:["love"]}]},
 ''' + MARK + '''
 {id:"awakening",title:"Awakening",cls:"c2",img:"/assets/images/web-v2/awakening-640-v1.webp",desc:"GhostHeart’s first album, from before Wake the Heart.",tracks:[
  {f:"awakening-01-cruel",t:"Cruel",why:"Why the world is getting so cruel.",m:[]},
  {f:"awakening-02-im-not-staying-silent",t:"I’m Not",why:"When the labels they give you aren’t true.",m:[]},
  {f:"awakening-04-she-got-to-me",t:"She Got to Me",why:"",m:["love"]},
  {f:"awakening-05-this-is-ghostheart",t:"This Is GhostHeart",why:"The story behind the songs.",m:[]},
  {f:"awakening-06-ghosthearts-oath",t:"GhostHeart’s Oath",why:"The promise to protect the light in others.",m:[]},
  {f:"awakening-07-you-can-be-ghostheart-too",t:"You Can Be GhostHeart Too",why:"There is a place for you here.",m:[]},
  {f:"awakening-08-one-heart-many-voices",t:"One Heart, Many Voices",why:"Why we need to stop walking alone.",m:[]}]},
 {id:"youre-not-god",title:"You’re Not God",cls:"c3",img:"/assets/releases/i-wont-pretend-cover.jpg",desc:"Three songs from before Wake the Heart.",tracks:[
  {f:"youre-not-god-01-i-wont-pretend",t:"I Won’t Pretend to Speak for You",why:"What fifty years of love can tell us that appearances cannot.",m:["love"]},
  {f:"youre-not-god-02-hey-preacher-man",t:"Hey Preacher Man",why:"An answer to the judgment that tried to define a life from the outside.",m:[]},
  {f:"youre-not-god-03-that-aint-holy",t:"That Ain’t Holy",why:"Mercy should not check your pockets at the door.",m:[]}]}];
var MOODS='''
OLD_COUNT = '" songs")+" on The Heart Wakes so far"+'
NEW_COUNT = '" songs")+" in the Vault"+'


def main():
    path = ROOT / 'index.html'
    s = path.read_text(encoding='utf-8')
    if MARK not in s:
        assert s.count(ANCHOR) == 1, 'ALBUMS anchor'
        s = s.replace(ANCHOR, ALBUMS, 1)
        assert s.count(OLD_COUNT) == 1, 'count line'
        s = s.replace(OLD_COUNT, NEW_COUNT, 1)
        path.write_text(s, encoding='utf-8')
    for f in ('awakening-01-cruel', 'awakening-02-im-not-staying-silent', 'awakening-04-she-got-to-me',
              'awakening-05-this-is-ghostheart', 'awakening-06-ghosthearts-oath',
              'awakening-07-you-can-be-ghostheart-too', 'awakening-08-one-heart-many-voices',
              'youre-not-god-01-i-wont-pretend', 'youre-not-god-02-hey-preacher-man',
              'youre-not-god-03-that-aint-holy'):
        assert f'f:"{f}"' in s and (ROOT / f'assets/music/preview/{f}.mp3').is_file(), f
    assert 'papa' not in s.lower().split('var albums=')[1][:6000]
    for img in ('assets/images/web-v2/awakening-640-v1.webp', 'assets/releases/i-wont-pretend-cover.jpg'):
        assert (ROOT / img).is_file(), img
    print('Vault: Awakening (7 songs) and You’re Not God (3 songs) added after The Heart Wakes, audio only.')


main()
