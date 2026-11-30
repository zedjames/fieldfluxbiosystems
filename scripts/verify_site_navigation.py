#!/usr/bin/env python3
"""Guard visible static discovery links on the principal public reading paths."""
from pathlib import Path
import re
ROOT = Path(__file__).resolve().parents[1]
PAGES = ["index.html","drtt.html","platform.html","products.html","science.html","definition-of-health.html","notebook.html","research.html","investors.html","about.html","contact.html","careers.html","ethics.html","understanding-health.html","measuring-biological-capacity.html","what-gives-a-measurement-its-physical-meaning.html","temporal-organization-of-biological-function.html","boundary-comes-first.html","living-boundary.html","make-the-signal-fail.html","making-of-an-observable.html","research-series-health-formally-defined.html","research-constitutive-continuation-capacity.html"]
PRIMARY = ["definition-of-health.html","science.html","drtt.html","platform.html","products.html","research.html","notebook.html","about.html","investors.html"]
QUICK = ["definition-of-health.html","science.html","drtt.html","notebook.html"]
def hrefs(s):
    return re.findall(r'<a[^>]*href="([^"]+)"', s)
for page in PAGES:
    html = (ROOT / page).read_text(encoding="utf-8")
    header = re.search(r'<header class="nav" data-ffx-discovery="1"[^>]*>([\s\S]*?)</header>', html)
    assert header, page
    h = header[1]
    for cls, expected in (("nav__links", PRIMARY), ("ffx-quick-links", QUICK)):
        m = re.search(r'<nav class="'+cls+r'"[^>]*>([\s\S]*?)</nav>', h)
        assert m and hrefs(m[1]) == expected, (page, cls)
    m = re.search(r'<nav class="ffx-mobile-nav__links"[^>]*>([\s\S]*?)</nav>', h)
    assert m and set(PRIMARY) <= set(hrefs(m[1])), page
    assert 'assets/css/site-navigation.css?v=1' in html, page
for target in PRIMARY:
    assert (ROOT / target).is_file(), target
for page in ("index.html", "platform.html", "products.html", "notebook.html"):
    assert 'class="ffx-discovery-callout"' in (ROOT/page).read_text(), page
print(f"PASS: canonical desktop navigation, mobile menu, and visible science shortcuts on {len(PAGES)} public pages")
