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
      image("figures/code-" + id.replace("fig-", "") + ".svg", width: 17mm, alt: "Code with the address of the figure"),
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
          "figures/part-" + str(number) + ".svg", width: 126mm, alt: alt,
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
  place(image("figures/cover.svg", width: 210mm, height: 297mm, alt: "Three analysts inside of the loop of the pattern"))
  place(top + left, dx: 16mm, dy: 14mm, image("figures/nerdearla.svg", width: 20mm, alt: "Logo of Nerdearla"))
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
    { box(image("figures/nerdearla.svg", height: 6mm), baseline: 35%); h(1.8mm); text(fill: ink, weight: 600)[Nerdearla Chile 2026] },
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
    place(right + horizon, dx: -10mm, image("figures/hero.svg", height: 68mm, alt: "Three analysts inside of the loop of the pattern"))
    place(left + horizon, dx: left-space, block(width: 96mm, grid(
      columns: (26mm, 1fr), column-gutter: 7mm, align: horizon,
      box(fill: white, inset: 2mm, radius: 1.6mm, image("figures/code-page.svg", width: 22mm, alt: "Code with the address of the page")),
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
