# Redesign record

## Phase 3 — section photography

Placed the seven gallery-only scenes and three COPD lesson images in related sections using hub/exhibit.py, hub/templates/page.html and hub/static/field.css. Added publication and withdrawal coverage in hub/test_assets.py. The private local layout review uses all 27 unique photographs outside the gallery per language. Inspected desktop Home, mobile Conditions and Institutions in private/web-review. Django suite: 43 passed. Checks, migration drift and Ruff passed.

## HCAN phase 3 follow-up — remove generated scenes

Removed nine WebP variants of the courtyard, community, family and COPD walking scenes, plus family.html and panorama.html. Updated home, page, inside, error, audience_art, COPD main and leaflet templates, editorial.css, staff.css, site.js, tests.py and test_assets.py. Preserved the photo workflow, diagrams and logos. Django checks, migration drift, Ruff lint and format and 42 tests passed. Reviewed home, COPD and login comparisons in screenshots/no-ai/{before,after}. No new publication decisions.

Numbers refer to the supplied brief. Screenshot folders refer to the separate review pack. Earlier captures form the before comparison for subsequent iterations. See ROUTE_VERIFICATION, TEST_RESULTS and REMAINING_LIMITATIONS for cross-phase findings.

01. Audited views, templates, models, migrations, roles, media, tests and existing project notes. Added AGENTS.md and IMPLEMENTATION_GAPS.md. Check, migration drift, Ruff lint and format passed. 25 tests passed. browser_check.py passed 360 combinations. 01 contains seven representative surfaces in both languages at 390, 768 and 1440. Baseline includes protected previews with a disposable staff session. No production data.
02. No separate Phase 02 supplied. Reviewed the requested sources for later design and interaction decisions. See REFERENCE_ANALYSIS and INTERACTION_REFERENCES. No interface change.
03. Integrated tokens in static/system.css, local Anek, page and error shells, ui partials and DESIGN_SYSTEM. 28 browser renders (03), EN and NE at 390 and 1440, no overflow or console errors. Subsequent components use these styles in their own pages.
04. Photograph, photography.py, private import, roles, admin, migration 0006 and ui/picture. Draft, duplicate, responsive sizes, privacy, consent withdrawal and expiry tests passed. 04 records eight admin and public renders. Real photo integration remains pending release evidence. See IMAGE_INVENTORY.

05. Recomposed home.html and editorial.css around task links in catalog.py, stable search, optional scheduled hero controls, audience routes, approved resources, worksheets, community scenes, proposals, institutional and feedback links. 05a and 05b compare image framing and mobile actions. Six-width bilingual review, then adjusted the community transition (05). No verified impact statistics or photos added.

06. Rebuilt page, navigation, footer, editorial.css and site.js. Public utility, mega-menus, mobile dialog, focus, Escape, search and footer disclosures. Adjusted browser_check for the new controls. 06 includes both open menus and 8 renders. No permanently sticky header on narrow screens.

07. Added discovery.py, directory, category and view controls. 07 checks English and Nepali at 390 and 1440 including BP, compact mode and a no-result intersection. All seven links remain available. Pneumonia is respiratory.

08. Implemented pathway priority, activity links, section navigation, print, copy, share and progress in learning, ui/path, ui/reading and discovery. Migration 0007 adds optional reviewed clinical sections and admin controls. 08 has all seven topics in both languages at 390 and 1440 with no overflow, 26 tests passed. No material released.

09. Enhanced copd/main, journey, views, progress, lesson sequence, activity, duration and leaflet controls. 09 includes 20 public and private renders with no overflow. Protected release simulation is repeated at final verification. Proofs remain private and never establish approval.

10. audience.html and audience_art separate visits, shared tasks, teaching formats and institutional engagement. Editorial styles and capped live resources. 10 covers 16 bilingual renders. Public COPD simulation passed separately.

11. Implemented library.py, cards, collection filters, paging, controls and new resource choices (0008). Tested isolated pagination, languages, downloads and drafts. Escape now closes a populated search panel. 11 passed eight renders plus mobile open and Escape.

