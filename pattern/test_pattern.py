# /// script
# requires-python = ">=3.12"
# dependencies = ["jsonschema[format]==4.26.0"]
# ///
"""
Tests of the policy, of the numbers of the article and of the data contract.

    uv run pattern/test_pattern.py
"""

import json
import random
import re
import shutil
import subprocess
import unittest
from heapq import heappop, heappush
from pathlib import Path
from statistics import NormalDist

from check_numbers import ARTICLE
from example import (
    ANALYSTS,
    COSTS,
    EXPERIMENT,
    MINUTES,
    PERFECT,
    Day,
    band_that_fits,
    highest_scores,
    only_model,
    places_in_queue,
    wait,
    with_band,
)
from jsonschema import Draft202012Validator, ValidationError
from policy import Costs, decide, fill_queue, pick_sample

CONTRACT = Path(__file__).parent / "contract"
SLIDERS = Path(__file__).parents[1] / "communication" / "Quarto" / "interactive" / "thresholds.js"


def cheapest(costs, p):
    options = {"approve": costs.approve(p), "review": costs.ask_analyst(p), "block": costs.block(p)}
    return min(options, key=options.get)


class Thresholds(unittest.TestCase):
    def test_the_band_is_where_the_review_is_the_cheapest(self):
        # We try 10,000 probabilities, without the formula
        for costs in (PERFECT, COSTS, EXPERIMENT):
            low, high = costs.band()
            for step in range(1, 10_000):
                p = step / 10_000
                if min(abs(p - low), abs(p - high)) < 1e-9:
                    continue  # In the threshold itself the two actions cost the same
                expected = "approve" if p < low else "block" if p > high else "review"
                self.assertEqual(cheapest(costs, p), expected, f"p = {p}")

    def test_without_a_band_the_review_is_never_the_cheapest(self):
        costs = Costs(loss=5, friction=40, review=5)
        self.assertIsNone(costs.band())
        self.assertNotIn("review", {cheapest(costs, step / 1000) for step in range(1001)})
        self.assertEqual(decide(0.5, costs).action, "approve")
        self.assertEqual(decide(0.95, costs).action, "block")

    def test_the_decision_follows_the_band(self):
        actions = [decide(p, COSTS).action for p in (0.01, 0.4, 0.9)]
        self.assertEqual(actions, ["approve", "review", "block"])

    def test_a_strange_payment_goes_to_a_person_with_any_score(self):
        self.assertEqual(decide(0.01, COSTS, novelty=0.999).reason, "new kind of case")

    def test_without_a_score_the_amount_decides(self):
        self.assertEqual(decide(None, COSTS, amount=20).action, "approve")
        self.assertEqual(decide(None, COSTS, amount=900).action, "review")


class OneDay(unittest.TestCase):
    """The day of the invented company, payment by payment, against the formulas."""

    @classmethod
    def setUpClass(cls):
        cls.day = day = Day()
        # 200,000 payments of each kind, evenly spaced, and each one counts as a part of a payment.
        # With random payments, the few frauds of a day would move the cost by 5%.
        cls.payments, steps = [], 200_000
        for fraud, total in ((True, day.frauds), (False, day.payments - day.frauds)):
            seen = NormalDist(day.distance if fraud else 0, 1)
            for step in range(steps):
                p = day.probability(seen.inv_cdf((step + 0.5) / steps))
                cls.payments.append((p, fraud, total / steps))

    def test_the_scores_are_calibrated(self):
        for low, high in ((0.01, 0.02), (0.1, 0.2), (0.3, 0.5), (0.6, 0.9)):
            group = [payment for payment in self.payments if low < payment[0] < high]
            total = sum(weight for _, _, weight in group)
            real = sum(weight for _, fraud, weight in group if fraud) / total
            promised = sum(p * weight for p, _, weight in group) / total
            self.assertAlmostEqual(real / promised, 1, delta=0.01)

    def test_the_cost_of_the_day(self):
        for costs in (PERFECT, COSTS, EXPERIMENT):
            low, high = costs.band()
            cost = 0
            for p, fraud, weight in self.payments:
                if p < low:
                    cost += weight * costs.loss * fraud
                elif p > high:
                    cost += weight * costs.friction * (not fraud)
                else:
                    error = costs.missed * costs.loss if fraud else costs.stopped * costs.friction
                    cost += weight * (costs.review + error)
            formula = with_band(self.day, costs, low, high).cost
            self.assertAlmostEqual(cost / formula, 1, delta=0.002)

    def test_the_cost_of_the_model_alone(self):
        cut = COSTS.cut_without_analyst()
        cost = 0
        for p, fraud, weight in self.payments:
            if (p < cut) == fraud:  # An error: we approve a fraud, or we block a good customer
                cost += weight * (COSTS.loss if fraud else COSTS.friction)
        self.assertAlmostEqual(cost / only_model(self.day, COSTS).cost, 1, delta=0.002)


