"""
Computes the numbers of the article about our invented company.

    python3 pattern/check_numbers.py           # looks for each sentence in the article
    python3 pattern/check_numbers.py --print   # prints each number with its sentence

If you change a cost in example.py, the first command tells you which sentences are wrong now.
"""

import re
import sys
from pathlib import Path

from example import (
    ANALYSTS,
    COSTS,
    EXPERIMENT,
    HOURS,
    MINUTES,
    PAYMENTS,
    PERFECT,
    WAGE,
    Day,
    alerts,
    band_that_fits,
    first_to_arrive,
    highest_scores,
    margin,
    only_model,
    only_rules,
    places_in_queue,
    sample_without_errors,
    wait,
    with_band,
)
from policy import with_amount

ARTICLE = Path(__file__).parents[1] / "communication" / "Quarto" / "technical_article.qmd"


def percent(value, decimals=0):
    return f"{100 * value:.{decimals}f}%"


def money(value):
    return f"${value:,.0f}"


def threshold(value):
    """The thresholds under 10% have a decimal when it isn't zero, so 3.8% doesn't become 4%."""
    return percent(value, 1) if value < 0.1 or round(1000 * value) % 10 == 5 else percent(value)


def sentences():
    """The fragments of the article that have a number that we computed."""
    day, places = Day(), places_in_queue()
    found, false = alerts()
    yield f"has also marked 1% of {PAYMENTS - day.frauds:,.0f} good customers, which is {false:.0f} people"
    yield f"The team receives {found + false:.0f} alerts, and only {found:.0f} of them are frauds"
    yield f"still need {(found + false) * MINUTES / 60:.0f} hours of work, and the team has {ANALYSTS * HOURS}"
    # Bolton and Hand use the same detector with the same share of frauds
    yield f"of every 100 payments that such a detector marks, about {100 * found / (found + false):.0f} are frauds"

    minute = PAYMENTS / 24 / 60
    yield (
        f"receives {minute:.0f} payments a minute, so ten minutes without scores are {10 * minute:.0f} cases, "
        f"and the team can review {places} in a whole day"
    )

    low, high = PERFECT.band()
    yield f"that is between {percent(low, 1)} and {percent(high, 1)}"
    cut = PERFECT.cut_without_analyst()
    yield f"and it's {percent(cut, 1)}"
    yield f"good in five of every {1 / cut:.0f} cases".replace(" 6 ", " six ")
    low, high = COSTS.band()
    yield f"the review is worth it between {percent(low, 1)} and {percent(high)}"
    exam = EXPERIMENT.band()
    yield f"the gray zone goes from {percent(exam[0], 1)} to {percent(exam[1], 1)}"
    yield (
        f"For a payment of $1,000 the gray zone starts at {percent(with_amount(COSTS, 1000).band()[0], 1)}, "
        f"and for one of $20 it starts at {percent(with_amount(COSTS, 20).band()[0])}"
    )
    yield f"Under {money(smallest_amount())} no review pays for itself"
    yield f"costs.band()                 # ({low:.3f}, {high:.3f})"
    yield f"costs.cut_without_analyst()  # {cut:.3f}"

    normal = with_band(day, COSTS, low, high)
    load = normal.reviews / places
    yield f"at ten minutes per case, can close {places} cases a day"
    yield f"In a normal day of our company, {normal.reviews:.0f} payments fall in the gray zone"
    yield f"The team is busy {percent(load)} of the time"
    yield f"a case waits {wait(load):.0f} minutes on average"
    yield f"At 90% it waits {wait(0.9):.0f} minutes, and at 95%, one hour"
    if round(wait(0.95) / 60) != 1 or not 5 <= 0.05 * places <= 6:
        raise ValueError("The sentence about 95% isn't true with these numbers")
    yield f"With the team busy 80% of the time the wait is {wait(0.8):.0f} minutes"

    sale = Day(payments=3 * PAYMENTS)
    band, price = band_that_fits(sale, COSTS, places)
    yield (
        f"Now {sum(sale.between(low, high)):.0f} cases fall in the gray zone, and there are {places} places"
    )
    yield f"that day costs {money(with_band(sale, COSTS, *band).cost)}"
    yield (
        f"take the highest scores first it costs {money(highest_scores(sale, COSTS, places).cost)}, "
        f"and in the order of arrival, {money(first_to_arrive(sale, COSTS, places).cost)}"
    )
    yield (
        f"a price of ${price:.2f} fills the {places} places exactly, with thresholds of "
        f"{percent(band[0], 1)} and {percent(band[1])}"
    )
    yield f"one more place that day would save ${price - COSTS.review:.2f}"

    blocked = normal.blocked_good + normal.caught
    approved_frauds = day.frauds - normal.caught - normal.reviewed_frauds
    approved = PAYMENTS - normal.reviews - blocked
    yield f"our policy closes {PAYMENTS - normal.reviews:,.0f} payments without them"
    yield f"Among the ones that it approves there are {approved_frauds:.0f} frauds"
    yield f"Among the {blocked:.0f} that it blocks there is {normal.blocked_good:.0f} good customer"
    yield f"To say that it's under 0.5% you need {sample_without_errors(0.005)} reviews"
    yield f"In our company the real share is {percent(approved_frauds / approved, 2)}"
    near = day.between(0.01, low)
    yield (
        f"The {sum(near):.0f} payments that are just under the threshold, between 1% and "
        f"{percent(low, 1)}, contain {percent(near[1] / approved_frauds)} of the frauds"
    )
    yield f"our team can review all of them in {blocked * MINUTES:.0f} minutes"
    error = margin(0.8, 100)
    yield f"the real share is between {percent(0.8 - error)} and {percent(0.8 + error)}"

    model = only_model(day, COSTS)
    saved = model.cost - normal.cost
    yield f"the frauds cost {money(day.frauds * COSTS.loss)}"
    rules = only_rules(day, COSTS)
    yield (
        f"Our rules catch {rules.caught:.0f} frauds and block {rules.blocked_good:.0f} good customers, "
        f"and the day costs {money(rules.cost)}"
    )
    yield f"with one threshold, costs {money(model.cost)}"
    yield f"The pattern costs {money(normal.cost)}"
    yield f"{PAYMENTS:,} reviews need {PAYMENTS * MINUTES / 60 / HOURS:.0f} analysts"
    yield f"The pattern saves {money(saved)} a day"
    shift = ANALYSTS * HOURS * WAGE
    yield f"the saving falls to {money(saved - shift + normal.reviews * COSTS.review)}"
    tired = only_model(day, EXPERIMENT).cost - with_band(day, EXPERIMENT, *exam).cost
    yield f"it would be {['zero', 'one', 'two', 'three', 'four'][round(tired)]} dollars"
    yield f"it costs {percent(saved / model.cost)} less than the model alone"
    limit = PERFECT.loss * PERFECT.friction / (PERFECT.loss + PERFECT.friction)
    yield f"is over $L F / (L + F)$, which is {money(limit)} in our company"
    yield f"In our company, 1 of every {normal.reviews / normal.reviewed_frauds:.0f} is a fraud"


def smallest_amount():
    """The amount of a payment where a review starts to pay for itself."""
    small, large = 1, 1000
    for _ in range(50):
        middle = (small + large) / 2
        if with_amount(COSTS, middle).band():
            large = middle
        else:
            small = middle
    return large


def plain(text):
    """The text in one line, because the article can have a line break in the middle of a sentence."""
    return re.sub(r"\s+", " ", re.sub(r"\[\^[\w-]+\]", "", text))


def main():
    if "--print" in sys.argv:
        for sentence in sentences():
            print(sentence)
        return
    article = plain(ARTICLE.read_text(encoding="utf8"))
    missing = [sentence for sentence in sentences() if plain(sentence) not in article]
    for sentence in missing:
        print("The article doesn't say:", sentence)
    if missing:
        sys.exit(1)
    print(f"The article has the {len(list(sentences()))} sentences with our numbers.")


if __name__ == "__main__":
    main()
