#!/usr/bin/env python3
"""P1C-W Stage 2 freeze. Fills the plan from the blind files, checks invariants, hashes everything into FREEZE.json.
Usage: python3 freeze_or.py P1C_DIR WORK_DIR      (run in the registration folder; refuses if FREEZE.json or outcomes exist)
       python3 freeze_or.py --verify"""
import glob, gzip, hashlib, io, json, os, re, sys, time
import numpy as np, pandas as pd
PLAN = 'PREREGISTRATION_P1CW_ORW_v1.0.md'
FROZEN = [PLAN, 'README.md', 'plan_template.md', 'stage2.py', 'calibrate_oregon.py', 'run_oregon.py', 'fetch_outcomes_or.py', 'freeze_or.py', 'build_predictors_or.py', 'fetch_data.py', 'fetch_era5_wind.py',
          'build_wind.py', 'test_equivalence.py', 'p1_config.json', 'predictors_blind.csv.gz', 'wind_blind_or.csv', 'CALIBRATION_OR.json', 'calibrate_oregon.out', 'EQUIVALENCE_STAGE2.json',
          'WIND_CHECK.json', 'raw_requests.log', 'raw_era5_requests.log']
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()


def fill(P1C):
    import stage2 as S
    rt = S.load_rt(P1C); R = S.Region(rt, 'predictors_blind.csv.gz', 'wind_blind_or.csv'); K = json.load(open('CALIBRATION_OR.json')); D, C = K['design'], K['critical']
    assert len(R.s) == D['n']
    for f, h in K['sha256'].items():
        got = hashlib.sha256(gzip.open('predictors_blind.csv.gz').read()).hexdigest() if f == 'predictors_blind.csv' else sha(f)
        assert got == h, f'calibration is stale for {f}'
    q = R.s[R.a].quantile([.1, .5, .9]); pct = lambda v: f'{100 * v:.0f}%'
    def tab(what, vals):
        names = list(K['power'][what]); hard = [n for n in names if n != 'cal:iid'][0]
        return '\n'.join(f"| {float(v):+.3f} | {pct(K['power'][what]['cal:iid'][v].get('SUPPORTED', 0))} | {pct(K['power'][what][hard][v].get('SUPPORTED', 0))} |" for v in vals)
    gate = K['gamma_gate']; gp = gate['power_at_minus_0_04']; pb = K['power']['beta']; hard = [n for n in pb if n != 'cal:iid'][0]; wa = f'{0.05313557319560932:.4f}'
    note = (f"If Oregon's slope equals Washington's, Test 1 finds it {pct(pb['cal:iid'][wa].get('SUPPORTED', 0))} of the time with independent errors and {pct(pb[hard][wa].get('SUPPORTED', 0))} under the hardest model. "
            "A NOT SUPPORTED result is therefore not evidence of no effect unless it also reads NOT REPLICATED.")
    ca = R.s['cause'].value_counts(); wc = json.load(open('WIND_CHECK.json'))
    vc = R.s[R.a].value_counts()
    v = dict(TOPA=f'{vc.index[0]:,.0f}', TOPS=pct(vc.iloc[0] / len(R.s)), Y1=int(pd.read_csv('predictors_blind.csv.gz')['fire_year'].max()), NTABLE=f'{R.n_table:,}', N=f"{D['n']:,}", AMED=f'{q[.5]:,.0f}', A10=f'{q[.1]:,.0f}', A90=f'{q[.9]:,.0f}', LC=D['l_center'],
             CAUSES=f"{ca.get('Human', 0):,} human, {ca.get('Natural', 0):,} lightning, {len(R.s) - ca.get('Human', 0) - ca.get('Natural', 0)} unknown", WM=f"{D['wind_mean']:.2f}", WS=f"{D['wind_sd']:.2f}",
             NM=len(K['q90_q95_absT']), REPS=f"{K['reps']:,}", C2=C['C2'], C1=C['C1'], CW=C['C_W'], C1W=C['C1_W'], CE=C['C2_esc'], POWB=tab('beta', list(pb['cal:iid'])), POWG=tab('gamma', list(K['power']['gamma']['cal:iid'])),
             GATEP=' and '.join(pct(x) for x in gp.values()) + ' (independent errors and hardest model)', GATE='Test 2 is confirmatory.' if gate['confirmatory'] else 'Test 2 is descriptive only.', POWNOTE=note, WINDCHK=wc['text'])
    t = open('plan_template.md').read()
    for k, x in v.items():
        t = t.replace('{{' + k + '}}', str(x))
    assert not re.search(r'\{\{', t), re.findall(r'\{\{\w+\}\}', t)
    open(PLAN, 'w').write(t)


def main(P1C, WORK):
    for f in ('outcomes.csv', 'FREEZE.json', 'results.json'):
        assert not os.path.exists(f), f'{f} present'
    pred = pd.read_csv('predictors_blind.csv.gz'); w = pd.read_csv('wind_blind_or.csv'); bad = {'fire_size', 'fire_size_class', 'cont_date', 'cont_doy', 'cont_time'}
    assert not (({c.lower() for c in pred.columns} | {c.lower() for c in w.columns}) & bad)
    raw = json.load(open(WORK + '/p1c/raw/fpafod_ignitions_blind.json')); keys = {k.lower() for f in raw for k in f['attributes']}
    assert not (keys & (bad | {'mtbs_id', 'mtbs_fire_name', 'complex_name'})), keys
    assert set(pred['fod_id']) == set(w['fod_id']) and w.notna().all().all() and pred['fod_id'].is_unique
    assert json.load(open('EQUIVALENCE_STAGE2.json'))['all_match'] and json.load(open('WIND_CHECK.json'))['match']
    K = json.load(open('CALIBRATION_OR.json'))['critical']; assert min(K['C2'], K['C_W'], K['C2_esc']) >= 2.53 and min(K['C1'], K['C1_W']) >= 2.08
    fill(P1C)
    rawf = sorted(glob.glob(WORK + '/p1c/raw/*.json') + glob.glob(WORK + '/p1c/raw/*.npy') + glob.glob(WORK + '/p1c/raw/erc/*.nc') + glob.glob(WORK + '/raw/era5/*.npz') + [WORK + '/p1c/compartments_static.npz'])
    name = lambda p: p.replace(WORK + '/p1c/', '').replace(WORK + '/', '')
    rec = dict(version='1.0', stage='2 (west-side Oregon Cascades, blind)', frozen_at_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), critical_values=K,
               note='Frozen before any FPA FOD fire size, size class or containment field for this region was requested. Raw inputs are not shipped; their hashes are in raw_sha256.',
               sha256={f: sha(f) for f in FROZEN}, p1c_sha256={f: sha(f'{P1C}/{f}') for f in ('run_test.py', 'simcal.py', 'CALIBRATION.json', 'CRITICAL_VALUES.json')}, raw_sha256={name(p): sha(p) for p in rawf})
    json.dump(rec, open('FREEZE.json', 'w'), indent=1); print('frozen', len(FROZEN), 'files,', len(rawf), 'raw inputs at', rec['frozen_at_utc'], sha('FREEZE.json'))


if __name__ == '__main__':
    if sys.argv[1] == '--verify':
        F = json.load(open('FREEZE.json')); m = [f for f, h in F['sha256'].items() if sha(f) != h]; print('OK' if not m else f'MISMATCH {m}'); sys.exit(bool(m))
    main(sys.argv[1], sys.argv[2])
