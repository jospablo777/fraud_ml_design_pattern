"""The figures of the second part: the card of the pattern, its history, and the path of a payment."""

from math import cos, hypot, pi, sin
from random import Random

from canvas import figure, width_of
from parts import invented, part, payment, payments, step, tag


def loop(c, x, y, scale, back="night"):
    """The drawing of the cover, small: the main line, and the analysts inside of the loop."""
    with c.group(x, y, scale):
        ends = ((760, 0), (760, 380), (0, 380), (0, 0))
        c.track(*ends, color="analysts", width=84, line=11, corner=130)
        c.track((760, 0), (760, -150), color="block", width=84, line=11)
        c.track((760, 0), (1010, 0), color="approve", width=84, line=11)
        c.track((390, 0), (760, 0), color="policy", width=84, line=11)
        c.track((0, 0), (390, 0), color="model", width=84, line=11)
        c.track((-220, 0), (0, 0), color="rules", width=84, line=11)
        for at, role in ((0, "rules"), (390, "model"), (760, "policy")):
            c.pivot(at, 0, role, 52, back)
        payments(c, ((-220, 0), (0, 0)), (20, 90, 150), "on dark", 34, back=back)
        payments(c, ((0, 0), (390, 0)), (85, 150, 270), "on dark", 34, back=back)
        payments(c, ((390, 0), (760, 0)), (90, 190, 280), "on dark", 34, back=back)
        payments(c, ((760, 0), (1010, 0)), (80, 135, 190, 240), "approve", 34, back=back)
        payments(c, ((760, 0), (760, -150)), (90, 146), "block", 34, back=back)
        payments(c, ends, (110, 170, 420, 800, 1180, -120), "analysts", 34, 130, back)


