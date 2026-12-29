// Quarto writes this document in each render. The text comes from ../Quarto/technical_article.qmd and the design
// from design.typ, so change those two: the next render deletes what you write here.
//
// Typst can create the PDF alone, without Quarto. In this folder, draw the figures and compile the document:
//   uv run ../diagrams/draw.py
//   typst compile --root .. --font-path ../Quarto/fonts technical_article.typ

// The design of the PDF. Quarto writes the text of the article with the functions of this file, and
// styles/article.lua calls the rest: note, spot, wide, opening, pull-quote, notice, tasks, colophon and references.

// The colors are the ones of communication/diagrams/colors.py, in light mode
#let ink = rgb("#17181C")
#let soft = rgb("#5A5B63")
#let edge = rgb("#D8D2C4")
#let cream = rgb("#F7F3EA")
#let night = rgb("#121317")
#let on-night = rgb("#F7F3EA")
#let on-night-soft = rgb("#B9B7B0")
#let amber = rgb("#FFB224")
#let amber-text = rgb("#855000")
#let teal = rgb("#1AB1A6")
#let purple = rgb("#9A7BFF")
#let pink = rgb("#EEBCFB")
#let green = rgb("#7BE39E")
#let red = rgb("#FF5A60")

#let sans = "Work Sans"
#let serif = "Literata"
#let display = "Fraunces"
#let mono = "JetBrains Mono"

// Fraunces and Literata change their shapes with the size of the letters. Typst doesn't choose the shape
// alone, so each size asks for its own.
#let titled(size, weight: 600, ..style, body) = text(
  font: display, size: size, weight: weight, variations: (opsz: calc.min(size.pt() * 1.6, 144)), ..style, body,
)

// An A4 page: 20 mm, the text (112), 8 mm, the notes (50), 20 mm
#let left-space = 20mm
#let text-width = 112mm
#let notes-width = 50mm
#let gutter = 8mm
#let full-width = text-width + gutter + notes-width
#let top-space = 25mm
#let bottom-space = 25mm

// ---------------------------------------------------------------------------------------------------------
// The shapes of the logo of Nerdearla: tubes and discs
// ---------------------------------------------------------------------------------------------------------

#let tube(from, to, color: amber, width: 2.4pt) = line(
  start: from, end: to, stroke: (paint: color, thickness: width, cap: "round"),
)

// A disc with a hole, with its center in x, y
#let payment(x, y, size, color: ink, hole: white) = {
  place(dx: x - size / 2, dy: y - size / 2, circle(radius: size / 2, fill: color))
  place(dx: x - size / 6, dy: y - size / 6, circle(radius: size / 6, fill: hole))
}

// Two parallel lines that turn with round corners. We draw a thick line, and a thinner one over it
#let track(points, width: 5mm, line: 1mm, radius: 6mm, color: amber, back: white) = {
  let toward(a, b, distance) = {
    let (x, y) = (b.at(0) - a.at(0), b.at(1) - a.at(1))
    let size = calc.sqrt(calc.pow(x / 1mm, 2) + calc.pow(y / 1mm, 2)) * 1mm
    (a.at(0) + x * (distance / size), a.at(1) + y * (distance / size))
  }
  let route = (curve.move(points.first()),)
  for i in range(1, points.len() - 1) {
    let (before, corner, after) = points.slice(i - 1, i + 2)
    let (start, end) = (toward(corner, before, radius), toward(corner, after, radius))
    // With 0.45 of the radius, the curve is almost a circle
    route.push(curve.line(start))
    route.push(curve.cubic(toward(corner, before, radius * 0.45), toward(corner, after, radius * 0.45), end))
  }
  route.push(curve.line(points.last()))
  for (paint, thickness) in ((color, width + line), (back, width - line)) {
    place(curve(stroke: (paint: paint, thickness: thickness, cap: "round"), ..route))
  }
}

// The narrowest width with the same number of lines. A title doesn't end with one word alone in its line
#let balanced(body) = layout(size => {
  let lines(width) = measure(width: width, body).height
  let (low, high) = (size.width * 0.4, size.width)
  let height = lines(high)
  for _ in range(8) {
    let middle = (low + high) / 2
    if lines(middle) > height { low = middle } else { high = middle }
  }
  block(width: high + 0.1mm, body)
})

// ---------------------------------------------------------------------------------------------------------
// The margin. The notes look for their line, and they move when another note or a wide figure is there
// ---------------------------------------------------------------------------------------------------------

#let clearance = 4mm

// Places a group of notes between two heights. It returns nothing if they don't fit
#let fit(notes, start, end) = {
  let needed = notes.map(n => n.height).sum(default: 0pt) + clearance * calc.max(notes.len() - 1, 0)
  if needed > end - start { return none }
  let places = ()
  let free = start
  for n in notes {
    let y = calc.max(n.y, free)
    places.push(y)
    free = y + n.height + clearance
  }
  let limit = end
  for i in range(notes.len()).rev() {
    places.at(i) = calc.min(places.at(i), limit - notes.at(i).height)
    limit = places.at(i) - clearance
  }
  places
}

// Shares the notes between the free spaces of the page, and keeps the order that moves them the least
#let share(notes, rooms) = {
  if notes.len() == 0 { return (cost: 0pt, places: ()) }
  if rooms.len() == 0 { return none }
  let best = none
  for k in range(notes.len() + 1) {
    let here = fit(notes.slice(0, k), ..rooms.first())
    if here == none { break }
    let rest = share(notes.slice(k), rooms.slice(1))
    if rest == none { continue }
    let cost = rest.cost + here.zip(notes).map(((y, n)) => calc.abs(y - n.y)).sum(default: 0pt)
    if best == none or cost < best.cost { best = (cost: cost, places: here + rest.places) }
  }
  best
}

#let arrange(notes, walls) = {
  let rooms = ()
  let start = top-space
  for wall in walls.sorted(key: w => w.top) {
    if wall.top - clearance > start { rooms.push((start, wall.top - clearance)) }
    start = calc.max(start, wall.bottom + clearance)
  }
  if start < 297mm - bottom-space { rooms.push((start, 297mm - bottom-space)) }
  let result = share(notes, rooms)
  // Without enough space, a note stays next to its line and over the previous one. compare.py finds them
  if result == none { notes.map(n => n.y) } else { result.places }
}

#let in-margin(up: 0pt, body) = box(width: 0pt, context {
  let body = block(width: notes-width, body)
  let mine = here()
  let place-of(it) = it.location().position()
  [#metadata((height: measure(body).height, up: up))<margin-note>]
  let page = mine.position().page
  let notes = query(<margin-note>).filter(n => place-of(n).page == page)
  let index = query(selector(<margin-note>).before(mine)).filter(n => place-of(n).page == page).len()
  let walls = query(<wall-top>).zip(query(<wall-bottom>)).filter(((a, _)) => place-of(a).page == page)
  let places = arrange(
    notes.map(n => (y: place-of(n).y - n.value.up, height: n.value.height)),
    walls.map(((a, b)) => (top: place-of(a).y, bottom: place-of(b).y)),
  )
  let y = places.at(index, default: mine.position().y)
  place(top + left, dx: left-space + text-width + gutter - mine.position().x, dy: y - mine.position().y, body)
})

// The notes don't cover what is between these two marks
#let wall(body) = {
  [#metadata("top")<wall-top>]
  body
  [#metadata("bottom")<wall-bottom>]
}

#let disc(number, size: 11pt) = box(
  width: size, height: size, radius: 50%, fill: amber,
  align(center + horizon, text(font: sans, size: size * 0.62, weight: 700, fill: ink, number)),
)

// Without the joiners, a line could end between the word and its number
#let note(number, title, body) = {
  sym.wj
  text(font: sans, size: 0.64em, weight: 700, baseline: -0.55em, fill: amber-text, str(number))
  sym.wj
  in-margin(up: 6.4mm, block(
    width: 100%, fill: cream, radius: 2.4mm, inset: (x: 3.2mm, top: 3mm, bottom: 3.4mm),
    {
      set text(font: sans, size: 7.7pt, fill: ink, hyphenate: false)
      set par(justify: false, leading: 0.56em, first-line-indent: 0pt, spacing: 0.7em)
      block(below: 1.9mm, grid(
        columns: (11pt, 1fr), column-gutter: 1.7mm, align: horizon,
        disc(str(number)), text(size: 8.4pt, weight: 650, title),
      ))
      body
    },
  ))
  sym.wj
}

#let spot(path, alt) = in-margin(up: 8mm, align(center, image(
  path.replace(".svg", "-light.svg"), width: 34mm, alt: alt,
)))

// The address of a figure that reacts in the page
#let address = "https://jospablo777.github.io/fraud_ml_design_pattern/"
#let online(id) = place(in-margin(up: 8mm, block(
  width: 100%, stroke: 0.8pt + edge, radius: 2.4mm, inset: 3.2mm, {
    let url = address + "technical_article.html#" + id
    set text(font: sans, size: 7.7pt, hyphenate: false)
    set par(justify: false, leading: 0.56em, first-line-indent: 0pt)
    grid(
      columns: (17mm, 1fr), column-gutter: 3mm, align: horizon,
      image("../Quarto/figures/code-" + id.replace("fig-", "") + ".svg", width: 17mm, alt: "Code with the address of the figure"),
      link(url)[In the page you can move the costs of #ref(label(id), supplement: [Figure])],
    )
  },
)))

// A number of the paragraph next to it
#let number(value, body) = in-margin(up: 5mm, {
  set par(justify: false, leading: 0.56em, first-line-indent: 0pt, spacing: 0pt)
  block(height: 2mm, below: 3.4mm, {
    place(dy: 1mm, tube((1mm, 0mm), (13mm, 0mm), width: 1.8pt))
    payment(1mm, 1mm, 2.6mm, color: amber)
  })
  // With two paragraphs, a screen reader stops between the number and the sentence of the text
  block(below: 2.4mm, par(titled(27pt, weight: 460, value)))
  block(width: 42mm, par(text(font: sans, size: 7.7pt, fill: soft, hyphenate: false, body)))
})

// ---------------------------------------------------------------------------------------------------------
// The pieces of the text
// ---------------------------------------------------------------------------------------------------------

#let widen(body) = pad(right: -(gutter + notes-width), body)

// A figure goes to the top or to the bottom of its page, and the text continues around it. If each one stayed
// in its paragraph, the pages would end with large empty spaces.
#let floating(body) = place(auto, float: true, clearance: 8mm, body)
#let narrow(body) = floating(block(width: 100%, body))
#let wide(body) = floating(widen(wall(block(width: 100%, body))))

// `raw` has its own font, and its letters are 80% of the size around them. A text(font: ...) outside of it
// wouldn't change the font.
#let code(body) = box(fill: cream, outset: (y: 0.24em), inset: (x: 0.28em), radius: 0.24em, {
  show raw: set text(font: mono, size: 1.02em)
  raw(body)
})

// The name of the company is next to its logo, so a screen reader skips the drawing
#let logo(path) = box(baseline: 18%, pdf.artifact(image(path, height: 1.15em)))

#let pull-quote(quote, who) = block(above: 9mm, below: 9mm, width: 100%, breakable: false, {
  set par(justify: false, first-line-indent: 0pt)
  let body = {
    block(below: 4mm, {
      set par(leading: 0.4em)
      balanced(titled(23pt, weight: 430, style: "italic", hyphenate: false, quote))
    })
    text(font: sans, size: 8.2pt, fill: soft, who)
  }
  layout(size => {
    let height = measure(block(width: size.width - 10mm, body)).height
    place(tube((1mm, 5mm), (1mm, height)))
    payment(1mm, 1mm, 4mm, color: amber)
  })
  pad(left: 10mm, body)
})

#let indent = h(1.3em)

// The last word of the article has a payment after it
#let end-mark = {
  sym.wj
  h(0.5em)
  box(width: 0.8em, height: 0.8em, baseline: 0.08em, payment(0.4em, 0.4em, 0.8em, color: amber))
}

// The first paragraph of a part, with a letter as tall as three lines. We look for the words that fit next
// to it, and the rest of the paragraph continues under it.
#let lead(body) = {
  let children = if body.has("children") { body.children } else { (body,) }
  let first = children.position(it => it.func() == text and it.text.match(regex("^[A-Z]")) != none)
  let letter = children.at(first).text.first()
  let words = ()
  let word = []
  for (i, child) in children.enumerate() {
    if child == [ ] or child.func() == parbreak {
      words.push(word)
      word = []
    } else if child.func() == text {
      let pieces = child.text.split(" ")
      if i == first { pieces.at(0) = pieces.first().slice(1) }
      word += pieces.first()
      for piece in pieces.slice(1) {
        words.push(word)
        word = [#piece]
      }
    } else { word += child }
  }
  words.push(word)
  set par(first-line-indent: 0pt)
  layout(size => {
    let three = measure(block(width: 50mm)[H \ H \ H]).height
    let capital(size) = text(font: display, size: size, weight: 500, variations: (opsz: 100), fill: ink, letter)
    let capital = capital(100pt * (three / measure(capital(100pt)).height))
    let width = size.width - measure(capital).width - 2.2mm
    let (low, high) = (0, words.len())
    while high - low > 1 {
      let middle = calc.div-euclid(low + high, 2)
      if measure(block(width: width, words.slice(0, middle).join([ ]))).height <= three + 0.5pt { low = middle } else { high = middle }
    }
    block(above: 0pt, below: 0.74em, grid(
      columns: (auto, 1fr), column-gutter: 2.2mm,
      capital, words.slice(0, low).join([ ]) + linebreak(justify: true),
    ))
    words.slice(low).join([ ])
  })
}

#let plain-figure(body, caption) = block(above: 7mm, below: 7mm, width: 100%, {
  body
  set text(font: sans, size: 8pt, fill: soft)
  set par(first-line-indent: 0pt)
  caption
})

#let notice(kind, title, body) = block(
  above: 8mm, below: 8mm, width: 100%, breakable: false, fill: cream, radius: 3mm, inset: (x: 6mm, y: 5.4mm),
  {
    set par(justify: false, first-line-indent: 0pt, spacing: 0.9em)
    set text(font: sans, size: 8.6pt)
    block(below: 3mm, titled(14pt, title))
    body
  },
)

#let tasks(..items) = block(above: 5mm, below: 6mm, stack(spacing: 3.4mm, ..items.pos().map(item => grid(
  columns: (8mm, 1fr),
  box(width: 4mm, height: 4mm, radius: 0.9mm, stroke: 0.9pt + ink),
  {
    set par(justify: false)
    item
  },
))))

// The credits go in the margin, next to the end of the text. In the text they'd need a page only for them when
// the last one is full.
#let colophon(body) = place(in-margin(up: 34mm, {
  set text(font: sans, size: 7.4pt, fill: soft, hyphenate: false)
  set par(justify: false, leading: 0.62em, first-line-indent: 0pt)
  show heading: it => block(below: 2.6mm, titled(13pt, fill: ink, it.body))
  block(height: 2mm, below: 4mm, {
    place(dy: 1mm, tube((1mm, 0mm), (13mm, 0mm), width: 1.8pt))
    payment(1mm, 1mm, 2.6mm, color: amber)
  })
  body
}))

// The height of the band that closes the article
#let closing-height = 78mm

