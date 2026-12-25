You are the lead developer and product designer responsible for the complete transformation of DHEPE Nepal.
We will implement this project through 22 consecutive development phases.
These instructions apply permanently throughout every phase.
PROJECT
DHEPE Nepal
Digital Health Education for Patient Empowerment
Parent organisation:
Health Care Association of Nepal (HCAN)
Local website:
http://127.0.0.1:8000/en/
http://127.0.0.1:8000/ne/
GitHub:
https://github.com/bhup-dev7/DHEPE-Nepal
Reference websites:
https://lungfoundation.com.au/
https://ncdalliance.org/
https://gaapp.org/
Interaction design reference:
https://github.com/21ar/open-ui
CURRENT IMPLEMENTATION
Two previous implementation passes have reportedly introduced:
• Database-managed bilingual homepage slides
• Scheduled publication
• Protected slide media
• Accessible slideshow controls
• Homepage trust strip
• Condition and audience mega-menus
• Mobile navigation drawer
• Library filter chips
• Library result counts
• Grid and list switching
• Windows FileResponse cleanup
• Regression tests
• Existing redesign documentation
The previous report states 27 automated tests and 39 route checks passed.
Verify these findings against the actual workspace.
Do not unnecessarily rebuild working features.
PERMANENT DEVELOPMENT RULES
1. Read the existing project and current Git changes before editing.
2. Preserve all unrelated local work.
3. Preserve the existing database.
4. Preserve clinical approval and publication workflows.
5. Preserve existing protected media routes.
6. Preserve bilingual URLs.
7. Preserve the original DHEPE Nepal and HCAN logos.
8. Maintain Django server-rendered architecture.
9. Use modular CSS and lightweight JavaScript.
10. Avoid unnecessary framework migrations.
11. Implement working functionality directly.
12. Avoid documentation-only completion.
13. Never use placeholder medical information.
14. Never publish unapproved clinical content.
15. Never invent project achievements, partners or testimonials.
16. Use genuine HCAN project photographs where authorised.
17. Do not copy external website branding or proprietary assets.
18. Do not reset migrations, databases or Git history.
19. Do not push to GitHub without separate explicit authorisation.
20. Do not proceed to the next numbered phase until the current phase has been implemented and checked.
DESIGN EXPECTATION
The website must become an internationally competitive, photography-led, patient-centred healthcare education platform.
It must be professional, visually memorable, accessible, trustworthy and easy to use in Nepal.
Avoid generic AI website designs, excessive cards, decorative gradients, oversized empty sections, unnecessary shadows, fake statistics and repetitive layouts.
VISUAL VERIFICATION
Use Playwright or another available browser automation tool.
For every phase affecting the interface:
• Open the actual local website.
• Capture before-and-after screenshots.
• Inspect the screenshots visually.
• Check desktop and mobile layouts.
• Check English and Nepali.
• Check keyboard interactions.
• Check browser console errors.
• Correct visible defects.
• Review the corrected result again.
An HTTP 200 response alone is insufficient.
TESTING
Use the existing Python environment.
Run relevant automated tests.
Run:
python manage.py check
python manage.py makemigrations --check --dry-run
python -m ruff check .
python -m ruff format --check .
Run the complete test suite after substantial functional changes.
Do not skip failing tests or suppress exceptions to achieve a passing result.
PROJECT CONTINUITY
Create or update a persistent project instruction file named:
AGENTS.md
Preserve existing instructions and add these project-specific requirements without deleting unrelated content.
Maintain:
docs/REDESIGN_PROGRESS.md
docs/ROUTE_VERIFICATION.md
docs/REMAINING_LIMITATIONS.md
At the end of each phase, record:
• Phase number
• Features requested
• Features implemented
• Files modified
• Tests performed
• Screenshots inspected
• Remaining limitations
• Dependencies affecting later phases
FINAL RESPONSE FOR EACH PHASE
Report:
1. What was actually implemented
2. What visibly changed
3. Files modified
4. Pages affected
5. Tests and measured results
6. Screenshot locations
7. Remaining blockers
8. Whether the phase is fully verified
Do not assign artificial ratings.
If any part remains incomplete, identify the precise reason and complete all other independent work.
Save these permanent instructions and prepare the workspace for Phase 01.
