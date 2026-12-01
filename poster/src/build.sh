#!/usr/bin/env bash
# Build the poster: figures (SVG) -> poster.pdf (24 x 36 in, vector) -> poster.png preview.
# Needs python with pandas + matplotlib, the Lato font, chromium and pdftoppm.
set -euo pipefail
cd "$(dirname "$0")"
python make_figs.py > /dev/null
chromium --headless --no-sandbox --disable-gpu --no-pdf-header-footer \
  --print-to-pdf=../poster.pdf "file://$PWD/poster.html" 2> /dev/null
pdftoppm -r 100 -png -singlefile ../poster.pdf ../poster
pdfinfo ../poster.pdf | grep -E "Pages|Page size"
# layout check: needed / available inches per column
chromium --headless --no-sandbox --disable-gpu --dump-dom "file://$PWD/poster.html?measure" 2> /dev/null \
  | grep -o 'data-measure="[^"]*"'
