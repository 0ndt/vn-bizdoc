#!/bin/sh
# vn-bizdoc: HTML -> DOCX on macOS/Linux. Never overwrites.
#   sh scripts/export-docx.sh report.html out.docx mau.docx   # template: Pandoc, seconds
#   sh scripts/export-docx.sh report.html out.docx            # no template: Microsoft Word (macOS),
#                                                             # then writes out.mau.docx for next time
set -eu
[ $# -ge 2 ] || { sed -n '2,5p' "$0" >&2; exit 2; }
here=$(cd "$(dirname "$0")" && pwd)
abs() { echo "$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; }
html=$(abs "$1"); out=$(abs "$2")
[ -f "$html" ] || { echo "not found: $1" >&2; exit 1; }
[ ! -e "$out" ] || { echo "$2 already exists; choose a new name" >&2; exit 1; }

if [ $# -ge 3 ]; then
  command -v pandoc >/dev/null || { echo "pandoc is not installed (macOS: brew install pandoc)" >&2; exit 1; }
  tpl=$(abs "$3")
  # Work on a copy that has every style Pandoc needs; the template itself is not touched.
  tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
  python3 "$here/word-template.py" "$tpl" "$tmp/ref.docx" >/dev/null
  pandoc "$html" --from html --reference-doc="$tmp/ref.docx" --lua-filter="$here/pandoc-docx.lua" \
    --resource-path="$(dirname "$html")" -o "$out"
  echo "docx -> $out (Pandoc, template $tpl)"
  exit 0
fi

[ "$(uname)" = Darwin ] || { echo "no template: use export-docx.ps1 (Windows) or pass a template" >&2; exit 1; }
osascript - "$html" "$out" <<'OSA'
on run argv
  with timeout of 900 seconds
    tell application "Microsoft Word"
      open file name (item 1 of argv)
      set d to active document
      set s to page setup of d
      set page width of s to 595.3
      set page height of s to 841.9
      set top margin of s to 56.7
      set bottom margin of s to 56.7
      set left margin of s to 56.7
      set right margin of s to 56.7
      save as d file name (item 2 of argv) file format format document
      close d saving no
    end tell
  end timeout
end run
OSA
[ -f "$out" ] || { echo "Word did not write $out (a permission dialog may be waiting)" >&2; exit 1; }
echo "docx -> $out (Microsoft Word)"
tpl="${out%.docx}.mau.docx"
if [ -e "$tpl" ]; then echo "template kept as is: $tpl"; else python3 "$here/word-template.py" "$out" "$tpl" --a4; fi
