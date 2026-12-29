-- Gives the article the shape of each format. The text is the same in the page and in the PDF, and here is
-- what changes:
--
-- - The notes go to the margin, in a box next to the sentence that needs them.
-- - ![Caption](figures/queue.svg) becomes the drawing for the reader: light or dark, for a computer or for a
--   phone. The PDF has the light one.
-- - The openings of the parts, the quotes, the boxes and the lists of tasks call a function of
--   ../Typst/design.typ in the PDF. In the page they have a class, and common.scss gives them their look.
--
-- The text for the people who can't see a figure is inside of the SVG. Our Python code wrote it there.

local typst = quarto.doc.is_format("typst")

local function exists(path)
  local file = io.open(path)
  return file ~= nil and file:close()
end

-- The width, the height and the description of a drawing
local function read_drawing(path)
  local file = assert(io.open(path), "We didn't find " .. path .. ". Did you run draw.py?")
  local svg = file:read("a")
  file:close()
  local width, height = svg:match('width="(%d+)" height="(%d+)"')
  local text = svg:match("<desc>(.-)</desc>"):gsub("&quot;", '"'):gsub("&#x27;", "'"):gsub("&amp;", "&")
  return {width = tonumber(width), height = tonumber(height), description = text}
end

local function raw(text)
  return pandoc.RawInline(typst and "typst" or "html", text)
end

local function raw_block(text)
  return pandoc.RawBlock(typst and "typst" or "html", text)
end

-- Puts some blocks inside of the brackets of a function of Typst: #name(arguments)[blocks][more blocks].
-- A bracket has to be next to the previous one. In another line, Typst reads it as text.
local function call(name, ...)
  local result = pandoc.Blocks({})
  for i, blocks in ipairs({...}) do
    result:insert(raw_block(i == 1 and "#" .. name .. "[" or "]["))
    result:extend(blocks)
  end
  result:insert(raw_block("]"))
  return result
end

local function quoted(text)
  return '"' .. text:gsub("\\", "\\\\"):gsub('"', '\\"') .. '"'
end

------------------------------------------------------------------------------------------------------------
-- The drawings
------------------------------------------------------------------------------------------------------------

-- The page has up to four versions of each drawing, and the style sheet shows one of them
local VERSIONS = {
  {suffix = "-light", classes = {"light-content", "on-computer"}},
  {suffix = "-dark", classes = {"dark-content", "on-computer"}},
  {suffix = "-phone-light", classes = {"light-content", "on-phone"}},
  {suffix = "-phone-dark", classes = {"dark-content", "on-phone"}}
}

-- A drawing that is wider than the text goes over the margin too
local WIDTH_OF_THE_TEXT = 700

local function name_of(image)
  return image.src:match("^figures/([%w%-]+)%.svg$")
end

local function drawings(image)
  local name = name_of(image)
  if not name or not exists("figures/" .. name .. "-light.svg") then
    return nil
  end
  if typst then
    local path = "figures/" .. name .. "-light.svg"
    if image.classes:includes("logo") then
      return raw("#logo(" .. quoted(path) .. ")")
    end
    image.src = path
    image.attributes["alt"] = read_drawing(path).description
    image.attributes["width"] = "100%"
    return image
  end
  local result = pandoc.Inlines({})
  for _, version in ipairs(VERSIONS) do
    local path = "figures/" .. name .. version.suffix .. ".svg"
    if exists(path) then
      local copy = image:clone()
      local drawing = read_drawing(path)
      copy.src = path
      copy.classes:insert(version.classes[1])
      if exists("figures/" .. name .. "-phone-light.svg") then
        copy.classes:insert(version.classes[2])
      end
      -- The browser waits to download a drawing until the reader comes close. With the width and the height,
      -- it leaves the space ready, and the links of the page go to the right place. We write the pairs in a
      -- list, because with names Lua changes their order in each render, and Git shows a change
      copy.attributes = {
        {"width", tostring(drawing.width)}, {"height", tostring(drawing.height)}, {"loading", "lazy"},
        -- The name of the company is next to its logo, so a screen reader would say it twice
        {"alt", image.classes:includes("logo") and "" or drawing.description}
      }
      result:insert(copy)
    end
  end
  return result
end

local function Image(image)
  local result = drawings(image)
  if result then
    return result
  end
  local name = name_of(image)
  if name and exists(image.src) then
    -- A drawing with its own background is the same in both modes
    local drawing = read_drawing(image.src)
    image.attributes["alt"] = drawing.description
    if not typst then
      image.attributes["width"] = tostring(drawing.width)
      image.attributes["height"] = tostring(drawing.height)
      image.attributes["loading"] = "lazy"
    end
    return image
  end
end

