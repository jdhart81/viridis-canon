"""Bot comment templates for Eco-Lean Bench submissions.

L11: every comment ends with the findings link. Each comment starts with a
hidden marker so the workflow can count its own comments (L8).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (BOARD_URL, CONTACT, DATASET, FINDINGS_URL, FORM_URL, LIMIT_MARK,  # noqa: E402
                     MAX_ATTEMPTS, RESULT_MARK, STARTED_MARK)
import eval_results  # noqa: E402
from render import esc, frac  # noqa: E402

FOOTER = (f"\n\n---\nWhat Viridis Research is finding with these theorems: {FINDINGS_URL}\n"
          f"Questions? {CONTACT}")


def _with_footer(body: str) -> str:
    return body.rstrip() + FOOTER


def started(attempt: int, run_url: str) -> str:
    return _with_footer(
        f"{STARTED_MARK}\n**Scoring started** (attempt {attempt} of {MAX_ATTEMPTS}).\n\n"
        f"The workflow checks the archive, gates every file, then runs the dataset's own "
        f"`scorer/score.py --kernel` with the network cut. This usually takes one to three hours. "
        f"Progress: {run_url}")


def limit_reached() -> str:
    return _with_footer(
        f"{LIMIT_MARK}\nThis issue has used its {MAX_ATTEMPTS} scoring runs, so this edit was not scored. "
        f"Open a new submission with the [form]({FORM_URL}) for a new run.")


def rejected(reasons: list[str], run_url: str) -> str:
    shown = reasons[:40]
    more = f"\n- … and {len(reasons) - len(shown)} more" if len(reasons) > len(shown) else ""
    return _with_footer(
        f"{RESULT_MARK}\n**Not scored.** The submission was rejected before any Lean ran:\n\n"
        + "\n".join(f"- {esc(r)}" for r in shown) + more
        + f"\n\nFix the archive or the form and edit this issue to run again (up to {MAX_ATTEMPTS} runs per issue). "
        f"Run: {run_url}")


def failed(why: str, run_url: str) -> str:
    return _with_footer(
        f"{RESULT_MARK}\n**Scoring did not finish**: {esc(why)}\n\nNothing was listed. "
        f"Edit this issue to try again (up to {MAX_ATTEMPTS} runs per issue). Run: {run_url}")


HF_MODEL = re.compile(r"^https://huggingface\.co/([A-Za-z0-9][\w.-]*/[\w.-]+)/?$")


def eval_results_yaml(entry: dict, credits: dict | None = None) -> str:
    """The `.eval_results/eco-lean-bench.yaml` for the submitter's own Hugging Face model repo (eval_results.py, V1-V3)."""
    return eval_results.yaml_text(entry, credits)


def hf_model(entry: dict) -> str | None:
    m = HF_MODEL.match(entry.get("model_link") or "")
    if not m or m.group(1).split("/")[0] in ("datasets", "spaces", "docs", "papers", "blog", "collections"):
        return None
    return m.group(1)


def result(entry: dict, hf_listed: bool = False, credits: dict | None = None) -> str:
    fz = entry["configs"]["frozen"]
    ex = entry["configs"].get("extracted")
    bd = fz.get("by_depth", {})
    after = entry.get("solved_after_cutoff")
    lines = [
        f"{RESULT_MARK}\n**Verified.** Kernel result for **{esc(entry['system'])}**, bench {esc(entry['bench_version'])}:",
        "",
        "| | Solved |",
        "|---|---|",
        f"| Default config | {frac(fz)} |",
        f"| Substantial / elementary | {frac(bd.get('substantial'))} / {frac(bd.get('elementary'))} |",
        f"| Extracted config | {frac(ex)} |",
        f"| After training cutoff ({esc(entry.get('training_cutoff'))}) | {frac(after)} |",
        "",
        f"Dataset commit `{entry['dataset_commit'][:12]}`, scorer SHA-256 `{entry['scorer_sha256'][:12]}`, "
        f"run {entry['workflow_run_url']}",
        "",
        f"The row is on the [leaderboard]({BOARD_URL}). To take it down, ask here and a maintainer adds the `elb-withdrawn` label.",
    ]
    try:
        snippet = eval_results_yaml(entry, credits)
    except (ValueError, KeyError):
        snippet = ""
    if snippet:
        model = hf_model(entry)
        where = f"[{model}](https://huggingface.co/{model})" if model else "your model's repository on the Hub"
        lines += [
            "",
            f"**Show this score on Hugging Face.** Open a pull request on {where} that adds the file below as "
            f"`{eval_results.FILE}`. You open that pull request on your own model repo; this workflow never writes "
            f"to any other repository.",
        ]
        if not hf_listed:
            lines += ["", "The Hub shows the score on the model page and the "
                          f"[benchmark leaderboard](https://huggingface.co/datasets/{DATASET}) once it lists "
                          "Eco-Lean Bench as a benchmark; until then the file has no effect."]
        lines += ["", "```yaml", snippet.rstrip("\n"), "```"]
    return _with_footer("\n".join(lines))


ALL = (started, limit_reached, rejected, failed, result)
