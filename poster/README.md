# Poster: What Decides Acceptance in Speculative Decoding?

CS 2680 final project poster, 24 x 36 in (portrait).

- `poster.pdf`: print file, vector, 24 x 36 in, fonts embedded
- `poster.png`: preview (2400 x 3600 px)
- `src/poster.html`: poster source (HTML + CSS, printed to PDF with headless Chromium)
- `src/make_figs.py`: draws the six figures in `src/figs/` from the summary CSVs in `src/data/`
- `src/export_entropy.py`: writes `entropy_dist.csv` and `entropy_accept.csv` (entropy in bits) from the raw
  step logs, which are not in this repo; the other CSVs come from the project's analysis tables
- `src/build.sh`: rebuilds everything and checks that each column fits the page
- `src/assets/seas-logo.svg`: official Harvard SEAS logo, unmodified
- `DESIGN.md`: design notes and the check against the Harvard Catalyst poster rubric

Rebuild: `cd src && ./build.sh` (needs Python with pandas and matplotlib, the Inter 4 static fonts, `chromium` or Chrome, `pdftoppm`).

The chart palette is the blue-red research palette (steel blue / salmon / brick; checked for colour-blind separation).
Variants (same content, built into `variants/`): `cd src && ./build.sh pastel original classic`.
`pastel` and `original` (the first cobalt / vermilion / teal palette) swap the chart palette (figures in `src/figs/<name>/`,
page opened as `poster.html?palette=<name>`); `classic` is the boxed conference template (`poster.html?theme=classic`).
Combine with `+`, e.g. `./build.sh classic+pastel`.
