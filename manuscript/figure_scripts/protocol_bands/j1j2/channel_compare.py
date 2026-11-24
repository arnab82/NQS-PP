#!/usr/bin/env python3
"""channel_compare.py -- J1-J2, J2 = 0.5: does the channel choice matter?  C_iso = (2 C_xx + C_zz)/3 (protocol) vs xx only vs zz only.
(a) 6x6 pair-product state (exact Lanczos peaks of Ferrari & Becca 2018 as ground truth), t <= 0.25 and 0.30, rank-2 PSD-Prony,
    task bootstrap (xx and zz tasks resampled independently), Ferrari–Becca path.
(b) 10x10 pp1118, the 22 Nov evening pools (each window from its own task set, out/pool_nov22eve_T030/T035/T040 lines files).
Working figure / table only.
    python3 j1j2/channel_compare.py -> figures/J1J2/fig_j1j2_channel_compare.png, out/j1j2_05_6_channel_lines.csv
"""
import os, sys, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); sys.path.insert(0, P); sys.path.insert(0, H)
import protocol_bands as pb, paper_style as ps
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
PI = np.pi; NB = 200; L = 6
def fold(kx, ky):
    a, b = abs((kx + PI) % (2 * PI) - PI), abs((ky + PI) % (2 * PI) - PI); return round(max(a, b), 3), round(min(a, b), 3)

def six():
    c = pb.SYS["j1j2_05_6"]; W = pd.read_csv(os.path.join(P, c["w"])); N = W.site.max()
    pts = sorted(set(pb.path_points(L, c["nodes"])[0])); Wm = {(m, n): g.sort_values("site") for (m, n), g in W.groupby(["m", "n"])}
    wv = {mn: (Wm[mn].wre + 1j * Wm[mn].wim).values for mn in pts}
    ts, X = pb.load_tasks(c["res"], "xtx", N); _, Z = pb.load_tasks(c["res"], "ztz", N)
    print(f"6x6: {len(X)} xx / {len(Z)} zz tasks to t = {pb.TMAX}")
    rng = np.random.default_rng(5); comb = {"iso": (2 / 3, 1 / 3), "xx": (1, 0), "zz": (0, 1)}; rows = {k: [] for k in comb}
    for b in range(NB + 1):
        ix = np.arange(len(X)) if b == 0 else rng.integers(0, len(X), len(X)); iz = np.arange(len(Z)) if b == 0 else rng.integers(0, len(Z), len(Z))
        xm, zm = X[ix].mean(0), Z[iz].mean(0)
        for name, (a, z) in comb.items():
            Cb = a * xm + z * zm
            for mn in pts:
                s = Cb @ wv[mn]; kx, ky = Wm[mn].kx.iloc[0], Wm[mn].ky.iloc[0]
                rows[name] += [(L, kx, ky, b, t, v.real, v.imag) for t, v in zip(ts, s)]
    out = []
    for name, r in rows.items():
        sig = f"j1j2_05_6_ch_{name}_signals.csv"; pd.DataFrame(r, columns=["L", "kx", "ky", "real", "t", "Re", "Im"]).to_csv(os.path.join(pb.OUT, sig), index=False)
        for tm in (0.25, 0.30):
            tag = f"j1j2_05_6_ch_{name}_t{tm:.2f}"
            subprocess.run(["julia", f"--project={pb.JENV}", "-t", "8", os.path.join(pb.OUT, "psd_rank2_boot.jl")], check=True, cwd=pb.OUT,
                           env=dict(os.environ, SIG=sig, OTAG=tag, TMAX=str(tm)), stdout=subprocess.DEVNULL)
            Q = pd.read_csv(os.path.join(pb.OUT, "poles", tag + "_boot_r2.csv")); Q = Q[Q.real >= 0]
            for (kx, ky), g in Q.groupby(["kx", "ky"]):
                k = fold(kx, ky)
                if k == (0.0, 0.0): continue
                per = g.groupby("real").apply(pb.lowest, include_groups=False)
                out.append(dict(comb=name, tmax=tm, a=k[0], b=k[1], omega=per.get(0, np.nan), err=np.nanstd(per[per.index > 0])))
    D = pd.DataFrame(out).drop_duplicates(["comb", "tmax", "a", "b"]); D.to_csv(os.path.join(pb.OUT, "j1j2_05_6_channel_lines.csv"), index=False)
    return D

