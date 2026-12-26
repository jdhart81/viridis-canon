#!/usr/bin/env python3
"""P1C-W stage 1: the one registered run (plan section 9, step 6).

This runner was written after the freeze, because the frozen folder holds the model, the design code and the decision
rule but no outcome-reading script. It adds no modelling choice to the primary test:
  - the sample, design matrix, wind scaling and standard errors come from the frozen calibrate_wind.py (imported, unchanged);
  - the critical values and gamma_min come from FREEZE.json;
  - the verdict rule is plan section 7.
Secondary fits follow plan sections 5, 6 and 8. R12 (stacked with the pilot) needs ERA5 wind for the pilot ignitions, which
is not in the frozen table, so it is reported as not run. R13 is stage 2 only.

Usage: python3 run_wind.py WORK OUT.json [--synthetic GAMMA SEED]
WORK holds the frozen layout from README.md (calibrate_wind.py, wind_blind_newa.csv, FREEZE.json, p1c/, p1/) and, outside
p1c/, outcomes.csv (P1C, public since 2026-10-22). --synthetic never opens outcomes.csv.
"""
import hashlib
import importlib.util
import json
import os
import sys

import numpy as np
import pandas as pd

WORK, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
SYN = (float(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 3 and sys.argv[3] == '--synthetic' else None
FZ = json.load(open(f'{WORK}/FREEZE.json'))
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
for f in ('calibrate_wind.py', 'wind_blind_newa.csv', 'CALIBRATION_WIND.json'):
    assert sha(f'{WORK}/{f}') == FZ['sha256'][f], f
for f, h in FZ['p1c_dependencies_sha256'].items():
    assert sha(f'{WORK}/{f}') == h, f
OUTCOMES_SHA = None
if SYN is None:
    OUTCOMES_SHA = sha(f'{WORK}/outcomes.csv')
    assert OUTCOMES_SHA == json.load(open(f'{WORK}/OUTCOME_FETCH.json'))['outcomes_sha256'], 'outcomes.csv is not the registered fetch'

sys.argv = ['calibrate_wind.py', f'{WORK}/wind_blind_newa.csv', '/dev/null']
spec = importlib.util.spec_from_file_location('cw', f'{WORK}/calibrate_wind.py')
cw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cw)                       # changes directory to WORK/p1c and asserts no outcomes.csv there
rt = cw.rt
C_W, C1_W, GMIN = (FZ['critical_values'][k] for k in ('C_W', 'C1_W', 'gamma_min'))
CAL = json.load(open(f'{WORK}/CALIBRATION_WIND.json'))['design']
assert cw.D.n == CAL['n'] == 11314 and cw.D.k == CAL['k']
assert abs(cw.WMEAN - CAL['wind_mean']) < 1e-12 and abs(cw.WSD - CAL['wind_sd']) < 1e-12

if SYN is None:
    size = pd.read_csv(f'{WORK}/outcomes.csv').set_index('fod_id')['fire_size']
    assert size.index.is_unique and (size > 0).all()
    ALLY = np.log10(size)
else:
    g_, seed_ = SYN
    e_ = np.random.default_rng(seed_).normal(0, np.sqrt(cw.TOT), cw.D.n)
    ALLY = pd.Series(0.053 * cw.LC + 0.5 * cw.ES + g_ * cw.LC * cw.Z + e_, index=cw.s['fod_id'].values)

POOL = cw.pred[cw.pred['fod_id'].isin(cw.s['fod_id'])]      # the frozen P1C sample; nothing outside it is used


def verdict(g, sm):
    if g + C_W * sm < 0:
        return 'SUPPORTED'
    if g - C_W * sm > 0:
        return 'CONTRADICTED'
    if g - C1_W * sm > -GMIN and g + C1_W * sm < GMIN:
        return 'WIND-INVARIANT'
    return 'INCONCLUSIVE'


def pack(X, s, target):
    X = X.loc[:, X.std(ddof=0).gt(0) | (X.columns == 'const')]
    D = cw.DesignW(X, target, s)
    b, sy, s2, sm = D.stats(ALLY.loc[s['fod_id'].values].values)
    return dict(n=int(D.n), k=int(D.k), est=float(b), se_year=float(sy), se_twoway=float(s2), se_max=float(sm),
                T=float(b / sm), ci95=[float(b - 1.96 * sm), float(b + 1.96 * sm)],
                interval_registered=[float(b - C_W * sm), float(b + C_W * sm)])


def frame(wcol='W3', keep=None, fes=None, cause_terms=True):
    """M2R-W on the P1C sample. Wind is always scaled on the full sample, as in the plan."""
    fes = rt.FES_R if fes is None else fes
    s, a = cw.s, cw.a
    w = s[['fod_id']].merge(cw.wind[['fod_id', wcol]], on='fod_id', how='left')[wcol].values
    assert np.isfinite(w).all()
    z = (w - w.mean()) / w.std()
    m = np.ones(len(s), bool) if keep is None else np.asarray(keep(s))
    s, z = s[m], z[m]
    X = rt.design(s, a, 'rho_B', 'M2', fes)
    L = np.log10(s[a].values) - cw.L_CENTER
    X['wind_z'] = z
    X['L_x_w'] = L * z
    if cause_terms:
        for lvl, tag in ((c, 'Natural' if c == 'Natural' else 'Missing') for c in sorted(s['cause'].astype(str).unique()) if c != 'Human'):
            d = (s['cause'].astype(str) == lvl).values.astype(float)
            X[f'L_x_{tag}'], X[f'w_x_{tag}'] = L * d, z * d
    return X, s, L, z


X0, s0, L0, z0 = frame()
assert list(X0.columns) == cw.D.cols and np.allclose(X0.values.astype(float), cw.D.Xv), 'design differs from the frozen design'

R = dict(synthetic=SYN, critical=dict(C_W=C_W, C1_W=C1_W, gamma_min=GMIN), outcomes_sha256=OUTCOMES_SHA,
         freeze_sha256=sha(f'{WORK}/FREEZE.json'), runner_sha256=sha(os.path.abspath(__file__)))
prim = pack(X0, s0, 'L_x_w')
prim['verdict'] = verdict(prim['est'], prim['se_max'])
R['primary_gamma'] = prim
R['slope_human_at_mean_wind'] = pack(X0, s0, 'log10_Aenc')
R['slope_lightning_minus_human'] = pack(X0, s0, 'L_x_Natural')
R['wind_main_effect_human'] = pack(X0, s0, 'wind_z')

R['secondary'] = {}
for lab, c in (('human_only', 'Human'), ('lightning_only', 'Natural')):
    X, s, _, _ = frame(keep=lambda d, c=c: d['cause'].astype(str) == c, cause_terms=False)
    r = pack(X, s, 'L_x_w')
    r['verdict_not_decisive'] = verdict(r['est'], r['se_max'])
    R['secondary'][lab] = r

# Terciles of wind, cut on the blind table; M2R within each (descriptive), and R4, the low-minus-high contrast.
cuts = np.quantile(z0, [1 / 3, 2 / 3])
grp = np.digitize(z0, cuts)
R['terciles'] = dict(cuts_z=cuts.tolist(), cuts_ms=(cw.WMEAN + cuts * cw.WSD).tolist())
for i, nm in enumerate(('low', 'mid', 'high')):
    s = s0[grp == i]
    R['terciles'][nm] = pack(rt.design(s, cw.a, 'rho_B', 'M2', rt.FES_R), s, 'log10_Aenc')
base = rt.design(s0, cw.a, 'rho_B', 'M2', rt.FES_R)
for i, nm in ((1, 'mid'), (2, 'high')):
    base[f'g_{nm}'] = (grp == i).astype(float)
    base[f'L_x_{nm}'] = L0 * (grp == i)
for lvl, tag in ((c, 'Natural' if c == 'Natural' else 'Missing') for c in sorted(s0['cause'].astype(str).unique()) if c != 'Human'):
    base[f'L_x_{tag}'] = L0 * (s0['cause'].astype(str) == lvl).values
r4 = pack(base, s0, 'L_x_high')
R['R4_high_minus_low'] = r4

PERIMS = set(json.load(open(f'{WORK}/p1c/EXPOSURE_LISTS.json'))['s10b']['fod_ids_inside_perimeters'])
box = json.load(open(f'{WORK}/p1/p1_config.json'))['compute_box_5070']
R['robustness'] = rb = {}
g = lambda **k: (lambda t: pack(t[0], t[1], 'L_x_w'))(frame(**k))
rb['R1_percentile'] = g(wcol='W3_pct')
rb['R2_W3mean'] = g(wcol='W3mean')
rb['R3_W1'] = g(wcol='W1')
rb['R3_W7'] = g(wcol='W7')
rb['R5_placebo_30_days_earlier'] = g(wcol='P3')
X = X0.copy(); X['L_x_erc'] = L0 * s0['erc_pct'].values; rb['R6_L_x_ERC'] = pack(X, s0, 'L_x_w')
X = X0.copy()
for m in sorted(s0['month'].unique())[1:]:
    X[f'L_x_m{m}'] = L0 * (s0['month'] == m).values
rb['R7_L_x_month'] = pack(X, s0, 'L_x_w')
inbox = lambda d: ((d['x'] >= box[0]) & (d['x'] <= box[2]) & (d['y'] >= box[1]) & (d['y'] <= box[3])).values
R['n_in_pilot_box'] = int(inbox(s0).sum())
rb['R8_outside_pilot_box'] = g(keep=lambda d: ~inbox(d))
rb['R8b_also_outside_pilot_MTBS'] = g(keep=lambda d: ~inbox(d) & ~d['fod_id'].isin(PERIMS).values)
rb['R9_no_regional_terms'] = g(fes=rt.FES)
if SYN is None:
    rb['R10_fires_10_acres_plus'] = g(keep=lambda d: ALLY.loc[d['fod_id'].values].values >= 1)
rb['R12_stacked_with_pilot'] = 'NOT RUN: the frozen wind table has no pilot ignitions'
loyo = []
for yr in sorted(s0['fire_year'].unique()):
    r = g(keep=lambda d, yr=yr: (d['fire_year'] != yr).values)
    loyo.append(dict(year=int(yr), gamma=r['est'], verdict=verdict(r['est'], r['se_max'])))
rb['R11_leave_one_year_out'] = dict(min=min(o['gamma'] for o in loyo), max=max(o['gamma'] for o in loyo),
                                    years_changing_verdict=[o['year'] for o in loyo if o['verdict'] != prim['verdict']], per_year=loyo)
json.dump(R, open(OUT, 'w'), indent=1)
print('PRIMARY', prim['verdict'], {k: round(prim[k], 5) for k in ('est', 'se_max', 'T')}, 'interval', np.round(prim['interval_registered'], 4))
