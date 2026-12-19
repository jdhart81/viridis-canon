#!/usr/bin/env python3
"""The dataset card's `## Leaderboard` section, built from the verified board and users.json.

    python3 -I card.py --board leaderboard.json --users users.json --card README.md --out README.md

The card generator (the engine's `bench` workflow) calls `section()` or `splice()`;
this file never writes to the Hub. Rows come only from leaderboard.json, which
render.build_board fills only from workflow-scored, elb-verified entries.

--- INVARIANTS ---
C1  Percent cells are round(n/N*100, 1) of the stored solved/total, never typed.
C2  Rows are grouped by scored-on version, newest first. Inside a group, rows are
    ranked by default solved (desc), then extracted solved (desc), then date, then
    issue; ranks restart at 1 in every group. Probe rows (entry `probe: true`, or
    the probe fixture as model link) are never ranked: their Rank is "—" and they
    sit after the ranked rows of their group.
C3  No row's score, denominator, issue link, k, version or date is changed; the
    System cell links the issue and drops a trailing "(baseline...)" tag.
C4  Team = the submitter's Team field, else Affiliation, else the GitHub handle,
    else "—"; rows whose system carries the "(baseline" tag add " (baseline)".
C5  users.json renders as one bullet per entry, sorted by `added` (then name):
    "- [name](url): use", or "- name: use" without a URL. An empty list renders
    exactly "_No outside users listed yet._".
C6  splice() replaces only the text from "## Leaderboard" up to "## Contamination";
    everything else in the card is returned byte for byte.
C7  Every submitter-typed text is escaped (render.esc); links pass render.safe_url.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import read_json  # noqa: E402
from render import esc, safe_url, version_key  # noqa: E402

DASH = "—"
SECTION_START = "## Leaderboard\n"
SECTION_END = "## Contamination\n"
BASELINE_TAG = re.compile(r"\s*\(baseline(?:,\s*pass@\d+)?\)\s*$")
PROBE_LINK = "leaderboard/make_probe_fixture.py"
HEADER = ("| Rank | System | Team | Default solved | Extracted solved | pass@k | Scored on | Date |\n"
          "|---|---|---|---|---|---|---|---|")

INTRO = """## Leaderboard

Ranked results are kernel-checked by the leaderboard workflow: submit your proofs with the issue form, and a GitHub Actions run scores them with this dataset's own `scorer/score.py --kernel` and an axiom audit, then posts the result. A `result.json` you send is not listed. Rows are ranked only against rows scored on the same version.

<!-- leaderboard:start -->
"""

OUTRO = """<!-- leaderboard:end -->

Every row so far is our own baseline. **The first outside run will be the first name on this board.**

### Add your run

