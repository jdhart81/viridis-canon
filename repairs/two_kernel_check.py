#!/usr/bin/env python3
"""Put every repair through leanprover/comparator with the Lean and nanoda kernels.

    python3 repairs/two_kernel_check.py --project DIR --comparator BIN [--only Run133] [--out results.json]
    python3 repairs/two_kernel_check.py --emit DIR      # write the statements that are checked, no Lean needed

DIR is a Lake project with Mathlib built at the pin in certificates/index.json. `landrun`,
`lean4export` and `nanoda_bin` must be on PATH. .github/workflows/repairs-two-kernel.yml sets this up.

For each repairs/RunNNN.lean the challenge is the same file with every theorem's proof replaced by
`sorry`; definitions and imports stay. Comparator then confirms that the solution proves exactly
those statements, on the same definitions, and both kernels replay the proofs.

Invariants:
  K1  The certified source a repair imports is byte-identical to its hash in certificates/index.json.
  K2  Every `theorem` in a repair file is checked; none is skipped.
  K3  Challenge and solution differ only in proofs. If the split were wrong, the challenge would not
      compile or comparator would report a statement mismatch.
  K4  Only propext, Classical.choice and Quot.sound are permitted.
  K5  Both kernels must report acceptance. Exit status alone is not enough.
  K6  Negative control: a changed statement must be rejected, or the whole check fails.
  K7  Certificates are read, never written.

What a pass does not show: that a statement says what the paper says, or that anyone outside the
project has reviewed it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import ALLOWED, ROOT, names, source  # noqa: E402

IMPORT = re.compile(r"^import certificates\.«(Run-\d+)»\.(\S+)", re.M)
TOP = re.compile(r"^(?:@\[|(?:private |protected )?(?:noncomputable )?(?:theorem|lemma|def|instance|abbrev|structure)\b|"
                 r"(?:variable|open|section|end|namespace|omit|include|set_option|attribute|local)\b|/--|/-!|--)", re.M)
OPEN, CLOSE = "([{⟨", ")]}⟩"
ACCEPT = ("Nanoda kernel accepts the solution", "Lean default kernel accepts the solution", "Your solution is okay!")


def sha(data: bytes | str) -> str:
    return hashlib.sha256(data.encode() if isinstance(data, str) else data).hexdigest()


def proof_start(text: str, i: int) -> int:
    """Index of the `:=` that opens the proof of the theorem starting at i."""
    depth = lets = 0
    while i < len(text):
        if text.startswith("--", i):
            i = text.index("\n", i)
            continue
        c = text[i]
        if c in OPEN:
            depth += 1
        elif c in CLOSE:
            depth -= 1
        elif depth == 0 and re.match(r"let\b", text[i:i + 4]) and not text[i - 1].isalnum():
            lets += 1
        elif depth == 0 and text.startswith(":=", i):
            if not lets:
                return i
            lets -= 1
        i += 1
    raise SystemExit("no proof found")


def challenge(text: str) -> str:
    out, pos = [], 0
    for m in re.finditer(r"^theorem ", text, re.M):
        cut = proof_start(text, m.start())
        nxt = TOP.search(text, cut)
        out += [text[pos:cut], ":= by\n  sorry\n\n"]
        pos = nxt.start() if nxt else len(text)
    return "".join(out) + text[pos:]


def tamper(text: str) -> str:
    """Change one stated number in Run-133's witness: 1/16 becomes 1/17."""
    bad = text.replace("(∏ e ∈ ({0, 2} : Finset (Fin 3)), q e) = 1 / 16", "(∏ e ∈ ({0, 2} : Finset (Fin 3)), q e) = 1 / 17")
    if bad == text:
        raise SystemExit("negative control did not change anything")
    return bad


def compare(project: Path, comparator: Path, solution: str, chal: str, thms: list[str], index: dict) -> tuple[int, str]:
    imports = sorted(set(IMPORT.findall(solution)))
    for run, module in imports:
        dst = project / "certificates" / run / f"{module}.lean"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(source(run, module, index))
    roots = ", ".join(f'"certificates.«{r}».{m}"' for r, m in imports)
    base = (project / "lakefile.base.toml").read_text(encoding="utf-8")
    (project / "lakefile.toml").write_text(
        base + f'\n[[lean_lib]]\nname = "certificates"\nroots = [{roots}]\n'
        '\n[[lean_lib]]\nname = "Solution"\n\n[[lean_lib]]\nname = "Challenge"\n', encoding="utf-8")
    (project / "Solution.lean").write_text(solution, encoding="utf-8")
    (project / "Challenge.lean").write_text(chal, encoding="utf-8")
    (project / "config.json").write_text(json.dumps({
        "challenge_module": "Challenge", "solution_module": "Solution", "theorem_names": thms,
        "permitted_axioms": sorted(ALLOWED), "enable_nanoda": True}, indent=1), encoding="utf-8")
    r = subprocess.run(["lake", "env", str(comparator), "config.json"], cwd=project, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", type=Path)
    ap.add_argument("--comparator", type=Path)
    ap.add_argument("--only")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--emit", type=Path)
    a = ap.parse_args()
    files = [f for f in sorted((ROOT / "repairs").glob("Run*.lean")) if not a.only or f.stem == a.only]
    if a.emit:
        a.emit.mkdir(parents=True, exist_ok=True)
        for f in files:
            (a.emit / f.name).write_text(challenge(f.read_text(encoding="utf-8")), encoding="utf-8")
        return 0

    index = json.loads((ROOT / "certificates" / "index.json").read_text(encoding="utf-8"))
    results, failed = {}, []
    for f in files:
        text = f.read_text(encoding="utf-8")
        chal, thms = challenge(text), names(text)
        code, log = compare(a.project.resolve(), a.comparator.resolve(), text, chal, thms, index)
        ok = code == 0 and all(s in log for s in ACCEPT)
        print(f"{f.name}: {'accepted by both kernels' if ok else 'FAILED'} ({len(thms)} theorems)", flush=True)
        if not ok:
            failed.append(f.name)
            print(log[-6000:], file=sys.stderr)
        results[f.stem] = {"accepted": ok, "theorems": thms, "solution_sha256": sha(text), "challenge_sha256": sha(chal),
                           "certified_sources": {f"{r}/{m}.lean": sha(source(r, m, index)) for r, m in sorted(set(IMPORT.findall(text)))}}

    control = (ROOT / "repairs" / "Run133.lean").read_text(encoding="utf-8")
    code, log = compare(a.project.resolve(), a.comparator.resolve(), control, tamper(challenge(control)), names(control), index)
    rejected = code != 0 and "Your solution is okay!" not in log and "Building Solution" in log and "two_path_witness" in log[log.rfind("Exporting"):]
    print("negative control:", "rejected, as it must be" if rejected else "NOT rejected for the expected reason", flush=True)
    if not rejected:
        failed.append("negative control")
        print(log[-4000:], file=sys.stderr)
    if a.out:
        a.out.write_text(json.dumps({"schema": "viridis-repairs-two-kernel-v1", "permitted_axioms": sorted(ALLOWED),
                                     "kernels": ["lean", "nanoda"], "negative_control_rejected": rejected,
                                     "theorem_count": sum(len(r["theorems"]) for r in results.values()),
                                     "repairs": results}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if failed:
        print("failed:", ", ".join(failed), file=sys.stderr)
        return 1
    print(f"{sum(len(r['theorems']) for r in results.values())} theorems in {len(results)} files: accepted by the Lean and nanoda kernels")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
