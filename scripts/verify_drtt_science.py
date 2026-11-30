#!/usr/bin/env python3
"""Validate DRTT public scientific presentation, discovery and scope."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import json
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PAGE = "drtt.html"
ORIGIN = "https://fieldfluxbiosystems.com/"
SECTIONS = {"health", "boundary", "optics", "observables", "inference", "evidence", "research"}
INBOUND = ["index.html","platform.html","products.html","science.html","definition-of-health.html","notebook.html","research.html","investors.html"]
class Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.hrefs, self.canonical = [], [], []
        self.h1 = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"): self.ids.append(a["id"])
        if tag == "h1": self.h1 += 1
        if tag == "a" and a.get("href"): self.hrefs.append(a["href"])
        if tag == "link" and a.get("rel") == "canonical": self.canonical.append(a.get("href"))
        if tag == "link" and a.get("rel") == "stylesheet":
            assert (ROOT / urlsplit(a["href"]).path).is_file(), "Missing stylesheet"

def main():
    html = (ROOT / PAGE).read_text(encoding="utf-8")
    scan = Scan()
    scan.feed(html)
    assert scan.h1 == 1 and len(scan.ids) == len(set(scan.ids))
    assert SECTIONS <= set(scan.ids)
    assert scan.canonical == [ORIGIN + PAGE]
    assert all("#"+s in scan.hrefs for s in SECTIONS)
    for href in scan.hrefs:
        p = urlsplit(href)
        if p.scheme or p.netloc: continue
        if not p.path:
            assert p.fragment in scan.ids, href
        else:
            assert (ROOT / p.path).is_file(), href
    for path in INBOUND:
        assert 'href="drtt.html"' in (ROOT/path).read_text(encoding="utf-8"), path
    schema = json.loads(re.search(r'<script type="application/ld\+json">([\s\S]*?)</script>', html)[1])
    assert schema["url"] == ORIGIN + PAGE
    assert 'href="definition-of-health.html"' in html and '<math ' in html
    assert "Internal research and alpha testing" in html and "Closed beta target Q2 2027" in html
    assert "remain objectives" in html
    assert "clinically validated Health measurement or diagnostic system" in html
    platform = (ROOT/"platform.html").read_text(encoding="utf-8")
    assert "Internal alpha testing" in platform and "research-grade instrument" not in platform
    urls = [x.text for x in ET.parse(ROOT/"sitemap.xml").getroot().iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    assert urls.count(ORIGIN+PAGE) == 1
    css = (ROOT/"assets/css/drtt-science.css").read_text(encoding="utf-8")
    assert css.count("{") == css.count("}") and "@media(max-width:520px)" in css
    print("PASS: DRTT scientific sections, Health definition, research scope, links, metadata and sitemap")

if __name__ == "__main__":
    main()
