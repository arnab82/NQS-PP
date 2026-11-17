#!/usr/bin/env python3
"""superres.py -- super-resolution comparison on the protocol-band data (same task-bootstrap replicas, same windows).

Methods (all on C(k,t), t·J ≤ 1.0 and ≤ 1.2, i.e. 6–7 points at dt·J = 0.2):
  psd1, psd2, psd3  PSD-Prony rank 1/2/3 (positive weights, real frequencies; psd_ranks_damp.jl)
  smp               symmetric matrix pencil on C(−t) = C(t)* (2n−1 points), poles projected on the unit circle, NNLS weights
  mp                plain matrix pencil on C(t), t ≥ 0: complex poles (frequency ω and decay γ), complex amplitudes
  fdm               windowed filter diagonalization (diagnostic only; not used for the bands)
  ft                Fourier transform of C(t) e^{−η|t|} (no super-resolution): peak of the broadened spectrum
Lowest line = lowest pole with ≥ 20 % of the weight at ω > 0.05 J (mp: |amplitude| weights; ft: the lowest peak with ≥ 20 % of
the maximum). Damping: C(t) → C(t) e^{−η t·J}, η = 0, 0.25, 0.5, 1, 2 J, applied before every method.
    python3 superres.py <name>        (name as in ../protocol_bands.py, e.g. j1j2_05_6, ss_6_0.72)
Writes out/<name>_superres.csv and fig_<name>_methods.png, fig_<name>_damping.png.
"""
TCODE = {"1.0": "0.25", "1.2": "0.30"}   # window label → code time t
import os, sys, subprocess, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H); OUT = os.path.join(H, "out"); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, P); sys.path.insert(0, os.path.join(P, "..", "j1j2_analysis"))
import protocol_bands as pb
from j1j2_05_methods import smp, fdm
PI = np.pi; DT = 0.05; ETAS = [0.0, 0.25, 0.5, 1.0, 2.0]; WIN = {"1.0": 0.25, "1.2": 0.30}; WMIN = 0.20
JENV = os.path.expanduser("~/arnab/workspace/NQS-PP/code/env")

def sdir(name):
    d = os.path.join(H, pb.LATDIR[name.split("_")[0]]); os.makedirs(d, exist_ok=True); return d

def low_w(om, w):
    om, w = np.asarray(om, float), np.abs(np.asarray(w)); f = w / max(w.sum(), 1e-300)
    c = sorted(o for o, ff in zip(om, f) if ff >= WMIN and o > 0.05); return c[0] if c else np.nan

def mp(c, rel=0.02, cap=3):
    """plain matrix pencil (Hua & Sarkar) on t ≥ 0: complex poles z = e^{−i ω_P dt − γ_P dt}"""
    n = len(c); Lp = n // 2; Y = np.array([c[i:i + Lp + 1] for i in range(n - Lp)])
    _, s, Vh = np.linalg.svd(Y, full_matrices=False); M = int(np.clip((s / s[0] > rel).sum(), 1, cap)); V = Vh[:M].T
    z = np.linalg.eigvals(np.linalg.pinv(V[:-1]) @ V[1:])
    A = z[None, :] ** np.arange(n)[:, None]; a = np.linalg.lstsq(A, c, rcond=None)[0]
    return -np.angle(z) / DT / 4, -np.log(np.abs(z)) / DT / 4, a        # ω (J), γ (J), amplitudes

OMG = np.linspace(-1, 6, 701)
def ft(c):
    """Fourier transform of the symmetric series (C(−t) = C(t)*), trapezoid; returns the spectrum on OMG (J)"""
    n = np.arange(-len(c) + 1, len(c)); cs = np.concatenate([np.conj(c[:0:-1]), c]); t = n * DT * 4  # t·J
    S = np.real(np.exp(1j * OMG[:, None] * t[None, :]) @ cs) * DT * 4; return S
def ft_low(S):
    i = [j for j in range(1, len(S) - 1) if S[j] >= S[j - 1] and S[j] >= S[j + 1] and S[j] >= WMIN * S.max() and OMG[j] > 0.05]
    return OMG[i[0]] if i else np.nan

