"""End to end with a stand-in `lake` (no Lean): intake -> score_pin -> build_entry -> render.

The network test downloads the real dataset and runs the probe fixture through
the real scorer, with a stand-in `lake` that reports permitted axioms for every
`#print axioms` line, so kernel mode reduces to the scorer's precheck. The real
kernel run happens in the pull-request workflow.
"""
from __future__ import annotations

import json
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from _helpers import dataset, network

import build_entry
import intake
import render
import score_pin

STAND_IN_LAKE = """#!/usr/bin/env python3
import re, sys
args = sys.argv[1:]
if args[:3] == ["exe", "cache", "get"]:
    sys.exit(0)
if args[:2] == ["env", "lean"]:
    text = open(args[2], encoding="utf-8").read()
    for q in re.findall(r"^#print axioms (\\S+)$", text, re.M):
        print(f"'{q}' depends on axioms: [propext]")
    sys.exit(0)
sys.exit(2)
"""


def stand_in_lake(tmp: Path) -> Path:
    b = tmp / "fakebin"
    b.mkdir()
    lake = b / "lake"
    lake.write_text(STAND_IN_LAKE, encoding="utf-8")
    lake.chmod(lake.stat().st_mode | stat.S_IEXEC)
    return b


class FinishValidation(unittest.TestCase):
    STATE = {"configs": {"frozen": ["ELB-1"]}, "tasks_sha256": {"frozen": "h"}, "pin": {}, "dataset_commit": "c",
             "bench_version": "0.18.0", "scorer_sha256": "s", "network_cut": True}

    def raw(self, solved=1, targets=2, ids=("ELB-1",), sha="h"):
        return {"frozen": {"mode": "kernel", "authoritative": True, "tasks_sha256": sha,
                           "tasks": [{"task_id": i, "solved": solved, "targets": targets} for i in ids]}}

    def test_ok(self):
        r = score_pin.finish(self.STATE, self.raw(), "7", "https://x")
        self.assertEqual((r["errors"], r["configs"]["frozen"]["solved"], r["workflow_run_id"]), ([], 1, "7"))

    def test_malformed_or_foreign_results(self):
        for raw in (self.raw(solved=3), self.raw(solved=-1), self.raw(ids=("ELB-2",)), self.raw(sha="x"), {},
                    {"error": "cache get failed"}):
            with self.subTest(raw=raw):
                self.assertTrue(score_pin.finish(self.STATE, raw, "7", "https://x")["errors"])
        with self.assertRaises(SystemExit):
            score_pin.finish(self.STATE, self.raw(), "", "https://x")


@network
class ProbeFlow(unittest.TestCase):
    def test_probe_fixture_end_to_end(self):
        tmp = Path(tempfile.mkdtemp(prefix="elb-flow-"))
        elb = dataset()

        def local_download(sha, dest):
            import shutil
            shutil.copytree(elb, dest, dirs_exist_ok=True)
            return Path(dest)

        rec = intake.run(tmp / "intake", None, True, download=local_download)
        self.assertEqual(rec["status"], "ok", rec["reasons"])
        (tmp / "intake" / "intake.json").write_text(json.dumps(rec), encoding="utf-8")
        fakebin = stand_in_lake(tmp)
        results = []
        with mock.patch.dict(os.environ, {"PATH": f"{fakebin}{os.pathsep}{os.environ.get('PATH', '')}"}):
            for i, pin in enumerate(rec["plan"]["pins"]):
                work = tmp / f"work{i}"
                state = score_pin.prepare(tmp / "intake", pin["toolchain"], pin["mathlib_rev"], work, "",
                                          download=local_download)
                self.assertIsNone(state["error"])
                self.assertFalse(state["network_cut"])
                raw = score_pin.score_phase(json.loads((work / "state.json").read_text()))
                results.append(score_pin.finish(state, raw, "99", "https://github.com/x/actions/runs/99"))
        entry = build_entry.build(rec, results, "99", "https://github.com/x/actions/runs/99", "2026-12-13")
        total = {c: sum(m["target_count"] for m in rec["plan"]["tasks"][c].values()) for c in ("frozen", "extracted")}
        self.assertEqual((entry["configs"]["frozen"]["solved"], entry["configs"]["frozen"]["total"]), (20, total["frozen"]))
        self.assertEqual((entry["configs"]["extracted"]["solved"], entry["configs"]["extracted"]["total"]),
                         (3, total["extracted"]))
        board = render.build_board([entry], set(), entry["bench_version"])
        self.assertEqual(board["entries"][0]["rank"], 1)
        self.assertIn(f"20/{total['frozen']}", render.markdown(board))


if __name__ == "__main__":
    unittest.main()
