# AGENTS.md

## Project Memory

- UI direction: match the clean, minimal dashboard aesthetic from the `design-reference/` images. Keep a left control rail and right content area with tabs.
- Left controls required: file uploader (drop or click), options section with grid size inputs (width x height), aida count dropdown, max colours slider, and a "Make it private" toggle (default off).
- Grid size is entered as two inputs, but backend currently accepts a single `grid_size`; we use the smaller dimension for generation.
- Show fabric size needed in cm based on grid size and aida count.
- Right area: tabs for "Explore ideas" and "Your creations".
- Pattern preview flow: pixelated preview image on the dashboard; clicking "Open full pattern" scrolls to an inline PDF preview (no modal) with a Show/Hide toggle.
- Download button should be clearly visible (featured panel and preview section), and should use the generated PDF when available; fallback to the static reference PDF.
- Backend generates preview PNGs from the generated PDF (pages 1 and 2) using `pdftoppm` and serves them from `MEDIA_ROOT/previews/`.
