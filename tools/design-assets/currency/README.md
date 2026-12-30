# Native, single-currency website presentation

## What changes

The shared footer has a searchable upward-opening currency selector, with an initial default from the Cloudflare IP-country code. A manual choice applies immediately to the loaded page, other open tabs and subsequent pages for the session. There is no translation feature, URL change or third-party widget. Currency choice is **not** a change of tax jurisdiction or a promise of local retail pricing.

Monetary amounts are shown **once**, in the selected currency: headings, embedded examples, monetary instrument facts, lane reference prices and moving averages, related quote strips, GDP figures, calculator monetary outputs and supported monetary entries. Currency units, per-tonne/per-unit bases and amounts inside headings are adapted together. Percentages, dates, quantities, RSI, interest rates, votes and other nonmonetary figures are not FX-converted. Abstract CU lane exercises use the chosen display denomination, not an invented exchange rate for CU. Unsupported or ambiguous source units are never guessed.

The shared chart factory derives a new presentation series from an immutable saved payload. Its price axis and monetary indicators use the display currency; percentage indicators keep their meanings. Changing currency rebuilds the chart view. This is **today's displayed reference FX applied to the saved prices**, not a historical FX-adjusted return series. Existing source JSON is unchanged. The chart's original source data must not be overwritten or resaved as converted history.

## Source-data and arithmetic safety

The runtime uses native shadow-text spans. Their unslotted light DOM holds the original source text; the rendered/accessibility tree holds only the selected-currency presentation. Source textContent, data-raw-value, JSON, sorting inputs, fixed tariffs and original calculations remain unchanged. This avoids both the previous duplicate conversion line and the unsafe practice of feeding converted display text into existing source-currency arithmetic. There is no conversion ::after pseudo-element.

Known monetary calculator inputs have visible selected-currency proxies. On user input, their amounts are converted back into the source currency before the existing financial formula runs. Quantity/percentage/time inputs are never proxied as money. The source inputs retain their identifiers and form names; proxies have distinct IDs and accessible labels. Reset buttons and source updates synchronize the visible entry. Existing standalone calculator engines are held in their original INR basis internally; page-only currency selectors are replaced by the shared display denomination. The footer is the session-wide control. Input conversion precision is at most eight source decimals; display entries use at most six decimals.

Selecting original currencies or losing usable rates removes the display layer and restores visible source values/inputs. No new currency symbol may be attached to an unconverted number. With JavaScript disabled, original source data remain available.

## Local pricing: verified source first, benchmark otherwise

The user selected **verified local prices where available; converted benchmarks otherwise**. We do not estimate GST, customs, brokerage, gains tax, delivery, making charges or premiums from an exchange rate. No new local-retail-price provider or blanket tax model is introduced in this release. Existing exchange/instrument quotes keep their original product and market meaning. A USD gold benchmark converted to INR is not represented as an Indian tax-inclusive retail gold quote. Disclosures in the market workspace/footer identify converted benchmarks and the exclusion of local taxes/fees unless a verified source explicitly includes them.

A future first-party source adapter may attach an editorially verified, exact-product local quote to the same monetary component:

```html
<strong data-money-value="100" data-money-currency="USD"
        data-money-unit="/gram" data-instrument-id="provider-exact-product-id"
        data-local-quote='{"verified":true,"country":"IN","currency":"INR","instrument":"provider-exact-product-id","unit":"/gram","asOf":"YYYY-MM-DD","source":"https://provider.example/actual-quote","value":8800,"taxTreatment":"Exact inclusion statement from the source"}'>USD 100/gram</strong>
```

The example is a schema illustration, **not a real quote**. Publish it only after verifying instrument identity, purity/form, delivery basis, source, observation date, country and tax inclusion. The runtime accepts it only for the same product, unit and IP country, a supported currency, a finite nonnegative price, HTTPS provenance and an observation within seven days. It converts that verified local quote to the chosen display currency if needed. Wrong-country, stale, unsupported or incomplete metadata fall back to the converted source benchmark. Source provenance and tax-treatment wording are included in the accessible description. A country price is not fabricated where this verified source data do not exist.

## Rates, privacy and persistence

`/api/display-currency` is handled by the existing Pages Worker. It uses `request.cf.country` (coarse country, not GPS or a separate IP-lookup API). The 255-country mapping is from Unicode CLDR current tender data: https://github.com/unicode-org/cldr-json/blob/main/cldr-json/cldr-core/supplemental/currencyData.json ; terms: https://www.unicode.org/license.txt .

Reference FX is fetched server-to-server from https://open.er-api.com/v6/latest/USD . Attribution/docs: https://www.exchangerate-api.com/docs/free . Cross rates use `amount / USD_rates[source] * USD_rates[target]`. The footer links the provider and shows its rate date. The edge caches rates only for one hour; the country-bearing response is private/no-store. Raw visitor IP, cookies and request headers are not forwarded to the provider. Stale rates (over seven days), invalid data and unavailable feeds leave original values visible with an explicit unavailable status.

Manual choice uses a functional SameSite=Lax session cookie (Secure on HTTPS) plus sessionStorage; it is not written to persistent localStorage. BroadcastChannel synchronizes open tabs. A currency switch uses already-loaded rates and does not wait for another network request.

## Universal build and acceptance

`currency_preference_patch.py` runs in the common publisher after existing Atlas/Commodity patches and before manifests/Worker packages. It adds content-hashed CSS/JS dependencies to all 30,798 generated pages, including 30,456 instrument pages. Removing the two dependency tags exactly restores every previous document. Future pages using this pipeline inherit the feature. Explicit future-money components can opt in with `data-money-value`, `data-money-currency`, and optional `data-money-unit`; future monetary inputs may use `data-money-currency` too.

- `test_currency_edge.mjs`: private country response, rates-only shared cache, country defaults, no IP forwarding, stale/offline failures, actual generated Worker routing and static-route preservation.
- `test_currency_preference.py`: every document/source hash, five country defaults, 20 responsive drop-up cases, search/keyboard, session/tab navigation, source values/quantities/calculations, monetary units, no-JS and offline fallback. Polling functions respect production CSP.
- `test_currency_single_display.py`: actual shadow-rendered single amounts, the reported homepage headings, accessibility/no duplicate pseudo-values, source invariance, input round trips, chart-derived values, Italy's original tariff in the selected display currency, all 29 native calculator/desk pages, all 92 lanes, 18 instrument categories, local-quote provenance validation and safe fallback.

Development-only `SY_CURRENCY_SOURCE=1` intercepts assets and writes only a debug report; it cannot satisfy publication acceptance. Real hashed assets must pass before publication, and production requires exact-commit CI SUCCESS/production_verified plus live browser acceptance.
