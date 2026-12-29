# /// script
# requires-python = ">=3.12"
# dependencies = ["fonttools==4.69.1", "uharfbuzz==0.57.0", "resvg-py==0.6.0", "segno==1.6.6"]
# ///
"""
Draws all the figures of the article, each one for light mode and for dark mode.

    uv run communication/diagrams/draw.py

The files go to communication/Quarto/figures. To change a figure, change its function and run the
command again. With some names at the end, it draws only those.

- cover.py has the cover, the top of the page, and the numbers of the parts.
- part_problem.py, part_pattern.py, part_costs.py, part_people.py and part_after.py have the figures of
  each part of the article.
"""

import sys
from pathlib import Path

import cover  # noqa: F401. When we import a module, its figures enter the list
import part_after  # noqa: F401
import part_costs  # noqa: F401
import part_pattern  # noqa: F401
import part_people  # noqa: F401
import part_problem  # noqa: F401
import resvg_py
from canvas import FIGURES, Canvas

OUTPUT = Path(__file__).parents[1] / "Quarto" / "figures"
# The social networks don't accept SVG in their previews, and some browsers don't accept it in the tab.
# The number is the width in pixels.
PNG = {"card": 1200, "favicon": 180}


def main(names):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    chosen = [f for f in FIGURES if not names or f.name.removesuffix("-phone") in names]
    written = set()
    for f in chosen:
        for mode in f.modes or ("",):
            c = Canvas(f.width, f.height, f.title, f.description, mode == "dark", f.phone)
            f.draw(c)
            path = OUTPUT / f"{f.name}{'-' if mode else ''}{mode}.svg"
            if f.name in PNG:
                image = path.with_suffix(".png")
                image.write_bytes(resvg_py.svg_to_bytes(svg_string=c.svg(), width=PNG[f.name]))
                written.add(image)
            if f.name != "card":
                path.write_text(c.svg(), encoding="utf8")
                written.add(path)
    if not names:
        # The folder only has what we draw. A figure that lost its function would stay there forever
        for old in set(OUTPUT.iterdir()) - written:
            print("Removed", old.name)
            old.unlink()
    print(f"{len(chosen)} drawings, {len(written)} files, {sum(p.stat().st_size for p in written) / 1e6:.1f} MB")


if __name__ == "__main__":
    main(sys.argv[1:])
