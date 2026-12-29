"""
The drawings that open the article: the cover of the PDF, the top of the page, the number of each part, the
image for social networks and the icon of the tab.

They use the shapes of the logo of Nerdearla, because the article comes from a talk there.
"""

import segno
from canvas import along, figure
from parts import chevrons, part, payments

NIGHT = "#121317"  # The background of the cover, the same in both modes
LOOP = 130  # The radius of the corners of the loop


def pattern(c, a, b, end, y, bottom, top, start, stop, back=NIGHT, width=84, line=11):
    """
    The pattern in one drawing: the rules, the model and the policy on a line, and the analysts inside of
    the loop. a, b and end are the places of the three pivots.
    """
    loop = ((end, y), (end, bottom), (a, bottom), (a, y))
    c.track(*loop, color="analysts", width=width, line=line, corner=LOOP)
    c.track((end, y), (end, top), color="block", width=width, line=line)
    c.track((end, y), (stop, y), color="approve", width=width, line=line)
    c.track((b, y), (end, y), color="policy", width=width, line=line)
    c.track((a, y), (b, y), color="model", width=width, line=line)
    c.track((start, y), (a, y), color="rules", width=width, line=line)
    for x, role in ((a, "rules"), (b, "model"), (end, "policy")):
        c.pivot(x, y, role, 52, back)
    size = 34
    line_a, line_b, line_c = ((start, y), (a, y)), ((a, y), (b, y)), ((b, y), (end, y))
    payments(c, line_a, [d for d in (-90, -180, -240) if -d < a - start - 20], "on dark", size, back=back)
    payments(c, line_b, (80, 130, 215, 300), "on dark", size, back=back)
    payments(c, line_c, (75, 180, 235, 310), "on dark", size, back=back)
    room = stop - end
    payments(c, ((end, y), (stop, y)), [d for d in (70, 115, 160, 205) if d < room - 10], "approve", size, back=back)
    payments(c, ((end, y), (end, top)), (75, -10), "block", size, back=back)
    # The last ones stop before the pivot of the rules
    length = along(loop, LOOP)[1]
    payments(c, loop, [d for d in (120, 190, 260, 610, 900, 1260, 1600, 1900) if d < length - 40], "analysts", size, LOOP, back)


def analysts(c, x, y):
    """The three analysts, with the first one in the center of the group."""
    c.picture("analyst", x, y, 290)
    c.picture("analyst_blonde", x - 152, y + 240, 290)
    c.picture("analyst_vest", x + 162, y + 244, 290)


# The PDF writes the title and the names over this drawing, so a reader can select them
@figure(
    "cover",
    1240,
    1754,
    "Cover: three analysts inside of the loop of the pattern",
    """Three analysts work with their laptops inside of an amber loop. Over them, the payments cross a line
    with three stations: the rules, the model and the policy. From the last one some payments leave to the
    right, approved, others go up, blocked, and the rest go down to the analysts.""",
    modes=(),
)
def cover(c):
    c.box(0, 0, 1240, 1754, NIGHT, 0)
    pattern(c, 250, 640, 1010, 440, 1090, 170, -140, 1400)
    analysts(c, 630, 640)


@figure(
    "hero",
    1180,
    1010,
    "Three analysts inside of the loop of the pattern",
    """Three analysts work with their laptops inside of an amber loop. Over them, the payments cross a line
    with three stations: the rules, the model and the policy. From the last one some payments leave to the
    right, approved, others go up, blocked, and the rest go down to the analysts.""",
    modes=(),
)
def hero(c):
    with c.group(-30, -110):
        pattern(c, 250, 640, 1010, 440, 1064, 170, 82, 1156)
        analysts(c, 630, 630)


