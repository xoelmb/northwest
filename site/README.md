# NORTHWEST alpha

Static, no framework or server. Open docs/index.html locally (the data is bundled as JS). The browser fetches only the eight specifically reviewed Wikimedia Commons file references; no other remote artwork requests. Wikimedia permits hotlinks, but they are not reliable long term; later replace with fixed, locally hosted, attributed snapshots after checking content and checksums. No images have been downloaded. Metadata-only entries remain accessible. Search and filters run locally, and every record links to item-level evidence.

Build: `python site/build.py`. Check: `python site/build.py --check` and `node --check docs/app.js`. Generated docs/data.js is checked in so GitHub Pages can serve it without a build service. Update it after any canonical changes. Candidate heritage data is not part of this public export. A chronological grouped mural is implemented; not a continuous proportional time axis or zoomable image wall yet. No UMAP or historical network inference.

Publish preview: repository Settings → Pages → Build and deployment → Deploy from a branch → research/r00-pilot → /docs → Save. Do this only when owner elects to publish draft research. Expected project URL is https://xoelmb.github.io/northwest/ after successful Pages deployment. Publication has not been configured or verified from the connector. After review/merge, change source to main /docs. Galician interface; source titles and some technical metadata retain source language/English.

Next: test keyboard, mobile and browser rendering; enrich visual records by exact artwork identity and rights; localize remaining metadata; integrate separate candidate discovery view; add zoom/compare once visual density supports it.
