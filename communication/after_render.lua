-- Quarto runs this script when it finishes the site, because _quarto.yml has it in post-render.
--
-- Quarto adds to the page the two thousand icons of Bootstrap, and the tutorial uses a few. Here we
-- remove the others from the style sheet, so your browser downloads 1 KB where it used to download
-- 99 KB.

local site = os.getenv("QUARTO_PROJECT_OUTPUT_DIR")
local style_sheet = site .. "/site_libs/bootstrap/bootstrap-icons.css"

local function read(path)
  local file <close> = assert(io.open(path))
  return file:read("a")
end

-- An icon can be in the page, or in the script that adds the buttons when the page opens
local page = read(site .. "/tutorial.html") .. read(site .. "/site_libs/quarto-html/quarto.js")

local lines = {}
for line in read(style_sheet):gmatch("([^\n]*)\n") do
  -- Each icon has its own line, like .bi-check::before { content: "\f26b"; }
  local icon = line:match("^%.(bi%-[%w-]+)::before")
  if not icon or page:find(icon, 1, true) then
    table.insert(lines, line)
  end
end

local file <close> = assert(io.open(style_sheet, "w"))
file:write(table.concat(lines, "\n"), "\n")

-- A browser keeps the drawings that it already downloaded. If we change one and its address is the
-- same, a reader who comes back can still see the old one. So we add a piece of the hash of the file
-- to the address, like cover-dark.svg?v=1a2b3c4d, and a new drawing always has a new address.
local versions = {}
local function with_version(name)
  if not versions[name] then
    local image <close> = assert(io.open(site .. "/img/diagrams/" .. name, "rb"))
    versions[name] = pandoc.utils.sha1(image:read("a")):sub(1, 8)
  end
  return "img/diagrams/" .. name .. "?v=" .. versions[name]
end

for _, name in ipairs({"index.html", "tutorial.html"}) do
  local html = read(site .. "/" .. name)
  -- If we render only one page, the other one already has its versions, and we replace them
  html = html:gsub("(%.svg)%?v=%x+", "%1"):gsub("img/diagrams/([%w%-]+%.svg)", with_version)
  local page_file <close> = assert(io.open(site .. "/" .. name, "w"))
  page_file:write(html)
end
