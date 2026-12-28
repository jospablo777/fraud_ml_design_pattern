"""
The pieces that several figures share: a part of the pattern, a payment, a numbered step...

Each part of the pattern has a color and an icon. They always go together, so a person who doesn't see
the colors can follow the figures too.
"""

from canvas import along, width_of

ICONS = {
    "rules": "list-check",
    "model": "chart-dots-3",
    "policy": "adjustments-horizontal",
    "analysts": "user-search",
    "approve": "check",
    "block": "hand-stop",
}


def part(c, x, y, role, size=64, icon=None):
    """A part of the pattern: a disc with its color and its icon."""
    c.circle(x, y, size / 2, role)
    c.icon(icon or ICONS[role], x, y, size * 0.58, "on role", 1.8)


def payment(c, x, y, color="ink", size=16, back="page"):
    """A payment is a disc with a hole, like the ones of the logo of Nerdearla."""
    c.circle(x, y, size / 2, color)
    c.circle(x, y, size / 6, back)


def answer(c, x, y, kind, size=26):
    """A payment that already has an answer: approve, block or doubt."""
    if kind == "doubt":
        c.circle(x, y, size / 2 - 1, "node", "analysts line", 2)
        c.text(x, y + size * 0.24, "?", size * 0.68, 700, "analysts text")
        return
    c.circle(x, y, size / 2, kind)
    c.icon("check" if kind == "approve" else "x", x, y, size * 0.7, "on role", 3)


def payments(c, points, distances, color="ink", size=16, corner=60, back="page"):
    """Puts payments on a track. A distance under zero counts from the end."""
    place, length = along(points, corner)
    for distance in distances:
        x, y, _ = place(distance if distance >= 0 else length + distance)
        payment(c, x, y, color, size, back)


def chevrons(c, points, distances, color="ink", size=20, corner=60):
    """Small arrow heads on a track. They say in which direction the payments move."""
    place, length = along(points, corner)
    for distance in distances:
        x, y, turn = place(distance if distance >= 0 else length + distance)
        with c.group(x, y, turn=turn):
            c.path(f"M{-size * 0.18:g} {-size * 0.36:g}L{size * 0.18:g} 0L{-size * 0.18:g} {size * 0.36:g}", None, color, size * 0.2)


def step(c, x, y, number, size=28, color="ink", ink="page"):
    """The number of a step."""
    c.circle(x, y, size / 2, color)
    c.text(x, y + size * 0.21, str(number), size * 0.58, 700, ink)


def tag(c, x, y, text, color="node", ink="ink", size=14, weight=600, align="middle", edge=None, height=None):
    """A short text in a box with round ends. x is its center, or one of its ends."""
    width = width_of(text, size, weight) + 1.5 * size
    height = height or 1.85 * size
    left = {"start": x, "middle": x - width / 2, "end": x - width}[align]
    c.box(left, y - height / 2, width, height, color, height / 2, edge, line=1.5)
    c.text(left + width / 2, y + size * 0.35, text, size, weight, ink)
    return width


def invented(c, x, y, align="end", text="Invented numbers"):
    """We write it in every figure with numbers that don't come from a source."""
    c.text(x, y, text, 13, 500, "soft", align)
