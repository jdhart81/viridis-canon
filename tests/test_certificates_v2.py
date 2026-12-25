"""Version 2 certificates: the committed files agree, and tampering is caught. No Lean needed."""
from __future__ import annotations

import hashlib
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

    def test_function_record_points_at_the_certificate(self):
        fn = json.loads((ROOT / "series" / "CODC" / "function.json").read_text(encoding="utf-8"))
        path = V2 / "Run-133" / "CERTIFICATE.json"
        cert = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(fn["lean"]["verification_receipt_id"], cert["certificate_id"])
        self.assertEqual(fn["provenance"]["certificate_sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
        source = fn["lean"]["sources"][0]
        self.assertEqual(source["sha256"], hashlib.sha256((ROOT / source["path"]).read_bytes()).hexdigest())
        proved = {t.rsplit(".", 1)[1] for t in cert["theorems"]}
        self.assertLessEqual(set(fn["lean"]["theorems"]), proved)

    def test_version_1_is_untouched(self):
        for path in V2.glob("Run-*/CERTIFICATE.json"):
            old = json.loads(path.read_text(encoding="utf-8"))["supersedes"]
            self.assertEqual(hashlib.sha256((ROOT / old["certificate"]).read_bytes()).hexdigest(), old["sha256"])


if __name__ == "__main__":
    unittest.main()
