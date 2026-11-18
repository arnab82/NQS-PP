#!/usr/bin/env python3
"""state_settings.py -- settings and cost of every production ground state, from the training logs, for the supporting
information (training_knobs.tex, table "Production ground states").

Per state: ansatz, symmetry, number of parameters (RBM filters from the STARTED line; pair-product amplitudes from the
"pair product: n complex parameters" line), iterations (last row of <stem>.log.csv), wall seconds per iteration (printed every 10
iterations; interpolated to every iteration and summed over all training segments, as in fig_cost_8x8), threads (printed by the singlet/TFIM trainer;
for train_projected.jl the --cpus of the submit script, column `cpus_src`), samples per step (submit-script default, doubled
after 60 % of the iterations), and core-hours = summed wall seconds x threads / 3600.
Output: state_settings.csv, state_settings.tex (booktabs rows).
"""
import os, re, glob, statistics as st, csv
R = os.path.expanduser("~/arnab/workspace/PP-Dynamics")
C = f"{R}/PP-NQS-cluster-results"; Q = f"{R}/NQS-PP-results"
# name, model label, N, logcsv, train-log glob, threads (None = from log), samples, threads/samples source
S = [
 ("sq8",  "square 8$\\times$8", 64, f"{Q}/heis8-singlet/train/8x8/rbm_8x8_alpha8_c_s2_sym.bin.log.csv",
  [f"{Q}/heis8-singlet/train/8x8/logs/train_12713825.out", f"{Q}/heis8-singlet/train/8x8/logs/train_12720201.out"], None, 4000, "submit_train_singlet.sh"),
 ("bil8", "bilayer 2$\\times$8$\\times$8", 128, f"{C}/Bilayer/bilayer-projected/bilayer_8x8_Jp1/c8l4/rbm_bilayer_8x8_Jp1_proj_a8_l4.log.csv",
  [f"{C}/incoming_20261114/bilayer_8x8_Jp1/c8l4/logs/train_s*_88*.out"], 64, 12000, "submit_bilayer_projected_large.sh"),
 ("j6_05", "$J_1$--$J_2$ 6$\\times$6, $J_2=0.5$", 36, f"{C}/J1-J2/projected_c8l4_pp/6x6_J20.5/c8l4_pp/rbm_j1j2_6x6_J2_0.5_proj_a8_l4.log.csv",
  [f"{C}/incoming_20261114/c8l4_pp/logs/train_s1_8911200.out"], 32, 4000, "submit_j1j2_projected_large.sh"),
 ("j8_045", "$J_1$--$J_2$ 8$\\times$8, $J_2=0.45$", 64, f"{C}/J1-J2/projected_c8l4_pp/8x8_J20.45/c8l4_pp_sp/rbm_j1j2_8x8_J2_0.45_proj_a8_l4.log.csv",
  [f"{C}/incoming_20261114/8x8_J20.45/c8l4_pp_sp/logs/train_s*.out"], 64, 8000, "submit_j1j2_projected_large.sh"),
 ("j8_05", "$J_1$--$J_2$ 8$\\times$8, $J_2=0.5$", 64, f"{C}/J1-J2/projected_c8l4_pp/8x8_J20.5/c8l4_pp_sp/rbm_j1j2_8x8_J2_0.5_proj_a8_l4.log.csv",
  [f"{C}/incoming_20261114/8x8_J20.5/c8l4_pp_sp/logs/train_s*.out"], 64, 8000, "submit_j1j2_projected_large.sh"),
 ("ss8_072", "Shastry--Sutherland 8$\\times$8, 0.72", 64, f"{C}/ShastrySutherland/ss-projected/ss_8x8_jp0.72/c4l4/rbm_ss_8x8_jp0.72_proj_a4_l4.log.csv",
  [f"{C}/ShastrySutherland/ss-projected/ss_8x8_jp0.72/c4l4/logs/train_s*.out"], 64, 4000, "submit_ss_projected_large.sh"),
 ("ss8_080", "Shastry--Sutherland 8$\\times$8, 0.80", 64, f"{C}/ShastrySutherland/ss-projected/ss_8x8_jp0.80/c4l4/rbm_ss_8x8_jp0.80_proj_a4_l4.log.csv",
  [f"{C}/ShastrySutherland/ss-projected/ss_8x8_jp0.80/c4l4/logs/train_s*.out"], 64, 4000, "submit_ss_projected_large.sh"),
 ("tf24", "TFIM 24$\\times$24, $g_c$", 576, f"{C}/TFIM/PP-NQS-TFIM-update-2026-11-07/PP-NQS-TFIM-t1/tfim_24x24_g3.044/rbm_tfim_24x24_g3.044_alpha4.bin.log.csv",
  [f"{C}/TFIM/PP-NQS-TFIM-update-2026-11-07/PP-NQS-TFIM-t1/tfim_24x24_g3.044/logs/train_*.out"], None, 4000, "train_rbm.jl default"),
 ("tf30", "TFIM 30$\\times$30, $g_c$", 900, f"{Q}/tfim_30x30_g3.044/rbm_tfim_30x30_g3.044_alpha4.bin.log.csv",
  [f"{Q}/tfim_30x30_g3.044/logs/train_*.out"], None, 4000, "train_rbm.jl default"),
]
def parse(files):
    secs, started, pp, thr, ns = {}, "", 0, None, None
    for f in files:
        for line in open(f, errors="replace"):
            if line.startswith("STARTED") and not started: started = line.strip()
            m = re.search(r"pair product: (\d+) complex parameters", line); pp = int(m.group(1)) if m else pp
            m = re.search(r"(\d+) threads", line); thr = int(m.group(1)) if (m and thr is None) else thr
            m = re.search(r"N_SAMPLES=(\d+)|samples per step[: ]+(\d+)|(\d+) samples/step", line)
            if m and ns is None: ns = int(next(g for g in m.groups() if g))
            m = re.search(r"\s(\d+\.\d)s(\s|$)", line) or re.search(r"\s(\d+\.\d)\s*$", line)
            mi = re.match(r"^\s*(\d+)\s", line)
            if m and mi: secs[int(mi.group(1))] = float(m.group(1))
    return secs, started, pp, thr, ns
