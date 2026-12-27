-- Puts the code of the project in the tutorial and in the slides. We write an empty block with the
-- name of a file and, if we don't need all of it, the text of its first and its last line:
--
--   ```{.python file="data_movement_and_transformation/utils/forecaster.py" from="def wape" to="return"}
--   ```
--
-- The code that you read is always the one that runs. If we change a file and one of those lines
-- disappears, the render stops here and tells us which one.
--
-- Other options:
--   docstrings="no"   leaves out the docstrings, when the text already explains the function
--   plus="1"         also takes that number of lines after the last one, like a closing bracket
--   cut="a|b"         leaves out the lines from the text a to the text b, and writes # ... there
--   notes="a|b"       puts the mark of a note in the first line with the text a, and in the one with
--                     the text b. The list after the block explains them.
--   name="no"         doesn't write the name of the file above the block

local repository = "https://github.com/jospablo777/time_series_feature_store/blob/main/"

local function read_lines(path)
  local file = assert(io.open("../" .. path), "The tutorial shows a file that doesn't exist: " .. path)
  local lines = {}
  for line in file:lines() do
    table.insert(lines, line)
  end
  file:close()
  return lines
end

local function find(lines, text, start, path)
  for number = start, #lines do
    if lines[number]:find(text, 1, true) then
      return number
    end
  end
  error(path .. " doesn't have this line anymore: " .. text)
end

local function without_middle(lines, texts, path)
  local a, b = texts:match("^(.-)|(.+)$")
  local first = find(lines, a, 1, path)
  local last = find(lines, b, first, path)
  local dots = lines[first]:match("^ *") .. (path:match("%.sql$") and "-- ..." or "# ...")
  local result = table.move(lines, 1, first - 1, 1, {})
  table.insert(result, dots)
  return table.move(lines, last + 1, #lines, #result + 1, result)
end

local function without_docstrings(lines)
  local result, inside = {}, false
  for _, line in ipairs(lines) do
    local quotes = line:match('^%s*"""')
    if inside then
      inside = not line:find('"""', 1, true)
    elseif quotes then
      -- A docstring of one line opens and closes in the same place
      inside = not line:match('^%s*""".*"""')
    else
      table.insert(result, line)
    end
  end
  return result
end

-- A piece from the middle of a function starts at the left margin too
local function without_margin(lines)
  local margin
  for _, line in ipairs(lines) do
    if line:match("%S") then
      local spaces = #line:match("^ *")
      margin = math.min(margin or spaces, spaces)
    end
  end
  for number, line in ipairs(lines) do
    lines[number] = line:sub((margin or 0) + 1)
  end
  return lines
end

function CodeBlock(block)
  local options = block.attributes
  local path = options["file"]
  if not path then
    return nil
  end

  local lines = read_lines(path)
  local first = options["from"] and find(lines, options["from"], 1, path) or 1
  local last = options["to"] and find(lines, options["to"], first, path) or #lines
  last = last + tonumber(options["plus"] or 0)
  lines = table.move(lines, first, last, 1, {})
  if options["cut"] then
    lines = without_middle(lines, options["cut"], path)
  end
  if options["docstrings"] == "no" then
    lines = without_docstrings(lines)
  end
  lines = without_margin(lines)

  local comment = path:match("%.sql$") and "-- <%d>" or "# <%d>"
  local number = 0
  for text in (options["notes"] or ""):gmatch("[^|]+") do
    number = number + 1
    local line = find(lines, text, 1, path)
    lines[line] = lines[line] .. " " .. comment:format(number)
  end

  local result = {}
  if options["name"] ~= "no" then
    local name = path:gsub("^data_movement_and_transformation/", "")
    local link = pandoc.Link(pandoc.Code(name), repository .. path)
    table.insert(result, pandoc.Div(pandoc.Para({"Filename: ", link}), pandoc.Attr("", {"filename"})))
  end
  for _, option in ipairs({"file", "from", "to", "plus", "cut", "docstrings", "notes", "name"}) do
    options[option] = nil
  end
  block.text = table.concat(lines, "\n")
  table.insert(result, block)
  return result
end