@figure(
    "pattern-card",
    1000,
    716,
    "The card of the pattern: human-in-the-loop triage",
    """A card with the drawing of the pattern and its fields. Other names: reject option, active
    moderation. Problem: there are many payments, few frauds, and analysts with time for some tens of
    cases a day. Solution: the rules take the explicit cases, the model gives a score to the rest, the
    policy turns it into an action, and the analysts review the cases where their time pays for itself.
    Use it when the errors are expensive, an analyst can find out more, and the payment can wait. What
    you win: fewer cases to open, a policy that changes without the model, and a reason in each decision.
    What you pay: a queue to watch, one more part to test, and time to measure the analysts. Don't use it
    when the cases are few, the action is free to undo, or nobody can wait. Seen at Stripe, Monzo,
    Worldline, Grab and a Dutch bank. Relatives: rule-based safeguards, closed-loop intelligence and
    learning to defer.""",
    phone=(400, 1258),
)
def pattern_card(c):
    fields = (
        ("question-mark", "Problem", "Many payments, few frauds, and analysts with time for some tens of cases a day. With only one threshold, we block too many good customers or we let too many frauds pass."),
        ("bulb", "Solution", "The rules take the explicit cases and the model gives a score to the rest. A policy turns the score into an action. The analysts review the cases where their time pays for itself, and their answers return to the other parts."),
        ("check", "When to use it", "The errors are expensive, an analyst can find out more than the model, and the payment (or the way to undo it) can wait for her."),
        ("plus", "What you win", "The analysts open fewer cases, and those are the ones that matter. The policy changes without training the model. Each decision has a reason."),
        ("minus", "What you pay", "A queue that somebody has to watch, one more part to test, and time to measure how often the analysts are right."),
        ("x", "When not to use it", "You have few cases, you can undo the action for free, or nobody can wait for a person."),
    )
    width, height = c.width, c.height
    c.box(0, 0, width, height, "card", 22)
    top = 236 if not c.phone else 330
    c.path(f"M0 {top}V22A22 22 0 0 1 22 0H{width - 22}A22 22 0 0 1 {width} 22V{top}Z", "night")
    if c.phone:
        c.text(24, 44, "Design pattern", 15, 600, "analysts", "start")
        c.text(24, 82, "Human-in-the-loop", 31, 600, "on dark", "start", "title")
        c.text(24, 118, "triage", 31, 600, "on dark", "start", "title")
        c.text(24, 304, "Other names: reject option, active moderation", 15, 500, "on dark soft", "start")
        with c.group(clip=f"M0 0H{width}V{top}H0Z"):
            loop(c, 100, 200, 0.2)
    else:
        c.text(36, 62, "Design pattern", 16, 600, "analysts", "start")
        c.text(36, 112, "Human-in-the-loop", 42, 600, "on dark", "start", "title")
        c.text(36, 160, "triage", 42, 600, "on dark", "start", "title")
        c.text(36, 200, "Other names: reject option, active moderation", 15.5, 500, "on dark soft", "start")
        with c.group(clip=f"M0 0H{width - 22}A22 22 0 0 1 {width} 22V{top}H0Z"):
            loop(c, 600, 92, 0.29)
            c.picture("analyst", 660, 146, 88)
            c.picture("analyst_vest", 764, 150, 84)
    y = top + 44
    for number, (icon, title, words) in enumerate(fields):
        if c.phone:
            x, room = 24, 340
        else:
            x, room = 36 + 320 * (number % 3), 282
            y = top + 48 + 196 * (number // 3)
        color = {"check": "approve", "plus": "approve", "x": "block", "minus": "block"}.get(icon, "ink")
        c.circle(x + 13, y - 6, 13, color)
        c.icon(icon, x + 13, y - 6, 17, "page" if color == "ink" else "on role", 2.6)
        c.text(x + 36, y, title, 19, 600, align="start", family="title")
        y = c.wrapped(x, y + 28, words, room, 15, 1.38, color="soft") + 22
    if not c.phone:
        y = height - 68
    c.line(24 if c.phone else 36, y - 24, width - (24 if c.phone else 36), y - 24, "edge")
    last = (
        ("Seen at", "Stripe, Monzo, Worldline, Grab, and a Dutch bank"),
        ("Relatives", "rule-based safeguards, closed-loop intelligence, learning to defer"),
    )
    for number, (title, words) in enumerate(last):
        if c.phone:
            c.text(24, y + 6, title, 15, 700, align="start")
            y = c.wrapped(24, y + 28, words, 350, 15, 1.38, color="soft") + 10
        else:
            c.text(36, y + 6, title, 15, 700, align="start")
            c.text(120, y + 6, words, 15, 500, "soft", "start")
            y += 26


HISTORY = (
    ("1970", "Chow", "A classifier can refuse to answer", "model"),
    ("2000", "Tortorella", "Two thresholds that come from the costs of the errors", "policy"),
    ("2001", "Elkan", "The formula of the only threshold, when nobody reviews", "policy"),
    ("2002", "Bolton and Hand, and Provost", "In fraud: a graded investigation, where the computer and the person work together", "analysts"),
    ("2020", "Washizaki et al.", "Two patterns with a name: separate the business logic, and close the loop", "ink"),
    ("2023", "Heiland et al.", "In their catalog: fixed rules that check what the model says", "rules"),
    ("2024", "Andersen and Maalej", "People decide only what the model can't", "analysts"),
    ("2026", "Nerdearla Chile", "The parts together, for payments", None),
)


@figure(
    "origins",
    1000,
    448,
    "Fifty-six years of the same idea",
    """A line of time. 1970, Chow: a classifier can refuse to answer. 2000, Tortorella: two thresholds
    that come from the costs of the errors. 2001, Elkan: the formula of the only threshold, when nobody
    reviews. 2002, Bolton and Hand, and Provost: in fraud, a graded investigation where the computer and
    the person work together. 2020, Washizaki et al.: two patterns with a name, separate the business
    logic and close the loop. 2023, Heiland et al.: in their catalog, fixed rules that check what the
    model says. 2024, Andersen and Maalej: people decide only what the model can't. 2026, Nerdearla
    Chile: the parts together, for payments.""",
    phone=(400, 938),
)
def origins(c):
    if c.phone:
        c.track((40, 40), (40, 890), color="ink", width=48, line=5)
        for number, (year, who, what, role) in enumerate(HISTORY):
            y = 40 + number * 121.4
            mark(c, 40, y, role, 32)
            c.text(84, y + 8, year, 26, 600, align="start", family="title")
            c.text(158, y + 6, who, 15.5, 600, align="start")
            c.wrapped(84, y + 32, what, 300, 15, color="soft")
        c.box(37, 82, 6, 38, "page", 0)
        c.box(12, 88, 56, 26, "node", 13, "edge", line=1.5)
        c.text(40, 106, "30 y.", 13, 600)
        return
    y, gap = 212, 128
    c.track((52, y), (948, y), color="ink", width=50, line=6)
    for number, (year, who, what, role) in enumerate(HISTORY):
        x = 52 + number * gap
        above = number % 2 == 0
        c.line(x, y - 36 if above else y + 36, x, y - 58 if above else y + 58, "edge", 2.5)
        mark(c, x, y, role, 36)
        last = number == len(HISTORY) - 1
        left, align = (x - 26, "start") if not last else (976, "end")
        top = 34 if above else y + 92
        c.text(left, top, year, 30, 600, align=align, family="title")
        c.text(left, top + 25, who, 15.5, 600, align=align)
        width = {"2023": 150, "2024": 190, "2026": 150}.get(year, 214)
        c.wrapped(left, top + 47, what, width, 15, align=align, color="soft")
    tag(c, 116, y, "30 years", "node", size=13, edge="edge", height=26)


def mark(c, x, y, role, size):
    if role:
        c.pivot(x, y, role, size, "page")
        return
    # The three colors of the logo, for the talk
    for part_of, color in ((1, "block"), (0.72, "analysts"), (0.44, "model")):
        c.circle(x, y, size / 2 * part_of * 1.15, color)
    c.circle(x, y, size / 12, "page")


@figure(
    "score-policy-action",
    660,
    356,
    "From a score to an action",
    """The model says that the payment has a probability of fraud of 40%. The policy compares it with two
    thresholds, 3.8% and 57%. Under the first one it approves, over the second one it blocks, and
    between the two it asks an analyst. The payment is between the two, so it goes to an analyst.
    The numbers are invented.""",
    phone=(400, 548),
)
def score_policy_action(c):
    low, high, score = 0.0385, 0.569, 0.40
    left, right = (24, 636) if not c.phone else (16, 384)
    y = 184

    def at(p):
        return left + (right - left) * p

    part(c, left + 26, 36, "model", 52)
    c.text(left + 64, 30, "The model gives a number", 16.5, 600, align="start")
    c.text(left + 64, 52, "How probable is a fraud?", 15, 500, "soft", "start")
    if c.phone:
        part(c, left + 26, 316, "policy", 52)
        c.text(left + 64, 310, "The policy compares it", 16.5, 600, align="start")
        c.text(left + 64, 332, "with its two thresholds", 15, 500, "soft", "start")
    else:
        part(c, 370, 36, "policy", 52)
        c.text(408, 30, "The policy compares it", 16.5, 600, align="start")
        c.text(408, 52, "with its two thresholds", 15, 500, "soft", "start")
    x = at(score)
    c.box(x - 40, 88, 80, 38, "ink", 19)
    c.text(x, 114, "40%", 21, 700, "page")
    c.arrow((x, 128), (x, y - 32), color="ink", line=3)

    height, radius = 48, 24
    c.path(f"M{at(low) - 1.5} {y - radius}H{left + radius}A{radius} {radius} 0 0 0 {left + radius} {y + radius}H{at(low) - 1.5}Z", "approve")
    c.box(at(low) + 1.5, y - radius, at(high) - at(low) - 3, height, "analysts", 0)
    c.path(f"M{at(high) + 1.5} {y - radius}H{right - radius}A{radius} {radius} 0 0 1 {right - radius} {y + radius}H{at(high) + 1.5}Z", "block")
    payment(c, x, y, "on role", 26, "analysts")
    for p, words, align in ((low, "3.8%", "start"), (high, "57%", "middle")):
        c.line(at(p), y + 24, at(p), y + 38, "ink", 2)
        c.text(at(p) + (0 if align == "middle" else -4), y + 57, words, 16, 700, align=align)
    c.text(left, y - 36, "0%", 14.5, 500, "soft", "start")
    c.text(right, y - 36, "100%", 14.5, 500, "soft", "end")
    actions = (
        ("approve", "Approve", "Under 3.8%"),
        ("analysts", "Ask an analyst", "Between the two"),
        ("block", "Block", "Over 57%"),
    )
    if c.phone:
        for number, (role, name, when) in enumerate(actions):
            top = 364 + number * 60
            chosen = role == "analysts"
            c.box(16, top, 368, 52, f"{role} soft" if chosen else "card", 26, f"{role} line" if chosen else None, line=3)
            part(c, 42, top + 26, role, 38)
            c.text(72, top + 32, name, 17, 700 if chosen else 600, align="start")
            c.text(364, top + 32, when, 15, 500, "soft", "end")
        return
    for number, (role, name, when) in enumerate(actions):
        width = (190, 220, 190)[number]
        x = (24, 224, 454)[number]
        chosen = role == "analysts"
        c.box(x, 268, width - 8, 76, f"{role} soft" if chosen else "card", 38, f"{role} line" if chosen else None, line=3)
        part(c, x + 38, 306, role, 50)
        c.text(x + 72, 302, name, 16.5, 700 if chosen else 600, align="start")
        c.text(x + 72, 323, when, 14.5, 500, "soft", "start")


@figure(
    "reference-architecture",
    1000,
    716,
    "The complete path of a payment",
    """A payment enters from the left (step 1) and crosses the rules (2) and the model (3), which has a
    detector of strange cases next to it. The policy (4) opens three ways. Two of them are automatic,
    approve and block. The third one is the queue, which goes to the desk of the analysts (5). Cases from
    a bank, the police or a customer enter the queue too, with a random sample of the automatic
    decisions. The analyst approves or blocks. Everything ends in the record of the decision (6), where the
    truth arrives weeks later. Dashed lines leave the record and go back to the rules, as new rules, to
    the model, as labels, and to the policy, as thresholds.""",
    phone=(400, 1194),
)
def reference_architecture(c):
    if c.phone:
        return reference_architecture_phone(c)
    wide, line, y = 50, 6, 150
    a, b, p = 190, 352, 532
    back, desk = 842, 408

    # What the system learns goes back from the record
    for x, words, at, align in (
        (a, "new rules", a + 12, "start"),
        (b, "labels", b + 12, "start"),
        (p - 58, "thresholds", p - 70, "end"),
    ):
        c.arrow((x, 540), (x, y + 44), color="ink", line=2.6, dash="1 8")
        c.text(at, 330 if align == "start" else 284, words, 15.5, 600, align=align)

    # The queue, the way back from the desk, and the two automatic actions
    c.track((p, y), (p, desk), (640, desk), color="analysts line", width=wide, line=line, corner=60)
    c.track((back, desk), (back, 50), color="analysts line", width=wide, line=line)
    c.track((p, y), (p, 50), (1060, 50), color="block line", width=wide, line=line, corner=48)
    c.track((p, y), (1060, y), color="approve line", width=wide, line=line)
    c.track((b, y), (p, y), color="policy line", width=wide, line=line)
    c.track((a, y), (b, y), color="model line", width=wide, line=line)
    c.track((-60, y), (a, y), color="rules line", width=wide, line=line)
    payments(c, ((-60, y), (a, y)), (84, 114, 166, 196), "ink", 20)
    payments(c, ((a, y), (b, y)), (52, 80, 108), "ink", 20)
    payments(c, ((b, y), (p, y)), (54, 104), "ink", 20)
    payments(c, ((p, y), (1060, y)), (58, 86, 130, 176, 206, 262), "approve line", 20)
    payments(c, ((p, y), (p, 50), (1060, 50)), (62, 206), "block line", 20, 48)
    payments(c, ((p, y), (p, desk), (640, desk)), (64, 94, 124, 154, 184), "analysts line", 20, 60)
    payments(c, ((back, desk), (back, 50)), (118, 206), "analysts line", 20)
    for x, role in ((a, "rules"), (b, "model"), (p, "policy")):
        c.circle(x, y, 37, "page")
        part(c, x, y, role, 64)
    for height, role in ((50, "block"), (y, "approve")):
        c.circle(back, height, 15, "page", "analysts line", 6)
        part(c, 932, height, role, 40)
    c.text(932, y + 50, "Approve", 17, 700)
    c.text(932, 100, "Block", 17, 700)

    # The desk, and the other ways to enter the queue
    c.box(612, 312, 270, 178, "analysts soft", 22, "analysts line", line=4)
    for person, x in (("analyst", 662), ("analyst_blonde", 750), ("analyst_vest", 836)):
        c.picture(person, x, 388, 84)
    c.text(747, 468, "The desk", 18, 700)
    c.arrow((1000, 388), (892, 388), color="analysts line", line=3)
    c.paragraph(900, 414, ["Cases from a", "bank, the", "police or a", "customer"], 14.5, 1.3, color="soft")
    c.line(690, y + 34, 690, 210, "analysts line", 2.6, "1 8")
    c.arrow((690, 268), (690, 304), color="analysts line", line=2.6, dash="1 8")
    c.lines(690, 241, ["A random sample of", "the automatic ones"], 14.5, 1.3, color="soft")

    # The record
    c.box(24, 540, 540, 176, "card", 20)
    c.arrow((747, 494), (747, 628), (574, 628), color="ink", line=2.6, dash="1 8", corner=20)
    c.text(764, 548, "Her answer and her reasons", 15.5, 600, align="start")
    c.arrow((1000, 686), (574, 686), color="ink", line=2.6, dash="1 8")
    c.text(764, 672, "Complaints, weeks later", 15.5, 600, align="start")
    c.icon("database", 62, 582, 38, "ink", 1.6)
    c.text(92, 580, "The record of the decision", 21, 600, align="start", family="title")
    c.text(92, 603, "One id joins the four parts", 15, 500, "soft", "start")
    chips = (("Score", "model", "model"), ("Decision", "policy", "policy"), ("Review", "analysts", "analyst"), ("Truth", None, "weeks later"))
    for number, (name, role, whose) in enumerate(chips):
        x, fill, edge = 42 + 128 * number, f"{role} soft" if role else "node", f"{role} line" if role else "arrow"
        c.box(x, 634, 120, 60, fill, 12, edge, None if role else "4 6", 2.5)
        c.text(x + 60, 660, name, 16, 600)
        c.text(x + 60, 680, whose, 13.5, 500, "soft")

    step(c, 38, 86, 1, 28)
    c.paragraph(60, 81, ["A payment", "arrives"], 15.5, 1.25, weight=600)
    # The track of the blocked payments goes up from the policy, so its name is at the left
    for number, x, name, at, align in ((2, a, "Rules", a, "middle"), (3, b, "Model", b, "middle"), (4, p, "Policy", p - 42, "end")):
        step(c, x - 27, y - 27, number, 28)
        c.text(at, 92, name, 18, 700, align=align)
    step(c, 614, 314, 5, 32)
    step(c, 26, 542, 6, 32)


def reference_architecture_phone(c):
    wide, line, x = 48, 6, 60
    rules, model, policy = 150, 300, 450
    right = 330
    c.track((x, policy), (x, 760), color="analysts line", width=wide, line=line)
    c.track((x, policy), (right, policy), (right, 566), color="block line", width=wide, line=line, corner=48)
    c.track((x, policy), (190, policy), (190, 566), color="approve line", width=wide, line=line, corner=48)
    c.track((x, model), (x, policy), color="policy line", width=wide, line=line)
    c.track((x, rules), (x, model), color="model line", width=wide, line=line)
    c.track((x, -60), (x, rules), color="rules line", width=wide, line=line)
    payments(c, ((x, -60), (x, rules)), (76, 104, 158), "ink", 19)
    payments(c, ((x, rules), (x, model)), (54, 96), "ink", 19)
    payments(c, ((x, model), (x, policy)), (52, 78, 104), "ink", 19)
    payments(c, ((x, policy), (x, 760)), (56, 82, 108, 134, 160, 186), "analysts line", 19)
    payments(c, ((x, policy), (190, policy), (190, 566)), (56, 84, 180), "approve line", 19, 48)
    payments(c, ((x, policy), (right, policy), (right, 566)), (200, 330), "block line", 19, 48)
    for y, role in ((rules, "rules"), (model, "model"), (policy, "policy")):
        c.circle(x, y, 35, "page")
        part(c, x, y, role, 60)
    texts = (
        (1, 34, "A payment arrives", "It gets an id, and the rest of the story will carry it"),
        (2, rules - 8, "Rules", "They take the explicit cases"),
        (3, model - 8, "Model", "It gives a score, and a detector looks for strange cases"),
    )
    for number, y, title, words in texts:
        step(c, 116, y - 6, number, 26)
        c.text(138, y, title, 17, 700, align="start")
        c.wrapped(138, y + 22, words, 250, 15, 1.3, color="soft")
    step(c, 116, policy - 62, 4, 26)
    c.text(138, policy - 56, "Policy", 17, 700, align="start")
    c.text(196, policy - 56, "It chooses the action", 15, 500, "soft", "start")
    part(c, 190, 566, "approve", 38)
    part(c, right, 566, "block", 38)
    c.text(190, 612, "Approve", 16, 700)
    c.text(right, 612, "Block", 16, 700)
    c.text(100, 660, "The queue", 17, 700, align="start")
    c.wrapped(100, 682, "with a random sample of the automatic ones, and the cases of a bank, the police or a customer", 290, 15, 1.3, color="soft")
    c.box(16, 756, 368, 150, "analysts soft", 22, "analysts line", line=4)
    c.picture("analyst", 84, 832, 108)
    c.picture("analyst_blonde", 316, 832, 108)
    c.text(200, 812, "The desk", 18, 700)
    c.wrapped(200, 836, "She approves or blocks, and writes why", 116, 15, 1.3, align="middle", color="soft")
    step(c, 18, 760, 5, 30)
    c.arrow((200, 912), (200, 958), color="ink", line=2.6, dash="1 8")
    c.box(0, 966, 400, 160, "card", 20)
    c.icon("database", 34, 1006, 36, "ink", 1.6)
    c.text(62, 1004, "The record of the decision", 20, 600, align="start", family="title")
    c.text(62, 1027, "One id joins the four parts", 15, 500, "soft", "start")
    chips = (("Score", "model"), ("Decision", "policy"), ("Review", "analysts"), ("Truth", None))
    for number, (name, role) in enumerate(chips):
        left = 14 + number * 94
        c.box(left, 1050, 90, 58, f"{role} soft" if role else "node", 12, f"{role} line" if role else "arrow", None if role else "4 6", 2.5)
        c.text(left + 45, 1075, name, 15.5, 600)
        c.text(left + 45, 1094, {"model": "model", "policy": "policy", "analysts": "analyst", None: "weeks later"}[role], 13, 500, "soft")
    step(c, 6 + 12, 970, 6, 30)
    c.text(200, 1156, "It goes back to the start as new rules,", 15.5, 600)
    c.text(200, 1178, "labels and thresholds", 15.5, 600)


@figure(
    "two-doors",
    660,
    460,
    "Two reasons to ask an analyst: ambiguity and novelty",
    """A cloud of dots on two axes, one for each signal. The circles are good payments, and the filled
    dots are frauds. The two groups touch each other. A new payment falls where they mix, so half of its
    neighbors were frauds: it enters through the first door, ambiguity. Another new payment is far from
    all the dots, so the model has never seen anything like it: it enters through the second door,
    novelty. The payments are invented.""",
    phone=(400, 590),
)
def two_doors(c):
    right, bottom = (660, 420) if not c.phone else (400, 380)
    c.box(0, 0, right, bottom, "card", 18)
    chance = Random(12)
    scale = 1 if not c.phone else 0.86
    good, bad = (150 * scale, 268 * scale), (322 * scale, 236 * scale)
    doubt = (236 * scale, 252 * scale)
    strange = (580, 72) if not c.phone else (344, 60)
    placed = []

    def dot(x, y, fraud):
        placed.append((x, y))
        if fraud:
            c.circle(x, y, 5.5, "block line")
        else:
            c.circle(x, y, 5.2, "node", "arrow", 1.6)

    # The neighbors of the first payment: four of each kind
    for number in range(8):
        turn, far = number * pi / 4 + 0.3, (24, 32)[number % 3 == 0]
        dot(doubt[0] + far * cos(turn), doubt[1] + far * sin(turn), number in (0, 1, 4, 6))

    def scatter(center, spread, count, fraud):
        done = 0
        while done < count:
            x, y = chance.gauss(center[0], spread[0] * scale), chance.gauss(center[1], spread[1] * scale)
            near = min(hypot(x - u, y - v) for u, v in placed)
            if not (36 < x < 396 * scale and 48 < y < bottom - 42) or near < 13.5 * scale + 1:
                continue
            if hypot(x - doubt[0], y - doubt[1]) < 50 or hypot(x - strange[0], y - strange[1]) < 52:
                continue
            if not c.phone and 262 < x < 412 and abs(y - 296 + max(0, 312 - x) * 0.5) < 13:
                continue  # The arrow of the first door goes through here
            dot(x, y, fraud)
            done += 1

    scatter(good, (48, 66), 84, False)
    scatter(bad, (34, 62), 44, True)
    for x, y in (doubt, strange):
        c.circle(x, y, 42 if not c.phone else 40, None, "analysts line", 3, "2 7")
        payment(c, x, y, "analysts line", 24, "card")
    c.arrow((24, bottom - 22), (right - 24, bottom - 22), color="arrow", line=2)
    c.arrow((24, bottom - 22), (24, 24), color="arrow", line=2)
    c.text(right - 24, bottom - 34, "one signal", 14.5, 500, "soft", "end")
    c.text(36, 34, "another signal", 14.5, 500, "soft", "start")

    doors = (
        (doubt, "Ambiguity", "Half of its neighbors were frauds"),
        (strange, "Novelty", "Nothing in the past looks like it"),
    )
    if c.phone:
        for number, ((x, y), name, words) in enumerate(doors):
            top = 396 + number * 76
            c.box(0, top, 400, 66, "analysts soft", 33, "analysts line", line=3)
            c.circle(33, top + 33, 23, "analysts")
            c.icon("door-enter", 33, top + 33, 28, "on role", 1.9)
            c.text(68, top + 28, f"Door {number + 1}: {name.lower()}", 17, 700, align="start")
            c.text(68, top + 50, words, 15, 500, "soft", "start")
            step(c, x + (30, -30)[number], y - 30, number + 1, 24, "analysts line", "node")
        x, y = 0, 570
    else:
        for number, (left, top) in enumerate(((412, 262), (412, 128))):
            _, name, words = doors[number]
            c.box(left, top, 236, 76, "node", 18, "analysts line", line=3)
            c.circle(left + 34, top + 38, 23, "analysts")
            c.icon("door-enter", left + 34, top + 38, 28, "on role", 1.9)
            c.text(left + 68, top + 28, f"Door {number + 1}: {name.lower()}", 16.5, 700, align="start")
            c.wrapped(left + 68, top + 47, words, 164, 13.5, 1.2, color="soft")
        c.arrow((doubt[0] + 38, doubt[1] + 20), (324, 300), (404, 300), color="analysts line", line=3, corner=24)
        c.line(580, 114, 580, 128, "analysts line", 3)
        x, y = 0, 450
    c.circle(x + 8, y - 5, 5.2, "node", "arrow", 1.6)
    c.text(x + 20, y, "good" if c.phone else "a good payment", 14.5, 500, "soft", "start")
    shift = 78 if c.phone else 150
    c.circle(x + shift, y - 5, 5.5, "block line")
    c.text(x + shift + 12, y, "fraud" if c.phone else "a fraud", 14.5, 500, "soft", "start")
    shift = 154 if c.phone else 240
    payment(c, x + shift, y - 5, "analysts line", 16)
    c.text(x + shift + 14, y, "new" if c.phone else "a new payment", 14.5, 500, "soft", "start")
    invented(c, right, y, text="Invented payments")


RECORDS = (
    ("score", "Score", "the model", "model", (
        ("model", "card_payments"), ("version", "2026-12-01"), ("probability", "0.40"),
        ("novelty", "0.12"), ("signals", "new_device, hour"),
    )),
    ("decision", "Decision", "the policy", "policy", (
        ("action", "review"), ("reason", "ambiguous"), ("policy_version", "2026-12-15.2"),
        ("thresholds", "0.038, 0.569"), ("sample", "false"),
    )),
    ("review", "Review", "the analyst", "analysts", (
        ("outcome", "legitimate"), ("alert_was_right", "true"), ("reason_codes", "new_device, ..."),
        ("action", "approve"), ("closed_at", "08:12:55"),
    )),
    ("truth", "Truth", "outside", None, (
        ("source", "complaint, bank..."), ("known_at", "weeks later"), ("is_fraud", "true or false"),
    )),
)


@figure(
    "data-contract",
    1000,
    476,
    "Four records joined by the id of the decision",
    """Four labels hang from the same string, the decision d-000417. The model writes the score: its
    version, the probability 0.40, the novelty 0.12 and the signals. The policy writes the decision: the
    action, the reason, its version, the two thresholds, and if the case is part of the sample. The
    analyst writes the review: the outcome, if the alert was right, the reason codes, the action and the
    time. The fourth label has a dashed edge, because the truth arrives weeks later or never: where it
    comes from, when, and if it was a fraud.""",
    phone=(400, 1002),
)
def data_contract(c):
    if c.phone:
        c.line(30, 0, 30, 960, "ink", 4)
        c.box(56, 6, 196, 36, "ink", 18)
        c.text(154, 30, "d-000417", 16.5, 600, "page", family="code")
        top = 60
        for _, name, who, role, fields in RECORDS:
            height = 84 + 30 * len(fields)
            label_card(c, 8, top, 392, height, name, who, role, fields, 30, top + 38)
            top += height + 18
        return
    top, gap, middle = 34, 254, 119
    for number, (_, name, who, role, fields) in enumerate(RECORDS):
        with c.group(number * gap, top):
            label_card(c, 0, 0, 238, 412, name, who, role, (("decision_id", "d-000417"), *fields), middle, 30)
    # The string goes from one hole to the next one
    y = top + 30
    string = f"M-6 14Q{middle - 40} 10 {middle} {y}"
    for number in range(3):
        x = middle + number * gap
        string += f"C{x + 26} {y - 62} {x + gap - 26} {y - 62} {x + gap} {y}"
    c.path(string + f"Q{middle + 3 * gap + 40} 10 1006 14", None, "ink", 3.5)
    c.text(0, 470, "The four have the same decision_id, and one query joins them", 15, 500, "soft", "start")
    invented(c, 1000, 470, text="An invented payment")


def label_card(c, x, y, width, height, name, who, role, fields, hole_x, hole_y):
    """A label with a hole for the string."""
    edge = f"{role} line" if role else "arrow"
    c.box(x + 1.5, y, width - 3, height, f"{role} soft" if role else "card", 20, edge, None if role else "7 8", 3)
    c.circle(hole_x, hole_y, 10, "page", edge, 3)
    if c.phone:
        c.line(hole_x, hole_y - (62 if y > 80 else 98), hole_x, hole_y, "ink", 4)
    left = x + (58 if c.phone else 22)
    top = y + (36 if c.phone else 72)
    c.text(left, top, name, 23, 600, align="start", family="title")
    c.text(left, top + 22, f"Written by {who}" if role else f"It comes from {who}", 14.5, 500, "soft", "start")
    for number, (field, value) in enumerate(fields):
        if c.phone:
            row = top + 54 + number * 30
            c.text(left, row, field, 14, 500, "soft", "start", "code")
            c.text(x + width - 16, row, value, 14, 600, align="end", family="code")
        else:
            row = top + 54 + number * 47
            c.text(left, row, field, 13.5, 500, "soft", "start", "code")
            c.text(left, row + 19, value, 14.5, 600, align="start", family="code")


@figure(
    "late-score",
    1000,
    392,
    "A decision in 100 milliseconds, with the score on time and without it",
    """Two rows over a scale from 0 to 100 milliseconds. In the first one, the rules take 5 milliseconds,
    the model answers at 45, and the policy decides at 50 with its two thresholds. In the second one the
    model hasn't answered at 80 milliseconds, which is the deadline. The policy uses its plan B: up to
    50 dollars it approves, and over 50 dollars the payment waits for an analyst. The record says that
    the score was late. The times are invented.""",
    phone=(400, 612),
)
def late_score(c):
    left, right = (24, 640) if not c.phone else (12, 388)

    def at(time):
        return left + (right - left) * time / 100

    first, second, scale = (72, 220, 324) if not c.phone else (72, 304, 598)
    limit = scale if not c.phone else 356
    rows = (
        (first, "The score is on time", ((0, 5, "rules"), (5, 45, "model"), (45, 50, "policy"))),
        (second, "The score is late", ((0, 5, "rules"), (5, 80, "model"), (80, 85, "policy"))),
    )
    for y, title, bars in rows:
        c.text(left, y - 18, title, 21, 600, align="start", family="title")
        c.box(left, y, right - left, 46, "card", 12)
        for start, end, role in bars:
            late = role == "model" and end == 80
            c.box(
                at(start) + 1, y, at(end) - at(start) - 2, 46, f"{role} soft" if late else role, 9,
                f"{role} line" if late else None, "6 7" if late else None, 2.5,
            )
        end = bars[1][1]
        c.text(
            (at(5) + at(end)) / 2, y + 29, "the model" if end == 45 else "the model doesn't answer", 15.5, 600,
            "on role" if end == 45 else "ink",
        )
        c.text(left, y + 66, "rules, 5 ms", 14.5, 500, "soft", "start")
        payment(c, at(bars[2][1]) + 17, y + 23, "ink", 20, "card")
    c.text(at(47.5), first + 66, "policy, at 50 ms", 14.5, 500, "soft")
    c.text(at(82.5) + 6, second + 66, "plan B", 14.5, 600, "ink", "start") if not c.phone else None
    c.line(at(80), 40, at(80), limit, "page", 7)
    c.line(at(80), 40, at(80), limit, "block line", 2.5, "2 7")
    c.text(at(80), 26, "deadline: 80 ms", 15, 700, "block text")

    if c.phone:
        c.arrow((200, 152), (200, 172), color="ink", line=2.6)
        thresholds(c, 0, 180, 400)
        c.arrow((at(85), 356), (at(85), 384), color="ink", line=2.6)
        plan(c, 0, 392, 400)
    else:
        c.arrow((652, first + 23), (682, first + 23), color="ink", line=2.6)
        thresholds(c, 694, first - 12, 306)
        c.arrow((652, second + 23), (682, second + 23), color="ink", line=2.6)
        plan(c, 694, second - 48, 306)
    if c.phone:
        invented(c, 400, 604, text="Invented times")
        return
    c.line(left, scale, right, scale, "arrow", 2)
    for time in (0, 20, 40, 60, 80, 100):
        c.line(at(time), scale, at(time), scale + 7, "arrow", 2)
        align = {0: "start", 100: "end"}.get(time, "middle")
        c.text(at(time), scale + 27, f"{time} ms" if time == 100 else str(time), 14.5, 500, "soft", align)
    invented(c, 1000, 386, text="Invented times")


def thresholds(c, x, y, width):
    c.box(x, y, width, 70, "policy soft", 18, "policy line", line=3)
    part(c, x + 36, y + 35, "policy", 40)
    c.text(x + 68, y + 31, "The policy has the score", 16.5, 700, align="start")
    c.text(x + 68, y + 53, "It uses its two thresholds", 15, 500, "soft", "start")


def plan(c, x, y, width):
    c.box(x, y, width, 190, "policy soft", 18, "policy line", line=3)
    part(c, x + 36, y + 35, "policy", 40)
    c.text(x + 68, y + 31, "Plan B, without the score", 16.5, 700, align="start")
    c.text(x + 68, y + 53, "It looks at the amount", 15, 500, "soft", "start")
    for number, (role, title, words) in enumerate((("approve", "Up to $50,", "approve"), ("analysts", "Over $50,", "wait for an analyst"))):
        top = y + 92 + number * 38
        part(c, x + 36, top, role, 30)
        c.text(x + 68, top + 5, title, 15.5, 700, align="start")
        c.text(x + 68 + width_of(title, 15.5, 700) + 6, top + 5, words, 15.5, 500, "soft", "start")
    c.text(x + 22, y + 171, "The record says that it was late", 14.5, 500, "soft", "start")


def small_logo(name, draw, description):
    # The six have the same width, so the names of the companies start in the same place of the table
    figure(f"logo-{name}", 88, 40, description, description)(draw)


# The logos of Grab and Uber are their names. They need more width to have letters of the same size
for company, x, size in (("stripe", 18, 34), ("monzo", 18, 36), ("grab", 42, 84), ("uber", 42, 84)):
    small_logo(company, lambda c, logo=(company, x, 20, size): c.logo(*logo), f"Logo of {company.capitalize()}")
small_logo("card", lambda c: c.icon("credit-card", 18, 20, 38, line=1.7), "A payment card")
small_logo("bank", lambda c: c.icon("building-bank", 18, 20, 38, line=1.7), "A bank")
