#!/usr/bin/env python3
"""j1j2_10_preview_windows.py -- 10x10 J1-J2, J2 = 0.5 preview bands on Γ–X–M–Γ, ONE FIGURE PER FIT WINDOW (t <= 0.25 and t <= 0.30),
xx channel only, from j1j2_10_preview_cluster.py outputs (signals + rank-2 poles, task bootstrap). Per window:
  fig_j1j2_05_10c_xx_gxmg_t{0.25,0.30}_freq_momentum.png  S(k,ω) map of that window's poles + lowest line ± σ + VMC 22×22 (digitized)
  fig_j1j2_05_10c_xx_gxmg_t{0.25,0.30}_correlations.png   Re C(k,t)/C(k,0) with that window's rank-2 extension
"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); sys.path.insert(0, P)
import protocol_bands as pb
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.colors import LogNorm
PI = np.pi; L = 10; GXMG = [(0, 0), (PI, 0), (PI, PI), (0, 0)]; LAB = ["Γ", "X", "M", "Γ"]
KIND = os.environ.get("COMB", "iso")                      # xx, or iso = (2 xx + zz)/3 (protocol; zz has 10.4k samples since 2026-11-20)
SIG = os.path.join(pb.OUT, f"j1j2_05_10c_{KIND}_signals.csv")
LBL = {"xx": "xx only", "zz": "zz only"}.get(KIND, "C_iso = (2xx + zz)/3")
NS = "tasks reaching t = 0.35 only: xx 13.5k, zz 48k samples"
FB = "/Users/arnab/arnab/workspace/NQS-PP-study/paper/5_j1j2_J2_0.5/digitized/ferrari_becca_2018_fig3_peaks.csv"

def arc(kx, ky):
    a, b = abs((kx + PI) % (2 * PI) - PI), abs((ky + PI) % (2 * PI) - PI); a, b = max(a, b), min(a, b)
    if abs(b) < 1e-6: return a
    if abs(a - PI) < 1e-6: return PI + b
    if abs(a - b) < 1e-6: return 2 * PI + np.sqrt(2) * (PI - a)
    return None

def main():
    W = pd.read_csv(os.path.join(P, "w/j1j2_10.csv")); kof = {(m, n): (g.kx.iloc[0], g.ky.iloc[0]) for (m, n), g in W.groupby(["m", "n"])}
    pts, xs, ticks = pb.path_points(L, GXMG)
    S = pd.read_csv(SIG); S["t"] = S.t.round(4); S0 = S[(S.t == 0) & (S.real == 0)]; smax = np.abs(S0.Re).max()
    fb = pd.read_csv(FB); fb = fb[fb.kind == "magnon"].copy(); fb["x"] = [arc(p, q) for p, q in zip(fb.kx, fb.ky)]
    fb = fb[~((fb.m == 0) & (fb.n == 0))].dropna(subset=["x"]).sort_values("x")
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    out = []
    for tm in (0.30, 0.35):
        p = pd.read_csv(os.path.join(pb.OUT, "poles", f"j1j2_05_10c_{KIND}_t{tm:.2f}_boot_r2.csv")); p0 = p[p.real == 0]
        rows = []
        for mn, x in zip(pts, xs):
            kx, ky = kof[mn]; s0 = S[np.isclose(S.kx, kx) & np.isclose(S.ky, ky) & (S.t == 0)]
            Sk, Ssd = s0[s0.real == 0].Re.iloc[0], s0[s0.real > 0].Re.std(); g = p[np.isclose(p.kx, kx) & np.isclose(p.ky, ky)]
            ok = mn != (0, 0) and abs(Sk) > max(3 * Ssd, 0.01 * smax) and len(g)
            b = np.array([pb.lowest(gb) for _, gb in g[g.real > 0].groupby("real")]) if ok else np.array([]); b = b[np.isfinite(b)]
            rows.append(dict(x=x, kx=kx, ky=ky, S=Sk, S_sd=Ssd, w=pb.lowest(g[g.real == 0]) if ok else np.nan, sd=b.std() if len(b) > 5 else np.nan))
        D = pd.DataFrame(rows); D["tmax"] = tm; out.append(D)
        # ---- frequency–momentum
        OM = np.linspace(0, 4.0, 300); s = 0.10; Z = np.full((len(OM), len(pts)), np.nan)
        for i, mn in enumerate(pts):
            if not np.isfinite(D.w.iloc[i]): continue
            kx, ky = kof[mn]; g = p0[np.isclose(p0.kx, kx) & np.isclose(p0.ky, ky)]; g = g[g.weight > 0]
            Z[:, i] = sum(wt * np.exp(-0.5 * ((OM - o) / s) ** 2) / (np.sqrt(2 * PI) * s) for o, wt in zip(g.omega, g.weight))
        fig, (a, w_) = plt.subplots(2, 1, figsize=(8.6, 7.2), sharex=True, gridspec_kw={"height_ratios": [2.2, 1], "hspace": 0.07})
        e = np.concatenate([[xs[0] - (xs[1] - xs[0]) / 2], (xs[1:] + xs[:-1]) / 2, [xs[-1] + (xs[-1] - xs[-2]) / 2]])
        oe = np.concatenate([OM - (OM[1] - OM[0]) / 2, [OM[-1] + (OM[1] - OM[0]) / 2]]); vmax = np.nanmax(Z)
        im = a.pcolormesh(e, oe, Z, cmap="magma", norm=LogNorm(vmin=vmax * 1e-3, vmax=vmax), shading="flat")
        fig.colorbar(im, ax=[a, w_], pad=0.01, fraction=0.04, label=f"S(k, ω), rank-2 PSD-Prony, t ≤ {tm:.2f} (Gaussian σ = 0.1 J)")
        for j2, ls in ((0.45, (0, (5, 3))), (0.55, (0, (1, 1.5)))):
            d = fb[fb.J2 == j2]; a.plot(d.x, d.omega, color="w", lw=1.2, ls=ls, label=f"VMC 22×22, J2 = {j2:g} (Ferrari & Becca 2018, digitized)")
        a.errorbar(D.x, D.w, yerr=D.sd, fmt="o-", color="#56B4E9", ms=5, lw=1.3, capsize=2, mec="k", mew=0.4,
                   label=f"PP-NQS lowest line, t ≤ {tm:.2f} (task-bootstrap σ)")
        for t_ in ticks: a.axvline(t_, color="w", lw=0.4, alpha=0.5)
        a.set_ylim(0, 4); a.set_ylabel("ω / J"); a.legend(fontsize=7.5, loc="upper right", framealpha=0.85)
        a.set_title(f"10×10 J1–J2, J2 = 0.5, {LBL} — PREVIEW, fit window t ≤ {tm:.2f}  ({NS})", loc="left", fontsize=9)
        w_.errorbar(D.x, D.S, yerr=D.S_sd, fmt="o-", color="#0072B2", ms=4, lw=1.2, capsize=2); w_.set_ylabel("S(k) = C(k, 0)")
        w_.set_xticks(ticks); w_.set_xticklabels(LAB); w_.grid(alpha=0.25)
        fig.savefig(os.path.join(H, f"fig_j1j2_05_10c_{KIND}_gxmg_t{tm:.2f}_freq_momentum.png"), dpi=160, bbox_inches="tight"); plt.close(fig)
        # ---- correlation functions with this window's extension
        good = [i for i in range(len(pts)) if np.isfinite(D.w.iloc[i]) and pts[i] not in pts[:i]]
        nc = 4; nr = int(np.ceil(len(good) / nc)); fig, ax = plt.subplots(nr, nc, figsize=(3.1 * nc, 2.3 * nr), sharex=True, sharey=True, squeeze=False)
        tt = np.linspace(0, 0.37, 200)
        for a_, i in zip(ax.flat, good):
            kx, ky = kof[pts[i]]; g = S[np.isclose(S.kx, kx) & np.isclose(S.ky, ky)]
            piv = g.pivot(index="real", columns="t", values="Re") + 1j * g.pivot(index="real", columns="t", values="Im")
            r = piv.div(piv[0.0], axis=0); m = np.real(r.loc[0].values); sd = np.real(r.loc[1:].values).std(axis=0)
            a_.axvspan(0, tm, color="#ece9e1", zorder=0)
            a_.errorbar(np.array(r.columns), m, yerr=sd, fmt="o", ms=3, color="#0072B2", capsize=1.5, zorder=3, label="data (task-bootstrap σ)")
            q = p0[np.isclose(p0.kx, kx) & np.isclose(p0.ky, ky)]
            if len(q):
                ce = sum(wt * np.exp(-1j * o * 4 * tt) for o, wt in zip(q.omega, q.weight))
                a_.plot(tt, np.real(ce / ce[0]), color="#D55E00", lw=1.2, label=f"rank-2 extension (fit t ≤ {tm:.2f})")
            a_.axhline(0, color="#bbb", lw=0.6); a_.grid(alpha=0.2)
            a_.set_title(f"k = ({kx / PI:.1f}, {ky / PI:.1f})π, ω₀ = {D.w.iloc[i]:.2f}({0 if not np.isfinite(D.sd.iloc[i]) else D.sd.iloc[i] * 100:.0f}) J", fontsize=8)
        for a_ in ax.flat[len(good):]: a_.axis("off")
        for a_ in ax[-1]: a_.set_xlabel(f"t (code time; fit window t ≤ {tm:.2f} shaded)")
        for a_ in ax[:, 0]: a_.set_ylabel("Re C(k,t)/C(k,0)")
        h, l = ax.flat[0].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=2, frameon=False, fontsize=8)
        fig.suptitle(f"10×10 J1–J2, J2 = 0.5, {LBL} — PREVIEW: correlation functions, fit window t ≤ {tm:.2f}", y=1.0, fontsize=9.5)
        fig.tight_layout(rect=(0, 0, 1, 0.96)); fig.savefig(os.path.join(H, f"fig_j1j2_05_10c_{KIND}_gxmg_t{tm:.2f}_correlations.png"), dpi=140); plt.close(fig)
    pd.concat(out).to_csv(os.path.join(pb.OUT, f"j1j2_05_10c_{KIND}_gxmg_windows_lines.csv"), index=False)

if __name__ == "__main__":
    main()
