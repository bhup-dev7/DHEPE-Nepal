# Image inventory and release controls

The Canva search found HCAN Files and HCAN mental health project folders. Team identity and approval to republish original uploads could not be established from folder names or the returned brand kit. Drive returned Photos HCAN 2025, COPD screening, COPD SHPs, Diabetes Month Celebration and training folders. No linked website release or consent register was found. Prior candidate observations in COPD_IMAGE_VIDEO_MAPPING remain internal and unapproved. No new field photograph, staff identity or media permission was copied to the public site. A publication decision requires the original, photographer credit, licence and evidence of consent or documented non-identifiability. Recheck clinical context before placement.

* identity.webp, hcan.webp are existing organisation marks. Leave unchanged.
* courtyard 640/960/1280, communities 720/1440, family 640/1280 and copd-walk are existing illustrative scenes. They are labelled as illustrations, never reports of actual activities.
* subjects.svg and copd-icons.svg are educational symbols, not diagnostic diagrams. icons.svg uses the bundled Lucide licence. weave.svg supplies the geometric band.
* Clinical video and posters remain protected by Edition status. See the COPD inventory for draft media. No third-party stock, scraped photographs or assumed rights.

Run python manage.py import_photos to initialise the private photo-inbox. Place JPG or PNG files there plus photos.csv (UTF-8, columns filename,title,title_ne,alt,alt_ne,source,credit,placement). Rerun. Duplicates skip, invalid rows stop with the line number, and previously valid drafts stay private. Source files stay under PRIVATE_STORAGE, never static. Remove staging copies under the local retention policy. Admin controls release, order, placement and withdrawal. Use hero, menu, community, gallery, a page or condition slug. The 480px mobile and 800/1280 desktop derivatives have independent focal settings. The original is never routed. Requests check permission before reading any cached rendition.

The redesign added copd-walk-640.webp, a 640px wide, metadata-stripped mobile rendition of copd-walk.webp. The original is retained for larger screens. This is a size variant of the existing illustration, not a clinical photograph. The hero uses the original courtyard variants. No original logo file was modified.