local function is_wide(float)
  local wide = float.classes:includes("wide")
  pandoc.Blocks(quarto.utils.as_blocks(float.content)):walk({
    Image = function(image)
      local path = "figures/" .. (name_of(image) or "") .. "-light.svg"
      wide = wide or (exists(path) and read_drawing(path).width > WIDTH_OF_THE_TEXT)
    end
  })
  return wide
end

-- On a phone, each row of a wide table becomes a card, and then a cell needs the title of its column. The style
-- sheet hides it in the other screens. We can't write it in an attribute of the cell, because Quarto drops the
-- attributes when it applies tbl-colwidths
local function with_titles(tbl)
  local titles = tbl.head.rows[1].cells
  local bodies = tbl.bodies
  for _, body in ipairs(bodies) do
    for _, row in ipairs(body.body) do
      for i = 2, #row.cells do
        local title = pandoc.utils.blocks_to_inlines(titles[i].contents)
        row.cells[i].contents[1].content:insert(1, pandoc.Span(title, {class = "cell-title"}))
      end
    end
  end
  tbl.bodies = bodies -- Pandoc gave us a copy, and without this line the cells stay as they were
  return tbl
end

local function FloatRefTarget(float, node)
  if typst then
    local result = call(is_wide(float) and "wide" or "narrow", {node})
    -- The figures that react in the page have their address next to the text of the PDF
    if float.classes:includes("interactive") then
      result:insert(1, raw_block("#online(" .. quoted(float.identifier) .. ")"))
    end
    return result
  elseif float.classes:includes("wide") then
    float.content = quarto.utils.as_blocks(float.content):walk({Table = with_titles})
    return float
  elseif is_wide(float) then
    float.classes:insert("wide")
    return float
  end
end

------------------------------------------------------------------------------------------------------------
-- The notes
------------------------------------------------------------------------------------------------------------

local count = 0

-- A note starts with the term in bold: "**Triage.** To sort the cases..."
local function split(inlines)
  local term = inlines[1]
  assert(term and term.t == "Strong", "A note has to start with some words in bold")
  inlines:remove(1)
  if inlines[1] and inlines[1].t == "Space" then
    inlines:remove(1)
  end
  local title = pandoc.utils.stringify(term):gsub("%.$", "")
  return title, inlines
end

local function with_notes(paragraph)
  local notes = pandoc.Blocks({})
  paragraph = paragraph:walk({
    Note = function(note)
      count = count + 1
      local title, text = split(pandoc.utils.blocks_to_inlines(note.content))
      if typst then
        local result = pandoc.Inlines({raw("#note(" .. count .. ", " .. quoted(title) .. ")[")})
        result:extend(text)
        result:insert(raw("]"))
        return result
      end
      local id = title:lower():gsub("[^%w]+", "-"):gsub("%-$", "")
      notes:insert(pandoc.Div({
        pandoc.Para({pandoc.Span({pandoc.Str(tostring(count))}, {class = "note-number"}), pandoc.Str(title)}),
        pandoc.Para(text)
      }, pandoc.Attr("note-" .. id, {"note"}, {role = "note"})))
      return raw(string.format(
        '<a class="note-mark" id="mark-%s" href="#note-%s" aria-label="Note %d: %s">%d</a>',
        id, id, count, title, count
      ))
    end,
    -- A small drawing that goes in the margin, next to the paragraph where it is
    Image = function(image)
      if not image.classes:includes("spot") then
        return nil
      elseif typst then
        return raw("#spot(" .. quoted(image.src) .. ", " .. quoted(read_drawing(image.src:gsub("%.svg$", "-light.svg")).description) .. ")")
      end
      image.classes = {}
      notes:insert(pandoc.Div({pandoc.Plain({image})}, pandoc.Attr("", {"spot"})))
      return {}
    end,
    Span = function(span)
      if span.classes:includes("end") then
        -- The disc that closes the article
        return raw(typst and "#end-mark;" or '<span class="end-mark" aria-hidden="true"></span>')
      elseif span.classes:includes("number") then
        -- A number of the paragraph, in large letters for the people who are looking for a place to start
        local number, text = split(span.content)
        if typst then
          local result = pandoc.Inlines({raw("#number(" .. quoted(number) .. ")[")})
          result:extend(text)
          result:insert(raw("]"))
          return result
        end
        notes:insert(pandoc.Div({
          pandoc.Para({pandoc.Span({pandoc.Str(number)}, {class = "large"}), pandoc.Space(), pandoc.Span(text)})
        }, pandoc.Attr("", {"number"})))
        return {}
      end
    end
  })
  if #notes > 0 then
    local result = pandoc.Blocks({paragraph})
    result:extend(notes)
    return result
  end
  return paragraph
end

------------------------------------------------------------------------------------------------------------
-- The other parts of the design
------------------------------------------------------------------------------------------------------------

