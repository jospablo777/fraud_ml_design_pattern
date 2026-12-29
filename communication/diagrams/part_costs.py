"""
The figures of the third part: the thresholds, the queue, the labels and the cost of a day.

The numbers come from pattern/example.py, so a change in the invented company changes the figures too.
"""

import sys
from pathlib import Path

from canvas import figure, width_of
from parts import invented, part, payment, tag

sys.path.append(str(Path(__file__).parents[2] / "pattern"))

from example import (  # noqa: E402
    COSTS,
    EXPERIMENT,
    PERFECT,
    Day,
    band_that_fits,
    only_model,
    only_rules,
    places_in_queue,
    wait,
    with_band,
)
from policy import with_amount  # noqa: E402

LOW, HIGH = COSTS.band()
CUT = COSTS.cut_without_analyst()
SALE = Day(payments=3 * Day().payments)
PLACES = places_in_queue()
SALE_BAND, SALE_PRICE = band_that_fits(SALE, COSTS, PLACES)


def percent(p):
    """Like in the article: with a decimal, unless the number is almost round. 56.9% is 57%."""
    value = 100 * p
    return f"{value:.0f}%" if abs(value - round(value)) < 0.11 else f"{value:.1f}%"


class Plot:
    """The place of the values of a chart: x and y turn a value into pixels."""

    def __init__(self, c, left, top, right, bottom, x_values, y_values):
        self.c = c
        self.left, self.top, self.right, self.bottom = left, top, right, bottom
        self.x_values, self.y_values = x_values, y_values

    def x(self, value):
        low, high = self.x_values
        return self.left + (self.right - self.left) * (value - low) / (high - low)

    def y(self, value):
        low, high = self.y_values
        return self.bottom - (self.bottom - self.top) * (value - low) / (high - low)

    def grid(self, values, text):
        for value in values:
            y = self.y(value)
            self.c.rule((self.left, y), (self.right, y))
            self.c.text(self.left - 10, y + 5, text(value), 14.5, 500, "soft", "end")

    def ticks(self, values, text, y=None):
        for value in values:
            self.c.text(self.x(value), (y or self.bottom) + 25, text(value), 14.5, 500, "soft")

    def commands(self, function, start, end, steps=120):
        points = [start + (end - start) * step / steps for step in range(steps + 1)]
        return "M" + "L".join(f"{self.x(p):.1f} {self.y(function(p)):.1f}" for p in points)

    def curve(self, function, start, end, color, line=3, dash=None):
        self.c.path(self.commands(function, start, end), None, color, line, dash)


def zones(c, plot, y, band, height=44):
    """The track with the three actions, under a chart."""
    low, high = band
    left, right, radius = plot.left, plot.right, height / 2
    c.path(f"M{plot.x(low) - 1.5:.1f} {y - radius}H{left + 10}A10 10 0 0 0 {left} {y - radius + 10}V{y + radius - 10}A10 10 0 0 0 {left + 10} {y + radius}H{plot.x(low) - 1.5:.1f}Z", "approve")
    c.box(plot.x(low) + 1.5, y - radius, plot.x(high) - plot.x(low) - 3, height, "analysts", 0)
    c.path(f"M{plot.x(high) + 1.5:.1f} {y - radius}H{right - 10}A10 10 0 0 1 {right} {y - radius + 10}V{y + radius - 10}A10 10 0 0 1 {right - 10} {y + radius}H{plot.x(high) + 1.5:.1f}Z", "block")


