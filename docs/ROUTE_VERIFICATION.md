# Route verification

Section photography: 18 page layouts per language at 390 and 1366 px, before and after on localhost plus a private local rendering. All three 72-case passes had no console errors or overflow. Checked keyboard slideshow, drawer and language links. Public routes do not show pending images.

Phase 3 scene removal: 36 anonymous browser layouts per pass (home, four audiences, both About pages, COPD and login in English and Nepali at 390 and 1366). Old image requests dropped from 36 to zero. Image decoding, page width and mobile menu Escape checks passed without console errors.

## HCAN private import — 2026-12-26

Fresh anonymous Chrome session: English and Nepali home, gallery, library, directory and seven condition pages at 360, 390, 768, 1366 and 1920 px (110 layout checks). No overflow, failed image decodes or console errors in the public sweep. Menu keyboard open/Escape and language switching passed. Admin redirected to login. All 27 photo URLs with and without preview and both review roots returned 404. Separate cookie-free requests for five private originals and ten bilingual guide paths also returned 404. These are denial checks, not release tests. Captures: screenshots/hcan/.

Use http://127.0.0.1:8000 with either /en/ or /ne/. Each relative path below is available under both prefixes. The sitemap also discovers additional public records. Search and staff sign-in are checked separately.

* /news/
* /events/
* /gallery/
* /videos/
* /
* /conditions/
* /library/
* /programmes/
* /facilities/
* /contact/
* /about/
* /about-hcan/
* /privacy/
* /terms/
* /accessibility/
* /disclaimer/
* /urgent-help/
* /mission/
* /approach/
* /methodology/
* /clinical-review/
* /editorial-policy/
* /patients/
* /caregivers/
* /health-workers/
* /institutions/
* /conditions/copd/
* /conditions/hypertension/
* /conditions/type-2-diabetes/
* /conditions/alcohol-related-liver-disease/
* /conditions/alcohol-dependence/
* /conditions/chronic-kidney-disease/
* /conditions/pneumonia/
* /tools/visit/
* /tools/family/
* /tools/discharge/
* /tools/care/
* /tools/teach/
* /programmes/after-discharge/
* /programmes/community-days/
* /programmes/family-health-action-plan/
* /programmes/patient-experience/
* /programmes/patient-navigation/
* /search/

The first post-change crawl followed 397 distinct local targets from 88 public paths and 217 from 34 authorised previews. These sets overlap. It checked same-site fragments and local static references, with no failed targets. The separate release simulation exercises 34 COPD public pages at 320, 390 and 1440. Empty states on the public test server are intentional.

Additional record-dependent paths include `library/<slug>/`, `news/<slug>/`, `events/<id>/` and `facilities/<id>/` under the language prefixes. Check the type of identifier in the current record link before using it. A matching live record is required. Public sign-in routes are /admin/login/ and /admin/login/?language=ne. No patient account is required. Admin views and /review/copd/ previews require staff permissions. The error template is shared by the error handlers.

