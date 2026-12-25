# Verification on 25 December 2026

Baseline 25 Django tests. Added test_upgrade, editorial_browser, browser_journeys and browser_audit. Updated the existing mobile browser script to operate the new menu, closed streaming file responses explicitly in tests and retained clinical test assertions. See the route and performance reports for measurements.

Use a disposable development instance. Never point the editing tests at a live database. Install requirements-dev and Playwright Chromium. Set CHROMIUM_PATH only when using a system browser.

    python manage.py check
    python manage.py makemigrations --check --dry-run
    python manage.py showmigrations
    python manage.py migrate --plan
    python manage.py test --verbosity 2
    python manage.py test hub.copd_browser hub.editorial_browser
    python -m ruff check .
    python -m ruff format --check .

With the local server on 127.0.0.1 port 8000, run browser_check.py, browser_journeys.py and browser_audit.py with Python. Pass the issue output filename as the first argument to browser_audit.py. Set the AXE environment variable to the absolute path of a locally installed axe.min.js for an additional audit. This dependency is only used in the test browser.

## Results

The final local review used Python 3.12.16, Django 6.1.4, SQLite and Chromium. The runners used disposable development data and isolated Django test databases. Baseline and final measurements are separate.

|Check|Observed result|
|---|---|
|System checks and migrations|No issues, 40 migrations applied including 0006–0012, no pending operations or model drift|
|Django test discovery|33 passed, including eight new regression tests. No failures or skips.|
|Explicit clinical and editorial browser suites|2 passed. Included 34 COPD routes at three widths in an isolated publication simulation, protected media, playback, staff photo handling and timed stories.|
|Static checks|Ruff lint and formatting passed, 69 files checked by the formatter. mypy passed for 44 sources. Static collection passed with 164 files.|
|Browser route check|90 surfaces × 5 widths, 450 successful page checks and navigation actions|
|Reflow and console|90 surfaces × 12 widths from 320 through 1920, plus 200% root text at 390. No horizontal page overflow, missing fragment, failed response or console error detected.|
|Accessibility|180 axe-core scans, zero violations for the selected WCAG A and AA tags. This cannot establish conformance.|
|Browser journeys|English and Nepali passed. Included filter history, keyboard operation, reduced motion, no JavaScript, unavailable images, device-local settings and mobile throttling.|
|Link checks|88 public pages and 34 staff previews, zero failed local targets. See ROUTE_VERIFICATION.|
|Final visual review|138 public renders at 390 × 844, 768 × 1024 and 1440 × 1000. No failed image, HTTP, console or overflow checks. Staff previews were checked separately.|
|Print|Ten blank worksheet PDFs with one page each, 26 single-page COPD papers and two two-page leaflet proofs. No private proofs in the screenshot archive.|

A failed staff import with the placeholder username now returns setup instructions and creates no accounts or editions. The updated command still checks staff status, edition permission and language eligibility. The clinical workflow tests retain their original assertions. Explicitly closing streamed test responses addresses file handle cleanup. Native Windows file locking was not tested.

The public screenshot archive is separate from the repository. Its Before folder includes the original homepage and representative routes. The After folder contains both languages, topic pages, audience pages, worksheets, institutional and resource examples, and dedicated footer views. Match the language prefix and width in the filenames. The public test site intentionally has no live clinical editions. No administrative or private draft views are included.

## Photography and IEC integration on 25 December 2026

The following results supersede the earlier counts for this pass. Tests used Python 3.12, Django 6.1, SQLite and local Chromium.

| Check | Result |
| --- | --- |
| Django system check, migration drift, migration list and plan | Passed, hub 0013 applied with no pending changes |
| Static collection | 170 registered files, no private source or rendered proof in static |
| Django default suite | 40 passed, including 7 new regression tests with synthetic fixtures |
| Separate COPD and editorial browser cases | 2 passed |
| Ruff and mypy | Lint passed, 76 files formatted, 50 source files checked |
| Public navigation | 90 routes × 5 widths, 450 successful page loads. English and Nepali journeys and mobile throttling passed |
| Public responsive audit | 90 routes × 12 widths, 1,080 checks. Additional 200% root text at 390px and local fragment checks passed |
| Automated accessibility | 180 public and 60 populated staff scans at 390 and 1440. No violations reported in the selected axe-core WCAG A and AA rules |
| Populated screenshots | 280 renders across 360×800, 390×844, 768×1024, 1440×1000 and 1920×1080 including staff interfaces |
| Reader sweep | 92 Nepali phone views across 55 panels, 20 guide pages, 10 outreach pages and 7 stories |
| COPD checks | 13 paper or warning records per language at desktop and phone widths, with working section associations |
| Files and print | All 13 downloadable originals matched their source SHA-256. All five print proofs produced four 842 × 595 point landscape pages, a single page image each, with no navigation text |
| Privacy | 310 anonymous image probes denied, 40 anonymous detail views denied, authorised equivalents loaded, no public manuscript, draft slugs absent from sitemap |
| Source reproducibility | Second fresh database reproduced 27 photographs and 20 educational entries, zero released. Repeat import skipped all 47 |
| Derivatives | 486 responsive renditions checked for aspect, scale and absence of EXIF and XMP. 128 document derivatives checked through the application |

No failed image, unexpected HTTP error, console exception or horizontal overflow was recorded in the final populated sweep. Expected access denials were tested separately. The additional portfolio includes reference checks for each of the 14 language and condition combinations, gallery keyboard navigation, hero controls, reader zoom and full screen. Browser observations do not establish clinical quality or human accessibility conformance.

The separately delivered private archive DHEPE-Private-Review-Screenshots.zip contains 438 screenshots. Folders cover Before, Public, Staff preview, Reader checks and Related lessons. Ten administrative screenshots were checked locally and excluded from the archive. The earlier Before view corresponds to 58f74f5. No private screenshots are tracked.
