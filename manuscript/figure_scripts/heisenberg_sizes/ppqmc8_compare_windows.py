"""Square 8x8, PP-NQS vs PP-QMC: paper version (t <= 0.30, QMC 200k samples, ppqmc8/) against the extended window
(t <= 0.40, QMC tasks reaching 0.40 so far, ppqmc8_t040/).  python3 ppqmc8_compare_windows.py -> ppqmc8_t040/fig_compare_windows.png"""
import os, sys, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "protocol_bands"))
import paper_style as ps, protocol_bands as pb
key = lambda a, b: tuple(sorted((round(min(a % (2 * np.pi), 2 * np.pi - a % (2 * np.pi)), 3), round(min(b % (2 * np.pi), 2 * np.pi - b % (2 * np.pi)), 3))))
P = pd.read_csv(os.path.join(H, "ppqmc8", "bands_compare.csv")); P = P[np.isclose(P.tJ, 1.2)]
N = pd.read_csv(os.path.join(H, "ppqmc8_t040", "bands_compare.csv")); N = N[np.isclose(N["T"], 0.40)]
sets = {"paper: t ≤ 0.30, PP-QMC 200k samples": P, "extended: t ≤ 0.40, PP-QMC 35k samples so far": N}
ps.apply(); fig, ax = plt.subplots(1, 3, figsize=(ps.WIDTH_2COL, 2.5), gridspec_kw=dict(width_ratios=[1.25, 1.25, 1], wspace=0.35))
gp, gx, gt = pb.path_points(8, pb.GXM)
for a, (lab, D) in zip(ax[:2], sets.items()):
    D = D.assign(key=[key(x, y) for x, y in zip(D.kx, D.ky)])
    for m, col, mk, off, nm in (("qmc", ps.REF, "D", 0.02, "PP-QMC"), ("nqs", ps.OURS, "o", -0.02, "PP-NQS")):
        lk = {r.key: r for _, r in D[D.method == m].iterrows()}; om, sd = [], []
        for mm, nn in gp:
            k = key(2 * np.pi * mm / 8, 2 * np.pi * nn / 8)
            if (mm % 8, nn % 8) == (0, 0): om.append(np.nan); sd.append(np.nan); continue
            r = lk.get(k); om.append(r.omega if r is not None else np.nan); sd.append(r.sd if r is not None else np.nan)
        x = np.array(gx) + off; a.plot(x, om, "-", color=col, lw=1.0)
        a.errorbar(x, om, yerr=np.nan_to_num(sd), fmt=mk, ms=3.5, color=col, mec="white", mew=0.3, elinewidth=0.8, capsize=1.5, label=nm)
    a.set_xticks(gt); a.set_xticklabels(pb.GXML); a.set_xlim(gt[0], gt[-1]); a.set_ylim(0, 3.0); a.set_title(lab.replace(", ", "\n"), fontsize=6.8, loc="right")
ax[0].set_ylabel(r"lowest line $\omega/J$"); ax[0].legend(fontsize=6.5, loc="lower center"); ps.panel(ax[0], "a"); ps.panel(ax[1], "b")
c = ax[2]
for (lab, D), col, mk in zip(sets.items(), (ps.INK2, ps.ALT), ("s", "^")):
    D = D.assign(key=[key(x, y) for x, y in zip(D.kx, D.ky)])
    a_ = D[D.method == "nqs"].drop_duplicates("key").set_index("key"); q = D[D.method == "qmc"].drop_duplicates("key").set_index("key")
    c.semilogx(a_.S, (q.omega - a_.omega).abs(), mk, ms=4, color=col, mec="white", mew=0.3, label=lab.split(",")[0].replace("paper: ", "paper ").replace("extended: ", "extended "))
c.axhline(0.1, color=ps.INK2, ls=":", lw=0.8); c.set_xlabel(r"$S(\mathbf{k})$"); c.set_ylabel(r"$|\omega_{\rm QMC}-\omega_{\rm NQS}|\,/\,J$")
c.set_ylim(-0.02, 1.15); c.legend(fontsize=6.3, loc="upper right"); ps.panel(c, "c")
fig.savefig(os.path.join(H, "ppqmc8_t040", "fig_compare_windows.png"), dpi=220, bbox_inches="tight")