@figure(
    "thresholds",
    1000,
    586,
    "The average cost of each action, for each probability of fraud",
    f"""A chart with the probability of fraud from 0 to 100% and the cost from 0 to 50 dollars. The line of
    approving starts at 0 and grows fast, 2 dollars for each point. The line of blocking falls from 40
    dollars to 0. The line of asking an analyst goes from 7 dollars to 25. Approving is the cheapest
    action under {percent(LOW)}, asking an analyst between {percent(LOW)} and {percent(HIGH)}, and
    blocking over {percent(HIGH)}. The space between the lines, in the middle, is what the review saves,
    and it's largest at {percent(CUT)}. The numbers are invented.""",
    phone=(400, 560),
)
def thresholds(c):
    phone = c.phone
    sides = (56, 58, 1000, 458) if not phone else (40, 60, 396, 390)
    plot = Plot(c, *sides, (0, 1), (0, 50))
    x, y = plot.x, plot.y
    plot.grid((0, 10, 20, 30, 40, 50), lambda value: f"${value}")
    # What a review saves is the space between the cheapest automatic action and the review
    area = plot.commands(COSTS.without_analyst, LOW, HIGH) + plot.commands(COSTS.ask_analyst, HIGH, LOW).replace("M", "L", 1) + "Z"
    c.path(area, "analysts soft")
    for p in (LOW, HIGH):
        c.line(x(p), y(COSTS.ask_analyst(p)), x(p), plot.bottom + 34, "ink", 1.8, "2 6")
    top = 50 / COSTS.loss
    plot.curve(COSTS.approve, 0, top, "approve line", 3)
    plot.curve(COSTS.block, 0, 1, "block line", 3)
    plot.curve(COSTS.ask_analyst, 0, 1, "analysts line", 3)
    # The lowest line at each probability is thicker
    plot.curve(COSTS.approve, 0, LOW, "approve line", 8)
    plot.curve(COSTS.ask_analyst, LOW, HIGH, "analysts line", 8)
    plot.curve(COSTS.block, HIGH, 1, "block line", 8)
    for p in (LOW, HIGH):
        c.circle(x(p), y(COSTS.ask_analyst(p)), 7, "page", "ink", 3)

    track = plot.bottom + 58
    zones(c, plot, track, (LOW, HIGH))
    if phone:
        c.text(20, 22, "Average cost of a payment", 15, 600, align="start")
        c.text(x(0.17), 50, "Approve", 15.5, 700, "approve text")
        c.text(x(0.5), y(30), "Block", 15.5, 700, "block text", "start")
        c.text(x(0.72), y(26), "Ask an analyst", 15.5, 700, "analysts text")
        c.lines(x(0.235), y(18.5), ["What the", "review saves"], 13.5, 1.25, weight=600)
        words = (0.31, "ask an analyst"), (0.785, "block")
        for p, word in words:
            c.text(x(p), track + 5, word, 15, 700, "on role")
        c.text(x(LOW) - 6, track + 44, percent(LOW), 16, 700, align="start")
        c.text(x(HIGH), track + 44, percent(HIGH), 16, 700)
        c.text(400, track + 44, "probability", 14.5, 500, "soft", "end")
        c.text(400, track + 63, "of fraud", 14.5, 500, "soft", "end")
        c.text(40, track + 66, "Under 3.8%, approve", 14.5, 500, "soft", "start")
        invented(c, 40, 552, "start")
        return
    c.text(0, 24, "Average cost of a payment", 16, 600, align="start")
    c.text(x(top) + 12, 48, "Approve", 17, 700, "approve text", "start")
    c.text(x(top) + 22 + width_of("Approve", 17, 700), 48, "p · L", 15, 500, "soft", "start")
    c.text(x(0.42), y(COSTS.block(0.42)) - 16, "Block", 17, 700, "block text", "start")
    c.text(x(0.42) + 10 + width_of("Block", 17, 700), y(COSTS.block(0.42)) - 16, "(1 − p) · F", 15, 500, "soft", "start")
    c.text(x(0.99), y(COSTS.ask_analyst(1)) - 15, "R, and the cost of her errors", 15, 500, "soft", "end")
    left = x(0.99) - width_of("R, and the cost of her errors", 15) - 10
    c.text(left, y(COSTS.ask_analyst(1)) - 15, "Ask an analyst", 17, 700, "analysts text", "end")
    c.lines(x(0.232), y(18), ["What the", "review saves"], 15.5, 1.3, weight=600)
    peak = COSTS.without_analyst(CUT)
    c.circle(x(CUT), y(peak), 5, "ink")
    c.path(f"M{x(CUT) + 9:.0f} {y(peak) - 2:.0f}Q{x(0.24):.0f} {y(35.4):.0f} {x(0.295):.0f} {y(35):.0f}", None, "arrow", 1.8)
    c.text(x(0.305), y(35) + 5, f"Without analysts, the only threshold: {percent(CUT)}", 15, 500, "soft", "start")

    c.icon("user-search", x(0.245), track, 24, "on role", 2)
    c.text(x(0.245) + 20, track + 6, "ask an analyst", 16.5, 700, "on role", "start")
    c.icon("hand-stop", x(0.745), track, 24, "on role", 2)
    c.text(x(0.745) + 20, track + 6, "block", 16.5, 700, "on role", "start")
    c.icon("check", x(LOW / 2), track, 22, "on role", 2.6)
    c.text(56, track + 46, "approve", 15, 600, align="start")
    c.text(x(LOW) + 30, track + 46, f"up to {percent(LOW)}", 15, 500, "soft", "start")
    c.text(x(HIGH), track + 46, percent(HIGH), 17, 700)
    c.text(1000, track + 46, "probability of fraud", 15, 500, "soft", "end")
    invented(c, 1000, 580)


