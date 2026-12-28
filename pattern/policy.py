"""
The policy of the pattern: what we do with a payment after the model gives its probability of fraud.

This file only needs Python, so you can copy it to your project and change the costs. The section
"Choosing the thresholds" of the article explains where the formulas come from:
https://jospablo777.github.io/fraud_ml_design_pattern/technical_article.html#sec-thresholds
"""

import random
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Costs:
    """What each error costs, in the currency of your company."""

    loss: float  # L: we approve a fraud
    friction: float  # F: we block a good customer
    review: float  # R: an analyst spends time on the case
    missed: float = 0.0  # m: share of the frauds that the analyst approves by mistake
    stopped: float = 0.0  # f: share of the good customers that she blocks by mistake

    def approve(self, p):
        return p * self.loss

    def block(self, p):
        return (1 - p) * self.friction

    def ask_analyst(self, p):
        mistakes = p * self.missed * self.loss + (1 - p) * self.stopped * self.friction
        return self.review + mistakes

    def without_analyst(self, p):
        """The cheapest thing that we can do alone."""
        return min(self.approve(p), self.block(p))

    def value_of_review(self, p):
        """What the company saves if an analyst looks at this case. Below zero, she loses her time."""
        return self.without_analyst(p) - self.ask_analyst(p)

    def cut_without_analyst(self):
        """From this probability, blocking is cheaper than approving."""
        return self.friction / (self.friction + self.loss)

    def band(self):
        """
        The probabilities where a review costs less than the other two actions. It returns None when
        there aren't any, and then this pattern isn't for you: use the cut of the function above.
        """
        errors = self.stopped * self.friction
        low = (self.review + errors) / (self.loss * (1 - self.missed) + errors)
        saved = self.friction * (1 - self.stopped)
        missed = self.missed * self.loss
        high = (saved - self.review) / (saved + missed)
        return (low, high) if low < high else None


@dataclass(frozen=True)
class Decision:
    action: str  # approve, review or block
    reason: str  # Which part of the policy chose the action


def decide(p, costs, novelty=0.0, amount=0.0, *, known=0.99, amount_without_score=50.0):
    """
    Chooses the action for one payment. p is None when the score didn't arrive on time.

    novelty says how different this payment is from the ones that the model learned from, between 0
    and 1. We look at it before the score, because a model can be very sure about something that it
    has never seen.
    """
    if p is None:
        # We can't send all of these to the analysts: ten minutes without scores would fill their day
        small = amount <= amount_without_score
        return Decision("approve" if small else "review", "score is late")
    if novelty > known:
        return Decision("review", "new kind of case")
    band = costs.band()
    if band is None:
        action = "approve" if p < costs.cut_without_analyst() else "block"
        return Decision(action, "review costs more than it saves")
    low, high = band
    if p < low:
        return Decision("approve", "low risk")
    if p > high:
        return Decision("block", "high risk")
    return Decision("review", "ambiguous")


def fill_queue(cases, places, costs):
    """
    Splits the cases when there are more of them than places in the queue. cases is a list with the
    probability of each one.

    It returns the positions of the cases that go to the analysts, the most valuable first, and a
    dictionary with the action for the rest. If you sort by the score instead, the first places go to
    cases that you could have blocked without help.
    """
    order = sorted(range(len(cases)), key=lambda i: costs.value_of_review(cases[i]), reverse=True)
    worth_it = [i for i in order if costs.value_of_review(cases[i]) > 0]
    chosen = worth_it[:places]
    cut = costs.cut_without_analyst()
    rest = {i: "approve" if cases[i] < cut else "block" for i in set(order) - set(chosen)}
    return chosen, rest


def pick_sample(action, shares, generator=random):
    """
    Says if an automatic case goes to the sample that an analyst reviews, and with which probability
    we picked it. shares is something like {"approve": 0.002, "block": 0.10}.

    Save the probability with the decision. Without it, you can't tell later how many errors there are
    among all the payments, because the sample has more blocks than approvals.
    """
    share = shares.get(action, 0.0)
    return generator.random() < share, share


def with_amount(costs, amount):
    """The costs of one payment. When we approve a fraud, we lose its amount."""
    return replace(costs, loss=amount)
