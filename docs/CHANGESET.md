# DHEPE Nepal redesign review

The comparison point is GitHub main at 93b5f935f45df6263deec0513a8998f81f55c104. This is an implementation for review in a separate branch. It does not publish clinical advice, change staff credentials or deploy the site.

## What changed

Previously the home page blended the headline into the village scene, used a short flat menu and led into a long sequence of similar areas. The new first screen keeps the tagline and search independent of the illustration. Eight task links lead to practical next steps. The page then separates patient, caregiver, professional and institutional pathways, all seven conditions, available learning materials, community context, proposed programmes and feedback. Empty editorial feeds are suppressed.

The visual language uses the original mountain courtyard, village and family scenes, a restrained Dhaka-inspired band, deep blue and teal headings, red warning actions, and self-hosted Inter, Anek and Noto Sans Devanagari. Both marks are retained in the deep teal footer. Its language control, topic and organisation links, contact information, policy links and educational disclaimer remain visible or accessible through expandable mobile groups.

The public pages share server-rendered navigation, search, filters, pagination, accessible notices and reading controls. The clinical release gates, withdrawal, drafts, protected media and separate staff permissions continue to apply. A clearer command error explains the editor placeholder. See the [route list](ROUTE_VERIFICATION.md), [phase record](REDESIGN_PROGRESS.md), [design system](DESIGN_SYSTEM.md), [asset inventory](IMAGE_INVENTORY.md), [staff guide](ADMIN_CONTENT_GUIDE.md), [tests](TEST_RESULTS.md), [performance](PERFORMANCE_REPORT.md), [accessibility](ACCESSIBILITY_REPORT.md) and [limitations](REMAINING_LIMITATIONS.md).

## Database and operations

The seven migrations add editorial photography (0006), optional learning sections (0007), resource format choices (0008), programme, event and story fields (0009), verification and locality details (0010), enquiry types (0011) and home settings (0012). No existing clinical edition was rewritten, released or deleted. The existing pinned development and runtime dependencies are unchanged. The new font is bundled with its licence. Axe and Lighthouse were separate test tools.

Use a clean worktree with a fresh development database for review. The README covers installation, role initialisation and editor setup. Reconcile divergent histories and back up existing data before migration. Review changes to standard group permissions before running setup_roles on an existing system.

## Internal acceptance assessment

This is a judgement using the supplied rubric. The automated findings are recorded separately. Approval by HCAN, clinical reviewers and accessibility testers remains outstanding.

|Area|Points|Evidence and outstanding work|
|---|---:|---|
|Visual transformation|12/15|New page compositions and reusable controls. Existing illustrated scenes remain the primary visuals.|
|Navigation|9/10|Keyboard, drawer and language routes tested. No observed user task study.|
|Home and photography|5/10|Task-led home and private release workflow exercised. No authorised field images live.|
|Conditions and COPD|9/10|Seven topics, protected playback and release simulation. Clinical publication remains separate.|
|Library and search|8/10|Bilingual filters, suggestions and history. Bounded matching and no large-catalogue benchmark.|
|Audience pathways|7/8|Four distinct paths, verified links and printable tools. No patient study.|
|Bilingual experience|6/8|Both interfaces rendered and navigated. Editorial review pending, internal admin in English.|
|Responsive and accessible design|8/10|Reflow, keyboard and automated tests. Physical devices and screen readers pending.|
|Administration|5/6|Staff overview and protected editorial workflows tested locally. No Windows installation check.|
|Performance and discovery|4/5|Mobile lab targets met on indexable routes. No field metrics, intentional search exclusion.|
|Clinical safety and privacy|4/4|Draft, role, release, withdrawal, consent and local worksheet tests. No clinical sign-off implied.|
|Testing and documentation|4/4|Regression, route, browser, performance, migration and print evidence with reproducible commands.|
|Total|81/100|Local implementation assessment only.|

## Changed files

