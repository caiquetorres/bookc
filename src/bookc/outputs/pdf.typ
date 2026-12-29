// Layout of the PDF. The book comes as JSON from pdf.py, so that no character in its
// text can be taken for Typst markup.

#let book = json(bytes(sys.inputs.book))
#let indentation = 0.5cm

#set document(title: book.title, author: book.authors)

#set page(
  width: 16cm,
  height: 23cm,
  margin: 2cm,
  footer: context {
    let page-number = counter(page).get().first()
    // The first page has only the title of the book.
    if page-number > 1 {
      align(center, text(size: 9pt, str(page-number)))
    }
  },
)

#set text(
  font: ("EB Garamond", "Garamond", "Libertinus Serif"),
  size: 12pt,
  // Lines are measured by the font size, and not by the height of the letters.
  top-edge: 0.8em,
  bottom-edge: -0.2em,
  hyphenate: book.language != none,
)
#set text(lang: book.language) if book.language != none
#set text(region: book.region) if book.region != none

#set par(
  justify: true,
  leading: 0.3em,
  spacing: 0.3em,
  first-line-indent: (amount: indentation, all: true),
)

#show heading: it => {
  pagebreak(weak: true)
  let size = if it.level == 1 { 20pt } else { 16pt }
  v(60pt)
  align(center, text(size: size, weight: "bold", hyphenate: false, it.body))
  v(30pt)
}

#let render-span(span) = {
  let content = text(span.text)
  if span.is_strong { content = strong(content) }
  if span.is_emphasized { content = emph(content) }
  content
}

#let render-block(item) = {
  if item.type == "paragraph" {
    let indent = if item.is_indented { indentation } else { 0pt }
    par(
      first-line-indent: (amount: indent, all: true),
      item.spans.map(render-span).join(),
    )
  } else if item.type == "quote" {
    block(inset: (x: 1cm), above: 1em, below: 1em, item.blocks.map(render-block).join())
  } else if item.type == "scene_break" {
    // Sticky, so that it never ends a page.
    block(width: 100%, above: 1.3em, below: 1.3em, sticky: true, align(center)[\* \* \*])
  }
}

#align(center + horizon, {
  text(size: 28pt, hyphenate: false, book.title)
  for author in book.authors {
    v(1em)
    text(size: 14pt, author)
  }
})

#for section in book.sections {
  heading(level: section.level, section.title)
  section.blocks.map(render-block).join()
}
