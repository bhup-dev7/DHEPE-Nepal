# DHEPE Nepal

**Digital Health Education for Patient Empowerment**
One Nepal. One Health Education Platform.

Health Care Association of Nepal (HCAN) · Sanobharyang, Kathmandu, Nepal

This is the application source. Public access requires hosting. The initial database contains five proposed programmes in English and Nepali. Clinical editions, verified facilities, confirmed events and staff accounts start empty. The public interface includes seven condition pages, four audience pathways, printable worksheets, a library, search, contact, organisational and policy pages. Staff administration is in English.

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

For browser checks install Chromium with python -m playwright install chromium. Start the local server, then run python browser_check.py in a second activated terminal. Set CHROMIUM_PATH for an existing executable. The script checks sitemap routes at four widths, menu navigation, language switching and search. Run PostgreSQL tests with an isolated test database and a user allowed to create test databases. Never give the runtime account that privilege. Production redirects require a test settings override for plain HTTP test requests.

See [Staff guide](STAFF.md), [Deployment and security](OPERATIONS.md) and [release checklist](CHECKLIST.md).