def main():
    ps.apply(); D6 = six()
    ref = {(round(PI, 3), 0.0): (0.78, 1.33), (round(PI, 3), round(PI, 3)): (0.50,), (round(2 * PI / 3, 3), round(PI / 3, 3)): (1.45, 2.1)}
    print("\n6x6 vs exact Lanczos (lowest exact level first):")
    for k, ex in ref.items():
        s = "  ".join(f"{c} t<={tm:.2f} {D6[(D6.comb == c) & (D6.tmax == tm) & (D6.a == k[0]) & (D6.b == k[1])].omega.iloc[0]:.2f}"
                      f"({D6[(D6.comb == c) & (D6.tmax == tm) & (D6.a == k[0]) & (D6.b == k[1])].err.iloc[0]*100:.0f})"
                      for c in ("iso", "xx", "zz") for tm in (0.25, 0.30))
        print(f"  k=({k[0]/PI:.2f},{k[1]/PI:.2f})π exact {ex}:  {s}")
    for c in ("iso", "xx", "zz"):
        for tm in (0.25, 0.30):
            d = D6[(D6.comb == c) & (D6.tmax == tm)]; dev = []
            for k, ex in ref.items():
                r = d[(d.a == k[0]) & (d.b == k[1])]
                if len(r): dev.append(abs(r.omega.iloc[0] - ex[0]))
            print(f"  {c:>3} t<={tm:.2f}: mean |line - lowest exact| over X, M, (2π/3,π/3) = {np.mean(dev):.3f} J; median error bar {d.err.median():.3f} J")
    # 10x10 comparison, each window from its own task set
    fig, ax = plt.subplots(1, 3, figsize=(ps.WIDTH_2COL, 2.8), sharey=True, gridspec_kw=dict(wspace=0.06))
    cols = {"iso": ps.OURS, "xx": "#2a9df4", "zz": ps.ALT}; mk = {"iso": "o", "xx": "s", "zz": "^"}
    pts, xs, ticks = pb.path_points(10, pb.GXM)
    for a, (d, tm) in zip(ax, (("T030", 0.30), ("T035", 0.35), ("T040", 0.40))):
        Lf = pd.read_csv(os.path.join(P, "out", f"{os.environ.get('J10POOL', 'pool_nov23b')}_{d}", "j1j2_05_10c_lines.csv")); Lf = Lf[np.isclose(Lf.tmax, tm)]
        for i, c in enumerate(("iso", "xx", "zz")):
            x_, y_, e_ = [], [], []
            for x, (m, n) in zip(xs, pts):
                kx, ky = (2 * PI * m / 10) % (2 * PI), (2 * PI * n / 10) % (2 * PI)
                r = Lf[(Lf.comb == c) & np.isclose(Lf.kx % (2 * PI), kx, atol=1e-3) & np.isclose(Lf.ky % (2 * PI), ky, atol=1e-3)]
                if (m % 10, n % 10) == (0, 0) or r.empty: continue
                x_.append(x + (i - 1) * 0.05); y_.append(r.omega.iloc[0]); e_.append(r.err.iloc[0])
            a.errorbar(x_, y_, e_, fmt=mk[c] + "-", color=cols[c], ms=3.2, lw=0.8, elinewidth=0.7, capsize=1.2, label=c if c != "iso" else "iso (protocol)")
        ps.kpath(a, ticks, ["Γ", "X", "M", "Γ"]); a.set_ylim(0, 2.6); a.set_title(rf"$10\times10$, $t\leq{tm:.2f}$", fontsize=7.4, loc="left")
    ax[0].set_ylabel(r"lowest line ($\omega/J$)"); ax[0].legend(fontsize=6.3, frameon=False, loc="upper left")
    out = os.path.join(ps.FIGROOT, "J1J2", "fig_j1j2_channel_compare.png"); fig.savefig(out, dpi=220, bbox_inches="tight"); print("wrote", out)

if __name__ == "__main__":
    main()