1. Run `tools/run_eval.py` (Quick start above), or your own miniF2F harness on `data/theorems.jsonl` and `scorer/score.py --kernel`.
2. Open the [submission form](https://github.com/jdhart81/viridis-canon/issues/new?template=eco-lean-bench-submission.yml) with your proof files, the model, pass@k, and the team or lab name you want shown.
3. The workflow scores it at the pinned Lean and Mathlib and posts the result on the issue. Verified runs go on this board and on [viridisconservation.com/bench](https://viridisconservation.com/bench?utm_source=huggingface&utm_medium=dataset-card&utm_campaign=eco-lean-bench), and the result comment gives you a ready `.eval_results` file so the score shows on your model page too.

Partial runs count: one config, one depth, or a single task is welcome. Report `default` and `extracted` separately.

No GitHub account, or results you can't post yet? Open a [Discussion](https://huggingface.co/datasets/viridis-research/eco-lean-bench/discussions) with your proof files, or email justin@viridisconservation.com, and we'll run the same scorer and credit you.

### Using Eco-Lean Bench?

Teaching with it, training on it, or using it as a held-out set? Say hello in the [Who's using Eco-Lean Bench](https://huggingface.co/datasets/viridis-research/eco-lean-bench/discussions/3) thread (one line is enough), and we'll list your lab below and tell you first when new tasks land.

<!-- users:start -->
"""

TAIL = """<!-- users:end -->

Source code and issues: [jdhart81/viridis-canon](https://github.com/jdhart81/viridis-canon/tree/main/bench/eco_lean_bench). The science behind the tasks: [viridisconservation.com/findings](https://viridisconservation.com/findings?utm_source=huggingface&utm_medium=dataset-card&utm_campaign=eco-lean-bench).

"""

NO_USERS = "_No outside users listed yet._"


class UsersError(ValueError):
    pass


# ---- cells ---------------------------------------------------------------------

def pct(solved: int, total: int) -> float:
    """C1."""
    return round(solved / total * 100, 1)


def cell(d: dict | None) -> str:
    if not d or not d.get("total"):
        return DASH
    return f"{d['solved']}/{d['total']} ({pct(d['solved'], d['total']):.1f}%)"


def is_probe(r: dict) -> bool:
    return r.get("probe") is True or str(r.get("model_link", "")).endswith(PROBE_LINK)


def is_baseline(r: dict) -> bool:
    return bool(BASELINE_TAG.search(str(r.get("system", ""))))


def system_name(r: dict) -> str:
    return BASELINE_TAG.sub("", str(r.get("system", ""))).strip()


def team(r: dict) -> str:
    """C4."""
    name = " ".join(str(r.get("team") or r.get("affiliation") or r.get("submitter") or "").split())
    if not name:
        return DASH
    return esc(name) + (" (baseline)" if is_baseline(r) else "")


def pass_k(r: dict) -> str:
    k = r.get("k")
    return f"pass@{k}" if isinstance(k, int) and k > 0 else DASH


# ---- ranking (C2) ----------------------------------------------------------------

def ranked(rows: list[dict]) -> list[tuple[str, dict]]:
    """(rank cell, row) in display order."""
    groups: dict[str, list[dict]] = {}
    for r in rows:
        groups.setdefault(str(r.get("bench_version", "")), []).append(r)

    def key(r):
        ex = r.get("extracted") or {"solved": 0}
        return (-r["frozen"]["solved"], -ex["solved"], r.get("date", ""), r.get("issue", 0))

    out = []
    for v in sorted(groups, key=version_key, reverse=True):
        real = sorted((r for r in groups[v] if not is_probe(r)), key=key)
        probes = sorted((r for r in groups[v] if is_probe(r)), key=key)
        out += [(str(i), r) for i, r in enumerate(real, 1)] + [(DASH, r) for r in probes]
    return out


def table(rows: list[dict]) -> str:
    lines = [HEADER]
    for rank, r in ranked(rows):
        url = safe_url(r.get("issue_url", ""))
        name = esc(system_name(r))
        lines.append("| " + " | ".join([
            rank, f"[{name}]({url})" if url else name, team(r), cell(r.get("frozen")),
            cell(r.get("extracted")), pass_k(r), esc(r.get("bench_version", "")), esc(r.get("date", ""))]) + " |")
    return "\n".join(lines)


# ---- users (C5) ------------------------------------------------------------------

def check_users(users) -> list[dict]:
    if not isinstance(users, list):
        raise UsersError("users.json must be a JSON list")
    for u in users:
        if not isinstance(u, dict) or set(u) != {"name", "url", "use", "added"}:
            raise UsersError('each user needs exactly "name", "url", "use", "added"')
        if not (isinstance(u["name"], str) and u["name"].strip() and isinstance(u["use"], str) and u["use"].strip()):
            raise UsersError("name and use must be non-empty text")
        if u["url"] is not None and not safe_url(u["url"]):
            raise UsersError(f"url must be null or an https link: {u['url']!r}")
        if not (isinstance(u["added"], str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", u["added"])):
            raise UsersError("added must be YYYY-MM-DD")
    return users


def users_block(users: list[dict]) -> str:
    users = check_users(users)
    if not users:
        return NO_USERS
    out = []
    for u in sorted(users, key=lambda u: (u["added"], u["name"])):
        name = esc(u["name"])
        out.append(f"- [{name}]({u['url']}): {esc(u['use'])}" if u["url"] else f"- {name}: {esc(u['use'])}")
    return "\n".join(out)


# ---- section and splice ----------------------------------------------------------

def section(board: dict, users: list[dict]) -> str:
    return INTRO + table(board.get("entries", [])) + "\n" + OUTRO + users_block(users) + "\n" + TAIL


def splice(card: str, new_section: str) -> str:
    """C6."""
    start = card.find("\n" + SECTION_START)
    end = card.find("\n" + SECTION_END, start + 1)
    if start < 0 or end < 0 or card.count("\n" + SECTION_START) != 1:
        raise ValueError("card must contain exactly one '## Leaderboard' section followed by '## Contamination'")
    return card[:start + 1] + new_section + card[end + 1:]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--board", type=Path, required=True, help="leaderboard.json from the leaderboard branch")
    ap.add_argument("--users", type=Path, default=Path(__file__).resolve().parent / "users.json")
    ap.add_argument("--card", type=Path, help="card to splice into; omit to print the section alone")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    sec = section(read_json(a.board), read_json(a.users))
    text = splice(a.card.read_text(encoding="utf-8"), sec) if a.card else sec
    if a.out:
        a.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
