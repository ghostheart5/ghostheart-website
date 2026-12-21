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

if __name__ == '__main__':
    if sys.argv[1] == '--probe':
        records = list(entries())
        assert records
        print('Verified public uploads:', len(records))
        for _, title, _, url in records:
            if '/shorts/' not in url:
                print(repr(title))
    elif sys.argv[1] == '--test':
        assert len(CHANNEL) == 24
    else:
        raise SystemExit('Setup pending')
