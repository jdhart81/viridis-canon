#!/usr/bin/env python3
"""Build formalization.yaml (and its JSON twin): machine-readable links between Viridis results and their Lean code.

Standard library only; deterministic. Sources:
    **/function.json          every OS function manifest (result, DOI, Lean module, theorems, verifier)
    certificates/index.json   published Comparator certificates and depth labels

Usage:
    python3 tools/build_formalization_yaml.py          # write formalization.yaml and formalization.json
    python3 tools/build_formalization_yaml.py --check  # exit 1 if either is stale

formalization.json carries the same records as JSON, for readers without a YAML parser (the
viridisconservation.com science pages read it from raw.githubusercontent.com).

The file follows the spirit of the Advisory Group on Mathematics and AI's
recommendation (2026-09-29) that formalizations ship with machine-readable links
between natural-language and formal artifacts. Scalars are written as JSON
strings, which are valid YAML.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "formalization.yaml"
OUT_JSON = ROOT / "formalization.json"


def v2_certificates() -> dict[str, dict]:
    """Version 2 certificates by id (certificates/v2/check.py); they take precedence over version 1."""
    found = {}
    for path in sorted((ROOT / "certificates" / "v2").glob("Run-*/CERTIFICATE.json")):
        found[json.loads(path.read_text(encoding="utf-8"))["certificate_id"]] = {
            "certificate": str(path.parent.relative_to(ROOT)),
            "claim_inventory": str(path.with_name("CLAIM_MAP.json").relative_to(ROOT))}
    return found


def q(value) -> str:
    return json.dumps(value, ensure_ascii=False)


def records() -> dict:
    """The same records formalization.yaml lists, as plain data."""
    cert_index = json.loads((ROOT / "certificates" / "index.json").read_text())
    by_function: dict[str, dict] = {}
    for run in cert_index["runs"]:
        for fn in run["os_functions"]:
            by_function[fn["id"]] = run
    manifests = []
    for path in sorted(ROOT.glob("**/function.json")):
        if ".lake" in path.parts or "certificates" in path.parts:
            continue
        manifests.append((path, json.loads(path.read_text())))
    manifests.sort(key=lambda pj: pj[1].get("id") or "")
    toolchain = (ROOT / "lean-toolchain").read_text().strip()
    manifest_lock = json.loads((ROOT / "lake-manifest.json").read_text())
    mathlib_rev = next(p["rev"] for p in manifest_lock["packages"] if p["name"] == "mathlib")
    results = []
    for path, j in manifests:
        lean = j.get("lean") or {}
        cert = by_function.get(j.get("id"))
        v2 = v2_certificates().get(lean.get("verification_receipt_id"))
        doi = j.get("doi")
        results.append({
            "id": j.get("id"), "title": j.get("name"), "summary": j.get("summary"), "kind": j.get("kind"),
            "tier": j.get("tier"), "state": j.get("state"), "paper": "https://doi.org/" + doi if doi else None,
            "manifest": str(path.relative_to(ROOT)), "empirical_validation": j.get("empirical_validation"),
            "lean": {"module": lean.get("module"), "theorems": lean.get("theorems") or [],
                     "sources": [{"path": s.get("path"), "sha256": s.get("sha256")} for s in lean.get("sources") or []]},
            "verification": {
                "provider": lean.get("verification_provider"), "receipt": lean.get("verification_receipt_id"),
                "certificate": v2["certificate"] if v2 else "certificates/" + cert["run"] if cert else None,
                "depth": cert["depth"]["label"] if cert else None,
                "claim_inventory": (v2["claim_inventory"] if v2 else
                                    "certificates/" + cert["run"] + "/" + cert["files"]["claim_inventory"]
                                    if cert and cert["files"].get("claim_inventory") else None)},
        })
    return {"schema": "viridis-formalization/1", "toolchain": toolchain, "mathlib_rev": mathlib_rev,
            "result_count": len(results), "results": results}


def build_json() -> str:
    return json.dumps(records(), indent=1, ensure_ascii=False) + "\n"


def build() -> str:
    cert_index = json.loads((ROOT / "certificates" / "index.json").read_text())
    by_function: dict[str, dict] = {}
    for run in cert_index["runs"]:
        for fn in run["os_functions"]:
            by_function[fn["id"]] = run

    manifests = []
    for path in sorted(ROOT.glob("**/function.json")):
        if ".lake" in path.parts or "certificates" in path.parts:
            continue
        manifests.append((path, json.loads(path.read_text())))
    manifests.sort(key=lambda pj: pj[1].get("id") or "")

    toolchain = (ROOT / "lean-toolchain").read_text().strip()
    manifest_lock = json.loads((ROOT / "lake-manifest.json").read_text())
    mathlib_rev = next(p["rev"] for p in manifest_lock["packages"] if p["name"] == "mathlib")

    lines = [
        "# formalization.yaml: machine-readable links between Viridis results and their Lean formalizations.",
        "# Generated by tools/build_formalization_yaml.py from os/**/function.json manifests and",
        "# certificates/index.json. Do not edit by hand; edit the manifests and rebuild.",
        "#",
        "# verification.provider:",
        "#   COMPARATOR_CLOUD      main theorems checked by comparator (Lean + nanoda kernels); certificate",
        "#                         published under certificates/ when `certificate` is set",
        "#   COMPARATOR_PUBLIC_CI  the same comparator check, run by this repository's public CI and",
        "#                         reproducible by anyone; certificate under certificates/v2/",
        "#   CANON_CI_SPINE_BUILD  built with an axiom audit by this repository's CI on every push",
        "#   CANON_PUBLISHED_LEAN  published Lean module that passed the canon gate (see manifest provenance)",
        "#   ARISTOTLE_HISTORICAL  historical Aristotle proof record; not a current Comparator certificate",
        "# empirical_validation is reported exactly as the manifest states it.",
        f"schema: {q('viridis-formalization/1')}",
        f"toolchain: {q(toolchain)}",
        f"mathlib_rev: {q(mathlib_rev)}",
        f"result_count: {len(manifests)}",
        "results:",
    ]
    for path, j in manifests:
        lean = j.get("lean") or {}
        cert = by_function.get(j.get("id"))
        v2 = v2_certificates().get(lean.get("verification_receipt_id"))
        doi = j.get("doi")
        lines += [
            f"  - id: {q(j.get('id'))}",
            f"    title: {q(j.get('name'))}",
            f"    summary: {q(j.get('summary'))}",
            f"    kind: {q(j.get('kind'))}",
            f"    tier: {q(j.get('tier'))}",
            f"    state: {q(j.get('state'))}",
            f"    paper: {q('https://doi.org/' + doi if doi else None)}",
            f"    manifest: {q(str(path.relative_to(ROOT)))}",
            f"    empirical_validation: {q(j.get('empirical_validation'))}",
            "    lean:",
            f"      module: {q(lean.get('module'))}",
            f"      theorems: {q(lean.get('theorems') or [])}",
            "      sources:",
        ]
        for s in lean.get("sources") or []:
            lines.append(f"        - {{path: {q(s.get('path'))}, sha256: {q(s.get('sha256'))}}}")
        if not lean.get("sources"):
            lines[-1] = "      sources: []"
        lines += [
            "    verification:",
            f"      provider: {q(lean.get('verification_provider'))}",
            f"      receipt: {q(lean.get('verification_receipt_id'))}",
            f"      certificate: {q(v2['certificate'] if v2 else 'certificates/' + cert['run'] if cert else None)}",
            f"      depth: {q(cert['depth']['label'] if cert else None)}",
            f"      claim_inventory: {q(v2['claim_inventory'] if v2 else 'certificates/' + cert['run'] + '/' + cert['files']['claim_inventory'] if cert and cert['files'].get('claim_inventory') else None)}",
        ]
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text, jtext = build(), build_json()
    if args.check:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        jok = OUT_JSON.exists() and OUT_JSON.read_text(encoding="utf-8") == jtext
        print("formalization.yaml:", "up to date" if ok else "STALE")
        print("formalization.json:", "up to date" if jok else "STALE")
        return 0 if ok and jok else 1
    OUT.write_text(text, encoding="utf-8")
    OUT_JSON.write_text(jtext, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} and {OUT_JSON.name} ({text.count('  - id:')} results)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
