#!/usr/bin/env python3
"""Summarise submit_j1j2_recipe_scan.sh output: one row per (L, J2, config) from check_<config>.txt.
    python3 summarize_j1j2_scan.py <j1j2-recipe folder>  ->  prints a table, writes <folder>/scan_summary.csv
Columns: E/N (Pauli), its deviation from the reference (labelled by source), var/N, ⟨S²⟩, sign structure |⟨e^{iφ}⟩|,
4×4 fidelity (projected runs print it in the training log), and ACCEPT (⟨S²⟩ < 0.05)."""
import glob, os, re, sys
import pandas as pd

root = sys.argv[1]
REF_SRC = {("4", "0.2"): "exact Lanczos (here)", ("4", "0.5"): "exact Lanczos (here)",
           ("6", "0.5"): "Schulz–Ziman–Poilblanc 1996"}
num = r"(-?[0-9.]+(?:e[-+]?[0-9]+)?)"
rows = []
for f in sorted(glob.glob(os.path.join(root, "*x*_J2*", "*", "check_*.txt"))):
    cfg = os.path.basename(os.path.dirname(f)); m = re.search(r"(\d+)x\d+_J2([0-9.]+)", f); L, J2 = m.group(1), m.group(2)
    t = open(f).read()
    g = lambda pat: (float(x.group(1)) if (x := re.search(pat, t)) else float("nan"))
    E = g(r"E/N = " + num); dE = g(r"E/N = -?[0-9.]+ ± " + num); var = g(r"var\(E\)/N = " + num)
    S2 = g(r"⟨S²⟩ = " + num); dS2 = g(r"⟨S²⟩ = -?[0-9.]+ ± " + num); sgn = g(r"\|⟨e\^\{iφ\}⟩\|.*= " + num)
    ref = g(r"ref (?:E/N \(Pauli\) = )?" + num)
    fid = float("nan")
    for lg in glob.glob(os.path.join(os.path.dirname(f), "logs", "train_*.out")):
        x = re.findall(r"fidelity[^0-9]*" + num, open(lg, errors="ignore").read())
        if x: fid = float(x[-1])
    rows.append(dict(L=int(L), J2=float(J2), config=cfg, E=E, dE=dE, ref=ref,
                     dev_pct=100 * (E - ref) / abs(ref) if ref == ref else float("nan"),
                     ref_source=REF_SRC.get((L, J2), "none"), var=var, S2=S2, dS2=dS2, sign=sgn, fidelity=fid,
                     accept=S2 < 0.05))
d = pd.DataFrame(rows).sort_values(["L", "J2", "dev_pct", "var"])
d.to_csv(os.path.join(root, "scan_summary.csv"), index=False)
for (L, J2), q in d.groupby(["L", "J2"]):
    print(f"\n=== {L}x{L}, J2 = {J2}  (reference: {q.ref_source.iloc[0]}, E/N = {q.ref.iloc[0]})")
    print(q[["config", "E", "dev_pct", "var", "S2", "dS2", "sign", "fidelity", "accept"]].to_string(index=False, float_format=lambda v: f"{v:.5g}"))
