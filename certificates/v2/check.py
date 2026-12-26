#!/usr/bin/env python3
"""Issue and re-check version 2 certificates in public.

    python3 certificates/v2/check.py                                  # hashes and structure, no Lean, one second
    python3 certificates/v2/check.py --write-challenge                # rewrite CHALLENGE.lean from SOLUTION.lean
    python3 certificates/v2/check.py --project DIR --comparator BIN --out OUT   # full check; writes OUT/Run-NNN.json
    ... --shard 2/8                                                   # only the 2nd, 10th, 18th ... run

Version 1 certificates came from a private comparator service that has been retired. A version 2
certificate is the output of this script. .github/workflows/certificates-v2.yml regenerates it with
pinned public tools and fails unless the result equals the committed CERTIFICATE.json, so anyone can
reproduce it. It replaces no file of version 1.

Invariants:
  V1  CHALLENGE.lean is SOLUTION.lean with every theorem's proof replaced by `sorry`, and nothing else changed.
  V2  Every `theorem` in SOLUTION.lean is checked. CLAIM_MAP.json lists each of them once or more, under a claim or
      as `supporting`, names no other, and accounts for every claim of the version 1 inventory.
  V3  SOLUTION.lean contains no `sorry`, `admit`, `axiom` or `native_decide`, and imports only Mathlib.
  V4  Only propext, Classical.choice and Quot.sound are permitted.
  V5  Both the Lean and nanoda kernels must report acceptance.
  V6  Negative control: with one stated number changed, comparator must reject the pair.
  V7  The version 1 certificate it supersedes is named by hash and is read, never written.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "repairs"))
from check import ALLOWED  # noqa: E402
from two_kernel_check import ACCEPT, challenge, compare  # noqa: E402

FORBIDDEN = re.compile(r"\b(sorry|admit|axiom|native_decide|unsafe|implemented_by)\b")
TOOLS = {"comparator": "leanprover/comparator@11443b99aa874875225c16b55eaa417442a2bb30 with the landrun argument fix of 9badaf4",
         "nanoda": "ammkrn/nanoda_lib@7aa17cf6d5aca6a298db935f5a317076db2d1e25"}
SCOPE = ("The listed Lean theorems are proved from the stated definitions with the permitted axioms. This does not show "
         "that the statements say what the paper says, that anyone outside the project reviewed them, that the result "
         "is new, or that the model describes any real system.")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def strip_comments(text: str) -> str:
    return re.sub(r"--.*", "", re.sub(r"/-.*?-/", "", text, flags=re.S))


def names(text: str) -> list[str]:
    """Full names of the top-level theorems, following nested and reopened namespaces."""
    text = re.sub(r"/-.*?-/", lambda m: "\n" * m.group().count("\n"), text, flags=re.S)
    stack, out = [], []
    for line in text.splitlines():
        if m := re.match(r"namespace (\S+)", line):
            stack.append(m[1])
        elif re.match(r"(?:noncomputable )?section\b|mutual\b", line):
            stack.append("")
        elif re.match(r"end\b", line):
            stack.pop()
        elif m := re.match(r"theorem (\S+)", line):
            out.append(".".join([n for n in stack if n] + [m[1]]))
    return out


def inventory(v1_dir: Path) -> set[str]:
    """Claim ids of the version 1 inventory. Run-131 spells the key `claim_id`; Run-137 lists only its corrections."""
    data = json.loads((v1_dir / "SEALED_CLAIM_INVENTORY.json").read_text(encoding="utf-8"))
    return {c.get("id") or c["claim_id"] for c in data.get("claims") or data["changes"]}


def structure(d: Path) -> tuple[dict, list[str]]:
    """The part of the certificate that needs no Lean, and any problems found."""
    sol = (d / "SOLUTION.lean").read_text(encoding="utf-8")
    cmap = json.loads((d / "CLAIM_MAP.json").read_text(encoding="utf-8"))
    index = json.loads((ROOT / "certificates" / "index.json").read_text(encoding="utf-8"))
    v1 = next(r for r in index["runs"] if r["run"] == d.name)
    v1_dir = ROOT / "certificates" / d.name
    thms, bad = names(sol), []
    if (d / "CHALLENGE.lean").read_text(encoding="utf-8") != challenge(sol):
        bad.append("CHALLENGE.lean is not SOLUTION.lean with its proofs removed")
    if FORBIDDEN.search(strip_comments(sol)):
        bad.append("SOLUTION.lean contains a forbidden word")
    if re.findall(r"^import (\S+)", sol, re.M) != ["Mathlib"]:
        bad.append("SOLUTION.lean imports something other than Mathlib")
    short = {t.rsplit(".", 1)[1] for t in thms}
    for c in cmap["claims"]:
        bad += [f"{c['id']}: no theorem {t}" for t in c["theorems"] if t not in short]
    supporting = set(cmap.get("supporting", []))
    listed = supporting | {t for c in cmap["claims"] for t in c["theorems"]}
    if len(short) != len(thms):
        bad.append("two theorems share a short name")
    if listed != short:
        bad.append(f"claim map and theorems differ: {sorted(listed ^ short)}")
    left_out = inventory(v1_dir) - {c["id"] for c in cmap["claims"]}
    if left_out:
        bad.append(f"claims left out of the map: {sorted(left_out)}")
    return {
        "schema": "viridis-certificate-v2",
        "run": d.name,
        "certificate_id": cmap["certificate_id"],
        "paper_doi": cmap["paper_doi"],
        "supersedes": {"certificate": f"certificates/{d.name}/LEAN_ZERO_SORRY_CERTIFICATE.json",
                       "sha256": sha(v1_dir / "LEAN_ZERO_SORRY_CERTIFICATE.json"), "reason": cmap["supersedes_reason"]},
        "toolchain": v1["toolchain"], "mathlib_rev": v1["mathlib_rev"], "tools": TOOLS,
        "files": {n: sha(d / n) for n in ("SOLUTION.lean", "CHALLENGE.lean", "CLAIM_MAP.json")},
        "theorems": thms,
        "permitted_axioms": sorted(ALLOWED),
        "outside_review": False,
        "scope": SCOPE,
    }, bad


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", type=Path)
    ap.add_argument("--comparator", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--write-challenge", action="store_true")
    ap.add_argument("--shard", default="1/1", help="K/N: every Nth run, starting with the Kth")
    a = ap.parse_args()
    k, n = map(int, a.shard.split("/"))
    if not 1 <= k <= n:
        ap.error("--shard must be K/N with 1 <= K <= N")
    failed = False
    for d in sorted(HERE.glob("Run-*"))[k - 1::n]:
        sol = (d / "SOLUTION.lean").read_text(encoding="utf-8")
        if a.write_challenge:
            (d / "CHALLENGE.lean").write_text(challenge(sol), encoding="utf-8")
        cert, bad = structure(d)
        if a.project:
            chal = (d / "CHALLENGE.lean").read_text(encoding="utf-8")
            code, log = compare(a.project.resolve(), a.comparator.resolve(), sol, chal, cert["theorems"], {})
            said = [s in log for s in ACCEPT]
            if code or not all(said):
                bad.append("comparator did not accept\n" + log[-6000:])
            old, new, thm = (json.loads((d / "CLAIM_MAP.json").read_text(encoding="utf-8"))["negative_control"][k]
                             for k in ("replace", "with", "theorem"))
            if chal.count(old) != 1:
                bad.append("negative control text is not unique")
            ncode, nlog = compare(a.project.resolve(), a.comparator.resolve(), sol, chal.replace(old, new), cert["theorems"], {})
            rejected = ncode != 0 and ACCEPT[2] not in nlog and "Building Solution" in nlog and thm in nlog[nlog.rfind("Exporting"):]
            if not rejected:
                bad.append("negative control was not rejected\n" + nlog[-4000:])
            cert["checks"] = {"nanoda_kernel_accepted": said[0], "lean_kernel_accepted": said[1],
                              "statements_and_axioms_accepted": said[2], "negative_control_rejected": rejected}
            if a.out:
                a.out.mkdir(parents=True, exist_ok=True)
                (a.out / f"{d.name}.json").write_text(json.dumps(cert, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        elif not a.write_challenge:
            recorded = json.loads((d / "CERTIFICATE.json").read_text(encoding="utf-8"))
            checks = recorded.pop("checks", {})
            if recorded != cert:
                bad.append("CERTIFICATE.json does not match the files beside it")
            if len(checks) != 4 or not all(v is True for v in checks.values()):
                bad.append("CERTIFICATE.json does not record four passed checks")
        failed |= bool(bad)
        print(f"{d.name} v2: {'FAIL' if bad else 'OK'} ({len(cert['theorems'])} theorems)")
        for b in bad:
            print("   ", b)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
