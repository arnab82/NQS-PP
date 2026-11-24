#!/bin/bash
# Same-ground-state comparison (2026-11-18): once TDVP-NQS has trained and cached its J2 = 0.5 ground state, run (1) the exact-operator
# PP-NQS estimator on that state (exactW_nqs.py, exact sums + 4 x 2000 samples) and (2) TDVP-NQS with exact sums from it, to t = 0.4.
cd "$(dirname "$0")/.."
until [ -f tdvp/gs_L4_J20.5_a4_ns2000_s1.msgpack.npz ]; do sleep 60; done
pgrep -f "exactW_nqs.py 0.5" >/dev/null && pkill -f "exactW_nqs.py 0.5"          # the first J2 = 0.5 pass had no TDVP state yet
(cd compare4 && taskpolicy -b python3 exactW_nqs.py 0.5 > exactW/run_J205.log 2>&1)
(cd tdvp && DRIVER=tdvp EVO_SEED=1 GS_CACHE=gs_L4_J20.5_a4_ns2000_s1.msgpack taskpolicy -b ../netket/.venv/bin/python -u tdvp_corr.py \
   4 0.5 4 1 0.005 0.4 0 0.0001 600 1 > run_L4_J20.5_tdvp_exactsums_e1.log 2>&1)
echo DONE > compare4/exactW/DONE_shared_gs
