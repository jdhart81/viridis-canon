# Pre-registration: P1C-W Stage 2, compartments, wind and fire size in the west-side Oregon Cascades (v1.0)

**Author:** Justin D. Hart (Viridis LLC). Claude (Anthropic) designed the analysis and wrote and ran the code under his direction.

**Status at freeze.** No fire size, size class or containment field has been requested for any fire in this region. The plan, code, predictor table, wind table and calibration are hashed in `FREEZE.json`. `fetch_outcomes_or.py` asks for fire sizes only after it has downloaded this plan and `FREEZE.json` from the public repository and found them identical to the local copies.

This is the blind confirmation set out in section 11 of [`../p1cw_newa_v1.0/PREREGISTRATION_P1CW_NEWA_v1.0.md`](../p1cw_newa_v1.0/PREREGISTRATION_P1CW_NEWA_v1.0.md). That plan fixed the region, data, two tests, decision rules, power gate and order of work on 11 November 2026. This one fills in what depended on the Oregon data. Section 6 lists everything it adds or changes.

## 1. Questions

1. **Test 1, slope.** In a region where large fires are driven by weather, do fires that start in larger road-bounded compartments still end larger, as in northeast Washington (0.053 log10 acres per tenfold compartment, about 13%)?
2. **Test 2, wind.** Does that link fade as wind rises? Matt Betts (Oregon State University) wrote in November 2026 that in high wind nothing holds on the west side, and in low wind roads can work. The prediction is gamma < 0.

## 2. Region and sample

- Western Oregon Cascades, 122.8 to 121.9 W, 43.5 to 45.0 N, on the grid in `p1_config.json` (Stage 1's `stage2_oregon_p1_config.json`), fixed in November before any fire record for the box was requested.
- Fires: FPA FOD, 1992 to 2024, 5,330 ignitions in the box. **Usable: 4,541**, after the P1C filters (not on a barrier cell, compartment not cut by the edge of the map, fuel dryness and wind known). Any fire recorded with size zero is dropped, as in P1C, and counted.
- Barriers (definition B): TIGER vehicle roads, NHD water, LANDFIRE 2024 non-burnable ground, 30 m cells.
- Median compartment 11,120 acres (10th to 90th percentile 638 to 473,126). Compartment area is centered at log10 = 4.05, the blind median.
- One compartment of 473,126 acres holds 14% of the usable fires. Anything peculiar to that one place could look like an effect of size, which is why Test 1 needs a high critical value here.
- Causes: 2,081 human, 2,442 lightning, 18 unknown.
- Wind: W3, the highest hourly ERA5 10 m wind on the discovery day and the next two days. Mean 3.60 m/s, SD 0.65 m/s.

## 3. Models

As in P1C and Stage 1, unchanged. **M2R:** log10 fire size on log10 compartment area, fuel dryness, fuel group, cause, month, year, barrier density, road distance and 40 km regions. **M2R-W:** adds wind, area x wind, area x cause and wind x cause. Standard error: the larger of the year-clustered and two-way (year, 20 km block) errors.

## 4. Decision rules

Critical values come from 140 null error models simulated 4,000 times each on this blind design (`CALIBRATION_OR.json`), and never fall below Stage 1's floors.

- **Test 1** (C2 = 3.8): SUPPORTED if beta - C2 x SE > 0; CONTRADICTED if beta + C2 x SE < 0; otherwise NOT SUPPORTED. A NOT SUPPORTED result reads NOT REPLICATED if beta + 3.3 x SE is below 0.0251, the slope Washington had 33% power to detect, and INCONCLUSIVE otherwise.
- **Test 2** (C_W = 2.53, C1_W = 2.08): SUPPORTED if gamma + C_W x SE < 0; CONTRADICTED if gamma - C_W x SE > 0; WIND-INVARIANT if gamma -/+ C1_W x SE lies inside +/-0.0265; otherwise INCONCLUSIVE.
- **Registered secondary, escape** (C2_esc = 2.64): the slope of the chance of reaching 100 acres, under M2R, read as Test 1. If fewer than 50 usable fires reached 100 acres, no verdict is given. It does not change Tests 1 or 2.

## 5. What this design can and cannot see

Decided from simulation, before outcomes. Fire-size scatter is assumed equal to Washington's.

| True slope (Test 1) | Chance of SUPPORTED, independent errors | Chance, hardest error model |
|---|---|---|
| +0.026 | 1% | 9% |
| +0.000 | 0% | 3% |
| +0.053 | 14% | 18% |
| +0.079 | 52% | 35% |
| +0.100 | 84% | 49% |

| True gamma (Test 2) | Chance of SUPPORTED, independent errors | Chance, hardest error model |
|---|---|---|
| +0.000 | 1% | 1% |
| -0.020 | 13% | 14% |
| -0.030 | 27% | 30% |
| -0.040 | 49% | 48% |
| -0.053 | 79% | 75% |

**Power gate.** Stage 1 fixed this rule: if power for SUPPORTED at gamma = -0.04 is under 50%, Test 2 is descriptive only. Here it is 49% and 48% (independent errors and hardest model). **Test 2 is descriptive only.**

If Oregon's slope equals Washington's, Test 1 finds it 14% of the time with independent errors and 18% under the hardest model. A NOT SUPPORTED result is therefore not evidence of no effect unless it also reads NOT REPLICATED.

## 6. What this plan adds to or changes from Stage 1, section 11

1. The drafting environment can now reach every data server, so the blind fetch ran there and not on Justin's Mac.
2. Compartment area is centered at Oregon's own blind median, which section 5 of the Stage 1 plan calls for. Verdicts on Test 1 do not depend on it.
3. Calibration uses one combined set of error models for both tests, the 133 of P1C and the 7 added in Stage 1. Isotropic fields are drawn exactly at the fire locations rather than on a 1 km grid.
4. The P1C floor of 2.53 also applies to Test 1. It can only make the test stricter.
5. The escape outcome is new. It was suggested by exploratory work on Washington, not by any Oregon data.
6. The power gate is applied to the lower of two powers, with independent errors and with the hardest error model. Stage 1 did not say which.
7. No outside review came before this freeze. The reviewers Stage 1 suggested have not seen this plan.
8. The raw wind months were fetched again. The files are packed differently from November's, so their hashes differ, but rebuilding the Washington wind table from them gives the frozen table byte for byte (14,105 fires).

## 7. Other results to be reported (none decisive)

For Test 1: without the known megafire windows (R13), without regional terms (S13), human-caused and lightning fires separately, no coarse coordinates, 2010 onward, no fuel term, without the compartment that holds the most fires, chance of reaching 10 acres, each year left out. For Test 2: R1 to R7, R9 to R11 and R13 of the Stage 1 plan, and slopes within thirds of wind. **Not run:** burn scars as barriers (S5), R8 (it concerns the Washington pilot) and R12 (stacking with the pilot).

## 8. Known limits

- The authors know that the Holiday Farm, Beachie Creek and Lookout fires were large, wind-driven and inside the box. R13 repeats both tests without fires discovered 15 August to 15 September 2020 or in August 2023.
- FPA FOD gives final size only. It cannot show the day a fire crossed a road.
- ERA5 wind is a 28 km grid. It misses canyon and ridge winds, including much of an east-wind event, and that error pulls gamma toward zero.
- Barrier maps date from 2024 and are applied to fires back to 1992. On the west side many logging roads were built, closed or overgrown in that time.
- Observational. It cannot show that roads stop fires, and it does not support building roads.
- Viridis sells maps based on this work.
