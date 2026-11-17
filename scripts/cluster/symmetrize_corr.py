#!/usr/bin/env python3
"""
symmetrize_corr.py -- average C(r, t) = ⟨X_c(t) X_j⟩ over the lattice point group D4.

    python symmetrize_corr.py <combined.csv> <out.csv> --L 10 [--time-col time]

For each displacement r = j − c on the L×L torus, the value is replaced by the mean over its
(up to 8) images under rotations and reflections. The exact correlator is D4 symmetric, so this
removes noise and the RBM's residual point-group breaking at no cost. Errors are propagated as
for independent samples (an upper bound on the reduction, since images share samples).
Columns are kept, so the output is a drop-in input for PSD-Prony's bz_path_spectrum.jl.
Sites use the PP-MPS / PSD-Prony snake order: row y = (s−1)÷L, x reversed on odd rows.
"""
import argparse
import numpy as np
import pandas as pd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--L", type=int, required=True)
    ap.add_argument("--time-col", default="time")
    a = ap.parse_args()
    L = a.L
    d = pd.read_csv(a.inp)

    def xy(s):
        r, c = divmod(s - 1, L)
        return ((L - 1 - c) if r % 2 else c), r

    def site(x, y):
        x %= L; y %= L
        return y * L + ((L - 1 - x) if y % 2 else x) + 1

    def images(dx, dy):
        out = set()
        for p, q in ((dx, dy), (dy, dx)):
            for sp in (1, -1):
                for sq in (1, -1):
                    out.add(((sp * p) % L, (sq * q) % L))
        return out

    parts = []
    for c, gsrc in d.groupby("source_site"):
        xc, yc = xy(int(c))
        imgmap = {}
        for s in range(1, L * L + 1):
            x, y = xy(s)
            imgmap[s] = [site(xc + a_, yc + b_) for a_, b_ in images((x - xc) % L, (y - yc) % L)]
        for t, g in gsrc.groupby(a.time_col):
            g = g.set_index("site")
            out = g.copy()
            for s, imgs in imgmap.items():
                sub = g.loc[imgs]
                out.loc[s, "Re"] = sub.Re.mean(); out.loc[s, "Im"] = sub.Im.mean()
                for col in ("err_Re", "err_Im"):
                    if col in g:
                        out.loc[s, col] = np.sqrt((sub[col] ** 2).sum()) / len(sub)
            parts.append(out.reset_index())
    res = pd.concat(parts)[d.columns]
    res.to_csv(a.out, index=False)
    gam = res.groupby(a.time_col).Re.sum()
    print(f"wrote {a.out}: {len(res)} rows; Γ sum Σ_j Re C_j(t) = {gam.round(4).tolist()[:6]} ... (exact singlet: 0)")


if __name__ == "__main__":
    main()
