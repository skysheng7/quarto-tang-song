-- Run by build_gallery.py. Render exactly the same scroll as the Quarto filter.
local files = {}
local function read(path)
  if not files[path] then
    local f = assert(io.open("_extensions/tang/"..path, "rb"))
    files[path] = f:read("a")
    f:close()
  end
  return files[path]
end
local paint = dofile("_extensions/tang/painting.lua")
local subjects = pandoc.json.decode(read("motifs/subjects.json"))
local collections = pandoc.json.decode(read("motifs/scenes.json"))
local output = {}
local tutorial = os.getenv("TANG_TUTORIAL") == "1"
local function encode(id,header)
  local hex = header:gsub(".",function(c) return string.format("%02x",c:byte()) end)
  return hex.."{{"..id.."}}"
end
for name,p in pairs(pandoc.json.decode(read("palettes.json"))) do
  local collection = collections[p.dynasty] or collections.tang
  local subject = subjects[name] or collection.default
  assert(collection.subjects[subject],name)
  for _,depth in ipairs({"2d","3d"}) do
    if tutorial then
      output[name] = output[name] or {}
      for dynasty, set in pairs(collections) do
        local main = set == collection and subject or set.default
        local card = {
          title = paint("title",main,depth,p,read,encode),
          section = paint("section",set.subjects[main],depth,p,read,encode),
        }
        for _, part in ipairs({"corner","border"}) do
          local svg = read("motifs/"..dynasty.."-"..part..".svg")
          card[part] = svg:gsub("{{([%w-]+)}}", function(key)
            if key=="painting" then return paint("corner",set.corner,depth,p,read,encode) end
            return assert(p.art[key] or p.roles[key])
          end)
        end
        output[name][dynasty..depth] = card
      end
    else
      output[name..depth] = paint("title",subject,depth,p,read,encode)
    end
  end
end
print(pandoc.json.encode(output))
