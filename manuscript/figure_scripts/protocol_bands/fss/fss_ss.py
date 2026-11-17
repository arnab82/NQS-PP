#!/usr/bin/env python3
"""fss_ss.py -- Shastry–Sutherland finite-size scaling, 4×4 → 6×6 → 8×8 → 10×10 (J′/J = 0.63, 0.72, 0.80; 10×10: Tushar's
hand-off runs of 16 Nov, 2e-6 + w8, 16 tasks; 0.72 at 10×10 omitted, its state fails the check).
  4×4 (16 sites): exact time evolution of the exact ground state and of the trained RBM (local_4x4_checks, 4 sources,
       no truncation, no sampling), fitted like the cluster data (PSD-Prony rank 2) at t·J ≤ 1.0, and for the exact state
       also at t·J ≤ 4 (long window: the true 16-site line).
  6×6, 8×8: PP-NQS (protocol_bands: 1e-6 + w8, task bootstrap, PSD-Prony rank 2, t·J ≤ 1.0 and the 1.2 check).
Panels: (a) S(M)/N vs 1/L with a linear fit in 1/L (L = 4, 6, 8); (b) the low line at M (finite-size tower of states):
the lower of the two rank-2 lines, signed, with its weight; (c) the lowest line at X (≥ 20 % weight).
    python3 fss_ss.py   -> fig_ss_fss.png, ss_fss.csv
"""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); PI = np.pi
JP = ["0.63", "0.72", "0.80"]; COL = {"0.63": "#009E73", "0.72": "#E69F00", "0.80": "#0072B2"}

def pool_lines(name, tj, kx, ky, kind):
    p = pd.read_csv(os.path.join(P, "out", "poles", f"{name}_tJ{tj}_boot_r2.csv")); p = p[np.isclose(p.kx, kx) & np.isclose(p.ky, ky)]
    def pick(g):
        g = g[g.weight > 0]
        if g.empty: return np.nan, np.nan
        f = (g.weight / g.weight.sum()).values; om = g.omega.values
        if kind == "M":                                         # lower of the two lines, signed, if it carries ≥ 20 %
            i = np.argmin(om); return (om[i], f[i]) if f[i] >= 0.2 else (np.nan, np.nan)
        c = [(o, ff) for o, ff in sorted(zip(om, f)) if ff >= 0.2 and o > 0.05]; return c[0] if c else (np.nan, np.nan)
    w0, f0 = pick(p[p.real == 0]); b = np.array([pick(g)[0] for _, g in p[p.real > 0].groupby("real")]); b = b[np.isfinite(b)]
    return w0, f0, (np.percentile(b, 16) if len(b) > 10 else np.nan), (np.percentile(b, 84) if len(b) > 10 else np.nan)

def four(q, jp, src, T):
    p = pd.read_csv(os.path.join(H, "poles", f"ss4{'X' if q == 'X' else ''}_{jp}_{src}_T{T}_boot_r2.csv"))
    f = (p.weight / p.weight.sum()).values; om = p.omega.values
    if q == "M": i = np.argmin(om); return om[i], f[i]
    c = [(o, ff) for o, ff in sorted(zip(om, f)) if ff >= 0.2 and o > 0.05]; return c[0] if c else (np.nan, np.nan)

rows = []
s4 = pd.read_csv(os.path.join(H, "ss4_M_all.csv"))
for jp in JP:
    for src in ("exact", "proj"):
        g = s4[(s4.jp == float(jp)) & (s4.src == src) & (s4.t == 0)]
        r = dict(jp=jp, L=4, N=16, src="4×4 exact" if src == "exact" else "4×4 RBM", SM=g.Re.iloc[0], SM_sd=0.0)
        if jp != "0.63":
            r["wM"], r["fM"] = four("M", jp, src, "0.25"); r["wM_long"], _ = four("M", jp, "exact", "1.0") if src == "exact" else (np.nan, 0)
        r["wX"], r["fX"] = four("X", jp, src, "0.25"); r["wX_long"] = four("X", jp, "exact", "1.0")[0] if src == "exact" else np.nan
        rows.append(r)
    for L in (6, 8, 10):
        if L == 10 and jp == "0.72": continue               # 10x10 0.72 state fails its check (var/N 13, S^2 1.0)
        name = f"ss_{L}_{jp}"; D = pd.read_csv(os.path.join(P, "out", f"{name}_lines.csv"))
        mM = D[np.isclose(D.kx, PI) & np.isclose(D.ky, PI)].iloc[0]; mX = D[np.isclose(D.kx, PI) & np.isclose(D.ky, 0)].iloc[0]
        r = dict(jp=jp, L=L, N=L * L, src="PP-NQS", SM=mM.S, SM_sd=mM.S_sd, wX=mX["w1.0"], wX_sd=mX["sd1.0"], wX12=mX["w1.2"],
                 wX_exact=mX.get("exact", np.nan))
        if jp != "0.63":
            for tj in ("1.0", "1.2"):
                w0, f0, lo, hi = pool_lines(name, tj, PI, PI, "M"); r[f"wM{tj}"], r[f"fM{tj}"], r[f"wM{tj}_lo"], r[f"wM{tj}_hi"] = w0, f0, lo, hi
            r["wM"], r["fM"] = r["wM1.0"], r["fM1.0"]
        rows.append(r)
