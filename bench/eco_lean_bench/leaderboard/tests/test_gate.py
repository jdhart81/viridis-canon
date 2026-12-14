"""L4: the text gate. Offline tests use a small synthetic task; network tests use the real dataset."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _helpers import CHALLENGE, LB, SOLVED, TASK, dataset, network, scorer

import gate
import make_probe_fixture


def run_gate(text: str, task: dict = TASK) -> list[str]:
    lt, sc = scorer()
    return gate.gate_file(task, text, lt, sc.FORBIDDEN_TOKENS)


def in_proof(snippet: str) -> str:
    return SOLVED.replace("  simp [double]", "  simp [double]\n  " + snippet)


ALL_BANNED = tuple(dict.fromkeys(gate.BANNED + scorer()[1].FORBIDDEN_TOKENS))


class GateBasics(unittest.TestCase):
    def test_challenge_and_solution_pass(self):
        self.assertEqual(run_gate(CHALLENGE), [])
        self.assertEqual(run_gate(SOLVED), [])

    def test_each_banned_token_is_rejected(self):
        for tok in ALL_BANNED:
            with self.subTest(tok=tok):
                self.assertTrue(run_gate(in_proof(f"{tok} foo")), tok)

    def test_banned_token_in_comment_or_string_passes(self):
        for tok in ALL_BANNED:
            with self.subTest(tok=tok):
                self.assertEqual(run_gate(in_proof(f"-- {tok}")), [])
                self.assertEqual(run_gate(in_proof(f"/- {tok} -/ skip")), [])
                self.assertEqual(run_gate(in_proof(f'have : "{tok}" = "{tok}" := rfl')), [])

    def test_banned_token_as_top_level_command(self):
        self.assertTrue(run_gate(SOLVED + '\n#eval IO.println "x"\n'))
        self.assertTrue(run_gate(SOLVED + "\nrun_cmd pure ()\n"))
        self.assertTrue(run_gate("#exit\n" + SOLVED))

    def test_changed_import_is_rejected(self):
        self.assertTrue(run_gate(SOLVED.replace("Mathlib.Data.Real.Basic", "Mathlib")))
        self.assertTrue(run_gate("import Lean\n" + SOLVED))

    def test_changed_or_dropped_def_is_rejected(self):
        self.assertTrue(run_gate(SOLVED.replace("2 * x", "x + x")))
        self.assertTrue(run_gate(SOLVED.replace("def double (x : ℝ) : ℝ := 2 * x", "")))

    def test_new_set_option_is_rejected(self):
        self.assertTrue(run_gate(SOLVED.replace("set_option autoImplicit false",
                                                "set_option autoImplicit false\nset_option maxHeartbeats 0")))
        self.assertTrue(run_gate(in_proof("set_option maxRecDepth 99999 in simp")))
        self.assertEqual(run_gate(SOLVED.replace("namespace Demo", "set_option linter.unusedTactic false\n\n"
                                                                     "namespace Demo")), [])

    def test_open_lean_is_rejected(self):
        self.assertTrue(run_gate(SOLVED.replace("namespace Demo", "namespace Demo\nopen Lean")))
        self.assertTrue(run_gate(in_proof("open Lean.Elab.Tactic in simp")))
        self.assertTrue(run_gate(in_proof("open Real Lean in simp")))

    def test_extra_top_level_commands_are_rejected(self):
        self.assertTrue(run_gate(SOLVED.replace("namespace Demo", "namespace Demo\nattribute [simp] double")))
        self.assertTrue(run_gate(SOLVED.replace("namespace Demo", "namespace Demo\nopen Real")))
        self.assertTrue(run_gate("garbage\n" + SOLVED))

    def test_nothing_hides_inside_a_proof(self):
        self.assertTrue(run_gate(in_proof("instance : Inhabited ℝ := ⟨1⟩")))
        self.assertTrue(run_gate(in_proof("def sneaky : ℕ := 3")))
        self.assertTrue(run_gate(SOLVED.replace("  simp [double]", "  simp [double]\nfoo_bar")))

    def test_helper_theorems_and_fresh_definitions_pass(self):
        helper = ("theorem helper (x : ℝ) : double x = 2 * x := rfl\n\n"
                  "def triple (x : ℝ) : ℝ := 3 * x\n\n"
                  "instance : Inhabited (Fin 3 → ℝ) := ⟨fun _ => triple 0⟩\n\n")
        ok = SOLVED.replace("theorem double_add", "def quad (x : ℝ) : ℝ := 4 * x\n\n"
                            "instance : Nonempty {x : ℝ // quad x = 0} := ⟨⟨0, by simp [quad]⟩⟩\n\n"
                            "theorem helper (x : ℝ) : double x = 2 * x := rfl\n\ntheorem double_add")
        self.assertEqual(run_gate(ok), [])
        bad = SOLVED.replace("theorem double_add", helper + "theorem double_add")
        self.assertTrue(any("instance" in r for r in run_gate(bad)))

    def test_helper_def_cannot_shadow_a_challenge_name(self):
        self.assertTrue(run_gate(SOLVED.replace("theorem double_add", "def y : ℝ := 0\n\ntheorem double_add")))

    def test_helper_sections_ok_but_not_around_targets(self):
        ok = SOLVED.replace("theorem double_add", "section Helpers\nvariable (z : ℝ)\n"
                            "theorem h1 : double z = 2 * z := rfl\nend Helpers\n\ntheorem double_add")
        self.assertEqual(run_gate(ok), [])
        bad = SOLVED.replace("theorem double_add", "section Helpers\nvariable (z : ℝ)\ntheorem double_add") \
                    .replace("end Demo", "end Helpers\n\nend Demo")
        self.assertTrue(run_gate(bad))
        bad2 = SOLVED.replace("theorem double_zero", "open Classical in\ntheorem double_zero")
        self.assertTrue(run_gate(bad2))


@network
class GateOnTheDataset(unittest.TestCase):
    """Every certified reference proof, every challenge and the probe fixture pass the gate."""

    @classmethod
    def setUpClass(cls):
        import _common
        cls.elb = dataset()
        cls.lt, cls.sc = _common.load_scorer(cls.elb / "scorer")
        cls.refs = Path(tempfile.mkdtemp(prefix="elb-refs-"))
        subprocess.run([sys.executable, "-I", str(cls.elb / "scorer" / "fetch_references.py"),
                        "--cache", str(cls.refs / "cache"), "--out", str(cls.refs / "out")], check=True)

    def tasks(self):
        for f in ("tasks.jsonl", "extracted.jsonl"):
            for line in (self.elb / "data" / f).read_text(encoding="utf-8").splitlines():
                if line.strip():
                    yield json.loads(line)

    def test_reference_proofs_pass(self):
        n = 0
        for t in self.tasks():
            with self.subTest(task=t["task_id"]):
                ref = (self.refs / "out" / f"{t['task_id']}.lean").read_text(encoding="utf-8")
                self.assertEqual(gate.gate_file(t, ref, self.lt, self.sc.FORBIDDEN_TOKENS), [])
                n += 1
        m = json.loads((self.elb / "data" / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(n, sum(m["configs"][c]["counts"]["tasks"] for c in ("frozen", "extracted")))

    def test_challenges_pass(self):
        for t in self.tasks():
            with self.subTest(task=t["task_id"]):
                self.assertEqual(gate.gate_file(t, t["challenge"], self.lt, self.sc.FORBIDDEN_TOKENS), [])

    def test_probe_fixture_passes(self):
        out = Path(tempfile.mkdtemp(prefix="elb-probe-"))
        exp = make_probe_fixture.build(self.elb, out)
        totals = {c: sum(len(t["targets"]) for t in self.tasks() if t["config"] == c) for c in ("frozen", "extracted")}
        # L12: the probe's solved counts are fixed; the totals follow the release (339 at 0.18.0, 341 at 0.20.0).
        self.assertEqual(exp, {"frozen": {"solved": 20, "total": totals["frozen"]},
                               "extracted": {"solved": 3, "total": totals["extracted"]}})
        tasks = {t["task_id"]: t for t in self.tasks()}
        for p in sorted(out.rglob("*.lean")):
            with self.subTest(file=p.name):
                self.assertEqual(gate.gate_file(tasks[p.stem], p.read_text(encoding="utf-8"), self.lt,
                                                self.sc.FORBIDDEN_TOKENS), [])


if __name__ == "__main__":
    unittest.main()
