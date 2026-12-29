# Native session currency preference

This is a Scalar Yield implementation, not a translation widget. It does not translate content or change URLs, languages, instrument data, calculator entry currencies, chart series, or source amounts.

## Placement and preference

A native Currency control mounts below the existing footer publication logo/copyright (`.site-footer .ft-pub .ft-facts`). Its searchable list opens **upward** in a viewport-clamped portal. Users can filter by code, English currency name or country, use pointer or keyboard controls, choose original currencies, and restore the location default. Manual choices use a functional, secure-when-HTTPS, SameSite=Lax **session cookie** plus sessionStorage. No persistent localStorage preference is used. Open tabs synchronize via BroadcastChannel. No account, raw IP or precise location is stored by this feature.

## Geography and rates

`/api/display-currency` runs in the existing Pages Worker. It uses Cloudflare's coarse `request.cf.country` country code, not browser GPS or an external IP service. Country-to-currency mappings come from Unicode CLDR supplemental currencyData, using current tender entries (no `_to` date). Source: https://github.com/unicode-org/cldr-json/blob/main/cldr-json/cldr-core/supplemental/currencyData.json . Unicode data terms: https://www.unicode.org/license.txt . Unsupported/unknown countries retain original amounts until a choice is made.

Reference rates come server-to-server from the already-used public ExchangeRate-API open USD feed: https://open.er-api.com/v6/latest/USD . Attribution/docs: https://www.exchangerate-api.com/docs/free . The footer links to the provider and shows the observation date. The edge caches **only rates** for one hour; the country-bearing API response is private and no-store. Browser session caching also expires after one hour. Raw visitor headers/IP/cookies are not forwarded to the rates provider. Feed failure, invalid data or rates more than seven days old leave source amounts unchanged; no estimated substitute rate is invented. Cross rates are `amount / USD_rates[source] * USD_rates[target]`.

## Financial safety

The primary monetary amount is never replaced. Reference equivalents are rendered using a `data-sy-fx` **CSS pseudo-element**, so original text nodes, `textContent`, values, numerical attributes, table sort inputs, calculations and instrument links remain intact. Percentages, counts, quantities, multiples, indices, missing values and ambiguous currencies are not treated as money. Explicit source currency/unit metadata drives fact/register adapters; generic detection accepts only a complete, unambiguous monetary expression. `$` and `¥` require a known appropriate source context; currency fractions/scales that are not explicitly modelled are not guessed. Per-tonne and other existing quote bases are retained. Charts stay in source currencies, and historical source amounts use the displayed reference-rate date rather than pretending to be historical FX conversions. Calculator input currencies and financial outputs remain primary source values; equivalents may appear separately alongside monetary outputs.

All future monetary components can opt in explicitly without editing the runtime:

```html
<strong data-money-value="100" data-money-currency="USD" data-money-unit="/tonne">100</strong>
```

Only the declared numerical amount is converted; the source text remains unchanged.

## Universal publication integration

`currency_preference_patch.py` runs in the common publisher after country/commodity patches and before final manifests/worker packages. It adds one content-hashed CSS and one JS dependency to **every** generated main page and instrument page, including future pages that use the same publication pipeline. Every original HTML body is proven byte-identical, and removing just these two head tags exactly restores the previous document. Future footer templates should retain `.site-footer` (and preferably `.ft-pub .ft-facts`). API routing is added explicitly to `_routes.json`; ordinary static routes and instrument routing retain their original handling.

Acceptance: `test_currency_edge.mjs` checks geography, isolated shared rates caching, no IP forwarding, failures, stale data, method handling and the actual generated router. `test_currency_preference.py` verifies every source document, five location-default scenarios, 20 responsive drop-up cases, searchable/keyboard control, session-only persistence, unchanged URLs/source values/quantities/percentages/calculations, live-updated reference equivalents, unit bases, zero-JavaScript source availability, rate failure, and the future component contract. Live mode additionally verifies the real private edge endpoint and reference feed. The publication gate requires these proofs, and staging/production verification checks immutable assets, endpoint behaviour and dependencies on tested pages.
