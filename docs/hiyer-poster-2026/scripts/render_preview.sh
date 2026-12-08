#!/bin/bash
# Preview: render the .pptx itself with LibreOffice (Liberation Sans stands in for Arial, with the same metrics),
# then rasterise the PDF. Needs libreoffice-impress and poppler-utils.
# usage: scripts/render_preview.sh HIYER_poster_Williams_draft.pptx /tmp/preview preview.png [dpi]
set -e
rm -rf "$2"; mkdir -p "$2"
cp "$1" "$2/poster.pptx"
(cd "$2" && timeout 300 soffice --headless --convert-to pdf poster.pptx >/dev/null 2>&1)
pdftoppm -png -r "${4:-96}" -singlefile "$2/poster.pdf" "$2/poster"
cp "$2/poster.png" "$3"
