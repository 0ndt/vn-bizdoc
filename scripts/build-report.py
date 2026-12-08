#!/usr/bin/env python3
"""vn-bizdoc: assemble the master HTML from a body fragment, a source list and figures.

    python3 scripts/build-report.py body.html --sources sources.json --out Bao-cao-X.html

In the body:
    [[key]]                          citation; numbered in order of first use
    {{fig:name|width|caption}}       embeds <figures>/name.png (width in px; caption optional)

sources.json: {"key": ["Mô tả nguồn", "https://..."], ...}

Writes UTF-8 with BOM, appends the source appendix, then checks the golden rules.
Exit code 1 when a check fails (the file is still written so it can be inspected).
"""
import argparse
import base64
import datetime
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("body")
    ap.add_argument("--sources", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--figures", help="folder with the PNG files (default: img/ next to the body)")
    ap.add_argument("--template", default=str(HERE.parent / "assets" / "template.html"), help="supplies the <style>")
    ap.add_argument("--accessed", default=datetime.date.today().strftime("%d/%m/%Y"), help="dd/mm/yyyy")
    ap.add_argument("--banned", help="text file, one banned word or phrase per line")
    args = ap.parse_args()

    body_path = pathlib.Path(args.body)
    figures = pathlib.Path(args.figures) if args.figures else body_path.parent / "img"
    body = body_path.read_text(encoding="utf-8-sig")
    sources = json.loads(pathlib.Path(args.sources).read_text(encoding="utf-8-sig"))
    style = re.search(r"(?s)<style>.*?</style>", pathlib.Path(args.template).read_text(encoding="utf-8-sig"))
    if not style:
        sys.exit(f"No <style> block in {args.template}")

    def figure(m):
        name, width, caption = m.group(1).strip(), m.group(2).strip(), (m.group(3) or "").strip()
        png = figures / f"{name}.png"
        if not png.is_file():
            sys.exit(f"Missing figure: {png}")
        data = base64.b64encode(png.read_bytes()).decode()
        alt = re.sub(r"\s*\[\[[\w-]+\]\]|<[^>]+>", "", caption).replace('"', "'") or name
        out = f'<p class="fig"><img width="{width}" src="data:image/png;base64,{data}" alt="{alt}"></p>'
        return out + (f'\n<p class="cap">{caption}</p>' if caption else "")

    body = re.sub(r"\{\{fig:([^|}]+)\|(\s*\d+\s*)(?:\|([^}]*))?\}\}", figure, body)

    order = []

    def cite(m):
        key = m.group(1)
        if key not in sources:
            sys.exit(f"Unknown source key: [[{key}]]")
        if key not in order:
            order.append(key)
        n = order.index(key) + 1
        return f'<a href="#ref{n}">[{n}]</a>'

    body = re.sub(r"\[\[([\w-]+)\]\]", cite, body)

    appendix = ""
    if order:
        items = "\n".join(
            f'<li id="ref{i}">{sources[k][0]}. <a href="{sources[k][1]}">{sources[k][1]}</a></li>'
            for i, k in enumerate(order, 1))
        appendix = ('\n<h2 class="pb">PHỤ LỤC. NGUỒN THAM KHẢO</h2>\n'
                    f'<p class="note">Truy cập ngày {args.accessed}.</p>\n<ol class="src">\n{items}\n</ol>')

    h1 = re.search(r"(?s)<h1[^>]*>(.*?)</h1>", body)
    title = re.sub(r"<[^>]+>", "", h1.group(1)).strip() if h1 else body_path.stem
    doc = ('<!DOCTYPE html>\n<html lang="vi">\n<head>\n<meta charset="UTF-8">\n'
           f"<title>{title}</title>\n{style.group(0)}\n</head>\n<body>\n{body.strip()}{appendix}\n</body>\n</html>\n")
    pathlib.Path(args.out).write_text("﻿" + doc, encoding="utf-8")

    # Checks run on what a reader sees: no style, no tags, no URLs.
    visible = re.sub(r"(?s)<style>.*?</style>|<!--.*?-->|<!DOCTYPE[^>]*>", " ", doc)
    visible = re.sub(r"https?://[^\s<\"]+", " ", re.sub(r"<[^>]+>", " ", visible))
    problems = []
    for label, token in (("em dash", "—"), ("tilde", "~"), ("unresolved marker", "[["),
                         ("unresolved figure", "{{")):
        if token in visible:
            problems.append(f"{label}: {visible.count(token)}")
    if args.banned:
        for word in pathlib.Path(args.banned).read_text(encoding="utf-8-sig").splitlines():
            word = word.strip()
            hits = len(re.findall(re.escape(word), visible, re.I)) if word else 0
            if hits:
                problems.append(f'banned "{word}": {hits}')

    unused = [k for k in sources if k not in order]
    print(f"{args.out}: {len(order)} sources cited, {doc.count('<table')} tables, {doc.count('<img ')} figures")
    if unused:
        print("unused sources (not listed in the appendix): " + ", ".join(unused))
    if problems:
        print("FAILED checks: " + "; ".join(problems))
        sys.exit(1)
    print("checks passed")


if __name__ == "__main__":
    main()
