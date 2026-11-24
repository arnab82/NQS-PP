#!/bin/bash
# PP side, same-state comparison with TDVP-NQS (2026-11-18): untruncated Strang propagation at the TDVP step (dt = 0.005) and at the
# production step (0.05), t <= 0.4, contracted with the TDVP ground state (and our state, and the exact one) -- exact sums and
# 4 x 2000 samples.  Then TDVP-NQS with exact sums from the same cached J2 = 0.5 state.  Background priority.
cd "$(dirname "$0")/.."
for dt in 0.005 0.05; do (cd compare4 && taskpolicy -b python3 trotterW_nqs.py 0.0 $dt 0.4 > exactW/run_trotter_J200_dt$dt.log 2>&1); done
until [ -f tdvp/gs_L4_J20.5_a4_ns2000_s1.msgpack.npz ]; do sleep 60; done
for dt in 0.005 0.05; do (cd compare4 && taskpolicy -b python3 trotterW_nqs.py 0.5 $dt 0.4 > exactW/run_trotter_J205_dt$dt.log 2>&1); done
(cd tdvp && DRIVER=tdvp EVO_SEED=1 GS_CACHE=gs_L4_J20.5_a4_ns2000_s1.msgpack taskpolicy -b ../netket/.venv/bin/python -u tdvp_corr.py \
   4 0.5 4 1 0.005 0.4 0 0.0001 600 1 > run_L4_J20.5_tdvp_exactsums_e1.log 2>&1)
echo DONE > compare4/exactW/DONE_trotter_side
