"""L3, L5, L7, L8: the issue form and the workflow file, read as text (no YAML library needed)."""
from __future__ import annotations

import re
import unittest

from _helpers import ROOT

import parse_issue

FORM = ROOT / ".github" / "ISSUE_TEMPLATE" / "eco-lean-bench-submission.yml"
WORKFLOW = ROOT / ".github" / "workflows" / "eco-lean-bench-leaderboard.yml"
CONFIG = ROOT / ".github" / "ISSUE_TEMPLATE" / "config.yml"


def form_items(text: str) -> list[dict]:
    """Split the form body into items: type, label, required flags, raw text."""
    items = []
    for chunk in re.split(r"\n  - type: ", text.split("\nbody:\n", 1)[1])[1:]:
        typ = chunk.split("\n", 1)[0].strip()
        label = re.search(r"\n      label: (.+)", chunk)
        items.append({"type": typ, "label": label.group(1).strip() if label else "", "text": chunk})
    return items


def jobs(text: str) -> dict[str, str]:
    body = text.split("\njobs:\n", 1)[1]
    parts = re.split(r"\n  ([a-z][\w-]*):\n", "\n" + body)
    return {parts[i]: parts[i + 1] for i in range(1, len(parts) - 1, 2)}


class IssueForm(unittest.TestCase):
    def setUp(self):
        self.text = FORM.read_text(encoding="utf-8")
        self.items = form_items(self.text)

    def test_title_label_and_blank_issues(self):
        self.assertIn('title: "[ELB submission] "', self.text)
        self.assertIn("labels: [elb-submission]", self.text)
        self.assertIn("blank_issues_enabled: false", CONFIG.read_text(encoding="utf-8"))

    def test_labels_match_the_parser(self):
        labels = {i["label"] for i in self.items if i["label"]}
        self.assertEqual(labels, set(parse_issue.FIELDS))
        self.assertIn(parse_issue.LICENCE_TEXT, self.text)
        self.assertIn(parse_issue.CONTACT_TEXT, self.text)

    def test_contact_consent_is_explicit_and_optional(self):
        """L7: an unticked, optional checkbox; GitHub form checkboxes have no pre-ticked state."""
        contact = next(i for i in self.items if i["label"] == "Contact")
        self.assertEqual(contact["type"], "checkboxes")
        self.assertIn("required: false", contact["text"])
        self.assertNotIn("required: true", contact["text"])
        self.assertNotRegex(contact["text"], r"(?i)\b(default|value|checked)\s*:")
        self.assertFalse(parse_issue.parse_body(_body(contact="- [ ] " + parse_issue.CONTACT_TEXT))["contact_ok"])
        self.assertFalse(parse_issue.parse_body(_body(contact=""))["contact_ok"])
        self.assertTrue(parse_issue.parse_body(_body(contact="- [X] " + parse_issue.CONTACT_TEXT))["contact_ok"])

    def test_no_email_field(self):
        """L7: the form collects no email address; the only address is a display line."""
        for i in self.items:
            if i["type"] in ("input", "textarea", "dropdown"):
                self.assertNotRegex(i["text"], r"(?i)e-?mail|@", i["label"])
        self.assertIn("Prefer private contact? justin@viridisconservation.com", self.text)

    def test_required_fields(self):
        req = {i["label"] for i in self.items if "required: true" in i["text"]}
        for label in ("System name", "Model or code link", "Submitter type", "Training cutoff",
                      "Attempts per theorem (k)", "Archive for the default config", "Licence"):
            self.assertIn(label, req)
        for label in ("Affiliation (optional, shown publicly)", "Archive for the extracted config (optional)",
                      "Paper or write-up link (optional)", "Contact", "Dataset revision"):
            self.assertNotIn(label, req)


def _body(**over) -> str:
    vals = {"System name": "Prover-X", "Model or code link": "https://example.org/prover-x",
            "Submitter type": "university lab", "Affiliation (optional, shown publicly)": "_No response_",
            "Training cutoff": "2026-03", "Attempts per theorem (k)": "32", "Dataset revision": "main",
            "Archive for the default config": "[run.zip](https://github.com/user-attachments/files/1/run.zip)",
            "Archive for the extracted config (optional)": "_No response_",
            "Paper or write-up link (optional)": "_No response_",
            "Licence": "- [X] " + parse_issue.LICENCE_TEXT, "Contact": "- [ ] " + parse_issue.CONTACT_TEXT}
    keys = {v: k for k, v in parse_issue.FIELDS.items()}
    for k, v in over.items():
        vals[keys[k]] = v
    return "\n\n".join(f"### {k}\n\n{v}" for k, v in vals.items())


