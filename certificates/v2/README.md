# Version 2 certificates

These replace version 1 certificates whose theorems said less than their papers. Version 1 files stay
where they are, unchanged.

| Run | Paper | What changed | Theorems |
|---|---|---|---|
| [Run-133](./Run-133/) | [10.5281/zenodo.22665525](https://doi.org/10.5281/zenodo.22665525) | Every claim now follows from independent edge survival. Nothing the paper derives is assumed. | 9 |

## How they are checked

Version 1 certificates came from a private service that has been retired. A version 2 certificate is
the output of [`check.py`](./check.py). [Public CI](../../.github/workflows/certificates-v2.yml) runs
[comparator](https://github.com/leanprover/comparator) with the Lean and nanoda kernels, rejects a
deliberately changed statement, and fails unless the result equals the committed `CERTIFICATE.json`.

Each folder holds:

- `SOLUTION.lean`: definitions, statements and proofs. It imports only Mathlib.
- `CHALLENGE.lean`: the same file with every proof removed. Read this one to judge the statements.
- `CLAIM_MAP.json`: each paper claim, where it is in the paper, and the theorems that prove it.
- `CERTIFICATE.json`: hashes, tool versions and results.

Check the files in a second, without Lean:

```bash
python3 certificates/v2/check.py
```

## What a certificate does not show

It does not show that the statements say what the paper says; compare `CHALLENGE.lean` with the paper
and judge for yourself. No one outside the project has reviewed these statements. It does not show
that a result is new, deep, or true of any real landscape. The mathematics of Run-133 is elementary.

If a statement does not match its paper, please open an
[external-validation report](https://github.com/jdhart81/viridis-canon/issues/new?template=external-validation.yml).
Confirmed findings are credited by name. There is no cash award.
