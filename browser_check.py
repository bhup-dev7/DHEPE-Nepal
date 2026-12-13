"""Run against the local development server after installing Playwright Chromium."""

import os
import urllib.request
from urllib.parse import urlsplit
from xml.etree import ElementTree

from playwright.sync_api import sync_playwright

base = "http://127.0.0.1:8000"
tree = ElementTree.fromstring(urllib.request.urlopen(base + "/sitemap.xml").read())
paths = [
    urlsplit(el.text).path for el in tree.iter() if el.tag.endswith("loc") and el.text
]
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
    page = browser.new_page()
    for width in (1440, 390, 768, 320):
        page.set_viewport_size({"width": width, "height": 980})
        for path in paths:
            response = page.goto(base + path)
            assert response and response.status == 200, path
            page.evaluate("document.fonts.ready")
            assert page.evaluate("document.body.scrollWidth<=innerWidth"), (width, path)
        print(width, len(paths))
    page.goto(base + "/en/")
    page.locator("#menu").click()
    page.locator("nav a").first.click()
    page.locator(".lang").click()
    assert page.url.endswith("/ne/conditions/")
    page.locator(".topics a").first.click()
    assert page.url.endswith("/ne/conditions/copd/")
    page.goto(base + "/en/")
    page.locator("input[name=q]").fill("copd")
    page.locator(".search button").click()
    page.get_by_text("Chronic obstructive pulmonary disease (COPD)").click()
    assert page.url.endswith("/en/conditions/copd/")
    browser.close()
