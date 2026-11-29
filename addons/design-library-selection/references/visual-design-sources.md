# Visual design sources

Use these references when a requested interface needs visual direction, or the user asks for a Hairline figure or Geist typography. Apply any existing project design system first. Choose roles for typography, spacing and color from the content and tasks. Build a distinct composition and use meaningful labels, visible states and a clear primary action.

## Hairline

Hairline is Lucas Marques's library and authoring method for small, pointer-responsive isometric line figures. It suits an explainer, illustration or empty state when the subject benefits from a gesture. Keep task information and controls available without the figure, and provide a still presentation when motion is reduced. [Hairline v0.5.1 source](https://github.com/lucasmarkes/hairline/tree/37d2e78dcb333ab30c3338e28ed4a690364ea014)

- For a new figure, read [the original create method](visual-design/hairline/hairline-create/METHOD.md), then the linked-by-name guidance and relevant example in that directory. Build only the figure source. Keep the upstream bench and kernel intact. Run its adjacent `build.mjs` and `validate.mjs` by absolute path from the project directory.
- To rebuild a supplied, trusted SVG, read [the original adopt method](visual-design/hairline/hairline-adopt/METHOD.md), then follow create from its source-reading step directly in the current session. Use adjacent `read.mjs` with an existing browser setup, or inspect the authorized SVG locally for its salient parts and proportions. Respect third-party marks and permissions.
- Check rest, pointer response, frame, narrow size, theme, and the figure's reduced-motion presentation in the consuming browser. Run the upstream `look.mjs` with `HAIRLINE_LOOK_CACHE` pointing to an existing directory from which Node resolves `playwright-core`, if available. The upstream verifier attempts an npm install if it cannot resolve the dependency. Use the installed browser and manual checks from `look.md` when a dependency install is outside scope. Report which checks actually ran.

The two methods and their support files come with the [MIT license](visual-design/hairline/LICENSE). The upstream instruction files are stored as `METHOD.md` for on-demand reading through the selected `01`.

## Geist

Vercel's Geist design system is a reference for role-based typography and consistent interface states. Use a small type scale. Combine size, weight, line height and tracking by role, and prefer ordinary semantic HTML for the structure. Set a project-specific palette, composition and identity. [Vercel Geist design system](https://vercel.com/geist/introduction), [Geist typography](https://vercel.com/geist/typography).

The [local Geist font files](visual-design/geist/) include Sans for general interface text, Mono for measurements or code, and Serif when editorial reading or display needs it. Copy only the faces used into the project's assets with the [OFL license and notice](visual-design/geist/LICENSE.txt). Use a self-hosted `@font-face` with `font-display: swap` and an appropriate system fallback. Verify the actual rendered face and weight in the browser. [Geist font v1.9.2 source](https://github.com/vercel/geist-font/tree/ef2597cfc42f4797676df105517ccc0a1cfa6569), [local source and file hashes](visual-design/SOURCES.json).

## Check the result

Render at narrow and wide widths. Test keyboard focus, actionable targets, zoom/reflow, normal text contrast and contrast for controls and their states. Readable body copy, sufficient line spacing and a restrained line length support prolonged reading. Use color with text or another visible cue for status. Check actual state changes, supported themes and reduced motion where the interface handles motion. [WCAG 2.2 recommendation, 12 December 2024](https://www.w3.org/TR/2024/REC-WCAG22-20241212/), [U.S. Web Design System typesetting guidance](https://designsystem.digital.gov/components/typography/).
