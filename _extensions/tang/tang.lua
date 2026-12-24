-- Applies the `palette`, `decoration`, `depth`, `dynasty`, `seal` and `web-fonts` settings.
-- Colors live in palettes.json. The slides (tang.scss) and web pages (tang-html.scss)
-- read them as --tang-* CSS variables, and PDFs (typst-template.typ) as `tang-theme`.

local WEB_FONTS = {
  "https://cdn.jsdelivr.net/npm/@fontsource/noto-serif-sc@5/400.css",
  "https://cdn.jsdelivr.net/npm/@fontsource/noto-serif-sc@5/700.css",
  "https://cdn.jsdelivr.net/npm/@fontsource/source-serif-4@5/400.css",
  "https://cdn.jsdelivr.net/npm/@fontsource/source-serif-4@5/400-italic.css",
  "https://cdn.jsdelivr.net/npm/@fontsource/source-serif-4@5/700.css",
  "https://cdn.jsdelivr.net/npm/@fontsource/eb-garamond@5/500.css",
  "https://cdn.jsdelivr.net/npm/lxgw-wenkai-webfont@1/lxgwwenkai-regular.css",
}

local palette
local ornate
local style -- folder in motifs/, such as "song-3d"

local function setting(meta, key, default)
  if meta[key] == nil then return default end
  return pandoc.utils.stringify(meta[key])
end

