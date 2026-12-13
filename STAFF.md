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