// The references start on a new page and go in two columns. In the last page both have the same height, and the
// closing band is under them. The columns of Typst fill the first one until the end of the page.
#let references(body) = {
  set text(font: sans, size: 7.2pt)
  set par(justify: false, leading: 0.5em, spacing: 0.75em, hanging-indent: 1.2em, first-line-indent: 0pt)
  let entries = body.children.find(it => it.func() == block).body.children.filter(it => it.func() == block)
  let width = (full-width - gutter) / 2
  let space = 0.75em
  context {
    let heights = entries.map(it => measure(block(width: width, it)).height)
    let tall(from, to) = heights.slice(from, to).sum(default: 0pt) + space.to-absolute() * calc.max(to - from - 1, 0)
    // How many entries fit in a column, after the first ones
    let fits(from, room) = {
      let to = from
      while to < entries.len() and tall(from, to + 1) <= room { to += 1 }
      to
    }
    let page-height = 297mm - top-space - bottom-space
    let room = 297mm - bottom-space - here().position().y - 1mm
    let band = closing-height - bottom-space + 10mm
    let pages = ()
    let from = 0
    while from < entries.len() {
      let middle = range(from, entries.len() + 1).find(i => tall(from, i) >= tall(i, entries.len()))
      if tall(from, middle) <= room - band {
        pages.push((from, middle, entries.len()))
        from = entries.len()
      } else {
        let first = fits(from, room)
        let second = fits(first, room)
        pages.push((from, first, second))
        from = second
      }
      room = page-height
    }
    for (i, (a, b, c)) in pages.enumerate() {
      if i > 0 { pagebreak() }
      widen(grid(
        columns: (width, width), column-gutter: gutter,
        stack(spacing: space, ..entries.slice(a, b)), stack(spacing: space, ..entries.slice(b, c)),
      ))
    }
  }
}

// The code of a block. Quarto gives us its lines with a function for each kind of word
#let Skylighting(fill: none, number: false, start: 1, lines) = block(
  above: 6mm, below: 6mm, width: 100%, breakable: false, fill: night, radius: 3mm, inset: (x: 5mm, y: 4.4mm),
  {
    set text(font: mono, size: 7.8pt, fill: on-night)
    set par(leading: 0.62em, justify: false, first-line-indent: 0pt)
    show raw: set text(font: mono, size: 7.8pt)
    lines.map(line => if line == [] { [~] } else { line }).join(linebreak())
  },
)
// The colors are the ones of styles/code.theme, for the page. A block with a kind of word that isn't here doesn't
// compile, so we have all of them.
#let kinds(count, color) = (words => text(fill: color, raw(words)),) * count
#let (NormalTok, VariableTok) = kinds(2, on-night)
#let (DataTypeTok, AttributeTok) = kinds(2, rgb("#5CD0C7"))
#let (ImportTok, ControlFlowTok, PreprocessorTok) = kinds(3, rgb("#B9A5FF"))
#let (KeywordTok, ConstantTok, ExtensionTok) = kinds(3, rgb("#F0C6FB"))
#let (StringTok, SpecialStringTok, VerbatimStringTok, CharTok, SpecialCharTok) = kinds(5, rgb("#FFC65C"))
#let (DecValTok, FloatTok, BaseNTok) = kinds(3, rgb("#FFC65C"))
#let (FunctionTok, BuiltInTok, OperatorTok, OtherTok, RegionMarkerTok) = kinds(5, on-night-soft)
#let (CommentTok, DocumentationTok, AnnotationTok, CommentVarTok, InformationTok) = kinds(5, on-night-soft)
#let (ErrorTok, AlertTok, WarningTok) = kinds(3, rgb("#FF9094"))

// ---------------------------------------------------------------------------------------------------------
// The parts
// ---------------------------------------------------------------------------------------------------------

#let opening(number, alt, title, standfirst) = {
  [#metadata(number)<opening>]
  block(above: 12mm, below: 10mm, breakable: false, sticky: true, wall(context {
    let first = here().position().y < top-space + 2mm
    pad(left: -left-space, right: -(gutter + notes-width + 20mm), block(
      width: 210mm, height: 78mm, fill: night, outset: (top: if first { top-space } else { 0mm }), {
        place(bottom + right, dx: -6mm, image(
          "../Quarto/figures/part-" + str(number) + ".svg", width: 126mm, alt: alt,
        ))
        place(left + horizon, dx: left-space, block(width: 84mm, {
          set par(justify: false, first-line-indent: 0pt)
          {
            show heading: it => block(below: 5mm, {
              set par(leading: 0.26em)
              balanced(titled(36pt, weight: 500, fill: on-night, hyphenate: false, it.body))
            })
            title
          }
          set par(leading: 0.62em)
          text(font: serif, size: 10.4pt, fill: on-night-soft, hyphenate: false, standfirst)
        }))
      },
    ))
  }))
}

// ---------------------------------------------------------------------------------------------------------
// The pages before the text
// ---------------------------------------------------------------------------------------------------------

#let cover(title, subtitle, authors, date-label, date) = page(margin: 0mm, header: none, footer: none, fill: night, {
  place(image("../Quarto/figures/cover.svg", width: 210mm, height: 297mm, alt: "Three analysts inside of the loop of the pattern"))
  place(top + left, dx: 16mm, dy: 14mm, image("../Quarto/figures/nerdearla.svg", width: 20mm, alt: "Logo of Nerdearla"))
  place(bottom + left, dx: 20mm, dy: -20mm, block(width: 172mm, {
    set text(fill: on-night)
    set par(justify: false, first-line-indent: 0pt, leading: 0.2em)
    show "analysts in the loop": it => box(text(fill: amber, style: "italic", it))
    block(below: 9mm, text(
      font: display, size: 47pt, weight: 460, variations: (opsz: 144), hyphenate: false, tracking: -0.01em, title,
    ))
    set text(font: sans, size: 9pt, fill: on-night-soft)
    set par(leading: 0.6em)
    grid(
      columns: (1fr, auto), align: (left, right + bottom),
      authors.map(a => {
        text(fill: on-night, weight: 600, size: 10pt, a.name)
        linebreak()
        a.affiliation
        linebreak()
        a.email
      }).join(parbreak()),
      [#subtitle \ #date-label #date],
    )
  }))
})

#let parts() = query(heading.where(level: 1))
#let page-of(it) = it.location().page()

// The contents, as a line with stations. The names and the pages come from the headings
#let map() = page(header: none, footer: none, margin: (x: 0mm, y: 0mm), context {
  let all = query(heading)
  let first = all.position(it => it.level == 1)
  let stops = all.slice(first)
  let third = stops.enumerate().filter(((_, it)) => it.level == 1).at(2).at(0)
  let columns = ((x: 28mm, y: 84mm, stops: stops.slice(0, third)), (x: 118mm, y: 36mm, stops: stops.slice(third)))

  // The place of each station
  let places = ()
  for column in columns {
    let y = column.y
    let mine = ()
    for it in column.stops {
      if it.level == 1 { y += 8.4mm }
      mine.push((x: column.x, y: y, it: it))
      y += if it.level == 1 { 11.6mm } else { 8.9mm }
    }
    places.push(mine)
  }
  let bottom = calc.max(..places.map(column => column.last().y))
  let (a, b) = columns.map(column => column.x)
  let turn = b - 13mm
  track((
    (a, places.at(0).first().y), (a, bottom + 9mm), (turn, bottom + 9mm), (turn, 26mm), (b, 26mm), (b, places.at(1).last().y),
  ))
  for d in (0.18, 0.36, 0.62, 0.84) {
    payment(turn, 26mm + (bottom - 26mm) * d, 2.6mm)
  }
  place(dx: 20mm, dy: 26mm, block(width: 70mm, {
    set par(leading: 0.24em, justify: false)
    titled(44pt, weight: 480)[Contents]
  }))
  for (x, y, it) in places.flatten() {
    let part = it.level == 1
    if part {
      place(dx: x - 5.4mm, dy: y - 5.4mm, circle(radius: 5.4mm, fill: night))
      place(dx: x - 5.4mm, dy: y - 5.4mm, box(width: 10.8mm, height: 10.8mm, align(center + horizon, {
        let number = parts().position(p => p.location() == it.location()) + 1
        titled(15pt, weight: 560, fill: amber, str(number))
      })))
    } else {
      payment(x, y, 2.6mm, color: soft)
    }
    let words = if part { titled(16pt, it.body) } else { text(font: sans, size: 9.2pt, it.body) }
    place(dx: x + 9mm, dy: y - 5mm, block(width: 63mm, height: 10mm, link(it.location(), {
      set text(fill: ink)
      set par(justify: false, leading: 0.4em, first-line-indent: 0pt)
      grid(
        columns: (1fr, auto), column-gutter: 3mm, rows: 10mm, align: horizon,
        words, text(font: sans, size: 8.4pt, weight: 600, fill: amber-text, str(page-of(it))),
      )
    })))
  }
})

// The abstract has its own page, with larger letters
#let front(body) = {
  show heading: it => block(below: 6mm, text(font: sans, size: 9pt, weight: 700, fill: amber-text, it.body))
  set par(first-line-indent: 0pt, spacing: 1em, leading: 0.62em, justify: false)
  widen({
    set text(font: display, size: 15.4pt, weight: 400, variations: (opsz: 20), hyphenate: false)
    body
  })
  pagebreak(weak: true)
}

#let running-head() = context {
  let page = here().page()
  // An opening at the top of the page covers this space
  if query(<opening>).any(it => page-of(it) == page and it.location().position().y < top-space + 2mm) { return }
  set text(font: sans, size: 7.2pt, fill: soft)
  widen(grid(
    columns: (text-width + gutter, 1fr), align: horizon,
    document.title,
    { box(image("../Quarto/figures/nerdearla.svg", height: 6mm), baseline: 35%); h(1.8mm); text(fill: ink, weight: 600)[Nerdearla Chile 2026] },
  ))
}

// The payment crosses the page as the reader crosses the article. The small discs are the parts
#let running-foot() = context {
  let page = here().page()
  if query(<closing>).any(it => page-of(it) == page) { return }
  let last = counter(std.page).final().first()
  let begins = parts().map(page-of)
  let start = begins.first()
  let at(p) = (text-width - 4mm) * calc.clamp((p - start) / (last - start), 0, 1) + 2mm
  let part = begins.filter(p => p <= page).len()
  set text(font: sans, size: 7.2pt, fill: soft)
  widen(grid(
    columns: (text-width + gutter, 1fr, auto), align: horizon,
    box(width: text-width, height: 4mm, {
      place(dy: 2mm, tube((2mm, 0mm), (text-width - 2mm, 0mm), color: edge, width: 1.2pt))
      if part > 0 { place(dy: 2mm, tube((2mm, 0mm), (at(page), 0mm), width: 1.6pt)) }
      for p in begins {
        payment(at(p), 2mm, 2.2mm, color: if p <= page { amber } else { edge })
      }
      if part > 0 { payment(at(page), 2mm, 3.6mm) }
    }),
    if part > 0 { parts().at(part - 1).body },
    text(size: 9pt, weight: 650, fill: ink, str(page)),
  ))
}

// The last page invites to continue in the page
#let closing = place(bottom, float: true, clearance: 10mm, pad(
  left: -left-space, right: -(gutter + notes-width + 20mm), bottom: -bottom-space,
  block(width: 210mm, height: closing-height, fill: night, {
    [#metadata("closing")<closing>]
    place(right + horizon, dx: -10mm, image("../Quarto/figures/hero.svg", height: 68mm, alt: "Three analysts inside of the loop of the pattern"))
    place(left + horizon, dx: left-space, block(width: 96mm, grid(
      columns: (26mm, 1fr), column-gutter: 7mm, align: horizon,
      box(fill: white, inset: 2mm, radius: 1.6mm, image("../Quarto/figures/code-page.svg", width: 22mm, alt: "Code with the address of the page")),
      {
        set par(justify: false, first-line-indent: 0pt, leading: 0.6em, spacing: 0.9em)
        set text(font: sans, size: 8.4pt, fill: on-night-soft, hyphenate: false)
        balanced(titled(17pt, fill: on-night)[This article is also a page])
        parbreak()
        [There you can move the costs and see what happens to the gray zone.]
        parbreak()
        link(address, text(fill: amber, address.replace("https://", "")))
      },
    )))
  }),
))

// ---------------------------------------------------------------------------------------------------------
// The article
// ---------------------------------------------------------------------------------------------------------

#let article(title: none, subtitle: none, authors: (), date-label: none, date: none, description: none, doc) = {
  set document(title: title, author: authors.map(a => a.name), description: description)
  set text(font: serif, size: 10pt, fill: ink, lang: "en", region: "US", variations: (opsz: 10), hyphenate: true)
  set par(
    justify: true, leading: 0.74em, spacing: 0.74em, first-line-indent: 1.3em,
    // The letters absorb a part of the space that a line needs, so the words don't separate so much
    justification-limits: (spacing: (min: 82%, max: 145%), tracking: (min: -0.003em, max: 0.01em)),
  )
  set page(
    paper: "a4",
    margin: (left: left-space, right: gutter + notes-width + 20mm, top: top-space, bottom: bottom-space),
    header: running-head(), header-ascent: 9mm,
    footer: running-foot(), footer-descent: 9mm,
  )
  set heading(numbering: none)
  show heading.where(level: 2): it => block(above: 9mm, below: 4.2mm, sticky: true, {
    set par(leading: 0.34em, justify: false)
    balanced(titled(18pt, hyphenate: false, it.body))
  })
  // The names of the sources are quiet, and the links that leave the article have a color
  show link: it => {
    let source = type(it.dest) == label and str(it.dest).starts-with("ref-")
    set text(hyphenate: false, fill: if source { soft } else { rgb("#08706B") })
    it
  }

  set figure(gap: 3mm)
  show figure.caption: it => context {
    set text(font: sans, size: 8pt, fill: soft)
    set par(justify: false, leading: 0.56em, first-line-indent: 0pt)
    align(left, block(width: 100%, inset: (right: 6mm), {
      text(weight: 650, fill: ink, it.supplement + [ ] + it.counter.display(it.numbering))
      h(1.6mm)
      it.body
    }))
  }
  show figure: set block(above: 7mm, below: 7mm, breakable: false)
  show figure.where(kind: "quarto-float-tbl"): it => {
    set text(font: sans, size: 8.2pt, hyphenate: false)
    set par(justify: false, leading: 0.56em, first-line-indent: 0pt)
    // The reader writes in the last table, so its rows are taller
    let height = if it.at("label", default: none) == <tbl-yours> { 3mm } else { 2.1mm }
    set table(stroke: (x, y) => (bottom: if y == 0 { 1.1pt + ink } else { 0.5pt + edge }), inset: (x: 2mm, y: height))
    show table.cell.where(y: 0): set text(weight: 650)
    show table.hline: none
    it
  }
  set list(marker: text(fill: amber, size: 1.3em, baseline: -0.05em, sym.bullet), indent: 0pt, body-indent: 0.7em, spacing: 0.9em)
  set enum(indent: 0pt, body-indent: 0.8em, spacing: 0.9em)
  show math.equation.where(block: true): set block(above: 5mm, below: 5mm)

  cover(title, subtitle, authors, date-label, date)
  map()
  doc
  closing
}
// ---------------------------------------------------------------------------------------------------------
// The text of the article
// ---------------------------------------------------------------------------------------------------------

#show: article.with(
  title: [Designing fraud-prevention systems that keep analysts in the loop],
  subtitle: [A technical article extending the Nerdearla Chile 2026 talk],
  authors: ((name: "José P. Barrantes", affiliation: [IBM Cloud, Fraud Science and Engineering], email: [jospablo777\@gmail.com], url: "https:/\/www.linkedin.com/in/jose-barrantes/"),),
  date-label: [Last updated],
  date: [December 28, 2026],
  description: "A design pattern for fraud prevention that joins rules, machine learning and analysts: thresholds from costs, full queues, late scores, and the records that connect the parts.",
)

#front[
#heading(level: 2, numbering: none)[Abstract]
<abstract>
A fraud team has rules, a model and some analysts, and each of the three fails in its own way. The rules only know what somebody already wrote. The model returns a probability, and a probability doesn't say what to do with the payment. The analysts see what the other two miss, but they have time for some tens of cases a day.

This article describes a design pattern that joins them. The rules take the explicit cases, the model gives a score to the rest, and a policy turns each score into an action. The analysts review the cases where their time pays for itself, and their answers go back to the other parts.

The idea is from 1970, and several companies use it today. We add what you need to build it next week: how to get the thresholds from your costs, what to do when the queue is full or the score is late, how many automatic cases to check, and the data that each part gives to the next one. We test it with the numbers of an invented company, where it costs 23% less than the model alone. We also show the case where it only saves three dollars.