Paths are relative to the repository root. Generated browser captures are distributed separately. Development databases, environment files, credentials, private uploads, test output and virtual environments are excluded.

* `.gitignore`
* `.vscode/launch.json`
* `.vscode/tasks.json`
* `AGENTS.md`
* `README.md`
* `browser_audit.py`
* `browser_check.py`
* `browser_journeys.py`
* `docs/ACCESSIBILITY_REPORT.md`
* `docs/ADMIN_CONTENT_GUIDE.md`
* `docs/CHANGESET.md`
* `docs/DESIGN_SYSTEM.md`
* `docs/IMAGE_INVENTORY.md`
* `docs/IMPLEMENTATION_GAPS.md`
* `docs/INTERACTION_REFERENCES.md`
* `docs/PERFORMANCE_REPORT.md`
* `docs/REDESIGN_PROGRESS.md`
* `docs/REFERENCE_ANALYSIS.md`
* `docs/REMAINING_LIMITATIONS.md`
* `docs/ROUTE_VERIFICATION.md`
* `docs/TEST_RESULTS.md`
* `hub/admin.py`
* `hub/catalog.py`
* `hub/community.py`
* `hub/copd/views.py`
* `hub/discovery.py`
* `hub/editorial_browser.py`
* `hub/library.py`
* `hub/management/commands/import_copd.py`
* `hub/management/commands/import_photos.py`
* `hub/management/commands/setup_roles.py`
* `hub/metadata.py`
* `hub/migrations/0006_editorial_photography.py`
* `hub/migrations/0007_learning_sections.py`
* `hub/migrations/0008_resource_formats.py`
* `hub/migrations/0009_community.py`
* `hub/migrations/0010_verified_locality.py`
* `hub/migrations/0011_enquiry_types.py`
* `hub/migrations/0012_home_controls.py`
* `hub/models.py`
* `hub/photography.py`
* `hub/static/Anek-LICENSE.txt`
* `hub/static/anek.woff2`
* `hub/static/boot.js`
* `hub/static/copd-walk-640.webp`
* `hub/static/copd.css`
* `hub/static/editorial.css`
* `hub/static/site.js`
* `hub/static/staff.css`
* `hub/static/system.css`
* `hub/templates/admin/base_site.html`
* `hub/templates/admin/index.html`
* `hub/templates/audience.html`
* `hub/templates/cards.html`
* `hub/templates/community.html`
* `hub/templates/conditions.html`
* `hub/templates/copd/brand.html`
* `hub/templates/copd/journey.html`
* `hub/templates/copd/main.html`
* `hub/templates/directory.html`
* `hub/templates/error.html`
* `hub/templates/facilities.html`
* `hub/templates/family.html`
* `hub/templates/footer.html`
* `hub/templates/gallery.html`
* `hub/templates/home.html`
* `hub/templates/inside.html`
* `hub/templates/learning.html`
* `hub/templates/library.html`
* `hub/templates/page.html`
* `hub/templates/panorama.html`
* `hub/templates/search.html`
* `hub/templates/sheet.html`
* `hub/templates/ui/audience_art.html`
* `hub/templates/ui/empty.html`
* `hub/templates/ui/events.html`
* `hub/templates/ui/facility.html`
* `hub/templates/ui/feed.html`
* `hub/templates/ui/feedback.html`
* `hub/templates/ui/navigation.html`
* `hub/templates/ui/organisation.html`
* `hub/templates/ui/pager.html`
* `hub/templates/ui/path.html`
* `hub/templates/ui/picture.html`
* `hub/templates/ui/reading.html`
* `hub/templates/ui/search.html`
* `hub/templates/ui/settings.html`
* `hub/templates/ui/switch.html`
* `hub/templates/ui/tasks.html`
* `hub/templates/ui/zoom.html`
* `hub/templatetags/ui.py`
* `hub/test_copd.py`
* `hub/test_upgrade.py`
* `hub/views.py`
* `portal/urls.py`
