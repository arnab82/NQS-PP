#!/usr/bin/env python3
"""x_methods_test.py -- J1-J2, J2 = 0.5, the X point: how different signal-processing choices place the lowest line, on
(a) the exact 4x4 signal (true lowest level 1.128 J, 71 % of the weight) and (b) the 10x10 PP-NQS signal (tasks reaching t = 0.35).
Methods: PSD-Prony rank 1 / 2 / 3; rank 2 after damping C(t) e^{-eta t J} (eta = 0.1, 0.25, 0.5); symmetric matrix pencil (SMP);
peak of the Hann-windowed Fourier transform; spectral centroid (first moment, -Im C(dt) / (dt C(0))). Diagnostic only (working figure).
Inputs: scratch pole files m4X_T*.csv / m10X_T*.csv from psd_ranks_damp.jl and the X signals (sig4X.csv, sig10X_T035.csv).
    python3 superres/x_methods_test.py -> figures/J1J2/fig_x_methods_test.png
"""
import os, sys, glob, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); sys.path.insert(0, P)
sys.path.insert(0, os.path.expanduser("~/arnab/workspace/PP-Dynamics/NQS/j1j2_analysis"))
import paper_style as ps
from j1j2_05_methods import smp
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
SP = sys.argv[1] if len(sys.argv) > 1 else "/private/tmp/claude-501/-Users-arnab-arnab-workspace/c9d6586f-cec5-458c-ac57-660bee42a8a3/scratchpad"
DT = 0.05

def low(om, w, thr=0.20):
    om, w = np.asarray(om), np.asarray(w); m = w > 0
    if not m.any(): return np.nan
    f = w[m] / w[m].sum(); c = sorted(o for o, ff in zip(om[m], f) if ff >= thr and o > 0.05); return c[0] if c else np.nan

def series(sig):
    S = pd.read_csv(sig); S["t"] = S.t.round(4); S = S.drop_duplicates(["real", "kx", "ky", "t"])
    k0 = S.groupby(["kx", "ky"]).size().index[0]; S = S[(S.kx == k0[0]) & (S.ky == k0[1])]
    return {r: (g.sort_values("t").t.values, (g.sort_values("t").Re + 1j * g.sort_values("t").Im).values) for r, g in S.groupby("real")}

