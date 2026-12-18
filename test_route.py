import itertools
import json
import math
from pathlib import Path
import unittest

from route import plan, plan_hand


class RouteTests(unittest.TestCase):
    def test_two_independent_hands(self):
        data = json.loads(Path(__file__).with_name("phrase.json").read_text())
        result = plan(data)
        self.assertEqual([r["course"] for r in result["route"]], ["previous", "left-course", "A", "next"])
        self.assertEqual(result["travel_cm"], {"left": 5.0, "right": 28.0})
        self.assertEqual(result["total_cm"], 33)

    def test_nearest_next_strike_can_lose(self):
        rows = [{"near": (0, 1), "far": (3, 0)}, {"finish": (5, 0)}]
        self.assertEqual(plan_hand(rows, (0, 0)), (["far", "finish"], 5))

    def test_matches_exhaustive_measurement(self):
        rows = [{"A": (0, 2), "B": (3, 1)}, {"A": (2, 1), "C": (-2, 0)},
                {"A": (1, 3), "B": (4, -1)}, {"K": (4, 2)}]
        for start in (None, (2, 5)):
            distances = []
            for path in itertools.product(*rows):
                pts = [r[k] for r, k in zip(rows, path)]
                if start is not None:
                    pts.insert(0, start)
                distances.append(sum(math.dist(a, b) for a, b in zip(pts, pts[1:])))
            self.assertAlmostEqual(plan_hand(rows, start)[1], min(distances))
        self.assertEqual(plan_hand([], (1, 2)), ([], 0))
        self.assertEqual(plan_hand([{"B": (1, 0), "A": (-1, 0)}], (0, 0)), (["A"], 1))

    def test_bad_chart_or_unplayable_notes(self):
        base = {"courses": {"D4": {"A": [0, 0]}}, "phrase": [["left", "D4"]]}
        for changes in [{"courses": {"D4": {}}}, {"courses": {"D4": {"A": [0, float("nan")]}}},
                        {"start_cm": {"both": [0, 0]}}, {"phrase": [["both", "D4"]]},
                        {"phrase": []}, {"phrase": [["left", "D5"]]}]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                plan(dict(base, **changes))


if __name__ == "__main__":
    unittest.main()
