#!/usr/bin/env python3
"""vn-bizdoc: turn a .docx into a Pandoc reference document.

Usage: python3 scripts/word-template.py source.docx mau.docx [--a4]

Keeps the styles, headers and page setup of the source, drops its body text and
pictures, and adds the styles Pandoc writes with (tables, body text) only when the
source does not define them. --a4 also forces A4 with 2 cm margins (use it for a
file Word made from HTML, which comes out as US Letter). Never overwrites.
"""
import os
import re
import sys
import zipfile


def border(side):
    return f'<w:{side} w:val="single" w:sz="4" w:space="0" w:color="666666"/>'


def para(style_id, name, ppr="", rpr=""):
    return (f'<w:style w:type="paragraph" w:styleId="{style_id}"><w:name w:val="{name}"/>'
            f'<w:basedOn w:val="Normal"/><w:qFormat/><w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>')


BODY = '<w:spacing w:before="120" w:after="120"/><w:jc w:val="both"/>'
STYLES = {
    "BodyText": para("BodyText", "Body Text", BODY),
    "FirstParagraph": para("FirstParagraph", "First Paragraph", BODY),
    "Compact": para("Compact", "Compact", '<w:spacing w:before="40" w:after="40"/>',
                    '<w:sz w:val="21"/><w:szCs w:val="21"/>'),
    "Table": ('<w:style w:type="table" w:styleId="Table"><w:name w:val="Table"/><w:qFormat/><w:tblPr><w:tblBorders>'
              + "".join(border(s) for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
              + '</w:tblBorders><w:tblCellMar><w:left w:w="100" w:type="dxa"/><w:right w:w="100" w:type="dxa"/>'
              '</w:tblCellMar></w:tblPr><w:tblStylePr w:type="firstRow"><w:rPr><w:b/></w:rPr>'
              '<w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="ECECEC"/></w:tcPr></w:tblStylePr></w:style>'),
}
A4 = ('<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" '
      'w:left="1134" w:header="708" w:footer="708" w:gutter="0"/>')


def main():
    args = [a for a in sys.argv[1:] if a != "--a4"]
    if len(args) != 2:
        sys.exit(__doc__)
    src, dst = args
    if os.path.exists(dst):
        sys.exit(f"{dst} already exists; choose a new name")
    with zipfile.ZipFile(src) as zin:
        parts = {n: zin.read(n) for n in zin.namelist()}

    styles = parts["word/styles.xml"].decode("utf-8")
    added = [k for k in STYLES if f'w:styleId="{k}"' not in styles]
    styles = styles.replace("</w:styles>", "".join(STYLES[k] for k in added) + "</w:styles>")
    parts["word/styles.xml"] = styles.encode("utf-8")

    doc = parts["word/document.xml"].decode("utf-8")
    sects = re.findall(r"<w:sectPr\b.*?</w:sectPr>", doc, re.S)
    sect = sects[-1] if sects else "<w:sectPr></w:sectPr>"
    if "--a4" in sys.argv:
        sect = re.sub(r"<w:pg(?:Sz|Mar)\b[^>]*/>", "", sect).replace("</w:sectPr>", A4 + "</w:sectPr>")
    doc = re.sub(r"<w:body>.*</w:body>", lambda _: f"<w:body><w:p/>{sect}</w:body>", doc, flags=re.S)
    parts["word/document.xml"] = doc.encode("utf-8")

    # Body pictures and links go with the body; header/footer parts keep their own.
    rels_name = "word/_rels/document.xml.rels"
    rels = parts[rels_name].decode("utf-8")
    drop = re.compile(r'<Relationship\b[^>]*relationships/(?:image|hyperlink)"[^>]*/>')
    parts[rels_name] = drop.sub("", rels).encode("utf-8")
    used = b"".join(v for n, v in parts.items() if n.endswith(".rels"))
    for name in [n for n in parts if n.startswith("word/media/")]:
        if name.split("/", 1)[1].encode() not in used:
            del parts[name]

    with zipfile.ZipFile(dst, "x", zipfile.ZIP_DEFLATED) as zout:
        for name, data in parts.items():
            zout.writestr(name, data)
    print(f"template -> {dst} (styles added: {', '.join(added) or 'none'})")


if __name__ == "__main__":
    main()
