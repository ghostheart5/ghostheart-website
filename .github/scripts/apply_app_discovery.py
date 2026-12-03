#!/usr/bin/env python3
"""Update the intermediate Projects content before the final Portfolio view is rendered."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
REPLACEMENTS = json.loads(r'''{"GhostHeart_Projects.html":[["Features, screenshots &amp; walkthrough","See features and real app screens"],["Axiomara.","Axiomara."],["A tool for the next move. Available on Google Play.","Daily planner for tasks, goals and habits. Available on Google Play."],["Ask what to do next, make the step smaller, or compare paths before you decide.","Create tasks, consider your available time and energy, and review what you want to do next."],["<article class=\"np-build soon\">\n      <div>\n        <span class=\"np-state\">In testing</span>\n        <h2>Deal Vector.</h2>","<article class=\"np-build done\" id=\"deal-vector\">\n      <div>\n        <span class=\"np-state\">Available now</span>\n        <h2>Deal Vector.</h2>"],["An Android calculator for knowing what is left after the costs, before you commit to a resale deal.","A resale profit calculator for thrift shoppers, collectors and marketplace sellers."],["Enter your expected sale price, what you paid and shipping. Offline USD estimates, before selling fees.","Estimate what you might keep after purchase cost, shipping, packing, purchase tax and selling fees you enter. Works offline in USD; it does not look up marketplace fee rates."],["See Deal Vector &amp; real app walkthroughs","Explore Deal Vector and try a sample calculation"],["Public release and availability are still pending. No download is offered yet.","$2.99 one-time purchase on Google Play."],["<a href=\"/apps/deal-vector/\" class=\"nw-btn ghost\">Explore Deal Vector and try a sample calculation</a>","<div class=\"np-row\"><a class=\"nw-btn\" href=\"https://play.google.com/store/apps/details?id=com.ghostheart.flipmath\" rel=\"noopener\" target=\"_blank\">Get Deal Vector on Google Play ↗</a><a class=\"nw-btn ghost\" href=\"/apps/deal-vector/\">Explore Deal Vector and try a sample calculation</a></div>"]]}''')
for relative, pairs in REPLACEMENTS.items():
    path = ROOT / relative
    text = path.read_text(encoding='utf-8')
    for old, new in pairs:
        if old == new or new in text:
            continue
        assert old in text, f'{relative}: app discovery anchor changed {old[:100]}'
        text = text.replace(old, new)
    path.write_text(text, encoding='utf-8')
print('Updated intermediate Projects copy for Axiomara and Deal Vector.')
