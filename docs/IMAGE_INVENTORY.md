# Image inventory and release controls

## Earlier redesign baseline

The Canva search found HCAN Files and HCAN mental health project folders. Team identity and approval to republish original uploads could not be established from folder names or the returned brand kit. Drive returned Photos HCAN 2025, COPD screening, COPD SHPs, Diabetes Month Celebration and training folders. No linked website release or consent register was found. Prior candidate observations in COPD_IMAGE_VIDEO_MAPPING remain internal and unapproved. No new field photograph, staff identity or media permission was copied to the public site. A publication decision requires the original, photographer credit, licence and evidence of consent or documented non-identifiability. Recheck clinical context before placement.

* identity.webp, hcan.webp are existing organisation marks. Leave unchanged.
* courtyard 640/960/1280, communities 720/1440, family 640/1280 and copd-walk are existing illustrative scenes. They are labelled as illustrations, never reports of actual activities.
* subjects.svg and copd-icons.svg are educational symbols, not diagnostic diagrams. icons.svg uses the bundled Lucide licence. weave.svg supplies the geometric band.
* Clinical video and posters remain protected by Edition status. See the COPD inventory for draft media. No third-party stock, scraped photographs or assumed rights.

Run python manage.py import_photos to initialise the private photo-inbox. Place JPG or PNG files there plus photos.csv (UTF-8, columns filename,title,title_ne,alt,alt_ne,source,credit,placement). Rerun. Duplicates skip, invalid rows stop with the line number, and previously valid drafts stay private. Source files stay under PRIVATE_STORAGE, never static. Remove staging copies under the local retention policy. Admin controls release, order, placement and withdrawal. Use hero, menu, community, gallery, a page or condition slug. The 480px mobile and 800/1280 desktop derivatives have independent focal settings. The original is never routed. Requests check permission before reading any cached rendition.

The redesign added copd-walk-640.webp, a 640px wide, metadata-stripped mobile rendition of copd-walk.webp. The original is retained for larger screens. This is a size variant of the existing illustration, not a clinical photograph. The hero uses the original courtyard variants. No original logo file was modified.

## Supplied collection reviewed on 25 December 2026

All 260 photographic entries were visually reviewed in private contact sheets. The four ward archives contained 143 HEIC images. The COPD archive added seven JPEGs, the Rasuwa archive 109 JPEGs and the standalone health-post portrait one WebP. Seven additional campaign JPEGs are educational illustrations and are counted separately. The Rasuwa word-processing document was excluded.

SHA-256 identified 11 redundant copies across ten groups, giving 249 unique originals. A perceptual comparison also flagged 20 pairs of non-identical, visually similar frames for inspection. These pairs are not additional exact duplicates. Selection favoured readable gestures, context, dignity, sharpness and meaningful interaction. The import set holds 27 unique, optimised and assigned photographs. The remaining 222 unique originals were held out. None was approved for public use. All 27 await a rights, consent, caption and placement decision.

The originals remain unchanged outside the public application. The importer corrects orientation, strips metadata and keeps the native ratio up to 1920 pixels. The private cache contains 486 WebP, AVIF and JPEG renditions at 320, 480, 640, 960, 1280 and 1600 pixel bounds without upscaling. Original EXIF, GPS and XMP are not carried forward. The gallery uses the same records. No gallery copy grants a second release. The portrait stays in the institutional pathway.

### Source to website mapping

Every row requires documented publication rights, consent or a justified exemption, and a bilingual caption check. The result describes the protected review installation. No source images are in this repository.

