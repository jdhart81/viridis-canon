"""Dataset card Leaderboard section (card.py C1-C7) and the Team field, against the four baseline entries."""
from __future__ import annotations

import copy
import json
import re
import unittest
from pathlib import Path

from _helpers import LB, ROOT  # noqa: F401  (puts the scripts on sys.path)

import card
import parse_issue
import render
from test_form_and_workflow import _body

FIX = LB / "tests" / "fixtures"
LIVE_CARD = FIX / "card" / "README.v0.23.0.md"      # the Hub card as published at v0.23.0
FORM = ROOT / ".github" / "ISSUE_TEMPLATE" / "eco-lean-bench-submission.yml"


def entries() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((FIX / "baselines" / "entries").glob("*.json"))]


def board(es=None, current="0.23.0") -> dict:
    return render.build_board(entries() if es is None else es, set(), current)


def rows_by_issue(md: str) -> dict[int, list[str]]:
    out = {}
    for line in md.splitlines():
        m = re.search(r"/issues/(\d+)\)", line)
        if line.startswith("| ") and m:
            out[int(m.group(1))] = [c.strip() for c in line.strip("|").split(" | ")]
    return out


class Percent(unittest.TestCase):
    def test_i4_percent_values(self):
        for (n, d), p in {(241, 340): "70.9", (235, 340): "69.1", (216, 340): "63.5", (20, 339): "5.9",
                          (39, 108): "36.1", (27, 108): "25.0", (3, 108): "2.8"}.items():
            self.assertEqual(f"{card.pct(n, d):.1f}", p, (n, d))
            self.assertEqual(card.cell({"solved": n, "total": d}), f"{n}/{d} ({p}%)")

    def test_i4_percent_comes_from_stored_result(self):
        es = entries()
        es[0]["configs"]["frozen"]["solved"] = 100          # change the stored result: the cell follows
        r = rows_by_issue(card.table(board(es)["entries"]))[es[0]["issue"]]
        self.assertEqual(r[3], f"100/{es[0]['configs']['frozen']['total']} "
                               f"({round(100 / es[0]['configs']['frozen']['total'] * 100, 1):.1f}%)")

    def test_missing_extracted_is_dash(self):
        self.assertEqual(card.cell(None), "—")


class Ranking(unittest.TestCase):
    def test_i5_today(self):
        ranks = {r["issue"]: rank for rank, r in card.ranked(board()["entries"])}
        self.assertEqual(ranks, {242: "1", 243: "2", 241: "3", 238: "—"})
        order = [r["issue"] for _, r in card.ranked(board()["entries"])]
        self.assertEqual(order, [242, 243, 241, 238])

    def test_i5_newer_version_is_its_own_group(self):
        es = entries()
        new = copy.deepcopy(next(e for e in es if e["issue"] == 241))
        new.update(issue=300, issue_url="https://github.com/jdhart81/viridis-canon/issues/300", bench_version="0.23.0")
        new["configs"]["frozen"]["solved"] = 5                     # lower than every 0.19.0 row, still ranked 1
        got = [(rank, r["issue"]) for rank, r in card.ranked(board(es + [new])["entries"])]
        self.assertEqual(got, [("1", 300), ("1", 242), ("2", 243), ("3", 241), ("—", 238)])

    def test_i5_tie_broken_by_extracted(self):
        es = entries()
        for e in es:
            if e["issue"] in (243, 241):
                e["configs"]["frozen"]["solved"] = 235
        e241 = next(e for e in es if e["issue"] == 241)
        e241["configs"]["extracted"]["solved"] = 30               # 241 now beats 243 (27) on extracted
        ranks = {r["issue"]: rank for rank, r in card.ranked(board(es)["entries"])}
        self.assertEqual((ranks[241], ranks[243]), ("2", "3"))

    def test_probe_flag_is_never_ranked(self):
        es = entries()
        p = next(e for e in es if e["issue"] == 238)
        p["model_link"] = "https://example.org/other"
        p["probe"] = True
        p["bench_version"] = "0.19.0"
        p["configs"]["frozen"]["solved"] = 999                    # even at the top, a probe has no rank
        got = [(rank, r["issue"]) for rank, r in card.ranked(board(es)["entries"])]
        self.assertEqual(got, [("1", 242), ("2", 243), ("3", 241), ("—", 238)])


class Rows(unittest.TestCase):
    def test_i3_existing_rows_keep_every_value(self):
        rows = rows_by_issue(card.table(board()["entries"]))
        for e in entries():
            r = rows[e["issue"]]
            fz, ex = e["configs"]["frozen"], e["configs"]["extracted"]
            self.assertIn(f"]({e['issue_url']})", r[1])
            self.assertTrue(r[3].startswith(f"{fz['solved']}/{fz['total']} "))
            self.assertTrue(r[4].startswith(f"{ex['solved']}/{ex['total']} "))
            self.assertEqual(r[5], f"pass@{e['k']}")
            self.assertEqual(r[6], e["bench_version"])
            self.assertEqual(r[7], e["date"])

    def test_system_cell_drops_baseline_tag(self):
        rows = rows_by_issue(card.table(board()["entries"]))
        self.assertEqual(rows[242][1], "[Goedel-Prover-V2-8B](https://github.com/jdhart81/viridis-canon/issues/242)")
        self.assertEqual(rows[238][1], "[One-tactic probe](https://github.com/jdhart81/viridis-canon/issues/238)")
        for r in rows.values():
            self.assertNotIn("baseline", r[1])
            self.assertNotIn("scored on", r[1])

    def test_team_rules(self):
        rows = rows_by_issue(card.table(board()["entries"]))
        for n in (242, 243, 241, 238):
            self.assertEqual(rows[n][2], "Viridis Research (baseline)")
        base = {"system": "Prover-X", "affiliation": "", "team": "", "submitter": ""}
        self.assertEqual(card.team({**base, "submitter": "octo_cat"}), "octo\\_cat")
        self.assertEqual(card.team({**base, "submitter": "a", "affiliation": "Uni B"}), "Uni B")
        self.assertEqual(card.team({**base, "submitter": "a", "affiliation": "Uni B", "team": "Lab C"}), "Lab C")
        self.assertEqual(card.team(base), "—")
        self.assertEqual(card.team({**base, "team": "<b>x|y</b>"}), "&lt;b&gt;x\\|y&lt;/b&gt;")