def run(name):
    c = pb.SYS[name]; sig = os.path.join(P, "out", f"{name}_signals.csv"); L = c["L"]
    pts, xs, ticks = pb.path_points(L, c["nodes"]); W = pd.read_csv(os.path.join(P, c["w"]))
    kof = {(m, n): (g.kx.iloc[0], g.ky.iloc[0]) for (m, n), g in W.groupby(["m", "n"])}
    psdf = os.path.join(OUT, f"{name}_psd.csv")
    if not os.path.isfile(psdf):
        parts = []
        for tj, tm in WIN.items():
            f = os.path.join(OUT, f"_{name}_psd_{tj}.csv")
            env = dict(os.environ, SIG=sig, OUT=f, TMAX=str(tm), RANKS="1 2 3", ETAS=" ".join(map(str, ETAS)))
            subprocess.run(["julia", f"--project={JENV}", "-t", "8", os.path.join(H, "psd_ranks_damp.jl")], env=env, check=True, stdout=subprocess.DEVNULL)
            parts.append(pd.read_csv(f))
        pd.concat(parts).to_csv(psdf, index=False)
    PS = pd.read_csv(psdf); PS["tmax"] = PS.tmax.round(2); PS["eta"] = PS.eta.round(3)
    S = pd.read_csv(sig); S["t"] = S.t.round(4); rows = []
    S0 = S[(S.t == 0) & (S.real == 0)]; smax = np.abs(S0.Re).max()
    for mn, x in zip(pts, xs):
        if mn == (0, 0): continue
        kx, ky = kof[mn]; g = S[np.isclose(S.kx, kx) & np.isclose(S.ky, ky)]
        piv = g.pivot(index="real", columns="t", values="Re") + 1j * g.pivot(index="real", columns="t", values="Im")
        Sk = piv.loc[0, 0.0].real; sd = np.real(piv.loc[1:, 0.0].values).std()
        if abs(Sk) <= max(3 * sd, 0.01 * smax): continue
        for tj, tm in WIN.items():
            cols = [t for t in piv.columns if t <= tm + 1e-9]; tt = np.array(cols) * 4
            ps = PS[np.isclose(PS.kx, kx) & np.isclose(PS.ky, ky) & np.isclose(PS.tmax, tm)]
            for eta in ETAS:
                damp = np.exp(-eta * tt); res = {m: [] for m in ("psd1", "psd2", "psd3", "smp", "mp", "fdm", "ft")}; gam = []
                for b in piv.index:
                    cb = piv.loc[b, cols].values * damp
                    q = ps[(ps.real == b) & np.isclose(ps.eta, eta)]
                    for r in (1, 2, 3):
                        qr = q[q["rank"] == r]; res[f"psd{r}"].append(low_w(qr.omega, qr.weight) if len(qr) else np.nan)
                    try: om, w = smp(cb); res["smp"].append(low_w(om, w))
                    except Exception: res["smp"].append(np.nan)
                    try:
                        om, ga, a = mp(cb); lw = low_w(om, a); res["mp"].append(lw)
                        if b == 0 and np.isfinite(lw): gam.append(ga[np.argmin(np.abs(om - lw))] - eta)
                    except Exception: res["mp"].append(np.nan)
                    try: om, w = fdm(cb); res["fdm"].append(low_w(om, w))
                    except Exception: res["fdm"].append(np.nan)
                    res["ft"].append(ft_low(ft(cb)))
                for m, v in res.items():
                    v = np.array(v, float); vb = v[1:][np.isfinite(v[1:])]
                    rows.append(dict(kx=kx, ky=ky, m=mn[0], n=mn[1], x=x, tJ=tj, eta=eta, method=m, omega=v[0],
                                     lo=np.percentile(vb, 16) if len(vb) > 10 else np.nan, hi=np.percentile(vb, 84) if len(vb) > 10 else np.nan,
                                     frac=len(vb) / (len(v) - 1), gamma=gam[0] if (m == "mp" and gam) else np.nan))
    D = pd.DataFrame(rows); D.to_csv(os.path.join(OUT, f"{name}_superres.csv"), index=False); return D, c, ticks, kof, pts

COL = {"psd1": "#9ecae1", "psd2": "#0072B2", "psd3": "#08306b", "smp": "#009E73", "mp": "#E69F00", "fdm": "#CC79A7", "ft": "#7f7f7f"}
LBL = {"psd1": "PSD-Prony rank 1", "psd2": "PSD-Prony rank 2 (protocol)", "psd3": "PSD-Prony rank 3", "smp": "symmetric matrix pencil",
       "mp": "matrix pencil (damped poles)", "fdm": "filter diagonalization (diagnostic)", "ft": "Fourier transform (no super-res.)"}
