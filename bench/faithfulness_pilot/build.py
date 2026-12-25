#!/usr/bin/env python3
"""Build items.jsonl from pairs.json, the sealed claim inventories, the certified sources and repairs/.

    python3 bench/faithfulness_pilot/build.py [--check]

Invariants:
  F1  Each claim is copied word for word from the run's SEALED_CLAIM_INVENTORY.json.
  F2  Each statement and definition is copied from the certified source or the repair file. Comments and
      proofs are removed, theorem names are replaced and ASCII notation (`forall`, `<=`, `Real`) is written
      in symbols on both sides, so a name or a style cannot give the answer away.
  F3  Every pair has one item of each label with the same claim, so the set is balanced and always
      answering the same thing scores zero pairs.
  F4  An item never holds its label, pair, gap, credit or source: those are in answers.jsonl.
  F5  Item ids and order do not follow the label.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "repairs"))
from two_kernel_check import IMPORT, proof_start  # noqa: E402

DECL = re.compile(r"^(?:@\[[^\]]*\]\s*)?(?:noncomputable )?(def|abbrev|structure|theorem|lemma) (\S+)", re.M)
STOP = re.compile(r"^(?:@\[|(?:private |protected )?(?:noncomputable )?(?:def|abbrev|structure|theorem|lemma|instance|section)\b|namespace|end\b|open|variable|omit|set_option|/-)", re.M)


SYMBOLS = [(r"\bforall\b", "∀"), (r"\bReal\b(?!\.)", "ℝ"), (r"\bNat\b(?!\.)", "ℕ"), (r"->", "→"), (r"<=", "≤"), (r">=", "≥"),
           (r"!=", "≠"), (r"/\\", "∧")]


def symbols(t: str) -> str:
    for a, b in SYMBOLS:
        t = re.sub(a, b, t)
    return t


def strip_comments(t: str) -> str:
    return re.sub(r"--[^\n]*", "", re.sub(r"/-.*?-/", "", t, flags=re.S))


def decls(text: str) -> tuple[dict[str, str], dict[str, str]]:
    text = strip_comments(text)
    defs, thms = {}, {}
    for m in DECL.finditer(text):
        kind, name = m.groups()
        if kind in ("theorem", "lemma"):
            try:
                thms[name] = text[m.start():proof_start(text, m.start())].rstrip()
            except SystemExit:
                continue
        else:
            nxt = STOP.search(text, m.end())
            defs[name] = re.sub(r"\n\s*\n", "\n", text[m.start(): nxt.start() if nxt else len(text)]).rstrip()
    return defs, thms


def needed(defs: dict[str, str], seed: str) -> list[str]:
    keep, todo = set(), [seed]
    while todo:
        t = todo.pop()
        for n in defs:
            if n not in keep and re.search(rf"(?<![\w']){re.escape(n)}(?![\w'])", t):
                keep.add(n)
                todo.append(defs[n])
    return [n for n in defs if n in keep]


def claim(run: int, cid: str) -> str:
    inv = json.loads((ROOT / f"certificates/Run-{run}/SEALED_CLAIM_INVENTORY.json").read_text(encoding="utf-8"))
    return next(c["claim"] for c in inv["claims"] if c.get("id", c.get("claim_id")) == cid)


def build() -> tuple[str, str]:
    items, answers = [], []
    for p in json.loads((HERE / "pairs.json").read_text(encoding="utf-8")):
        repair = (ROOT / f"repairs/Run{p['run']}.lean").read_text(encoding="utf-8")
        certified = "\n".join((ROOT / "certificates" / r / f"{m}.lean").read_text(encoding="utf-8") for r, m in IMPORT.findall(repair))
        cd, ct = decls(certified)
        rd, rt = decls(repair)
        defs, thms = {**cd, **rd}, {**ct, **rt}
        for side, label in (("before", "says_less"), ("after", "covers")):
            stated = []
            for i, n in enumerate(p[side], 1):
                stated.append(re.sub(rf"^(theorem|lemma) {re.escape(n)}", f"theorem statement_{i}", thms[n]))
            body = "\n\n".join(stated)
            names = needed(cd if side == "before" else defs, body)
            iid = "FI-" + hashlib.sha256(f"{p['id']}|{side}|viridis-faithfulness-pilot".encode()).hexdigest()[:8]
            items.append({"id": iid, "claim": claim(p["run"], p["claim_id"]),
                          "definitions": symbols("\n\n".join(defs[n] for n in names)), "statements": symbols(body)})
            answers.append({"id": iid, "pair": p["id"], "label": label, "run": f"Run-{p['run']}", "claim_id": p["claim_id"],
                            "theorems": p[side], "gap": p["gap"] if side == "before" else None,
                            "missing": p["missing"] if side == "before" else None, "reports": p["issues"], "credit": p["credit"]})
    items.sort(key=lambda x: x["id"])
    answers.sort(key=lambda x: x["id"])
    dump = lambda rows: "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)  # noqa: E731
    return dump(items), dump(answers)


def main() -> int:
    items, answers = build()
    if "--check" in sys.argv:
        ok = all((HERE / f).read_text(encoding="utf-8") == t for f, t in (("items.jsonl", items), ("answers.jsonl", answers)))
        print("fresh" if ok else "stale: run build.py")
        return 0 if ok else 1
    (HERE / "items.jsonl").write_text(items, encoding="utf-8")
    (HERE / "answers.jsonl").write_text(answers, encoding="utf-8")
    print(f"{items.count(chr(10))} items")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
