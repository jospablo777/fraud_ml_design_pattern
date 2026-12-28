"""The figures of the fourth part: the analyst, her desk, and what her answer changes."""

from canvas import along, figure, width_of
from parts import ICONS, chevrons, invented, part, payment, payments, step, tag


@figure(
    "bidirectional",
    660,
    400,
    "What the model gives to the analyst, and what she gives to the model",
    """A belt that turns between the model and an analyst. The upper side goes from the model to the
    analyst: it puts the cases in order, answers the easy ones, and finds similar payments. The lower
    side goes from the analyst to the model: she gives the reason behind a strange payment, the label of
    a case, and the news of a trick that nobody had seen.""",
    phone=(400, 560),
)
def bidirectional(c):
    if c.phone:
        left, right, top, bottom, turn = 60, 340, 30, 530, 60
    else:
        left, right, top, bottom, turn = 92, 568, 60, 340, 92
    middle = (top + bottom) / 2
    go = ((left, middle), (left, top), (right, top), (right, middle))
    back = ((right, middle), (right, bottom), (left, bottom), (left, middle))
    for points, role in ((go, "model line"), (back, "analysts line")):
        c.track(*points, color=role, width=42, line=5.5, corner=turn)
        _, length = along(points, turn)
        payments(c, points, [length * share for share in (0.3, 0.5, 0.7)], role, 18, turn)
        chevrons(c, points, [length * share for share in (0.4, 0.6)], role, 24, turn)
    c.circle(left, middle, 57 if not c.phone else 50, "page")
    part(c, left, middle, "model", 104 if not c.phone else 90)
    c.circle(right, middle, 62 if not c.phone else 54, "page")
    c.circle(right, middle, 56 if not c.phone else 48, "analysts soft", "analysts line", 4)
    c.picture("analyst", right, middle, 88 if not c.phone else 76)
    x, room = left + 78, right - left - 150
    if c.phone:
        x, room = left + 62, right - left - 124
    gives = (
        (top + (56 if not c.phone else 50), "The model gives", "The order of the cases, an answer for the easy ones, and the payments that look like this one"),
        (middle + (24 if not c.phone else 22), "The analyst gives", "The reason behind a strange payment, the label, and the news of a trick that nobody had seen"),
    )
    for y, title, words in gives:
        c.text(x, y, title, 20, 600, align="start", family="title")
        c.wrapped(x, y + 25, words, room, 15, 1.32, color="soft")


QUEUE = (
    ("Hotel in Lima", "$200", "28 min"),
    ("Three headphones", "$540", "41 min"),
    ("Flight to Bogotá", "$310", "55 min"),
    ("Gift cards", "$150", "1 h 10 min"),
    ("Pharmacy", "$95", "2 h"),
)


def button(c, x, y, text, icon=None, role=None, chosen=False, width=None, height=34):
    """A button of the screen. The chosen ones have a color and a thick edge."""
    size = 14
    width = width or width_of(text, size, 600) + (44 if icon else 20)
    fill, edge = (f"{role} soft", f"{role} line") if chosen else ("node", "edge")
    c.box(x, y, width, height, fill, 9, edge, line=2.5 if chosen else 1.5)
    if icon:
        c.icon(icon, x + 20, y + height / 2, 18, "ink", 2.2)
        c.text(x + 34, y + height / 2 + 5, text, size, 600, align="start")
    else:
        c.text(x + width / 2, y + height / 2 + 5, text, size, 600)
    return x + width + 6


