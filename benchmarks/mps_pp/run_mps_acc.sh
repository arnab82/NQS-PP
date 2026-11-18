#!/bin/bash
# PP-MPS accuracy on 4x4 square (D = 256, exact for 16 sites): same W (1e-6 + w8, both channels) and 2000 samples per time as the
# PP-NQS comparison in cmp4/, so correlations and bands can be compared with exact dynamics at equal sample count.
cd "$(dirname "$0")"
LATTICE=square L=4 MAXDIMS="256" SWEEPS=10 W_DIR=W LABEL_X=xtx_square_4x4_J20 LABEL_Z=ztz_square_4x4_J20 STEPS="1 2 3 4 5 6" NSAMPLES=2000 \
  OUT=out_sq4_acc julia -t 8 --project=$HOME/arnab/workspace/CAMPS-PP mps_pp.jl > out_sq4_acc.log 2>&1
echo DONE > out_sq4_acc.done