12. discovery.results, search.html, highlight filter and site.js deliver grouped same-origin search and debounced autocomplete. Verified mapped aliases, mixed terms, long input and no diagnostic inference from cough. 12 passed 12 renders and keyboard selection in both languages.

13. Updated TOOLS, sheet, site.js, CSS. All five sheets in both languages entered, checked and cleared at two widths. Fixed progress counting a selected option. Ten blank A4 proofs were each one page. 13 contains no entered answers.

14. Added video and gallery directories, filtering, caption support, native playback and full-size image dialog. 14 has 12 renders. Existing player test covers captions, seeking and no autoplay. Gallery is empty without approved photographs.

15. community.py, templates, admin, roles and migration 0009 add programme details, consent-gated updates and confirmed events. 15 rechecked 20 renders after removing an empty viewer image. Test database checks scheduling, language, expiry and calendar. Five programmes per language remain proposed.

16. Facility.listed, discovery, templates and migration 0010 now gate detail, service and local filters, linked directions and search by verification dates. 16 and isolated verified/expired tests passed. No unverified map, numbers or public listings.

17. Added reviewed-process explanation, institutional navigation, methodology, policy, enquiry types, response summaries and optional consented ratings. 0011 changes Message choices. 17 passed 44 renders and isolated form and feedback tests. Organisational copy still needs HCAN editorial sign-off.

18. Implemented optional browser settings, link saving, clearable history, simplified reading and low-data cookie in settings, site.js, editorial.css and public response. 18 passed 12 renders including store/clear and resize. No offline clinical cache or saved worksheet content.

19. Added permission-checked overview, Settings controls (0012), staff styles and ADMIN_CONTENT_GUIDE. 19 rendered staff dashboard, editions, photo, update and settings forms at 390 and 1440. Authenticated login paths redirect to the dashboard. Signed-out login rechecked in the public sweep.

20. First 90-route sweep across twelve sizes and 200% text at 390 passed root reflow. 20 adds 40 renders. Adjusted touch spacing, Devanagari line-height, tight arrows and shared search layout. Both languages traversed the drawer, filter history, worksheet privacy and links. Tested reduced motion, bandwidth throttling, low data, missing images and script-free search. A fixed bottom bar would repeat these actions and cover reading space.

21. metadata.py, sitemap, delivery and clinical test cleanup. 32 default tests, 450 browser checks, isolated CMS and COPD runs, no pending migration operations. See PERFORMANCE_REPORT, ACCESSIBILITY_REPORT and TEST_RESULTS. Library layout shift and Home transfer improved after inspection. Retest under field conditions.

22. Revisited the references and compared the responsive home, navigation, learning and results pages. The first pass corrected mobile layout reservations, filter loading and responsive image selection. The next removed repeated screen branding and the second in-content urgent action on COPD, retained standalone print branding, and reduced the mobile illustration. Compared baseline and final views at 390, 768 and 1440. Rechecked English and Nepali forms, footer disclosures and clinical proofs. Fixed type-check findings and clarified the initial editor error without changing access. Final verification includes 33 default tests, two explicit browser suites and 138 public screenshot renders. See CHANGESET for scope and assessment, TEST_RESULTS for commands and evidence, and REMAINING_LIMITATIONS for release requirements. File names and review notes refer to the project tree and the separately supplied public screenshot archive. Intermediate private captures stay out of Git.

## Additional integration after phase 22

The preceding branch head was 58f74f5. Its Home used the illustrated courtyard fallback and optional editorial assets. This pass imported the supplied collection into a private development database, including five bilingual photographic hero stories. Staff can inspect a populated Home, relevant topic and audience photography, a paginated gallery, illustrated learning and fictional stories. Public visitors retain the fallback until release. Original logos and the clinical workflow remain in place.

