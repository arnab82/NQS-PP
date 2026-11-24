#!/bin/bash
# TDVP side of the like-for-like 4x4 comparison (2026-11-18): one ground state per J2 (trained once, GS_CACHE), then 4 independent
# evolutions (EVO_SEED 1..4) x 2000 samples, RK4 dt = 0.005, t <= 0.30: the analogue of 4 PP-NQS tasks x 2000 samples on one state.
#   bash run_tdvp_side.sh 0.5 "tdvp schmitt"     (J2, drivers)
# Low priority (nice 15) and few XLA threads: the 10x10 pipeline keeps the machine.
cd "$(dirname "$0")"; J2=$1; DRIVERS=${2:-tdvp}; PY=../netket/.venv/bin/python
export XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=3" OMP_NUM_THREADS=3
for e in 1 2 3 4; do for d in $DRIVERS; do
  out=out_L4_J2${J2}_dt0.005_ns2000_${d}_e${e}_steps.csv
  [ -s $out ] && continue
  DRIVER=$d EVO_SEED=$e GS_CACHE=gs_L4_J2${J2}_a4_ns2000_s1.msgpack taskpolicy -b $PY -u tdvp_corr.py 4 $J2 4 1 0.005 0.4 2000 0.0001 600 1 \
    > run_L4_J2${J2}_${d}_e${e}.log 2>&1
done; done
echo DONE > DONE_tdvp_side_J2$J2
