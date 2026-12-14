"""Open targets (O1-O5, B4), the .eval_results file (V1-V3, B6), the baseline outreach files (B7), the shipped
eval.yaml (B2), the board staying as it was (B3, R5) and the workflow staying free of secrets (B8).

No Lean and, apart from the two @network tests, no network: the baseline fixtures are the leaderboard
workflow's own pin-result files for issues #238 and #241-#243, the entries it wrote, and the target names of
the dataset commits it scored.
"""
from __future__ import annotations

import copy
import json
import os
import re
import unittest
from pathlib import Path
from unittest import mock

from _helpers import LB, NETWORK, network  # noqa: F401  (puts the scripts on sys.path)

import comments
import eval_results
import open_targets as O
import publish
import render
from test_entry_and_board import H, PIN_A, RUN, SHA, URL, intake
from test_publish import FakeGitHub, event

FIX = LB / "tests" / "fixtures" / "baselines"
BENCH = LB.parent
BASELINES = {241: "deepseek-prover-v2-7b", 242: "goedel-prover-v2-8b", 243: "kimina-prover-distill-8b"}


def jload(p: Path):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def baseline(n: int):
    e = jload(FIX / "entries" / f"{n}.json")
    res = [jload(p) for p in sorted((FIX / "results" / str(n)).glob("*.json"))]
    tg = jload(FIX / "targets" / f"{e['dataset_commit']}.json")
    return e, res, tg


def release(targets: dict[str, dict[str, list[str]]], depth="elementary") -> dict[str, list[dict]]:
    return {cfg: [{"task_id": t, "targets": names, "depth": depth} for t, names in tasks.items()]
            for cfg, tasks in targets.items()}


def credit(issue, date, cfg_credits, scored=None, commit=SHA, version="0.18.0", total=None):
    return {"schema": O.CREDIT_SCHEMA, "issue": issue, "issue_url": f"https://github.com/jdhart81/viridis-canon/issues/{issue}",
            "system": f"S{issue}", "date": date, "bench_version": version, "dataset_commit": commit,
            "workflow_run_id": str(issue), "k": 1,
            "configs": {cfg: {"credited": sorted(c), "solved": len(c), "total": total or 99,
                              "scored_task_ids": sorted(scored or {x.split("::")[0] for x in c})}
                        for cfg, c in cfg_credits.items()}}


class Credits(unittest.TestCase):
    """O1: credits come only from the workflow's result files and must reconcile with them."""

    def test_seeds_are_rebuilt_from_the_workflow_results(self):
        for n in (238, 241, 242, 243):
            e, res, tg = baseline(n)
            c = O.credits_from_results(e, res, tg)
            self.assertEqual(c, jload(LB / "credits_seed" / f"{n}.json"), n)
            for cfg, d in c["configs"].items():
                self.assertEqual((d["solved"], d["total"]), (e["configs"][cfg]["solved"], e["configs"][cfg]["total"]))
                per_task = {}
                for k in d["credited"]:
                    per_task[k.split("::")[0]] = per_task.get(k.split("::")[0], 0) + 1
                self.assertEqual({t: v for t, v in e["configs"][cfg]["tasks_solved"].items() if v}, per_task)

    def test_denominators_are_the_scored_releases(self):
        """339 vs 340: each run's total is the target count of the dataset commit the workflow scored."""
        self.assertEqual(jload(LB / "credits_seed" / "238.json")["configs"]["frozen"]["total"], 339)   # 0.18.0
        for n in BASELINES:
            c = jload(LB / "credits_seed" / f"{n}.json")
            self.assertEqual((c["bench_version"], c["configs"]["frozen"]["total"]), ("0.19.0", 340))
            self.assertNotIn("ELB-E-P29-KindSeparatedCover", c["configs"]["frozen"]["scored_task_ids"])

    def test_count_mismatch_is_refused(self):
        e, res, tg = baseline(242)
        bad = copy.deepcopy(res)
        row = next(r for r in bad[-1]["configs"]["frozen"]["tasks"] if r["status"] == "scored" and r["solved"])
        row["solved"] -= 1
        with self.assertRaises(O.CreditError):
            O.credits_from_results(e, bad, tg)
        bad = copy.deepcopy(res)
        next(r for r in bad[-1]["configs"]["frozen"]["tasks"] if r["status"] == "scored")["failures"]["Nope.x"] = "?"
        with self.assertRaises(O.CreditError):
            O.credits_from_results(e, bad, tg)
        e2 = copy.deepcopy(e)
        e2["configs"]["frozen"]["total"] = 341
        with self.assertRaises(O.CreditError):
            O.credits_from_results(e2, res, tg)

    def test_unscored_row_with_solved_is_refused(self):
        e, res, tg = baseline(238)
        bad = copy.deepcopy(res)
        row = next(r for r in bad[0]["configs"]["frozen"]["tasks"] if r["status"] == "not attempted")
        row["solved"] = 1
        with self.assertRaises(O.CreditError):
            O.credits_from_results(e, bad, tg)


