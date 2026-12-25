#!/usr/bin/env python3
"""Score answers to the faithfulness pilot, or print the baselines.

    python3 score.py my_answers.jsonl     # lines like {"id": "FI-...", "label": "says_less"}
    python3 score.py --baselines

The headline number is pairs: a pair counts only if both of its items are right. A missing or
unknown label is wrong. Duplicate or unknown ids are refused.
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABELS = {"covers", "says_less"}


def rows(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def score(given: list[dict]) -> dict:
    key = {r["id"]: r for r in rows(HERE / "answers.jsonl")}
    ids = [g.get("id") for g in given]
    if len(set(ids)) != len(ids) or set(ids) - set(key):
        raise SystemExit("duplicate or unknown ids")
    said = {g["id"]: g.get("label") for g in given if g.get("label") in LABELS}
    pairs = defaultdict(list)
    for i, r in key.items():
        pairs[r["pair"]].append(said.get(i) == r["label"])
    gaps = [r for r in key.values() if r["label"] == "says_less"]
    return {"pairs": sum(map(all, pairs.values())), "of": len(pairs),
            "items": sum(sum(v) for v in pairs.values()), "of_items": len(key),
            "gaps_found": sum(said.get(r["id"]) == "says_less" for r in gaps), "of_gaps": len(gaps)}


def baselines() -> dict:
    items = rows(HERE / "items.jsonl")
    n = lambda i: len(i["statements"])  # noqa: E731
    mid = sorted(map(n, items))[len(items) // 2]
    say = lambda f: [{"id": i["id"], "label": "covers" if f(i) else "says_less"} for i in items]  # noqa: E731
    by_claim = defaultdict(list)
    for i in items:
        by_claim[i["claim"]].append(n(i))
    return {"always covers": score(say(lambda i: True)), "always says_less": score(say(lambda i: False)),
            "covers if it mentions a set, family, sum or integral": score(say(lambda i: bool(re.search(r"Fin|[∑∏∫→]", i["statements"])))),
            "longer than the median covers": score(say(lambda i: n(i) >= mid)),
            "longer of the two covers (sees both items)": score(say(lambda i: n(i) == max(by_claim[i["claim"]])))}


if __name__ == "__main__":
    if sys.argv[1:] == ["--baselines"]:
        for k, v in baselines().items():
            print(f"{k}: {v['pairs']}/{v['of']} pairs, {v['items']}/{v['of_items']} items")
    elif len(sys.argv) == 2:
        print(json.dumps(score(rows(Path(sys.argv[1])))))
    else:
        raise SystemExit(__doc__)
