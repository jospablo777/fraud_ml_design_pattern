"""
The tools that draw the figures of the article.

A figure is a function that receives a Canvas and puts boxes, tracks, icons and text on it. We call each
function twice, with the light colors and with the dark ones, so both versions always say the same.

The text of the figures is stored as shapes. When a browser shows an SVG as an image, it doesn't load the
fonts that the image asks for. With shapes, the figure looks the same in the page, in the PDF and in the
README on GitHub.
"""

import html
import re
from base64 import b64encode
from collections.abc import Callable
from contextlib import contextmanager
from functools import cache
from math import atan2, cos, degrees, hypot, pi, sin, tan
from pathlib import Path
from typing import NamedTuple

import uharfbuzz
from colors import COLORS
from fontTools.pens.svgPathPen import SVGPathPen

HERE = Path(__file__).parent
# The file of each font, and the size that its letters have to work for. In a title of 24 pixels, the thin
# lines of the cover would disappear.
FONTS = {
    "sans": ("WorkSans", 14),
    "title": ("Fraunces", 40),
    "italic": ("Fraunces-Italic", 40),
    "cover": ("Fraunces", 144),
    "cover italic": ("Fraunces-Italic", 144),
    "code": ("JetBrainsMono", 14),
}
FIGURES = []


class Figure(NamedTuple):
    name: str
    width: int
    height: int
    title: str
    description: str
    draw: Callable
    phone: bool
    modes: tuple


def figure(name, width, height, title, description, phone=None, modes=("light", "dark")):
    """
    Adds a function to the list of figures that we draw. phone is the width and the height of the version
    for narrow screens. The function draws both, and it asks c.phone to know which one it's drawing.

    description is the text for the people who can't see the figure. modes is empty in the drawings that
    have their own background, because they are the same in light mode and in dark mode.
    """
    description = " ".join(description.split())

    def register(function):
        FIGURES.append(Figure(name, width, height, title, description, function, False, modes))
        if phone:
            FIGURES.append(Figure(f"{name}-phone", *phone, title, description, function, True, modes))
        return function

    return register


@cache
def face(family):
    file = HERE.parent / "Quarto" / "fonts" / f"{FONTS[family][0]}.ttf"
    return uharfbuzz.Face(uharfbuzz.Blob.from_file_path(file))


@cache
def font(family, weight):
    result = uharfbuzz.Font(face(family))
    # Work Sans and JetBrains Mono have only one size, and they ignore opsz
    result.set_variations({"wght": weight, "opsz": FONTS[family][1]})
    return result


@cache
def shape(text, family, weight):
    """
    Finds the letters of a text and where each of them goes. HarfBuzz, the library that does it in most
    browsers too, takes care of the space between pairs like "To" or "AV".
    """
    if family != "code":
        text = text.replace("'", "’")  # The keyboard writes the straight one, and the article has this one
    buffer = uharfbuzz.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    # Without this line, JetBrains Mono joins pairs of characters like -> in a single symbol
    uharfbuzz.shape(font(family, weight), buffer, {"liga": family != "code", "calt": False})
    letters, position = [], 0
    for info, place in zip(buffer.glyph_infos, buffer.glyph_positions, strict=True):
        if info.codepoint == 0:
            raise ValueError(f"{family} doesn't have one of the letters of {text!r}")
        letters.append((info.codepoint, position + place.x_offset))
        position += place.x_advance
    return letters, position


def width_of(text, size=17, weight=500, family="sans"):
    """The space that a line of text needs, to draw a box around it."""
    return shape(text, family, weight)[1] * size / face(family).upem


def wrap(text, width, size=17, weight=500, family="sans"):
    """Splits a text in lines that fit in a width."""
    lines, line = [], ""
    for word in text.split():
        longer = f"{line} {word}".strip()
        if line and width_of(longer, size, weight, family) > width:
            lines.append(line)
            line = word
        else:
            line = longer
    return [*lines, line]


@cache
def outline(letter, family, weight):
    pen = SVGPathPen(None, ntos=lambda number: str(round(number)))
    font(family, weight).draw_glyph_with_pen(letter, pen)
    return pen.getCommands()