@figure(
    "short-path",
    1000,
    290,
    "The pattern and the colors of its parts",
    """The path of a payment, as a line with stations. The rules (pink) have what we already know, the model
    (teal) says how probable a fraud is, and the policy (purple) decides what we do. From there, three lines
    leave: block (red), approve (green), and the analysts (amber), who find out what is behind the case. The
    line of the analysts returns to the beginning.""",
    phone=(400, 560),
)
def short_path(c):
    parts = (
        ("rules", "Rules", "What we know"),
        ("model", "Model", "How probable is it?"),
        ("policy", "Policy", "What do we do?"),
    )
    exits = (("block", "Block", "The clear frauds"), ("approve", "Approve", "Almost everybody"))
    analysts_part = ("analysts", "Analysts", "What is behind this case?")
    if c.phone:
        x, right = 46, 354
        loop = ((x, 300), (x, 510), (right, 510), (right, 60), (x, 60))
        c.track(*loop, color="analysts line", width=62, line=7, corner=44)
        for (role, _, _), y in zip(exits, (430, 350), strict=True):
            c.track((x, 250), (x, y), (292, y), color=f"{role} line", width=62, line=7, corner=44)
        c.track((x, 240), (x, 300), color="policy line", width=62, line=7)
        c.track((x, 150), (x, 240), color="model line", width=62, line=7)
        c.track((x, 60), (x, 150), color="rules line", width=62, line=7)
        c.pivot(x, 300, "policy", 22, "page")
        for (role, name, question), y in zip(parts, (60, 150, 240), strict=True):
            part(c, x, y, role, 46)
            c.text(90, y - 1, name, 18, 700, "ink", "start")
            c.text(90, y + 20, question, 15, 500, "soft", "start")
        for (role, name, question), y in zip((*exits, analysts_part), (430, 350, 510), strict=True):
            part(c, 264 if role != "analysts" else 300, y, role, 46)
            c.text(84, y - 2, name, 18, 700, "ink", "start")
            c.text(84, y + 18, question, 14.5, 500, "soft", "start")
        chevrons(c, ((right, 510), (right, 60)), (130, 220, 310), "analysts line", 20, 44)
        return
    y, top, bottom, first, cross, line = 145, 51, 239, 45, 742, 8
    c.track((cross, y), (cross, bottom), (first, bottom), (first, y), color="analysts line", width=72, line=line, corner=52)
    c.track((cross, y), (cross, top), (955, top), color="block line", width=72, line=line, corner=52)
    c.track((cross, y), (955, y), color="approve line", width=72, line=line)
    places = (first, 280, 540)
    c.track((places[2], y), (cross, y), color="policy line", width=72, line=line)
    c.track((places[1], y), (places[2], y), color="model line", width=72, line=line)
    c.track((places[0], y), (places[1], y), color="rules line", width=72, line=line)
    c.pivot(cross, y, "policy", 26, "page")
    for (role, name, question), x in zip(parts, places, strict=True):
        part(c, x, y, role, 54)
        c.text(x + 47, y - 2, name, 19, 700, "ink", "start")
        c.text(x + 47, y + 19, question, 14, 500, "soft", "start")
    for (role, name, question), height in zip(exits, (top, y), strict=True):
        part(c, 955, height, role, 54)
        c.text(914, height - 2, name, 19, 700, "ink", "end")
        c.text(914, height + 19, question, 14, 500, "soft", "end")
    role, name, question = analysts_part
    part(c, places[2], bottom, role, 54)
    c.text(places[2] - 42, bottom - 2, name, 19, 700, "ink", "end")
    c.text(places[2] - 42, bottom + 19, question, 14, 500, "soft", "end")
    chevrons(c, ((cross, bottom), (first, bottom)), (90, 455, 510, 565), "analysts line", 20)


# The strokes of each number, in a space of 120 by 170: color, points and radius of the corners
NUMBERS = {
    1: (("block", ((84, 20), (84, 150)), 0), ("analysts", ((84, 20), (38, 60)), 0)),
    2: (
        ("model", ((24, 62), (24, 20), (98, 20), (98, 82), (24, 150)), 34),
        ("block", ((24, 150), (98, 150)), 0),
    ),
    3: (
        ("analysts", ((24, 20), (98, 20), (98, 85), (52, 85)), 32),
        ("model", ((52, 85), (98, 85), (98, 150), (24, 150)), 32),
    ),
    4: (
        ("analysts", ((70, 20), (22, 106)), 0),
        ("model", ((22, 106), (104, 106)), 0),
        ("block", ((82, 62), (82, 150)), 0),
    ),
    5: (
        ("block", ((96, 20), (30, 20)), 0),
        ("analysts", ((30, 20), (30, 78)), 0),
        ("model", ((30, 78), (98, 78), (98, 150), (24, 150)), 34),
    ),
}
PIVOTS = {
    1: ((84, 20, "model"),),
    2: ((24, 62, "analysts"), (24, 150, "analysts")),
    3: ((24, 20, "block"), (52, 85, "block")),
    4: ((22, 106, "block"), (82, 106, "analysts")),
    5: ((30, 20, "model"), (30, 78, "block")),
}


