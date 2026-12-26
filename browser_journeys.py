import os

from playwright.sync_api import sync_playwright

base = "http://127.0.0.1:8000"
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
    for lang in ("en", "ne"):
        root = f"{base}/{lang}/"
        pg = browser.new_page(
            viewport={"width": 360, "height": 800},
            has_touch=True,
            reduced_motion="reduce",
        )
        pg.set_default_timeout(7000)
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(root)
        logo_clip = pg.locator("header .header-brand video")
        assert not logo_clip.count()
        pg.emulate_media(reduced_motion="no-preference")
        pg.wait_for_function(
            """() => {
                const v = document.querySelector('header .header-brand video');
                return v?.loop && v.muted && v.playsInline && v.currentTime > 0;
            }"""
        )
        assert logo_clip.count() == 1
        pg.emulate_media(reduced_motion="reduce")
        logo_clip.wait_for(state="detached")
        assert pg.locator("header .header-brand img").is_visible()
        for _ in range(2):
            pg.locator("#menu").press("Enter")
            pg.locator("#nav summary").first.press("ArrowDown")
            pg.keyboard.press("Escape")
            assert pg.locator("#menu").get_attribute("aria-expanded") == "false"
            assert pg.locator("#menu:focus").count()
        pg.locator("#menu").tap()
        pg.locator("#nav summary").first.press("ArrowDown")
        pg.keyboard.press("Enter")
        pg.wait_for_url(root + "conditions/")
        pg.locator(".topics a").first.tap()
        pg.wait_for_url(root + "conditions/copd/")
        pg.locator(".journey a[href*='journey=family']").tap()
        pg.locator(".journey .next a").first.tap()
        pg.wait_for_url(root + "tools/family/")
        requests = []
        pg.on("request", lambda req: requests.append(req.url + str(req.post_data)))
        pg.locator("textarea").first.fill("unsent-test")
        pg.locator(".check input").first.check()
        assert not any("unsent-test" in r for r in requests)
        pg.once("dialog", lambda d: d.accept())
        pg.locator("#erase").click()
        pg.goto(root + "health-workers/")
        pg.locator("main a[href*='kind=handout']").click()
        pg.wait_for_selector(".view-switch")
        pg.locator(".sheet-launch").click()
        pg.locator("#library-filters select[name=condition]").select_option("copd")
        pg.locator("#library-filters button").click()
        pg.wait_for_url("**/library/?**condition=copd**")
        assert (
            pg.locator(".worksheet-prompt a")
            .get_attribute("href")
            .endswith("?condition=copd&download=text")
        )
        pg.go_back()
        assert "kind=handout" in pg.url
        pg.goto(root + "institutions/")
        pg.locator("main a[href*='type=collaboration']").click()
        assert pg.locator("main select").input_value() == "collaboration"
        pg.goto(root + "tools/visit/?condition=pneumonia")
        pg.locator(".lang").tap()
        assert "condition=pneumonia" in pg.url
        pg.goto(root + "accessibility/")
        pg.locator("main [data-open]").tap()
        pg.locator("#lite").check()
        pg.keyboard.press("Escape")
        requests.clear()
        pg.goto(root)
        assert not any("courtyard" in r or "communities" in r for r in requests)
        assert not pg.locator("picture.photo").count()
        active = pg.locator(".question:not([inert])")
        first_question = active.inner_text()
        pg.locator(".step-controls button").last.press("ArrowRight")
        assert active.inner_text() != first_question
        question = active.locator("p").inner_text()
        active.locator("a").click()
        assert question in pg.locator("main").inner_text()
        assert not errors, errors
        pg.close()
        page = browser.new_page(
            viewport={"width": 320, "height": 568}, java_script_enabled=False
        )
        page.route(
            "**/*",
            lambda r: (
                r.abort() if r.request.resource_type == "image" else r.continue_()
            ),
        )
        page.goto(root)
        assert page.locator("main .discover").is_visible()
        page.locator("main input[name=q]").fill("मधुमेह")
        page.locator("main .discover button").click()
        page.locator("main a[href$='type-2-diabetes/']").click()
        assert page.locator(".urgent").first.is_visible()
        assert page.locator("main a[href*='tools/visit/']").first.is_visible()
        page.close()
        print("Journey checks passed", lang, flush=True)
    page = browser.new_page(viewport={"width": 390, "height": 844})
    session = page.context.new_cdp_session(page)
    session.send("Network.enable")
    session.send(
        "Network.emulateNetworkConditions",
        {
            "offline": False,
            "latency": 250,
            "downloadThroughput": 80000,
            "uploadThroughput": 40000,
        },
    )
    page.goto(base + "/ne/", wait_until="domcontentloaded", timeout=30000)
    assert page.locator(".utility a[href*=urgent]").is_visible()
    assert page.locator(".intro input").is_enabled()
    print("Mobile throttling passed")
    browser.close()
