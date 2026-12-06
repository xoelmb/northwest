# Data contract v0.1

Canonical records are UTF-8 JSON Lines in data/records/{type}.jsonl. One record per line, stable opaque IDs with type prefix (work:, person:, style:, place:, source:, image:, relation:). IDs are never recycled; merge via explicit redirects in later schema revisions. Separate source assertions from records. See schema.json for the initial machine contract. Empty files are valid and do not imply research coverage.

Types: work (includes objects/buildings), person (or collective), style (including movement/period/technique with classification), place, source, image, relation. Every non-source record requires source IDs. All links resolve to corpus IDs. Dates are intervals with precision and notes; signed years use historical BCE negative notation, no year zero. Unknown values omitted or null, never invented. Names and descriptions can be localized via language maps. Rights for image assets are independent of object rights; public display only if explicitly cleared and attributed. Non-cleared images are metadata-only.

Evidence status: lead, sourced, corroborated, disputed. Editorial status: draft, machine_checked, human_reviewed. Neither implies the other. Relations specify type, evidence and confidence; visual similarity computed separately under analysis/ and not stored as historical influence.

Schema is provisional; preserve backwards compatibility or document migration and version change. Run python pipelines/validate.py from root (standard library only). It checks basic record integrity and rights requirements; it cannot judge historical truth. Keep large images and derived arrays outside git unless justified; prefer manifest and reproducible scripts. Public builds must exclude restricted content and fixtures.
