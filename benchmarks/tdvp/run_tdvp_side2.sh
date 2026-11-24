#!/bin/bash
# Continuation of run_tdvp_side.sh at nice 10 instead of background QoS (2026-11-18): waits for the evolution already running for
# this J2 (pid $3), then runs the remaining EVO_SEED repeats; same arguments and outputs.
#   bash run_tdvp_side2.sh 0.5 "tdvp schmitt" <pid>
cd "$(dirname "$0")"; J2=$1; DRIVERS=${2:-tdvp}; WAITPID=$3; PY=../netket/.venv/bin/python
while [ -n "$WAITPID" ] && kill -0 $WAITPID 2>/dev/null; do sleep 30; done
for e in 1 2 3 4; do for d in $DRIVERS; do
  out=out_L4_J2${J2}_dt0.005_ns2000_${d}_e${e}_steps.csv
  [ -s $out ] && continue
  DRIVER=$d EVO_SEED=$e GS_CACHE=gs_L4_J2${J2}_a4_ns2000_s1.msgpack nice -n 10 $PY -u tdvp_corr.py 4 $J2 4 1 0.005 0.4 2000 0.0001 600 1 \
    > run_L4_J2${J2}_${d}_e${e}.log 2>&1
done; done
echo DONE > DONE_tdvp_side_J2$J2
