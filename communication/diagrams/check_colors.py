"""
Measures the colors of colors.py: the contrast of the text, and how different the roles look.

    python3 communication/diagrams/check_colors.py

- The contrast is the one of the accessibility guidelines (WCAG 2.2). They ask for 4.5 in the text and
  for 3 in the lines and the icons.
- The distance between two colors is the one of the OKLab space, multiplied by 100. We simulate the
  three kinds of color blindness with the matrices of Machado et al. (2009),
  https://doi.org/10.1109/TVCG.2009.113, and ask for 8 or more in every pair.
- The style of the page repeats some of the colors, because Sass can't read a file of Python. We compare them.
"""

import re
import sys
from itertools import combinations
from math import dist
from pathlib import Path

from colors import COLORS, ROLES

BLINDNESS = {
    "protanopia": (
        (0.152286, 1.052583, -0.204868),
        (0.114503, 0.786281, 0.099216),
        (-0.003882, -0.048116, 1.051998),
    ),
    "deuteranopia": (
        (0.367322, 0.860646, -0.227968),
        (0.280085, 0.672501, 0.047413),
        (-0.011820, 0.042940, 0.968881),
    ),
    "tritanopia": (
        (1.255528, -0.076749, -0.178779),
        (-0.078411, 0.930809, 0.147602),
        (0.004733, 0.691367, 0.303900),
    ),
}
SURFACES = ("page", "card", "node")
SOFT = tuple(f"{role} soft" for role in ROLES)
TEXT = {
    "ink": (*SURFACES, *SOFT),
    "soft": (*SURFACES, *SOFT),
    "on dark": ("night", "night card"),
    "on dark soft": ("night", "night card"),
    "on role": ROLES,
    **{f"{role} text": (*SURFACES, f"{role} soft") for role in ROLES},
}
LINES = {f"{role} line": SURFACES for role in ROLES} | {"arrow": SURFACES}


def linear(color):
    """The amount of light of the red, the green and the blue, between 0 and 1."""
    parts = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return [part / 12.92 if part <= 0.04045 else ((part + 0.055) / 1.055) ** 2.4 for part in parts]


def contrast(one, other):
    lights = [
        0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in (linear(one), linear(other))
    ]
    return (max(lights) + 0.05) / (min(lights) + 0.05)


def oklab(light):
    r, g, b = light
    cones = (
        0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b,
        0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b,
        0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b,
    )
    long, middle, short = (cone ** (1 / 3) for cone in cones)
    return (
        0.2104542553 * long + 0.7936177850 * middle - 0.0040720468 * short,
        1.9779984951 * long - 2.4285922050 * middle + 0.4505937099 * short,
        0.0259040371 * long + 0.7827717662 * middle - 0.8086757660 * short,
    )


def seen(color, blindness=None):
    light = linear(color)
    if blindness:
        rows = BLINDNESS[blindness]
        light = [min(1, max(0, sum(a * b for a, b in zip(row, light, strict=True)))) for row in rows]
    return oklab(light)


def distance(one, other, blindness=None):
    return 100 * dist(seen(one, blindness), seen(other, blindness))


def repeated(mode):
    """The colors of the style of the page, with the name that they have in colors.py."""
    style = Path(__file__).parents[1] / "Quarto" / "styles" / f"{mode}.scss"
    for name, color in re.findall(r"^\$([\w-]+): (#\w{6});$", style.read_text(), re.M):
        yield name.replace("-", " "), color


def main():
    problems = 0
    for mode, name in enumerate(("light", "dark")):
        different = [color for color, value in repeated(name) if COLORS[color][mode] != value]
        problems += len(different)
        print(f"{name}: the style of the page has {len(different)} different colors {different or ''}".rstrip())
        for minimum, group in ((4.5, TEXT), (3, LINES)):
            measured = [
                (contrast(COLORS[front][mode], COLORS[back][mode]), front, back)
                for front, backs in group.items()
                for back in backs
            ]
            for value, front, back in sorted(measured):
                if value < minimum:
                    problems += 1
                    print(f"{name}: {front!r} over {back!r} has {value:.2f}, and it needs {minimum}")
            value, front, back = min(measured)
            print(f"{name}: the lowest contrast is {value:.2f} ({front!r} over {back!r})")
        for end in ("", " line"):
            colors = {role: COLORS[role + end][mode] for role in ROLES}
            measured = [
                (distance(colors[a], colors[b], blindness), a, b, blindness or "normal vision")
                for a, b in combinations(ROLES, 2)
                for blindness in (None, *BLINDNESS)
            ]
            value, a, b, blindness = min(measured)
            problems += value < 8
            kind = "lines" if end else "fills"
            print(f"{name}: the closest {kind} are {a} and {b}, {value:.1f} ({blindness})")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
