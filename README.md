# DHEPE Nepal

**Digital Health Education for Patient Empowerment**
One Nepal. One Health Education Platform.

Health Care Association of Nepal (HCAN) · Sanobharyang, Kathmandu, Nepal

This is the application source. Public access requires hosting. The initial database contains five proposed programmes in English and Nepali. Clinical editions, verified facilities, confirmed events and staff accounts start empty. The public interface includes seven condition pages, four audience pathways, printable worksheets, a library, search, contact, organisational and policy pages. Staff sign-in is bilingual. The internal administration workspace is in English.

## Installation and local development

Use Python 3.12 and Git. In VS Code select **Git: Clone**, enter https://github.com/bhup-dev7/DHEPE-Nepal.git and open the cloned folder. Run these commands in the integrated terminal.

~~~sh
python -m venv .venv
~~~

Select the virtual environment with **Python: Select Interpreter**, then open a new terminal. Alternatively use .venv/Scripts/Activate.ps1 in Windows PowerShell or source .venv/bin/activate on Linux and macOS.

~~~sh
python -m pip install -r requirements-dev.txt
python manage.py migrate
python manage.py setup_roles
python manage.py createsuperuser
python manage.py runserver
~~~

Open http://127.0.0.1:8000/en/ or http://127.0.0.1:8000/ne/ and http://127.0.0.1:8000/admin/. Keep development on loopback. The local SQLite file and private uploads are ignored by Git. An ephemeral development signing key invalidates sessions on restart unless SECRET_KEY is set. Environment variables come from the process. The example file is a reference and is never read automatically.

## Architecture

Django renders accessible HTML on the server so public reading works without a client framework. CSS, local Inter and Noto Sans Devanagari fonts, and Lucide icons live in hub/static with the relevant licenses. The supplied identity artwork remains HCAN material. The small JavaScript file opens mobile navigation and invokes browser printing. Django forms and ORM queries handle requests and validation. PostgreSQL supports production transactions, partial unique indexes and row locking.

- portal/settings.py and portal/urls.py define environments and HTTP endpoints.
- hub/catalog.py stores paired public labels, general pages and nonclinical worksheet prompts. Edit both languages together and obtain sign-off before release.
- hub/models.py and hub/migrations define editions per language/version, history, settings, programmes, events, messages and facilities. Django manages identities, groups, permissions, sessions and administrative logs.
- hub/views.py serves bilingual HTML, filtered queries, contact POST, controlled attachments, sitemap and robots. There is no separate public JSON or patient records API.
- hub/admin.py enforces workflow transitions. Programme administration, site notices, event details and facility descriptions are operational fields. Never use them for clinical guidance.
- Local uploads reside outside static assets. The public file endpoint rechecks publication on every request. Staff can preview attachments with edition view permission.

## Tests and build

~~~sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
ruff check
ruff format --check
mypy hub portal browser_check.py
python manage.py collectstatic --noinput
~~~

For browser checks install Chromium with python -m playwright install chromium. Start the local server, then run python browser_check.py in a second activated terminal. Set CHROMIUM_PATH for an existing executable. The script checks sitemap routes at five widths, menu navigation, language switching and search. Run PostgreSQL tests with an isolated test database and a user allowed to create test databases. Never give the runtime account that privilege. Production redirects require a test settings override for plain HTTP test requests.

See [Staff guide](STAFF.md), [Deployment and security](OPERATIONS.md) and [release checklist](CHECKLIST.md).

## Interface and asset guide

Public templates are shared across English and Nepali. The main shell is hub/templates/page.html. The home, footer, subjects, programme list, family illustration and worksheets use separate includes. The public style sheet is hub/static/site.css. The sign-in and staff area use staff.css and Django's authentication controls. No public registration or patient account is required.

Edit teaching materials, translated editions, programme statuses, verified listings and notices in the existing staff area. Short topic labels and questions in hub/catalog.py support navigation and conversations. They do not supply clinical recommendations. Editorial staff must review any proposed clinical text through Editions. Only current publications populate the resource lists.

### Visual sources

- The supplied DHEPE Nepal and HCAN identity artwork remains the source for the proportionally scaled WebP versions. Confirm HCAN authorisation for any use beyond this project.
- The courtyard and family scenes are original AI-generated editorial illustrations for this project. They represent imagined settings in Nepal and do not document real patients, staff or programme activity. No third-party stock photographs or social profiles were added.
- The weave ornament is an original geometric interpretation inspired by Dhaka textiles. The seven SVG topic symbols are navigation aids and are not diagnostic illustrations. They accompany text labels. The existing Lucide and font license files remain alongside the corresponding assets.
- Set intrinsic dimensions and translated alternatives on new images. Avoid loading the large source artwork for small placements. Check both languages and preserve the review controls before adding any material.

Run browser_check.py against a clean development database after changes. It checks 72 initial UI routes at five viewport widths, follows the navigation, switches languages, checks keyboard dismissal and fails on client errors. Newly published editions add routes to the sitemap.

## Bilingual website and COPD staff preview

This revision keeps the existing Django project and URLs. In an existing checkout, preserve any local work, activate the project's virtual environment and run the following in the folder containing manage.py.

~~~sh
git pull --ff-only origin main
python -m pip install -r requirements-dev.txt
python manage.py migrate
~~~

For a new installation only, initialise the standard staff groups and create an account as described above. Running setup_roles again resets the standard groups' permissions. Use an existing active Content Editor or a local superuser. In the example, replace EDITOR_USERNAME with the account's actual username.

~~~sh
python manage.py import_copd --editor EDITOR_USERNAME
python manage.py runserver 127.0.0.1:8000
~~~

- Open [Staff](http://127.0.0.1:8000/admin/) and select **COPD teaching materials and previews**. Filter by **Module introduction**, choose English or Nepali and use **Preview**. Follow paper, video or six-panel links from there. The draft banner is intentional.
- Public pages are [English](http://127.0.0.1:8000/en/conditions/copd/) and [Nepali](http://127.0.0.1:8000/ne/conditions/copd/). Drafts do not appear there. The home pages are [/en/](http://127.0.0.1:8000/en/) and [/ne/](http://127.0.0.1:8000/ne/).
- On an empty database the command creates 34 **unapproved** editions. Existing slug and language pairs are skipped, including archived material. Repeat runs do not reset staff edits. The initial review deadline is a configurable planning date 180 days after import. It is not a clinical approval.
- Keep the private directory outside the web root. The distributed teaching files are review sources. Do not serve the repository or the lessons folder directly. Editors must check each attachment, copyright, subtitles, translation, references, attribution and review deadline before submission.
- For a reproducible public workflow test, install the browser with `python -m playwright install chromium`, then run `python manage.py test hub.copd_browser`. This starts its own test server and temporary test database. It does not publish your drafts. The general test instructions above still apply.

See [staff procedures](STAFF.md), [design and coverage](docs/WEBSITE_REDESIGN.md), [COPD teaching model](docs/COPD_CONTENT_ARCHITECTURE.md), [initial audit](docs/COPD_AUDIT.md), [reference inventory](docs/COPD_REFERENCE_MATERIALS_INVENTORY.md), [asset review](docs/COPD_IMAGE_VIDEO_MAPPING.md), [verification results](docs/COPD_TESTING.md) and [changed files](docs/CHANGED_FILES.md).
