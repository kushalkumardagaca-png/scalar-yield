# Atlas visual-only theme

The active stylesheet is `theme.css`. It uses the existing cream, paper, rust and brown visual language.

`atlas_design_patch.py` appends one scoped stylesheet link to the Atlas hub, directory and all 186 country pages. Country and directory bodies remain byte-identical to the original pre-observatory build. On the hub only, the subsequently user-authorized `atlas_hub_trim.py` removes the in-workbench `.at-hero` (including its note and FX strip) and `.at-pagelinks` regional lists before the stylesheet pass. A second explicit removal deletes the complete “Every economy has its own page” section, including its introductory paragraph and country cards. The comparison, ranking and board workbench, all nonselected markup, all existing scripts and all country pages remain unchanged. It adds no runtime JavaScript, toolbar, map or new interaction.

The browser gate checks all 188 pages at four widths, original controls, reduced motion, and unchanged layout modes/widths/spacing against the same pages with the stylesheet disabled.

The older `observatory.*` files and Syne/Bodoni assets are obsolete and are not emitted or linked by the current build.

`test_atlas_hub_trim.py` verifies the selected block is absent and the workbench starts at Build your comparison at four widths. The general theme invariance checks compare the stylesheet pass against the authorized trimmed baseline.

The hub hero heading is now the explicitly selected static text “186 economies. One financial atlas.”; the duplicate rotating-number span is removed. All other hero copy and styling are retained.

Tax-frame tariff bars use seven ordered cream-to-rust/brown shades, with consistent high-contrast labels, white inset separators and hatching for bands not reached. All financial values and income-range segment widths are untouched. `test_atlas_tax_band_colors.py` checks every tariff (10 countries) at four viewport widths and verifies widths against a theme-disabled baseline.

## Authorized country refresh

`atlas_country_refresh.py` now runs before the paint-only theme pass. Across all 186 countries it removes the requested hero trust/authority snippets, macro introduction, limitations section and ornamental section indices. It replaces the tax introduction on the 10 existing tariff pages with a clearly labelled, independent taxable-income sandbox. All existing financial tables, fixed payslips, original scripts, and source evidence links remain unchanged.

The sandbox accepts annual **taxable income after allowances**, not gross salary. It applies only the printed fixed marginal rates, gives a band-by-band calculation and effective rate, validates invalid inputs and offers reset to the page's existing taxable sample. It does not calculate allowances, credits, rebates, tapers, surcharges, contributions or net pay. All calculations stay in the browser; no input is sent or stored. Existing tariff verification limitations are explicitly retained. Without JavaScript, all original tables and source cards remain available.

The verification redesign preserves every original evidence statement and primary-source link in 14 measure cards, with conservative status labels, a separate period, count summary, and the complete caution/method notes. A historical annual-series match is not called current or universally verified. `site-design-validation.json` is synchronized to the authorized section removals for deployment checks.

`test_atlas_country_refresh.py` checks exact transformation scope, 186 pages at four widths, original tables/scripts, every tariff's independent Decimal reference arithmetic at sample/band-boundary/zero/high inputs, invalid entries and reset, and no-JavaScript static availability. Country source assets are `country-refresh.css` and `country-refresh.js`, emitted with content hashes. The unchanged theme-only invariance report compares against the **post-authorized-refresh** baseline, not the old unmodified country layout.
