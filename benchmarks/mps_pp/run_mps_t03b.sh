#!/bin/bash
# Re-run of the MPS-sampled contraction cost to t = 0.30 on 4x4 (D = 256): the first run (run_mps_t03.sh) was terminated during
# t = 0.20 (SIGTERM, 2026-11-16 18:04). Waits for the NQS convergence study so the timings are not shared, re-times all six steps
# (t = 0.05-0.15 must reproduce the first run), then regenerates the appendix figure.
cd "$(dirname "$0")"
until [ -f ../nqs_conv/out/done ]; do sleep 60; done
while pgrep -f "train_projected.jl|pp_nqs_fused.jl|check_projected.jl" > /dev/null; do sleep 60; done
[ -f out_sq4_t03_timing.csv ] && mv out_sq4_t03_timing.csv out_sq4_t03_timing_partial.csv
LATTICE=square L=4 MAXDIMS="256" SWEEPS=10 W_DIR=W LABEL_X=xtx_square_4x4_J20 LABEL_Z=ztz_square_4x4_J20 STEPS="1 2 3 4 5 6" NSAMPLES=48 \
  OUT=out_sq4_t03 julia -t 4 --project=$HOME/arnab/workspace/CAMPS-PP mps_pp.jl > out_sq4_t03b.log 2>&1
python3 mps_vs_nqs_fig.py >> out_sq4_t03b.log 2>&1
echo DONE > out_sq4_t03b.done
