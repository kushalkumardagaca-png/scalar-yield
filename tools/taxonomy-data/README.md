# Meaningful browsing taxonomy

`meaningful-taxonomy.json.gz` is a versioned classification snapshot used by the release builder. It covers exactly the 30,456 retained instrument IDs, not the older wider CSV inventory. It does not supply prices, NAVs, financial fields or chart observations.

## Structure

Five asset families replace the previous security-label categories as the primary browsing taxonomy:

- Equities: reference-reported issuer sector, with reference industry retained as an instrument attribute.
- ETFs: reference-reported exposure/category group and category, preserving leverage/strategy information rather than guessing exposure from a title.
- Mutual funds: AMFI scheme category and scheme structure. Direct/regular and growth/distribution remain instrument attributes and do not determine the mandate lane.
- Foreign exchange: explicitly recorded base currency.
- Commodities: explicitly recorded commodity family.

The snapshot records original category/lane, classification method, match evidence, source URLs and source-content hashes. Unresolved records belong to explicitly unverified lanes. A symbol without a corroborating identity is not enough. Community classifications are not independent official verification, suitability assessments, current holding audits or listing-status checks.

## Rebuilding

`python tools/build_meaningful_taxonomy.py` regenerates the snapshot from cached inputs in `/home/user/.cache/taxonomy-rebuild`: the selected workbook metadata, FinanceDatabase per-exchange classification CSVs, AMFI scheme reference, and MIT attribution. The original release archive supplies immutable original IDs/category/lane relationships. The release pipeline consumes the checked-in snapshot offline; it does not depend on these external sources being available during deployment.

FinanceDatabase is distributed under the included MIT licence. AMFI is used for corroborating scheme identity/category, not financial observations.

## Rendering and safety

`meaningful_taxonomy_patch.py` runs after the existing approved financial renderer. It generates genuine lane memberships, category landing pages, instrument breadcrumbs/classification evidence/related links, a downloadable assignment register, and redirects for retired batch URLs. The Market navigator receives this generated catalogue. Old mixed batches redirect to their asset-family category; pretending each batch maps to one sector would be misleading.

Instrument URLs, saved financial bodies, chart JSON and calculator JSON must remain unchanged. Worker ownership remains per instrument (20,000 / 10,456), independent of the new lane boundaries. No new instrument assets are packed into a full Worker. Shared category/lane pages and CSS are served by Pages.

`test_meaningful_taxonomy.py` checks exact membership, all detail financial hashes, copies/URLs, 8,904,983 observations, redirects, asset sizes and Worker capacities. Browser gates additionally exercise category navigation, search, asynchronous selection, learning controls and responsive layouts.

## Approved 18-category revision

`approved-plan.md` is the accepted category/lane/count table (18 categories, 92 lanes).
`approved-membership.json.gz` freezes every reviewed instrument ID exactly once.
`source-taxonomy-v1.json.gz` preserves all previous reference evidence and paths.
Run `python tools/build_approved_taxonomy.py` to reproduce the current taxonomy without a network request or price import.
Every non-commodity category has at least four lanes and every such lane has at least 80 records.
Commodity Benchmarks is the explicit exception: one lane with all 66 retained benchmarks.

Category boundaries and lane sizes are not financial equivalence or risk claims. Index and thematic subgroups use explicit scheme-name terms alongside the original AMFI family. Tenor ranges describe the original named term, not remaining maturity. Unresolved records remain in Classification Review; a legacy leveraged label is a review cue, never verification.

The Market control uses a three-column capsule panel and a separate lane flyout anchored beside its selected capsule. Both hover and click/touch are supported, with Escape, outside-click dismissal, keyboard navigation, reduced-motion support and non-Popover-API fallback. Single-lane categories link directly. Old mixed groups redirect to `/market/`; a single-category old group redirects to its matching category.
