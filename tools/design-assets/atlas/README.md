# Atlas visual-only theme

The active stylesheet is `theme.css`. It uses the existing cream, paper, rust and brown visual language.

`atlas_design_patch.py` appends one scoped stylesheet link to the Atlas hub, directory and all 186 country pages. Country and directory bodies remain byte-identical to the original pre-observatory build. On the hub only, the subsequently user-authorized `atlas_hub_trim.py` removes the in-workbench `.at-hero` (including its note and FX strip) and `.at-pagelinks` regional lists before the stylesheet pass. A second explicit removal deletes the complete “Every economy has its own page” section, including its introductory paragraph and country cards. The comparison, ranking and board workbench, all nonselected markup, all existing scripts and all country pages remain unchanged. It adds no runtime JavaScript, toolbar, map or new interaction.

The browser gate checks all 188 pages at four widths, original controls, reduced motion, and unchanged layout modes/widths/spacing against the same pages with the stylesheet disabled.

The older `observatory.*` files and Syne/Bodoni assets are obsolete and are not emitted or linked by the current build.

`test_atlas_hub_trim.py` verifies the selected block is absent and the workbench starts at Build your comparison at four widths. The general theme invariance checks compare the stylesheet pass against the authorized trimmed baseline.

The hub hero heading is now the explicitly selected static text “186 economies. One financial atlas.”; the duplicate rotating-number span is removed. All other hero copy and styling are retained.

Tax-frame tariff bars use seven ordered cream-to-rust/brown shades, with consistent high-contrast labels, white inset separators and hatching for bands not reached. All financial values and income-range segment widths are untouched. `test_atlas_tax_band_colors.py` checks every tariff (10 countries) at four viewport widths and verifies widths against a theme-disabled baseline.