def number(c, value, x, y, scale=1):
    """A number made of tracks, like the letters of the logo."""
    with c.group(x, y, scale):
        for _, points, corner in NUMBERS[value]:
            c.track(*points, color=NIGHT, width=78, line=0, corner=max(corner, 1), fill=NIGHT)
        for color, points, corner in NUMBERS[value]:
            c.track(*points, color=color, width=36, line=7, corner=max(corner, 1))
        for px, py, color in PIVOTS[value]:
            c.pivot(px, py, color, 19, NIGHT)


def opener(value, people, description):
    @figure(f"part-{value}", 560, 250, f"Part {value}", description, modes=())
    def draw(c):
        number(c, value, 392, 40)
        for name, x, y, size in people:
            c.picture(name, x, y, size)


opener(1, (("analyst_tired", 236, 150, 196),), "A number one made of tracks, and a tired analyst.")
opener(2, (("magnifier", 250, 132, 214),), "A number two made of tracks, and an analyst with a magnifying glass.")
opener(3, (("analyst_side", 236, 136, 206),), "A number three made of tracks, and an analyst who works with numbers.")
opener(4, (("analyst_blonde", 206, 150, 172), ("analyst_vest", 336, 156, 158)), "A number four made of tracks, and two analysts.")
opener(5, (("detective", 262, 130, 220),), "A number five made of tracks, and a detective.")


@figure(
    "card",
    1200,
    630,
    "Designing fraud-prevention systems that keep analysts in the loop",
    "The title of the article next to three analysts inside of the loop of the pattern.",
    modes=(),
)
def card(c):
    c.box(0, 0, 1200, 630, NIGHT, 0)
    c.text(60, 96, "Nerdearla Chile 2026", 24, 600, "analysts", "start")
    for line, text in enumerate(("Designing", "fraud-prevention", "systems that keep")):
        c.text(56, 196 + line * 72, text, 62, 600, "on dark", "start", "cover")
    c.text(56, 196 + 3 * 72, "analysts in the loop", 64, 500, "analysts", "start", "cover italic")
    c.text(60, 540, "José P. Barrantes", 26, 600, "on dark", "start")
    with c.group(628, 26, 0.51):
        pattern(c, 250, 640, 1010, 440, 1064, 170, 82, 1220)
        analysts(c, 630, 630)


@figure("favicon", 64, 64, "The icon of the tab", "A payment inside of a loop.", modes=())
def favicon(c):
    c.box(0, 0, 64, 64, NIGHT, 14)
    c.box(13, 13, 38, 38, None, 13, "analysts", line=6)
    c.circle(32, 32, 9.5, "model")
    c.circle(32, 32, 3.2, NIGHT)


def spot(name, person, size, title, description, up=0):
    """A small drawing for the margin, that comes out of its circle."""

    @figure(name, 240, 240, title, description)
    def draw(c):
        c.circle(120, 132, 100, "card")
        c.picture(person, 120, 124 - up, size)


spot("spot-swindler", "swindler", 212, "Somebody who hides", "A man smiles and holds a mask of another face.")
spot("spot-customer", "customer", 212, "A customer", "A customer buys something with the phone.")
spot("spot-grandmother", "grandmother", 214, "A grandmother", "A grandmother looks at her phone.")


# The three analysts, for the drawing of the page that moves (interactive/cases.js)
for number_of_person, name in enumerate(("analyst", "analyst_blonde", "analyst_vest"), 1):
    figure(f"person-{number_of_person}", 100, 100, "An analyst", "An analyst works with her laptop.", modes=())(
        lambda c, name=name: c.picture(name, 50, 50, 100)
    )


@figure("nerdearla", 361, 460, "Nerdearla", "Logo of Nerdearla", modes=())
def nerdearla(c):
    c.picture("nerdearla", 180.5, 230, 460)


PAGE = "https://jospablo777.github.io/fraud_ml_design_pattern/"


def code(name, address, description):
    """A QR code, for the people who read the PDF in paper."""
    rows = [list(row) for row in segno.make(address, error="m").matrix]

    @figure(name, len(rows), len(rows), "Address of the page", description, modes=())
    def draw(c):
        c.path("".join(f"M{x} {y}h1v1h-1z" for y, row in enumerate(rows) for x, dark in enumerate(row) if dark), NIGHT)


code("code-page", PAGE, "Code with the address of the page")
code("code-thresholds", f"{PAGE}technical_article.html#fig-thresholds", "Code with the address of the figure in the page")
