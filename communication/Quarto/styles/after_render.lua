-- Quarto runs this script after each render, because _quarto.yml says so.
--
-- It takes out of the page the font of icons that Quarto adds: 2,000 icons, and the browser has to read their
-- list (99 KB) before it draws anything. We only need a moon and a sun, and they are in common.scss. It also
-- puts the name of each figure ("Figure 1") in its own element, so the style sheet can show it like the PDF does.
--
-- And it takes the document that Quarto writes for Typst to communication/Typst, next to its design.

local function read(path)
  local file = assert(io.open(path, "rb"), "We didn't find " .. path)
  local text = file:read("a")
  file:close()
  return text
end

local function write(path, text)
  local file = assert(io.open(path, "wb"))
  file:write(text)
  file:close()
end

local folder = os.getenv("QUARTO_PROJECT_OUTPUT_DIR")

for path in os.getenv("QUARTO_PROJECT_OUTPUT_FILES"):gmatch("[^\n]+") do
  local page = path:match("%.html$") and read(path) or ""
  local theme = page:match('href="(site_libs/bootstrap/bootstrap%-%x+%.min%.css)"')
  if theme then
    -- Without the font, an icon that isn't in our style would be an empty space
    theme = read(folder .. "/" .. theme)
    for icon in page:gmatch('class="bi (bi%-[%w%-]+)') do
      assert(theme:find("." .. icon .. "::before", 1, true), "Add the icon " .. icon .. " to common.scss")
    end
    page = page:gsub('<link href="site_libs/bootstrap/bootstrap%-icons%.css"[^>]*>\n?', "")
    for _, name in ipairs({"Figure", "Table"}) do
      page = page:gsub("(<figcaption[^>]*>%s*)(" .. name .. "&nbsp;%d+):", '%1<span class="label">%2</span>')
    end
    write(path, page)
  end
end

os.remove(folder .. "/site_libs/bootstrap/bootstrap-icons.css")
os.remove(folder .. "/site_libs/bootstrap/bootstrap-icons.woff")

-- Quarto copies all the content of this folder to the page, and it never empties it. If we leave it here, the
-- style files of an old design come back in each render. It isn't there when we only create the PDF
if pandoc.path.exists("site_libs") then pandoc.system.remove_directory("site_libs", true) end

local document = "technical_article.typ"
-- It isn't there when we only render the page (quarto render --to html)
if io.open(document) then
  -- The drawings and the fonts stay in this folder, and Typst looks for them from the folder of the document
  local text = read(document):gsub('"figures/', '"../Quarto/figures/')
  write("../Typst/" .. document, [[
// Quarto writes this document in each render. The text comes from ../Quarto/technical_article.qmd and the design
// from design.typ, so change those two: the next render deletes what you write here.
//
// Typst can create the PDF alone, without Quarto. In this folder, draw the figures and compile the document:
//   uv run ../diagrams/draw.py
//   typst compile --root .. --font-path ../Quarto/fonts technical_article.typ

]] .. text)
  os.remove(document)
end