CHANGES = (
    ("Our company", "Its analysts fail sometimes", COSTS.band()),
    ("Analysts who never fail", "The simple formula", PERFECT.band()),
    ("The analysts of the experiment", "Jesus et al. (2021)", EXPERIMENT.band()),
    ("A payment of $1,000", "The fraud costs more", with_amount(COSTS, 1000).band()),
    ("A payment of $20", "The fraud costs less", with_amount(COSTS, 20).band()),
    ("The day of the sale", "More cases than places", SALE_BAND),
)


@figure(
    "band-changes",
    660,
    444,
    "The gray zone in six situations",
    "Six bars on a scale from 0 to 100%. "
    + " ".join(f"{name}: from {percent(band[0])} to {percent(band[1])}." for name, _, band in CHANGES)
    + " The numbers are invented, except the errors of the analysts of the experiment.",
    phone=(400, 560),
)
def band_changes(c):
    left, right, first, gap = (268, 640, 44, 62) if not c.phone else (12, 384, 76, 80)
    plot = Plot(c, left, 0, right, 0, (0, 1), (0, 1))
    for number, (name, why, (low, high)) in enumerate(CHANGES):
        y = first + number * gap
        if c.phone:
            c.text(left, y - 40, name, 16, 600, align="start")
            c.text(right, y - 40, why, 13.5, 500, "soft", "end")
        else:
            c.text(0, y - 2, name, 16, 600, align="start")
            c.text(0, y + 17, why, 14, 500, "soft", "start")
        c.box(left, y - 9, right - left, 18, "card", 9)
        x1, x2 = plot.x(low), plot.x(high)
        c.box(x1, y - 13, x2 - x1, 26, "analysts", 8 if x2 - x1 > 20 else 5)
        narrow = x2 - x1 < 60
        c.text(max(x1 - 7, left) if low > 0.09 else x1, y - 18 if low <= 0.09 or narrow else y + 5, percent(low), 14.5, 700, align="end" if low > 0.09 and not narrow else ("end" if narrow else "start"))
        # The upper number goes at the right of its bar, or over it when it doesn't fit in the track
        inside = x2 + 14 + width_of(percent(high), 14.5, 700) < right
        if narrow or not inside:
            c.text(x2, y - 18, percent(high), 14.5, 700, align="start" if narrow else "end")
        else:
            c.text(x2 + 7, y + 5, percent(high), 14.5, 700, align="start")
    bottom = first + (len(CHANGES) - 1) * gap + 34
    for value in (0, 0.25, 0.5, 0.75, 1):
        c.line(plot.x(value), bottom, plot.x(value), bottom + 6, "arrow", 1.6)
        align = {0: "start", 1: "end"}.get(value, "middle")
        c.text(plot.x(value), bottom + 24, f"{100 * value:.0f}%", 14, 500, "soft", align)
    c.line(left, bottom, right, bottom, "arrow", 1.6)
    c.text(left, bottom + 46, "probability of fraud", 14, 500, "soft", "start")
    invented(c, right, bottom + 46)


