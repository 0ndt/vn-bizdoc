#!/bin/sh
# vn-bizdoc: export HTML -> PDF on macOS/Linux with headless Chrome/Chromium/Edge.
# Usage: sh scripts/export-pdf.sh report.html [report.pdf]   (BROWSER_BIN overrides the browser)
set -eu
[ $# -ge 1 ] || { echo "usage: $0 file.html [file.pdf]" >&2; exit 2; }
[ -f "$1" ] || { echo "not found: $1" >&2; exit 1; }
html="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
out="${2:-${html%.*}.pdf}"
case "$out" in /*) ;; *) out="$PWD/$out" ;; esac

browser="${BROWSER_BIN:-}"
if [ -z "$browser" ]; then
  for c in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
           "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge" \
           "/Applications/Chromium.app/Contents/MacOS/Chromium"; do
    [ -x "$c" ] && { browser="$c"; break; }
  done
fi
if [ -z "$browser" ]; then
  for c in google-chrome chromium chromium-browser microsoft-edge; do
    command -v "$c" >/dev/null 2>&1 && { browser="$c"; break; }
  done
fi
[ -n "$browser" ] || { echo "No Chrome/Chromium/Edge found; set BROWSER_BIN" >&2; exit 1; }

# Print to a temporary file first: a failed run must not destroy an earlier PDF.
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
url="$(python3 -c 'import pathlib,sys; print(pathlib.Path(sys.argv[1]).as_uri())' "$html")"
"$browser" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="$tmp/out.pdf" "$url" 2>/dev/null || true
[ -s "$tmp/out.pdf" ] || { echo "Headless browser produced no PDF" >&2; exit 1; }
mv "$tmp/out.pdf" "$out"
echo "OK -> $out ($(wc -c < "$out" | tr -d ' ') bytes)"
