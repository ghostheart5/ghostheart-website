#!/usr/bin/env python3
"""Canonical complete build, including preservation of the previous featured recording."""
from pathlib import Path
import json, runpy, shutil
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[2]
shutil.copyfile(ROOT/'.github/gateway-inputs/build_journal.py',ROOT/'.github/scripts/build_journal.py')
source=ROOT/'.github/content/site-library.json'
if not source.exists():runpy.run_path(str(ROOT/'.github/scripts/finish_gateway.py'))
data=json.loads(source.read_text(encoding='utf-8'))
# This published recording lived outside .record-card in the old release spotlight.
ident='i-wont-pretend-to-speak-for-you'
if not any(r['id']==ident for r in data['recordings']):
 record='''<article class="record-card" data-track-count="1" id="i-wont-pretend-to-speak-for-you"><div class="cover"><a aria-label="Watch I Won’t Pretend to Speak for You" href="/GhostHeart_Videos.html#film-i-wont-pretend-to-speak-for-you"><img alt="I Won’t Pretend to Speak for You — GhostHeart release artwork" height="1080" src="/assets/releases/i-wont-pretend-cover.jpg" width="1920" loading="lazy"/></a></div><div class="record-copy"><div class="record-meta"><span>Recording</span><span>You’re Not God</span></div><h3 id="new-release-title">I Won’t Pretend to Speak for You</h3><p>One marriage began beneath a church-house light, surrounded by every blessing people could give. Two women began with trembling hands and borrowed flowers.</p><p>Fifty years later, this song asks what a lifetime of love can tell us that appearances cannot.</p><div class="record-actions"><a class="g-link" href="/GhostHeart_Videos.html#film-i-wont-pretend-to-speak-for-you">Watch the music video</a><a class="g-link" href="/albums/youre-not-god/lyrics.html">Read the lyrics</a></div><p>From <a href="/albums/youre-not-god/index.html">You’re Not God →</a></p></div></article>'''
 data['recordings'].insert(0,{'id':ident,'title':'I Won’t Pretend to Speak for You','tracks':1,'html':record,'source':'GhostHeart_Songs.html release-spotlight at 988283c66051f75f08aba5fac0abbfe235b5ff89'})
 source.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Regenerate old-name compatibility anchors after the app-label migration, not during it.
projects=ROOT/'GhostHeart_Projects.html'
doc=BeautifulSoup(projects.read_text(),'html.parser')
for alias in doc.select('.l-anchor-alias'):alias.decompose()
projects.write_text(str(doc),encoding='utf-8')
runpy.run_path(str(ROOT/'.github/scripts/finish_gateway.py'))
soup=BeautifulSoup((ROOT/'GhostHeart_Songs.html').read_text(),'html.parser')
assert soup.select_one('#i-wont-pretend-to-speak-for-you.record-card h3'),'Featured recording must remain accessible'
assert {r['id'] for r in data['recordings']} <= {r['id'] for r in soup.select('.record-card')}
status=ROOT/'.github/GATEWAY_STATUS.md'
status.write_text(status.read_text().replace('Build command: python3 .github/scripts/finish_gateway.py.','Build command: python3 .github/scripts/build_site.py.'),encoding='utf-8')
print('Complete build preserved the earlier featured recording as well as the archive.')
runpy.run_path(str(ROOT/'.github/scripts/build_reviewed_site.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_share_meta.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_merch_links.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_easy_signup.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_lives_only.py'),run_name='__main__')
runpy.run_path(str(ROOT/'.github/scripts/apply_single_home.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_one_signup.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_clear_names.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_live_schedule.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_check_back_in.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_pre_live_fixes.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_audit_leftovers.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_campaign_name.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_one_song_home.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_wake_v3.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_audit_nov6.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_no_awakening.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_week1_songs_only.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_week1_premiere.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_veterans_home.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_protector_home.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_week2_home.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_week3_home.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_week4_home.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_kitchen_headline.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_no_veterans_home.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_new_home.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_new_ghostheart.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_new_vault.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_new_live.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_new_merch.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_new_pages.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_social_links.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_grade_fixes.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_commercial_launch.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_size_caps.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_google_analytics.py'),run_name='__main__')
# Commercial quality updates the analytics disclosure, so it must follow the analytics generator.
runpy.run_path(str(ROOT/'.github/scripts/apply_commercial_quality.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_merch_dec2.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_week5_home.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_home_vault_dec2.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_older_albums_dec2.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_app_discovery.py'))
# Dom, Dec 2 2026: Work with GhostHeart is hiring only, Projects is the Portfolio, app pages wear the site look.
runpy.run_path(str(ROOT/'.github/scripts/apply_portfolio_dec2.py'))
# Home: today's line on top, Why Didn't You Call cover, New section (Dom, Dec 2, 5:20 PM).
runpy.run_path(str(ROOT/'.github/scripts/apply_home_new_dec2.py'))
# Home: Dom's new Protector picture in the creator section (Dom, Dec 3, 8:53 PM).
runpy.run_path(str(ROOT/'.github/scripts/apply_home_protector_dec3.py'))
# The Vault: every album song links to its video (Dom, Dec 2, 2026).
runpy.run_path(str(ROOT/'.github/scripts/apply_vault_watch_dec2.py'))
# Whole-site audit, Dec 3, 2026: the Heart Dial only offers time choices that have picks.
runpy.run_path(str(ROOT/'.github/scripts/apply_audit_dec3.py'))
# Dom's answers to that audit: Sunday 10 AM weeks, no Discord or Substack, one email list name, privacy for requests.
runpy.run_path(str(ROOT/'.github/scripts/apply_audit_answers_dec3.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_void_meta.py'))
runpy.run_path(str(ROOT/'.github/scripts/build_sitemap.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_sitemap_dates.py'))

runpy.run_path(str(ROOT/'.github/scripts/apply_protector_design.py'),run_name='__main__')
# Dom's approved steel redesign, Dec 8, 2026: 20 pages, each approved one by one. Runs last so nothing rewrites them.
runpy.run_path(str(ROOT/'.github/scripts/apply_redesign_dec8.py'))
# Showcase, Dec 9, 2026: five working builds for LinkedIn under /showcase/ (Dom: "yes" to a draft pull request).
runpy.run_path(str(ROOT/'.github/scripts/apply_showcase_dec9.py'))
runpy.run_path(str(ROOT/'.github/scripts/build_sitemap.py'))
runpy.run_path(str(ROOT/'.github/scripts/apply_sitemap_dates.py'))
