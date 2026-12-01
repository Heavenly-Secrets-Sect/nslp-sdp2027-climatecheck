import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from climatecheck.metrics import (bpref, claim_scores, end_to_end_macro_f1, evaluate_task1, macro_f1,
                                  recall_at_k)

NEI = "Not Enough Information"


class RecallTest(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(recall_at_k([1, 9, 2], {1, 2, 3, 4}, 2), 0.25)
        self.assertEqual(recall_at_k([1, 9, 2], {1, 2}, 10), 1.0)
        self.assertEqual(recall_at_k([], set(), 5), 0.0)


class BprefTest(unittest.TestCase):
    def test_perfect_and_empty(self):
        self.assertEqual(bpref([1, 2], {1, 2}), 1.0)
        self.assertEqual(bpref([8, 9], {1, 2}), 0.0)

    def test_penalty_for_nonrelevant_above(self):
        # R=2: relevant 1 at rank 2 (1 non-rel above): 1-1/2; relevant 2 at rank 3 (2 above): 1-2/2
        self.assertAlmostEqual(bpref([9, 1, 8, 2], {1, 2}), (0.5 + 0.0) / 2)

    def test_judged_nonrelevant_only(self):
        # unjudged doc 9 is skipped; judged nonrel 8 counts; min(R,N)=1
        self.assertAlmostEqual(bpref([9, 8, 1], {1, 2}, nonrelevant={8}), (1 - 1 / 1) / 2)
        self.assertAlmostEqual(bpref([9, 1], {1, 2}, nonrelevant={8}), 0.5)

    def test_depth(self):
        self.assertEqual(bpref([8, 9, 1], {1}, depth=2), 0.0)


class ClaimScoresTest(unittest.TestCase):
    def test_ideal_is_one_even_with_many_gold(self):
        gold = set(range(20))
        s = claim_scores(list(range(10)), gold)
        for m in ("recall@2", "recall@5", "recall@10", "bpref", "avg"):
            self.assertAlmostEqual(s[m], 1.0)

    def test_partial(self):
        s = claim_scores([7, 1, 2, 8, 9], {1, 2, 3})
        self.assertAlmostEqual(s["recall@2"], (1 / 3) / (2 / 3))
        self.assertAlmostEqual(s["recall@5"], 2 / 3)
        self.assertAlmostEqual(s["recall@10"], 2 / 3)
        self.assertAlmostEqual(s["bpref"], ((1 - 1 / 3) + (1 - 1 / 3)) / 3)
        self.assertAlmostEqual(s["avg"], sum(s[m] for m in ("recall@2", "recall@5", "recall@10", "bpref")) / 4)

    def test_evaluate_missing_claim_scores_zero(self):
        qr = {"a": {1: "Supports"}, "b": {2: NEI}}
        r = evaluate_task1({"a": [1]}, qr)
        self.assertAlmostEqual(r["recall@10"], 0.5)


class Task2Test(unittest.TestCase):
    def test_macro_f1(self):
        self.assertEqual(macro_f1(["Supports", "Refutes", NEI], ["Supports", "Refutes", NEI]), 1.0)
        self.assertAlmostEqual(macro_f1(["Supports", "Supports"], [NEI, NEI]), 0.0)

    def test_end_to_end_unretrieved_is_nei(self):
        qr = {"a": {1: "Supports", 2: NEI}}
        self.assertAlmostEqual(end_to_end_macro_f1(qr, {"a": {1: "Supports"}}), 2 / 3)  # S=1, R=0, NEI=1
        self.assertAlmostEqual(end_to_end_macro_f1(qr, {}), (0 + 0 + 2 * 1 / (2 * 1 + 1)) / 3)


if __name__ == "__main__":
    unittest.main()
