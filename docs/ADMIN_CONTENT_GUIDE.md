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

## Illustrated learning and field photography

See [private import](MEDIA_IMPORT_GUIDE.md). Use the staff overview to open the populated English and Nepali previews. The brown strip identifies unapproved content. A Content Editor can review editions. A Programme Administrator can inspect both editions and photographs. Staff preview is never a publication decision.

* In Photographs, review the thumbnail, English and Nepali title, alt text, caption and credit. Record only verified location, date and programme. Use placement hero, position, note and destination to control a homepage story. Other placements are listed in the image inventory. Choose a gallery category and gallery inclusion separately. Check desktop and mobile focus percentages on both views. Replace an image by adding a new record and archiving the old one.
* Record permission and the consent decision with private evidence. Exemption applies only if nobody is identifiable. Review the publication window and approved flag. Permission, consent, evidence, approval, archive state and time are all checked on public requests. Withdraw permission or archive to remove access. Avoid association with a diagnosis or a fictional character.
* In Editions select Illustrated health guide, Fictional learning story or Lung health collection. Use the stable slug, language, audience, condition, optional second condition and position. Upload guides as PDF. For awareness assets use PDF, JPG or PNG. Save first, then inspect the page and panel previews. A four-page A4 guide using the supplied layout has 11 panels. Other layouts use full pages. Provide an accessible equivalent in Overview for full-page resources.
* Edit recognised headings and text with the numbered section controls. For fiction use the five separate narrative fields. Never attach the complete manuscript. Check reading order, numbers, Nepali spacing and accessible text against the source. Confirm local contacts separately. Use clean final artwork in place of draft-marked PDFs. Check any historical campaign content for current accuracy.
* Save content changes first. File and text changes may clear earlier checks. Record rights and evidence in the private release checks, including comprehension testing for stories. Confirm Reader verified in a separate save. Submit for independent clinical review. A different authorised reviewer must assess the work. A Programme Administrator releases an approved edition. Each translation has its own decision. Copy an edition for revision. Withdrawal or a due review removes access to public downloads and rendered pages.
* After release verify the condition, audience and library pages in both languages. English navigation identifies Nepali-only resources explicitly. Never mark an English document as available without its own reviewed source.
Photographs: record real permission, verified consent or exemption and supporting evidence on the individual photograph. Check publication dates. Select eligible rows, approve, then publish separately. Unpublish retains approval; archive clears it. Restore returns eligible archived items to private drafts. For placement, supply a section slug such as hero or hypertension. For ordering, enter a starting number; selected records are renumbered in display order.

### Upload to a website section

On Windows, if the local database has no active staff, the owner can double-click `Set up DHEPE admin.cmd` to set up the first administrator interactively. Keep the existing server running. Use assigned staff accounts for routine changes.

1. Open **Staff workspace → Upload photograph**. Choose a JPG, JPEG, PNG, WebP, HEIC or HEIF file. The importer corrects orientation, limits size and removes image metadata.
2. Choose **Website section**, position and optional gallery inclusion. On the homepage select a slideshow destination. Enter both languages, source, credit and permission evidence. Save the record.
3. In **Photographs**, select the eligible records, choose **Approve eligible photos without publishing**, then **Publish eligible approved photos**. Check the English and Nepali page links and sign out to verify the public view. Use **Unpublish** to take a released photo offline.
4. Use **Upload resource** for a guide, poster or video. Follow the existing clinical workflow. Uploading a file into the storage directory alone never grants publication.
