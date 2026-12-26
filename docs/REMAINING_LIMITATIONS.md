# Release dependencies

Section photography: private/web-review is a local, non-distributable snapshot, not a live approval system. It links local files and does not track future withdrawals. Refresh or retire it when permissions change. Some links and forms lead to the running public site. The 27 photographs are still pending release.

Phase 3 update: earlier notes about illustrated scene fallbacks are historical. The site now omits these images when no authorised photograph is available. Photograph release requirements remain unchanged.

## Current local HCAN status — supersedes Phase 01 below

Photographs 1–27: permission false, consent pending, evidence empty, not approved. Each needs permission, consent or documented exemption, evidence, valid dates and editorial approval. All remain private.

COPD, hypertension, type 2 diabetes, CKD and shared alcohol dependence/liver disease: five private PDFs staged, not five database editions. Each matches a blocked proof hash. Each needs an authorised editor for import, final artwork, verified rights, accessible Nepali section text, local contact checks, documented reader verification, independent clinical approval and authorised release within the review period. No English originals supplied. Eight outreach and seven fiction records recognised in dry run only. No local staff users at inspection. Do not use test identities for real reviews.

Once a real bilingual Content Editor is available, run the ordinary draft import from MEDIA_IMPORT_GUIDE. It skips existing photographs and reuses the staged originals after hash verification. Back up the current database and private directory together before further writes.

The source is the remote branch, not a copy of the Windows editor or database. Local unpublished changes need comparison before integration. Existing clinical material stays in its original workflow. A test fixture never provides release permission. Photographs require consent, rights and an editorial decision. Actual assistive technology, low-end devices, Windows, physical prints, deployed PostgreSQL, storage and production network checks require their respective environments.

## Content and sign-off

* Zero new HCAN field photographs were released. There is no verifiable link from the candidate files to a permission register. The current illustration is visible until a photograph is licensed, documented and released. Empty media, stories, events, facilities and alerts remain conditional. No invented stories, organisations, social links or service numbers.
* The seven topics provide patient questions and practical routes. They do not guarantee seven approved clinical curricula. Existing COPD lessons and videos remain drafts until distinct clinical approval and release per language. Local contact verification and a physical fold check remain necessary for leaflet distribution.
* Public text, navigation, search, worksheets and staff sign-in cover English and Nepali. Further native-language, clinical and patient review is needed. The staff workspace is in English. Public registration was not introduced because access is open and does not require a patient identity.
* Before any release, confirm the organisation's public copy, privacy wording, email, contact details, programme status and the permitted scope for brand marks. No endorsement or accreditation is implied.

## Engineering scope

* The provided GitHub main ended at hub migration 0005. The separate reported slide migration and any unpublished VS Code changes were not in that history. Reconcile them before applying 0006–0012 to an existing Windows installation. The local staff database and passwords were neither accessed nor altered.
* Public search uses a finite alias list and bounded database queries, including at most 80 resource and 30 facility candidates. It cannot infer a diagnosis, a user's language proficiency or spelling variants reliably. Use library and directory filters for a complete listing.
* Sharing and clipboard support depend on the browser. Saved links and optional history are device-local. Anyone using that browser profile may see saved topics. Clear them on shared devices. Worksheet answers are not kept by the application. No offline cache of withdrawable advice, background sync, account-based progress, automated reminders or QR distribution was introduced.
* Lab checks cannot establish measured field INP, production behaviour, real-device support, legal compliance or complete WCAG conformance. Check the release on the target Windows and PostgreSQL environments, screen readers and representative Android devices.

## Additional photography and illustrated learning

The actual sources are available in the private review installation only. Publication is pending for every imported record. HCAN needs to verify releases, consent, rights and caption context for 27 images. Check the five guide proofs and all awareness material for medical accuracy, accessibility and local contact validity. Replace the five draft-marked originals with clean versions. The historical leaflet includes a blank last page. All seven fictional cases need clinical review and patient reading tests. Automatic text extraction needs human Nepali proofreading. No English PDF or English story translations, dedicated pneumonia guide, new video releases or physical print tests are claimed.

Testing used local SQLite and Chromium emulation. Production storage, server configuration, PostgreSQL, physical Android and iOS devices, assistive technology sessions and participant testing require separate validation. No production deployment or local Windows account changes were made.

## Phase 01 import status — 2026-12-26

* The supplied archive is verified but not imported: the existing database contains zero photographs and zero editions, and it contains no active staff user or role group. The importer requires an existing authorised bilingual Content Editor, so creating a synthetic account or assigning publication decisions would violate the release workflow.
* Dry-run inventory: 27 photographs, 5 illustrated guides, 8 outreach resources and 7 fictional patient stories. Publicly approved/published totals remain zero. No consent, rights evidence, clinical approval, reviewer identity or final-artwork status was fabricated.
* Backup created before any possible database write at `backups/20261226-104231/` containing `db.sqlite3` and an empty private-storage copy. The archive remains in ignored `source_materials/HCAN.zip`.
* The one-click launcher is ready, but draft import requires `DHEPE_EDITOR` to name a real existing authorised editor. Publication still requires the existing independent clinical, rights, accessibility and editorial workflow after import.

