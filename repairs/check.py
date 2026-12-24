#!/usr/bin/env python3
"""Compile every repair against the exact certified source it supplements, and audit its axioms.

    lake exe cache get
    python3 repairs/check.py

Invariants:
  R1  The certified source used is byte-identical to the hash in certificates/index.json.
  R2  Every repair file compiles with no error and no `sorry`.
  R3  Every theorem in repairs/ depends on no axiom beyond propext, Classical.choice, Quot.sound.
  R4  Certificates are read, never written.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
# Folder holding a built Mathlib at the pinned revision; the repository root by default.
LAKE_DIR = Path(os.environ.get("REPAIRS_LAKE_DIR", ROOT))


def source(run: str, module: str, index: dict) -> bytes:
    entry = next(r for r in index["runs"] if r["run"] == run)
    sol = entry["files"]["solution"]
    if sol["file"] != f"{module}.lean":
        raise SystemExit(f"{run}: {module} is not the certified source")
    data = (ROOT / "certificates" / run / sol["file"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != sol["sha256"]:
        raise SystemExit(f"{run}: certified source does not match its hash")
    return data


def names(text: str) -> list[str]:
    ns = re.search(r"^namespace (\S+)", text, re.M).group(1)
    return [f"{ns}.{n}" for n in re.findall(r"^theorem (\S+)", text, re.M)]


def main() -> int:
    index = json.loads((ROOT / "certificates" / "index.json").read_text(encoding="utf-8"))
    env = dict(os.environ)
    path = subprocess.run(["lake", "env", "printenv", "LEAN_PATH"], cwd=LAKE_DIR, check=True,
                          capture_output=True, text=True).stdout.strip()
    files = sorted((ROOT / "repairs").glob("Run*.lean"))
    texts = {f: f.read_text(encoding="utf-8") for f in files}
    total, bad = 0, []
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        (out / "lean-toolchain").write_text((ROOT / "lean-toolchain").read_text())
        packages = [str((LAKE_DIR / p).resolve()) for p in path.split(os.pathsep) if p]
        env["LEAN_PATH"] = os.pathsep.join([*packages, str(out)])

        def lean(*args: str) -> subprocess.CompletedProcess:
            return subprocess.run(["lean", *args], cwd=out, env=env, capture_output=True, text=True)

        imports = sorted({m for t in texts.values()
                          for m in re.findall(r"^import certificates\.«(Run-\d+)»\.(\S+)", t, re.M)})
        for run, module in imports:
            src = out / "certificates" / run / f"{module}.lean"
            src.parent.mkdir(parents=True, exist_ok=True)
            src.write_bytes(source(run, module, index))
            r = lean("-o", str(src.with_suffix(".olean")), str(src))
            if r.returncode:
                bad.append(f"{run}: certified source failed to compile\n{r.stdout}{r.stderr}")
        for f, text in texts.items():
            want = names(text)
            probe = out / f.name
            probe.write_text(text + "\n" + "".join(f"#print axioms {n}\n" for n in want), encoding="utf-8")
            r = lean(str(probe))
            log = re.sub(r"\s+", " ", r.stdout + r.stderr)
            if r.returncode or "sorry" in log:
                bad.append(f"{f.name}: did not compile cleanly\n{r.stdout}{r.stderr}")
                continue
            clean = 0
            for n in want:
                m = re.search(re.escape(f"'{n}'") + r" (does not depend on any axioms|depends on axioms: \[([^\]]*)\])", log)
                used = {a.strip() for a in (m.group(2) or "").split(",") if a.strip()} if m else {"NOT REPORTED"}
                if used <= ALLOWED:
                    clean += 1
                else:
                    bad.append(f"{f.name}: {n} uses {sorted(used - ALLOWED)}")
            total += clean
            print(f"{f.name}: {clean}/{len(want)} theorems clean")
    if bad:
        print("\n".join(bad), file=sys.stderr)
        return 1
    print(f"{total} theorems in {len(files)} files: compiled, no sorry, standard axioms only")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
