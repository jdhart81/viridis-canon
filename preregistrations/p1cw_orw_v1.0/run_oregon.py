#!/usr/bin/env python3
"""P1C-W Stage 2: the one registered run. Frozen before any Oregon fire size was requested.
Usage: python3 run_oregon.py P1C_DIR DIR OUT.json [--synthetic BETA GAMMA SEED]
DIR holds predictors_blind.csv.gz, wind_blind_or.csv, CALIBRATION_OR.json and, for the real run, FREEZE.json, outcomes.csv and
OUTCOME_FETCH.json. --synthetic never opens outcomes.csv."""
import hashlib, json, os, sys
import numpy as np, pandas as pd
import stage2 as S
P1C, DIR, OUT = sys.argv[1:4]
SYN = [float(v) for v in sys.argv[5:8]] if len(sys.argv) > 4 and sys.argv[4] == '--synthetic' else None
h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
rt = S.load_rt(P1C)
R = S.Region(rt, f'{DIR}/predictors_blind.csv.gz', f'{DIR}/wind_blind_or.csv')
K = json.load(open(f'{DIR}/CALIBRATION_OR.json')); C = K['critical']; D = K['design']; GMIN = K['gamma_min']
assert len(R.s) == D['n'] and R.l_center == D['l_center'] and abs(R.wmean - D['wind_mean']) < 1e-12
L = R.L10 - R.l_center; Z0 = (R.s['W3'].values - R.wmean) / R.wsd
if SYN is None:
    F = json.load(open(f'{DIR}/FREEZE.json'))
    for p, v in F['sha256'].items():
        assert h(f'{DIR}/{p}') == v, p
    for p, v in F['p1c_sha256'].items():
        assert h(f'{P1C}/{p}') == v, p
    assert h(f'{DIR}/outcomes.csv') == json.load(open(f'{DIR}/OUTCOME_FETCH.json'))['outcomes_sha256']
    size = pd.read_csv(f'{DIR}/outcomes.csv').set_index('fod_id')['fire_size']; assert size.index.is_unique
    size = size.loc[R.s['fod_id'].values]
else:
    b_, g_, seed = SYN; rng = np.random.default_rng(int(seed))
    size = pd.Series(10 ** (b_ * L + g_ * L * Z0 + rng.normal(-0.7, 1.08, len(L))), index=R.s['fod_id'].values)
keepall = lambda d: (size.loc[d['fod_id'].values].values > 0)          # P1C's filter: fires with a recorded size above zero
B_WA, SE_WA = 0.05313557319560932, 0.012009584378082808; B33 = SE_WA * (2.53 - 0.4399131656732338)


def est(target, y='log', keep=None, extra=None, **fr):
    X, s = R.frame(keep=(lambda d: keepall(d) & (np.ones(len(d), bool) if keep is None else np.asarray(keep(d), bool))), **fr)
    if extra is not None:
        X = extra(X, s)
    v = size.loc[s['fod_id'].values].values
    y = np.log10(v) if y == 'log' else (v >= y).astype(float)
    if len(s) <= X.shape[1] + 1 or s['fire_year'].nunique() < 2:
        return dict(n=int(len(s)), k=int(X.shape[1]), not_estimable=True)
    D_ = S.Stat(X, target, s); b, sy, s2, sm = D_(y)
    return dict(n=D_.n, k=D_.k, est=b, se_year=sy, se_twoway=s2, se_max=sm, T=b / sm, ci95=[b - 1.96 * sm, b + 1.96 * sm])


def beta(**k):
    return est('log10_Aenc', wind=False, **k)


def gamma(**k):
    return est('L_x_w', **k)


is_ = lambda c: (lambda d: d['cause'].astype(str) == c)
known = lambda d: ~(((d['fire_year'] == 2020) & (d['doy'] >= 228) & (d['doy'] <= 259)) | ((d['fire_year'] == 2023) & (d['doy'] >= 213) & (d['doy'] <= 243)))
O = dict(synthetic=SYN, n_zero_size_dropped=int((~keepall(R.s)).sum()), critical=C, gamma_gate=K['gamma_gate'])
b = beta(); b.update(interval_registered=[b['est'] - C['C2'] * b['se_max'], b['est'] + C['C2'] * b['se_max']], verdict=S.beta_verdict(b['est'], b['se_max'], C['C2']))
b['reading'] = {'SUPPORTED': 'REPLICATED', 'CONTRADICTED': 'CONTRADICTED'}.get(b['verdict'], 'NOT REPLICATED' if b['est'] + C['C1'] * b['se_max'] < B33 else 'INCONCLUSIVE')
b['beta33_washington'] = B33; b['washington_estimate_inside_interval'] = bool(b['interval_registered'][0] <= B_WA <= b['interval_registered'][1])
b['minus_washington'] = dict(diff=b['est'] - B_WA, z=(b['est'] - B_WA) / (b['se_max'] ** 2 + SE_WA ** 2) ** .5)
O['test1_beta'] = b
g = gamma(); g.update(interval_registered=[g['est'] - C['C_W'] * g['se_max'], g['est'] + C['C_W'] * g['se_max']], verdict=S.gamma_verdict(g['est'], g['se_max'], C['C_W'], C['C1_W'], GMIN),
                      confirmatory=K['gamma_gate']['confirmatory'])
