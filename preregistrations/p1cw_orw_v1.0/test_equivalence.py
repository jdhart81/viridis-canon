#!/usr/bin/env python3
"""Check stage2.py on the PUBLISHED Washington data (P1C v1.4 and P1C-W Stage 1): it must reproduce their numbers.
Reads Washington outcomes only, public since 2026-10-22. Usage: python3 test_equivalence.py WA_DIR OUT.json"""
import json, sys
import numpy as np, pandas as pd
import stage2 as S
WA, OUT = sys.argv[1], sys.argv[2]
rt = S.load_rt(WA + '/p1c')
R = S.Region(rt, WA + '/p1c/predictors_blind.csv', WA + '/wind_blind_newa.csv')
size = pd.read_csv(WA + '/outcomes_wa.csv').set_index('fod_id')['fire_size']
y = np.log10(size.loc[R.s['fod_id'].values].values)
P = json.load(open(WA + '/results_wa.json'))['primary_test']; G = json.load(open(WA + '/results_wind_wa.json'))
X, s = R.frame(wind=False); b, sy, s2, sm = S.Stat(X, 'log10_Aenc', s)(y)
Xw, sw = R.frame(); g, gy, g2, gm = S.Stat(Xw, 'L_x_w', sw)(y)
X0, s0 = R.frame(wind=False, fes=rt.FES); m2 = S.Stat(X0, 'log10_Aenc', s0)(y)
S13 = [r for r in json.load(open(WA + '/results_wa.json'))['sensitivity'] if r['label'].startswith('S13')][0]
esc = S.Stat(X, 'log10_Aenc', s)((size.loc[s['fod_id'].values].values >= 100).astype(float))
rows = {'n': (len(s), P['n']), 'center': (R.l_center, 3.63), 'beta': (b, P['beta']), 'beta SE year': (sy, P['se_year']),
        'beta SE max': (sm, P['se_max']), 'gamma': (g, G['primary_gamma']['est']), 'gamma SE max': (gm, G['primary_gamma']['se_max']),
        'M2 beta (S13)': (m2[0], S13['beta']), 'M2 SE max': (m2[3], S13['se_max']),
        'P(>=100 ac) slope': (esc[0], 0.007472495673580654), 'P(>=100 ac) SE': (esc[3], 0.002250385949521341)}
ok = True
for k, (mine, pub) in rows.items():
    d = abs(mine - pub); good = d < 1e-9; ok &= good
    print(('PASS ' if good else 'FAIL ') + f'{k}: stage2 {mine:.10g}  published {pub:.10g}')
json.dump(dict(all_match=bool(ok), rows={k: [float(a), float(p)] for k, (a, p) in rows.items()}), open(OUT, 'w'), indent=1)
sys.exit(0 if ok else 1)
