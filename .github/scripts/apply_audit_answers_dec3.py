#!/usr/bin/env python3
"""Dom's answers to the whole-site audit of Dec 3, 2026 (findings GH-04, GH-05, GH-06, GH-08).

GH-04  Weeks open on Sunday at 10 AM Central. Weeks after Dec 6 used to fall back to 7 PM. Weeks already
       opened keep the time they really opened at. "Sunday night" wording becomes "Sunday morning".
GH-08  Discord and Substack are removed from the public pages.
GH-06  One email list name everywhere: the Silver Thread. One promise everywhere: one welcome note to
       confirm it, nothing else planned.
GH-05  The privacy page now covers project requests sent from Work With GhostHeart.

Runs last, on the built pages. Safe to run again.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGES = ('index.html', '404.html', 'GhostHeart_Privacy.html', 'GhostHeart_Projects.html', 'GhostHeart_Quotes.html',
         'GhostHeart_Resources.html', 'GhostHeart_Story.html', 'GhostHeart_Version_Mission.html', 'GhostHeart_Videos.html',
         'apps/axiomara/index.html', 'apps/deal-vector/index.html', 'apps/deal-vector/privacy/index.html',
         'follow/index.html', 'here-to-help/index.html', 'journal/index.html', 'music/index.html', 'vault/index.html',
         'wake-the-heart/index.html', 'woman-behind-the-scenes/index.html')
GONE = re.compile(r'\s?<a\b[^>]*href="https://(?:discord\.gg|discord\.com|[a-z0-9-]+\.substack\.com)[^"]*"[^>]*>.*?</a>', re.S)
PROMISE = 'You get one welcome note to confirm it, nothing else is planned. Leave anytime.'

JS_EDITS = (
    ('(w.at||w.up+" 19:00")', '(w.at||w.up+(w.up>"2026-12-06"?" 10:00":" 19:00"))'),
    ('(nx.at||"x 19:00")', '(nx.at||(nx.up>"2026-12-06"?"x 10:00":"x 19:00"))'),
    ('They open one Sunday night at a time.', 'They open one Sunday morning at a time.'),
)
PRIVACY_EDITS = (
    ('This notice covers website visit analytics, blog comments, the email address',
     'This notice covers website visit analytics, blog comments, project requests, the email address'),
    ('<h2>Films and YouTube</h2>',
     '<h2 id="requests">Project requests</h2>\n'
     '<p>If you send a request from Work With GhostHeart, the form asks for your email address, the kind of help you want '
     'and what you want to build. Your name and timing are optional. The request is stored in GhostHeart’s Supabase project '
     'and is used only to reply to you about scope, cost and timing. It is not sold or added to the email list. '
     'Please do not include passwords or sensitive personal details.</p>\n'
     '<p>A project brief you make on that page stays in your browser. Nothing is sent until you press Send on the request form.</p>\n'
     '<p>To have a request removed, email <a href="mailto:signal@myghostheart.com">signal@myghostheart.com</a>.</p>\n'
     '<h2>Films and YouTube</h2>'),
    ('<p>Your email address is used to send GhostHeart updates such as new songs, films, stories, resources, and project news. '
     'You must confirm the subscription before messages are sent.</p>',
     '<p>Your email address is used to confirm your place on the Silver Thread and send one welcome note. Nothing else is planned. '
     'If that ever changes, any message will come from this same list and carry an unsubscribe link. '
     'You must confirm the subscription before messages are sent.</p>'),
    ('any GhostHeart Heartbeat email', 'any Silver Thread email'),
)
MISSION_EDITS = (
    ('<h2>Join the Heart<br/>Rebellion.</h2><p>New chapters, stories behind the music, confirmed Live announcements, and ways to '
     'take part—when there’s something ready to share.</p>',
     '<h2>Join the Silver<br/>Thread.</h2><p>Add your email to join the Silver Thread. ' + PROMISE + '</p>'),
)


def swap(text, edits, where):
    for old, new in edits:
        if new not in text:
            assert text.count(old) == 1, f'{where}: expected once: {old[:60]}'
            text = text.replace(old, new, 1)
    return text


def main():
    js_path = ROOT / 'assets/wake-v3/site.js'
    js_path.write_text(swap(js_path.read_text(encoding='utf-8'), JS_EDITS, 'site.js'), encoding='utf-8', newline='\n')

    removed = 0
    for relative in PAGES:
        path = ROOT / relative
        if not path.is_file():
            continue
        before = page = path.read_text(encoding='utf-8')
        page, n = GONE.subn('', page)
        removed += n
        page = page.replace('one Sunday night at a time', 'one Sunday morning at a time')
        if relative == 'GhostHeart_Privacy.html':
            page = swap(page, PRIVACY_EDITS, relative)
        if relative == 'GhostHeart_Version_Mission.html':
            page = swap(page, MISSION_EDITS, relative)
        low = page.lower()
        assert 'discord' not in low and 'substack' not in low, f'{relative} still names Discord or Substack'
        assert 'sunday night' not in low, f'{relative} still says Sunday night'
        if page != before:
            path.write_text(page, encoding='utf-8', newline='\n')
    for relative in PAGES:
        path = ROOT / relative
        if path.is_file():
            text = path.read_text(encoding='utf-8')
            assert 'GhostHeart Heartbeat' not in text and 'Heart<br/>Rebellion' not in text, relative
    print(f'Audit answers Dec 3: weeks open Sunday 10 AM, Discord and Substack off {len(PAGES)} pages '
          f'({removed} links this run), one email list name, privacy covers project requests.')


main()
