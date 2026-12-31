# Every result is a node

**Owner decision (2026-12-31, Justin Hart):** all research that passes the gates becomes a working node of the OS.

| Kind | What it is | Where it comes from |
|---|---|---|
| Decision | A kernel that answers a question someone has to decide. Services run on these. | `os/core.json` `function_order` |
| Building block | Proven math with no decision of its own. Anyone can build on it; it is not sold as a service. | Ledger class C in `os/research_statements.json` |
| Evidence | One test on data, passed or failed, attached to the decision nodes whose assumptions it bears on. | `index/certified.json` in viridis-research |

A proven statement that is waiting for the nightly intake, or held because an assumption failed a test, is listed with
its reason. It is not a node until it enters.

## How it works

- `os/evidence.json` is a copy of the research record's assumptions and tests. Never edit it by hand.
- `python3 -m canon_core nodes show` joins it to the ledger and the live list and prints every node.
- `build-os` writes the same register into the bundle as `nodes.json`, so the site and any other user of the bundle get it.
- The nightly job refreshes `os/evidence.json` on its own one-file pull request, and a canon release follows.

```
python3 -m canon_core nodes write --index <certified.json>   # refresh the copy
python3 -m canon_core nodes check --index <certified.json>   # fail if it is behind
```

## Assumption labels

| Label | Meaning |
|---|---|
| `NO_OPEN_ASSUMPTIONS` | Proved, and the review left no assumption about the world open |
| `ASSUMPTIONS_SUPPORTED` | Every assumption held up in a test on real data |
| `PARTLY_SUPPORTED` | Some held up; the rest are untested |
| `UNTESTED` | No clear test yet |
| `ASSUMPTION_CONTRADICTED` | At least one failed a test on real data |
| `NOT_REVIEWED` | The kernel is not linked to a reviewed statement |

A label is about the assumptions, in the data they were tested on. It never says the kernel is validated in the field:
`empirical_validation` stays `NOT_VALIDATED` until a validation record exists. The invariants (N1 to N5) are in
`canon_core/nodes.py` and tested in `tests/test_os_nodes.py`.
