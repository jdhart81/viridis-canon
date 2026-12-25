#!/usr/bin/env python3
"""Exploratory checks reported in the wildfire compartment working paper (2026-12-25). NOT REGISTERED: every check was
chosen after the P1C result was known. Run from this folder; needs numpy, pandas, scipy. Writes exploratory_checks.json."""
import json
import numpy as np
import pandas as pd
from scipy.ndimage import distance_transform_edt
from scipy.optimize import minimize_scalar

P = '../p1c_newa_v1.4/'
d = pd.read_csv(P + 'predictors_blind.csv.gz').merge(pd.read_csv('../p1c_newa_v1.4_results/outcomes.csv'), on='fod_id', validate='1:1')
cell = lambda km: (d.x // (km * 1000)).astype(int).astype(str) + '_' + (d.y // (km * 1000)).astype(int).astype(str)
d['blk'], d['reg'], d['yr'], d['mo'] = cell(20), cell(40), d.fire_year.astype(str), d.month.astype(str)
u = d[(~d.on_hold_B.astype(bool)) & (~d.cens_B.astype(bool)) & (d.Aenc_B > 0) & d.erc_pct.notna()].copy()
assert len(u) == 11314
u['L'], u['Y'] = np.log10(u.Aenc_B), np.log10(u.fire_size)


def X_(s, reg=True, extra=None):
    num = [s.L, s.erc_pct, np.log10(s.rho_B + .001), np.log10(s.road_dist_m + 30), np.ones(len(s))]
    fe = [f for f in ['fuel_group', 'cause', 'mo', 'yr'] + (['reg'] if reg else []) if s[f].nunique() > 1]
    D = pd.get_dummies(s[fe].astype(str), drop_first=True).values.astype(float)
    return np.column_stack([np.asarray(c, float) for c in num] + ([extra] if extra is not None else []) + [D])


def ols(X, y, s, j=0):
    """Estimate and the larger of the year-clustered and two-way (year, 20 km block) standard errors."""
    A = np.linalg.pinv(X.T @ X); b = A @ X.T @ y; e = y - X @ b; n, k = X.shape

    def V(g):
        S = pd.DataFrame(X * e[:, None]).groupby(np.asarray(g)).sum().values; G = len(S)
        return (A @ (S.T @ S) @ A)[j, j] * G / (G - 1) * (n - 1) / (n - k)
    vy = V(s.yr)
    return float(b[j]), float(max(vy, vy + V(s.blk) - V(s.yr + '|' + s.blk)) ** .5)


def random_intercept(X, y, g):
    """REML random intercept for g; returns quasi-demeaned X and y."""
    g = pd.factorize(np.asarray(g))[0]; I = [np.where(g == i)[0] for i in range(g.max() + 1)]; n, k = X.shape
    XX, Xy, yy = X.T @ X, X.T @ y, y @ y
    sx = np.array([X[i].sum(0) for i in I]); sy = np.array([y[i].sum() for i in I]); m = np.array([len(i) for i in I])

    def f(t):
        l = np.exp(t); w = l / (1 + l * m); A = XX - (sx.T * w) @ sx; b = Xy - (sx.T * w) @ sy; bt = np.linalg.solve(A, b)
        s2 = (yy - (w * sy ** 2).sum() - b @ bt) / (n - k)
        return (n - k) * np.log(s2) + np.log1p(l * m).sum() + np.linalg.slogdet(A)[1]
    l = np.exp(minimize_scalar(f, bounds=(-12, 3), method='bounded').x); Xs, ys = X.copy(), y.copy()
    for i, mm in zip(I, m):
        w = 1 - 1 / np.sqrt(1 + l * mm); Xs[i] -= w * X[i].mean(0); ys[i] -= w * y[i].mean()
    return Xs, ys


E, y = {}, u.Y.values
fr = u.fire_size / u.Aenc_B
E['size_acres_quantiles'] = {q: float(u.fire_size.quantile(q)) for q in (.25, .5, .75, .9, .95, .99)}
E['comp_acres_quantiles'] = {q: float(u.Aenc_B.quantile(q)) for q in (.1, .25, .5, .75, .9)}
E['share_fire_over_1pct_of_compartment'] = float((fr > .01).mean())
E['share_fire_over_10pct'] = float((fr > .1).mean()); E['share_fire_exceeds'] = float((fr > 1).mean())
esc = fr[u.fire_size >= 10]; E['n10'] = len(esc); E['esc_over_10pct'] = float((esc > .1).mean()); E['esc_exceeds'] = float((esc > 1).mean())
E['primary'] = ols(X_(u), y, u)
for t in (1, 10, 100):
    b = (u.fire_size >= t).astype(float).values
    E[f'P(size>={t}ac)_per_tenfold'] = ols(X_(u), b, u) + (float(b.mean()),)
E['share_area_from_100ac'] = float(u.fire_size[u.fire_size >= 100].sum() / u.fire_size.sum())
E['region_random_effect'] = {km: ols(*random_intercept(X_(u, False), y, cell(km).loc[u.index]), u) for km in (10, 20, 40, 60, 80, 120)}
s = u[u.cause.isin(['Human', 'Natural'])]
Xc = X_(s, extra=((s.L.values - 3.63) * (s.cause == 'Natural').values)[:, None])
E['human_slope'], E['lightning_minus_human'] = ols(Xc, s.Y.values, s, 0), ols(Xc, s.Y.values, s, 5)


def grp(c, m=30):
    c = c.fillna('missing').astype(str); return c.where(c.map(c.value_counts()) >= m, 'other')


for n, k in (('agency', ['agency']), ('owner', ['owner']), ('agency_and_owner', ['agency', 'owner'])):
    X = X_(u, extra=np.column_stack([pd.get_dummies(grp(u[c]), drop_first=True).values.astype(float) for c in k]))
    E['adjust_' + n] = ols(X, y, u); E['adjust_' + n + '_P100'] = ols(X, (u.fire_size >= 100).astype(float).values, u)
for n, m in (('road_within_500m', u.road_dist_m <= 500), ('road_beyond_500m', u.road_dist_m > 500)):
    E[n] = ols(X_(u[m]), u[m].Y.values, u[m]) + (int(m.sum()),)
bd = distance_transform_edt(np.load(P + 'compartments_static.npz')['labB'] > 0)[u.row.values, u.col.values] * 30.0
rad = np.sqrt(u.fire_size.values * 4046.86 / np.pi); big = u.fire_size.values >= 100
E['barrier_distance_m_quantiles'] = {q: float(np.quantile(bd, q)) for q in (.1, .25, .5, .75, .9)}
E['equiv_radius_m_median'] = float(np.median(rad))
E['share_radius_reaches_nearest_barrier'] = float((rad >= bd).mean())
E['share_radius_reaches_nearest_barrier_100ac'] = float((rad >= bd)[big].mean())
E['start_within_500m_of_road'] = float((u.road_dist_m <= 500).mean())
json.dump(E, open('exploratory_checks.json', 'w'), indent=1)