@figure(
    "analyst-workbench",
    1000,
    742,
    "The screen for the review of a case",
    """A screen with three columns. On the left, the queue: five cases sorted by the value of the review,
    with their amount and the time that is left. In the center, the evidence of the first case, a payment
    of 200 dollars from a hotel in Lima at three in the morning: what the customer bought before, the
    phone, that we saw for the first time today, and the other payments of the same card, a taxi and a
    restaurant in Lima. Under them there's a closed box with the score, that opens when she writes her
    answer. On the right, the form: the outcome (fraud, legitimate or inconclusive), if the alert made
    sense, the reasons, the action (approve, block or ask a colleague), a note, and a button to suggest a
    rule or a repair. All the cases are invented.""",
    phone=(400, 1240),
)
def analyst_workbench(c):
    if c.phone:
        c.box(0, 0, 400, 1210, "card", 20, "edge", line=2)
        c.path("M1 52V20A19 19 0 0 1 20 1H380A19 19 0 0 1 399 20V52Z", "night")
        c.text(20, 33, "Review queue", 17, 700, "on dark", "start")
        c.text(380, 33, "5 cases", 15, 500, "on dark soft", "end")
        cases(c, 12, 66, 376, 3)
        evidence(c, 12, 262, 376)
        form(c, 12, 790, 376)
        invented(c, 400, 1232, text="Invented cases")
        return
    c.box(1, 1, 998, 714, "card", 20, "edge", line=2)
    c.path("M1 52V21A20 20 0 0 1 21 1H979A20 20 0 0 1 999 21V52Z", "night")
    c.text(24, 34, "Review queue", 18, 700, "on dark", "start")
    c.text(976, 34, "Monday, 8:04", 15, 500, "on dark soft", "end")
    cases(c, 16, 68, 232, 5)
    evidence(c, 264, 68, 392)
    form(c, 672, 68, 312)
    invented(c, 1000, 736, text="Invented cases")


def cases(c, x, y, width, count):
    c.text(x + 4, y + 18, "Sorted by the value of the review", 13.5, 500, "soft", "start")
    y += 32
    for number, (name, amount, left) in enumerate(QUEUE[:count]):
        height, chosen = 62 if not c.phone else 46, number == 0
        c.box(x, y, width, height - 6, "analysts soft" if chosen else "node", 11, "analysts line" if chosen else "edge", line=2.5 if chosen else 1.5)
        if c.phone:
            c.text(x + 14, y + 25, name, 15.5, 700 if chosen else 600, align="start")
            c.text(x + 226, y + 25, amount, 15, 600, align="end")
            c.icon("clock", x + width - 92, y + 20, 16, "soft", 2)
            c.text(x + width - 80, y + 25, left, 14, 500, "soft", "start")
        else:
            c.text(x + 14, y + 23, name, 15.5, 700 if chosen else 600, align="start")
            c.text(x + 14, y + 44, amount, 14.5, 500, "soft", "start")
            c.icon("clock", x + width - 14 - width_of(left, 14, 500) - 14, y + 39, 15, "soft", 2)
            c.text(x + width - 14, y + 44, left, 14, 500, "soft", "end")
        y += height
    if not c.phone:
        c.wrapped(x + 4, y + 20, "The random sample is in this list too. It has no mark, so nobody treats it in a different way.", width - 8, 13.5, 1.35, color="soft")