rows = []
for name, lab, N, logcsv, globs, thr0, ns0, src in S:
    files = sorted(sum((glob.glob(g) for g in globs), []))
    secs, started, pp, thr, ns = parse(files)
    iters = int(open(logcsv).read().strip().splitlines()[-1].split(",")[0])
    m = re.search(r"α = (\d+)", started); alpha = int(m.group(1)) if m else None
    m = re.search(r"(\d+) (?:trainable )?params", started); prbm = int(m.group(1)) if m else None
    G = re.search(r"\|G\| = (\d+)", started); G = int(G.group(1)) if G else None
    cplx = "ComplexF64" in started or "_c_" in logcsv
    threads = thr if thr else thr0; samples = ns if ns else ns0
    import numpy as np
    it = np.array(sorted(secs)); sv = np.array([secs[i] for i in it])
    per = np.interp(np.arange(1, iters + 1), it, sv) if len(it) else np.full(iters, np.nan)
    sper = float(np.median(sv)) if len(sv) else float("nan")
    ch = per.sum() * threads / 3600 if threads else float("nan")
    rows.append(dict(state=name, label=lab, N=N, alpha=alpha, complex=cplx, params_rbm=prbm, params_pp=pp, G=G, iters=iters,
                     s_per_iter=round(sper, 2), threads=threads, samples=samples, source=src, core_h=round(ch), nlogs=len(files)))
H = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(H, "state_settings.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print({k: r[k] for k in ("state", "alpha", "complex", "params_rbm", "params_pp", "G", "iters", "s_per_iter", "threads", "samples", "core_h", "nlogs")})
