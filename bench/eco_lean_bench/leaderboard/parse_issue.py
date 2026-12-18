#!/usr/bin/env python3
"""Read an Eco-Lean Bench submission issue (GitHub issue form) into submission.json.

    python3 -I parse_issue.py --event "$GITHUB_EVENT_PATH" --out submission.json

The issue text is read only from the event file, never from the command line or
the environment, so it never reaches a shell (L5). The output always has an
"errors" list; an empty list means the form is complete and valid.
"""
from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import read_json, write_json  # noqa: E402

# Form label (the "### " heading GitHub renders) -> key. Kept in step with
# .github/ISSUE_TEMPLATE/eco-lean-bench-submission.yml by a test.
FIELDS = {
    "System name": "system",
    "Model or code link": "model_link",
    "Submitter type": "submitter_type",
    "Affiliation (optional, shown publicly)": "affiliation",
    "Team or lab name (shown on the board)": "team",
    "Training cutoff": "training_cutoff",
    "Attempts per theorem (k)": "k",
    "Dataset revision": "dataset_revision",
    "Archive for the default config": "archive_default",
    "Archive for the extracted config (optional)": "archive_extracted",
    "Paper or write-up link (optional)": "paper_link",
    "Licence": "licence",
    "Contact": "contact",
}
REQUIRED = ("system", "model_link", "submitter_type", "training_cutoff", "k", "archive_default")
SUBMITTER_TYPES = ("individual", "university lab", "company lab", "other")
LICENCE_TEXT = "I can share these proofs under Apache-2.0"
CONTACT_TEXT = "Viridis Research may contact me about this result (collaboration, citation, grants)"
NO_RESPONSE = "_No response_"
URL_RE = re.compile(r"https://[^\s<>()\[\]\"'`]+")
CUTOFF_RE = re.compile(r"^(\d{4})-(0[1-9]|1[0-2])$")
REVISION_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,99}$")


def clean_text(s: str, limit: int) -> str:
    """One line of printable text, at most `limit` characters."""
    s = "".join(c for c in s if unicodedata.category(c)[0] != "C" or c == " ")
    return " ".join(s.split())[:limit]


def sections(body: str) -> dict[str, str]:
    out: dict[str, str] = {}
    label, buf = None, []
    for line in (body or "").replace("\r\n", "\n").split("\n"):
        m = re.match(r"^###\s+(.+?)\s*$", line)
        if m and m.group(1) in FIELDS:
            if label:
                out[FIELDS[label]] = "\n".join(buf).strip()
            label, buf = m.group(1), []
        elif label:
            buf.append(line)
    if label:
        out[FIELDS[label]] = "\n".join(buf).strip()
    return {k: ("" if v == NO_RESPONSE else v) for k, v in out.items()}


def ticked(text: str, label: str) -> bool:
    return any(re.match(r"^\s*[-*]\s*\[[xX]\]\s*" + re.escape(label) + r"\s*$", l) for l in text.splitlines())


def one_url(text: str) -> tuple[str | None, str | None]:
    urls = list(dict.fromkeys(URL_RE.findall(text or "")))
    if not urls:
        return None, "no https link found"
    if len(urls) > 1:
        return None, "give exactly one archive (one link or one attachment)"
    return urls[0], None


def parse_body(body: str) -> dict:
    s = sections(body)
    errors: list[str] = []
    sub: dict = {}
    for key in REQUIRED:
        if not s.get(key, "").strip():
            errors.append(f"missing required field: {key.replace('_', ' ')}")
    sub["system"] = clean_text(s.get("system", ""), 100)
    sub["affiliation"] = clean_text(s.get("affiliation", ""), 100)
    sub["team"] = clean_text(s.get("team", ""), 100)
    for key in ("model_link", "paper_link"):
        raw = s.get(key, "").strip()
        sub[key] = ""
        if raw:
            urls = URL_RE.findall(raw)
            if len(urls) != 1 or len(urls[0]) > 300:
                errors.append(f"{key.replace('_', ' ')}: give one https link")
            else:
                sub[key] = urls[0]
    st = clean_text(s.get("submitter_type", ""), 40).lower()
    sub["submitter_type"] = st if st in SUBMITTER_TYPES else ""
    if st and st not in SUBMITTER_TYPES:
        errors.append("submitter type must be one of: " + ", ".join(SUBMITTER_TYPES))
    cut = clean_text(s.get("training_cutoff", ""), 20).lower()
    sub["training_cutoff"] = cut
    if cut and cut != "unknown" and not CUTOFF_RE.match(cut):
        errors.append('training cutoff must be YYYY-MM or "unknown"')
    k = clean_text(s.get("k", ""), 20)
    sub["k"] = None
    if k:
        if re.fullmatch(r"[1-9]\d{0,6}", k):
            sub["k"] = int(k)
        else:
            errors.append("attempts per theorem (k) must be a positive whole number")
    rev = clean_text(s.get("dataset_revision", ""), 100) or "main"
    if not REVISION_RE.match(rev) or ".." in rev:
        errors.append("dataset revision must be a branch, tag or commit of the dataset")
    sub["dataset_revision"] = rev
    sub["archives"] = {}
    for cfg, key in (("frozen", "archive_default"), ("extracted", "archive_extracted")):
        raw = s.get(key, "").strip()
        if not raw:
            continue
        url, err = one_url(raw)
        if err:
            errors.append(f"{key.replace('_', ' ')}: {err}")
        else:
            sub["archives"][cfg] = url
    sub["licence_ok"] = ticked(s.get("licence", ""), LICENCE_TEXT)
    if not sub["licence_ok"]:
        errors.append("tick the box confirming the proofs can be shared under Apache-2.0")
    sub["contact_ok"] = ticked(s.get("contact", ""), CONTACT_TEXT)   # L7: only an explicit tick
    sub["errors"] = errors
    return sub


def from_event(event: dict) -> dict:
    issue = event.get("issue") or {}
    sub = parse_body(issue.get("body") or "")
    sub["issue"] = int(issue.get("number") or 0)
    sub["issue_url"] = str(issue.get("html_url") or "")
    sub["submitter"] = str((issue.get("user") or {}).get("login") or "")
    if not sub["issue"]:
        sub["errors"].append("event has no issue")
    return sub


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--event", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    sub = from_event(read_json(a.event))
    write_json(a.out, sub)
    print("form ok" if not sub["errors"] else "form errors:\n- " + "\n- ".join(sub["errors"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
