"""
The invented company of the article, and the formulas that compute its numbers.

We chose the numbers of this company to explain the pattern, and they don't come from a real one. The
figures, the interactive chart and the text take their values from here.
"""

from dataclasses import dataclass, replace
from math import ceil, exp, factorial, log, sqrt
from statistics import NormalDist

from policy import Costs

NORMAL = NormalDist()

PAYMENTS = 20_000  # In a normal day
FRAUD_RATE = 1 / 1000
MODEL_AUC = 0.99
RULES_CATCH, RULES_BLOCK = 0.40, 0.001  # Share of the frauds, and share of the good customers

ANALYSTS = 3
HOURS = 6  # The rest of her day goes to meetings, reports and the cases that come back
MINUTES = 10  # With the evidence ready on the screen
WAGE = 30  # Dollars per hour

PERFECT = Costs(loss=200, friction=40, review=WAGE * MINUTES / 60)
COSTS = replace(PERFECT, missed=0.10, stopped=0.05)
# The people of the experiment of Jesus et al. (2021), when they had the data and the score (p. 6)
EXPERIMENT = replace(PERFECT, missed=1 - 0.3587, stopped=0.1574)


def odds(p):
    return log(p / (1 - p))


@dataclass(frozen=True)
class Day:
    """
    One day of payments with a model that separates the frauds with a given AUC.

    The model sees one number in each payment. It follows a normal distribution with center 0 in the
    good customers and center "distance" in the frauds. That is enough to compute the probability of
    fraud without errors, so the scores of this company are calibrated.
    """

    payments: int = PAYMENTS
    rate: float = FRAUD_RATE
    auc: float = MODEL_AUC

    @property
    def distance(self):
        return sqrt(2) * NORMAL.inv_cdf(self.auc)

    @property
    def frauds(self):
        return self.payments * self.rate

    def probability(self, seen):
        """The probability of fraud when the model sees this number."""
        return 1 / (1 + exp(-odds(self.rate) - self.distance * seen + self.distance**2 / 2))

    def above(self, p):
        """How many good customers and how many frauds have a probability higher than p."""
        if p <= 0:
            return self.payments - self.frauds, self.frauds
        if p >= 1:
            return 0.0, 0.0
        seen = (odds(p) - odds(self.rate) + self.distance**2 / 2) / self.distance
        good = (self.payments - self.frauds) * (1 - NORMAL.cdf(seen))
        return good, self.frauds * (1 - NORMAL.cdf(seen - self.distance))

    def between(self, low, high):
        (good, frauds), (good_above, frauds_above) = self.above(low), self.above(high)
        return good - good_above, frauds - frauds_above


@dataclass(frozen=True)
class Result:
    """What happened with the payments of a day, and what it cost."""

    blocked_good: float
    caught: float  # The frauds that we blocked without help
    reviewed_good: float
    reviewed_frauds: float
    frauds: float
    costs: Costs

    @property
    def reviews(self):
        return self.reviewed_good + self.reviewed_frauds

    @property
    def passed(self):
        """The frauds that nobody stopped, with the ones that the analysts approved by mistake."""
        automatic = self.frauds - self.caught - self.reviewed_frauds
        return automatic + self.reviewed_frauds * self.costs.missed

    @property
    def stopped(self):
        """The good customers that we blocked, with the ones that the analysts blocked by mistake."""
        return self.blocked_good + self.reviewed_good * self.costs.stopped

    @property
    def cost(self):
        losses = self.passed * self.costs.loss + self.stopped * self.costs.friction
        return losses + self.reviews * self.costs.review


def with_band(day, costs, low, high):
    """Approves below low, blocks above high, and sends the rest to the analysts."""
    return Result(*day.above(high), *day.between(low, high), day.frauds, costs)


def only_model(day, costs):
    cut = costs.cut_without_analyst()
    return with_band(day, costs, cut, cut)


def only_rules(day, costs):
    good, frauds = day.payments - day.frauds, day.frauds
    return Result(good * RULES_BLOCK, frauds * RULES_CATCH, 0, 0, frauds, costs)


def band_that_fits(day, costs, places):
    """
    The band with the most valuable cases, when there are more of them than places.

    It has the same formula, with a higher price for each review. That price is what we would save
    with one more place in the queue, plus the cost of the review.
    """
    if sum(day.between(*costs.band())) <= places:
        return costs.band(), costs.review
    cheap, expensive = costs.review, costs.friction
    for _ in range(60):  # Each step divides the error by two
        price = (cheap + expensive) / 2
        band = replace(costs, review=price).band()
        if band and sum(day.between(*band)) > places:
            cheap = price
        else:
            expensive = price
    return replace(costs, review=cheap).band(), cheap


def highest_scores(day, costs, places):
    """What happens if the analysts take the cases with the highest scores first."""
    low = costs.cut_without_analyst()
    top, bottom = 1.0, 0.0
    for _ in range(60):
        middle = (top + bottom) / 2
        if sum(day.above(middle)) > places:
            bottom = middle
        else:
            top = middle
    if top <= low:
        return with_band(day, costs, top, 1)
    # The queue ends before the cut, so the cases between the two are blocked without a review
    good, frauds = day.between(low, top)
    return Result(good, frauds, *day.above(top), day.frauds, costs)


def first_to_arrive(day, costs, places):
    """What happens if the analysts take the cases in order of arrival, until the day ends."""
    low, high = costs.band()
    cut = costs.cut_without_analyst()
    share = min(1, places / sum(day.between(low, high)))
    good, frauds = day.between(low, high)
    left_good, left_frauds = day.between(cut, high)  # Without a review, we block these
    blocked_good, caught = day.above(high)
    return Result(
        blocked_good + left_good * (1 - share),
        caught + left_frauds * (1 - share),
        good * share,
        frauds * share,
        day.frauds,
        costs,
    )


def places_in_queue(analysts=ANALYSTS, hours=HOURS, minutes=MINUTES):
    return analysts * hours * 60 // minutes


def wait(load, analysts=ANALYSTS, minutes=MINUTES):
    """
    The average minutes that a case waits for an analyst, with the formula of Erlang C.

    It assumes that the cases arrive at random moments and that some reviews are longer than others.
    load is the work that arrives, divided by the work that the team can do.
    """
    if load >= 1:
        return float("inf")
    work = analysts * load
    busy = work**analysts / factorial(analysts) / (1 - load)
    free = sum(work**k / factorial(k) for k in range(analysts))
    return busy / (free + busy) * minutes / (analysts * (1 - load))


def sample_without_errors(rate, trust=0.95):
    """
    How many cases we have to review, all of them correct, to say that less than this rate are errors.
    """
    return ceil(log(1 - trust) / log(1 - rate))


def margin(share, cases, trust=0.95):
    """How far the share that we measured can be from the real one."""
    return NORMAL.inv_cdf((1 + trust) / 2) * sqrt(share * (1 - share) / cases)


def alerts(payments=PAYMENTS, rate=FRAUD_RATE, right=0.99):
    """The frauds and the good customers that a detector marks, if it's right this share of the time."""
    frauds = payments * rate
    return frauds * right, (payments - frauds) * (1 - right)