class OpenList(unittest.TestCase):
    """O2, O3: open = current release minus everything credited; first closer by (date, issue)."""

    REL = release({"frozen": {"ELB-1": ["a", "b", "c"], "ELB-2": ["d"], "ELB-NEW": ["n"]},
                   "extracted": {"ELB-X-A": ["p", "q"]}})

    def test_set_difference_and_first_closer(self):
        c1 = credit(7, "2026-12-14", {"frozen": {"ELB-1::a", "ELB-1::b"}, "extracted": {"ELB-X-A::p"}},
                    scored={"ELB-1", "ELB-2", "ELB-X-A"})
        c2 = credit(5, "2026-12-14", {"frozen": {"ELB-1::b"}})
        c3 = credit(9, "2026-12-01", {"frozen": {"ELB-2::d", "ELB-GONE::z"}})       # a task no longer released
        ot = O.compute(self.REL, [c1, c2, c3], "0.20.0")
        opened = {(o["config"], o["task_id"], o["target"]) for o in ot["open"]}
        self.assertEqual(opened, {("default", "ELB-1", "c"), ("default", "ELB-NEW", "n"), ("extracted", "ELB-X-A", "q")})
        self.assertEqual(ot["counts"], {"default": {"open": 2, "total": 5}, "extracted": {"open": 1, "total": 2}})
        closer = {(o["task_id"], o["target"]): o["first_closed_by"]["issue"] for o in ot["closed"]}
        self.assertEqual(closer, {("ELB-1", "a"): 7, ("ELB-1", "b"): 5, ("ELB-2", "d"): 9, ("ELB-X-A", "p"): 7})
        self.assertEqual(ot["runs"], [9, 5, 7])
        # Same records in another order: same answer (O3).
        self.assertEqual(O.compute(self.REL, [c3, c1, c2], "0.20.0"), ot)

    def test_later_target_is_not_attempted_never_failed(self):
        """B4: ELB-NEW arrived after run 7's release, and run 7 left ELB-2 out of its archive."""
        c = credit(7, "2026-12-14", {"frozen": {"ELB-1::a"}}, scored={"ELB-1"})
        ot = O.compute(self.REL, [c], "0.20.0")
        att = {(o["task_id"], o["target"]): o["attempted_by"] for o in ot["open"]}
        self.assertEqual(att[("ELB-1", "b")], [7])          # scored and not closed: attempted
        self.assertEqual(att[("ELB-NEW", "n")], [])         # not in its release: not yet attempted
        self.assertEqual(att[("ELB-2", "d")], [])           # not submitted: not attempted

    def test_baselines_on_the_current_release(self):
        """The real records: the 0.20.0 task is open and unattempted; nothing a run closed is listed open."""
        rel_names = jload(FIX / "targets" / "a53149efa1f6494fa97fcbb1b03516be3fc33090.json")
        rel_names["frozen"]["ELB-E-P13-CommonsDilemma"] = ["Candidate.main"]          # what 0.20.0 adds
        credits = [jload(p) for p in sorted((LB / "credits_seed").glob("*.json"))]
        ot = O.compute(release(rel_names), credits, "0.20.0")
        closed = {f"{o['task_id']}::{o['target']}" for o in ot["closed"]}
        everything = set().union(*(set(d["credited"]) for c in credits for d in c["configs"].values()))
        self.assertEqual(closed, everything)
        new = [o for o in ot["open"] if o["task_id"] == "ELB-E-P13-CommonsDilemma"]
        self.assertEqual([(o["attempted_by"], o["first_release"]) for o in new], [([], "0.20.0")])
        self.assertEqual(ot["counts"]["default"], {"open": 83, "total": 341})
        self.assertEqual(ot["counts"]["extracted"], {"open": 59, "total": 108})
        self.assertEqual(len(ot["open"]) + len(ot["closed"]), 449)


