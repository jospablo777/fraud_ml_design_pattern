"""
The colors of the figures, the page and the PDF.

Each part of the pattern has the same color everywhere: rules, model, policy, analysts, and the two
automatic actions. check_colors.py measures if a person with color blindness can tell them apart, and the
contrast of each text over its background. Run it after you change a color.
"""

ROLES = ("rules", "model", "policy", "analysts", "approve", "block")

# Each color has a value for light mode and another for dark mode
COLORS = {
    # Text
    "ink": ("#17181C", "#F1EEE6"),
    "soft": ("#5A5B63", "#B0AFAB"),
    "on dark": ("#F7F3EA", "#F1EEE6"),
    "on dark soft": ("#B9B7B0", "#B0AFAB"),
    # The fills of the roles are bright in both modes, so their text is always dark
    "on role": ("#17181C", "#17181C"),
    # Lines
    "arrow": ("#7A7B84", "#8E8F98"),
    "edge": ("#D8D2C4", "#3F424C"),
    "grid": ("#E9E3D6", "#2C2F37"),
    # Boxes
    "page": ("#FFFFFF", "#14151A"),
    "card": ("#F7F3EA", "#1E2027"),
    "node": ("#FFFFFF", "#2A2D36"),
    "night": ("#17181C", "#0B0C0F"),
    "night card": ("#26282F", "#1E2027"),
    # The roles as a fill
    "rules": ("#EEBCFB", "#EEBCFB"),
    "model": ("#1AB1A6", "#1AB1A6"),
    "policy": ("#9A7BFF", "#9A7BFF"),
    "analysts": ("#FFB224", "#FFB224"),
    "approve": ("#7BE39E", "#7BE39E"),
    "block": ("#FF5A60", "#FF5A60"),
    # The roles as a line over the page. The bright ones would disappear over white
    "rules line": ("#9E1494", "#EEBCFB"),
    "model line": ("#0D9B97", "#1AB1A6"),
    "policy line": ("#8E59F9", "#9A7BFF"),
    "analysts line": ("#CA7A12", "#FFB224"),
    "approve line": ("#00700D", "#7BE39E"),
    "block line": ("#D61145", "#FF5A60"),
    # The roles as a text over the page or over a soft box
    "rules text": ("#83348F", "#F0C6FB"),
    "model text": ("#08706B", "#5CD0C7"),
    "policy text": ("#5F3FD6", "#B9A5FF"),
    "analysts text": ("#855000", "#FFC65C"),
    "approve text": ("#1A6E2A", "#93EAB0"),
    "block text": ("#B81B36", "#FF9094"),
    # The roles as the background of a box with a normal text
    "rules soft": ("#FAEDFD", "#392B3E"),
    "model soft": ("#DEF4F1", "#153B39"),
    "policy soft": ("#EDE8FF", "#2F2A4C"),
    "analysts soft": ("#FFF1D6", "#42341A"),
    "approve soft": ("#E1F8E9", "#1F3A2B"),
    "block soft": ("#FFE7E6", "#46272B"),
}