@cache
def artwork(folder, name):
    """Returns the drawing inside an SVG file, without the <svg> tag around it."""
    text = (HERE / folder / f"{name}.svg").read_text()
    inside = re.search(r"<svg[^>]*>(.*)</svg>", text, re.S).group(1)
    inside = re.sub(r"<title>.*?</title>|<path stroke=\"none\"[^>]*/>", "", inside, flags=re.S)
    return re.sub(r"\s+", " ", inside).strip()


@cache
def embedded(name):
    """Returns an image as text, which is the way to store it inside of an SVG."""
    folder = "logos" if name == "nerdearla" else "irasutoya"
    data = (HERE / folder / f"{name}.webp").read_bytes()
    return f"data:image/webp;base64,{b64encode(data).decode()}"


class Canvas:
    def __init__(self, width, height, title, description, dark=False, phone=False):
        self.width, self.height = width, height
        self.title, self.description = title, description
        self.dark, self.phone = dark, phone
        self.shapes = []
        self.letters = {}
        self.pictures = set()
        self.words = []  # The place of each text: left, right, top and bottom
        self.rules = []
        self.depth = 0

    def color(self, name):
        if name is None:
            return "none"
        return COLORS[name][self.dark] if name in COLORS else name

    def add(self, shape):
        self.shapes.append(shape)

    @contextmanager
    def group(self, x=0, y=0, scale=1, turn=0, opacity=1, clip=None, name=None):
        """
        Draws what is inside of the "with" in another place, with another size. clip is an SVG path, and
        what falls outside of it isn't visible.
        """
        extra = f' opacity="{opacity:g}"' if opacity != 1 else ""
        extra += f' id="{name}"' if name else ""
        spin = f" rotate({turn:g})" if turn else ""
        if clip:
            shape = f"clip{len(self.shapes)}"
            self.add(f'<clipPath id="{shape}"><path d="{clip}"/></clipPath>')
            extra += f' clip-path="url(#{shape})"'
        self.add(f'<g transform="translate({x:g} {y:g}) scale({scale:g}){spin}"{extra}>')
        self.depth += 1
        yield
        self.depth -= 1
        self.add("</g>")

    def _paint(self, fill, stroke, line, dash=None):
        paint = f'fill="{self.color(fill)}"'
        if stroke:
            paint += (
                f' stroke="{self.color(stroke)}" stroke-width="{line:g}" '
                f'stroke-linecap="round" stroke-linejoin="round"'
            )
            if dash:
                paint += f' stroke-dasharray="{dash}"'
        return paint

    def box(self, x, y, width, height, fill="card", radius=12, stroke=None, dash=None, line=2):
        self.add(
            f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" rx="{radius:g}" '
            f"{self._paint(fill, stroke, line, dash)}/>"
        )

    def circle(self, x, y, radius, fill, stroke=None, line=2, dash=None):
        self.add(
            f'<circle cx="{x:g}" cy="{y:g}" r="{radius:g}" {self._paint(fill, stroke, line, dash)}/>'
        )

    def path(self, commands, fill=None, stroke=None, line=2, dash=None):
        """Draws the commands of an SVG path."""
        self.add(f'<path d="{commands}" {self._paint(fill, stroke, line, dash)}/>')

    def line(self, x1, y1, x2, y2, stroke="grid", line=1.5, dash=None):
        self.path(f"M{x1:g} {y1:g}L{x2:g} {y2:g}", None, stroke, line, dash)

    def rule(self, start, end, color="grid", line=1.4):
        """
        Draws a line of the grid of a chart, horizontal or vertical. It stops before each text that is in its
        way, and we don't know where the texts are until the figure is complete. So here we only keep its
        place among the shapes.
        """
        self.rules.append((len(self.shapes), start, end, color, line))
        self.add("")

    def _draw_rules(self):
        for place, (x1, y1), (x2, y2), color, line in self.rules:
            upright = x1 == x2
            here, start, end = (x1, y1, y2) if upright else (y1, x1, x2)
            # The place of each text in the direction of the line, and then across it
            texts = [
                (top, bottom, left, right) if upright else (left, right, top, bottom)
                for left, right, top, bottom in self.words
            ]
            pieces = []
            for first, last, near, far in sorted(texts):
                if not near - 4 < here < far + 4 or last < start or first > end:
                    continue
                pieces.append((start, first - 8))
                start = max(start, last + 8)
            commands = "".join(
                f"M{here:.1f} {a:.1f}V{b:.1f}" if upright else f"M{a:.1f} {here:.1f}H{b:.1f}"
                for a, b in [*pieces, (start, end)]
                if a < b
            )
            self.shapes[place] = f'<path d="{commands}" {self._paint(None, color, line)}/>'

    # Text

    def text(self, x, y, text, size=17, weight=500, color="ink", align="middle", family="sans"):
        """Writes one line of text. y is the line where the letters stand."""
        letters, width = shape(text, family, weight)
        scale = size / face(family).upem
        x -= {"start": 0, "middle": width / 2, "end": width}[align] * scale
        if not self.depth:
            self.words.append((x, x + width * scale, y - 0.7 * size, y + 0.2 * size))
        uses = []
        for letter, position in letters:
            path = outline(letter, family, weight)
            if path:
                name = f"{family.replace(' ', '')}{weight}-{letter}"
                self.letters[name] = path
                uses.append(f'<use href="#{name}" x="{position:g}"/>')
        self.add(
            f'<g fill="{self.color(color)}" transform="translate({x:.1f} {y:.1f}) '
            f'scale({scale:.4f} {-scale:.4f})">{"".join(uses)}</g>'
        )

    def lines(self, x, y, lines, size=17, space=1.35, **options):
        """Writes several lines of text, centered around y."""
        first = y - (len(lines) - 1) * size * space / 2 + size * 0.35
        for number, line in enumerate(lines):
            self.text(x, first + number * size * space, line, size=size, **options)

    def paragraph(self, x, y, lines, size=16, space=1.4, **options):
        """Writes several lines of text from left to right. y is where the first one stands."""
        for number, line in enumerate(lines):
            self.text(x, y + number * size * space, line, size=size, align="start", **options)

    def wrapped(self, x, y, text, width, size=16, space=1.35, align="start", **options):
        """
        Writes a text in as many lines as it needs to fit in a width. y is where the first line stands,
        and it returns the place of the next one.
        """
        fit = {name: options[name] for name in ("weight", "family") if name in options}
        for line in wrap(text, width, size, **fit):
            self.text(x, y, line, size, align=align, **options)
            y += size * space
        return y

    # Images

    def icon(self, name, x, y, size=40, color="ink", line=1.7):
        """Draws an icon of Tabler with its center in x, y."""
        self.add(
            f'<g transform="translate({x - size / 2:g} {y - size / 2:g}) scale({size / 24:.4f})" '
            f'fill="none" stroke="{self.color(color)}" stroke-width="{line}" '
            f'stroke-linecap="round" stroke-linejoin="round">{artwork("icons", name)}</g>'
        )

    def logo(self, name, x, y, size=40, color="ink"):
        """Draws a logo of Simple Icons with its center in x, y."""
        self.add(
            f'<g transform="translate({x - size / 2:g} {y - size / 2:g}) scale({size / 24:.4f})" '
            f'fill="{self.color(color)}">{artwork("logos", name)}</g>'
        )

    def picture(self, name, x, y, size):
        """
        Draws an image of irasutoya/ with its center in x, y. size is its longest side. Up to 124 we use the
        copy of irasutoya/small, which weighs a third and still has two pixels for each one of the page.
        """
        if size <= 124 and (HERE / "irasutoya" / "small" / f"{name}.webp").exists():
            name = f"small/{name}"
        self.pictures.add(name)
        self.add(
            f'<use href="#{name}" transform="translate({x - size / 2:g} {y - size / 2:g}) '
            f'scale({size / 100:g})"/>'
        )

    # Arrows

    def arrow(self, *points, color="arrow", line=2.6, head=True, dash=None, corner=14):
        """Draws a line through the points, with round corners and an arrow head at the end."""
        # When an arrow is straight, two of its points can be the same. We keep one.
        points = [
            point
            for point, before in zip(points, [None, *points[:-1]], strict=True)
            if point != before
        ]
        path = f"M{points[0][0]:g} {points[0][1]:g}"
        for before, here, after in zip(points, points[1:], points[2:], strict=False):
            start = towards(here, before, corner)
            end = towards(here, after, corner)
            path += f"L{start[0]:g} {start[1]:g}Q{here[0]:g} {here[1]:g} {end[0]:g} {end[1]:g}"
        self.path(path + f"L{points[-1][0]:g} {points[-1][1]:g}", None, color, line, dash)
        if head:
            self.head(points[-2], points[-1], color, line)

    def curve(self, start, bend, end, color="arrow", line=2.6, dash=None, head=True):
        """
        Draws a curved arrow. The line leaves start in the direction of bend, and it comes to end from
        there too.
        """
        (x0, y0), (x1, y1), (x, y) = start, bend, end
        self.path(f"M{x0:g} {y0:g}Q{x1:g} {y1:g} {x:g} {y:g}", None, color, line, dash)
        if head:
            self.head(bend, end, color, line)

    def head(self, before, tip, color, line):
        # Two short lines that start at the tip and open 45 degrees to each side
        x, y = tip
        near = towards(tip, before, 1)
        dx, dy = x - near[0], y - near[1]
        size = 2.7 * line
        (x1, y1), (x2, y2) = [
            (x - size * (dx + side * dy), y - size * (dy - side * dx)) for side in (1, -1)
        ]
        self.path(f"M{x1:g} {y1:g}L{x:g} {y:g}L{x2:g} {y2:g}", None, color, line)

    # The shapes of the logo of Nerdearla: tracks with round ends, and pivots

    def track(self, *points, color, width=60, line=9, corner=60, fill=None, dash=None, close=False):
        """
        Draws a track: two parallel lines around the points, joined at the ends. width is the distance
        between the two lines, and corner is the radius of the turns.
        """
        self.path(track_path(points, width / 2, corner, close), fill, color, line, dash)

    def network(self, *routes, color, width=60, line=9, corner=60, back="page"):
        """
        Draws several tracks that join. First the thick lines and then a thinner one over all of them, so
        the edges disappear where two tracks meet. back is the color of the background.
        """
        for paint, size in ((color, width + line), (back, width - line)):
            for points in routes:
                self.path(route_path(points, corner), None, paint, size)

    def pivot(self, x, y, color, size=30, hole="night"):
        self.circle(x, y, size / 2, color)
        self.circle(x, y, size / 6, hole)

    def svg(self):
        self._draw_rules()
        # The letters and the pictures go in the file once, and each use refers to them
        shared = "".join(f'<path id="{name}" d="{d}"/>' for name, d in self.letters.items())
        for name in sorted(self.pictures):
            shared += f'<image id="{name}" width="100" height="100" href="{embedded(name)}"/>'
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
            f'width="{self.width}" height="{self.height}" role="img">'
            f"<title>{html.escape(self.title)}</title>"
            f"<desc>{html.escape(self.description)}</desc>"
            f"<defs>{shared}</defs>{''.join(self.shapes)}</svg>\n"
        )