class Parse(unittest.TestCase):
    def test_good_body(self):
        s = parse_issue.parse_body(_body())
        self.assertEqual(s["errors"], [])
        self.assertEqual(s["archives"], {"frozen": "https://github.com/user-attachments/files/1/run.zip"})
        self.assertEqual((s["k"], s["training_cutoff"], s["submitter_type"]), (32, "2026-03", "university lab"))

    def test_bad_values(self):
        for over, frag in ((dict(k="many"), "k"), (dict(training_cutoff="March"), "cutoff"),
                           (dict(licence="- [ ] " + parse_issue.LICENCE_TEXT), "Apache"),
                           (dict(system=""), "system"), (dict(dataset_revision="../x"), "revision"),
                           (dict(archive_default="a https://x.org/a.zip https://x.org/b.zip"), "exactly one")):
            with self.subTest(over=over):
                errs = parse_issue.parse_body(_body(**over))["errors"]
                self.assertTrue(any(frag in e for e in errs), errs)

    def test_text_is_cleaned(self):
        s = parse_issue.parse_body(_body(system="Prover\u0000 <b>X</b>‮ |" + "y" * 300))
        self.assertNotIn("\u0000", s["system"])
        self.assertNotIn("‮", s["system"])
        self.assertLessEqual(len(s["system"]), 100)


class Workflow(unittest.TestCase):
    def setUp(self):
        self.text = WORKFLOW.read_text(encoding="utf-8")
        self.jobs = jobs(self.text)

    def test_issue_text_never_reaches_a_shell(self):
        """L5: no `${{ github.event.issue.* }}` (or comment/label text) inside any run: block."""
        runs = re.findall(r"\n(\s+)run: (?:\|\n((?:\1  .*\n|\s*\n)+)|(.*))", self.text)
        self.assertTrue(runs)
        for indent, block, line in runs:
            code = block or line
            self.assertNotRegex(code, r"\$\{\{[^}]*github\.event\.(issue|comment|label|changes)", code)
            self.assertNotRegex(code, r"\$\{\{[^}]*github\.event\.(pull_request\.(title|body)|head_commit)", code)
        self.assertNotRegex(self.text, r"env:\s*\n(\s+\w+: \$\{\{\s*github\.event\.issue\.(body|title)\b)")
        for script in re.findall(r"python3 -I (bench/\S+\.py|/opt/\S+\.py)", self.text):
            self.assertTrue(script.startswith(("bench/eco_lean_bench/leaderboard/", "/opt/elb-work/bin/")))
        self.assertNotRegex(self.text, r"python3 (?!-I)\S")

    def test_permissions(self):
        """L3: Lean only in jobs without permissions; write scopes only where no submitted code runs."""
        self.assertIn("\npermissions: {}\n", self.text)
        self.assertEqual(set(self.jobs), {"started", "intake", "score", "pr-summary", "publish"})
        for name in ("intake", "score", "pr-summary"):
            self.assertIn("\n    permissions: {}\n", "\n" + self.jobs[name], name)
            self.assertNotIn("GH_TOKEN", self.jobs[name])
            self.assertNotIn("secrets.", self.jobs[name])
        self.assertRegex(self.jobs["started"], r"permissions:\n      issues: write\n    outputs")
        self.assertRegex(self.jobs["publish"], r"permissions:\n      issues: write\n      contents: write\n")
        for name, body in self.jobs.items():
            if name != "publish":
                self.assertNotIn("contents: write", body, name)
            self.assertNotIn("persist-credentials: true", body)
            self.assertEqual(body.count("actions/checkout@"), body.count("persist-credentials: false"), name)
        for name in ("started", "publish"):     # no Lean, no elan, no submitted files
            for word in ("elan", "lake", "score_pin.py", "intake.py"):
                self.assertNotIn(word, self.jobs[name], f"{name} must run no submitted code")
        self.assertIn("score_pin.py prepare", self.jobs["score"])
        self.assertIn("--sandbox-user elb-score", self.jobs["score"])
        self.assertIn("sudo -n -u elb-score", self.jobs["score"])

    def test_concurrency_and_triggers(self):
        """L8: one scoring run at a time for the repository, never cancelled, no schedule."""
        self.assertRegex(self.text, r"\nconcurrency:\n  group: >-\n(?:    .*\n)+?.*'elb-leaderboard'")
        self.assertIn("\n  cancel-in-progress: false\n", self.text)
        self.assertNotIn("schedule", self.text)
        self.assertNotIn("cron", self.text)
        self.assertNotIn("issue_comment", self.text)
        self.assertNotIn("pull_request_target", self.text)
        self.assertIn("types: [opened, edited, labeled]", self.text)
        self.assertIn("timeout-minutes: 350", self.jobs["score"])

    def test_actions_are_pinned(self):
        for ref in re.findall(r"uses: (\S+)", self.text):
            self.assertRegex(ref, r"^[\w.-]+/[\w.-]+@[0-9a-f]{40}$")


if __name__ == "__main__":
    unittest.main()