class FirstRelease(unittest.TestCase):
    """O4."""

    LOG = """# Changelog

## 0.4.0 (2026-11-10)

- `default` grows to 51 tasks / 312 theorems: 1 new task / 1 theorem, ELB-E-P1-Insertion. It comes from `P1.Insertion`.
- As a control, ELB-E-P3-CascadedRecovery was rebuilt.

## 0.3.0 (2026-11-07)

- `default` grows to 50 tasks / 311 theorems: 5 new tasks / 5 theorems, added by the engine's `bench` workflow.
- From sealed statements in the engine's public record (one target, `Candidate.main`, each): ELB-E-P1-BitQuad, ELB-E-P2-Tempo.
- Held, not published: ELB-145, ELB-146 (reasons in `data/manifest.json`).

## 0.2.0 (2026-11-06)

- `default` grows from 15 tasks / 90 theorems to 45 tasks / 306 theorems.
"""

    def test_parse(self):
        f = O.first_releases(self.LOG)
        self.assertEqual((f["ELB-E-P1-Insertion"], f["ELB-E-P1-BitQuad"], f["ELB-E-P2-Tempo"], f["ELB-123"]),
                         ("0.4.0", "0.3.0", "0.3.0", "0.1.0"))
        self.assertNotIn("ELB-145", f)                       # held, not added
        self.assertNotIn("ELB-E-P3-CascadedRecovery", f)     # mentioned, not added

    def test_fallbacks(self):
        rel = release({"frozen": {"ELB-150": ["x"], "ELB-145": ["y"], "ELB-E-P1-Insertion": ["z"]}})
        ot = O.compute(rel, [], "0.9.0", changelog=self.LOG)
        got = {o["task_id"]: o["first_release"] for o in ot["open"]}
        # never named after 0.2.0 -> 0.2.0; named (held) but not added -> current version; parsed -> parsed
        self.assertEqual(got, {"ELB-150": "0.2.0", "ELB-145": "0.9.0", "ELB-E-P1-Insertion": "0.4.0"})
        prior = {"open": [{"config": "default", "task_id": "ELB-145", "first_release": "0.5.0"}]}
        self.assertEqual({o["task_id"]: o["first_release"] for o in
                          O.compute(rel, [], "0.9.0", changelog=self.LOG, prior=prior)["open"]}["ELB-145"], "0.5.0")

    def test_v0_1_0_matches_the_frozen_manifest(self):
        self.assertEqual(sorted(O.V0_1_0), sorted(jload(BENCH / "data" / "manifest.json")["task_ids"]))


