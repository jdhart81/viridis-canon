#!/usr/bin/env python3
"""P1C-W Stage 2: critical values and power for the two registered tests, on the blind Oregon design. No outcome is read.

Tests, each T = estimate / max(SE two-way, SE year):
  beta   compartment slope under M2R (P1C's decision rule)
  gamma  slope x wind under M2R-W (Stage 1 plan section 7)
  esc    registered secondary: slope of P(fire >= 100 acres) under M2R
Null error models: the 81 of P1C's screened family, its 52 retained stress models, the 5 date-effect shares Stage 1
retained, and 2 models whose noise grows with wind. All screens used the public Washington pilot, never Oregon.
Fields are exact (Cholesky at the ignition points), where P1C drew the isotropic ones on a 1 km grid.
For esc, each null draw is cut at its top 2.25% (the Washington share), which makes a rare yes/no outcome with the same
dependence. Critical values are the largest 95th (90th) percentile of |T| over all models but iid, rounded up, and
never below Stage 1's floors of 2.53 and 2.08.
Usage: python3 calibrate_oregon.py P1C_DIR PRED_CSV WIND_CSV LABELS_NPZ STAGE1_CALIBRATION_WIND OUT.json [reps] [power_reps]"""
import hashlib, json, math, os, sys, time
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import multiprocessing as mp
import numpy as np
import stage2 as S

P1C, PRED, WIND, LAB, ST1, OUT = sys.argv[1:7]
REPS = int(sys.argv[7]) if len(sys.argv) > 7 else 4000
PREPS = int(sys.argv[8]) if len(sys.argv) > 8 else 2000
rt = S.load_rt(P1C)
import simcal  # noqa: E402  (from P1C_DIR)
R = S.Region(rt, PRED, WIND)
X, s = R.frame(wind=False); Xw, sw = R.frame()
assert (s.index == sw.index).all()
DB, DG = S.Stat(X, 'log10_Aenc', s), S.Stat(Xw, 'L_x_w', sw)
N = DB.n; Z = Xw['wind_z'].values; LC = R.L10 - R.l_center
XS, YS = s['x'].values.astype(float), s['y'].values.astype(float)
labB = np.load(LAB)['labB']; _, INV_C = np.unique(labB[s['row'].values, s['col'].values], return_inverse=True)
_, INV_D = np.unique((s['fire_year'].astype(int) * 1000 + s['doy'].astype(int)).values, return_inverse=True)
CAL = json.load(open(P1C + '/CALIBRATION.json')); CV = json.load(open(P1C + '/CRITICAL_VALUES.json')); W1 = json.load(open(ST1))
TOT = CAL['models']['iid']['var_total']; PREV = 0.0225; GMIN = 0.0265; B_WA = 0.05313557319560932
t0 = time.time()

MODELS = [dict(name='cal:' + n, kind='field', block=v.get('block_share', 0.0), share=v.get('field_share', 0.0),
               rx_km=v.get('range_km'), ry_km=v.get('range_km')) for n, v in CAL['models'].items()]
MODELS += [dict(name='stress:' + n, kind=v['kind'], share=v['share'], block=0.0, rx_km=v.get('rx_km'), ry_km=v.get('ry_km'))
           for n, v in CV['stress_set']['models'].items()]
MODELS += [dict(name=n, kind='date', share=v['share'], block=0.0) for n, v in W1['models'].items() if v['kind'] == 'date']
MODELS += [dict(name=n, kind='het', a=v['a'], share=0.0, block=0.0) for n, v in W1['models'].items() if v['kind'] == 'het']


def draws(m, reps, seed, batch=200):
    """Null errors, n x batch, for one model."""
    Lc = simcal.exact_chol(XS, YS, m['rx_km'], m['ry_km'])[0] if m['kind'] == 'field' and m['share'] > 0 else None
    rng = np.random.default_rng(seed)
    nb = DB.blocks; blk = DB.g[1][0].tocoo(); binv = np.empty(N, int); binv[blk.col] = blk.row
    for b0 in range(0, reps, batch):
        r = min(batch, reps - b0)
        E = rng.normal(0, math.sqrt(TOT * (1 - m['share'] - m['block'])), (N, r))
        if m['block'] > 0:
            E += rng.normal(0, math.sqrt(TOT * m['block']), (nb, r))[binv]
        if Lc is not None:
            E += math.sqrt(TOT * m['share']) * (Lc @ rng.normal(size=(N, r)))
        elif m['kind'] in ('comp', 'date'):
            inv = INV_C if m['kind'] == 'comp' else INV_D
            E += math.sqrt(TOT * m['share']) * rng.normal(size=(inv.max() + 1, r))[inv]
        elif m['kind'] == 'het':
            sd = np.exp(m['a'] * Z / 2); E *= (sd / math.sqrt((sd ** 2).mean()))[:, None]
        yield E


