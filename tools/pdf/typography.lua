-- Inline code in a monospaced font, with break points after separators, so that
-- long paths and parameters stay inside the table cells.
local escapes = {
  ['\\'] = '\\textbackslash{}',
  ['%'] = '\\%',
  ['_'] = '\\_',
  ['&'] = '\\&',
  ['#'] = '\\#',
  ['$'] = '\\$',
  ['{'] = '\\{',
  ['}'] = '\\}',
  ['~'] = '\\textasciitilde{}',
  ['^'] = '\\textasciicircum{}',
}
local breakable = { ['/'] = true, ['.'] = true, ['_'] = true, ['-'] = true, [':'] = true, [','] = true, ['='] = true }

function Code(el)
  local out = {}
  local n = utf8.len(el.text) or #el.text
  local i, run = 0, 0
  for _, cp in utf8.codes(el.text) do
    i = i + 1
    run = run + 1
    local ch = utf8.char(cp)
    out[#out + 1] = escapes[ch] or ch
    -- Long hashes have no separators, so they can break every 16 characters.
    if (breakable[ch] or run >= 16) and i < n then
      out[#out + 1] = '\\allowbreak{}'
      run = 0
    end
    if ch == ' ' then run = 0 end
  end
  return pandoc.RawInline('latex', '\\texttt{' .. table.concat(out) .. '}')
end

-- Relative links point to the repository, because the PDF can be read elsewhere.
function Link(el)
  if not el.target:match('^%a+:') and not el.target:match('^#') then
    local folder = os.getenv('SECTION_DIR')
    local path = pandoc.path.normalize(folder .. '/' .. el.target)
    local parts = {}
    for part in path:gmatch('[^/]+') do
      if part == '..' then table.remove(parts) elseif part ~= '.' then parts[#parts + 1] = part end
    end
    el.target = os.getenv('REPOSITORY_URL') .. table.concat(parts, '/')
  end
  return el
end