class FullQueue(unittest.TestCase):
    def test_the_narrow_band_has_the_most_valuable_cases(self):
        sale, places = Day(payments=60_000), places_in_queue()
        band, price = band_that_fits(sale, COSTS, places)
        self.assertAlmostEqual(sum(sale.between(*band)), places, delta=0.01)
        # At both ends of the band, the value of a review is the same, and it's the extra price
        for p in band:
            self.assertAlmostEqual(COSTS.value_of_review(p), price - COSTS.review, places=6)

    def test_sorting_by_value_costs_less_than_sorting_by_score(self):
        sale, places = Day(payments=60_000), places_in_queue()
        by_value = with_band(sale, COSTS, *band_that_fits(sale, COSTS, places)[0]).cost
        self.assertLess(by_value, highest_scores(sale, COSTS, places).cost)

    def test_the_list_gives_the_same_answer_as_the_narrow_band(self):
        generator = random.Random(3)
        cases = [generator.uniform(*COSTS.band()) for _ in range(191)]
        chosen, rest = fill_queue(cases, 108, COSTS)
        self.assertEqual((len(chosen), len(rest)), (108, 83))
        worst = min(COSTS.value_of_review(cases[i]) for i in chosen)
        self.assertTrue(all(COSTS.value_of_review(cases[i]) <= worst for i in rest))
        self.assertTrue(all((cases[i] < COSTS.cut_without_analyst()) == (rest[i] == "approve") for i in rest))


class Waiting(unittest.TestCase):
    def test_the_formula_of_the_wait(self):
        # A team that works without stopping, with cases that arrive at random moments
        generator = random.Random(11)
        for load in (0.59, 0.8, 0.9):
            now, total, free_at = 0, 0, [0] * ANALYSTS
            cases = 600_000
            for _ in range(cases):
                now += generator.expovariate(load * ANALYSTS / MINUTES)
                start = max(now, heappop(free_at))
                heappush(free_at, start + generator.expovariate(1 / MINUTES))
                total += start - now
            self.assertAlmostEqual(total / cases / wait(load), 1, delta=0.08)


class Sample(unittest.TestCase):
    def test_the_sample_keeps_its_probability(self):
        generator = random.Random(5)
        picks = [pick_sample("block", {"block": 0.1}, generator) for _ in range(20_000)]
        self.assertAlmostEqual(sum(picked for picked, _ in picks) / len(picks), 0.1, delta=0.01)
        self.assertEqual({share for _, share in picks}, {0.1})
        self.assertEqual(pick_sample("review", {"block": 0.1}), (False, 0.0))


class Contract(unittest.TestCase):
    def test_the_examples_follow_their_schemas(self):
        names = [path.name.split(".")[0] for path in CONTRACT.glob("*.schema.json")]
        self.assertEqual(sorted(names), ["decision", "review", "score", "truth"])
        for name in names:
            schema = json.loads((CONTRACT / f"{name}.schema.json").read_text(encoding="utf8"))
            example = json.loads((CONTRACT / "examples" / f"{name}.json").read_text(encoding="utf8"))
            Draft202012Validator.check_schema(schema)
            validator = Draft202012Validator(
                schema, format_checker=Draft202012Validator.FORMAT_CHECKER
            )
            validator.validate(example)
            with self.assertRaises(ValidationError):
                validator.validate({**example, "decision_id": None})

    def test_the_article_shows_the_same_review(self):
        article = ARTICLE.read_text(encoding="utf8")
        block = re.search(r"```json\n(.*?)```", article, re.S).group(1)
        example = (CONTRACT / "examples" / "review.json").read_text(encoding="utf8")
        self.assertEqual(json.loads(block), json.loads(example))


@unittest.skipUnless(shutil.which("node") and SLIDERS.exists(), "It needs Node.js")
class Sliders(unittest.TestCase):
    def test_the_page_uses_the_same_formulas(self):
        program = f"import({json.dumps(SLIDERS.as_uri())}).then(m => console.log(JSON.stringify(cases.map(m.band))))"
        cases = [
            {"loss": loss, "friction": friction, "review": review, "missed": missed, "stopped": stopped}
            for loss in (20, 200, 1000)
            for friction in (10, 40, 200)
            for review in (1, 5, 30)
            for missed, stopped in ((0, 0), (0.1, 0.05), (0.64, 0.16))
        ]
        answer = subprocess.run(
            ["node", "-e", f"const cases = {json.dumps(cases)}; {program}"],
            capture_output=True,
            text=True,
            check=True,
        )
        for case, band in zip(cases, json.loads(answer.stdout), strict=True):
            expected = Costs(**case).band()
            if expected is None:
                self.assertIsNone(band)
            else:
                for one, other in zip(expected, band, strict=True):
                    self.assertAlmostEqual(one, other, places=9)


if __name__ == "__main__":
    unittest.main()
