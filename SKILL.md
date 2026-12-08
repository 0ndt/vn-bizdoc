---
name: vn-bizdoc
description: End-to-end workflow for Vietnamese business documents (đề xuất, báo cáo, proposals/reports for leadership): sourcing research with numbered citations, Word-ready HTML formatting (A4, Times New Roman, clickable links, appendices, version history), QA checks, and export to .docx (Word automation preferred, with a verified fallback) or .pdf (headless browser print). Use when the user asks to viết báo cáo / viết đề xuất / tài liệu gửi lãnh đạo, prepare a proposal in Vietnamese, export to docx/Word or PDF, or convert a styled Vietnamese HTML document to Word, or make a figure-heavy report with diagrams, comparison matrix and architecture.
---

# vn-bizdoc — Vietnamese Business Documents: Research → HTML → DOCX/PDF

Process proven on real leadership-facing proposals (pricing research, Word export trouble-shooting, multi-round review). Documents are written in **Vietnamese**; this skill (instructions) is in English on purpose.

## When to use

- User wants a professional Vietnamese document: đề xuất, báo cáo, tờ trình, tài liệu trình lãnh đạo, ước lượng/ngân sách, phân tích mua sắm.
- Output must look right in Word: A4, Times New Roman, tables, clickable links, source appendices.
- User asks to "xuất docx / chuyển sang Word / xuất PDF".

## Golden rules (do not skip)

1. **Primary deliverable = ONE self-contained styled HTML file** (UTF-8 with BOM). DOCX/PDF are derivatives.
2. **Ask before exporting.** Unless the user explicitly asked for export in the current request, finish and present the HTML first, then ask: *"Xuất luôn .docx/.pdf hay để rà soát xong mới xuất?"* Default format when asked to export without specifics: `.docx`; offer `.pdf`.
3. **Every external figure needs a source + date:** prices, fees, policies, specs, legal references. Numbered `[n]` citations in the body; full lists in appendices (A: prices/devices/accounts; B: sources for key claims). Close price sections with: *"Giá tra ngày dd/mm/yyyy; cần kiểm tra lại khi mua."*
4. **Each review round = version bump + changelog row** in the document's "Lịch sử phiên bản" table, and sync companion files (full version vs presentation version).
5. **Never leak document relationships** the user didn't ask for: a presentation doc must not say "bản ngắn gọn" or reference "bản đầy đủ"; each document stands alone.
6. Respect the project's vocabulary decisions — e.g. effort unit is **"ngày công"** (never "người-tuần"/"người-tháng" unless asked); keep a per-project banned-words list and grep for it after every edit round.
7. HTML is the source of truth. Edit HTML, then re-export; never edit the .docx directly.
8. **Formal register for leadership documents:** formal administrative Vietnamese, no invented terms or literal translations of English jargon, no em dashes; apply the `humanizer` skill's rules when asked to humanize (see `references/format-word-html.md` §9).
9. **Write the document, not the conversation:** no sentences that only echo or annotate the request, and never mention who the user will discuss it with.
10. **Look at what you made:** open every rendered figure and the PDF page layout before delivering (`references/visual-reports.md`).

## Workflow

### Phase 0 — Clarify (keep it short)
Confirm: audience, purpose, length (e.g. full vs 3–5 page presentation version), structure (PID/PRINCE2-style, proposal, report), budget/technical scope, and any banned/required terms. Do not over-ask; sensible defaults below.

### Phase A — Research & sourcing
- Extract the "facts requiring sources" list from the brief (prices, fees, timeline facts, platform policies, legal refs, "why build vs buy" claims).
- Research **in parallel**; prefer official sellers/pages (see `references/research-sourcing.md` for the Vietnam source shortlist and capture rules).
- Normalize each fact to `{value, unit, source, date}` and assign `[n]` numbers used everywhere.
- Build Appendix A (prices) and Appendix B (claim sources) from the start.

### Phase B — Write & format (HTML)
- Start from `assets/template.html` (keeps the exact CSS: A4 2cm, Times New Roman 12pt, table 10.5pt, `.note`, `.ref`, `.center`).
- Follow `references/format-word-html.md` for: Vietnamese typography, link rules (all URLs are `<a href>`), table/source-column conventions, version history + changelog protocol, companion-document policy, banned-words QA.
- Run the QA checklist (`assets/qa-checklist.md`) after every editing round.
- For "nhiều hình ít chữ", comparisons and architecture proposals follow `references/visual-reports.md`: draw with `scripts/svgfig.py`, assemble with `scripts/build-report.py` (numbers citations, embeds figures, checks em dash, tilde and banned words).