local function Div(div)
  if div.classes:includes("pull-quote") then
    local quote, who = div.content[1], div.content[2]
    if typst then
      return call("pull-quote", quote.content, {pandoc.Plain(who.content)})
    end
    return {
      raw_block('<figure class="pull-quote">'), quote,
      raw_block("<figcaption>"), pandoc.Plain(who.content), raw_block("</figcaption></figure>")
    }
  end
  if typst and div.classes:includes("colophon") then
    return call("colophon", div.content)
  end
  if typst and div.identifier == "refs" then
    return call("references", {div})
  end
end

local function Callout(callout)
  if typst then
    local title = pandoc.utils.stringify(callout.title)
    return call("notice(" .. quoted(callout.type) .. ", " .. quoted(title) .. ")", quarto.utils.as_blocks(callout.content))
  end
end

-- A list with boxes to tick: "- [ ] On Monday..."
local function BulletList(list)
  local tasks = pandoc.List({})
  for _, item in ipairs(list.content) do
    local first = item[1] and item[1].content
    if not typst or not first or #first == 0 or first[1].t ~= "Str" or first[1].text ~= "☐" then
      return nil
    end
    first:remove(1)
    first:remove(1)
    item[1].content = first
    tasks:insert(item)
  end
  return call("tasks", table.unpack(tasks))
end

local function Code(code)
  if typst then
    return raw("#code(" .. quoted(code.text) .. ")")
  end
end

-- A figure without a number. Quarto only keeps one of its images, and in the page we need the four versions
local function Figure(figure)
  if typst then
    return call("plain-figure", figure.content, figure.caption.long)
  end
  local result = pandoc.Blocks({raw_block('<figure class="quarto-figure' .. (is_wide(figure) and " wide" or "") .. '">')})
  result:extend(figure.content)
  result:insert(raw_block("<figcaption>"))
  result:extend(figure.caption.long)
  result:insert(raw_block("</figcaption></figure>"))
  return result
end

-- The heading of a part and the paragraph under it are one piece, with the number of the part. In the PDF,
-- what comes before the first part has its own page.
local function openings(doc)
  local result, part, lead = pandoc.Blocks({}), 0, false
  local i = 1
  while i <= #doc.blocks do
    local block = doc.blocks[i]
    if block.t == "Header" and block.level == 1 and block.classes:includes("part") then
      part = part + 1
      if part == 1 and typst then
        result = call("front", result)
      end
      local standfirst = doc.blocks[i + 1]
      assert(standfirst.t == "Div" and standfirst.classes:includes("standfirst"), "A part needs its standfirst")
      local path = "figures/part-" .. part .. ".svg"
      if typst then
        local arguments = part .. ", " .. quoted(read_drawing(path).description)
        result:extend(call("opening(" .. arguments .. ")", {block}, standfirst.content))
      else
        local image = pandoc.Image({}, path, "", {class = "part-number"})
        standfirst.content:insert(1, pandoc.Plain({image}))
        result:insert(block)
        result:insert(standfirst)
      end
      i = i + 2
      lead = true
    elseif lead and block.t == "Para" then
      -- The first paragraph of a part starts with a large letter
      lead = false
      if typst then
        result:extend(call("lead", {block}))
        -- Typst takes the letter as a drawing, and after a drawing it doesn't indent the paragraph. A figure
        -- between the two paragraphs goes to another place of the page
        local after = doc.blocks[i + 1].t == "Para" and doc.blocks[i + 1] or doc.blocks[i + 2]
        if after.t == "Para" then
          after.content:insert(1, raw("#indent;"))
        end
      else
        result:insert(pandoc.Div({block}, pandoc.Attr("", {"first-letter"})))
      end
      i = i + 1
    else
      if typst and block.identifier == "references" then
        result:insert(raw_block("#pagebreak()"))
      end
      if typst and block.identifier == "credits" then
        -- They go to the margin together with their title
        doc.blocks[i + 1].content:insert(1, block)
      else
        result:insert(block)
      end
      i = i + 1
    end
  end
  doc.blocks = result
  return doc
end

-- The cover of the page has the end of the title in another color, like the PDF
local function Meta(meta)
  if not typst then
    local title = pandoc.utils.stringify(meta.title)
    local start, finish = title:find("analysts in the loop", 1, true)
    assert(start, "The style of the cover needs the end of the title")
    -- The browser would cut "fraud-prevention" in two lines
    local before = title:sub(1, start - 1):gsub("fraud%-prevention", "<span>%0</span>")
    meta["cover-title"] = pandoc.Inlines({
      pandoc.RawInline("html", before), pandoc.Emph({pandoc.Str(title:sub(start, finish))})
    })
    return meta
  end
end

return {
  {Meta = Meta},
  {Pandoc = openings},
  {FloatRefTarget = FloatRefTarget},
  {Para = with_notes, Div = Div, Callout = Callout, BulletList = BulletList, Figure = Figure},
  {Image = Image, Code = Code}
}
