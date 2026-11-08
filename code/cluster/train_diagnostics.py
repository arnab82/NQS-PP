#!/usr/bin/env python3
"""
train_diagnostics.py -- quality report for an RBM training run (train_rbm.jl / train_tfim.jl), for checkpoint decisions.

    python3 train_diagnostics.py <RBM_FILE>.log.csv --N 576 [--out train_<jobid>.out] [--window 50] [--eref -0.6694]

Per window of iterations it reports
    E/N            mean energy per site (Pauli units; ÷4 for S·S units) and its standard error
    var/N          energy variance per site, Var(E_loc)/N (0 for an exact eigenstate)
    V-score        N·Var(E)/E² (Wu et al., Science 2024): size-independent variance measure, 0 for an eigenstate;
                   comparable between lattice sizes and with published NQS / tensor-network values
    acc            Metropolis acceptance
    ΔE/N           drop of E/N relative to the previous window, and whether it exceeds 2× the window noise
and, from the job output (--out), the number of REVERT lines per window. The final verdict says whether training is
still improving (continue), has plateaued (stop: further iterations do not help), or is unstable (fix the optimizer
before extending). With --eref (E/N in S·S units, e.g. a QMC value for this L), it also prints the relative error.
The verdict concerns convergence of the variational energy and variance; it does not measure fidelity.
"""
import argparse, re
import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("log"); ap.add_argument("--N", type=int, required=True, help="number of sites")
ap.add_argument("--out", help="SLURM output of the training job (for REVERT counts)")
ap.add_argument("--window", type=int, default=50)
ap.add_argument("--eref", type=float, help="reference E/N in S·S units (Pauli/4), e.g. QMC for this lattice")
a = ap.parse_args()

d = pd.read_csv(a.log)
if d.empty:
    raise SystemExit("empty log")
d["e"] = d.E / a.N; d["v"] = d.varE / a.N; d["V"] = a.N * d.varE / d.E ** 2
rev = []
if a.out:
    for line in open(a.out, errors="replace"):
        m = re.match(r"\s*(\d+)\s+REVERT", line)
        if m:
            rev.append(int(m.group(1)))
rev = np.array(rev)

w = a.window
d["win"] = (d.iter - 1) // w
rows, prev = [], None
for k, g in d.groupby("win"):
    lo, hi = int(g.iter.min()), int(g.iter.max())
    e, se = g.e.mean(), g.e.std(ddof=1) / np.sqrt(len(g)) if len(g) > 1 else np.nan
    r = dict(iters=f"{lo}-{hi}", n=len(g), E_N=e, err=se, E_N_SS=e / 4, var_N=g.v.median(), V=g.V.median(),
             acc=g.acc.mean(), reverts=int(((rev >= lo) & (rev <= hi)).sum()) if len(rev) else 0)
    if prev is not None:
        r["dE_N"] = e - prev[0]; r["sig"] = abs(e - prev[0]) > 2 * np.hypot(se, prev[1])
    rows.append(r); prev = (e, se)
t = pd.DataFrame(rows)
pd.set_option("display.width", 200); pd.set_option("display.max_rows", 200)
print(t.to_string(index=False, float_format=lambda x: f"{x:.6g}"))

last = t.iloc[-1]
print(f"\nlast window {last.iters}: E/N = {last.E_N:.6f} ± {last.err:.1e} (S·S: {last.E_N_SS:.6f}), "
      f"var/N = {last.var_N:.4g}, V-score = {last.V:.3g}, acceptance {last.acc:.2f}")
if a.eref is not None:
    print(f"relative energy error vs E_ref = {a.eref}: {(last.E_N_SS - a.eref) / abs(a.eref):+.3%}")
n_rev = len(rev); frac_rev = n_rev / max(1, int(d.iter.max()))
unstable = frac_rev > 0.1 or last.acc < 0.1 or (len(t) > 1 and t.V.iloc[-1] > 2 * t.V.min())
improving = len(t) > 1 and bool(t.get("sig", pd.Series([False])).iloc[-1]) and t.dE_N.iloc[-1] < 0
if unstable:
    print(f"VERDICT: UNSTABLE ({n_rev} reverts in {int(d.iter.max())} iterations; acceptance {last.acc:.2f}; "
          f"V-score {last.V:.3g} vs best {t.V.min():.3g}): stabilise the optimizer before extending training")
elif improving:
    print("VERDICT: STILL IMPROVING (energy dropped by more than 2σ in the last window): continue to the next checkpoint")
else:
    print("VERDICT: PLATEAU (no significant energy drop in the last window): more iterations of this schedule will not help; "
          "evaluate correlations, or change α / samples / learning rate")