@figure(
    "queue",
    660,
    430,
    "How long a case waits when the team is busy",
    f"""A curve that is almost flat and then goes up like a wall. With the team busy 59% of the time, as in
    a normal day with 64 cases, a case waits {wait(0.59):.0f} minutes. At 80%, with 86 cases, it waits
    {wait(0.8):.0f} minutes. At 90%, with 97 cases, {wait(0.9):.0f} minutes. At 95%, with 103 cases, one
    hour. The numbers are invented, and the formula is Erlang C.""",
    phone=(400, 430),
)
def queue(c):
    phone = c.phone
    plot = Plot(c, 44 if not phone else 34, 52, 628 if not phone else 384, 352, (0.2, 1), (0, 70))
    x, y = plot.x, plot.y
    c.text(0, 22, "Minutes that a case waits, on average", 16, 600, align="start")
    plot.grid((0, 10, 20, 30, 40, 50, 60, 70), str)
    c.line(x(1), y(70), x(1), y(0), "block line", 2, "2 7")
    plot.curve(wait, 0.2, 0.956, "analysts line", 5)
    unit = " minutes" if not phone else " min"
    points = (
        (0.59, f"3{unit}", "64 cases,", "a normal day"),
        (0.80, f"11{unit}", "86 cases", None),
        (0.90, f"27{unit}", "97 cases", None),
        (0.95, "one hour", "103 cases", None),
    )
    for load, words, note, more in points:
        px, py = x(load), y(wait(load))
        c.circle(px, py, 8, "page", "analysts line", 4)
        if more:
            c.text(px - 6, py - 54, words, 16, 700, align="end")
            c.text(px - 6, py - 35, note, 14.5, 500, "soft", "end")
            c.text(px - 6, py - 17, more, 14.5, 500, "soft", "end")
        else:
            up = 26 if load == 0.80 else 1
            c.text(px - 15, py - up, words, 16, 700, align="end")
            c.text(px - 15, py - up + 18, note, 14.5, 500, "soft", "end")
    for load in (0.2, 0.4, 0.6, 0.8, 1):
        align = "end" if load == 1 else "middle"
        c.text(x(load) + (0 if load < 1 else 6), 376, f"{100 * load:.0f}%", 14.5, 500, "soft", align)
    c.text(x(0.2) - 14, 402, "of the time, the team is busy", 14.5, 500, "soft", "start")
    if not phone:
        c.picture("analyst_busy", 142, 156, 170)
    invented(c, 660 if not phone else 400, 424)


