# COPD content architecture

Each language and revision is an independent Edition. Stable slugs join translations. The condition edition supplies the landing introduction. Handouts and guides supply ordered learning papers. A leaflet edition carries six panel blocks. A warning paper supplies both the prominent emergency section and the dedicated learning sheet. No product-specific doses are inferred. Additional ordered blocks store callouts, frequently asked questions, source links, associated materials, actions and contact details, reviewed with their parent. A verified contact needs evidence in the private review record. Keep phone details out of the code and out of general help text.

Video editions carry uploaded media, rights notes, thumbnail, caption track, source and duration. Their order and playlist name are editable. Uploaded files stay behind checked routes, including in preview. Use explicit consent and local hosting rights. No third-party player tracking or remote script is required.

An editor creates a draft in Editions. A translator prepares the corresponding Nepali edition. A different qualified user in Clinical Reviewer assesses the content, permissions and safety information before approval. Programme staff separately publish. Withdrawal and expiry remove content from discovery and file serving. Revision records preserve previous publications. The preview is staff-only, shows draft warnings and does not change publication status. The public path never falls back to draft clinical text.

## URL and data map

| Area | Relative path or implementation |
| --- | --- |
| COPD entry | /en/conditions/copd/ and /ne/conditions/copd/ |
| Public resources | /{language}/library/{slug}/ |
| Preview | /review/copd/{language}/{edition ID}/ behind staff and edition permissions |
| Files | /files/{ID}/ for current releases, /review-file/{ID}/ for authorised staff |
| Streaming | /copd-media/{ID}/picture/, /file/ or /subtitles/. Preview mode checks the staff session. Single byte ranges support seeking. |
| Draft content | hub/copd/education.json and hub/copd/lessons, imported by import_copd into the existing revision system |
| Display | hub/copd/views.py, hub/templates/copd, hub/static/copd.css and hub/static/copd.js |

The 13 paper slugs start with copd- and end with understanding, risks, symptoms, spirometry, daily-care, clean-air, inhalers, flare-ups, activity, wellbeing, caregiver, hospital and oxygen. The introduction uses copd. The print guide uses copd-leaflet. The two additional media slugs are copd-risks-video and copd-daily-care-video.

Migration 0003 adds extended Edition fields and ordered LearningBlock records. Migration 0004 permits an empty position in the editor, defaulting to 100 when saved. Migration 0005 adds optional home copy to Setting. Existing tables and identifiers are retained. No migration inserts approvals or deletes records. The importer is a separate step. A previously used slug-language pair is always preserved. Keep the database and private storage together in backups. Do not reverse migrations on a populated database without first exporting affected data.

The six-panel document shares current source blocks with four teaching sheets in its language. A missing, withdrawn or overdue dependency, or absence of documented contacts on the warning sheet, removes it from public listings, sitemap and public file access. Recheck the combined layout after a source update. The editorial system verifies fields and roles, not a clinician's qualifications, local service availability or the truth of field evidence.
