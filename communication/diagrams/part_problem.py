"""The figures of the first part: the twenty cases, the arithmetic of the alerts, and the system."""

from random import Random

from canvas import figure
from parts import ICONS, answer, invented, part, payment


def lane(c, x, y, cases, places, color, columns, gap=32, size=26):
    """The places of a day, with the cases that fill the first ones."""
    rows = -(-places // columns)
    width, height = columns * gap + 10, rows * gap + 10
    c.box(x, y, width, height, "node", min(height, gap + 10) / 2, color, line=4)
    for place in range(places):
        cx = x + 5 + gap * (place % columns + 0.5)
        cy = y + 5 + gap * (place // columns + 0.5)
        if place < len(cases):
            if cases[place] == "hour":
                payment(c, cx, cy, "analysts", size, "node")
            else:
                answer(c, cx, cy, cases[place], size)
        else:
            c.circle(cx, cy, size / 6, "edge")
    return width, height


CLEAR = ["approve"] * 10 + ["block"] * 5


@figure(
    "twenty-cases",
    1000,
    590,
    "The same twenty cases with three ways of working",
    """Three rows. By hand: the day of the team has 18 places of one hour, the twenty cases fill all of
    them, and two cases wait until Tuesday. The model alone: it answers the twenty cases in less than a
    minute, 10 clear customers, 5 clear frauds and 5 answers that nobody trusts, and the day of the
    analysts is empty. The pattern: the model closes the 15 clear cases, and the other 5 take 5 of the
    18 hours of the analysts. The numbers are invented.""",
    phone=(400, 1010),
)
def twenty_cases(c):
    if c.phone:
        return twenty_cases_phone(c)
    for y, height in ((0, 160), (176, 199), (391, 199)):
        c.box(0, y, 1000, height, "card", 18)
    x = 376

    c.picture("analyst_tired", 84, 80, 124)
    c.text(160, 58, "By hand", 25, 600, align="start", family="title")
    c.paragraph(160, 86, ["Each case takes", "an hour. The day", "of the team has 18."], 15.5, 1.35, color="soft")
    c.text(x + 6, 48, "The day of the three analysts, hour by hour", 15, 600, align="start")
    lane(c, x, 62, ["hour"] * 18, 18, "analysts line", 18)
    c.text(x + 6, 132, "18 cases closed", 15, 500, "soft", "start")
    for number in range(2):
        payment(c, x + 548 + number * 32, 128, "analysts", 26, "card")
    c.text(x + 526, 133, "2 cases wait until Tuesday", 15, 500, "soft", "end")

    part(c, 84, 276, "model", 88)
    c.text(160, 252, "The model alone", 25, 600, align="start", family="title")
    c.paragraph(160, 280, ["It answers all of", "them in less than", "a minute."], 15.5, 1.35, color="soft")
    lane(c, x, 194, CLEAR + ["doubt"] * 5, 20, "model line", 20, 29, 24)
    for left, count, text in ((0, 10, "10 clear customers"), (10, 5, "5 clear frauds"), (15, 5, "5 doubts")):
        c.text(x + 5 + 29 * (left + count / 2), 254, text, 15, 500, "soft")
    lane(c, x, 288, [], 18, "analysts line", 18)
    c.text(x + 6, 355, "The day of the analysts is empty, and nobody trusts those five answers", 15, 500, "soft", "start")

    c.picture("analyst", 84, 490, 124)
    c.text(160, 459, "The pattern", 25, 600, align="start", family="title")
    c.paragraph(160, 487, ["The model takes the", "clear cases, and the", "analysts, the rest."], 15.5, 1.35, color="soft")
    lane(c, x, 409, CLEAR, 20, "model line", 20, 29, 24)
    c.text(x + 5, 469, "15 cases in less than a minute", 15, 500, "soft", "start")
    lane(c, x, 503, ["hour"] * 5, 18, "analysts line", 18)
    c.text(x + 6, 570, "5 hours between three people, before lunch", 15, 500, "soft", "start")
    invented(c, 976, 570)


def twenty_cases_phone(c):
    for y, height in ((0, 262), (276, 362), (652, 358)):
        c.box(0, y, 400, height, "card", 18)
    x = 24
    c.picture("analyst_tired", 336, 66, 96)
    c.text(x, 46, "By hand", 25, 600, align="start", family="title")
    c.paragraph(x, 74, ["Each case takes an hour, and", "the day of the team has 18."], 15.5, 1.35, color="soft")
    lane(c, x, 124, ["hour"] * 18, 18, "analysts line", 9, 38, 28)
    for number in range(2):
        payment(c, 340 + number * 34, 234, "analysts", 28, "card")
    c.text(314, 239, "2 cases wait until Tuesday", 15.5, 500, "soft", "end")

    part(c, 340, 332, "model", 72)
    c.text(x, 322, "The model alone", 25, 600, align="start", family="title")
    c.paragraph(x, 350, ["It answers all of them in", "less than a minute."], 15.5, 1.35, color="soft")
    lane(c, x, 396, CLEAR + ["doubt"] * 5, 20, "model line", 10, 34, 27)
    c.paragraph(x, 500, ["10 clear customers, 5 clear frauds and", "5 answers that nobody trusts"], 15.5, 1.35, color="soft")
    lane(c, x, 540, [], 18, "analysts line", 9, 38, 28)

    c.picture("analyst", 336, 716, 96)
    c.text(x, 698, "The pattern", 25, 600, align="start", family="title")
    c.paragraph(x, 726, ["The model takes the clear", "cases, and the analysts,", "the rest."], 15.5, 1.35, color="soft")
    lane(c, x, 786, CLEAR, 20, "model line", 10, 34, 27)
    lane(c, x, 876, ["hour"] * 5, 18, "analysts line", 9, 38, 28)
    c.text(x, 990, "5 hours, before lunch", 15.5, 500, "soft", "start")
    invented(c, 376, 990)


@figure(
    "base-rate",
    1000,
    470,
    "Two hundred and twenty alerts, and twenty of them are frauds",
    """On the left, 20,000 small dots are the payments of a day, and 20 of them are frauds. A detector
    that is right 99% of the time marks 220 payments. On the right, 220 circles are the alerts: 20 are
    frauds and 200 are good customers. A line after the first 108 alerts shows where the day of the team
    ends. Ten of the frauds are after the line, so nobody opens them today. The numbers are invented.""",
    phone=(400, 854),
)
def base_rate(c):
    top = 0 if not c.phone else 432
    left = 552 if not c.phone else 0
    c.box(0, 0, 400, 470 if not c.phone else 330, "card", 18)
    c.box(left, top, 448 if not c.phone else 400, 470 if not c.phone else 422, "card", 18)

    c.text(24, 46, "20,000 payments", 25, 600, align="start", family="title")
    c.paragraph(24, 74, ["Each dot is a payment. The 20 frauds", "are the big ones, so you can see them."], 15.5, 1.35, color="soft")
    # 20,000 dots would weigh more than the rest of the figure, so we draw one and repeat it
    x, y, gap = 25, 124 if not c.phone else 116, 2.5
    rows, columns = (143, 140) if not c.phone else (80, 140)
    gap_y = 320 / rows if not c.phone else 190 / rows
    c.add(
        f'<pattern id="dots" width="{gap}" height="{gap_y:.4f}" x="{x}" y="{y}" patternUnits="userSpaceOnUse">'
        f'<circle cx="{gap / 2}" cy="{gap_y / 2:.4f}" r="0.75" fill="{c.color("soft")}"/></pattern>'
    )
    c.box(x, y, columns * gap, rows * gap_y, "url(#dots)", 0)
    chance = Random(20)
    for number in range(20):
        # One fraud in each cell of a grid of 5 by 4, so two of them never touch
        fx = x + columns * gap * (number % 5 + chance.uniform(0.15, 0.85)) / 5
        fy = y + rows * gap_y * (number // 5 + chance.uniform(0.15, 0.85)) / 4
        c.circle(fx, fy, 6.5, "card")
        c.circle(fx, fy, 4.6, "block line")

    if c.phone:
        c.text(200, 358, "A detector that is right 99% of the time", 16, 600)
        c.arrow((200, 374), (200, 418), line=3)
    else:
        c.arrow((412, 235), (540, 235), line=3)
        c.lines(476, 194, ["A detector", "that is right"], 16, 1.3, weight=600)
        c.lines(476, 276, ["99% of", "the time"], 16, 1.3, weight=600)

    c.text(left + 24, top + 46, "220 alerts", 25, 600, align="start", family="title")
    c.paragraph(left + 24, top + 74, ["20 frauds and 200 good customers. In a", "day of 18 hours, the team opens 108."], 15.5, 1.35, color="soft")
    gap = 22.2 if not c.phone else 19.6
    x, y = left + 24, top + (128 if not c.phone else 120)
    # Half of the frauds are in the first 108 alerts, because nobody has sorted them yet
    chance = Random(4)
    frauds = {*chance.sample(range(108), 10), *chance.sample(range(108, 220), 10)}
    for number in range(220):
        below = number >= 108
        cx = x + gap * (number % 18 + 0.5)
        cy = y + gap * (number // 18 + 0.5) + (30 if below else 0)
        if number in frauds:
            c.circle(cx, cy, gap * 0.38, "block line")
        else:
            c.circle(cx, cy, gap * 0.34, "node", "arrow", 1.4)
    line = y + gap * 6 + 15
    c.line(x, line, x + gap * 18, line, "ink", 1.6, "2 6")
    words = "Here the day ends"
    c.box(x + gap * 9 - 74, line - 12, 148, 24, "card", 0)
    c.text(x + gap * 9, line + 5, words, 15, 600)
    invented(c, left + (424 if not c.phone else 376), top + (452 if not c.phone else 408))


@figure(
    "three-pillars",
    1000,
    500,
    "What the rules, the model and the analysts give, and what each one lacks",
    """Three cards. The rules answer in microseconds. They give the same answer every time, with a reason
    that we can read, and they lack what nobody has written yet. The model answers in milliseconds. It
    joins hundreds of signals and never gets tired, but it only knows the past, and its answer is hard to
    explain. The analysts answer in minutes. They can find out more, for example with a call to the
    customer, and they have a limited number of hours. An arrow goes from what each one lacks to what
    the next one gives.""",
    phone=(400, 1160),
)
def three_pillars(c):
    cards = (
        ("rules", "The rules", "Answer in microseconds",
         "The same answer every time, and a reason that we can read",
         "They only know what somebody already wrote",
         "What doesn't need a probability: a stolen card, or a limit of the law"),
        ("model", "The model", "Answers in milliseconds",
         "It joins hundreds of signals that no person could join, and it never gets tired",
         "It only knows the past, and it can't explain its answer well",
         "Too many signals for a person, when you have labels to learn from"),
        ("analysts", "The analysts", "Answer in minutes",
         "They can find out more: call the customer, or see a trick for the first time",
         "Their day has a limited number of hours",
         "The cases where the model doubts and the error is expensive"),
    )
    width, gap = (296, 56) if not c.phone else (400, 16)
    for number, (role, name, speed, gives, lacks, use) in enumerate(cards):
        height = 500 if not c.phone else 376
        x, y = (number * (width + gap), 0) if not c.phone else (0, number * (height + gap))
        with c.group(x, y):
            c.box(0, 0, width, height, "card", 18)
            c.path(f"M0 96V18A18 18 0 0 1 18 0H{width - 18}A18 18 0 0 1 {width} 18V96Z", role)
            c.circle(44, 48, 27, "on role")
            c.icon(ICONS[role], 44, 48, 33, role, 1.8)
            c.text(83, 45, name, 26, 600, "on role", "start", "title")
            c.text(83, 68, speed, 14.5, 500, "on role", "start")
            tops = (140, 262, 384) if not c.phone else (132, 220, 308)
            rows = (
                (tops[0], "check", "approve", "What they give", gives),
                (tops[1], "x", "block", "What they lack", lacks),
                (tops[2], "scale", "ink", "When to use them", use),
            )
            for top, icon, color, title, words in rows:
                if number == 1:
                    title = title.replace("they give", "it gives").replace("they lack", "it lacks").replace("them", "it")
                c.circle(34, top - 5, 13, color)
                c.icon(icon, 34, top - 5, 18, "on role" if color != "ink" else "page", 2.6 if color != "ink" else 2)
                c.text(58, top, title, 16, 600, align="start")
                c.wrapped(58, top + 24, words, width - 78, 15.5, color="soft")
    if c.phone:
        return
    # What one lacks is what the next one gives
    for number, role in ((0, "model line"), (1, "analysts line")):
        left = number * (width + gap) + width
        middle = left + gap / 2
        c.path(f"M{left - 6} 280C{middle + 12} 280 {middle - 14} 154 {left + gap + 2} 154", None, role, 4)
        c.path(f"M{left + gap - 9} 143L{left + gap + 3} 154L{left + gap - 9} 165", None, role, 4)


@figure(
    "system-anatomy",
    1000,
    520,
    "The parts of a system that prevents fraud, with the model as a small box",
    """A group of boxes that touch each other. In the center there's a small one, the model, with 5% of
    the area. Around it there are the boxes of the original drawing: configuration, data collection,
    data checks, features, machines, service, monitoring, analysis tools and process tools. We added
    four: the rules, the policy, the records, and the analysts with their queue.""",
    phone=(400, 850),
)
def system_anatomy(c):
    # x, y, width, height, icon and a note for each box
    boxes = {
        "Configuration": (0, 0, 190, 130, "settings", "Limits, versions, countries"),
        "Data collection": (200, 0, 270, 160, "device-mobile", "Payments, phones, complaints"),
        "Data checks": (480, 0, 170, 160, "checks", "Did a column change?"),
        "Machines": (660, 0, 160, 160, "server", "Where it runs"),
        "Monitoring": (830, 0, 170, 520, "activity-heartbeat", "Is the score late? Did the queue grow? Who hears it when something fails?"),
        "Features": (0, 140, 190, 130, "chart-histogram", "The signals that the model reads"),
        "rules": (200, 170, 190, 160, None, "What we already know"),
        "model": (400, 170, 160, 160, None, "5% of the area"),
        "policy": (570, 170, 170, 160, None, "It turns a score into an action"),
        "Service": (750, 170, 70, 160, "plug-connected", None),
        "Records": (0, 280, 190, 120, "file-text", "Each decision and its reason"),
        "Process tools": (0, 410, 190, 110, "rocket", "Train, test, release"),
        "Analysis tools": (200, 340, 190, 180, "chart-bar", "To compare versions and to study the errors"),
        "analysts": (400, 340, 420, 180, None, None),
    }
    if c.phone:
        places = {
            "Data collection": (0, 0, 220, 130), "Configuration": (230, 0, 170, 130),
            "Data checks": (0, 140, 170, 120), "Features": (180, 140, 220, 120),
            "rules": (0, 270, 124, 150), "model": (134, 270, 126, 126), "policy": (270, 270, 130, 176),
            "Service": (134, 406, 126, 40), "Machines": (0, 430, 124, 126),
            "analysts": (134, 456, 266, 170), "Records": (0, 566, 124, 60),
            "Process tools": (0, 636, 195, 104), "Analysis tools": (205, 636, 195, 104),
            "Monitoring": (0, 750, 400, 100),
        }
        boxes = {name: (*places[name], *box[4:]) for name, box in boxes.items()}
    for name, (x, y, width, height, icon, note) in boxes.items():
        if name == "model":
            c.box(x, y, width, height, "model", 16)
            c.icon("chart-dots-3", x + width / 2, y + height * 0.3, 42, "on role", 1.8)
            c.text(x + width / 2, y + height * 0.65, "Model", 19, 700, "on role")
            c.text(x + width / 2, y + height * 0.81, note, 14, 500, "on role")
        elif name in ICONS:
            c.box(x + 1.5, y + 1.5, width - 3, height - 3, f"{name} soft", 15, f"{name} line", line=3)
            part(c, x + 34, y + 34, name, 40)
            title = "Analysts and their queue" if name == "analysts" and not c.phone else name.capitalize()
            c.text(x + 62, y + 40, title, 17, 700, align="start")
            if note:
                c.wrapped(x + 18, y + 84, note, width - 30, 14.5, color="soft")
            else:
                people = ("analyst", "analyst_blonde", "analyst_vest")[: 2 if c.phone else 3]
                size = 104 if not c.phone else 96
                for number, person in enumerate(people):
                    c.picture(person, x + width * (number + 0.5) / len(people), y + height - 58, size)
        else:
            c.box(x, y, width, height, "card", 16)
            if width < 100:
                c.icon(icon, x + width / 2, y + 40, 32, "soft", 1.5)
                with c.group(x + width / 2 + 6, y + height / 2 + 24, turn=-90):
                    c.text(0, 0, name, 17, 600)
                continue
            c.text(x + 18, y + (32 if height > 40 else 26), name, 17 if width > 130 else 16, 600, align="start")
            if height < 104 and name != "Monitoring":
                continue
            c.wrapped(x + 18, y + 55, note, width - 30, 14.5, color="soft")
            if height > 126 and not c.phone:
                c.icon(icon, x + width - 36, y + height - 34, 40, "edge", 1.6)


@figure(
    "planning-view",
    1000,
    512,
    "Five groups of people and the architecture where their questions meet",
    """Five horizontal lines, one for each group. Each line starts with a question, crosses a big station
    called the architecture, and ends in what the group decides. The analysts ask what they need to see,
    and they decide the screen and the reasons. Data science asks which signals we have, and decides the
    score. Finance asks what each error costs, and decides the thresholds. Engineering asks what happens
    if a part fails, and decides the deadline and the plan B. Legal asks if the customer can talk to a
    person, and decides the record and the complaints.""",
    phone=(400, 940),
)
def planning_view(c):
    groups = (
        ("analysts", "user-search", "Analysts", "What do we need to see to decide?", "The screen and the list of reasons"),
        ("model", "chart-dots-3", "Data science", "Which signals do we have, and since when?", "The score and its calibration"),
        ("policy", "coins", "Finance", "What does each error cost?", "The thresholds"),
        ("ink", "plug-connected", "Engineering", "How fast is it, and what if a part fails?", "The deadline and the plan B"),
        ("ink", "gavel", "Legal", "Can the customer talk to a person?", "The record and the complaints"),
    )
    if c.phone:
        for number, (role, icon, name, question, decision) in enumerate(groups):
            y = number * 190
            c.box(0, y, 400, 180, "card", 18)
            line = f"{role} line" if role in ICONS else role
            c.line(44, y + 44, 44, y + 138, line, 5)
            c.circle(44, y + 40, 24, role)
            c.icon(icon, 44, y + 40, 29, "on role" if role in ICONS else "page", 1.8)
            c.text(84, y + 46, name, 22, 600, align="start", family="title")
            c.wrapped(84, y + 74, question, 300, 15.5, color="soft")
            c.circle(44, y + 136, 9, "card", line, 4)
            c.text(84, y + 122, "Decides", 14, 500, "soft", "start")
            c.wrapped(84, y + 144, decision, 300, 16, weight=600)
        return
    top, gap = 88, 92
    for number, (role, icon, name, question, decision) in enumerate(groups):
        y = top + number * gap
        line = f"{role} line" if role in ICONS else role
        c.line(40, y, 960, y, line, 7)
        c.circle(40, y, 32, role)
        c.icon(icon, 40, y, 38, "on role" if role in ICONS else "page", 1.8)
        c.text(92, y - 16, name, 22, 600, align="start", family="title")
        c.text(92, y + 27, question, 15.5, 500, "soft", "start")
        c.text(644, y - 16, decision, 16.5, 600, align="start")
        c.circle(960, y, 12, "page", line, 6)
    bottom = top + 4 * gap
    c.box(484, top - 40, 112, bottom - top + 80, "page", 56, "ink", line=7)
    for number, (role, *_) in enumerate(groups):
        c.circle(540, top + number * gap, 11, f"{role} line" if role in ICONS else role)
    c.text(540, top - 54, "The architecture", 22, 600, family="title")
    c.text(92, top - 54, "Asks", 15, 500, "soft", "start")
    c.text(644, top - 54, "Decides", 15, 500, "soft", "start")