def evidence(c, x, y, width):
    c.box(x, y, width, 514 if c.phone else 632, "node", 14, "edge", line=1.5)
    left, right = x + 18, x + width - 18
    c.text(left, y + 34, "Hotel in Lima, $200", 22, 600, align="start", family="title")
    c.text(left, y + 57, "3:12 in the morning, with a new phone", 14.5, 500, "soft", "start")
    c.text(right, y + 34, "d-000417", 13.5, 500, "soft", "end", "code")
    top = y + 72

    def block(height, icon, title):
        nonlocal top
        c.line(left, top, right, top, "grid", 1.5)
        c.icon(icon, left + 11, top + 24, 22, "ink", 1.8)
        c.text(left + 32, top + 30, title, 15.5, 700, align="start")
        start, top = top, top + height
        return start

    tall = 7.6 if not c.phone else 5.2
    start = block(172 if not c.phone else 132, "history", "What she bought before")
    # One bar for each month, with the two trips
    months = (3, 4, 2, 5, 3, 9, 4, 3, 4, 2, 10, 4)
    step_x = (width - 36) / len(months)
    base = start + (140 if not c.phone else 108)
    for number, count in enumerate(months):
        trip = count > 8
        c.box(left + number * step_x + 2, base - count * tall, step_x - 5, count * tall, "ink" if trip else "edge", 3)
    c.text(right, start + 30, "2 trips this year", 14, 500, "soft", "end")
    c.text(left, base + 17, "January", 13, 500, "soft", "start")
    c.text(right, base + 17, "December", 13, 500, "soft", "end")

    start = block(94 if not c.phone else 70, "device-mobile", "The phone")
    c.text(left + 32, start + 53, "First seen today, at 2:50 in the morning", 14.5, 500, "soft", "start")
    if not c.phone:
        c.text(left + 32, start + 74, "It's in the same city as the hotel", 14.5, 500, "soft", "start")

    start = block(134 if not c.phone else 124, "credit-card", "Other payments of the card")
    for number, (what, amount, when) in enumerate((("Taxi, Lima airport", "$12", "yesterday, 22:10"), ("Restaurant, Lima", "$31", "yesterday, 23:30"))):
        row = start + 54 + number * 28
        c.circle(left + 11, row - 5, 8, "approve")
        c.icon("check", left + 11, row - 5, 12, "on role", 3.4)
        c.text(left + 32, row, what, 14.5, 500, align="start")
        c.text(right - (134 if not c.phone else 122), row, amount, 14.5, 600, align="end")
        c.text(right, row, when, 13.5 if not c.phone else 13, 500, "soft", "end")
    if not c.phone:
        c.text(left + 32, start + 112, "Nothing strange in the last hour", 14.5, 500, "soft", "start")

    height = 66 if c.phone else 84
    box_y = top + 8 if c.phone else y + 632 - height - 18
    c.box(left, box_y, width - 36, height, "model soft", 12, "model line", "6 7", 2.5)
    c.icon("lock", left + 32, box_y + height / 2, 28, "ink", 1.8)
    c.text(left + 58, box_y + height / 2 - 5, "The score is closed", 15.5, 700, align="start")
    c.text(left + 58, box_y + height / 2 + 16, "It opens after your answer", 14.5, 500, "soft", "start")


def form(c, x, y, width):
    height = 408 if c.phone else 632
    c.box(x, y, width, height, "node", 14, "edge", line=1.5)
    left, right = x + 18, x + width - 18
    c.text(left, y + 34, "Your answer", 22, 600, align="start", family="title")
    c.icon("clock", right - 44, y + 28, 17, "soft", 2)
    c.text(right, y + 33, "8:45", 14.5, 600, "soft", "end")
    row = y + (62 if not c.phone else 56)
    gap = 0 if not c.phone else -4

    def title(text):
        nonlocal row
        c.text(left, row, text, 14.5, 600, "soft", "start")
        row += 11

    title("What is it?")
    at = button(c, left, row, "Fraud")
    at = button(c, at, row, "Legitimate", None, "approve", True)
    button(c, at, row, "Inconclusive")
    row += 34 + 27 + gap
    if c.phone:
        c.text(left, row + 10, "Did the alert make sense?", 14.5, 600, "soft", "start")
        at = button(c, right - 104, row - 12, "Yes", None, "approve", True)
        button(c, at, row - 12, "No")
        row += 34 + 14
    else:
        title("Did the alert make sense?")
        at = button(c, left, row, "Yes", None, "approve", True)
        button(c, at, row, "No")
        row += 34 + 27
    title("Reasons")
    at = button(c, left, row, "New phone", None, "analysts", True)
    button(c, at, row, "She confirmed", None, "analysts", True)
    row += 42
    if not c.phone:
        at = button(c, left, row, "Stolen card")
        button(c, at, row, "Other city")
        row += 34 + 27
    else:
        row += 18
    title("What do we do?")
    if c.phone:
        at = button(c, left, row, "Approve", None, "approve", True)
        at = button(c, at, row, "Block")
        button(c, at, row, "Ask a colleague")
        row += 34 + 12
        c.text(left, row + 14, "On vacation. She bought the phone yesterday.", 14, 500, align="start")
        c.line(left, row + 24, right, row + 24, "edge", 1.5)
        c.icon("bulb", left + 9, row + 50, 20, "ink", 1.8)
        c.text(left + 26, row + 55, "Suggest a rule or a repair", 14.5, 600, align="start")
        return
    at = button(c, left, row, "Approve", None, "approve", True)
    button(c, at, row, "Block")
    row += 42
    button(c, left, row, "Ask a colleague", "users")
    row += 34 + 27
    title("Note")
    c.box(left, row, width - 36, 58, "page", 9, "edge", line=1.5)
    c.paragraph(left + 12, row + 24, ["On vacation. She bought", "the phone yesterday."], 14.5, 1.35)
    row += 58 + 28
    c.icon("bulb", left + 10, row, 22, "ink", 1.8)
    c.text(left + 30, row + 5, "Suggest a rule or a repair", 14.5, 600, align="start")
    c.box(left, y + height - 58, width - 36, 40, "ink", 10)
    c.text(x + width / 2, y + height - 33, "Save and open the next one", 15, 700, "page")


