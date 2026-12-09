#!/usr/bin/env python3
"""Verify the owner-approved public routes after the complete site build."""

from collections import Counter
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]


def page(path):
    return BeautifulSoup((ROOT / path).read_text(encoding="utf-8"), "html.parser")


nav = ["Home", "Music", "Enter My World", "Work with GhostHeart", "Merch"]  # renamed 2026-11-01 (owner yes)
# Owner request 2026-10-31: The Awakening lives under Enter My World; Stay Connected left the menu.
# Site audit 2026-11-01 (apply_clear_names.py): one name per place; Merch stays in the top bar only.
# Dom, Nov 8 2026: The Awakening is retired; its "Before the Heart Wakes" page forwards to Music (apply_no_awakening.py).
# Dom, Nov 26 2026 (site grade fixes, apply_grade_fixes.py): Lives are off the site and the empty Blog left the menus.
# Dom, Dec 2 2026: Projects is now the Portfolio (apply_portfolio_dec2.py).
explore = {"Behind the Scars", "The Woman Behind the Scenes", "The Vault", "Portfolio"}
checks = 0
refreshed = 0
for path in ROOT.rglob("*.html"):
    if ".git" in path.parts or ".github" in path.parts:
        continue
    soup = page(path.relative_to(ROOT))
    current = soup.select_one('header.gh-top nav[aria-label="Main"]')
    if current:
        assert [link.get_text(" ", strip=True) for link in current.select("a")] == [
            "Home", "GhostHeart", "The Vault", "Work with GhostHeart", "Portfolio", "Merch", "Find Support"
        ], path
        assert soup.select_one('.gh-footer a[href="/GhostHeart_Privacy.html"]'), path
        refreshed += 1
    primary = soup.select_one('header.ghx-header nav[aria-label="Main navigation"]')
    if primary:
        actual = [link.get_text(" ", strip=True) for link in primary.select("a")]
        assert actual == nav, (path, actual)
        toggle = soup.select_one('header.ghx-header button[aria-controls="gateway-menu"]')
        assert toggle and toggle.get_text(" ", strip=True).startswith("Explore")
        assert toggle.get("aria-expanded") == "false"
        assert soup.select_one('header.ghx-header a.ghx-help-link').get_text(" ", strip=True) == "Find Support"
        menu = soup.select_one('header.ghx-header nav#gateway-menu')
        assert menu and {a.get_text(" ", strip=True) for a in menu.select("a")} == explore
        styles = [a.get("href", "") for a in soup.select('link[rel="stylesheet"]')]
        # Nov 21 2026: the size caps sheet is linked last on every page (apply_size_caps.py); the page's own last sheet comes just before it.
        assert styles and styles[-1] == '/assets/shared/size-caps.css', path
        styles = styles[:-1]
        relative = path.relative_to(ROOT).as_posix()
        if relative == 'GhostHeart_Story.html':
            assert styles[-3:] == ['/assets/loud/loud.css', '/assets/shared/compact-readings.css', '/assets/story/story-bottom-compact.css'], path
        elif relative.startswith('passages/'):
            assert styles[-2:] == ['/assets/loud/loud.css', '/assets/shared/compact-readings.css'], path
        else:
            assert styles and (styles[-1].endswith('/assets/shared/review-theme.css') or styles[-1] in ('/assets/loud/loud.css', '/assets/loud/loud-skin.css')), path
        checks += 1
# Wake the Heart site (Dom, Nov 6 2026): 13 main pages left the old shell; their checks are in test_wake_v3.py.
# Dom, Nov 8 2026: the old Wake the Heart Week post forwards to the Notebook (apply_week1_songs_only.py), one fewer.
# Dom, Nov 8 2026: the old Awakening page now forwards to Music (apply_no_awakening.py), one fewer.
# Dom, Nov 8 2026: older songs are off the site; their song notes, Passages and album pages now forward (apply_week1_songs_only.py).
# Dom, Dec 8 2026: 17 of the refreshed pages took the approved steel redesign; their checks are in test_redesign_dec8.py.
assert checks >= 14 and refreshed == 1, (checks, refreshed)

