-- Applies the `palette`, `decoration`, `depth`, `dynasty`, `seal` and `web-fonts` settings.
-- Colors live in palettes.json; tang.scss reads them as --tang-* CSS variables.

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

-- A drawing from motifs/ in the palette's colors, as CSS image layers.
-- The 3D styles add a layer of light and shadow on top, blended with hard-light.
local function motif(name, unshaded)
  local path = "motifs/" .. style .. "/" .. name
  local drawing = read_file(path .. ".svg"):gsub("{{([%w-]+)}}", function(color)
    return palette.art[color] or palette.roles[color]
  end)
  local layer = 'url("data:image/svg+xml;base64,' .. quarto.base64.encode(drawing) .. '")'
  if unshaded or not style:match("3d") then return "none, " .. layer end
  return 'url("data:image/webp;base64,' .. quarto.base64.encode(read_file(path .. ".webp")) .. '"), ' .. layer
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

local function read_settings(meta)
  if not quarto.doc.is_format("revealjs") then return nil end
  palette = load_palette(setting(meta, "palette", "bi-tan-ming-cui"))
  ornate = choice(meta, "decoration", "simple", { "simple", "ornate" }) == "ornate"
  local depth = choice(meta, "depth", "2d", { "2d", "3d" })
  local dynasty = choice(meta, "dynasty", palette.dynasty == "song" and "song" or "tang", { "tang", "song" })
  style = dynasty .. "-" .. depth

  local css = { "color-scheme: " .. (palette.scheme == "dark" and "dark" or "light") .. ";" }
  local classes = {}
  for _, role in ipairs(sorted_keys(palette.roles)) do
    css[#css + 1] = "--tang-" .. role .. ": " .. palette.roles[role] .. ";"
  end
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
    css[#css + 1] = "--tang-seal-bg: " .. palette.art["seal-bg"] .. ";"
    css[#css + 1] = "--tang-seal-text: " .. palette.art["seal-text"] .. ";"
    local seal = setting(meta, "seal", dynasty == "song" and "大宋" or "大唐")
    if seal ~= "false" then
      css[#css + 1] = '--tang-seal: "' .. seal_text(seal) .. '";'
    end
  end
  local header = "<style>:root { " .. table.concat(css, " ") .. " }</style>"
  if ornate then
    header = header .. '\n<script>document.documentElement.classList.add("'
      .. table.concat(classes, '", "') .. '");</script>'
  end
  if setting(meta, "web-fonts", "false") == "true" then
    for _, url in ipairs(WEB_FONTS) do
      header = header .. '\n<link rel="stylesheet" href="' .. url .. '">'
    end
  end
  quarto.doc.include_text("in-header", header)
  return meta
end

-- Level-1 headings above the slide level become colored section slides.
local function style_section(el)
  if not palette or el.level ~= 1 then return nil end
  if (PANDOC_WRITER_OPTIONS.slide_level or 2) < 2 then return nil end
  for key in pairs(el.attributes) do
    if key:match("background") then return nil end
  end
  el.classes:insert("tang-section")
  el.attributes["background-color"] = palette.roles["section-bg"]
  return el
end

return { { Meta = read_settings }, { Header = style_section } }
