-- Applies the `palette`, `decoration`, `depth`, `dynasty`, `seal` and font settings.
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

local collection, subject
local paint = dofile(quarto.utils.resolve_path("painting.lua"))
local function encode_png(_, header, data, split)
  return quarto.base64.encode(header .. data:sub(split+1))
end

local function drawing(name)
  local dynasty, depth = style:match("^(%a+)%-(%dd)$")
  if name == "corner" or name == "border" then
    local svg = read_file("motifs/"..dynasty.."-"..name..".svg")
    return (svg:gsub("{{([%w-]+)}}", function(key)
      if key == "painting" then
        return paint(name,collection.corner,depth,palette,read_file,encode_png)
      end
      return assert(palette.art[key] or palette.roles[key],key)
    end))
  end
  local motif = name == "section" and collection.subjects[subject] or subject
  return paint(name,motif,depth,palette,read_file,encode_png)
end

local function drawing_url(name)
  return 'url("data:image/svg+xml;base64,' .. quarto.base64.encode(drawing(name)) .. '")'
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
  if ornate then
    collection = quarto.json.decode(read_file("motifs/scenes.json"))[dynasty]
    local subjects = quarto.json.decode(read_file("motifs/subjects.json"))
    subject = subjects[setting(meta, "palette", "bi-tan-ming-cui")]
    if not collection.subjects[subject] then subject = collection.default end
  end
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

-- Fonts. Four settings choose from fonts.json, each on its own:
--   chinese-font, english-font            titles and headings
--   chinese-text-font, english-text-font  everything else
local FONT_USES = { heading = { "english-font", "chinese-font" }, text = { "english-text-font", "chinese-text-font" } }
local LANGUAGES = { "english", "chinese" }
local document_text = ""

-- The chosen fonts of one use, or nil where the author chose none.
local function chosen_fonts(meta, fonts, use)
  local chosen = {}
  for i, key in ipairs(FONT_USES[use]) do
    if meta[key] ~= nil then
      local options = fonts[LANGUAGES[i]]
      local names = sorted_keys(options)
      local name = setting(meta, key):lower()
      if not options[name] then
        error("\n\nUnknown " .. key .. " '" .. name .. "'. Choose one of: " .. table.concat(names, ", ") .. "\n")
      end
      chosen[LANGUAGES[i]] = name
    end
  end
  return chosen
end

-- True if a piece of a Chinese font, described by its CSS, has a character of this document.
local function has_character(css, used)
  for code in css:gmatch("U%+(%x+)") do
    if used[tonumber(code, 16)] then return true end
  end
  return false
end

-- Pieces of a Chinese font that no public font service offers. Slides and single
-- pages take only the pieces they need. Pages of a website share all of them.
local function add_pieces(name)
  local used = {}
  for _, code in utf8.codes(document_text) do used[code] = true end
  local shared = quarto.doc.is_format("html") and not quarto.doc.is_format("revealjs") and quarto.project.directory ~= nil
  local number = 1
  while true do
    local base = string.format("fonts/%s/%02d", name, number)
    local file = io.open(quarto.utils.resolve_path(base .. ".css"), "r")
    if not file then break end
    local css = file:read("a")
    file:close()
    if shared or has_character(css, used) then
      quarto.doc.add_html_dependency({
        name = string.format("tang-font-%s-%02d", name, number),
        version = "1",
        stylesheets = { base .. ".css" },
        resources = { { name = string.format("%02d.woff2", number), path = base .. ".woff2" } },
      })
    end
    number = number + 1
  end
end

-- Fonts already on the computer, used after the chosen ones.
local SYSTEM_FONTS = {
  heading = {
    english = '"EB Garamond", "Palatino Linotype", Palatino',
    chinese = '"LXGW WenKai", "LXGW WenKai TC", "Kaiti SC", STKaiti, KaiTi, "Noto Serif SC", "Songti SC", serif',
  },
  text = {
    english = '"Source Serif 4", "Palatino Linotype", Palatino',
    chinese = '"Noto Serif SC", "Source Han Serif SC", "Songti SC", SimSun, serif',
  },
}

