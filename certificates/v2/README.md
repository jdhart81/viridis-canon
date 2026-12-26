# Version 2 certificates

These replace version 1 certificates whose theorems said less than their papers. Version 1 files stay
where they are, unchanged.

| Run | Paper | What changed | Theorems |
|---|---|---|---|
| [Run-120](./Run-120/) | [10.5281/zenodo.22236735](https://doi.org/10.5281/zenodo.22236735) | Adds the lattice form, the marginal formula, the claim value as a probability, and both controls. | 28 |
| [Run-121](./Run-121/) | [10.5281/zenodo.22236761](https://doi.org/10.5281/zenodo.22236761) | Witnesses now apply their theorems. Adds the noisy-sensor and noisy-XOR controls. | 26 |
| [Run-122](./Run-122/) | [10.5281/zenodo.25629634](https://doi.org/10.5281/zenodo.25629634) | The asymptotic is for the optimizer, and the integer optimum for the success probability. Shows why the angle must be positive. | 31 |
| [Run-123](./Run-123/) | [10.5281/zenodo.22236755](https://doi.org/10.5281/zenodo.22236755) | Stated for probability laws, occupancy zero and one included, not for four real numbers. | 20 |
| [Run-124](./Run-124/) | [10.5281/zenodo.22665554](https://doi.org/10.5281/zenodo.22665554) | Adds real two-terminal networks and the ranking reversal between current and pivotality. | 18 |
| [Run-125](./Run-125/) | [10.5281/zenodo.21971052](https://doi.org/10.5281/zenodo.21971052) | Witnesses keep every conclusion. Adds the task-ensemble average, the strong-channel limit and two controls. | 60 |
| [Run-126](./Run-126/) | [10.5281/zenodo.21971043](https://doi.org/10.5281/zenodo.21971043) | A ceiling witness with positive leakage and information. Adds the missing rows of Table 1. | 30 |
| [Run-128](./Run-128/) | [10.5281/zenodo.21971047](https://doi.org/10.5281/zenodo.21971047) | Corridor shares are shown to be genuine splits, with witnesses. | 7 |
| [Run-131](./Run-131/) | [10.5281/zenodo.21971042](https://doi.org/10.5281/zenodo.21971042) | Thresholds follow from the objective, and the loop area is an integral along the sweep. | 10 |
| [Run-132](./Run-132/) | [10.5281/zenodo.22236741](https://doi.org/10.5281/zenodo.22236741) | Adds sharpness and the worked example. The witness applies the theorems. | 13 |
| [Run-133](./Run-133/) | [10.5281/zenodo.22665525](https://doi.org/10.5281/zenodo.22665525) | Every claim now follows from independent edge survival. Nothing the paper derives is assumed. | 9 |
| [Run-135](./Run-135/) | [10.5281/zenodo.22236775](https://doi.org/10.5281/zenodo.22236775) | Stated for finite probability laws. Nonnegative conditional information is proved, not assumed. | 16 |
| [Run-137](./Run-137/) | [10.5281/zenodo.22236768](https://doi.org/10.5281/zenodo.22236768) | The attaining allocation is shown to be feasible and optimal. | 7 |
| [Run-138](./Run-138/) | [10.5281/zenodo.22236748](https://doi.org/10.5281/zenodo.22236748) | Adds attainment of the bound, and a masking example with a hundred components. | 8 |
| [Run-139](./Run-139/) | [10.5281/zenodo.22236785](https://doi.org/10.5281/zenodo.22236785) | Proves the box-and-budget optimum, its uniqueness, the closed-form benefit and its limit. | 12 |

Runs 127, 129 and 130 also had outside reports. Those were about wording or claim maps, so they have
no version 2 certificate.

Seven of these results also back a decision kernel: Runs 124, 125, 126, 128, 131, 132 and 139. The
kernels still cite version 1, whose theorems are correct as stated. Moving them is separate work.

## How they are checked

Version 1 certificates came from a private service that has been retired. A version 2 certificate is
the output of [`check.py`](./check.py). [Public CI](../../.github/workflows/certificates-v2.yml) runs
[comparator](https://github.com/leanprover/comparator) with the Lean and nanoda kernels, rejects a
deliberately changed statement, and fails unless the result equals the committed `CERTIFICATE.json`.

Each folder holds:

- `SOLUTION.lean`: definitions, statements and proofs. It imports only Mathlib.
- `CHALLENGE.lean`: the same file with every proof removed. Read this one to judge the statements.
- `CLAIM_MAP.json`: each paper claim, where it is in the paper, and the theorems that prove it.
  Claims that Lean does not prove are listed and say so. Helper theorems are listed as `supporting`.
- `CERTIFICATE.json`: hashes, tool versions and results.

Check the files in a second, without Lean:

```bash
python3 certificates/v2/check.py
```

## What a certificate does not show

It does not show that the statements say what the paper says; compare `CHALLENGE.lean` with the paper
and judge for yourself. No one outside the project has reviewed these statements. It does not show
that a result is new, deep, or true of any real system. The mathematics is elementary.

If a statement does not match its paper, please open an
[external-validation report](https://github.com/jdhart81/viridis-canon/issues/new?template=external-validation.yml).
Confirmed findings are credited by name. There is no cash award.