class Block(unittest.TestCase):
    """O5 / B5, and R5 / B3: the block goes directly under the table and changes nothing else."""

    def ot(self, n_tasks=20):
        rel = release({"frozen": {f"ELB-{100 + i}": [f"t{j}" for j in range(i % 4 + 1)] for i in range(n_tasks)},
                       "extracted": {"ELB-X-A": ["p", "q"]}})
        return O.compute(rel, [], "0.20.0")

    def test_sentence_table_link(self):
        lines = O.block(self.ot())
        self.assertTrue(lines[0].startswith("**Open targets:** 50 of 50 `default` and 2 of 2 `extracted` theorems"))
        self.assertEqual(lines[0].count(". "), 0)                         # one sentence
        rows = [l for l in lines if re.match(r"^\| ELB-", l)]
        self.assertEqual(len(rows), O.BLOCK_ROWS)
        self.assertEqual(lines[2], "| Task | Open | Depth |")
        counts = [int(r.split("|")[2]) for r in rows]
        self.assertEqual(counts, sorted(counts, reverse=True))
        self.assertIn(f"[open_targets.json]({O.OPEN_TARGETS_URL})", lines[-1])
        self.assertIn("(6 more tasks)", lines[-1])
        self.assertEqual(O.block(None), [])

    def test_board_unchanged_except_the_block(self):
        from test_entry_and_board import entry
        e1, e2 = entry(), entry()
        e2["issue"], e2["issue_url"] = 43, "https://github.com/jdhart81/viridis-canon/issues/43"
        e2["configs"]["frozen"]["solved"] = 1
        board = render.build_board([e1, e2])
        before = render.markdown(board)
        self.assertEqual(render.markdown(board, None), before)
        blk = O.block(self.ot())
        after = render.markdown(board, blk)
        b_lines, a_lines = before.split("\n"), after.split("\n")
        table_end = max(i for i, l in enumerate(b_lines) if l.startswith("| "))
        self.assertEqual(a_lines[: table_end + 2], b_lines[: table_end + 2])            # table untouched
        self.assertEqual(a_lines[table_end + 2: table_end + 2 + len(blk)], blk)          # block right under it
        self.assertEqual(a_lines[table_end + 3 + len(blk):], b_lines[table_end + 2:])    # rest untouched
        self.assertEqual(json.dumps(render.build_board([e1, e2])), json.dumps(board))


class EvalResults(unittest.TestCase):
    """V1-V3 / B6 and B7."""

    def test_value_is_recomputed_from_the_results(self):
        for n in BASELINES:
            e, res, tg = baseline(n)
            c = O.credits_from_results(e, res, tg)
            y = eval_results.yaml_text(e, c)
            self.assertEqual(y, eval_results.yaml_text(e))           # entry and result files agree
            for cfg in ("frozen", "extracted"):
                pct = round(len(c["configs"][cfg]["credited"]) * 1000 / c["configs"][cfg]["total"]) / 10
                self.assertIn(f"    task_id: {cfg}\n    revision: {e['dataset_commit']}\n  value: {pct}\n", y)
            self.assertIn(f"    url: https://github.com/jdhart81/viridis-canon/issues/{n}\n", y)
            self.assertIn('  notes: "pass@k=8, Lean kernel + axiom audit, scored on v0.19.0"\n', y)

    def test_known_values_and_rounding(self):
        self.assertEqual([eval_results.percent(a, b) for a, b in ((216, 340), (241, 340), (235, 340), (39, 108),
                                                                  (1, 8), (0, 5), (5, 5))],
                         ["63.5", "70.9", "69.1", "36.1", "12.5", "0.0", "100.0"])
        self.assertEqual(eval_results.percent(1, 16), "6.3")        # 6.25: half-up, not banker's

    def test_disagreeing_record_gives_no_file(self):
        e, res, tg = baseline(242)
        c = O.credits_from_results(e, res, tg)
        c["configs"]["frozen"]["solved"] -= 1
        c["configs"]["frozen"]["credited"].pop()
        with self.assertRaises(ValueError):
            eval_results.yaml_text(e, c)
        self.assertNotIn("```yaml", comments.result(e, True, c))

    def test_outreach_files_are_built_by_the_same_code(self):
        folder = BENCH / "outreach" / "eval_results"
        self.assertEqual(sorted(p.name for p in folder.glob("*.yaml")), sorted(f"{v}.yaml" for v in BASELINES.values()))
        for n, name in BASELINES.items():
            e, _, _ = baseline(n)
            c = jload(LB / "credits_seed" / f"{n}.json")
            self.assertEqual((folder / f"{name}.yaml").read_text(encoding="utf-8"), eval_results.yaml_text(e, c))


