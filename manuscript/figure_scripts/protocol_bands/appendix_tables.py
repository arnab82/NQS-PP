#!/usr/bin/env python3
"""appendix_tables.py -- line values along Γ-X-M-Γ (and the J1-J2 path) for the system-by-system appendix: rank-2 PSD-Prony on both
windows (task bootstrap), symmetric matrix pencil (t <= 0.30), S(k), and the reference where one exists on the same momenta.
No refitting: production pole files and line tables only.   python3 appendix_tables.py   -> out/appendix_tables/<sys>.csv + .tex"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import protocol_bands as pb
PI = np.pi; O = os.path.join(pb.OUT, "appendix_tables"); os.makedirs(O, exist_ok=True)
STUDY = os.path.expanduser("~/arnab/workspace/NQS-PP-study")

def frac(v):
    q = v / PI
    for d in (1, 2, 3, 4, 5):
        n = round(q * d)
        if abs(q * d - n) < 1e-4:
            if n == 0: return "0"
            num = "" if n == 1 else str(n)
            return rf"\pi" if (n == 1 and d == 1) else (rf"{num}\pi" if d == 1 else rf"{num}\pi/{d}")
    return f"{v:.2f}"
def klab(kx, ky):
    return "$(" + frac(kx) + "," + frac(ky) + ")$"

def _key(kx, ky):
    f = lambda k: round(min(k % (2 * PI), 2 * PI - k % (2 * PI)), 4)
    return tuple(sorted((f(kx), f(ky))))
def at(P, kx, ky):
    g = P[np.isclose(P.kx % (2 * PI), kx % (2 * PI), atol=1e-4) & np.isclose(P.ky % (2 * PI), ky % (2 * PI), atol=1e-4)]
    if g.empty:   # C4v image of k (same line on a C4v-symmetric state)
        k0 = _key(kx, ky); g = P[[_key(a, b) == k0 for a, b in zip(P.kx, P.ky)]]
        if len(g): g = g[np.isclose(g.kx, g.kx.iloc[0]) & np.isclose(g.ky, g.ky.iloc[0])]
    return g

def line(P, kx, ky, soft_rule=False):
    """lowest line and bootstrap sd from pooled rank-2 poles (real 0 = data, > 0 = replicas); soft: >= 20 % weight at -0.5 < ω <= 0.05"""
    g = at(P, kx, ky); g = g[g.weight > 0]
    if g.empty: return np.nan, np.nan, False
    def one(h):
        f = h.weight / h.weight.sum()
        if soft_rule and ((f >= pb.WMIN) & (h.omega <= 0.05) & (h.omega > -0.5)).any(): return 0.0
        return pb.lowest(h)
    v0 = one(g[g.real == 0]); reps = [one(h) for _, h in g[g.real > 0].groupby("real")]
    f = g[g.real == 0].weight / g[g.real == 0].weight.sum()
    soft = soft_rule and bool(((f >= pb.WMIN) & (g[g.real == 0].omega <= 0.05) & (g[g.real == 0].omega > -0.5)).any())
    return v0, (np.nanstd(reps) if reps else np.nan), soft

def pencil(name, kx, ky, tJ="1.2"):
    f = os.path.join(H, "superres", "out", f"{name}_superres.csv")
    if not os.path.isfile(f): return np.nan
    d = pd.read_csv(f); d = d[(d.method == "smp") & np.isclose(d.eta, 0) & np.isclose(d.tJ, float(tJ))]
    g = at(d, kx, ky); return g.omega.iloc[0] if len(g) else np.nan

def fmt(v, s=np.nan, soft=False):
    if soft: return r"$0^{\ast}$"
    if not np.isfinite(v): return "--"
    if not np.isfinite(s): return f"{v:.2f}"
    if s < 0.005: return f"{v:.3f}({max(1, int(round(s * 1000)))})"
    e = int(round(s * 100)); return f"{v:.2f}({e})" if e < 100 else f"{v:.1f}({int(round(s * 10))})"

def path_rows(name, L, nodes):
    pts, xs, _ = pb.path_points(L, nodes); out = []
    for m, n in pts:
        if (m % L, n % L) == (0, 0): continue
        out.append((2 * PI * m / L, 2 * PI * n / L))
    return out

def write(tag, df, cols, head):
    df.to_csv(os.path.join(O, f"{tag}.csv"), index=False)
    body = "\n".join(" & ".join(str(r[c]) for c in cols) + r" \\" for _, r in df.iterrows())
    tex = "\\begin{tabular}{@{}" + "l" + "c" * (len(cols) - 1) + "@{}}\n\\toprule\n" + head + r" \\" + "\n\\midrule\n" + body + "\n\\bottomrule\n\\end{tabular}\n"
    open(os.path.join(O, f"{tag}.tex"), "w").write(tex); print(f"--- {tag}\n" + df[cols].to_string(index=False))

def sys_lines(name, soft=False):
    """production lines on both windows from the pole files (same bootstrap as the figures)"""
    P = {w: pd.read_csv(os.path.join(pb.OUT, "poles", f"{name}_tJ{w}_boot_r2.csv")) for w in ("1.0", "1.2")}
    S = pd.read_csv(os.path.join(pb.OUT, f"{name.replace('_exact', '')}_lines.csv"))
    c = pb.SYS[name.replace("_exact", "")]; rows = []
    for kx, ky in path_rows(name, c["L"], c["nodes"]):
        s = S[np.isclose(S.kx % (2 * PI), kx % (2 * PI), atol=1e-4) & np.isclose(S.ky % (2 * PI), ky % (2 * PI), atol=1e-4)]
        r = dict(k=klab(kx, ky), kx=kx, ky=ky, S=f"{s.S.iloc[0]:.2f}" if len(s) else "--")
        for w, lab in (("1.0", "w25"), ("1.2", "w30")):
            v, e, sf = line(P[w], kx, ky, soft); r[lab] = fmt(v, e, sf); r[lab + "_v"], r[lab + "_e"] = v, e
        r["smp"] = fmt(pencil(name.replace("_exact", ""), kx, ky)); rows.append(r)
    return pd.DataFrame(rows)

if __name__ == "__main__":
    # square 8x8: PP-NQS on both windows, PP-QMC (t <= 0.30)
    B = pd.read_csv(os.path.join(H, "..", "heisenberg_sizes", "ppqmc8", "bands_compare.csv")); rows = []
    for _, q in B[(B.method == "nqs") & np.isclose(B.tJ, 1.2)].iterrows():
        g = lambda meth, tj: B[(B.method == meth) & np.isclose(B.tJ, tj) & np.isclose(B.kx, q.kx) & np.isclose(B.ky, q.ky)]
        a, b, c_ = g("nqs", 1.0), g("nqs", 1.2), g("qmc", 1.2)
        rows.append(dict(k=klab(q.kx, q.ky), S=f"{q.S:.2f}", w25=fmt(a.omega.iloc[0], a.sd.iloc[0]), w30=fmt(b.omega.iloc[0], b.sd.iloc[0]),
                         qmc=fmt(c_.omega.iloc[0], c_.sd.iloc[0]) if len(c_) else "--", qS=f"{c_.S.iloc[0]:.2f}" if len(c_) else "--"))
    write("square_8", pd.DataFrame(rows), ["k", "S", "w25", "w30", "qmc", "qS"],
          r"$\mathbf k$ & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ & PP-QMC, $t\le0.30$ & $S(\mathbf k)$, PP-QMC")

    # bilayer 8x8x2: both channels, t <= 0.30 and 0.35, QMC (Lohöfer 2015) interpolated to our momenta
    D = os.path.join(H, "..", "bilayer_analysis", "c8l4_8x8"); Q = pd.read_csv(os.path.join(STUDY, "paper/2_square_bilayer/digitized/lohofer_2015_fig3_g1.csv"))
    def pos(kx, ky):
        a_, b_ = sorted([abs(kx), abs(ky)], reverse=True)
        if np.isclose(b_, 0): return 10 * a_ / PI
        if np.isclose(a_, PI): return 10 + 10 * b_ / PI
        if np.isclose(a_, b_): return 20 + 10 * (1 - a_ / PI)
    rows = []
    for kx, ky in [(2 * PI * m / 8, 2 * PI * n / 8) for m, n in pb.path_points(8, pb.GXM)[0]]:
        if pos(kx, ky) is None: continue
        r = dict(k=klab(kx, ky))
        for ch, kz, tagc in (("Cplus", 0.0, "p"), ("Cminus", PI, "m")):
            if ch == "Cplus" and np.isclose(kx, 0) and np.isclose(ky, 0): r.update({f"{tagc}30": "GS", f"{tagc}35": "GS", f"{tagc}q": "0"}); continue
            for w, d_ in (("30", "poles_t030"), ("35", "poles_t035")):
                P = pd.read_csv(os.path.join(D, d_, f"bilayer_8_{ch}_boot_r2.csv")); v, e, _ = line(P, kx, ky); r[f"{tagc}{w}"] = fmt(v, e)
            q = Q[(Q.quantity == "omega") & np.isclose(Q.kz, kz)].sort_values("i"); r[f"{tagc}q"] = f"{np.interp(pos(kx, ky), q.i, q.value):.2f}"
        rows.append(r)
    df = pd.DataFrame(rows).drop_duplicates("k"); df = df.replace({"GS": "Goldstone"})
    write("bilayer_8", df, ["k", "p30", "p35", "pq", "m30", "m35", "mq"],
          r"$\mathbf k$ & $k_z=0$: $t\le0.30$ & $t\le0.35$ & QMC & $k_z=\pi$: $t\le0.30$ & $t\le0.35$ & QMC")

    # Shastry-Sutherland 8x8: 0.63 exact state; 0.72, 0.80 PP-NQS (soft-mode rule)
    E = sys_lines("ss_8_0.63_exact"); A = sys_lines("ss_8_0.72", soft=True); C = sys_lines("ss_8_0.80", soft=True)
    df = pd.DataFrame(dict(k=A.k, e30=E.w30.values, aS=A.S, a25=A.w25, a30=A.w30, ap=A.smp, cS=C.S, c25=C.w25, c30=C.w30, cp=C.smp))
    write("ss_8", df, ["k", "e30", "aS", "a25", "a30", "ap", "cS", "c25", "c30", "cp"],
          r"$\mathbf k$ & 0.63, exact & 0.72: $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ & pencil & 0.80: $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ & pencil")

    # J1-J2: 0.2 on 8x8, 0.5 on 6x6 (with exact Lanczos peaks of the same cluster)
    J = sys_lines("j1j2_02_8"); write("j1j2_02_8", J, ["k", "S", "w25", "w30", "smp"], r"$\mathbf k$ & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ & pencil, $t\le0.30$")
    J = sys_lines("j1j2_05_6"); c = pb.SYS["j1j2_05_6"]
    J["lz"] = [", ".join(f"{v:.2f}" for v in pb.ref_lines(c, kx, ky)) or "--" for kx, ky in zip(J.kx, J.ky)]
    write("j1j2_05_6", J, ["k", "S", "w25", "w30", "smp", "lz"], r"$\mathbf k$ & $S(\mathbf k)$ & $t\le0.25$ & $t\le0.30$ & pencil, $t\le0.30$ & exact Lanczos")
