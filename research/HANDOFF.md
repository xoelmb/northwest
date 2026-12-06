# Handoff

## Bootstrap
Date: 2026-12-06. Scope: repository operating system, not art-historical extraction. Source registry is a set of unverified entry points. No object-level claims added. First task: audit institutional sources, then select diverse pilot records across periods/media and document rights. Record subsequent batch reports here or in research/batches/<task-id>.md, link issue and PR, and update roadmap.

## Current handoff — 2026-12-06

- Work branch `research/r00-pilot`, draft PR #2; review `research/batches/R00-001.md` through `R00-008.md` (where present). R00 remains open. Latest canonical corpus: 105 works / 449 records. Verified heritage candidates: 2,797, separate from canonical data. The owner received the normalized ZIP; it is not tracked in Git.
- Static site alpha in `docs/`, deterministic public export via `python site/build.py`; CI checks corpus, export equality, JS syntax. Browser smoke workflow tests local navigation with external image requests deliberately blocked. This does not certify external image availability or visual quality. Pages deployment awaits settings enablement.
- Next: (1) broaden rights-reviewed images (especially paintings, drawings, print and photography) and verify binary identity/delivery; (2) acquire institutional fine-art exports with explicit permissions and provenance; (3) refine interface from owner feedback; (4) resolve heritage candidates separately, do not mass-promote.
- No embeddings yet. Avoid synthetic results, invented rights or historical connections. Keep raw staging out of public export.

## R00-009 — Current handoff

Owner confirmed Pages alpha 0.1 loaded. Alpha 0.2 adds 13 works and 14 image references, bringing the totals to 118 works / 22 images / 522 structured records. Gallery mode, artist filter and tile-size control added. Confirm CI and Pages deployment; actual external image delivery still unverified. Next: more diverse creators, particularly women and 20th/21st century, permissions from institutions, high-resolution cached local image manifest and stable visual comparison. See R00-009 report. No embeddings or candidate promotions.

## R00-010 — Broad investigation layer
{"branches":20,"chronological":16,"transversal":4,"topics":104,"examples":291,"sources":83,"surveyed":92,"leads":12,"with_works":39,"with_images":17,"unique_linked_works":118,"total_works":118,"unlinked_works":[]}. Map lives in research/atlas_map.json; docs/map.html renders it. Do not deepen all topics in one sprint. Review uncovered topics across periods and select a balanced subset, inspect specialized sources and add verified records. Existing work references are editorial navigation, not proof of movement membership. Index source women was discoverable via search but direct crawl blocked. No new canonical records. CI pending.
## R00-011 — Horizontal anchors
{"works":149,"newWorks":31,"topics":106,"newTopics":2,"covered":72,"previousCovered":39,"withImages":17,"empty":34,"linkedWorks":149,"people":62,"sources":163,"records":636,"imageRefs":22,"mapSources":114}. Added a small number of documented works across gaps, plus two new topic types. Read R00-011 and map protocol. Prioritize still-empty branches and do not confuse work-linked coverage with completeness. No new image permissions, no mass promotion, human review pending.
## R00-012 — Third horizontal pass
{"works":179,"added":30,"topics":106,"covered":106,"empty":[],"newlyCovered":34,"withImages":17,"linkedWorks":179,"people":81,"sources":195,"records":737,"imageRefs":22,"mapSources":146,"partialNotes":9}. 106/106 topics anchored. Coverage notes visible in map; minimum anchor is not completeness. No new images. Next: partial topic gaps and deeper branches selectively; expand visual licensing. See R00-012.
## R00-013 — Second-layer pilot
{"works":187,"addedWorks":8,"topics":138,"firstLevel":106,"secondLevel":32,"expandedParents":14,"newImages":11,"images":33,"visualWorks":33,"topicsWithImages":37,"secondWithWorks":26,"secondWithoutWorks":6,"linkedWorks":187,"people":83,"sources":214,"records":796,"mapSources":173}. Recursive map v0.2, 14 parent topics expanded. Follow next_research_task on subtopics; don't interpret counts as completeness. 11 new image references, still no binary acquisition verified. See batch report and MAP_PROTOCOL.md.
R00-013 follow-up: recursive deep-link hashchange handling and explicit bounded image acquisition workflow added. See analysis/VISUAL_ACQUISITION.md; network probe failed in chat runtime, runner attempt to verify. Do not count unverified bytes.

Verified: browser and corpus tests passed; visual run 47627427781 acquired 11/11 preview images. Permanent receipts in analysis/visual_receipts/R00-013.json; download artifact 15977897741 before expiry or rerun manifest. Next: acquire previous 22 references, verify actual visual identity, plan durable credited image storage; no embeddings yet.