def plot(name, D, c, ticks, kof, pts):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8), sharey=True)
    off = dict(zip(COL, np.linspace(-0.06, 0.06, len(COL))))
    for a, tj in zip(ax, ("1.0", "1.2")):
        for m in COL:
            q = D[(D.method == m) & (D.tJ == tj) & (D.eta == 0)].sort_values("x")
            a.errorbar(q.x + off[m], q.omega, yerr=[(q.omega - q.lo).clip(lower=0), (q.hi - q.omega).clip(lower=0)], fmt="o-", ms=3.5,
                       lw=1.1 if m != "psd2" else 2.0, capsize=1.5, color=COL[m], label=LBL[m], alpha=0.9)
        if c.get("ref") == "lanczos":
            for i, mn in enumerate(pts):
                for v in pb.ref_lines(c, *kof[mn]):
                    a.plot(D[(D.m == mn[0]) & (D.n == mn[1])].x.iloc[0] if len(D[(D.m == mn[0]) & (D.n == mn[1])]) else np.nan, v, "kD", ms=6, mfc="none")
        a.set_xticks(ticks); a.set_xticklabels(c["labels"]); a.grid(alpha=0.25); a.set_title(f"lowest line, fit window t ≤ {TCODE[tj]}, no damping", loc="left")
    ax[0].set_ylabel("ω / J"); ax[0].legend(fontsize=7, ncol=2, loc="upper left", frameon=False); ax[0].set_ylim(0, 4.2 if name.startswith("j1j2") else 3)
    fig.suptitle(c["title"] + ": super-resolution methods on the same data (16–84 % task-bootstrap bands)" +
                 (" — open diamonds: exact Lanczos" if c.get("ref") == "lanczos" else ""), fontsize=9.5)
    fig.tight_layout(); fig.savefig(os.path.join(sdir(name), f"fig_{name}_methods.png"), dpi=150); plt.close(fig)
    # damping: lowest line vs η at up to 6 momenta with the largest S(k), t·J ≤ 1.0
    ks = D[["m", "n", "x"]].drop_duplicates().head(12); ks = ks.iloc[np.linspace(0, len(ks) - 1, min(6, len(ks))).astype(int)]
    fig, ax = plt.subplots(2, len(ks), figsize=(2.6 * len(ks), 6.2), squeeze=False)
    for j, (_, k) in enumerate(ks.iterrows()):
        a = ax[0, j]
        for m in COL:
            q = D[(D.method == m) & (D.tJ == "1.0") & (D.m == k.m) & (D.n == k.n)].sort_values("eta")
            a.errorbar(q.eta + off[m] * 2, q.omega, yerr=[(q.omega - q.lo).clip(lower=0), (q.hi - q.omega).clip(lower=0)], fmt="o-", ms=3,
                       lw=1.0 if m != "psd2" else 1.8, capsize=1.5, color=COL[m], label=LBL[m] if j == 0 else None)
        kx, ky = kof[(int(k.m), int(k.n))]; a.set_title(f"k = ({kx / PI:.2f}, {ky / PI:.2f})π", fontsize=8.5); a.set_xlabel("damping η / J"); a.grid(alpha=0.25)
        # Fourier spectra of the damped pooled signal
        S = pd.read_csv(os.path.join(P, "out", f"{name}_signals.csv")); S["t"] = S.t.round(4)
        g = S[np.isclose(S.kx, kx) & np.isclose(S.ky, ky) & (S.real == 0) & (S.t <= 0.25 + 1e-9)].sort_values("t")
        cc = (g.Re + 1j * g.Im).values; tt = g.t.values * 4; b = ax[1, j]
        for eta, ls in zip(ETAS, ("-", "--", "-.", ":", (0, (1, 3)))):
            sp = ft(cc * np.exp(-eta * tt)); b.plot(OMG, sp / sp.max(), color="#444", ls=ls, lw=1.0, label=f"FT, η = {eta:g} J" if j == 0 else None)
        q = D[(D.method == "psd2") & (D.tJ == "1.0") & (D.eta == 0) & (D.m == k.m) & (D.n == k.n)]
        if len(q): b.axvline(q.omega.iloc[0], color=COL["psd2"], lw=1.5, label="PSD-Prony rank 2, η = 0" if j == 0 else None)
        b.set_xlim(-1, 6); b.set_xlabel("ω / J"); b.grid(alpha=0.25)
    ax[0, 0].set_ylabel("lowest line ω / J (t ≤ 0.25)"); ax[1, 0].set_ylabel("Fourier spectrum (normalised)")
    h, l = ax[0, 0].get_legend_handles_labels(); h2, l2 = ax[1, 0].get_legend_handles_labels()
    fig.legend(h + h2, l + l2, loc="upper center", ncol=6, fontsize=7, frameon=False, bbox_to_anchor=(0.5, 0.95))
    fig.suptitle(c["title"] + ": effect of damping C(t)·e^{−4ηt} (top: each method; bottom: plain Fourier transform)", y=1.0, fontsize=9.5)
    fig.tight_layout(rect=(0, 0, 1, 0.84)); fig.savefig(os.path.join(sdir(name), f"fig_{name}_damping.png"), dpi=150); plt.close(fig)

if __name__ == "__main__":
    for name in sys.argv[1:] or list(pb.SYS):
        D, c, ticks, kof, pts = run(name); plot(name, D, c, ticks, kof, pts)
        s = D[(D.eta == 0) & (D.tJ == "1.0")].pivot_table(index=["m", "n"], columns="method", values="omega").round(2)
        print(f"== {name}  (t·J ≤ 1.0, no damping)"); print(s.to_string())
