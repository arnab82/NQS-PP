#!/usr/bin/env python3
"""
isotropic_corr.py -- rotation-averaged correlator from the X and Z channels.

    python isotropic_corr.py <xtx.csv> <ztz.csv> <out.csv>

    C_iso(r, t) = [2 ⟨X_c(t) X_j⟩ + ⟨Z_c(t) Z_j⟩] / 3,   err = sqrt(4 err_x² + err_z²) / 3

H is SU(2) symmetric, so for the exact singlet ground state C^xx = C^yy = C^zz and C_iso = C^xx.
An RBM in the Z basis breaks the spin rotation symmetry (its in-plane order is too strong);
averaging the observable over global rotations removes that bias at no extra modelling cost.
Inputs: combined (optionally D4-symmetrised) files from combine_nqs_corr.jl / symmetrize_corr.py.
Output keeps their columns (observable = "iso"), so it is a drop-in PSD-Prony input.
"""
import sys
import numpy as np
import pandas as pd


def main():
    fx, fz, out = sys.argv[1:4]
    x = pd.read_csv(fx); z = pd.read_csv(fz)
    key = ["time", "site"]
    m = x.merge(z[key + ["Re", "Im", "err_Re", "err_Im"]], on=key, suffixes=("", "_z"), validate="1:1")
    if len(m) != len(x):
        raise SystemExit(f"time/site rows do not match: {len(x)} xtx vs {len(m)} merged")
    r = m[x.columns].copy()
    r["observable"] = "iso"
    r["Re"] = (2 * m.Re + m.Re_z) / 3
    r["Im"] = (2 * m.Im + m.Im_z) / 3
    r["err_Re"] = np.sqrt(4 * m.err_Re ** 2 + m.err_Re_z ** 2) / 3
    r["err_Im"] = np.sqrt(4 * m.err_Im ** 2 + m.err_Im_z ** 2) / 3
    r.to_csv(out, index=False)
    t0 = r[np.isclose(r.time, r.time.min())]
    print(f"wrote {out}: {len(r)} rows; t=0 Γ sum Σ_j C_iso = {t0.Re.sum():+.4f} (exact 0)")


if __name__ == "__main__":
    main()