@figure(
    "full-queue",
    1000,
    500,
    "What we save when an analyst reviews a case, on the day of the sale",
    f"""A curve over the probability of fraud. It starts under zero, crosses zero at {percent(LOW)}, has its
    highest point at {percent(CUT)}, where a review saves {COSTS.value_of_review(CUT):.0f} dollars, and
    crosses zero again at {percent(HIGH)}. At 95% a review loses {-COSTS.value_of_review(0.95):.0f}
    dollars. The {PLACES} places of the day go to the cases between {percent(SALE_BAND[0])} and
    {percent(SALE_BAND[1])}, over the line of {SALE_PRICE - COSTS.review:.2f} dollars. The other 83 cases
    of the gray zone are at its two ends, and the policy closes them alone. The numbers are invented.""",
    phone=(400, 484),
)
def full_queue(c):
    phone = c.phone
    sides = (52, 66, 1000, 418) if not phone else (44, 92, 396, 420)
    plot = Plot(c, *sides, (0, 1), (-25, 25))
    x, y, value = plot.x, plot.y, COSTS.value_of_review
    title = "What a review saves" if phone else "What we save when an analyst reviews the case"
    c.text(0, 24, title, 16, 600, align="start")
    for amount in (-20, -10, 0, 10, 20):
        c.rule((plot.left, y(amount)), (plot.right, y(amount)), *(("grid", 1.4) if amount else ("arrow", 2)))
        c.text(plot.left - 10, y(amount) + 5, f"-${-amount}" if amount < 0 else f"${amount}", 14.5, 500, "soft", "end")
    low, high = SALE_BAND
    for start, end, color in ((LOW, HIGH, "analysts soft"), (low, high, "analysts")):
        c.path(plot.commands(value, start, end) + f"L{x(end):.1f} {y(0):.1f}L{x(start):.1f} {y(0):.1f}Z", color)
    price = SALE_PRICE - COSTS.review
    plot.curve(value, 0, 1, "analysts line", 4)
    c.line(x(low), y(price), x(high), y(price), "on role", 2, "2 6")
    middle = x(0.225) if not phone else x(0.25)
    c.text(middle, y(price) - (44 if not phone else 26), f"{PLACES} places", 19 if not phone else 16.5, 700, "on role")
    if not phone:
        c.text(middle, y(price) - 22, "for the most valuable cases", 15, 500, "on role")
    c.circle(x(CUT), y(value(CUT)), 6, "page", "ink", 3)
    if phone:
        c.text(x(CUT) + 12, y(value(CUT)) - 10, f"$23, at {percent(CUT)}", 15, 600, align="start")
    else:
        c.text(x(CUT) + 16, y(value(CUT)) - 2, "Here the policy doubts the most: a review saves $23", 15.5, 600, align="start")
    # The ends of the gray zone, that stay without a place
    c.path(f"M{x(0.53):.0f} {y(2.6):.0f}Q{x(0.57):.0f} {y(8):.0f} {x(0.60):.0f} {y(9):.0f}", None, "arrow", 1.8)
    left = x(0.61)
    if phone:
        c.lines(left - 4, y(15), ["83 cases without", "a place: the", "policy closes them"], 14, 1.25, align="start", color="soft")
    else:
        c.text(left, y(9) + 2, "83 cases without a place, at the two ends", 15.5, 600, align="start")
        c.text(left, y(9) + 22, "The policy closes them alone, and it loses little", 15, 500, "soft", "start")
    at = 0.95
    c.circle(x(at), y(value(at)), 6, "page", "ink", 3)
    if phone:
        c.lines(x(0.73), y(-15), ["With the highest", "scores first, she", "starts here"], 14, 1.25, align="end", color="soft")
        c.line(x(0.75), y(-18.4), x(at) - 11, y(value(at)) - 4, "arrow", 1.6)
    else:
        c.text(x(0.865), y(value(at)) - 3, "If she takes the highest scores first, she starts here", 15.5, 600, align="end")
        c.text(x(0.865), y(value(at)) + 18, "She only confirms the block, and each review loses $22", 15, 500, "soft", "end")
        c.line(x(0.875), y(value(at)) - 6, x(at) - 12, y(value(at)) - 1, "arrow", 1.8)
    bottom = plot.bottom
    for p in (0, 0.2, 0.4, 0.6, 0.8, 1):
        align = {0: "start", 1: "end"}.get(p, "middle")
        c.text(x(p), bottom + 28, f"{100 * p:.0f}%", 14.5, 500, "soft", align)
    c.text(plot.left, bottom + 54, "probability of fraud", 14.5, 500, "soft", "start")
    invented(c, plot.right, bottom + 54)


