# P1C-W Stage 2: pre-registration for the west-side Oregon Cascades (v1.0)

The public registration of a blind test: do wildfires that start in larger road-bounded compartments end larger in western Oregon, and does wind cancel that link? Everything in `FREEZE.json` was fixed before any Oregon fire size was requested.

- **The plan:** `PREREGISTRATION_P1CW_ORW_v1.0.md`. It carries out section 11 of [`../p1cw_newa_v1.0/`](../p1cw_newa_v1.0/).
- **Results** go in `../p1cw_orw_v1.0_results/`, whatever they show.
- **Check the freeze:** `python3 freeze_or.py --verify`.

| File | What it is |
|---|---|
| `fetch_data.py`, `build_predictors_or.py` | Blind map and fire-location fetch (P1C's, unchanged) and the fire table (P1C's, without the Washington-only layer) |
| `fetch_era5_wind.py`, `build_wind.py` | Stage 1's wind fetch and wind table, unchanged |
| `predictors_blind.csv.gz`, `wind_blind_or.csv` | Fire table and wind table; no size field |
| `stage2.py`, `calibrate_oregon.py`, `CALIBRATION_OR.json` | Shared code, and the critical values and power |
| `test_equivalence.py`, `EQUIVALENCE_STAGE2.json` | The same code reproduces the published Washington numbers |
| `fetch_outcomes_or.py` | Requests fire sizes, only after checking this public copy |
| `run_oregon.py` | The one registered run |

`stage2.py` and `calibrate_oregon.py` read P1C's frozen files from `../p1c_newa_v1.4/`. Raw downloads are not shipped; their hashes are in `FREEZE.json`.

Not peer reviewed. Observational: it cannot show that roads stop fires. Author: Justin D. Hart (Viridis LLC). Claude (Anthropic) designed the analysis and wrote and ran the code under his direction.
