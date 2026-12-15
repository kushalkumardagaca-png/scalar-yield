# Market-data completeness and refresh contract

Review date: 5 November 2026. This is an implementation requirement and feasibility record, **not an enabled scheduler or a claim of live coverage**.

## Hard constraint
Zero rupees; no billing credentials, paid subscriptions, renewing trials, automatic upgrades, scraped paid terminals, shared keys or account rotation. A free endpoint is not evidence of public redistribution rights. Missing coverage is not fixed by polling more often.

## Requested versus current
The user requests all applicable fields for every actual instrument, refreshed every 10–120 seconds, on first page load, or on reload. Current connections remain 3 daily EIA observations plus 56 monthly World Bank series, delivered as published snapshots. Reloading the current site does **not** fetch a new upstream quote. No new automatic refresh has been enabled by this review.

135,837 of the 187,807 inventory rows are synthetic planning slots. They cannot be assigned actual market quotes until replaced by verified identities. Fields must be evaluated by instrument type: futures open interest and expiry do not apply to a spot benchmark, and daily NAV does not become an intraday tradable quote.

## Required update architecture when a source qualifies
1. Verify exact publisher/exchange identity, currency, unit, instrument type and (for derivatives) contract expiry.
2. Establish permitted public website display, attribution, caching and redistribution conditions.
3. Record provider update frequency independently from our request interval. Polling frequency never changes observation frequency.
4. Use shared server-side caching with batched requests where permitted. Do not make one upstream request per visitor per symbol. Keys stay server-side.
5. Check quota feasibility for every batch: a continuous two-minute refresh is 21,600 requests per 30 days **per batch**; ten-second refresh is 259,200. Include market hours, batching and actual plan rules rather than assuming all instruments update per request.
6. Refresh an open live panel only where the feed, rights and quotas support it. Pause when hidden and back off on failures/429. On-load/reload requests use cache-aware revalidation, not unrestricted provider calls.
7. Display source observation time, data delay, most recent successful fetch time and stale/error state separately. An unchanged observation is not presented as a fresh market tick.
8. Preserve a dated cached value on failure with an explicit stale label; never change source/benchmark silently or buy fallback data.
9. Derive statistics only when sufficient matching observations exist; no monthly-to-intraday candles or copied proprietary technical rating. A true session close can be absent while the session is open.

## Evidence from official sources
- NSE publishes tariffs and licensing for public display, including real-time and snapshot products. Multiple polling sources do not remove exchange display rights: https://www.nseindia.com/static/nse-data-and-analytics/data-information-vending and https://nsearchives.nseindia.com/web/mediaattachment/2026-03/NSE_Pricing_file_-_Domestic_clients_20260309171343.pdf . No NSE paid product enabled.
- CoinGecko describes free/demo limits and endpoint caching; the public API FAQ describes typical 1–5 minute caches, not a universal ten-second feed: https://www.coingecko.com/en/api and https://support.coingecko.com/hc/en-us/articles/4538807536665-How-often-does-data-get-updated-or-refreshed . Exact coin-ID joins, current rights and request budgets are not yet verified for our records. Do not treat this as a connected source.
- EIA's API requires a free registration key: https://www.eia.gov/opendata/documentation.php . The existing key-free daily price downloads are not live transaction feeds.
- World Bank publishes monthly commodity observations: https://www.worldbank.org/en/research/commodity-markets . On-load checks cannot turn these into live or daily OHLC data.

## Acceptance gate
Do not mark an instrument fully connected until applicable field-by-field coverage, identity, access tests, rights, quotas, freshness labels and failure behavior are checked. The durable per-record status remains in instrument-source-register.csv.gz. Unverified candidates and synthetic identities must remain separate from connected instruments.

## Expanded source and chart requirement
Research target: 20 candidates per actual instrument per applicable data field. This is a research target, not 20 verified independent feeds, and no duplicate source rows will be manufactured to meet it. Preserve publisher lineage: mirrors of one feed are not independent confirmation. Prefer an authoritative source per field; use complementary sources and equivalent fallbacks only when identity, rights and definitions match.

TradingView is the preferred hosted-chart option for exact supported symbols. Its official widget data FAQ states that it offers no general market-data API, widgets cannot accept our data, some symbols are unavailable, and paying for a personal account does not upgrade widget data rights. Its charting libraries require our own data. Official references: https://www.tradingview.com/widget-docs/faq/data/ and https://www.tradingview.com/charting-library-docs/latest/getting_started/product-comparison/ . Widget attribution must remain; do not scrape widget candles or technical ratings into the table. Chart-provider delays must be labelled separately from table timestamps.

All 118 commodity chart mappings are explicitly pending in commodity-chart-mapping.csv; no TradingView symbol has been invented. Existing World Bank benchmarks must not silently become COMEX or MCX futures charts. External widgets cannot load in the offline workspace viewer; any future embedded draft needs an honest fallback and network-enabled browser testing. No new widgets or feed integrations are enabled by this requirement record.
