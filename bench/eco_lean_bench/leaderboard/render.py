#!/usr/bin/env python3
"""Render leaderboard.json and LEADERBOARD.md from the entry files.

    python3 -I render.py --entries entries/ [--withdrawn 12,40] [--current 0.18.0] --out .

--- INVARIANTS ---
R1  Only entries that pass build_entry.check_entry are listed (L1, L2);
    withdrawn issues are dropped.
R2  Ranked rows are the entries on the latest bench version, ordered by
    default-config (frozen) solved, then extracted solved, then earliest date,
    then issue number. Entries on older versions are kept, unranked, after
    them, and marked with their version.
R3  Every text a submitter typed is escaped before it reaches Markdown.
R4  Both views link the submission form and the findings page (L11).
R5  The open-targets block (open_targets.block) sits directly under the table; with no block the Markdown
    is exactly what it was before the block existed, and the block never changes a row.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import BOARD_URL, FINDINGS_URL, FORM_URL, HF_URL, read_json, write_json  # noqa: E402
from build_entry import EntryError, check_entry  # noqa: E402

BOARD_SCHEMA = "eco-lean-bench-leaderboard/1"


def version_key(v: str) -> tuple:
    return tuple(int(x) if x.isdigit() else 0 for x in re.split(r"[.\-]", v or "0"))


def esc(s) -> str:
    """R3: plain text safe inside a Markdown table cell."""
    s = " ".join(str(s or "").split())
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\`*_{}\[\]()#+!|~])", r"\\\1", s)


def safe_url(u: str) -> str:
    return u if re.fullmatch(r"https://[^\s<>()\[\]\"'`]{1,300}", u or "") else ""


def row(e: dict) -> dict:
    fz = e["configs"]["frozen"]
    ex = e["configs"].get("extracted")
    bd = fz.get("by_depth", {})
    return {
        "issue": e["issue"], "issue_url": safe_url(e["issue_url"]), "system": e["system"],
        "model_link": safe_url(e.get("model_link", "")), "affiliation": e.get("affiliation", ""),
        "team": e.get("team", ""), "submitter": e.get("submitter", ""), "probe": e.get("probe") is True,
        "submitter_type": e.get("submitter_type", ""), "date": e["date"], "bench_version": e["bench_version"],
        "frozen": {"solved": fz["solved"], "total": fz["total"]},
        "extracted": {"solved": ex["solved"], "total": ex["total"]} if ex else None,
        "substantial": bd.get("substantial"), "elementary": bd.get("elementary"),
        "k": e.get("k"), "training_cutoff": e.get("training_cutoff", "unknown"),
        "solved_after_cutoff": e.get("solved_after_cutoff"), "paper_link": safe_url(e.get("paper_link", "")),
        "dataset_commit": e["dataset_commit"], "workflow_run_url": e["workflow_run_url"],
    }


def build_board(entries: list[dict], withdrawn: set[int] = frozenset(), current: str = "",
                generated_at: str = "") -> dict:
    good = []
    for e in entries:
        try:
            check_entry(e)                                                               # R1
        except (EntryError, KeyError, TypeError, AttributeError):
            continue
        if e["issue"] not in withdrawn:
            good.append(e)
    latest = max([e["bench_version"] for e in good] + ([current] if current else []), key=version_key, default="")
    on = [e for e in good if e["bench_version"] == latest]
    old = [e for e in good if e["bench_version"] != latest]

    def key(e):
        ex = e["configs"].get("extracted") or {"solved": 0}
        return (-e["configs"]["frozen"]["solved"], -ex["solved"], e["date"], e["issue"])

    rows = []
    for i, e in enumerate(sorted(on, key=key), 1):                                       # R2
        rows.append({"rank": i, "latest_version": True, **row(e)})
    for e in sorted(old, key=lambda e: (tuple(-x for x in version_key(e["bench_version"])),) + key(e)):
        rows.append({"rank": None, "latest_version": False, **row(e)})
    return {"schema": BOARD_SCHEMA, "generated_at": generated_at, "latest_bench_version": latest,
            "form_url": FORM_URL, "board_url": BOARD_URL, "dataset_url": HF_URL, "findings_url": FINDINGS_URL,
            "entries": rows}


def frac(d) -> str:
    return f"{d['solved']}/{d['total']}" if d else "—"


def markdown(board: dict, below_table: list[str] | None = None) -> str:
    """LEADERBOARD.md. ``below_table``: lines put directly under the table (the open-targets block, R5)."""
    lines = [
        "# Eco-Lean Bench leaderboard",
        "",
        f"Kernel-checked results on [Eco-Lean Bench]({HF_URL}). Every row was scored by this repository's "
        "GitHub Actions workflow with the dataset's own `scorer/score.py --kernel`; submitted result files "
        "are never listed.",
        "",
        f"**[Submit a run]({FORM_URL})** · [Findings from Viridis Research]({FINDINGS_URL})",
        "",
    ]
    rows = board["entries"]
    if not rows:
        lines += [f"No entries yet. [Submit a run]({FORM_URL}).", ""]
    else:
        lines += ["| Rank | System | Affiliation | Date | Bench | Default solved | Extracted solved "
                  "| Substantial / elementary | k | Training cutoff | Solved after cutoff |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in rows:
            rank = str(r["rank"]) if r["rank"] else "—"
            ver = esc(r["bench_version"]) + ("" if r["latest_version"] else " (older version)")
            lines.append(" | ".join([
                f"| {rank}", f"[{esc(r['system'])}]({safe_url(r['issue_url'])})", esc(r["affiliation"]) or "—",
                r["date"], ver, frac(r["frozen"]), frac(r["extracted"]),
                f"{frac(r['substantial'])} / {frac(r['elementary'])}", esc(r["k"]),
                esc(r["training_cutoff"]), frac(r["solved_after_cutoff"]) + " |"]))
        lines.append("")
    if below_table:                                                                          # R5
        lines += [*below_table, ""]
    lines += [
        "Default solved counts theorems of the default (frozen) config; substantial / elementary splits it by "
        "certificate depth. Solved after cutoff counts solved theorems from tasks made public after the stated "
        "training cutoff. A solved theorem is a machine-checked proof of a fixed formal statement; it does not "
        "show that the statement captures a real ecosystem.",
        "",
        f"Findings from Viridis Research: {FINDINGS_URL}",
        "",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--entries", type=Path, required=True)
    ap.add_argument("--withdrawn", default="", help="comma-separated issue numbers")
    ap.add_argument("--current", default="", help="current bench_version of the dataset")
    ap.add_argument("--generated-at", default="")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    entries = []
    for p in sorted(a.entries.glob("*.json")):
        try:
            entries.append(read_json(p))
        except ValueError:
            continue
    withdrawn = {int(x) for x in a.withdrawn.split(",") if x.strip().isdigit()}
    board = build_board(entries, withdrawn, a.current, a.generated_at)
    write_json(a.out / "leaderboard.json", board)
    (a.out / "LEADERBOARD.md").write_text(markdown(board), encoding="utf-8")
    print(f"{len(board['entries'])} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