@figure(
    "labels",
    1000,
    500,
    "Where the truth comes from, and how long it takes",
    """Three tracks over a line of time: minutes, days, weeks and never. The payment that we approved: if
    it was a fraud, the customer complains weeks later, when she notices it. The payment that an analyst
    reviewed: her answer is ready in minutes. The payment that we blocked: nobody tells us if it was
    good, and its track ends in a question mark. Only the random sample takes some of the blocked ones to
    an analyst, and then the truth arrives in days.""",
    phone=(400, 720),
)
def labels(c):
    if c.phone:
        return labels_phone(c)
    times = ((352, "minutes"), (560, "days"), (752, "weeks"), (940, "never"))
    for x, words in times:
        c.rule((x, 40), (x, 452), "grid", 2)
        c.text(x, 24, words, 15.5, 600)
    rows = (
        (110, "approve", "We approved it", "19,923 payments a day"),
        (236, "analysts", "An analyst reviewed it", "64 a day"),
        (362, "block", "We blocked it", "7 a day"),
    )
    for y, role, name, count in rows:
        part(c, 30, y, role, 60)
        c.text(72, y - 3, name, 17, 700, align="start")
        c.text(72, y + 18, count, 15, 500, "soft", "start")
    wide, line = 40, 5
    y = rows[0][0]
    c.track((308, y), (752, y), color="approve line", width=wide, line=line)
    for x in (312, 352, 410, 480, 560, 640):
        payment(c, x, y, "approve line", 17)
    station(c, 752, y, "message-2", "approve")
    c.text(786, y - 3, "The customer complains,", 15.5, 600, align="start")
    c.text(786, y + 17, "if she notices it", 15.5, 600, align="start")
    y = rows[1][0]
    c.track((308, y), (352, y), color="analysts line", width=wide, line=line)
    payment(c, 308, y, "analysts line", 17)
    station(c, 352, y, "pencil", "analysts")
    c.text(388, y - 3, "The analyst writes her answer,", 15.5, 600, align="start")
    c.text(388, y + 17, "and a complaint can correct it later", 15, 500, "soft", "start")
    y = rows[2][0]
    c.path(f"M296 {y - 20}H940A20 20 0 0 1 940 {y + 20}H296", None, "block line", line, "2 11")
    for x in (312, 352, 410):
        payment(c, x, y, "block line", 17)
    station(c, 940, y, "question-mark", "block")
    c.text(904, y - 34, "Nobody tells us if she was a good customer", 15.5, 600, align="end")
    c.arrow((452, y + 20), (452, 446), (524, 446), color="analysts line", line=3.5, dash="1 9", corner=22)
    station(c, 560, 446, "user-search", "analysts")
    c.text(596, 443, "The random sample goes to an analyst", 15.5, 600, align="start")
    c.text(596, 463, "With it we learn how many were good", 15, 500, "soft", "start")
    invented(c, 1000, 494)


def station(c, x, y, icon, role):
    c.circle(x, y, 27, "card" if c.phone else "page")
    c.circle(x, y, 23, role)
    c.icon(icon, x, y, 27, "on role", 2)


def labels_phone(c):
    rows = (
        (0, "approve", "We approved it", "19,923 payments a day"),
        (206, "analysts", "An analyst reviewed it", "64 a day"),
        (412, "block", "We blocked it", "7 a day"),
    )
    for y, role, name, count in rows:
        c.box(0, y, 400, 194 if role != "block" else 270, "card", 18)
        part(c, 40, y + 40, role, 48)
        c.text(76, y + 37, name, 17, 700, align="start")
        c.text(76, y + 58, count, 15, 500, "soft", "start")
    c.track((40, 104), (340, 104), color="approve line", width=36, line=4.5)
    for x in (48, 90, 140, 200, 250):
        payment(c, x, 104, "approve line", 16, "card")
    station(c, 340, 104, "message-2", "approve")
    c.text(384, 150, "Weeks later", 15.5, 700, align="end")
    c.text(384, 172, "The customer complains, if she notices it", 15, 500, "soft", "end")
    c.track((40, 310), (96, 310), color="analysts line", width=36, line=4.5)
    payment(c, 44, 310, "analysts line", 16, "card")
    station(c, 96, 310, "pencil", "analysts")
    c.text(136, 306, "In minutes", 15.5, 700, align="start")
    c.text(136, 328, "The analyst writes her answer", 15, 500, "soft", "start")
    c.text(24, 366, "A complaint can correct it later", 15, 500, "soft", "start")
    y = 516
    c.path(f"M40 {y - 18}H340A18 18 0 0 1 340 {y + 18}H40", None, "block line", 4.5, "2 10")
    for x in (48, 90, 140):
        payment(c, x, y, "block line", 16, "card")
    station(c, 340, y, "question-mark", "block")
    c.text(384, 562, "Never", 15.5, 700, align="end")
    c.text(384, 583, "Nobody tells us if she was good", 15, 500, "soft", "end")
    c.arrow((60, y + 20), (60, 618), color="analysts line", line=3.5, dash="1 9")
    station(c, 60, 644, "user-search", "analysts")
    c.text(98, 636, "The random sample, in days", 15.5, 700, align="start")
    c.text(98, 658, "An analyst reviews some of them", 15, 500, "soft", "start")
    invented(c, 400, 706)


