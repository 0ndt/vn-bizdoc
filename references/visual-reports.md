# Visual reports (nhiều hình, ít chữ)

Use when the reader will discuss the document in a meeting, or the user asks for "nhiều hình ít chữ",
a simple comparison, or an architecture or deployment proposal. The golden rules in `SKILL.md` still apply:
HTML is the master file and every external figure is sourced.

## 1. Page plan

One section per page (`<h2 class="pb">`), each carried by a figure or a table, with a few lines of text.

| Section | Carried by |
|---|---|
| Tóm tắt | 3 to 4 number tiles (`.tiles`), one overview figure, a "Câu hỏi / Trả lời" table |
| So sánh | symbol matrix (`.matrix`) with about 4 options and 10 criteria |
| Đề xuất | the 2 best options: "Điểm mạnh / Hạn chế và cách xử lý" |
| Chi phí | bar chart for licence cost, tables for hardware and ngày công |
| An toàn | layers figure, "Rủi ro / Biện pháp" table |
| Triển khai | decision tree, process figure, architecture with zones |
| Đánh giá, lộ trình | numbered process figure, pass-criteria table, Gantt-style figure |

Include only the sections the brief needs.

## 2. Comparison matrix

- Symbols: `●` có sẵn, `◐` có một phần, `○` không có, `?` chưa xác nhận được. Print the legend under the table.
- A cell you could not verify is `?`, never a guess.
- Add a source row at the bottom: one cell of citations per option.
- Say what a count does and does not show (number of published vulnerabilities is patching load,
  not a safety ranking).

## 3. Figures

Draw with `scripts/svgfig.py` (boxes, zones, arrows) rather than screenshots of a drawing tool,
so a feedback round is an edit and a re-run. See `examples/visual-report/figures.py`.

- Draw at 1000 px wide and embed at 440 to 640 px; keep text at 15 px or more in the drawing.
- **Open every rendered PNG and look at it** before delivering: overlapping text, arrows crossing
  titles, clipped boxes. Compare architecture figures with the text of the section line by line.
- In architecture figures name only the products the document proposes. Supporting components stay
  generic ("WAF", "Tường lửa", "Giám sát log") unless the user asks for product names; the same
  applies to the body text and tables.

## 4. Facts versus your own estimates

- Vendor figures carry a citation.
- Sizing, ngày công, durations, deadlines and assumed user counts that you chose are labelled
  "ước tính sơ bộ" or "mức đề xuất" in the document, and listed to the user in your reply.
- Do not claim a procedure works when you only read about it.

## 5. Build and check

```sh
python3 figures.py                                  # writes img/*.png
python3 <skill>/scripts/build-report.py body.html --sources sources.json --out Bao-cao-X.html
sh <skill>/scripts/export-pdf.sh Bao-cao-X.html     # only when a PDF was requested
swift <skill>/scripts/pdf-sheet.swift Bao-cao-X.pdf check   # macOS; elsewhere: pdftoppm -png -r 50
```

Look at the contact sheets: headings stranded at the bottom of a page, tables spilling onto a
nearly empty page, figures too small to read.

Figures are embedded as base64 data URIs. This renders in browsers and in the PDF. Both Word export paths
on macOS (`scripts/export-docx.sh`) keep the pictures; on Windows open the `.docx` and confirm.