class Users(unittest.TestCase):
    def test_i6_shipped_file_is_empty(self):
        users = json.loads((LB / "users.json").read_text(encoding="utf-8"))
        self.assertEqual(users, [])
        self.assertEqual(card.users_block(users), "_No outside users listed yet._")

    def test_i6_two_entries_in_date_order(self):
        users = [{"name": "Lab Two", "url": None, "use": "held-out set", "added": "2027-02-01"},
                 {"name": "Lab One", "url": "https://example.edu/lab", "use": "teaching", "added": "2027-01-15"}]
        self.assertEqual(card.users_block(users),
                         "- [Lab One](https://example.edu/lab): teaching\n- Lab Two: held-out set")

    def test_bad_users_are_refused(self):
        for bad in ({}, [{"name": "x", "url": "http://x", "use": "u", "added": "2027-01-01"}],
                    [{"name": "x", "url": None, "use": "u", "added": "Jan 1"}],
                    [{"name": "x", "url": None, "use": "u", "added": "2027-01-01", "email": "e"}]):
            with self.assertRaises(card.UsersError):
                card.users_block(bad)


class Card(unittest.TestCase):
    def setUp(self):
        self.live = LIVE_CARD.read_text(encoding="utf-8")
        self.out = card.splice(self.live, card.section(board(), []))

    @staticmethod
    def outside(text: str) -> str:
        return text[:text.index("## Leaderboard\n")] + text[text.index("## Contamination\n"):]

    def test_i8_only_leaderboard_section_changes(self):
        self.assertNotEqual(self.out, self.live)
        self.assertEqual(self.outside(self.out), self.outside(self.live))
        self.assertTrue(self.out.startswith("---\npretty_name: Eco-Lean Bench\n"))
        self.assertIn("version 0.23.0", self.out)

    def test_section_text_and_markers(self):
        sec = self.out[self.out.index("## Leaderboard\n"):self.out.index("## Contamination\n")]
        for needle in ("<!-- leaderboard:start -->\n| Rank | System | Team | Default solved | Extracted solved "
                       "| pass@k | Scored on | Date |", "<!-- leaderboard:end -->",
                       "<!-- users:start -->\n_No outside users listed yet._\n<!-- users:end -->",
                       "**The first outside run will be the first name on this board.**", "### Add your run",
                       "### Using Eco-Lean Bench?"):
            self.assertIn(needle, sec)
        self.assertEqual(sec.count("](https://viridisconservation.com/findings"), 1)        # change 6
        for gone in ("What Viridis Research is finding", "[Full board]", "where the bench and its scorer were first"):
            self.assertNotIn(gone, sec)

    def test_splice_is_idempotent_and_strict(self):
        self.assertEqual(card.splice(self.out, card.section(board(), [])), self.out)
        with self.assertRaises(ValueError):
            card.splice("# no sections\n", "x")


class TeamField(unittest.TestCase):
    LABEL = "Team or lab name (shown on the board)"

    def test_i7_form_adds_only_optional_team(self):
        text = FORM.read_text(encoding="utf-8")
        labels = re.findall(r"\n      label: (.+)", text)
        self.assertEqual([l for l in labels if not l.startswith(("I can share", "Viridis Research may"))], [
            "System name", "Model or code link", "Submitter type", "Affiliation (optional, shown publicly)",
            self.LABEL, "Training cutoff", "Attempts per theorem (k)", "Dataset revision",
            "Archive for the default config", "Archive for the extracted config (optional)",
            "Paper or write-up link (optional)", "Licence", "Contact"])
        chunk = text.split("    id: team\n", 1)[1].split("  - type:", 1)[0]
        self.assertIn("required: false", chunk)
        self.assertNotRegex(chunk, r"(?i)e-?mail|@")
        self.assertNotIn("team", parse_issue.REQUIRED)

    def test_workflow_stores_team_handle_and_probe(self):
        import build_entry
        import test_entry_and_board as teb
        rec = teb.intake()
        rec["submission"].update(team="Lab X", submitter="octocat")
        e = build_entry.build(rec, teb.results(), teb.RUN, teb.URL, "2026-12-13")
        self.assertEqual((e["team"], e["submitter"], "probe" in e), ("Lab X", "octocat", False))
        self.assertEqual(render.build_board([e], set(), e["bench_version"])["entries"][0]["team"], "Lab X")
        rec["mode"] = "probe"
        self.assertIs(build_entry.build(rec, teb.results(), teb.RUN, teb.URL, "2026-12-13")["probe"], True)

    def test_parser_reads_team(self):
        self.assertEqual(parse_issue.parse_body(_body(team="  Lab   X "))["team"], "Lab X")
        self.assertEqual(parse_issue.parse_body(_body(team="_No response_"))["team"], "")
        self.assertEqual(parse_issue.parse_body(_body())["team"], "")


if __name__ == "__main__":
    unittest.main()
