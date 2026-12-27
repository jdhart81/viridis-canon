# P1C-W Stage 2 results: west-side Oregon Cascades (verdict: NOT SUPPORTED, reading INCONCLUSIVE)

**Test.** Do wildfires that start in larger road-bounded compartments end larger in western Oregon, and does wind cancel that link? Registered in [`../p1cw_orw_v1.0/`](../p1cw_orw_v1.0/) at commit `0495f72`, before any Oregon fire size was requested. Run once, 27 December 2026 UTC. 4,541 usable fires, 1992 to 2024.

Not peer reviewed. Observational.

## In plain words

- Fires in larger compartments did end larger: about **10% per tenfold compartment** (ordinary 95% interval 5% to 16%), close to Washington's 13%.
- **It narrowly missed the registered bar.** One roadless compartment holds 14% of these fires, so the plan demanded much stronger evidence here than in Washington: 3.80 standard errors. The result was 3.75.
- The link was weaker in stronger wind, the direction Matt Betts predicted. This test had too little power to count, by a rule fixed in advance, and its interval just includes zero.
- So the result neither confirms the Washington finding in Oregon nor contradicts it.

## Registered results

| | Estimate | Max SE | Registered interval | Verdict |
|---|---|---|---|---|
| **Test 1**, slope per tenfold compartment (log10 acres) | **+0.0430** | 0.0114 | -0.0005 to 0.0865 (3.80 SE) | **NOT SUPPORTED**; reading INCONCLUSIVE |
| Test 2, change in slope per +1 SD of wind (0.65 m/s) | -0.0270 | 0.0111 | -0.0550 to 0.0011 (2.53 SE) | INCONCLUSIVE, descriptive only |
| Escape, chance of reaching 100 acres per tenfold | +0.0020 | 0.0019 | -0.0030 to 0.0069 (2.64 SE) | NOT SUPPORTED (82 such fires) |

Washington's slope, 0.053, lies inside the Oregon interval. The difference is -0.010 (z = -0.6).

## Checks (ordinary 95% intervals; none changes a verdict)

| Slope | Estimate | n |
|---|---|---|
| Without the known megafire windows (R13) | 0.042 (0.019 to 0.065) | 4,459 |
| Without the largest compartment | 0.035 (0.007 to 0.064) | 3,896 |
| No regional terms (S13) | 0.038 (0.011 to 0.066) | 4,541 |
| Human-caused | 0.049 (0.015 to 0.083) | 2,081 |
| Lightning | 0.045 (0.002 to 0.089) | 2,442 |
| 2010 onward | 0.050 (0.013 to 0.086) | 1,830 |
| No coarse coordinates / no fuel term | 0.042 / 0.041 | 4,512 / 4,541 |
| Chance of reaching 10 acres | 0.004 (-0.002 to 0.010) | 4,541 |
| Low-wind third (below 3.3 m/s) | 0.055 (0.013 to 0.097) | 1,514 |
| Middle third | 0.048 (0.005 to 0.091) | 1,513 |
| High-wind third (above 3.8 m/s) | 0.014 (-0.029 to 0.058) | 1,514 |

| Wind interaction | Estimate | n |
|---|---|---|
| Without the known megafire windows (R13) | -0.016 (-0.034 to 0.001) | 4,459 |
| Human / lightning | -0.015 (-0.036 to 0.006) / -0.024 (-0.065 to 0.018) | 2,081 / 2,442 |
| Wind percentile / daily mean | -0.019 (-0.043 to 0.005) / -0.021 (-0.046 to 0.004) | 4,541 |
| One-day / seven-day window | -0.037 (-0.070 to -0.003) / -0.027 (-0.050 to -0.004) | 4,541 |
| Placebo, wind 30 days earlier | -0.005 (-0.025 to 0.014) | 4,541 |
| Adding slope x dryness / slope x month | -0.026 / -0.024 | 4,541 |
| No regional terms | -0.028 (-0.049 to -0.007) | 4,541 |
| Fires of 10 acres or more | 0.020 (-0.232 to 0.272) | 188 |

**The verdict is fragile.** Dropping any one of nine years (1995, 1999, 2000, 2005, 2008, 2013, 2016, 2017, 2021) changes the Test 1 verdict. The slope itself stays between 0.039 and 0.047. This shows how close the call was. It is not a reason to read it as supported.

## What this does not show

- It does not show that roads stop fires, in low wind or high.
- Median fire size was 0.1 acre, and 82 fires of 100 acres or more made up 99% of the area burned. The slope mostly describes small fires. The chance of a fire becoming large showed no clear link.
- Final sizes cannot show what happened on the day the wind rose. Wind here is a 28 km grid that misses canyon winds.
- Roads, water and fuels are 2024 maps applied to fires back to 1992.

## Order of events and departures

1. The registration was first pushed as commit `b137034`, then replaced by `0495f72` to remove a sign-off line that an AI agent should not have added. The files are identical. A fetch attempted in between was refused by the public-copy check and requested no fire size.
2. All 5,330 records came back and matched the blind records. No fire had size zero.
3. `independent_check.py` was written after the run. P1C's own frozen test code and statsmodels give the same estimates.

**Authorship.** Justin D. Hart (Viridis LLC) is the accountable author. Claude (Anthropic) designed the analysis and wrote and ran the code under his direction. Viridis sells maps based on this work.
