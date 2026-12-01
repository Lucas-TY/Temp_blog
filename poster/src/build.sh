#!/usr/bin/env bash
# Build the poster: figures (SVG) -> poster.pdf (24 x 36 in, vector) -> poster.png preview.
# Variants: ./build.sh pastel original classic classic+pastel -> ../variants/poster-<name>.pdf/.png
#   pastel | original = chart palette (figs/<name>/; default is blue-red), classic = boxed conference template.
# Needs python with pandas + matplotlib, chromium or Google Chrome, and pdftoppm.
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python}"
CHROME="${CHROME:-}"
if [ -z "$CHROME" ]; then
  if command -v chromium >/dev/null 2>&1; then
    CHROME="chromium"
  elif command -v google-chrome >/dev/null 2>&1; then
    CHROME="google-chrome"
  elif [ -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ]; then
    CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
  else
    echo "Error: chromium or Google Chrome not found" >&2
    exit 1
  fi
fi

"$PYTHON" make_figs.py > /dev/null
"$CHROME" --headless=new --no-sandbox --disable-gpu --no-pdf-header-footer \
  --print-to-pdf=../poster.pdf "file://$PWD/poster.html" 2> /dev/null
pdftoppm -r 100 -png -singlefile ../poster.pdf ../poster
pdfinfo ../poster.pdf | grep -E "Pages|Page size"
# layout check: needed / available inches per column
"$CHROME" --headless=new --no-sandbox --disable-gpu --dump-dom "file://$PWD/poster.html?measure" 2> /dev/null \
  | grep -o 'data-measure="[^"]*"'

# variants (arguments), built after the default poster
[ "$#" -gt 0 ] && mkdir -p ../variants
for v in "$@"; do
  q=""
  for part in ${v//+/ }; do
    case "$part" in
      classic) q+="&theme=classic" ;;
      pastel | original) PALETTE="$part" "$PYTHON" make_figs.py > /dev/null; q+="&palette=$part" ;;
      *) echo "Error: unknown variant $part" >&2; exit 1 ;;
    esac
  done
  url="file://$PWD/poster.html?${q#&}"
  "$CHROME" --headless=new --no-sandbox --disable-gpu --no-pdf-header-footer \
    --print-to-pdf="../variants/poster-$v.pdf" "$url" 2> /dev/null
  pdftoppm -r 100 -png -singlefile "../variants/poster-$v.pdf" "../variants/poster-$v"
  echo "$v: $(pdfinfo "../variants/poster-$v.pdf" | grep -E '^Pages' | tr -s ' ')"
  "$CHROME" --headless=new --no-sandbox --disable-gpu --dump-dom "$url&measure" 2> /dev/null \
    | grep -o 'data-measure="[^"]*"'
done