The first visual pass found weak contrast in the staff notice and document page counter. The second found a nested gallery grid and inherited header navigation styling compressing the page thumbnails. These were corrected and the affected screens recaptured. The separate staff review archive includes the earlier Home, both public languages, protected examples at five sizes, reader screens, linked lessons and footer. See TEST_RESULTS, MEDIA_IMPORT_GUIDE, IMAGE_INVENTORY, IEC_CONTENT_MAPPING and PATIENT_STORY_MAPPING for scope, source handling and release dependencies.

## Phase 01 — HCAN import preparation and verification (2026-12-26)

* Read the project instructions and release documentation, confirmed the working tree is on `main`, and preserved the pre-existing untracked `.vscode/settings.json`.
* Staged the supplied `HCAN.zip` in the ignored `source_materials/` folder and ran the existing importer in dry-run mode. It recognised 27 photographs, 5 illustrated guides, 8 outreach resources and 7 fictional patient stories; no records were written.
* Confirmed the database has no imported photographs or editions and no active users/groups. Import and publication are therefore blocked pending an authorised bilingual Content Editor and independent clinical/rights decisions.
* Added `Start DHEPE Nepal.cmd` to run the existing environment checks, perform a dry-run, optionally import private drafts when `DHEPE_EDITOR` names an existing authorised editor, and start the server at the public English homepage.
* Initial captures in `screenshots/phase-01/` were partly clipped. The first 1,080-check audit recorded one generic console 404 at admin login. Bilingual journeys and mobile throttling passed.
* Tests: Django check, migration drift check, Ruff lint/format, and complete Django suite (40 tests) passed. `migrate --plan` reported no pending operations.

## HCAN phases 2–3, 5, 7–10 — partial local integration, 2026-12-26

The Downloads HCAN.zip matched the staged archive. Verified the pre-import SQLite backup by SHA-256; private storage did not exist. Added backups to .gitignore. Extended hub/management/commands/import_dhepe_assets.py with --photos-only and --stage-guides. Imported 27 private photo records; repeated dry run recognised 27 existing. Five hero placements, all 27 gallery flags, all bilingual captions/alt text and stored file hashes verified. Fixed missing-file selection in hub/photography.py and added an admin icon in hub/templates/admin/base_site.html. Start DHEPE Nepal.cmd now checks database existence and pending migrations, backs up before an editor import and waits for server readiness before opening the browser. Double-click launch not tested.

Prepared five private proofs and 100 reader assets without assigning an editor. No clinical edition or release decision was created. See REMAINING_LIMITATIONS for dependencies. Added hub/test_assets.py coverage for missing sources, duplicate skipping, private staging and subsequent reuse. Fixed a Windows test file handle and reran: 42 passed, zero failed. Django checks, migration plan, Ruff lint/format and SQLite integrity/foreign keys passed. Reviewed en-home-1366, ne-home-390 and en-gallery-390 in screenshots/hcan/; see ROUTE_VERIFICATION. No authenticated live review or public release claimed.

### Phase 01 - homepage rotation (2026-12-26)
Updated hub/static/field.js and field.css plus private/web-review/field.css: six-second motion-aware rotation, stable copy and controls, slide marker and transition.
Phase 01 follow-up: removed indicator and button rows from hub/templates/home.html, hub/static/field.js and field.css and the private bilingual preview. Tap the photo to toggle playback.
Phase 01 local launch verification (2026-12-26): added Start DHEPE.cmd, updated Start DHEPE Nepal.cmd to reuse a running local server and open both homepages. Backed up SQLite and private storage before changes. No pending migrations, no new records. Launcher passed on existing server.
Phase 01 condition photos: hub/exhibit.py, hub/templates/ui/field.html and hub/test_assets.py now support matching released gallery photos and bilingual notes by topic, with hero destination fallback.
Phase 01 local Django photo preview: Preview DHEPE.cmd and preview_local.py issue a single-use 90-second ticket; hub/local_preview.py, portal/urls.py, hub/views.py, hub/photography.py, hub/templates/local_preview.html, hub/templates/page.html, hub/static/local-preview.js, hub/static/field.css and hub/test_assets.py scope a one-hour browser preview to gallery-listed photos. No publication changes.
Phase 01 public News and Gallery: hub/templates/page.html, footer.html, ui/highlights.html, ui/highlight_art.html, hub/static/field.css and field.js. Added footer links and an automatic swipeable homepage feature with local inline artwork.
Phase 01 local publication controls: hub/admin.py, hub/models.py, hub/photography.py, hub/templatetags/ui.py, hub/test_assets.py and hub/migrations/0014_photograph_publication_hold.py. Backed up database and private media before applying migration. Added separate approve, publish, hold, archive, restore, gallery, placement and ordering actions with per-record checks and staff audit logs.

