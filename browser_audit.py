import os
import pathlib
import sys
import urllib.request
from urllib.parse import urlsplit
from xml.etree import ElementTree

from playwright.sync_api import sync_playwright

base = "http://127.0.0.1:8000"
paths = [
    urlsplit(el.text).path
    for el in ElementTree.fromstring(
        urllib.request.urlopen(base + "/sitemap.xml").read()
    ).iter()
    if el.tag.endswith("loc") and el.text
] + ["/en/search/", "/ne/search/", "/admin/login/", "/admin/login/?language=ne"]
if os.getenv("PART"):
    paths = paths[int(os.environ["PART"]) :: 3]
sizes = {
    320: 568,
    360: 800,
    375: 812,
    390: 844,
    414: 896,
    768: 1024,
    820: 1180,
    1024: 768,
    1280: 800,
    1366: 768,
    1440: 1000,
    1920: 1080,
}
axe = os.environ.get("AXE")
if axe:
    sizes = {390: 844, 1440: 1000}
issues = set()
with sync_playwright() as pl:
    b = pl.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
    pg = b.new_page(bypass_csp=bool(axe))
    pg.set_default_timeout(8000)
    pg.on("pageerror", lambda e: issues.add(str(e)))
    pg.on(
        "response",
        lambda r: issues.add(str(r.status) + ":" + r.url) if r.status >= 400 else None,
    )
    pg.on("console", lambda e: issues.add(e.text[:180]) if e.type == "error" else None)
    checks = 0
    for path in paths:
        pg.goto(base + path)
        if axe:
            pg.add_script_tag(path=axe)
        pg.evaluate("document.fonts.ready")
        for w, h in sizes.items():
            pg.set_viewport_size({"width": w, "height": h})
            overflow = pg.evaluate("document.documentElement.scrollWidth-innerWidth")
            if overflow > 0:
                issues.add(f"{path} {w} overflow {overflow}")
            if axe:
                for v in pg.evaluate(
                    """async()=> (await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})).violations.map(v=>[v.id,v.nodes.slice(0,3).map(n=>n.target)])"""
                ):
                    issues.add(f"{path} {w} {v}")
            checks += 1
        if not axe:
            pg.evaluate("document.documentElement.style.fontSize='200%'")
            pg.set_viewport_size({"width": 390, "height": 844})
            if pg.evaluate("document.documentElement.scrollWidth>innerWidth"):
                issues.add(f"{path} 200% reflow")
            for frag in pg.evaluate(
                """[...document.querySelectorAll('a[href^="#"]')].filter(a=>a.hash&&!document.getElementById(a.hash.slice(1))).map(a=>a.hash)"""
            ):
                issues.add(f"{path} fragment {frag}")
        print(path, checks, len(issues), flush=True)
        pathlib.Path(sys.argv[1]).write_text("\n".join(sorted(issues)))
    b.close()
print(len(paths), checks, len(issues))
if issues:
    raise SystemExit(1)
