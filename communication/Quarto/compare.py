# /// script
# requires-python = ">=3.12"
# dependencies = ["pdfminer.six==20260107", "beautifulsoup4==4.15.0"]
# ///
"""
Compares the page with the PDF, and looks for notes that cover something in the PDF.

    uv run communication/Quarto/compare.py

Both come from technical_article.qmd, but each format has its own template, and a mistake there can lose a
note or a figure without any error. Run it after quarto render. It shows every difference, and it ends with
an error if there's one.

The PDF has tags with the order of the reading, so we don't have to guess in which column a word is.
"""

import re
import sys
import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from itertools import combinations
from pathlib import Path

from bs4 import BeautifulSoup
from pdfminer.pdfdevice import PDFTextDevice
from pdfminer.pdfdocument import PDFDocument
from pdfminer.pdfinterp import PDFPageInterpreter, PDFResourceManager
from pdfminer.pdfpage import PDFPage
from pdfminer.pdfparser import PDFParser
from pdfminer.pdftypes import resolve1
from pdfminer.utils import apply_matrix_pt, apply_matrix_rect, decode_text

DOCS = Path(__file__).parents[2] / "docs"
ADDRESS = "https://jospablo777.github.io/fraud_ml_design_pattern/"
BLOCKS = {"P", "H1", "H2", "H3", "TH", "TD", "Caption", "LBody", "Div"}
# In the PDF, the figure that reacts has a small box with the address of the page and a code to scan
BOX = "In the page you can move the costs of Figure 13"
CODE = "Code with the address of the figure"


@dataclass
class Article:
    """What we compare. Each format fills one."""

    cover: list = field(default_factory=list)
    contents: list = field(default_factory=list)
    text: str = ""
    figures: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    references: list = field(default_factory=list)
    links: set = field(default_factory=set)
    pages: int = 0


def words(text):
    """The words and the signs. Without the hyphens at the end of a line, and with 𝑝 as a normal p."""
    text = re.sub("[\u00ad\u2060\u200b]", "", unicodedata.normalize("NFKC", text))
    return re.findall(r"\w+|[^\w\s]", text)


def clean(text):
    return " ".join(words(text))


# ---------------------------------------------------------------------------------------------------------
# The page
# ---------------------------------------------------------------------------------------------------------


def read_page(path):
    page = BeautifulSoup(path.read_text(encoding="utf8"), "html.parser")
    main, cover = page.find("main"), page.find(id="title-block-header")
    # The end of the page says how long the PDF is
    article = Article(pages=int(re.search(r"(\d+) pages", page.select_one(".closing").get_text())[1]))
    article.cover = [clean(text) for e in cover.select("h1, .subtitle, .author") for text in e.stripped_strings]
    # In the PDF, the list with the contents is before the abstract
    article.contents = [clean(a.get_text()) for a in page.select("#TOC a") if a["href"] != "#abstract"]
    # The titles of the cells are for the phones, the annotations repeat the formulas in LaTeX, and Quarto writes
    # the kind of each box for the people who don't see its color
    for extra in main.select(".cell-title, annotation, .screen-reader-only, script, style"):
        extra.decompose()
    for image in main.find_all("img"):
        # Each figure has a version for each screen, with the same description
        description = clean(image.get("alt", ""))
        if description and description not in article.figures[-1:]:
            article.figures.append(description)
    article.links = {a["href"] for a in main.find_all("a", href=re.compile("^http"))}
    for note in main.select(".note"):
        article.notes.append(clean(note.get_text(" ")))
        note.decompose()
    for number in main.select(".number"):
        # In the page it goes after its paragraph, and in the PDF it goes before
        paragraph = number.find_previous_sibling("p")
        paragraph.insert(0, number.get_text(" ") + " ")
        number.decompose()
    article.references = [clean(entry.get_text()) for entry in main.select("#refs .csl-entry")]
    main.find(id="refs").decompose()
    for block in main.find_all(["p", "h1", "h2", "h3", "td", "th", "li", "figcaption", "div", "span"]):
        if block.name != "span" or "label" in block.get("class", []):
            block.append(" ")
    article.text = main.get_text()
    return article


# ---------------------------------------------------------------------------------------------------------
# The PDF
# ---------------------------------------------------------------------------------------------------------