EVAL_YAML_SKELETON = ["name: Eco-Lean Bench", "description: >", "leaderboard:", "  base_models_only: false", "tasks:",
                      "  - id: frozen", "    config: default", "    split: test",
                      "  - id: extracted", "    config: extracted", "    split: test"]


def check_eval_yaml(text: str) -> None:
    """B2: exactly the scratch file's fields; the description names the kernel scorer and claims no score."""
    top = [l for l in text.splitlines() if l.strip() and not l.startswith("  ") or l.startswith(("  base", "  - ", "    "))]
    assert top == EVAL_YAML_SKELETON, top
    desc = text.split("description: >", 1)[1].split("\nleaderboard:", 1)[0]
    assert "scorer/score.py --kernel" in desc, "description does not name the kernel scorer"
    assert not re.search(r"\d+(\.\d+)?\s*%|\b\d+\s*/\s*\d+\b|state of the art|SOTA", desc), "description claims a score"


class EvalYaml(unittest.TestCase):
    """B2. The file is generated and shipped by the dataset release (viridis-engine B17), not by this repository."""

    GOOD = ("name: Eco-Lean Bench\ndescription: >\n  Lean 4 theorems. The score is the percentage of target theorems\n"
            "  the kernel accepts, checked with `scorer/score.py --kernel` and an axiom audit.\n\n"
            "leaderboard:\n  base_models_only: false\n\ntasks:\n  - id: frozen\n    config: default\n    split: test\n"
            "  - id: extracted\n    config: extracted\n    split: test\n")

    def test_checker(self):
        check_eval_yaml(self.GOOD)
        for bad in (self.GOOD.replace("false", "true"), self.GOOD.replace("id: frozen", "id: default"),
                    self.GOOD.replace("`scorer/score.py --kernel`", "the scorer"),
                    self.GOOD.replace("an axiom audit.", "an axiom audit. Best: 70.9%."),
                    self.GOOD + "  - id: theorems\n    config: theorems\n    split: test\n"):
            with self.assertRaises(AssertionError):
                check_eval_yaml(bad)

    @network
    def test_hub_file_matches_the_scratch_file(self):
        import _hf
        got = {}
        for repo in ("viridis-research/eco-lean-bench", "jdhart81/eco-lean-bench-baselines"):
            got[repo] = _hf._get(f"https://huggingface.co/datasets/{repo}/resolve/main/eval.yaml").decode("utf-8")
            check_eval_yaml(got[repo])
        self.assertEqual(*got.values())


class Workflow(unittest.TestCase):
    """B8: no secrets, no new service, nothing enabled; the open targets reuse the publish job's access."""

    def test_no_secrets_and_only_known_hosts(self):
        wf = (LB.parent.parent.parent / ".github" / "workflows" / "eco-lean-bench-leaderboard.yml").read_text()
        self.assertNotIn("secrets.", wf)
        for f in ("open_targets.py", "eval_results.py", "_hf.py", "publish.py"):
            hosts = set(re.findall(r"https://([a-z0-9.-]+)", (LB / f).read_text()))
            self.assertLessEqual(hosts, {"huggingface.co", "api.github.com", "github.com",
                                         "raw.githubusercontent.com"}, f)


