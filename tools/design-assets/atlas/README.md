# Atlas visual-only theme

The active stylesheet is `theme.css`. It uses the existing cream, paper, rust and brown visual language.

`atlas_design_patch.py` appends one scoped stylesheet link to the Atlas hub, directory and all 186 country pages. Every body byte, existing script, data payload, control, section and link remains identical to the original pre-observatory build. It adds no runtime JavaScript, toolbar, map or new interaction.

The browser gate checks all 188 pages at four widths, original controls, reduced motion, and unchanged layout modes/widths/spacing against the same pages with the stylesheet disabled.

The older `observatory.*` files and Syne/Bodoni assets are obsolete and are not emitted or linked by the current build.
