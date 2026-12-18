# Kindred Works — Claude design source

Source files of the "Kindred Works website" redesign in Claude
(https://claude.ai/artifact/611qX1hmzMhCrSiVmQUKN7), pulled 2026-12-18.

- `*.dc.html` — one file per page, plus shared `Header` / `Footer` and `Phone*` mobile frames.
- `canvas.json` — canvas layout.
- `ds/kindred-works/` — design tokens (colours, type, spacing).

These open in Claude, not a plain browser: images and the font are referenced as
`/_blob/…` and live inside Claude, and pages pull in `Header`/`Footer` via `<dc-import>`.
The static site at the repo root is the separate WordPress mirror.

A plain-HTML build that opens in any browser is in `../redesign/`.