Phase 01 update: 27 photographs now imported, all pending permission and consent. Slideshow verified privately only. Zero editions and zero active staff at last audit.
Phase 01 control removal does not change publication eligibility. Photo rotation tested in private previews.
Phase 01 launch: requested Program installation absent; existing Documents workspace used. Downloaded app database inspected separately, not restored: five illustrated drafts match private PDFs. No active staff in either database; pending consent for all photographs. Public guide controls cannot be verified on real materials until authorised release.
Phase 01: Downloads archive matches the staged copy. No release evidence for any of 27 photographs. Condition photo display verified with test fixtures only.
Local preview requires DEBUG, 127.0.0.1:8000, default private storage and private/web-review/en-gallery.html. Preview access applies to the browser profile, not a single tab. Exit when done. No clinical drafts or staff permissions granted.
News and Gallery navigation is publicly available. Protected pending photographs remain preview-only. When no published material is available the section provides navigation and artwork rather than fabricated news or public photographs.
Phase 01 local audit: private/publication-check.csv lists 27 pending photos and five proof-only guides. There is no active staff account; admin actions verified using synthetic records and temporary staff in isolated tests, not by granting real users privileges.

## Phase 01 reference-alignment limitations — 2026-12-26

The supplied reference preview shows HCAN photographs in the hero and community sections, but the current database reports 27 photographs with no public release eligibility. They remain protected and are intentionally omitted from anonymous pages until permission, consent or exemption, evidence, and editorial approval are recorded. Consequently the public no-photo fallback cannot be pixel-identical to the private photographic reference; publishing those images would violate the existing clinical/rights workflow.

## Phase 02 verification boundaries, 26 December 2026

* The current Codex Master Prompt attachment was unavailable. The implementation uses the visible request, standing AGENTS instructions, existing reference and nominated Downloads source. The next numbered phase awaits confirmation of the missing brief.
* All 27 live photo records have pending consent. There are no live educational editions or active staff accounts. The public homepage uses existing bilingual visit questions until eligible slides exist. Private previews add a warning and an exit button. Visible controls occupy space below the image to avoid covering faces.
* The five guide proofs, seven fictional stories and eight outreach items were exercised as drafts using the isolated Django test runner. Live import requires an authorised editor. Source rights, clinical review, accessible text verification and release remain with the existing workflow. A guide spanning two topics stays a single publication. Pneumonia has a story but no supplied illustrated PDF.
* Browser checks used local Chromium with simulated device sizes and input. Physical device and assistive technology certification remain outstanding. Private screenshots and test fixtures must stay out of Git. No remote changes or cleanup were performed.

### Phase 02 public release update · 26 December 2026

This supersedes the earlier pending-photo counts. The owner confirmed consent for the 26 files present. All 26 are publicly visible on the local site. The remaining database record, IMG_0761.HEIC, has no corresponding stored JPEG. Its absence and the missing private/web-review folder were observed before this follow-up. No deleted material was restored or released from an older backup. Live Django pages work without the offline review files.

The live database has no staff accounts. The optional `Set up DHEPE admin.cmd` launcher prompts locally for the first administrator. Actual credentials are never embedded. The protected clinical proofs still need an authorised editor, clinical review and publication. Public photo consent does not approve clinical content.

### Phase 02 · Three additional photographs · 26 December 2026

The new local count is 29 released photographs. The previously missing facility entrance record remains excluded. Publication was verified on localhost in Chromium. A separate deployment needs the corresponding approved database records and media. The source files, database, release evidence, screenshots and local backups stay outside Git. No clinical or staff approval was inferred from this photo release.

### Phase 02 follow-up · Footer alignment · 26 December 2026

The shared footer alignment is verified in local Chromium. No new blockers or deployment dependencies.

### Phase 02 follow-up · Full-width lower footer · 26 December 2026

A second local Django process was returning the older template. Stopped the extra preview process and verified the existing project server at `/en/#footer-legal` and `/ne/#footer-legal`. No remaining local alignment issues in the tested widths.

### Phase 02 follow-up · Animated header logo · 26 December 2026

The supplied header animation plays once on each page when supported. A first-frame still is intentional when motion or data use is restricted. Testing used Chromium, including simulated touch and reduced motion. No new database or publication dependency.

### Phase 02 follow-up · Continuous header logo · 26 December 2026

This update supersedes the previous single-play behavior. Browsers that block autoplay, visitors using reduced motion and visitors saving data see the linked first frame. No local playback blockers in the tested Chromium sessions.

### Phase 02 follow-up · Footer logo · 26 December 2026

No outstanding local issues for the footer logo replacement. The footer uses a static JPEG, independently of the animated header. Browser checks used simulated device sizes in Chromium.
