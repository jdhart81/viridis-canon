# Does the proof say what the paper says? A pilot

A proof checker confirms that a proof is correct. It cannot tell whether the theorem says
what the paper claims. In 2026, outside readers found places in this repository where it
said less. This pilot turns 14 of those cases into a small test for AI systems and people.

## The task

Each item in `items.jsonl` has a claim, the definitions it needs, and one or more Lean
statements. Answer one question:

> Taken together, do these statements establish the claim, or do they say less?

Answer `covers` or `says_less`. Names that are not bound in an item are variables of the
obvious type, declared earlier in the source file.

Every claim appears twice: once with the original certified statements, which say less, and
once with the repaired ones. Do not show a system both items of a pair together.

## Scoring

```
python3 score.py my_answers.jsonl     # lines like {"id": "FI-...", "label": "says_less"}
python3 score.py --baselines
```

A pair counts only if both items are right.

| Baseline | Pairs | Items |
|---|---|---|
| Always the same answer | 0/14 | 14/28 |
| "Covers" if the statement mentions a set, family, sum or integral | 9/14 | 23/28 |
| "Covers" if the statement is longer than the median | 6/14 | 20/28 |

The second rule reads nothing, so a system has to beat 9 of 14 before its score means much.
No AI system has been scored yet.

## Limits

- **It is small.** Fourteen pairs from seven papers cannot rank systems.
- **The answers are public,** here and in the issues, so a system may have seen them.
- **The labels are ours.** Outside readers found the gaps. An AI assistant paired and labelled
  the items for Viridis. No one outside the project has checked that a `covers` item covers
  its claim. If you think one does not, please open an issue: that is the finding we want.
- "Covers" allows ordinary modelling choices, such as positive costs, stated as hypotheses.

## Left out on purpose

- **Run-123, C2.** The repaired theorem excludes a habitable mass of exactly 0 or 1, and the claim
  does not say so.
- **Run-124, C1.** The original theorem is more general than the claim, so "says less" is arguable.
- **Run-137.** Its sealed inventory has no claim text to quote.
- Reports about a wrong pointer or about paper text, where the Lean statements were not at fault.

## Files

`pairs.json` holds the pairing, the kind of gap and what is missing. `build.py` copies the
claims and statements from `certificates/` and `repairs/` and writes the other two files.
`answers.jsonl` has the labels, the source theorems, the issue numbers and the credit.

## Credit

The gaps were found by @BeakDo, @fit11-agent, @linkinsider-work, @MinjaeW, @radov23-source,
@tylerratley88-dev and @whhhh1500. Confirmed corrections are credited by name; there is no
cash award.