#plain-figure[
#box(image("../Quarto/figures/short-path-light.svg", width: 100.0%, alt: "The path of a payment, as a line with stations. The rules (pink) have what we already know, the model (teal) says how probable a fraud is, and the policy (purple) decides what we do. From there, three lines leave: block (red), approve (green), and the analysts (amber), who find out what is behind the case. The line of the analysts returns to the beginning."))
][
The pattern in one line. Each part keeps its color in the rest of the figures.
]
#notice("note", "About this edition")[
We presented this pattern on April 17, 2026, in a #link("https://nerdearla.com/chile/schedule/prevencion-de-fraude-machine-learning-y-patrones-de-diseno-manten-a-tus-analistas-en-el-loop/")[talk at Nerdearla Chile]. The #link("https://nerdearla.com/nerdflix/tHTcBGFZgZ4/")[recording] and the #link("https://github.com/jospablo777/fraud_ml_design_pattern/blob/main/Nerdearla-fraud_prevention_ML_and_architecture.pdf")[original slides] are in Spanish. For this edition we read the sources again, corrected the references, and wrote the parts that didn't fit in the talk. The article and the figures of April are in the #link("https://github.com/jospablo777/fraud_ml_design_pattern/tree/nerdearla-chile-2026")[version of the talk].

]
]
#opening(1, "A number one made of tracks, and a tired analyst.")[
= Twenty cases on a Monday
<part-problem>
][
Why a better model doesn't empty the queue, and what the rules, the model and the analysts can do that the others can't.

]
== Introduction
<introduction>
#lead[
On Monday morning, twenty cases wait for the fraud team. The team has three analysts. One of them opens the first case and looks for the customer in one system, for her phone in another one, and for her old complaints in a spreadsheet that only one person understands. It takes her an hour.

]
#indent;Twenty cases are twenty hours of work, and three analysts with six hours each for reviews have eighteen. At the end of the day two cases are still there. On Tuesday another twenty arrive.

We invented this team and its numbers, and we'll stay with it until the end of the article. The first idea to help them is to let a model decide. It answers the twenty cases in less than a minute, and nobody has to open the spreadsheet again. Ten of them are easy, because these customers buy what they always buy. Another five are easy too: the same card tried forty purchases in two minutes. The last five are different. One of them is a payment from a hotel in Lima at three in the morning, with a phone that we have never seen. She can be a customer on vacation, or somebody who has the customer's card. The model says 40%. If we block the payment and she is the customer, she sleeps in the lobby. If we approve it and she isn't, we pay for the room.

The second idea is the pattern of this article. The model takes the fifteen clear cases and the analysts take the other five. That's five hours of work between three people, so they finish before lunch, and somebody has time to call the hotel in Lima (#ref(<fig-twenty-cases>, supplement: [Figure])).

