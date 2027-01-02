"""Every research result that passes the gates is a node of the OS (owner decision 2026-12-30/31, docs/nodes/README.md).

Three kinds:

* ``decision``        a kernel in ``os/core.json`` ``function_order``: it answers a question someone has to decide.
* ``building_block``  a proven statement with no decision of its own (ledger class C). Its sealed Lean statement
                      and checked proof are pinned so other work can build on it. It is not a service.
* ``evidence``        one test of a claim on data, passed or failed, attached to the decision nodes whose
                      assumptions it bears on.

``os/evidence.json`` is a copy of what the certified index of jdhart81/viridis-research says about each statement's
assumptions and each test. Nothing in it is written by hand. ``register`` joins it to the canon's own files when it
is read, so a kernel that enters, goes live or is rolled back needs no edit here.

Invariants (tests/test_os_nodes.py)
  N1  Nothing is dropped: every PROVEN statement in the snapshot is in exactly one place (a decision node, a
      building block, waiting, or held), and every test is an evidence node.
  N2  ``os/evidence.json`` equals ``snapshot(index)``; ``--check --index`` fails otherwise.
  N3  A node's assumption label comes from the index's own evidence value for each assumption. One contradicted
      assumption outranks any number of supported ones, an assumption with only unclear tests stays untested, and a
      supported label says how many other tests were unclear.
  N4  A label never validates a kernel. ``empirical_validation`` is not read, written or implied here: a supported
      assumption held in the data it was tested on, and nowhere else is claimed.
      An assumption review still under way reads NOT_REVIEWED, never "no open assumptions".
  N5  A held or waiting statement is listed with its reason and is never a node.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

SNAPSHOT_PATH = "os/evidence.json"
SNAPSHOT_SCHEMA = "viridis-os-evidence-1"
REGISTER_SCHEMA = "viridis-os-nodes-1"
SOURCE = "jdhart81/viridis-research index/certified.json"

OUTCOMES = {
    "SUPPORTED": "the test supported the assumption",
    "CONTRADICTED": "the test contradicted the assumption",
    "INCONCLUSIVE": "the test gave no clear answer",
    "REPRODUCED": "an earlier result was reproduced",
}
LABELS = {
    "NO_OPEN_ASSUMPTIONS": "Proved, with no assumption about the world left open by the review.",
    "ASSUMPTION_CONTRADICTED": "At least one assumption failed a test on real data.",
    "ASSUMPTIONS_SUPPORTED": "Every assumption held up in a test on real data. That covers the data tested, not every site.",
    "PARTLY_SUPPORTED": "Some assumptions held up in a test on real data; the others are untested.",
    "UNTESTED": "Its assumptions have not had a clear test on real data.",
    "NOT_REVIEWED": "Its assumptions are not in the research record's review.",
}
PENDING = "UNCLASSIFIED"  # the index writes this word, not a list, until a statement's second premise review agrees
BOUNDARY = ("A node's calculation is checked. A label about its assumptions covers the data they were tested on and "
            "is not field validation of the kernel.")


class NodeError(ValueError):
    pass


def _read(root: Path, rel: str) -> Any:
    return json.loads((root / rel).read_text(encoding="utf-8"))


def _dump(value: Any) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n"


def snapshot(index: dict) -> dict:
    """The part of the certified index the OS shows: assumptions with their evidence, and every test."""
    if index.get("schema") != "viridis-certified-index-v1":
        raise NodeError("not a viridis-certified-index-v1 file")
    epistemic = index["epistemic"]
    statements: dict[str, dict] = {}
    for sid in sorted(index["proven"]):
        rec, review = index["statements"][sid], epistemic["statements"].get(sid) or {}
        proof = rec["proof"]
        premises = review.get("premises")
        if premises == PENDING:
            premises = None
        if premises is not None and not isinstance(premises, list):
            raise NodeError(f"{sid}: unknown premises value {premises!r}")
        statements[sid] = {
            "status": review.get("status"),
            "doi": proof.get("doi"),
            "run_dir": proof["run_dir"],
            "lean_path": rec["path"],
            "statement_sha256": rec["sha256"],
            "proof_sha256": proof["candidate_sha256"],
            "contradicted": bool(review.get("premise_contradicted")),
            "assumptions": None if premises is None else [
                {"id": p["id"], "kind": p["kind"], "text": p["text"], "evidence": p["evidence"],
                 "tests": sorted(f"{t['run_dir'].split('/')[-1]}.{t['claim_id']}" for t in p.get("tested_by") or [])}
                for p in premises],
        }
    words = {(t["run_dir"], t["claim_id"]): t for t in index["tested_claims"]}
    tests: dict[str, dict] = {}
    for claim in epistemic["tested_claims"]:
        text = words.get((claim["run_dir"], claim["claim_id"])) or {}
        plan = (claim.get("preregistration") or {}).get("plan")
        if claim["empirical"] not in OUTCOMES:
            raise NodeError(f"{claim['run_dir']} {claim['claim_id']}: unknown outcome {claim['empirical']!r}")
        tests[f"{claim['run_dir'].split('/')[-1]}.{claim['claim_id']}"] = {
            "outcome": claim["empirical"],
            "date": claim["date"],
            "run_dir": claim["run_dir"],
            "doi": text.get("doi"),
            "claim": text.get("text"),
            "plan": plan,
            "registered_before_the_data": plan is not None,
            "assumptions": sorted((epistemic["plans"].get(plan) or {}).get("tests") or []) if plan else [],
        }
    return {"schema": SNAPSHOT_SCHEMA, "source": SOURCE, "statements": statements, "tests": tests}


def load_snapshot(root: Path) -> dict:
    snap = _read(root, SNAPSHOT_PATH)
    if snap.get("schema") != SNAPSHOT_SCHEMA:
        raise NodeError(f"{SNAPSHOT_PATH}: not {SNAPSHOT_SCHEMA}")
    return snap


def label(statements: list[dict]) -> str:
    """N3: one label for the statements behind a decision node."""
    if not statements or any(s["assumptions"] is None for s in statements):
        return "NOT_REVIEWED"
    evidence = [a["evidence"] for s in statements for a in s["assumptions"]]
    if "CONTRADICTED" in evidence or any(s["contradicted"] for s in statements):
        return "ASSUMPTION_CONTRADICTED"
    if not evidence:
        return "NO_OPEN_ASSUMPTIONS"
    supported = evidence.count("SUPPORTED")
    return "ASSUMPTIONS_SUPPORTED" if supported == len(evidence) else "PARTLY_SUPPORTED" if supported else "UNTESTED"


def register(root: Path) -> dict:
    """Every node, joined from the snapshot, the intake ledger and the live list."""
    from .auto_intake import _manifests, load_ledger

    root = Path(root)
    snap = load_snapshot(root)
    order = _read(root, "os/core.json")["function_order"]
    names = {fid: manifest for fid, (manifest, _) in _manifests(root).items()}
    ledger = {e["statement"]: e for e in load_ledger(root)["entries"]}

    behind: dict[str, list[str]] = {}
    blocks, waiting, held = [], [], []
    for sid, rec in snap["statements"].items():
        entry = ledger.get(sid) or {}
        fid = entry.get("function_id") if entry.get("status") == "LIVE" else entry.get("recertifies")
        if fid in order:
            behind.setdefault(fid, []).append(sid)
        elif entry.get("class") == "C":
            blocks.append({"id": sid, "kind": "building_block", "why_not_a_decision": entry["reason"],
                           **{k: rec[k] for k in ("doi", "run_dir", "lean_path", "statement_sha256", "proof_sha256")}})
        elif rec["contradicted"]:
            held.append({"statement": sid, "reason": "an assumption it rests on failed a test on real data",
                         "assumptions": [a["id"] for a in rec["assumptions"] if a["evidence"] == "CONTRADICTED"]})
        else:
            reason = {"RECERT": "it re-proves an existing kernel, and the ledger does not say which",
                      "ROLLED_BACK": "its kernel was rolled back", "ENTERED": "its kernel is not live"}.get(
                entry.get("class") if entry.get("class") == "RECERT" else entry.get("status"),
                "in line for the nightly intake" if rec["doi"] else "waiting for its public record (DOI)")
            waiting.append({"statement": sid, "reason": reason})

    used: dict[str, set[str]] = {}
    decisions = []
    outcomes = {tid: t["outcome"] for tid, t in snap["tests"].items()}
    for fid in order:
        statements = [snap["statements"][s] for s in behind.get(fid, [])]
        seen: dict[str, dict] = {}
        for s in statements:
            for a in s["assumptions"] or []:
                seen[a["id"]] = a
                used.setdefault(a["id"], set()).add(fid)
        state = label(statements)
        unclear = sorted({t for a in seen.values() for t in a["tests"] if outcomes.get(t) == "INCONCLUSIVE"})
        note = f" {len(unclear)} other test{'s' if len(unclear) > 1 else ''} of them gave no clear answer." if unclear and "SUPPORTED" in state else ""
        decisions.append({"id": fid, "kind": "decision", "name": names[fid]["name"], "statements": behind.get(fid, []),
                          "assumption_label": state, "assumption_label_text": LABELS[state] + note, "unclear_tests": unclear,
                          "assumptions": [seen[k] for k in sorted(seen)]})
    evidence = [{"id": tid, "kind": "evidence", **test, "outcome_text": OUTCOMES[test["outcome"]],
                 "bears_on": sorted({f for a in test["assumptions"] for f in used.get(a, ())})}
                for tid, test in snap["tests"].items()]
    return {
        "schema": REGISTER_SCHEMA, "source": snap["source"], "boundary": BOUNDARY,
        "counts": {"decision": len(decisions), "building_block": len(blocks), "evidence": len(evidence),
                   "waiting": len(waiting), "held": len(held), "proven_statements": len(snap["statements"])},
        "decision": decisions, "building_block": blocks, "evidence": evidence, "waiting": waiting, "held": held,
    }


def snapshot_digest(root: Path) -> str:
    return hashlib.sha256((Path(root) / SNAPSHOT_PATH).read_bytes()).hexdigest()


def add_parser(sub) -> None:
    p = sub.add_parser("nodes", help="every research result as an OS node (docs/nodes/README.md)")
    p.add_argument("action", choices=("show", "write", "check"))
    p.add_argument("--root", type=Path, default=Path("."))
    p.add_argument("--index", type=Path, help="viridis-research index/certified.json (write, check)")


def run_cli(args) -> int:
    root = args.root.resolve()
    if args.action == "show":
        print(_dump(register(root)), end="")
        return 0
    if args.index is None:
        print("ERROR: --index is needed")
        return 2
    want = _dump(snapshot(json.loads(args.index.read_text(encoding="utf-8"))))
    path = root / SNAPSHOT_PATH
    if args.action == "write":
        path.write_text(want, encoding="utf-8")
        counts = register(root)["counts"]
        print("nodes: " + ", ".join(f"{v} {k}" for k, v in counts.items()))
        return 0
    if not path.is_file() or path.read_text(encoding="utf-8") != want:
        print(f"nodes: {SNAPSHOT_PATH} is behind the certified index; run: python3 -m canon_core nodes write --index <certified.json>")
        return 1
    print(f"nodes: {SNAPSHOT_PATH} matches the certified index")
    return 0
