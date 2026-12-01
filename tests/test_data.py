import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from climatecheck.bm25 import BM25, top_k
from climatecheck.data import claim_groups, grouped_folds

QR = {"c1": {1: "x", 2: "x"}, "c2": {2: "x"}, "c3": {3: "x"}, "c4": {4: "x"}, "c5": {5: "x"}, "c6": {3: "x"}}


class FoldTest(unittest.TestCase):
    def test_groups_merge_shared_gold(self):
        self.assertEqual(sorted(map(sorted, claim_groups(QR))), [["c1", "c2"], ["c3", "c6"], ["c4"], ["c5"]])

    def test_share_gold_keeps_groups_together(self):
        f = grouped_folds(QR, 2, seed=1, share_gold=True)
        self.assertEqual(f["c1"], f["c2"])
        self.assertEqual(f["c3"], f["c6"])

    def test_deterministic_and_covering(self):
        self.assertEqual(grouped_folds(QR, 3, 5), grouped_folds(QR, 3, 5))
        self.assertEqual(set(grouped_folds(QR, 3, 5).values()), {0, 1, 2})


class BM25Test(unittest.TestCase):
    def test_ranking_and_oov(self):
        bm = BM25(["climate change policy", "football match result", "climate"])
        s = bm.scores("climate policy")
        self.assertEqual(top_k(s, 1)[0], 0)
        self.assertEqual(float(bm.scores("مناخ").sum()), 0.0)
        self.assertEqual(list(top_k(s, 2, allowed=[1, 2])), [2, 1])


if __name__ == "__main__":
    unittest.main()
