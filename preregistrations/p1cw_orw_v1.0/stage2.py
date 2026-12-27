#!/usr/bin/env python3
"""P1C-W Stage 2 (west-side Oregon Cascades): shared design and statistics code.

The sample filter, design matrix and regional terms are P1C's frozen run_test.py (imported unchanged). The wind terms are
those of the frozen Stage 1 calibrate_wind.py. This module only (a) lets the centering value of log10 compartment area be
the blind median of the region at hand, as plan section 5 says, instead of the Washington constant, and (b) computes the
frozen statistics for many outcome vectors at once. test_equivalence.py checks both against the published Washington results.
No outcome is read here.
"""
import importlib.util
import os
import sys

import numpy as np
import pandas as pd
from scipy import sparse

FORBID = {'fire_size', 'fire_size_class', 'cont_date', 'cont_doy', 'cont_time'}


def load_rt(p1c_dir):
    """P1C's frozen run_test.py as a module."""
    sys.path.insert(0, p1c_dir)
    spec = importlib.util.spec_from_file_location('rt', os.path.join(p1c_dir, 'run_test.py'))
    rt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rt)
    return rt


class Region:
    """The blind usable sample of one region: definition B, uncensored, off barriers, ERC and wind present."""

    def __init__(self, rt, pred_csv, wind_csv, l_center=None):
        self.rt = rt
        pred = pd.read_csv(pred_csv)
        self.wind = pd.read_csv(wind_csv)
        for t in (pred, self.wind):
            assert not ({c.lower() for c in t.columns} & FORBID), 'outcome field present'
        self.n_table = len(pred)
        pred = rt.add_regions(pred).merge(self.wind[['fod_id', 'W3']], on='fod_id', how='left', validate='1:1')
        self.s, self.a = rt.sample(pred.assign(fire_size=1.0), 'B', extra=lambda d: d['W3'].notna())
        self.L10 = np.log10(self.s[self.a].values)
        self.l_center = round(float(np.median(self.L10)), 2) if l_center is None else l_center
        w = self.s['W3'].values
        self.wmean, self.wsd = float(w.mean()), float(w.std())

    def causes(self, s):
        return [(c, 'Natural' if c == 'Natural' else 'Missing') for c in sorted(s['cause'].astype(str).unique()) if c != 'Human']

    def frame(self, wcol='W3', keep=None, fes=None, wind=True, cause_terms=True):
        """Design matrix. wind=False gives M2R (or M2 with fes=rt.FES); wind=True gives M2R-W.
        Wind is always scaled on the full usable sample."""
        rt, s = self.rt, self.s
        fes = rt.FES_R if fes is None else fes
        m = np.ones(len(s), bool) if keep is None else np.asarray(keep(s), bool)
        if wind:
            w = s[['fod_id']].merge(self.wind[['fod_id', wcol]], on='fod_id', how='left', validate='1:1')[wcol].values
            assert np.isfinite(w).all()
            z = ((w - w.mean()) / w.std())[m]
        s = s[m]
        X = rt.design(s, self.a, 'rho_B', 'M2', fes)
        if wind:
            L = np.log10(s[self.a].values) - self.l_center
            X['wind_z'] = z
            X['L_x_w'] = L * z
            if cause_terms:
                for lvl, tag in self.causes(s):
                    d = (s['cause'].astype(str) == lvl).values.astype(float)
                    X[f'L_x_{tag}'], X[f'w_x_{tag}'] = L * d, z * d
        return X.loc[:, X.std(ddof=0).gt(0) | (X.columns == 'const')], s


class Stat:
    """est, SE_year, SE_two-way (year x 20 km block), SE_max for one coefficient, for a matrix of outcome vectors (n x r).
    Same arithmetic as run_test.fit_twoway / simcal.Design.stats, fallback included."""

    def __init__(self, X, target, s, block_m=20000):
        self.X = X.values.astype(float)
        self.n, self.k = self.X.shape
        assert self.n > self.k
        self.A = np.linalg.pinv(self.X.T @ self.X)
        self.P = self.A @ self.X.T
        self.h = self.P[list(X.columns).index(target)]
        yr = s['fire_year'].astype(str).values
        blk = ((s['x'] // block_m).astype(int).astype(str) + '_' + (s['y'] // block_m).astype(int).astype(str)).values
        self.g = []
        for lab in (yr, blk, np.char.add(np.char.add(yr.astype(str), '|'), blk.astype(str))):
            _, inv = np.unique(lab, return_inverse=True)
            G = int(inv.max()) + 1
            M = sparse.csr_matrix((np.ones(self.n), (inv, np.arange(self.n))), shape=(G, self.n))
            self.g.append((M, G / (G - 1) * (self.n - 1) / (self.n - self.k), G))
        self.years, self.blocks = self.g[0][2], self.g[1][2]

    def __call__(self, Y):
        Y = np.asarray(Y, float)
        one = Y.ndim == 1
        Y = Y[:, None] if one else Y
        est = self.h @ Y
        W = self.h[:, None] * (Y - self.X @ (self.P @ Y))
        vy, vb, vyb = (c * ((M @ W) ** 2).sum(0) for M, c, _ in self.g)
        v2 = vy + vb - vyb
        v2 = np.where(v2 <= 0, np.maximum(vy, vb), v2)
        out = est, np.sqrt(vy), np.sqrt(v2), np.sqrt(np.maximum(vy, v2))
        return tuple(float(v[0]) for v in out) if one else out


def beta_verdict(b, sm, C2):
    """P1C's registered decision."""
    return 'SUPPORTED' if b - C2 * sm > 0 else ('CONTRADICTED' if b + C2 * sm < 0 else 'NOT SUPPORTED')


def gamma_verdict(g, sm, C_W, C1_W, gmin):
    """Stage 1 plan section 7."""
    if g + C_W * sm < 0:
        return 'SUPPORTED'
    if g - C_W * sm > 0:
        return 'CONTRADICTED'
    if g - C1_W * sm > -gmin and g + C1_W * sm < gmin:
        return 'WIND-INVARIANT'
    return 'INCONCLUSIVE'