-- Loads the chosen fonts for slides and web pages, and returns links to add.
local function add_fonts(meta, css, classes)
  local fonts = quarto.json.decode(read_file("fonts.json"))
  local links, seen = {}, {}
  local function load(language, name)
    if seen[name] then return end
    seen[name] = true
    local font = fonts[language][name]
    for _, url in ipairs(font.css or {}) do links[#links + 1] = url end
    if font.pieces then add_pieces(name) end
  end
  for _, use in ipairs({ "heading", "text" }) do
    local chosen = chosen_fonts(meta, fonts, use)
    if next(chosen) then
      local families = {}
      for _, language in ipairs(LANGUAGES) do
        local name = chosen[language]
        if name then
          local font = fonts[language][name]
          for _, system in ipairs(font.computer and sorted_keys(font.computer) or {}) do
            for _, family in ipairs(font.computer[system]) do families[#families + 1] = '"' .. family .. '"' end
          end
          if font.like then
            name = font.like
            font = fonts[language][name]
          end
          families[#families + 1] = '"' .. font.family .. '"'
          load(language, name)
        end
        families[#families + 1] = SYSTEM_FONTS[use][language]
      end
      css[#css + 1] = "--tang-" .. use .. "-font: " .. table.concat(families, ", ") .. ";"
      classes[#classes + 1] = "tang-" .. use .. "-font"
      -- Some Chinese fonts lack many traditional characters. Browsers only download
      -- this one if a page needs it.
      if chosen.chinese then load("chinese", "clean-kai") end
    end
  end
  return links
end

local function add_header(meta, css, classes)
  local links = add_fonts(meta, css, classes)
  local header = "<style>:root { " .. table.concat(css, " ") .. " }</style>"
  if #classes > 0 then
    header = header .. '\n<script>document.documentElement.classList.add("'
      .. table.concat(classes, '", "') .. '");</script>'
  end
  if setting(meta, "web-fonts", "false") == "true" then
    for _, url in ipairs(WEB_FONTS) do links[#links + 1] = url end
  end
  for _, url in ipairs(links) do
    header = header .. '\n<link rel="stylesheet" href="' .. url .. '">'
  end
  quarto.doc.include_text("in-header", header)
end

-- Large embedded paintings can exceed the browser's CSS variable limit.
local function background(selector, name)
  quarto.doc.include_text("in-header", "<style>"..selector.." { background-image: "..drawing_url(name).."; }</style>")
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
    if own_title then
      background(".tang-title-art .reveal .slide-background.quarto-title-block > .slide-background-content", "title")
    end
    background(".tang-ornate .reveal .slide-background.tang-section > .slide-background-content", "section")
    for _, name in ipairs({ "corner", "border" }) do
      css[#css + 1] = "--tang-art-" .. name .. ": " .. drawing_url(name) .. ";"
    end
    add_seal(css, meta, dynasty)
  end
  add_header(meta, css, classes)
  return meta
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
      background(".tang-ornate.tang-title-banner .quarto-title-banner::before", "banner")
    end
    css[#css + 1] = "--tang-art-border: " .. drawing_url("border") .. ";"
    add_seal(css, meta, dynasty)
  else
    css[#css + 1] = "--tang-bands: " .. title_gradient(palette) .. ";"
  end
  add_header(meta, css, classes)
  return meta
end

-- PDF documents use the same embedded artwork as HTML.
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

-- Chinese fonts are large, so each one is fetched the first time a PDF uses it, and
-- kept in fonts/ next to this file. Returns true if the font is there.
local function fetch_font(file, download)
  local path = quarto.utils.resolve_path("fonts/" .. file.file)
  local there = io.open(path, "rb")
  if there then
    there:close()
    return true
  end
  local data
  if file.zip then -- in the template's own repo, the zip is already there
    local zip = io.open(quarto.utils.resolve_path("../../fonts/" .. file.zip), "rb")
    if zip then
      data = zip:read("a")
      zip:close()
    end
  end
  if not data then
    local url = file.url or download .. file.zip
    io.stderr:write("Downloading the font " .. file.file .. " for PDFs. This happens only once.\n")
    local ok, _, contents = pcall(pandoc.mediabag.fetch, url)
    data = ok and contents or nil
  end
  if data and file.zip then
    local ok, archive = pcall(pandoc.zip.Archive, data)
    data = ok and archive.entries[1] and archive.entries[1]:contents() or nil
  end
  local out = data and #data > 10000 and io.open(path, "wb")
  if not out then
    quarto.log.warning("Could not get the font " .. file.file .. ", so another font is used instead.")
    return false
  end
  out:write(data)
  out:close()
  return true
end

-- The names of the chosen fonts for Typst, before the ones that come with the computer.
local function typst_fonts(meta, use)
  local fonts = quarto.json.decode(read_file("fonts.json"))
  local chosen = chosen_fonts(meta, fonts, use)
  local families = {}
  if chosen.english then families[1] = fonts.english[chosen.english].family end
  if chosen.chinese then
    local font = fonts.chinese[chosen.chinese]
    for _, family in ipairs((font.computer or {})[pandoc.system.os] or {}) do families[#families + 1] = family end
    if font.like then font = fonts.chinese[font.like] end
    local there = true
    for _, file in ipairs(font.print) do there = fetch_font(file, fonts.download) and there end
    if there then families[#families + 1] = font.print_family or font.family end
  end
  -- An English font has to stay in front of a Chinese one, which has Latin letters too.
  if chosen.chinese and not chosen.english then
    table.insert(families, 1, use == "heading" and "EB Garamond" or "Source Serif 4")
  end
  return families
end

local function typst_string(text)
  return '"' .. text:gsub("[\\\"]", "\\%0") .. '"'
end

local function typst_drawing(name, cover)
  local svg = drawing(name == "banner" and not cover and "print-banner" or name)
  if name == "banner" and cover then
    -- Fade into the paper where the half-page painting meets the title.
    local direction = style:match("^song") and 'y1="1" y2=".78"' or 'y1="0" y2=".22"'
    local fade = string.format([[
      <defs><linearGradient id="paper" x2="0" %s>
        <stop stop-color="%s"/><stop offset="1" stop-color="%s" stop-opacity="0"/>
      </linearGradient></defs>
      <rect width="1600" height="900" fill="url(#paper)"/></svg>]],
      direction, palette.roles["title-bg"], palette.roles["title-bg"])
    svg = svg:gsub("</svg>", fade)
  end
  local width, height = svg:match('viewBox="[^"]+" width="(%d+)" height="(%d+)"')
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
    local chosen = ""
    local names = '"' .. table.concat(fonts[use], '", "') .. '"'
    for _, family in ipairs(typst_fonts(meta, use == "body" and "text" or use)) do
      chosen = chosen .. '"' .. family .. '", '
    end
    names = fonts.last_first and "tang-last-font, " .. names or names .. ", tang-last-font"
    lines[#lines + 1] = "  " .. use .. "-font: (" .. chosen .. names .. "),"
  end

  if ornate then
    lines[#lines + 1] = "  art: ("
    for _, name in ipairs({ "banner", "corner", "border" }) do
      local svg, shape = typst_drawing(name, setting(meta,"cover","false") == "true")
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

-- Remembers the text, to know which characters the fonts need.
local function remember_text(doc)
  document_text = pandoc.utils.stringify(doc.blocks)
  local file = io.open(quarto.doc.input_file, "rb")
  if file then
    local text = file:read("a")
    file:close()
    if utf8.len(text) then document_text = document_text .. text end
  end
  document_text = document_text .. "大唐宋"
end

return { { Pandoc = remember_text }, { Meta = read_settings }, { Header = style_section } }
