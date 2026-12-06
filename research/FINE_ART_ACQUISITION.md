# Fine-art acquisition track

Objective: build a distinct visual corpus in parallel with built heritage. First collect object-level facts and stable IDs, then images only where the individual file's reuse license is explicitly compatible. A gallery must not masquerade as an open-image dataset.

## Scale targets (not commitments)
100 diverse verified paintings/works on paper → 1,000 candidate records from authorized/open exports → review and deduplicate. Report counts by creator, date, medium, school, institution, rights status and inclusion relationship. Limit dominant artists in discovery sampling while retaining full oeuvres for within-artist analyses.

## Request to institutions
Ask for permitted machine-readable catalogue metadata (CSV/JSON/IIIF) with inventory ID, title, author authority ID, creation date range, support/technique, style/school, provenance, item URL and image rights/credit. Ask about research versus public display versus model embedding permissions, attribution, request limits and preferred access. No emails sent yet.

## Data architecture
Source exports stay as separate licensed partitions. Candidate identity is provider + native inventory. Curated records cite the item and retain the original date/medium. Across collections, reconcile author IDs and title/date/dimensions; don't merge on title alone. Do not equate catalogue location with creation location or artist nationality. External works require documented Galician relevance. Unknown rights mean link to institution, not copied image. No synthetic visual assets presented as artwork.

## Priority gaps
Medieval/early modern murals and polychromy; nineteenth-century academic and popular painting; women artists (e.g. María Roesset Mosquera, Elena Olmos, Elena Gago as leads); independent workshops, small museums and diaspora; graphic arts (Castelao, Díaz Baliño, print and book design); post-2000 painting. Maintain both institutional canon and lesser-known makers.