For a quick local review, start with [English home](http://127.0.0.1:8000/en/), [Nepali home](http://127.0.0.1:8000/ne/), [English conditions](http://127.0.0.1:8000/en/conditions/), [Nepali COPD](http://127.0.0.1:8000/ne/conditions/copd/) and [the library](http://127.0.0.1:8000/en/library/).

## Additional private integration

The 90 existing public routes and sign-in views were rechecked. Staff-only routes mirror both language paths under /review/site/. Additional review coverage includes Home, condition directory, all seven conditions, 12 COPD papers plus warning sheet, Patients, Caregivers, Health workers, Institutions, About DHEPE, About HCAN, programme directory and detail, library and filters, reader, stories, gallery pages 1–3 and staff photograph and edition screens. The internal Django administration remains in English.

The reader uses /{language}/library/{slug}/ for released resources. Staff use /review/site/{language}/library/{slug}/. Images use /education/{edition}/{cover,page,thumb,panel}/{number}/ and a staff-only preview query for drafts. Originals use the existing /files/ and /review-file/ routes. The seven stories have no original file attachment. Draft access was checked independently of the menu.

## Phase 01 anonymous verification — 2026-12-26

With a fresh browser context and no administrator cookies, `/en/`, `/ne/`, `/en/gallery/`, `/ne/gallery/`, `/en/library/`, `/ne/library/`, `/en/conditions/`, `/ne/conditions/` and `/admin/` were opened against the local server. Public routes returned the existing public experience; gallery and library correctly showed no released HCAN records; `/admin/` redirected to the login form. The existing Playwright checks covered 90 sitemap/login paths at 1440, 1280, 768, 390 and 320 widths, plus bilingual keyboard/touch journeys and mobile throttling.

Phase 01 slideshow: Chromium private en/ne at 390 and 1366 px, five positions, keyboard, play and automatic advance. Inspected private/web-review/slide-before-ne-390.png, slide-after-ne-390.png and slide-after-en-1366.png. Both Django homepages returned 200 without a deck.
Phase 01 clean slideshow: inspected private/web-review/clean-en.png (1366) and clean-ne.png (390); autoplay and keyboard back passed, both public homepages HTTP 200.
Phase 01 local launch: 43 Django tests passed, browser_check 90 routes x 5 widths, browser_audit 1080 checks with zero issues, bilingual journeys and mobile throttling passed. Inspected private/launch-en.png and private/launch-ne.png. Anonymous requests: 27 photo URLs and 5 private PDF paths returned 404, admin redirected, both preview routes returned 404.
Phase 01: 44 tests passed. Anonymous checks of six conditions in two languages at two widths: 24 checks, no overflow. Inspected private/condition-en.png and private/condition-ne.png.
Phase 01 localhost: 45 tests passed. Compared private/launch-en.png and launch-ne.png with local-en.png and local-ne.png. Chromium confirmed five slides, gallery 12+12+3, condition and programme photos, search and library routes in both languages and exit to no slides. Windows launcher ticket consumed.
Phase 01: 45 tests passed. Reviewed private/footer-before-ne.png, footer-after-ne.png, news-en.png and news-ne.png. Anonymous desktop and mobile: bilingual links 200, autoplay, keyboard and touch swipe verified. Removed missing background reference; fresh check showed no resource failures.
Phase 01 local verification: 46 Django tests; 90 routes at 12 audit widths with zero issues; five-width browser check and both journeys passed. Public homepage 200. Staff route redirects; 27 private photo preview requests and 5 direct proof paths denied. Local screenshots private/public-check-en.png and private/public-check-ne.png.

## Phase 01 reference alignment — 2026-12-26

Fresh local renders of `/en/` and `/ne/` were inspected at 1366×900 and 390×844 alongside the rendered `private/web-review/en.html`. Conditions and homepage routes remained within the viewport at all audited widths. The mobile drawer Escape journey now closes and resets its trigger state. Screenshots: `screenshots/phase-01/reference-en-desktop.png`, `reference-en-mobile.png`, `django-en-desktop.png`, `django-en-mobile.png`, and `django-ne-mobile.png`.

## Phase 02 · Local verification · 2026-12-26

* Used the project's existing .venv and Chrome with Playwright against 127.0.0.1:8000. The local English and Nepali homepages, condition and resource directories, detail pages, worksheets, audience pages, programme and contact routes are active. No database updates were required.
* `manage.py check` reported zero issues. `makemigrations --check --dry-run` reported no changes. Ruff lint and formatting passed. All 50 Django tests passed, including four new regressions for visit prompts, photo eligibility and data saving, secondary subjects and language selection, and reader revision links.
* The 90-route browser audit covered 12 widths from 320 to 1920px (1,080 checks) plus 200% text reflow, fragment targets, failed requests, script and console errors. No findings. The independent 90-route five-width browser check also passed. The bilingual journeys covered keyboard navigation, mobile forms and back navigation, disabled scripts, worksheet privacy, language switching, data saving and network throttling.
* A local GET audit found 305 distinct working URLs across 88 pages. All 61 anonymous requests to protected paths returned 404, covering 27 photos with and without the preview flag, five guide proofs and both staff sites. The local gallery test decoded 27 unique photographs across pages of 12, 12 and 3 in each language, exercised the image viewer, checked all five slideshow frames, playback, reduced motion, exit and both language versions of worksheet downloads.
* The source dry run identified all 27 existing photos and 20 potential educational entries. In an isolated Django in-memory test, a temporary editor imported the 14 education sources as drafts with temporary storage. Playwright checked 27 views per language at four widths, including the 20 individual entries, filtering, cross-listing, section reading, zoom, page turns and the print set. All 216 checks passed, with zero public releases. The test server used separate connections to shared test memory after its standard shared connection failed during concurrent image requests.
* Inspected private evidence in `private/phase02/before/` and `private/phase02/after/`. The `compare-{en,ne}-{1366,768,390}.jpg` sheets place reference, signed local preview and public Django render side by side. Also inspected full homepage and internal route sheets, bilingual slide strips and the private `studio-en.jpg` and `studio-ne.jpg` reader comparisons. Corrected the old offline reference script compatibility and moved controls clear of faces on mobile. The screenshot directories contain 90 before and 110 after PNGs plus the comparison sheets.

### Phase 02 public photographs · 26 December 2026

* Checked ordinary signed-out English and Nepali pages on the running 127.0.0.1:8000 server, with no gallery ticket. The 26 released photographs all returned 200. All 60 direct-original, private preview, missing-file, staff and proof requests returned 404. A fresh browser found no broken images or console errors across 13 section routes in both languages at 1366px and 390px. Every photograph appeared outside the gallery as well. The gallery paginates 12, 12 and 2.
* The browser audit completed 1,080 viewport checks with no findings. The 450 route and viewport checks, mobile journeys, keyboard, reduced motion and throttled network checks passed. Django system and migration checks, both Ruff commands and 51 automated tests passed. An additional isolated browser test uploaded a JPEG from the admin, verified approval alone kept it private, published and withdrew it on both languages, and opened the illustrated resource form. The database test also covers WebP and multiple direct placements.
* Inspected `backups/public-sections-20261226-1916/before/home.jpg`, `after/home.jpg`, `after/gallery.jpg`, dashboard and mobile upload screenshots and `after/placement-report.jpg`. The clickable `public-photos.html` in that folder lists each photograph with the English and Nepali pages observed in the browser. The report reflects this run. The admin shows current records.

### Phase 02 · Three additional photographs · 26 December 2026

* Against the existing local Django server, checked 14 page paths in English and Nepali at 1366, 768 and 390 pixels. The signed-out gallery returned the same 29 unique photos in both languages, across pages of 12, 12 and 5. Verified each photograph also appears on a relevant section page. All 29 public image checks passed. All 66 requests for originals, preview images, missing media, review pages and proofs returned 404.
* At 320, 390, 768 and 1366 pixels in both languages, opened the gallery from its new anchor, checked localised alt text and credits, opened each new photo using Enter and arrow keys, closed with Escape, and checked the filters, sixth slide and diabetes link. No browser, HTTP or overflow errors. Inspected the full 29-photo desktop thumbnail sheet after adjusting portrait sizing. The site audit checked 90 routes across 12 widths with zero findings. Bilingual browser journeys and simulated mobile throttling passed.
* All 51 automated tests, Django system checks, migration drift and both Ruff checks passed. Compared all 25 database tables to the backup, finding only three additions to the photograph table and the corresponding SQLite sequence change. SQLite integrity and foreign keys passed.
* Evidence under `backups/three-photos-20261226-1934/` includes `before/home.jpg`, `before/gallery.jpg`, `after/gallery-checks.jpg`, `after/section-checks.jpg`, `after/thumbs-final.jpg`, the English and Nepali desktop and mobile slide captures, `after/photos.json`, `after/interactions.json`, `integrity.json` and the clickable `public-photos.html`.

### Phase 02 follow-up · Footer alignment · 26 December 2026

Playwright verified centered text and each wrapped row of links at 320, 390, 768 and 1366 pixels on both local homepages. Checked keyboard order, all ten localised policy destinations and unchanged text. No overflow, console or HTTP errors. Inspected `backups/footer-20261226-1951/{before,after}/overview.png`. Django checks, migration drift and Ruff checks passed. The database hash remained unchanged.

### Phase 02 follow-up · Full-width lower footer · 26 December 2026

Verified the lower footer against the browser center at 320, 390, 768, 1366 and 1440 pixels in both languages. The disclaimer, each link row and copyright were within one pixel of center. Keyboard order, ten policy destinations, direct footer links, unchanged text and console checks passed. Inspected `backups/footer-center-20261226-1959/{before,after}/footer.png` and the 320px view. Django checks, migration drift, Ruff lint, formatting and the database hash passed.

### Phase 02 follow-up · Animated header logo · 26 December 2026

Checked the public header on both languages with Playwright against localhost at 320, 360, 390, 768, 1024, 1221, 1280, 1351, 1366 and 1440 pixels. No overlap or horizontal overflow. Inspected `backups/header-logo-20261226-2006/{before,after}/headers.png` and the four `after/playing-*.png` captures. Checked muted inline playback, automatic stop, unchanged layout, home navigation by keyboard and touch, live motion settings and static fallback with reduced motion, data saving, blocked playback and disabled JavaScript. The 90-route audit passed 1,080 viewport checks, bilingual journeys and throttled mobile checks passed. Django system and migration checks, both Ruff checks and all 52 tests passed.

### Phase 02 follow-up · Continuous header logo · 26 December 2026

Checked two natural restarts per English and Nepali desktop and mobile session in Chromium. Each session requested the clip once before the motion toggle. Verified that changing the motion setting stops and restarts the single header clip, and that keyboard and touch still reach the right homepage. All six fallback checks passed. No browser errors. The logo bounds matched the previous version in 20 comparisons across ten widths. Inspected `backups/header-loop-20261226-2012/{before,after}/headers.png`, `join.png` and the playback and repeat screenshots. All 52 tests, Django checks, migration drift, Ruff checks, bilingual journeys and mobile throttling passed.

### Phase 02 follow-up · Footer logo · 26 December 2026

The installed JPEG hash matches the source. Verified 26 English and Nepali footer layouts at 13 widths from 320 to 1920 pixels. Both logos fit, the artwork remained visible, keyboard navigation reached the HCAN page and homepage, and the header retained its muted looping clip. Checked all ten policy destinations, lower footer alignment and browser errors. Inspected the bilingual desktop and mobile captures and small logo comparisons in `backups/footer-logo-20261226-2020/{before,after}/`. Django checks, migration drift, Ruff and all 52 tests passed.
