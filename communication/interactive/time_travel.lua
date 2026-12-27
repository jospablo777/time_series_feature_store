-- Adds the chart that the reader can move. In the article we write ::: {.time-travel}, with the text for
-- the browsers without JavaScript. This filter gives it the bottles of each week, the program and its
-- styles.

local function Div(div)
  if not div.classes:includes("time-travel") then
    return nil
  end

  local first_week, bottles = nil, {}
  for line in io.lines("diagrams/chart_data/time_travel.csv") do
    local week, number = line:match("^(%d+%-%d+%-%d+),(%d+)$")
    if week then
      first_week = first_week or week
      table.insert(bottles, number)
    end
  end
  assert(first_week, "Run get_numbers.py first: time_travel.csv has no weeks")
  div.attributes["first-week"] = first_week
  div.attributes["bottles"] = table.concat(bottles, ",")

  quarto.doc.add_html_dependency({
    name = "time-travel",
    version = "1.0.0",
    scripts = {{path = "time_travel.js", afterBody = true}},
    stylesheets = {"time_travel.css"},
  })
  return div
end

return {{Div = Div}}
