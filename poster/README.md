# Poster: What Decides Acceptance in Speculative Decoding?

CS 2680 final project poster, 24 x 36 in (portrait).

- `poster.pdf`: print file, vector, 24 x 36 in, fonts embedded
- `poster.png`: preview (2400 x 3600 px)
- `src/poster.html`: poster source (HTML + CSS, printed to PDF with headless Chromium)
- `src/make_figs.py`: draws the six figures in `src/figs/` from the summary CSVs in `src/data/`
- `src/build.sh`: rebuilds everything and checks that each column fits the page
- `src/assets/seas-logo.svg`: official Harvard SEAS logo, unmodified
- `DESIGN.md`: design notes and the check against the Harvard Catalyst poster rubric

Rebuild: `cd src && ./build.sh` (needs Python with pandas and matplotlib, the Lato font, `chromium`, `pdftoppm`).
