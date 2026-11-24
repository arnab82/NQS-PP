#!/usr/bin/env python3
"""check_task_files.py -- did each contraction task write a usable file?  (stdlib only, runs on the cluster login node)
For every results/nqs_corr_<obs>_..._t1_s<ID>.csv (optionally only the given task IDs):
  t_max          last time step written
  steps          number of time steps
  sites          sites per step at t = 0 (one per orbit for projected states)
  incomplete     time steps with fewer sites than t = 0 (a job killed while writing a step) -> drop that step when pooling
  bad            rows that do not parse or are NaN/Inf
    python3 check_task_files.py <results_dir> [id1,id2,...]
"""
import csv, glob, os, re, sys, math, time, collections
d = sys.argv[1]
ids = {int(x) for x in sys.argv[2].split(",")} if len(sys.argv) > 2 else None
files = glob.glob(os.path.join(d, "nqs_corr_*_t1_s*.csv"))
key = lambda p: (os.path.basename(p)[9:12], int(re.search(r"_s(\d+)\.csv$", p).group(1)))
seen = collections.defaultdict(set)
for f in sorted(files, key=key):
    ch, i = key(f)
    if ids is not None and i not in ids: continue
    seen[ch].add(i)
    sites, bad = collections.defaultdict(set), 0
    with open(f) as fh:
        r = csv.reader(fh); h = next(r, None)
        if not h: print(f"{ch} s{i:<5} EMPTY FILE"); continue
        it, isi, ire, iim = h.index("time"), h.index("site"), h.index("Re"), h.index("Im")
        for row in r:
            try:
                t = round(float(row[it]), 4); v = float(row[ire]) + float(row[iim])
            except Exception:
                bad += 1; continue
            if math.isnan(v) or math.isinf(v): bad += 1; continue
            sites[t].add(row[isi])
    ts = sorted(sites); n0 = len(sites[ts[0]]) if ts else 0
    inc = [t for t in ts if len(sites[t]) < n0]
    print(f"{ch} s{i:<5} t_max {ts[-1] if ts else '-':<5} steps {len(ts):<3} sites {n0:<4} incomplete {inc if inc else '-'}  bad {bad}  "
          f"modified {time.strftime('%m-%d %H:%M', time.localtime(os.path.getmtime(f)))}")
if ids is not None:
    for ch in ("xtx", "ztz"):
        miss = sorted(ids - seen[ch])
        print(f"{ch}: no file for task IDs:", ", ".join(map(str, miss)) if miss else "none")
