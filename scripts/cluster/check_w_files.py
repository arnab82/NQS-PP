#!/usr/bin/env python3
"""check_w_files.py -- find saved Pauli operators W(t) that are truncated (written while the disk quota was full: Julia's
close() failed silently, so short files were renamed to W_<label>_t<step>.bin and the run was marked DONE).

File format (pauli_w_io.jl): b"PPW1" | N Int64 | word bytes Int64 | n Int64 | t Float64 | z[n] | x[n] | c[n] ComplexF64,
so the size must be exactly 36 + n*(2*wordbytes + 16). Standard library only.

    python3 check_w_files.py                  # report every W folder under Slate and scratch (symlinks followed)
    python3 check_w_files.py --fix            # also delete the bad files and the DONE markers of their labels, so that
                                              # STAGE=prop propagates those runs again (it recomputes from t = 0 anyway)
    python3 check_w_files.py --roots DIR ...  # other roots
"""
import os, re, struct, sys, glob, getpass

args = sys.argv[1:]
fix = "--fix" in args
user = os.environ.get("USER") or getpass.getuser()
roots = [f"/N/slate/{user}/PP-NQS", f"/N/scratch/{user}/PP-NQS"]
if "--roots" in args:
    roots = [a for a in args[args.index("--roots") + 1:] if not a.startswith("--")]

def wdirs():
    seen = set()
    for r in roots:
        for dp, dn, fn in os.walk(r, followlinks=True):
            if os.path.basename(dp) == "W":
                real = os.path.realpath(dp)
                if real not in seen:
                    seen.add(real); yield dp

def check(f):
    try:
        size = os.path.getsize(f)
        with open(f, "rb") as h:
            head = h.read(36)
        if len(head) < 36 or head[:4] != b"PPW1":
            return False, size, None
        N, wb, n = struct.unpack("<qqq", head[4:28])
        exp = 36 + n * (2 * wb + 16)
        return size == exp, size, exp
    except OSError:
        return False, -1, None

total = 0
for w in sorted(wdirs()):
    files = sorted(glob.glob(os.path.join(w, "W_*_t*.bin")))
    if not files:
        continue
    bad = []
    for f in files:
        ok, size, exp = check(f)
        if not ok:
            bad.append((f, size, exp))
    done = sorted(os.path.basename(p)[5:] for p in glob.glob(os.path.join(w, "DONE_*")))
    if bad:
        labels = sorted({re.sub(r"^W_(.*)_t\d+\.bin$", r"\1", os.path.basename(f)) for f, _, _ in bad})
        print(f"TRUNCATED {len(bad)} of {len(files)} files: {w}   (labels: {' '.join(labels)})")
        for f, size, exp in bad[:3]:
            print(f"   BAD {os.path.basename(f)}: {size} bytes, expected {exp}")
        total += len(bad)
        if fix:
            for f, _, _ in bad:
                os.remove(f)
            for lab in labels:
                p = os.path.join(w, f"DONE_{lab}")
                if os.path.exists(p):
                    os.remove(p)
            print(f"   removed the bad files and DONE markers of: {' '.join(labels)}")
    else:
        print(f"ok        {len(files)} files: {w}   (DONE: {' '.join(done) or 'none'})")
print(f"total truncated files: {total}")