O['test2_gamma'] = g
e = beta(y=100); n100 = int((size[keepall(R.s)] >= 100).sum()); e.update(n_events=n100, share=n100 / e['n'], readable=n100 >= 50)
e.update(interval_registered=[e['est'] - C['C2_esc'] * e['se_max'], e['est'] + C['C2_esc'] * e['se_max']], verdict=S.beta_verdict(e['est'], e['se_max'], C['C2_esc']) if n100 >= 50 else 'TOO FEW LARGE FIRES')
O['secondary_escape_100ac'] = e
q = size[size > 0].quantile([.25, .5, .75, .9, .95, .99]); big = size[size >= 100]
O['describe'] = dict(size_quantiles={str(k): float(v) for k, v in q.items()}, n_ge_10=int((size >= 10).sum()), n_ge_100=n100, n_ge_1000=int((size >= 1000).sum()),
                     share_area_from_100ac=float(big.sum() / size.sum()), cause=R.s['cause'].value_counts().to_dict())
cut = np.quantile(Z0, [1 / 3, 2 / 3]); ter = pd.Series(np.digitize(Z0, cut), index=R.s['fod_id'].values)
O['terciles'] = dict(cuts_ms=(R.wmean + cut * R.wsd).tolist(), **{nm: beta(keep=lambda d, i=i: ter.loc[d['fod_id'].values].values == i) for i, nm in enumerate(('low', 'mid', 'high'))})


def add_erc(X, s):
    X['L_x_erc'] = (np.log10(s[R.a].values) - R.l_center) * s['erc_pct'].values; return X


def add_month(X, s):
    for m in sorted(s['month'].unique())[1:]:
        X[f'L_x_m{m}'] = (np.log10(s[R.a].values) - R.l_center) * (s['month'] == m).values
    return X


TOP = R.s[R.a].value_counts().idxmax()          # the compartment with the most fires, chosen from the blind table
O['largest_compartment'] = dict(acres=float(TOP), share_of_fires=float((R.s[R.a] == TOP).mean()))
O['beta_checks'] = dict(R13_without_known_megafire_windows=beta(keep=known), S13_no_regional_terms=beta(fes=rt.FES), S6b_human=beta(keep=is_('Human')), S6a_lightning=beta(keep=is_('Natural')),
                        S3_drop_coarse_coordinates=beta(keep=lambda d: ~d['coarse_coords'].astype(bool)), S8_years_2010_on=beta(keep=lambda d: d['fire_year'] >= 2010),
                        S11_no_fuel_term=beta(fes=('cause', 'month', 'fire_year', 'region40')), without_largest_compartment=beta(keep=lambda d: d[R.a] != TOP), P_ge_10ac=beta(y=10), P_ge_100ac_without_known=beta(y=100, keep=known))
O['gamma_checks'] = dict(R13_without_known_megafire_windows=gamma(keep=known), human=gamma(keep=is_('Human'), cause_terms=False), lightning=gamma(keep=is_('Natural'), cause_terms=False),
                         R1_percentile=gamma(wcol='W3_pct'), R2_daily_mean=gamma(wcol='W3mean'), R3_W1=gamma(wcol='W1'), R3_W7=gamma(wcol='W7'), R5_placebo=gamma(wcol='P3'),
                         R6_L_x_ERC=gamma(extra=add_erc), R7_L_x_month=gamma(extra=add_month), R9_no_regional_terms=gamma(fes=rt.FES),
                         R10_10_acres_plus=gamma(keep=lambda d: size.loc[d['fod_id'].values].values >= 10))
yrs = sorted(R.s['fire_year'].unique()); lo = [(int(y), beta(keep=lambda d, y=y: d['fire_year'] != y), gamma(keep=lambda d, y=y: d['fire_year'] != y)) for y in yrs]
O['leave_one_year_out'] = dict(beta_min=min(x[1]['est'] for x in lo), beta_max=max(x[1]['est'] for x in lo), beta_verdict_changes=[y for y, bb, _ in lo if S.beta_verdict(bb['est'], bb['se_max'], C['C2']) != b['verdict']],
                               gamma_min=min(x[2]['est'] for x in lo), gamma_max=max(x[2]['est'] for x in lo), gamma_verdict_changes=[y for y, _, gg in lo if S.gamma_verdict(gg['est'], gg['se_max'], C['C_W'], C['C1_W'], GMIN) != g['verdict']])
json.dump(O, open(OUT, 'w'), indent=1)
f = lambda r, k='': f"{r['est']:+.4f} se {r['se_max']:.4f} interval {np.round(r['interval_registered'], 4).tolist()} {r['verdict']} {k}"
print('TEST 1 slope  ', f(b, b['reading'])); print('TEST 2 wind   ', f(g, 'confirmatory' if g['confirmatory'] else 'descriptive only')); print('ESCAPE 100 ac ', f(e, f"events {n100}"))
