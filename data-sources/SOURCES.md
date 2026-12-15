# Scalar Yield — durable market-data source register

Reviewed 5 November 2026. This is the source and coverage record, not a promise of universal market coverage.

## Cost rule
Use zero-cost access only. No paid account, payment method, auto-renewing trial or automatic upgrade is configured. A third party can change its availability, pricing, limits or license; **free forever cannot be guaranteed**. A failure must retain the previous dated observation with a stale warning, or report unavailable—not invent a quote or silently buy access. Hosting quotas and availability also cannot be guaranteed forever.

## Files
- `providers.json`: access, official source/terms links, validation state and limitations.
- `instrument-source-register.csv.gz`: **187,807 rows**, one per inventory ID, with name, candidate sources, connection status, official source ID where known, frequency, dates, rights evidence and remaining work. This is gzip-compressed CSV, not a ZIP workbook. Read with Python `gzip.open(..., 'rt')` and `csv.DictReader`.
- `coverage.json`: counts that distinguish a working snapshot, an unverified candidate and a synthetic slot.
- `commodity-coverage.csv`: all 118 commodity records and exact source coverage.
- `commodity-snapshot.json`: dated observations and release-level source URLs/SHA256.
- `inventory-commodities.csv`: existing commodity catalog metadata, not a verified contract master.
- `tools/refresh_commodity_data.py`: free, key-free official download refresh. Requires `requests`, `pymupdf`, `xlrd`. From repository root: `python data-sources/tools/refresh_commodity_data.py --as-of YYYY-MM-DD`. It refreshes only the snapshot; no automatic deployment or scheduled job is enabled. Rebuild and publish the site through the mandatory publish process afterward; rerun the register builder to synchronize coverage.

## Connected now
Three EIA daily spot observation series (Brent, WTI, Henry Hub) and 56 World Bank monthly averages. Data-source IDs are not exchange contract IDs. World Bank PDF series have publisher names but no official numeric instrument code in the price table; these remain unassigned, never disguised internal IDs. Source observation dates, units and frequency travel with the values.

The World Bank dataset catalog explicitly identifies CC BY 4.0. Give attribution, link source/license and identify Scalar Yield calculations; no endorsement implied. EIA reuse policy permits its data with acknowledgment, except protected third-party material; source links and attribution remain visible. Do not copy publisher logos/artwork or treat a general policy as blanket approval for unrelated products.

## Gaps and non-equivalences
59 commodity records still have no verified free exact-series connection. A list of publisher names is not proof of a working API. No source is asserted to provide free live quotes, session OHLC, technical ratings and official contract identifiers for every commodity or all inventory records. Daily spot observations and monthly averages cannot supply session trading candles. JKM is not the Japan LNG import average; TTF is not a generic European gas average; spot metal, exchange futures and a household retail price are different observations.

135,837 records are rule-built planning slots, not identified financial instruments. Other real-name records still require exact identity joins and public-display/data-rights checks. SEC is a filings/identity candidate, not a live stock-quote source. CoinGecko, AMFI, ECB and USGS entries are candidates, not claimed integrations or license approvals. Do not infer a source-ID join from ticker/name alone.

The downloaded latest World Bank workbook was dated later than the trusted review date and is excluded. The connected monthly observations are extracted from dated published PDF releases no later than 2026-11-05; each release URL/hash is recorded. Missing observations are not filled with zero, interpolation or another benchmark.

## Site behavior
Commodity table lists all 118 items, is searchable and internally scrollable at 50-row capacity. Selection reveals information below it. Published observations, changes, period statistics and range-position meter are labeled by their true meaning. Range meter is not a trading signal. Trading OHLC is explicitly not supplied. Snapshots update only when the refresh and publish process is run; no continuous/live update claim is made.


## Requested automatic updates
See `REFRESH-POLICY.md` for the all-applicable-fields requirement, 10–120-second versus on-load modes, zero-cost/rights constraints, quota arithmetic and acceptance gates. These modes are requested, not yet enabled. The currently deployed snapshots do not fetch new upstream data on reload.


## Field-level commodity evidence
`commodity-field-coverage.csv` records 32 field checks for each of 118 commodity rows. `commodity-derived-observations.json` contains supported arithmetic from existing dated observations, with period definitions preserved. It does not claim new feed connections or public-display permissions. Rebuild with `tools/build_field_coverage.py`.

`twenty-provider-access-audit.json` and `.csv` contain a reproducible 20-provider access investigation, not twenty validated sources for every field. HTTP 200 is not proof of dataset access, symbol match or redistribution rights. Re-run `tools/audit_twenty_providers.py` to check access; requests do not bypass provider blocks.


## Cross-asset source discovery
`cross-asset-source-research.json` records 34 access probes spanning all eight inventory asset classes; a successful page request is not a working quote API or public-display permission. `all-instrument-research-queue.csv.gz` includes all 187,807 records with relevant discovery-source families, explicitly not exact joins or 20 validated sources per field.

`public-identity-evidence.csv` contains unique exact-normalized-name matches from public Nasdaq listing directories. They require exchange, temporal and security-type review before adoption and do not change feed-connection counts. `public-payload-validation.json` records date exclusions; downloaded payload dates beyond the trusted 2026-11-05 cutoff are not ingested as current values. `research-samples/` contains bounded downloaded metadata samples for reproducibility, not approved website data.