missing_page = page("404.html")
for element in missing_page.select("[href], [src]"):
    for name in ("href", "src"):
        url = element.get(name)
        if url and not url.startswith(("https://", "http://", "#")):
            assert url.startswith("/"), (name, url)
assert not page("GhostHeart_Privacy.html").select("script:not([src])")

story = page("GhostHeart_Story.html")
assert story.select_one("h1")
assert story.select_one('#behind-the-scars')
assert story.select_one('h1').get_text(' ', strip=True).lower().rstrip('.') == 'enter my world'  # Dec 8 redesign: capitals
assert page('GhostHeart_Angel.html').select_one('a[href="/woman-behind-the-scenes/"]')
assert story.select_one('a[href*="GhostHeart_Resources.html"]')
assert (ROOT / "journal/how-we-got-here-archive.html").is_file()

# Owner 2026-11-02 ("fix the bigger jobs now"): Music is the one home for the 11 songs; /albums/ forwards there.
music = page("music/index.html")
# Dom, Nov 8 2026: "no other song should be listed": Music lists only The Heart Wakes songs (apply_week1_songs_only.py).
assert len(music.select('[id^="song-"]')) == 0  # Dec 8 redesign: the approved Music page has its own song list
assert page("albums/index.html").select_one('meta[http-equiv="refresh"]')["content"] == "0; url=/music/"
audio = list((ROOT / "assets/music/preview").glob("*.mp3"))
assert len(audio) == 11 and all(track.stat().st_size > 1_000_000 for track in audio)
assert max(track.stat().st_size for track in audio) < 100_000_000

# Owner decision 2026-11-01: readings are off the site; the My Promise text is kept in .github/content only.
assert not (ROOT / "live/my-promise.html").exists()
assert (ROOT / ".github/content/my-promise.txt").exists()

projects = page("GhostHeart_Projects.html")
assert projects.select_one("#axiomara")
assert projects.select_one('a[href*="play.google.com/store/apps/details?id=com.ghostheart5.chronospark"]')
assert projects.select_one('a[href*="play.google.com/store/apps/details?id=com.ghostheart.flipmath"]')
assert page("apps/deal-vector/index.html").select_one('a[href*="play.google.com/store/apps/details?id=com.ghostheart.flipmath"]')

resources = page("GhostHeart_Resources.html")
baseline = json.loads((ROOT / ".github/reviewed-inputs/resources-baseline.json").read_text(encoding="utf-8"))
# Wake the Heart site (Dom, Nov 6 2026): new look, same 16 resources with the same links and categories.
# Dom, Dec 8 2026 (steel redesign): the same 16 resources and links, as cards; test_redesign_dec8.py checks every link.
found = {a.get("href", "") for a in resources.select("main a[href]")}
assert len(baseline["cards"]) == 16 and all(link in found for card in baseline["cards"].values() for link in card["links"])

posts = json.loads((ROOT / ".github/content/journal.json").read_text(encoding="utf-8"))
assert len(posts) == 6
for slug in ("ghosthearts-oath", "this-is-ghostheart", "youre-not-god"):
    article = page(f"journal/{slug}.html")
    # Dom, Nov 8 2026: older songs are off the site; these song notes forward to the Blog (apply_week1_songs_only.py).
    assert article.select_one('meta[http-equiv="refresh"]')["content"] == "0; url=/journal/", slug

urls = [loc.text for loc in ET.parse(ROOT / "sitemap.xml").iter()
        if loc.tag.endswith("}loc")]
assert len(urls) == len(set(urls)), "Duplicate sitemap URLs"
print(f"PASS reviewed site: {checks} original navigation shells and {refreshed} refreshed pages, 11 MP3s, My Promise unpublished, 16 resources, 6 Journal entries in the source; older song notes forward to the Blog")
