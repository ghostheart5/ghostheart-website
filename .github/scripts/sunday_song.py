"""Sunday's public GhostHeart music videos, in Chicago time."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import json, re, sys, time
from pathlib import Path
from urllib.request import urlopen, Request
from xml.etree import ElementTree as ET

CENTRAL = ZoneInfo('America/Chicago')
CHANNEL = 'UC2BTinuJ9eKa-7RtHK5tR6w'
URL = 'https://www.youtube.com/feeds/videos.xml?channel_id=' + CHANNEL

def fetch(url):
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={'User-Agent':'GhostHeartStudios-Website/1.0'}), timeout=15) as response:
                return response.read(3000000)
        except OSError:
            if attempt == 2:
                raise
            time.sleep(3)

def entries():
    root = ET.fromstring(fetch(URL))
    if root.findtext('{*}channelId','').removeprefix('UC') != CHANNEL[2:]:
        raise ValueError('Wrong channel')
    for e in root.findall('{*}entry'):
        if e.findtext('{*}channelId') != CHANNEL:
            continue
        yield e.findtext('{*}videoId'), e.findtext('{*}title'), e.findtext('{*}published'), e.findtext('{*}link') or e.find('{*}link').get('href','')


def song_title(raw):
    if re.search(r'\b(shorts?|preview|teaser|trailer|part \d+|reaction|behind the scenes|clip|excerpt|countdown)\b|#shorts', raw, re.I):
        return None
    match = re.search(r'\bofficial (?:music )?video\b', raw, re.I)
    if not match:
        return None
    title = raw[:match.start()].strip(' |·—–-:([ ')
    title = re.sub(r'^GhostHeart\s*[|·—–:-]\s*|\s*[|·—–:-]\s*GhostHeart$', '', title, flags=re.I).strip()
    return title if 0 < len(title) <= 150 else None

def select(records, now, history):
    if now.weekday() != 6 or now.hour < 10:
        return None
    today = now.date().isoformat()
    if any(x['date'] >= today for x in history):
        return None
    known = {'xTg3u7pfwqc','LlNwjZnweAA','9OXkrmGihLk','drIAlxNMWTo','-ZtyZCxKBM8','z00btt9OHWg','l_ftyUginiA','XfF_B-_ZNxM'}
    known.update(x['id'] for x in history)
    found = {}
    for vid, raw, timestamp, url in records:
        if vid in known or not re.fullmatch(r'[\w-]{11}', vid, re.ASCII) or url != 'https://www.youtube.com/watch?v=' + vid:
            continue
        when = datetime.fromisoformat(timestamp.replace('Z','+00:00')).astimezone(CENTRAL)
        if when > now or when.date() != now.date():
            continue
        title = song_title(raw)
        if title:
            found[vid] = dict(id=vid,title=title,date=today)
    if len(found) > 1:
        raise ValueError('Multiple official releases. Keep the current song for owner review.')
    return next(iter(found.values()), None)

def confirm(item):
    # YouTube oEmbed must resolve the same song on the public GhostHeart channel.
    url = 'https://www.youtube.com/oembed?format=json&url=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3D' + item['id']
    info = json.loads(fetch(url))
    assert info.get('type') == 'video'
    assert info['author_url'].rstrip('/').lower() in ('https://www.youtube.com/@ghostheart-m95rtk','https://www.youtube.com/channel/'+CHANNEL.lower())
    assert song_title(info['title']) == item['title']

def test():
    now = datetime(2026,12,27,16,5,tzinfo=CENTRAL)
    vid = 'abc12345678'
    song = (vid,'New Song | GhostHeart (Official Music Video)','2026-12-27T22:00:00Z','https://www.youtube.com/watch?v='+vid)
    item = select([song], now, [])
    assert item == dict(id=vid,date='2026-12-27',title='New Song')
    assert song_title('Freedom Belongs to Everyone — GhostHeart (Official Music Video)') == 'Freedom Belongs to Everyone'
    assert not select([song], now.replace(hour=9), [])
    assert not select([song], now.replace(hour=15), [])
    assert not select([song], now+timedelta(days=1), [])
    assert not select([song], now+timedelta(days=7), [])
    assert not select([song], now, [item])
    assert not select([(*song[:3], 'https://www.youtube.com/shorts/'+vid)], now, [])
    assert not song_title('Preview | GhostHeart (Official Music Video)')
    assert not song_title('Human Hearts vs. Rigid Rules | Heart Before Law')
    try:
        select([song,('xyz12345678',*song[1:3],song[3].replace(vid,'xyz12345678'))],now,[])
    except ValueError:
        pass
    else:
        raise AssertionError('Ambiguous releases must not publish')

if __name__ == '__main__':
    if sys.argv[1] == '--test':
        test()
    elif sys.argv[1] == '--probe':
        records = list(entries())
        assert records, 'Empty official feed'
        print('Verified public uploads:', len(records))
        for vid, title, _, url in records:
            if '/watch?v=' in url and song_title(title):
                confirm(dict(id=vid, title=song_title(title)))
                print('Public video verified', vid)
                break
    else:
        path = Path(sys.argv[1])
        history = json.loads(path.read_text())
        now = datetime.now(CENTRAL)
        if now.weekday() != 6 or now.hour < 10 or any(x['date'] >= now.date().isoformat() for x in history):
            sys.exit(0)
        item = select(entries(), now, history)
        if item:
            confirm(item)
            history.append(item)
            path.write_text(json.dumps(history,ensure_ascii=False,indent=2)+'\n')
        elif now.hour == 23 and now.minute >= 30:
            raise SystemExit('No verified Sunday music video. Previous release retained. Check the title and visibility.')
        else:
            print('No confirmed release yet. Keeping the previous song.')
