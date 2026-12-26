# Private HCAN media import

The feature branch contains the application, placement rules, source checksums and tests. It carries no new field photographs, campaign files, patient manuscripts or illustrated clinical proofs. Cloning alone shows the public fallback experience.

## Prepare a local installation

Use the matching branch, Python 3.12 and its own virtual environment. Check the project and database before applying migrations. Back up any existing database and private storage as a pair. Stop if local migrations differ, particularly an independent 0006_homepageslide. Use a clean worktree for evaluation in that case. Never delete migrations or fake an upgrade.

~~~text
python -m pip install -r requirements-dev.txt
python manage.py check
python manage.py showmigrations hub
python manage.py migrate --plan
python manage.py migrate
~~~

On a fresh local installation, run `python manage.py setup_roles` and `python manage.py createsuperuser` once. Use the terminal prompts to set your own name and password. The role command restores standard permissions, so check customised groups before rerunning. For a known account, use the authorised reset process. Never put a password in Git, command arguments, source files or chat.

Sign in to /admin/ and create a separate named user with Active, Staff status and Content Editor. Use an authorised programme administrator for the combined site preview. No default logins or public registration are installed. The existing staff and clinical procedures still apply.

## Import from the selected HCAN collection

`Start DHEPE Nepal.cmd` uses the selected folder below by default. Set `DHEPE_SOURCE` explicitly to override that path. Keep all originals outside the web root. The selected folder has 27 photographs, five illustrated guide PDFs, one story PDF, one campaign leaflet PDF and seven campaign JPEGs. The larger archive set described in the historical inventory is unnecessary for this import.

~~~bat
set "DHEPE_SOURCE=%USERPROFILE%\Downloads\Photos & Video with Each Condition Document"
python manage.py import_dhepe_assets --source "%DHEPE_SOURCE%" --dry-run
python manage.py import_dhepe_assets --source "%DHEPE_SOURCE%" --draft --warm-images
~~~

Run the dry run first. Confirm the intended source and take a backup before a draft import. The second Python command uses the sole active staff Content Editor if there is exactly one. With multiple editors append `--editor` followed by the exact authorised username. In Windows Command Prompt, you can enter the real username once for both imports.

~~~bat
set /p DHEPE_EDITOR=Content Editor username:
python manage.py import_copd --editor "%DHEPE_EDITOR%"
python manage.py import_dhepe_assets --source "%DHEPE_SOURCE%" --draft --warm-images --editor "%DHEPE_EDITOR%"
python manage.py runserver
~~~

The COPD command is only needed for the separate bilingual teaching papers. It adds missing drafts. It does not publish. Importing the supplied set creates up to 27 photographic records and 20 educational records. Dry-run reads the source without saving drafts. Repeating the import skips existing image hashes and educational slugs, preserving edits. Retain the source archives separately. The responsive image option can take several minutes and can be rerun to fill a cold cache.

## Review and recovery

1. Compare reported counts with [image inventory](IMAGE_INVENTORY.md), [guide mapping](IEC_CONTENT_MAPPING.md) and [story mapping](PATIENT_STORY_MAPPING.md). A partial collection is allowed. If an expected source is missing, compare its unmodified bytes with the supplied collection. Unrecognised material is excluded. Use the admin workflow for a new version.
2. Inspect /review/site/en/ and /review/site/ne/ as staff. Edition and photograph permissions are separate. Test the ordinary /en/ and /ne/ URLs in a signed-out window. Neither URL grants preview access. The review site is for inspection. Use the normal contact workflow for messages.
3. Inspect private previews, including mobile crops and print proofs, before using [the release procedure](ADMIN_CONTENT_GUIDE.md). Keep drafts, proof prints, exports and screenshots restricted. Do not forward them to patients.
4. A validation failure stops the import. Records saved before the failure remain private. Correct the input and retry. Review orphaned storage only under your site's retention procedure. Do not reset the database or recreate prior approvals.

The importer reads bounded ZIP entries without extracting paths and rejects traversal, links, encrypted entries and excessive sizes. It identifies curated material by SHA-256 rather than names. A matching digest establishes file identity only. Keep private storage on a protected volume outside public routing. Serve it exclusively through the application's permission and publication checks. Do not expose the directory, a bucket listing or unrestricted cache URLs.
