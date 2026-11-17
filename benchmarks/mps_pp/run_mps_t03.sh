#!/bin/bash
# MPS-sampled contraction cost to t = 0.30 on 4×4 (D = 256), started after the autocorrelation runs so timings are not shared
cd "$(dirname "$0")"
until [ -f ../autocorr/done ]; do sleep 30; done
LATTICE=square L=4 MAXDIMS="256" SWEEPS=10 W_DIR=W LABEL_X=xtx_square_4x4_J20 LABEL_Z=ztz_square_4x4_J20 STEPS="1 2 3 4 5 6" NSAMPLES=48 \
  OUT=out_sq4_t03 julia -t 4 --project=$HOME/arnab/workspace/CAMPS-PP mps_pp.jl > out_sq4_t03.log 2>&1
echo DONE > out_sq4_t03.done
