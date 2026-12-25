# P1C-W stage 1 results: wind did not weaken the compartment effect (verdict: INCONCLUSIVE)

**Test.** Does the P1C compartment effect fade as wind rises? Registered in [`../p1cw_newa_v1.0/`](../p1cw_newa_v1.0/), frozen 2026-11-11.

**Order of events.** The runner `run_wind.py` was committed and pushed (commit `45a074a`) after tests on synthetic fire sizes only. The real run followed once, at 14:48 UTC on 2026-12-25.

Not peer reviewed.

## Primary result (model M2R-W, 11,314 ignitions)

| Quantity | Value |
|---|---|
| gamma, change in the compartment slope per +1 SD of wind (1.26 m/s) | **+0.0057** |
| max SE | 0.0119 |
| Registered interval, gamma ± 2.53 × max SE | **−0.0245 to 0.0359** |
| Predicted sign | negative |
| **Verdict** | **INCONCLUSIVE** |

- The prediction, that the effect fades in wind, was **not supported**. The estimate has the opposite sign and is close to zero.
- The interval excludes a halving of the slope per SD of wind (−0.0265), the size the plan called meaningful.
- The plan's WIND-INVARIANT verdict was not reached, because growth of the slope in wind could not be excluded.
- The plan warned that an effect of zero would most likely read INCONCLUSIVE on this design.

## Secondary and descriptive

| Check | Estimate (95% CI) | n |
|---|---|---|
| Human-caused only, gamma | 0.001 (−0.022 to 0.025) | 6,915 |
| Lightning only, gamma | 0.017 (−0.057 to 0.091) | 4,226 |
| Slope, low-wind third (below 3.5 m/s) | 0.044 (−0.006 to 0.094) | 3,771 |
| Slope, middle third | 0.046 (0.000 to 0.092) | 3,771 |
| Slope, high-wind third (above 4.5 m/s) | 0.067 (0.028 to 0.107) | 3,772 |
| R4 high minus low slope | 0.012 (−0.033 to 0.057) | 11,314 |
| R1 wind percentile | 0.002 (−0.018 to 0.022) | 11,314 |
| R2 daily mean wind | 0.005 (−0.019 to 0.029) | 11,314 |
| R3 one-day / seven-day window | 0.003 / 0.005 | 11,314 |
| R5 placebo, wind 30 days earlier | 0.019 (−0.007 to 0.044) | 11,314 |
| R6 adding slope × fuel dryness | 0.005 (−0.018 to 0.028) | 11,314 |
| R7 adding slope × month | 0.006 (−0.016 to 0.029) | 11,314 |
| R8 / R8b outside the pilot box / and pilot perimeters | 0.004 / 0.002 | 9,941 / 9,368 |
| R9 no regional terms | 0.006 (−0.018 to 0.029) | 11,314 |
| R10 fires of 10 acres or more | −0.029 (−0.110 to 0.052) | 802 |
| R11 leave one year out | 0.001 to 0.010 | |

R11: removing 2018 changes the verdict to WIND-INVARIANT. No other year changes it.

**Human and lightning fires were not shown to differ.** At average wind the lightning slope minus the human slope is −0.015 (95% CI −0.084 to 0.053). See the correction in [`P1C_RESULTS.md`](../p1c_newa_v1.4_results/P1C_RESULTS.md).

## Departures from the plan

1. The frozen folder held the design code and the rule but no outcome-reading script. `run_wind.py` was written after the freeze. It imports the frozen design code unchanged and checks that its design matrix is identical to the frozen one.
2. R12, stacking with the pilot, was not run. The frozen wind table has no pilot ignitions.
3. Fire sizes were already public before this plan was frozen, as the plan states. Hours before the run, the P1C model was refitted with region random effects and a cause contrast. No wind variable was used in that work.

## What this does not show

- It does not show that barriers hold in high wind. Only 802 of these fires reached 10 acres, and that subset is too small to say.
- The wind data are a 28 km grid. They miss ridge gusts, and that error pulls gamma toward zero.
- It says nothing about west-side forests, where the expert observation that prompted this test was made. That is stage 2.

**Authorship.** Justin D. Hart (Viridis LLC) is the accountable author. Claude (Anthropic) designed the analysis and wrote and ran the code under his direction.
