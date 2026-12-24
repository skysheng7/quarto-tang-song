-- Indexed PNGs let us dye a whole painting without decoding its pixels.
-- Rebuild just the PLTE chunk and its PNG checksum. The transparent edges,
-- relief lighting and fine grain are shared across all the palettes.
local function crc32(bytes)
  local crc = 0xffffffff
  for i = 1, #bytes do
    crc = crc ~ bytes:byte(i)
    for _ = 1, 8 do
      crc = (crc >> 1) ~ (0xedb88320 * (crc & 1))
    end
  end
  return crc ~ 0xffffffff
end

local function rgb(hex)
  local n = tonumber(hex:sub(2), 16)
  return {n >> 16, (n >> 8) & 255, n & 255}
end

local function value(c)
  return .299*c[1] + .587*c[2] + .114*c[3]
end

local function clamp(x, limit)
  return math.max(0, math.min(limit or 1, x))
end

local function mix(a, b, t)
  local c = {}
  for i = 1, 3 do c[i] = a[i] + t*(b[i]-a[i]) end
  return c
end

-- Preserve the value modelling of silk, shadow and gold leaf while shifting
-- warm and cool areas towards distinct swatches in this particular palette.
local function pigments(p, surface)
  local ground = rgb(p.roles[surface])
  local ink, light, warm, cool, red
  for _, hex in ipairs(p.colors) do
    local c = rgb(hex)
    if not ink or value(c) < value(ink) then ink = c end
    if not light or value(c) > value(light) then light = c end
    if not red or c[1]-c[2] > red[1]-red[2] then red = c end
    if not warm or c[1]-c[3] > warm[1]-warm[3] then warm = c end
    if not cool or c[1]-c[3] < cool[1]-cool[3] then cool = c end
  end
  local dark = value(ground) < 140
  ink = mix(ink, {0,0,0}, .52)
  light = mix(light, {255,255,255}, .66)
  local accent = rgb(p.roles.accent)
  return function(r,g,b, silk)
    local y = value({r,g,b})
    local tint = mix(cool, warm, clamp((r-g + .25*(r-b) + 6)/62))
    -- Cinnabar has much less green than gilt, even at the same brightness.
    local cinnabar = clamp((r-g - .85*(g-b)-17)/54)
    tint = mix(tint, red, cinnabar)
    local mid = mix(tint, accent, .12)
    if not silk and not dark then mid = mix(mid,ink,.19) end
    local v = clamp((y-18)/231)
    if not silk and not dark then v = v^1.22 end
    local tone = v < .5 and mix(ink,mid,2*v) or mix(mid,light,2*v-1)
    if not silk and dark and value(mid) < 100 then
      tone = mix(tone,light,.18*math.sin(math.pi*v))
    end
    if silk then
      -- The undisturbed silk is pale ochre in the original scrolls.
      local dye = clamp((222-y)/102)
      local grain = (y-221)*.60
      local paper = {}
      for i=1,3 do paper[i] = clamp(ground[i]+grain,255) end
      if dark then
        local highlight = mix(tint,light,.64)
        tone = mix(tone, highlight, clamp((y-60)/100)*.84)
      end
      tone = mix(paper, tone, dye)
    end
    return string.char(math.floor(tone[1]+.5),math.floor(tone[2]+.5),math.floor(tone[3]+.5))
  end
end

local function dye_png(data, pigment, silk)
  local start = assert(data:find("PLTE",1,true), "Paintings must be indexed PNGs")
  local size = string.unpack(">I4", data, start-4)
  local entries = {"PLTE"}
  for i=start+4,start+size+3,3 do
    local r,g,b = data:byte(i,i+2)
    entries[#entries+1] = pigment(r,g,b,silk)
  end
  local chunk = table.concat(entries)
  local header = data:sub(1,start-1)..chunk..string.pack(">I4",crc32(chunk))
  -- Align the split so the gallery can share base64 pixel data across cards.
  local split = #header + (-#header)%3
  return header..data:sub(#header+1,split),split
end

-- Coordinates on the 1600 x 900 scroll. Let branches and stems run out
-- of the picture, and let the architecture recede into the bank of clouds.
local placement = {
  baoxiang={994,-105,820,.90}, horse={934,86,621,.96},
  palace={924,174,763,.97}, peony={938,162,808,.96},
  plum={931,-146,774,.96}, crane={887,45,493,.97}, lotus={945,239,767,.96}
}

return function(name, subject, depth, palette, read, encode)
  local small = name == "corner"
  local surface = small and "bg" or name == "section" and "section-bg" or "title-bg"
  local pigment = pigments(palette,surface)
  local function image(key, silk)
    local id = key.."-"..depth
    local data = read("motifs/paintings/"..id..".png")
    local header,split = dye_png(data,pigment,silk)
    return encode(id,header,data,split)
  end
  if small then return image(subject,false) end
  local tang = subject=="palace" or subject=="horse" or subject=="baoxiang" or subject=="peony"
  local art = read("motifs/scroll.svg")
  local figure = ""
  if placement[subject] then
    local x,y,w,opacity = table.unpack(placement[subject])
    if subject=="horse" and depth=="2d" then x,y,w=904,65,490 end
    figure = string.format('<image x="%d" y="%d" width="%d" height="%d" opacity="%s" xlink:href="data:image/png;base64,%s"/>',x,y,w,w,opacity,image(subject,false))
  end
  local fields = {
    ground=palette.roles[surface], figure=figure,
    landscape=image(tang and "tang" or "song",true),
    haze=subject=="mountains" and "0" or tang and ".13" or ".47",
    mask=subject=="palace" and 'mask="url(#mist)"' or "",
    edge=subject=="palace" and 'mask="url(#veil)"' or "",
    margin=name=="print-banner" and "1" or ".52",
    start=name=="print-banner" and "-1325" or "0",
    width=name=="print-banner" and "2925" or "1600",
  }
  return (art:gsub("{{(%w+)}}",function(key) return assert(fields[key],key) end))
end
