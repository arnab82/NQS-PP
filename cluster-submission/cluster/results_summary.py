#!/usr/bin/env python3
"""results_summary.py -- what is in a results folder, and what is new since the last copy (stdlib only).
Per channel: task files, files modified after <since>, and the number of tasks / samples that reach t >= 0.30, 0.35, 0.40, 0.45
(only complete steps count; samples = n_samples of the task). Big Red task IDs are listed separately (BIGRED ranges below).
    python3 results_summary.py <results_dir> ["YYYY-mm-dd HH:MM"] [bigred ranges, e.g. 1-40,601-680]
"""
import csv, glob, os, re, sys, time, collections
d = sys.argv[1]
since = time.mktime(time.strptime(sys.argv[2], "%Y-%m-%d %H:%M")) if len(sys.argv) > 2 else None
br = set()
for part in (sys.argv[3] if len(sys.argv) > 3 else "1-40,601-680").split(","):
    a, b = (part.split("-") + [part])[:2]; br.update(range(int(a), int(b) + 1))
TS = (0.30, 0.35, 0.40, 0.45)
stat = collections.defaultdict(lambda: collections.Counter())
newlist = collections.defaultdict(list)
for f in glob.glob(os.path.join(d, "nqs_corr_*_t1_s*.csv")):
    ch = os.path.basename(f)[9:12]; i = int(re.search(r"_s(\d+)\.csv$", f).group(1))
    sites, ns = collections.defaultdict(set), 0
    with open(f) as fh:
        r = csv.reader(fh); h = next(r, None)
        if not h: continue
        it, isi, ins = h.index("time"), h.index("site"), h.index("n_samples")
        for row in r:
            try: sites[round(float(row[it]), 4)].add(row[isi]); ns = int(float(row[ins]))
            except Exception: pass
    if not sites: continue
    n0 = len(sites[min(sites)]); tmax = max([t for t in sites if len(sites[t]) == n0], default=0)
    grp = "bigred" if i in br else "other"
    stat[(ch, grp)]["files"] += 1
    new = since is not None and os.path.getmtime(f) > since
    if new: stat[(ch, grp)]["new"] += 1; newlist[ch].append((i, tmax))
    for t in TS:
        if tmax >= t - 1e-9: stat[(ch, grp)][f"n{t}"] += 1; stat[(ch, grp)][f"s{t}"] += ns
for ch in ("xtx", "ztz"):
    for grp in ("other", "bigred"):
        c = stat[(ch, grp)]
        if not c["files"]: continue
        line = "  ".join(f"t>={t:.2f}: {c[f'n{t}']} tasks / {c[f's{t}']} samples" for t in TS)
        print(f"{ch} {grp:<6} files {c['files']:<4} new {c['new']:<4} | {line}")
    if newlist[ch]:
        nl = sorted(newlist[ch]); print(f"   new {ch}: " + ", ".join(f"s{i}(t{t:g})" for i, t in nl))