local function sorted_keys(t)
  local keys = {}
  for key in pairs(t) do keys[#keys + 1] = key end
  table.sort(keys)
  return keys
end

-- Chinese characters take about twice the width of Latin letters.
local function text_width(text)
  local width = 0
  for _, code in utf8.codes(text) do width = width + (code > 0x2E7F and 2 or 1) end
  return width
end

-- Seals read downwards, and four characters start in the right-hand column.
local function seal_text(text)
  local c = {}
  for _, code in utf8.codes((text:gsub('[\\"<%s]', ""))) do c[#c + 1] = utf8.char(code) end
  if #c == 4 then return c[3] .. c[1] .. "\\a " .. c[4] .. c[2] end
  return table.concat(c, "\\a ")
end

local function read_file(name)
  local file = assert(io.open(quarto.utils.resolve_path(name), "rb"))
  local text = file:read("a")
  file:close()
  return text
end

local function load_palette(name)
  local palettes = quarto.json.decode(read_file("palettes.json"))
  if not palettes[name] then
    error("\n\nUnknown palette '" .. name .. "'. Choose one of: "
      .. table.concat(sorted_keys(palettes), ", ") .. "\n")
  end
  return palettes[name]
end

local function choice(meta, key, default, options)
  local value = setting(meta, key, default):lower()
  for _, option in ipairs(options) do
    if value == option then return value end
  end
  error("\n\nUnknown " .. key .. " '" .. value .. "'. Choose " .. table.concat(options, " or ") .. ".\n")
end

-- A drawing from motifs/ in the palette's colors.
local function drawing(name)
  return (read_file("motifs/" .. style .. "/" .. name .. ".svg"):gsub("{{([%w-]+)}}", function(color)
    return palette.art[color] or palette.roles[color]
  end))
end

local function drawing_url(name)
  return 'url("data:image/svg+xml;base64,' .. quarto.base64.encode(drawing(name)) .. '")'
end

-- The same drawing as CSS image layers.
-- The 3D styles add a layer of light and shadow on top, blended with hard-light.
local function motif(name, unshaded)
  local layer = drawing_url(name)
  if unshaded or not style:match("3d") then return "none, " .. layer end
  return 'url("data:image/webp;base64,' .. quarto.base64.encode(read_file("motifs/" .. style .. "/" .. name .. ".webp")) .. '"), ' .. layer
end

-- Full-height bands of the palette's own colors at the right edge.
local function title_gradient(p)
  local first, last = 93, 100
  local stops = { p.roles["title-bg"] .. " 0% " .. first .. "%" }
  local bands = {}
  for _, color in ipairs(p.colors) do
    if color:upper() ~= p.roles["title-bg"]:upper() then bands[#bands + 1] = color end
  end
  local width = (last - first) / #bands
  for i, color in ipairs(bands) do
    stops[#stops + 1] = string.format("%s %.3f%% %.3f%%", color,
      first + (i - 1) * width, first + i * width)
  end
  return "linear-gradient(to right, " .. table.concat(stops, ", ") .. ")"
end

-- Returns true unless the author chose a background.
local function style_title_slide(meta)
  local attributes = meta["title-slide-attributes"] or {}
  for key in pairs(attributes) do
    if key:match("background") then return false end
  end
  attributes["data-background-color"] = palette.roles["title-bg"]
  if not ornate then attributes["data-background-gradient"] = title_gradient(palette) end
  meta["title-slide-attributes"] = attributes
  return true
end

-- Reads the settings shared by all formats and returns the dynasty of the artwork.
local function read_theme(meta)
  palette = load_palette(setting(meta, "palette", "bi-tan-ming-cui"))
  ornate = choice(meta, "decoration", "simple", { "simple", "ornate" }) == "ornate"
  local depth = choice(meta, "depth", "2d", { "2d", "3d" })
  local dynasty = choice(meta, "dynasty", palette.dynasty == "song" and "song" or "tang", { "tang", "song" })
  style = dynasty .. "-" .. depth
  return dynasty, depth
end

local function color_css()
  local css = { "color-scheme: " .. (palette.scheme == "dark" and "dark" or "light") .. ";" }
  for _, role in ipairs(sorted_keys(palette.roles)) do
    css[#css + 1] = "--tang-" .. role .. ": " .. palette.roles[role] .. ";"
  end
  return css
end

local function add_seal(css, meta, dynasty)
  css[#css + 1] = "--tang-seal-bg: " .. palette.art["seal-bg"] .. ";"
  css[#css + 1] = "--tang-seal-text: " .. palette.art["seal-text"] .. ";"
  local seal = setting(meta, "seal", dynasty == "song" and "大宋" or "大唐")
  if seal ~= "false" then
    css[#css + 1] = '--tang-seal: "' .. seal_text(seal) .. '";'
  end
end

local function add_header(meta, css, classes)
  local header = "<style>:root { " .. table.concat(css, " ") .. " }</style>"
  if #classes > 0 then
    header = header .. '\n<script>document.documentElement.classList.add("'
      .. table.concat(classes, '", "') .. '");</script>'
  end
  if setting(meta, "web-fonts", "false") == "true" then
    for _, url in ipairs(WEB_FONTS) do
      header = header .. '\n<link rel="stylesheet" href="' .. url .. '">'
    end
  end
  quarto.doc.include_text("in-header", header)
end

local function style_slides(meta)
  local dynasty, depth = read_theme(meta)
  local css, classes = color_css(), {}
  local own_title = style_title_slide(meta)
  if ornate then
    classes = { "tang-ornate", "tang-" .. style, "tang-" .. depth }
    if own_title then classes[#classes + 1] = "tang-title-art" end
    if text_width(setting(meta, "title", "")) > 50 then
      css[#css + 1] = "--tang-title-size: 1.8em;" -- keep long titles clear of the artwork
    end
    for _, name in ipairs({ "title", "section", "corner", "border" }) do
      css[#css + 1] = "--tang-art-" .. name .. ": " .. motif(name) .. ";"
    end
    css[#css + 1] = "--tang-art-border-print: " .. motif("border", true) .. ";"
    add_seal(css, meta, dynasty)
  end
  add_header(meta, css, classes)
  return meta
end

-- Pictures of light and shadow are the same for every palette, so the pages of
-- a website share them as files instead of each carrying a copy.
local function add_light()
  local folder = "motifs/" .. style .. "/"
  local resources = {}
  for _, name in ipairs({ "banner", "border" }) do
    resources[#resources + 1] = { name = name .. ".webp", path = folder .. name .. ".webp" }
  end
  quarto.doc.add_html_dependency({
    name = "tang-light-" .. style,
    version = "1",
    stylesheets = { folder .. "light.css" },
    resources = resources,
  })
end

local function style_page(meta)
  local dynasty, depth = read_theme(meta)
  local css = color_css()
  local classes = { "tang-" .. palette.scheme }
  -- A banner color or image of the author's own is left alone.
  local banner = setting(meta, "title-block-banner", "true") == "true"
  if banner then classes[#classes + 1] = "tang-title-banner" end
  if banner and setting(meta, "cover", "false") == "true" then classes[#classes + 1] = "tang-cover" end
  if ornate then
    for _, class in ipairs({ "tang-ornate", "tang-" .. style, "tang-" .. depth }) do
      classes[#classes + 1] = class
    end
    if banner then
      css[#css + 1] = "--tang-art-title: " .. drawing_url("banner") .. ";"
    end
    css[#css + 1] = "--tang-art-border: " .. drawing_url("border") .. ";"
    add_seal(css, meta, dynasty)
    if depth == "3d" then add_light() end
  else
    css[#css + 1] = "--tang-bands: " .. title_gradient(palette) .. ";"
  end
  add_header(meta, css, classes)
  return meta
end

-- PDF documents. Typst has no blend modes, so the light and shadow come as a
-- transparent PNG on top of the drawing.
local BANNER_START = 1400 -- a page has no room for the plain left part of the banner

-- Quarto passes callouts by color.
local CALLOUTS = {
  ["#0758E5"] = "note", ["#00A047"] = "tip", ["#CC1914"] = "important",
  ["#EB9113"] = "warning", ["#FC5300"] = "caution",
}

local TOKENS = {
  ["code-keyword"] = { "Keyword", "ControlFlow", "Import", "Other", "Preprocessor", "BuiltIn" },
  ["code-function"] = { "Function", "Attribute", "Extension" },
  ["code-string"] = { "String", "Char", "SpecialString", "VerbatimString", "SpecialChar" },
  ["code-number"] = { "DecVal", "Float", "BaseN", "Constant", "DataType", "Alert", "Error" },
  ["code-comment"] = { "Comment", "Documentation", "Annotation", "CommentVar", "Information", "Warning" },
  ["text"] = { "Normal", "Operator", "Variable", "RegionMarker" },
}

-- Fonts that come with each system: Latin letters from the first, Chinese from the next.
-- Naming fonts that are not there would make Typst print a warning for each.
local FONTS = {
  darwin = { body = { "Palatino", "Songti SC" }, heading = { "Palatino", "Kaiti SC", "Songti SC" } },
  mingw32 = { body = { "Palatino Linotype", "SimSun" }, heading = { "Palatino Linotype", "KaiTi", "SimSun" } },
  linux = { body = { "Noto Serif CJK SC" }, heading = { "Noto Serif CJK SC" }, last_first = true },
}

local function typst_string(text)
  return '"' .. text:gsub("[\\\"]", "\\%0") .. '"'
end

local function typst_drawing(name, depth)
  local svg = drawing(name)
  local width, height = svg:match('viewBox="0 0 (%d+) (%d+)"')
  local x = name == "banner" and BANNER_START or 0
  width = width - x
  local shape = string.format('x="%d" y="0" width="%d" height="%d"', x, width, height)
  svg = svg:gsub('viewBox="[^"]*" width="[^"]*" height="[^"]*"',
    string.format('viewBox="%d 0 %d %d" width="%d" height="%d"', x, width, height, width, height), 1)
  if depth == "3d" then
    local light = quarto.base64.encode(read_file("motifs/" .. style .. "/" .. name .. "-print.png"))
    svg = svg:gsub("</svg>%s*$", function()
      return "<image " .. shape .. ' preserveAspectRatio="none" href="data:image/png;base64,' .. light .. '"/></svg>'
    end)
  end
  return typst_string(svg), width / height
end

local function style_document(meta)
  local dynasty, depth = read_theme(meta)
  local lines = { "#let tang-theme = (", "  colors: (" }
  for _, role in ipairs(sorted_keys(palette.roles)) do
    lines[#lines + 1] = string.format('    %s: rgb("%s"),', role, palette.roles[role])
  end
  lines[#lines + 1] = "  ),"
  local bands = {}
  for _, color in ipairs(palette.colors) do
    if color:upper() ~= palette.roles["title-bg"]:upper() then bands[#bands + 1] = 'rgb("' .. color .. '"),' end
  end
  lines[#lines + 1] = "  bands: (" .. table.concat(bands, " ") .. "),"
  lines[#lines + 1] = "  callouts: ("
  for _, color in ipairs(sorted_keys(CALLOUTS)) do
    lines[#lines + 1] = string.format('    "%s": rgb("%s"),', color, palette.roles[CALLOUTS[color]])
  end
  lines[#lines + 1] = "  ),"

  local seal = {}
  local text = setting(meta, "seal", dynasty == "song" and "大宋" or "大唐")
  if text ~= "false" then
    for _, code in utf8.codes((text:gsub('[\\"%s]', ""))) do seal[#seal + 1] = '"' .. utf8.char(code) .. '",' end
  end
  lines[#lines + 1] = "  seal: (" .. table.concat(seal, " ") .. "),"
  lines[#lines + 1] = string.format('  seal-bg: rgb("%s"), seal-text: rgb("%s"),', palette.art["seal-bg"], palette.art["seal-text"])

  local fonts = FONTS[pandoc.system.os] or FONTS.linux
  for _, use in ipairs({ "body", "heading" }) do
    local names = '"' .. table.concat(fonts[use], '", "') .. '"'
    names = fonts.last_first and "tang-last-font, " .. names or names .. ", tang-last-font"
    lines[#lines + 1] = "  " .. use .. "-font: (" .. names .. "),"
  end

  if ornate then
    lines[#lines + 1] = "  art: ("
    for _, name in ipairs({ "banner", "corner", "border" }) do
      local svg, shape = typst_drawing(name, depth)
      lines[#lines + 1] = string.format("    %s: %s, %s-shape: %.4f,", name, svg, name, shape)
    end
    lines[#lines + 1] = string.format("    corner-width: %s, cover-top: %s,", dynasty == "song" and "2.1" or "1.1", tostring(dynasty == "song"))
    lines[#lines + 1] = "  ),"
  else
    lines[#lines + 1] = "  art: none,"
  end
  lines[#lines + 1] = ")"

  -- These replace Quarto's own functions, which have fixed colors.
  lines[#lines + 1] = "#let callout = tang-callout.with(tang-theme)"
  lines[#lines + 1] = "#let Skylighting = tang-code.with(tang-theme)"
  for _, role in ipairs(sorted_keys(TOKENS)) do
    for _, token in ipairs(TOKENS[role]) do
      local weight = (token == "Keyword" or token == "ControlFlow" or token == "Import") and 'weight: "bold", ' or ""
      lines[#lines + 1] = string.format('#let %sTok(s) = text(%sfill: tang-theme.colors.%s, raw(s))', token, weight, role)
    end
  end
  quarto.doc.include_text("in-header", table.concat(lines, "\n"))
  return meta
end

local function read_settings(meta)
  if quarto.doc.is_format("revealjs") then return style_slides(meta) end
  if quarto.doc.is_format("html") then return style_page(meta) end
  if quarto.doc.is_format("typst") then return style_document(meta) end
end

-- Level-1 headings above the slide level become colored section slides.
local function style_section(el)
  if not palette or el.level ~= 1 or not quarto.doc.is_format("revealjs") then return nil end
  if (PANDOC_WRITER_OPTIONS.slide_level or 2) < 2 then return nil end
  for key in pairs(el.attributes) do
    if key:match("background") then return nil end
  end
  el.classes:insert("tang-section")
  el.attributes["background-color"] = palette.roles["section-bg"]
  return el
end

return { { Meta = read_settings }, { Header = style_section } }
