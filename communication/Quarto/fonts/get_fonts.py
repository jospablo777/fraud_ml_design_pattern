# /// script
# requires-python = ">=3.12"
# dependencies = ["fonttools==4.69.1", "brotli==1.2.1"]
# ///
"""
Downloads the fonts of the article and leaves only the letters that we use.

    uv run communication/Quarto/fonts/get_fonts.py

The files are already in this folder, so you only need this script to change a font. With some names at
the end, it gets only those. The .ttf files are for the PDF and the figures, and the .woff2 ones are for
the page. The complete fonts weigh 3.5 MB. A reader would have to download them before seeing the article
with its letters.
"""

import sys
from io import BytesIO
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
# With the commit in the address, we get the same files even if the fonts change later
SOURCE = "https://raw.githubusercontent.com/google/fonts/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl"

# The name here, the file there, and the axes that we limit. A weight that nobody uses takes space
FONTS = {
    "Fraunces": ("fraunces/Fraunces[SOFT,WONK,opsz,wght].ttf", {"SOFT": 0, "WONK": 0, "wght": (400, 700)}),
    "Fraunces-Italic": (
        "fraunces/Fraunces-Italic[SOFT,WONK,opsz,wght].ttf",
        {"SOFT": 0, "WONK": 0, "wght": (400, 700)},
    ),
    "Literata": ("literata/Literata[opsz,wght].ttf", {"opsz": (7, 24), "wght": (400, 700)}),
    "Literata-Italic": ("literata/Literata-Italic[opsz,wght].ttf", {"opsz": (7, 24), "wght": (400, 700)}),
    "WorkSans": ("worksans/WorkSans[wght].ttf", {"wght": (400, 800)}),
    # For the names of the journals in the references, which have only one weight
    "WorkSans-Italic": ("worksans/WorkSans-Italic[wght].ttf", {"wght": 400}),
    "JetBrainsMono": ("jetbrainsmono/JetBrainsMono[wght].ttf", {"wght": (400, 700)}),
}
# These fonts change their shapes with the size of the letters. The PDF uses all the sizes. In the page,
# one size for each font saves a third of the download.
SIZE_IN_PAGE = {"Fraunces": 60, "Fraunces-Italic": 60, "Literata": 14, "Literata-Italic": 14}
LETTERS = [
    *range(0x20, 0x7F),
    *range(0xA0, 0x180),  # The accents of the names in the references
    *(ord(letter) for letter in "–—‘’“”„†•…‰′″⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉€→←↑↓↗≈≠≤≥−×÷√∞✓✗ﬁﬂ"),
]


def main(names):
    for name, (address, limits) in FONTS.items():
        if names and name not in names:
            continue
        with urlopen(f"{SOURCE}/{quote(address)}") as answer:
            font = TTFont(BytesIO(answer.read()))
        options = Options()
        options.layout_features = ["*"]
        options.name_IDs = ["*"]  # The names have the authors and the license
        subsetter = Subsetter(options)
        subsetter.populate(unicodes=LETTERS)
        subsetter.subset(font)
        font = instantiateVariableFont(font, limits)
        font.save(HERE / f"{name}.ttf")
        if name in SIZE_IN_PAGE:
            font = instantiateVariableFont(font, {"opsz": SIZE_IN_PAGE[name]})
        font.flavor = "woff2"
        font.save(HERE / f"{name}.woff2")
        sizes = [f"{(HERE / f'{name}.{kind}').stat().st_size / 1000:.0f} KB" for kind in ("ttf", "woff2")]
        print(name, *sizes)
        if "Italic" not in name:  # Both styles of a font have the same license
            with urlopen(f"{SOURCE}/{address.split('/')[0]}/OFL.txt") as answer:
                (HERE / f"{name}-OFL.txt").write_bytes(answer.read())


if __name__ == "__main__":
    main(sys.argv[1:])
