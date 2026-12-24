// Layout of the PDF documents. tang.lua writes `tang-theme`, which holds the
// colors and drawings of the chosen palette.

#let tang-old-typst = sys.version < version(0, 13, 0)

// Used when none of the fonts for this computer has a letter
#let tang-last-font = if tang-old-typst { "Linux Libertine" } else { "Libertinus Serif" }

#let tang-drawing(data, ..size) = if tang-old-typst {
  image.decode(data, format: "svg", ..size)
} else {
  image(bytes(data), format: "svg", ..size)
}

// Equal bands of the palette's own colors
#let tang-bands(theme, vertical: false) = {
  let parts = theme.bands.map(color => rect(width: 100%, height: 100%, fill: color))
  let tracks = (1fr,) * parts.len()
  if vertical { grid(columns: tracks, rows: 100%, ..parts) } else { grid(columns: 100%, rows: tracks, ..parts) }
}

// The seal reads downwards, and four characters start in the right-hand column.
#let tang-seal(theme) = {
  let c = theme.seal
  let cells = if c.len() == 4 { (c.at(2), c.at(0), c.at(3), c.at(1)) } else { c }
  box(fill: theme.seal-bg, radius: 2pt, inset: 2pt, box(
    stroke: 0.6pt + theme.seal-text,
    radius: 1.5pt,
    inset: 3.5pt,
    grid(
      columns: if c.len() == 4 { 2 } else { 1 },
      gutter: 2.5pt,
      ..cells.map(char => text(font: theme.heading-font, size: 13pt, fill: theme.seal-text, char)),
    ),
  ))
}

// Counts numbered callouts, such as "Note 1"
#let tang-callout-number = state("tang-callout-number", none)

#let tang-callout(theme, body: [], title: [], icon: none, icon_color: black, ..others) = {
  let color = theme.callouts.at(upper(icon_color.to-hex()), default: theme.colors.note)
  block(width: 100%, breakable: false, fill: theme.colors.panel, stroke: (left: 3pt + color), inset: (x: 11pt, y: 9pt), {
    set par(justify: false)
    block(below: 0.8em, strong({
      if icon != none { text(fill: color, icon) + h(0.45em) }
      context tang-callout-number.get()
      title
    }))
    body
  })
}

#let tang-code(theme, fill: none, number: false, start: 1, lines) = {
  let rows = lines.enumerate().map(((i, line)) => {
    if number { box(width: 2.4em, text(fill: theme.colors.code-comment, raw(str(start + i)))) }
    line
    raw("\n")
  })
  block(width: 100%, breakable: lines.len() > 25, fill: theme.colors.panel, stroke: (left: 2pt + theme.colors.line), inset: 9pt, {
    set par(justify: false)
    rows.join()
  })
}

