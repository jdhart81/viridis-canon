"""Version 2 certificates: the committed files agree, and tampering is caught. No Lean needed."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V2 = ROOT / "certificates" / "v2"


def check(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(root / "certificates" / "v2" / "check.py")], capture_output=True, text=True)


class CertificatesV2(unittest.TestCase):
    def test_committed_certificates_match(self):
        r = check(ROOT)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_changes_are_caught(self):
        edits = {
            "SOLUTION.lean": ("1 / 16", "1 / 17"),
            "CHALLENGE.lean": ("(1 - Q q (A \u2229 B))", "(2 - Q q (A \u2229 B))"),
            "CLAIM_MAP.json": ('"path_product_factorization"', '"no_such_theorem"'),
            "CERTIFICATE.json": ('"negative_control_rejected": true', '"negative_control_rejected": false'),
        }
        for name, (old, new) in edits.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as tmp:
                for part in ("certificates", "repairs"):
                    shutil.copytree(ROOT / part, Path(tmp) / part)
                f = Path(tmp) / "certificates" / "v2" / "Run-133" / name
                text = f.read_text(encoding="utf-8")
                self.assertIn(old, text)
                f.write_text(text.replace(old, new), encoding="utf-8")
                self.assertNotEqual(check(Path(tmp)).returncode, 0)

    def test_function_records_point_at_their_certificates(self):
        certs = {json.loads(p.read_text(encoding="utf-8"))["certificate_id"]: p for p in V2.glob("Run-*/CERTIFICATE.json")}
        seen = 0
        for manifest in sorted((ROOT / "series").glob("*/function.json")):
            fn = json.loads(manifest.read_text(encoding="utf-8"))
            path = certs.get(fn["lean"].get("verification_receipt_id"))
            if path is None:
                continue
            seen += 1
            with self.subTest(fn["id"]):
                cert = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(fn["lean"]["verification_provider"], "COMPARATOR_PUBLIC_CI")
                self.assertEqual(fn["provenance"]["certificate_sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
                source = fn["lean"]["sources"][0]
                self.assertEqual(source["path"], str((path.parent / "SOLUTION.lean").relative_to(ROOT)))
                self.assertEqual(source["sha256"], cert["files"]["SOLUTION.lean"])
                self.assertLessEqual({fn["lean"]["module"] + "." + t for t in fn["lean"]["theorems"]}, set(cert["theorems"]))
        self.assertEqual(seen, 8)

    def test_names_follow_nested_and_reopened_namespaces(self):
        spec = importlib.util.spec_from_file_location("certificates_v2_check", V2 / "check.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        text = ("namespace A\n/- theorem not_this : -/\ntheorem a : x := y\nnamespace B\nsection\ntheorem b : x := y\nend\nend B\n"
                "end A\nnamespace A\nnoncomputable section\ntheorem c : x := y\nend\nend A\n")
        self.assertEqual(module.names(text), ["A.a", "A.B.b", "A.c"])

    def test_every_repaired_run_has_a_version_2_certificate(self):
        repaired = {"Run-" + p.stem[3:] for p in (ROOT / "repairs").glob("Run*.lean")}
        self.assertEqual(repaired, {p.name for p in V2.glob("Run-*")})

    def test_version_1_is_untouched(self):
        for path in V2.glob("Run-*/CERTIFICATE.json"):
            old = json.loads(path.read_text(encoding="utf-8"))["supersedes"]
            self.assertEqual(hashlib.sha256((ROOT / old["certificate"]).read_bytes()).hexdigest(), old["sha256"])


if __name__ == "__main__":
    unittest.main()
