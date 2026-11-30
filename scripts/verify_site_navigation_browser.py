#!/usr/bin/env python3
"""Check rendered navigation visibility, hit targets and layout on key pages."""
from pathlib import Path
import html
import json
import re
import shutil
import subprocess
import tempfile
ROOT = Path(__file__).resolve().parents[1]
CHROME = shutil.which("google-chrome") or shutil.which("google-chrome-stable") or shutil.which("chromium")
PROBE = r"""
<script>
(()=>{
 const header=document.querySelector('header[data-ffx-discovery]');
 const visible=e=>!!e&&getComputedStyle(e).visibility!=="hidden"&&getComputedStyle(e).display!=="none"&&e.getBoundingClientRect().width>0&&e.getBoundingClientRect().height>0;
 const targets=["definition-of-health.html","science.html","drtt.html","notebook.html"];
 const primary=header.querySelector(".nav__links"), quick=header.querySelector(".ffx-quick-links"), menu=header.querySelector(".ffx-mobile-nav");
 const nav=visible(primary)?primary:quick;
 const entries=targets.map(h=>{const a=nav.querySelector('a[href="'+h+'"]');const r=a.getBoundingClientRect();const hit=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return {h,visible:visible(a),inside:r.left>=0&&r.right<=innerWidth+1,hit:hit===a||a.contains(hit)}});
 const opened=visible(menu);if(opened) menu.querySelector("summary").click();
 const mobileLinks=targets.map(h=>visible(menu.querySelector('a[href="'+h+'"]')));
 const pre=document.createElement("pre");pre.id="nav-probe";pre.textContent=JSON.stringify({width:innerWidth,scroll:document.documentElement.scrollWidth,headerWidth:header.scrollWidth,primary:visible(primary),quick:visible(quick),entries,opened:opened&&menu.open,mobileLinks});document.body.appendChild(pre);
})();
</script>
"""
def run(page,width):
    tmp=ROOT/(".nav-probe-"+page)
    try:
        tmp.write_text((ROOT/page).read_text(encoding="utf-8").replace("</body>",PROBE+"</body>"),encoding="utf-8")
        # A fresh profile and a retry for incomplete headless dumps avoid
        # conflating browser startup/load failures with layout failures.
        for attempt in range(3):
            with tempfile.TemporaryDirectory(prefix="ffb-chrome-") as profile:
                proc=subprocess.run([CHROME,"--headless=new","--disable-gpu","--no-sandbox","--no-first-run","--disable-dev-shm-usage","--host-resolver-rules=MAP * ~NOTFOUND","--disable-background-networking",f"--user-data-dir={profile}","--virtual-time-budget=5000",f"--window-size={width},900","--dump-dom",tmp.as_uri()],capture_output=True,encoding="utf-8",errors="replace",timeout=35)
            match=re.search(r'<pre id="nav-probe">(.*?)</pre>',proc.stdout,re.DOTALL)
            if proc.returncode==0 and match:
                break
        assert proc.returncode==0 and match, (page,width,proc.stderr[-1000:],proc.stdout[-1000:])
        result=json.loads(html.unescape(match[1]))
        assert all(e["visible"] and e["inside"] and e["hit"] for e in result["entries"]), (page,width,result)
        assert result["headerWidth"]<=result["width"]+4, (page,width,result)
        if page=="drtt.html":
            assert result["scroll"]<=result["width"]+4, (page,width,result)
        if width<=1190:
            assert result["quick"] and result["opened"] and all(result["mobileLinks"]), (page,width,result)
        else:
            assert result["primary"], (page,width,result)
        print(page,width,"PASS")
    finally:
        tmp.unlink(missing_ok=True)
if __name__=="__main__":
    assert CHROME, "Chrome required for navigation browser QA"
    for page in ("index.html","drtt.html","platform.html","products.html","science.html","definition-of-health.html","notebook.html","investors.html"):
        for width in (430,1024,1440):
            run(page,width)
    run("index.html",1191)
    run("drtt.html",1191)
