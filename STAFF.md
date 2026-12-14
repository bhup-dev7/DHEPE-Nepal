# Staff and publishing guide

Open /admin/ with a named staff account. A super administrator creates users, checks professional credentials off-platform, records the reviewer's public name in first and last name, enables staff access and assigns the minimum group required. Use one group per staff member. Revoke access promptly on role changes. Running setup_roles restores the standard group permissions.

| Role | Responsibilities |
| --- | --- |
| Super Administrator | Django superuser, manages staff, audit logs and configuration. Clinical approval still requires explicit Clinical Reviewer membership and a different editor. |
| Programme Administrator | Manage programmes, confirmed events, facilities and settings. Release approved editions, schedule re-review and withdraw. |
| Content Editor | Write drafts, amend returned work and submit. |
| Clinical Reviewer | Inspect evidence and files, enter a review note, approve, return or reject. |
| Translation Editor | Create, edit and submit Nepali drafts. |
| Feedback Manager | Read, resolve and remove enquiries and feedback under the retention policy. |
| Report Viewer | View editions, histories, events, programmes and facilities without inbox or editing rights. |

## Publish an edition

1. Choose Editions and Add. Use a stable slug shared by both languages. For condition pages match the slug in the public URL to the condition field. For all other resources use a separate slug. Choose the correct format, language, audience and condition. Leave audience blank for everyone.
2. Add a title, plain-language summary, main text, relevant care-stage sections, sources and a future review deadline. For media include an accessible transcript or equivalent in the main text and embed captions before upload. Remove identifiers and metadata, check rights and scan the attachment. Maximum file size is 30 MB. Accepted extensions are .pdf, .mp4, .mp3, .jpg and .png. Use Download for review for private access.
3. Save, select the edition in the list and use Submit. A different authorised clinician selects Assess. The reviewer opens the record, records findings, saves and selects Approve, Return work or Reject. Select records in the same state for bulk operations.
4. A programme administrator checks language, version, supporting material and reviewer name before selecting Publish. Inspect the public page and download. The previous live edition in that language is withdrawn. Separate approval is required for each language. Never publish an unchecked machine translation.
5. For a new revision add another edition with the same slug and language, copying only verified material. A new version number is assigned. To remove content immediately use Withdraw. Schedule takes a live edition offline for re-review. The due date also automatically hides content and files at the start of that date in Nepal. Create a fresh edition for the next cycle. Check the staff overview daily. No email reminders are sent.
6. Review the Reviews history for decisions. Administrative changes also appear in Log entries. Reports are available through list filters. Audit data and drafts are confidential.

## Operations

Verify a facility against a reliable source, record the evidence, then mark verified. Omit unconfirmed hours or contacts. Maintain one entry per language. For programmes keep slugs consistent across languages and confirm status changes before recording them. Only confirmed upcoming events appear on programme pages. Set a notice and contact address per language in Settings.

Check Messages by category. Do not solicit health records, provide medical advice through this inbox or assume continuous monitoring. Resolve responses according to HCAN's approved process. Use only authorised channels for replies. Escalate privacy incidents to the designated lead and follow approved removal procedures.

## Editing the redesigned site

Use Settings for each language to change the home introduction, the patient education introduction, the community text, notice and contact email. Leave the introductory fields empty to use the bilingual defaults. Keep programme status and verified listings up to date. Educational claims always belong in Editions, where clinical review is recorded.

### COPD

1. Under Editions, choose **COPD teaching materials and previews** or filter by condition. Use the list's **Preview** link to open draft materials. Only staff with edition view permission can use these previews. Other materials on a preview page may also be drafts. Never send patients a staff preview or a proof.
2. For a paper choose Patient handout, Caregiver guide or another written format, then Learning paper. Set the same stable slug in the other language. Use Position to set order, and Featured to mark a priority lesson. The module uses the condition slug copd. The shared warning sheet uses copd-flare-ups. Its Warning and Today blocks supply the two levels of advice.
3. Add learning blocks below the form. Use the heading as a question and body as its answer for FAQ. Use one point per line for steps or warning signs. Use separate Action or Risk blocks with symbols for visual tiles. Position controls order within each section. Use Related with a condition slug on the module or a same-language resource slug for linked lessons. Enter an HTTPS reference, its title and the language and date consulted. Keep source summaries current too.
4. For emergency services, enter separate Contact blocks on the warning sheet for the local emergency number, facility, ambulance and other relevant local contact. Confirm each with the responsible facility. Put only the approved label and value in Heading and Body. Record verifier, source, date and locality in Verification. Never substitute an office telephone number. Check local applicability in **both** languages. A filled field cannot independently verify the service.
5. The leaflet has six Panel blocks numbered 1–6. It draws from the same-language risk, daily care, caregiver and warning sheets. Release those first. At least one documented contact is required for leaflet release. Verify all locally needed entries and print a proof before distribution. Check the outside 2/6/1 and inside 3/4/5 on landscape A4, print at actual size, flip on the short edge and test a physical fold. Long local notes or contact lists may change pagination.
6. For a Video, add an MP4, a landscape PNG or JPG poster, alt text, rights, duration, an accessible transcript in Overview and UTF-8 WebVTT subtitles. Group by Playlist and order by Position. To offer it on a particular paper add a Related block containing the paper slug. Files named by slug with a -video suffix also match automatically. Only add a device demonstration validated for the exact inhaler. Do not infer instruction from clinic footage.
7. Submit the draft. Use the named reviewer and programme release roles described above. For a replacement use **Copy to a new draft for review**. The previous publication stays online during editing. The new copy clears approval data and contact verification. Confirm every contact again. Published entries cannot be edited in place. Archive abandoned drafts or withdraw live items. Inspect Reviews for the decision history.