CHANGES = (
    ("rules", None, "A rule", "She sees the same trick three times", "Today"),
    ("policy", None, "The thresholds", "She changes half of the decisions of a zone", "In an afternoon"),
    ("ink", "database", "The data", "The age of the accounts is wrong in a country", "In some days"),
    ("model", None, "A label", "She knows if it was a fraud, and the model learns", "Next month"),
)


@figure(
    "feedback-architecture",
    1000,
    456,
    "Where the answer of an analyst goes",
    """Three tracks enter the desk of the analysts: the gray zone, the strange cases, and the random sample
    of the automatic ones. Four tracks leave it. If she sees the same trick three times, she writes a rule
    today. If she changes half of the decisions of a zone, the thresholds of the policy change in an
    afternoon. If the age of the accounts is wrong in a country, somebody repairs the data in some days.
    And when she knows if a case was a fraud, the model learns from that label next month.""",
    phone=(400, 804),
)
def feedback_architecture(c):
    sources = (("adjustments-horizontal", "policy", "The gray zone"), ("sparkles", "model", "Strange cases"), ("hand-click", "ink", "The random sample"))
    if c.phone:
        for number, (icon, role, name) in enumerate(sources):
            y = 28 + number * 54
            c.circle(26, y, 21, role)
            c.icon(icon, 26, y, 26, "on role" if role != "ink" else "page", 1.8)
            c.text(58, y + 6, name, 16.5, 600, align="start")
        c.network(
            ((250, 28), (356, 28), (356, 200)), ((250, 82), (356, 82)), ((250, 136), (356, 136)),
            color="analysts line", width=26, line=4, corner=20,
        )
        for y in (28, 82, 136):
            payment(c, 256, y, "analysts line", 13)
            payment(c, 296, y, "analysts line", 13)
        c.box(2, 190, 396, 128, "analysts soft", 22, "analysts line", line=4)
        c.picture("analyst", 72, 252, 100)
        c.picture("analyst_vest", 328, 252, 96)
        c.lines(200, 252, ["One answer,", "four places", "to change"], 16.5, 1.25, weight=700)
        for number, (role, icon, name, why, when) in enumerate(CHANGES):
            y = 372 + number * 124
            line = f"{role} line" if role in ICONS else role
            c.line(40, y - 54 if number == 0 else y - 90, 40, y, line, 4, "1 9")
            c.circle(40, y, 28, role)
            c.icon(icon or ICONS[role], 40, y, 33, "on role" if role in ICONS else "page", 1.8)
            c.text(84, y - 6, name, 18, 700, align="start")
            c.wrapped(84, y + 17, why, 300, 15, color="soft")
            tag(c, 396, y - 12, when, f"{role} soft" if role in ICONS else "card", size=13.5, align="end", height=25)
        return
    desk = 226
    routes = (
        ((60, 66), (300, 66), (300, desk), (400, desk)),
        ((60, desk), (400, desk)),
        ((60, 386), (300, 386), (300, desk), (400, desk)),
    )
    c.network(*routes, color="analysts line", width=40, line=5, corner=32)
    for points, spots in zip(routes, ((90, 124, 158, 192), (100, 134, 180), (110, 190)), strict=True):
        payments(c, points, spots, "analysts line", 17, 32)
    for y, (icon, role, name) in zip((66, desk, 386), sources, strict=True):
        c.circle(60, y, 32, "page")
        c.circle(60, y, 28, role)
        c.icon(icon, 60, y, 33, "on role" if role != "ink" else "page", 1.8)
        c.text(100, y - 34, name, 17, 700, align="start")
    tops = (54, 172, 290, 408)
    for y, (role, icon, *_ ) in zip(tops, CHANGES, strict=True):
        line = f"{role} line" if role in ICONS else role
        start = 200 + 17 * tops.index(y)
        c.arrow((560, start), (600 + 14 * abs(tops.index(y) - 1.5), start), (600 + 14 * abs(tops.index(y) - 1.5), y), (640, y), color=line, line=4, dash="1 9", head=False, corner=18)
    c.box(372, 138, 196, 176, "analysts soft", 22, "analysts line", line=4)
    c.picture("analyst", 470, 206, 122)
    c.text(470, 296, "One answer", 18, 700)
    for y, (role, icon, name, why, when) in zip(tops, CHANGES, strict=True):
        c.circle(676, y, 32, role)
        c.icon(icon or ICONS[role], 676, y, 38, "on role" if role in ICONS else "page", 1.8)
        c.text(722, y - 9, name, 18, 700, align="start")
        c.text(722 + width_of(name, 18, 700) + 12, y - 9, when, 14.5, 600, f"{role} text" if role in ICONS else "soft", "start")
        c.wrapped(722, y + 14, why, 276, 15, color="soft")