#wide[
#figure([
#box(image("../Quarto/figures/twenty-cases-light.svg", width: 100.0%, alt: "Three rows. By hand: the day of the team has 18 places of one hour, the twenty cases fill all of them, and two cases wait until Tuesday. The model alone: it answers the twenty cases in less than a minute, 10 clear customers, 5 clear frauds and 5 answers that nobody trusts, and the day of the analysts is empty. The pattern: the model closes the 15 clear cases, and the other 5 take 5 of the 18 hours of the analysts. The numbers are invented."))
], caption: figure.caption(
position: bottom, 
[
The same twenty cases with three ways of working. By hand, the work doesn't fit in the day. With the model alone, five cases get an answer that nobody trusts. With the pattern, the analysts spend five hours on the cases that need them. The numbers are invented.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-twenty-cases>


]
Its name is human-in-the-loop triage#note(1, "Triage")[To sort the cases by the attention that they need, before anybody works on them. The word comes from the emergency room, where a nurse decides who sees the doctor first. "Human in the loop" means that people take some of the decisions of the system while it runs.], and the idea fits in one sentence. The work is in the details. We have to decide where those five cases start and where they end. We need a plan for the Monday when fifty of them arrive. And somebody has to find the errors in the fifteen that nobody opened. We'll answer the three with numbers that you can repeat and with records that you can copy. If you are in a hurry, start with #link(<sec-thresholds>)[the thresholds] and come back when a word is new for you. The notes next to the text explain them.

== Why fraud prevention becomes an architecture problem
<why-fraud-prevention-becomes-an-architecture-problem>
If fraud were only a classification problem, a better model would solve it. Let's see how far a very good one takes us.

The company of our analysts receives 20,000 payments a day, and 20 of them are frauds. That share, 1 in 1,000, is the one that Stripe gives for online payments \(#link(<ref-StripeRadar2023>)[Drapeau, 2023]). Monzo, a bank, talks about 1 in 10,000 \(#link(<ref-MonzoPlatform2025>)[Kelsey, 2025]). Now imagine a detector that recognizes 99% of the frauds and 99% of the good customers. At the end of the day it has found almost all the frauds. It has also marked 1% of 19,980 good customers, which is 200 people. The team receives 220 alerts, and only 20 of them are frauds (#ref(<fig-base-rate>, supplement: [Figure])). Let's say that, with better tools, a review takes ten minutes instead of an hour. The alerts still need 37 hours of work, and the team has 18.

#wide[
#figure([
#box(image("../Quarto/figures/base-rate-light.svg", width: 100.0%, alt: "On the left, 20,000 small dots are the payments of a day, and 20 of them are frauds. A detector that is right 99% of the time marks 220 payments. On the right, 220 circles are the alerts: 20 are frauds and 200 are good customers. A line after the first 108 alerts shows where the day of the team ends. Ten of the frauds are after the line, so nobody opens them today. The numbers are invented."))
], caption: figure.caption(
position: bottom, 
[
A detector that is right 99% of the time, with 20,000 payments and 20 frauds in a day. Each circle is an alert.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-base-rate>


]
Bolton and Hand did this calculation in 2002: of every 100 payments that such a detector marks, about 9 are frauds \(#link(<ref-Bolton2002>)[2002, p. 236]). The base rate#note(2, "Base rate")[The share of frauds among all the payments, before we look at any of them. When it's very low, even a small error in the good customers produces more alerts than all the frauds together.] does that, and no amount of effort in the model changes the share of frauds that enter.

Then there's the truth, which arrives late or never arrives. When we approve a fraud, the customer complains days or months later, if she notices it \(#link(<ref-Chen2022>)[Chen et al., 2022, p. 207]). When we block a good payment, nobody tells us: she uses another card, or she buys in another place. So we only learn the truth about the payments that our own system let pass, and the next model learns from them#note(3, "Selective labels")[The answers that we only know for some decisions, because the decision itself hides the others \(#link(<ref-Lakkaraju2017>)[Lakkaraju et al., 2017]). A judge who keeps a person in jail never sees if she would have come back to the trial. A company that blocks a payment never sees if it was good.].

The clock doesn't help either. A person is waiting in front of a screen, and Stripe answers in less than 100 milliseconds \(#link(<ref-StripeRadar2023>)[Drapeau, 2023]). An analyst needs minutes. She can't be inside of every payment, so somebody has to design which ones wait for her and what happens in the meantime.

#spot("../Quarto/figures/spot-swindler.svg", "A man smiles and holds a mask of another face.")And the other side reads our answers. Somebody with a hundred stolen cards can spend a few of them to learn what we block \(#link(<ref-Lunghi2023>)[Lunghi et al., 2023, p. 28]). Foster Provost wrote it in a comment to the article of Bolton and Hand, before most of the tools that we use existed:

#pull-quote[
As soon as a model is put into place, it begins to lose effectiveness.

][
Foster Provost, in Bolton & Hand (#link(<ref-Bolton2002>)[2002, p. 250])
]
A better model helps with the arithmetic. The labels, the clock and the adversary need something around the model, like a queue, a record of each decision and a plan for the bad days. To decide what those parts are and how they talk to each other is the work of software architecture.

== What each part gives, and what it lacks
<sec-parts>
A rule is a sentence that a person wrote: block the card after ten attempts in one minute. It answers in microseconds, and when a customer complains we can read why we blocked her. Its weakness is that it only knows what we already know. The person who learns that ten attempts are too many will stop at nine, and we'll write another rule. After some years there are hundreds of them, and nobody dares to delete one. Use rules for what doesn't need a probability, like a list of stolen cards or a limit that the law sets.

A model joins hundreds of signals that no person could join, and it reads the last payment of the night with the same attention as the first one. It answers with a score#note(4, "Score")[The number that the model gives to a payment. In this article it's always the probability that the payment is a fraud, between 0 and 1. Many models return a number that looks like a probability and isn't one, and that has its own paragraph in the section about thresholds.]. It learned from the past, so a new kind of fraud can look normal to it, and it loses quality while the world changes#note(5, "Drift")[The slow (or sudden) difference between the data that the model learned from and the data that it reads now. Customers change their habits, and fraudsters change them on purpose. In 2021, the authors of a model for the queues of a museum in Florence asked if they could still trust it when the museum opened again after the lockdown. Their answer was "Probably not!" \(#link(<ref-Muccini2021>)[Muccini & Vaidhyanathan, 2021, Section IV]).]. Explaining its answer is harder than reading a rule. Use it when there are too many signals for a person and you already have labels#note(6, "Label")[The true answer of a past case, fraud or good, that the model uses to learn.] to learn from.

An analyst can do something that the other two can't: she can find out more. She calls the customer, or she notices that five new accounts sent a photo of the same kitchen. She can also say that she has never seen something like this. But her day has a limited number of hours, and the cases that reach her are the hard ones. In an experiment with real payments of the gray zone, professional analysts were right in 62% of them \(#link(<ref-Jesus2021>)[Jesus et al., 2021], Table 1). Use her time where the model doubts and the error is expensive (#ref(<fig-three-pillars>, supplement: [Figure])).

#wide[
#figure([
#box(image("../Quarto/figures/three-pillars-light.svg", width: 100.0%, alt: "Three cards. The rules answer in microseconds. They give the same answer every time, with a reason that we can read, and they lack what nobody has written yet. The model answers in milliseconds. It joins hundreds of signals and never gets tired, but it only knows the past, and its answer is hard to explain. The analysts answer in minutes. They can find out more, for example with a call to the customer, and they have a limited number of hours. An arrow goes from what each one lacks to what the next one gives."))
], caption: figure.caption(
position: bottom, 
[
What the rules, the model and the analysts give to the system, and what each one lacks.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-three-pillars>


]
== The model is a small box
<from-hidden-technical-debt-to-ml-enabled-fraud-systems>
On a whiteboard, the model goes in the center and takes half of the space. In the code it's one of the small parts. Sculley et al.~drew it as a small box surrounded by big ones, and they say that a mature system might end up with at most 5% of machine learning code \(#link(<ref-Sculley2015>)[2015, pp. 4--5]). The other 95% also needs maintenance, and its cost has a name#note(7, "Hidden technical debt")[The work that we leave for later when we choose the quick way, with the interest that we pay on it. In a system with ML most of it is outside of the model, in the code that moves and checks the data.]. #ref(<fig-system-anatomy>, supplement: [Figure]) starts from their drawing and adds what fraud needs: the policy, and the analysts with their queue.

#wide[
#figure([
#box(image("../Quarto/figures/system-anatomy-light.svg", width: 100.0%, alt: "A group of boxes that touch each other. In the center there's a small one, the model, with 5% of the area. Around it there are the boxes of the original drawing: configuration, data collection, data checks, features, machines, service, monitoring, analysis tools and process tools. We added four: the rules, the policy, the records, and the analysts with their queue."))
], caption: figure.caption(
position: bottom, 
[
The code of the model is a small part of the system. Adapted from Sculley et al. (#link(<ref-Sculley2015>)[2015, Figure 1]), with the policy and the analysts.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-system-anatomy>


]
These systems break where two boxes touch. A team changes the name of a column, the model starts to receive an empty value, and for a whole weekend all the phones look new. Nobody made a mistake inside of their own box. In 20 interviews, Lewis, Bellomo, et al. (#link(<ref-Lewis2021Mismatch>)[2021, Sections II, III]) counted 140 problems like this one, where somebody assumed something false about another part. Of the information that nobody had shared, 36% was about the model, like how to call it or how to read its answer.

So we plan the parts together (#ref(<fig-planning-view>, supplement: [Figure])), and the analysts are one of them. In a Dutch bank they joined the project when the model was finished. The data scientists had described its signals with their own words, and the analysts had to write a translation document to understand them \(#link(<ref-Dobbe2024>)[Dobbe & Wolters, 2024, pp. 19, 33]). Invite an analyst to the first meeting. She will read that screen dozens of times a day, so she's the first person who can tell you what is missing.

#wide[
#figure([
#box(image("../Quarto/figures/planning-view-light.svg", width: 100.0%, alt: "Five horizontal lines, one for each group. Each line starts with a question, crosses a big station called the architecture, and ends in what the group decides. The analysts ask what they need to see, and they decide the screen and the reasons. Data science asks which signals we have, and decides the score. Finance asks what each error costs, and decides the thresholds. Engineering asks what happens if a part fails, and decides the deadline and the plan B. Legal asks if the customer can talk to a person, and decides the record and the complaints."))
], caption: figure.caption(
position: bottom, 
[
Who plans what. The questions of each group change the work of the others, so the architecture is the place where they meet. Adapted from Lewis, Bellomo, et al. (#link(<ref-Lewis2021Mismatch>)[2021]), Andersen & Maalej (#link(<ref-Andersen2024>)[2024]) and Kästner (#link(<ref-Kaestner2025>)[2025]).
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-planning-view>


]
#opening(2, "A number two made of tracks, and an analyst with a magnifying glass.")[
= The pattern
<part-pattern>
][
What the pattern is, where it comes from, who uses it, and the path of one payment from the first rule to the desk of the analyst.

]
== The pattern in one page
<sec-pattern>
#lead[
A design pattern#note(8, "Design pattern")[A solution with a name, the situation where it works, and its consequences, including the bad ones. A blueprint tells you what to build. A pattern also tells you when you shouldn't.] is a solution that several teams found for the same problem, written down so that the next team doesn't start from zero. The name of ours is long (ML-enabled human-in-the-loop triage), and the mechanism is short. A payment meets the rules first. If they don't decide, the model gives it a score. Then the policy reads the score and chooses one of three actions: approve it, block it, or send it to an analyst. Her answer goes back to the parts that came before. #ref(<fig-pattern-card>, supplement: [Figure]) has the complete card, with its costs.

]
#wide[
#figure([
#box(image("../Quarto/figures/pattern-card-light.svg", width: 100.0%, alt: "A card with the drawing of the pattern and its fields. Other names: reject option, active moderation. Problem: there are many payments, few frauds, and analysts with time for some tens of cases a day. Solution: the rules take the explicit cases, the model gives a score to the rest, the policy turns it into an action, and the analysts review the cases where their time pays for itself. Use it when the errors are expensive, an analyst can find out more, and the payment can wait. What you win: fewer cases to open, a policy that changes without the model, and a reason in each decision. What you pay: a queue to watch, one more part to test, and time to measure the analysts. Don't use it when the cases are few, the action is free to undo, or nobody can wait. Seen at Stripe, Monzo, Worldline, Grab and a Dutch bank. Relatives: rule-based safeguards, closed-loop intelligence and learning to defer."))
], caption: figure.caption(
position: bottom, 
[
The card of the pattern. It follows the template of Heiland et al. (#link(<ref-Heiland2023>)[2023]), and we added when to use it and when not.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-pattern-card>


]
#indent;When we write "block", think of any measure that puts pressure on the payment#note(9, "Mitigation")[Any action that reduces the damage of a possible fraud: block, hold, ask for another check, or lower a limit. The ones that you can undo are the best place to start \(#link(<ref-Kaestner2025>)[Kästner, 2025], ch.~7).]. The money can wait until tomorrow, or the customer can confirm who she is with a document. Airbnb, for example, uses small charges that the owner of the card has to confirm \(#link(<ref-Airbnb2018>)[Penchikala, 2018]), and for a good guest that is much better than a cancelled trip.

== Where it comes from
<sec-origin>
The idea isn't ours. Chow studied in 1970 a classifier that can refuse to answer, so a person takes those cases \(#link(<ref-Hendrickx2024>)[Hendrickx et al., 2024, Section 1]). In 2002 it was already in the literature about fraud. Bolton and Hand recommend "a graded system of investigation", where the highest scores get an immediate and expensive one and the next ones get a cheaper look \(#link(<ref-Bolton2002>)[2002, p. 246]). In the same publication, Provost separates the cases that a system can close alone from the ones where the computer and the person work together \(#link(<ref-Bolton2002>)[Bolton & Hand, 2002, p. 250]). Our gray zone is there, 24 years before our talk (#ref(<fig-origins>, supplement: [Figure])).

#wide[
#figure([
#box(image("../Quarto/figures/origins-light.svg", width: 100.0%, alt: "A line of time. 1970, Chow: a classifier can refuse to answer. 2000, Tortorella: two thresholds that come from the costs of the errors. 2001, Elkan: the formula of the only threshold, when nobody reviews. 2002, Bolton and Hand, and Provost: in fraud, a graded investigation where the computer and the person work together. 2020, Washizaki et al.: two patterns with a name, separate the business logic and close the loop. 2023, Heiland et al.: in their catalog, fixed rules that check what the model says. 2024, Andersen and Maalej: people decide only what the model can't. 2026, Nerdearla Chile: the parts together, for payments."))
], caption: figure.caption(
position: bottom, 
[
Fifty-six years of the same idea. We know the works of Chow and Tortorella from the survey of Hendrickx et al. (#link(<ref-Hendrickx2024>)[2024]), and the rest are in the references.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-origins>


]
If you know the patterns for systems with ML, you'll recognize the relatives of this one in #ref(<tbl-relatives>, supplement: [Table]). The first version of our card had one with the name "deterministic post-model gating", and the text never explained it. It's the second row of the table: some fixed rules check the output of the model before anybody uses it.

#narrow[
#figure([
#table(
  columns: (45%, 55%),
  align: (left,left,),
  table.header([Pattern], [What we take from it],),
  table.hline(),
  [Distinguish business logic from ML models \(#link(<ref-Washizaki2020>)[Washizaki et al., 2019, p. 3]\; #link(<ref-Heiland2023>)[Heiland et al., 2023], Table I)], [The score and the policy are separate parts, so you can change one without touching the other.],
  [Encapsulate ML models within rule-based safeguards \(#link(<ref-Heiland2023>)[Heiland et al., 2023, Section IV])], [A few fixed rules have the last word over the model, like a limit of blocks per hour.],
  [Active moderation \(#link(<ref-Andersen2024>)[Andersen & Maalej, 2024, p. 156])], [People decide only the cases where the model can't give a reliable answer.],
  [Closed-loop intelligence \(#link(<ref-Washizaki2020>)[Washizaki et al., 2019, p. 3])], [The answers of the people return to the system in a form that it can use.],
  [Neutral class \(#link(<ref-Lakshmanan2020>)[Lakshmanan et al., 2020, pp. 117--121])], ["Inconclusive" is a valid answer in the record of a review.],
  [Learning to defer \(#link(<ref-Alves2025>)[Alves et al., 2025])], [A later step, where a second model chooses the analyst for each case.],
)
], caption: figure.caption(
position: top, 
[
The relatives of the pattern.
]), 
kind: "quarto-float-tbl", 
supplement: "Table", 
)
<tbl-relatives>


]
== Who uses it
<sec-who>
#ref(<tbl-companies>, supplement: [Table]) has the public cases that we found. They come from the companies themselves or from researchers who studied them, and none of them publishes everything. Even so, the same skeleton appears again and again, with different names.

#wide[
#figure([
#table(
  columns: (20%, 80%),
  align: (left,left,),
  table.header([Company], [What they do with the gray zone],),
  table.hline(),
  [#logo("../Quarto/figures/logo-stripe-light.svg") Stripe], [The score goes from 0 to 99. By default, 75 or more is blocked, and 65 to 74 is elevated risk, which can go to a review queue \(#link(<ref-StripeRisk>)[Stripe, 2026b]). The payment normally has passed already, and the reviewer can refund it \(#link(<ref-StripeReviews>)[Stripe, 2026a]).],
  [#logo("../Quarto/figures/logo-monzo-light.svg") Monzo], [The models only detect. Another part chooses the action, and each action has a limit that stops it and calls an engineer \(#link(<ref-MonzoPlatform2025>)[Kelsey, 2025]).],
  [#logo("../Quarto/figures/logo-card-light.svg") Worldline], [Five layers, from the terminal to the investigators. Four are automatic, and people check around 100 cards a day \(#link(<ref-DalPozzolo2018>)[Dal Pozzolo et al., 2018, Sections II, VI]).],
  [#logo("../Quarto/figures/logo-grab-light.svg") Grab], [A model without labels looks for new kinds of fraud, and experts analyze what it finds \(#link(<ref-GrabAnomaly2023>)[Fathony et al., 2023]).],
  [#logo("../Quarto/figures/logo-bank-light.svg") A Dutch bank], [Rules produce the alerts of money laundering, a model filters them, and the analysts decide \(#link(<ref-Dobbe2024>)[Dobbe & Wolters, 2024, pp. 15--16]).],
  [#logo("../Quarto/figures/logo-uber-light.svg") Uber], [A variant: the system proposes new rules, and the analysts approve the rules instead of the payments \(#link(<ref-Zelvenskiy2022>)[Yu et al., 2022]).],
)
], caption: figure.caption(
position: top, 
[
Public cases of the pattern.
]), 
kind: "quarto-float-tbl", 
supplement: "Table", 
)
<tbl-companies>


]
#number("21%")[of the orders pass through the hands of a person, in a survey of online shops]Having a queue doesn't mean having a good one. In a survey of 1,278 professionals of online shops, they open 21% of their orders by hand, and in more than four of each five the answer is yes \(#link(<ref-MRC2026>)[Merchant Risk Council et al., 2026, pp. 8, 30]). That's a lot of work to say yes, and the part about costs is about how to avoid it.

== How a payment crosses the system
<sec-anatomy>
The model answers how probable it is that a payment is a fraud. The policy#note(10, "Policy")[The part that turns a score into an action. It knows the costs, the thresholds, the amount of the payment and how many cases are waiting. It's ordinary code that anybody in the company can read.] answers what we do about it. It's tempting to join both in one line of code (if the score is over 0.8, block), and then the people who train the model are also deciding which customers we lose. Monzo keeps them apart, and describes its detectors like this:

#pull-quote[
They detect fraud but share no opinion on what to do about it.

][
Sam Kelsey, engineer at Monzo \(#link(<ref-MonzoPlatform2025>)[Kelsey, 2025])
]
The separation pays off on the day that something changes. A new model needs new thresholds, because its 0.8 doesn't mean the same as the 0.8 of the old one \(#link(<ref-Sculley2015>)[Sculley et al., 2015, p. 7]). When a review becomes more expensive, you change the policy and leave the model alone (#ref(<fig-score-policy-action>, supplement: [Figure])). And when a new model fails, you go back to the old one without touching the rest \(#link(<ref-Nazir2024>)[Nazir et al., 2024, Section 4.1]).

#narrow[
#figure([
#box(image("../Quarto/figures/score-policy-action-light.svg", width: 100.0%, alt: "The model says that the payment has a probability of fraud of 40%. The policy compares it with two thresholds, 3.8% and 57%. Under the first one it approves, over the second one it blocks, and between the two it asks an analyst. The payment is between the two, so it goes to an analyst. The numbers are invented."))
], caption: figure.caption(
position: bottom, 
[
The model gives a number, the policy compares it with two thresholds, and the action follows. The thresholds are the ones of our invented company.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-score-policy-action>


]
#ref(<fig-reference-architecture>, supplement: [Figure]) has the whole path. Let's follow the payment of the hotel in Lima.

+ The payment arrives and gets an id. Everything that we learn about it, now or in three months, will carry that id.
+ The rules look at it. Her card isn't stolen, as far as we know, and she hasn't tried forty times. They let it continue.
+ The model says 40%. A second detector says how different this payment is from everything that the model knows, and it finds nothing special, because many people travel.
+ The policy compares the 40% with its thresholds. It's in the gray zone, so the payment waits and the case enters the queue.
+ An analyst calls the hotel. The customer is there, with her suitcase and her new phone. The analyst approves the payment and writes why.
+ The answer joins the rest of the record. Next month it will be one more example for the model.

#wide[
#figure([
#box(image("../Quarto/figures/reference-architecture-light.svg", width: 100.0%, alt: "A payment enters from the left (step 1) and crosses the rules (2) and the model (3), which has a detector of strange cases next to it. The policy (4) opens three ways. Two of them are automatic, approve and block. The third one is the queue, which goes to the desk of the analysts (5). Cases from a bank, the police or a customer enter the queue too, with a random sample of the automatic decisions. The analyst approves or blocks. Everything ends in the record of the decision (6), where the truth arrives weeks later. Dashed lines leave the record and go back to the rules, as new rules, to the model, as labels, and to the policy, as thresholds."))
], caption: figure.caption(
position: bottom, 
[
The complete path of a payment. The continuous lines are the decision, and the dashed ones are what the system learns from it.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-reference-architecture>


]
Some cases don't start with a payment. A bank warns us about an account, the police ask for information, or a customer says that she never bought a drone. These cases enter the same queue and leave the same record, with the name of the source in it. The analysts work on them anyway, so it's better if the system knows.

== The two doors of the queue
<sec-doors>
A case can need a person for two different reasons \(#link(<ref-Hendrickx2024>)[Hendrickx et al., 2024, Section 2.2]). The first one is ambiguity: the model knows many payments like this one, and a good part of them were frauds. The second one is novelty#note(11, "Novelty")[How far a case is from everything that the model learned. A simple way to measure it is the distance to the most similar cases of the past. It needs no labels, so it works on the first day of a new fraud. Hilal et al. (#link(<ref-Hilal2022>)[2022]) review the methods for financial fraud.]: the model has never seen anything like it. The score only tells us about the first reason. A new kind of fraud can receive a score of 1%, and the model gives that answer with total calm.

So the queue has two doors (#ref(<fig-two-doors>, supplement: [Figure])). Through the first one enter the scores of the gray zone. The second one is for the strange payments, whatever their score is. Grab built the second door with a model that learns without labels, and its experts study what comes through it \(#link(<ref-GrabAnomaly2023>)[Fathony et al., 2023]). There's no probability here to compare with a cost, so we give this door a number of places per day and take the strangest cases first.

In the tests, this door can look like a bad idea. Stripling et al.~gave a score of strangeness to several models that look for false claims of injured workers, and all of them got 3 to 5% worse. The investigators of the company preferred it anyway, because it found frauds that no expert had detected \(described in #link(<ref-Hilal2022>)[Hilal et al., 2022, pp. 20--21]).

#narrow[
#figure([
#box(image("../Quarto/figures/two-doors-light.svg", width: 100.0%, alt: "A cloud of dots on two axes, one for each signal. The circles are good payments, and the filled dots are frauds. The two groups touch each other. A new payment falls where they mix, so half of its neighbors were frauds: it enters through the first door, ambiguity. Another new payment is far from all the dots, so the model has never seen anything like it: it enters through the second door, novelty. The payments are invented."))
], caption: figure.caption(
position: bottom, 
[
Two reasons to ask an analyst. The dots are invented payments, placed by two of their signals.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-two-doors>


]
== Three records and one id
<sec-contract>
Three records travel between the parts, and a fourth one arrives weeks later with the truth (#ref(<fig-data-contract>, supplement: [Figure])). All of them carry the same #code("decision_id"), so one query is enough to rebuild the story of a payment. Together they are the data contract#note(12, "Data contract")[The agreement about what one part gives to the next: the fields, their types, and what each one means. We write it as a JSON Schema, a standard format that a program can check in every message.] of the pattern. This is the record that our analyst leaves after her call:

#Skylighting(([#FunctionTok("{");],
[#NormalTok("  ");#DataTypeTok("\"decision_id\"");#FunctionTok(":");#NormalTok(" ");#StringTok("\"d-000417\"");#FunctionTok(",");],
[#NormalTok("  ");#DataTypeTok("\"analyst_id\"");#FunctionTok(":");#NormalTok(" ");#StringTok("\"a-02\"");#FunctionTok(",");],
[#NormalTok("  ");#DataTypeTok("\"opened_at\"");#FunctionTok(":");#NormalTok(" ");#StringTok("\"2026-12-28T08:04:10Z\"");#FunctionTok(",");],
[#NormalTok("  ");#DataTypeTok("\"closed_at\"");#FunctionTok(":");#NormalTok(" ");#StringTok("\"2026-12-28T08:12:55Z\"");#FunctionTok(",");],
[#NormalTok("  ");#DataTypeTok("\"saw_score_first\"");#FunctionTok(":");#NormalTok(" ");#KeywordTok("false");#FunctionTok(",");],
[#NormalTok("  ");#DataTypeTok("\"outcome\"");#FunctionTok(":");#NormalTok(" ");#StringTok("\"legitimate\"");#FunctionTok(",");],
[#NormalTok("  ");#DataTypeTok("\"alert_was_right\"");#FunctionTok(":");#NormalTok(" ");#KeywordTok("true");#FunctionTok(",");],
[#NormalTok("  ");#DataTypeTok("\"reason_codes\"");#FunctionTok(":");#NormalTok(" ");#OtherTok("[");#StringTok("\"new_device\"");#OtherTok(",");#NormalTok(" ");#StringTok("\"confirmed_by_phone\"");#OtherTok("]");#FunctionTok(",");],
[#NormalTok("  ");#DataTypeTok("\"action\"");#FunctionTok(":");#NormalTok(" ");#StringTok("\"approve\"");#FunctionTok(",");],
[#NormalTok("  ");#DataTypeTok("\"note\"");#FunctionTok(":");#NormalTok(" ");#StringTok("\"On vacation. She bought the phone yesterday.\"");],
[#FunctionTok("}");],));
Some of these fields look like details until you miss them. The outcome accepts #code("inconclusive"), because experts don't always agree, and you can't add that answer to the cases of last year \(#link(<ref-Lakshmanan2020>)[Lakshmanan et al., 2020, pp. 117--121]). The field #code("alert_was_right") exists because many alarms that analysts call false are correct alarms with a good explanation \(#link(<ref-Alahmadi2022>)[Alahmadi et al., 2022]). A payment from Lima at three in the morning is strange, and the system did well in asking.

The other records have their own lessons. The score carries the version of the model that produced it, because a number alone doesn't say where it came from \(#link(<ref-Sculley2015>)[Sculley et al., 2015, p. 6]). The decision has the version of the policy and its reason. If we picked the case for a random sample, it also has the probability of being picked, and we'll need it to count errors in #link(<sec-sampling>)[the section about the sample].

Some days the messages arrive twice, or broken. A shop sends the same payment again because its connection failed, and with the same #code("decision_id") the second one doesn't open another case. When a record doesn't pass the check of the schema, keep it in a separate place with the error, and count how many arrive there \(#link(<ref-Konieczny2025>)[Konieczny, 2025], ch.~3-4). If you throw it away, ten minutes of an analyst go with it.

#wide[
#figure([
#box(image("../Quarto/figures/data-contract-light.svg", width: 100.0%, alt: "Four labels hang from the same string, the decision d-000417. The model writes the score: its version, the probability 0.40, the novelty 0.12 and the signals. The policy writes the decision: the action, the reason, its version, the two thresholds, and if the case is part of the sample. The analyst writes the review: the outcome, if the alert was right, the reason codes, the action and the time. The fourth label has a dashed edge, because the truth arrives weeks later or never: where it comes from, when, and if it was a fraud."))
], caption: figure.caption(
position: bottom, 
[
The three records of a decision, and the one that arrives later. The schemas are in the #link("https://github.com/jospablo777/fraud_ml_design_pattern/tree/main/pattern/contract")[folder #code("pattern/contract")] of the repository, with an example of each one.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-data-contract>


]
== When the score is late
<sec-late>
One day the model doesn't answer. The policy has 100 milliseconds for the whole decision, and it can't wait forever, so it needs a deadline and a plan B#note(13, "Fallback")[What the system does when a part doesn't answer. Another name for the idea is graceful degradation: the system works a bit worse for a while, and it keeps working.]. In #ref(<fig-late-score>, supplement: [Figure]) the deadline is at 80 milliseconds.

#number("600,000")[transactions declined in eight hours, because the plan B was to block everything]The first plan that comes to mind is to send those payments to the analysts. The arithmetic says no. Our company receives 14 payments a minute, so ten minutes without scores are 139 cases, and the team can review 108 in a whole day. The second plan is to block everything, and it has been tried. On February 15, 2019, a processor of payments in Canada was out for eight hours, and the rules that it had left for those cases declined the 600,000 transactions that arrived, the good ones too \(#link(<ref-Visa2022>)[Visa, 2022]).

#wide[
#figure([
#box(image("../Quarto/figures/late-score-light.svg", width: 100.0%, alt: "Two rows over a scale from 0 to 100 milliseconds. In the first one, the rules take 5 milliseconds, the model answers at 45, and the policy decides at 50 with its two thresholds. In the second one the model hasn't answered at 80 milliseconds, which is the deadline. The policy uses its plan B: up to 50 dollars it approves, and over 50 dollars the payment waits for an analyst. The record says that the score was late. The times are invented."))
], caption: figure.caption(
position: bottom, 
[
A decision in 100 milliseconds, when the score arrives on time and when it doesn't. The times are invented.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-late-score>


]
Ours looks at the amount. After the rules, only 1 payment in 1,000 is a fraud, so approving the small ones is the cheapest answer. The large ones wait, because a fraudster who notices the problem will use it. Write in the record that the score was late, and calculate it when the model returns: those payments need a second look. And try the plan before you need it. Turn off the model on a quiet morning and watch what happens.

The desk of the analysts can be down too. Then the policy goes back to only one threshold, the one that we calculate for a company without analysts in #link(<sec-thresholds>)[the next part].

#opening(3, "A number three made of tracks, and an analyst who works with numbers.")[
= The costs decide
<part-costs>
][
Where the gray zone starts and ends, how many cases fit in it, how to check the decisions that nobody looked at, and when it's better to do something simpler.

]
== Choosing the thresholds
<sec-thresholds>
#lead[
The gray zone needs two numbers, the place where it starts and the place where it ends. We could write 0.5 and 0.9, because they look reasonable. We can also calculate them, and we only need to know what each error costs (#ref(<tbl-costs>, supplement: [Table])).

]
#narrow[
#figure([
#table(
  columns: (30%, 14%, 16%, 40%),
  align: (left,center,right,left,),
  table.header([What happens], [Symbol], [In our company], [Where it comes from],),
  table.hline(),
  [We approve a fraud], [$L$], [\$200], [The amount of an average fraud],
  [We block a good customer], [$F$], [\$40], [The profit of the sale, and some of her next purchases],
  [An analyst reviews a case], [$R$], [\$5], [Ten minutes, at \$30 an hour],
)
], caption: figure.caption(
position: top, 
[
The three costs of our invented company.
]), 
kind: "quarto-float-tbl", 
supplement: "Table", 
)
<tbl-costs>


]
#indent;Let's call $p$ the probability that a payment is a fraud. If we approve it, we lose $L$ when it's a fraud, so the average cost of approving is $p L$. If we block it, we lose $F$ when the customer is good, and the average cost is $\(1 - p\)F$. A review costs $R$ every time, if the analyst never makes a mistake. For each payment we choose the cheapest of the three.

Approving is cheaper than asking while $p L < R$. Blocking is cheaper than asking when $\(1 - p\)F < R$. The review is worth it between those two points:

$ R / L < p < 1 - R / F $

#number("16.7%")[is the only threshold of our company when there is nobody to ask]In our company, that is between 2.5% and 87.5%. Without analysts there would be only one threshold, $F\/\(F + L\)$, and it's 16.7% \(#link(<ref-Elkan2001>)[Elkan, 2001], eq. 2). Look at that number again. Just over it, we would block customers who are good in five of every six cases, because a fraud costs five times more than an angry customer. The gray zone exists to avoid that. Tortorella published this method of two thresholds in 2000 \(#link(<ref-Hendrickx2024>)[Hendrickx et al., 2024, Section 5]). #ref(<fig-thresholds>, supplement: [Figure]) has the three costs, and in the web page you can move them.

#online("fig-thresholds")
#wide[
#figure([
#box(image("../Quarto/figures/thresholds-light.svg", width: 100.0%, alt: "A chart with the probability of fraud from 0 to 100% and the cost from 0 to 50 dollars. The line of approving starts at 0 and grows fast, 2 dollars for each point. The line of blocking falls from 40 dollars to 0. The line of asking an analyst goes from 7 dollars to 25. Approving is the cheapest action under 3.8%, asking an analyst between 3.8% and 57%, and blocking over 57%. The space between the lines, in the middle, is what the review saves, and it's largest at 16.7%. The numbers are invented."))
], caption: figure.caption(
position: bottom, 
[
What each action costs on average, for each probability of fraud. We choose the lowest line. In this example the analyst also makes mistakes: she approves 10% of the frauds and blocks 5% of the good customers.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-thresholds>


]
The formula assumes three things that aren't true in your company, so let's take them one by one.

The first is that the analyst is always right. Say that she approves a share $m$ of the frauds and blocks a share $f$ of the good customers. The two thresholds become

$ frac(R + f F, L\(1 - m\)+ f F) quad upright("and") quad 1 - frac(R + m L, F\(1 - f\)+ m L) $

With $m$ = 10% and $f$ = 5%, the review is worth it between 3.8% and 57%. These are the thresholds of our company from here on. The upper one moved the most, because sending a very probable fraud to somebody who approves one of every ten is a bad deal. With the analysts of the experiment that we mentioned, who only recognized 36% of the frauds \(#link(<ref-Jesus2021>)[Jesus et al., 2021], Table 1), the gray zone goes from 14.5% to 17.7%. It almost disappears. That was a hard exam, because all its cases came from the gray zone, and in a second one the same people recognized 49% \(#link(<ref-Amarasinghe2024>)[Amarasinghe et al., 2024], Table 2). Still, the lesson is to measure your own analysts before you trust the formula.

The second is that the score is a probability. In the data of Worldline, of the cards with a score over 0.95, only 23% were frauds \(#link(<ref-Carcillo2018>)[Carcillo et al., 2018, Figure 4]). Their model learned from examples where half of the cases were frauds, so it saw thieves everywhere. If yours learned like that, calibrate it first#note(14, "Calibrated")[A model is calibrated when its numbers mean what they say: of 100 payments with a score of 0.30, about 30 are frauds. You can check it with a table of old payments, sorted by score.]. If you can't, try many pairs of thresholds with the payments of the past and keep the cheapest pair \(#link(<ref-Hendrickx2024>)[Hendrickx et al., 2024, Section 5]).

The third is that all the frauds cost \$200. The policy knows the amount of each payment, so it can use it as $L$. For a payment of \$1,000 the gray zone starts at 0.8%, and for one of \$20 it starts at 35% (#ref(<fig-band-changes>, supplement: [Figure])). Under \$7 no review pays for itself in our company, so nobody will spend ten minutes on a coffee.

#narrow[
#figure([
#box(image("../Quarto/figures/band-changes-light.svg", width: 100.0%, alt: "Six bars on a scale from 0 to 100%. Our company: from 3.8% to 57%. Analysts who never fail: from 2.5% to 87.5%. The analysts of the experiment: from 14.5% to 17.7%. A payment of $1,000: from 0.8% to 24%. A payment of $20: from 35% to 82.5%. The day of the sale: from 6.8% to 47.7%. The numbers are invented, except the errors of the analysts of the experiment."))
], caption: figure.caption(
position: bottom, 
[
How the gray zone moves. Each row changes one thing in our invented company.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-band-changes>


]
#spot("../Quarto/figures/spot-customer.svg", "A customer buys something with the phone.")The cost $F$ is the hard one to estimate, because the customer who leaves doesn't send an invoice. Amarasinghe et al.~did it for a large online shop. They supposed that half of the blocked sales are lost, that 1 of every 10 customers doesn't come back, and that the future purchases of each one are worth three times the payment \(#link(<ref-Amarasinghe2024>)[2024, pp. 6, 18] of the extended version). That is 0.5 + 0.1 × 3, so a wrong block costs 80% of the payment. A fraud counts three times its amount, because the shop also pays fees and attracts more thieves. Do the same sum with somebody from finance, and write down what you assumed.

The formulas are in a file of Python without dependencies, #link("https://github.com/jospablo777/fraud_ml_design_pattern/blob/main/pattern/policy.py")[#code("policy.py")], so you can try your numbers there:

#Skylighting(([#ImportTok("from");#NormalTok(" policy ");#ImportTok("import");#NormalTok(" Costs");],
[],
[#NormalTok("costs ");#OperatorTok("=");#NormalTok(" Costs(loss");#OperatorTok("=");#DecValTok("200");#NormalTok(", friction");#OperatorTok("=");#DecValTok("40");#NormalTok(", review");#OperatorTok("=");#DecValTok("5");#NormalTok(",");],
[#NormalTok("              missed");#OperatorTok("=");#FloatTok("0.10");#NormalTok(", stopped");#OperatorTok("=");#FloatTok("0.05");#NormalTok(")");],
[#NormalTok("costs.band()                 ");#CommentTok("# (0.038, 0.569)");],
[#NormalTok("costs.cut_without_analyst()  ");#CommentTok("# 0.167");],));
== How many cases fit in a day
<sec-capacity>
Three analysts with six hours for reviews, at ten minutes per case, can close 108 cases a day. In a normal day of our company, 64 payments fall in the gray zone. The team is busy 59% of the time, and it looks like you have too many people.

The problem is that the cases don't arrive in order, one every six minutes. They arrive in groups, and the one that finds the three analysts busy has to wait. When the team is busy 59% of the time#note(15, "Load")[The work that arrives, divided by the work that the team can do. We calculate the waits with the formula of Erlang C, from the study of telephone lines. It assumes that cases arrive at random moments, so take the minutes as an approximation.], a case waits 3 minutes on average. At 90% it waits 27 minutes, and at 95%, one hour (#ref(<fig-queue>, supplement: [Figure])). The difference between those last two is five or six cases a day. The people who study call centers have known this curve for a long time: in a busy team, a small increase of work can overwhelm the queue \(#link(<ref-Gans2003>)[Gans et al., 2003, p. 98]).

#narrow[
#figure([
#box(image("../Quarto/figures/queue-light.svg", width: 100.0%, alt: "A curve that is almost flat and then goes up like a wall. With the team busy 59% of the time, as in a normal day with 64 cases, a case waits 3 minutes. At 80%, with 86 cases, it waits 11 minutes. At 90%, with 97 cases, 27 minutes. At 95%, with 103 cases, one hour. The numbers are invented, and the formula is Erlang C."))
], caption: figure.caption(
position: bottom, 
[
How long a case waits, for a team of three with reviews of ten minutes. The curve is the formula of Erlang C.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-queue>


]
#number("27 minutes")[is what a case waits when the team is busy 90% of the time]So decide how long a case can wait, and read in the curve how many you can accept. With the team busy 80% of the time the wait is 11 minutes, and the quiet hours are useful for the sample of the next section.

Then the big sale arrives, with three times more payments. Now 191 cases fall in the gray zone, and there are 108 places. The usual answer is to take the highest scores first, and it wastes the places. We would block a payment of 95% without help. The analyst would only confirm it, and sometimes she would approve it by mistake. The valuable cases are the ones where she can change the decision, and they are near the 16.7% of the previous section (#ref(<fig-full-queue>, supplement: [Figure])).

#wide[
#figure([
#box(image("../Quarto/figures/full-queue-light.svg", width: 100.0%, alt: "A curve over the probability of fraud. It starts under zero, crosses zero at 3.8%, has its highest point at 16.7%, where a review saves 23 dollars, and crosses zero again at 57%. At 95% a review loses 22 dollars. The 108 places of the day go to the cases between 6.8% and 47.7%, over the line of 5.32 dollars. The other 83 cases of the gray zone are at its two ends, and the policy closes them alone. The numbers are invented."))
], caption: figure.caption(
position: bottom, 
[
What we save when an analyst reviews a case, for each probability of fraud. When there aren't enough places, take the cases from the top of the curve.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-full-queue>


]
The value of a review is what the best automatic action would cost, minus what the review costs. Sort the cases by that value, take the first 108, and let the policy close the rest alone. In our company that day costs \$5,712. If the analysts take the highest scores first it costs \$6,199, and in the order of arrival, \$6,248.

#number("$5.32")[is what one more place in the queue saves on the day of the sale]You don't even need to sort. The same formula gives a narrower gray zone if you raise the price of the review. On the day of the sale, a price of \$10.32 fills the 108 places exactly, with thresholds of 6.8% and 47.7%. That price is useful for something else: one more place that day would save \$5.32, after you pay for it. When you ask for another analyst, bring that number to the meeting.

There are two more ways to help. If five payments come from the same phone, one review can close the five. In a study about network attacks, to check only one case of each group would save 37% of the work of the experts \(#link(<ref-Yuan2026>)[Yuan et al., 2026, Section 5.3]). In a simulation with the alerts of a security team, grouping the similar ones and giving each group to the person with the right skills raised the number of reviews by 28% \(#link(<ref-Ghadermazi2024>)[Ghadermazi et al., 2024, p. 19:17]). And every case needs an expiry time#note(16, "Expiry time")[The moment when a case can't wait more, because the hotel wants an answer or because the money is leaving. In many companies it's part of a service-level agreement, or SLA.]. When it passes, the policy takes the cheapest automatic action, and the record says that nobody looked.

== Checking what nobody looked at
<sec-sampling>
The analysts only see the gray zone, so they only find errors there. In a normal day our policy closes 19,936 payments without them. Among the ones that it approves there are 6 frauds, and they will come back as complaints in some weeks. Among the 7 that it blocks there is 1 good customer, and she won't come back.

A random sample is the way to look at both groups. For the approvals, it would have to be very large. If you review $n$ payments at random and find no fraud, the real share can still be as high as $3\/n$ \(#link(<ref-Eypasch1995>)[Eypasch et al., 1995]). After 100 clean reviews it can be 3%. To say that it's under 0.5% you need 598 reviews, almost 100 hours of work. In our company the real share is 0.03%, so the sample would find nothing for months.

#number("42%")[of the frauds that we approve are in 135 payments, just under the threshold]There's a better place to look. The 135 payments that are just under the threshold, between 1% and 3.8%, contain 42% of the frauds that we approve. Take the sample from there, and wait for the complaints to learn about the rest.

The blocks are the opposite case. There are only seven a day, and one or two are good customers, so our team can review all of them in 72 minutes. A larger company can take 100 at random: if 80 were frauds, the real share is between 72% and 88%. Give the blocks more weight than the approvals, because no complaint will ever tell you about them (#ref(<fig-labels>, supplement: [Figure])).

#wide[
#figure([
#box(image("../Quarto/figures/labels-light.svg", width: 100.0%, alt: "Three tracks over a line of time: minutes, days, weeks and never. The payment that we approved: if it was a fraud, the customer complains weeks later, when she notices it. The payment that an analyst reviewed: her answer is ready in minutes. The payment that we blocked: nobody tells us if it was good, and its track ends in a question mark. Only the random sample takes some of the blocked ones to an analyst, and then the truth arrives in days."))
], caption: figure.caption(
position: bottom, 
[
Where the truth comes from, and how long it takes. Only the sample tells us about the payments that we blocked.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-labels>


]
You will hear a good argument against the sample. Dal Pozzolo et al.~say that investigators would ignore the cases that we send only to teach the model \(#link(<ref-DalPozzolo2018>)[2018, Section IV]). In another study with payments of the same company, using 5 of the 100 daily reviews to explore didn't improve the detection \(#link(<ref-Carcillo2018>)[Carcillo et al., 2018, Section 6]). We agree with both. Our sample has a different purpose, because it measures the decisions that nobody sees. Tell the team why it exists, keep it small, and mix it with the rest of the queue so that nobody knows which cases are the sample.

== What it improves, and what it costs
<what-the-pattern-improves-and-what-it-costs>
Let's compare the alternatives with the same day of 20,000 payments and 20 frauds (#ref(<fig-comparison>, supplement: [Figure])). If we approve everything, the frauds cost \$4,000. Our rules catch 8 frauds and block 20 good customers, and the day costs \$3,199. The model alone, with one threshold, costs \$2,397. The pattern costs \$1,842, and that includes the time of the analysts. As for doing it all by hand, 20,000 reviews need 556 analysts.

#narrow[
#figure([
#box(image("../Quarto/figures/comparison-light.svg", width: 100.0%, alt: "Five bars. Approve everything: 4,000 dollars, with 4,000 of frauds, 0 of good customers that we blocked and 0 of reviews. Only the rules: 3,199 dollars, with 2,400 of frauds, 799 of good customers that we blocked and 0 of reviews. Only the model: 2,397 dollars, with 1,944 of frauds, 453 of good customers that we blocked and 0 of reviews. The pattern: 1,842 dollars, with 1,362 of frauds, 162 of good customers that we blocked and 318 of reviews. The pattern, with weak reviews: 2,394 dollars, with 1,939 of frauds, 438 of good customers that we blocked and 18 of reviews. The numbers are invented."))
], caption: figure.caption(
position: bottom, 
[
What the same day costs with each alternative. The quality of the rules, the model and the analysts is invented, and the script is in the repository.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-comparison>


]
#number("$555")[is what the pattern saves in a day, and only \$3 when the reviews are bad]The pattern saves \$555 a day against the model alone. If you pay the whole shift of the three analysts, instead of the minutes of the reviews, the saving falls to \$333. And if our analysts were like the ones of the experiment, it would be three dollars. The model and the queue would be the same, and the pattern wouldn't be worth the trouble. All its value comes from people who are good at the cases of the gray zone, with the tools and the time to be good at them.

The bill has other lines. The policy is one more part to test and to keep in version control. Somebody has to watch the queue, because it can fail without any error in the logs. The vacations of the analysts are now a problem of capacity of the system. And there are situations where something simpler wins.

#notice("important", "When you don’t need this pattern")[
- You have twenty cases a week. Let the analysts see all of them, with two or three rules.
- A review costs more than it saves. With an analyst who is never wrong, that happens when $R$ is over $L F\/\(L + F\)$, which is \$33 in our company.
- You can undo the action for free. Automate it, and fix the errors when somebody complains.
- You don't have labels yet. Start with rules and people, and save good records. They will train your first model.
- Nobody can wait for a person, and nothing can be undone later. Spend the effort on limits and rules.

]
#opening(4, "A number four made of tracks, and two analysts.")[
= The people
<part-people>
][
What an analyst needs on her desk, what the score does to her judgment, what her answer changes, and what the law asks from the person who decides.

]
== Analysts are a runtime component
<analysts-are-a-runtime-component>
#lead[
​<analysts-are-a-runtime-component-not-a-fallback-afterthought>In many diagrams the analyst is a small figure at the end of a dotted line. In this pattern she is part of the system while it runs. Her work has inputs, outputs, a capacity and a share of errors. We needed the last two to calculate the thresholds, so a diagram without her gives the wrong numbers.

]
#indent;The help goes in both directions (#ref(<fig-bidirectional>, supplement: [Figure])). The model puts the cases in order, so she doesn't spend the morning looking for the ones that matter. She gives the model what it can't get from the data, which is the reason behind a strange payment.

#narrow[
#figure([
#box(image("../Quarto/figures/bidirectional-light.svg", width: 100.0%, alt: "A belt that turns between the model and an analyst. The upper side goes from the model to the analyst: it puts the cases in order, answers the easy ones, and finds similar payments. The lower side goes from the analyst to the model: she gives the reason behind a strange payment, the label of a case, and the news of a trick that nobody had seen."))
], caption: figure.caption(
position: bottom, 
[
What each side gives to the other.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-bidirectional>


]
It isn't obvious that she should see the score. Two experiments tried it with real payments and the same three professional analysts, and they disagree in the most important point. In the first one, half of the cases were frauds. With the score the analysts were faster (45 seconds against 60) and less accurate: they were right in 51% of the cases, against 62% with only the data \(#link(<ref-Jesus2021>)[Jesus et al., 2021], Table 1). The second one had more cases, and 15% of them were frauds, as in the real queue of that shop. There, the score saved almost 30 seconds per case, the accuracy went up 6 points, and the money lost in errors didn't change \(#link(<ref-Amarasinghe2024>)[Amarasinghe et al., 2024, pp. 4, 10] of the extended version). The explanations of the score didn't bring a significant gain in either of them, and in the second one they made the analysts slower.

With three people and two opposite answers, we can't promise you that the score helps her. To find out, hide it in a part of the cases, let her write an answer, and show it later. The field #code("saw_score_first") of the record is there for this. After some weeks you will have your own experiment, and it will also tell you how strong the automation bias#note(17, "Automation bias")[The habit of accepting what the machine says without looking for reasons against it. It happens to experts too, and training doesn't remove it \(#link(<ref-Green2022>)[Green, 2022, pp. 7--8]).] is in your team.

== The desk of the analyst
<sec-workbench>
Let's go back to the first analyst of this article, the one with the spreadsheet. She spent an hour per case because the evidence was in three places. A hospital has a similar story. Its doctors received a good tool to calculate a risk, and they used it little, because they did the calculation on the phone while they walked, and the tool only opened in a computer \(#link(<ref-Salwei2022>)[Salwei & Carayon, 2022]). The evidence has to be where the person decides.

#ref(<fig-analyst-workbench>, supplement: [Figure]) is a proposal of that screen. The list on the left goes by the value of the review (#ref(<fig-full-queue>, supplement: [Figure])), with the time that is left for each case. The evidence comes first: what she bought before, the phone, and the other payments of the same card, which Stripe also shows \(#link(<ref-StripeReviews>)[Stripe, 2026a]). The score is closed until she answers.

#wide[
#figure([
#box(image("../Quarto/figures/analyst-workbench-light.svg", width: 100.0%, alt: "A screen with three columns. On the left, the queue: five cases sorted by the value of the review, with their amount and the time that is left. In the center, the evidence of the first case, a payment of 200 dollars from a hotel in Lima at three in the morning: what the customer bought before, the phone, that we saw for the first time today, and the other payments of the same card, a taxi and a restaurant in Lima. Under them there's a closed box with the score, that opens when she writes her answer. On the right, the form: the outcome (fraud, legitimate or inconclusive), if the alert made sense, the reasons, the action (approve, block or ask a colleague), a note, and a button to suggest a rule or a repair. All the cases are invented."))
], caption: figure.caption(
position: bottom, 
[
A proposal of screen for the review. All its cases are invented.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-analyst-workbench>


]
The form has the fields of the record, mostly as buttons. If it takes longer than the decision, she'll stop filling it in, so test it with a clock. Two buttons are easy to forget. One says "inconclusive", and the other asks a colleague for help. When two analysts give different answers to the same case, you have found a rule that nobody has written yet.

Watch the alerts too. A team with too many of them starts to ignore them, and it has a name#note(18, "Alert fatigue")[What happens when most of the alerts are false and there are more of them than anybody can read. People stop looking, and the true alert passes with the rest.]. In a survey of security teams that Jalalvand et al.~cite, people turned off the alerts or passed them to somebody else \(#link(<ref-Jalalvand2024>)[2024, p. 42:2]). The size of the gray zone is the first defense, and we already know how to calculate it.

== What her answer changes
<sec-feedback>
One answer can repair several parts of the system, and each repair has its own path (#ref(<fig-feedback-architecture>, supplement: [Figure])).

#wide[
#figure([
#box(image("../Quarto/figures/feedback-architecture-light.svg", width: 100.0%, alt: "Three tracks enter the desk of the analysts: the gray zone, the strange cases, and the random sample of the automatic ones. Four tracks leave it. If she sees the same trick three times, she writes a rule today. If she changes half of the decisions of a zone, the thresholds of the policy change in an afternoon. If the age of the accounts is wrong in a country, somebody repairs the data in some days. And when she knows if a case was a fraud, the model learns from that label next month."))
], caption: figure.caption(
position: bottom, 
[
Where the answer of an analyst goes. The sample of automatic cases enters by the same queue.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-feedback-architecture>


]
The most common one is a label for the model. Kadam measured how much it helps: experts annotated 3,457 transactions of 1.25 million, and the frauds that the models found (their recall#note(19, "Recall and precision")[Recall is the share of all the frauds that we find. Precision is the share of our alerts that are frauds. When you move a threshold, one normally goes up and the other goes down.]) grew 6.81% on average in the data of a payment company, and 4.31% in a public data set of reviews \(#link(<ref-Kadam2024>)[2024, pp. 1200--1201]). In the first case, the average of its 17 models went from 0.614 to 0.655.

#number("6.81%")[more recall, on average, with the answers of the experts of a payment company]Keep those labels apart from the complaints of customers. The answers of the analysts are few and recent, and our own policy chose their cases. The complaints are many and late. Dal Pozzolo et al.~trained one model with each group and joined their scores. It found more frauds in the first alerts of the day than one model with everything mixed \(#link(<ref-DalPozzolo2018>)[2018, Section V], Table III).

The label of a person has its own errors. Many methods suppose that the expert never fails or gets tired \(#link(<ref-MosqueiraRey2023>)[Mosqueira-Rey et al., 2023, pp. 3011--3012]), and by five in the afternoon ours has opened twenty cases. From time to time, give the same case to two of them. How often they agree tells you how far to trust them.

Other answers don't go to the model. If she sees the same trick three times, she can write a rule today, and the model will learn it next month. In a study with three analysts of a bank, a tool that proposed the first draft helped them to write a rule in around 6 minutes, against 8 with their own tools \(#link(<ref-Ding2023>)[Ding et al., 2023, Section 6]). If she finds that the age of the accounts is wrong for a whole country, that's a repair in the data. And if she changes the decision in half of the cases of a zone, the policy needs other thresholds. #ref(<fig-operative-learning>, supplement: [Figure]) has the complete cycle.

#narrow[
#figure([
#box(image("../Quarto/figures/operative-learning-light.svg", width: 100.0%, alt: "A closed track with four stations. One, act: the policy approves, blocks or asks. Two, find out: the analyst, the customer or the sample tell us what it was. Three, compare: we look for the errors that repeat. Four, change the part that failed. In the center, the four parts where an error can start: the data, the rules, the model and the policy."))
], caption: figure.caption(
position: bottom, 
[
The cycle of learning. An error can come from the data, the rules, the model or the policy, and we repair the part that caused it.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-operative-learning>


]
== Language models on her desk
<sec-llms>
A language model#note(20, "Large language model (LLM)")[A model that learned to continue a text, and that can summarize, translate or answer questions with it. It writes with the same confidence when it's right and when it's wrong.] can read the chat of a customer and the notes of her last five cases in some seconds, and it's tempting to ask it for the verdict. We looked for an experiment that measures what it does to the decisions of fraud analysts, and we didn't find one. The closest evidence comes from a security team, where 45 analysts asked 3,090 questions in ten months. They used it to understand commands (31%) and to write (22%). Only 4% of the questions asked if something was malicious, so they kept the decision for themselves \(#link(<ref-Singh2026>)[Singh et al., 2026, Sections 4--5]).

Monzo gives it a similar place. It reads the answers and the documents of the customer and turns them into signals, and another model calculates the probability, because LLMs are bad at that \(#link(<ref-MonzoLLM2026>)[Turner & Dhamankar, 2026]). We'd do the same. The LLM can prepare the evidence and write the first draft of the note, and the analyst decides and signs. Save its text in the record, with its version, like any other input. And compare some of its summaries with the original every week, because a summary that forgets one line can change a decision.

== What the law asks
<sec-law>
We aren't lawyers, so read this section and then ask one.

#number("2027")[is the year when the new law of Chile starts, on October 15]Chile has a new law of data protection, the Ley 21.719, and it starts on October 15, 2027. Its article 8 bis gives people the right not to be subject to decisions based on the automated processing of their data, when those decisions have legal effects or affect them significantly. A contract can be an exception. But in every case, also in the exceptions, the company has to guarantee an explanation, the intervention of a person, a way to give one's point of view, and a review of the decision \(#link(<ref-Ley21719>)[República de Chile, 2024]). A blocked payment can be one of those decisions.

In the European Union, article 22 of the GDPR is similar, with one word of difference. It talks about decisions based "solely" on automated processing \(#link(<ref-GDPR2016>)[European Union, 2016]). That word invites a trick, a person at the end who presses a button. The European authorities already answered it. The intervention has to be "meaningful, rather than just a token gesture", and the person needs "the authority and competence to change the decision" \(#link(<ref-WP251>)[Article 29 Data Protection Working Party, 2018, p. 21]). In 2023, the Court of Justice added that the score itself can be the decision, if the company that receives it "draws strongly" on it \(#link(<ref-Schufa2023>)[Court of Justice of the European Union, 2023]). The regulation of 2024 about high-risk systems leaves fraud detection out of its point about credit scores \(#link(<ref-AIAct2024>)[European Union, 2024], annex III).

For our pattern, this means some concrete things. The reasons of a decision go in the record, in words that a customer can understand. The queue has a door for the people who complain, and an analyst who didn't take the first decision opens those cases. She can undo a block without asking for permission.

A person in the loop proves nothing by herself. Green studied 41 policies that ask for human oversight of algorithms, and found that people often can't do what the policy expects, and that it gives a false sense of security \(#link(<ref-Green2022>)[2022, pp. 7--9]). So count how often she changes the answer, and how often she was right.

#opening(5, "A number five made of tracks, and a detective.")[
= After the launch
<part-after>
][
Five numbers to look at every day, three speeds to change things, the common ways to break the pattern, and a plan to start next Monday.

]
== What to measure
<evaluation-must-fit-the-socio-technical-system>
#lead[
On Friday the team celebrates a model with a better AUC#note(21, "AUC")[A number that says how well a model puts the frauds over the good payments, from 0.5 (at random) to 1 (perfect). It says nothing about the thresholds or about the queue. The model of our example has 0.99.]. On Monday the queue is full, because the new model gives higher scores to everybody and nobody moved the thresholds. The model improved and the system got worse, because the rest of it was still tuned to the old one \(#link(<ref-Amershi2019SE>)[Amershi, Begel, et al., 2019, p. 299]). Fazelpour explains another version of the same problem: the analysts had learned when to trust the old model, and the new one fails in other places \(#link(<ref-Fazelpour2025>)[2025, Section 3.3]). An engineer of a Dutch bank said it in an interview: "you can have a very good model, but if the decision-making process around it is badly designed, a very good model can lead to terrible outcomes" \(#link(<ref-Dobbe2024>)[Dobbe & Wolters, 2024, p. 32]).

]
#indent;The usual numbers of a model don't see this. The accuracy is the share of its answers that are right. In our company, a program that approves everything has an accuracy of 99.9%, and it loses \$4,000 a day. Phua et al.~compared several models with the claims of car insurance. The one that saved the most money was right in 60% of the cases, and another one that was right in 92% lost \$6,000 \(described in #link(<ref-Hilal2022>)[Hilal et al., 2022, p. 19]). The AUC has a different problem, because it counts payments that nobody will ever open. The researchers who work with the data of Worldline count the frauds among the first 100 cards of the day, which are the ones that the investigators can check \(#link(<ref-Carcillo2021>)[Carcillo et al., 2021, p. 322]). So we measure the whole decision, with its cost, and we compare it with what the company had before.

If you only have space for five numbers on the wall, we'd put the ones of #ref(<tbl-metrics>, supplement: [Table]). #ref(<fig-metrics-framework>, supplement: [Figure]) has the complete list, by area.

#wide[
#figure([
#table(
  columns: (22%, 41%, 37%),
  align: (left,left,left,),
  table.header([Number], [How to get it], [When to worry],),
  table.hline(),
  [Cost of the day], [Frauds that passed, good customers that we blocked, and reviews, each one with its cost], [It gets near the cost of the model alone],
  [Approved, reviewed and blocked], [Count the decisions of each kind], [One changes, and nobody changed the policy],
  [Frauds in the queue], [The share of frauds among the reviewed cases], [It falls. In our company, 1 of every 8 is a fraud],
  [The oldest case], [How long it has waited at the end of the day], [It passes its expiry time],
  [Changed answers], [How often the analyst decides something different from what the policy would do alone], [It's near zero, or the sample says that her changes are wrong],
)
], caption: figure.caption(
position: top, 
[
Five numbers to look at every day.
]), 
kind: "quarto-float-tbl", 
supplement: "Table", 
)
<tbl-metrics>


]
#wide[
#figure([
#box(image("../Quarto/figures/metrics-framework-light.svg", width: 100.0%, alt: "Five cards. Rules: how often each one fires, and the good customers that it stops. Model: frauds among its first alerts, calibration and drift, and answers on time. Policy: the cost of the day, the share of approved, reviewed and blocked, and the decisions with the plan B. Analysts: the oldest case, the frauds in the queue, the answers that they change, and how often two of them agree. Customers: the money that they lost, the good ones that we blocked, and the complaints with an answer. Under the cards, three sliders. The upper threshold goes between stopping more frauds and blocking fewer good customers. The lower threshold, between looking at more cases and a shorter queue. How often we change the model, between improving it today and keeping what the analysts know about it."))
], caption: figure.caption(
position: bottom, 
[
What to measure in each part of the system, and the balances that the policy decides.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-metrics-framework>


]
== Three speeds of change
<mlops-and-platform-engineering-are-part-of-the-argument>
When something fails, there are three things that we can change, and each one has its own speed (#ref(<fig-mlops-lifecycle>, supplement: [Figure])). The policy is the fastest. A new threshold is a line of code and a review from a colleague, so it's ready in an afternoon. The data takes longer, because somebody has to find where the column broke. The model is the slowest one: it needs labels, and we saw that they arrive weeks later. You don't have to train it every month either. One of the tactics that Järvenpää et al.~collected to save energy is to do it only when you detect drift \(#link(<ref-Jarvenpaa2024>)[2024, Section 4.6]). On a bad day, start with the policy. It gives you time to repair the other two. The work of doing all this without fear has a name, MLOps#note(22, "MLOps")[The practices that keep a model working after the launch: to train it again, test it, release it and watch it, with programs that do each step in the same way every time. Tan Wei Hao et al. (#link(<ref-Tan2026>)[2026]) explain how to build a platform for them.].

#wide[
#figure([
#box(image("../Quarto/figures/mlops-lifecycle-light.svg", width: 100.0%, alt: "Three closed tracks, one inside of the other, around the records of the decisions. The smallest one is the policy, and a turn takes an afternoon: change a threshold, ask a colleague to review it, and release it. The middle one is the data, and it takes some days: find the column that broke, repair it, and check the ones that depend on it. The largest one is the model, and it takes weeks: wait for the labels, train it, run it next to the old one, and release it."))
], caption: figure.caption(
position: bottom, 
[
Three cycles with different speeds around the same records.
]), 
kind: "quarto-float-fig", 
supplement: "Figure", 
)
<fig-mlops-lifecycle>


]
Keep the old versions. In June, a customer asks why we blocked her in March. To answer, we need the model of March, its thresholds and the data that it read. Lewis, Ozkaya, et al. (#link(<ref-Lewis2021Challenges>)[2021, p. 637]) recommend one version for the model, its data and its evaluation, and we put the thresholds in the same package. Lin and Ryaboy recommend logs that nobody can edit \(#link(<ref-Lin2013>)[2013, p. 11]).

A change of threshold deserves one page of text. In software architecture it's called a decision record#note(23, "Architecture decision record (ADR)")[A short document for one decision: the context, what we chose, and the consequences that we accept. It lives next to the code.], and it says what we decided, why, and who agreed. A team of Chilean universities used them to review a system with ML, and one of the benefits that the participants named was to see each decision from the point of view of the others \(#link(<ref-Cruz2023>)[Cruz et al., 2023, p. 6]). You can also write the promises of the pattern as tests, which Richards and Ford call fitness functions \(#link(<ref-Richards2025>)[2025, p. 87]). "The gray zone never sends more cases than places" is one. "Every block has a reason" is another. Run them every day, and they will tell you when the system stops being the one that you designed.

Before a new model decides anything, let it run next to the old one with the same payments \(#link(<ref-Washizaki2020>)[Washizaki et al., 2019, p. 4]). Its answers go to the record and nobody acts on them. In some days you will know how many cases it would have sent to the queue, before the analysts find out in person. And tell them what will change. It's one of the 18 guidelines of Amershi, Weld et al.~for systems like this one \(#link(<ref-Amershi2019HAI>)[2019], Table 1).

== Ways to break it
<anti-patterns-worth-naming>
The pattern has many parts, so it has many ways to fail. #ref(<tbl-breaks>, supplement: [Table]) has the ones that we'd look for first in an old system.

#wide[
#figure([
#table(
  columns: (30%, 35%, 35%),
  align: (left,left,left,),
  table.header([What you see], [What happens], [How to repair it],),
  table.hline(),
  [#code("if score > 0.8: block()") inside the service of the model], [Nobody can change a cost without the team of the model], [Move the decision to a policy, with its own version],
  [The review ends in a free text], [The system can't learn from "looks weird"], [Add an outcome and reason codes, and keep the text as a complement],
  [The queue grows every Monday and nobody is surprised], [Cases expire without a decision], [Calculate the places of the day, and raise the price of the review when they run out],
  [The analysts accept 99% of what the system says], [They stopped looking, or the gray zone is in the wrong place], [Hide the score in a part of the cases and measure their answers],
  [Half of the code moves data between two tools], [Every change is expensive, and nobody knows who uses each table. Sculley et al.~call it glue code and pipeline jungles \(#link(<ref-Sculley2015>)[2015, p. 5])], [Put the data contract in the middle, and delete what nobody reads],
)
], caption: figure.caption(
position: top, 
[
Common failures of the pattern.
]), 
kind: "quarto-float-tbl", 
supplement: "Table", 
)
<tbl-breaks>


]
== Why write it down
<why-this-matters-for-a-new-but-important-field>
People in this field have a rule of three. Before you call something a pattern, you have to find it in three systems \(#link(<ref-Heiland2023>)[Heiland et al., 2023, Section VI]). The catalogs of patterns for systems with ML are still thin. In the one of Heiland et al., 51 of the 70 patterns have only one or two mentions \(#link(<ref-Heiland2023>)[2023]). So we used several pages to show who uses ours and where it comes from.

There's also a reason of geography. A review of 104 articles about financial fraud found few publications from Latin America \(#link(<ref-HernandezAros2024>)[Hernandez Aros et al., 2024, p. 1]). We work here, and our customers, banks and laws have their own details. A case of a customer in Lima, an experiment with analysts in Santiago or the first complaint under article 8 bis would teach something new.

== A plan for next week
<sec-blueprint>
You don't need to build everything to start. This plan uses data that you already have, and at the end of the week you will know if the pattern is for you.

#tasks[
On Monday, write down $L$, $F$ and $R$ in #ref(<tbl-yours>, supplement: [Table]) with somebody from finance. Finding $F$ will take the whole morning.
][
On Tuesday, watch an analyst work on ten cases, with a clock. Write how long each one takes and which screens she opens. Multiply to get the places of a day.
][
On Wednesday, calculate the gray zone. Then count how many payments of last month fall in it. If there are more cases than places, raise the price of the review until they fit.
][
On Thursday, open the record of an old review and look for the outcome, the reason and the version of the model. Add the fields that are missing.
][
On Friday, turn off the model in the test environment. Write what the system did, and what it should do.
]
#narrow[
#figure([
#table(
  columns: (58%, 21%, 21%),
  align: (left,center,center,),
  table.header([], [Our company], [Yours],),
  table.hline(),
  [Payments in a day], [20,000], [],
  [Frauds in a day], [20], [],
  [$L$, the cost of approving a fraud], [\$200], [],
  [$F$, the cost of blocking a good customer], [\$40], [],
  [$R$, the cost of a review], [\$5], [],
  [$m$, frauds that the analysts approve], [10%], [],
  [$f$, good customers that the analysts block], [5%], [],
  [Places in the queue in a day], [108], [],
  [The gray zone starts at], [3.8%], [],
  [The gray zone ends at], [57%], [],
)
], caption: figure.caption(
position: top, 
[
A page for your numbers.
]), 
kind: "quarto-float-tbl", 
supplement: "Table", 
)
<tbl-yours>


]
== Open questions
<open-questions>
We don't know which analyst should get each case. The research about learning to defer#note(24, "Learning to defer")[A method where the system learns two things, the answer and who should give it. It compares the probability of error of the model with the one of each analyst, and respects how many cases each person can take.] trains a second model for that, and with teams of nine simulated analysts it reduced the cost of the errors by 8.4% \(#link(<ref-Alves2024>)[Alves et al., 2024]). The same group says that simulated people can't replace the data of a real team \(#link(<ref-Alves2025>)[Alves et al., 2025]), and we didn't find the experiment with one.

It isn't clear how to measure an analyst in a zone where nobody knows the truth. The complaints help for the payments that she approved. For the ones that she blocked, the best that we have is a second analyst who doesn't know the answer of the first one, and when they disagree we still don't know who is right.

An attacker can also study the queue. In network security, somebody who knows how a team sorts its alerts can choose the attacks that the team is less likely to look at \(#link(<ref-Ghadermazi2024>)[Ghadermazi et al., 2024, p. 19:4]). In fraud, the same person could send hundreds of cheap payments that fall in the gray zone, and the analysts would be busy when the expensive one arrives. A limit of cases per card or phone is a start, and we found nobody who measured it.

#spot("../Quarto/figures/spot-grandmother.svg", "A grandmother looks at her phone.")And there's the question of the sample of blocks. To learn if a block was right, sometimes you have to let the payment pass. It's cheap for a coffee, and we wouldn't do it with the savings of a grandmother. Each company has to write where that line is.

== Monday again
<conclusion>
It's Monday, and twenty cases arrived during the night. Fifteen of them already have an answer, and the record says why. The other five are in the queue, the most valuable first, and the evidence is on the screen. The first one is a payment from a hotel in Lima. The analyst makes a call, and the customer answers from the lobby. She approves the payment at 8:12.

After lunch she opens the sample. One of the blocks of Friday was a good customer, a man who bought nine identical lamps because he was opening a restaurant. She calls him to say sorry, unblocks his card, and marks the reason. Next month the model will know something about restaurants.

There's a new case on her screen, and nobody has seen anything like it. The model says 1%. She smiles and opens it.#end-mark;

#heading(level: 2, numbering: none)[Contact]
<contact>
I'd be glad to hear from you, above all if you run a review queue and something here doesn't match what you see.

- LinkedIn: #link("https://www.linkedin.com/in/jose-barrantes/")[José Pablo Barrantes]
- BlueSky: #link("https://bsky.app/profile/doggofan77.bsky.social")[doggofan77.bsky.social]

#colophon[
#heading(level: 2, numbering: none)[Credits]
<credits>
The people of the figures are drawings by Takashi Mifune, the author of #link("https://www.irasutoya.com/")[Irasutoya], who keeps their copyright. The icons are from #link("https://tabler.io/icons")[Tabler] and the logos of the companies from #link("https://simpleicons.org/")[Simple Icons]. Each logo belongs to its company, and we use it to say who we are talking about. The letters are Fraunces, Literata, Work Sans and JetBrains Mono. We wrote the article with #link("https://quarto.org/")[Quarto], #link("https://typst.app/")[Typst] makes the PDF, and some files of Python draw the figures. All of it is in the #link("https://github.com/jospablo777/fraud_ml_design_pattern")[repository], with the scripts of our numbers.

]
#pagebreak()
#heading(level: 2, numbering: none)[References]
<references>
#references[
#block[
#block[
Alahmadi, B. A., Axon, L., & Martinovic, I. (2022). 99% false positives: A qualitative study of SOC analysts' perspectives on security alarms. #emph[31st USENIX Security Symposium]. #link("https://www.usenix.org/conference/usenixsecurity22/presentation/alahmadi")

] <ref-Alahmadi2022>
#block[
Alves, J. V., Leitão, D., Jesus, S., Sampaio, M. O. P., Liébana, J., Saleiro, P., Figueiredo, M. A. T., & Bizarro, P. (2024). Cost-sensitive learning to defer to multiple experts with workload constraints. #emph[Transactions on Machine Learning Research]. #link("https://openreview.net/forum?id=TAvGZm2Rqb")

] <ref-Alves2024>
#block[
Alves, J. V., Leitão, D., Jesus, S., Sampaio, M. O. P., Liébana, J., Saleiro, P., Figueiredo, M. A. T., & Bizarro, P. (2025). A benchmarking framework and dataset for learning to defer in human-AI decision-making. #emph[Scientific Data], #emph[12]\(1), Article 506. #link("https://doi.org/10.1038/s41597-025-04664-y")

] <ref-Alves2025>
#block[
Amarasinghe, K., Rodolfa, K. T., Jesus, S., Chen, V., Balayan, V., Saleiro, P., Bizarro, P., Talwalkar, A., & Ghani, R. (2024). On the importance of application-grounded experimental design for evaluating explainable ML methods. #emph[Proceedings of the AAAI Conference on Artificial Intelligence], #emph[38], 20921--20929. #link("https://doi.org/10.1609/aaai.v38i19.30082")

] <ref-Amarasinghe2024>
#block[
Amershi, S., Begel, A., Bird, C., DeLine, R., Gall, H., Kamar, E., Nagappan, N., Nushi, B., & Zimmermann, T. (2019). Software engineering for machine learning: A case study. #emph[2019 IEEE/ACM 41st International Conference on Software Engineering: Software Engineering in Practice (ICSE-SEIP)], 291--300. #link("https://doi.org/10.1109/ICSE-SEIP.2019.00042")

] <ref-Amershi2019SE>
#block[
Amershi, S., Weld, D., Vorvoreanu, M., Fourney, A., Nushi, B., Collisson, P., Suh, J., Iqbal, S., Bennett, P. N., Inkpen, K., Teevan, J., Kikin-Gil, R., & Horvitz, E. (2019). Guidelines for human-AI interaction. #emph[Proceedings of the 2019 CHI Conference on Human Factors in Computing Systems], 1--13. #link("https://doi.org/10.1145/3290605.3300233")

] <ref-Amershi2019HAI>
#block[
Andersen, J. S., & Maalej, W. (2024). Design patterns for machine learning-based systems with humans in the loop. #emph[IEEE Software], #emph[41]\(4), 151--159. #link("https://doi.org/10.1109/MS.2023.3340256")

] <ref-Andersen2024>
#block[
Article 29 Data Protection Working Party. (2018). #emph[Guidelines on automated individual decision-making and profiling for the purposes of Regulation 2016/679 (WP251rev.01)]. European Commission. #link("https://ec.europa.eu/newsroom/article29/items/612053")

] <ref-WP251>
#block[
Bolton, R. J., & Hand, D. J. (2002). Statistical fraud detection: A review. #emph[Statistical Science], #emph[17]\(3), 235--255. #link("https://doi.org/10.1214/ss/1042727940")

] <ref-Bolton2002>
#block[
Carcillo, F., Le Borgne, Y.-A., Caelen, O., & Bontempi, G. (2018). Streaming active learning strategies for real-life credit card fraud detection: Assessment and visualization. #emph[International Journal of Data Science and Analytics], #emph[5]\(4), 285--300. #link("https://doi.org/10.1007/s41060-018-0116-z")

] <ref-Carcillo2018>
#block[
Carcillo, F., Le Borgne, Y.-A., Caelen, O., Kessaci, Y., Oblé, F., & Bontempi, G. (2021). Combining unsupervised and supervised learning in credit card fraud detection. #emph[Information Sciences], #emph[557], 317--331. #link("https://doi.org/10.1016/j.ins.2019.05.042")

] <ref-Carcillo2021>
#block[
Chen, C., Murphy, N. R., Parisa, K., Sculley, D., & Underwood, T. (2022). #emph[Reliable machine learning: Applying SRE principles to ML in production]. O'Reilly Media.

] <ref-Chen2022>
#block[
Court of Justice of the European Union. (2023). #emph[Judgment of 7 December 2023, SCHUFA Holding (Scoring), C-634/21]. #link("https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:62021CJ0634")

] <ref-Schufa2023>
#block[
Cruz, P., Ulloa, G., San Martin, D., & Veloz, A. (2023). Software architecture evaluation of a machine learning enabled system: A case study. #emph[2023 42nd IEEE International Conference of the Chilean Computer Science Society (SCCC)], 1--8. #link("https://doi.org/10.1109/SCCC59417.2023.10315755")

] <ref-Cruz2023>
#block[
Dal Pozzolo, A., Boracchi, G., Caelen, O., Alippi, C., & Bontempi, G. (2018). Credit card fraud detection: A realistic modeling and a novel learning strategy. #emph[IEEE Transactions on Neural Networks and Learning Systems], #emph[29]\(8), 3784--3797. #link("https://doi.org/10.1109/TNNLS.2017.2736643")

] <ref-DalPozzolo2018>
#block[
Ding, X., Seleznev, N., Kumar, S., Bruss, C. B., & Akoglu, L. (2023). From detection to action: A human-in-the-loop toolkit for anomaly reasoning and management. #emph[4th ACM International Conference on AI in Finance], 279--287. #link("https://doi.org/10.1145/3604237.3626872")

] <ref-Ding2023>
#block[
Dobbe, R., & Wolters, A. (2024). Toward sociotechnical AI: Mapping vulnerabilities for machine learning in context. #emph[Minds and Machines], #emph[34]\(2), Article 12. #link("https://doi.org/10.1007/s11023-024-09668-y")

] <ref-Dobbe2024>
#block[
Drapeau, R. (2023). #emph[How we built it: Stripe Radar]. Stripe. #link("https://stripe.dev/blog/how-we-built-it-stripe-radar")

] <ref-StripeRadar2023>
#block[
Elkan, C. (2001). The foundations of cost-sensitive learning. #emph[Proceedings of the Seventeenth International Joint Conference on Artificial Intelligence (IJCAI 2001)], 973--978.

] <ref-Elkan2001>
#block[
European Union. (2016). #emph[Regulation (EU) 2016/679 of the European Parliament and of the Council (General Data Protection Regulation)]. EUR-Lex. #link("https://eur-lex.europa.eu/eli/reg/2016/679/oj")

] <ref-GDPR2016>
#block[
European Union. (2024). #emph[Regulation (EU) 2024/1689 of the European Parliament and of the Council (Artificial Intelligence Act)]. EUR-Lex. #link("https://eur-lex.europa.eu/eli/reg/2024/1689/oj")

] <ref-AIAct2024>
#block[
Eypasch, E., Lefering, R., Kum, C. K., & Troidl, H. (1995). Probability of adverse events that have not yet occurred: A statistical reminder. #emph[BMJ], #emph[311]\(7005), 619--620. #link("https://doi.org/10.1136/bmj.311.7005.619")

] <ref-Eypasch1995>
#block[
Fathony, R., Ng, J., & Chen, J. (2023). #emph[Unsupervised graph anomaly detection: Catching new fraudulent behaviours]. Grab Tech. #link("https://engineering.grab.com/graph-anomaly-model")

] <ref-GrabAnomaly2023>
#block[
Fazelpour, S. (2025). Disciplining deliberation: A socio-technical perspective on machine learning trade-offs. #emph[The British Journal for the Philosophy of Science]. #link("https://doi.org/10.1086/734552")

] <ref-Fazelpour2025>
#block[
Gans, N., Koole, G., & Mandelbaum, A. (2003). Telephone call centers: Tutorial, review, and research prospects. #emph[Manufacturing & Service Operations Management], #emph[5]\(2), 79--141. #link("https://doi.org/10.1287/msom.5.2.79.16071")

] <ref-Gans2003>
#block[
Ghadermazi, J., Shah, A., & Jajodia, S. (2024). A machine learning and optimization framework for efficient alert management in a cybersecurity operations center. #emph[Digital Threats: Research and Practice], #emph[5]\(2), Article 19. #link("https://doi.org/10.1145/3644393")

] <ref-Ghadermazi2024>
#block[
Green, B. (2022). The flaws of policies requiring human oversight of government algorithms. #emph[Computer Law & Security Review], #emph[45], Article 105681. #link("https://doi.org/10.1016/j.clsr.2022.105681")

] <ref-Green2022>
#block[
Heiland, L., Hauser, M., & Bogner, J. (2023). Design patterns for AI-based systems: A multivocal literature review and pattern repository. #emph[2023 IEEE/ACM 2nd International Conference on AI Engineering -- Software Engineering for AI (CAIN)], 184--196. #link("https://doi.org/10.1109/CAIN58948.2023.00035")

] <ref-Heiland2023>
#block[
Hendrickx, K., Perini, L., Van der Plas, D., Meert, W., & Davis, J. (2024). Machine learning with a reject option: A survey. #emph[Machine Learning], #emph[113]\(5), 3073--3110. #link("https://doi.org/10.1007/s10994-024-06534-x")

] <ref-Hendrickx2024>
#block[
Hernandez Aros, L., Bustamante Molano, L. X., Gutierrez-Portela, F., Moreno Hernandez, J. J., & Rodríguez Barrero, M. S. (2024). Financial fraud detection through the application of machine learning techniques: A literature review. #emph[Humanities and Social Sciences Communications], #emph[11]\(1), Article 1130. #link("https://doi.org/10.1057/s41599-024-03606-0")

] <ref-HernandezAros2024>
#block[
Hilal, W., Gadsden, S. A., & Yawney, J. (2022). Financial fraud: A review of anomaly detection techniques and recent advances. #emph[Expert Systems with Applications], #emph[193], Article 116429. #link("https://doi.org/10.1016/j.eswa.2021.116429")

] <ref-Hilal2022>
#block[
Jalalvand, F., Baruwal Chhetri, M., Nepal, S., & Paris, C. (2024). Alert prioritisation in security operations centres: A systematic survey on criteria and methods. #emph[ACM Computing Surveys], #emph[57]\(2), Article 42. #link("https://doi.org/10.1145/3695462")

] <ref-Jalalvand2024>
#block[
Järvenpää, H., Lago, P., Bogner, J., Lewis, G., Muccini, H., & Ozkaya, I. (2024). A synthesis of green architectural tactics for ML-enabled systems. #emph[Proceedings of the 46th International Conference on Software Engineering: Software Engineering in Society], 130--141. #link("https://doi.org/10.1145/3639475.3640111")

] <ref-Jarvenpaa2024>
#block[
Jesus, S., Belém, C., Balayan, V., Bento, J., Saleiro, P., Bizarro, P., & Gama, J. (2021). How can I choose an explainer? An application-grounded evaluation of post-hoc explanations. #emph[Proceedings of the 2021 ACM Conference on Fairness, Accountability, and Transparency], 805--815. #link("https://doi.org/10.1145/3442188.3445941")

] <ref-Jesus2021>
#block[
Kadam, P. (2024). Enhancing financial fraud detection with human-in-the-loop feedback and feedback propagation. #emph[2024 International Conference on Machine Learning and Applications (ICMLA)], 1198--1203. #link("https://doi.org/10.1109/ICMLA61862.2024.00185")

] <ref-Kadam2024>
#block[
Kästner, C. (2025). #emph[Machine learning in production: From models to products]. MIT Press. #link("https://mlip-cmu.github.io/book/")

] <ref-Kaestner2025>
#block[
Kelsey, S. (2025). #emph[Building a reactive fraud prevention platform]. Monzo. #link("https://monzo.com/blog/build-a-reactive-fraud-prevention-platform")

] <ref-MonzoPlatform2025>
#block[
Konieczny, B. (2025). #emph[Data engineering design patterns: Recipes for solving the most common data engineering problems]. O'Reilly Media.

] <ref-Konieczny2025>
#block[
Lakkaraju, H., Kleinberg, J., Leskovec, J., Ludwig, J., & Mullainathan, S. (2017). The selective labels problem: Evaluating algorithmic predictions in the presence of unobservables. #emph[Proceedings of the 23rd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining], 275--284. #link("https://doi.org/10.1145/3097983.3098066")

] <ref-Lakkaraju2017>
#block[
Lakshmanan, V., Robinson, S., & Munn, M. (2020). #emph[Machine learning design patterns: Solutions to common challenges in data preparation, model building, and MLOps]. O'Reilly Media.

] <ref-Lakshmanan2020>
#block[
Lewis, G. A., Bellomo, S., & Ozkaya, I. (2021). Characterizing and detecting mismatch in machine-learning-enabled systems. #emph[2021 IEEE/ACM 1st Workshop on AI Engineering -- Software Engineering for AI (WAIN)], 133--140. #link("https://doi.org/10.1109/WAIN52551.2021.00028")

] <ref-Lewis2021Mismatch>
#block[
Lewis, G. A., Ozkaya, I., & Xu, X. (2021). Software architecture challenges for ML systems. #emph[2021 IEEE International Conference on Software Maintenance and Evolution (ICSME)], 634--638. #link("https://doi.org/10.1109/ICSME52107.2021.00071")

] <ref-Lewis2021Challenges>
#block[
Lin, J., & Ryaboy, D. (2013). Scaling big data mining infrastructure: The Twitter experience. #emph[ACM SIGKDD Explorations Newsletter], #emph[14]\(2), 6--19. #link("https://doi.org/10.1145/2481244.2481247")

] <ref-Lin2013>
#block[
Lunghi, D., Simitsis, A., Caelen, O., & Bontempi, G. (2023). Adversarial learning in real-world fraud detection: Challenges and perspectives. #emph[Proceedings of the Second ACM Data Economy Workshop], 27--33. #link("https://doi.org/10.1145/3600046.3600051")

] <ref-Lunghi2023>
#block[
Merchant Risk Council, Visa Acceptance Solutions, & Verifi. (2026). #emph[2026 global eCommerce payments & fraud report]. Visa. #link("https://www.visaacceptance.com/content/dam/documents/campaign/fraud-report/2026_Global_eCommerce_PaymentsandFraudReport.pdf")

] <ref-MRC2026>
#block[
Mosqueira-Rey, E., Hernández-Pereira, E., Alonso-Ríos, D., Bobes-Bascarán, J., & Fernández-Leal, Á. (2023). Human-in-the-loop machine learning: A state of the art. #emph[Artificial Intelligence Review], #emph[56]\(4), 3005--3054. #link("https://doi.org/10.1007/s10462-022-10246-w")

] <ref-MosqueiraRey2023>
#block[
Muccini, H., & Vaidhyanathan, K. (2021). Software architecture for ML-based systems: What exists and what lies ahead. #emph[2021 IEEE/ACM 1st Workshop on AI Engineering -- Software Engineering for AI (WAIN)], 121--128. #link("https://doi.org/10.1109/WAIN52551.2021.00026")

] <ref-Muccini2021>
#block[
Nazir, R., Bucaioni, A., & Pelliccione, P. (2024). Architecting ML-enabled systems: Challenges, best practices, and design decisions. #emph[Journal of Systems and Software], #emph[207], Article 111860. #link("https://doi.org/10.1016/j.jss.2023.111860")

] <ref-Nazir2024>
#block[
Penchikala, S. (2018). #emph[Fighting financial fraud with machine learning at Airbnb]. InfoQ. #link("https://www.infoq.com/news/2018/03/financial-fraud-ml-airbnb/")

] <ref-Airbnb2018>
#block[
República de Chile. (2024). #emph[Ley 21.719: Regula la protección y el tratamiento de los datos personales y crea la agencia de protección de datos personales]. Biblioteca del Congreso Nacional. #link("https://www.bcn.cl/leychile/navegar?idNorma=1209272")

] <ref-Ley21719>
#block[
Richards, M., & Ford, N. (2025). #emph[Fundamentals of software architecture: A modern engineering approach] (2nd ed.). O'Reilly Media.

] <ref-Richards2025>
#block[
Salwei, M. E., & Carayon, P. (2022). A sociotechnical systems framework for the application of artificial intelligence in health care delivery. #emph[Journal of Cognitive Engineering and Decision Making], #emph[16]\(4), 194--206. #link("https://doi.org/10.1177/15553434221097357")

] <ref-Salwei2022>
#block[
Sculley, D., Holt, G., Golovin, D., Davydov, E., Phillips, T., Ebner, D., Chaudhary, V., Young, M., Crespo, J.-F., & Dennison, D. (2015). Hidden technical debt in machine learning systems. #emph[Advances in Neural Information Processing Systems], #emph[28]. #link("https://papers.nips.cc/paper_files/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html")

] <ref-Sculley2015>
#block[
Singh, R., Tariq, S., Jalalvand, F., Baruwal Chhetri, M., Nepal, S., Paris, C., & Lochner, M. (2026). LLMs in the SOC: An empirical study of human-AI collaboration in security operations centres. #emph[2026 IEEE Symposium on Security and Privacy], 4262--4281. #link("https://doi.org/10.1109/SP63933.2026.00111")

] <ref-Singh2026>
#block[
Stripe. (2026a). #emph[Review payments]. Stripe documentation. #link("https://docs.stripe.com/radar/transaction-reviews")

] <ref-StripeReviews>
#block[
Stripe. (2026b). #emph[Transaction risk prevention]. Stripe documentation. #link("https://docs.stripe.com/radar/transaction-risk-prevention")

] <ref-StripeRisk>
#block[
Tan Wei Hao, B., Padmanabhan, S., & Mallya, V. (2026). #emph[Machine learning platform engineering: Build an internal developer platform for ML and AI systems]. Manning.

] <ref-Tan2026>
#block[
Turner, T., & Dhamankar, R. (2026). #emph[Combining generative AI and predictive modelling to fight financial crime]. Monzo. #link("https://monzo.com/blog/combining-generative-ai-and-predictive-modelling-to-fight-financial-crime")

] <ref-MonzoLLM2026>
#block[
Visa. (2022). #emph[Smarter STIP: Stand-in processing]. Visa. #link("https://www.visa.co.cr/dam/VCOM/regional/na/us/about-visa/research/documents/smarter-stip.pdf")

] <ref-Visa2022>
#block[
Washizaki, H., Uchida, H., Khomh, F., & Guéhéneuc, Y.-G. (2019). #emph[Machine learning architecture and design patterns]. #link("https://www.washi.cs.waseda.ac.jp/wp-content/uploads/2019/12/IEEE_Software_19__ML_Patterns.pdf")

] <ref-Washizaki2020>
#block[
Yu, T., Ng, E., Zelvenskiy, S., Harisinghani, G., & Wei, R. (2022). #emph[Project RADAR: Intelligent early fraud detection system with humans in the loop]. Uber. #link("https://www.uber.com/cr/en/blog/project-radar-intelligent-early-fraud-detection/")

] <ref-Zelvenskiy2022>
#block[
Yuan, X., Yu, P., Liu, S., Sun, Z., Zhang, Y., & Xu, J. (2026). An expert-in-the-loop framework for unknown attack detection via open-set recognition. #emph[Journal of Computer Security], #emph[34]\(3), 193--210. #link("https://doi.org/10.1177/0926227X251414058")

] <ref-Yuan2026>
] <refs>
]