#let tang-article(
  theme: (:),
  title: none,
  subtitle: none,
  authors: (),
  date: none,
  abstract: none,
  abstract-title: none,
  cover: false,
  margin: (x: 1in, top: 1in, bottom: 1.1in),
  set-margin: true,
  paper: "us-letter",
  page-numbering: "1",
  cols: 1,
  lang: "en",
  region: "US",
  font: none,
  codefont: none,
  mathfont: none,
  fontsize: 11pt,
  linestretch: 1,
  sectionnumbering: none,
  toc: false,
  toc-title: none,
  toc-depth: 3,
  toc-indent: 1.5em,
  doc,
) = {
  let c = theme.colors
  let art = theme.art
  let body-font = if font == none { theme.body-font } else { (font,) + theme.body-font }
  let heading-font = theme.heading-font

  // Artwork behind the text: a strip at the foot of every page, and a corner
  // drawing on pages without a title.
  let strip = context {
    if art == none { return block(width: page.width, height: 5pt, tang-bands(theme, vertical: true)) }
    let height = 15pt
    let width = height * art.border-shape
    let count = calc.ceil(page.width / width)
    block(width: page.width, height: height, clip: true, stack(dir: ltr, ..range(count).map(i =>
      tang-drawing(art.border, width: width, height: height))))
  }
  let decorations = context {
    place(bottom, strip)
    if art != none and here().page() > 1 {
      place(top + right, tang-drawing(art.corner, width: art.corner-width * 1in))
    }
  }

  // The right end of the banner, for a title of this height. Needs context.
  let banner(height) = {
    let width = height * art.banner-shape
    place(top + left, dx: page.width - width, tang-drawing(art.banner, width: width, height: height))
  }

  set page(paper: paper) if paper != none
  set page(margin: margin) if set-margin
  set page(
    fill: c.bg,
    numbering: page-numbering,
    background: decorations,
    footer: context if page.numbering != none {
      align(center, text(size: 0.85em, fill: c.muted, counter(page).display(page.numbering)))
    },
  )
  set text(font: body-font, size: fontsize, fill: c.text, lang: lang, region: region)
  set par(justify: true, leading: linestretch * 0.75em)
  if not tang-old-typst { set par(spacing: 1.2em) }

  // Text
  set heading(numbering: sectionnumbering)
  show heading: it => {
    set text(font: heading-font, weight: 500, fill: c.heading)
    set par(justify: false, leading: 0.5em)
    // Quarto before 1.7 starts at level 2.
    let level = it.level - if tang-old-typst { 1 } else { 0 }
    let size = if level <= 1 { 1.6em } else if level == 2 { 1.3em } else { 1.12em }
    set text(size: size / if it.level == 1 { 1.4 } else if it.level == 2 { 1.2 } else { 1 })
    // Only newer versions can keep a block with a line together with the text below it.
    if tang-old-typst {
      it
    } else {
      let rule = if level <= 1 { (stroke: (bottom: 0.6pt + c.line), inset: (bottom: 0.4em)) }
      block(above: 1.4em, below: 0.8em, width: 100%, sticky: true, ..rule, {
        if it.numbering != none { counter(heading).display(it.numbering) + h(0.5em) }
        it.body
      })
    }
  }
  show link: it => if type(it.dest) == str { text(fill: c.link, underline(stroke: 0.5pt, offset: 2pt, it)) } else { it }
  show ref: set text(fill: c.link)
  set footnote.entry(separator: line(length: 25%, stroke: 0.6pt + c.line))
  show footnote: set text(fill: c.link)
  set list(marker: (text(fill: c.accent, [•]), text(fill: c.accent, [–])))
  set line(stroke: 0.6pt + c.line)
  show quote.where(block: true): it => block(
    inset: (left: 1em, y: 0.2em), stroke: (left: 2pt + c.accent), above: 1.4em, below: 1.4em, it.body)

  // Code
  show raw: set text(font: codefont) if codefont != none
  show raw.where(block: true): it => {
    let lines = it.text.split("\n")
    show raw.where(block: false): set text(fill: c.text)
    block(width: 100%, breakable: lines.len() > 25, fill: c.panel, stroke: (left: 2pt + c.line), inset: 9pt, {
      set align(left)
      set par(justify: false)
      // Without a language, so that Typst does not add colors of its own
      lines.map(line => raw(line)).join(linebreak())
    })
  }
  show raw.where(block: false): set text(fill: c.code-function)
  show math.equation: set text(font: mathfont) if mathfont != none

  // Tables and figures
  set table(stroke: none, inset: 6pt, fill: (x, y) => if y == 0 { c.panel })
  set table.hline(stroke: 0.6pt + c.line)
  show table.cell.where(y: 0): set text(weight: "bold", fill: c.heading)
  show table: it => block(stroke: (y: 1.2pt + c.heading), it)
  show figure.where(kind: "quarto-float-tbl"): set align(left)
  show figure.caption: set text(size: 0.9em, fill: c.muted)
  show figure: it => {
    if type(it.kind) != str or not it.kind.starts-with("quarto-callout-") { return it }
    let name = it.supplement
    let label = context [#name #it.counter.display(it.numbering). ]
    align(left, tang-callout-number.update(label) + it.body + tang-callout-number.update(none))
  }

  // Title
  let title-text = {
    set par(justify: false, leading: 0.5em)
    set align(left)
    set text(fill: c.title-text)
    let size = if cover { 2.9em } else { 2.2em }
    block(below: 1.5em, text(font: heading-font, size: size, weight: 500, title))
    if subtitle != none { block(below: 1em, text(font: heading-font, size: 1.3em, subtitle)) }
    let by = authors.map(author => author.name + if author.affiliation != [] { [, ] + author.affiliation })
    for line in by { block(below: 0.6em, line) }
    if date != none { block(above: 0.8em, date) }
    if art != none and theme.seal.len() > 0 { block(above: 1.2em, tang-seal(theme)) }
  }

  if title != none and cover {
    page(margin: (x: 1in, y: 1.2in), fill: c.title-bg, footer: none, background: context {
      if art == none {
        place(right, block(width: 9%, height: 100%, tang-bands(theme, vertical: true)))
      } else {
        let height = if art.cover-top { 6.2in } else { 5.4in }
        place(if art.cover-top { top } else { bottom } + right, block(
          width: page.width, height: height, clip: true,
          banner(height)))
      }
    }, align(if art != none and art.cover-top { bottom } else { top }, block(width: 85%, title-text)))
    counter(page).update(1)
  } else if title != none {
    // The band behind the title reaches the edges of the page and grows with the text.
    let band = layout(area => context {
      let content = block(width: if art == none { 85% } else { 62% } * area.width, title-text)
      let offset = if tang-old-typst {
        (x: margin.at("left", default: margin.at("x", default: 1in)), y: margin.at("top", default: margin.at("y", default: 1in)))
      } else {
        here().position()
      }
      let height = calc.max(offset.y + measure(content).height + 0.35in, if art == none { 0pt } else { page.width / art.banner-shape })
      place(top + left, dx: -offset.x, dy: -offset.y, block(
        width: page.width, height: height, fill: c.title-bg, clip: true,
        if art == none {
          place(right, block(width: 9%, height: 100%, tang-bands(theme, vertical: true)))
        } else {
          banner(height)
        }))
      block(height: height - offset.y, width: 100%, content)
    })
    if cols > 1 and not tang-old-typst {
      place(top, float: true, scope: "parent", clearance: 1.5em, band)
    } else {
      block(below: 1.8em, band)
    }
  }

  if abstract != none {
    block(width: 100%, inset: (x: 1.2em, y: 1em), fill: c.panel, below: 1.8em)[
      #text(font: heading-font, fill: c.heading, size: 1.1em, abstract-title) #h(0.6em) #abstract
    ]
  }
  if toc {
    block(below: 2em, outline(title: toc-title, depth: toc-depth, indent: toc-indent))
  }

  if cols > 1 and tang-old-typst { columns(cols, doc) } else { doc }
}
