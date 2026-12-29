"""The figures of the last part: what to measure, and the three speeds of change."""

from canvas import along, figure
from parts import ICONS, chevrons, part, payments

AREAS = (
    ("rules", None, "Rules", ("How often each one fires", "The good customers that it stops")),
    ("model", None, "Model", ("Frauds among its first alerts", "Calibration and drift", "Answers on time")),
    ("policy", None, "Policy", ("The cost of the day", "Approved, reviewed and blocked", "Decisions with the plan B")),
    ("analysts", None, "Analysts", ("The oldest case", "Frauds in the queue", "Answers that they change", "How often two of them agree")),
    ("ink", "users", "Customers", ("Money that they lost", "Good ones that we blocked", "Complaints with an answer")),
)
BALANCES = (
    ("Stop more frauds", "Block fewer good customers", "The upper threshold", 0.62),
    ("Look at more cases", "Have a shorter queue", "The lower threshold", 0.4),
    ("Improve the model today", "Keep what the analysts know about it", "How often we change the model", 0.55),
)


@figure(
    "metrics-framework",
    1000,
    560,
    "What to measure in each part, and three balances",
    """Five cards. Rules: how often each one fires, and the good customers that it stops. Model: frauds
    among its first alerts, calibration and drift, and answers on time. Policy: the cost of the day, the
    share of approved, reviewed and blocked, and the decisions with the plan B. Analysts: the oldest
    case, the frauds in the queue, the answers that they change, and how often two of them agree.
    Customers: the money that they lost, the good ones that we blocked, and the complaints with an
    answer. Under the cards, three sliders. The upper threshold goes between stopping more frauds and
    blocking fewer good customers. The lower threshold, between looking at more cases and a shorter
    queue. How often we change the model, between improving it today and keeping what the analysts know
    about it.""",
    phone=(400, 1265),
)
def metrics_framework(c):
    if c.phone:
        top = 0
        for role, icon, name, metrics in AREAS:
            height = 70 + 27 * len(metrics)
            metric_card(c, 0, top, 400, height, role, icon, name, metrics)
            top += height + 12
        balances(c, 0, top + 6, 400)
        return
    width, gap = 190, 12.5
    for number, (role, icon, name, metrics) in enumerate(AREAS):
        metric_card(c, number * (width + gap), 0, width, 278, role, icon, name, metrics)
    balances(c, 0, 298, 1000)


def metric_card(c, x, y, width, height, role, icon, name, metrics):
    known = role in ICONS
    c.box(x, y, width, height, f"{role} soft" if known else "card", 18)
    c.circle(x + 34, y + 34, 22, role)
    c.icon(icon or ICONS[role], x + 34, y + 34, 26, "on role" if known else "page", 1.9)
    c.text(x + 66, y + 41, name, 20, 600, align="start", family="title")
    row = y + (84 if not c.phone else 78)
    for metric in metrics:
        c.circle(x + 22, row - 5, 3.5, f"{role} line" if known else "ink")
        row = c.wrapped(x + 34, row, metric, width - 44, 15, 1.27) + (9 if not c.phone else 8)


def balances(c, x, y, width):
    height = 262 if not c.phone else 444
    c.box(x, y, width, height, "card", 18)
    part(c, x + 34, y + 34, "policy", 44)
    c.text(x + 66, y + 41, "The balances that somebody has to decide", 20 if not c.phone else 15.4, 600, align="start", family="title")
    for number, (less, more, what, at) in enumerate(BALANCES):
        if c.phone:
            top = y + 92 + number * 120
            left, right = x + 24, x + width - 24
            c.text(left, top, what, 14.5, 500, "soft", "start")
            slider(c, left, right, top + 24, at)
            c.wrapped(left, top + 58, less, 150, 15.5, 1.25, weight=600)
            c.wrapped(right, top + 58, more, 176, 15.5, 1.25, "end", weight=600)
        else:
            row = y + 100 + number * 58
            left, right = x + 330, x + 640
            c.text(left - 22, row + 5, less, 16, 600, align="end")
            c.text(right + 22, row + 5, more, 16, 600, align="start")
            slider(c, left, right, row, at)
            c.text((left + right) / 2, row + 29, what, 14, 500, "soft")


def slider(c, left, right, y, at):
    c.box(left, y - 5, right - left, 10, "edge", 5)
    x = left + (right - left) * at
    c.circle(x, y, 13, "policy")
    c.circle(x, y, 4.4, "card")


LOOPS = (
    ("policy", "The policy", "An afternoon", "Change a threshold, ask a colleague to review it, and release it"),
    ("ink", "The data", "Some days", "Find the column that broke, repair it, and check the ones that depend on it"),
    ("model", "The model", "Weeks", "Wait for the labels, train it, run it next to the old one, and release it"),
)


@figure(
    "mlops-lifecycle",
    1000,
    500,
    "Three cycles with different speeds around the same records",
    """Three closed tracks, one inside of the other, around the records of the decisions. The smallest one
    is the policy, and a turn takes an afternoon: change a threshold, ask a colleague to review it, and
    release it. The middle one is the data, and it takes some days: find the column that broke, repair it,
    and check the ones that depend on it. The largest one is the model, and it takes weeks: wait for the
    labels, train it, run it next to the old one, and release it.""",
    phone=(400, 860),
)
def mlops_lifecycle(c):
    if c.phone:
        cx, cy, width, line, sizes = 200, 196, 30, 4, (84, 130, 176)
    else:
        cx, cy, width, line, sizes = 262, 250, 38, 5, (108, 168, 228)
    for (role, *_), half, marks in zip(LOOPS, sizes, (9, 4, 2), strict=True):
        color = f"{role} line" if role in ICONS else role
        corner = half * 0.72
        ends = ((cx - half, cy - half), (cx + half, cy - half), (cx + half, cy + half), (cx - half, cy + half))
        c.track(*ends, color=color, width=width, line=line, corner=corner, close=True)
        # We walk the same closed track to place the payments
        walk = ((cx, cy - half), ends[1], ends[2], ends[3], ends[0], (cx, cy - half))
        _, length = along(walk, corner)
        size = 16 if not c.phone else 13
        payments(c, walk, [length * (number + 0.35) / marks for number in range(marks)], color, size, corner)
        chevrons(c, walk, [length * (number + 0.35) / marks + 26 for number in range(marks)] if marks < 9 else [], color, size * 1.3, corner)
    size = 56 if not c.phone else 46
    c.icon("database", cx, cy - 14, size, "ink", 1.5)
    c.text(cx, cy + size * 0.52, "the records", 15.5 if not c.phone else 14, 600)

    for number, (role, name, time, words) in enumerate(LOOPS):
        known = role in ICONS
        if c.phone:
            x, y = 0, 412 + number * 150
            c.box(x, y, 400, 138, f"{role} soft" if known else "card", 18)
            x, y, room = 24, y + 36, 350
        else:
            x, y, room = 590, 62 + number * 156, 380
            c.box(x - 22, y - 38, 432, 142, f"{role} soft" if known else "card", 18)
        c.circle(x + 18, y - 4, 21, role)
        c.icon(ICONS.get(role, "database"), x + 18, y - 4, 25, "on role" if known else "page", 1.9)
        c.text(x + 50, y + 3, name, 21, 600, align="start", family="title")
        c.text(x + room, y + 2, time, 15.5, 700, f"{role} text" if known else "ink", "end")
        c.wrapped(x, y + 42, words, room, 15.5, 1.35, color="soft")
