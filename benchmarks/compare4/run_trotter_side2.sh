#!/bin/bash
# PP side of the same-state 4x4 comparison (2026-11-18), nice 10, one process per (state, dt): untruncated Strang PP at the TDVP step
# (0.005) and the production step (0.05), t <= 0.4, for the TDVP ground state, the exact state and our state. J2 = 0.5 waits for the
# TDVP ground state to be cached.
cd "$(dirname "$0")"
run() { for st in tdvp_gs exact ours; do for dt in 0.005 0.05; do
          [ -s exactW/trotterW_J2$2_dt${dt}_$st.csv ] || (STATES=$st nohup nice -n 10 python3 trotterW_nqs.py $1 $dt 0.4 > exactW/run_trotter_J2$2_dt${dt}_$st.log 2>&1 &)
        done; done; }
run 0.0 00
until [ -f ../tdvp/gs_L4_J20.5_a4_ns2000_s1.msgpack.npz ]; do sleep 60; done
run 0.5 05
