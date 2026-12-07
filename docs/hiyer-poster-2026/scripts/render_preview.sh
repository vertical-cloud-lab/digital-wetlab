#!/bin/bash
# Preview without PowerPoint or LibreOffice: rebuild the slide as HTML and screenshot it with headless Chrome.
# usage: scripts/render_preview.sh HIYER_poster_Williams_draft.pptx /tmp/preview preview.png
set -e
here=$(cd "$(dirname "$0")" && pwd)
rm -rf "$2"; python3 -P "$here/preview_html.py" "$1" "$2"
timeout 120 google-chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=2563,1920 --screenshot="$(realpath "$3")" "file://$2/preview.html" >/dev/null 2>&1