### Phase 01 — reference-alignment verification (2026-12-26)

* Read and rendered `private/web-review/en.html` and its local CSS/JavaScript/assets, then compared fresh Django renders at 1366px and 390px in English and Nepali.
* Removed the live-only homepage News & gallery block and footer news/gallery strip so the homepage section order matches the supplied reference while preserving standalone news and gallery routes.
* Fixed mobile drawer Escape handling in `hub/static/site.js`; the drawer now restores `aria-expanded="false"` after keyboard close.
* Preserved the approval gate: the database contains 27 imported photographs but none are publicly releasable, so no pending HCAN photograph was exposed.
* Fresh screenshots are in `screenshots/phase-01/` (`reference-en-*`, `django-en-*`, `django-ne-*`).
* Checks: Django system check, migration drift, Ruff lint, Ruff format, and the 46-test suite passed. Playwright route/viewport sweep passed at 1440, 1280, 390, 768 and 320px; the focused drawer diagnostic passed.

## Phase 02 · Reference and bilingual media integration · 2026-12-26

The visible brief asked for a working bilingual reference match, source review, direct implementation and pre-push review. Phase 02 is the working label for this continuation of verified Phase 01. The named new Master Prompt attachment was unavailable, so coverage of any additional instructions remains unverified.

* Reviewed all 41 items in the nominated Downloads folder and checked the selection against the existing database and source manifests. Retained the 27 photo assignments. Corrected five outreach titles from the actual artwork and made the supplied directory the default for the local launcher.
* Preserved the reference hierarchy in the English and Nepali homepage. Pending releases use the seven existing visit prompts and condition-specific worksheets. Added visible photo controls, swipe and keyboard operation, reduced motion handling, clearer captions, responsive image sizes, spacing before programmes and mobile drawer focus restoration.
* The gallery filters existing files before counting and paginating them. Data saving mode omits the photos. Collection links, secondary conditions, language filters, edition-specific reading links, section reading and printable worksheet links use the existing Django review and permission rules.
* Changed `Start DHEPE Nepal.cmd`, `browser_journeys.py`, `hub/{discovery,exhibit,library,test_assets,views}.py`, `hub/management/commands/import_dhepe_assets.py`, `hub/templatetags/ui.py`, `hub/static/{field.css,field.js,site.js}`, `hub/templates/{audience,gallery,home,library,page,worksheets}.html` and `hub/templates/ui/{audience_art,guide,navigation,picture,visit_questions}.html`. Updated the image inventory, IEC mapping, media import guide and all three phase logs.
* Django checks, migration drift, both Ruff checks and 50 tests passed. Browser checks, before and after comparisons, private IEC test and anonymous denials are recorded in ROUTE_VERIFICATION. The database and reference file match their original SHA-256 values. The backup and diffs are local in `backups/phase02-20261226-1844/`.
* The live editorial workflow still needs authorised staff and publication evidence. See REMAINING_LIMITATIONS. No migration applied and no commit or push made.

### Phase 02 follow-up · Public photographs and staff uploads · 26 December 2026

The owner requested a public, section-based website using the material in the existing local media store and explicitly confirmed documented HCAN consent for the 26 present photographs. Backed up the current files and SQLite database in `backups/public-sections-20261226-1916/` first. Compared each original with its saved digest. In one local transaction, recorded permission and the owner's confirmation, checked eligibility, approved, checked again and released those 26 records. The mountain landscape has no identifiable people. No clinical item was released. The missing photograph retains its original record.

