#!/bin/bash
# resume on crash (max 5), then exact evolution + star fit; one line per event
D=/Users/arnab/arnab/workspace/NQS-PP-study/local_4x4_checks/data/j1j2_J2_0.5; cd $D/c8l4_pp_4x4; n=1
while true; do
  if grep -q "^EXACT" train.out; then grep -E "best sampled|^EXACT" train.out | tr '\n' ' '; echo; break; fi
  if grep -q "ERROR" train.out && ! pgrep -f "julia.*train_projected" >/dev/null; then
    n=$((n+1)); [ $n -gt 6 ] && { echo "GAVE UP after 5 resumes"; exit 1; }
    mv train.out train.crash$n.out; echo "crash: resuming ($(grep -o 'iteration [0-9]*' train.crash$n.out | head -1); attempt $n)"; nohup ./run.sh > train.out 2>&1 &
    sleep 30
  fi
  sleep 10
done
cd $D/exactdyn
STEM=../c8l4_pp_4x4/rbm_j1j2_4x4_J2_0.5_pp_a8 ALPHA=8 PP=1 TAG=pp_a8 julia --project=/Users/arnab/arnab/workspace/NQS-PP-study/env -t 8 exact_dyn.jl > pp_a8.log 2>&1
grep -E "pp_a8:|ERROR" pp_a8.log | head -2
julia fit_star.jl exact proj_a4 pp_a8 2>&1 | tail -6
echo "DONE"