class Reader(PDFTextDevice):
    """Reads one page: the text of each marked piece, where its letters are, and where the drawings are."""

    def __init__(self, manager):
        super().__init__(manager)
        self.stack, self.text = [], defaultdict(str)
        self.letters, self.drawings = defaultdict(list), defaultdict(list)

    def begin_tag(self, tag, props=None):
        props = props if isinstance(props, dict) else {}
        piece, replaced = self.stack[-1] if self.stack else (None, False)
        piece = props.get("MCID", piece)
        if "ActualText" in props and not replaced:
            # What the reader copies, when it isn't what the letters say. The hyphens of the lines are here
            self.text[piece] += decode_text(props["ActualText"])
            replaced = True
        self.stack.append((piece, replaced))

    def end_tag(self):
        self.stack.pop()

    def paint_path(self, graphicstate, stroke, fill, evenodd, path):
        points = [apply_matrix_pt(self.ctm, part[i : i + 2]) for part in path for i in range(1, len(part), 2)]
        if points and self.stack:
            across, up = zip(*points, strict=True)
            self.drawings[self.stack[-1][0]].append((min(across), min(up), max(across), max(up)))

    def render_char(self, matrix, font, fontsize, scaling, rise, cid, ncs, graphicstate):
        piece, replaced = self.stack[-1] if self.stack else (None, False)
        letter = font.to_unichr(cid)
        if not replaced:
            self.text[piece] += letter
        width = font.char_width(cid) * fontsize * scaling
        # From the line where the letters stand to half of their height. More would touch the next line
        if letter.strip() and piece is not None:
            self.letters[piece].append(apply_matrix_rect(matrix, (0, rise, width, rise + 0.45 * fontsize)))
        return width


@dataclass
class Node:
    kind: str
    alt: str = ""
    children: list = field(default_factory=list)
    pieces: list = field(default_factory=list)  # The page and the number of each piece of text

    def walk(self):
        yield self
        for child in self.children:
            if isinstance(child, Node):
                yield from child.walk()

    def string(self):
        result = ""
        for child in self.children:
            if isinstance(child, str):
                result += child
            elif child.kind != "Lbl":  # The number of a list. The browser draws it, and the page doesn't have it
                inside = child.string()
                # The large letter at the start of a part is a block, and it belongs to the next word
                letter = re.search(r"\b[A-Z]$", result) and child.kind == "Div"
                result += inside if child.kind not in BLOCKS or letter else f" {inside}"
                result += "" if child.kind not in BLOCKS or len(inside.strip()) == 1 else " "
        return result


def build(element, pages, page=None):
    """Turns an element of the tags into a Node, with the text of its pieces."""
    element = resolve1(element)
    page = element["Pg"].objid if "Pg" in element else page
    alt = resolve1(element.get("Alt"))
    node = Node(element["S"].name, decode_text(alt) if alt else "")
    children = resolve1(element.get("K", []))
    for child in children if isinstance(children, list) else [children]:
        child = resolve1(child)
        if isinstance(child, dict) and "S" in child:
            node.children.append(build(child, pages, page))
        elif isinstance(child, dict) and "MCID" not in child:
            continue  # A link to an annotation
        else:
            place = child["Pg"].objid if isinstance(child, dict) and "Pg" in child else page
            number = child["MCID"] if isinstance(child, dict) else child
            node.children.append(pages[place].text[number])
            node.pieces.append((place, number))
    return node


def take_notes(node, notes):
    """
    Takes the notes out of the paragraph that they explain. A note is a block with its number and its title, and
    then a paragraph.
    """
    for i, child in reversed(list(enumerate(node.children))):
        if isinstance(child, Node):
            parts = [part for part in child.children if isinstance(part, Node)]
            if child.kind == "Div" and len(parts) == 2 and parts[0].string().strip().isdigit():
                notes.append(Node("Note", children=node.children[i : i + 2]))
                del node.children[i : i + 2]
            else:
                take_notes(child, notes)


def read_pdf(path):
    article = Article()
    with path.open("rb") as file:
        document, manager = PDFDocument(PDFParser(file)), PDFResourceManager()
        pages, names = {}, {}
        for number, page in enumerate(PDFPage.create_pages(document), 1):
            reader = Reader(manager)
            PDFPageInterpreter(manager, reader).process_page(page)
            pages[page.pageid], names[page.pageid] = reader, number
            for annotation in resolve1(page.annots) or []:
                action = resolve1(resolve1(annotation).get("A")) or {}
                if "URI" in action:
                    article.links.add(decode_text(resolve1(action["URI"])))
        [whole] = resolve1(resolve1(document.catalog["StructTreeRoot"])["K"])
        root = build(whole, pages)

    def is_title(node, text):
        return isinstance(node, Node) and node.kind == "H2" and clean(node.string()) == text

    first = next(i for i, node in enumerate(root.children) if is_title(node, "Abstract"))
    last = next(i for i, node in enumerate(root.children) if is_title(node, "References"))
    front, body, end = root.children[:first], root.children[first : last + 1], root.children[last + 1 :]
    article.cover = ["".join(words("".join(node.string() for node in front if node.kind != "Link")))]
    article.contents = [re.sub(r" \d+$", "", clean(node.string())) for node in front if node.kind == "Link"]

    text = Node("Document", children=body)
    figures = [node for node in text.walk() if node.kind == "Figure" and node.alt]
    article.figures = [clean(node.alt) for node in figures]
    notes = []
    take_notes(text, notes)
    notes.reverse()  # We took them from the end, because each one changes the places of the next
    article.notes = [clean(note.string()) for note in notes]
    article.text = " ".join(node.string() for node in body)
    # After the references there's a band with a drawing, and it's only in the PDF
    entries = Node("Document", children=end[: next(i for i, n in enumerate(end) if n.kind == "Figure")])
    article.references = [clean(node.string()) for node in entries.walk() if node.kind == "P"]
    return article, pages, names, figures


