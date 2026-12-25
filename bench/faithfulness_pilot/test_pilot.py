"""python3 -m unittest bench/faithfulness_pilot/test_pilot.py  (invariants F1-F5 in build.py)"""
import json
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score  # noqa: E402

ITEMS, KEY = score.rows(HERE / "items.jsonl"), score.rows(HERE / "answers.jsonl")


class Pilot(unittest.TestCase):
    def test_files_are_fresh_from_the_sources(self):  # F1, F2
        self.assertEqual(subprocess.run([sys.executable, str(HERE / "build.py"), "--check"]).returncode, 0)

    def test_balanced_pairs_share_a_claim(self):  # F3
        claim = {i["id"]: i["claim"] for i in ITEMS}
        for pair in {k["pair"] for k in KEY}:
            two = [k for k in KEY if k["pair"] == pair]
            self.assertEqual(sorted(k["label"] for k in two), ["covers", "says_less"])
            self.assertEqual(len({claim[k["id"]] for k in two}), 1)

    def test_items_do_not_carry_the_answer(self):  # F4
        for i in ITEMS:
            self.assertEqual(set(i), {"id", "claim", "definitions", "statements"})
            text = i["definitions"] + i["statements"]
            for leak in ("sorry", "Repair", "/--", "--", "private", "lemma", "<=", "forall"):
                self.assertNotIn(leak, text, i["id"])
        for k in KEY:
            body = next(i["statements"] for i in ITEMS if i["id"] == k["id"])
            self.assertTrue(all(n not in body for n in k["theorems"]))
            self.assertEqual(body.count("theorem statement_"), len(k["theorems"]))

    def test_order_does_not_follow_the_label(self):  # F5
        self.assertEqual([i["id"] for i in ITEMS], sorted(i["id"] for i in ITEMS))
        self.assertGreater(len(Counter(k["label"] for k in KEY[:14])), 1)

    def test_scorer(self):
        full = [{"id": k["id"], "label": k["label"]} for k in KEY]
        self.assertEqual(score.score(full)["pairs"], 14)
        self.assertEqual(score.score(full[1:])["pairs"], 13)
        self.assertEqual(score.score([{**g, "label": "covers"} for g in full])["pairs"], 0)
        for bad in (full + full[:1], [{"id": "FI-0", "label": "covers"}]):
            with self.assertRaises(SystemExit):
                score.score(bad)


if __name__ == "__main__":
    unittest.main()