| Source filename | Page | Placement | Category | English caption | Public status | Review requirement | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IMG_5616.HEIC | Home | hero | counselling | A health worker discusses printed information with two people outside a clinic. | Pending | Rights, consent and caption | Private preview |
| IMG_5388.HEIC | Home | hero | breathing | A health worker sits beside a woman using a breathing test mouthpiece. | Pending | Rights, consent and caption | Private preview |
| IMG_5344.HEIC | Home | hero | screening | A health worker checks a woman's blood pressure with an arm cuff. | Pending | Rights, consent and caption | Private preview |
| IMG_5606.HEIC | Home | hero | counselling | Three people sit together for a conversation during a clinic visit. | Pending | Rights, consent and caption | Private preview |
| IMG_5635.HEIC | Home | hero | education | Four participants hold illustrated information leaflets. | Pending | Rights, consent and caption | Private preview |
| IMG_5598.HEIC | Patients | patients | screening | A health worker and a visitor sit outside with the hills behind them. | Pending | Rights, consent and caption | Private preview |
| IMG_5613.HEIC | Caregivers | caregivers | counselling | Two visitors speak with a seated health worker. | Pending | Rights, consent and caption | Private preview |
| 470284663_17936803508950988_8316214425185081988_n.jpg | Health workers | health-workers | training | A facilitator leads a small group discussion in a sunlit room. | Pending | Rights, consent and caption | Private preview |
| IMG_5778.webp | Institutions | institutions | support | A team presents boxes of supplies at the entrance of a health post. | Pending | Rights, consent and caption | Private preview |
| IMG_5646.HEIC | About hcan | about-hcan | team | The outreach team stands together with the HCAN banner. | Pending | Rights, consent and caption | Private preview |
| IMG_5558.HEIC | Home | community | rural | Terraced slopes and villages below a Himalayan ridge. | Pending | Rights, consent and caption | Private preview |
| IMG_5515.HEIC | Library | library | education | Community members share their printed lung health booklets. | Pending | Rights, consent and caption | Private preview |
| IMG_5685.HEIC | Condition | hypertension | screening | A health worker checks the gauge during a blood pressure measurement. | Pending | Rights, consent and caption | Private preview |
| IMG_5626.HEIC | Condition | copd | breathing | A clinician supports a breathing assessment using a handheld device. | Pending | Rights, consent and caption | Private preview |
| IMG_5326.HEIC | Programmes | programmes | outreach | Visitors wait in a community health facility. | Pending | Rights, consent and caption | Private preview |
| IMG-20261005-WA0165.jpg | Conditions | conditions | counselling | Two women discuss health information in front of an awareness banner. | Pending | Rights, consent and caption | Private preview |
| IMG_5546.HEIC | About | about | team | The field team gathers at the end of an outreach session. | Pending | Rights, consent and caption | Private preview |
| IMG_5761.HEIC | COPD paper | copd-activity | breathing | Two participants use handheld breathing trainers during a demonstration. | Pending | Rights, consent and caption | Private preview |
| 471396693_17938325054950988_8855037101826150971_n.jpg | COPD paper | copd-spirometry | breathing | A health worker offers guidance during a breathing test. | Pending | Rights, consent and caption | Private preview |
| IMG_5630.HEIC | COPD paper | copd-clean-air | rural | An open-sided shelter overlooking the hills hosts a community session. | Pending | Rights, consent and caption | Private preview |
| 51.jpeg | Gallery | gallery | team | A group stands with a health camp banner in a courtyard. | Pending | Rights, consent and caption | Private preview |
| IMG-20261006-WA0012.jpg | Gallery | gallery | screening | A health worker places a small device on a participant’s finger. | Pending | Rights, consent and caption | Private preview |
| IMG-20261008-WA0033.jpg | Gallery | gallery | screening | A health worker positions a blood pressure cuff at a screening table. | Pending | Rights, consent and caption | Private preview |
| IMG_5484.HEIC | Gallery | gallery | breathing | A health worker steadies a breathing test device beside a window. | Pending | Rights, consent and caption | Private preview |
| IMG_0739.HEIC | Gallery | gallery | team | A community health team holds a banner outside a stone building. | Pending | Rights, consent and caption | Private preview |
| IMG_0761.HEIC | Gallery | gallery | outreach | A member of the team stands at a health facility entrance. | Pending | Rights, consent and caption | Private preview |
| IMG-20261005-WA0097.jpg | Gallery | gallery | counselling | A visitor and a staff member talk across a classroom desk. | Pending | Rights, consent and caption | Private preview |

### Video assessment

IMG_5622.MOV is a landscape 1920 × 1080 HEVC clip of roughly half a second with a fragment of AAC audio. Two people are visible. It provides no complete lesson or usable narration. No release evidence was supplied. It was excluded without creating a public derivative. The additional 15 Rasuwa MP4 files were inventoried only for import purposes. None was attached, released or treated as a validated clinical demonstration. Existing captioned COPD teaching media retain their review workflow.

## Phase 02 selected source review, 26 December 2026

The current source is the extracted Downloads folder `Photos & Video with Each Condition Document`. Each of its 41 files matched the existing manifests. The folder contains 27 photographs, seven campaign JPEGs and seven PDFs. There are no video files in this set. The larger archive inventory above records earlier work.

The photo selection stands after visual review. Keep the discussion, breathing test, blood pressure check, clinic conversation and leaflet group in that order for the five homepage slides. Keep the landscape at the community section. Keep teaching, institutional, patient, caregiver, programme and library photos in the matching audience and topic sections. The supplementary camp banner, screening desk, equipment and outdoor facility scenes stay in the gallery and corresponding secondary placements. Do not infer a diagnosis from a photograph or pair a subject with a fictional case.

Private review evidence is in `private/phase02/` including the three contact sheets, poster sheet, seven PDF sheets and bilingual slide comparisons. All 27 records are pending. Gallery membership, a matching file hash and a successful preview provide no publication permission.

### Public release update · 26 December 2026

The owner's subsequent confirmation supersedes the historical pending status in the table. All 26 present originals matched the stored digests and were released for public display through Django. The missing facility entrance file IMG_0761.HEIC remains unreleased. Check the current Photographs administration list for individual status, expiry and page placement.

### Three further releases · 26 December 2026

These three photographs were supplied separately from the earlier set. The owner requested publication and confirmed consent for all three. These database identifiers refer to the existing local database only. For the current release state, use Photographs in Django admin.

| Record | Scene | Public placements in both languages | Gallery category |
| --- | --- | --- | --- |
| 28 | Medicine desk | Patients and gallery | Counselling |
| 29 | Guided breathing test | COPD and gallery | Respiratory health |
| 30 | Outdoor blood sugar check | Homepage slide 6, type 2 diabetes and gallery | Community screening |

The gallery URLs at release are `/en/gallery/#photo-28` and `/ne/gallery/#photo-28` for the start of this group. Pagination may change with future edits. Select a thumbnail to see the complete image. No diagnosis is attributed to anyone pictured.

### Phase 02 follow-up · Animated header logo · 26 December 2026

The owner supplied `vid.mp4` specifically for the public header. The 848 × 478 source contains a DHEPE Nepal logo animation. `hub/static/dhepe-header.mp4` is its four-second 480 × 198 web copy with excess vertical padding and audio removed. `hub/static/dhepe-header.webp` is the matching still. The original source, `identity.webp` and `hcan.webp` are retained.

### Phase 02 follow-up · Continuous header logo · 26 December 2026

The four-second `dhepe-header.mp4` now returns to its first frame over the final third of a second. The matching poster is unchanged. Only the public upper-left header uses this silent loop.

### Phase 02 follow-up · Footer logo · 26 December 2026

The owner supplied `logo .jpeg` for the public footer. `hub/static/dhepe-footer.jpeg` is a byte-for-byte copy at 1448 × 1086. CSS hides the unused white top and bottom bands. The original assets remain available for other placements.
