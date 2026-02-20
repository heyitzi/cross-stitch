# AGENTS.md

## Project Memory

- UI direction: match the clean, minimal dashboard aesthetic from the `design-reference/` images. Keep a left control rail and right content area.
- Left controls required: file uploader (drop or click), options section with grid size inputs (width x height), aida count dropdown, max colours slider, and a "Make it private" toggle (default off).
- Grid size is entered as two inputs, but backend currently accepts a single `grid_size`; we use the smaller dimension for generation.
- Show fabric size needed in cm based on grid size and aida count.
- Remove History/Share buttons and remove Explore ideas / Your creations tabs for now.
- Pattern section is a single area (no titles): show the pixelated thumbnail, buttons for Show preview and Download PDF, and the generation characteristics.
- Preview should be rendered as inline images (PNG pages) on the page, not an embedded PDF.
- Download button should be clearly visible and should use the generated PDF when available; fallback to the static reference PDF.
- Colours used in stats should reflect actual colors in the generated pattern (not a static value).
- Backend generates preview PNGs from the generated PDF (pages 1 and 2) using `pdftoppm` and serves them from `MEDIA_ROOT/previews/`.

## Workflow

- When the user asks to "start the server", assume activating the project virtualenv first (without asking), then run the server.