def ft_peak(t, c, T):
    m = t <= T + 1e-9; cs = np.concatenate([np.conj(c[m][:0:-1]), c[m]]); n = len(cs); w = np.hanning(n + 2)[1:-1]
    om = np.linspace(-1, 4, 2001); tt = np.arange(-(n // 2), n // 2 + 1) * DT
    spec = np.array([np.real(np.sum(w * cs * np.exp(1j * 4 * o * tt))) for o in om])
    k = om > 0.05; return om[k][np.argmax(spec[k])]

def centroid(t, c): return -np.imag(c[1]) / (DT * np.real(c[0])) / 4

def table(prefix, sig, Ts):
    ser = series(sig); rows = []
    for T in Ts:
        M = pd.read_csv(os.path.join(SP, f"{prefix}_T{T:.2f}.csv"))
        for (rk, eta), g in M.groupby(["rank", "eta"]):
            lab = f"PSD rank {rk}" if eta == 0 else (f"rank 2, damped η={eta:g}" if rk == 2 else None)
            if lab is None: continue
            per = g.groupby("real").apply(lambda h: low(h.omega, h.weight), include_groups=False)
            rows.append((lab, T, per.get(0, np.nan), np.nanstd(per[per.index > 0]) if (per.index > 0).any() else 0))
        vals = {}
        for r, (t, c) in ser.items():
            m = t <= T + 1e-9
            om, w = smp(c[m]); vals.setdefault("SMP", []).append(low(om, w))
            vals.setdefault("Hann FT peak", []).append(ft_peak(t, c, T))
        for lab, v in vals.items():
            v = np.array(v); rows.append((lab, T, v[0], np.nanstd(v[1:]) if len(v) > 1 else 0))
    cen = [centroid(t, c) for t, c in ser.values()]
    return pd.DataFrame(rows, columns=["method", "T", "omega", "err"]), cen[0], (np.nanstd(cen[1:]) if len(cen) > 1 else 0)

def main():
    ps.apply()
    A, cA, _ = table("m4X", os.path.join(SP, "sig4X.csv"), (0.20, 0.25, 0.30, 0.35, 0.40))
    B, cB, eB = table("m10X", os.path.join(SP, "sig10X_T035.csv"), (0.25, 0.30, 0.35))
    A.to_csv(os.path.join(H, "exact4", "x_methods_4x4.csv"), index=False); B.to_csv(os.path.join(H, "exact4", "x_methods_10x10.csv"), index=False)
    order = ["PSD rank 1", "PSD rank 2", "PSD rank 3", "rank 2, damped η=0.1", "rank 2, damped η=0.25", "rank 2, damped η=0.5", "SMP", "Hann FT peak"]
    col = {"PSD rank 1": "#9a9a9a", "PSD rank 2": ps.OURS, "PSD rank 3": "#2a9df4", "rank 2, damped η=0.1": ps.ALT,
           "rank 2, damped η=0.25": "#c2185b", "rank 2, damped η=0.5": "#7b1040", "SMP": "#e8b000", "Hann FT peak": "#555555"}
    mk = {"PSD rank 1": "s", "PSD rank 2": "o", "PSD rank 3": "^", "SMP": "D", "Hann FT peak": "x"}
    fig, ax = plt.subplots(1, 2, figsize=(ps.WIDTH_2COL, 3.0), sharey=True, gridspec_kw=dict(wspace=0.06))
    for a, D, title in ((ax[0], A, r"$\bf(a)$ exact $4\times4$ signal at X"), (ax[1], B, r"$\bf(b)$ PP-NQS $10\times10$ at X (tasks to $t=0.35$)")):
        for i, m in enumerate(order):
            d = D[D.method == m].sort_values("T")
            if d.empty: continue
            x = d["T"].values + (i - 3.5) * 0.0035
            a.errorbar(x, d.omega, d.err, fmt=mk.get(m, "v") + "-", color=col[m], ms=3.5, lw=0.9, elinewidth=0.7, capsize=1.2, label=m)
        a.set_title(title, loc="left", fontsize=7.6); a.set_xlabel(r"window $t_{\max}$"); a.grid(False)
    ax[0].axhline(1.128, color="k", lw=1.2); ax[0].text(0.198, 1.15, "exact lowest level 1.13 J (71 %)", fontsize=6.2)
    ax[0].axhline(cA, color="k", lw=0.8, ls=":"); ax[0].text(0.198, cA + 0.03, f"exact centroid {cA:.2f} J", fontsize=6.2)
    for v in (0.78, 1.33): ax[1].axhline(v, color="k", lw=0.9, ls="--")
    ax[1].text(0.247, 1.35, "exact 6×6 peaks 0.78, 1.33 J", fontsize=6.2)
    ax[1].axhspan(0.36, 0.44, color="#dddddd", zorder=0); ax[1].text(0.247, 0.46, "VMC 22×22, J₂ = 0.45–0.55", fontsize=6.2)
    ax[1].axhline(cB, color="k", lw=0.8, ls=":"); ax[1].text(0.247, cB + 0.03, f"centroid {cB:.2f}({eB*100:.0f}) J", fontsize=6.2)
    ax[0].set_ylabel(r"lowest line at X  ($\omega/J$)"); ax[0].set_ylim(0.2, 2.6)
    ax[1].legend(fontsize=5.8, loc="upper right", ncol=2, frameon=False)
    out = os.path.join(ps.FIGROOT, "J1J2", "fig_x_methods_test.png"); fig.savefig(out, dpi=220, bbox_inches="tight"); print("wrote", out)
    for lab, D in (("4x4 exact", A), ("10x10", B)):
        print(f"\n{lab}:"); print(D.pivot_table(index="method", columns="T", values="omega").reindex(order).round(3).to_string())

if __name__ == "__main__":
    main()
