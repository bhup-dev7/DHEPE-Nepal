# DHEPE Nepal verification record

Local development checks on 14 December 2026 used Django, SQLite and headless Chromium. The source baseline was b324df6 on main. The local review database ended with 34 draft editions and zero live editions. No remote database, personal VS Code installation or public hosting service was changed.

## Results

| Check | Observed result |
| --- | --- |
| Framework | Django check passed. Migrations 0003 to 0005 applied. No pending model changes. Static collection passed. |
| Code quality | Ruff lint and format passed. Mypy passed for 27 source files. |
| Django suite | 25 passing tests, including the existing suite. The logged failed login is intentional in an authentication test. |
| Public browser | The site sweep loaded 72 routes at 1440, 1280, 768, 390 and 320 CSS pixels. All 360 combinations passed status and horizontal overflow checks. Search, menu, Escape, language, topic and footer navigation were exercised. |
| Staff previews | All 34 editions at the same five widths. 170 successful checks, with no page overflow or broken image reports. Both languages printed using the browser. |
| Release simulation | A separate live-server test builds an isolated database, records synthetic test approvals and contacts, then opens 34 public pages at 1440, 390 and 320 px. The 102 page checks and bilingual playlist controls passed twice after test isolation was corrected. All test records are destroyed. |
| Internal links | Checked 216 distinct local targets from 70 public pages and 172 from the 34 previews, including fragments and redirects. No failed target in either set. These counts overlap. External links are outside this crawl. |
| Accessibility | axe-core 4.14.1 tested WCAG A and AA rules through 2.2 on the 72 baseline routes and 34 staff previews at 1440 and 390 px. Zero reported violations after correcting the Next control. This does not certify conformance. |
| Staff interface | Rendered the staff overview, COPD filter, edition add, introduction and warning edits at 1440, 390 and 320 px. No page-level overflow. Wide internal tables may require scrolling inside the table. The private workspace remains in English. |
| Print | 26 one-page A4 papers, two two-page landscape A4 trifold proofs. Both languages were checked for pagination. Visual order on screen and in the DOM is 1 to 6. Print order is 2/6/1 and 3/4/5. Check physical printer margins and fold before use. |
| Browser and server | No uncaught client errors or unexpected HTTP errors on the final development sweep. Both protected draft playback and temporary public playback were checked. |

## Workflow and file checks

- [x] Create a topic through the admin form, change its title, replace its description and caption, reorder FAQ blocks and submit it.
- [x] Use distinct test editor, clinical reviewer and programme roles. Check public visibility, locked content, revision copying, withdrawal, private verification fields and translation isolation.
- [x] Import twice, preserve staff edits, reject an unauthorised importer and prevent a translator submitting English work.
- [x] Upload a picture, PDF, MP4, video poster and WebVTT through admin test requests. Verify source rights requirements, alt text, subtype checks, protected preview and withdrawal or expiry.
- [x] Verify leaflet dependency gating, display of a synthetic test contact, protection of verification notes and disappearance on withdrawal of the source.
- [x] Play both 24-second exposure lessons and both 36-second daily care lessons. Confirm caption cue counts, seeking by HTTP range, keyboard Next, manual Previous, automatic loading without autoplay and end of list without looping.
- [x] Confirm English and Nepali introductions, source sections, glossary, FAQ, all learning sheets, emergency section, trifold, related pages, bilingual switching and both identities.
- [x] Inspect the rendered home, article, module, trifold, staff and footer layouts. The review corrected the public COPD heading, detached association logo, inaccessible Next colour, print pagination and reading order.
- [ ] Obtain human clinical and Nepali editorial approval. Confirm that every emergency service is applicable to the intended location and that the final print proof is safe for distribution.
- [ ] Obtain identifiable-person consent and redistribution evidence for any field footage or photographs. Obtain an approved device-specific lesson before linking an inhaler video or QR code.
- [ ] Run real-device, assistive-technology, physical printing, PostgreSQL and deployed-network tests before release.

## Performance and test notes

Cold browser contexts with all Home images requested transferred 604,408 bytes in English and 610,172 in Nepali at 1440 px. At 390 and 320 px the totals were 424,996 and 430,760 bytes. Each captured load used 13 requests including the document. The responsive courtyard image selected the 960 px and 640 px versions respectively. This was loopback traffic at device scale 1. These figures are neither production Core Web Vitals nor a measurement on a mobile network.

The initial live-server playback repeat exposed intermittent HTTP failures for simultaneous range and caption reads when the test server shared a single in-memory SQLite connection. The test now uses the shared test database with separate request connections. A 12-playlist diagnostic and two consecutive full runs passed. The video route checks each request against the edition and uses partial responses for byte ranges.

For reproduction, follow README.md. Run python manage.py test, python manage.py test hub.copd_browser, then browser_check.py against a running development server. The recorded axe, full preview, proof and link sweeps were separate review checks. No packaged test can approve healthcare content.