class PublishFlow(unittest.TestCase):
    """B4 end to end against the fake GitHub: credits written, open targets recomputed, seeds used, withdrawal."""

    MAIN = "d" * 40

    def setUp(self):
        import tempfile
        self.tmp = Path(tempfile.mkdtemp())
        patches = [mock.patch.dict(os.environ, {"GITHUB_RUN_ID": RUN, "GITHUB_REPOSITORY": "jdhart81/viridis-canon",
                                                "GITHUB_SERVER_URL": "https://github.com", "ELB_SCORING": "true"}),
                   mock.patch.object(publish._hf, "current_version", return_value="0.18.0"),
                   mock.patch.object(publish._hf, "benchmark_listed", return_value=False),
                   mock.patch.object(publish._hf, "resolve", return_value=self.MAIN),
                   mock.patch.object(publish._hf, "changelog", return_value=""),
                   mock.patch.object(publish._hf, "task_targets", side_effect=self.tasks),
                   mock.patch.object(publish, "SEEDS", self.tmp / "seeds")]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        (self.tmp / "seeds").mkdir()

    def tasks(self, sha):
        rel = {"frozen": [{"task_id": "ELB-1", "targets": ["a", "b", "c"], "depth": "substantial"},
                          {"task_id": "ELB-2", "targets": ["d", "e"], "depth": "elementary"}],
               "extracted": [{"task_id": "ELB-X-A", "targets": ["p", "q", "r", "s"], "depth": "substantial"}]}
        if sha == self.MAIN:
            rel["frozen"].append({"task_id": "ELB-3", "targets": ["n"], "depth": "elementary"})
        return rel

    def results(self):
        def res(pin, cfg, rows):
            return {"schema": "eco-lean-bench-pin-result/1", "pin": pin, "workflow_run_id": RUN, "workflow_run_url": URL,
                    "dataset_commit": SHA, "bench_version": "0.18.0", "scorer_sha256": H, "network_cut": True,
                    "errors": [], "configs": {cfg: {"mode": "kernel", "authoritative": True, "bench_version": "0.18.0",
                                                    "tasks_sha256": H, "solved": sum(r["solved"] for r in rows),
                                                    "tasks": rows}}}
        from test_entry_and_board import PIN_B
        return [res(PIN_A, "frozen", [
                    {"task_id": "ELB-1", "solved": 2, "targets": 3, "status": "scored", "failures": {"c": "x"}},
                    {"task_id": "ELB-2", "solved": 2, "targets": 2, "status": "scored", "failures": {}}]),
                res(PIN_B, "extracted", [
                    {"task_id": "ELB-X-A", "solved": 1, "targets": 4, "status": "scored",
                     "failures": {"q": "x", "r": "x", "s": "x"}}])]

    def artifacts(self):
        d = self.tmp / "a"
        (d / "elb-intake").mkdir(parents=True, exist_ok=True)
        (d / "elb-intake" / "intake.json").write_text(json.dumps(intake()))
        for i, r in enumerate(self.results()):
            (d / f"elb-pin-{i}").mkdir(exist_ok=True)
            (d / f"elb-pin-{i}" / f"pin-result-{i}.json").write_text(json.dumps(r))
        return d

    def test_verified_submission_closes_targets_and_is_named(self):
        gh = FakeGitHub()
        publish.cmd_publish(gh, event(), self.artifacts(), "2026-12-13T10:00:00Z")
        files = gh.branch_files()
        self.assertEqual(set(files), {"entries/42.json", "credits/42.json", "leaderboard.json", "LEADERBOARD.md",
                                      "open_targets.json"})
        ot = json.loads(files["open_targets.json"])
        self.assertEqual(ot["counts"], {"default": {"open": 2, "total": 6}, "extracted": {"open": 3, "total": 4}})
        self.assertEqual({(o["task_id"], o["target"], tuple(o["attempted_by"])) for o in ot["open"] if o["config"] == "default"},
                         {("ELB-1", "c", (42,)), ("ELB-3", "n", ())})
        self.assertTrue(all(o["first_closed_by"]["issue"] == 42 for o in ot["closed"]))
        md = files["LEADERBOARD.md"]
        self.assertIn("**Open targets:** 2 of 6 `default` and 3 of 4 `extracted`", md)
        self.assertLess(md.index("| 1 | [Prover-X]"), md.index("**Open targets:**"))
        body = gh.comments[42][-1]["body"]
        self.assertIn("  value: 80.0\n", body)        # 4 of 5 targets at the scored commit, not of the 6 now released
        # board rows are exactly what the board alone gives (B3)
        board = json.loads(files["leaderboard.json"])
        self.assertEqual(board, render.build_board([json.loads(files["entries/42.json"])], set(), "0.18.0",
                                                   "2026-12-13T10:00:00Z"))

        gh.issue_labels[42].add("elb-withdrawn")
        with mock.patch.dict(os.environ, {"ELB_SCORING": ""}):
            publish.cmd_publish(gh, event("labeled"), self.tmp / "none", "2026-12-14T10:00:00Z")
        files = gh.branch_files()
        self.assertNotIn("credits/42.json", files)
        self.assertEqual(json.loads(files["open_targets.json"])["counts"]["default"], {"open": 6, "total": 6})

    def test_seed_is_used_only_for_its_own_run(self):
        gh = FakeGitHub()
        publish.cmd_publish(gh, event(), self.artifacts(), "2026-12-13T10:00:00Z")
        entry = json.loads(gh.branch_files()["entries/42.json"])
        seed = json.loads(gh.branch_files()["credits/42.json"])
        # Drop the branch's credit record; a seed for another run is ignored, the matching one is restored.
        head, files = publish.read_branch(gh)
        publish.write_branch(gh, head, {"credits/42.json": None}, "drop")
        wrong = dict(seed, workflow_run_id="999")
        (self.tmp / "seeds" / "42.json").write_text(json.dumps(wrong))
        with mock.patch.dict(os.environ, {"ELB_SCORING": ""}):
            publish.cmd_publish(gh, {}, self.tmp / "none", "2026-12-14T10:00:00Z")
        self.assertNotIn("credits/42.json", gh.branch_files())
        (self.tmp / "seeds" / "42.json").write_text(json.dumps(seed))
        with mock.patch.dict(os.environ, {"ELB_SCORING": ""}):
            publish.cmd_publish(gh, {}, self.tmp / "none", "2026-12-15T10:00:00Z")
        self.assertEqual(json.loads(gh.branch_files()["credits/42.json"]), seed)
        self.assertEqual(entry["workflow_run_id"], seed["workflow_run_id"])

    def test_hub_down_keeps_the_previous_list(self):
        gh = FakeGitHub()
        publish.cmd_publish(gh, event(), self.artifacts(), "2026-12-13T10:00:00Z")
        before = gh.branch_files()["open_targets.json"]
        with mock.patch.object(publish._hf, "resolve", side_effect=OSError("down")), \
                mock.patch.dict(os.environ, {"ELB_SCORING": ""}):
            publish.cmd_publish(gh, {}, self.tmp / "none", "2026-12-14T10:00:00Z")
        files = gh.branch_files()
        self.assertEqual(files["open_targets.json"], before)
        self.assertIn("**Open targets:**", files["LEADERBOARD.md"])


@unittest.skipUnless(NETWORK, "network test: set ELB_NETWORK=1")
class LiveRelease(unittest.TestCase):
    def test_current_release_parses_and_every_task_gets_a_version(self):
        import _hf
        sha = _hf.resolve("main")
        ot = O.compute(_hf.task_targets(sha), [jload(p) for p in sorted((LB / "credits_seed").glob("*.json"))],
                       _hf.current_version(sha), sha, _hf.changelog(sha))
        self.assertTrue(all(re.fullmatch(r"\d+\.\d+\.\d+", o["first_release"]) for o in ot["open"] + ot["closed"]))


if __name__ == "__main__":
    unittest.main()
