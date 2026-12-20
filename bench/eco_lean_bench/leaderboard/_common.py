"""Shared constants and helpers for the Eco-Lean Bench leaderboard (stdlib only).

Every script in this folder is run as `python3 -I <script>`; each adds its own
folder to sys.path explicitly before importing this module.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

REPO = "jdhart81/viridis-canon"
DATASET = "viridis-research/eco-lean-bench"
FORM_URL = f"https://github.com/{REPO}/issues/new?template=eco-lean-bench-submission.yml"
BOARD_URL = f"https://github.com/{REPO}/blob/leaderboard/LEADERBOARD.md"
DATA_BRANCH = "leaderboard"
DATA_URL = f"https://raw.githubusercontent.com/{REPO}/{DATA_BRANCH}/leaderboard.json"
HF_URL = f"https://huggingface.co/datasets/{DATASET}"
FINDINGS_URL = ("https://viridisconservation.com/findings"
                "?utm_source=github&utm_medium=leaderboard&utm_campaign=eco-lean-bench")   # L11
CONTACT = "justin@viridisconservation.com"

# Scorer config name -> (form label, tasks file in the dataset).
CONFIGS = {"frozen": ("default", "tasks.jsonl"), "extracted": ("extracted", "extracted.jsonl")}

LABELS = {
    "elb-submission": ("0e8a16", "Eco-Lean Bench leaderboard submission"),
    "elb-verified": ("1d76db", "Eco-Lean Bench: scored by the leaderboard workflow"),
    "elb-rejected": ("b60205", "Eco-Lean Bench: submission rejected before scoring"),
    "elb-withdrawn": ("cccccc", "Eco-Lean Bench: entry withdrawn from the leaderboard"),
    "contact-ok": ("fbca04", "Submitter agreed that Viridis Research may contact them"),
}
MAX_ATTEMPTS = 3                       # L8
STARTED_MARK = "<!-- elb-leaderboard:started -->"
LIMIT_MARK = "<!-- elb-leaderboard:limit -->"
RESULT_MARK = "<!-- elb-leaderboard:result -->"
WAITING_MARK = "<!-- elb-leaderboard:waiting -->"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def read_json(p: Path) -> dict:
    return json.loads(Path(p).read_text(encoding="utf-8"))


def write_json(p: Path, obj) -> None:
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def load_module(name: str, path: Path):
    """Import a file as a module without putting its folder on sys.path."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def load_scorer(scorer_dir: Path):
    """(lean_text, score) from a dataset's scorer/ folder (or the repo's identical copy)."""
    scorer_dir = Path(scorer_dir).resolve()
    lt = load_module("lean_text", scorer_dir / "lean_text.py")  # score.py imports it by this name
    sc = load_module("elb_score", scorer_dir / "score.py")
    return lt, sc


def output(key: str, value: str) -> None:
    """Write a step output when running in GitHub Actions."""
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"{key}={value}\n")


def summary(md: str) -> None:
    print(md)
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(md + "\n")
