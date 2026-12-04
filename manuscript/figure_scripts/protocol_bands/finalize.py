#!/usr/bin/env python3
"""finalize.py -- one command from copied cluster snapshots to final pools, figures and numbers (submission 26 Nov 2026).

    python3 finalize.py --tag thu --snap <newest snapshot dir> [--snap <older snapshot dir> ...] [--skip j10,bil,j203,j202,acc,figs]

--snap   copied result folders, NEWEST FIRST (e.g. ~/arnab/workspace/NQS-PP-study/paper/NOV26-results and the coworker's
         NOV-26-TUSHAR). Each is searched recursively for `results` folders of
             j10  : 10x10 J1-J2, J2 = 0.5   (path contains 10x10_J20.5 and pp1118)
             bil  : bilayer 2x10x10         (path contains bilayer_10x10 and it1210)
             j203 : 8x8 J1-J2, J2 = 0.3     (path contains 8x8_J20.3)
         The newest copy of a task (same channel and task number) wins; older default sources stay in the pool.
Steps (each logged, a failing step does not stop the others):
  1. j10 : j1j2/j1j2_10_preview_cluster.py with SOURCES = new results folders, TFULL = 0.30 / 0.35 / 0.40
           -> out/pool_<tag>_T030 / T035 / T040 (signals, bootstrap poles, lines, run.log)
  2. bil : merged symlink pool -> bilayer_analysis/bilayer_10_iso030.py (BIL10_RES) -> out/poles/bil10iso_*
  3. j203: merged symlink pool -> protocol_bands.py run j1j2_03_8 (J203_RES) -> out/j1j2_03_8_lines.csv
  4. acc : 4x4 J2 = 0.5 with all complete tasks (benchmarks/mps_pp/accuracy_4x4.py -> acc_j1j2_pp_n16 when 16 tasks are complete)
           and the 16-site bilayer (accuracy_tbilayer16.py, when cmp16_tbilayer/done exists)
  5. figs: paper_figures_main.py (signfree, bands_j1j2, accuracy, accuracy_row, fss3, ss_appendix), superres/first_moment_M.py,
           fig_lattices.py, with J10POOL = pool_<tag>; PDFs copied to manuscript/overleaf_upload/figures/{main,appendix}
  6. report: manuscript/overleaf_upload/final_numbers_<tag>.md -- every number used in the text, captions and tab:compare
"""
import os, sys, re, glob, shutil, argparse, subprocess, datetime, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import protocol_bands as pb
STUDY = os.path.abspath(os.path.join(H, "..", "..", ".."))
MPS = os.path.join(STUDY, "benchmarks", "mps_pp"); FIGS = os.path.join(STUDY, "manuscript", "figures")
UP = os.path.join(STUDY, "manuscript", "overleaf_upload"); PI = np.pi
PAT = {"j10": ("pp1118", "cut2e-6_w10"), "bil": ("bilayer_10x10", "it1210"), "j203": ("8x8_J20.3",), "j202": ("8x8_J20.2",)}   # j10: state + truncation tags (coworker folders lack 10x10_J20.5)
DEFAULT = {"bil": [os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/NOV22-results/bilayer-projected/bilayer_10x10_Jp1/c8l4_it1210/dyn_cut1e-6_w8/results")],
           "j203": [os.path.expanduser("~/arnab/workspace/NQS-PP-study/paper/NOV23-results/pooled/j1j2_8x8_J20.3/results")],
           "j202": [os.path.expanduser("~/arnab/workspace/PP-Dynamics/PP-NQS-cluster-results/J1-J2/projected_c8l4/8x8_J20.2/c8l4/dyn_cut1e-6_w8/results")]}
LOG = []

def say(s=""):
    print(s); LOG.append(s)

def run(cmd, cwd, env=None, log=None):
    say(f"$ {' '.join(cmd)}  (cwd {os.path.relpath(cwd, STUDY)})")
    r = subprocess.run(cmd, cwd=cwd, env=dict(os.environ, **(env or {})), capture_output=True, text=True)
    if log: open(log, "w").write(r.stdout + r.stderr)
    if r.returncode != 0:
        say(f"   FAILED ({r.returncode}): {(r.stderr or r.stdout).strip().splitlines()[-1] if (r.stderr or r.stdout).strip() else ''}")
    return r

def find_results(snaps, key):
    out = []
    for s in snaps:
        for root, dirs, files in os.walk(os.path.expanduser(s)):
            if os.path.basename(root) == "results" and all(p in root for p in PAT[key]) and any(f.startswith("nqs_corr_") for f in files):
                out.append(root)
    return out

def merge(dirs, dest):
    """symlink pool: first (newest) occurrence of each (channel, task) wins; one geometry file per channel"""
    if os.path.isdir(dest): shutil.rmtree(dest)
    os.makedirs(dest); seen = set(); n = 0
    for d in dirs:
        for f in sorted(glob.glob(os.path.join(d, "*.csv"))):
            b = os.path.basename(f)
            m = re.match(r"nqs_corr_(xtx|ztz)_.*_t1_s(\d+)\.csv$", b)
            if m:
                k = (m.group(1), int(m.group(2)))
                if k in seen: continue
                seen.add(k); os.symlink(os.path.realpath(f), os.path.join(dest, b)); n += 1
            elif b.startswith("geometry_") and not os.path.exists(os.path.join(dest, b)):
                os.symlink(os.path.realpath(f), os.path.join(dest, b))
    return n

def pool_counts(d, tmax):
    """tasks per channel that reach tmax at every site, and their total samples"""
    res = {}
    for ch in ("xtx", "ztz"):
        nt = ns = 0
        for f in glob.glob(os.path.join(d, f"nqs_corr_{ch}_*_t1_s*.csv")):
            q = pd.read_csv(f, usecols=["time", "site", "n_samples"]); q = q[np.isclose(q.time, tmax)]
            if len(q) and q.site.nunique() == q.site.max():
                nt += 1; ns += int(q.n_samples.iloc[0])
        res[ch] = (nt, ns)
    return res

# ---------------------------------------------------------------- steps
def step_j10(snaps, tag):
    new = find_results(snaps, "j10"); say(f"j10: {len(new)} new results folders: " + ", ".join(os.path.relpath(d, os.path.expanduser('~')) for d in new))
    for T in ("0.30", "0.35", "0.40"):
        log = os.path.join(pb.OUT, f"_j10_{T}.log")
        r = run([sys.executable, "j1j2_10_preview_cluster.py"], os.path.join(H, "j1j2"), dict(SOURCES=":".join(new), TFULL=T), log)
        if r.returncode: continue
        dest = os.path.join(pb.OUT, f"pool_{tag}_T{T.replace('.', '')}"); os.makedirs(dest, exist_ok=True)
        for f in glob.glob(os.path.join(pb.OUT, "j1j2_05_10c_*")) + glob.glob(os.path.join(pb.OUT, "poles", "j1j2_05_10c_*")):
            shutil.copy(f, dest)
        shutil.copy(log, os.path.join(dest, "run.log"))
        head = open(log).read().splitlines()[:1]; say(f"   T{T}: {head[0] if head else '?'}")

def step_bil(snaps, tag):
    dirs = find_results(snaps, "bil") + DEFAULT["bil"]; dest = os.path.join(STUDY, "paper", f"FINAL-{tag}", "pooled", "bilayer_10x10", "results")
    n = merge(dirs, dest); say(f"bil: {n} task files from {len(dirs)} folders -> {os.path.relpath(dest, STUDY)}; reaching t = 0.30: {pool_counts(dest, 0.30)}")
    run([sys.executable, "bilayer_10_iso030.py"], os.path.join(H, "..", "bilayer_analysis"), dict(BIL10_RES=dest), os.path.join(pb.OUT, "_bil.log"))

def step_j203(snaps, tag):
    dirs = find_results(snaps, "j203") + DEFAULT["j203"]; dest = os.path.join(STUDY, "paper", f"FINAL-{tag}", "pooled", "j1j2_8x8_J20.3", "results")
    n = merge(dirs, dest); say(f"j203: {n} task files from {len(dirs)} folders -> {os.path.relpath(dest, STUDY)}; reaching t = 0.30: {pool_counts(dest, 0.30)}")
    run([sys.executable, "protocol_bands.py", "run", "j1j2_03_8"], H, dict(J203_RES=dest), os.path.join(pb.OUT, "_j203.log"))

def step_j202(snaps, tag):
    dirs = find_results(snaps, "j202") + DEFAULT["j202"]; dest = os.path.join(STUDY, "paper", f"FINAL-{tag}", "pooled", "j1j2_8x8_J20.2", "results")
    n = merge(dirs, dest); say(f"j202: {n} task files from {len(dirs)} folders -> {os.path.relpath(dest, STUDY)}; reaching t = 0.30: {pool_counts(dest, 0.30)}")
    run([sys.executable, "protocol_bands.py", "run", "j1j2_02_8"], H, dict(J202_RES=dest), os.path.join(pb.OUT, "_j202.log"))

def step_acc():
    C = os.path.join(MPS, "cmp4_j1j2_pp"); done = [k for k in range(1, 17)
        if all(os.path.isfile(f) and np.isclose(pd.read_csv(f, usecols=["time"]).time.max(), 0.30)
               for f in (os.path.join(C, f"nqs_corr_{ch}_j1j2_t1_s{k}.csv") for ch in ("xtx", "ztz")))]
    say(f"acc: 4x4 J2 = 0.5 complete tasks: {len(done)} ({done})")
    if len(done) == 16:
        sel = os.path.join(MPS, "sel_j1j2_pp_n16"); os.makedirs(sel, exist_ok=True)
        for k in done:
            for ch in ("xtx", "ztz"):
                l = os.path.join(sel, f"nqs_corr_{ch}_j1j2_t1_s{k}.csv")
                if not os.path.exists(l): os.symlink(os.path.join(C, f"nqs_corr_{ch}_j1j2_t1_s{k}.csv"), l)
        run([sys.executable, "accuracy_4x4.py"], MPS, dict(SYS="j1j2", MPS="none", NQSDIR=sel, ACCOUT=os.path.join(MPS, "acc_j1j2_pp_n16")))
    if os.path.isfile(os.path.join(MPS, "cmp16_tbilayer", "done")):
        run([sys.executable, "accuracy_tbilayer16.py"], MPS)
    else:
        say("acc: 16-site bilayer not finished (cmp16_tbilayer/done missing) -- figure without it")

def step_figs(tag):
    env = dict(J10POOL=f"pool_{tag}")
    run([sys.executable, "paper_figures_main.py", "signfree", "bands_j1j2", "accuracy", "accuracy_row", "fss3", "ss_appendix"], H, env, os.path.join(pb.OUT, "_figs.log"))
    run([sys.executable, os.path.join("superres", "first_moment_M.py")], H, env, os.path.join(pb.OUT, "_fm.log"))
    run([sys.executable, "-c", "import fig_lattices as f; f.main_fig(); f.ss_fig()"], H, env)
    stage = {"main": ["fig_lattices", "fig_bands_signfree", "fig_bands_j1j2", "fig_accuracy", "fig_accuracy_row", "fig_fss_noss"],
             "appendix": ["fig_ss_lattice", "fig_ss_bands", "fig_first_moment_M"]}
    for sub, names in stage.items():
        os.makedirs(os.path.join(UP, "figures", sub), exist_ok=True)
        for n in names:
            src = os.path.join(FIGS, sub, n + ".pdf")
            if os.path.isfile(src):
                shutil.copy(src, os.path.join(UP, "figures", sub)); say(f"   staged figures/{sub}/{n}.pdf ({datetime.datetime.fromtimestamp(os.path.getmtime(src)):%a %H:%M})")
            else:
                say(f"   MISSING {sub}/{n}.pdf")

# ---------------------------------------------------------------- numbers
def lowest_at(P, kx, ky):
    g = P[np.isclose(P.kx % (2 * PI), kx % (2 * PI), atol=1e-4) & np.isclose(P.ky % (2 * PI), ky % (2 * PI), atol=1e-4)]
    if g.empty:   # C4v: the pole files store one representative of (kx, ky) / (ky, kx), e.g. Gamma-X as (0, k) (fix 2026-11-25)
        g = P[np.isclose(P.kx % (2 * PI), ky % (2 * PI), atol=1e-4) & np.isclose(P.ky % (2 * PI), kx % (2 * PI), atol=1e-4)]
    if g.empty: return np.nan, np.nan
    reps = [pb.lowest(h) for _, h in g[g.real > 0].groupby("real")]
    return pb.lowest(g[g.real == 0]), (np.nanstd(reps) if reps else np.nan)

def fmt(v, e=np.nan):
    """value(error) with the error in units of the last digit: 2 decimals for errors >= 0.01, else 3"""
    if not np.isfinite(v): return "--"
    if not np.isfinite(e): return f"{v:.3f}"
    d = 2 if e >= 0.0095 else (3 if e >= 0.00095 else 4)
    return f"{v:.{d}f}({int(round(e * 10 ** d))})"

def report(tag, snaps):
    R = [f"# Final numbers ({tag}, generated {datetime.datetime.now():%a %d %b %Y %H:%M})", "", "Snapshots (newest first): " + ", ".join(snaps), ""]
    # 10x10 J1-J2 J2 = 0.5
    R += ["## J1–J2 J2/J1 = 0.5, 10×10 (tab:compare, fig:bands-frustrated d, text)", ""]
    for T in ("030", "035", "040"):
        lg = os.path.join(pb.OUT, f"pool_{tag}_T{T}", "run.log")
        if os.path.isfile(lg):
            L_ = open(lg).read().splitlines(); R += [f"- pool T ≤ 0.{T[1:]}: {L_[0] if L_ else '?'}"]
            m = [l for l in L_ if l.strip().startswith(f"t = 0.{T[1:]}")]
            if m: R += [f"  samples at t = 0.{T[1:]}: {m[0].strip()}"]
    p40 = os.path.join(pb.OUT, f"pool_{tag}_T040", "j1j2_05_10c_iso_t0.40_boot_r2.csv"); p35 = os.path.join(pb.OUT, f"pool_{tag}_T035", "j1j2_05_10c_iso_t0.35_boot_r2.csv")
    p30 = os.path.join(pb.OUT, f"pool_{tag}_T030", "j1j2_05_10c_iso_t0.30_boot_r2.csv")
    if os.path.isfile(p40):
        P = {w: pd.read_csv(f) for w, f in (("0.30", p30), ("0.35", p35), ("0.40", p40)) if os.path.isfile(f)}
        R += ["", "| momentum | t ≤ 0.30 | t ≤ 0.35 | t ≤ 0.40 |", "|---|---|---|---|"]
        for lab, (kx, ky) in (("(π,π/5)", (PI, PI / 5)), ("(π,2π/5)", (PI, 2 * PI / 5)), ("(π,3π/5)", (PI, 3 * PI / 5)), ("(π,4π/5)", (PI, 4 * PI / 5)),
                              ("(4π/5,4π/5)", (4 * PI / 5, 4 * PI / 5)), ("(3π/5,3π/5)", (3 * PI / 5, 3 * PI / 5)), ("X=(π,0)", (PI, 0)), ("(4π/5,0)", (4 * PI / 5, 0))):
            R += [f"| {lab} | " + " | ".join(fmt(*lowest_at(P[w], kx, ky)) if w in P else "--" for w in ("0.30", "0.35", "0.40")) + " |"]
        g = P["0.40"][np.isclose(P["0.40"].kx % (2 * PI), PI) & np.isclose(P["0.40"].ky % (2 * PI), PI)]
        g0 = g[(g.real == 0) & (g.weight > 0)]
        if len(g0):
            f_ = g0.weight / g0.weight.sum(); lo = g0[g0.omega > -0.5].sort_values("omega").iloc[0]
            reps = [h[(h.weight > 0) & (h.omega > -0.5)].sort_values("omega").omega.iloc[0] for _, h in g[g.real > 0].groupby("real") if len(h[(h.weight > 0) & (h.omega > -0.5)])]
            R += [f"- M (t ≤ 0.40): lowest pole {fmt(lo.omega, np.nanstd(reps))} J with {100 * lo.weight / g0.weight.sum():.0f} % of the weight"]
    fm = os.path.join(pb.OUT, "_fm.log")
    if os.path.isfile(fm): R += ["- first moment at M (first_moment_M.py output):", "```", *[l for l in open(fm).read().splitlines() if l.strip()][-12:], "```"]
    # bilayer
    R += ["", "## Heisenberg bilayer 2×10×10 vs QMC + SAC 2×20×20 (tab:compare, fig:bands-signfree c,d, text)", ""]
    bl = os.path.join(pb.OUT, "_bil.log")
    if os.path.isfile(bl): R += ["- " + " / ".join(l.strip() for l in open(bl).read().splitlines() if "tasks reach" in l)]
    Q = pd.read_csv(os.path.join(STUDY, "paper", "2_square_bilayer", "digitized", "lohofer_2015_fig3_g1.csv")); Q = Q[Q.quantity == "omega"]
    rows = []
    for ch, kz in (("Cplus", 0.0), ("Cminus", PI)):
        f = os.path.join(pb.OUT, "poles", f"bil10iso_{ch}_t0.30_boot_r2.csv")
        if not os.path.isfile(f): continue
        P = pd.read_csv(f)
        for _, q in Q[np.isclose(Q.kz, kz)].drop_duplicates(["kx", "ky"]).iterrows():
            w, e = lowest_at(P, q.kx, q.ky)
            if np.isfinite(w) and w > 0.05: rows.append((ch, q.kx / PI, q.ky / PI, kz / PI, w, e, q.value))
    if rows:
        B = pd.DataFrame(rows, columns=["ch", "kx", "ky", "kz", "w", "e", "q"]); B["d"] = B.w - B.q
        for lab, (kx, ky, kz) in (("(π,π,0)", (1, 1, 0)), ("(π,0,π)", (1, 0, 1)), ("(π,0,0)", (1, 0, 0))):
            r = B[np.isclose(B.kx, kx) & np.isclose(B.ky, ky) & np.isclose(B.kz, kz)]
            if len(r): R += [f"- {lab}: PP-NQS {fmt(r.w.iloc[0], r.e.iloc[0])} J, QMC {r.q.iloc[0]:.2f} J"]
        out = B[B.d.abs() >= 0.24]
        R += [f"- median ω − ω_QMC = {B.d.median():.2f} J over {len(B)} momenta; {len(B) - len(out)} within 0.24 J; outside: " +
              ", ".join(f"({r.kx:.1f}π,{r.ky:.1f}π,{r.kz:.0f}π) {r.d:+.2f}({r.e:.2f})" for r in out.itertuples())]
    # J2 = 0.3 8x8
    R += ["", "## J1–J2 J2/J1 = 0.3, 8×8 (tab:compare, fig:bands-frustrated b, text)", ""]
    jl = os.path.join(pb.OUT, "j1j2_03_8_lines.csv")
    jp = os.path.join(STUDY, "paper", f"FINAL-{tag}", "pooled", "j1j2_8x8_J20.3", "results")
    if os.path.isdir(jp): R += [f"- tasks reaching t = 0.30 (tasks, samples): {pool_counts(jp, 0.30)}"]
    if os.path.isfile(jl):
        D = pd.read_csv(jl)
        for lab, (kx, ky) in (("X", (PI, 0)), ("Σ=(π/2,π/2)", (PI / 2, PI / 2)), ("(3π/4,π/4)", (3 * PI / 4, PI / 4)), ("M", (PI, PI))):
            r = D[np.isclose(D.kx % (2 * PI), kx) & np.isclose(D.ky % (2 * PI), ky)]
            if len(r): R += [f"- {lab}: {fmt(r['w1.2'].iloc[0], r['sd1.2'].iloc[0])} J, S(k) = {r.S.iloc[0]:.3f}"]
        r = D[np.isclose(D.kx % (2 * PI), PI) & np.isclose(D.ky % (2 * PI), PI)]
        if len(r): R += [f"- S(M)/N = {r.S.iloc[0] / 4 / 64:.4f} (spin normalization, as fig:fss b,d; Pauli /4)"]
    # J2 = 0.2 8x8
    R += ["", "## J1–J2 J2/J1 = 0.2, 8×8 (tab:compare, fig:bands-frustrated a, text)", ""]
    jl = os.path.join(pb.OUT, "j1j2_02_8_lines.csv"); jp = os.path.join(STUDY, "paper", f"FINAL-{tag}", "pooled", "j1j2_8x8_J20.2", "results")
    if os.path.isdir(jp): R += [f"- tasks reaching t = 0.30 (tasks, samples): {pool_counts(jp, 0.30)}"]
    if os.path.isfile(jl):
        D = pd.read_csv(jl)
        for lab, (kx, ky) in (("X", (PI, 0)), ("Σ=(π/2,π/2)", (PI / 2, PI / 2)), ("(π,π/2)", (PI, PI / 2)), ("M", (PI, PI))):
            r = D[np.isclose(D.kx % (2 * PI), kx) & np.isclose(D.ky % (2 * PI), ky)]
            if len(r): R += [f"- {lab}: {fmt(r['w1.2'].iloc[0], r['sd1.2'].iloc[0])} J, S(k) = {r.S.iloc[0]:.3f}"]
        r = D[np.isclose(D.kx % (2 * PI), PI) & np.isclose(D.ky % (2 * PI), PI)]
        if len(r): R += [f"- S(M)/N = {r.S.iloc[0] / 4 / 64:.4f} (spin normalization, as fig:fss b,d; Pauli /4)"]
    # accuracy
    R += ["", "## fig:accuracy (16-site lattices)", ""]
    A = os.path.join(pb.OUT, "accuracy_pairs.csv")
    if os.path.isfile(A):
        D = pd.read_csv(A); D = D[D.set != "j1j2_05_6"]; D["d"] = (D.w - D.ref).abs(); s = D[D.S >= 0.5]; w = D[D.S < 0.5]
        R += [f"- systems: {D.groupby('set').size().to_dict()}",
              f"- S(k) ≥ 0.5: {len(s)} momenta, median {s.d.median():.3f} J, {int((s.d < 0.1).sum())} within 0.1 J, largest {s.d.max():.3f} J ({s.loc[s.d.idxmax(), 'set']})",
              f"- S(k) < 0.5: {len(w)} momenta, median {w.d.median():.3f} J, largest {w.d.max():.3f} J ({w.loc[w.d.idxmax(), 'set']}, S = {w.loc[w.d.idxmax(), 'S']:.2f}, σ = {w.loc[w.d.idxmax(), 'sd']:.2f})"]
        for sset in ("j1j2_02_4", "j1j2_03_4", "j1j2_05_4", "tbil16", "tfim4", "sq4"):
            q = D[D.set == sset]
            if len(q): R += [f"- {sset}: median {q.d.median():.3f} J, largest {q.d.max():.3f} J"]
    for d in ("acc_j1j2_pp_n16", "acc_tbilayer16"):
        f = os.path.join(MPS, d, "acc_summary.txt")
        if os.path.isfile(f): R += [f"- {d}:", "```", *open(f).read().splitlines(), "```"]
    R += ["", "## Log", "```", *LOG, "```"]
    out = os.path.join(UP, f"final_numbers_{tag}.md"); open(out, "w").write("\n".join(R) + "\n"); print("\nwrote", out)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--tag", required=True); ap.add_argument("--snap", action="append", default=[])
    ap.add_argument("--skip", default=""); a = ap.parse_args(); skip = set(a.skip.split(",")) - {""}
    say(f"finalize {a.tag}: {datetime.datetime.now():%a %d %b %H:%M}")
    for name, fn in (("j10", lambda: step_j10(a.snap, a.tag)), ("bil", lambda: step_bil(a.snap, a.tag)), ("j203", lambda: step_j203(a.snap, a.tag)), ("j202", lambda: step_j202(a.snap, a.tag)),
                     ("acc", step_acc), ("figs", lambda: step_figs(a.tag))):
        if name in skip: say(f"[{name}] skipped"); continue
        say(f"[{name}]")
        try: fn()
        except Exception as e: say(f"   ERROR in {name}: {type(e).__name__}: {e}")
    report(a.tag, a.snap)