# ---------------------------------------------------------------------------------------------------------
# The differences
# ---------------------------------------------------------------------------------------------------------


def differences(one, other):
    matcher = SequenceMatcher(None, one, other, autojunk=False)
    for kind, a, b, c, d in matcher.get_opcodes():
        if kind != "equal":
            yield " ".join(one[max(0, a - 5) : a]), " ".join(one[a:b]), " ".join(other[c:d])


def around(boxes):
    """The rectangle that has some rectangles inside."""
    left, bottom, right, top = zip(*boxes, strict=True)
    return min(left), min(bottom), max(right), max(top)


def touch(a, b, least=0.6):
    return min(a[2], b[2]) - max(a[0], b[0]) > least and min(a[3], b[3]) - max(a[1], b[1]) > least


def in_wrong_place(pages, names, figures):
    """What is over something else, or outside of the page. The unit is the point: an A4 page has 595 by 842."""
    drawn = defaultdict(list)
    for figure in figures:
        for page, piece in figure.pieces:
            if boxes := pages[page].drawings[piece]:
                drawn[page].append((around(boxes), figure.alt[:60]))
    for page, reader in pages.items():
        for (one, alt), (other, second) in combinations(drawn[page], 2):
            if touch(one, other):
                yield names[page], f"is over {alt!r}", second
        for piece, letters in reader.letters.items():
            left, bottom, right, top = around(letters)
            if left < 14 or bottom < 14 or right > 581 or top > 828:
                yield names[page], "is outside of the page", reader.text[piece]
            for box, alt in drawn[page]:
                if any(touch(letter, box) for letter in letters):
                    yield names[page], f"is over {alt!r}", reader.text[piece]
        for one, other in combinations(reader.letters, 2):
            if any(touch(a, b) for a in reader.letters[one] for b in reader.letters[other]):
                yield names[page], f"is over {reader.text[one]!r}", reader.text[other]


def main():
    page = read_page(DOCS / "technical_article.html")
    pdf, pages, names, figures = read_pdf(DOCS / "technical_article.pdf")
    problems = 0

    pdf.text = clean(pdf.text).replace(clean(BOX), "")
    pdf.figures.remove(clean(CODE))
    pdf.links = {link for link in pdf.links if not link.startswith(ADDRESS)}

    one, other = words(page.text), words(pdf.text)
    print(f"Text: {len(one):,} words and signs in the page, {len(other):,} in the PDF")
    for before, in_page, in_pdf in differences(one, other):
        problems += 1
        print(f"  after {before!r}: the page has {in_page!r}, and the PDF has {in_pdf!r}")

    lost = [text for text in page.cover if text.replace(" ", "") not in pdf.cover[0]]
    problems += len(lost)
    print(f"Cover: {len(page.cover)} texts in the page, {len(lost)} of them aren't in the PDF {lost or ''}".rstrip())

    for name in ("contents", "figures", "notes", "references"):
        one, other = getattr(page, name), getattr(pdf, name)
        print(f"{name.capitalize()}: {len(one)} in the page, {len(other)} in the PDF")
        for _, in_page, in_pdf in differences(one, other):
            problems += 1
            print(f"  the page has {in_page!r}, and the PDF has {in_pdf!r}")

    print(f"Links: {len(page.links)} in the page, {len(pdf.links)} in the PDF")
    for link in sorted(page.links ^ pdf.links):
        problems += 1
        print(f"  only in the {'page' if link in page.links else 'PDF'}: {link}")

    found = list(in_wrong_place(pages, names, figures))
    problems += len(found)
    print(f"Pages of the PDF: {len(pages)}, with {len(found)} texts in a wrong place")
    for number, problem, text in found:
        print(f"  page {number}: {text!r} {problem}")
    if page.pages != len(pages):
        problems += 1
        print(f"  styles/closing.html says that the PDF has {page.pages} pages. Change it there and in the README")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