### Word template: ask at the start
When the request starts (with the other briefing questions, once per project), ask:
*"Bạn có file Word mẫu (đúng phông, lề, đầu trang của đơn vị) không? Nếu có, gửi tôi, mỗi lần xuất chỉ mất vài giây. Nếu chưa có, lần đầu tôi xuất bằng Microsoft Word (chậm hơn, từ vài chục giây đến vài phút), giữ file đó làm mẫu, các lần chỉnh sửa sau xuất trong vài giây."*
- Has a template: keep its path and use it for every export.
- No template: first export through Word, which also saves `<name>.mau.docx`; use that for every later export. Tell the user where it is.
- Already known (a `*.mau.docx` or a template named earlier in the project): use it, do not ask again.
- Cannot ask (unattended run): export through Word and say that the template was saved.
- A template export is not pixel-identical to the Word one: CSS-only styling is lost (cell shading and number tiles, centred or italic captions, mixed page orientation, complex merged cells), as is anything in the template's body such as a cover page. Say so on the first template export; use Word again for the final copy if the difference matters.

```sh
# macOS: first time (Word), then with the template. Output names must be new.
sh scripts/export-docx.sh Bao-cao-X.html Bao-cao-X-v1.0.docx
sh scripts/export-docx.sh Bao-cao-X.html Bao-cao-X-v1.1.docx Bao-cao-X-v1.0.mau.docx
```
On Windows, after `export-docx.ps1` run `python scripts\word-template.py Bao-cao-X.docx Bao-cao-X.mau.docx --a4`; later exports are `python scripts\word-template.py <template> ref.docx` then `pandoc Bao-cao-X.html --reference-doc=ref.docx --lua-filter=scripts\pandoc-docx.lua -o <new>.docx` (not yet tested on Windows).

If the user edited the previous .docx by hand, carry those edits into the HTML before exporting again.

### Phase C — Export (.docx / .pdf) — only on user request
Preferred: **Word automation** via `scripts/export-docx.ps1` (it auto-falls back when the machine's Word SaveAs is broken — see `references/word-automation-notes.md`).

```powershell
# DOCX (Word automation preferred; auto fallback WordOpenXML->OPC pack)
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\export-docx.ps1 -Html "docs\De-xuat-X.html"
# PDF (headless Edge/Chrome print; Word ExportAsFixedFormat fallback)
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\export-pdf.ps1 -Html "docs\De-xuat-X.html"
```

On macOS/Linux, PDF is `sh scripts/export-pdf.sh <file.html>`; DOCX is `sh scripts/export-docx.sh` (above; without a template it needs Microsoft Word on macOS). The `.ps1` scripts need Windows with Word.

- `-Out` overrides the output path (default: same folder, same name, new extension).
- `-Mode saveas|flat` / `edge|word` force or skip a path (debugging).
- Always finish with verification (script prints it): `officecli validate` = pass; hyperlink/table counts in docx == counts in HTML; Vietnamese text readable at head/tail; no leftover `WINWORD /Automation -Embedding` processes.
- If the user converted manually in Word and the HTML changed afterwards, remind them to re-export.

## Files

- `references/research-sourcing.md` — sourcing method, VN source shortlist, citation/appendices patterns.
- `references/format-word-html.md` — HTML/CSS rules, Vietnamese typography, versioning & multi-file sync.
- `references/word-automation-notes.md` — Word COM pitfalls (zombie processes, SaveAs deadlock), fallback pipeline, PDF options, verification commands.
- `scripts/export-docx.ps1` — orchestrator (Word SaveAs → fallback Flat OPC pack → verification).
- `scripts/_worker-saveas.ps1`, `scripts/_worker-flat.ps1` — background workers it spawns.
- `scripts/pack-flat-opc.ps1` — Word Flat-OPC XML → .docx (synthesizes `[Content_Types].xml`).
- `scripts/export-pdf.ps1` — headless browser print → PDF, Word fallback.
- `scripts/export-pdf.sh` — the same headless print for macOS/Linux.
- `scripts/export-docx.sh` — HTML → DOCX on macOS/Linux: Pandoc with a template, or Word the first time.
- `scripts/word-template.py` — turns a .docx into a Pandoc template (adds missing styles, drops body content).
- `scripts/pandoc-docx.lua` — page breaks and full-width tables in the Pandoc export.
- `scripts/svgfig.py` — SVG boxes, zones and arrows rendered to PNG.
- `scripts/build-report.py` — body + sources + figures → master HTML, with checks.
- `scripts/pdf-sheet.swift` — PDF contact sheets for layout review (macOS).
- `references/visual-reports.md` — figure-heavy report structure and figure rules.
- `examples/visual-report/` — runnable sample with made-up data.
- `assets/template.html` — ready-to-copy HTML skeleton + CSS.
- `assets/qa-checklist.md` — pre-delivery verification checklist.