def towards(start, end, distance):
    """The point at a distance from start, on the way to end."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = hypot(dx, dy)
    step = min(distance, length / 2) / length
    return start[0] + dx * step, start[1] + dy * step


def route(points, corner):
    """
    Splits a line with corners in straight parts and arcs. A straight part is (start, end), and an arc is
    (start, end, center, radius, turn), where turn is 1 to the right and -1 to the left.
    """
    pieces, here = [], points[0]
    for before, point, after in zip(points, points[1:], points[2:], strict=False):
        a = atan2(point[1] - before[1], point[0] - before[0])
        b = atan2(after[1] - point[1], after[0] - point[0])
        angle = (b - a + pi) % (2 * pi) - pi
        if abs(angle) < 1e-6:
            continue
        turn = 1 if angle > 0 else -1
        cut = corner * tan(abs(angle) / 2)
        start = (point[0] - cos(a) * cut, point[1] - sin(a) * cut)
        end = (point[0] + cos(b) * cut, point[1] + sin(b) * cut)
        center = (start[0] - sin(a) * corner * turn, start[1] + cos(a) * corner * turn)
        pieces += [(here, start), (start, end, center, corner, turn)]
        here = end
    return [*pieces, (here, points[-1])]


def route_path(points, corner):
    """The line in the middle of a track, as an SVG path."""
    commands = f"M{points[0][0]:.1f} {points[0][1]:.1f}"
    for piece in route(points, corner):
        x, y = piece[1]
        if len(piece) == 2:
            commands += f"L{x:.1f} {y:.1f}"
        else:
            commands += f"A{piece[3]:.1f} {piece[3]:.1f} 0 0 {int(piece[4] > 0)} {x:.1f} {y:.1f}"
    return commands


def along(points, corner=60):
    """
    Returns a function that says where we are after a distance on the route, and the length of the route.
    With it we put the payments on a track.
    """
    pieces, total = [], 0
    for piece in route(points, corner):
        if len(piece) == 2:
            length = hypot(piece[1][0] - piece[0][0], piece[1][1] - piece[0][1])
        else:
            start, end, center, radius, turn = piece
            a = atan2(start[1] - center[1], start[0] - center[0])
            b = atan2(end[1] - center[1], end[0] - center[0])
            length = radius * (((b - a) * turn) % (2 * pi))
        pieces.append((total, length, piece))
        total += length

    def place(distance):
        """x, y and the direction in degrees."""
        for start_at, length, piece in pieces:
            if distance <= start_at + length + 1e-9:
                break
        done = max(0, distance - start_at)
        if len(piece) == 2:
            (x1, y1), (x2, y2) = piece
            share = done / length if length else 0
            return x1 + (x2 - x1) * share, y1 + (y2 - y1) * share, degrees(atan2(y2 - y1, x2 - x1))
        start, _, center, radius, turn = piece
        a = atan2(start[1] - center[1], start[0] - center[0]) + turn * done / radius
        return center[0] + radius * cos(a), center[1] + radius * sin(a), degrees(a) + 90 * turn

    return place, total


def track_path(points, half, corner, close=False):
    """The outline of a track. With close, the end of the route joins its start, like in a belt."""
    if close:
        # We start in the middle of the first side, so no corner falls on the joint
        (x1, y1), (x2, y2) = points[0], points[1]
        middle = ((x1 + x2) / 2, (y1 + y2) / 2)
        points = [middle, *points[1:], points[0], middle]
    pieces = route(points, corner)

    def moved(point, direction, side):
        return point[0] - sin(direction) * half * side, point[1] + cos(direction) * half * side

    def one_side(pieces, side):
        """The commands of a parallel line. side is 1 for the right one and -1 for the left one."""
        commands = []
        for piece in pieces:
            if len(piece) == 2:
                (x1, y1), (x2, y2) = piece
                if hypot(x2 - x1, y2 - y1) < 1e-6:
                    continue
                x, y = moved(piece[1], atan2(y2 - y1, x2 - x1), side)
                commands.append(f"L{x:.1f} {y:.1f}")
            else:
                _, end, center, radius, turn = piece
                size = radius - half * turn * side
                a = atan2(end[1] - center[1], end[0] - center[0])
                x, y = center[0] + size * cos(a), center[1] + size * sin(a)
                commands.append(f"A{size:.1f} {size:.1f} 0 0 {int(turn > 0)} {x:.1f} {y:.1f}")
        return commands

    def backwards(pieces):
        return [
            (piece[1], piece[0]) if len(piece) == 2 else (piece[1], piece[0], piece[2], piece[3], -piece[4])
            for piece in reversed(pieces)
        ]

    (x1, y1), (x2, y2) = pieces[0]
    first = atan2(y2 - y1, x2 - x1)
    start = moved(pieces[0][0], first, 1)
    if close:
        other = moved(pieces[0][0], first, -1)
        right = "".join(one_side(pieces, 1))
        left = "".join(one_side(pieces, -1))
        return f"M{start[0]:.1f} {start[1]:.1f}{right}ZM{other[0]:.1f} {other[1]:.1f}{left}Z"
    (x3, y3), (x4, y4) = pieces[-1]
    last = atan2(y4 - y3, x4 - x3)
    turn = moved(pieces[-1][1], last, -1)
    cap = f"A{half:g} {half:g} 0 0 0 "
    return (
        f"M{start[0]:.1f} {start[1]:.1f}{''.join(one_side(pieces, 1))}"
        f"{cap}{turn[0]:.1f} {turn[1]:.1f}{''.join(one_side(backwards(pieces), 1))}"
        f"{cap}{start[0]:.1f} {start[1]:.1f}Z"
    )
