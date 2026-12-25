# DHEPE content administration

## First local sign-in

An empty active staff superuser query says nothing about ordinary staff who may already exist. Check the project folder, environment and database first. Never replace a live database to troubleshoot login. With your intended local development configuration and a backup, run these commands from the project root.

    python manage.py migrate --plan
    python manage.py migrate
    python manage.py setup_roles
    python manage.py createsuperuser

Use createsuperuser only for initial authorised setup. Pick your own username and enter the password privately at the prompt. Sign in at /admin/ with the exact username. If an account already exists, use the authorised password reset procedure or the local changepassword command. No default password is shipped. setup_roles restores standard group permissions. Review any customised group permissions first.

To import the COPD drafts, create a separate named active staff account in Users, assign Content Editor and use its exact username after --editor. For example, if its actual username is hcan.editor, run python manage.py import_copd --editor hcan.editor. EDITOR_USERNAME is a placeholder. Translation Editor alone cannot import both languages. The import never publishes drafts. STAFF.md explains clinical review, withdrawal, re-review and file controls.

## Programme administration

* Use Settings for each language to edit the introductory copy, contact, notice, first condition and home section visibility. The default site uses approved organisation branding and illustration fallbacks.
* Photographs accepts a private JPG or PNG. Provide both titles and descriptions, source, credit, location if verified, visible captions, focal percentages and placement. Use hero for the lead panel and a destination slug for its action. Lower position comes first. Save as a draft and inspect the protected thumbnail. Never paste consent forms, names of patients or private URLs in public fields. See IMAGE_INVENTORY for batch import. Cancel permission, withdraw consent or archive to remove a photo and dependent stories.
* In Updates, create a news item or community story per language with a shared slug. Use the image selector and add a private consent reference for stories. Use only non-clinical copy. Link an approved resource by slug. Set start and expiry in Nepal time. Choose Released only after editorial checks. Archive to withdraw. The start date determines when a released item appears.
* In Programmes, record the true status and optional verified location and timeline. Do not list a proposal as active. Use a public source for any achievement. Add confirmed Events in the programme language. Check dates, Nepal start time, place, remote attendance and registration link separately.
* Verify facility details before marking them verified. Add the source, confirmation date, directions, optional service details and recheck date. Remove the verification flag if in doubt. No directions or hours are inferred.
* Feedback Manager sees consented messages. Resolve or remove them under HCAN procedures. Avoid patient identifiers and clinical advice through this inbox. Do not export private proofs or admin screenshots.

## Daily review

Read the staff overview, check upcoming deadlines and missing translations. Compare the public language routes after publication. Clinical reminders are dashboard counts only. Staff administration stays in English with bilingual sign-in and separate content fields.
