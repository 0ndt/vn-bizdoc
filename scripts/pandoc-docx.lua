-- vn-bizdoc: keep what Pandoc would otherwise get wrong when writing .docx from our HTML.
local BREAK = pandoc.RawBlock("openxml", '<w:p><w:r><w:br w:type="page"/></w:r></w:p>')

-- <h2 class="pb"> starts a new page.
function Header(h)
  if h.classes:includes("pb") then return { BREAK, h } end
end

-- <title> is the browser tab name; the document has its own <h1>.
function Meta(m)
  m.title = nil
  return m
end

-- Tables span the page, columns sized by their longest text (Pandoc would shrink them).
function Table(t)
  local n, len, total = #t.colspecs, {}, 0
  for i, spec in ipairs(t.colspecs) do
    if spec[2] and spec[2] > 0 then return nil end
    len[i] = 8
  end
  local function scan(rows)
    for _, row in ipairs(rows) do
      local i = 1
      for _, cell in ipairs(row.cells) do
        if cell.col_span == 1 and i <= n then
          local l = utf8.len(pandoc.utils.stringify(cell.contents)) or 0
          len[i] = math.max(len[i], math.min(l, 50))
        end
        i = i + cell.col_span
      end
    end
  end
  scan(t.head.rows)
  for _, body in ipairs(t.bodies) do scan(body.head); scan(body.body) end
  scan(t.foot.rows)
  for i = 1, n do total = total + len[i] end
  for i = 1, n do t.colspecs[i] = { t.colspecs[i][1], len[i] / total } end
  return t
end