@figure(
    "operative-learning",
    660,
    488,
    "The cycle of learning: act, find out, compare, change",
    """A closed track with four stations. One, act: the policy approves, blocks or asks. Two, find out: the
    analyst, the customer or the sample tell us what it was. Three, compare: we look for the errors that
    repeat. Four, change the part that failed. In the center, the four parts where an error can start: the
    data, the rules, the model and the policy.""",
    phone=(400, 560),
)
def operative_learning(c):
    if c.phone:
        left, right, top, bottom = 44, 356, 60, 500
    else:
        left, right, top, bottom = 48, 612, 46, 442
    c.track((left, top), (right, top), (right, bottom), (left, bottom), color="ink", width=44, line=5.5, corner=70, close=True)
    middle = (left + right) / 2
    stations = (
        (1, left, top, "Act", "Approve, block or ask"),
        (2, right, top, "Find out", "The analyst, the customer or the sample"),
        (3, right, bottom, "Compare", "Look for the errors that repeat"),
        (4, left, bottom, "Change", "Repair the part that failed"),
    )
    loop = ((middle, top), (right, top), (right, bottom), (left, bottom), (left, top), (middle, top))
    payments(c, loop, [60, 330, 640, 960, 1290] if not c.phone else [40, 270, 420, 740, 1090], "arrow", 17, 70)
    chevrons(c, loop, [20, 380, 690, 1010, 1340] if not c.phone else [0, 310, 460, 780, 1130], "ink", 24, 70)
    inset = 20
    for number, x, y, name, words in stations:
        cx = x + (inset if x == left else -inset)
        cy = y + (inset if y == top else -inset)
        c.circle(cx, cy, 34, "page")
        step(c, cx, cy, number, 56)
        # The text goes inside of the track
        inner = cx + 44 if x == left else cx - 44
        align = "start" if x == left else "end"
        if c.phone:
            inner = left + 44 if x == left else right - 44
            ty = cy + 60 if y == top else cy - 86
            c.text(inner, ty, name, 21, 600, align=align, family="title")
            c.wrapped(inner, ty + 22, words, 104, 14, 1.3, align, color="soft")
        else:
            ty = cy + 44 if y == top else cy - 64
            c.text(inner, ty, name, 22, 600, align=align, family="title")
            c.wrapped(inner, ty + 22, words, 190, 15, 1.3, align, color="soft")
    y = (top + bottom) / 2
    c.text(middle, y - 34, "Where the error started", 15.5, 600)
    places = (("ink", "database", "data"), ("rules", None, "rules"), ("model", None, "model"), ("policy", None, "policy"))
    gap = 82 if not c.phone else 60
    for number, (role, icon, name) in enumerate(places):
        x = middle + (number - 1.5) * gap
        size = 48 if not c.phone else 42
        c.circle(x, y + 8, size / 2, role)
        c.icon(icon or ICONS[role], x, y + 8, size * 0.6, "on role" if role in ICONS else "page", 1.8)
        c.text(x, y + 51, name, 14.5, 500)