T = pd.DataFrame(rows); T["SMN"] = T.SM / T.N; T["SMN_sd"] = T.SM_sd / T.N; T.to_csv(os.path.join(H, "ss_fss.csv"), index=False)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 3, figsize=(15, 4.9))
# (a) S(M)/N vs 1/L
a = ax[0]; xx = np.linspace(0, 0.27, 50); fits = {}
for jp in JP:
    q = T[(T.jp == jp) & (T.src != "4×4 exact")].sort_values("L"); e = T[(T.jp == jp) & (T.src == "4×4 exact")]
    a.errorbar(1 / q.L, q.SMN, yerr=q.SMN_sd, fmt="o-", color=COL[jp], ms=6, capsize=2, label=f"J′/J = {jp}: 4×4 RBM, 6×6 / 8×8 PP-NQS")
    a.plot(1 / e.L, e.SMN, "D", mfc="none", mec=COL[jp], ms=8, label="4×4 exact ground state" if jp == "0.72" else None)
    if jp != "0.63":
        w = 1 / np.maximum(q.SMN_sd.values, 1e-3); c, cov = np.polyfit(1 / q.L.values, q.SMN.values, 1, w=w, cov="unscaled")
        fits[jp] = (c[1], np.sqrt(cov[1, 1])); a.plot(xx, np.polyval(c, xx), color=COL[jp], lw=0.9, ls="--")
        a.annotate(f"L→∞: {c[1]:.3f} ± {np.sqrt(cov[1, 1]):.3f}", (0.003, c[1]), color=COL[jp], fontsize=8, va="bottom")
a.set_xlim(0, 0.27); a.set_xlabel("1 / L"); a.set_ylabel("S(M) / N  (Pauli units)"); a.set_title("(a) structure factor at M = (π, π)", loc="left")
a.legend(fontsize=7, frameon=False, loc="upper left"); a.grid(alpha=0.25)
# (b) low line at M vs 1/N
a = ax[1]
for jp in ("0.72", "0.80"):
    q = T[(T.jp == jp) & (T.src == "PP-NQS")].sort_values("N"); e = T[(T.jp == jp) & (T.src == "4×4 exact")]; rb = T[(T.jp == jp) & (T.src == "4×4 RBM")]
    for tj, mk, alpha in (("1.0", "o", 1.0), ("1.2", "s", 0.55)):
        a.errorbar(1 / q.N + (0.0006 if tj == "1.2" else 0), q[f"wM{tj}"], yerr=[(q[f"wM{tj}"] - q[f"wM{tj}_lo"]).clip(lower=0), (q[f"wM{tj}_hi"] - q[f"wM{tj}"]).clip(lower=0)],
                   fmt=mk, color=COL[jp], ms=6, capsize=2, alpha=alpha, label=f"J′/J = {jp}, PP-NQS t·J ≤ {tj}" if True else None)
    a.plot(1 / rb.N, rb.wM, "o", color=COL[jp], ms=6); a.plot(1 / e.N, e.wM_long, "D", mfc="none", mec=COL[jp], ms=9)
    xs = np.linspace(0, 0.07, 20); a.plot(xs, e.wM_long.iloc[0] * 16 * xs, color=COL[jp], lw=0.8, ls=":")
    for _, r in pd.concat([rb, q]).iterrows():
        if np.isfinite(r.fM): a.annotate(f"{100 * r.fM:.0f} %", (1 / r.N, r.wM), textcoords="offset points", xytext=(6, -3), fontsize=7, color=COL[jp])
a.axhline(0, color="#999", lw=0.7); a.set_xlim(0, 0.07)
a.set_xlabel("1 / N"); a.set_ylabel("low line at M  ω / J"); a.legend(fontsize=7, frameon=False, loc="upper left")
a.set_title("(b) tower-of-states line at M (labels: weight)", loc="left"); a.grid(alpha=0.25)
a.text(0.035, 0.32, "dotted: ω ∝ 1/N through the 4×4 exact point\n◇ 4×4 exact (t·J ≤ 4), ● 4×4 RBM (t·J ≤ 1.0)", fontsize=7, color="#555")
# (c) lowest line at X vs 1/N
a = ax[2]
for jp in JP:
    q = T[(T.jp == jp) & (T.src == "PP-NQS")].sort_values("N"); e = T[(T.jp == jp) & (T.src == "4×4 exact")]; rb = T[(T.jp == jp) & (T.src == "4×4 RBM")]
    xq = np.concatenate([1 / rb.N.values, 1 / q.N.values]); yq = np.concatenate([rb.wX.values, q.wX.values]); sq = np.concatenate([[0], q.wX_sd.values])
    a.errorbar(xq, yq, yerr=sq, fmt="o-", color=COL[jp], ms=6, capsize=2, label=f"J′/J = {jp}: 4×4 RBM, PP-NQS (t·J ≤ 1.0)")
    a.plot(1 / e.N, e.wX_long, "D", mfc="none", mec=COL[jp], ms=9)
    if jp == "0.63": a.plot(1 / q.N, q.wX_exact, "s", mfc="none", mec=COL[jp], ms=8, label="0.63: exact dimer state on the same W(t)")
a.set_xlim(0, 0.07); a.set_xlabel("1 / N"); a.set_ylabel("lowest line at X = (π, 0)  ω / J"); a.grid(alpha=0.25)
a.set_title("(c) lowest line at X (◇: 4×4 exact, t·J ≤ 4)", loc="left"); a.legend(fontsize=7, frameon=False, loc="lower right")
fig.suptitle("Shastry–Sutherland, finite-size scaling 4×4 → 6×6 → 8×8 (16, 36, 64 sites); ω in units of the dimer coupling J", fontsize=10)
fig.tight_layout(); os.makedirs(os.path.join(P, "shastry_sutherland"), exist_ok=True)
fig.savefig(os.path.join(P, "shastry_sutherland", "fig_ss_fss.png"), dpi=160)
print(T[["jp", "L", "src", "SMN", "SMN_sd", "wM", "fM", "wX", "wX_long"]].round(4).to_string(index=False)); print("S(M)/N extrapolations:", fits)