The five-photo homepage slideshow, community landscape, health topics, audiences, library, organisational pages and programmes now display on ordinary signed-out pages. Staff can select a section on upload, open both language versions, and manage multiple photos per section independently of gallery inclusion. The dashboard also links directly to the existing educational upload and review forms. The first local administrator can choose credentials interactively using `Set up DHEPE admin.cmd`.

Changed `hub/admin.py`, `hub/photo_form.py`, `hub/photography.py`, `hub/management/commands/import_dhepe_assets.py`, `hub/views.py`, `hub/exhibit.py`, `hub/templates/admin/index.html`, `hub/static/staff.css`, `hub/test_assets.py`, the setup launcher and project logs. The placement report, source checks and test results are in the accompanying verification record. No live users, new database, migration or remote deployment were created.

### Phase 02 follow-up · Three additional HCAN photos · 26 December 2026

The owner requested three more photos for public viewing and separately confirmed documented consent for all three. Matched the supplied images to the three local originals, saved bilingual drafts and verified both source and stored hashes. Checked eligibility, approved on hold, then released only those three through the existing photograph model. The gallery now has 29 public photos. The new photos appear together on page one, with additional placements on the patient, COPD and type 2 diabetes pages. The outdoor screening picture also appears as the sixth homepage slide. The existing five slides retain their order.

Changed `hub/exhibit.py`, `hub/templates/gallery.html`, `hub/static/field.css`, `hub/test_assets.py` and the image inventory and three phase logs. The gallery now has individual photo anchors. Capped tall thumbnails in wider grids while preserving the full frame in the viewer. Added a bilingual diabetes button to the slideshow. Clinical documents and user accounts did not change. See ROUTE_VERIFICATION for the browser and database checks. The local backup, comparison images and diffs are in `backups/three-photos-20261226-1934/`.

### Phase 02 follow-up · Footer alignment · 26 December 2026

Centered the shared footer disclaimer, five policy links and copyright at the owner’s request. Updated `hub/static/site.css` and the three phase logs. Preserved both translations, link order, the upper footer columns and the database.

### Phase 02 follow-up · Full-width lower footer · 26 December 2026

Moved the disclaimer, policy links and copyright into a full-width section below the upper footer columns in `hub/templates/footer.html`. Centered them with equal vertical padding in `hub/static/site.css`, added the `#footer-legal` link target and versioned the stylesheet in `hub/templates/page.html`. The owner requested centering against the full page. Both translations and the database are unchanged.

### Phase 02 follow-up · Animated header logo · 26 December 2026

Replaced the upper-left link image on English and Nepali public pages with the supplied `vid.mp4` animation. The four-second silent header clip plays once per page. A still from its first frame keeps the logo visible and clickable when playback ends or is disabled. Footer, admin, social preview and teaching material marks remain in place. Changed `hub/templates/page.html`, `hub/static/field.css`, `hub/static/field.js`, `hub/tests.py`, the two new header files and the project logs. Reviewed the supplied footage locally and backed up files and SQLite before changes.

### Phase 02 follow-up · Continuous header logo · 26 December 2026

The owner requested continuous playback only in the existing header logo. Updated the web MP4 and `hub/static/field.js` for a muted inline loop with an aligned transition back to the first frame. The two motion preferences can stop and restart playback. Updated asset versions in `hub/templates/page.html`, the logo check in `hub/tests.py`, browser coverage in `browser_journeys.py` and the project logs. No changes to the slideshow, footer, administration, original download or database.

### Phase 02 follow-up · Footer logo · 26 December 2026

Replaced the public DHEPE Nepal footer mark in both languages with the owner’s JPEG. Increased the available logo width and centered the artwork inside its home link. The separate HCAN link, looping header and centered legal area remain unchanged. Changed `hub/templates/footer.html`, `hub/templates/page.html`, `hub/static/site.css`, `hub/static/dhepe-footer.jpeg`, `hub/tests.py`, the image inventory and project logs. Added the `#footer` target for checking the logo directly.
