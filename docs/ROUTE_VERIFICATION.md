# Route verification

Use http://127.0.0.1:8000 with either /en/ or /ne/. Each relative path below is available under both prefixes. The sitemap also discovers additional public records. Search and staff sign-in are checked separately.

* /news/
* /events/
* /gallery/
* /videos/
* /
* /conditions/
* /library/
* /programmes/
* /facilities/
* /contact/
* /about/
* /about-hcan/
* /privacy/
* /terms/
* /accessibility/
* /disclaimer/
* /urgent-help/
* /mission/
* /approach/
* /methodology/
* /clinical-review/
* /editorial-policy/
* /patients/
* /caregivers/
* /health-workers/
* /institutions/
* /conditions/copd/
* /conditions/hypertension/
* /conditions/type-2-diabetes/
* /conditions/alcohol-related-liver-disease/
* /conditions/alcohol-dependence/
* /conditions/chronic-kidney-disease/
* /conditions/pneumonia/
* /tools/visit/
* /tools/family/
* /tools/discharge/
* /tools/care/
* /tools/teach/
* /programmes/after-discharge/
* /programmes/community-days/
* /programmes/family-health-action-plan/
* /programmes/patient-experience/
* /programmes/patient-navigation/
* /search/

The first post-change crawl followed 397 distinct local targets from 88 public paths and 217 from 34 authorised previews. These sets overlap. It checked same-site fragments and local static references, with no failed targets. The separate release simulation exercises 34 COPD public pages at 320, 390 and 1440. Empty states on the public test server are intentional.

Additional record-dependent paths include `library/<slug>/`, `news/<slug>/`, `events/<id>/` and `facilities/<id>/` under the language prefixes. Check the type of identifier in the current record link before using it. A matching live record is required. Public sign-in routes are /admin/login/ and /admin/login/?language=ne. No patient account is required. Admin views and /review/copd/ previews require staff permissions. The error template is shared by the error handlers.

For a quick local review, start with [English home](http://127.0.0.1:8000/en/), [Nepali home](http://127.0.0.1:8000/ne/), [English conditions](http://127.0.0.1:8000/en/conditions/), [Nepali COPD](http://127.0.0.1:8000/ne/conditions/copd/) and [the library](http://127.0.0.1:8000/en/library/).

## Additional private integration

The 90 existing public routes and sign-in views were rechecked. Staff-only routes mirror both language paths under /review/site/. Additional review coverage includes Home, condition directory, all seven conditions, 12 COPD papers plus warning sheet, Patients, Caregivers, Health workers, Institutions, About DHEPE, About HCAN, programme directory and detail, library and filters, reader, stories, gallery pages 1–3 and staff photograph and edition screens. The internal Django administration remains in English.

The reader uses /{language}/library/{slug}/ for released resources. Staff use /review/site/{language}/library/{slug}/. Images use /education/{edition}/{cover,page,thumb,panel}/{number}/ and a staff-only preview query for drafts. Originals use the existing /files/ and /review-file/ routes. The seven stories have no original file attachment. Draft access was checked independently of the menu.