def null_job(a):
    i, m = a; T = {'beta': [], 'gamma': [], 'esc': []}
    for E in draws(m, REPS, 50_000_000 + i):
        for k, D in (('beta', DB), ('gamma', DG)):
            b, _, _, sm = D(E); T[k].append(b / sm)
        b, _, _, sm = DB((E > np.quantile(E, 1 - PREV, axis=0)).astype(float)); T['esc'].append(b / sm)
    q = {k: np.quantile(np.abs(np.concatenate(v)), [.90, .95]).tolist() for k, v in T.items()}
    return m['name'], q


def power_job(a):
    m, what, val, C = a; n = {}; est = []
    y0 = (B_WA if what == 'gamma' else val) * R.L10 + (val * LC * Z if what == 'gamma' else 0.0)
    for E in draws(m, PREPS, 90_000_000 + int(abs(val) * 1e5) + (7 if what == 'gamma' else 0)):
        b, _, _, sm = (DG if what == 'gamma' else DB)(y0[:, None] + E); est += b.tolist()
        for bb, ss in zip(b, sm):
            v = S.gamma_verdict(bb, ss, C['C_W'], C['C1_W'], GMIN) if what == 'gamma' else S.beta_verdict(bb, ss, C['C2'])
            n[v] = n.get(v, 0) + 1
    return m['name'], what, val, {k: v / PREPS for k, v in n.items()}, float(np.mean(est)), float(np.std(est))


if __name__ == '__main__':
    ctx = mp.get_context('fork')
    print(f'n={N} k={DB.k}/{DG.k} years {DB.years} blocks {DB.blocks} center {R.l_center} wind {R.wmean:.3f}/{R.wsd:.3f} models {len(MODELS)}', flush=True)
    res = {}
    with ctx.Pool(2) as p:
        for i, (nm, q) in enumerate(p.imap_unordered(null_job, list(enumerate(MODELS)))):
            res[nm] = q; print(f"{i + 1:3d} {nm:34s} q95 beta {q['beta'][1]:.3f} gamma {q['gamma'][1]:.3f} esc {q['esc'][1]:.3f} ({time.time() - t0:.0f}s)", flush=True)
    up = lambda v: math.ceil(v * 100 - 1e-9) / 100
    sp = [k for k in res if k != 'cal:iid']; C, bind = {}, {}
    for key, c2, c1 in (('beta', 'C2', 'C1'), ('gamma', 'C_W', 'C1_W'), ('esc', 'C2_esc', 'C1_esc')):
        for c, j, floor in ((c2, 1, 2.53), (c1, 0, 2.08)):
            top = max(sp, key=lambda k: res[k][key][j]); C[c] = max(floor, up(res[top][key][j])); bind[c] = [top, res[top][key][j]]
    print(json.dumps(C), json.dumps(bind), flush=True)
    by = {m['name']: m for m in MODELS}; jobs = []
    for nm in dict.fromkeys(('cal:iid', bind['C2'][0])):
        jobs += [(by[nm], 'beta', v, C) for v in (0.0, 0.0265, B_WA, 0.079, 0.10)]
    for nm in dict.fromkeys(('cal:iid', bind['C_W'][0])):
        jobs += [(by[nm], 'gamma', v, C) for v in (0.0, -0.02, -0.03, -0.04, -B_WA)]
    power = {}
    with ctx.Pool(2) as p:
        for nm, w, v, calls, mean, sd in p.imap_unordered(power_job, jobs):
            power.setdefault(w, {}).setdefault(nm, {})[f'{v:.4f}'] = dict(calls, mean_estimate=mean, sd_estimate=sd)
            print('power', w, nm, round(v, 4), calls, round(mean, 4), round(sd, 4), flush=True)
    gate = {nm: d['-0.0400'].get('SUPPORTED', 0.0) for nm, d in power['gamma'].items()}
    h = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
    json.dump(dict(design=dict(n=N, k_beta=DB.k, k_gamma=DG.k, years=DB.years, blocks=DB.blocks, regions_40km=int(s['region40'].nunique()),
                               l_center=R.l_center, wind_mean=R.wmean, wind_sd=R.wsd), reps=REPS, power_reps=PREPS, critical=C, binding=bind,
                   gamma_min=GMIN, q90_q95_absT=res, power=power, gamma_gate=dict(power_at_minus_0_04=gate, confirmatory=bool(min(gate.values()) >= 0.5)),
                   sha256={'stage2.py': h('stage2.py'), 'calibrate_oregon.py': h('calibrate_oregon.py'), 'predictors_blind.csv': h(PRED), 'wind_blind_or.csv': h(WIND)},
                   seconds=round(time.time() - t0)), open(OUT, 'w'), indent=1)
    print('done', round(time.time() - t0), 's')