def bars():
    """The cost of a day with each alternative: the frauds, the good customers, and the reviews."""
    day = Day()
    results = (
        ("Approve everything", "20 frauds pass", None),
        ("Only the rules", "They catch 8 of the 20 frauds", only_rules(day, COSTS)),
        ("Only the model", f"One threshold, at {percent(CUT)}", only_model(day, COSTS)),
        ("The pattern", "Two thresholds and the analysts", with_band(day, COSTS, LOW, HIGH)),
        ("The pattern, with weak reviews", "The analysts of the experiment", with_band(day, EXPERIMENT, *EXPERIMENT.band())),
    )
    for name, note, result in results:
        if result is None:
            yield name, note, (day.frauds * COSTS.loss, 0, 0)
        else:
            yield name, note, (
                result.passed * COSTS.loss,
                result.stopped * COSTS.friction,
                result.reviews * COSTS.review,
            )


@figure(
    "comparison",
    660,
    470,
    "What the same day costs with each alternative",
    "Five bars. "
    + " ".join(
        f"{name}: {sum(parts):,.0f} dollars, with {parts[0]:,.0f} of frauds, {parts[1]:,.0f} of good customers "
        f"that we blocked and {parts[2]:,.0f} of reviews."
        for name, _, parts in bars()
    )
    + " The numbers are invented.",
    phone=(400, 560),
)
def comparison(c):
    colors = ("ink", "arrow", "analysts")
    names = ("frauds that pass", "good customers that we block", "reviews")
    x = 0
    for color, name in zip(colors, names, strict=True):
        if c.phone:
            place = {"ink": (0, 18), "arrow": (0, 42), "analysts": (170, 18)}[color]
        else:
            place = (x, 14)
        c.box(place[0], place[1] - 12, 15, 15, color, 4)
        c.text(place[0] + 23, place[1] + 1, name, 15, 500, align="start")
        x += width_of(name, 15, 500) + 52
    left, right, first, gap = (0, 560, 72, 78) if not c.phone else (0, 330, 92, 90)
    scale = (right - left) / 4000
    for number, (name, note, amounts) in enumerate(bars()):
        y = first + number * gap
        chosen = name == "The pattern"
        c.text(left, y, name, 16.5, 700 if chosen else 600, align="start")
        if not c.phone:
            c.text(left + width_of(name, 16.5, 700 if chosen else 600) + 10, y, note, 14.5, 500, "soft", "start")
        x = left
        for color, amount in zip(colors, amounts, strict=True):
            width = amount * scale
            if width > 1:
                c.box(x, y + 11, width - 2, 26, color, 3)
            x += width
        c.text(x + 8, y + 30, f"${sum(amounts):,.0f}", 17, 700, align="start")
        if chosen:
            words = "23% less than the model alone"
            c.text(x + 74, y + 30, words if not c.phone else "23% less", 15, 500, "soft", "start")
        if c.phone:
            c.text(left, y + 55, note, 14, 500, "soft", "start")
    invented(c, c.width, c.height - 6)
